# Contributing / 参与贡献

感谢你愿意改进 `zzq-Jarvis`。本仓库是上游 [shitoudaidi/GDDXX-Jarvis](https://github.com/shitoudaidi/GDDXX-Jarvis)
（GPL-3.0）的非官方修改版。

## 基本规则

1. **许可证**：本项目按 GNU GPL-3.0 发布。提交贡献即表示你同意你的贡献以 GPL-3.0 授权；不要加入与 GPL-3.0 不兼容的代码或素材。
2. **保留上游声明**：不要删除或改写原项目版权、作者、LICENSE 与 NOTICE 中的声明。修改版需按 GPL-3.0 §5(a) 保留“已修改”的显著说明。
3. **不要提交敏感信息**：API Key、Token、密码、`.env`、`config.json`、`mihome.json`、日志、数据库、个人路径、本机用户名、模型权重与 Personal 录音**一律不得**进入 Git（包括提交消息）。若发现已提交的密钥，请立即按 [SECURITY.md](SECURITY.md) 处理：先撤销并重新生成密钥，再清理历史。
4. **第三方素材**：新增字体、图片、音频、3D 模型、代码片段或模型文件前，请确认其许可证并同步更新 `NOTICE.md` 与 `LICENSES/`；来源不明或授权不明确的素材不要合入。非商业/禁止再分发的素材不要放入仓库，改为安装时由用户从原始发布源获取，并在 `NOTICE.md` 中注明限制。
5. **不要擅自改许可证或核心业务**：许可证保持 GPL-3.0；涉及语音/唤醒/地图/模型的核心改动请说明动机、兼容性与回退方案，不为了测试通过而降低安全要求或删除功能。

## 开发与自检

- 推荐 Python 3.12（Windows 11 已验证；macOS/Linux 需自行测试）。依赖见 `requirements.txt`。
- 提交前至少运行：

```bash
python -m compileall -q jarvis app tests tools
python tests/test_brain.py
python tests/test_earth_migration.py
python tests/test_holo_library.py
python tools/compliance/check_repo.py
```

- 需要模型/声卡的测试见 `tests/simulate_en.py`、`tests/test_listen_pause.py`、`tests/smoke_service.py`。
- 改了前端（`hud/`）请确认无脚本报错（可参考 `tests/hud_check.js`，需要 Playwright）。
- 更新 `CHANGELOG.md`，并保持 `NOTICE.md`、`README.md` 与实际功能一致（不要写尚未实现的承诺）。

## 提交与反馈

- 提交信息建议使用 `feat:`、`fix:`、`docs:`、`chore(security):`、`test:` 等前缀；一个提交聚焦一件事。
- Pull Request 请说明改动内容、验证方式、是否涉及许可证/第三方素材/隐私数据。
- 问题反馈：<https://github.com/Wtt-01/zzq-Jarvis/issues>（仓库未公开时通过维护者渠道）。请先移除日志中的密钥、个人路径与隐私。
- 安全漏洞不要公开提 Issue，按 [SECURITY.md](SECURITY.md) 私下报告。
