from __future__ import annotations

import asyncio
import time
import uuid
from dataclasses import dataclass
from typing import Any

from bridge.protocol import BridgeError


@dataclass(slots=True)
class PendingApproval:
    approval_id: str
    action: str
    details: dict[str, Any]
    created_at: float
    future: asyncio.Future[bool]


class ApprovalManager:
    def __init__(self, history_limit: int = 100) -> None:
        self.pending: dict[str, PendingApproval] = {}
        self.history: list[dict[str, Any]] = []
        self.history_limit = history_limit

    async def request(self, action: str, details: dict[str, Any], timeout: float = 300) -> bool:
        if not isinstance(action, str) or not action or len(action) > 100:
            raise BridgeError("InvalidApproval", "approval action is invalid")
        loop = asyncio.get_running_loop()
        approval_id = uuid.uuid4().hex
        approval = PendingApproval(approval_id, action, details, time.time(), loop.create_future())
        self.pending[approval_id] = approval
        try:
            approved = await asyncio.wait_for(asyncio.shield(approval.future), timeout=timeout)
        except TimeoutError as error:
            self.pending.pop(approval_id, None)
            self._record(approval, False, "timeout")
            raise BridgeError("ApprovalTimeout", f"Approval was not decided within {timeout:g} seconds") from error
        finally:
            self.pending.pop(approval_id, None)
        self._record(approval, approved, "approved" if approved else "denied")
        if not approved:
            raise BridgeError("ApprovalDenied", f"Approval denied for {action}")
        return True

    def resolve(self, approval_id: str, approved: bool) -> dict[str, Any]:
        if not isinstance(approval_id, str) or not approval_id:
            raise BridgeError("InvalidApproval", "approval_id is required")
        if not isinstance(approved, bool):
            raise BridgeError("InvalidApproval", "approved must be a boolean")
        item = self.pending.get(approval_id)
        if item is None or item.future.done():
            raise BridgeError("ApprovalNotFound", "Approval request is no longer pending")
        item.future.set_result(approved)
        return {"approval_id": approval_id, "status": "approved" if approved else "denied"}

    def snapshot(self) -> list[dict[str, Any]]:
        return [
            {
                "approval_id": item.approval_id,
                "action": item.action,
                "details": item.details,
                "created_at": item.created_at,
            }
            for item in self.pending.values()
        ]

    def _record(self, item: PendingApproval, approved: bool, status: str) -> None:
        self.history.append(
            {
                "approval_id": item.approval_id,
                "action": item.action,
                "status": status,
                "approved": approved,
                "timestamp": time.time(),
            }
        )
        if len(self.history) > self.history_limit:
            del self.history[:-self.history_limit]
