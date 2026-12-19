# UltraLow Voice

### 端對端加密語音通話、免 SIM 卡無網通訊與弱網聲學實驗室

[![線上音訊實測](https://img.shields.io/badge/線上試聽-瀏覽器直接對比-0891b2?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![Lab audio](https://img.shields.io/badge/Audio_sample-2.88_kbps-10b981?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![App Store](https://img.shields.io/badge/iOS_App_Store-UltraLow_Call_v1.1-2563eb?style=flat-square&logo=apple)](https://apps.apple.com/app/id6847125880)
[![TestFlight](https://img.shields.io/badge/TestFlight-1.2-0369a1?style=flat-square&logo=apple)](./ROADMAP.md)
[![開源救難資料集](https://img.shields.io/badge/開源資料集-16_地區%2B國際_112_離線救難-6366f1?style=flat-square)](./datasets/offline-emergency-numbers/)
[![授權條款: MIT](https://img.shields.io/badge/開源實驗室與資料集-MIT-64748b?style=flat-square)](./LICENSE)

**[English](./README.md) · 繁體中文 · [简体中文](./README.zh-CN.md) · [立即在瀏覽器試聽 23.5% 丟包實測音檔](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)**

[試聽同一句話](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)，比較原音、Opus 和 UltraLow 的錄音，看看丟包後還能聽清楚哪些地址和電話號碼。也可以下載下方的 MIT 開源語音實驗室，自己調整頻寬和丟包率。

**下圖是早期實驗數據。** 2.88 kbps 試聽檔使用 29.6 MB 引擎，模擬 23.5% 突發丟包。圖中的流量數字只適用於當時的設定。1.2 已換用不同的模型，通話中會調整編碼層數。

<p align="center">
  <img src="./docs/assets/diagrams/hero-banner.svg" alt="UltraLow Voice 工程基準對比：2.88 kbps 加密語音在 23.5% 突發丟包下維持清晰" width="100%" />
</p>

## iPhone 版 UltraLow Call

| 版本 | 功能 |
| --- | --- |
| [App Store 1.1](https://apps.apple.com/app/id6847125880) | 兩支 iPhone 在附近，沒有網際網路也能免費通話。撥出跨網通話需訂閱 UltraLow Call Pro，可輸入同一組 6 碼或撥給已驗證的聯絡人。 |
| **TestFlight 1.2 · 內部測試** | 點附近的人就能撥出，對方可以接聽或拒接。這版著重測試切換音訊輸出後的人聲恢復與即時翻譯字幕。需 iOS 15.1 以上。 |

### 用兩支裝有 1.2 測試版的 iPhone 測試

1. 斷網前先完成啟用，允許使用麥克風、藍牙和區域網路。兩支手機都保持 Wi-Fi、藍牙開啟，進入「無網」。若對方處於藍牙待機，請對方點通知開啟 App，再接聽來電。
2. 輪流說話，切換聽筒、擴音和耳機。若聽不到人聲，看看雙方的音量條有沒有動，記下約四秒後是否出現收音、傳送或接收提示。
3. **即時翻譯**需 iOS 18 以上及裝置支援的語言組合。先下載語言，徵得對方同意後，允許語音辨識並設定「對方說」和「翻譯成」。通話畫面請留在前景。擴音時只顯示字幕，切回聽筒或耳機後可開啟「朗讀完整譯文」。數字和否定詞請向對方確認。

下圖為英文示意圖，1.2 實際介面為繁體中文。姓名、對話與字幕均為示例。

[版本紀錄與測試計畫](./ROADMAP.md) · [技術支援](https://leiedward.github.io/ultralow-voice-lab/support.html)

<table>
  <tr>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/01-nearby.jpg" alt="「無網」裡的附近名單" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/02-live-translation.jpg" alt="通話中的翻譯字幕示例" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/03-incoming.jpg" alt="附近來電的接聽與拒接選項" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/04-team.jpg" alt="小隊無網對講" width="100%" /></td>
  </tr>
</table>

### 1.2 測試版功能

- **通話。** 跨網通話可用深色撥號鍵盤、6 碼房間與聯絡人名片，並整合 PushKit 與 CallKit。附近通話走本機無線連線。1.2 撥出後有回鈴音，對方能接聽或拒接。
- **留言。** 錄一段最長 15 秒的語音給一位或多位收件人。可查看已寄出、已收到紀錄，取消待傳送的留言或等候回執。配對的 Apple Watch 也能錄製報平安語音，交由 iPhone 傳送。
- **小隊。** 掃描 QR Code 加入 2–8 人的對講頻道，按住說話。隊長可核准入隊。Pro 支援保留個人號碼和小隊長頻道。[產品路線圖](./ROADMAP.md)另列省電待機、Android 和通訊硬體計畫。

---

## 把聲音帶下山

<p align="center">
  <img src="./docs/assets/diagrams/trail-relay-story.svg" alt="把聲音帶下山：四步驟免訊號口袋藍牙山友接力與弱網雲端盲橋接示意圖" width="100%" />
</p>

**登山情境。** 下午四點四十分，玉山主峰線起霧。隊尾山友踩滑扭傷腳踝，落後領隊二十分鐘，手機顯示「沒有服務」。

1. **小隊確認位置。** 領隊開啟 `YUSHAN` 頻道，核准附近隊員入隊。還在無線範圍內的人可以按住說話，約好會合點。
2. **錄下語音和位置。** 隊員錄下「我在 3.2K 涼亭休息，腳扭到了，手機剩 38%」，選擇附上 GNSS 經緯度、海拔與電量，再一起加密。
3. **路過手機接力。** 十五分鐘後，一名山友經過涼亭。雙方都允許背景藍牙轉傳時，手機在鎖定狀態下也有機會交換加密留言。協助轉傳的人無法播放錄音。
4. **登山口恢復訊號。** 開啟雲端代轉且符合條件的手機恢復連線後，可以上傳加密留言。家人收到後可收聽、查看附上的位置，手機再回傳送達回執。

> 出發前先連網完成啟用。接力需要遇到參與轉傳的裝置，有足夠時間交換資料，還要找到通往收件人的路徑。「已寄出」仍有可能在等候送達。

## 依連線狀況選擇通訊方式

| 情境 | 功能 | 需要的條件 |
| --- | --- | --- |
| 附近兩人都沒有網路 | 無網直接通話 | 雙方開啟 Wi-Fi 和藍牙，允許區域網路 |
| 小隊成員在無線範圍內 | 小隊對講 | 進入相同頻道，輪流按住說話 |
| 雙方在不同時間經過 | 加密語音留言接力 | 途中遇到協助轉傳的手機，之後能連到收件人 |
| 遠方親友只剩微弱訊號 | 6 碼房間或已驗證聯絡人 | 雙方連網，撥出方訂閱 Pro |
| 想告訴隊友所在位置 | 留言附上 GNSS 資料 | 開啟定位、取得座標，等候留言送達 |
| 沒網路時查詢號碼 | 內建離線號碼表 | 可在本機查詢。撥打仍需使用系統電話服務。 |

---

## 三層離線與弱網系統架構

<p align="center">
  <img src="./docs/assets/diagrams/architecture-layers.svg" alt="UltraLow Voice 三層系統架構圖：零訊號近場、2.88 kbps 弱網端對端加密管線與 MIT 開源實驗室" width="100%" />
</p>

## 核心工程原理

### 1. RVQ 語音編碼與突發丟包

編碼器用殘差向量量化（RVQ）把每一幀語音轉成多層索引。後面的封包可夾帶前幾幀較粗略的聲音資訊。在實驗室調整 `redundancy_depth`，就能聽出後續封包可以補回多少內容。如果連備援封包也遺失，仍會掉字。

原試聽範例以 2.88 kbps 雙向連續傳送一小時，兩邊的純語音資料合計 **2.592 MB**。按原圖的設定計算，Opus 32 kbps 為 28.8 MB，G.711 64 kbps 為 57.6 MB。這些估算未計入封包標頭、備援資料和其他傳輸開銷。

1.2 保留預測式壓縮。雙方裝置相容時，可從 8 層切換到 16 層。封裝的模型與預測器合計 **105.4 MB**。雙向通話模擬測試刻意漏掉第一個 16 層封包，兩個方向都能補回。每次測試的播放端與語音辨識端都收到相同的 46,080 個取樣。實機收音與翻譯準確度仍待驗證。

### 2. 本機身分與加密通話

裝置在本機產生身分，不需提供電話號碼或電子信箱。雙方可以掃描 QR Code 交換名片，跨網通話也能使用 6 碼房間。通話使用 X25519 與 ChaCha20-Poly1305，雙方可比對 **60 碼安全碼**。中繼站轉送加密封包，並使用 Apple App Attest 協助管控存取。

### 3. 口袋模式藍牙語音接力與離線 GNSS

每則留言最長 15 秒，密封後的封包上限為 4,096 位元組。寄件人可選擇附上 GNSS 經緯度、海拔與電量。收件端收到後會回傳 159 位元組的加密回執。回執只表示留言送達，無法判斷對方是否已收聽。背景藍牙接力受權限、無線環境與 iOS 分配的執行時間影響。

### 4. 920 MHz ISM 與 LoRa FHSS 射頻實驗室

[通道模擬器](./backend/channel_sim.py)結合頻寬上限與雙狀態 Gilbert 丟包模型。你可以測試 920–925 MHz 模擬頻段、SF9 與 SF10 預設、10 頻道跳頻和 400 毫秒單頻停留時間檢核。每次只改一個設定，再比較同一段錄音中的哪些數字還聽得清楚。

---

## 在本機執行

### 1. 本機弱網與 920 MHz 射頻語音模擬實驗室（`backend/` + `frontend/`）
支援在瀏覽器進行 Kyutai Mimi RVQ、Opus 16k 與 G.711 的本機 A/B 實測，自由調整頻寬上限、突發丟包、衰落模型、LoRa SF9/SF10 跳頻預設，以及區域網路按住說話測試室。

環境需求：Python 3.10+、Node.js 18+、`ffmpeg`。

```bash
git clone https://github.com/LeiEdward/ultralow-voice-lab.git
cd ultralow-voice-lab
./start.sh
```

前後端啟動後，開啟 [localhost:5173](http://localhost:5173)。

### 2. 多國離線緊急救難號碼與多邊形定位資料集（[`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/)）

MIT 授權的 [WGS84 多邊形資料集](./datasets/offline-emergency-numbers/emergency_numbers.json)收錄 **16 個地區與一筆國際備用紀錄**。使用 [Python](./datasets/offline-emergency-numbers/resolver.py) 或 [TypeScript](./datasets/offline-emergency-numbers/resolver.ts) 射線法解析器即可離線查詢。[JSON Schema](./datasets/offline-emergency-numbers/schema.json) 和測試涵蓋資料結構、20 組座標、多邊形邊界與無效輸入。地區邊界為概略範圍，出發前請向當地主管機關核對號碼。

```bash
# 不連網、僅靠原始 GPS 經緯度反查所在國家與山難救護號碼
python3 datasets/offline-emergency-numbers/resolver.py 23.4700 120.9573
# 範例資料回傳地區代碼 TW

# 執行全部 20 組百岳／跨國峰頂／邊界與異常輸入自動化測試
python3 -m unittest discover -s datasets/offline-emergency-numbers -v
```

> **歡迎提交 Pull Request：** 歡迎補充其他國家、離島或經官方確認的山難專線到 [`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/README.md)。

### 產品路線圖（[`ROADMAP.md`](./ROADMAP.md)）

[版本紀錄](./ROADMAP.md)收錄早期語音測試、App Store 1.1、TestFlight 1.2 和 Android 互通測試計畫。[先前的 iPhone 截圖](./docs/assets/screenshots/)也保留供比對。若有意合作開發長距離通訊硬體，歡迎[來信洽談](mailto:liedward0122@gmail.com)。

---

## 開源邊界、資安回報與授權聲明

- **MIT 開源範圍**：弱網與 920 MHz 射頻模擬實驗室（`backend/`、`frontend/`、`scripts/`）、靜態試聽網頁（`docs/`）與離線緊急救難號碼資料集／解析器（`datasets/offline-emergency-numbers/`）。詳見 [`LICENSE`](./LICENSE) 與 [`CONTRIBUTING.md`](./CONTRIBUTING.md)。
- **商業閉源範圍**：裝置端 C++17 語音引擎、商業行動端 App（`UltraLow Call`）與 NDA 硬體設計檔維護於私有儲存庫。
- **資安與第三方聲明**：漏洞回報請循 [`SECURITY.md`](./SECURITY.md) 私密管道；第三方開源模型與語料授權（Kyutai Mimi `CC-BY-4.0`、LibriTTS-R `CC-BY-4.0`、AISHELL-3 `Apache-2.0`）載明於 [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md)。
- **射頻合規聲明**：本專案射頻通道模擬僅供實驗室評估與教學，不取代 NCC、FCC 或 ETSI 硬體型式認證。
- **隱私與支援**：[隱私權政策](https://leiedward.github.io/ultralow-voice-lab/privacy.html) · [使用條款](https://leiedward.github.io/ultralow-voice-lab/terms.html) · [技術支援](https://leiedward.github.io/ultralow-voice-lab/support.html) · 聯絡信箱：[liedward0122@gmail.com](mailto:liedward0122@gmail.com)
