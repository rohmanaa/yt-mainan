from __future__ import annotations

import asyncio
import hmac
import json
import logging
import threading
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit

from websockets.asyncio.server import ServerConnection, serve
from websockets.http11 import Request, Response

from bridge.approval import ApprovalManager
from bridge.bus import CommandBus
from bridge.config import BridgeConfig, PROJECT_ROOT
from bridge.logging_setup import configure_logging
from bridge.protocol import BridgeError


@dataclass(slots=True)
class BoundPorts:
    websocket: int
    dashboard: int | None


class BridgeServer:
    def __init__(self, config: BridgeConfig | None = None, *, start_http: bool = True) -> None:
        self.config = config or BridgeConfig.load_or_create(PROJECT_ROOT)
        self.bus = CommandBus(self.config.queue_limit)
        self.approvals = ApprovalManager()
        self.logger = configure_logging(self.config.project_root)
        self.start_http = start_http
        self._loop: asyncio.AbstractEventLoop | None = None
        self._ws_server: Any = None
        self._http_server: ThreadingHTTPServer | None = None
        self._http_thread: threading.Thread | None = None
        self._shutdown = asyncio.Event()
        self.bound_ports: BoundPorts | None = None

    async def start(self) -> BoundPorts:
        if self._ws_server is not None:
            raise RuntimeError("BridgeServer is already started")
        self._loop = asyncio.get_running_loop()
        self._ws_server = await serve(
            self._handle_client,
            self.config.host,
            self.config.websocket_port,
            process_request=self._authenticate,
            ping_interval=20,
            ping_timeout=20,
            close_timeout=3,
            max_size=1024 * 1024,
        )
        ws_port = int(self._ws_server.sockets[0].getsockname()[1])
        dashboard_port: int | None = None
        if self.start_http:
            handler = self._make_http_handler()
            self._http_server = ThreadingHTTPServer(
                (self.config.dashboard_host, self.config.dashboard_port), handler
            )
            self._http_server.daemon_threads = True
            dashboard_port = int(self._http_server.server_address[1])
            self._http_thread = threading.Thread(
                target=self._http_server.serve_forever,
                name="BlenderAIBridgeHTTP",
                daemon=True,
            )
            self._http_thread.start()
        self.bound_ports = BoundPorts(ws_port, dashboard_port)
        self.logger.info(
            "bridge started websocket=ws://%s:%d/bridge dashboard=%s",
            self.config.host,
            ws_port,
            dashboard_port,
        )
        return self.bound_ports

    async def close(self) -> None:
        if self._ws_server is not None:
            self._ws_server.close()
            await self._ws_server.wait_closed()
            self._ws_server = None
        if self._http_server is not None:
            server = self._http_server
            self._http_server = None
            await asyncio.to_thread(server.shutdown)
            server.server_close()
        if self._http_thread and self._http_thread.is_alive():
            self._http_thread.join(timeout=2)
        self._http_thread = None
        self.logger.info("bridge stopped")

    async def run(self) -> None:
        await self.start()
        try:
            await self._shutdown.wait()
        finally:
            await self.close()

    def request_shutdown(self) -> None:
        if self._loop and self._loop.is_running():
            self._loop.call_soon_threadsafe(self._shutdown.set)

    async def _authenticate(self, connection: ServerConnection, request: Request) -> Response | None:
        if request.path != "/bridge":
            return connection.respond(HTTPStatus.NOT_FOUND, "Not found\n")
        auth = request.headers.get("Authorization", "")
        expected = f"Bearer {self.config.auth_token}"
        if not hmac.compare_digest(auth, expected):
            return connection.respond(HTTPStatus.UNAUTHORIZED, "Unauthorized\n")
        return None

    async def _handle_client(self, connection: ServerConnection) -> None:
        if not await self.bus.attach(connection):
            self.logger.warning("rejected second Blender connection")
            await connection.close(code=1013, reason="Only one Blender client is supported")
            return
        self.logger.info("authenticated Blender add-on connected")
        sender = asyncio.create_task(self._send_commands(connection), name="bridge-command-sender")
        try:
            async for message in connection:
                if not isinstance(message, str):
                    continue
                try:
                    accepted = await self.bus.resolve(message)
                    if not accepted:
                        self.logger.warning("ignored late or unknown response")
                except BridgeError as error:
                    self.logger.warning("invalid Blender response: %s", error.message)
        except Exception as error:
            self.logger.info("Blender connection closed: %s", type(error).__name__)
        finally:
            sender.cancel()
            try:
                await sender
            except asyncio.CancelledError:
                pass
            await self.bus.detach(connection)
            self.logger.info("Blender add-on disconnected")

    async def _send_commands(self, connection: ServerConnection) -> None:
        while self.bus._connection is connection:
            command = await self.bus.next_command()
            if self.bus._connection is not connection:
                return
            await connection.send(json.dumps(command, ensure_ascii=False, separators=(",", ":")))

    def _make_http_handler(self) -> type[BaseHTTPRequestHandler]:
        bridge = self

        class Handler(BaseHTTPRequestHandler):
            server_version = "BlenderAIBridge/0.1"

            def log_message(self, format: str, *args: object) -> None:
                bridge.logger.info("dashboard_http " + format, *args)

            def _authorized(self) -> bool:
                auth = self.headers.get("Authorization", "")
                expected = f"Bearer {bridge.config.auth_token}"
                return hmac.compare_digest(auth, expected)

            def _send(self, status: HTTPStatus, payload: dict[str, Any]) -> None:
                data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)

            def _dispatch(self, action: str, argument: Any = None) -> dict[str, Any]:
                if bridge._loop is None:
                    raise RuntimeError("Bridge event loop is not running")
                future = asyncio.run_coroutine_threadsafe(bridge._dashboard_action(action, argument), bridge._loop)
                return future.result(timeout=3)

            def do_GET(self) -> None:
                if not self._authorized():
                    self._send(HTTPStatus.UNAUTHORIZED, {"status": "error", "error": {"type": "Unauthorized", "message": "Bearer token required"}})
                    return
                route = urlsplit(self.path).path
                try:
                    if route == "/api/status":
                        self._send(HTTPStatus.OK, self._dispatch("status"))
                    elif route == "/api/history":
                        self._send(HTTPStatus.OK, self._dispatch("history"))
                    elif route == "/api/approvals":
                        self._send(HTTPStatus.OK, self._dispatch("approvals"))
                    else:
                        self._send(HTTPStatus.NOT_FOUND, {"status": "error", "error": {"type": "NotFound", "message": "Unknown route"}})
                except Exception as error:
                    self._send(HTTPStatus.SERVICE_UNAVAILABLE, {"status": "error", "error": {"type": type(error).__name__, "message": str(error)}})

            def do_POST(self) -> None:
                if not self._authorized():
                    self._send(HTTPStatus.UNAUTHORIZED, {"status": "error", "error": {"type": "Unauthorized", "message": "Bearer token required"}})
                    return
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if not 0 <= length <= 4096:
                        raise ValueError("Request body exceeds limit")
                    body = self.rfile.read(length) if length else b"{}"
                    payload = json.loads(body)
                    if not isinstance(payload, dict):
                        raise ValueError("Request body must be a JSON object")
                    route = urlsplit(self.path).path
                    action = {"/api/connect": "connect", "/api/disconnect": "disconnect"}.get(route)
                    if action is not None:
                        self._send(HTTPStatus.OK, self._dispatch(action))
                        return
                    parts = route.strip("/").split("/")
                    if len(parts) == 4 and parts[:2] == ["api", "approvals"] and parts[3] in {"approve", "deny"}:
                        decision = {"approval_id": parts[2], "approved": parts[3] == "approve"}
                        self._send(HTTPStatus.OK, self._dispatch("approval_decide", decision))
                        return
                    self._send(HTTPStatus.NOT_FOUND, {"status": "error", "error": {"type": "NotFound", "message": "Unknown route"}})
                except (ValueError, json.JSONDecodeError) as error:
                    self._send(HTTPStatus.BAD_REQUEST, {"status": "error", "error": {"type": "InvalidRequest", "message": str(error)}})
                except Exception as error:
                    self._send(HTTPStatus.SERVICE_UNAVAILABLE, {"status": "error", "error": {"type": type(error).__name__, "message": str(error)}})

        return Handler

    async def _dashboard_action(self, action: str, argument: Any = None) -> dict[str, Any]:
        if action == "status":
            return {
                "status": "ok",
                "bridge": self.bus.status(),
                "ports": {
                    "websocket": self.bound_ports.websocket,
                    "dashboard": self.bound_ports.dashboard,
                }
                if self.bound_ports
                else None,
            }
        if action == "history":
            return {"status": "ok", "history": self.bus.history_snapshot()}
        if action == "connect":
            return {"status": "ok", "bridge": self.bus.set_accepting(True)}
        if action == "disconnect":
            return {"status": "ok", "bridge": self.bus.set_accepting(False)}
        if action == "approvals":
            return {"status": "ok", "approvals": self.approvals.snapshot()}
        if action == "approval_decide":
            if not isinstance(argument, dict):
                raise BridgeError("InvalidApproval", "approval decision must be an object")
            resolution = self.approvals.resolve(argument.get("approval_id"), argument.get("approved"))
            return {"status": "ok", "decision": resolution}
        raise BridgeError("UnknownDashboardAction", "Unsupported dashboard action")


async def serve_project(project_root: Any = PROJECT_ROOT) -> None:
    server = BridgeServer(BridgeConfig.load_or_create(project_root))
    await server.run()


def main() -> None:
    asyncio.run(serve_project())


if __name__ == "__main__":
    main()
