# Stage 05 — MCP integration

**Result:** Passed for official MCP SDK stdio transport, tool discovery, and structured disconnected responses.

## Implemented

- Official `mcp` Python SDK 1.30.0 with a FastMCP stdio server at `mcp_server.server`.
- MCP lifespan starts the authenticated localhost WebSocket/HTTP bridge and closes it when the MCP process shuts down.
- Two real tools are registered now: `blender_get_status` and `blender_get_scene_info`. Both use the bridge request queue and return structured status/error objects. Remaining required tools are implemented in later command/model/render stages.
- Workspace-scoped ZCode config is in `.zcode/config.json`. It launches the project-local Python interpreter with a concrete command, args, cwd, and project-root environment. No user/global ZCode settings were edited.

## Actual test

- `.venv/Scripts/python.exe -I -m pytest -q tests/test_mcp_server.py`: **3 passed** (tool schema discovery and structured errors).
- A real MCP `ClientSession` over stdio launched the MCP server, initialized protocol, listed both tools, called `blender_get_status`, and received the honest structured `BlenderDisconnected` result because no Blender add-on was connected. Server shutdown closed its bridge cleanly.
- This verifies the local MCP stdio process. The ZCode desktop has not been restarted/reopened in this turn, so appearance of tools in the active desktop session is not yet verified.

## Stage 05 boundary

Only status and scene-info tools are implemented. Modeling, material, camera, lighting, save/open, screenshot, render, script, and diagnostics tools remain to be implemented; this is not yet the full required tool set.
