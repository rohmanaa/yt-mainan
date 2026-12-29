from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

from mcp.server.fastmcp import FastMCP

from bridge.config import BridgeConfig, PROJECT_ROOT
from bridge.path_policy import resolve_workspace_path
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


async def _project_path(
    filepath: str,
    *,
    tool: str,
    must_exist: bool = False,
    overwrite: bool = False,
) -> tuple[Path, str | None, bool]:
    if _bridge is None:
        raise BridgeError("BridgeNotStarted", "The MCP bridge lifespan is not running")
    requested = Path(filepath).expanduser()
    if not str(filepath).strip():
        raise BridgeError("InvalidPath", "filepath must be a non-empty path")
    workspace = _bridge.config.workspace_root
    approved_root: str | None = None
    try:
        resolved = resolve_workspace_path(workspace, requested)
    except BridgeError as error:
        if error.code != "PathNotAllowed":
            raise
        resolved = requested.resolve() if requested.is_absolute() else (workspace / requested).resolve()
        await _bridge.approvals.request(
            "external_project_path",
            {"tool": tool, "filepath": str(resolved), "workspace": str(workspace)},
        )
        approved_root = str(resolved.parent)
    if must_exist and not resolved.is_file():
        raise BridgeError("FileNotFound", f"project file does not exist: {resolved}")
    overwrite_approved = False
    if not must_exist and resolved.exists():
        if not overwrite:
            raise BridgeError("FileExists", f"file already exists; set overwrite=true to request approval: {resolved}")
        if _bridge.config.require_approval_for_overwrite:
            await _bridge.approvals.request("overwrite_project", {"tool": tool, "filepath": str(resolved)})
        overwrite_approved = True
    return resolved, approved_root, overwrite_approved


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


@mcp.tool(description="Create a Principled BSDF PBR material with normalized color, metallic, roughness, transmission, IOR, and workspace-local texture maps.")
async def blender_create_material(
    name: str,
    base_color: list[float] | None = None,
    metallic: float = 0,
    roughness: float = 0.5,
    transmission: float = 0,
    ior: float = 1.45,
    alpha: float = 1,
    base_color_texture: str | None = None,
    metallic_texture: str | None = None,
    roughness_texture: str | None = None,
    normal_texture: str | None = None,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """Create a validated PBR material and optionally load project-local maps."""
    arguments: dict[str, Any] = {
        "name": name,
        "metallic": metallic,
        "roughness": roughness,
        "transmission": transmission,
        "ior": ior,
        "alpha": alpha,
    }
    for key, value in (("base_color", base_color), ("base_color_texture", base_color_texture), ("metallic_texture", metallic_texture), ("roughness_texture", roughness_texture), ("normal_texture", normal_texture)):
        if value is not None:
            arguments[key] = value
    return await _call_blender("blender_create_material", arguments, timeout_seconds)


@mcp.tool(description="Assign an existing material to a mesh object, appending or replacing one slot.")
async def blender_assign_material(
    object_name: str,
    material_name: str,
    slot_index: int | None = None,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """Assign a material by name to a mesh object's material slot."""
    arguments: dict[str, Any] = {"object_name": object_name, "material_name": material_name}
    if slot_index is not None:
        arguments["slot_index"] = slot_index
    return await _call_blender("blender_assign_material", arguments, timeout_seconds)


@mcp.tool(description="Create a camera with lens, transform, optional target, collection, and active-scene selection.")
async def blender_create_camera(
    name: str = "BridgeCamera",
    location: list[float] | None = None,
    rotation_degrees: list[float] | None = None,
    target: list[float] | None = None,
    lens: float = 50,
    collection: str | None = None,
    set_active: bool = True,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """Create and optionally activate a camera object."""
    arguments: dict[str, Any] = {"name": name, "lens": lens, "set_active": set_active}
    for key, value in (("location", location), ("rotation_degrees", rotation_degrees), ("target", target), ("collection", collection)):
        if value is not None:
            arguments[key] = value
    return await _call_blender("blender_create_camera", arguments, timeout_seconds)


@mcp.tool(description="Set world color/strength and create or update a validated area, point, or sun lighting rig.")
async def blender_set_lighting(
    preset: str = "STUDIO",
    world_color: list[float] | None = None,
    world_strength: float = 0.5,
    lights: list[dict[str, Any]] | None = None,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """Configure world lighting and a built-in or custom light rig."""
    arguments: dict[str, Any] = {"preset": preset, "world_strength": world_strength}
    if world_color is not None:
        arguments["world_color"] = world_color
    if lights is not None:
        arguments["lights"] = lights
    return await _call_blender("blender_set_lighting", arguments, timeout_seconds)


@mcp.tool(description="Render the active scene to a project-local image using a detected render engine/device.")
async def blender_render(
    engine: str = "CYCLES",
    device: str = "CPU",
    filepath: str = "renders/preview.png",
    resolution_x: int = 1280,
    resolution_y: int = 720,
    resolution_percentage: int = 100,
    samples: int = 32,
    file_format: str = "PNG",
    transparent: bool = False,
    overwrite: bool = False,
    timeout_seconds: int = 300,
) -> dict[str, Any]:
    """Render a real frame, honoring path and overwrite approval policy."""
    try:
        path, approved_root, overwrite_approved = await _project_path(
            filepath, tool="blender_render", overwrite=overwrite
        )
        arguments: dict[str, Any] = {
            "engine": engine,
            "device": device,
            "filepath": str(path),
            "resolution_x": resolution_x,
            "resolution_y": resolution_y,
            "resolution_percentage": resolution_percentage,
            "samples": samples,
            "file_format": file_format,
            "transparent": transparent,
            "overwrite_approved": overwrite_approved,
        }
        if approved_root:
            arguments["_approved_root"] = approved_root
        return await _call_blender("blender_render", arguments, timeout_seconds)
    except BridgeError as error:
        return error.as_dict()


@mcp.tool(description="Save the current Blender session as a workspace project; overwrites require a dashboard approval.")
async def blender_save_project(
    filepath: str = "projects/untitled.blend",
    overwrite: bool = False,
    timeout_seconds: int = 60,
) -> dict[str, Any]:
    """Save a .blend file inside the workspace or an explicitly approved path."""
    try:
        path, approved_root, overwrite_approved = await _project_path(
            filepath, tool="blender_save_project", overwrite=overwrite
        )
        arguments: dict[str, Any] = {"filepath": str(path), "overwrite_approved": overwrite_approved}
        if approved_root:
            arguments["_approved_root"] = approved_root
        return await _call_blender("blender_save_project", arguments, timeout_seconds)
    except BridgeError as error:
        return error.as_dict()


@mcp.tool(description="Open an existing workspace .blend project; external paths require dashboard approval.")
async def blender_open_project(filepath: str, timeout_seconds: int = 60) -> dict[str, Any]:
    """Open a .blend file from the project workspace or an explicitly approved path."""
    try:
        path, approved_root, _overwrite_approved = await _project_path(
            filepath, tool="blender_open_project", must_exist=True
        )
        arguments: dict[str, Any] = {"filepath": str(path)}
        if approved_root:
            arguments["_approved_root"] = approved_root
        return await _call_blender("blender_open_project", arguments, timeout_seconds)
    except BridgeError as error:
        return error.as_dict()


@mcp.tool(description="Return metadata and project-local filepath for the last successful render result.")
async def blender_get_render_result(timeout_seconds: int = 10) -> dict[str, Any]:
    """Get real metadata for the latest image rendered by Blender."""
    return await _call_blender("blender_get_render_result", {}, timeout_seconds)


@mcp.tool(description="Capture an actual Blender viewport screenshot in interactive mode or a rendered PNG preview in render mode.")
async def blender_take_screenshot(
    mode: str = "VIEWPORT",
    filepath: str = "renders/screenshot.png",
    engine: str = "CYCLES",
    device: str = "CPU",
    resolution_x: int = 1280,
    resolution_y: int = 720,
    samples: int = 16,
    transparent: bool = False,
    overwrite: bool = False,
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Save a workspace-contained viewport screenshot or camera render preview."""
    try:
        path, approved_root, overwrite_approved = await _project_path(
            filepath, tool="blender_take_screenshot", overwrite=overwrite
        )
        arguments: dict[str, Any] = {
            "mode": mode,
            "filepath": str(path),
            "engine": engine,
            "device": device,
            "resolution_x": resolution_x,
            "resolution_y": resolution_y,
            "samples": samples,
            "transparent": transparent,
            "overwrite_approved": overwrite_approved,
        }
        if approved_root:
            arguments["_approved_root"] = approved_root
        return await _call_blender("blender_take_screenshot", arguments, timeout_seconds)
    except BridgeError as error:
        return error.as_dict()


@mcp.tool(description="Execute approved Blender Python source on Blender's main thread with a line/time budget. This is unrestricted code after approval.")
async def blender_run_script(source: str, timeout_seconds: int = 30) -> dict[str, Any]:
    """Run unrestricted Blender Python only after explicit dashboard approval."""
    if _bridge is None:
        return BridgeError("BridgeNotStarted", "The MCP bridge lifespan is not running").as_dict()
    if not isinstance(source, str) or not source.strip() or len(source.encode("utf-8")) > 64 * 1024:
        return BridgeError("InvalidScript", "source must contain 1 to 65536 UTF-8 bytes").as_dict()
    if isinstance(timeout_seconds, bool) or not 1 <= timeout_seconds <= 300:
        return BridgeError("InvalidTimeout", "timeout_seconds must be between 1 and 300").as_dict()
    approved = not _bridge.config.require_approval_for_script
    if not approved:
        import hashlib

        try:
            await _bridge.approvals.request(
                "run_script",
                {"sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(), "source_bytes": len(source.encode("utf-8"))},
            )
            approved = True
        except BridgeError as error:
            return error.as_dict()
    return await _call_blender(
        "blender_run_script",
        {"source": source, "timeout_seconds": timeout_seconds, "_approval_granted": approved},
        min(600, timeout_seconds + 5),
    )


@mcp.tool(description="Return bridge-captured Blender operation exceptions; this is not a full Blender console transcript.")
async def blender_get_console_errors(clear: bool = False, timeout_seconds: int = 10) -> dict[str, Any]:
    """Read or clear structured errors captured from add-on operations."""
    return await _call_blender("blender_get_console_errors", {"clear": clear}, timeout_seconds)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
