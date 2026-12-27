# Security Policy / 安全策略

## 支持的版本

本项目是个人维护的非官方修改版，只在最新提交上接受安全修复；不承诺为旧版本提供补丁。

## 报告漏洞

请不要为安全问题直接创建公开 Issue。请通过仓库维护者（GitHub: [@Wtt-01](https://github.com/Wtt-01)）提供的私下渠道报告，并尽量包含：

- 受影响的文件/功能与版本（commit 或 `VERSION`）；
- 复现步骤与影响说明；
- 如涉及密钥，请**只说明密钥类型与泄露位置，不要在报告里粘贴完整密钥**。

## 密钥与个人数据

- Jarvis 的 DeepSeek/高德等 API Key、米家 token 等只应保存在用户本机的 `~/.jarvis/config.json`、`~/.jarvis/mihome.json`（文件权限仅当前用户），**不在仓库、日志或示例配置中**。`config.example.json` 只含占位符。
- 仓库已通过 `.gitignore` 忽略 `.env*`、`config.json`、`mihome.json`、`*.key` / `*.pem`、`*.log`、数据库、模型与构建产物；请勿强行 `git add -f`。
- 自动化自检：`python tools/compliance/check_repo.py`（可加 `--history` 扫描 Git 历史）。
- **如果密钥曾经被提交或公开**：立即到服务商控制台撤销/轮换（DeepSeek、高德等），不要只删除当前文件——Git 历史、fork、缓存与 CI 日志仍可能保留旧密钥。随后再清理历史并通知维护者。
- 本地日志（`~/.jarvis/*.log`）可能包含对话文本与设备信息；对外提供日志前请先脱敏。

## 依赖与外部服务

- Python 依赖从 PyPI 安装，语音模型从原始发布源下载并校验大小/sha256（见 `app/models.json`）；本修改版不内置模型权重。
- 高德地图接口/瓦片、大模型 API 等外部服务的数据与凭据由用户自行提供，使用受对应服务条款约束。
- 本文件与 `NOTICE.md` 不构成法律意见；许可与合规问题请按 `NOTICE.md` 第 7 节逐项核实。
