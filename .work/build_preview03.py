import bpy
import math
from mathutils import Vector

OUT_BLEND = r"E:\shop\istock\AI_Server_Rack_001_PREVIEW_03.blend"
OUT_PNG = r"E:\shop\istock\AI_Server_Rack_001_PREVIEW_03.png"

# Clear the source scene and rebuild a blueprint-driven, fully assembled rack.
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
    'CABINET_FRAME', 'FRONT_GLASS_DOOR', 'REAR_PANEL', 'SIDE_VENTILATION',
    'TOP_VENTILATION', 'COMPUTE_SERVERS', 'STORAGE_SERVERS', 'GPU_SERVERS',
    'NETWORK_SWITCHES', 'ETHERNET_CABLES', 'COOLING_FANS', 'ADJUSTABLE_FEET',
    'MATERIALS', 'LIGHTING', 'CAMERA', 'ENVIRONMENT'
]
COLL = {}
for name in COLLECTIONS:
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    COLL[name] = c

def link_obj(obj, collection):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    COLL[collection].objects.link(obj)
    return obj

def make_mat(name, color, metallic=0.0, rough=0.4, emission=None, strength=0.0, transmission=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    p.inputs['Transmission Weight'].default_value = transmission
    p.inputs['Alpha'].default_value = alpha
    if emission:
        p.inputs['Emission Color'].default_value = (*emission, 1)
        p.inputs['Emission Strength'].default_value = strength
    if alpha < 0.99:
        try:
            m.surface_render_method = 'DITHERED'
        except Exception:
            pass
    m['scene_collection'] = 'MATERIALS'
    return m

GRAPHITE = make_mat('Graphite | powder coat', (0.027, 0.035, 0.048), 0.72, 0.29)
DARK = make_mat('Black | recessed hardware', (0.008, 0.012, 0.019), 0.25, 0.42)
ALU = make_mat('Brushed aluminum', (0.24, 0.29, 0.34), 0.88, 0.24)
FACE = make_mat('Server face | satin graphite', (0.045, 0.054, 0.064), 0.62, 0.31)
MESH_MAT = make_mat('Vent mesh | dark steel', (0.075, 0.095, 0.11), 0.82, 0.35)
RUBBER = make_mat('Rubber', (0.012, 0.016, 0.02), 0.0, 0.82)
CABLE = make_mat('Blue cable jacket', (0.012, 0.10, 0.62), 0.04, 0.29)
CYAN = make_mat('Cyan status LED', (0.015, 0.55, 0.95), 0.1, 0.22, (0.02, 0.55, 1.0), 2.2)
BLUE = make_mat('Blue status LED', (0.02, 0.12, 0.8), 0.1, 0.24, (0.015, 0.12, 1.0), 1.8)
GREEN = make_mat('Green activity LED', (0.03, 0.65, 0.18), 0.05, 0.2, (0.02, 0.5, 0.1), 1.4)
GLASS = make_mat('Smoked tempered glass', (0.018, 0.035, 0.055), 0.18, 0.13, transmission=0.82, alpha=0.38)
NAVY = make_mat('Navy studio', (0.008, 0.016, 0.035), 0.08, 0.65)
FLOOR = make_mat('Reflective navy floor', (0.012, 0.022, 0.04), 0.42, 0.22)


def box(name, loc, dims, mat, collection, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new('Machined edge radius', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        mod = o.modifiers.new('Weighted corner normals', 'WEIGHTED_NORMAL')
    return link_obj(o, collection)


def cylinder(name, loc, radius, depth, mat, collection, axis='Z', vertices=32, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    if axis == 'X':
        o.rotation_euler[1] = math.pi / 2
    elif axis == 'Y':
        o.rotation_euler[0] = math.pi / 2
    if mat:
        o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new('Edge bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        o.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return link_obj(o, collection)


def curve_line(name, points, mat, collection, radius=0.002, cyclic=False, smooth=False):
    cu = bpy.data.curves.new(name + ' | path', 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = 16
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER' if smooth else 'POLY')
    sp.bezier_points.add(len(points) - 1) if smooth else sp.points.add(len(points) - 1)
    if smooth:
        for p, co in zip(sp.bezier_points, points):
            p.co = co
            p.handle_left_type = 'AUTO'
            p.handle_right_type = 'AUTO'
    else:
        for p, co in zip(sp.points, points):
            p.co = (*co, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu)
    COLL[collection].objects.link(ob)
    if mat:
        cu.materials.append(mat)
    return ob


def mesh_obj(name, verts, faces, mat, collection):
    me = bpy.data.meshes.new(name + ' | mesh')
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    COLL[collection].objects.link(ob)
    return ob

# Main 2.0 m × 0.8 m × 1.2 m cabinet. Front is -Y, right side is +X.
# Bottom feet set z=0; top cap reaches z=2.0 exactly.
for x in (-0.375, 0.375):
    for y in (-0.565, 0.565):
        box(f'Frame post | X{x:+.3f} Y{y:+.3f}', (x, y, 1.0), (0.05, 0.05, 1.88), GRAPHITE, 'CABINET_FRAME', 0.006)
for z in (0.075, 1.925):
    box(f'Front structural crossmember | Z{z:.3f}', (0, -0.565, z), (0.75, 0.05, 0.055), GRAPHITE, 'CABINET_FRAME', 0.005)
    box(f'Rear structural crossmember | Z{z:.3f}', (0, 0.565, z), (0.75, 0.05, 0.055), GRAPHITE, 'CABINET_FRAME', 0.005)
    for x in (-0.375, 0.375):
        box(f'Side crossmember | X{x:+.3f} Z{z:.3f}', (x, 0, z), (0.05, 1.13, 0.055), GRAPHITE, 'CABINET_FRAME', 0.005)

# 19-inch rails, 42U hole pattern and braces.
U = 0.04445
U_BOTTOM = 0.075
for x in (-0.2413, 0.2413):
    box(f'19-inch mounting rail | X{x:+.4f}', (x, -0.505, 1.005), (0.022, 0.025, 1.867), ALU, 'CABINET_FRAME', 0.002)
    for u in range(42):
        z = U_BOTTOM + (u + 0.5) * U
        for dz in (-0.010, 0.010):
            cylinder(f'Rail captive screw | {x:+.3f} U{u+1:02d}', (x, -0.521, z + dz), 0.0025, 0.003, DARK, 'CABINET_FRAME', 'Y', 12)
# Top/bottom depth braces and corner plates.
for z in (0.10, 1.90):
    for y in (-0.53, 0.53):
        box(f'Depth brace | Z{z:.2f} Y{y:+.2f}', (0, y, z), (0.70, 0.025, 0.025), ALU, 'CABINET_FRAME', 0.003)

# Solid side panel split around a real ventilated window, preserving structural margins.
for z, h in ((0.105, 0.20), (1.79, 0.21)):
    box(f'Right side solid panel | Z{z:.2f}', (0.392, 0, z), (0.016, 1.08, h), GRAPHITE, 'SIDE_VENTILATION', 0.004)
for y in (-0.49, 0.49):
    box(f'Right side panel margin | Y{y:+.2f}', (0.392, y, 0.99), (0.016, 0.12, 1.58), GRAPHITE, 'SIDE_VENTILATION', 0.004)
# Inner recessed vent frame on right side.
for y in (-0.36, 0.36):
    box(f'Side vent vertical frame | Y{y:+.2f}', (0.382, y, 1.0), (0.025, 0.025, 1.34), ALU, 'SIDE_VENTILATION', 0.003)
for z in (0.33, 1.67):
    box(f'Side vent horizontal frame | Z{z:.2f}', (0.382, 0, z), (0.025, 0.72, 0.025), ALU, 'SIDE_VENTILATION', 0.003)

# Three circular cooling assemblies with eight physical swept blades each.
def make_blade(name, x, cy, cz, angle, radius=0.135):
    # Curved tapered blade surface in YZ, extruded across X.
    yz = []
    for j in range(5):
        t = j / 4
        r = 0.030 + t * (radius - 0.030)
        a = angle + 0.24 * t
        yz.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    for j in reversed(range(5)):
        t = j / 4
        r = 0.030 + t * (radius - 0.030)
        a = angle + 0.43 + 0.24 * t
        yz.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    verts = [(x - 0.004, y, z) for y, z in yz] + [(x + 0.004, y, z) for y, z in yz]
    n = len(yz)
    faces = [tuple(range(n)), tuple(range(n, 2*n))]
    for i in range(n):
        k = (i + 1) % n
        faces.append((i, k, n+k, n+i))
    ob = mesh_obj(name, verts, faces, ALU, 'COOLING_FANS')
    bevel = ob.modifiers.new('Fan blade edge', 'BEVEL')
    bevel.width = 0.0015
    bevel.segments = 2
    ob.modifiers.new('Fan blade normals', 'WEIGHTED_NORMAL')
    return ob

fan_zs = (0.55, 1.00, 1.45)
for idx, cz in enumerate(fan_zs, 1):
    cy = 0.0
    cylinder(f'Fan {idx:02d} | outer shroud', (0.325, cy, cz), 0.178, 0.028, DARK, 'COOLING_FANS', 'X', 64, 0.004)
    cylinder(f'Fan {idx:02d} | aluminum ring', (0.344, cy, cz), 0.158, 0.010, ALU, 'COOLING_FANS', 'X', 64, 0.002)
    cylinder(f'Fan {idx:02d} | dark rotor cavity', (0.352, cy, cz), 0.148, 0.012, DARK, 'COOLING_FANS', 'X', 64)
    for blade in range(8):
        make_blade(f'Fan {idx:02d} | Blade {blade+1:02d} of 8', 0.363, cy, cz, blade * math.tau / 8)
    cylinder(f'Fan {idx:02d} | central hub', (0.374, cy, cz), 0.038, 0.026, GRAPHITE, 'COOLING_FANS', 'X', 48, 0.003)
    cylinder(f'Fan {idx:02d} | hub cap', (0.390, cy, cz), 0.021, 0.008, ALU, 'COOLING_FANS', 'X', 32, 0.002)
    for k in range(4):
        a = k * math.pi / 2
        cylinder(f'Fan {idx:02d} | shroud fastener {k+1}', (0.390, 0.154*math.cos(a), cz+0.154*math.sin(a)), 0.004, 0.008, ALU, 'COOLING_FANS', 'X', 12)

# Hexagonal protective side mesh: one curve object with many closed hex cells.
hex_splines = []
r = 0.032
row_step = r * 1.5
col_step = math.sqrt(3) * r
for row, z in enumerate([0.36 + i * row_step for i in range(31)]):
    offset = (col_step * 0.5) if row % 2 else 0.0
    for col in range(-6, 7):
        y = col * col_step + offset
        if not (-0.35 <= y <= 0.35):
            continue
        if z > 1.64:
            continue
        pts = []
        for k in range(6):
            a = math.pi / 6 + k * math.pi / 3
            pts.append((0.396, y + r * math.cos(a), z + r * math.sin(a), 1))
        pts.append(pts[0])
        hex_splines.append(pts)
mesh_curve = bpy.data.curves.new('Side hex perforation mesh | lattice', 'CURVE')
mesh_curve.dimensions = '3D'
mesh_curve.bevel_depth = 0.00125
mesh_curve.bevel_resolution = 1
mesh_curve.resolution_u = 1
for pts in hex_splines:
    sp = mesh_curve.splines.new('POLY')
    sp.points.add(len(pts)-1)
    for p, co in zip(sp.points, pts):
        p.co = co
mesh_curve.materials.append(MESH_MAT)
mesh_obj_lattice = bpy.data.objects.new('Hexagonal perforated fan guard | 3 fan bays', mesh_curve)
COLL['SIDE_VENTILATION'].objects.link(mesh_obj_lattice)

# Front and rear panels, service rails, and top ventilation.
box('Left side closed service panel', (-0.392, 0, 1.0), (0.016, 1.08, 1.82), GRAPHITE, 'CABINET_FRAME', 0.004)
box('Rear access panel | graphite', (0, 0.588, 1.0), (0.72, 0.012, 1.82), GRAPHITE, 'REAR_PANEL', 0.006)
for z in (0.32, 0.52, 1.48, 1.68):
    box(f'Rear perforated vent section | Z{z:.2f}', (0, 0.592, z), (0.56, 0.006, 0.10), DARK, 'REAR_PANEL', 0.002)
    for i in range(25):
        x = -0.26 + i * 0.0217
        box(f'Rear vent slot | {z:.2f} / {i:02d}', (x, 0.595, z), (0.012, 0.002, 0.060), MESH_MAT, 'REAR_PANEL', 0.001)
# Rear vertical cable management bars and tie points.
for x in (-0.30, 0.30):
    box(f'Rear cable manager | X{x:+.2f}', (x, 0.575, 1.0), (0.035, 0.035, 1.55), DARK, 'REAR_PANEL', 0.004)
    for z in [0.25 + i * 0.12 for i in range(13)]:
        box(f'Rear cable tie slot | {x:+.2f} / {z:.2f}', (x, 0.553, z), (0.024, 0.006, 0.012), ALU, 'REAR_PANEL', 0.001)
# Top plate with distinct recessed top cooling slot array.
box('Top panel | 800 by 1200 footprint', (0, 0, 1.963), (0.80, 1.20, 0.055), GRAPHITE, 'TOP_VENTILATION', 0.006)
box('Top recessed vent frame', (0, 0, 1.994), (0.50, 0.78, 0.008), DARK, 'TOP_VENTILATION', 0.003)
for i in range(17):
    y = -0.36 + i * 0.045
    box(f'Top vent slot | {i+1:02d}', (0, y, 1.998), (0.42, 0.008, 0.004), MESH_MAT, 'TOP_VENTILATION', 0.001)

# Bottom support tray and feet. Feet are all positioned on the z=0 plane.
box('Bottom support plinth', (0, 0, 0.075), (0.76, 1.14, 0.075), GRAPHITE, 'CABINET_FRAME', 0.006)
for x in (-0.34, 0.34):
    for y in (-0.50, 0.50):
        cylinder(f'Adjustable leveling foot | {x:+.2f} {y:+.2f}', (x, y, 0.020), 0.045, 0.040, RUBBER, 'ADJUSTABLE_FEET', 'Z', 32, 0.005)
        cylinder(f'Foot threaded stem | {x:+.2f} {y:+.2f}', (x, y, 0.050), 0.018, 0.030, ALU, 'ADJUSTABLE_FEET', 'Z', 24, 0.002)

# Every module occupies its specified four-U range; chassis extend toward the rear.
MODULES = [
    ('Compute Server 01', 1, 4, 'compute'),
    ('Compute Server 02', 5, 4, 'compute'),
    ('Storage Server 01', 9, 4, 'storage'),
    ('Compute Server 03', 13, 4, 'compute'),
    ('Network Switch 01', 17, 4, 'switch'),
    ('Network Switch 02', 21, 4, 'switch'),
    ('Storage Server 02', 25, 4, 'storage'),
    ('GPU Server 01', 29, 4, 'gpu'),
    ('GPU Server 02', 33, 4, 'gpu'),
]
MODULE_COLL = {'compute':'COMPUTE_SERVERS', 'storage':'STORAGE_SERVERS', 'switch':'NETWORK_SWITCHES', 'gpu':'GPU_SERVERS'}
SWITCH_PORTS = []

def add_drive(name, x, z, w, h, y=-0.555):
    box(name + ' | tray', (x, y, z), (w, 0.018, h), ALU, 'STORAGE_SERVERS' if name.startswith('Storage') else 'COMPUTE_SERVERS', 0.002)
    box(name + ' | dark face', (x, y-0.011, z), (w-0.006, 0.004, h-0.006), DARK, 'STORAGE_SERVERS' if name.startswith('Storage') else 'COMPUTE_SERVERS', 0.001)
    box(name + ' | release tab', (x, y-0.014, z-h*0.25), (w*0.45, 0.004, 0.004), ALU, 'STORAGE_SERVERS' if name.startswith('Storage') else 'COMPUTE_SERVERS', 0.001)

for title, u_start, u_height, kind in MODULES:
    coll_name = MODULE_COLL[kind]
    z0 = U_BOTTOM + (u_start - 1) * U
    h = u_height * U
    cz = z0 + h * 0.5
    front_y = -0.525
    back_y = 0.335
    cy = (front_y + back_y) * 0.5
    chassis = box(title + ' | full-depth chassis', (0, cy, cz), (0.478, back_y-front_y, h-0.006), GRAPHITE, coll_name, 0.004)
    chassis['u_start'] = u_start
    chassis['u_height'] = u_height
    chassis['module_type'] = kind
    box(title + ' | metal faceplate', (0, -0.536, cz), (0.478, 0.014, h-0.008), FACE, coll_name, 0.003)
    for x in (-0.247, 0.247):
        box(title + ' | mounting ear', (x, -0.527, cz), (0.025, 0.034, h*0.86), ALU, coll_name, 0.002)
        for zoff in (-h*0.28, 0, h*0.28):
            cylinder(title + ' | captive mount screw', (x, -0.547, cz+zoff), 0.0035, 0.004, DARK, coll_name, 'Y', 12)
    # Side-wall seams and recessed rear connector plate.
    for x in (-0.232, 0.232):
        box(title + ' | side wall seam', (x, -0.06, cz), (0.006, 0.80, h-0.018), ALU, coll_name, 0.001)
    box(title + ' | rear I/O plate', (0, 0.340, cz), (0.40, 0.010, h-0.020), DARK, coll_name, 0.002)
    # Front lower control lamps on every module.
    for j, mat in enumerate((CYAN, BLUE, GREEN)):
        cylinder(title + f' | status LED {j+1}', (0.205 + j*0.012, -0.548, cz-h*0.29), 0.0036, 0.003, mat, coll_name, 'Y', 16)

    if kind == 'compute':
        # Intake slots across right-hand area and three independent drive bays.
        for k in range(3):
            add_drive(title + f' | drive bay {k+1}', -0.145 + k*0.070, cz+h*0.13, 0.058, h*0.40)
        for row in range(5):
            for col in range(8):
                box(title + f' | intake perforation {row:02d}-{col:02d}', (0.07 + col*0.015, -0.548, cz-h*0.26+row*h*0.115), (0.008, 0.003, 0.003), MESH_MAT, coll_name, 0.0005)
    elif kind == 'storage':
        # Twelve separated drive trays per storage chassis.
        for row in range(2):
            for col in range(6):
                xx = -0.185 + col*0.074
                zz = cz + (row-0.5)*h*0.48
                box(title + f' | individual drive tray {row*6+col+1:02d}', (xx, -0.548, zz), (0.066, 0.018, h*0.40), ALU, coll_name, 0.0015)
                box(title + f' | tray inset {row*6+col+1:02d}', (xx, -0.559, zz), (0.056, 0.004, h*0.32), DARK, coll_name, 0.001)
                box(title + f' | tray latch {row*6+col+1:02d}', (xx, -0.562, zz-h*0.12), (0.018, 0.003, 0.003), ALU, coll_name, 0.0005)
    elif kind == 'gpu':
        # Wide open intake with two recognizable front blower/fan details.
        for xx in (-0.115, 0.015):
            cylinder(title + ' | intake fan surround', (xx, -0.551, cz), h*0.31, 0.008, ALU, coll_name, 'Y', 40, 0.001)
            cylinder(title + ' | intake fan dark core', (xx, -0.556, cz), h*0.27, 0.006, DARK, coll_name, 'Y', 40)
            cylinder(title + ' | intake fan hub', (xx, -0.561, cz), h*0.075, 0.006, GRAPHITE, coll_name, 'Y', 24)
            for a in range(8):
                # Small radial intake ribs, physical mesh strips around the fan.
                ang = a * math.tau/8
                x1 = xx + math.cos(ang)*h*0.09
                z1 = cz + math.sin(ang)*h*0.09
                x2 = xx + math.cos(ang+0.18)*h*0.25
                z2 = cz + math.sin(ang+0.18)*h*0.25
                curve_line(title + f' | intake rib {a+1}', [(x1,-0.565,z1),(x2,-0.565,z2)], ALU, coll_name, 0.0015)
        box(title + ' | GPU intake divider', (0.15, -0.550, cz), (0.055, 0.008, h*0.70), DARK, coll_name, 0.001)
    elif kind == 'switch':
        # Six separately modeled RJ45 openings on each switch; all receive a cable.
        for port in range(6):
            xx = -0.175 + port*0.070
            zz = cz + h*0.16
            box(title + f' | RJ45 port {port+1:02d} bezel', (xx, -0.551, zz), (0.038, 0.009, 0.031), ALU, coll_name, 0.002)
            box(title + f' | RJ45 port {port+1:02d} cavity', (xx, -0.557, zz), (0.028, 0.004, 0.021), DARK, coll_name, 0.001)
            cylinder(title + f' | port {port+1:02d} activity', (xx+0.018, -0.560, zz+0.012), 0.0025, 0.002, GREEN, coll_name, 'Y', 12)
            SWITCH_PORTS.append((title, port+1, xx, zz))
        # One continuous switch ventilation bank plus two fan-like intake grilles.
        for row in range(4):
            for col in range(18):
                box(title + f' | vent slot {row:02d}-{col:02d}', (-0.20+col*0.012, -0.548, cz-h*0.25+row*h*0.10), (0.006, 0.003, 0.0025), MESH_MAT, coll_name, 0.0004)
        for xx in (-0.20, 0.20):
            box(title + ' | mounting ear grip', (xx, -0.548, cz), (0.018, 0.004, h*0.55), DARK, coll_name, 0.001)

# Six-U upper cooling/spacer section U37–U42 with a deep physical air plenum and grille.
spacer_z0 = U_BOTTOM + 36*U
spacer_h = 6*U
spacer_cz = spacer_z0 + spacer_h/2
box('U37-42 | cooling plenum chassis', (0, -0.095, spacer_cz), (0.478, 0.86, spacer_h-0.004), GRAPHITE, 'TOP_VENTILATION', 0.004)
box('U37-42 | front grille frame', (0, -0.538, spacer_cz), (0.478, 0.016, spacer_h-0.006), FACE, 'TOP_VENTILATION', 0.003)
for col in range(24):
    x = -0.21 + col*0.018
    box(f'U37-42 | cooling grille slot {col+1:02d}', (x, -0.548, spacer_cz), (0.007, 0.003, spacer_h*0.68), MESH_MAT, 'TOP_VENTILATION', 0.001)
for x in (-0.24, 0.24):
    box(f'U37-42 | mounting flange {x:+.2f}', (x, -0.53, spacer_cz), (0.025, 0.032, spacer_h*0.82), ALU, 'TOP_VENTILATION', 0.002)

# Physical 12-cable harness, six cables per switch, with connector bodies/strain reliefs.
# Cable paths remain inside the glazed front and gather at the right-side cable manager.
for i, (switch_name, port, sx, sz) in enumerate(SWITCH_PORTS, 1):
    # Port lead, orderly arc, then a visible gathered run toward the right manager.
    target_z = 0.61 + (i-1)*0.010
    points = [
        (sx, -0.570, sz),
        (sx, -0.535, sz-0.008),
        (sx+0.055, -0.465, sz-0.015),
        (0.265, -0.390, target_z+0.06),
        (0.315, -0.255, target_z),
        (0.315, 0.05, target_z),
    ]
    cable = curve_line(f'Ethernet cable {i:02d} | {switch_name} P{port:02d}', points, CABLE, 'ETHERNET_CABLES', 0.0055, smooth=True)
    cable['switch'] = switch_name
    cable['port'] = port
    cable['physical_diameter_m'] = 0.011
    box(f'RJ45 plug {i:02d} | shell', (sx, -0.572, sz), (0.027, 0.022, 0.020), ALU, 'ETHERNET_CABLES', 0.002)
    box(f'RJ45 plug {i:02d} | latch', (sx, -0.585, sz+0.010), (0.015, 0.005, 0.004), DARK, 'ETHERNET_CABLES', 0.001)
    box(f'RJ45 plug {i:02d} | blue boot', (sx, -0.586, sz), (0.016, 0.016, 0.014), CABLE, 'ETHERNET_CABLES', 0.002)
# Reusable-looking dark cable ties across the bundle at three heights.
for j, z in enumerate((0.635, 0.685, 0.735), 1):
    box(f'Cable bundle tie {j:02d}', (0.315, -0.20, z), (0.075, 0.018, 0.012), DARK, 'ETHERNET_CABLES', 0.004)
    box(f'Cable tie locking tab {j:02d}', (0.315, -0.211, z), (0.012, 0.006, 0.008), ALU, 'ETHERNET_CABLES', 0.001)
# Right side vertical cable-management channel, just inside the cabinet frame.
box('Right interior cable management channel', (0.345, 0.0, 0.95), (0.035, 0.16, 1.58), DARK, 'ETHERNET_CABLES', 0.004)
for z in [0.24 + i*0.12 for i in range(13)]:
    box(f'Right cable manager tie point | Z{z:.2f}', (0.326, -0.085, z), (0.006, 0.032, 0.012), ALU, 'ETHERNET_CABLES', 0.001)

# Front glass door with a real framed panel, hinges, handles, and lock.
# Low-transmission smoked glass remains transparent in Cycles to reveal hardware.
box('Front glass | smoked tempered pane', (0, -0.588, 1.0), (0.690, 0.008, 1.78), GLASS, 'FRONT_GLASS_DOOR', 0.003)
for x in (-0.375, 0.375):
    box(f'Front door perimeter stile | X{x:+.3f}', (x, -0.596, 1.0), (0.026, 0.026, 1.88), GRAPHITE, 'FRONT_GLASS_DOOR', 0.004)
for z in (0.06, 1.94):
    box(f'Front door perimeter rail | Z{z:.2f}', (0, -0.596, z), (0.75, 0.026, 0.028), GRAPHITE, 'FRONT_GLASS_DOOR', 0.004)
# Aluminum glass bead rails and vertical pull handles.
for x in (-0.345, 0.345):
    box(f'Glass retaining bead | X{x:+.3f}', (x, -0.594, 1.0), (0.008, 0.012, 1.70), ALU, 'FRONT_GLASS_DOOR', 0.0015)
box('Front door vertical pull handle', (0.322, -0.585, 1.03), (0.018, 0.025, 0.31), ALU, 'FRONT_GLASS_DOOR', 0.006)
box('Front door lock cylinder housing', (0.322, -0.588, 0.82), (0.028, 0.012, 0.045), DARK, 'FRONT_GLASS_DOOR', 0.004)
cylinder('Front door key barrel', (0.322, -0.592, 0.82), 0.008, 0.006, ALU, 'FRONT_GLASS_DOOR', 'Y', 24)
for z in (0.28, 0.74, 1.26, 1.72):
    box(f'Front door hinge leaf | Z{z:.2f}', (-0.377, -0.582, z), (0.014, 0.035, 0.095), ALU, 'FRONT_GLASS_DOOR', 0.002)
    cylinder(f'Front door hinge pin | Z{z:.2f}', (-0.386, -0.582, z), 0.006, 0.11, DARK, 'FRONT_GLASS_DOOR', 'Z', 20)
for door_part in COLL['FRONT_GLASS_DOOR'].objects:
    door_part.location.y += 0.010

# A second rear door seam and handles; assembled behind the main rear panel.
box('Rear access door pull', (0.31, 0.582, 1.0), (0.022, 0.018, 0.28), ALU, 'REAR_PANEL', 0.004)
box('Rear door lock', (0.31, 0.584, 0.80), (0.028, 0.010, 0.045), DARK, 'REAR_PANEL', 0.003)

# Studio environment and blue accent strips.
box('Reflective studio floor', (0, 0, -0.026), (200, 200, 0.04), FLOOR, 'ENVIRONMENT', 0.0)
# Curved dark backdrop wall behind the product.
box('Navy studio backdrop', (0, 3.0, 4.0), (18, 0.08, 8), NAVY, 'ENVIRONMENT', 0.0)
for z in (0.05, 0.08):
    box(f'Blue floor accent strip | Z{z:.2f}', (0, -0.80, z), (2.4, 0.012, 0.004), CYAN, 'ENVIRONMENT', 0.001)

# Camera and controlled studio lighting.
def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def area(name, loc, target, power, color, size, shape='DISK'):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.color = color
    data.shape = shape
    data.size = size
    ob = bpy.data.objects.new(name, data)
    COLL['LIGHTING'].objects.link(ob)
    ob.location = loc
    aim(ob, target)
    return ob

area('Large soft key', (-3.0, -4.0, 4.0), (0, 0, 1), 950, (0.78, 0.86, 1.0), 4.0)
area('Blue right rim', (2.3, 1.4, 2.8), (0, 0, 1.0), 780, (0.18, 0.42, 1.0), 3.0)
area('Front fill panel', (2.6, -3.0, 1.6), (0, 0, 1), 380, (0.5, 0.72, 1.0), 2.8)
area('Top softbox', (-0.8, 0.1, 4.2), (0, 0, 1), 650, (0.72, 0.82, 1.0), 3.0)
cam_data = bpy.data.cameras.new('Preview 03 | front-right three-quarter')
cam = bpy.data.objects.new('Preview 03 | front-right three-quarter', cam_data)
COLL['CAMERA'].objects.link(cam)
cam.location = (2.65, -4.95, 2.22)
aim(cam, (0, 0, 1.0))
cam_data.lens = 43
scene.camera = cam

world = bpy.data.worlds.new('Dark navy studio world') if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.012, 0.022, 0.05, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.24

# Render exactly one QC preview. No 4K settings or final exports are created.
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.filepath = OUT_PNG
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.render.image_settings.compression = 20

# Metadata and explicit structural checks before saving/rendering.
scene['blueprint_dimensions_m'] = '2.0 H x 0.8 W x 1.2 D'
scene['rack_units'] = 42
scene['equipment_layout'] = 'U01-04 Compute 01; U05-08 Compute 02; U09-12 Storage 01; U13-16 Compute 03; U17-20 Switch 01; U21-24 Switch 02; U25-28 Storage 02; U29-32 GPU 01; U33-36 GPU 02; U37-42 Cooling/Spacer'
scene['preview_status'] = 'Preview 03 only; waiting for human QC approval before final render'
assert len(SWITCH_PORTS) == 12
assert len([o for o in bpy.data.objects if o.name.startswith('Ethernet cable ')]) == 12
assert len([o for o in bpy.data.objects if '| Blade ' in o.name]) == 24
assert len([o for o in bpy.data.objects if o.name.endswith('| outer shroud')]) == 3
assert all(name in bpy.data.collections for name in COLLECTIONS)
assert len(MODULES) == 9 and sum(m[2] for m in MODULES) + 6 == 42

# Make project open in camera view and save the complete scene.
for screen in bpy.data.screens:
    for area_ui in screen.areas:
        if area_ui.type == 'VIEW_3D':
            area_ui.spaces.active.region_3d.view_perspective = 'CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.render.render(write_still=True)
print('PREVIEW03_OK', OUT_BLEND, OUT_PNG, 'objects', len(bpy.data.objects), 'cables', 12, 'fan_blades', 24, 'collections', len(COLLECTIONS))
