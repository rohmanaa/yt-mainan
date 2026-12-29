import bpy
import hashlib
import json
import struct
from mathutils import Vector

SOURCE = r"E:\shop\istock\AI_Server_Rack_001_PREVIEW_03.blend"
OUT_BLEND = r"E:\shop\istock\AI_Server_Rack_001_STAGE03.blend"
OUT_PREVIEW = r"E:\shop\istock\AI_Server_Rack_001_STAGE03_PREVIEW.png"

scene = bpy.context.scene
camera = scene.camera
camera_baseline = (
    camera.name,
    tuple(round(v, 7) for v in camera.location),
    tuple(round(v, 7) for v in camera.rotation_euler),
    round(camera.data.lens, 7),
)

def geometry_snapshot():
    result = {}
    for obj in scene.objects:
        if obj.type not in {'MESH', 'CURVE'}:
            continue
        digest = hashlib.sha256()
        if obj.type == 'MESH':
            data = obj.data
            for vertex in data.vertices:
                digest.update(struct.pack('<3d', *vertex.co))
            for poly in data.polygons:
                digest.update(struct.pack('<I', len(poly.vertices)))
                for idx in poly.vertices:
                    digest.update(struct.pack('<I', idx))
            counts = (len(data.vertices), len(data.edges), len(data.polygons))
        else:
            data = obj.data
            counts = (len(data.splines), sum(len(s.points) for s in data.splines), sum(len(s.bezier_points) for s in data.splines))
            for spline in data.splines:
                digest.update(spline.type.encode('utf-8'))
                for point in spline.points:
                    digest.update(struct.pack('<4d', *point.co))
                for point in spline.bezier_points:
                    digest.update(struct.pack('<3d', *point.co))
                    digest.update(struct.pack('<3d', *point.handle_left))
                    digest.update(struct.pack('<3d', *point.handle_right))
        result[obj.name] = {
            'type': obj.type,
            'counts': counts,
            'geometry': digest.hexdigest(),
            'location': tuple(round(v, 7) for v in obj.location),
            'rotation': tuple(round(v, 7) for v in obj.rotation_euler),
            'scale': tuple(round(v, 7) for v in obj.scale),
        }
    return result

geometry_baseline = geometry_snapshot()

MATERIALS = {
    'Graphite | powder coat': {'color': (0.022, 0.030, 0.044), 'metallic': 0.82, 'rough': 0.35},
    'Black | recessed hardware': {'color': (0.008, 0.012, 0.019), 'metallic': 0.48, 'rough': 0.43},
    'Brushed aluminum': {'color': (0.30, 0.36, 0.42), 'metallic': 0.88, 'rough': 0.30},
    'Server face | satin graphite': {'color': (0.040, 0.052, 0.068), 'metallic': 0.58, 'rough': 0.40},
    'Vent mesh | dark steel': {'color': (0.045, 0.060, 0.075), 'metallic': 0.77, 'rough': 0.43},
    'Rubber': {'color': (0.012, 0.016, 0.023), 'metallic': 0.0, 'rough': 0.72},
    'Blue cable jacket': {'color': (0.010, 0.065, 0.34), 'metallic': 0.025, 'rough': 0.38},
    'Navy studio': {'color': (0.006, 0.012, 0.028), 'metallic': 0.05, 'rough': 0.68},
    'Reflective navy floor': {'color': (0.010, 0.020, 0.038), 'metallic': 0.32, 'rough': 0.21},
    'Smoked tempered glass': {'color': (0.010, 0.022, 0.040), 'metallic': 0.08, 'rough': 0.15, 'transmission': 0.90, 'alpha': 0.52, 'ior': 1.47},
    'Cyan status LED': {'color': (0.015, 0.34, 0.65), 'metallic': 0.05, 'rough': 0.24, 'emission': (0.02, 0.34, 0.72), 'strength': 0.95},
    'Blue status LED': {'color': (0.015, 0.075, 0.46), 'metallic': 0.05, 'rough': 0.25, 'emission': (0.015, 0.08, 0.52), 'strength': 0.78},
    'Green activity LED': {'color': (0.025, 0.36, 0.09), 'metallic': 0.05, 'rough': 0.25, 'emission': (0.02, 0.32, 0.08), 'strength': 0.55},
}

for name, values in MATERIALS.items():
    mat = bpy.data.materials.get(name)
    if not mat or not mat.use_nodes:
        raise RuntimeError(f'Missing expected PBR material: {name}')
    p = mat.node_tree.nodes.get('Principled BSDF')
    if not p:
        raise RuntimeError(f'Missing Principled BSDF: {name}')
    color = values['color']
    mat.diffuse_color = (*color, values.get('alpha', 1.0))
    p.inputs['Base Color'].default_value = (*color, 1.0)
    p.inputs['Metallic'].default_value = values['metallic']
    p.inputs['Roughness'].default_value = values['rough']
    if 'transmission' in values:
        p.inputs['Transmission Weight'].default_value = values['transmission']
        p.inputs['Alpha'].default_value = values['alpha']
        p.inputs['IOR'].default_value = values['ior']
        try:
            mat.surface_render_method = 'DITHERED'
        except Exception:
            pass
    if 'emission' in values:
        p.inputs['Emission Color'].default_value = (*values['emission'], 1.0)
        p.inputs['Emission Strength'].default_value = values['strength']

# Fine, restrained surface breakup on metals; geometry remains untouched.
for mat_name, amount in (
    ('Graphite | powder coat', 0.045),
    ('Server face | satin graphite', 0.035),
    ('Brushed aluminum', 0.055),
    ('Vent mesh | dark steel', 0.025),
):
    mat = bpy.data.materials[mat_name]
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    p = nodes.get('Principled BSDF')
    noise = nodes.new('ShaderNodeTexNoise')
    noise.name = 'Stage03 | fine finish variation'
    noise.label = 'Very fine machined surface'
    noise.inputs['Scale'].default_value = 185.0
    noise.inputs['Detail'].default_value = 2.0
    noise.inputs['Roughness'].default_value = 0.72
    bump = nodes.new('ShaderNodeBump')
    bump.name = 'Stage03 | subtle microtexture'
    bump.inputs['Strength'].default_value = amount
    bump.inputs['Distance'].default_value = 0.004
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], p.inputs['Normal'])

# Smoked glass reflections and transmission; preserve its original pane mesh.
glass = bpy.data.materials['Smoked tempered glass']
glass_p = glass.node_tree.nodes.get('Principled BSDF')
if 'Coat Weight' in glass_p.inputs:
    glass_p.inputs['Coat Weight'].default_value = 0.22
if 'Coat Roughness' in glass_p.inputs:
    glass_p.inputs['Coat Roughness'].default_value = 0.12

# Polished floor remains dark; a mild clearcoat gives a controlled reflection.
floor_p = bpy.data.materials['Reflective navy floor'].node_tree.nodes.get('Principled BSDF')
if 'Coat Weight' in floor_p.inputs:
    floor_p.inputs['Coat Weight'].default_value = 0.18
if 'Coat Roughness' in floor_p.inputs:
    floor_p.inputs['Coat Roughness'].default_value = 0.20

# Vertical navy studio gradient on the existing backdrop surface only.
backdrop = bpy.data.materials['Navy studio']
nodes = backdrop.node_tree.nodes
links = backdrop.node_tree.links
p = nodes.get('Principled BSDF')
tex = nodes.new('ShaderNodeTexCoord')
tex.name = 'Stage03 | backdrop coordinates'
sep = nodes.new('ShaderNodeSeparateXYZ')
sep.name = 'Stage03 | vertical backdrop gradient'
ramp = nodes.new('ShaderNodeValToRGB')
ramp.name = 'Stage03 | deep navy gradient'
ramp.color_ramp.elements[0].position = 0.0
ramp.color_ramp.elements[0].color = (0.003, 0.007, 0.018, 1.0)
ramp.color_ramp.elements[1].position = 1.0
ramp.color_ramp.elements[1].color = (0.018, 0.043, 0.085, 1.0)
links.new(tex.outputs['Generated'], sep.inputs['Vector'])
links.new(sep.outputs['Z'], ramp.inputs['Fac'])
links.new(ramp.outputs['Color'], p.inputs['Base Color'])

# Tune existing studio lights; do not move the camera or model.
LIGHTS = {
    'Large soft key': {'energy': 1050.0, 'color': (0.82, 0.88, 1.0), 'size': 4.2},
    'Blue right rim': {'energy': 560.0, 'color': (0.16, 0.36, 0.88), 'size': 3.1},
    'Front fill panel': {'energy': 270.0, 'color': (0.56, 0.70, 0.92), 'size': 3.0},
    'Top softbox': {'energy': 460.0, 'color': (0.72, 0.82, 1.0), 'size': 3.4},
}
for name, values in LIGHTS.items():
    obj = bpy.data.objects.get(name)
    if not obj or obj.type != 'LIGHT':
        raise RuntimeError(f'Missing expected studio light: {name}')
    obj.data.energy = values['energy']
    obj.data.color = values['color']
    obj.data.size = values['size']

# Dark navy world fill and AgX; preserve existing world and environment geometry.
world = scene.world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.010, 0.019, 0.043, 1.0)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.22
scene.view_settings.view_transform = 'AgX'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.compression = 20
scene.render.filepath = OUT_PREVIEW
scene.render.film_transparent = False

# Assert the stage changed no mesh/curve geometry, object transforms, or camera.
if geometry_snapshot() != geometry_baseline:
    raise RuntimeError('Geometry or object transforms changed during materials/lighting pass')
if camera_baseline != (
    scene.camera.name,
    tuple(round(v, 7) for v in scene.camera.location),
    tuple(round(v, 7) for v in scene.camera.rotation_euler),
    round(scene.camera.data.lens, 7),
):
    raise RuntimeError('Camera changed during materials/lighting pass')
scene['stage03_status'] = 'Materials and lighting refinement only; geometry and camera unchanged; awaiting QC'
scene['stage03_preview_resolution'] = '1280 x 720'

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.render.render(write_still=True)
print('STAGE03_OK', OUT_BLEND, OUT_PREVIEW, 'geometry_objects', len(geometry_baseline), 'camera_unchanged', True, 'preview', scene.render.resolution_x, scene.render.resolution_y)
