# J.A.R.V.I.S · 贾维斯 2.0（Wtt-01 非官方修改版）

> **非官方修改版 / Unofficial fork**
>
> - 上游原项目：[shitoudaidi/GDDXX-Jarvis](https://github.com/shitoudaidi/GDDXX-Jarvis)（GNU GPL-3.0）
> - 本修改版：[Wtt-01/zzq-Jarvis](https://github.com/Wtt-01/zzq-Jarvis)，维护者 **Wtt-01**，最近修改日期 **2026-12-27**（基于上游 2.0.4）
> - 本项目与原作者无关、未获原作者背书；原项目代码、文档与素材版权归原作者及各自权利人所有。本修改版的修改与新增部分同样按 **GNU GPL-3.0** 发布，详见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。
> - 本修改版主要在 **Windows 11 + Python 3.12** 上开发和验证；macOS/Linux 保留上游实现，改动未全部在对应平台复测。

一个跑在你自己电脑上的私人助理：一直在后台听 “Hey Jarvis”，用电影里的英式管家声音回答，全息 HUD 显示它在做什么。
听、说、唤醒、声纹、界面全部在本机完成；理解和决策交给**你自己选的大模型**（DeepSeek、通义千问、Kimi、智谱、OpenAI，或本地 Ollama）。

支持 **macOS 12+**（Apple 芯片或 Intel）和 **Windows 10/11**（64 位）。

[English](#english)

## 能做什么

- **语音对话**：说 “Hey Jarvis” 唤醒，可以直接接着说命令；说话时可以随时打断它；回答后几秒内追问不用再喊唤醒词。命令可以说中文，回答是英文语音 + 中文字幕。直播或开会时点屏幕上方的「聆听中」按钮（或按 M）暂停聆听，再点一次恢复。点「自动演示」，贾维斯会自己把各项功能演示一遍。
- **日程与提醒**：口头告诉它今天要做什么，它整理成日程，到点前 5 分钟提醒。
- **系统状态**：CPU、内存、网络、电量实时显示在 HUD 上。
- **长期记忆**：记得聊过什么、做过什么，可以让它记住或忘掉某件事。
- **声纹**：录一次你的声音，之后只回应你。
- **全息演示**：机器拆解、星舰发射到回收、Roadster 悬停、Optimus 行走，可以用手势旋转和拆装。自带 7 台机器（猛禽发动机、汽车发动机、变速箱、电机、离心泵、燃气轮机、涡扇），自己加的放进 `~/.jarvis/holo/`，见 [jarvis/holo_samples](jarvis/holo_samples/README.md)。右上角「3D 拆解」把所有能拆的机器列成一面卡片墙，点一下就投影。NVIDIA SimReady 的公开模型可以用 [tools/simready](tools/simready/README.md) 批量转成全息拆解。
- **地球此刻**：「看看地球上正在发生什么」，地球仪加六张实时卡片：航班（可查航班飞到哪了）、头顶的卫星、地震、台风、全球新闻热点、下一次火箭发射。公开数据源，不用 key；「家」的位置取自导航里存的家，或 `config.json` 里的 `earth.home`。
- **流浪地球计划**（可选下载）：菜单里的「流浪地球计划」是 [oxomkbk/earth-migration](https://github.com/oxomkbk/earth-migration) 的两部 WebGL 影片（行星发动机、飞出银河）。它是《流浪地球》的同人作品，不随贾维斯附带，第一次打开时点「下载」（约 36 MB），从作者仓库下载并逐个文件核对校验码。也可以说「打开流浪地球」「第二部」「关闭流浪地球」。
- **8 套皮肤**：每套都有自己的核心动画，跟着贾维斯的听、想、说变化。
- **插件**（可在设置里关掉）：米家设备控制、高德天气和路线、DeepSeek Harness 做文档和程序、抖音创作者数据。
- **学会新能力**：做不到的事会记下来，你批准后由它的“大脑”编写新技能，你确认后才安装。

## 本修改版新增与改进（相对上游 2.0.4）

> 只列已经在本修改版中实现并验证的内容；逐项记录见 [CHANGELOG.md](CHANGELOG.md)。

- **Windows 启动方式（Edge 应用窗口模式）**：新增 `app/launch_edge.py` 与 `app/stop.py`。当 pywebview/WebView2 无法加载 HUD 时，用 Edge `--app` 窗口承载本地 HUD，并在启动器内提供静态服务、瓦片代理与语音服务守护；关闭窗口后语音服务不再立刻退出，重新打开可复用。`Jarvis.cmd` 为通用启动脚本（不再包含任何本机路径）。
- **路线地图 2D / 3D 互切与交互**：HUD 顶部图例栏新增 `3D 全息 | 2D 平面` 切换（记住选择）；3D 地图重做着色器与蒙版、支持高清底图拼接；支持滚轮以光标为中心缩放、左键拖动 360° 旋转与上下调倾角（带惯性）、Shift/右键拖动平移、双击复位。2D 平面视图直接加载高德原生瓦片，叠加路况路线、方向流动虚线、起终点标记、比例尺、缩放按钮与指北针。
- **地图与主界面联动**：地图打开时在下方显示中英双语字幕卡片，不再只有声音；「天气与出行」行程卡新增「查看路线地图」「扫码导航」，点行程卡、迷你路线条或按钮可随时重新打开上一次路线（页面刷新后向语音服务请求 `trip_last`）。
- **语音链路延迟优化**：Windows 音频流优先 WASAPI 共享模式并保留回退；拦截/唤醒强命中时跳过多余的 ASR 校验，并补充唤醒后的延迟应答；回答改为流式生成并按句送入语音合成，第一句完成即开始播报；高德城市解析结果缓存。语音识别保持同步处理（试验性的后台转写队列会与 VAD/超时逻辑产生时序竞态，已回退）。
- **工具调用与稳定性**：路线/天气类指令强制走对应工具；语音合成在 ffmpeg 不可用时回退到纯 numpy 处理；MediaPipe 手势适配新版 Tasks `HandLandmarker`；修正模型清单在镜像站的实际大小/校验值。
- **界面防重叠**：核心周围的读数标签限制在核心列内；长站名/标签换行规则调整；顶栏窄屏防换行；对话时隐藏底部坐标；行程二维码改为内嵌卡片。
- **缓存控制**：本地 HUD 服务返回 `Cache-Control: no-store`，资源带版本参数，避免 Edge 持久配置目录命中旧 JS/CSS。

## 安装与运行（本修改版）

本修改版**目前没有发布预编译安装包**（Releases 为空），请从源码运行：

1. 安装 Python 3.12（需要支持 `sherpa-onnx` 等依赖；Windows 10/11 64 位或 macOS 12+）。
2. 获取源码并初始化：

```bash
git clone https://github.com/Wtt-01/zzq-Jarvis.git
cd zzq-Jarvis
python3 app/install.py      # 建虚拟环境、装依赖、下载语音模型（带进度页）
python3 app/launch.py       # 打开窗口；语音服务随窗口启动
```

Windows 上如果 `app/launch.py` 打不开窗口（WebView2 问题），在完成 `app/install.py` 后使用 Edge 模式：

```bat
python app\launch_edge.py
:: 或双击仓库根目录的 Jarvis.cmd（自动寻找本机 Python 3.12）
```

3. 首次启动会弹出 **「接入大脑」**：选服务商，粘贴 API Key，点「测试连接」（会同时测试对话和工具调用），通过后保存。
4. 允许麦克风权限，说 “Hey Jarvis”。

> 模型必须支持工具调用（function calling）及 Chat Completions 流式返回；否则只能聊天，开灯、日程、全息这些能力用不了。推荐 DeepSeek `deepseek-chat`、通义 `qwen-plus`、Kimi、智谱 `glm-4-flash`；本地可用 Ollama 的 `qwen2.5:7b`。
>
> 上游原版说明与安装包（**不含本修改版改动**）见 [shitoudaidi/GDDXX-Jarvis Releases](https://github.com/shitoudaidi/GDDXX-Jarvis/releases)。本修改版的 macOS/Linux 行为未经完整回归，优先在 Windows 上使用。

## 配置模型与语音

- 配置文件：`~/.jarvis/config.json`（仅保存在本机，已在 `.gitignore` 中排除，**不要提交到 Git**）。可从 [config.example.json](config.example.json) 复制模板。
- 大模型：在 `llm` 中填写 `provider`、`base_url`、`api_key`、`model`；也可用环境变量 `JARVIS_LLM_BASE_URL`、`JARVIS_LLM_API_KEY`、`JARVIS_LLM_MODEL` 覆盖。
- 高德（可选）：在 `amap.key` 填高德 Web 服务 Key 以启用天气/路线/地图；不填则对应工具与地图不可用。
- 语音：默认英文语音 + 中文字幕；`voice_lang` 可设 `zh` 使用中文模式（会下载另一组中文模型）；`voice_lite`（默认开启）优先使用较轻的备用英文声音，`voice_model` 可指定自定义 Piper `.onnx` 路径。
- 重要：不同语音/唤醒模型的许可证不同，其中一些**仅允许非商业使用**。在公开或商业使用前请阅读 [NOTICE.md](NOTICE.md) 第 2、7 节，必要时替换模型。

## 隐私与安全

- 语音识别、唤醒、声纹、合成默认全部离线运行，录音不离开电脑。
- 发给大模型的只有识别出的文字和工具结果。
- API Key 和所有个人数据（记忆、日程、声纹、地点、米家密钥）只保存在 `~/.jarvis/`，文件权限只有当前用户可读。
- 仓库不包含任何真实 API Key、`.env`、个人配置、日志、数据库或模型权重；如误提交密钥，请立即撤销并重新生成，参见 [SECURITY.md](SECURITY.md)。

## 使用与更新

- **更新代码**：`git pull`（公开分支合并后）；更新后重开 Jarvis。若依赖或模型清单变更，重新运行 `python3 app/install.py`；`~/.jarvis/` 中的个人配置、记忆与缓存会保留。
- **清理缓存/重试**：模型保存在本机应用数据目录（Windows `%LOCALAPPDATA%\Jarvis\models`，macOS `~/Library/Application Support/Jarvis/models`）；下载失败重新打开即可断点重试。
- **停止**：Windows Edge 模式可运行 `python app/stop.py`。桌面快捷方式不属于仓库内容。
- **反馈问题**：请到 [Wtt-01/zzq-Jarvis Issues](https://github.com/Wtt-01/zzq-Jarvis/issues) 提交（若仓库尚未公开，请通过维护者提供的渠道反馈）。反馈时请附系统版本、Python 版本、复现步骤与相关日志片段，并**先删除日志中的密钥、个人路径与隐私信息**。安全漏洞请按 [SECURITY.md](SECURITY.md) 私下报告。

## 从源码运行 / 开发

只调界面：`cd hud && python3 -m http.server`，浏览器打开即可（没有语音服务时用内置演示回复）。

打包：Mac 上 `bash platform/mac/build.sh`，Windows 上按 `platform/win/build.ps1` 使用 PowerShell 执行（需要 Inno Setup 6）。本修改版未提供预编译包，打包脚本沿用上游。

## 在它的基础上改

- 加一个语音能力（工具）：在 `jarvis/plugins/` 放一个文件，写 `provide()`，不用改主程序。见 [docs/extend.md](docs/extend.md)。
- 加一套皮肤、一个全息演示、一条 HUD 消息：同样见 [docs/extend.md](docs/extend.md)。
- 目录：

```
jarvis/            语音服务：唤醒、识别、回声消除、合成、大脑、工具
  plugins/         可选插件：mihome amap harness creator demos
  platforms/       Mac / Windows 差异：摄像头、手势识别、文字识别、开机启动
hud/               界面：index.html + css/ + js/（按顺序加载）+ demos/
app/               启动器、首次安装、窗口、模型清单
platform/mac|win   打包脚本
tests/             模拟测试（不需要麦克风和网络）
tools/             运维与合规脚本（simready、compliance）
LICENSES/          仓库内置第三方素材的许可证全文
```

## 许可证与第三方素材限制

- 本项目按 **GNU GPL-3.0** 发布，完整条款见 [LICENSE](LICENSE)。**上游原项目为 GPL-3.0**，本修改版不更换许可证，保留上游版权声明，并在此标注修改者 Wtt-01 与修改日期 2026-12-27。
- 第三方组件、字体、模型、素材的来源与许可见 [NOTICE.md](NOTICE.md)，内置许可全文见 [LICENSES/](LICENSES/README.md)。
- 关键限制（摘要，不构成法律意见）：
  - 默认 Jarvis 声音模型 `jarvis-high` 的发布页声明 MIT，但模仿漫威电影角色声音，角色/声音权利**需人工核实**，上游按个人非商业用途处理；备用声音 `en_GB-alan-medium` 为 All rights reserved 且**禁止商用**；openWakeWord 预训练模型为 **CC BY-NC-SA 4.0（仅非商业）**；这些模型均不随仓库分发，而是安装时从原始发布源下载。
  - 「流浪地球计划」是同人作品，不随仓库或安装包分发，仅用户点击后下载；商用需自行解决授权。
  - 高德地图 API/瓦片归高德所有，使用与缓存受高德服务条款约束；公开或商业部署前请核实。
  - 本项目是非官方粉丝项目，`J.A.R.V.I.S.`、Starship、Roadster、Optimus、《流浪地球》等名称/角色归各自权利人所有。
  - **如需商业使用，请先逐项完成 [NOTICE.md](NOTICE.md) 第 7 节的核实并替换受限模型/素材。**

---

## English

**Unofficial modified fork.** This repository ([Wtt-01/zzq-Jarvis](https://github.com/Wtt-01/zzq-Jarvis), maintained by
Wtt-01, last modified 2026-12-27, based on upstream 2.0.4) is a fork of
[shitoudaidi/GDDXX-Jarvis](https://github.com/shitoudaidi/GDDXX-Jarvis) under GNU GPL-3.0. It is not affiliated with or
endorsed by the upstream author. Original code and assets remain copyright of their respective owners; modifications are
released under GPL-3.0 (see [LICENSE](LICENSE), [NOTICE.md](NOTICE.md) and [CHANGELOG.md](CHANGELOG.md)).

A private assistant that runs on your own computer: always listening for "Hey Jarvis", answering in the film's British
butler voice, with a holographic HUD. Wake word, speech recognition, voiceprint, speech and the interface all run
locally; understanding is done by **the language model you choose** (any OpenAI-compatible API, or a local Ollama).

**Fork changes (verified on Windows 11 + Python 3.12)**: Edge `--app` launcher for Windows (`app/launch_edge.py`,
generic `Jarvis.cmd`); 3D/2D route map toggle with 360° turntable rotation, tilt, zoom/pan and double-tap reset; native
AMap tile view for sharp 2D maps; bilingual caption card over the map; reopen-last-route buttons and `trip_last`
protocol; WASAPI audio with fallbacks, strong-wake fast path, streamed LLM replies spoken sentence by sentence; TTS
fallback without ffmpeg; MediaPipe Tasks hand tracking; HUD layout and cache fixes. Details: [CHANGELOG.md](CHANGELOG.md).

**Install from source** (no prebuilt fork installers are published yet):

```bash
git clone https://github.com/Wtt-01/zzq-Jarvis.git && cd zzq-Jarvis
python3 app/install.py
python3 app/launch.py          # on Windows, if pywebview fails: python app\launch_edge.py or Jarvis.cmd
```

The first launch shows a **Connect a brain** panel: choose a provider, paste an API key and run the test (chat + tool
calling). The model must support tool calling and streaming chat completions. Config lives in `~/.jarvis/config.json`
(never commit it). **Licence restrictions apply**: several speech models downloaded at install time are
non-commercial or have unclear character-voice rights; the optional 流浪地球 plan add-on is a fan work; AMap tiles and
data are subject to AMap's terms. Read [NOTICE.md](NOTICE.md) section 2 and 7 before any commercial or public
redistribution. Third-party licence texts bundled with the repository are in [LICENSES/](LICENSES/README.md).
