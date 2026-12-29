# Blender AI Bridge

Local, authenticated bridge project for Blender 5.3. Project code, local Python environment, configuration, logs, renders, and generated `.blend` projects live under this directory. The Blender installation is read-only and is not used as a project storage location.

## Environment detected

See [`reports/STAGE01_ENVIRONMENT.md`](reports/STAGE01_ENVIRONMENT.md). Blender 5.3.1 runs with embedded Python 3.13.13. `bpy`, mesh creation, Geometry Nodes, Eevee, Workbench, and Cycles are available. The detected machine exposes a CPU device only; GPU rendering has not been verified and is not assumed.

## Project-local Python environment

The `.venv` was created with Blender's bundled Python executable, not an assumed system Python. From Git Bash:

```bash
"/d/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -m venv .venv --prompt blender-ai-bridge
.venv/Scripts/python.exe -m pip install -e ".[dev]"
```

No project dependencies are installed into the Blender installation. The add-on will add only this project's pure-Python dependencies when it connects, leaving Blender's site-packages untouched.

## Workspace folders

- `blender_addon/` — Blender-side client and operators
- `bridge/` — localhost command server, queue, auth, and logging
- `mcp_server/` — MCP server and tool implementations
- `dashboard/` — local dashboard assets/server integration
- `config/` — example and local settings (token-bearing config is ignored by Git)
- `projects/`, `renders/`, `logs/` — runtime artifacts, all inside this project
- `tests/` — unit and Blender integration tests
- `reports/` — staged environment and validation reports

## Build status

- Stage 01: complete; environment report committed.
- Stage 02: project layout and project-local interpreter prepared; dependencies verified (`mcp` 1.30.0, `websockets` 15.0.1); 3 setup tests pass.
- Stage 03: add-on registration and real Blender status/scene queries pass.
- Stage 04: token-authenticated localhost WebSocket/HTTP bridge, queue, and auth controls pass 11 real-socket tests; add-on connection is pending end-to-end verification.
- Stage 05: official MCP stdio server is tested; workspace ZCode config is present, with desktop discovery pending session reload.
- Stage 06: six MCP tools pass real Blender tests for scene/status, primitives/custom mesh, transforms, modifiers/UV, hierarchy/collections, and object deletion.
- Stage 07: 10 MCP tools now include PBR materials/textures, assignment, cameras, and studio/custom area-point-sun lighting; the Blender integration test passes.
- Stages 08–12: render/save/open, screenshot/diagnostics/script approval, dashboard, and full live MCP-to-Blender integration remain outstanding.
