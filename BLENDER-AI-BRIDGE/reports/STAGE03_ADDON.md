# Stage 03 — Blender add-on

**Result:** Passed for installation/registration and live `bpy` status/scene queries.

## Implemented

- Add-on metadata targets Blender 5.3 and exposes a View3D sidebar with Connect/Disconnect status.
- Project-root and loopback host/port preferences; token is read from the project-local ignored `config/local.toml`, not persisted to Blender preferences.
- The add-on loads the project-local `.venv` site-packages path, so it does not modify Blender's Python installation.
- WebSocket transport runs in a daemon worker thread. Incoming command envelopes are bounded by a 64-item queue; only the Blender main-thread timer invokes `bpy` handlers.
- Structured request IDs, success/error responses, status, scene inventory, object transforms/dimensions, parents, collections, and assigned materials.
- Connection retry, stop, and error reporting are implemented. The bridge server and authenticated live connection are Stage 04 and have not yet been claimed as working.

## Actual test

Command: `.venv/Scripts/python.exe -I -m pytest -q`

Result: **4 passed**. The Blender subprocess test used `D:\Blender Foundation\Blender 5.3\blender.exe`, registered/unregistered the add-on in a real background Blender 5.3.1 session, queried the live factory scene through the add-on dispatcher, and verified the reported version, Python 3.13.13, and three initial scene objects.

Earlier environment tests for dependencies, configuration safety defaults, and project folders remain passing.

## Stage 03 boundary

No network server was available yet, so WebSocket authentication, reconnect behavior against the bridge, and remote tool execution are not validated by this stage. Those checks belong to Stage 04 and later.
