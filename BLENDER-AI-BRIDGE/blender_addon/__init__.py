from __future__ import annotations

bl_info = {
    "name": "Blender AI Bridge",
    "author": "Local Blender AI Bridge",
    "version": (0, 1, 0),
    "blender": (5, 3, 0),
    "location": "View3D > Sidebar > AI Bridge",
    "description": "Authenticated localhost connection to the Blender AI Bridge",
    "category": "System",
}

import json
import os
import queue
import sys
import time
from collections import deque
import threading
import time
import tomllib
from pathlib import Path
from typing import Any

import bpy
from bpy.props import IntProperty, StringProperty

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_SITE_PACKAGES = _PROJECT_ROOT / ".venv" / "Lib" / "site-packages"
if _SITE_PACKAGES.is_dir() and str(_SITE_PACKAGES) not in sys.path:
    sys.path.insert(0, str(_SITE_PACKAGES))

try:
    from websockets.exceptions import ConnectionClosed
    from websockets.sync.client import connect as websocket_connect
except ImportError:
    ConnectionClosed = Exception  # type: ignore[assignment,misc]
    websocket_connect = None

_MAX_PENDING_COMMANDS = 64
_PUMP_INTERVAL_SECONDS = 0.05
_client: BridgeClient | None = None
_last_error: dict[str, str] | None = None
_console_errors: deque[dict[str, Any]] = deque(maxlen=100)


def project_root() -> Path:
    configured = os.environ.get("BLENDER_AI_BRIDGE_ROOT")
    return Path(configured).expanduser().resolve() if configured else _PROJECT_ROOT


def load_local_config(root: Path | None = None) -> dict[str, Any]:
    config_path = (root or project_root()) / "config" / "local.toml"
    with config_path.open("rb") as stream:
        return tomllib.load(stream)


def scene_snapshot() -> dict[str, Any]:
    scene = bpy.context.scene
    objects = []
    for obj in scene.objects:
        objects.append(
            {
                "name": obj.name,
                "type": obj.type,
                "location": [round(float(value), 6) for value in obj.location],
                "rotation_euler": [round(float(value), 6) for value in obj.rotation_euler],
                "dimensions": [round(float(value), 6) for value in obj.dimensions],
                "parent": obj.parent.name if obj.parent else None,
                "collections": sorted(collection.name for collection in obj.users_collection),
                "materials": [material.name if material else None for material in obj.data.materials]
                if hasattr(obj.data, "materials")
                else [],
                "modifiers": [{"name": modifier.name, "type": modifier.type} for modifier in obj.modifiers],
            }
        )
    return {
        "scene": scene.name,
        "project_file": bpy.data.filepath or None,
        "render_engine": scene.render.engine,
        "active_camera": scene.camera.name if scene.camera else None,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "objects": objects,
        "object_count": len(objects),
    }


def status_snapshot() -> dict[str, Any]:
    return {
        "connected": bool(_client and _client.connected),
        "connection_state": _client.state if _client else "disconnected",
        "blender_version": bpy.app.version_string,
        "python_version": sys.version.split()[0],
        "project_file": bpy.data.filepath or None,
        "scene": bpy.context.scene.name,
        "last_error": _last_error,
    }


def execute_command(command: dict[str, Any]) -> dict[str, Any]:
    request_id = command.get("request_id")
    tool = command.get("tool")
    args = command.get("arguments", {})
    if not isinstance(request_id, str) or not request_id or len(request_id) > 128:
        raise ValueError("request_id must be a non-empty string of at most 128 characters")
    if not isinstance(tool, str) or len(tool) > 100:
        raise ValueError("tool must be a valid tool name")
    if not isinstance(args, dict):
        raise ValueError("arguments must be a JSON object")

    if tool == "blender_get_status":
        result = status_snapshot()
    elif tool == "blender_get_scene_info":
        result = scene_snapshot()
    elif tool == "bridge_ping":
        result = {"pong": True, "blender_version": bpy.app.version_string}
    elif tool in {
        "blender_create_object",
        "blender_delete_object",
        "blender_modify_object",
        "blender_set_transform",
        "blender_create_material",
        "blender_assign_material",
        "blender_create_camera",
        "blender_set_lighting",
        "blender_render",
        "blender_get_render_result",
        "blender_save_project",
        "blender_open_project",
        "blender_take_screenshot",
        "blender_run_script",
        "blender_get_console_errors",
    }:
        from .operations import dispatch_tool

        result = dispatch_tool(tool, args, project_root())
    else:
        raise ValueError(f"Tool is not implemented by this add-on build: {tool}")
    return {"request_id": request_id, "status": "ok", "result": result}


class BridgeClient:
    def __init__(self, host: str, port: int, token: str) -> None:
        self.uri = f"ws://{host}:{port}/bridge"
        self.token = token
        self.pending: queue.Queue[dict[str, Any]] = queue.Queue(maxsize=_MAX_PENDING_COMMANDS)
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._socket: Any = None
        self._thread: threading.Thread | None = None
        self.state = "disconnected"
        self.connected = False
        self.last_error: str | None = None

    def start(self) -> None:
        if websocket_connect is None:
            raise RuntimeError("websockets is not available in the project .venv")
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self.state = "connecting"
        self._thread = threading.Thread(target=self._run, name="BlenderAIBridge", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        with self._lock:
            socket = self._socket
        if socket is not None:
            try:
                socket.close()
            except Exception:
                pass
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self.connected = False
        self.state = "disconnected"

    def send_result(self, result: dict[str, Any]) -> None:
        with self._lock:
            socket = self._socket
        if socket is None or not self.connected:
            raise ConnectionError("Bridge socket is not connected")
        socket.send(json.dumps(result, separators=(",", ":")))

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                self.state = "connecting"
                with websocket_connect(
                    self.uri,
                    additional_headers={"Authorization": f"Bearer {self.token}"},
                    open_timeout=5,
                    close_timeout=2,
                    ping_interval=20,
                    proxy=None,
                ) as socket:
                    with self._lock:
                        self._socket = socket
                    self.connected = True
                    self.state = "connected"
                    self.last_error = None
                    while not self._stop.is_set():
                        try:
                            message = socket.recv(timeout=0.5)
                        except TimeoutError:
                            continue
                        if not isinstance(message, str):
                            continue
                        try:
                            command = json.loads(message)
                            if not isinstance(command, dict):
                                raise ValueError("Bridge command must be a JSON object")
                            self.pending.put_nowait(command)
                        except queue.Full:
                            self._try_send_error(command, "Command queue is full", "QueueFull")
                        except (json.JSONDecodeError, ValueError) as error:
                            self._try_send_error({}, str(error), type(error).__name__)
            except (ConnectionClosed, OSError, TimeoutError, RuntimeError) as error:
                if not self._stop.is_set():
                    self.last_error = str(error)
                    self.state = "retrying"
                    self.connected = False
                    self._stop.wait(1.0)
            except Exception as error:
                if not self._stop.is_set():
                    self.last_error = f"{type(error).__name__}: {error}"
                    self.state = "error"
                    self.connected = False
                    self._stop.wait(1.0)
            finally:
                with self._lock:
                    self._socket = None
                self.connected = False
        self.state = "disconnected"

    def _try_send_error(self, command: dict[str, Any], message: str, error_type: str) -> None:
        request_id = command.get("request_id") if isinstance(command, dict) else None
        try:
            self.send_result(
                {
                    "request_id": request_id,
                    "status": "error",
                    "error": {"type": error_type, "message": message},
                }
            )
        except Exception:
            self.last_error = message


def _pump_commands() -> float:
    global _last_error
    client = _client
    if client is not None:
        for _ in range(8):
            try:
                command = client.pending.get_nowait()
            except queue.Empty:
                break
            started = time.monotonic()
            try:
                response = execute_command(command)
                response["duration_ms"] = round((time.monotonic() - started) * 1000, 3)
                _last_error = None
            except Exception as error:
                _last_error = {"type": type(error).__name__, "message": str(error)}
                _console_errors.append(
                    {
                        "timestamp": time.time(),
                        "tool": command.get("tool") if isinstance(command, dict) else None,
                        "request_id": command.get("request_id") if isinstance(command, dict) else None,
                        **_last_error,
                    }
                )
                response = {
                    "request_id": command.get("request_id") if isinstance(command, dict) else None,
                    "status": "error",
                    "error": _last_error,
                    "duration_ms": round((time.monotonic() - started) * 1000, 3),
                }
            try:
                client.send_result(response)
            except Exception as error:
                client.last_error = f"{type(error).__name__}: {error}"
    return _PUMP_INTERVAL_SECONDS


def start_connection(root: Path | None = None, host: str | None = None, port: int | None = None) -> BridgeClient:
    global _client
    config = load_local_config(root)
    bridge = config.get("bridge", {})
    security = config.get("security", {})
    token = security.get("auth_token")
    if not isinstance(token, str) or len(token) < 32 or token == "GENERATE_A_LOCAL_TOKEN":
        raise RuntimeError("config/local.toml must contain a generated authentication token")
    _client = BridgeClient(host or bridge.get("host", "127.0.0.1"), int(port or bridge.get("websocket_port", 8766)), token)
    _client.start()
    return _client


def stop_connection() -> None:
    global _client
    if _client:
        _client.stop()
        _client = None


class BLENDERAI_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    project_root_path: StringProperty(
        name="Project directory",
        subtype="DIR_PATH",
        default=str(_PROJECT_ROOT),
    )
    host: StringProperty(name="Bridge host", default="127.0.0.1")
    port: IntProperty(name="Bridge port", default=8766, min=1, max=65535)

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout
        layout.prop(self, "project_root_path")
        layout.prop(self, "host")
        layout.prop(self, "port")
        layout.label(text="The auth token is read from config/local.toml; it is not stored in Blender preferences.")


class BLENDERAI_OT_connect(bpy.types.Operator):
    bl_idname = "blender_ai_bridge.connect"
    bl_label = "Connect"
    bl_description = "Connect this Blender instance to the authenticated local bridge"

    def execute(self, context: bpy.types.Context) -> set[str]:
        try:
            prefs = context.preferences.addons[__package__].preferences
            root = Path(bpy.path.abspath(prefs.project_root_path)).resolve()
            client = start_connection(root, prefs.host, prefs.port)
            self.report({"INFO"}, f"Connecting to {client.uri}")
            return {"FINISHED"}
        except Exception as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}


class BLENDERAI_OT_disconnect(bpy.types.Operator):
    bl_idname = "blender_ai_bridge.disconnect"
    bl_label = "Disconnect"

    def execute(self, context: bpy.types.Context) -> set[str]:
        stop_connection()
        self.report({"INFO"}, "Disconnected from local bridge")
        return {"FINISHED"}


class BLENDERAI_PT_panel(bpy.types.Panel):
    bl_label = "Blender AI Bridge"
    bl_idname = "BLENDERAI_PT_bridge"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "AI Bridge"

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout
        layout.label(text=f"Blender {bpy.app.version_string}")
        layout.label(text=f"Connection: {_client.state if _client else 'disconnected'}")
        if _client and _client.connected:
            layout.operator(BLENDERAI_OT_disconnect.bl_idname, icon="UNLINKED")
        else:
            layout.operator(BLENDERAI_OT_connect.bl_idname, icon="LINKED")
        if _client and _client.last_error:
            layout.label(text=_client.last_error[:100], icon="ERROR")


_CLASSES = (BLENDERAI_Preferences, BLENDERAI_OT_connect, BLENDERAI_OT_disconnect, BLENDERAI_PT_panel)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    if not bpy.app.timers.is_registered(_pump_commands):
        bpy.app.timers.register(_pump_commands, first_interval=_PUMP_INTERVAL_SECONDS, persistent=True)


def unregister() -> None:
    stop_connection()
    if bpy.app.timers.is_registered(_pump_commands):
        bpy.app.timers.unregister(_pump_commands)
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
