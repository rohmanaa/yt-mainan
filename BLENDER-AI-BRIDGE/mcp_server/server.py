from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from mcp.server.fastmcp import FastMCP

from bridge.config import BridgeConfig, PROJECT_ROOT
from bridge.protocol import BridgeError
from bridge.server import BridgeServer


_bridge: BridgeServer | None = None


@asynccontextmanager
async def _lifespan(_server: FastMCP) -> AsyncIterator[dict[str, Any]]:
    global _bridge
    bridge = BridgeServer(BridgeConfig.load_or_create(PROJECT_ROOT))
    await bridge.start()
    _bridge = bridge
    try:
        yield {"bridge": bridge}
    finally:
        _bridge = None
        await bridge.close()


mcp = FastMCP(
    name="blender-ai-bridge",
    instructions=(
        "Operate the local Blender instance through the authenticated localhost bridge. "
        "Tools report actual Blender results; do not assume an operation succeeded when status is error or timeout."
    ),
    lifespan=_lifespan,
)


async def _call_blender(tool: str, arguments: dict[str, Any], timeout_seconds: int) -> dict[str, Any]:
    if _bridge is None:
        return BridgeError("BridgeNotStarted", "The MCP bridge lifespan is not running").as_dict()
    try:
        return await _bridge.bus.execute(tool, arguments, timeout_seconds)
    except BridgeError as error:
        return error.as_dict()
    except asyncio.CancelledError:
        raise
    except Exception as error:
        return BridgeError(type(error).__name__, str(error)).as_dict()


@mcp.tool(description="Return the live Blender version, project, scene, and authenticated connection status.")
async def blender_get_status(timeout_seconds: int = 10) -> dict[str, Any]:
    """Get current Blender and bridge status."""
    return await _call_blender("blender_get_status", {}, timeout_seconds)


@mcp.tool(description="Inspect objects, transforms, dimensions, hierarchy, collections, materials, render engine, and resolution.")
async def blender_get_scene_info(timeout_seconds: int = 10) -> dict[str, Any]:
    """Return a structured inventory of the active Blender scene."""
    return await _call_blender("blender_get_scene_info", {}, timeout_seconds)


@mcp.tool(description="Create a Blender mesh primitive or a bounded custom mesh, optionally in a collection and parent hierarchy.")
async def blender_create_object(
    primitive: str = "CUBE",
    name: str = "BridgeObject",
    size: float = 1.0,
    location: list[float] | None = None,
    scale: list[float] | None = None,
    collection: str | None = None,
    parent: str | None = None,
    vertices: list[list[float]] | None = None,
    faces: list[list[int]] | None = None,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """Create a mesh primitive or bounded custom mesh in the active scene."""
    arguments: dict[str, Any] = {"primitive": primitive, "name": name, "size": size}
    for key, value in (("location", location), ("scale", scale), ("collection", collection), ("parent", parent), ("vertices", vertices), ("faces", faces)):
        if value is not None:
            arguments[key] = value
    return await _call_blender("blender_create_object", arguments, timeout_seconds)


@mcp.tool(description="Delete a named Blender object, optionally deleting all descendants. This is an object operation, not project-file deletion.")
async def blender_delete_object(name: str, recursive: bool = False, timeout_seconds: int = 30) -> dict[str, Any]:
    """Delete an object from the active Blender scene."""
    return await _call_blender("blender_delete_object", {"name": name, "recursive": recursive}, timeout_seconds)


@mcp.tool(description="Change an object's parent or collection, add validated modifiers, or generate a smart UV projection.")
async def blender_modify_object(
    name: str,
    parent: str | None = None,
    collection: str | None = None,
    modifiers: list[dict[str, Any]] | None = None,
    uv_project: bool = False,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """Apply non-destructive hierarchy, modifier, or UV changes to an object."""
    arguments: dict[str, Any] = {"name": name, "uv_project": uv_project}
    if parent is not None:
        arguments["parent"] = parent
    if collection is not None:
        arguments["collection"] = collection
    if modifiers is not None:
        arguments["modifiers"] = modifiers
    return await _call_blender("blender_modify_object", arguments, timeout_seconds)


@mcp.tool(description="Set an object's location, rotation in degrees, and/or scale with finite bounded values.")
async def blender_set_transform(
    name: str,
    location: list[float] | None = None,
    rotation_degrees: list[float] | None = None,
    scale: list[float] | None = None,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """Set one or more object transform components."""
    arguments: dict[str, Any] = {"name": name}
    for key, value in (("location", location), ("rotation_degrees", rotation_degrees), ("scale", scale)):
        if value is not None:
            arguments[key] = value
    return await _call_blender("blender_set_transform", arguments, timeout_seconds)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
