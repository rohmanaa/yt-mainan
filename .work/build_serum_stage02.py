import bpy
import math
import bmesh
from mathutils import Vector

OUT_DIR = r"E:\shop\istock\Premium Clinical Serum Bottle"
BLEND_OUT = OUT_DIR + r"\A01_Serum_Bottle.blend"
PREVIEW_OUT = OUT_DIR + r"\A01_Serum_Bottle_STAGE02_PREVIEW.png"

# Clear only the new project scene; leave the supplied blueprint file untouched.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for coll in list(bpy.data.collections):
    if coll.name != bpy.context.scene.collection.name:
        bpy.data.collections.remove(coll)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials):
    for item in list(datablocks):
        if item.users == 0:
            datablocks.remove(item)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

COLLECTIONS = [
    'A01_GLASS_BOTTLE', 'B01_PIPETTE', 'C01_NECK_THREADS', 'D01_METAL_COLLAR',
    'E01_DROPPER_BULB', 'LABEL', 'STUDIO', 'LIGHTING', 'CAMERA'
]
COLL = {}
for name in COLLECTIONS:
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    COLL[name] = c


def relink(obj, collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    COLL[collection].objects.link(obj)
    return obj


def material(name, color, metallic=0.0, roughness=0.4, transmission=0.0, ior=1.45, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1.0)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = roughness
    p.inputs['Transmission Weight'].default_value = transmission
    p.inputs['IOR'].default_value = ior
    p.inputs['Alpha'].default_value = alpha
    return m

GLASS = material('A01 | clear cosmetic glass', (0.72, 0.83, 0.90), 0.0, 0.075, 0.96, 1.46)
PIPETTE_GLASS = material('B01 | pipette glass', (0.82, 0.90, 0.94), 0.0, 0.06, 0.96, 1.46)
METAL = material('D01 | brushed silver collar', (0.62, 0.68, 0.73), 0.84, 0.28)
RUBBER = material('E01 | soft white rubber bulb', (0.86, 0.88, 0.90), 0.0, 0.56)
LABEL_MAT = material('Label | matte white paper', (0.92, 0.93, 0.92), 0.0, 0.82)
INK = material('Label | charcoal ink', (0.055, 0.070, 0.082), 0.12, 0.48)
GROUND = material('Neutral studio | soft grey', (0.31, 0.34, 0.37), 0.0, 0.6)


def lathe(name, profile, mat, collection, segments=96, bevel=0.0):
    verts = []
    faces = []
    for radius, z in profile:
        for j in range(segments):
            a = math.tau * j / segments
            verts.append((radius * math.cos(a), radius * math.sin(a), z))
    for ring in range(len(profile)):
        nxt = (ring + 1) % len(profile)
        for j in range(segments):
            k = (j + 1) % segments
            faces.append((ring*segments+j, ring*segments+k, nxt*segments+k, nxt*segments+j))
    mesh = bpy.data.meshes.new(name + ' | revolved mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    COLL[collection].objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    if bevel:
        mod = obj.modifiers.new('Soft manufactured edge', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return obj


def make_cylinder(name, radius, depth, z, mat, collection, verts=96, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=(0, 0, z))
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new('Clean rolled edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return relink(obj, collection)


def make_curve(name, coords, mat, collection, radius=0.0003, cyclic=False, kind='POLY'):
    data = bpy.data.curves.new(name + ' | curve', 'CURVE')
    data.dimensions = '3D'
    data.resolution_u = 20
    data.bevel_depth = radius
    data.bevel_resolution = 3
    spline = data.splines.new(kind)
    if kind == 'BEZIER':
        spline.bezier_points.add(len(coords)-1)
        for p, co in zip(spline.bezier_points, coords):
            p.co = co
            p.handle_left_type = 'AUTO'
            p.handle_right_type = 'AUTO'
    else:
        spline.points.add(len(coords)-1)
        for p, co in zip(spline.points, coords):
            p.co = (*co, 1.0)
    spline.use_cyclic_u = cyclic
    if mat:
        data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    COLL[collection].objects.link(obj)
    return obj

# A01: true hollow glass wall with a closed, thick base and rounded shoulder.
# Outer body reaches radius 21 mm; base z=0 and top of neck lip z=83 mm.
bottle_profile = [
    (0.0002, 0.0000), (0.0160, 0.0000), (0.0196, 0.0010), (0.0207, 0.0030),
    (0.0210, 0.0060), (0.0210, 0.0550), (0.0207, 0.0600), (0.0198, 0.0640),
    (0.0172, 0.0680), (0.0140, 0.0710), (0.0118, 0.0730), (0.0117, 0.0750),
    (0.0117, 0.0810), (0.0108, 0.0820), (0.0092, 0.0820),
    (0.0088, 0.0800), (0.0088, 0.0740), (0.0100, 0.0710),
    (0.0134, 0.0680), (0.0174, 0.0630), (0.0186, 0.0580),
    (0.0188, 0.0100), (0.0180, 0.0075), (0.0002, 0.0075),
]
bottle = lathe('A01 | hollow glass bottle body', bottle_profile, GLASS, 'A01_GLASS_BOTTLE', 128, 0.00025)
bottle['component'] = 'A01 Main glass bottle; 42 mm max diameter; 118 mm assembly height'
bottle['wall_thickness_m_nominal'] = 0.0022
bottle['bottom_thickness_m_nominal'] = 0.0065

# C01: separate neck insert, open internally, with an upper sealing ledge.
neck_profile = [
    (0.0100, 0.0715), (0.0114, 0.0715), (0.0117, 0.0730),
    (0.0117, 0.0840), (0.0110, 0.0850), (0.0090, 0.0850),
    (0.0087, 0.0835), (0.0087, 0.0730), (0.0090, 0.0715),
]
neck = lathe('C01 | threaded glass bottle neck', neck_profile, GLASS, 'C01_NECK_THREADS', 96, 0.00012)
neck['component'] = 'C01 Neck opening, sealing ledge, and thread support'

# Visible real helical thread ridge on the neck just below the metal collar.
thread_points = []
thread_start = 0.0732
thread_end = 0.0800
turns = 2.25
steps = 240
for i in range(steps + 1):
    t = i / steps
    angle = math.tau * turns * t
    z = thread_start + (thread_end - thread_start) * t
    thread_points.append((0.01175 * math.cos(angle), 0.01175 * math.sin(angle), z))
thread = make_curve('C01 | continuous external screw thread', thread_points, METAL, 'C01_NECK_THREADS', 0.00028)
thread['thread_turns'] = turns
thread['thread_pitch_m'] = (thread_end - thread_start) / turns

# Annular silver collar, hollow through the middle; shaped inner and outer lips.
collar_profile = [
    (0.0117, 0.0780), (0.0134, 0.0780), (0.0140, 0.0787), (0.0140, 0.0916),
    (0.0135, 0.0923), (0.0100, 0.0923), (0.0090, 0.0912), (0.0090, 0.0800),
    (0.0102, 0.0780),
]
collar = lathe('D01 | hollow brushed silver collar', collar_profile, METAL, 'D01_METAL_COLLAR', 128, 0.00020)
collar['component'] = 'D01 Silver dropper collar with open center'

# E01: soft tapered bulb with rounded crown, total assembly top at 118 mm.
bulb_profile = [
    (0.0005, 0.0905), (0.0045, 0.0905), (0.0063, 0.0920), (0.0075, 0.0950),
    (0.0085, 0.0990), (0.0090, 0.1040), (0.0090, 0.1085),
    (0.0084, 0.1125), (0.0068, 0.1158), (0.0042, 0.1175), (0.0005, 0.1180),
    (0.0005, 0.0905),
]
bulb = lathe('E01 | soft white tapered dropper bulb', bulb_profile, RUBBER, 'E01_DROPPER_BULB', 96, 0.00035)
bulb['component'] = 'E01 White rubber squeeze bulb, 27.5 mm high'

# B01: hollow pipette tube with a closed rounded tip; all centered on bottle axis.
pipette_profile = [
    (0.00025, 0.0480), (0.00065, 0.0481), (0.00105, 0.0490),
    (0.00130, 0.0505), (0.00135, 0.0530), (0.00135, 0.0960),
    (0.00118, 0.0970), (0.00080, 0.0970), (0.00072, 0.0955),
    (0.00072, 0.0530), (0.00055, 0.0500), (0.00025, 0.0480),
]
pipette = lathe('B01 | hollow glass pipette with rounded tip', pipette_profile, PIPETTE_GLASS, 'B01_PIPETTE', 64, 0.00008)
pipette['component'] = 'B01 Aligned glass pipette; rounded dropper tip'

# White label patch wrapped to the glass cylinder rather than a flat floating card.
label_radius = 0.02105
label_z0, label_z1 = 0.0275, 0.0580
half_angle = math.radians(43.0)
segments = 80
verts = []
faces = []
for z in (label_z0, label_z1):
    for i in range(segments + 1):
        a = -half_angle + (2 * half_angle) * i / segments
        verts.append((label_radius * math.sin(a), -label_radius * math.cos(a), z))
for i in range(segments):
    faces.append((i, i+1, segments+1+i+1, segments+1+i))
label_mesh = bpy.data.meshes.new('Curved label paper | mesh')
label_mesh.from_pydata(verts, [], faces)
label_mesh.materials.append(LABEL_MAT)
label_mesh.update()
label_obj = bpy.data.objects.new('Label | curved white paper wrap', label_mesh)
COLL['LABEL'].objects.link(label_obj)
solid = label_obj.modifiers.new('Paper edge thickness', 'SOLIDIFY')
solid.thickness = 0.00018
label_obj['component'] = 'Curved white label substrate, front 86 degrees'

# Convert text to mesh and wrap vertices to the same cylindrical surface.
def curved_text(name, body, size, z, radius=0.02115, extrude=0.00003):
    bpy.ops.object.text_add(location=(0, 0, z), rotation=(math.pi/2, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.data.body = body
    obj.data.size = size
    obj.data.align_x = 'CENTER'
    obj.data.align_y = 'CENTER'
    obj.data.extrude = extrude
    obj.data.bevel_depth = 0.000015
    obj.data.bevel_resolution = 1
    obj.data.materials.append(INK)
    relink(obj, 'LABEL')
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.object
    inv = obj.matrix_world.inverted()
    for v in obj.data.vertices:
        world = obj.matrix_world @ v.co
        x, zz = world.x, world.z
        if abs(x) < radius:
            yy = -math.sqrt(max(0.00000001, radius*radius - x*x)) - 0.00002
            v.co = inv @ Vector((x, yy, zz))
    obj['text_content'] = body
    return obj

curved_text('Label text | SERUM', 'SERUM', 0.0052, 0.0495)
curved_text('Label text | HYDRATING & REPAIRING', 'HYDRATING & REPAIRING', 0.00165, 0.0415)
curved_text('Label text | 30 mL', '30 mL', 0.0023, 0.0337)

# Neutral studio environment for blockout/geometry QC; no final commercial lighting.
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0))
floor = bpy.context.object
floor.name = 'Neutral studio floor'
floor.scale = (0.8, 0.8, 0.8)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
floor.data.materials.append(GROUND)
relink(floor, 'STUDIO')

world = bpy.data.worlds.new('Stage02 neutral grey world')
scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.24, 0.27, 0.30, 1.0)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, target, energy, color, size):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.color = color
    data.shape = 'DISK'
    data.size = size
    obj = bpy.data.objects.new(name, data)
    COLL['LIGHTING'].objects.link(obj)
    obj.location = loc
    aim(obj, target)
    return obj

area('Neutral key | front left', (-0.20, -0.25, 0.22), (0, 0, 0.055), 35, (0.88, 0.92, 1.0), 0.18)
area('Neutral fill | front right', (0.20, -0.18, 0.13), (0, 0, 0.060), 18, (1.0, 0.95, 0.88), 0.16)
area('Neutral rim | rear', (0.04, 0.16, 0.20), (0, 0, 0.060), 28, (0.86, 0.92, 1.0), 0.14)

cam_data = bpy.data.cameras.new('A01 | front three-quarter inspection camera')
cam = bpy.data.objects.new('A01 | front three-quarter inspection camera', cam_data)
COLL['CAMERA'].objects.link(cam)
cam.location = (0.145, -0.36, 0.105)
aim(cam, (0, 0, 0.060))
cam_data.lens = 50.0
scene.camera = cam

scene.render.engine = 'CYCLES'
scene.cycles.samples = 20
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.compression = 20
scene.render.filepath = PREVIEW_OUT
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene['project'] = 'A01 Premium Clinical Serum Bottle'
scene['stage'] = 'Stage 02 | blockout, modeling, detailing, and material base'
scene['conceptual_dimensions_mm'] = 'Height 118; maximum diameter 42'
scene['capacity'] = '30 mL'
scene['qc_status'] = 'Awaiting Stage 02 preview approval; no final lighting or 4K render'

# Save and render exactly one 960×540 Stage 02 preview.
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
bpy.ops.render.render(write_still=True)
print('SERUM_STAGE02_OK', BLEND_OUT, PREVIEW_OUT, 'collections', len(COLLECTIONS), 'objects', len(scene.objects))
