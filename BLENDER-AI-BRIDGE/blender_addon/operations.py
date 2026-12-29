from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import bpy


MAX_CUSTOM_VERTICES = 100_000
MAX_CUSTOM_FACES = 100_000
_LAST_RENDER_RESULT: dict[str, Any] | None = None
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


def _color(value: Any, field: str, default: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    if value is None:
        return default
    if not isinstance(value, (list, tuple)) or len(value) not in {3, 4}:
        raise ValueError(f"{field} must contain three or four normalized channel values")
    channels = list(value) + ([1.0] if len(value) == 3 else [])
    if any(isinstance(channel, bool) or not isinstance(channel, (int, float)) or not math.isfinite(float(channel)) or not 0 <= float(channel) <= 1 for channel in channels):
        raise ValueError(f"{field} channels must be finite numbers in [0, 1]")
    return tuple(float(channel) for channel in channels)  # type: ignore[return-value]


def _bounded_float(value: Any, field: str, default: float, minimum: float, maximum: float) -> float:
    if value is None:
        return default
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)) or not minimum <= float(value) <= maximum:
        raise ValueError(f"{field} must be a finite number in [{minimum}, {maximum}]")
    return float(value)


def _resolve_image_path(root: Path, requested: Any, label: str) -> Path:
    from bridge.path_policy import resolve_workspace_path

    path = resolve_workspace_path(root, _required_name(requested, label))
    if not path.is_file():
        raise ValueError(f"{label} file does not exist: {path}")
    return path


def create_material(args: dict[str, Any], root: Path) -> dict[str, Any]:
    name = _required_name(args.get("name"), "material name")
    if bpy.data.materials.get(name):
        raise ValueError(f"Material already exists: {name}")
    values = {
        "Base Color": _color(args.get("base_color"), "base_color", (0.8, 0.8, 0.8, 1.0)),
        "Metallic": _bounded_float(args.get("metallic"), "metallic", 0, 0, 1),
        "Roughness": _bounded_float(args.get("roughness"), "roughness", 0.5, 0, 1),
        "IOR": _bounded_float(args.get("ior"), "ior", 1.45, 1, 2.5),
        "Alpha": _bounded_float(args.get("alpha"), "alpha", 1, 0, 1),
        "Transmission Weight": _bounded_float(args.get("transmission"), "transmission", 0, 0, 1),
    }
    texture_specs = {
        "base_color_texture": ("Base Color", False),
        "metallic_texture": ("Metallic", True),
        "roughness_texture": ("Roughness", True),
        "normal_texture": ("Normal", True),
    }
    paths: dict[str, Path] = {}
    for argument in texture_specs:
        if args.get(argument) is not None:
            paths[argument] = _resolve_image_path(root, args[argument], argument)
    images_before = set(bpy.data.images.keys())
    images: dict[str, bpy.types.Image] = {}
    try:
        for argument, path in paths.items():
            images[argument] = bpy.data.images.load(str(path), check_existing=True)
    except Exception:
        for image_name in set(bpy.data.images.keys()) - images_before:
            image = bpy.data.images.get(image_name)
            if image is not None and image.users == 0:
                bpy.data.images.remove(image)
        raise
    material = bpy.data.materials.new(name)
    try:
        material.use_nodes = True
        nodes = material.node_tree.nodes
        shader = nodes.get("Principled BSDF")
        if shader is None:
            shader = nodes.new("ShaderNodeBsdfPrincipled")
        output = nodes.get("Material Output") or nodes.new("ShaderNodeOutputMaterial")
        links = material.node_tree.links
        if not any(link.from_node is shader and link.to_node is output for link in links):
            links.new(shader.outputs["BSDF"], output.inputs["Surface"])
        for socket_name, value in values.items():
            if socket_name in shader.inputs:
                shader.inputs[socket_name].default_value = value
        for argument, image in images.items():
            socket_name, non_color = texture_specs[argument]
            image_node = nodes.new("ShaderNodeTexImage")
            image_node.image = image
            if non_color:
                image.colorspace_settings.name = "Non-Color"
            if argument == "normal_texture":
                normal_node = nodes.new("ShaderNodeNormalMap")
                links.new(image_node.outputs["Color"], normal_node.inputs["Color"])
                links.new(normal_node.outputs["Normal"], shader.inputs["Normal"])
            else:
                links.new(image_node.outputs["Color"], shader.inputs[socket_name])
    except Exception:
        bpy.data.materials.remove(material)
        raise
    return {
        "name": material.name,
        "base_color": list(values["Base Color"]),
        "metallic": values["Metallic"],
        "roughness": values["Roughness"],
        "ior": values["IOR"],
        "alpha": values["Alpha"],
        "textures": {argument: str(path) for argument, path in paths.items()},
    }


def assign_material(args: dict[str, Any]) -> dict[str, Any]:
    obj = _find_object(args.get("object_name"))
    if not hasattr(obj.data, "materials"):
        raise ValueError(f"Object {obj.name} does not support materials")
    material_name = _required_name(args.get("material_name"), "material name")
    material = bpy.data.materials.get(material_name)
    if material is None:
        raise ValueError(f"Material not found: {material_name}")
    slot_index = args.get("slot_index")
    if slot_index is None:
        obj.data.materials.append(material)
        slot_index = len(obj.data.materials) - 1
    else:
        if isinstance(slot_index, bool) or not isinstance(slot_index, int) or not 0 <= slot_index <= len(obj.data.materials):
            raise ValueError("slot_index must be between zero and the current material slot count")
        if slot_index == len(obj.data.materials):
            obj.data.materials.append(material)
        else:
            obj.data.materials[slot_index] = material
    return {"object": obj.name, "material": material.name, "slot_index": slot_index, "slot_count": len(obj.data.materials)}


def create_camera(args: dict[str, Any]) -> dict[str, Any]:
    name = _required_name(args.get("name", "BridgeCamera"), "camera name")
    if bpy.data.objects.get(name):
        raise ValueError(f"Object already exists: {name}")
    location = _vector(args.get("location"), "location", (7, -7, 5))
    rotation = _vector(args.get("rotation_degrees"), "rotation_degrees", (63, 0, 45))
    lens = _bounded_float(args.get("lens"), "lens", 50, 1, 500)
    target_value = args.get("target")
    target = _vector(target_value, "target", (0, 0, 0)) if target_value is not None else None
    if target is not None and math.dist(target, location) < 1e-6:
        raise ValueError("camera target must differ from camera location")
    set_active = args.get("set_active", True)
    if not isinstance(set_active, bool):
        raise ValueError("set_active must be a boolean")
    camera_data = bpy.data.cameras.new(f"{name}_Data")
    camera_data.lens = lens
    camera = bpy.data.objects.new(name, camera_data)
    bpy.context.scene.collection.objects.link(camera)
    camera.location = location
    camera.rotation_euler = tuple(math.radians(value) for value in rotation)
    if target is not None:
        from mathutils import Vector

        direction = Vector(target) - camera.location
        camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if args.get("collection") is not None:
        _link_collection(camera, args["collection"])
    if set_active:
        bpy.context.scene.camera = camera
    return {"name": camera.name, "lens": camera_data.lens, "active": bpy.context.scene.camera is camera, **_object_summary(camera)}


def _light_target(light: bpy.types.Object, target: tuple[float, float, float] | None) -> None:
    if target is None:
        return
    from mathutils import Vector

    direction = Vector(target) - light.location
    if direction.length < 1e-6:
        raise ValueError("light target must differ from light location")
    light.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def _validate_light_spec(spec: dict[str, Any]) -> tuple[str, str]:
    if not isinstance(spec, dict):
        raise ValueError("each light definition must be an object")
    name = _required_name(spec.get("name"), "light name")
    light_type = str(spec.get("type", "AREA")).upper()
    if light_type not in {"AREA", "POINT", "SUN"}:
        raise ValueError("light type must be AREA, POINT, or SUN")
    existing = bpy.data.objects.get(name)
    if existing is not None and existing.type != "LIGHT":
        raise ValueError(f"Object already exists and is not a light: {name}")
    if existing is not None and existing.data.type != light_type:
        raise ValueError(f"Light {name} already exists with type {existing.data.type}")
    location = _vector(spec.get("location"), f"{name}.location", (0, 0, 5))
    _vector(spec.get("rotation_degrees"), f"{name}.rotation_degrees", (0, 0, 0))
    _bounded_float(spec.get("energy"), f"{name}.energy", 1000, 0, 1e8)
    _color(spec.get("color"), f"{name}.color", (1, 1, 1, 1))
    if light_type == "AREA":
        if str(spec.get("shape", "DISK")).upper() not in {"DISK", "SQUARE", "RECTANGLE", "ELLIPSE"}:
            raise ValueError("area light shape is invalid")
        _bounded_float(spec.get("size"), f"{name}.size", 3, 0.01, 1000)
    elif light_type == "SUN":
        _bounded_float(spec.get("angle"), f"{name}.angle", 0.1, 0, math.pi)
    if spec.get("target") is not None:
        target = _vector(spec["target"], f"{name}.target", (0, 0, 0))
        if math.dist(target, location) < 1e-6:
            raise ValueError(f"{name} target must differ from light location")
    if spec.get("collection") is not None:
        _required_name(spec["collection"], "collection")
    return name, light_type


def _update_light(spec: dict[str, Any]) -> dict[str, Any]:
    name, light_type = _validate_light_spec(spec)
    existing = bpy.data.objects.get(name)
    if existing is None:
        light_data = bpy.data.lights.new(f"{name}_Data", light_type)
        light = bpy.data.objects.new(name, light_data)
        bpy.context.scene.collection.objects.link(light)
    else:
        light = existing
        light_data = light.data
    light.location = _vector(spec.get("location"), f"{name}.location", (0, 0, 5))
    rotation = _vector(spec.get("rotation_degrees"), f"{name}.rotation_degrees", (0, 0, 0))
    light.rotation_euler = tuple(math.radians(value) for value in rotation)
    light_data.energy = _bounded_float(spec.get("energy"), f"{name}.energy", 1000, 0, 1e8)
    light_data.color = _color(spec.get("color"), f"{name}.color", (1, 1, 1, 1))[:3]
    if light_type == "AREA":
        light_data.shape = str(spec.get("shape", "DISK")).upper()
        if light_data.shape not in {"DISK", "SQUARE", "RECTANGLE", "ELLIPSE"}:
            raise ValueError("area light shape is invalid")
        light_data.size = _bounded_float(spec.get("size"), f"{name}.size", 3, 0.01, 1000)
    elif light_type == "SUN":
        light_data.angle = _bounded_float(spec.get("angle"), f"{name}.angle", 0.1, 0, math.pi)
    target = spec.get("target")
    _light_target(light, _vector(target, f"{name}.target", (0, 0, 0)) if target is not None else None)
    if spec.get("collection") is not None:
        _link_collection(light, spec["collection"])
    return {"name": light.name, "type": light_data.type, "energy": light_data.energy, "color": list(light_data.color)}


def set_lighting(args: dict[str, Any]) -> dict[str, Any]:
    preset = str(args.get("preset", "STUDIO")).upper()
    if preset not in {"STUDIO", "SOFTBOX", "CINEMATIC", "CUSTOM"}:
        raise ValueError("preset must be STUDIO, SOFTBOX, CINEMATIC, or CUSTOM")
    world_color = _color(args.get("world_color"), "world_color", (0.08, 0.08, 0.08, 1))
    world_strength = _bounded_float(args.get("world_strength"), "world_strength", 0.5, 0, 100)
    lights = args.get("lights")
    if lights is None:
        if preset == "CUSTOM":
            raise ValueError("CUSTOM preset requires an explicit lights list")
        key_energy = 1800 if preset == "CINEMATIC" else 1200
        fill_energy = 350 if preset == "CINEMATIC" else 600
        lights = [
            {"name": "Bridge_Key", "type": "AREA", "location": [4, -4, 5], "target": [0, 0, 0], "energy": key_energy, "size": 4},
            {"name": "Bridge_Fill", "type": "AREA", "location": [-4, -2, 2.5], "target": [0, 0, 0], "energy": fill_energy, "size": 4},
            {"name": "Bridge_Rim", "type": "AREA", "location": [0, 4, 4], "target": [0, 0, 0], "energy": key_energy, "size": 3},
        ]
    if not isinstance(lights, list) or not 1 <= len(lights) <= 16:
        raise ValueError("lights must contain between 1 and 16 definitions")
    validated = [_validate_light_spec(light) for light in lights]
    if len({name for name, _light_type in validated}) != len(validated):
        raise ValueError("light names must be unique within a lighting request")
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("BridgeWorld")
        bpy.context.scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background is None:
        background = world.node_tree.nodes.new("ShaderNodeBackground")
    background.inputs["Color"].default_value = world_color
    background.inputs["Strength"].default_value = world_strength
    return {"preset": preset, "world": {"name": world.name, "color": list(world_color), "strength": world_strength}, "lights": [_update_light(light) for light in lights]}


def _workspace_path(root: Path, requested: Any, approved_root: Any = None) -> Path:
    from bridge.path_policy import resolve_workspace_path

    approved_roots: list[Path] = []
    if approved_root is not None:
        approved_roots.append(Path(_required_name(approved_root, "approved root")).resolve())
    return resolve_workspace_path(root, _required_name(requested, "filepath"), approved_roots)


def save_project(args: dict[str, Any], root: Path) -> dict[str, Any]:
    path = _workspace_path(root, args.get("filepath"), args.get("_approved_root"))
    if path.suffix.lower() != ".blend":
        raise ValueError("project filepath must end with .blend")
    overwrite_approved = args.get("overwrite_approved", False)
    if not isinstance(overwrite_approved, bool):
        raise ValueError("overwrite approval state is invalid")
    if path.exists() and not overwrite_approved:
        raise ValueError("project file already exists; an explicit approval is required to overwrite it")
    path.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.wm.save_as_mainfile(filepath=str(path), check_existing=False, compress=True)
    if "FINISHED" not in result or not path.is_file():
        raise RuntimeError("Blender did not save the requested project")
    return {"saved": str(path), "bytes": path.stat().st_size, "project_file": bpy.data.filepath}


def open_project(args: dict[str, Any], root: Path) -> dict[str, Any]:
    path = _workspace_path(root, args.get("filepath"), args.get("_approved_root"))
    if path.suffix.lower() != ".blend":
        raise ValueError("project filepath must end with .blend")
    if not path.is_file():
        raise ValueError(f"project file does not exist: {path}")
    result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    if "FINISHED" not in result:
        raise RuntimeError("Blender did not open the requested project")
    return {"opened": str(path), "project_file": bpy.data.filepath, "scene": bpy.context.scene.name}


def _cycles_devices() -> tuple[list[Any], list[Any]]:
    if not bpy.context.preferences.addons.get("cycles"):
        result = bpy.ops.preferences.addon_enable(module="cycles")
        if "FINISHED" not in result:
            raise RuntimeError("Cycles add-on could not be enabled")
    addon = bpy.context.preferences.addons.get("cycles")
    if addon is None:
        raise RuntimeError("Cycles preferences are unavailable")
    addon.preferences.get_devices()
    devices = list(addon.preferences.devices)
    return [device for device in devices if device.type == "CPU"], [device for device in devices if device.type != "CPU"]


def render_scene(args: dict[str, Any], root: Path) -> dict[str, Any]:
    global _LAST_RENDER_RESULT
    scene = bpy.context.scene
    if scene.camera is None:
        raise ValueError("scene has no active camera")
    engine = str(args.get("engine", "CYCLES")).upper()
    if engine == "AUTO":
        engine = "CYCLES" if bpy.app.build_options.cycles else "BLENDER_EEVEE"
    if engine not in {"BLENDER_EEVEE", "BLENDER_WORKBENCH", "CYCLES"}:
        raise ValueError("engine must be AUTO, BLENDER_EEVEE, BLENDER_WORKBENCH, or CYCLES")
    device = str(args.get("device", "CPU")).upper()
    if device not in {"CPU", "GPU", "AUTO"}:
        raise ValueError("device must be CPU, GPU, or AUTO")
    selected_device = "CPU"
    if engine == "CYCLES":
        cpu_devices, gpu_devices = _cycles_devices()
        if device == "GPU" and not gpu_devices:
            raise RuntimeError("GPU rendering was requested, but Blender reported no GPU render device")
        selected_device = "GPU" if device == "GPU" or (device == "AUTO" and gpu_devices) else "CPU"
        addon = bpy.context.preferences.addons["cycles"]
        for item in cpu_devices + gpu_devices:
            item.use = (item.type != "CPU") if selected_device == "GPU" else (item.type == "CPU")
        scene.cycles.device = selected_device
    elif device == "GPU":
        raise RuntimeError("GPU selection is not available for this non-Cycles engine")
    resolution_x = args.get("resolution_x", 1280)
    resolution_y = args.get("resolution_y", 720)
    percentage = args.get("resolution_percentage", 100)
    samples = args.get("samples", 32)
    for field, value, minimum, maximum in (
        ("resolution_x", resolution_x, 64, 16384),
        ("resolution_y", resolution_y, 64, 16384),
        ("resolution_percentage", percentage, 1, 100),
        ("samples", samples, 1, 4096),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
            raise ValueError(f"{field} must be an integer in [{minimum}, {maximum}]")
    filepath = _workspace_path(root, args.get("filepath", "renders/preview.png"), args.get("_approved_root"))
    file_format = str(args.get("file_format", filepath.suffix.lstrip(".") or "PNG")).upper()
    formats = {"PNG": ".png", "JPEG": ".jpg", "OPEN_EXR": ".exr"}
    if file_format not in formats:
        raise ValueError("file_format must be PNG, JPEG, or OPEN_EXR")
    if filepath.suffix.lower() != formats[file_format]:
        raise ValueError(f"filepath extension must match {file_format}")
    overwrite_approved = args.get("overwrite_approved", False)
    if not isinstance(overwrite_approved, bool):
        raise ValueError("overwrite approval state is invalid")
    if filepath.exists() and not overwrite_approved:
        raise ValueError("render file already exists; an explicit approval is required to overwrite it")
    filepath.parent.mkdir(parents=True, exist_ok=True)
    scene.render.engine = engine
    scene.render.resolution_x = resolution_x
    scene.render.resolution_y = resolution_y
    scene.render.resolution_percentage = percentage
    if engine == "CYCLES":
        scene.cycles.samples = samples
    scene.render.image_settings.file_format = file_format
    scene.render.image_settings.color_mode = "RGBA" if args.get("transparent", False) else "RGB"
    scene.render.filepath = str(filepath)
    result = bpy.ops.render.render(write_still=True)
    if "FINISHED" not in result or not filepath.is_file():
        raise RuntimeError("Blender render did not produce the requested image")
    image_probe = bpy.data.images.load(str(filepath), check_existing=False)
    dimensions = [int(image_probe.size[0]), int(image_probe.size[1])]
    bpy.data.images.remove(image_probe)
    if dimensions[0] <= 0 or dimensions[1] <= 0:
        raise RuntimeError("Blender saved a render with invalid image dimensions")
    _LAST_RENDER_RESULT = {
        "filepath": str(filepath),
        "width": dimensions[0],
        "height": dimensions[1],
        "bytes": filepath.stat().st_size,
        "engine": engine,
        "device": selected_device,
        "samples": samples if engine == "CYCLES" else None,
    }
    return {"render": dict(_LAST_RENDER_RESULT), "scene": scene.name}


def get_render_result(root: Path) -> dict[str, Any]:
    if _LAST_RENDER_RESULT is None:
        raise ValueError("no render result is available in this Blender session")
    path = _workspace_path(root, _LAST_RENDER_RESULT["filepath"])
    if not path.is_file():
        raise ValueError("last render file is no longer available")
    return {**_LAST_RENDER_RESULT, "exists": True}


def take_screenshot(args: dict[str, Any], root: Path) -> dict[str, Any]:
    mode = str(args.get("mode", "VIEWPORT")).upper()
    if mode not in {"VIEWPORT", "RENDER"}:
        raise ValueError("mode must be VIEWPORT or RENDER")
    path = _workspace_path(root, args.get("filepath", "renders/screenshot.png"), args.get("_approved_root"))
    if path.suffix.lower() != ".png":
        raise ValueError("screenshot filepath must use the .png extension")
    overwrite_approved = args.get("overwrite_approved", False)
    if not isinstance(overwrite_approved, bool):
        raise ValueError("overwrite approval state is invalid")
    if path.exists() and not overwrite_approved:
        raise ValueError("screenshot file already exists; an explicit approval is required to overwrite it")
    path.parent.mkdir(parents=True, exist_ok=True)
    if mode == "VIEWPORT":
        if bpy.app.background or bpy.context.window is None:
            raise RuntimeError("viewport screenshots require an interactive Blender window")
        result = bpy.ops.screen.screenshot(filepath=str(path))
        if "FINISHED" not in result:
            raise RuntimeError("Blender viewport screenshot operator did not finish")
    else:
        render_args = {
            "engine": args.get("engine", "CYCLES"),
            "device": args.get("device", "CPU"),
            "filepath": str(path),
            "resolution_x": args.get("resolution_x", 1280),
            "resolution_y": args.get("resolution_y", 720),
            "resolution_percentage": args.get("resolution_percentage", 100),
            "samples": args.get("samples", 16),
            "file_format": "PNG",
            "transparent": args.get("transparent", False),
            "overwrite_approved": overwrite_approved,
            "_approved_root": args.get("_approved_root"),
        }
        render_scene(render_args, root)
    if not path.is_file():
        raise RuntimeError("Blender did not create the requested screenshot")
    image = bpy.data.images.load(str(path), check_existing=False)
    dimensions = [int(image.size[0]), int(image.size[1])]
    bpy.data.images.remove(image)
    return {"filepath": str(path), "mode": mode, "width": dimensions[0], "height": dimensions[1], "bytes": path.stat().st_size}


def _json_safe(value: Any, depth: int = 0) -> Any:
    if depth > 8:
        return repr(value)[:1000]
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if isinstance(value, (list, tuple)):
        return [_json_safe(item, depth + 1) for item in value[:1000]]
    if isinstance(value, dict):
        return {str(key)[:200]: _json_safe(item, depth + 1) for key, item in list(value.items())[:1000]}
    return repr(value)[:1000]


def run_script(args: dict[str, Any]) -> dict[str, Any]:
    source = args.get("source")
    if not isinstance(source, str) or not source.strip() or len(source.encode("utf-8")) > 64 * 1024:
        raise ValueError("source must contain 1 to 65536 UTF-8 bytes")
    if args.get("_approval_granted") is not True:
        raise PermissionError("arbitrary Blender scripts require an explicit dashboard approval")
    timeout_seconds = args.get("timeout_seconds", 30)
    if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, int) or not 1 <= timeout_seconds <= 300:
        raise ValueError("timeout_seconds must be an integer in [1, 300]")
    filename = "<blender_ai_bridge_approved_script>"
    code = compile(source, filename, "exec")
    namespace: dict[str, Any] = {"__name__": "__blender_ai_bridge_script__", "bpy": bpy, "result": None}
    deadline = time.monotonic() + timeout_seconds
    line_events = 0
    max_line_events = 1_000_000

    def trace(frame: Any, event: str, arg: Any) -> Any:
        nonlocal line_events
        if frame.f_code.co_filename == filename and event == "line":
            line_events += 1
            if line_events > max_line_events or time.monotonic() > deadline:
                raise TimeoutError("approved script exceeded its execution budget")
        return trace

    previous_trace = sys.gettrace()
    started = time.monotonic()
    try:
        sys.settrace(trace)
        exec(code, namespace, namespace)
    finally:
        sys.settrace(previous_trace)
    return {"executed": True, "duration_ms": round((time.monotonic() - started) * 1000, 3), "line_events": line_events, "result": _json_safe(namespace.get("result"))}


def get_console_errors(args: dict[str, Any]) -> dict[str, Any]:
    from . import _console_errors

    clear = args.get("clear", False)
    if not isinstance(clear, bool):
        raise ValueError("clear must be a boolean")
    errors = list(_console_errors)
    if clear:
        _console_errors.clear()
    return {"source": "Blender AI Bridge operation exceptions", "errors": errors, "count": len(errors), "cleared": clear}


def dispatch_tool(tool: str, arguments: dict[str, Any], root: Path) -> dict[str, Any]:
    if tool == "blender_create_object":
        return create_object(arguments)
    if tool == "blender_delete_object":
        return delete_object(arguments)
    if tool == "blender_modify_object":
        return modify_object(arguments)
    if tool == "blender_set_transform":
        return set_transform(arguments)
    if tool == "blender_create_material":
        return create_material(arguments, root)
    if tool == "blender_assign_material":
        return assign_material(arguments)
    if tool == "blender_create_camera":
        return create_camera(arguments)
    if tool == "blender_set_lighting":
        return set_lighting(arguments)
    if tool == "blender_render":
        return render_scene(arguments, root)
    if tool == "blender_get_render_result":
        return get_render_result(root)
    if tool == "blender_save_project":
        return save_project(arguments, root)
    if tool == "blender_open_project":
        return open_project(arguments, root)
    if tool == "blender_take_screenshot":
        return take_screenshot(arguments, root)
    if tool == "blender_run_script":
        return run_script(arguments)
    if tool == "blender_get_console_errors":
        return get_console_errors(arguments)
    raise ValueError(f"Tool is not implemented by the Blender add-on: {tool}")
