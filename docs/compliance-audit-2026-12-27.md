# 合规审计与工程整改报告 — Wtt-01/zzq-Jarvis

- 审计日期：2026-12-27（UTC+8）
- 范围：`zzq-Jarvis` 本地仓库（分支 `compliance-review`，基线 `main` @ `d96f0f4`）；工作区中的运行副本 `GDDXX-Jarvis` 已同步同样改动（不含 `.git`）。
- 上游：`shitoudaidi/GDDXX-Jarvis`，GitHub 元数据确认许可证 **GPL-3.0**，基线 `VERSION` = `2.0.4`。
- 性质：工程与卫生整改，**不构成法律意见**；标有【待人工核实】的事项需维护者或专业律师确认。
- 本次**未发出任何 `git push` 命令，未改动 GitHub 仓库可见性/设置，未创建 Release 或安装包**。仓库保持 Private 由维护者控制。
  - ⚠️ **意外推送事件**：本地第 4 个提交 `6682857` 完成后约 35 秒（08:48:08），检测到远端出现 `origin/compliance-review`（= `6682857`）且本地分支被自动设置了 upstream；本会话没有调用过 push，疑似 IDE/工具链自动同步。随后生成的报告提交 `6f4e79b` 及本修订提交当时仍仅在本地（ahead）。未再执行任何远端写操作；是否保留/删除远端分支由维护者决定。

---

## 1. 项目整体审计结果

### 1.1 仓库快照

| 项目 | 结果 |
|---|---|
| 跟踪文件 | 210 个（约 14.6 MB，含 `.git` 约 31 MB） |
| 主要目录 | `jarvis/`（68）、`hud/`（62）、`tests/`（31）、根目录（12）、`LICENSES/`（10）、`tools/`（8）、`platform/`（7）、`app/`（6）、`models-bundle/`（3）、`docs/`（2）、`.github/`（1） |
| 上游来源 | 保留上游代码、目录结构、GPL-3.0 LICENSE 全文与既有版权声明；本修改版新增/改动集中于 Windows 启动器、路线地图 2D/3D、HUD 联动、语音链路与测试适配、合规文档 |
| 修改者/日期 | Wtt-01 / 2026-12-27；`README.md`、`NOTICE.md`、`CHANGELOG.md` 均声明非官方修改版 |
| 外部引用 | 上游仓库 `shitoudaidi/GDDXX-Jarvis`；第三方代码/素材来源见 `NOTICE.md`；无嵌入外部 Git 子模块 |

### 1.2 文件分类与来源（摘要）

| 类别 | 位置 | 来源/版权 | 许可证 | 风险/状态 |
|---|---|---|---|---|
| 项目代码（上游 + 修改版） | `jarvis/`、`hud/`、`app/`、`tests/`、`tools/`、`platform/` | 上游 `shitoudaidi/GDDXX-Jarvis` 及修改者 Wtt-01 | GPL-3.0 | 低；保留上游声明，修改部分有显著声明 |
| LICENSE | `LICENSE` | GPL-3.0 全文（上游原样，sha256 已校验） | GPL-3.0 | 未更换、未修改 |
| three.js r160 | `hud/vendor/three/` | three.js authors | MIT（`hud/vendor/three/LICENSE`） | 低，可分发 |
| 字体（Saira / Michroma / JetBrains Mono / Orbitron / Rajdhani） | `hud/vendor/fonts/`、`jarvis/plugins/earth_migration/fonts/` | Google Fonts / 各字体作者（版权行见许可首行） | SIL OFL 1.1（`LICENSES/OFL-1.1/`） | 低，已补全许可全文与映射说明 |
| Syncopate | `hud/vendor/fonts/` | © 2010 Brian J. Bonislawsky DBA Astigmatic (AOETI) | Apache-2.0（`LICENSES/Apache-2.0/`） | 低，已补许可与版权声明 |
| Silero VAD 模型 | `models-bundle/silero_vad.onnx` | Silero Team（snakers4/silero-vad，经 sherpa-onnx） | MIT（`LICENSES/MIT/Silero-VAD.txt`、同目录副本） | 低，可分发 |
| Xiaomi token extractor | `jarvis/plugins/mihome/token_extractor.py` | © 2020 Piotr Machowski | MIT（随目录 LICENSE） | 低 |
| Raptor 2 全息图 | `jarvis/holo_samples/raptor-engine.*` | © 2026 Ryan，wheresryan22/anatomy（MIT）+ 自制冷点云 | MIT（`LICENSES/MIT/anatomy-raptor-figure.txt`） | 低，已保留署名/许可全文 |
| 其余 6 台内置全息机器 | `jarvis/holo_samples/` | 为 Jarvis 制作（上游） | GPL-3.0 | 低 |
| 地球贴图 | `hud/media/earth/*.jpg` | NASA Blue Marble/Black Marble（公有领域），经 three-globe 示例 | Public domain（`SOURCE.txt`） | 低 |
| 应用图标 | `platform/mac/Jarvis.icns`、`platform/win/jarvis.ico` | 上游仓库自带，未查到独立授权说明 | **【待人工核实】** | **中**；发布前确认来源或替换 |
| 测试音频 | `tests/clips_en/*.wav` | 由 `make_clips_en.py` 用 Kokoro 与 Piper 声音合成 | 工具许可 Apache-2.0 / 模型条款见下 | 低-中；合成声音含非商业模型因素，商用前建议重生成 |
| `.github/workflows/ci.yml` | CI | 上游模板（含测试/构建/发布 job） | 项目 GPL-3.0 | 中：`v*` tag 或手动触发 `workflow_dispatch` 会创建 GitHub Release；本次未触发 |

### 1.3 外部仓库核对（GitHub API）

- `shitoudaidi/GDDXX-Jarvis` → `GPL-3.0`（上游，原样保留）。
- `wheresryan22/anatomy` → `MIT`（Raptor 图来源，许可已附）。
- `modelscope/3D-Speaker` → `Apache-2.0`（CAM++ 模型上游仓库）。
- `dscripka/openWakeWord` → 代码 `Apache-2.0`；README 明确其**预训练模型为 CC BY-NC-SA 4.0（仅非商业）**。
- `oxomkbk/earth-migration` → 固定 commit 的 `LICENSE` 为 `MIT`（© 2026 玛卡巴卡），但内容为《流浪地球》同人作品。
- 其余引用的商店/工具项目（three.js、sherpa-onnx、piper、agent-display 仅风格参考、vasturiano/three-globe 等）见 `NOTICE.md`；`agent-display`（PolyForm Noncommercial）**无代码/素材进入本仓库**，仅视觉风格参考。

---

## 2. 已修改文件清单与原因

### 2.1 安全与工程（提交 `2238d40`）

| 文件 | 变更 | 原因 |
|---|---|---|
| `.gitignore` | 重写扩充 | 加入 `.env*`、`config.json`、`mihome.json`、`*.key/*.pem/*.p12`、日志/数据库、`.jarvis/`、`/models/`、`/dist/`、`node_modules/`、`*.orig-backup` 等；防止密钥/个人配置/模型/构建产物误提交 |
| `.gitattributes` | 增加规则 | `*.cmd text eol=crlf`，`*.sh eol=lf`，音频/字体/模型/图片为 binary，跨平台换行/二进制安全 |
| `Jarvis.cmd` | 重写为通用启动脚本 | 移除原 `C:\Users\<用户名>\...` 绝对路径；自动探测仓库 `.venv/venv`、`pyw -3.12`、`pyw -3`、`pythonw`，支持 `JARVIS_LAUNCH_DRY=1` 干跑；避免暴露用户名并让别人也能运行 |
| `app/models.json.orig-backup` | 删除 | 开发期残留备份（183 行），非源码；其内容已由 `app/models.json` 取代 |

### 2.2 语音引擎回归修复与测试适配（提交 `e5a40a1`）

| 文件 | 变更 | 原因 |
|---|---|---|
| `jarvis/engine.py` | 回退实验性后台转写队列，恢复同步处理；保留强唤醒跳过 ASR、延迟 ack、`pending_ack` 定时兜底 | 先前修改版把 ASR/唤醒校验移到后台线程，在快进/并发场景与 VAD、超时状态发生竞态：`23` 项语音场景测试仅 `14/23` 通过并出现 `engine job failed: TypeError ... NoneType - float`；回退后 `JARVIS_VOICE_LITE=0` 下 **23/23** 通过 |
| `tests/test_listen_pause.py` | `FakeDuplex.__init__` 接受 `**kwargs` | 适配修改版 WASAPI 流参数（`device`/`latency`），否则测试在 `audio start retry` 循环中失败 |
| `tests/smoke_service.py` | 假声卡接受 `**kwargs`，补 `default`/`query_devices` | 同上；原 fake `sounddevice` 缺少 `default.device` 会崩溃 |
| `tests/fake_service.py` | `Silent.__init__` 接受 `**kwargs` | 同上，保证 HUD 无麦克风测试脚本可用 |

> 说明：这是对**上一轮修改版自身引入的回归**的修复，没有删除语音功能；强唤醒快速路径与流式回答保持不变。

### 2.3 文档与许可证（提交 `81ef9de`）

| 文件 | 变更 | 原因 |
|---|---|---|
| `README.md` | 增加非官方修改版声明、上游地址、Wtt-01/修改日期；新增“本修改版新增与改进”“安装与运行”“配置模型与语音”“使用与更新”“反馈”“许可证与第三方限制”与英文摘要；移除/澄清上游 Releases 误导 | 满足 GPL-3.0 修改声明与用户文档要求；不虚构功能（如未发布安装包明确说明） |
| `NOTICE.md` | 扩充为逐项来源/许可/风险表；新增库内素材、安装时下载模型、可选扩展、Python 依赖、外部服务、商标角色、待人工核实清单 | 修复上游 NOTICE 未覆盖/不精确之处（如 `en_GB-alan-medium` 实为 All rights reserved 非商业；`jarvis-high` HF 声明 MIT 但角色声音待核实；字体许可文本缺失；中文 KWS 未核实等） |
| `LICENSES/README.md` + `LICENSES/OFL-1.1/{Saira,Michroma,JetBrainsMono,Orbitron,Rajdhani}.txt` + `LICENSES/Apache-2.0/{Syncopate-LICENSE,Syncopate-NOTICE}.txt` + `LICENSES/MIT/{Silero-VAD,anatomy-raptor-figure}.txt` | 新增 | 补全仓库内置第三方素材的许可证全文与版权声明，满足 MIT/OFL/Apache 的随附要求 |
| `hud/vendor/fonts/README.md`、`jarvis/plugins/earth_migration/fonts/README.md` | 新增 | 建立字体文件→版权/许可映射 |
| `models-bundle/README.md`、`models-bundle/silero_vad.LICENSE.txt` | 新增 | 说明内置 Silero VAD 来源并随附 MIT 文本 |
| `CHANGELOG.md` | 新增 | 记录相对上游 2.0.4 的修改、修复与测试结果 |
| `CONTRIBUTING.md` | 新增 | 贡献规则：GPL-3.0、保留上游声明、禁止提交密钥、第三方素材审查、自检命令 |
| `SECURITY.md` | 新增 | 漏洞与密钥泄露处理流程（撤销/轮换，不仅删除文件；检查历史） |

### 2.4 自动化合规检查（提交 `6682857`）

| 文件 | 变更 | 原因 |
|---|---|---|
| `tools/compliance/check_repo.py` | 新增（仅标准库） | 扫描密钥模式、个人绝对路径、禁止提交的文件/目录、必需文档、GPL-3.0 LICENSE 哈希、`.gitignore` 关键规则；`--history` 可扫描 Git 历史中的密钥和提交作者身份；`--json` 可集成 CI |
| `tests/test_compliance.py` | 新增 | 覆盖真实仓库通过、密钥/个人路径/`.env`/篡改 LICENSE 检出、CLI 退出码 |

### 2.5 本报告（后续 docs 提交）

| 文件 | 变更 | 原因 |
|---|---|---|
| `docs/compliance-audit-2026-12-27.md` | 新增 | 完整审计、修改记录、风险清单、测试结果与发布结论 |

---

## 3. 第三方许可证检查结果（分级）

> 精确逐项表见 `NOTICE.md`；此处按处置类别汇总。

### 3.1 可随仓库公开分发（已随附许可全文/声明）

- three.js r160（MIT）；Saira / Michroma / JetBrains Mono / Orbitron / Rajdhani（OFL 1.1）；Syncopate（Apache-2.0）；Silero VAD 模型（MIT，仓库内置 `models-bundle/silero_vad.onnx`）；Xiaomi-cloud-tokens-extractor（MIT）；Raptor 2 图（MIT）；其余内置全息资产与项目代码（GPL-3.0）；NASA 地球贴图（公有领域）。
- 兼容性：MIT / BSD / Apache-2.0 / OFL 1.1 / 公有领域均可与 GPL-3.0 组合；`piper-tts`（GPL-3.0-or-later）与 `imageio-ffmpeg` 附带的 GPL 构建 FFmpeg 与项目 GPL-3.0 兼容。

### 3.2 仅在特定条件下分发

- **CC-BY-4.0**（Parakeet TDT 0.6B v2）：需署名；不随仓库分发（安装时下载）。
- **FunASR Model Licence v1.1**（SenseVoiceSmall）：模型卡说明允许商用，需遵守其协议；不随仓库分发。
- **Kokoro multi-lang v1.1**：Apache-2.0；不随仓库分发。
- **CAM++ / 3D-Speaker**：Apache-2.0；不随仓库分发。

### 3.3 仅允许非商业用途 / 不允许随意再分发【需人工核实】

| 素材 | 实际授权依据 | 处置 |
|---|---|---|
| Piper `en_GB-alan-medium`（备用声音；上游 `voice_lite` 默认优先使用） | `MODEL_CARD`：All rights reserved（© 2022 Mycroft AI），**Not licensed for commercial use** | 不随仓库/安装包分发；安装时从官方 Piper 仓库下载；已在 NOTICE/README 显著提示；商业使用须替换（`voice_model` / `JARVIS_VOICE_MODEL`） |
| openWakeWord 预训练模型（`melspectrogram` / `embedding` / `hey_jarvis_v0.1`） | 仓库 README：预训练模型 **CC BY-NC-SA 4.0**（代码 Apache-2.0） | 不随仓库分发；安装时从官方 release 下载；商用须替换或取得授权 |
| `jarvis-high` 默认 Jarvis 声音 | Hugging Face 模型卡声明 **MIT**；但模型 README 说明其“emulate the voice of JARVIS from the Marvel movies”，角色声音/影视来源权利存在不确定性 | 不随仓库分发；按上游保守要求仅个人非商业；商用/公开宣传须法律核实 |
| `tests/clips_en/*.wav` 测试音频 | 合成使用 Kokoro（Apache-2.0）及 Piper 声音（含上述声音） | 保留为测试夹具；商用发布前建议用自有/已授权声音重生成 |
| `sherpa-onnx-kws-zipformer-wenetspeech-3.3M`（中文唤醒） | 发布源为 k2-fsa/sherpa-onnx（Apache-2.0），但**未找到独立模型卡/许可声明** | 标记【待人工核实】；默认英文模式不下载；中文模式需注意 |

### 3.4 授权信息不明确（未删除，已隔离记录）

| 素材 | 状态 | 建议 |
|---|---|---|
| `platform/mac/Jarvis.icns`、`platform/win/jarvis.ico` | 上游仓库自带，无独立来源/许可说明；假定随原 GPL-3.0 项目发布但无法确认 | 公开发布/商用前由维护者确认作者与许可，或替换为原创图标 |
| `jarvis/holo_samples` 中除 Raptor 外的 6 台机器 | 上游 README 标“made for Jarvis” | 视为项目自有（GPL-3.0）；如上游另有约定再调整 |
| 「流浪地球计划」add-on | `oxomkbk/earth-migration` 代码 MIT（commit `fc12993…`）；内容为《流浪地球》同人作品，改编/角色/商标权属不明确 | **不随仓库/安装包分发**；仅用户点击后从作者仓库下载并校验 sha256；建议仅个人非商业同人用途，商用须人工核实 |

### 3.5 第三方服务（非开源素材）

- **高德地图 / AMap**：天气/路线/地理编码需用户自己的 Web 服务 Key；2D 瓦片视图与 3D 拼接/缓存（`~/.jarvis/map-tiles`）使用高德栅格瓦片。瓦片/数据版权归高德及其权利人，缓存/代理/公开或商业部署须遵守高德开放平台条款——**【待人工核实】**。
- 大模型 API（DeepSeek 等 OpenAI 兼容服务）、米家云、地球此刻公开数据源（OpenSky/CelesTrak/USGS/GDACS/GDELT/Launch Library）：各受其服务条款约束；凭据只存本机。

### 3.6 上游声明保留情况

- `LICENSE`：原样保留 GPL-3.0（sha256 未变）。
- 上游 README 中的作者/项目信息、NOTICE 原内容实质保留；未被标记为 Wtt-01 原创。
- 本修改版声明、修改日期、非官方声明已写入 README、NOTICE、CHANGELOG、CONTRIBUTING；提交作者使用 `Wtt-01 <Wtt-01@users.noreply.github.com>`。

---

## 4. 风险清单

### 高风险（公开发布前必须处理）

| ID | 风险 | 依据/影响 | 状态/建议 |
|---|---|---|---|
| H1 | 现有 2 个基线提交的作者元数据含真实姓名与 QQ 邮箱 | `git log`（`36794c6`、`d96f0f4`）；仓库一旦 Public，GitHub 会展示这些身份信息 | **未改写历史**（改写会改写 commit hash，需强制推送，超出授权）；发布前请维护者选择：重写为 `Wtt-01 <noreply@…>` 后 force-push、或重建干净历史/新建公开仓库；同时开启 GitHub “Keep my email addresses private”。本报告的 `--history` 扫描会持续告警 |
| H2 | 语音模型非商业/角色声音权利风险（alan 禁止商用；openWakeWord CC BY-NC-SA；`jarvis-high` 漫威角色声音；测试音频继承） | 商业使用、随包分发、公开宣传可能侵权/违反模型许可 | 仓库未内置模型（仅安装时从原发布源下载），并已在 README/NOTICE 醒目披露；**商业用途前必须替换模型或取得授权/法律意见**（【待人工核实】） |

### 中风险

| ID | 风险 | 说明/建议 |
|---|---|---|
| M1 | 「流浪地球计划」同人作品权利不明确 | 不随仓库/安装包分发；仅用户主动下载；商业化前需授权评估 |
| M2 | 高德 API/瓦片服务条款与缓存/代理合规性 | 新增 `/__tile/` 代理与磁盘缓存；公开或商业部署前核实高德条款，必要时改为仅官方静态图/用户 Key 限制 |
| M3 | 应用图标来源/授权未确认 | 发布前确认或替换 |
| M4 | 上游 CI 的 `release` job：push `v*` tag 或手动 `workflow_dispatch` 会使用 GitHub Token 自动创建 Release | 本次未触发/未修改；在确认发布前不要推送 tag 或触发该 workflow；建议维护者后续加环境审批或移除 release job |
| M5 | 中文 KWS 模型许可未单独确认；`pip check` 元数据告警（`rapidocr-onnxruntime` 声明依赖 `opencv-python`，实际安装 `opencv-python-headless`；OCR 实际可导入） | 中文模式发布前核实模型许可；依赖告警仅元数据，不影响本次导入/测试，可后续调整 requirements 或忽略 |
| M6 | 默认 lite 语音模式 3 项语音场景因 ASR 单词识别差异失败（“rack”→“rac/rak”、“Stop”→误识） | 非结构回归；全量 ASR 模式 23/23 通过。若需 lite 模式也全过，可改进测试容错或模型选择，需真实麦克风/人工评估 |

### 低风险

- `.gitattributes` 启用后 Git 在 Windows 下产生换行提示（无害）。
- 仓库体积约 14.6 MB；最大文件 `three.module.js` / `earth-day.jpg` / `raptor-engine.html` 均属项目资产，无 >5 MB 跟踪文件。
- 上游 CI 的安装/打包脚本未在本次运行（需要 macOS/Windows 安装器构建环境，超出范围）。

---

## 5. 尚未解决的问题（需维护者决定/人工核实）

1. **Git 历史作者身份**（H1）：需在公开前重写历史并更新远端（涉及 force-push，本次未执行；等待明确确认）。
2. **图标来源**（M3）：确认或替换 `Jarvis.icns` / `jarvis.ico`。
3. **法律核实项**：`jarvis-high` 角色声音、`en_GB-alan-medium` 非商业、openWakeWord CC BY-NC-SA、流浪地球同人作品、高德服务条款/瓦片缓存、中文 KWS 许可、`tests/clips_en` 合成音频（商业场景）。逐项见 `NOTICE.md` 第 7 节。
4. **CI 发布保护**（M4）：是否在 fork 中禁用/保护 `release` job，需维护者决定。
5. **平台复测**：本修改版仅在 Windows 11 + Python 3.12 验证；macOS/Linux 未复测。
6. **桌面启动器复验**：本次在受限自动化会话中调用真实启动器时，launcher/HUD/Edge 窗口可启动，但语音子进程在会话内以 rc=5 退出（与历史沙箱/进程限制一致）；语音 Service 本身通过 `test_listen_pause` 正常监听 8765。建议在桌面环境双击 `Jarvis.cmd` 人工复验一次并查看 `~/.jarvis/launcher.log`/`voice.log`。
7. **默认 lite 测试差异**（M6）：是否调整 lite 模式模型/测试容错。
8. **意外推送事件**：`origin/compliance-review` 已包含前 4 个整改提交 `2238d40..6682857`（非本会话主动 push，疑似工具自动同步）。请维护者确认是否接受该远端分支；若不接受，需要在 GitHub 仓库/本地手动删除该远端分支（本次未再操作远端）。远端 `main` 未变，仓库可见性未变。

---

## 6. 安全检查结果

| 检查项 | 结果 |
|---|---|
| `.env` / `.env.*` | 仓库内无（`.gitignore` 已忽略） |
| `config.json` / `mihome.json` / 真实 `app/models.json.orig-backup` | 仓库内无；真实配置只在本机 `~/.jarvis/`（不在仓库）；残留备份已删除并忽略 `*.orig-backup` |
| DeepSeek Key（`sk-…`）、高德 Key、GitHub Token 等 | 跟踪文件与全部 2 个历史提交中**未发现**任何真实密钥（`--history` 扫描通过） |
| 密码/Token/私钥块/JWT/AWS/Google/Slack token | 未发现 |
| 个人绝对路径（`…\Users\<name>…`） | 源码中已无（`Jarvis.cmd` 重写）；`__pycache__` 下的绝对路径未跟踪且已忽略；`check_repo.py` 规则覆盖 |
| 日志/数据库/录音/个人配置 | 仓库内无；`tests/clips_en` 是上游合成测试音频，不是用户录音 |
| 模型权重 | 仅 `models-bundle/silero_vad.onnx`（MIT，643 KB）随仓库；其余大模型不跟踪，安装时下载到本机 |
| 真实密钥存放位置 | 本机 `~/.jarvis/config.json`（用户配置，不在仓库；本次未将其写入任何提交/文档） |
| 历史扫描结论 | 2 个提交无密钥命中；**仅提交作者真实姓名/QQ 邮箱告警（H1）** |
| `.gitignore` 规则校验 | 通过（`.env`、`config.json`、`mihome.json`、`*.log`、`*.key`、`*.pem`、`__pycache__/`、`*.py[cod]`、`/models/`） |
| 自动检查脚本 | `python tools/compliance/check_repo.py --history` → `0 error(s), 1 warning(s)`（仅 H1 作者身份） |
| 备份 | 整改前已完整备份（`../_backup/zzq-Jarvis-before-compliance-20261227-0830.zip`，含 `.git` 与两份源码副本，不在版本库内） |
| 推送/发布 | 本会话未发出 `git push`、未改仓库可见性/设置、未发布 Release/安装包；但检测到 `origin/compliance-review` 在 `6682857` 处被自动创建（原因未明，见文首事件）；未执行后续远端写操作。代理/窗口测试产生的临时进程已停止（8765/8766 端口已释放） |

---

## 7. 测试结果

环境：Windows 11（win32），Python 3.12（虚拟环境：`AppData\Local\Jarvis\venv`），Node v22.23.4；模型使用本机已安装的 `AppData\Local\Jarvis\models`（测试使用临时 `JARVIS_HOME`，不污染个人数据）。

| 检查/测试 | 命令/条件 | 结果 |
|---|---|---|
| Python 语法/字节码编译 | `python -m compileall -q jarvis app tests tools` | **通过** |
| JSON/配置解析 | `app/models.json`（15 个文件条目 + 2 个目录条目）、`config.example.json` | **通过** |
| 核心模块导入 | `jarvis.service/engine/brain/gesture/hologram/onboard/tools/tts/plugins.amap`；可选 `rapidocr_onnxruntime/cv2/mediapipe/piper/sherpa_onnx` | **全部通过** |
| 大脑 + 接入面板 | `python tests/test_brain.py`（假模型服务，无网络） | **通过**（brain + onboarding: all checks passed） |
| 流浪地球下载器/本地化 | `python tests/test_earth_migration.py`（无网络） | **通过**（ok: earth_migration） |
| 全息拆解库 | `python tests/test_holo_library.py` | **通过**（7 items，展示 aircraft-turbofan） |
| 合规脚本自检 | `python tests/test_compliance.py` | **通过**（compliance check tests OK） |
| 合规脚本（真实仓库+历史） | `python tools/compliance/check_repo.py --history` | **PASS**：0 error，1 warning（H1 作者身份） |
| 暂停聆听/语音服务启动 | `tests/test_listen_pause.py` + 假声卡（`JARVIS_STAY_ON=1`，临时 HOME） | **通过**（listen `[True, False, True]`；唤醒 14.1s；真实 Service 监听 8765 正常） |
| 23 项语音场景（完整 ASR） | `JARVIS_VOICE_LITE=0 python tests/simulate_en.py` | **23/23 通过**（x0.07~0.15 实时） |
| 23 项语音场景（默认 lite） | `python tests/simulate_en.py` | **20/23 通过**；3 项失败均为轻量 ASR 措辞差异（见 M6） |
| JS 语法 | 对 `hud/`、`tests/` 下所有 `.js` 执行 `node --check` | **全部通过** |
| 启动脚本干跑 | `JARVIS_LAUNCH_DRY=1 Jarvis.cmd` | **通过**（解析为 `pyw -3.12 <repo>/app/launch_edge.py`，不含个人路径） |
| 依赖一致性 | `python -m pip check` | 1 条元数据告警（rapidocr 要求 `opencv-python`，实际为 headless；OCR 可导入，见 M5） |
| HUD 自动化 | `tests/hud_check.js` | **未运行**：需要 Playwright/Chromium（未安装/未联网安装）；此前会话已用无头 Edge 实测过 HUD 交互，本次仅做 JS 语法与静态检查 |
| 安装器/打包 | macOS/Linux/Inno Setup 构建 | **未运行**（环境不具备；上游脚本未改动） |

---

## 8. Git 分支与提交记录

- 备份：整改前 zip（在 `../_backup/`，不在仓库）。
- 分支：`main` 保持基线 `d96f0f4`（与 `origin/main` 一致，**未改动、未推送**）；整改在独立分支 **`compliance-review`** 进行。
- 提交身份：本分支新提交使用 `Wtt-01 <Wtt-01@users.noreply.github.com>`（仅仓库本地配置 `git config user.name/user.email`，未修改全局配置）。
- 提交（基线之后，按顺序）：

| 提交 | 主题 | 主要内容 |
|---|---|---|
| `2238d40` | `chore(security): harden gitignore and remove machine-specific launcher path` | `.gitignore`、`.gitattributes`、通用 `Jarvis.cmd`、删除 `app/models.json.orig-backup` |
| `e5a40a1` | `fix(voice): restore synchronous engine processing and align test harness` | `jarvis/engine.py` 回退竞态队列、测试假声卡适配 |
| `81ef9de` | `docs: add GPL-3.0 fork notices, licence texts and project documentation` | README/NOTICE/CHANGELOG/CONTRIBUTING/SECURITY、LICENSES、字体与 model 说明 |
| `6682857` | `test(compliance): add repository compliance self-check` | `tools/compliance/check_repo.py`、`tests/test_compliance.py` |
| 本报告所在提交 | `docs: add compliance audit report` | `docs/compliance-audit-2026-12-27.md`（可用 `git log -1` 查看哈希） |

- `main` 上的 2 个历史提交（`36794c6`、`d96f0f4`）未改写（原因见 H1）；`compliance-review` 尚未合并到 `main`。
- 远端状态：`origin/main` 仍为 `d96f0f4`（未变）；`origin/compliance-review` 在 `6682857`（前 4 个整改提交被意外/自动推送，见文首事件）。报告提交 `6f4e79b` 及其后修订提交当时未推送到远端。
- 同步：`GDDXX-Jarvis` 运行副本已同步相同文件（无 `.git`、保留本机 `__pycache__` 为忽略项），未改变远端。

---

## 9. 是否达到公开发布条件

**结论：整改后可以公开发布（当前不要直接改为 Public，需先完成下列前置项）。**

已完成、使仓库达到可公开状态的工作：

- GPL-3.0 许可证完整保留（未更换/未改动）；上游来源、非官方修改版、修改者 Wtt-01、修改日期均已显著声明。
- README/NOTICE/CHANGELOG/CONTRIBUTING/SECURITY/LICENSE 文书齐全；第三方素材来源、许可、限制与待核实项逐项记录。
- 内置第三方素材的许可文本/版权声明已补齐；需要用户自行从原发布源下载的受限模型不随仓库分发，且限制已在文档中醒目标注。
- 密钥/个人配置/日志/数据库/个人路径已从仓库与启动脚本清除；`.gitignore` 与自动检查脚本可用；未发现历史密钥。
- 代码修改未破坏既有离线测试；语音场景完整 ASR 模式 23/23；语音 Service 启动通过；未改核心功能与模型。

公开发布前仍建议/必须完成的维护者动作（不阻塞非商业源码发布，但需明确告知与决定）：

1. **处理 Git 历史中的作者姓名/邮箱（H1）**——公开前必须决定是否重写 2 个基线提交为 GitHub noreply 身份并 force-push；否则 Public 后会暴露个人邮箱。
2. **确认或替换应用图标**（M3）。
3. **评估是否禁用/保护 CI 的 release job**（M4），发布前不要推 tag 或手动触发。
4. **商业用途前**完成 `NOTICE.md` 第 7 节全部法律核实/模型替换；非商业个人使用按现有声明可公开发布源码。
5. 在桌面环境人工复验 `Jarvis.cmd` 启动（窗口 + 语音守护）；在 macOS/Linux 发布前按上游流程补测。
6. 若要正式 Public：由维护者在 GitHub 仓库设置中手动更改可见性（本次未操作，且任务要求保持 Private）。另请确认 `origin/compliance-review` 意外出现的原因并决定保留/删除该远端分支。

---

## 10. 审计方法可复核记录

- 备份：`../_backup/zzq-Jarvis-before-compliance-20261227-0830.zip`
- 许可文本来源：Google Fonts 官方仓库（`LICENSES/OFL-1.1/*`、`Syncopate` Apache 文本与 METADATA 版权行）、`snakers4/silero-vad`（MIT）、`wheresryan22/anatomy`（MIT）、`dscripka/openWakeWord` README（CC BY-NC-SA 4.0）、HF 模型卡（`jgkawell/jarvis` 声明 MIT、`en_GB-alan-medium` MODEL_CARD 声明 All rights reserved、`FunAudioLLM/SenseVoiceSmall` MODE LICENCE v1.1、`nvidia/parakeet-tdt-0.6b-v2` CC-BY-4.0、`hexgrad/Kokoro-82M` Apache-2.0），核对日期 2026-12-27。
- 依赖许可依据本机虚拟环境 `*.dist-info/METADATA`（`piper-tts` GPL-3.0-or-later、`imageio-ffmpeg` BSD-2-Clause + FFmpeg `--enable-gpl --enable-version3`、其余见 `NOTICE.md` 第 4 节）。
- 复核命令：`python tools/compliance/check_repo.py --history`、`python -m compileall -q jarvis app tests tools`、上述各测试文件。
