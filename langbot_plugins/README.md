# LangBot Orca 插件（工作区重建）

本目录来自公网 LangBot 实例 `https://langbot.cxmgxj.cn` 的 API 元数据与资产拉取，用于 Cloud Agent 离线诊断。**Python 源码未包含在 LangBot 本地安装插件的公开下载 API 中**（见 `SOURCE_LIMITATIONS.md`）。

## 已识别 Orca 相关插件

| Author | Name | Version |
|--------|------|---------|
| cxm | OrcaWecomCommand | 0.1.11 |
| cxm | OrcaWecomApproval | 0.3.7 |

## 目录内文件

- `cxm/OrcaWecomCommand/`、`cxm/OrcaWecomApproval/`：manifest 与组件清单、图标
- `plugin_metadata_export.json`：从 `GET /api/v1/plugins` 导出的清单（不含运行时 secret）
- `DIAGNOSIS_STALE_BOTS.md`：bots_refresh 与助手列表不同步的诊断结论
- `SOURCE_LIMITATIONS.md`：API 无法拉取源码的说明

服务器日志中出现的实现文件（仅文件名，未下载到本机）：

**OrcaWecomCommand**

- `main.py` — `OrcaWecomCommandPlugin`
- `command_runtime.py` — `submit_remote`, `_poll_once`（约 367、384 行）
- `components/event_listener/default.py` — `DefaultEventListener`

**OrcaWecomApproval**

- `main.py` — `OrcaWecomApprovalPlugin`
- `bridge_runtime.py` — `poll_mailbox`, `note_phone_chain`
- `components/webhooks/callback.py` — `WecomCallback`