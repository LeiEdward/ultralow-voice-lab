# UltraLow Voice

### 2.88 kbps 端對端加密語音通話、免 SIM 卡無網通訊與弱網聲學實測實驗室

[![線上音訊實測](https://img.shields.io/badge/線上試聽-瀏覽器直接對比-0891b2?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![語音頻寬](https://img.shields.io/badge/語音位元率-2.88_kbps_%C2%B7_每小時_%3C3_MB-10b981?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![App Store](https://img.shields.io/badge/iOS_App_Store-UltraLow_Call_v1.1-2563eb?style=flat-square&logo=apple)](https://apps.apple.com/app/id6847125880)
[![v1.2.0 進度](https://img.shields.io/badge/v1.2.0-等待_App_Store_審查-f59e0b?style=flat-square&logo=apple)](./ROADMAP.md)
[![開源救難資料集](https://img.shields.io/badge/開源資料集-16_地區%2B國際_112_離線救難-6366f1?style=flat-square)](./datasets/offline-emergency-numbers/)
[![授權條款: MIT](https://img.shields.io/badge/開源實驗室與資料集-MIT-64748b?style=flat-square)](./LICENSE)

**[English](./README.md) · 繁體中文 · [简体中文](./README.zh-CN.md) · [立即在瀏覽器盲聽 23.5% 丟包實測音檔](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)**

<p align="center">
  <img src="./docs/assets/diagrams/hero-banner.svg" alt="UltraLow Voice 工程基準對比：2.88 kbps 加密語音在 23.5% 突發丟包下維持清晰" width="100%" />
</p>

一般網路通話軟體在頻寬低於 16 kbps 或丟包超過 15% 就會斷成碎片。無網網狀工具（Bridgefy、Briar、Meshtastic）只能傳文字，無法講語音。離線登山地圖能看軌跡，卻沒有隊友間的無網語音通道。

**UltraLow Voice 將清晰的端對端加密語音壓縮至 `2.88 kbps`（雙向每小時不到 `3 MB`），整套神經語音引擎僅 `29.6 MB` 並在手機本機運行**，實測在 **23.5% 連續突發丟包** 下仍能聽清地址與數字。當基地台與網路徹底中斷，[**UltraLow Call iOS App**](https://apps.apple.com/app/id6847125880) 會退回 **免 SIM 卡附近即時通話**、**螢幕鎖定藍牙接力加密留言**（15 秒密封加密語音不到 `4 KB`）與 **離線 GNSS 座標求救**。

> **10 秒免安裝驗證：** 打開 [線上音訊對比頁](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)，直接試聽同一句含地址與電話號碼的語音在 **原始錄音**、**傳統 VoIP / Opus 16k**（嚴重掉字）與 **UltraLow 2.88 kbps 端對端加密輸出**（23.5% 丟包完整清晰）之間的差異。

---

## 實戰場景：把聲音帶下山

<p align="center">
  <img src="./docs/assets/diagrams/trail-relay-story.svg" alt="把聲音帶下山：四步驟免訊號口袋藍牙山友接力與弱網雲端盲橋接示意圖" width="100%" />
</p>

下午四點四十分，玉山主峰線起霧。隊尾山友踩滑扭傷腳踝，落後領隊二十分鐘，手機右上角顯示 **沒有服務**，所有通訊軟體全卡在紅色驚嘆號。

1. **免訊號小隊確認位置**：領隊開啟專屬頻道（`YUSHAN`）並啟用入隊核准，點選核准後，雙方在零訊號環境直接按住說話，確認涼亭會合點。
2. **封裝不到 `4 KB` 的語音與離線座標**：隊員錄下 10 秒報平安（「腳扭到了，在 3.2K 涼亭休息，手機剩 38%，晚點下山別擔心」），手機直接將語音連同離線 GNSS 經緯度、海拔與電量一起端對端加密。
3. **口袋裡悄悄接力**：十五分鐘後，一名素昧平生的山友下山經過涼亭，兩人都沒掏出手機。螢幕鎖定狀態下的背景藍牙自動將密文複製到對方手機；路過山友完全看不到寄件人、座標或語音內容。
4. **走出登山口 1 格訊號送回家**：一個半小時後，山友抵達登山口收到微弱的一格 4G，手機透過 Pro 贊助的零知識盲橋接自動將密文送回台北留守家人。家人使用免費版即可直接點開收聽清晰語音，並一鍵在地圖打開精準座標。

> 我們家裡都有手電筒、行動電源跟礦泉水，但等到地震斷網或山裡無訊號那一天，不可能當場才下載離線通話工具。

---

## 現有工具的斷層在哪裡

| 能力維度 | 傳統電信 / 一般 VoIP | 離線文字網狀（Bridgefy / Briar / Meshtastic） | 離線登山地圖 App | **UltraLow Voice** |
| :--- | :--- | :--- | :--- | :--- |
| **零訊號附近語音** | 完全斷訊（無服務） | 僅能傳文字，無即時語音 | 無通話能力 | **免費藍牙與近場直連通話＋小隊加密對講** |
| **螢幕鎖定離線接力** | 無 | 文字儲存轉發 | 無 | **15 秒加密語音（不到 4 KB）隨路過手機自動接力** |
| **極端弱網（20%+ 丟包）** | 掉字卡頓、無法辨識 | 延遲文字 | 無 | **`2.88 kbps` 仍保持清晰（實測 23.5% 突發丟包）** |
| **每小時雙向流量** | 約 28–58 MB | 不適用 | 圖磚下載 | **不到 `3 MB/小時`（100 MB 可講超過 35 小時）** |
| **門號與帳號門檻** | 須綁 SIM 卡與門號 | 視產品而定 | 須註冊帳號 | **免 SIM 卡、免門號、雲端零通聯紀錄** |
| **離線救難資訊** | 無訊號即失效 | 手動輸入座標 | 僅本機顯示座標 | **加密語音自動夾帶離線 GNSS 座標、海拔與電量** |

---

## 三層離線與弱網系統架構

<p align="center">
  <img src="./docs/assets/diagrams/architecture-layers.svg" alt="UltraLow Voice 三層系統架構圖：零訊號近場、2.88 kbps 弱網端對端加密管線與 MIT 開源實驗室" width="100%" />
</p>

## 核心工程原理

### 1. 為何 `2.88 kbps` 能扛住 `23.5%` 連續丟包
傳統波形編解碼器（G.711 與常規 Opus 設定）把大量頻寬花在重建波形細節，一旦發生 15–25% 突發丟包就會產生明顯斷裂。UltraLow Voice 改採裝置端神經 **殘差向量量化（RVQ）** 聲學語意編碼，並在後續封包夾帶粗層語意冗餘（`redundancy_depth`）。即使連續數個封包遺失，接收端仍能完整還原地址、數字與自然語氣，並將雙向流量壓在 **每小時不到 3 MB**。

### 2. 免帳號密碼學身分與盲轉中繼
所有金鑰都在裝置本機產生，系統不收集手機號碼、Email 或通話對象。
- **端對端加密（E2EE）**：以 X25519 協商通話金鑰，搭配 **ChaCha20-Poly1305 AEAD** 逐幀加密與 **60 碼安全碼** 防中間人攻擊。
- **預設僅限聯絡人防騷擾**：陌生人無法直接撥入，必須互掃名片成為聯絡人或使用一次性 6 碼房間。
- **零日誌盲轉中繼**：中繼伺服器僅轉送密文封包、無解密金鑰且不留通聯紀錄，並透過 Apple App Attest 硬體安全晶片驗證阻擋惡意灌水。

### 3. 口袋模式藍牙語音接力與離線 GNSS
一般錄音檔動輒數百 KB，難以在山友擦身而過的幾秒內透過背景藍牙交換。將 15 秒加密語音壓縮到 **不到 4 KB** 後，手機放進口袋螢幕鎖定也能自動接力轉傳。
- **免 SIM 卡 GNSS 定位**：直接讀取手機衛星晶片經緯度、海拔與剩餘電量，完全不需要行動網路或 Wi-Fi。
- **弱網雲端代轉橋接與加密已送達回執（v1.2.0）**：當小隊任一位 Pro 成員走到僅剩 1 格微弱訊號處，手機會將加密語音包代轉上雲，中繼者全程無法解密內容與座標；收件人解密後會透過藍牙或弱網自動回傳 159 位元組 X25519 驗證回執通知寄件者。

### 4. 可重現的 920 MHz ISM / LoRa FHSS 物理層實驗室（MIT 開源）
本專案內建 [`backend/channel_sim.py`](./backend/channel_sim.py)，可直接模擬弱網突發衰落與 **台灣 NCC LP0002 §5.8.1.5** 920–925 MHz 免執照頻段規範：10 頻道跳頻（FHSS）、單頻停留時間檢核（`<= 400 ms`）與 LoRa SF9 / SF10 視距鏈路預算（`150.0–152.5 dB`）。

---

## 現在就能複製並直接套用的兩項 MIT 開源資產

### 1. 本機弱網與 920 MHz 射頻語音模擬實驗室（`backend/` + `frontend/`）
支援在瀏覽器進行 Kyutai Mimi RVQ、Opus 16k 與 G.711 的本機 A/B 實測，自由調整頻寬上限、突發丟包、衰落模型、LoRa SF9/SF10 跳頻預設，以及區域網路按住說話測試室。

環境需求：Python 3.10+、Node.js 18+、`ffmpeg`。

```bash
git clone https://github.com/LeiEdward/ultralow-voice-lab.git
cd ultralow-voice-lab
./start.sh
```

啟動後開啟 `http://localhost:5173` 即可開始測試。

### 2. 多國離線緊急救難號碼與多邊形定位資料集（[`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/)）
斷網與跨國登山時，雲端反向地理編碼 API 會全面失效。我們將 **16 個國家／地區的 WGS84 粗略國界多邊形＋國際 GSM 112 備援（共 17 組）、緊急救難號碼、JSON Schema，以及零相依 Python 與 TypeScript 射線法解析器** 以 MIT 條款完整開源。

資料集特別收錄一般國碼表經常遺漏的山難差異（日本山岳遭難由警察 `110` 主責、急救打 `119`；瑞士 Rega 直升機山難直撥 `1414`；奧地利 Bergrettung 直撥 `140`；台灣山難與救護打 `119`，本機無訊號改試跨業者 `112`）。

```bash
# 不連網、僅靠原始 GPS 經緯度反查所在國家與山難救護號碼
python3 datasets/offline-emergency-numbers/resolver.py 23.4700 120.9573
# 輸出 JSON -> isoCode: "TW", primary: "119"（消防救護／山難搜救），secondary: 110 / 112

# 執行全部 20 組百岳／跨國峰頂／邊界與異常輸入自動化測試
python3 -m unittest discover -s datasets/offline-emergency-numbers -v
```

> **歡迎提交 Pull Request：** 歡迎補充其他國家、離島或經官方確認的山難專線到 [`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/README.md)。

---

## UltraLow Call iOS App（已上架 App Store）

[**前往 App Store 下載 UltraLow Call（v1.1）**](https://apps.apple.com/app/id6847125880)：免 SIM 卡附近無網通話與螢幕鎖定語音留言免費使用；選配 Pro 訂閱（含 7 天免費試用）可開啟 `2.88 kbps` 跨網弱訊號加密通話。

*以下介面截圖為 **v1.2.0** 預覽（已送交 App Store 等待審查中）。*

<table>
  <tr>
    <td width="25%"><img src="./docs/assets/screenshots/zh_01_dialpad.png" alt="超低訊號撥號鍵盤" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/zh_02_offline.png" alt="沒訊號免費通話、小隊對講與螢幕鎖定留言" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/zh_03_team_ptt.png" alt="小隊無網加密對講機與頻道 QR Code" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/zh_04_emergency.png" alt="自動偵測各國緊急求救號碼" width="100%" /></td>
  </tr>
</table>

### 產品路線圖（[`ROADMAP.md`](./ROADMAP.md)）

- **v1.1（已上架 App Store）**：Obsidian 深色原生撥號鍵盤、PushKit + CallKit 螢幕鎖定來電響鈴、預設僅限聯絡人防騷擾、免費附近無網即時通話、螢幕鎖定藍牙加密留言接力與硬體驗證防濫用中繼。
- **v1.2.0（已送交 App Store，等待審查中）**：免持 48 kHz 收音與通話音質升級（8 幀因果神經編碼＋VPIO 回音消除）、無網語音自動附帶離線 GPS 座標／海拔／電量、159 位元組 X25519 已送達回執與 4 秒藍牙快速回傳、語音留言紀錄（已收到／已寄出與取消待傳送）、寄出／送達／收到雙向 App 通知、背景藍牙搜尋附近的人穩定度強化、小隊多人語音群發、小隊無網對講頻道（2–8 人，支援小隊長密碼學敲門核准與移出輪換金鑰）、Pro 專屬保留 6 碼與小隊長頻道（混合防搶註審核＋到期 30 天寬限保留）、Apple Watch 伴隨與獨立各國緊急救難號碼表、Pro 弱網雲端代轉橋接、App 內相機掃描 QR Code 加好友、整合 iPhone 原生通話紀錄與災難低電量待機模式。
- **v1.3（下一階段）**：原生 Android 版（`com.ultralowvoice.call`，已完成 Google Play Console 建檔），與 iOS 雙平台加密通話與無網接力完全互通。
- **專屬通訊硬體軌道（NDA）**：長距離離線與跨國伴隨通訊硬體規格已定案，開放硬體 OEM、晶片商與贊助夥伴於 NDA 下洽談原型合作。請寄信至 [liedward0122@gmail.com](mailto:liedward0122@gmail.com)。

---

## 開源邊界、資安回報與授權聲明

- **MIT 開源範圍**：弱網與 920 MHz 射頻模擬實驗室（`backend/`、`frontend/`、`scripts/`）、靜態試聽網頁（`docs/`）與離線緊急救難號碼資料集／解析器（`datasets/offline-emergency-numbers/`）。詳見 [`LICENSE`](./LICENSE) 與 [`CONTRIBUTING.md`](./CONTRIBUTING.md)。
- **商業閉源範圍**：29.6 MB 裝置端 C++17 語音引擎、商業行動端 App（`UltraLow Call`）與 NDA 硬體設計檔維護於私有儲存庫。
- **資安與第三方聲明**：漏洞回報請循 [`SECURITY.md`](./SECURITY.md) 私密管道；第三方開源模型與語料授權（Kyutai Mimi `CC-BY-4.0`、LibriTTS-R `CC-BY-4.0`、AISHELL-3 `Apache-2.0`）載明於 [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md)。
- **射頻合規聲明**：本專案射頻通道模擬僅供實驗室評估與教學，不取代 NCC、FCC 或 ETSI 硬體型式認證。
- **隱私與支援**：[隱私權政策](https://leiedward.github.io/ultralow-voice-lab/privacy.html) · [使用條款](https://leiedward.github.io/ultralow-voice-lab/terms.html) · [技術支援](https://leiedward.github.io/ultralow-voice-lab/support.html) · 聯絡信箱：[liedward0122@gmail.com](mailto:liedward0122@gmail.com)
