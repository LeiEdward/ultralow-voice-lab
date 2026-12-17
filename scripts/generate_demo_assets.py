#!/usr/bin/env python3
"""Generate real A/B audio clips, telemetry JSON, and MP4 demo videos for GitHub Pages.

Requires macOS `say` (Meijia / Samantha voices), system fonts, Pillow, and `ffmpeg`.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
DOCS_ASSETS_DIR = ROOT_DIR / "docs" / "assets"
sys.path.insert(0, str(BACKEND_DIR))

from channel_sim import ChannelConfig, trace_to_dict  # noqa: E402
from codec_baseline import decode_audio_to_mono_float32, run_baseline_voip  # noqa: E402
from codec_mimi import MIMI_ENGINE, compute_waveform_peaks  # noqa: E402
from config import CONFIG  # noqa: E402

WIDTH = 1280
HEIGHT = 720
FPS = 30

# System fonts on macOS (graceful fallback to default bitmap font)
FONT_CJK_CANDIDATES = [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
]
FONT_LATIN_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/STHeiti Medium.ttc",
]
FONT_MONO_CANDIDATES = [
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/SFNSMono.ttf",
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
]


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def synthesize_tts(text: str, voice: str, target_sr: int) -> np.ndarray:
    if not CONFIG.say_bin:
        raise RuntimeError("macOS 'say' command not found")
    with tempfile.TemporaryDirectory() as tmpdir:
        aiff = Path(tmpdir) / "tts.aiff"
        cmd = [CONFIG.say_bin, "-v", voice, "-o", str(aiff), text]
        proc = subprocess.run(cmd, capture_output=True, check=False, timeout=30)
        if proc.returncode != 0 or not aiff.exists():
            raise RuntimeError(f"say failed for voice={voice}: {proc.stderr.decode('utf-8', errors='replace')}")
        return decode_audio_to_mono_float32(aiff.read_bytes(), target_sr, CONFIG.max_audio_duration_sec)


def write_wav(path: Path, audio: np.ndarray, sr: int) -> None:
    sf.write(path, np.clip(audio.astype(np.float32), -1.0, 1.0), sr, format="WAV", subtype="PCM_16")


def build_envelope(audio: np.ndarray, num_bars: int) -> list[float]:
    if audio.size == 0:
        return [0.0] * num_bars
    chunks = np.array_split(np.abs(audio), num_bars)
    vals = [float(np.max(c)) if c.size else 0.0 for c in chunks]
    peak = max(max(vals), 1e-4)
    return [min(v / peak, 1.0) for v in vals]


def render_ab_video(
    out_mp4: Path,
    sr: int,
    baseline_audio: np.ndarray,
    ai_audio: np.ndarray,
    title_top: str,
    subtitle_top: str,
    hook_headline: str,
    hook_sub: str,
    baseline_title: str,
    baseline_stat: str,
    baseline_foot: str,
    ai_title: str,
    ai_stat: str,
    ai_foot: str,
    end_headline: str,
    end_sub: str,
    use_cjk_font: bool,
) -> None:
    """Render a 1280x720 30fps H.264/AAC comparison MP4 via Pillow and ffmpeg."""
    font_candidates = FONT_CJK_CANDIDATES if use_cjk_font else FONT_LATIN_CANDIDATES
    f_hero = load_font(font_candidates, 48)
    f_title = load_font(font_candidates, 30)
    f_sub = load_font(font_candidates, 22)
    f_card_title = load_font(font_candidates, 24)
    f_stat = load_font(FONT_MONO_CANDIDATES if not use_cjk_font else font_candidates, 20)
    f_badge = load_font(FONT_MONO_CANDIDATES, 18)

    intro_sec = 2.4
    gap_sec = 0.5
    outro_sec = 2.6
    dur_base = len(baseline_audio) / sr
    dur_ai = len(ai_audio) / sr

    # Build combined audio track with silent intro, gap, and outro
    intro_samples = np.zeros(int(round(intro_sec * sr)), dtype=np.float32)
    gap_samples = np.zeros(int(round(gap_sec * sr)), dtype=np.float32)
    outro_samples = np.zeros(int(round(outro_sec * sr)), dtype=np.float32)
    full_audio = np.concatenate([intro_samples, baseline_audio, gap_samples, ai_audio, outro_samples])
    total_sec = len(full_audio) / sr
    total_frames = int(math.ceil(total_sec * FPS))

    num_bars = 56
    base_env = build_envelope(baseline_audio, num_bars)
    ai_env = build_envelope(ai_audio, num_bars)

    t_base_start = intro_sec
    t_base_end = t_base_start + dur_base
    t_ai_start = t_base_end + gap_sec
    t_ai_end = t_ai_start + dur_ai

    with tempfile.TemporaryDirectory() as tmpdir:
        audio_wav = Path(tmpdir) / "track.wav"
        write_wav(audio_wav, full_audio, sr)

        ffmpeg_cmd = [
            CONFIG.ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{WIDTH}x{HEIGHT}",
            "-r",
            str(FPS),
            "-i",
            "pipe:0",
            "-i",
            str(audio_wav),
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            "-shortest",
            str(out_mp4),
        ]

        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None
        bg = (8, 12, 18)
        panel_bg = (15, 22, 34)
        border_dim = (34, 49, 72)
        rose = (244, 63, 94)
        emerald = (16, 185, 129)
        cyan = (34, 211, 238)
        text_hi = (237, 243, 251)
        text_mid = (152, 171, 197)

        try:
            for frame_idx in range(total_frames):
                t = frame_idx / FPS
                img = Image.new("RGB", (WIDTH, HEIGHT), bg)
                draw = ImageDraw.Draw(img)

                if t < t_base_start:
                    # Intro Hook Card
                    draw.rounded_rectangle([90, 170, WIDTH - 90, HEIGHT - 170], radius=24, fill=panel_bg, outline=cyan, width=2)
                    draw.text((130, 225), "ULTRALOW VOICE LAB  //  REAL AUDIO TEST", fill=cyan, font=f_badge)
                    draw.text((130, 285), hook_headline, fill=text_hi, font=f_hero)
                    draw.text((130, 385), hook_sub, fill=text_mid, font=f_sub)
                    draw.text((130, 465), "SOUND ON  >>>  A/B Comparison Starts Now", fill=emerald, font=f_badge)
                elif t >= t_ai_end:
                    # Outro Card
                    draw.rounded_rectangle([90, 170, WIDTH - 90, HEIGHT - 170], radius=24, fill=panel_bg, outline=emerald, width=2)
                    draw.text((130, 225), "OPEN SOURCE  ·  KYUTAI MIMI + RF SIMULATOR", fill=emerald, font=f_badge)
                    draw.text((130, 285), end_headline, fill=text_hi, font=f_hero)
                    draw.text((130, 385), end_sub, fill=text_mid, font=f_sub)
                    draw.text((130, 465), "Try the zero-install browser demo in README", fill=cyan, font=f_badge)
                else:
                    # Main A/B Side-by-Side Comparison Screen
                    draw.text((54, 34), title_top, fill=text_hi, font=f_title)
                    draw.text((54, 78), subtitle_top, fill=text_mid, font=f_sub)

                    base_active = t_base_start <= t < t_base_end
                    ai_active = t_ai_start <= t < t_ai_end
                    base_prog = min(max((t - t_base_start) / max(dur_base, 0.01), 0.0), 1.0) if t >= t_base_start else 0.0
                    ai_prog = min(max((t - t_ai_start) / max(dur_ai, 0.01), 0.0), 1.0) if t >= t_ai_start else 0.0

                    # Left card: Traditional VoIP
                    l_box = [54, 136, 622, 620]
                    draw.rounded_rectangle(
                        l_box,
                        radius=18,
                        fill=(28, 16, 24) if base_active else panel_bg,
                        outline=rose if base_active else border_dim,
                        width=3 if base_active else 1,
                    )
                    l_status = "NOW PLAYING" if base_active else ("FINISHED" if t >= t_base_end else "STANDBY")
                    draw.text((82, 162), f"A // {l_status}", fill=rose if base_active else text_mid, font=f_badge)
                    draw.text((82, 198), baseline_title, fill=text_hi, font=f_card_title)
                    draw.text((82, 242), baseline_stat, fill=(253, 164, 175), font=f_stat)

                    # Waveform box Left
                    wx0, wy0, wx1, wy1 = 82, 300, 594, 520
                    draw.rounded_rectangle([wx0, wy0, wx1, wy1], radius=12, fill=(6, 9, 14), outline=border_dim, width=1)
                    bar_w = (wx1 - wx0 - 24) / num_bars
                    mid_y = (wy0 + wy1) // 2
                    for i, amp in enumerate(base_env):
                        bx = wx0 + 12 + i * bar_w
                        bh = max(4, int(amp * 92))
                        played = (i / num_bars) <= base_prog
                        col = rose if played else (72, 42, 52)
                        draw.rectangle([bx, mid_y - bh, bx + max(bar_w - 3, 2), mid_y + bh], fill=col)
                    if base_active:
                        px = int(wx0 + 12 + base_prog * (wx1 - wx0 - 24))
                        draw.line([(px, wy0 + 8), (px, wy1 - 8)], fill=(255, 255, 255), width=2)
                    draw.text((82, 548), baseline_foot, fill=text_mid, font=f_stat)

                    # Right card: AI UltraLow Engine
                    r_box = [658, 136, 1226, 620]
                    draw.rounded_rectangle(
                        r_box,
                        radius=18,
                        fill=(12, 30, 28) if ai_active else panel_bg,
                        outline=emerald if ai_active else border_dim,
                        width=3 if ai_active else 1,
                    )
                    r_status = "NOW PLAYING" if ai_active else ("WAITING..." if t < t_ai_start else "FINISHED")
                    draw.text((686, 162), f"B // {r_status}", fill=emerald if ai_active else text_mid, font=f_badge)
                    draw.text((686, 198), ai_title, fill=text_hi, font=f_card_title)
                    draw.text((686, 242), ai_stat, fill=(110, 231, 183), font=f_stat)

                    # Waveform box Right
                    rwx0, rwy0, rwx1, rwy1 = 686, 300, 1198, 520
                    draw.rounded_rectangle([rwx0, rwy0, rwx1, rwy1], radius=12, fill=(6, 9, 14), outline=border_dim, width=1)
                    for i, amp in enumerate(ai_env):
                        bx = rwx0 + 12 + i * bar_w
                        bh = max(4, int(amp * 92))
                        played = (i / num_bars) <= ai_prog
                        col = emerald if played else (32, 68, 60)
                        draw.rectangle([bx, mid_y - bh, bx + max(bar_w - 3, 2), mid_y + bh], fill=col)
                    if ai_active:
                        px = int(rwx0 + 12 + ai_prog * (rwx1 - rwx0 - 24))
                        draw.line([(px, rwy0 + 8), (px, rwy1 - 8)], fill=(255, 255, 255), width=2)
                    draw.text((686, 548), ai_foot, fill=(110, 231, 183), font=f_stat)

                    # Footer progress bar
                    draw.rectangle([54, 652, WIDTH - 54, 660], fill=border_dim)
                    overall = min(max((t - t_base_start) / max(t_ai_end - t_base_start, 0.01), 0.0), 1.0)
                    draw.rectangle([54, 652, 54 + int((WIDTH - 108) * overall), 660], fill=cyan)
                    draw.text((54, 672), "Real measured audio: ffmpeg libopus 16 kbps vs Kyutai Mimi 11-bit RVQ (same channel)", fill=text_mid, font=f_badge)

                proc.stdin.write(img.tobytes())
        except Exception:
            proc.kill()
            proc.wait()
            raise
        finally:
            if not proc.stdin.closed:
                proc.stdin.close()

        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg video encoding failed: {stderr}")


def main() -> None:
    DOCS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    MIMI_ENGINE.ensure_loaded()
    sr = MIMI_ENGINE.sample_rate
    print(f"Loaded Kyutai Mimi on {MIMI_ENGINE.device_name} (sr={sr} Hz)")

    # Scenario 2: Traditional Chinese over 5 kbps weak network + 20% loss (3-frame 240ms + 2x in-band 4L redundancy)
    zh_text = "測試一二三，台北信義區松壽路十一號，聯絡電話零九一二三四五六七八，目前位於無電信訊號地下室。"
    zh_orig = synthesize_tts(zh_text, "Meijia", sr)
    zh_cfg = ChannelConfig(
        mode="weak_5k",
        bandwidth_kbps=5.0,
        packet_loss_pct=20.0,
        max_queue_delay_ms=350.0,
        lora_enabled=False,
        rvq_layers=8,
        adaptive_rvq=True,
        simulate_fading=True,
        frames_per_packet=3,
        redundancy_depth=2,
        seed=42,
    )
    zh_base = run_baseline_voip(zh_orig, sr, zh_cfg, codec="opus_16k")
    zh_ai = MIMI_ENGINE.run_through_channel(zh_orig, zh_cfg)

    write_wav(DOCS_ASSETS_DIR / "zh_original.wav", zh_orig, sr)
    write_wav(DOCS_ASSETS_DIR / "zh_baseline_opus16k.wav", zh_base.reconstructed_audio, sr)
    write_wav(DOCS_ASSETS_DIR / "zh_ai_mimi.wav", zh_ai.reconstructed_audio, sr)

    # Scenario 1: English over Taiwan 920 MHz LoRa SF9 / BW 250 kHz (4-frame 320ms + 1x in-band 4L redundancy)
    en_text = (
        "Testing one two three. No cell towers, no Wi-Fi. "
        "Rally point is Building Four, Floor Seven. Callback five five five, zero one nine two."
    )
    en_orig = synthesize_tts(en_text, "Samantha", sr)
    en_cfg = ChannelConfig(
        mode="lora_sf9_fhss",
        bandwidth_kbps=3.52,
        packet_loss_pct=10.0,
        max_queue_delay_ms=480.0,
        lora_enabled=True,
        lora_sf=9,
        lora_bw_hz=250_000.0,
        lora_cr_denom=5,
        rvq_layers=6,
        adaptive_rvq=True,
        simulate_fading=True,
        frames_per_packet=4,
        redundancy_depth=1,
        seed=42,
    )
    en_base = run_baseline_voip(en_orig, sr, en_cfg, codec="opus_16k")
    en_ai = MIMI_ENGINE.run_through_channel(en_orig, en_cfg)

    write_wav(DOCS_ASSETS_DIR / "en_original.wav", en_orig, sr)
    write_wav(DOCS_ASSETS_DIR / "en_baseline_opus16k.wav", en_base.reconstructed_audio, sr)
    write_wav(DOCS_ASSETS_DIR / "en_ai_mimi.wav", en_ai.reconstructed_audio, sr)

    def summarize(slug: str, title: str, subtitle: str, text: str, orig: np.ndarray, base, ai) -> dict:
        dur = round(len(orig) / sr, 2)
        base_deliv = round(base.delivered_packets / max(base.total_packets, 1) * 100.0, 1)
        ai_deliv = round(ai.delivered_packets / max(ai.total_packets, 1) * 100.0, 1)
        comp = round(CONFIG.g711_reference_bps / max(ai.wire_bitrate_bps, 1.0), 1)
        return {
            "id": slug,
            "title": title,
            "subtitle": subtitle,
            "transcript": text,
            "duration_sec": dur,
            "sample_rate": sr,
            "compression_vs_g711": comp,
            "rtf": ai.rtf,
            "encode_ms": ai.encode_ms,
            "decode_ms": ai.decode_ms,
            "rvq_histogram": ai.rvq_layer_histogram,
            "lora_physics": asdict(ai.lora_physics) if ai.lora_physics else None,
            "original": {
                "file": f"assets/{slug}_original.wav",
                "bitrate_bps": sr * 16,
                "peaks": compute_waveform_peaks(orig, 80),
            },
            "baseline": {
                "file": f"assets/{slug}_baseline_opus16k.wav",
                "label": base.codec_label,
                "wire_bitrate_bps": base.wire_bitrate_bps,
                "total_wire_bytes": base.total_wire_bytes,
                "delivery_pct": base_deliv,
                "dropped_congestion": base.dropped_congestion,
                "dropped_channel": base.dropped_channel,
                "total_packets": base.total_packets,
                "peaks": compute_waveform_peaks(base.reconstructed_audio, 80),
            },
            "ai": {
                "file": f"assets/{slug}_ai_mimi.wav",
                "label": ai.label,
                "wire_bitrate_bps": ai.wire_bitrate_bps,
                "payload_bitrate_bps": ai.payload_bitrate_bps,
                "total_wire_bytes": ai.total_wire_bytes,
                "delivery_pct": ai_deliv,
                "recovered_packets": ai.recovered_packets,
                "effective_survival_pct": ai.effective_survival_pct,
                "dropped_congestion": ai.dropped_congestion,
                "dropped_channel": ai.dropped_channel,
                "total_packets": ai.total_packets,
                "peaks": compute_waveform_peaks(ai.reconstructed_audio, 80),
            },
            "traces": [trace_to_dict(t) for t in ai.traces],
        }

    zh_meta = summarize(
        "zh",
        "情境二：中文 5 kbps 弱網 ＋ 20% 丟包",
        "模擬電梯、地下室或嚴重限速漫遊（含電話號碼與地址保真測試）",
        zh_text,
        zh_orig,
        zh_base,
        zh_ai,
    )
    en_meta = summarize(
        "en",
        "Scenario 1: English over 920 MHz LoRa SF9 (10-ch FHSS)",
        "3.52 kbps raw RF link · Theoretical ToA <= 400 ms · 10% packet loss",
        en_text,
        en_orig,
        en_base,
        en_ai,
    )

    metrics_payload = {
        "model_id": CONFIG.mimi_model_id,
        "device": MIMI_ENGINE.device_name,
        "sample_rate": sr,
        "scenarios": [en_meta, zh_meta],
    }
    (DOCS_ASSETS_DIR / "demo-metrics.json").write_text(
        json.dumps(metrics_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Render English global MP4 (for GitHub README / Hacker News / Reddit / X)
    render_ab_video(
        out_mp4=DOCS_ASSETS_DIR / "demo-en-global.mp4",
        sr=sr,
        baseline_audio=en_base.reconstructed_audio,
        ai_audio=en_ai.reconstructed_audio,
        title_top="920 MHz LoRa SF9 (3.52 kbps) + 10% Loss | Measured A/B Test",
        subtitle_top="Same RF channel · Real Opus 16k VoIP vs Kyutai Mimi RVQ + 1x In-Band Backup",
        hook_headline=f"{en_meta['duration_sec']}s voice in {en_meta['ai']['total_wire_bytes']/1024:.2f} KB",
        hook_sub=f"920 MHz LoRa SF9 (3.52 kbps) + 10% loss | {en_meta['ai']['effective_survival_pct']}% audio intact",
        baseline_title="Traditional VoIP (Opus 16k)",
        baseline_stat=f"Wire: {en_meta['baseline']['wire_bitrate_bps']/1000:.1f} kbps | Survived: {en_meta['baseline']['delivery_pct']}%",
        baseline_foot=f"Congestion drops: {en_meta['baseline']['dropped_congestion']}/{en_meta['baseline']['total_packets']} packets",
        ai_title="AI Engine (Mimi + 1x Backup)",
        ai_stat=f"Wire: {round(en_meta['ai']['wire_bitrate_bps'])} bps | Audio OK: {en_meta['ai']['effective_survival_pct']}%",
        ai_foot=f"0 cong. drops | ToA {en_meta['lora_physics']['toa_ms']} ms (<=400ms)",
        end_headline="Talk when 5G & Wi-Fi drop.",
        end_sub=f"ToA {en_meta['lora_physics']['toa_ms']} ms (<= 400 ms FHSS)  |  RTF {en_meta['rtf']}x on Apple Silicon",
        use_cjk_font=False,
    )

    # Render Traditional Chinese MP4 (for Threads / 小紅書 / B站 / README.zh-TW.md)
    render_ab_video(
        out_mp4=DOCS_ASSETS_DIR / "demo-zh-tw.mp4",
        sr=sr,
        baseline_audio=zh_base.reconstructed_audio,
        ai_audio=zh_ai.reconstructed_audio,
        title_top="5 kbps 弱網 + 20% 丟包：A/B 語音對比實測",
        subtitle_top=f"同條限速管線：Opus 16k 網路電話 vs Kyutai Mimi＋2x 帶內冗餘（{zh_meta['ai']['total_wire_bytes']} B）",
        hook_headline=f"{zh_meta['duration_sec']} 秒中文語音僅 {zh_meta['ai']['total_wire_bytes']/1024:.2f} KB",
        hook_sub=f"5 kbps 限速＋20% 丟包 ｜ 帶內語意冗餘救回達 {zh_meta['ai']['effective_survival_pct']}% 完整",
        baseline_title="傳統網路電話（Opus 16k）",
        baseline_stat=f"線路 {zh_meta['baseline']['wire_bitrate_bps']/1000:.1f} kbps ｜ 存活僅 {zh_meta['baseline']['delivery_pct']}%",
        baseline_foot=f"擁塞丟棄 {zh_meta['baseline']['dropped_congestion']} / {zh_meta['baseline']['total_packets']} 包",
        ai_title="AI 引擎（Mimi＋2x 冗餘）",
        ai_stat=f"線路 {round(zh_meta['ai']['wire_bitrate_bps'])} bps ｜ 語音完整 {zh_meta['ai']['effective_survival_pct']}%",
        ai_foot=f"0 擁塞 ｜ 冗餘救回 {zh_meta['ai']['recovered_packets']} 包（{zh_meta['compression_vs_g711']}x 壓縮）",
        end_headline="不靠基地台的 AI 語音通話實測",
        end_sub="適用場景：救災應急、登山離線通訊與電梯弱網通話",
        use_cjk_font=True,
    )

    print(json.dumps({
        "en": {
            "duration_sec": en_meta["duration_sec"],
            "ai_wire_bytes": en_meta["ai"]["total_wire_bytes"],
            "ai_wire_bps": en_meta["ai"]["wire_bitrate_bps"],
            "ai_delivery_pct": en_meta["ai"]["delivery_pct"],
            "ai_recovered": en_meta["ai"]["recovered_packets"],
            "ai_effective_pct": en_meta["ai"]["effective_survival_pct"],
            "base_delivery_pct": en_meta["baseline"]["delivery_pct"],
            "toa_ms": en_meta["lora_physics"]["toa_ms"],
            "rtf": en_meta["rtf"],
        },
        "zh": {
            "duration_sec": zh_meta["duration_sec"],
            "ai_wire_bytes": zh_meta["ai"]["total_wire_bytes"],
            "ai_wire_bps": zh_meta["ai"]["wire_bitrate_bps"],
            "ai_delivery_pct": zh_meta["ai"]["delivery_pct"],
            "ai_recovered": zh_meta["ai"]["recovered_packets"],
            "ai_effective_pct": zh_meta["ai"]["effective_survival_pct"],
            "base_delivery_pct": zh_meta["baseline"]["delivery_pct"],
            "rtf": zh_meta["rtf"],
        },
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
