import bpy
import math
import os
from mathutils import Vector

PROJECT = r"E:\shop\IP001-Industrial-Electric-Motor"
RENDERS = os.path.join(PROJECT, "renders")
os.makedirs(RENDERS, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJECT, "source", "IP001_motor_final.blend"))

# Add neutral studio presentation surfaces
if "STUDIO_FLOOR" not in bpy.data.objects:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.02))
    floor = bpy.context.object
    floor.name = "STUDIO_FLOOR"
    floor.dimensions = (3.0, 3.0, 0.04)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    floor_mat = bpy.data.materials.new("M_STUDIO_FLOOR")
    floor_mat.diffuse_color = (0.035, 0.045, 0.055, 1)
    floor_mat.use_nodes = True
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.045, 0.055, 1)
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.28
    floor.data.materials.append(floor_mat)

for i, (loc, energy, size) in enumerate([
    ((-1.5, -1.2, 2.2), 700, 1.2),
    ((1.5, -0.8, 1.6), 550, 1.0),
    ((0.0, 1.8, 2.0), 450, 1.0),
]):
    bpy.ops.object.light_add(type='AREA', location=loc)
    light = bpy.context.object
    light.name = "LIGHT_AREA_%02d" % i
    light.data.energy = energy
    light.data.size = size
    direction = Vector((0, 0, 0.18)) - light.location
    light.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

bpy.ops.object.camera_add(location=(0.95, -1.05, 0.72))
camera = bpy.context.object
camera.name = "CAM_STUDIO"
camera.data.lens = 55
bpy.context.scene.camera = camera

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 512
scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False

def point_camera(location, target, lens):
    camera.location = location
    camera.data.lens = lens
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def render(name, location, target, lens):
    point_camera(location, target, lens)
    scene.render.filepath = os.path.join(RENDERS, name + ".png")
    bpy.ops.render.render(write_still=True)

render("IP001_hero", (0.95, -1.05, 0.72), (0, 0, 0.22), 55)
views = {
    "IP001_front": ((0.95, 0, 0.25), (0, 0, 0.25), 70),
    "IP001_rear": ((-0.95, 0, 0.25), (0, 0, 0.25), 70),
    "IP001_left": ((0, -0.95, 0.25), (0, 0, 0.25), 70),
    "IP001_right": ((0, 0.95, 0.25), (0, 0, 0.25), 70),
    "IP001_top": ((0, 0, 1.05), (0, 0, 0.20), 70),
    "IP001_bottom": ((0, 0, -0.65), (0, 0, 0.16), 70),
    "IP001_shaft_closeup": ((0.70, -0.55, 0.45), (0.27, 0, 0.24), 85),
    "IP001_fan_closeup": ((-0.75, -0.45, 0.42), (-0.29, 0, 0.24), 75),
    "IP001_terminal_closeup": ((0.30, -0.55, 0.62), (-0.05, 0, 0.46), 75),
    "IP001_mounting_closeup": ((0.45, -0.55, 0.05), (0.12, -0.16, 0.08), 75),
}
for name, (location, target, lens) in views.items():
    render(name, location, target, lens)

# Turntable
scene.render.resolution_x = 480
scene.render.resolution_y = 270
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 48
scene.render.filepath = os.path.join(RENDERS, "IP001_turntable.mp4")
for frame in range(1, 49):
    angle = 2 * math.pi * (frame - 1) / 48
    camera.location = (math.cos(angle) * 1.15, math.sin(angle) * 1.15, 0.72)
    direction = Vector((0, 0, 0.22)) - camera.location
    camera.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.frame_set(frame)
bpy.ops.render.render(animation=True)

print("IP001_RENDER_COMPLETE")
