from __future__ import annotations

import asyncio
import time
import uuid
from collections import deque
from dataclasses import dataclass
from typing import Any

from bridge.protocol import BridgeError, parse_response, validate_tool_request


@dataclass(slots=True)
class PendingRequest:
    request_id: str
    tool: str
    future: asyncio.Future[dict[str, Any]]
    started_at: float


class CommandBus:
    def __init__(self, queue_limit: int = 64, history_limit: int = 200) -> None:
        self.commands: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=queue_limit)
        self.pending: dict[str, PendingRequest] = {}
        self.history: deque[dict[str, Any]] = deque(maxlen=history_limit)
        self.accepting_commands = True
        self.connected = False
        self.connected_at: float | None = None
        self._connection: Any = None

    async def attach(self, connection: Any) -> bool:
        if self.connected:
            return False
        self._connection = connection
        self.connected = True
        self.connected_at = time.time()
        return True

    async def detach(self, connection: Any) -> None:
        if self._connection is not connection:
            return
        self._connection = None
        self.connected = False
        self.connected_at = None
        for request_id, pending in list(self.pending.items()):
            if not pending.future.done():
                pending.future.set_result(
                    BridgeError("Disconnected", "Blender disconnected before completing the request").as_dict(request_id)
                )
        self.pending.clear()
        while True:
            try:
                self.commands.get_nowait()
                self.commands.task_done()
            except asyncio.QueueEmpty:
                break

    async def execute(
        self,
        tool: str,
        arguments: dict[str, Any],
        timeout: float = 30,
    ) -> dict[str, Any]:
        validate_tool_request(tool, arguments, timeout)
        if not self.accepting_commands:
            raise BridgeError("ConnectionPaused", "Bridge is paused from the dashboard")
        if not self.connected:
            raise BridgeError("BlenderDisconnected", "No authenticated Blender add-on is connected")
        loop = asyncio.get_running_loop()
        request_id = uuid.uuid4().hex
        future: asyncio.Future[dict[str, Any]] = loop.create_future()
        pending = PendingRequest(request_id, tool, future, time.monotonic())
        self.pending[request_id] = pending
        command = {
            "request_id": request_id,
            "tool": tool,
            "arguments": arguments,
            "timeout_seconds": float(timeout),
            "issued_at": time.time(),
        }
        try:
            self.commands.put_nowait(command)
        except asyncio.QueueFull as error:
            self.pending.pop(request_id, None)
            raise BridgeError("QueueFull", "Bridge command queue is full") from error
        try:
            response = await asyncio.wait_for(asyncio.shield(future), timeout=float(timeout))
        except TimeoutError:
            self.pending.pop(request_id, None)
            response = BridgeError("Timeout", f"Blender did not finish {tool} within {timeout:g} seconds", "timeout").as_dict(
                request_id
            )
        finally:
            self.pending.pop(request_id, None)
        elapsed_ms = round((time.monotonic() - pending.started_at) * 1000, 3)
        self.history.append(
            {
                "request_id": request_id,
                "tool": tool,
                "status": response.get("status", "error"),
                "duration_ms": elapsed_ms,
                "timestamp": time.time(),
                "error": response.get("error"),
            }
        )
        return response

    async def next_command(self) -> dict[str, Any]:
        return await self.commands.get()

    async def resolve(self, raw: str) -> bool:
        response = parse_response(raw)
        pending = self.pending.get(response["request_id"])
        if pending is None or pending.future.done():
            return False
        pending.future.set_result(response)
        return True

    def status(self) -> dict[str, Any]:
        return {
            "connected": self.connected,
            "connected_at": self.connected_at,
            "accepting_commands": self.accepting_commands,
            "pending_count": len(self.pending),
            "queue_depth": self.commands.qsize(),
            "queue_limit": self.commands.maxsize,
        }

    def history_snapshot(self, limit: int = 100) -> list[dict[str, Any]]:
        if isinstance(limit, bool) or not 1 <= limit <= self.history.maxlen:
            raise BridgeError("InvalidLimit", f"history limit must be between 1 and {self.history.maxlen}")
        return list(self.history)[-limit:]

    def set_accepting(self, accepting: bool) -> dict[str, Any]:
        self.accepting_commands = bool(accepting)
        return self.status()
