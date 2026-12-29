import bpy
import mathutils
from mathutils import Vector

# Open Stage 03 scene and adjust materials/lighting for QC Revision 01.
scene = bpy.context.scene
scene.view_settings.view_transform = 'AgX'

# === 1. FRONT GLASS: increase transparency ===
glass_mat = bpy.data.materials['Smoked tempered glass']
glass_bsdf = glass_mat.node_tree.nodes.get('Principled BSDF')
if glass_bsdf:
    glass_bsdf.inputs['Alpha'].default_value = 0.38
    if 'Transmission Weight' in glass_bsdf.inputs:
        glass_bsdf.inputs['Transmission Weight'].default_value = 0.93
    if 'Coat Weight' in glass_bsdf.inputs:
        glass_bsdf.inputs['Coat Weight'].default_value = 0.18
    if 'Coat Roughness' in glass_bsdf.inputs:
        glass_bsdf.inputs['Coat Roughness'].default_value = 0.12

# === 2. SIDE COOLING FANS: add subtle blue illumination behind mesh ===
fan_shrouds = [o for o in scene.objects if o.name.endswith('| outer shroud')]
assert len(fan_shrouds) == 3, f'Expected 3 fan shrouds, got {len(fan_shrouds)}'

for idx, shroud in enumerate(fan_shrouds, 1):
    light_name = f'Fan {idx:02d} | blue accent'
    if light_name in scene.objects:
        light = scene.objects[light_name]
        light.data.energy = min(light.data.energy + 15, 45)
        light.data.color = (0.14, 0.32, 0.64)
        continue
    data = bpy.data.lights.new(light_name, 'AREA')
    data.energy = 30
    data.color = (0.14, 0.32, 0.64)
    data.size = 0.22
    ob = bpy.data.objects.new(light_name, data)
    ob.location = shroud.location + Vector((0.0, 0.0, -0.02))
    scene.collection.objects.link(ob)

# === 3. ADD SOFT FRONTAL FILL ===
fill_name = 'Interior fill light'
if fill_name in scene.objects:
    ob = scene.objects[fill_name]
    ob.data.energy = min(ob.data.energy + 20, 55)
else:
    data = bpy.data.lights.new(fill_name, 'AREA')
    data.energy = 35
    data.color = (0.62, 0.74, 0.88)
    data.size = 3.0
    ob = bpy.data.objects.new(fill_name, data)
    ob.location = (0.0, -5.2, 2.6)
    scene.collection.objects.link(ob)

# === 4. SLIGHTLY NUDGE CAMERA FOR ~10‑15% MORE FRAME OCCUPANCY ===
cam = scene.camera
cam.location = (2.65, -4.95, 2.37)
cam.data.lens = 41.0

# === 5. SAVE REVISED BLEND AND RENDER ONE 1280×720 PREVIEW ===
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.compression = 20
scene.render.filepath = r'E:\shop\istock\AI_Server_Rack_001_STAGE03_PREVIEW_02.png'
scene.render.film_transparent = False

bpy.ops.wm.save_as_mainfile(filepath=r'E:\shop\istock\AI_Server_Rack_001_STAGE03_REV01.blend')
bpy.ops.render.render(write_still=True)
print('STAGE03_REV01_OK', 'preview_1280x720', scene.render.resolution_x, scene.render.resolution_y)
