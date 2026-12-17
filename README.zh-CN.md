# UltraLow Voice

### 2.88 kbps 端对端加密语音通话、免 SIM 卡无网通信与弱网声学实测实验室

[![在线音频实测](https://img.shields.io/badge/在线试听-浏览器直接对比-0891b2?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![语音带宽](https://img.shields.io/badge/语音码率-2.88_kbps_%C2%B7_每小时_%3C3_MB-10b981?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![App Store](https://img.shields.io/badge/iOS_App_Store-UltraLow_Call_v1.1-2563eb?style=flat-square&logo=apple)](https://apps.apple.com/app/id6847125880)
[![v1.2.0 进度](https://img.shields.io/badge/v1.2.0-等待_App_Store_审核-f59e0b?style=flat-square&logo=apple)](./ROADMAP.md)
[![开源救难数据集](https://img.shields.io/badge/开源数据集-16_地区%2B国际_112_离线救难-6366f1?style=flat-square)](./datasets/offline-emergency-numbers/)
[![开源协议: MIT](https://img.shields.io/badge/开源实验室与数据集-MIT-64748b?style=flat-square)](./LICENSE)

**[English](./README.md) · [繁體中文](./README.zh-TW.md) · 简体中文 · [立即在浏览器盲听 23.5% 丢包实测音频](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)**

<p align="center">
  <img src="./docs/assets/diagrams/hero-banner.svg" alt="UltraLow Voice 工程基准对比：2.88 kbps 加密语音在 23.5% 突发丢包下保持清晰" width="100%" />
</p>

常见网络通话软件在带宽低于 16 kbps 或丢包超过 15% 时会迅速断成碎片。离线网状工具（Bridgefy、Briar、Meshtastic）只能发文字，不支持语音。离线户外地图能看轨迹，却没有队友间的无网语音通道。

**UltraLow Voice 将清晰的端对端加密语音压缩至 `2.88 kbps`（双向每小时不足 `3 MB`），整套神经语音引擎仅 `29.6 MB` 并在手机端侧运行**，实测在 **23.5% 连续突发丢包** 下仍能听清地址与数字。当基站与网络彻底中断，[**UltraLow Call iOS App**](https://apps.apple.com/app/id6847125880) 自动回退到 **免 SIM 卡附近实时通话**、**锁屏蓝牙接力加密留言**（15 秒密封加密语音不足 `4 KB`）与 **离线 GNSS 坐标求救**。

> **10 秒免安装验证：** 打开 [在线音频对比页](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)，直接试听同一句含地址与电话号码的语音在 **原始录音**、**传统 VoIP / Opus 16k**（严重掉字）与 **UltraLow 2.88 kbps 端对端加密输出**（23.5% 丢包清晰可辨）之间的差异。

---

## 实战场景：把声音带下山

<p align="center">
  <img src="./docs/assets/diagrams/trail-relay-story.svg" alt="把声音带下山：四步骤无信号口袋蓝牙山友接力与弱网云端盲桥接示意图" width="100%" />
</p>

下午四点四十分，主峰线起雾。队尾队员踩滑扭伤脚踝，落后领队二十分钟，手机右上角显示 **无服务**，所有常用聊天软件全停在红色感叹号。

1. **无信号小队确认位置**：领队开启专属频道（`YUSHAN`）并打开入队核准，点击核准后，双方在零信号环境下直接按住说话，确认亭子会合点。
2. **封装不足 `4 KB` 的语音与离线坐标**：队员录下 10 秒报平安（“脚扭到了，在 3.2K 亭子休息，电量剩 38%，晚点下山别担心”），手机直接把语音连同离线 GNSS 经纬度、海拔和电量一起端对端加密。
3. **口袋里自动接力**：十五分钟后，一名素昧平生的徒步者下山路过，两人都没掏出手机。锁屏状态下的后台蓝牙自动将密文复制到对方手机；路过者完全看不到发送方、坐标或语音内容。
4. **到达登山口 1 格信号送回家**：一个半小时后，徒步者走到登山口接到微弱的一格 4G，手机通过 Pro 赞助的零知识盲桥接自动把密文送回山下留守家人。家人用免费版即可直接收听清晰语音，并一键在地图打开精确坐标。

> 我们平时都会准备手电筒、充电宝和应急包，但等到地震断网或山里失联那一天，不可能当场才去下载离线通话工具。

---

## 现有工具的空白在哪里

| 能力维度 | 传统电信 / 普通 VoIP | 离线文字网状（Bridgefy / Briar / Meshtastic） | 离线户外地图 App | **UltraLow Voice** |
| :--- | :--- | :--- | :--- | :--- |
| **零信号附近语音** | 完全断讯（无服务） | 仅支持文字，无实时语音 | 无通话能力 | **免费蓝牙与近场直连通话＋小队加密对讲** |
| **锁屏离线接力** | 无 | 文字存储转发 | 无 | **15 秒加密语音（不足 4 KB）随路过手机自动接力** |
| **极端弱网（20%+ 丢包）** | 掉字卡顿、难以辨识 | 延迟文字 | 无 | **`2.88 kbps` 保持清晰（实测 23.5% 突发丢包）** |
| **每小时双向流量** | 约 28–58 MB | 不适用 | 地图瓦片下载 | **不足 `3 MB/小时`（100 MB 可通话超 35 小时）** |
| **手机号与账号门槛** | 需绑定 SIM 卡与号码 | 视产品而定 | 需注册账号 | **免 SIM 卡、免手机号、云端零通联记录** |
| **离线救难上下文** | 无信号即失效 | 手动输入坐标 | 仅本机显示坐标 | **加密语音自动附带离线 GNSS 坐标、海拔与电量** |

---

## 三层离线与弱网系统架构

<p align="center">
  <img src="./docs/assets/diagrams/architecture-layers.svg" alt="UltraLow Voice 三层系统架构图：零信号近场、2.88 kbps 弱网端对端加密管线与 MIT 开源实验室" width="100%" />
</p>

## 核心工程原理

### 1. 为何 `2.88 kbps` 能扛住 `23.5%` 连续丢包
传统波形编解码器（G.711 与常规 Opus 配置）将大量码率消耗在样本级波形重建上，在 15–25% 突发丢包下会迅速碎裂。UltraLow Voice 在端侧采用神经 **残差向量量化（RVQ）** 声学语义编码，并在后续封包中携带粗层语义冗余（`redundancy_depth`）。即便连续丢包，解码端仍能完整还原地址、数字与自然语调，并将双向流量控制在 **每小时不足 3 MB**。

### 2. 免账号密码学身份与盲转中继
全部密钥在设备端本地生成，无需手机号、邮箱或云端账号库。
- **端对端加密（E2EE）**：X25519 密钥协商搭配 **ChaCha20-Poly1305 AEAD** 逐帧加密与 **60 位安全码** 校验。
- **默认仅限联系人防骚扰**：陌生人无法直接呼叫，须扫码加好友或使用临时 6 位房间码。
- **零日志盲转中继**：中继节点仅转发密文，无解密密钥且不记录通联日志，并通过 Apple App Attest 硬件校验阻断滥用。

### 3. 口袋模式蓝牙语音接力与离线 GNSS
普通录音动辄数百 KB，难以在徒步擦肩而过的数秒内通过后台蓝牙完成交换。将 15 秒加密语音压缩至 **不足 4 KB** 后，手机放在口袋锁屏状态即可自动存储转发。
- **免 SIM 卡 GNSS 定位**：直接读取设备卫星芯片经纬度、海拔与剩余电量，完全不依赖蜂窝网络或 Wi-Fi。
- **弱网云端代转桥接与加密送达回执（v1.2.0）**：小队中任意 Pro 成员抵达 1 格微弱信号区时，手机会自动将加密语音包转发上云，中继者全程无法解密语音和位置；收件方解密后会通过蓝牙或弱网自动回传 159 字节 X25519 认证回执通知寄件方。

### 4. 可复现的 920 MHz ISM / LoRa FHSS 物理层实验室（MIT 开源）
仓库内置 [`backend/channel_sim.py`](./backend/channel_sim.py)，支持弱网突发衰落仿真与 **920–925 MHz ISM（NCC LP0002 §5.8.1.5）** 10 信道跳频（FHSS）、单频驻留时间校验（`<= 400 ms`）以及 LoRa SF9 / SF10 视距链路预算分析（`150.0–152.5 dB`）。

---

## 现在就能克隆与直接复用的两项 MIT 开源资产

### 1. 本地弱网与 920 MHz 射频语音仿真实验室（`backend/` + `frontend/`）
在本地浏览器对比 Kyutai Mimi RVQ、Opus 16k 与 G.711，自由调节带宽上限、突发丢包、衰落模型、LoRa SF9/SF10 跳频预设，并附带局域网按住说话测试室。

运行要求：Python 3.10+、Node.js 18+、`ffmpeg`。

```bash
git clone https://github.com/LeiEdward/ultralow-voice-lab.git
cd ultralow-voice-lab
./start.sh
```

启动后访问 `http://localhost:5173` 即可测试。

### 2. 多地区离线紧急救难号码与多边形定位数据集（[`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/)）
断网或跨境户外时，在线逆地理编码 API 会全部失效。我们将 **16 个国家／地区的 WGS84 粗略边界多边形＋国际 GSM 112 备援（共 17 组）、紧急救援号码、JSON Schema，以及零依赖 Python 与 TypeScript 射线法解析器** 以 MIT 协议开源。

数据集特别补充了普通号码表容易遗漏的山难差异（日本山岳搜救由警察 `110` 统筹、医疗急救拨 `119`；瑞士 Rega 直升机山难直拨 `1414`；奥地利 Bergrettung 直拨 `140`；香港郊野公园拨 `999`、无本网信号可试 `112`）。

```bash
# 不联网、仅凭原始 GPS 经纬度离线解析所在地区与紧急救援号码
python3 datasets/offline-emergency-numbers/resolver.py 35.3606 138.7274
# 输出 JSON -> isoCode: "JP", primary: "119", secondary: "110" (山岳搜救) / "118" (海上保安厅)

# 运行全部 20 组山峰、边界顶点与异常输入自动化测试
python3 -m unittest discover -s datasets/offline-emergency-numbers -v
```

> **欢迎贡献 Pull Request：** 欢迎向 [`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/README.md) 补充更多国家、海岛或经官方核实的山岳救援专线。

---

## UltraLow Call iOS App（已上架 App Store）

[**前往 App Store 下载 UltraLow Call（v1.1）**](https://apps.apple.com/app/id6847125880)：免 SIM 卡附近无网通话与锁屏语音留言免费使用；可选 Pro 订阅（含 7 天免费试用）开启 `2.88 kbps` 跨网弱信号加密通话。

*以下界面截图为 **v1.2.0** 预览（已提交 App Store 等待审核中）。*

<table>
  <tr>
    <td width="25%"><img src="./docs/assets/screenshots/zh_01_dialpad.png" alt="超低信号拨号键盘" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/zh_02_offline.png" alt="无信号免费通话、小队对讲与锁屏留言" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/zh_03_team_ptt.png" alt="小队无网加密对讲机与频道二维码" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/zh_04_emergency.png" alt="自动识别各国紧急求救号码" width="100%" /></td>
  </tr>
</table>

### 产品路线图（[`ROADMAP.md`](./ROADMAP.md)）

- **v1.1（已上架 App Store）**：Obsidian 深色原生拨号键盘、PushKit + CallKit 锁屏来电响铃、默认仅限联系人防骚扰、免费附近无网实时通话、锁屏蓝牙加密留言接力与硬件认证防滥用中继。
- **v1.2.0（已提交 App Store，等待审核中）**：免提 48 kHz 录音与通话音质升级（8 帧因果神经编码＋VPIO 回声消除）、无网语音自动附带离线 GPS 坐标／海拔／电量、159 字节 X25519 送达回执与 4 秒蓝牙快速回传、语音留言记录（已收到／已寄出与取消待发送）、发送／送达／收到双向通知、后台蓝牙搜索附近的人稳定性强化、小队多人语音群发、小队无网对讲频道（2–8 人，支持小队长密码学敲门核准与移出轮换密钥）、Pro 专属保留 6 码与小队长频道（混合防抢注审核＋到期 30 天宽限保留）、Apple Watch 伴随与独立紧急求救目录、Pro 弱网云端代转桥接、应用内相机扫码加好友、系统通话记录集成与灾难低电量待机模式。
- **v1.3（下一阶段）**：原生 Android 版（`com.ultralowvoice.call`，已完成 Google Play Console 建档），实现双平台弱网加密通话与无网语音接力互通。
- **专属通信硬件轨道（NDA）**：远距离离线与跨国伴随通信硬件规格已定案，面向硬件 OEM、芯片商与赞助伙伴开放 NDA 原型合作。联系邮箱：[liedward0122@gmail.com](mailto:liedward0122@gmail.com)。

---

## 开源边界、安全回报与许可说明

- **MIT 开源范围**：弱网与 920 MHz 射频仿真实验室（`backend/`、`frontend/`、`scripts/`）、静态试听页（`docs/`）以及离线紧急救难号码数据集与解析器（`datasets/offline-emergency-numbers/`）。详见 [`LICENSE`](./LICENSE) 与 [`CONTRIBUTING.md`](./CONTRIBUTING.md)。
- **商业闭源范围**：29.6 MB 端侧 C++17 语音引擎、商业移动端 App（`UltraLow Call`）与 NDA 伴随硬件方案维护在私有仓库。
- **安全与第三方声明**：漏洞请通过 [`SECURITY.md`](./SECURITY.md) 私密渠道反馈；第三方开源模型与数据集许可（Kyutai Mimi `CC-BY-4.0`、LibriTTS-R `CC-BY-4.0`、AISHELL-3 `Apache-2.0`）见 [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md)。
- **射频合规声明**：本仓库射频信道仿真仅供实验室评估与研究，不替代 NCC、FCC 或 ETSI 硬件认证。
- **隐私与支持**：[隐私政策](https://leiedward.github.io/ultralow-voice-lab/privacy.html) · [使用条款](https://leiedward.github.io/ultralow-voice-lab/terms.html) · [技术支持](https://leiedward.github.io/ultralow-voice-lab/support.html) · 联系邮箱：[liedward0122@gmail.com](mailto:liedward0122@gmail.com)
