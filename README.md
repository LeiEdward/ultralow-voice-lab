# UltraLow Voice

### Encrypted voice calls without a SIM, off-grid mesh and a weak-network audio lab

[![Live Browser Audio Demo](https://img.shields.io/badge/Live_Demo-Listen_in_Browser-0891b2?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![Lab audio](https://img.shields.io/badge/Audio_sample-2.88_kbps-10b981?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![App Store](https://img.shields.io/badge/iOS_App_Store-UltraLow_Call_v1.1-2563eb?style=flat-square&logo=apple)](https://apps.apple.com/app/id6847125880)
[![TestFlight](https://img.shields.io/badge/TestFlight-1.2-0369a1?style=flat-square&logo=apple)](./ROADMAP.md)
[![Open Dataset](https://img.shields.io/badge/Dataset-16_Regions_%2B_INTL_SOS-6366f1?style=flat-square)](./datasets/offline-emergency-numbers/)
[![License: MIT](https://img.shields.io/badge/Open_Lab_%26_Dataset-MIT-64748b?style=flat-square)](./LICENSE)

**English · [繁體中文](./README.zh-TW.md) · [简体中文](./README.zh-CN.md) · [Hear 23.5% Packet-Loss Audio in Your Browser](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)**

[Listen to the same sentence](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench) before and after packet loss. Compare the street address and phone number in the original, the Opus sample and the UltraLow sample. Then run your own experiment with the MIT-licensed speech lab below.

**Early lab benchmark.** The 2.88 kbps demo uses a 29.6 MB engine and a 23.5% burst-loss trace. The bitrate and traffic figures in these diagrams apply to that experiment. Version 1.2 uses a different model and varies the number of layers during a call.

<p align="center">
  <img src="./docs/assets/diagrams/hero-banner.svg" alt="UltraLow Voice engineering benchmark: 2.88 kbps encrypted speech under 23.5% burst packet loss" width="100%" />
</p>

## UltraLow Call for iPhone

| Version | What you can try |
| --- | --- |
| [App Store 1.1](https://apps.apple.com/app/id6847125880) | Call a nearby iPhone for free without internet. To place a call across networks, use UltraLow Call Pro and a shared six-digit code or a verified contact. |
| **TestFlight 1.2 · Internal beta** | Tap a nearby name to dial. The other person can answer or decline. Test audio recovery after changing outputs and try translated captions. The beta requires iOS 15.1 or later. |

### Try a call on two iPhones running the 1.2 beta

1. Complete setup before going offline. Allow microphone, Bluetooth and local network access. Leave Wi-Fi and Bluetooth on and open the **Offline** (無網) tab on both phones. If the other phone is on Bluetooth standby, the recipient opens the notification to receive the call invitation.
2. Speak in turn. Switch between the receiver, speaker and headphones. If audio drops out, check both level meters and note any message about capture, sending or incoming audio after four seconds.
3. For **live translation**, use iOS 18 or later and a supported language pair. Download the languages in advance. Ask the speaker for permission, allow speech recognition and select the language you hear and the one you want to read. Keep the app in the foreground. On speakerphone you see captions. For spoken translations, turn on readout with the receiver or headphones. Confirm numbers and negatives with the speaker.

We translated these previews into English. Version 1.2 uses Traditional Chinese. The names, dialogue and captions are examples.

[Release notes and test plan](./ROADMAP.md) · [Support](https://leiedward.github.io/ultralow-voice-lab/support.html)

<table>
  <tr>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/01-nearby.jpg" alt="Nearby people in the Offline tab" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/02-live-translation.jpg" alt="Call with example translated captions" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/03-incoming.jpg" alt="Incoming nearby call with answer and decline controls" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/04-team.jpg" alt="Team push-to-talk" width="100%" /></td>
  </tr>
</table>

### Inside the 1.2 beta

- **Calls.** The dark dialpad, six-digit rooms, contact cards and PushKit / CallKit support handle internet calls. Nearby calls use local wireless. Version 1.2 adds ringback while the recipient decides whether to answer.
- **Messages.** Record up to 15 seconds for one or more recipients. Check Sent and Received, cancel a pending delivery, or wait for a receipt. A paired Apple Watch can record a check-in for the iPhone to send.
- **Teams.** Share a channel by QR code, use push-to-talk with 2–8 people, and approve join requests. Pro supports reserved numbers and leader channels. See the [release roadmap](./ROADMAP.md) for standby, Android and companion hardware plans.

---

## Carry a Voice Down the Mountain

<p align="center">
  <img src="./docs/assets/diagrams/trail-relay-story.svg" alt="Carry a Voice Down the Mountain: 4-step zero-signal pocket Bluetooth hiker relay and weak-signal blind cloud bridge" width="100%" />
</p>

**A trail example.** At 16:40, fog covers the Yushan trail. A hiker with a sprained ankle is twenty minutes behind the leader. Both phones show **No Service**.

1. **Check in on the team channel.** The leader opens `YUSHAN` and approves nearby teammates. Those within radio range can hold to talk and agree on a meeting point.
2. **Leave a voice drop.** The hiker records “I’m at the 3.2K shelter. I twisted my ankle. Battery’s at 38%.” They opt to attach GNSS coordinates, altitude and battery level before encryption.
3. **Carry the message.** Another hiker passes the shelter at 16:55. If both devices allow background Bluetooth relay, the passing phone can pick up the sealed message while locked. The relay cannot play the recording.
4. **Reconnect at the trailhead.** A participating phone with cloud forwarding enabled can upload the sealed message when connectivity returns. The recipient can listen, open the attached location and return a delivery receipt.

> Activate both phones online before leaving. A relay needs another participating device, time in range and a route to the recipient. A sent message may still be waiting for delivery.

## Which connection can carry the message?

| Situation | What to use | What has to be available |
| --- | --- | --- |
| Two people nearby, no internet | Direct voice call | Wi-Fi, Bluetooth and local network access on both phones |
| A group within range | Team push-to-talk | A shared channel and one speaker at a time |
| People passing at different times | Store-and-forward voice drop | A participating phone and a later path to the recipient |
| A distant contact on a weak link | Six-digit room or verified contact | Internet on both ends and Pro for the outgoing call |
| A location to share | Voice drop with optional GNSS data | A location fix, permission and eventual delivery |
| Look up a number offline | On-device directory | The lookup works locally. Placing a call still uses the system phone service. |

---

## System Architecture

<p align="center">
  <img src="./docs/assets/diagrams/architecture-layers.svg" alt="UltraLow Voice three-layer architecture: zero-signal nearby mesh, 2.88 kbps weak-link E2EE pipeline, and MIT open-source lab" width="100%" />
</p>

## Engineering notes

### 1. RVQ speech and burst loss

The encoder represents each speech frame with a sequence of residual vector quantization (RVQ) indices. Later packets can carry coarser layers of earlier frames. Vary `redundancy_depth` in the lab to hear how much a later packet can recover. If the recovery packets are also lost, words can still drop out.

In the original demo, two continuous 2.88 kbps audio streams carry **2.592 MB per hour** in total. The original chart uses 32 kbps for Opus (28.8 MB) and 64 kbps for G.711 (57.6 MB). These estimates exclude headers, recovery data and other transport overhead.

Version 1.2 keeps predictive compression and can switch from 8 to 16 layers with a compatible peer. The packaged models and predictor total **105.4 MB**. In a simulated two-way call, we dropped the first 16-layer packet. Recovery worked in both directions. Playback and speech recognition received the same 46,080 samples in each run. Real microphones and translation accuracy still need device tests.

### 2. Device identity and encrypted calls

The app generates a local identity without requiring a phone number or email address. Contacts can exchange cards with QR codes. Remote calls support six-digit rooms. Sessions use X25519 and ChaCha20-Poly1305. Compare the **60-digit safety number** on both devices to check the call. The relay forwards encrypted frames. Apple App Attest helps control relay access.

### 3. Pocket-mode BLE voice drops and GNSS

A message can hold up to 15 seconds of audio. The sealed envelope has a 4,096-byte limit. The sender can include GNSS coordinates, altitude and battery level. A receiver sends back a 159-byte encrypted delivery receipt. A receipt means the message reached the device. The recipient may still have to listen to it. Background relay depends on permissions, radio conditions and the time iOS grants to the app.

### 4. 920 MHz ISM and LoRa FHSS lab

[The channel simulator](./backend/channel_sim.py) combines bandwidth limits with a two-state Gilbert loss model. Explore the 920–925 MHz simulation, the SF9 and SF10 presets, 10-channel hopping and a 400 ms dwell-time check. Change one setting at a time and compare which digits survive in the same recording.

---

## Run the lab

### 1. Open-Source Weak-Network & 920 MHz RF Speech Lab (`backend/` + `frontend/`)
Run local A/B comparisons between Kyutai Mimi neural RVQ tokens, Opus 16k, and G.711 under custom bandwidth limits, Gilbert-Elliott style burst loss, fading, and 920 MHz LoRa SF9/SF10 FHSS presets, plus a LAN push-to-talk test room.

Requirements: Python 3.10+, Node.js 18+, `ffmpeg`.

```bash
git clone https://github.com/LeiEdward/ultralow-voice-lab.git
cd ultralow-voice-lab
./start.sh
```

Open [localhost:5173](http://localhost:5173) after both services start.

### 2. Offline Emergency & Mountain Rescue Numbers Dataset ([`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/))

The MIT [WGS84 dataset](./datasets/offline-emergency-numbers/emergency_numbers.json) contains **16 mapped regions and one international fallback**. Use the [Python](./datasets/offline-emergency-numbers/resolver.py) or [TypeScript](./datasets/offline-emergency-numbers/resolver.ts) ray-casting resolver without a network connection. The [JSON Schema](./datasets/offline-emergency-numbers/schema.json) and tests cover the data structure, 20 coordinate cases, polygon boundaries and invalid input. The polygons are approximate. Confirm local numbers with the relevant authorities before a trip.

```bash
# Resolve offline emergency & mountain rescue numbers strictly from raw GPS coordinates
python3 datasets/offline-emergency-numbers/resolver.py 45.9766 7.6586
# Example region returned by the sample dataset: CH

# Run all 20 coordinate cases, polygon edge/vertex checks, and invalid-input tests
python3 -m unittest discover -s datasets/offline-emergency-numbers -v
```

> **Community PRs welcome:** Add your country, island, or verified alpine rescue hotline to [`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/README.md).

### Release Roadmap ([`ROADMAP.md`](./ROADMAP.md))

See the [version history](./ROADMAP.md) for the original audio tests, App Store 1.1, the 1.2 TestFlight beta and the planned Android interoperability tests. [Earlier iPhone screens](./docs/assets/screenshots/) remain available for comparison. For the long-range companion hardware brief, [contact the team](mailto:liedward0122@gmail.com).

---

## Open-Core Boundaries, Security & License

- **Open Source (MIT)**: Weak-network & 920 MHz RF simulation lab (`backend/`, `frontend/`, `scripts/`), static audio showcase (`docs/`), and the offline emergency numbers dataset & resolvers (`datasets/offline-emergency-numbers/`). See [`LICENSE`](./LICENSE) and [`CONTRIBUTING.md`](./CONTRIBUTING.md).
- **Commercial / Private**: The on-device C++17 voice engine, mobile apps (`UltraLow Call`), and NDA companion hardware schematics remain in private repositories to fund ongoing R&D.
- **Security & Attributions**: Report vulnerabilities privately via [`SECURITY.md`](./SECURITY.md). Third-party open model and dataset licenses (Kyutai Mimi `CC-BY-4.0`, LibriTTS-R `CC-BY-4.0`, AISHELL-3 `Apache-2.0`) live in [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md).
- **RF Compliance**: Software RF channel models here are for lab benchmarking only and do not substitute for hardware certification under NCC, FCC, or ETSI rules.
- **Web Legal & Support**: [Privacy Policy](https://leiedward.github.io/ultralow-voice-lab/privacy.html) · [Terms of Use](https://leiedward.github.io/ultralow-voice-lab/terms.html) · [Support](https://leiedward.github.io/ultralow-voice-lab/support.html) · Contact: [liedward0122@gmail.com](mailto:liedward0122@gmail.com)
