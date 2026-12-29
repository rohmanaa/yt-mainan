from __future__ import annotations

import ipaddress
import os
import secrets
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
_TOKEN_PLACEHOLDER = "GENERATE_A_LOCAL_TOKEN"


@dataclass(frozen=True, slots=True)
class BridgeConfig:
    project_root: Path
    host: str
    websocket_port: int
    dashboard_host: str
    dashboard_port: int
    request_timeout_seconds: float
    queue_limit: int
    workspace_root: Path
    allow_external_paths: bool
    auth_token: str
    require_approval_for_script: bool
    require_approval_for_overwrite: bool
    require_approval_for_delete: bool
    default_engine: str
    resolution_x: int
    resolution_y: int
    samples: int

    @classmethod
    def load_or_create(cls, project_root: Path = PROJECT_ROOT) -> BridgeConfig:
        root = project_root.expanduser().resolve()
        config_dir = root / "config"
        config_dir.mkdir(parents=True, exist_ok=True)
        local_path = config_dir / "local.toml"
        if not local_path.exists():
            cls._create_local_config(root, local_path)
        with local_path.open("rb") as stream:
            raw = tomllib.load(stream)
        return cls.from_mapping(root, raw)

    @classmethod
    def from_mapping(cls, project_root: Path, raw: dict[str, Any]) -> BridgeConfig:
        bridge = raw.get("bridge", {})
        workspace = raw.get("workspace", {})
        security = raw.get("security", {})
        render = raw.get("render", {})
        config_dir = project_root / "config"
        workspace_value = Path(workspace.get("root", ".."))
        workspace_root = (config_dir / workspace_value).resolve()
        token = security.get("auth_token")
        if not isinstance(token, str) or len(token) < 32 or token == _TOKEN_PLACEHOLDER:
            raise ValueError("security.auth_token must be a generated token with at least 32 characters")
        host = str(bridge.get("host", "127.0.0.1"))
        dashboard_host = str(bridge.get("dashboard_host", "127.0.0.1"))
        _require_loopback(host, "bridge.host")
        _require_loopback(dashboard_host, "bridge.dashboard_host")
        websocket_port = _bounded_int(bridge.get("websocket_port", 8766), "bridge.websocket_port", 1, 65535)
        dashboard_port = _bounded_int(bridge.get("dashboard_port", 8765), "bridge.dashboard_port", 1, 65535)
        queue_limit = _bounded_int(bridge.get("queue_limit", 64), "bridge.queue_limit", 1, 1024)
        timeout = float(bridge.get("request_timeout_seconds", 30))
        if not 1 <= timeout <= 600:
            raise ValueError("bridge.request_timeout_seconds must be between 1 and 600")
        return cls(
            project_root=project_root.resolve(),
            host=host,
            websocket_port=websocket_port,
            dashboard_host=dashboard_host,
            dashboard_port=dashboard_port,
            request_timeout_seconds=timeout,
            queue_limit=queue_limit,
            workspace_root=workspace_root,
            allow_external_paths=bool(workspace.get("allow_external_paths", False)),
            auth_token=token,
            require_approval_for_script=bool(security.get("require_approval_for_script", True)),
            require_approval_for_overwrite=bool(security.get("require_approval_for_overwrite", True)),
            require_approval_for_delete=bool(security.get("require_approval_for_delete", True)),
            default_engine=str(render.get("default_engine", "BLENDER_EEVEE")),
            resolution_x=_bounded_int(render.get("resolution_x", 1280), "render.resolution_x", 64, 16384),
            resolution_y=_bounded_int(render.get("resolution_y", 720), "render.resolution_y", 64, 16384),
            samples=_bounded_int(render.get("samples", 32), "render.samples", 1, 4096),
        )

    @staticmethod
    def _create_local_config(project_root: Path, local_path: Path) -> None:
        example_path = project_root / "config" / "example.toml"
        content = example_path.read_text(encoding="utf-8")
        token = secrets.token_urlsafe(48)
        content = content.replace(f'auth_token = "{_TOKEN_PLACEHOLDER}"', f'auth_token = "{token}"')
        if _TOKEN_PLACEHOLDER in content:
            raise ValueError("Could not replace the auth token placeholder in config/example.toml")
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        descriptor = os.open(local_path, flags, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)


def _require_loopback(host: str, field: str) -> None:
    if host.lower() == "localhost":
        return
    try:
        address = ipaddress.ip_address(host)
    except ValueError as error:
        raise ValueError(f"{field} must be localhost or a loopback IP address") from error
    if not address.is_loopback:
        raise ValueError(f"{field} must bind to localhost by default")


def _bounded_int(value: Any, field: str, minimum: int, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
        raise ValueError(f"{field} must be an integer in [{minimum}, {maximum}]")
    return value
