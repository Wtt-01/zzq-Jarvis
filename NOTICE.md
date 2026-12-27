# Third-party components / 第三方组件与许可声明

Jarvis itself is GPL-3.0 (see `LICENSE`). It includes or downloads the following, each under its own licence.

> **修改版声明 / Modified version notice**
>
> 本仓库 `Wtt-01/zzq-Jarvis` 是 [shitoudaidi/GDDXX-Jarvis](https://github.com/shitoudaidi/GDDXX-Jarvis)（GNU GPL-3.0）的**非官方修改版**，与原作者无关，也未获原作者背书。
> 原项目代码、文档与素材的版权归原作者及各权利人所有；`Wtt-01` 自 2026-12-15 起所做的修改与新增见 `CHANGELOG.md`，修改部分按 GNU GPL-3.0 发布。
> 本文件用于诚实记录来源、许可证与限制，**不是法律意见**；标有【待人工核实】的项目在商业使用、公开发布或再分发前必须由维护者/专业人士核实。

Status legend / 状态说明：**可分发**（当前许可证允许随本项目再分发）· **有条件**（需保留署名/许可/相同方式共享等条件）· **仅非商业** · **不随仓库分发**（用户安装时从原始发布源获取）· **待人工核实**（授权信息不明确）。

## 1. 仓库中实际包含的第三方内容 / Included in this repository

| Component | Where | Source / copyright | Licence | Redistribution | Notes |
|---|---|---|---|---|---|
| three.js r160 (build + selected examples/jsm) | `hud/vendor/three/` | mrdoob/three.js，Copyright © 2010-2023 three.js authors | MIT | 可分发 | 全文：`hud/vendor/three/LICENSE` |
| Saira, Michroma, JetBrains Mono (latin woff2 subsets) | `hud/vendor/fonts/` | Google Fonts；版权见各许可文件首行 | SIL OFL 1.1 | 可分发（保留版权与许可文本） | `LICENSES/OFL-1.1/`，映射见 `hud/vendor/fonts/README.md` |
| Syncopate (latin woff2 subsets) | `hud/vendor/fonts/` | © 2010 Brian J. Bonislawsky DBA Astigmatic (AOETI) | Apache-2.0 | 可分发（保留版权与许可） | `LICENSES/Apache-2.0/` |
| Orbitron, Rajdhani, JetBrains Mono (woff2 subsets for optional add-on) | `jarvis/plugins/earth_migration/fonts/` | 版权见各许可文件首行 | SIL OFL 1.1 | 可分发（保留版权与许可文本） | `LICENSES/OFL-1.1/`，映射见同目录 `README.md` |
| Silero VAD model (`silero_vad.onnx`, 643,854 B) | `models-bundle/` | Silero Team（github.com/snakers4/silero-vad，经 k2-fsa/sherpa-onnx 发布） | MIT | 可分发 | `models-bundle/silero_vad.LICENSE.txt` |
| Xiaomi-cloud-tokens-extractor | `jarvis/plugins/mihome/token_extractor.py` | © 2020 Piotr Machowski | MIT | 可分发 | 全文：同目录 `LICENSE.token_extractor` |
| Raptor 2 发动机解剖图 (`raptor-engine.html` / `.holo.json`) | `jarvis/holo_samples/` | © 2026 Ryan，wheresryan22/anatomy（MIT）；点云为 Jarvis 制作 | MIT | 可分发（保留署名与许可） | `LICENSES/MIT/anatomy-raptor-figure.txt` |
| 其余 6 台内置拆解机器（汽车发动机、变速箱、电机、离心泵、燃气轮机、涡扇） | `jarvis/holo_samples/` | 为 Jarvis 制作（上游项目） | GPL-3.0 | 可分发 | 来源表见 `jarvis/holo_samples/README.md` |
| 地球贴图 (`earth-day.jpg`, `earth-night.jpg`) | `hud/media/earth/` | NASA Blue Marble / Black Marble（公有领域），经 vasturiano/three-globe 示例 | Public domain | 可分发 | 来源与说明：同目录 `SOURCE.txt` |
| HUD 皮肤、全息演示、核心动画、界面与语音服务代码 | `hud/`, `jarvis/`, `app/`, `tests/`, `tools/` | 上游 GDDXX-Jarvis 及本修改版 | GPL-3.0 | 可分发 | 本修改版改动见 `CHANGELOG.md` |
| 应用图标 `platform/mac/Jarvis.icns`、`platform/win/jarvis.ico` | `platform/` | 上游仓库自带；未查到独立来源/许可说明 | **【待人工核实】** 假定随原项目 GPL-3.0 发布，但作者与授权未单独确认 | 待核实 | 公开发布或商业使用前请维护者确认来源、自行重做或替换为原创图标 |
| 测试语音 `tests/clips_en/*.wav` | `tests/` | 由 `tests/make_clips_en.py` 用 Kokoro（Apache-2.0）与 Piper 声音模型合成（合成时使用的 voice 见脚本：`reply.wav` 使用默认 Jarvis 声音） | 代码工具为自由许可；**合成音频受所用声音模型条款影响，【待人工核实】** | 仅非商业/待核实 | 上游测试夹具；若做商业发布，建议改用自有/已授权声音重新生成 |

说明：`jarvis/plugins/amap.py`、`hud/js/nav.js` 等为本修改版改动/新增的 GPL-3.0 代码；其调用的高德地图服务与瓦片不属于开源素材，见第 5 节。
The 8 HUD skins borrow the *visual language* of [agent-display](https://github.com/CYBERDADDYLEO/agent-display) (PolyForm Noncommercial). No code or assets from that project are in this repository; every skin core here is our own.

## 2. 安装时下载的模型（不在仓库中） / Downloaded at install time (not in this repository)

由 `app/install.py` 依据 `app/models.json` 从**原始发布源**（hf-mirror / Hugging Face / GitHub Releases / ModelScope）下载到用户本机模型目录，不随仓库或安装包分发。使用者仍受各模型原始条款约束。

| Model | Source | Declared licence / status | Commercial / redistribution notes |
|---|---|---|---|
| Silero VAD | snakers4/silero-vad via sherpa-onnx | MIT | 可再分发；保留版权与许可 |
| SenseVoice small (int8) | FunAudioLLM / k2-fsa/sherpa-onnx | FunASR Model Licence v1.1（模型卡说明 SenseVoiceSmall 允许商用，需遵守该协议） | 有条件：遵守 FunASR 协议与署名；模型卡链接：`FunAudioLLM/SenseVoiceSmall` |
| Parakeet TDT 0.6B v2 (int8) | NVIDIA via k2-fsa/sherpa-onnx | CC-BY-4.0 | 有条件：必须署名（CC-BY） |
| openWakeWord 预训练模型（melspectrogram / embedding / `hey_jarvis_v0.1`） | dscripka/openWakeWord v0.5.1 | **CC BY-NC-SA 4.0（仅非商业）**；代码仓库为 Apache-2.0 | **仅非商业**，且需署名、相同方式共享；不随仓库/安装包分发；商业使用须替换为可商用模型或另行取得授权 |
| 3D-Speaker CAM++ 声纹模型 | modelscope/3D-Speaker via sherpa-onnx | Apache-2.0（上游仓库许可证） | 可再分发/商用，保留声明与许可 |
| Piper voice `en_GB-alan-medium`（备用声音） | rhasspy/piper-voices | **All rights reserved — Copyright 2022 Mycroft AI；MODEL_CARD 明确 "Not licensed for commercial use"** | **仅非商业，不得商用**；不随仓库分发；上游默认 `voice_lite` 模式在本机存在该模型时会优先使用它，商业部署必须替换（`voice_model` / `JARVIS_VOICE_MODEL`） |
| Piper voice `jarvis-high`（默认 Jarvis 声音） | jgkawell/jarvis（Hugging Face；ModelScope 镜像 rubintry/jarvis） | Hugging Face 模型卡声明 **MIT**；但模型说明其为模仿漫威电影角色 J.A.R.V.I.S. 的声音，可能源自影视作品音频。上游 NOTICE 保守标注为个人非商业使用 | **需人工核实**：角色声音/形象权利归漫威等权利人；不随仓库分发；公开发布可保留“安装时下载”，**商业使用/随包分发须先取得法律意见或替换为自有/已授权声音** |
| Kokoro multi-lang v1.1（中文模式语音合成，测试夹具也会用到） | hexgrad / k2-fsa/sherpa-onnx | Apache-2.0 | 可再分发/商用，保留许可与 NOTICE |
| sherpa-onnx-kws-zipformer-wenetspeech-3.3M（中文唤醒） | k2-fsa/sherpa-onnx release | **【待人工核实】** 未找到独立模型卡；发布仓库为 Apache-2.0 | 中文模式使用；商用前核实模型发布日期与条款 |

`app/models.json` 记录每个文件的来源 URL、大小与 sha256，便于复核；`app/models.json` 中文件本身不附带模型权重。
上游作者未随仓库分发上述模型；本修改版保持相同方式，仅修复了文件大小/校验值并继续从原始发布源获取。

## 3. 可选下载的扩展「流浪地球计划」 / Optional add-on

「流浪地球计划」是 [oxomkbk/earth-migration](https://github.com/oxomkbk/earth-migration) 的两部 WebGL 影片，**不随本仓库或安装包分发**：只有用户在 HUD 中点击「下载」时，才按 `jarvis/plugins/earth_migration/manifest.json` 记录的固定 commit（`fc129932a990a45a4ca501aaeac74d4ff39ae089`）从作者仓库/镜像下载，并逐个文件校验大小与 sha256，保存到 `~/.jarvis/addons/earth-migration`。

- 代码/影片仓库：MIT（`LICENSE` 版权行为 `Copyright (c) 2026 玛卡巴卡`），作者在其仓库 CREDITS 中列出的素材来源（NASA、Solar System Scope CC BY 4.0、Poly Haven CC0、three.js 等）依其各自许可。
- 内容性质：它是《流浪地球》/ *The Wandering Earth* 的**同人作品**，与原著/电影权利人无关、未获授权。公开传播或商业使用涉及改编权、角色/名称商标等风险，**【待人工核实】**；建议仅作个人、非商业的同人用途，不要打包进分发包或安装包。
- 本仓库仅保留同人作品的下载器、字体（OFL 1.1，见上表）与校验清单；不包含影片本体。

## 4. Python / JavaScript 依赖（不随仓库分发，从 PyPI 等安装）

`app/install.py` 按 `requirements.txt` 从 PyPI/镜像安装到用户本机虚拟环境，每个包保留自己的许可证。下表为直接依赖（依据本机安装包元数据核对；`piper-tts` 与 `imageio-ffmpeg` 等更需注意）：

| Package | Licence | Notes |
|---|---|---|
| `sherpa-onnx` | Apache-2.0 | 推理运行时 |
| `onnxruntime` | MIT | |
| `numpy` | BSD-3-Clause | |
| `scipy` | BSD-3-Clause | |
| `sounddevice` | MIT | 依赖 PortAudio（MIT） |
| `soundfile` | BSD-3-Clause | 依赖 libsndfile（LGPL-2.1） |
| `livekit` | Apache-2.0 | WebRTC 回声消除 |
| `piper-tts` | **GPL-3.0-or-later** | 与本项目 GPL-3.0 兼容 |
| `imageio-ffmpeg` | BSD-2-Clause（包本身）；wheel 内附带的 FFmpeg 为 GPL 构建（本机验证为 `--enable-gpl --enable-version3`，GPL-3.0 兼容） | 仅用于金属音效后处理；FFmpeg 二进制版权归 FFmpeg 项目及 gyan.dev 构建者，保留其许可 |
| `pywebview` | BSD-3-Clause | |
| `websockets` | BSD-3-Clause | |
| `psutil` | BSD-3-Clause | |
| `segno` | BSD | |
| `opencv-python-headless` | Apache-2.0（OpenCV） | 安装包元数据声明 |
| `pyobjc-framework-*` | MIT | 仅 macOS |
| `mediapipe` | Apache-2.0 | |
| `rapidocr_onnxruntime` | Apache-2.0 | 仅 Windows 可选 |
| `pycryptodome` | BSD-2-Clause / Unlicense / MIT | |
| `requests` | Apache-2.0 | |
| `pillow` | MIT-CMU | |
| `colorama` | BSD-3-Clause | |
| `certifi` | MPL-2.0 | |

传递依赖保留各自许可证（如 `protobuf` BSD-3-Clause、`flatbuffers` Apache-2.0、`absl-py` Apache-2.0、`fonttools` MIT 等）。CI 使用的 `playwright@1.48.2` 只用于测试，不分发。安装包/构建脚本还使用 [python-build-standalone](https://github.com/astral-sh/python-build-standalone)（PSF 及所链接库许可）；打包工具 Inno Setup 仅构建期使用。

## 5. 外部服务与数据（不是开源素材） / External services

- **高德地图 / AMap（高德开放平台）**：`jarvis/plugins/amap.py` 使用高德 Web 服务 API（天气、地理编码、路线，需要用户自己的 Key）与高德栅格底图瓦片（`webrd0*.is.autonavi.com` / `style=8`）。本修改版新增了高清瓦片拼接、2D 平面地图瓦片视图和本地 `/__tile/` 代理，并将瓦片缓存在 `~/.jarvis/map-tiles`。地图瓦片与数据版权归高德/AutoNavi 及其权利人所有；使用、缓存、代理和公开/商业部署需遵守高德开放平台服务条款，**【待人工核实】**（公开/商业发布前请确认条款允许的范围，必要时改为仅使用用户自己的 Key 与官方 SDK/静态图）。
- **大模型服务**：DeepSeek 或任意 OpenAI 兼容 API；Key 仅存于用户本机 `~/.jarvis/config.json`，服务条款由用户与服务商约定。
- **米家 / 小米云**：需用户自己的小米账号；`token_extractor.py` 仅在用户本机登录并保存设备 token 至 `~/.jarvis/mihome.json`（已 `.gitignore`）；使用受小米服务条款约束。
- **「地球此刻」公开数据源**：OpenSky、CelesTrak、USGS、GDACS、GDELT、Launch Library 等公开接口；上游 README 声称无需 key，但各数据源有各自条款与限流，商用/高频使用需自行核实。
- **DeepSeek Harness 插件**：调用用户本机安装的 `dsh` 命令，不包含其代码/密钥。

## 6. 商标、角色与名称 / Trademarks and characters

`J.A.R.V.I.S.` 是漫威电影/漫画中的角色名称，本项目是**非官方粉丝/个人项目**，与 Marvel、Disney 及相关权利人无任何关联或授权。Starship、Tesla Roadster、Optimus 等演示展示公开产品信息，相关名称/外观归 Tesla, Inc. 等权利人所有；《流浪地球》/ *The Wandering Earth* 名称与角色归其原著/电影权利人所有；高德/AMap、小米/米家、NVIDIA、DeepSeek 等均为其各自权利人的商标。项目不得暗示得到上述权利人的认可或授权。

## 7. 待人工核实清单（公开发布/商用前） / Items requiring manual review

1. **Jarvis voice (`jarvis-high`)**：宣称的 MIT 与“模仿漫威角色声音/影视训练”的权利风险；商业使用、随包分发或公开宣传前需法律核实。
2. **`en_GB-alan-medium`**：All rights reserved / 非商业；仓库/安装包不得内置；上游 `voice_lite` 默认会优先选用它，商业部署必须替换。
3. **openWakeWord 预训练模型**：CC BY-NC-SA 4.0 非商业；商用前替换或取得授权。
4. **「流浪地球计划」**：同人作品改编/角色/商标授权不明确，建议不随包分发、不商用。
5. **高德 API 与地图瓦片**：服务条款、数据版权、缓存/代理边界需核实。
6. **应用图标** `Jarvis.icns` / `jarvis.ico`：来源与授权未确认，发布前确认或替换。
7. **中文 KWS 模型**（wenetspeech zipformer）：独立模型许可未确认。
8. **测试音频** `tests/clips_en/*.wav`：由含非商业/角色声音的合成模型生成，商用发布前建议重新生成或替换。
9. **商标与角色名称**：见第 6 节；商业产品需另行评估。

---
*Original upstream NOTICE text was preserved in substance; this version adds verified licence metadata, file mappings, the modified-version notice, and explicit review flags.*
