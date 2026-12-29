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


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
