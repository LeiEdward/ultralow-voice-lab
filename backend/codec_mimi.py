"""Real Kyutai Mimi neural speech codec with 11-bit wire packing, in-band RVQ redundancy, and adaptive decoding."""

from __future__ import annotations

import base64
import io
import math
import struct
import threading
import time
from dataclasses import dataclass

import numpy as np
import soundfile as sf
import torch
from transformers import AutoFeatureExtractor, MimiModel

from channel_sim import (
    ChannelConfig,
    LoraPhysicsMetrics,
    SimulatedPacketTrace,
    compute_lora_physics,
    select_adaptive_rvq_layers,
    simulate_packet_channel,
)
from config import CONFIG

# 5-byte compact wire header:
#   seq (uint16), active_layers (uint8), n_frames (uint8),
#   flags (uint8: high 4 bits = redundancy_count, low 4 bits = redundancy_layers)
WIRE_HEADER_FMT = "!HBBB"
WIRE_HEADER_BYTES = struct.calcsize(WIRE_HEADER_FMT)
assert WIRE_HEADER_BYTES == CONFIG.wire_header_bytes


@dataclass
class MimiRunResult:
    label: str
    sample_rate: int
    reconstructed_audio: np.ndarray
    wire_bitrate_bps: float
    payload_bitrate_bps: float
    total_wire_bytes: int
    total_packets: int
    delivered_packets: int
    recovered_packets: int
    effective_survival_pct: float
    dropped_congestion: int
    dropped_channel: int
    encode_ms: float
    decode_ms: float
    rtf: float
    rvq_layer_histogram: dict[str, int]
    lora_physics: LoraPhysicsMetrics | None
    traces: list[SimulatedPacketTrace]


def pack_rvq_packet(
    seq: int,
    codes_slice: np.ndarray,
    bits_per_code: int = 11,
    redundancy_slices: list[np.ndarray] | None = None,
) -> bytes:
    """Bit-pack primary (active_layers, n_frames) RVQ codes plus optional coarse-layer redundancy blocks.

    Each redundancy block in `redundancy_slices` corresponds to packet `seq - 1`, `seq - 2`, ...
    and must share the same `redundancy_layers` row count. Each redundancy slice writes a 1-byte
    frame count when redundancy is active, preserving lossless decoding on variable-length trailing packets.
    """
    active_layers, n_frames = codes_slice.shape
    if active_layers <= 0 or n_frames <= 0:
        raise ValueError(f"Invalid RVQ slice shape: {codes_slice.shape}")

    red_list = redundancy_slices or []
    red_count = len(red_list)
    if red_count > 15:
        raise ValueError("redundancy_slices count exceeds 4-bit header limit")
    red_layers = int(red_list[0].shape[0]) if red_count > 0 else 0
    for r_arr in red_list:
        if r_arr.shape[0] != red_layers or r_arr.shape[1] <= 0:
            raise ValueError(f"Inconsistent redundancy slice shape: {r_arr.shape}")

    flags = ((red_count & 0x0F) << 4) | (red_layers & 0x0F)
    header = struct.pack(WIRE_HEADER_FMT, seq & 0xFFFF, active_layers, n_frames, flags)

    # If redundancy is present, prefix 1 byte per redundancy block with its exact frame count
    red_frame_counts = bytes(int(r_arr.shape[1]) & 0xFF for r_arr in red_list)

    mask = (1 << bits_per_code) - 1
    bit_acc = 0
    bit_count = 0
    payload = bytearray()

    def write_matrix(mat: np.ndarray) -> None:
        nonlocal bit_acc, bit_count
        layers, frames = mat.shape
        for f in range(frames):
            for q in range(layers):
                val = int(mat[q, f]) & mask
                bit_acc = (bit_acc << bits_per_code) | val
                bit_count += bits_per_code
                while bit_count >= 8:
                    bit_count -= 8
                    payload.append((bit_acc >> bit_count) & 0xFF)

    write_matrix(codes_slice)
    for r_arr in red_list:
        write_matrix(r_arr)

    if bit_count > 0:
        payload.append((bit_acc << (8 - bit_count)) & 0xFF)

    return header + red_frame_counts + bytes(payload)


def unpack_rvq_packet(
    packet_bytes: bytes,
    bits_per_code: int = 11,
) -> tuple[int, int, int, np.ndarray, list[np.ndarray]]:
    """Unpack wire bytes back into (seq, active_layers, n_frames, primary_codes, redundancy_slices)."""
    if len(packet_bytes) < WIRE_HEADER_BYTES:
        raise ValueError("Packet shorter than wire header")

    seq, active_layers, n_frames, flags = struct.unpack(
        WIRE_HEADER_FMT, packet_bytes[:WIRE_HEADER_BYTES]
    )
    red_count = (flags >> 4) & 0x0F
    red_layers = flags & 0x0F

    if active_layers <= 0 or n_frames <= 0:
        raise ValueError(f"Invalid unpacked dimensions: layers={active_layers}, frames={n_frames}")

    cursor = WIRE_HEADER_BYTES
    if len(packet_bytes) < cursor + red_count:
        raise ValueError("Truncated redundancy frame-count table")
    red_frame_counts = [int(packet_bytes[cursor + i]) for i in range(red_count)]
    cursor += red_count

    payload = packet_bytes[cursor:]
    total_codes = active_layers * n_frames + sum(red_layers * rf for rf in red_frame_counts)
    expected_bytes = math.ceil(total_codes * bits_per_code / 8)
    if len(payload) < expected_bytes:
        raise ValueError(
            f"Truncated payload: expected >= {expected_bytes} bytes, got {len(payload)}"
        )

    bit_acc = 0
    bit_count = 0
    byte_idx = 0
    mask = (1 << bits_per_code) - 1

    def read_matrix(layers: int, frames: int) -> np.ndarray:
        nonlocal bit_acc, bit_count, byte_idx
        mat = np.zeros((layers, frames), dtype=np.int64)
        for f in range(frames):
            for q in range(layers):
                while bit_count < bits_per_code:
                    bit_acc = (bit_acc << 8) | payload[byte_idx]
                    byte_idx += 1
                    bit_count += 8
                bit_count -= bits_per_code
                mat[q, f] = (bit_acc >> bit_count) & mask
        return mat

    primary = read_matrix(active_layers, n_frames)
    redundancies = [read_matrix(red_layers, rf) for rf in red_frame_counts]
    return seq, active_layers, n_frames, primary, redundancies


def compute_waveform_peaks(audio: np.ndarray, num_bars: int = 96) -> list[float]:
    if audio.size == 0:
        return [0.0] * num_bars
    chunks = np.array_split(np.abs(audio), num_bars)
    peaks = [float(np.max(c)) if c.size > 0 else 0.0 for c in chunks]
    max_val = max(peaks) if peaks else 1.0
    scale = max(max_val, 1e-4)
    return [round(min(p / scale, 1.0), 3) for p in peaks]


def audio_to_wav_base64(audio: np.ndarray, sample_rate: int) -> str:
    buf = io.BytesIO()
    clipped = np.clip(audio.astype(np.float32), -1.0, 1.0)
    sf.write(buf, clipped, sample_rate, format="WAV", subtype="PCM_16")
    return base64.b64encode(buf.getvalue()).decode("ascii")


class MimiCodecEngine:
    """Thread-safe wrapper around Kyutai Mimi with real bitstream simulation, in-band redundancy & adaptive RVQ."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._model: MimiModel | None = None
        self._feature_extractor: AutoFeatureExtractor | None = None
        self._device: torch.device = self._resolve_device()
        self._sample_rate: int = 24000
        self._frame_rate_hz: float = 12.5
        self._bits_per_code: int = 11

    @staticmethod
    def _resolve_device() -> torch.device:
        pref = CONFIG.mimi_device.lower()
        if pref == "cpu":
            return torch.device("cpu")
        if pref == "mps" or (pref == "auto" and torch.backends.mps.is_available()):
            return torch.device("mps")
        if pref == "cuda" or (pref == "auto" and torch.cuda.is_available()):
            return torch.device("cuda")
        return torch.device("cpu")

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @property
    def device_name(self) -> str:
        return self._device.type

    @property
    def sample_rate(self) -> int:
        return self._sample_rate

    @property
    def frame_rate_hz(self) -> float:
        return self._frame_rate_hz

    @property
    def bits_per_code(self) -> int:
        return self._bits_per_code

    def ensure_loaded(self) -> None:
        if self._model is not None:
            return
        with self._lock:
            if self._model is not None:
                return
            fe = AutoFeatureExtractor.from_pretrained(CONFIG.mimi_model_id)
            model = MimiModel.from_pretrained(CONFIG.mimi_model_id)
            model.eval()
            model.to(self._device)

            self._sample_rate = int(getattr(model.config, "sampling_rate", 24000))
            self._frame_rate_hz = float(getattr(model.config, "frame_rate", 12.5))
            codebook_size = int(getattr(model.config, "codebook_size", 2048))
            self._bits_per_code = int(math.ceil(math.log2(codebook_size)))

            warmup = np.zeros(int(self._sample_rate * 0.4), dtype=np.float32)
            inputs = fe(raw_audio=warmup, sampling_rate=self._sample_rate, return_tensors="pt")
            with torch.no_grad():
                enc = model.encode(inputs["input_values"].to(self._device), num_quantizers=8)
                _ = model.decode(enc.audio_codes)
            if self._device.type == "mps":
                torch.mps.synchronize()

            self._feature_extractor = fe
            self._model = model

    def _decode_segment_runs(
        self,
        frame_codes: list[np.ndarray | None],
        frame_layers: list[int],
        frame_lost_streak: list[int],
        target_samples: int,
    ) -> np.ndarray:
        """Decode variable-K RVQ frame runs with real overlap-add crossfade and exponential PLC decay."""
        assert self._model is not None
        total_frames = len(frame_codes)
        samples_per_frame = int(round(self._sample_rate / self._frame_rate_hz))
        out = np.zeros(total_frames * samples_per_frame, dtype=np.float32)
        crossfade_samples = min(int(self._sample_rate * 0.012), samples_per_frame // 4)
        gain_ramp = min(int(self._sample_rate * 0.008), samples_per_frame // 4)
        context_frames = 2

        idx = 0
        while idx < total_frames:
            k = frame_layers[idx]
            if k <= 0 or frame_codes[idx] is None:
                idx += 1
                continue

            end_idx = idx + 1
            while end_idx < total_frames and frame_layers[end_idx] == k and frame_codes[end_idx] is not None:
                end_idx += 1

            prefix_rev: list[np.ndarray] = []
            for p_idx in range(idx - 1, max(-1, idx - context_frames - 1), -1):
                prev_code = frame_codes[p_idx]
                if prev_code is None or prev_code.shape[0] < k:
                    break
                prefix_rev.append(prev_code[:k])
            prefix_list = list(reversed(prefix_rev))
            prefix_len = len(prefix_list)

            run_frames = prefix_list + [frame_codes[j][:k] for j in range(idx, end_idx)]  # type: ignore[index]
            run_matrix = np.stack(run_frames, axis=1)
            codes_tensor = torch.from_numpy(run_matrix).unsqueeze(0).to(self._device)

            with torch.no_grad():
                decoded = self._model.decode(codes_tensor).audio_values.squeeze(0).squeeze(0)
            if self._device.type == "mps":
                torch.mps.synchronize()
            full_seg = decoded.detach().cpu().numpy().astype(np.float32)

            trim_start = prefix_len * samples_per_frame
            expected_len = (end_idx - idx) * samples_per_frame
            seg_audio = full_seg[trim_start:]
            if len(seg_audio) < expected_len:
                seg_audio = np.pad(seg_audio, (0, expected_len - len(seg_audio)))
            else:
                seg_audio = seg_audio[:expected_len].copy()

            prev_gain = 1.0 if idx == 0 else (0.65 ** min(frame_lost_streak[idx - 1], 8) if frame_lost_streak[idx - 1] > 0 else 1.0)
            for local_f in range(end_idx - idx):
                streak = frame_lost_streak[idx + local_f]
                target_gain = (0.65 ** min(streak, 8)) if streak > 0 else 1.0
                f_start = local_f * samples_per_frame
                f_end = f_start + samples_per_frame
                if abs(target_gain - prev_gain) > 1e-4:
                    seg_audio[f_start : f_start + gain_ramp] *= np.linspace(
                        prev_gain, target_gain, gain_ramp, dtype=np.float32
                    )
                    seg_audio[f_start + gain_ramp : f_end] *= target_gain
                elif target_gain < 0.999:
                    seg_audio[f_start:f_end] *= target_gain
                prev_gain = target_gain

            dest_start = idx * samples_per_frame
            dest_end = dest_start + expected_len

            has_prev_audio = idx > 0 and frame_layers[idx - 1] > 0
            if has_prev_audio and crossfade_samples > 0 and dest_start >= crossfade_samples:
                if prefix_len > 0 and trim_start >= crossfade_samples:
                    overlap_in = full_seg[trim_start - crossfade_samples : trim_start]
                    fade_in = np.linspace(0.0, 1.0, crossfade_samples, dtype=np.float32)
                    fade_out = 1.0 - fade_in
                    out[dest_start - crossfade_samples : dest_start] = (
                        out[dest_start - crossfade_samples : dest_start] * fade_out
                        + overlap_in * fade_in
                    )
                else:
                    out[dest_start - crossfade_samples : dest_start] *= np.linspace(
                        1.0, 0.0, crossfade_samples, dtype=np.float32
                    )
                    seg_audio[:crossfade_samples] *= np.linspace(
                        0.0, 1.0, crossfade_samples, dtype=np.float32
                    )

            out[dest_start:dest_end] = seg_audio
            idx = end_idx

        if len(out) < target_samples:
            out = np.pad(out, (0, target_samples - len(out)))
        return out[:target_samples]

    def run_through_channel(
        self,
        audio: np.ndarray,
        config: ChannelConfig,
    ) -> MimiRunResult:
        """Encode audio with Mimi, pack real 11-bit packets + in-band redundancy, simulate, unpack & decode."""
        self.ensure_loaded()
        assert self._model is not None and self._feature_extractor is not None

        duration_sec = max(len(audio) / self._sample_rate, 0.08)
        frames_per_pkt = max(1, min(config.frames_per_packet, 16))
        red_depth = max(0, min(config.redundancy_depth, 2))
        red_layers = max(1, min(config.redundancy_layers, 4))
        max_layers = 8

        with self._lock:
            t_enc_start = time.perf_counter()
            inputs = self._feature_extractor(
                raw_audio=audio,
                sampling_rate=self._sample_rate,
                return_tensors="pt",
            )
            with torch.no_grad():
                enc_out = self._model.encode(
                    inputs["input_values"].to(self._device),
                    num_quantizers=max_layers,
                )
            if self._device.type == "mps":
                torch.mps.synchronize()
            encode_ms = (time.perf_counter() - t_enc_start) * 1000.0
            full_codes = enc_out.audio_codes.squeeze(0).detach().cpu().numpy().astype(np.int64)

        total_frames = int(full_codes.shape[1])
        if total_frames <= 0:
            raise ValueError("音訊過短，無法產生有效的語音幀")

        n_packets = max(math.ceil(total_frames / frames_per_pkt), 1)
        frame_duration_ms = 1000.0 / self._frame_rate_hz

        wire_packets: list[bytes] = []
        primary_slices_history: list[np.ndarray] = []
        sim_input: list[dict] = []
        rvq_hist: dict[str, int] = {}

        for seq in range(n_packets):
            f_start = seq * frames_per_pkt
            f_end = min(f_start + frames_per_pkt, total_frames)
            active_k, inst_snr_db = select_adaptive_rvq_layers(
                config=config,
                packet_index=seq,
                total_packets=n_packets,
                bits_per_code=self._bits_per_code,
                frame_rate_hz=self._frame_rate_hz,
            )
            codes_slice = full_codes[:active_k, f_start:f_end]

            # Piggyback coarse 4-layer RVQ tokens from previous packets inside this real wire packet
            red_slices: list[np.ndarray] = []
            for d in range(1, red_depth + 1):
                prev_idx = seq - d
                if prev_idx >= 0:
                    prev_full = primary_slices_history[prev_idx]
                    k_copy = min(red_layers, prev_full.shape[0])
                    red_slices.append(prev_full[:k_copy, :])

            pkt_bytes = pack_rvq_packet(
                seq=seq,
                codes_slice=codes_slice,
                bits_per_code=self._bits_per_code,
                redundancy_slices=red_slices,
            )
            wire_packets.append(pkt_bytes)
            primary_slices_history.append(codes_slice)

            rvq_key = f"{active_k}L"
            rvq_hist[rvq_key] = rvq_hist.get(rvq_key, 0) + 1

            sim_input.append(
                {
                    "seq": seq,
                    "t_send_ms": f_start * frame_duration_ms,
                    "payload_bytes": len(pkt_bytes) - WIRE_HEADER_BYTES,
                    "wire_bytes": len(pkt_bytes),
                    "rvq_layers": active_k,
                    "simulated_snr_db": inst_snr_db,
                }
            )

        traces = simulate_packet_channel(sim_input, config)

        # Receiver Pass 1: unpack ONLY physically delivered packets (primary + piggybacked backups)
        pkt_recovered_codes: dict[int, tuple[int, np.ndarray]] = {}
        redundancy_bank: dict[int, tuple[int, np.ndarray]] = {}
        delivered = 0
        dropped_cong = 0
        dropped_chan = 0

        for trace in traces:
            seq = trace.seq
            if trace.status == "delivered":
                delivered += 1
                _rx_seq, rx_k, _rx_nf, primary_codes, red_list = unpack_rvq_packet(
                    wire_packets[seq], bits_per_code=self._bits_per_code
                )
                pkt_recovered_codes[seq] = (rx_k, primary_codes)
                for offset_idx, r_codes in enumerate(red_list):
                    target_seq = seq - (offset_idx + 1)
                    if target_seq >= 0 and target_seq not in redundancy_bank:
                        redundancy_bank[target_seq] = (int(r_codes.shape[0]), r_codes)
            elif trace.status == "dropped_congestion":
                dropped_cong += 1
            else:
                dropped_chan += 1

        # Receiver Pass 2: fill dropped packets from surviving in-band redundancy backups
        recovered_count = 0
        for trace in traces:
            seq = trace.seq
            if trace.status != "delivered" and seq in redundancy_bank:
                pkt_recovered_codes[seq] = redundancy_bank[seq]
                trace.recovered_by_redundancy = True
                recovered_count += 1

        # Assemble frame-level token stream; apply exponential-decay PLC when unrecoverable
        rx_frame_codes: list[np.ndarray | None] = [None] * total_frames
        rx_frame_layers: list[int] = [0] * total_frames
        rx_frame_lost_streak: list[int] = [0] * total_frames

        last_valid_frame: np.ndarray | None = None
        last_valid_k = 0
        lost_streak = 0

        for trace in traces:
            seq = trace.seq
            f_start = seq * frames_per_pkt
            f_end = min(f_start + frames_per_pkt, total_frames)

            if seq in pkt_recovered_codes:
                lost_streak = 0
                rx_k, codes_mat = pkt_recovered_codes[seq]
                for local_f in range(min(codes_mat.shape[1], f_end - f_start)):
                    frame_vec = codes_mat[:, local_f]
                    rx_frame_codes[f_start + local_f] = frame_vec
                    rx_frame_layers[f_start + local_f] = rx_k
                    rx_frame_lost_streak[f_start + local_f] = 0
                    last_valid_frame = frame_vec
                    last_valid_k = rx_k
            else:
                if last_valid_frame is not None and last_valid_k > 0:
                    plc_k = min(last_valid_k, 4)
                    plc_vec = last_valid_frame[:plc_k].copy()
                    for f_idx in range(f_start, f_end):
                        lost_streak += 1
                        rx_frame_codes[f_idx] = plc_vec
                        rx_frame_layers[f_idx] = plc_k
                        rx_frame_lost_streak[f_idx] = lost_streak

        with self._lock:
            t_dec_start = time.perf_counter()
            reconstructed = self._decode_segment_runs(
                frame_codes=rx_frame_codes,
                frame_layers=rx_frame_layers,
                frame_lost_streak=rx_frame_lost_streak,
                target_samples=len(audio),
            )
            decode_ms = (time.perf_counter() - t_dec_start) * 1000.0

        total_wire_bytes = sum(len(p) for p in wire_packets)
        total_payload_bytes = sum(len(p) - WIRE_HEADER_BYTES for p in wire_packets)
        wire_bitrate_bps = (total_wire_bytes * 8.0) / duration_sec
        payload_bitrate_bps = (total_payload_bytes * 8.0) / duration_sec
        rtf = (encode_ms + decode_ms) / (duration_sec * 1000.0)
        effective_survival_pct = ((delivered + recovered_count) / max(n_packets, 1)) * 100.0

        lora_phys: LoraPhysicsMetrics | None = None
        if config.lora_enabled and wire_packets:
            max_wire_bytes = max(len(p) for p in wire_packets)
            lora_phys = compute_lora_physics(
                sf=config.lora_sf,
                bw_hz=config.lora_bw_hz,
                cr_denom=config.lora_cr_denom,
                payload_bytes=max_wire_bytes,
            )

        red_tag = f" ＋ {red_depth}x 帶內語意冗餘" if red_depth > 0 else ""
        mode_tag = f"動態 RVQ (上限 {config.rvq_layers}L){red_tag}" if config.adaptive_rvq else f"固定 {config.rvq_layers}L{red_tag}"
        label = f"AI 端側語音引擎（Kyutai Mimi · {mode_tag}）"

        return MimiRunResult(
            label=label,
            sample_rate=self._sample_rate,
            reconstructed_audio=reconstructed,
            wire_bitrate_bps=round(wire_bitrate_bps, 1),
            payload_bitrate_bps=round(payload_bitrate_bps, 1),
            total_wire_bytes=total_wire_bytes,
            total_packets=n_packets,
            delivered_packets=delivered,
            recovered_packets=recovered_count,
            effective_survival_pct=round(effective_survival_pct, 1),
            dropped_congestion=dropped_cong,
            dropped_channel=dropped_chan,
            encode_ms=round(encode_ms, 1),
            decode_ms=round(decode_ms, 1),
            rtf=round(rtf, 3),
            rvq_layer_histogram=rvq_hist,
            lora_physics=lora_phys,
            traces=traces,
        )


MIMI_ENGINE = MimiCodecEngine()
