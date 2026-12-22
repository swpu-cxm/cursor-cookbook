"""
示意补丁：缓解 bots_refresh 已回传但助手列表仍陈旧的问题。
真实行号以服务器 command_runtime.py 为准（日志指向 ~367、~384、~298）。
不在此部署。
"""


def _apply_bots_payload(self, payload: dict) -> int:
    """与 orca.bots.sync.v1 下行载荷共用，写入 storage.plugin。"""
    if payload.get("type") not in (None, "orca.bots.sync.v1"):
        return 0
    bots = payload.get("bots") or payload.get("agents") or []
    self._storage.set("orca_bots", bots)
    return len(bots)


async def _on_command_finished(self, command: str, envelope: dict) -> None:
    await self._push_result_to_wecom(envelope)

    if command not in ("bots_refresh", "orca bots refresh"):
        return

    body = envelope.get("body") or envelope
    inline = body if "bots" in body or body.get("type") == "orca.bots.sync.v1" else None
    if inline:
        count = self._apply_bots_payload(inline)
        self._log.info("已更新助手列表，共 %s 个（随命令结果）", count)