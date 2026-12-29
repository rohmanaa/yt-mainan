from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


MAX_REQUEST_ID_LENGTH = 128
MAX_TOOL_NAME_LENGTH = 100
MAX_ARGUMENT_BYTES = 512 * 1024


@dataclass(slots=True)
class BridgeError(Exception):
    code: str
    message: str
    status: str = "error"

    def __str__(self) -> str:
        return self.message

    def as_dict(self, request_id: str | None = None) -> dict[str, Any]:
        return {
            "request_id": request_id,
            "status": self.status,
            "error": {"type": self.code, "message": self.message},
        }


def validate_tool_request(tool: str, arguments: dict[str, Any], timeout: float | None = None) -> None:
    if not isinstance(tool, str) or not tool or len(tool) > MAX_TOOL_NAME_LENGTH:
        raise BridgeError("InvalidTool", "tool must be a non-empty string of at most 100 characters")
    if not isinstance(arguments, dict):
        raise BridgeError("InvalidArguments", "arguments must be a JSON object")
    try:
        size = len(json.dumps(arguments, ensure_ascii=False).encode("utf-8"))
    except (TypeError, ValueError) as error:
        raise BridgeError("InvalidArguments", f"arguments are not JSON serializable: {error}") from error
    if size > MAX_ARGUMENT_BYTES:
        raise BridgeError("RequestTooLarge", "arguments exceed the 512 KiB request limit")
    if timeout is not None and (isinstance(timeout, bool) or not 1 <= float(timeout) <= 600):
        raise BridgeError("InvalidTimeout", "timeout must be between 1 and 600 seconds")


def parse_response(raw: str) -> dict[str, Any]:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as error:
        raise BridgeError("InvalidResponse", f"Blender sent invalid JSON: {error.msg}") from error
    if not isinstance(value, dict):
        raise BridgeError("InvalidResponse", "Blender response must be a JSON object")
    request_id = value.get("request_id")
    status = value.get("status")
    if not isinstance(request_id, str) or len(request_id) > MAX_REQUEST_ID_LENGTH:
        raise BridgeError("InvalidResponse", "Blender response has an invalid request_id")
    if status not in {"ok", "error"}:
        raise BridgeError("InvalidResponse", "Blender response status must be ok or error")
    return value
