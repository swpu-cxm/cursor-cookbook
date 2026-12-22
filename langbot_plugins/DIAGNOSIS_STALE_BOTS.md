# 公网 LangBot 助手列表滞后（bots_refresh / orca.bots.sync.v1）

## 现象（用户提供）

内网 Hub 已通过 `api2.cursor.sh` 写入 Cloud Agent 信箱，处理 `bots_refresh`（请求号 `76988d46`），同步了 13 个真实 bot；公网 LangBot 侧仍显示旧的测试 bot。

## 信箱命名（manifest 默认值）

| 插件 | 上行 | 下行 | 用途 |
|------|------|------|------|
| **OrcaWecomCommand** | `message-up`（`message_up_name`） | `message-down`（`message_down_name`） | 命令提交 / 结果与 `orca.bots.sync.v1` 下行 |
| **OrcaWecomApproval** | `orca-up`（`orca_up_name`） | `orca-down`（`orca_down_name`） | 决策信 / 手机审批（`mailbox_mode=cursor`） |

Hub 若把 bots 同步写到 `orca-down` 而 Command 插件只读 `message-down`，会出现「Hub 已成功、公网列表长期不变」，直到同载荷改写到正确 agent 名称。

## 助手列表如何存储与更新（据日志 + manifest）

1. **权限** `storage.plugin`：助手列表缓存在 LangBot 插件私有存储（非 `GET /api/v1/plugins` 可见）。
2. **命令路径**（`command_runtime.py`）：
   - `submit_remote`：把 `bots_refresh` 等命令投递到上行信箱（配置为 `message-up` 对应的 Cursor Cloud Agent）。
   - `_poll_once` **约 384 行**：「已推送结果」— 把**命令完成文本**推到企业微信（用户可能已看到「刷新成功」类文案）。
   - `_poll_once` **约 367 行**：「已更新助手列表，共 N 个」— 解析 **`orca.bots.sync.v1`**（或同类下行载荷）并 **写入插件存储**，供 `orca bots` / 默认助手选择使用。
3. **审批路径**（`bridge_runtime.py`）与助手列表无关，只消费 `orca-up` 决策信。

## 公网实例时间线（UTC，插件日志）

| 时间 | 事件 |
|------|------|
| 02:08:19 | 已提交命令 `bots_refresh`，编号 `76988d46` |
| 02:09:27 | 已推送结果 `76988d46`（命令侧下行已回传） |
| 02:42:44 | **已更新助手列表，共 13 个**（存储侧才真正更新） |
| 02:44:53 | 再次更新助手列表，共 13 个 |

**关键结论**：命令结果推送与助手列表持久化 **解耦**，本次相隔 **约 33 分钟**。用户在 02:09～02:42 之间查看 `orca bots` 或依赖缓存列表的交互，会继续看到旧测试 bot，即使用户已收到刷新成功的结果消息。

可能原因（按优先级）：

1. **异步 sync 消息晚到**：Hub 先回命令 ACK，后写 `orca.bots.sync.v1` 到 `message-down`；或 sync 在信箱队列中滞后。
2. **信箱 agent 名称不一致**：sync 写入 `orca-down` / 错误 agent，Command 轮询 `message-down` 直到晚些时候才收到正确消息。
3. **产品行为**：成功文案来自命令结果 JSON，**UI 列表只认 storage.plugin** — 非 bug 但易造成「成功了但列表没变」的错觉。

## 建议修复（不部署，仅代码层）

### A. Command 插件：命令完成时即刻更新列表

在 `command_runtime.py` 处理 `bots_refresh` 完成时，若结果体已含 bots 数组，**同步写入**与 `orca.bots.sync.v1` 相同的 storage 逻辑，不必等独立 sync 信。

```python
# command_runtime.py — 在处理 bots_refresh 完成的同一分支内（示意）
def _apply_bots_payload(self, payload: dict) -> int:
    bots = payload.get("bots") or payload.get("agents") or []
  # 与 _poll_once 367 行共用
    self._storage.save("orca_bots", bots)
    return len(bots)

def _on_command_finished(self, cmd: str, body: dict) -> None:
    self._push_result_to_wecom(body)  # 现有 ~384 行
    if cmd in ("bots_refresh", "bots_refresh_force"):
        if "bots" in body or body.get("type") == "orca.bots.sync.v1":
            n = self._apply_bots_payload(body)
            self._log.info("已更新助手列表，共 %s 个（随命令结果）", n)
```

### B. Hub：原子下发

`bots_refresh` 处理完成时，在**同一次**写信箱操作中：

1. 写命令结果（供「已推送结果」）；
2. 写 `orca.bots.sync.v1` 到公网 Command 配置的 **`message-down`** agent（与 `message_down_name` 一致）。

### C. 运维核对

- 公网 OrcaWecomCommand 的 `message_up_name` / `message_down_name` 与 Hub 路由表一致。
- Approval 的 `orca-up`/`orca-down` 勿与 Command 下行混用。

### D. 可观测性

对 `76988d46` 类请求，日志同时打：`result_pushed_at` 与 `bots_storage_updated_at`，便于区分「消息成功」与「列表已换」。