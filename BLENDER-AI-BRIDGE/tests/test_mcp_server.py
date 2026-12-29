from __future__ import annotations

import asyncio

import pytest

from mcp_server.server import _call_blender, mcp


@pytest.mark.asyncio
async def test_all_stage01_to_stage09_mcp_tools_are_registered() -> None:
    tools = await mcp.list_tools()
    names = {tool.name for tool in tools}
    assert names == {
        "blender_get_status",
        "blender_get_scene_info",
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
    }
    assert all(tool.inputSchema["type"] == "object" for tool in tools)


@pytest.mark.asyncio
async def test_disconnected_blender_returns_structured_mcp_error() -> None:
    response = await _call_blender("blender_get_status", {}, 1)
    assert response["status"] == "error"
    assert response["error"]["type"] in {"BlenderDisconnected", "BridgeNotStarted"}


@pytest.mark.asyncio
async def test_fastmcp_call_tool_exposes_structured_error() -> None:
    content, structured = await mcp.call_tool("blender_get_status", {"timeout_seconds": 1})
    assert structured["status"] == "error"
    assert structured["error"]["type"] == "BridgeNotStarted"
    assert "BridgeNotStarted" in content[0].text
