"""Single source of truth for runtime configuration (zero hardcode)."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass

# Avoid hf_xet stalling on Hugging Face Hub CDN downloads
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")


@dataclass(frozen=True)
class AppConfig:
    host: str
    port: int
    mimi_model_id: str
    mimi_device: str
    max_audio_duration_sec: float
    min_audio_duration_sec: float
    max_upload_bytes: int
    max_ws_message_bytes: int
    subprocess_timeout_sec: float
    ffmpeg_bin: str
    say_bin: str | None
    tts_voice: str
    cors_origins: list[str]
    # Protocol constants
    wire_header_bytes: int
    g711_reference_bps: float
    sx1262_max_phy_payload_bytes: int
    # Taiwan NCC LP0002 section 5.8.1.5 parameters (920-925 MHz ISM)
    lp0002_band_start_mhz: float
    lp0002_band_end_mhz: float
    lp0002_min_fhss_channels: int
    lp0002_max_dwell_ms: float
    lp0002_dts_min_bw_hz: float


def load_config() -> AppConfig:
    cors_raw = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173",
    )
    cors_origins = [origin.strip() for origin in cors_raw.split(",") if origin.strip()]
    ffmpeg_bin = os.getenv("FFMPEG_BIN") or shutil.which("ffmpeg") or "ffmpeg"
    say_bin = os.getenv("SAY_BIN") or shutil.which("say")

    return AppConfig(
        host=os.getenv("BACKEND_HOST", "0.0.0.0"),
        port=int(os.getenv("BACKEND_PORT", "8765")),
        mimi_model_id=os.getenv("MIMI_MODEL_ID", "kyutai/mimi"),
        mimi_device=os.getenv("MIMI_DEVICE", "auto"),
        max_audio_duration_sec=float(os.getenv("MAX_AUDIO_DURATION_SEC", "25.0")),
        min_audio_duration_sec=float(os.getenv("MIN_AUDIO_DURATION_SEC", "0.25")),
        max_upload_bytes=int(os.getenv("MAX_UPLOAD_BYTES", str(15 * 1024 * 1024))),
        max_ws_message_bytes=int(os.getenv("MAX_WS_MESSAGE_BYTES", str(8 * 1024 * 1024))),
        subprocess_timeout_sec=float(os.getenv("SUBPROCESS_TIMEOUT_SEC", "30.0")),
        ffmpeg_bin=ffmpeg_bin,
        say_bin=say_bin,
        tts_voice=os.getenv("TTS_VOICE", "Meijia"),
        cors_origins=cors_origins,
        wire_header_bytes=5,
        g711_reference_bps=64_000.0,
        sx1262_max_phy_payload_bytes=255,
        lp0002_band_start_mhz=float(os.getenv("LP0002_BAND_START_MHZ", "920.5")),
        lp0002_band_end_mhz=float(os.getenv("LP0002_BAND_END_MHZ", "924.5")),
        lp0002_min_fhss_channels=int(os.getenv("LP0002_MIN_FHSS_CHANNELS", "10")),
        lp0002_max_dwell_ms=float(os.getenv("LP0002_MAX_DWELL_MS", "400.0")),
        lp0002_dts_min_bw_hz=float(os.getenv("LP0002_DTS_MIN_BW_HZ", "500000.0")),
    )


CONFIG = load_config()
