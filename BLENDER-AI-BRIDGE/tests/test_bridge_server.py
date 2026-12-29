from __future__ import annotations

import asyncio
import json
import shutil
from dataclasses import replace
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest
from websockets.asyncio.client import connect
from websockets.exceptions import InvalidStatus

from bridge.bus import CommandBus
from bridge.config import BridgeConfig
from bridge.protocol import BridgeError
from bridge.server import BridgeServer


def make_config(root: Path) -> BridgeConfig:
    (root / "config").mkdir(parents=True, exist_ok=True)
    return replace(
        BridgeConfig.from_mapping(
            root,
            {
                "bridge": {"host": "127.0.0.1", "dashboard_host": "127.0.0.1", "queue_limit": 4},
                "workspace": {"root": "..", "allow_external_paths": False},
                "security": {"auth_token": "test-token-" + "x" * 40},
                "render": {},
            },
        ),
        websocket_port=0,
        dashboard_port=0,
    )


def test_local_config_generates_token_without_changing_example(tmp_path: Path) -> None:
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    example = Path(__file__).resolve().parents[1] / "config" / "example.toml"
    shutil.copyfile(example, config_dir / "example.toml")

    config = BridgeConfig.load_or_create(tmp_path)
    local_path = config_dir / "local.toml"
    assert local_path.is_file()
    assert len(config.auth_token) >= 48
    assert config.auth_token != "GENERATE_A_LOCAL_TOKEN"
    assert config.workspace_root == tmp_path.resolve()
    assert "GENERATE_A_LOCAL_TOKEN" in (config_dir / "example.toml").read_text(encoding="utf-8")
    assert BridgeConfig.load_or_create(tmp_path).auth_token == config.auth_token


def test_non_loopback_bind_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="must bind to localhost"):
        BridgeConfig.from_mapping(
            tmp_path,
            {
                "bridge": {"host": "0.0.0.0", "dashboard_host": "127.0.0.1"},
                "workspace": {"root": ".."},
                "security": {"auth_token": "x" * 48},
                "render": {},
            },
        )


@pytest.mark.asyncio
async def test_authenticated_websocket_command_round_trip(tmp_path: Path) -> None:
    config = make_config(tmp_path)
    server = BridgeServer(config, start_http=False)
    ports = await server.start()
    uri = f"ws://127.0.0.1:{ports.websocket}/bridge"
    try:
        async with connect(uri, additional_headers={"Authorization": f"Bearer {config.auth_token}"}, proxy=None) as ws:
            request = asyncio.create_task(server.bus.execute("blender_get_status", {}, timeout=2))
            command = json.loads(await asyncio.wait_for(ws.recv(), 2))
            assert command["tool"] == "blender_get_status"
            assert isinstance(command["request_id"], str)
            await ws.send(json.dumps({"request_id": command["request_id"], "status": "ok", "result": {"connected": True}}))
            response = await request
            assert response["status"] == "ok"
            assert response["result"]["connected"] is True
            assert server.bus.history_snapshot()[0]["tool"] == "blender_get_status"
    finally:
        await server.close()


@pytest.mark.asyncio
async def test_unauthenticated_websocket_is_rejected(tmp_path: Path) -> None:
    server = BridgeServer(make_config(tmp_path), start_http=False)
    ports = await server.start()
    try:
        with pytest.raises(InvalidStatus):
            async with connect(f"ws://127.0.0.1:{ports.websocket}/bridge", proxy=None):
                pass
        assert server.bus.connected is False
    finally:
        await server.close()


@pytest.mark.asyncio
async def test_request_timeout_is_structured_and_cleans_pending(tmp_path: Path) -> None:
    server = BridgeServer(make_config(tmp_path), start_http=False)
    ports = await server.start()
    try:
        async with connect(
            f"ws://127.0.0.1:{ports.websocket}/bridge",
            additional_headers={"Authorization": f"Bearer {server.config.auth_token}"},
            proxy=None,
        ):
            response = await server.bus.execute("blender_get_status", {}, timeout=1)
            assert response["status"] == "timeout"
            assert response["error"]["type"] == "Timeout"
            assert server.bus.status()["pending_count"] == 0
    finally:
        await server.close()


@pytest.mark.asyncio
async def test_dashboard_api_requires_token_and_reports_status(tmp_path: Path) -> None:
    config = make_config(tmp_path)
    server = BridgeServer(config)
    ports = await server.start()
    assert ports.dashboard is not None
    url = f"http://127.0.0.1:{ports.dashboard}/api/status"

    def request_status(token: str | None) -> dict[str, object]:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        request = Request(url, headers=headers)
        with urlopen(request, timeout=2) as response:
            return json.loads(response.read())

    def request_json(route: str, token: str | None) -> dict[str, object]:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        request = Request(f"http://127.0.0.1:{ports.dashboard}{route}", headers=headers)
        with urlopen(request, timeout=2) as response:
            return json.loads(response.read())

    def post(route: str, token: str | None) -> dict[str, object]:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        request = Request(f"http://127.0.0.1:{ports.dashboard}{route}", data=b"{}", headers=headers, method="POST")
        with urlopen(request, timeout=2) as response:
            return json.loads(response.read())

    try:
        with pytest.raises(HTTPError) as error:
            await asyncio.to_thread(request_status, None)
        assert error.value.code == 401
        with pytest.raises(HTTPError) as error:
            await asyncio.to_thread(post, "/api/disconnect", None)
        assert error.value.code == 401
        payload = await asyncio.to_thread(request_status, config.auth_token)
        assert payload["status"] == "ok"
        assert payload["bridge"]["connected"] is False
        stopped = await asyncio.to_thread(post, "/api/disconnect", config.auth_token)
        assert stopped["bridge"]["accepting_commands"] is False
        started = await asyncio.to_thread(post, "/api/connect", config.auth_token)
        assert started["bridge"]["accepting_commands"] is True
        approval_task = asyncio.create_task(server.approvals.request("overwrite_project", {"filepath": "projects/test.blend"}))
        await asyncio.sleep(0)
        pending = await asyncio.to_thread(request_json, "/api/approvals", config.auth_token)
        approval_id = pending["approvals"][0]["approval_id"]
        decision = await asyncio.to_thread(post, f"/api/approvals/{approval_id}/approve", config.auth_token)
        assert decision["status"] == "ok" and decision["decision"]["status"] == "approved"
        assert await approval_task is True
    finally:
        await server.close()


@pytest.mark.asyncio
async def test_command_queue_limit_returns_busy_error() -> None:
    bus = CommandBus(queue_limit=1)
    bus.connected = True
    first = asyncio.create_task(bus.execute("blender_get_status", {}, timeout=2))
    await asyncio.sleep(0)
    with pytest.raises(BridgeError, match="queue is full"):
        await bus.execute("blender_get_scene_info", {}, timeout=2)
    first.cancel()
    with pytest.raises(asyncio.CancelledError):
        await first
