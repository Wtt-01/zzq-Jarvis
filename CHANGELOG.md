# Changelog — Wtt-01/zzq-Jarvis（非官方修改版）

本文件记录本修改版相对上游 [shitoudaidi/GDDXX-Jarvis](https://github.com/shitoudaidi/GDDXX-Jarvis) **2.0.4** 的改动。
上游自己的版本说明见 [docs/release-notes.md](docs/release-notes.md)；上游原有功能与版权声明保持不动。
日期均为本地时间（UTC+8）。许可：GNU GPL-3.0；第三方素材限制见 [NOTICE.md](NOTICE.md)。

## [未发布 — Fork 基线 2.0.4] 2026-12-27

### 合规与文档 / Compliance & docs
- 重写 `NOTICE.md`：逐项核对并列出仓库内置素材、安装时下载的模型、可选扩展、Python 依赖、外部服务、商标/角色与待人工核实项；补充 `LICENSES/` 目录（OFL 1.1 字体许可、Apache-2.0、Silero VAD 与 anatomy 图的 MIT 全文）及各字体/模型说明。
- 新增本文件 `CHANGELOG.md`、`CONTRIBUTING.md`、`SECURITY.md` 与审计报告 `docs/compliance-audit-2026-12-27.md`。
- `README.md` 增加非官方修改版声明、上游地址/维护者 Wtt-01/修改日期、相对上游的改动清单、本修改版的源码安装与配置/更新/反馈/许可限制说明；不再暗示本修改版有预编译安装包。
- `.gitignore` 扩展为完整的密钥/本地配置/日志/数据库/缓存/模型/构建产物忽略规则；新增 `.gitattributes` 对二进制与 Windows 脚本的换行约定。
- 删除开发期残留备份 `app/models.json.orig-backup`；`Jarvis.cmd` 改为不含本机绝对路径的通用启动脚本。
- 新增 `tools/compliance/check_repo.py`（无第三方依赖）：检查跟踪文件中的密钥/个人路径、禁止提交的文件类型、必需文档与许可文件、GPL-3.0 LICENSE 完整性，可选扫描 Git 历史。

### 新增功能 / 改进（2026-12-15 ~ 2026-12-26 的工作汇总）
- **Windows Edge 启动器**：新增 `app/launch_edge.py`（Edge `--app` 窗口 + 进程内 HUD 静态服务 + 本地 `/__tile/` 瓦片代理 + 语音服务守护与 `JARVIS_STAY_ON=1`）、`app/stop.py`；HUD 返回 `Cache-Control: no-store` 并在资源 URL 加版本参数；`Jarvis.cmd` 自动寻找本机 Python 3.12/venv。
- **路线地图**：`jarvis/plugins/amap.py` 增加高德高清底图拼接与瓦片访问缓存；`hud/js/nav.js`、`hud/css/hud.css` 增加 2D 平面瓦片视图（缩放/平移/复位/比例尺/指北针）、3D 全息着色器与方形蒙版重做、滚轮缩放、左键 360° 旋转与倾角、Shift/右键平移、双击复位、3D/2D 图例切换与模式记忆（localStorage `jarvis.holoMode`）；无底图时 2D 禁用并回退 3D。
- **地图与 HUD 联动**：地图打开时保留底部双语字幕卡（`body.map-open` 样式）；行程卡增加「查看路线地图」「扫码导航」按钮与内嵌二维码行；点击行程卡/迷你路线条/按钮可重开上次路线；`jarvis/service.py` 新增 `trip_last` 协议，缓存并重发最近一条路线；`jarvis/plugins/amap.py` 为路线/天气指令提供强制工具调用提示。
- **语音链路**：`jarvis/service.py` Windows 优先 WASAPI 共享模式（失败自动回退默认 host API）、麦克风队列有界丢弃、回答流式按句 TTS；`jarvis/engine.py` 强唤醒跳过多余 ASR 校验、唤醒后延迟 ack、`pending_ack` 定时兜底（语音识别保持引擎线程同步执行——曾试验的独立后台转写队列会与 VAD/超时状态产生竞态并导致 23 项语音场景测试失败，已回退，修复后全量 ASR 模式 23/23 通过）；`jarvis/brain.py` 新增 SSE 流式 `answer_pair_stream` 与按句切分（遇 `【中文】` 停止朗读英文部分）；`jarvis/plugins/amap.py` 城市解析缓存 7 天。
- **健壮性/交互**：`jarvis/tts.py` ffmpeg 失败时 numpy 回退与异常兜底；`jarvis/platforms/generic.py` 兼容 MediaPipe Tasks `HandLandmarker`；`jarvis/aec.py`、`jarvis/models.py`、`app/models.json` 修正与调整；`hud/js/creator.js`、`loop.js`、`live.js`、`holo-lib.js`、`interaction.js`、`skins.js`、`boot.js`、`index.html` 的防重叠与交互修复。

- **测试与兼容修复（2026-12-27）**：`tests/test_listen_pause.py`、`tests/smoke_service.py`、`tests/fake_service.py` 的假声卡适配 `device/latency` 流参数；`jarvis/engine.py` 回退竞态的后台转写队列；新增 `tests/test_compliance.py`。

### 测试与验证（2026-12-27）
- Python `compileall`、核心模块导入、离线测试（`tests/test_brain.py`、`tests/test_earth_migration.py`、`tests/test_holo_library.py`、`tests/test_compliance.py`、`tests/test_listen_pause.py`）、完整语音场景 `tests/simulate_en.py`（`JARVIS_VOICE_LITE=0` 时 23/23；默认 lite 模式 20/23，3 项因轻量 ASR 单词识别差异）结果详见审计报告 `docs/compliance-audit-2026-12-27.md`；未在 macOS/Linux 上复测本修改版。

## 上游基线 / Upstream baseline
- 基于 [shitoudaidi/GDDXX-Jarvis](https://github.com/shitoudaidi/GDDXX-Jarvis) `2.0.4`（`VERSION` = `2.0.4`，GPL-3.0）。上游历史版本说明见 `docs/release-notes.md`。
