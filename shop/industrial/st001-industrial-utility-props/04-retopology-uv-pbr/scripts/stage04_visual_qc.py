import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

deps = os.environ.get("ST001_BLENDER_DEPS")
if deps and deps not in sys.path:
    sys.path.insert(0, deps)
from PIL import Image, ImageDraw, ImageFont

STAGE04 = Path(__file__).resolve().parents[1]
ASSETS = ("A05", "B04", "C01", "D04", "E04", "F03")
FEATURES = {
    "A05": ("HubMotor", (0, -1, 0)),
    "B04": ("CoverScrews", (0, -1, 0)),
    "C01": ("GaugeBoss", (0, 0, 1)),
    "D04": ("DialPlate", (0, -1, 0)),
    "E04": ("Flange_Out", (1, 0, 0)),
    "F03": ("WarningMarking", (0, -1, 0)),
}
MATERIALS = {
    "A05": ("Frame", (0, -1, 0)),
    "B04": ("Cover", (0, -1, 0)),
    "C01": ("PipeBody", (0, 0, 1)),
    "D04": ("Lens", (0, -1, 0)),
    "E04": ("Shell", (0, -1, 0)),
    "F03": ("Door", (0, -1, 0)),
}
OUT = STAGE04 / "renders" / "revision3"


def mesh_objects(asset_id):
    prefix = f"SM_ST001_{asset_id}_"
    return [obj for obj in bpy.data.objects if obj.type == "MESH" and obj.name.startswith(prefix)]


def object_bounds(objects):
    corners = [obj.matrix_world @ Vector(corner) for obj in objects for corner in obj.bound_box]
    minimum = Vector(tuple(min(c[i] for c in corners) for i in range(3)))
    maximum = Vector(tuple(max(c[i] for c in corners) for i in range(3)))
    return minimum, maximum


def single_bounds(obj):
    return object_bounds([obj])


def point_of(obj):
    minimum, maximum = single_bounds(obj)
    return (minimum + maximum) * 0.5, max((maximum - minimum).length * 0.5, 0.004)


def target_for(asset_id, suffix):
    name = f"SM_ST001_{asset_id}_{suffix}"
    obj = bpy.data.objects.get(name)
    if obj is None or obj.type != "MESH":
        raise RuntimeError(f"QC target object missing: {name}")
    return obj


def aim_at(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def create_studio(scene, center, radius):
    world = scene.world or bpy.data.worlds.new("ST001 QC neutral studio")
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.20, 0.20, 0.20, 1)
    background.inputs["Strength"].default_value = 0.55

    lights = []
    rig = (
        (Vector((-0.8, -1.2, 1.4)), 1800),
        (Vector((1.4, -0.4, 0.45)), 900),
        (Vector((0.2, 1.2, 1.0)), 1500),
    )
    for index, (direction, energy) in enumerate(rig):
        data = bpy.data.lights.new(f"ST001 QC area {index + 1}", "AREA")
        data.energy = energy * radius * radius
        data.shape = "DISK"
        data.size = max(radius * 1.7, 0.02)
        light = bpy.data.objects.new(data.name, data)
        scene.collection.objects.link(light)
        light.location = center + direction.normalized() * radius * 3.5
        aim_at(light, center)
        lights.append(light)

    camera_data = bpy.data.cameras.new("ST001 QC camera")
    camera_data.lens = 55
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    return camera, lights


def set_camera(camera, center, radius, direction, orthographic=False):
    direction = Vector(direction).normalized()
    camera.data.type = "ORTHO" if orthographic else "PERSP"
    if orthographic:
        camera.data.ortho_scale = max(radius * 2.25, 0.02)
        distance = max(radius * 4, 0.1)
    else:
        half_fov = math.atan(camera.data.sensor_width * 0.5 / camera.data.lens * 0.85)
        distance = max(radius / math.sin(half_fov) * 1.12, 0.1)
    camera.location = center + direction * distance
    aim_at(camera, center)


def setup_render(scene, output):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.quality = 95
    scene.render.film_transparent = False
    scene.render.filepath = str(output)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"


def render(scene, camera, output, center, radius, direction, orthographic=False):
    set_camera(camera, center, radius, direction, orthographic)
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)


def create_wire_material(name, color):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    shader = nodes.new("ShaderNodeEmission")
    shader.inputs["Color"].default_value = (*color, 1)
    output = nodes.new("ShaderNodeOutputMaterial")
    material.node_tree.links.new(shader.outputs["Emission"], output.inputs["Surface"])
    return material


def render_topology(scene, camera, objects, center, radius, output):
    clay = create_wire_material("ST001 QC topology clay", (0.52, 0.54, 0.56))
    wire = create_wire_material("ST001 QC topology wire", (0.015, 0.017, 0.02))
    copies = []
    for source in objects:
        source.data.materials.clear()
        source.data.materials.append(clay)
        overlay = source.copy()
        overlay.data = source.data.copy()
        overlay.name = f"QC_Wire_{source.name}"
        overlay.parent = None
        scene.collection.objects.link(overlay)
        overlay.matrix_world = source.matrix_world.copy()
        overlay.data.materials.clear()
        overlay.data.materials.append(wire)
        modifier = overlay.modifiers.new("Topology edges", "WIREFRAME")
        modifier.thickness = max(radius * 0.0007, 0.00002)
        modifier.offset = 1
        modifier.use_even_offset = True
        copies.append(overlay)
    render(scene, camera, output, center, radius, (0.55, -1, 0.45))
    for overlay in copies:
        bpy.data.objects.remove(overlay, do_unlink=True)


def center_on_material(asset_id, obj):
    point, extent = point_of(obj)
    if asset_id == "A05":
        minimum, maximum = single_bounds(obj)
        point = Vector((maximum.x - 0.035, minimum.y, maximum.z - 0.035))
        extent = 0.07
    elif asset_id == "C01":
        point.z += extent * 0.45
        extent = 0.08
    elif asset_id == "F03":
        point.x += extent * 0.22
        point.z -= extent * 0.22
        extent *= 0.42
    else:
        extent *= 0.65
    return point, max(extent, 0.012)


def asset_views(asset_id):
    source = STAGE04 / "source" / f"ST001_{asset_id}_optimized.blend"
    bpy.ops.wm.open_mainfile(filepath=str(source))
    objects = mesh_objects(asset_id)
    if not objects:
        raise RuntimeError(f"No pilot meshes found in {source}")

    minimum, maximum = object_bounds(objects)
    center = (minimum + maximum) * 0.5
    radius = max((maximum - minimum).length * 0.5, 0.01)
    scene = bpy.context.scene
    camera, lights = create_studio(scene, center, radius)
    setup_render(scene, OUT / f"{asset_id}_hero.jpg")

    renders = {
        "hero": OUT / f"{asset_id}_hero.jpg",
        "front_ortho": OUT / f"{asset_id}_front_ortho.jpg",
        "side_ortho": OUT / f"{asset_id}_side_ortho.jpg",
        "rear_ortho": OUT / f"{asset_id}_rear_ortho.jpg",
        "detail_closeup": OUT / f"{asset_id}_detail_closeup.jpg",
        "material_closeup": OUT / f"{asset_id}_material_closeup.jpg",
        "topology": OUT / "topology" / f"{asset_id}_topology.jpg",
    }

    render(scene, camera, renders["hero"], center, radius, (0.55, -1, 0.45))
    render(scene, camera, renders["front_ortho"], center, radius, (0, -1, 0), True)
    render(scene, camera, renders["side_ortho"], center, radius, (1, 0, 0), True)
    render(scene, camera, renders["rear_ortho"], center, radius, (0, 1, 0), True)

    feature, feature_direction = FEATURES[asset_id]
    feature_obj = target_for(asset_id, feature)
    feature_center, feature_radius = point_of(feature_obj)
    render(scene, camera, renders["detail_closeup"], feature_center, feature_radius * 0.8, feature_direction)

    material_part, material_direction = MATERIALS[asset_id]
    material_obj = target_for(asset_id, material_part)
    material_center, material_radius = center_on_material(asset_id, material_obj)
    render(scene, camera, renders["material_closeup"], material_center, material_radius, material_direction)

    render_topology(scene, camera, objects, center, radius, renders["topology"])
    for helper in lights + [camera]:
        bpy.data.objects.remove(helper, do_unlink=True)
    return {
        "asset": asset_id,
        "dimensions_m": [round(value, 6) for value in maximum - minimum],
        "mesh_objects": sorted(obj.name for obj in objects),
        "views": {name: str(path.relative_to(STAGE04)) for name, path in renders.items()},
    }


def contact_sheet(records, view="hero", filename="ST001_Stage04_Pilot_Overview.jpg"):
    sheet = Image.new("RGB", (1920, 1350), (52, 55, 59))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for index, record in enumerate(records):
        column, row = index % 3, index // 3
        x, y = column * 640, row * 675
        image_path = OUT / "topology" / f"{record['asset']}_topology.jpg" if view == "topology" else OUT / f"{record['asset']}_{view}.jpg"
        image = Image.open(image_path).convert("RGB")
        image.thumbnail((620, 620), Image.Resampling.LANCZOS)
        sheet.paste(image, (x + (640 - image.width) // 2, y + 40 + (620 - image.height) // 2))
        draw.rectangle((x, y, x + 639, y + 34), fill=(31, 34, 38))
        draw.text((x + 14, y + 10), record["asset"], fill=(240, 242, 244), font=font)
    sheet.save(OUT / filename, quality=95)


def before_after(asset_id, old_name, new_name, output_name):
    old = Image.open(STAGE04 / "renders" / "revision2" / "closeups" / old_name).convert("RGB").resize((800, 600), Image.Resampling.LANCZOS)
    new = Image.open(OUT / new_name).convert("RGB").resize((800, 600), Image.Resampling.LANCZOS)
    composite = Image.new("RGB", (1600, 640), (43, 46, 50))
    composite.paste(old, (0, 40))
    composite.paste(new, (800, 40))
    draw = ImageDraw.Draw(composite)
    font = ImageFont.load_default()
    draw.text((16, 12), f"{asset_id}  BEFORE (REV 2)", fill=(245, 245, 245), font=font)
    draw.text((816, 12), f"{asset_id}  AFTER (REV 3)", fill=(245, 245, 245), font=font)
    composite.save(OUT / "before_after" / output_name, quality=95)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    asset_ids = args or list(ASSETS)
    invalid = sorted(set(asset_ids) - set(ASSETS))
    if invalid:
        raise ValueError(f"Unknown pilot IDs: {invalid}")

    (OUT / "topology").mkdir(parents=True, exist_ok=True)
    (OUT / "before_after").mkdir(parents=True, exist_ok=True)
    records = [asset_views(asset_id) for asset_id in asset_ids]
    assets = [{"asset": asset_id} for asset_id in ASSETS]
    if all((OUT / f"{asset_id}_hero.jpg").is_file() for asset_id in ASSETS):
        contact_sheet(assets)
    if all((OUT / f"{asset_id}_detail_closeup.jpg").is_file() for asset_id in ASSETS):
        contact_sheet(assets, "detail_closeup", "ST001_Stage04_Pilot_Closeups.jpg")
    if all((OUT / "topology" / f"{asset_id}_topology.jpg").is_file() for asset_id in ASSETS):
        contact_sheet(assets, "topology", "ST001_Stage04_Pilot_Topology.jpg")
    if "D04" in asset_ids:
        before_after("D04", "ST001_D04_closeup.jpg", "D04_detail_closeup.jpg", "D04_glass.jpg")
    if "F03" in asset_ids:
        before_after("F03", "ST001_F03_closeup.jpg", "F03_detail_closeup.jpg", "F03_warning_marking.jpg")
    report_path = STAGE04 / "reports" / "ST001_Stage04_Visual_QC.json"
    previous = {}
    if report_path.is_file():
        previous = {record["asset"]: record for record in json.loads(report_path.read_text(encoding="utf-8")).get("assets", [])}
    previous.update({record["asset"]: record for record in records})
    all_records = [previous[asset_id] for asset_id in ASSETS if asset_id in previous]
    report_path.write_text(json.dumps({"blender": bpy.app.version_string, "assets": all_records}, indent=2) + "\n", encoding="utf-8")
    print("VISUAL_QC_COMPLETE", json.dumps(records))


if __name__ == "__main__":
    main()
