# Stage 04 — Local bridge server

**Result:** Passed for authenticated WebSocket transport, bounded request/response queue, loopback-only HTTP status/history/control endpoints, and connection monitoring.

## Implemented

- Async `websockets` 15 server at `/bridge`; requires a bearer token in the HTTP upgrade request and accepts one Blender client at a time.
- Loopback host validation refuses non-loopback server bindings.
- Bounded request queue, UUID request IDs, JSON size and tool-name checks, response validation, request timeouts, cancellation cleanup, and structured error results.
- Connection status, queue depth, pending count, and bounded execution history.
- Threaded localhost HTTP API with token-protected `/api/status`, `/api/history`, `/api/connect`, and `/api/disconnect` routes. It has no unauthenticated command-execution route.
- First-run creation of ignored `config/local.toml` with a 384-bit random token; the example config remains unchanged. Rotating logs stay under the project `logs/` directory.
- Workspace path resolver rejects traversal/out-of-root paths unless a caller supplies an explicitly approved root.

## Actual tests

Command: `.venv/Scripts/python.exe -I -m pytest -q`

Result: **11 passed**. Tests exercised token generation/idempotence, non-loopback rejection, authenticated WebSocket round trip, rejection without bearer token, timeout and pending cleanup, bounded queue behavior, token-protected HTTP status, and authenticated start/stop controls. The tests use real localhost sockets; they do not simulate the Blender add-on.

A process-level smoke test also started `python -m bridge.server`, verified unauthenticated `/api/status` returned 401, verified the project-local 64-character token returned a successful status, and stopped the server. The local token config is ignored by Git.

## Stage 04 boundary

The bridge is callable from MCP once Stage 05 is implemented. A live WebSocket connection from the Blender add-on has not yet been tested end-to-end. The dashboard UI, approval workflow, and Blender modeling/render tools are not implemented yet.
