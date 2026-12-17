"""FastAPI + WebSocket backend for UltraLow Voice Lab MVP."""

from __future__ import annotations

import asyncio
import base64
import binascii
import json
import logging
import subprocess
import tempfile
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator

from channel_sim import ChannelConfig, get_channel_presets, trace_to_dict
from codec_baseline import BaselineCodecType, decode_audio_to_mono_float32, run_baseline_voip
from codec_mimi import MIMI_ENGINE, audio_to_wav_base64, compute_waveform_peaks
from config import CONFIG

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("ultralow-voice")

app = FastAPI(title="UltraLow Voice Lab API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CONFIG.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SampleSpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=240)

    @field_validator("text")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("測試語音文字不得為空白")
        return cleaned


class AbConfigPayload(BaseModel):
    mode: str = "weak_5k"
    bandwidth_kbps: float = Field(default=5.0, ge=0.5, le=256.0)
    packet_loss_pct: float = Field(default=20.0, ge=0.0, le=80.0)
    max_queue_delay_ms: float = Field(default=350.0, ge=80.0, le=2000.0)
    lora_enabled: bool = False
    lora_sf: int = Field(default=9, ge=7, le=12)
    lora_bw_hz: float = Field(default=250_000.0, ge=62_500.0, le=500_000.0)
    lora_cr_denom: int = Field(default=5, ge=5, le=8)
    rvq_layers: int = Field(default=8, ge=4, le=8)
    adaptive_rvq: bool = True
    simulate_fading: bool = True
    frames_per_packet: int = Field(default=4, ge=2, le=12)
    redundancy_depth: int = Field(default=1, ge=0, le=2)
    baseline_codec: BaselineCodecType = "opus_16k"
    seed: int | None = None


def _to_channel_config(payload: AbConfigPayload) -> ChannelConfig:
    valid_mode = (
        payload.mode
        if payload.mode in ("wifi_normal", "weak_5k", "lora_sf9_fhss", "lora_sf10_long", "custom")
        else "custom"
    )
    rvq = 8 if payload.rvq_layers >= 8 else (6 if payload.rvq_layers >= 6 else 4)
    return ChannelConfig(
        mode=valid_mode,  # type: ignore[arg-type]
        bandwidth_kbps=payload.bandwidth_kbps,
        packet_loss_pct=payload.packet_loss_pct,
        max_queue_delay_ms=payload.max_queue_delay_ms,
        lora_enabled=payload.lora_enabled,
        lora_sf=payload.lora_sf,
        lora_bw_hz=payload.lora_bw_hz,
        lora_cr_denom=payload.lora_cr_denom,
        rvq_layers=rvq,
        adaptive_rvq=payload.adaptive_rvq,
        simulate_fading=payload.simulate_fading,
        frames_per_packet=payload.frames_per_packet,
        redundancy_depth=payload.redundancy_depth,
        seed=payload.seed,
    )


async def _read_upload_bounded(upload: UploadFile, max_bytes: int) -> bytes:
    """Read uploaded file in 64 KB chunks with strict OOM ceiling."""
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await upload.read(65536)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"音訊檔案超過上限（最大 {max_bytes // (1024 * 1024)} MB）",
            )
        chunks.append(chunk)
    return b"".join(chunks)


@app.get("/api/health")
def get_health() -> dict[str, Any]:
    return {
        "status": "ok",
        "model_id": CONFIG.mimi_model_id,
        "model_loaded": MIMI_ENGINE.is_loaded,
        "device": MIMI_ENGINE.device_name,
        "sample_rate": MIMI_ENGINE.sample_rate,
        "frame_rate_hz": MIMI_ENGINE.frame_rate_hz,
        "bits_per_code": MIMI_ENGINE.bits_per_code,
        "wire_header_bytes": CONFIG.wire_header_bytes,
        "max_audio_duration_sec": CONFIG.max_audio_duration_sec,
        "max_upload_bytes": CONFIG.max_upload_bytes,
        "has_tts_sample_generator": CONFIG.say_bin is not None,
        "lp0002": {
            "band_start_mhz": CONFIG.lp0002_band_start_mhz,
            "band_end_mhz": CONFIG.lp0002_band_end_mhz,
            "min_fhss_channels": CONFIG.lp0002_min_fhss_channels,
            "max_dwell_ms": CONFIG.lp0002_max_dwell_ms,
            "dts_min_bw_hz": CONFIG.lp0002_dts_min_bw_hz,
        },
        "presets": [asdict(p) for p in get_channel_presets()],
    }


@app.post("/api/sample-speech")
def generate_sample_speech(req: SampleSpeechRequest) -> Response:
    """Synthesize a Traditional Chinese test speech WAV using macOS say and ffmpeg."""
    if not CONFIG.say_bin:
        raise HTTPException(status_code=501, detail="此系統未安裝本機語音合成指令 (say)")

    with tempfile.TemporaryDirectory() as tmpdir:
        aiff_path = Path(tmpdir) / "sample.aiff"
        wav_path = Path(tmpdir) / "sample.wav"

        say_cmd = [CONFIG.say_bin, "-v", CONFIG.tts_voice, "-o", str(aiff_path), req.text]
        try:
            proc = subprocess.run(
                say_cmd,
                capture_output=True,
                check=False,
                timeout=CONFIG.subprocess_timeout_sec,
            )
            if proc.returncode != 0 or not aiff_path.exists():
                proc = subprocess.run(
                    [CONFIG.say_bin, "-o", str(aiff_path), req.text],
                    capture_output=True,
                    check=False,
                    timeout=CONFIG.subprocess_timeout_sec,
                )
        except subprocess.TimeoutExpired as exc:
            raise HTTPException(status_code=504, detail="語音合成逾時") from exc

        if proc.returncode != 0 or not aiff_path.exists():
            err = proc.stderr.decode("utf-8", errors="replace").strip()
            raise HTTPException(status_code=500, detail=f"語音合成失敗：{err}")

        ff_cmd = [
            CONFIG.ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(aiff_path),
            "-ac",
            "1",
            "-ar",
            str(MIMI_ENGINE.sample_rate),
            "-c:a",
            "pcm_s16le",
            str(wav_path),
        ]
        try:
            ff_proc = subprocess.run(
                ff_cmd,
                capture_output=True,
                check=False,
                timeout=CONFIG.subprocess_timeout_sec,
            )
        except subprocess.TimeoutExpired as exc:
            raise HTTPException(status_code=504, detail="WAV 轉檔逾時") from exc

        if ff_proc.returncode != 0 or not wav_path.exists():
            err = ff_proc.stderr.decode("utf-8", errors="replace").strip()
            raise HTTPException(status_code=500, detail=f"WAV 轉檔失敗：{err}")

        wav_bytes = wav_path.read_bytes()
        logger.info("Generated sample speech WAV (%d bytes) for text length %d", len(wav_bytes), len(req.text))
        return Response(content=wav_bytes, media_type="audio/wav")


@app.post("/api/ab-test")
async def run_ab_test(
    audio: UploadFile = File(...),
    config_json: str = Form("{}"),
) -> dict[str, Any]:
    raw_bytes = await _read_upload_bounded(audio, CONFIG.max_upload_bytes)
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="未收到音訊檔案內容")

    try:
        parsed_dict = json.loads(config_json) if config_json else {}
        payload = AbConfigPayload.model_validate(parsed_dict)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"通道參數格式錯誤：{exc}") from exc

    channel_cfg = _to_channel_config(payload)

    try:
        # Ensure Mimi model config (sample_rate) is loaded before decoding input audio
        await asyncio.to_thread(MIMI_ENGINE.ensure_loaded)
        mono_audio = await asyncio.to_thread(
            decode_audio_to_mono_float32,
            raw_bytes,
            MIMI_ENGINE.sample_rate,
            CONFIG.max_audio_duration_sec,
        )
    except Exception as exc:
        logger.exception("Audio decode failed")
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    duration_sec = len(mono_audio) / MIMI_ENGINE.sample_rate
    if duration_sec < CONFIG.min_audio_duration_sec:
        raise HTTPException(
            status_code=400,
            detail=f"錄音時間過短（須至少 {CONFIG.min_audio_duration_sec:.2f} 秒）",
        )

    try:
        baseline_res = await asyncio.to_thread(
            run_baseline_voip,
            mono_audio,
            MIMI_ENGINE.sample_rate,
            channel_cfg,
            payload.baseline_codec,
        )
        mimi_res = await asyncio.to_thread(
            MIMI_ENGINE.run_through_channel,
            mono_audio,
            channel_cfg,
        )
    except Exception as exc:
        logger.exception("AB test pipeline failed")
        raise HTTPException(status_code=500, detail=f"引擎執行錯誤：{exc}") from exc

    baseline_delivery_pct = (
        (baseline_res.delivered_packets / max(baseline_res.total_packets, 1)) * 100.0
    )
    ai_delivery_pct = (mimi_res.delivered_packets / max(mimi_res.total_packets, 1)) * 100.0
    compression_ratio = CONFIG.g711_reference_bps / max(mimi_res.wire_bitrate_bps, 1.0)

    logger.info(
        "AB test done | dur=%.2fs mode=%s bw=%.1fkbps loss=%.0f%% | baseline=%d/%d (%.0f%%) | mimi=%d/%d (%.0f%%) wire=%.0fbps rtf=%.3f",
        duration_sec,
        channel_cfg.mode,
        channel_cfg.bandwidth_kbps,
        channel_cfg.packet_loss_pct,
        baseline_res.delivered_packets,
        baseline_res.total_packets,
        baseline_delivery_pct,
        mimi_res.delivered_packets,
        mimi_res.total_packets,
        ai_delivery_pct,
        mimi_res.wire_bitrate_bps,
        mimi_res.rtf,
    )

    return {
        "duration_sec": round(duration_sec, 2),
        "sample_rate": MIMI_ENGINE.sample_rate,
        "compression_ratio_vs_g711": round(compression_ratio, 1),
        "encode_ms": mimi_res.encode_ms,
        "decode_ms": mimi_res.decode_ms,
        "rtf": mimi_res.rtf,
        "rvq_layer_histogram": mimi_res.rvq_layer_histogram,
        "lora_physics": asdict(mimi_res.lora_physics) if mimi_res.lora_physics else None,
        "original": {
            "wav_base64": audio_to_wav_base64(mono_audio, MIMI_ENGINE.sample_rate),
            "waveform_peaks": compute_waveform_peaks(mono_audio),
            "pcm_bitrate_bps": MIMI_ENGINE.sample_rate * 16,
        },
        "baseline": {
            "label": baseline_res.codec_label,
            "wav_base64": audio_to_wav_base64(baseline_res.reconstructed_audio, baseline_res.sample_rate),
            "waveform_peaks": compute_waveform_peaks(baseline_res.reconstructed_audio),
            "wire_bitrate_bps": baseline_res.wire_bitrate_bps,
            "payload_bitrate_bps": baseline_res.payload_bitrate_bps,
            "total_wire_bytes": baseline_res.total_wire_bytes,
            "total_packets": baseline_res.total_packets,
            "delivered_packets": baseline_res.delivered_packets,
            "dropped_congestion": baseline_res.dropped_congestion,
            "dropped_channel": baseline_res.dropped_channel,
            "delivery_rate_pct": round(baseline_delivery_pct, 1),
        },
        "ai": {
            "label": mimi_res.label,
            "wav_base64": audio_to_wav_base64(mimi_res.reconstructed_audio, mimi_res.sample_rate),
            "waveform_peaks": compute_waveform_peaks(mimi_res.reconstructed_audio),
            "wire_bitrate_bps": mimi_res.wire_bitrate_bps,
            "payload_bitrate_bps": mimi_res.payload_bitrate_bps,
            "total_wire_bytes": mimi_res.total_wire_bytes,
            "total_packets": mimi_res.total_packets,
            "delivered_packets": mimi_res.delivered_packets,
            "recovered_packets": mimi_res.recovered_packets,
            "dropped_congestion": mimi_res.dropped_congestion,
            "dropped_channel": mimi_res.dropped_channel,
            "delivery_rate_pct": round(ai_delivery_pct, 1),
            "effective_survival_pct": mimi_res.effective_survival_pct,
        },
        "ai_traces": [trace_to_dict(t) for t in mimi_res.traces],
    }


class CallRoomManager:
    """Manages active WebSocket push-to-talk rooms for live multi-tab / LAN testing."""

    def __init__(self) -> None:
        self._rooms: dict[str, set[WebSocket]] = {}

    async def join(self, room_id: str, ws: WebSocket) -> int:
        await ws.accept()
        peers = self._rooms.setdefault(room_id, set())
        peers.add(ws)
        return len(peers)

    def leave(self, room_id: str, ws: WebSocket) -> int:
        peers = self._rooms.get(room_id)
        if not peers:
            return 0
        peers.discard(ws)
        if not peers:
            self._rooms.pop(room_id, None)
            return 0
        return len(peers)

    def peer_count(self, room_id: str) -> int:
        return len(self._rooms.get(room_id, set()))

    async def broadcast(
        self,
        room_id: str,
        message: dict[str, Any],
        exclude: WebSocket | None = None,
    ) -> None:
        peers = list(self._rooms.get(room_id, set()))
        payload_text = json.dumps(message, ensure_ascii=False)
        for peer in peers:
            if exclude is not None and peer is exclude:
                continue
            try:
                await peer.send_text(payload_text)
            except Exception:
                self.leave(room_id, peer)


ROOM_MANAGER = CallRoomManager()


@app.websocket("/ws/call/{room_id}")
async def websocket_call_room(websocket: WebSocket, room_id: str) -> None:
    clean_room = room_id.strip()[:64] or "default"
    sender_name = (websocket.query_params.get("sender") or "Node").strip()[:48] or "Node"
    peer_count = await ROOM_MANAGER.join(clean_room, websocket)
    logger.info("WS join room=%s sender=%s peers=%d", clean_room, sender_name, peer_count)

    await ROOM_MANAGER.broadcast(
        clean_room,
        {
            "type": "system",
            "room_id": clean_room,
            "peer_count": peer_count,
            "timestamp_ms": int(time.time() * 1000),
            "message": f"{sender_name} 已進入頻道 {clean_room}（目前線上 {peer_count} 個節點）",
        },
    )

    try:
        while True:
            raw_text = await websocket.receive_text()
            if len(raw_text.encode("utf-8")) > CONFIG.max_ws_message_bytes:
                await websocket.send_text(
                    json.dumps(
                        {
                            "type": "error",
                            "message": f"語音訊息超過上限（最大 {CONFIG.max_ws_message_bytes // (1024 * 1024)} MB）",
                        },
                        ensure_ascii=False,
                    )
                )
                continue

            try:
                msg = json.loads(raw_text)
            except json.JSONDecodeError:
                await websocket.send_text(
                    json.dumps({"type": "error", "message": "無效的 JSON 訊息格式"}, ensure_ascii=False)
                )
                continue

            if msg.get("type") != "voice_turn":
                continue

            audio_b64 = msg.get("audio_base64")
            if not isinstance(audio_b64, str) or not audio_b64:
                await websocket.send_text(
                    json.dumps({"type": "error", "message": "缺少音訊資料"}, ensure_ascii=False)
                )
                continue

            try:
                audio_bytes = base64.b64decode(audio_b64, validate=True)
            except (binascii.Error, ValueError):
                await websocket.send_text(
                    json.dumps({"type": "error", "message": "音訊 Base64 編碼無效"}, ensure_ascii=False)
                )
                continue

            if len(audio_bytes) > CONFIG.max_upload_bytes:
                await websocket.send_text(
                    json.dumps({"type": "error", "message": "解碼後音訊超過大小上限"}, ensure_ascii=False)
                )
                continue

            try:
                cfg_payload = AbConfigPayload.model_validate(msg.get("config") or {})
                channel_cfg = _to_channel_config(cfg_payload)
                await asyncio.to_thread(MIMI_ENGINE.ensure_loaded)
                mono = await asyncio.to_thread(
                    decode_audio_to_mono_float32,
                    audio_bytes,
                    MIMI_ENGINE.sample_rate,
                    CONFIG.max_audio_duration_sec,
                )
                duration_sec = len(mono) / MIMI_ENGINE.sample_rate
                if duration_sec < CONFIG.min_audio_duration_sec:
                    await websocket.send_text(
                        json.dumps(
                            {
                                "type": "error",
                                "message": f"發話時間過短（須至少 {CONFIG.min_audio_duration_sec:.2f} 秒）",
                            },
                            ensure_ascii=False,
                        )
                    )
                    continue

                mimi_res = await asyncio.to_thread(
                    MIMI_ENGINE.run_through_channel,
                    mono,
                    channel_cfg,
                )
            except Exception as exc:
                logger.exception("WS voice_turn processing error")
                await websocket.send_text(
                    json.dumps({"type": "error", "message": f"語音處理失敗：{exc}"}, ensure_ascii=False)
                )
                continue

            max_toa = max((t.lora_toa_ms for t in mimi_res.traces), default=0.0)
            dwell_ok = all(t.dwell_compliant for t in mimi_res.traces)
            wav_b64 = audio_to_wav_base64(mimi_res.reconstructed_audio, mimi_res.sample_rate)
            turn_sender = str(msg.get("sender") or sender_name).strip()[:48] or sender_name
            common_payload = {
                "room_id": clean_room,
                "sender": turn_sender,
                "peer_count": ROOM_MANAGER.peer_count(clean_room),
                "timestamp_ms": int(time.time() * 1000),
                "wav_base64": wav_b64,
                "duration_sec": round(duration_sec, 2),
                "wire_bytes": mimi_res.total_wire_bytes,
                "wire_bitrate_bps": mimi_res.wire_bitrate_bps,
                "encode_ms": mimi_res.encode_ms,
                "decode_ms": mimi_res.decode_ms,
                "delivered_packets": mimi_res.delivered_packets,
                "recovered_packets": mimi_res.recovered_packets,
                "effective_survival_pct": mimi_res.effective_survival_pct,
                "total_packets": mimi_res.total_packets,
                "max_toa_ms": round(max_toa, 2),
                "dwell_compliant": dwell_ok,
                "traces": [trace_to_dict(t) for t in mimi_res.traces],
            }

            # 1. Broadcast to all other peers in the room (autoplay = True)
            await ROOM_MANAGER.broadcast(
                clean_room,
                {"type": "voice_turn", "is_self": False, "autoplay": True, **common_payload},
                exclude=websocket,
            )

            # 2. Return an explicit ack to the sender so PTT does not deadlock when loopback=False
            loopback = bool(msg.get("loopback", False))
            await websocket.send_text(
                json.dumps(
                    {
                        "type": "voice_turn_ack",
                        "is_self": True,
                        "autoplay": loopback,
                        **common_payload,
                    },
                    ensure_ascii=False,
                )
            )
            logger.info(
                "WS voice_turn room=%s sender=%s wire=%dB rate=%.0fbps delivered=%d/%d loopback=%s",
                clean_room,
                turn_sender,
                mimi_res.total_wire_bytes,
                mimi_res.wire_bitrate_bps,
                mimi_res.delivered_packets,
                mimi_res.total_packets,
                loopback,
            )
    except WebSocketDisconnect:
        pass
    except Exception:
        logger.exception("Unexpected WebSocket error in room=%s sender=%s", clean_room, sender_name)
    finally:
        remaining = ROOM_MANAGER.leave(clean_room, websocket)
        logger.info("WS leave room=%s sender=%s peers=%d", clean_room, sender_name, remaining)
        if remaining > 0:
            await ROOM_MANAGER.broadcast(
                clean_room,
                {
                    "type": "system",
                    "room_id": clean_room,
                    "peer_count": remaining,
                    "timestamp_ms": int(time.time() * 1000),
                    "message": f"{sender_name} 已離開頻道（剩餘 {remaining} 個節點）",
                },
            )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host=CONFIG.host, port=CONFIG.port, reload=False)
