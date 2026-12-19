# UltraLow Voice & UltraLow Call Product Roadmap

**[繁體中文](#繁體中文路線圖) · [English](#english-roadmap) · [简体中文](#简体中文路线图) · [Back to README](./README.md) · [Live Browser Demo](https://leiedward.github.io/ultralow-voice-lab/) · [App Store 1.1](https://apps.apple.com/app/id6847125880)**

---

## 繁體中文路線圖

登山、海上活動或停電時，隊友可能還在附近，手機卻收不到基地台訊號。UltraLow Call 搭配離線地圖與防災包使用，支援附近加密通話和語音留言。跨網通話需要網際網路與 Pro 方案。

| 版本 | 狀態 | 核心交付內容 |
| --- | --- | --- |
| **v1.0** | 初版測試規格 | 29.6 MB 本機 C++17 神經語音引擎、2.88 kbps（`< 3 MB/小時`）X25519 + ChaCha20-Poly1305 跨網加密通話、60 碼安全碼驗證、免 SIM 卡附近無網直連通話 |
| **v1.1** | **已上架 App Store** | 全新 Obsidian 深色高對比介面、原生 6 碼撥號鍵盤、PushKit + CallKit 螢幕鎖定來電響鈴、預設「僅限聯絡人」防騷擾隱私控制、15 秒螢幕鎖定無網加密語音留言轉傳、硬體驗證防濫用加密中繼 |
| **v1.2** | **TestFlight 內部測試** | 1. **免持通話優先使用 48 kHz 收音與通話音質升級**（8 幀因果神經語音編碼上下文、噪底自適應音量均衡與硬體 VPIO 回音消除）<br>2. **無網語音可選擇附上離線 GPS 座標＋海拔＋電量**（授權定位後，無 SIM 卡與網路也能在衛星訊號可用時取得座標，收件人一鍵複製經緯度與開啟地圖）<br>3. **端對端加密已送達回執、留言紀錄與雙向通知**（159 位元組 X25519 驗證回執與 4 秒藍牙回執追蹤冷卻時間、已收到／已寄出紀錄頁支援取消待傳送，寄出／送達／收到皆顯示 App 通知，並強化背景藍牙搜尋附近的人穩定度）<br>4. **小隊多人語音群發與小隊無網對講頻道**（同頻道 2–8 位隊友共享加密頻道碼，免 SIM 免網路按住說話，支援小隊長密碼學敲門核准與移出輪換金鑰，未核准者無法解開語音）<br>5. **Apple Watch 伴隨與獨立離線救難號碼查詢**（以 MIT 開源 16 個國家／地區多邊形＋國際 112 備援資料集離線自動偵測所在地區緊急救難電話、離線 GPS 報平安與語音快覽）<br>6. **Pro 專屬保留 6 碼與小隊長頻道（混合防搶註審核＋到期 30 天寬限保留）、Pro 弱網雲端代轉、相機掃描 QR Code 加好友、iPhone 原生通話紀錄整合與災難低電量待機模式** |
| **v1.3** | 規劃中（跨平台） | **Android 原生版**（`com.ultralowvoice.call`，已完成 Google Play Console 商店建檔），與 iOS 雙平台加密通話、名片配對與無網加密語音接力完整互通 |
| **硬體軌道（NDA）** | 廠商合作洽談 | 專屬長距離離線與跨國伴隨通訊硬體打樣、場域實測與 NCC / FCC / ETSI 法規認證 |

### 1.2 雙機測試

1.2 目前開放 TestFlight 內部測試，尚未公開上架。需 iOS 15.1 以上。

舊版的 2.88 kbps 與每小時不到 3 MB 為當時的測試條件。1.2 沿用預測式壓縮，雙方裝置支援時最高可用 16 層編碼。實際流量取決於編碼層數、備援和網路開銷。

點選附近的人直接撥出，對方接聽或拒接。測試回鈴音、音訊中斷恢復及雙向收音。用 iOS 18 以上的裝置測試翻譯字幕與譯文朗讀。

請用兩支手機[照步驟測試](./README.zh-TW.md)。先確認兩端都聽得到人聲，再讓對方說「我沒有訂十六張，是六十張」，比對原文和譯文的數字與否定詞。記下裝置型號、iOS 版本、音訊輸出和發生問題的一端。回報時請勿提供私人通話內容。

---

## English Roadmap

UltraLow Call pairs with offline maps and emergency kits. Hikers and field teams can call nearby or leave encrypted voice drops when cell service fails. Placing calls across networks requires internet and Pro.

| Release | Status | Key Deliverables |
| --- | --- | --- |
| **v1.0** | Original benchmark | 29.6 MB on-device C++17 neural speech engine, 2.88 kbps (`< 3 MB/hour`) X25519 + ChaCha20-Poly1305 encrypted calling, 60-digit Safety Numbers, free zero-SIM nearby calling |
| **v1.1** | **Live on App Store** | Obsidian dark UI redesign, native 6-digit dialpad without hyphens, PushKit + CallKit lock-screen incoming calls, contacts-only anti-spam discovery, 15-second lock-screen encrypted offline voice drops, hardware-attested anti-abuse blind UDP relay |
| **v1.2** | **Internal TestFlight beta** | 1. **Hands-Free 48 kHz Preferred Voice Capture & Call DSP Upgrade** (8-frame causal neural encoder context, noise-floor-aware leveling, and hardware VPIO echo cancellation)<br>2. **Optional Offline GPS Coordinates + Altitude + Battery Telemetry in Encrypted Voice Drops** (uses on-device GNSS with permission and an available fix, with one-tap coordinate copy and map launch for teammates or rescue handoff)<br>3. **Encrypted Delivery Receipts, History & Reliable Background BLE Discovery** (159-byte X25519 authenticated ACK with a 4-second BLE follow-up cooldown, Received/Sent history with cancel-pending support, full send/deliver/receive app notifications, and hardened lock-screen nearby discovery)<br>4. **Team Multi-Recipient Drops & Offline Walkie-Talkie Channel** (record once to fan out encrypted drops, or share an encrypted channel code for 2–8 nearby teammates with optional cryptographic leader knock-to-join and immediate key rotation on kick)<br>5. **Apple Watch Companion & Standalone Emergency Directory** (powered by our MIT-licensed 16-region + international 112 offline polygon dataset for zero-network rescue detection, wrist voice drops, and inbox review)<br>6. **Pro Reserved Personal 6-Digit Numbers & Team Leader Channels (hybrid anti-squatting moderation + 30-day grace protection), Pro Weak-Network Cloud Bridge, In-App Camera QR Scanner, Native iOS Phone Recents Integration & Disaster Low-Power Standby** |
| **v1.3** | Planned (Cross-Platform) | **Native Android Client** (`com.ultralowvoice.call`, registered on Google Play Console) with full iOS and Android interoperability for weak-link calls and offline voice drops |
| **Hardware Track (NDA)** | Partner Discussions | Dedicated long-range off-grid and cross-border companion hardware prototyping, field trials, and regulatory certification |

### Two-phone test for version 1.2

Version 1.2 is available to internal TestFlight testers. The public App Store version is 1.1. Testing requires iOS 15.1 or later.

The 2.88 kbps and under 3 MB/hour figures describe an earlier benchmark. Version 1.2 retains predictive compression and supports up to 16 layers on compatible phones. Traffic depends on layer count, redundancy and network overhead.

Tap a nearby name to call. The recipient can answer or decline. Check ringback, audio recovery and speech in both directions. Test translated captions and readout on iOS 18 or later.

[Try the two-phone test](./README.md). Check speech in both directions before testing translation. Say “I did not order sixteen tickets. I ordered sixty.” Compare the numbers and the negation in the transcript and translation. Report the phone models, iOS versions, audio outputs and which person lost sound. Please keep private conversations out of reports.

---

## 简体中文路线图

| 版本 | 可用功能与测试重点 |
| --- | --- |
| 1.0 初版测试 | 29.6 MB 端侧 C++17 语音引擎，2.88 kbps（每小时不足 3 MB）为早期测试条件。实际流量取决于编码层数、冗余和网络开销。 |
| App Store 1.1 | Obsidian 深色拨号界面、PushKit 与 CallKit 锁屏来电、仅限联系人防骚扰、15 秒加密留言和硬件验证中继。附近的 iPhone 可免费无网通话。拨出跨网通话需订阅 Pro，可输入 6 位数字或拨给已验证的联系人。 |
| TestFlight 1.2 · 内部测试 | 点附近的人直接拨出，对方接听或拒接。测试回铃音、音频中断恢复和双向收音。用 iOS 18 以上的设备测试翻译字幕和译文朗读。 |
| 后续计划 | 测试 Android 与 iOS 的通话和离线留言互通。另与合作伙伴评估远距离通信硬件。 |

### 1.2 测试版

1. 免提优先请求 48 kHz 收音，支持音量均衡和 VPIO 回声消除。
2. 获得授权和定位结果后，离线语音留言可附 GPS 坐标、海拔和电量。
3. 159 字节加密送达回执、留言记录、取消待发送、双向通知和后台蓝牙发现。
4. 小队语音群发与 2–8 人加密对讲，可启用队长入队审批。
5. Apple Watch 支持离线号码查询、语音留言和收件箱。
6. Pro 专属 6 位号码、小队频道和云端转发，另有二维码加好友、系统通话记录与低电量待机。

### 1.2 双机测试

1.2 目前开放 TestFlight 内部测试，尚未公开上架。需 iOS 15.1 以上。

1.2 沿用预测式压缩。两部手机都支持时，通话最高使用 16 层编码。

请用两部手机[按步骤测试](./README.zh-CN.md)。先确认两端都听得见人声，再让对方说「我没有订十六张，是六十张」，比对原文和译文的数字与否定词。记下手机型号、iOS 版本、音频输出和出问题的一端。反馈时请勿提供私人通话内容。

[Support / 技術支援 / 技术支持](https://leiedward.github.io/ultralow-voice-lab/support.html) · [liedward0122@gmail.com](mailto:liedward0122@gmail.com)

---

## Feedback & Feature Requests

Have field feedback from hiking, maritime, amateur radio, or emergency response teams? Open a discussion on GitHub or email [liedward0122@gmail.com](mailto:liedward0122@gmail.com).
