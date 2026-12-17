# UltraLow Voice

### 2.88 kbps Encrypted Voice Calling, Zero-SIM Off-Grid Mesh & Weak-Network Audio Lab

[![Live Browser Audio Demo](https://img.shields.io/badge/Live_Demo-Listen_in_Browser-0891b2?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![Bitrate](https://img.shields.io/badge/Voice_Bitrate-2.88_kbps_%C2%B7_%3C3_MB%2Fhr-10b981?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![App Store](https://img.shields.io/badge/iOS_App_Store-UltraLow_Call_v1.1-2563eb?style=flat-square&logo=apple)](https://apps.apple.com/app/id6847125880)
[![v1.2.0 Status](https://img.shields.io/badge/v1.2.0-Waiting_for_Review-f59e0b?style=flat-square&logo=apple)](./ROADMAP.md)
[![Open Dataset](https://img.shields.io/badge/Dataset-16_Regions_%2B_INTL_SOS-6366f1?style=flat-square)](./datasets/offline-emergency-numbers/)
[![License: MIT](https://img.shields.io/badge/Open_Lab_%26_Dataset-MIT-64748b?style=flat-square)](./LICENSE)

**English · [繁體中文](./README.zh-TW.md) · [简体中文](./README.zh-CN.md) · [Hear 23.5% Packet-Loss Audio in Your Browser](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)**

<p align="center">
  <img src="./docs/assets/diagrams/hero-banner.svg" alt="UltraLow Voice engineering benchmark: 2.88 kbps encrypted speech under 23.5% burst packet loss" width="100%" />
</p>

Standard VoIP apps stall below 16 kbps or 15% packet loss. Off-grid mesh tools (Bridgefy, Briar, Meshtastic) carry text only, not voice. Offline map apps show your trail but give you no way to talk to teammates when towers drop.

**UltraLow Voice compresses intelligible, end-to-end encrypted speech into `2.88 kbps` (`< 3 MB/hour` two-way) inside a `29.6 MB` on-device C++17 engine**, verified under **23.5% burst packet loss**. When the internet disappears completely, the companion iOS app ([**UltraLow Call**](https://apps.apple.com/app/id6847125880)) falls back to **zero-SIM phone-to-phone calling**, **lock-screen Bluetooth voice drops** (`< 4 KB` sealed ciphertext for 15 seconds of speech), and **offline GNSS rescue telemetry**.

> **Hear it in 10 seconds (no install):** Open the [Live Browser A/B Audio Comparator](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench) to play the exact same spoken address and phone number across **Original Speech**, **Standard VoIP / Opus 16k** (breaks into fragments), and **UltraLow 2.88 kbps E2EE** (intelligible at 23.5% burst loss).

---

## A Real Trail Scenario: Carry a Voice Down the Mountain

<p align="center">
  <img src="./docs/assets/diagrams/trail-relay-story.svg" alt="Carry a Voice Down the Mountain: 4-step zero-signal pocket Bluetooth hiker relay and weak-signal blind cloud bridge" width="100%" />
</p>

16:40 on the Yushan main trail. Fog rolls in, the last hiker sprains an ankle 20 minutes behind the leader, and the status bar reads **No Service**. Messaging apps spin on red exclamation marks.

1. **Zero-SIM Team Check-In**: The leader opens a reserved team channel (`YUSHAN`) with leader knock-to-join enabled, taps **Approve**, and coordinates the shelter stop over offline press-to-talk.
2. **Sealed `< 4 KB` Voice + GNSS Drop**: The hiker records a 10-second update (*"Sprained my ankle at the 3.2K shelter, 38% battery, descending slowly"*). The phone seals the voice together with raw onboard GNSS coordinates, altitude, and battery state into an encrypted drop under `4 KB`.
3. **Silent Pocket Relay**: Fifteen minutes later, a stranger hikes past heading downhill. Neither person pulls out a phone. Background Bluetooth copies the opaque ciphertext between two locked pockets; the passerby sees zero sender identity, coordinates, or speech.
4. **Delivered on 1 Bar**: At the trailhead, the passing phone picks up a single bar of weak 4G and forwards the Pro-sponsored ciphertext to a zero-knowledge mailbox. Back in Taipei, family opens the free inbox, hears clear speech, and opens the exact shelter pin on Maps.

> You pack a flashlight, a power bank, and water before a hike or an earthquake. You cannot download an off-grid voice app after the towers go dark.

---

## Why Existing Tools Break

| Capability | Standard VoIP / Carrier | Text Mesh (Bridgefy / Briar / Meshtastic) | Offline Trail Maps | **UltraLow Voice** |
| :--- | :--- | :--- | :--- | :--- |
| **Zero-Signal Nearby Voice** | Dead (`No Service`) | Text only (no real-time voice) | None | **Free Bluetooth & direct local wireless calls + Team PTT** |
| **Lock-Screen Offline Relay** | None | Text store-and-forward | None | **15s E2EE voice drops (< 4 KB) hopping across locked phones** |
| **Extreme Weak Links (20%+ Loss)** | Stalls and drops words | Delayed text | None | **Intelligible speech at `2.88 kbps` (tested at 23.5% burst loss)** |
| **Hourly Two-Way Data** | ~28–58 MB/hr | N/A | Map tile downloads | **`< 3 MB/hr` (35+ hours per 100 MB)** |
| **Phone Number / Account** | Required | Varies | Account required | **Zero SIM, zero phone number, zero cloud call logs** |
| **Offline Rescue Context** | Fails without carrier | Manual coordinates | Coordinates on screen | **Offline GNSS lat/lon + altitude + battery inside encrypted voice** |

---

## System Architecture

<p align="center">
  <img src="./docs/assets/diagrams/architecture-layers.svg" alt="UltraLow Voice three-layer architecture: zero-signal nearby mesh, 2.88 kbps weak-link E2EE pipeline, and MIT open-source lab" width="100%" />
</p>

## How It Works: Engineering Deep Dive

### 1. Why `2.88 kbps` Survives `23.5%` Burst Packet Loss
Waveform codecs (G.711, standard Opus configurations) spend bitrate reproducing sample-level phase and collapse into audible gaps when burst loss hits 15–25%. UltraLow Voice instead encodes speech into compact neural **Residual Vector Quantization (RVQ)** semantic-acoustic tokens and piggybacks coarse recovery layers inside subsequent packets (`redundancy_depth`). When bursts wipe out consecutive packets, the decoder reconstructs intelligible words, street addresses, and digits while keeping bidirectional traffic under **3 MB/hour**.

### 2. Zero-Account Cryptography & Blind Relay
Every device generates its own local cryptographic identity with no phone number, email, or account database.
- **Per-session E2EE**: X25519 key agreement with **ChaCha20-Poly1305 AEAD** frame encryption and verifiable **60-digit Safety Numbers**.
- **Contacts-only anti-spam**: Strangers cannot ring your device unless explicitly trusted or invited via a temporary 6-digit room code.
- **Blind zero-log transport**: Relays forward encrypted frames without decryption keys or call logs, gated by Apple App Attest hardware verification to stop relay flooding.

### 3. Pocket-Mode BLE Voice Drops & Offline GNSS
Conventional voice notes are too large for background Bluetooth handoffs between passing hikers. Compressing 15 seconds of encrypted speech down to **under 4 KB** lets voice drops ride over low-power BLE advertisements and connections while phones stay locked in pockets.
- **Zero-SIM GNSS telemetry**: Devices read raw latitude, longitude, barometric/GNSS altitude, and battery state directly from onboard sensors with zero cellular or Wi-Fi connection.
- **Weak-signal cloud bridge & encrypted receipts (v1.2.0)**: When any passing Pro teammate reaches 1-bar reception, their phone forwards sealed drops onward without seeing plaintext audio or location; once the recipient decrypts the drop, their device returns a 159-byte X25519 authenticated delivery receipt over BLE or weak signal.

### 4. Reproducible 920 MHz ISM / LoRa FHSS Physics Lab (Open Source)
The open-source backend ([`backend/channel_sim.py`](./backend/channel_sim.py)) models weak-link burst fading alongside **Taiwan NCC LP0002 §5.8.1.5** 920–925 MHz ISM constraints: 10-channel FHSS hopping, per-channel dwell-time compliance (`<= 400 ms`), and LoRa SF9 / SF10 link budgets (`150.0–152.5 dB` line-of-sight).

---

## What You Can Clone and Reuse Today (MIT)

This public repository ships two standalone, MIT-licensed engineering assets you can run or embed immediately:

### 1. Open-Source Weak-Network & 920 MHz RF Speech Lab (`backend/` + `frontend/`)
Run local A/B comparisons between Kyutai Mimi neural RVQ tokens, Opus 16k, and G.711 under custom bandwidth limits, Gilbert-Elliott style burst loss, fading, and 920 MHz LoRa SF9/SF10 FHSS presets, plus a LAN push-to-talk test room.

Requirements: Python 3.10+, Node.js 18+, `ffmpeg`.

```bash
git clone https://github.com/LeiEdward/ultralow-voice-lab.git
cd ultralow-voice-lab
./start.sh
```

Open `http://localhost:5173` once the FastAPI backend and Vite frontend start.

### 2. Offline Emergency & Mountain Rescue Numbers Dataset ([`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/))
Online reverse-geocoding APIs fail during blackouts and cross-border hikes. We open-sourced our compact **16-region WGS84 polygon dataset plus global GSM 112 fallback (17 records)** with zero-dependency **Python** and **TypeScript** ray-casting resolvers and JSON Schema validation.

It encodes outdoor rescue nuances that standard phone tables miss (Japan mountain SAR = `110` vs medical `119`; Switzerland Rega alpine air rescue = `1414`; Austria Bergrettung = `140`; Taiwan `119` + GSM `112` fallback).

```bash
# Resolve offline emergency & mountain rescue numbers strictly from raw GPS coordinates
python3 datasets/offline-emergency-numbers/resolver.py 45.9766 7.6586
# Outputs JSON -> isoCode: "CH", primary: "1414" (Rega Alpine Air Rescue)

# Run all 20 coordinate cases, polygon edge/vertex checks, and invalid-input tests
python3 -m unittest discover -s datasets/offline-emergency-numbers -v
```

> **Community PRs welcome:** Add your country, island, or verified alpine rescue hotline to [`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/README.md).

---

## UltraLow Call iOS App (Live on App Store)

[**Download UltraLow Call for iOS (v1.1)**](https://apps.apple.com/app/id6847125880) · Free zero-SIM nearby calling & lock-screen voice drops; optional Pro subscription (7-day free trial) for `2.88 kbps` cross-network calling over weak signal.

*Screenshots below preview **v1.2.0** (submitted and waiting for App Store review).*

<table>
  <tr>
    <td width="25%"><img src="./docs/assets/screenshots/en_01_dialpad.png" alt="Clear Calls on 1-Bar Signal Dialpad" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/en_02_offline.png" alt="Off-Grid Nearby Voice, Team PTT and GPS Drops" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/en_03_team_ptt.png" alt="Encrypted Team Walkie-Talkie QR Channel" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/en_04_emergency.png" alt="Offline Auto Country Emergency Rescue Dialer" width="100%" /></td>
  </tr>
</table>

### Release Roadmap ([`ROADMAP.md`](./ROADMAP.md))

- **v1.1 (Live on App Store)**: Obsidian dark dialpad UI, native PushKit + CallKit lock-screen incoming calls, contacts-only anti-spam, free nearby offline calling, lock-screen BLE encrypted voice drops, and hardware-attested relay protection.
- **v1.2.0 (Submitted to App Store Review)**: Hands-free 48 kHz voice capture & call DSP upgrade (8-frame causal neural encoder + VPIO AEC), automatic offline GNSS GPS + altitude + battery in encrypted voice drops, 159-byte X25519 delivery receipts with fast 4-second BLE pull-back, Received/Sent voice drop history with cancel-pending support, full send/deliver/receive notifications, hardened background Bluetooth nearby discovery, multi-recipient team voice drops, offline team walkie-talkie (2–8 teammates) with leader knock-to-join & key rotation, Pro reserved 6-digit numbers & team channels (anti-squatting moderation + 30-day grace), Apple Watch companion & standalone emergency directory, Pro weak-network cloud bridge, camera QR scanner, iOS Phone Recents integration, and disaster low-power standby.
- **v1.3 (Next)**: Native Android app (`com.ultralowvoice.call`, registered on Google Play Console) with full iOS/Android weak-link calling and offline voice-drop interoperability.
- **Companion Hardware Track (NDA)**: Dedicated long-range off-grid and cross-border voice hardware specifications finalized for OEMs, silicon vendors, and sponsorship partners. Email [liedward0122@gmail.com](mailto:liedward0122@gmail.com) for the partner brief.

---

## Open-Core Boundaries, Security & License

- **Open Source (MIT)**: Weak-network & 920 MHz RF simulation lab (`backend/`, `frontend/`, `scripts/`), static audio showcase (`docs/`), and the offline emergency numbers dataset & resolvers (`datasets/offline-emergency-numbers/`). See [`LICENSE`](./LICENSE) and [`CONTRIBUTING.md`](./CONTRIBUTING.md).
- **Commercial / Private**: Compact 29.6 MB on-device C++17 voice engine, mobile apps (`UltraLow Call`), and NDA companion hardware schematics remain in private repositories to fund ongoing R&D.
- **Security & Attributions**: Report vulnerabilities privately via [`SECURITY.md`](./SECURITY.md). Third-party open model and dataset licenses (Kyutai Mimi `CC-BY-4.0`, LibriTTS-R `CC-BY-4.0`, AISHELL-3 `Apache-2.0`) live in [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md).
- **RF Compliance**: Software RF channel models here are for lab benchmarking only and do not substitute for hardware certification under NCC, FCC, or ETSI rules.
- **Web Legal & Support**: [Privacy Policy](https://leiedward.github.io/ultralow-voice-lab/privacy.html) · [Terms of Use](https://leiedward.github.io/ultralow-voice-lab/terms.html) · [Support](https://leiedward.github.io/ultralow-voice-lab/support.html) · Contact: [liedward0122@gmail.com](mailto:liedward0122@gmail.com)
