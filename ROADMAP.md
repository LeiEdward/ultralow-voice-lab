# UltraLow Voice & UltraLow Call Product Roadmap

**[繁體中文](#繁體中文路線圖) · [English](#english-roadmap) · [Back to README](./README.md) · [Live Browser Demo](https://leiedward.github.io/ultralow-voice-lab/)**

---

## 繁體中文路線圖

UltraLow Call 專注解決現有登山與救災軟體最大的缺口：**離線網狀工具（Bridgefy、Briar、Meshtastic）無法講語音，登山地圖 App（Hikingbook、綠野遊蹤）缺少隊友間無網通話，而一般通話軟體在 1 格微弱訊號與高丟包下會立刻斷話。**

我們不做厚重的離線地圖，而是專心成為 **離線地圖與防災包的最佳加密語音搭檔**。

| 版本 | 狀態 | 核心交付內容 |
| --- | --- | --- |
| **v1.0** | 已上架 App Store | 29.6 MB 本機 C++17 神經語音引擎、2.88 kbps（`< 3 MB/小時`）X25519 + ChaCha20-Poly1305 跨網加密通話、60 碼安全碼驗證、免 SIM 卡附近無網直連通話 |
| **v1.1** | **已上架 App Store** | 全新 Obsidian 深色高對比介面、原生免減號 6 碼撥號鍵盤、PushKit + CallKit 螢幕鎖定來電響鈴、預設「僅限聯絡人」防騷擾隱私控制、15 秒螢幕鎖定無網加密語音留言轉傳、硬體驗證防濫用加密中繼 |
| **v1.2** | **已送交 App Store 審查（v1.2.0 等待審查中）** | 1. **免持 48 kHz 收音與通話音質升級**（8 幀因果神經語音編碼上下文、噪底自適應音量均衡與硬體 VPIO 回音消除）<br>2. **無網語音自動附帶離線 GPS 座標＋海拔＋電量**（零 SIM 卡、零網路即可由手機 GNSS 晶片取得座標，收件人一鍵複製經緯度與開啟地圖）<br>3. **端對端加密已送達回執、留言紀錄與雙向通知**（159 位元組 X25519 驗證回執與 4 秒藍牙快速回傳、已收到／已寄出紀錄頁支援取消待傳送，寄出／送達／收到皆顯示 App 通知，並強化背景藍牙搜尋附近的人穩定度）<br>4. **小隊多人語音群發與小隊無網對講頻道**（同頻道 2–8 位隊友共享加密頻道碼，免 SIM 免網路按住說話；支援小隊長密碼學敲門核准與移出輪換金鑰，未核准者無法解開語音）<br>5. **Apple Watch 伴隨與獨立緊急求救**（以 MIT 開源 16 個國家／地區多邊形＋國際 112 備援資料集離線自動偵測所在地區緊急救難電話、離線 GPS 報平安與語音快覽）<br>6. **Pro 專屬保留 6 碼與小隊長頻道（混合防搶註審核＋到期 30 天寬限保留）、Pro 弱網雲端代轉、相機掃描 QR Code 加好友、iPhone 原生通話紀錄整合與災難低電量待機模式** |
| **v1.3** | 規劃中（跨平台） | **Android 原生版**（`com.ultralowvoice.call`，已完成 Google Play Console 商店建檔），與 iOS 雙平台加密通話、名片配對與無網加密語音接力完整互通 |
| **硬體軌道（NDA）** | 廠商合作洽談 | 專屬長距離離線與跨國伴隨通訊硬體打樣、場域實測與 NCC / FCC / ETSI 法規認證 |

---

## English Roadmap

UltraLow Call targets the gap left by existing hiking and disaster apps: **off-grid mesh apps (Bridgefy, Briar, Meshtastic) lack voice calling, offline map apps lack teammate voice links, and standard VoIP stalls on 1-bar cellular and high packet loss.**

Rather than rebuilding heavy offline topographic maps, UltraLow Call serves as the **dedicated encrypted voice companion** for offline maps and emergency kits.

| Release | Status | Key Deliverables |
| --- | --- | --- |
| **v1.0** | Live on App Store | 29.6 MB on-device C++17 neural speech engine, 2.88 kbps (`< 3 MB/hour`) X25519 + ChaCha20-Poly1305 encrypted calling, 60-digit Safety Numbers, free zero-SIM nearby calling |
| **v1.1** | **Live on App Store** | Obsidian dark UI redesign, native 6-digit dialpad without hyphens, PushKit + CallKit lock-screen incoming calls, contacts-only anti-spam discovery, 15-second lock-screen encrypted offline voice drops, hardware-attested anti-abuse blind UDP relay |
| **v1.2** | **Submitted to App Store Review (v1.2.0 Waiting for Review)** | 1. **Hands-Free 48 kHz Voice Capture & Call DSP Upgrade** (8-frame causal neural encoder context, noise-floor-aware leveling, and hardware VPIO echo cancellation)<br>2. **Automatic Offline GPS Coordinates + Altitude + Battery Telemetry in Encrypted Voice Drops** (captured via on-device GNSS with zero SIM or internet; one-tap coordinate copy and map launch for teammates or rescue handoff)<br>3. **Encrypted Delivery Receipts, History & Reliable Background BLE Discovery** (159-byte X25519 authenticated ACK with fast 4-second BLE pull-back, Received/Sent history with cancel-pending support, full send/deliver/receive app notifications, and hardened lock-screen nearby discovery)<br>4. **Team Multi-Recipient Drops & Offline Walkie-Talkie Channel** (record once to fan out encrypted drops, or share an encrypted channel code for 2–8 nearby teammates with optional cryptographic leader knock-to-join and immediate key rotation on kick)<br>5. **Apple Watch Companion & Standalone Emergency Directory** (powered by our MIT-licensed 16-region + international 112 offline polygon dataset for zero-network rescue detection, wrist voice drops, and inbox review)<br>6. **Pro Reserved Personal 6-Digit Numbers & Team Leader Channels (hybrid anti-squatting moderation + 30-day grace protection), Pro Weak-Network Cloud Bridge, In-App Camera QR Scanner, Native iOS Phone Recents Integration & Disaster Low-Power Standby** |
| **v1.3** | Planned (Cross-Platform) | **Native Android Client** (`com.ultralowvoice.call`, registered on Google Play Console) with full iOS and Android interoperability for weak-link calls and offline voice drops |
| **Hardware Track (NDA)** | Partner Discussions | Dedicated long-range off-grid and cross-border companion hardware prototyping, field trials, and regulatory certification |

---

## Feedback & Feature Requests

Have field feedback from hiking, maritime, amateur radio, or emergency response teams? Open a discussion on GitHub or email [liedward0122@gmail.com](mailto:liedward0122@gmail.com).
