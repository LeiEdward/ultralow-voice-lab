# UltraLow Voice

### 端对端加密语音通话、免 SIM 卡无网通信与弱网声学实验室

[![在线音频实测](https://img.shields.io/badge/在线试听-浏览器直接对比-0891b2?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![Lab audio](https://img.shields.io/badge/Audio_sample-2.88_kbps-10b981?style=flat-square)](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)
[![App Store](https://img.shields.io/badge/iOS_App_Store-UltraLow_Call_v1.1-2563eb?style=flat-square&logo=apple)](https://apps.apple.com/app/id6847125880)
[![TestFlight](https://img.shields.io/badge/TestFlight-1.2-0369a1?style=flat-square&logo=apple)](./ROADMAP.md)
[![开源救难数据集](https://img.shields.io/badge/开源数据集-16_地区%2B国际_112_离线救难-6366f1?style=flat-square)](./datasets/offline-emergency-numbers/)
[![开源协议: MIT](https://img.shields.io/badge/开源实验室与数据集-MIT-64748b?style=flat-square)](./LICENSE)

**[English](./README.md) · [繁體中文](./README.zh-TW.md) · 简体中文 · [立即在浏览器试听 23.5% 丢包实测音频](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)**

[试听同一句话](https://leiedward.github.io/ultralow-voice-lab/#sdk-bench)，比较原声、Opus 和 UltraLow 的录音，看看丢包后还能听清哪些地址和电话号码。你也可以下载下方的 MIT 开源语音实验室，自己调整带宽和丢包率。

**下图是早期实验数据。** 2.88 kbps 试听录音使用 29.6 MB 引擎，模拟 23.5% 突发丢包。图中的流量数字只适用于当时的设置。1.2 已换用不同的模型，通话中会调整编码层数。

<p align="center">
  <img src="./docs/assets/diagrams/hero-banner.svg" alt="UltraLow Voice 工程基准对比：2.88 kbps 加密语音在 23.5% 突发丢包下保持清晰" width="100%" />
</p>

## iPhone 版 UltraLow Call

| 版本 | 功能 |
| --- | --- |
| [App Store 1.1](https://apps.apple.com/app/id6847125880) | 两部 iPhone 在附近，没有互联网也能免费通话。拨出跨网通话需订阅 UltraLow Call Pro，可输入同一组 6 位数字或拨给已验证的联系人。 |
| **TestFlight 1.2 · 内部测试** | 点附近的人就能拨出，对方可接听或拒接。此版本重点测试切换音频输出后的语音恢复和实时翻译字幕。需 iOS 15.1 或更高版本。 |

### 用两部装有 1.2 测试版的 iPhone 测试

1. 断网前完成激活，允许使用麦克风、蓝牙和本地网络。两部手机都保持 Wi-Fi、蓝牙开启，进入「无网」。如果对方处于蓝牙待机，请对方点通知打开 App，再接听来电。
2. 轮流说话，切换听筒、免提和耳机。若听不到人声，看看双方的音量条是否在动，记下大约四秒后是否出现录音、发送或接收提示。
3. **实时翻译**需 iOS 18 或更高版本和设备支持的语言组合。先下载语言，征得对方同意后，允许语音识别并设置对方的语言和目标语言。请将 App 保持在前台。免提时只显示字幕，换回听筒或耳机后可开启译文朗读。数字和否定词请向对方确认。

下图为英文示意图，1.2 实际界面为繁体中文。姓名、对话和字幕均为示例。

[版本记录与测试计划](./ROADMAP.md) · [技术支持](https://leiedward.github.io/ultralow-voice-lab/support.html)

<table>
  <tr>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/01-nearby.jpg" alt="「无网」里的附近名单" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/02-live-translation.jpg" alt="通话中的翻译字幕示例" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/03-incoming.jpg" alt="附近来电的接听和拒接选项" width="100%" /></td>
    <td width="25%"><img src="./docs/assets/screenshots/v1.2-en/04-team.jpg" alt="小队无网对讲" width="100%" /></td>
  </tr>
</table>

### 1.2 测试版功能

- **通话。** 跨网通话可用深色拨号键盘、6 位数字房间与联系人名片，并整合 PushKit 与 CallKit。附近通话走本机无线连接。1.2 拨出后有回铃音，对方能接听或拒接。
- **留言。** 录一段最长 15 秒的语音给一位或多位收件人。可查看已寄出、已收到记录，取消待发送的留言或等候回执。配对的 Apple Watch 也能录制报平安语音，交由 iPhone 发送。
- **小队。** 扫描 二维码 加入 2–8 人的对讲频道，按住说话。队长可批准入队。Pro 支持保留个人号码和小队长频道。[产品路线图](./ROADMAP.md)另列省电待机、Android 和通信硬件计划。

---

## 把声音带下山

<p align="center">
  <img src="./docs/assets/diagrams/trail-relay-story.svg" alt="把声音带下山：四步骤无信号口袋蓝牙山友接力与弱网云端盲桥接示意图" width="100%" />
</p>

**登山情境。** 下午四点四十分，玉山主峰线起雾。队尾山友踩滑扭伤脚踝，落后领队二十分钟，手机显示「没有服务」。

1. **小队确认位置。** 领队开启 `YUSHAN` 频道，批准附近队员入队。还在无线范围内的人可以按住说话，约好会合点。
2. **录下语音和位置。** 队员录下「我在 3.2K 凉亭休息，脚扭到了，手机剩 38%」，选择附上 GNSS 经纬度、海拔与电量，再一起加密。
3. **路过手机接力。** 十五分钟后，一名山友经过凉亭。双方都允许后台蓝牙转发时，手机在锁定状态下也有机会交换加密留言。协助转发的人无法播放录音。
4. **登山口恢复信号。** 开启云端代转且符合条件的手机恢复连接后，可以上传加密留言。家人收到后可收听、查看附上的位置，手机再发回送达回执。

> 出发前先联网完成启用。接力需要遇到参与转发的设备，有足够时间交换数据，还要找到通往收件人的路径。「已寄出」仍有可能在等候送达。

## 依连接状况选择通讯方式

| 情境 | 功能 | 需要的条件 |
| --- | --- | --- |
| 附近两人都没有网络 | 无网直接通话 | 双方开启 Wi-Fi 和蓝牙，允许本地网络 |
| 小队成员在无线范围内 | 小队对讲 | 进入相同频道，轮流按住说话 |
| 双方在不同时间经过 | 加密语音留言接力 | 途中遇到协助转发的手机，之后能连到收件人 |
| 远方亲友只剩微弱信号 | 6 位数字房间或已验证联系人 | 双方联网，拨出方订阅 Pro |
| 想告诉队友所在位置 | 留言附上 GNSS 数据 | 开启定位、取得坐标，等候留言送达 |
| 没网络时查询号码 | 内建离线号码表 | 可在本机查询。拨打仍需使用系统电话服务。 |

---

## 三层离线与弱网系统架构

<p align="center">
  <img src="./docs/assets/diagrams/architecture-layers.svg" alt="UltraLow Voice 三层系统架构图：零信号近场、2.88 kbps 弱网端对端加密管线与 MIT 开源实验室" width="100%" />
</p>

## 核心工程原理

### 1. RVQ 语音编码与突发丢包

编码器用残差向量量化（RVQ）把每一帧语音转成多层索引。后面的数据包可夹带前几帧较粗略的声音信息。在实验室调整 `redundancy_depth`，就能听出后续数据包可以补回多少内容。如果连冗余数据包也丢失，仍会掉字。

原试听示例以 2.88 kbps 双向连续发送一小时，两边的纯语音数据合计 **2.592 MB**。按原图的设置计算，Opus 32 kbps 为 28.8 MB，G.711 64 kbps 为 57.6 MB。这些估算未计入数据包头、冗余数据和其他传输开销。

1.2 保留预测式压缩。双方设备兼容时，可从 8 层切换到 16 层。封装的模型与预测器合计 **105.4 MB**。双向通话模拟测试刻意漏掉第一个 16 层数据包，两个方向都能补回。每次测试的播放端与语音识别端都收到相同的 46,080 个采样点。实机收音与翻译准确度仍待验证。

### 2. 本机身份与加密通话

设备在本机产生身份，不需提供电话号码或电子邮箱。双方可以扫描 二维码 交换名片，跨网通话也能使用 6 位数字房间。通话使用 X25519 与 ChaCha20-Poly1305，双方可比对 **60 位安全码**。中继站转送加密数据包，并使用 Apple App Attest 协助管控存取。

### 3. 口袋模式蓝牙语音接力与离线 GNSS

每则留言最长 15 秒，密封后的数据包上限为 4,096 字节。寄件人可选择附上 GNSS 经纬度、海拔与电量。收件端收到后会返回 159 字节的加密回执。回执只表示留言送达，无法判断对方是否已收听。后台蓝牙接力受权限、无线环境与 iOS 分配的执行时间影响。

### 4. 920 MHz ISM 与 LoRa FHSS 射频实验室

[通道模拟器](./backend/channel_sim.py)结合带宽上限与双状态 Gilbert 丢包模型。你可以测试 920–925 MHz 模拟频段、SF9 与 SF10 预设、10 频道跳频和 400 毫秒单频停留时间检查。每次只改一个设置，再比较同一段录音中的哪些数字还听得清楚。

---

## 在本地运行

### 1. 本地弱网与 920 MHz 射频语音仿真实验室（`backend/` + `frontend/`）
在本地浏览器对比 Kyutai Mimi RVQ、Opus 16k 与 G.711，自由调节带宽上限、突发丢包、衰落模型、LoRa SF9/SF10 跳频预设，并附带局域网按住说话测试室。

运行要求：Python 3.10+、Node.js 18+、`ffmpeg`。

```bash
git clone https://github.com/LeiEdward/ultralow-voice-lab.git
cd ultralow-voice-lab
./start.sh
```

前后端启动后，打开 [localhost:5173](http://localhost:5173)。

### 2. 多地区离线紧急救难号码与多边形定位数据集（[`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/)）

MIT 授权的 [WGS84 多边形数据集](./datasets/offline-emergency-numbers/emergency_numbers.json)收录 **16 个地区与一笔国际备用记录**。使用 [Python](./datasets/offline-emergency-numbers/resolver.py) 或 [TypeScript](./datasets/offline-emergency-numbers/resolver.ts) 射线法解析器即可离线查询。[JSON Schema](./datasets/offline-emergency-numbers/schema.json) 和测试涵盖数据结构、20 组坐标、多边形边界与无效输入。地区边界为概略范围，出发前请向当地主管机关核对号码。

```bash
# 不联网、仅凭原始 GPS 经纬度离线解析所在地区与紧急救援号码
python3 datasets/offline-emergency-numbers/resolver.py 35.3606 138.7274
# 示例数据返回地区代码 JP

# 运行全部 20 组山峰、边界顶点与异常输入自动化测试
python3 -m unittest discover -s datasets/offline-emergency-numbers -v
```

> **欢迎贡献 Pull Request：** 欢迎向 [`datasets/offline-emergency-numbers/`](./datasets/offline-emergency-numbers/README.md) 补充更多国家、海岛或经官方核实的山岳救援专线。

### 产品路线图（[`ROADMAP.md`](./ROADMAP.md)）

[版本记录](./ROADMAP.md)收录早期语音测试、App Store 1.1、TestFlight 1.2 和 Android 互通测试计划。[先前的 iPhone 截图](./docs/assets/screenshots/)也保留供比对。若有意合作开发长距离通信硬件，欢迎[来信洽谈](mailto:liedward0122@gmail.com)。

---

## 开源边界、安全回报与许可说明

- **MIT 开源范围**：弱网与 920 MHz 射频仿真实验室（`backend/`、`frontend/`、`scripts/`）、静态试听页（`docs/`）以及离线紧急救难号码数据集与解析器（`datasets/offline-emergency-numbers/`）。详见 [`LICENSE`](./LICENSE) 与 [`CONTRIBUTING.md`](./CONTRIBUTING.md)。
- **商业闭源范围**：端侧 C++17 语音引擎、商业移动端 App（`UltraLow Call`）与 NDA 伴随硬件方案维护在私有仓库。
- **安全与第三方声明**：漏洞请通过 [`SECURITY.md`](./SECURITY.md) 私密渠道反馈；第三方开源模型与数据集许可（Kyutai Mimi `CC-BY-4.0`、LibriTTS-R `CC-BY-4.0`、AISHELL-3 `Apache-2.0`）见 [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md)。
- **射频合规声明**：本仓库射频信道仿真仅供实验室评估与研究，不替代 NCC、FCC 或 ETSI 硬件认证。
- **隐私与支持**：[隐私政策](https://leiedward.github.io/ultralow-voice-lab/privacy.html) · [使用条款](https://leiedward.github.io/ultralow-voice-lab/terms.html) · [技术支持](https://leiedward.github.io/ultralow-voice-lab/support.html) · 联系邮箱：[liedward0122@gmail.com](mailto:liedward0122@gmail.com)
