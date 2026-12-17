"""Baseline VoIP engines (Opus 16 kbps & G.711 mu-law 64 kbps) through the same physical channel."""

from __future__ import annotations

import math
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import soundfile as sf

from channel_sim import ChannelConfig, SimulatedPacketTrace, simulate_packet_channel
from config import CONFIG

BaselineCodecType = Literal["opus_16k", "g711_64k"]


@dataclass
class BaselineRunResult:
    codec: BaselineCodecType
    codec_label: str
    sample_rate: int
    reconstructed_audio: np.ndarray
    wire_bitrate_bps: float
    payload_bitrate_bps: float
    total_packets: int
    delivered_packets: int
    dropped_congestion: int
    dropped_channel: int
    total_wire_bytes: int
    traces: list[SimulatedPacketTrace]


def decode_audio_to_mono_float32(raw_bytes: bytes, target_sr: int, max_duration_sec: float) -> np.ndarray:
    """Decode arbitrary browser/upload audio (WAV/WebM/MP3/M4A) into mono float32 PCM via ffmpeg."""
    with tempfile.NamedTemporaryFile(suffix=".input", delete=True) as in_tmp:
        in_tmp.write(raw_bytes)
        in_tmp.flush()

        cmd = [
            CONFIG.ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            in_tmp.name,
            "-t",
            str(max_duration_sec),
            "-ac",
            "1",
            "-ar",
            str(target_sr),
            "-f",
            "f32le",
            "pipe:1",
        ]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                check=False,
                timeout=CONFIG.subprocess_timeout_sec,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("音訊解碼逾時，請確認檔案未損毀") from exc

        if proc.returncode != 0 or not proc.stdout:
            err = proc.stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"ffmpeg 解碼音訊失敗：{err or '無輸出音訊資料'}")

        audio = np.frombuffer(proc.stdout, dtype=np.float32).copy()
        if audio.size == 0:
            raise RuntimeError("輸入音訊長度為 0")
        peak = float(np.max(np.abs(audio)))
        if peak > 1.0:
            audio /= peak
        return audio


def _transcode_via_ffmpeg(audio: np.ndarray, sample_rate: int, codec: BaselineCodecType) -> np.ndarray:
    """Transcode audio through libopus 16 kbps or G.711 mu-law 64 kbps."""
    with tempfile.TemporaryDirectory() as tmpdir:
        in_wav = Path(tmpdir) / "in.wav"
        out_wav = Path(tmpdir) / "out.wav"
        sf.write(in_wav, audio, sample_rate, subtype="PCM_16")

        if codec == "opus_16k":
            encoded = Path(tmpdir) / "encoded.ogg"
            enc_cmd = [
                CONFIG.ffmpeg_bin,
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(in_wav),
                "-c:a",
                "libopus",
                "-b:a",
                "16k",
                "-vbr",
                "off",
                "-frame_duration",
                "20",
                "-application",
                "voip",
                str(encoded),
            ]
        else:
            encoded = Path(tmpdir) / "encoded.wav"
            enc_cmd = [
                CONFIG.ffmpeg_bin,
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(in_wav),
                "-ar",
                "8000",
                "-ac",
                "1",
                "-c:a",
                "pcm_mulaw",
                str(encoded),
            ]

        try:
            r1 = subprocess.run(
                enc_cmd,
                capture_output=True,
                check=False,
                timeout=CONFIG.subprocess_timeout_sec,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"ffmpeg {codec} 編碼逾時") from exc

        if r1.returncode != 0:
            raise RuntimeError(f"ffmpeg {codec} 編碼失敗：{r1.stderr.decode('utf-8', errors='replace')}")

        dec_cmd = [
            CONFIG.ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(encoded),
            "-ac",
            "1",
            "-ar",
            str(sample_rate),
            str(out_wav),
        ]
        try:
            r2 = subprocess.run(
                dec_cmd,
                capture_output=True,
                check=False,
                timeout=CONFIG.subprocess_timeout_sec,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"ffmpeg {codec} 解碼逾時") from exc

        if r2.returncode != 0:
            raise RuntimeError(f"ffmpeg {codec} 解碼失敗：{r2.stderr.decode('utf-8', errors='replace')}")

        decoded, _ = sf.read(out_wav, dtype="float32")
        if decoded.ndim > 1:
            decoded = decoded[:, 0]
        if len(decoded) < len(audio):
            decoded = np.pad(decoded, (0, len(audio) - len(decoded)))
        else:
            decoded = decoded[: len(audio)]
        return decoded


def run_baseline_voip(
    audio: np.ndarray,
    sample_rate: int,
    config: ChannelConfig,
    codec: BaselineCodecType = "opus_16k",
) -> BaselineRunResult:
    """Simulate real 20 ms VoIP framing (Opus 16k or G.711 64k) over the exact same channel."""
    transcoded = _transcode_via_ffmpeg(audio, sample_rate, codec)

    frame_ms = 20.0
    frame_samples = int(round(sample_rate * frame_ms / 1000.0))
    n_packets = max(math.ceil(len(transcoded) / frame_samples), 1)

    if codec == "opus_16k":
        payload_bytes = 40
        header_bytes = 40
        label = "傳統網路通話（Opus 16 kbps / 20 ms VoIP 封包）"
    else:
        payload_bytes = 160
        header_bytes = 40
        label = "傳統電信語音（G.711 64 kbps / 20 ms PCM）"

    wire_bytes = payload_bytes + header_bytes
    packets = [
        {
            "seq": i,
            "t_send_ms": i * frame_ms,
            "payload_bytes": payload_bytes,
            "wire_bytes": wire_bytes,
            "rvq_layers": 0,
            "simulated_snr_db": 0.0,
        }
        for i in range(n_packets)
    ]

    traces = simulate_packet_channel(packets, config)

    reconstructed = np.zeros_like(transcoded)
    ramp = min(int(sample_rate * 0.002), frame_samples // 4)
    delivered = 0
    dropped_cong = 0
    dropped_chan = 0

    for trace in traces:
        start = trace.seq * frame_samples
        end = min(start + frame_samples, len(transcoded))
        if start >= len(transcoded):
            break

        if trace.status == "delivered":
            delivered += 1
            seg = transcoded[start:end].copy()
            if trace.seq > 0 and traces[trace.seq - 1].status != "delivered" and len(seg) > ramp:
                seg[:ramp] *= np.linspace(0.0, 1.0, ramp, dtype=np.float32)
            if trace.seq + 1 < len(traces) and traces[trace.seq + 1].status != "delivered" and len(seg) > ramp:
                seg[-ramp:] *= np.linspace(1.0, 0.0, ramp, dtype=np.float32)
            reconstructed[start:end] = seg
        elif trace.status == "dropped_congestion":
            dropped_cong += 1
        else:
            dropped_chan += 1

    duration_sec = max(len(audio) / sample_rate, 0.02)
    total_wire_bytes = n_packets * wire_bytes
    wire_bitrate_bps = (total_wire_bytes * 8.0) / duration_sec
    payload_bitrate_bps = (n_packets * payload_bytes * 8.0) / duration_sec

    return BaselineRunResult(
        codec=codec,
        codec_label=label,
        sample_rate=sample_rate,
        reconstructed_audio=reconstructed,
        wire_bitrate_bps=round(wire_bitrate_bps, 1),
        payload_bitrate_bps=round(payload_bitrate_bps, 1),
        total_packets=n_packets,
        delivered_packets=delivered,
        dropped_congestion=dropped_cong,
        dropped_channel=dropped_chan,
        total_wire_bytes=total_wire_bytes,
        traces=traces,
    )
