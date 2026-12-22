# LangBot API 源码下载限制（实测）

对 `install_source: local` 的 cxm 插件，在持有 `X-API-Key` 时测试结果如下。

## 可用

| 端点 | 结果 |
|------|------|
| `GET /api/v1/plugins` | 完整清单、组件 manifest、配置 schema |
| `GET /api/v1/plugins/{author}/{name}` | 同上（`plugin_config` 在 API 响应中为空对象，未返回 secret） |
| `GET /api/v1/plugins/{author}/{name}/readme` | `200`，正文为空 |
| `GET /api/v1/plugins/{author}/{name}/assets/icon.svg` | `200`，可下载图标 |
| `GET /api/v1/plugins/{author}/{name}/logs` | 运行日志（含模块与行号） |

## 不可用 / 无效

- `.../assets/{main.py,lib/*}` → `404`
- `.../package`、`.../download`、`.../files/*`、`.../source` → `404`
- `GET ...?include_source=true` → 无额外 `source` 字段
- `metadata.repository` 为 `https://langbot.cxmgxj.cn`，**非 Git 仓库**
- `GET /api/v1/marketplace/plugins/cxm/OrcaWecomCommand` → 未上架市场
- 公网 GitHub / 已授权 `swpu-cxm/*` 仓库中未找到 `OrcaWecom*` 源码

完整 Python 包仅存在于 LangBot 主机本地插件目录；需 SSH/卷挂载或在上游单独托管源码后才能完整克隆。