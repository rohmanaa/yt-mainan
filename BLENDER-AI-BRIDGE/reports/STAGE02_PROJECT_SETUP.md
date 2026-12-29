# Stage 02 — Project architecture and Python environment

**Result:** Passed. Project structure and isolated Python environment are ready.

## Project layout

Created under `E:\shop\BLENDER-AI-BRIDGE`:

- `blender_addon/`, `bridge/`, `mcp_server/`, `dashboard/`
- `config/`, `projects/`, `renders/`, `logs/`
- `tests/`, `scripts/`, `docs/`, `reports/`

`projects/`, `renders/`, and `logs/` are runtime storage inside the project. `.venv/`, local token configuration, generated projects, renders, and logs are Git-ignored. The parent repository is reused; no nested repository or new remote was created.

## Python environment and dependencies

- Created `.venv` with Blender's bundled Python 3.13.13.
- Installed the project metadata in editable mode and installed the official MCP Python SDK plus WebSockets and test dependencies only into `.venv`.
- Verified versions: MCP SDK 1.30.0, websockets 15.0.1, pytest 9.2.0, pytest-asyncio 1.5.0.
- Imported `mcp.server.fastmcp.FastMCP` and `websockets.sync.client.connect` from the project environment.
- `pip check`: **No broken requirements found.**
- No package was installed into Blender's installation.

## Security defaults

The example configuration binds the bridge and dashboard to `127.0.0.1`, disables external workspace paths, and enables approval requirements for arbitrary script execution, project overwrite, and deletion. The real auth token will be generated into ignored `config/local.toml` when the bridge is implemented; no token is committed.

## Tests

Command: `.venv/Scripts/python.exe -I -m pytest -q`

Result: **3 passed**. Tests cover Python/dependency presence, loopback and approval defaults, and the required project directories. A follow-up run after setting the pytest async fixture scope also completed without warnings. `pip check` passed.

## Stage 02 boundary

The folders and runtime dependencies exist, but bridge services, add-on behavior, MCP tools, dashboard actions, and Blender integration are not implemented yet. Stage 02 does not claim a working connection.
