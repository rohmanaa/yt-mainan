from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import bpy


MAX_CUSTOM_VERTICES = 100_000
MAX_CUSTOM_FACES = 100_000
SUPPORTED_MODIFIERS = {"ARRAY", "BEVEL", "DECIMATE", "NODES", "SOLIDIFY", "SUBSURF", "WEIGHTED_NORMAL"}


def _required_name(value: Any, field: str = "name") -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 240:
        raise ValueError(f"{field} must be a non-empty string of at most 240 characters")
    return value.strip()


def _vector(value: Any, field: str, default: tuple[float, float, float], *, scale: bool = False) -> tuple[float, float, float]:
    if value is None:
        return default
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError(f"{field} must contain exactly three numbers")
    result: list[float] = []
    for item in value:
        if isinstance(item, bool) or not isinstance(item, (int, float)) or not math.isfinite(float(item)):
            raise ValueError(f"{field} values must be finite numbers")
        number = float(item)
        if scale:
            if abs(number) < 1e-4 or abs(number) > 1e4:
                raise ValueError(f"{field} scale values must have magnitude in [0.0001, 10000]")
        elif abs(number) > 1e6:
            raise ValueError(f"{field} values must be within +/- 1000000")
        result.append(number)
    return result[0], result[1], result[2]


def _find_object(name: Any) -> bpy.types.Object:
    object_name = _required_name(name)
    obj = bpy.data.objects.get(object_name)
    if obj is None:
        raise ValueError(f"Object not found: {object_name}")
    return obj


def _collection(name: str) -> bpy.types.Collection:
    collection = bpy.data.collections.get(name)
    if collection is None:
        collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(collection)
    return collection


def _link_collection(obj: bpy.types.Object, name: str) -> None:
    collection = _collection(_required_name(name, "collection"))
    if collection not in obj.users_collection:
        for old_collection in list(obj.users_collection):
            old_collection.objects.unlink(obj)
        collection.objects.link(obj)


def _parent_object(obj: bpy.types.Object, parent_name: Any) -> None:
    if parent_name is None:
        obj.parent = None
        return
    parent = _find_object(parent_name)
    if parent is obj:
        raise ValueError("An object cannot be parented to itself")
    current = parent
    while current is not None:
        if current is obj:
            raise ValueError("Parenting would create a hierarchy cycle")
        current = current.parent
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()


def _mesh_from_arguments(args: dict[str, Any], name: str, location: tuple[float, float, float]) -> bpy.types.Object:
    vertices = args.get("vertices")
    faces = args.get("faces")
    if not isinstance(vertices, list) or not isinstance(faces, list):
        raise ValueError("custom mesh creation requires vertices and faces arrays")
    if not 3 <= len(vertices) <= MAX_CUSTOM_VERTICES:
        raise ValueError(f"vertices must contain 3 to {MAX_CUSTOM_VERTICES} entries")
    if not 1 <= len(faces) <= MAX_CUSTOM_FACES:
        raise ValueError(f"faces must contain 1 to {MAX_CUSTOM_FACES} entries")
    parsed_vertices = [_vector(vertex, f"vertices[{index}]", (0, 0, 0)) for index, vertex in enumerate(vertices)]
    parsed_faces: list[list[int]] = []
    for face_index, face in enumerate(faces):
        if not isinstance(face, list) or len(face) < 3 or len(face) > len(parsed_vertices):
            raise ValueError(f"faces[{face_index}] must contain at least three vertex indices")
        if any(isinstance(index, bool) or not isinstance(index, int) or index < 0 or index >= len(parsed_vertices) for index in face):
            raise ValueError(f"faces[{face_index}] contains an invalid vertex index")
        if len(set(face)) < 3:
            raise ValueError(f"faces[{face_index}] must use at least three distinct vertices")
        parsed_faces.append(face)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(parsed_vertices, [], parsed_faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    return obj


def create_object(args: dict[str, Any]) -> dict[str, Any]:
    name = _required_name(args.get("name", "BridgeObject"))
    if bpy.data.objects.get(name):
        raise ValueError(f"Object already exists: {name}")
    location = _vector(args.get("location"), "location", (0, 0, 0))
    scale = _vector(args.get("scale"), "scale", (1, 1, 1), scale=True)
    primitive = str(args.get("primitive", "CUBE")).upper()
    size = args.get("size", 1.0)
    if isinstance(size, bool) or not isinstance(size, (int, float)) or not math.isfinite(float(size)) or not 1e-4 <= float(size) <= 1e6:
        raise ValueError("size must be a finite number in [0.0001, 1000000]")
    if primitive == "CUSTOM_MESH":
        obj = _mesh_from_arguments(args, name, location)
    else:
        operators = {
            "CUBE": lambda: bpy.ops.mesh.primitive_cube_add(size=float(size), location=location),
            "PLANE": lambda: bpy.ops.mesh.primitive_plane_add(size=float(size), location=location),
            "UV_SPHERE": lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=float(size) / 2, location=location),
            "ICO_SPHERE": lambda: bpy.ops.mesh.primitive_ico_sphere_add(radius=float(size) / 2, location=location),
            "CYLINDER": lambda: bpy.ops.mesh.primitive_cylinder_add(radius=float(size) / 2, depth=float(size), location=location),
            "CONE": lambda: bpy.ops.mesh.primitive_cone_add(radius1=float(size) / 2, depth=float(size), location=location),
            "TORUS": lambda: bpy.ops.mesh.primitive_torus_add(major_radius=float(size) * 0.35, minor_radius=float(size) * 0.15, location=location),
            "MONKEY": lambda: bpy.ops.mesh.primitive_monkey_add(location=location),
        }
        operator = operators.get(primitive)
        if operator is None:
            raise ValueError(f"Unsupported primitive: {primitive}")
        result = operator()
        if "FINISHED" not in result:
            raise RuntimeError(f"Blender failed to create primitive {primitive}")
        obj = bpy.context.object
    obj.name = name
    obj.data.name = f"{name}_Mesh" if hasattr(obj.data, "name") else name
    obj.scale = scale
    if args.get("collection") is not None:
        _link_collection(obj, args["collection"])
    if args.get("parent") is not None:
        _parent_object(obj, args["parent"])
    bpy.context.view_layer.update()
    return _object_summary(obj)


def delete_object(args: dict[str, Any]) -> dict[str, Any]:
    obj = _find_object(args.get("name"))
    recursive = args.get("recursive", False)
    if not isinstance(recursive, bool):
        raise ValueError("recursive must be a boolean")
    names = [obj.name]
    if recursive:
        names.extend(child.name for child in obj.children_recursive)
    for name in reversed(names):
        target = bpy.data.objects.get(name)
        if target is not None:
            bpy.data.objects.remove(target, do_unlink=True)
    return {"deleted": names, "deleted_count": len(names)}


def _set_modifier(obj: bpy.types.Object, entry: dict[str, Any]) -> dict[str, Any]:
    modifier_type = entry.get("type")
    if not isinstance(modifier_type, str) or modifier_type not in SUPPORTED_MODIFIERS:
        raise ValueError(f"modifier type must be one of {sorted(SUPPORTED_MODIFIERS)}")
    if obj.type != "MESH":
        raise ValueError("modifiers in this bridge build require a mesh object")
    settings = entry.get("settings", {})
    if not isinstance(settings, dict):
        raise ValueError("modifier settings must be a JSON object")
    name = _required_name(entry.get("name", modifier_type.title()), "modifier name")
    modifier = obj.modifiers.get(name) or obj.modifiers.new(name, modifier_type)
    if modifier.type != modifier_type:
        raise ValueError(f"modifier {name} already exists with type {modifier.type}")
    allowed = {
        "BEVEL": {"width", "segments", "limit_method", "angle_limit", "harden_normals", "profile"},
        "SUBSURF": {"levels", "render_levels", "subdivision_type", "show_only_control_edges"},
        "SOLIDIFY": {"thickness", "offset", "use_rim"},
        "ARRAY": {"count", "use_relative_offset", "relative_offset_displace"},
        "DECIMATE": {"ratio", "decimate_type"},
        "WEIGHTED_NORMAL": {"keep_sharp", "weight", "thresh"},
        "NODES": {"node_group"},
    }[modifier_type]
    for key, value in settings.items():
        if key not in allowed:
            raise ValueError(f"unsupported {modifier_type} modifier setting: {key}")
        if key == "node_group":
            if modifier_type != "NODES" or not isinstance(value, str):
                raise ValueError("node_group must name an existing Geometry Nodes group")
            group = bpy.data.node_groups.get(value)
            if group is None or group.bl_idname != "GeometryNodeTree":
                raise ValueError(f"Geometry Nodes group not found: {value}")
            modifier.node_group = group
            continue
        if not hasattr(modifier, key):
            raise ValueError(f"Blender modifier has no setting named {key}")
        setattr(modifier, key, value)
    return {"name": modifier.name, "type": modifier.type}


def modify_object(args: dict[str, Any]) -> dict[str, Any]:
    obj = _find_object(args.get("name"))
    changed: dict[str, Any] = {}
    if "parent" in args:
        _parent_object(obj, args["parent"])
        changed["parent"] = obj.parent.name if obj.parent else None
    if "collection" in args:
        _link_collection(obj, _required_name(args["collection"], "collection"))
        changed["collection"] = args["collection"]
    modifiers = args.get("modifiers", [])
    if not isinstance(modifiers, list) or len(modifiers) > 16:
        raise ValueError("modifiers must be a list of at most 16 modifier definitions")
    changed["modifiers"] = [_set_modifier(obj, entry) for entry in modifiers]
    uv_project = args.get("uv_project", False)
    if not isinstance(uv_project, bool):
        raise ValueError("uv_project must be a boolean")
    if uv_project:
        if obj.type != "MESH":
            raise ValueError("UV projection requires a mesh object")
        previous_active = bpy.context.view_layer.objects.active
        previous_selected = [item for item in bpy.context.selected_objects]
        try:
            bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.smart_project(island_margin=0.02)
            bpy.ops.object.mode_set(mode="OBJECT")
            changed["uv_projected"] = True
        finally:
            if bpy.context.object and bpy.context.object.mode != "OBJECT":
                bpy.ops.object.mode_set(mode="OBJECT")
            bpy.ops.object.select_all(action="DESELECT")
            for selected in previous_selected:
                if selected.name in bpy.data.objects:
                    selected.select_set(True)
            bpy.context.view_layer.objects.active = previous_active
    bpy.context.view_layer.update()
    changed["object"] = _object_summary(obj)
    return changed


def set_transform(args: dict[str, Any]) -> dict[str, Any]:
    obj = _find_object(args.get("name"))
    changed: list[str] = []
    if "location" in args:
        obj.location = _vector(args["location"], "location", (0, 0, 0))
        changed.append("location")
    if "rotation_degrees" in args:
        rotation = _vector(args["rotation_degrees"], "rotation_degrees", (0, 0, 0))
        obj.rotation_mode = "XYZ"
        obj.rotation_euler = tuple(math.radians(value) for value in rotation)
        changed.append("rotation_degrees")
    if "scale" in args:
        obj.scale = _vector(args["scale"], "scale", (1, 1, 1), scale=True)
        changed.append("scale")
    if not changed:
        raise ValueError("at least one of location, rotation_degrees, or scale is required")
    bpy.context.view_layer.update()
    return {"changed": changed, "object": _object_summary(obj)}


def _object_summary(obj: bpy.types.Object) -> dict[str, Any]:
    return {
        "name": obj.name,
        "type": obj.type,
        "location": [round(float(value), 6) for value in obj.location],
        "rotation_degrees": [round(math.degrees(float(value)), 6) for value in obj.rotation_euler],
        "scale": [round(float(value), 6) for value in obj.scale],
        "dimensions": [round(float(value), 6) for value in obj.dimensions],
        "parent": obj.parent.name if obj.parent else None,
        "collections": sorted(collection.name for collection in obj.users_collection),
        "modifiers": [{"name": modifier.name, "type": modifier.type} for modifier in obj.modifiers],
    }


def dispatch_tool(tool: str, arguments: dict[str, Any], root: Path) -> dict[str, Any]:
    if tool == "blender_create_object":
        return create_object(arguments)
    if tool == "blender_delete_object":
        return delete_object(arguments)
    if tool == "blender_modify_object":
        return modify_object(arguments)
    if tool == "blender_set_transform":
        return set_transform(arguments)
    raise ValueError(f"Tool is not implemented by the Blender add-on: {tool}")
