import bpy
import bmesh
import math
import os
from mathutils import Vector

PROJECT = r"E:\shop\IP001-Industrial-Electric-Motor"
BLENDER = os.path.join(PROJECT, "source")
EXPORT = os.path.join(PROJECT, "exports")
TEXTURES = os.path.join(PROJECT, "textures")
RENDERS = os.path.join(PROJECT, "renders")
for path in (BLENDER, EXPORT, TEXTURES, RENDERS,
             os.path.join(PROJECT, "04_blockout"),
             os.path.join(PROJECT, "05_primary_modeling"),
             os.path.join(PROJECT, "06_fine_detailing"),
             os.path.join(PROJECT, "07_retopology_uv_pbr"),
             os.path.join(PROJECT, "08_optimization_qc"),
             os.path.join(PROJECT, "09_presentation"),
             os.path.join(PROJECT, "10_marketplace_listing"),
             os.path.join(PROJECT, "reports"),
             os.path.join(PROJECT, "scripts")):
    os.makedirs(path, exist_ok=True)

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

def mat(name, base, metallic=0.0, rough=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*base, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    return m

def cube(name, location, scale, material, bevel=0.01, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new("Edge Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    obj.data.materials.append(material)
    if parent:
        obj.parent = parent
    return obj

def cylinder(name, location, radius, depth, material, rotation=(0, math.radians(90), 0),
             vertices=48, bevel=0.004, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                       location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    if bevel:
        mod = obj.modifiers.new("Edge Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    if parent:
        obj.parent = parent
    return obj

def torus(name, location, major, minor, material, rotation=(0, math.radians(90), 0),
          major_segments=32, minor_segments=10, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_segments=major_segments, minor_segments=minor_segments,
                                    location=location, major_radius=major, minor_radius=minor,
                                    rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    if parent:
        obj.parent = parent
    return obj

def apply_bevels():
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            for mod in list(obj.modifiers):
                if mod.type in ('BEVEL', 'WEIGHTED_NORMAL'):
                    bpy.context.view_layer.objects.active = obj
                    obj.select_set(True)
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                    obj.select_set(False)

def smart_uv():
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH':
            continue
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        if not obj.data.uv_layers:
            obj.data.uv_layers.new(name="UVMap")
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
        bpy.ops.object.mode_set(mode='OBJECT')
        obj.select_set(False)

def make_image(name, size, color):
    image = bpy.data.images.new(name, width=size, height=size)
    pixels = [channel for _ in range(size * size) for channel in color]
    image.pixels.foreach_set(pixels)
    image.pack()
    path = os.path.join(TEXTURES, name + ".png")
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    return image

def setup_render():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False
    scene.view_settings.look = 'AgX - Medium High Contrast'

def studio_camera(location, target=(0, 0, 0.15), lens=52):
    bpy.ops.object.camera_add(location=location)
    camera = bpy.context.object
    camera.name = "CAM_STUDIO"
    camera.data.lens = lens
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = camera
    return camera

def floor_and_lights():
    cube("STUDIO_FLOOR", (0, 0, -0.015), (3.0, 3.0, 0.025),
         mat("M_STUDIO_FLOOR", (0.035, 0.045, 0.055), 0.0, 0.28), 0.02)
    for i, (loc, energy, size) in enumerate([
        ((-1.5, -1.2, 2.2), 800, 1.2),
        ((1.5, -0.8, 1.6), 650, 1.0),
        ((0.0, 1.8, 2.0), 500, 1.0),
    ]):
        bpy.ops.object.light_add(type='AREA', location=loc)
        light = bpy.context.object
        light.name = "LIGHT_AREA_%02d" % i
        light.data.energy = energy
        light.data.shape = 'DISK'
        light.data.size = size
        direction = Vector((0, 0, 0.18)) - light.location
        light.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def camera_render(name, location, target=(0, 0, 0.18), lens=55, video=False):
    camera = bpy.context.scene.camera
    if camera is None:
        camera = studio_camera(location, target, lens)
    else:
        camera.location = location
        camera.data.lens = lens
        direction = Vector(target) - camera.location
        camera.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.render.filepath = os.path.join(RENDERS, name + ".png")
    if not video:
        bpy.ops.render.render(write_still=True)

clear_scene()

M_BLUE = mat("M_BLUE_PAINTED_CAST_METAL", (0.018, 0.19, 0.38), 0.72, 0.34)
M_DARK = mat("M_DARK_COATED_METAL", (0.018, 0.022, 0.027), 0.75, 0.42)
M_STEEL = mat("M_STAINLESS_STEEL", (0.46, 0.49, 0.51), 0.90, 0.22)
M_GALV = mat("M_GALVANIZED_STEEL", (0.38, 0.42, 0.43), 0.82, 0.30)
M_RUBBER = mat("M_BLACK_POLYMER", (0.018, 0.018, 0.020), 0.05, 0.72)
M_NAME = mat("M_NAMEPLATE", (0.56, 0.58, 0.57), 0.82, 0.24)

root = bpy.data.objects.new("IP001_MOTOR_ROOT", None)
bpy.context.scene.collection.objects.link(root)

# Housing and end shields
housing = cylinder("MOTOR_HOUSING", (-0.035, 0, 0.245), 0.130, 0.34, M_BLUE,
                   vertices=64, bevel=0.006, parent=root)
front = cylinder("FRONT_END_SHIELD", (0.195, 0, 0.245), 0.148, 0.055, M_BLUE,
                 vertices=64, bevel=0.008, parent=root)
rear = cylinder("REAR_END_SHIELD", (-0.265, 0, 0.245), 0.148, 0.055, M_BLUE,
                vertices=64, bevel=0.008, parent=root)

# Cooling fins: 20 longitudinal ribs around the housing
for i in range(20):
    angle = 2 * math.pi * i / 20
    y = math.cos(angle) * 0.133
    z = 0.245 + math.sin(angle) * 0.133
    fin = cube("COOLING_FIN_%02d" % (i + 1),
               (-0.035, y, z), (0.34, 0.012, 0.018),
               M_BLUE, bevel=0.002, parent=root)
    fin.rotation_euler.x = angle

# Shaft and shoulder
shaft = cylinder("ROTOR_SHAFT", (0.315, 0, 0.245), 0.028, 0.145, M_STEEL,
                 vertices=64, bevel=0.002, parent=root)
shoulder = cylinder("SHAFT_SHOULDER", (0.235, 0, 0.245), 0.047, 0.035, M_STEEL,
                    vertices=64, bevel=0.003, parent=root)
cap = cylinder("BEARING_CAP", (0.218, 0, 0.245), 0.061, 0.018, M_DARK,
               vertices=48, bevel=0.004, parent=root)
for i in range(6):
    angle = 2 * math.pi * i / 6
    y = math.cos(angle) * 0.047
    z = 0.245 + math.sin(angle) * 0.047
    cylinder("BEARING_BOLT_%02d" % (i + 1), (0.228, y, z), 0.004, 0.008, M_GALV,
             vertices=6, bevel=0.001, parent=root)

# Rear fan cowl and grille
rear_cowl = cylinder("FAN_COWL", (-0.305, 0, 0.245), 0.150, 0.028, M_DARK,
                     vertices=64, bevel=0.004, parent=root)
grille = cylinder("COOLING_FAN_GRILLE", (-0.322, 0, 0.245), 0.137, 0.006, M_DARK,
                  vertices=64, bevel=0.002, parent=root)
hub = cylinder("FAN_HUB", (-0.328, 0, 0.245), 0.022, 0.014, M_DARK,
               vertices=48, bevel=0.002, parent=root)
for i in range(12):
    angle = 2 * math.pi * i / 12
    y = math.cos(angle) * 0.086
    z = 0.245 + math.sin(angle) * 0.086
    cube("FAN_GRILLE_RIB_%02d" % (i + 1), (-0.329, y, z),
         (0.006, 0.006, 0.075), M_DARK, bevel=0.001, parent=root)

# Terminal box
box = cube("TERMINAL_BOX", (-0.05, 0.0, 0.455), (0.142, 0.130, 0.095),
           M_BLUE, bevel=0.012, parent=root)
lid = cube("TERMINAL_BOX_LID", (-0.05, 0.0, 0.505), (0.150, 0.138, 0.012),
          M_BLUE, bevel=0.004, parent=root)
gland = cylinder("TERMINAL_BOX_GLAND", (-0.125, 0.0, 0.450), 0.018, 0.025, M_RUBBER,
                 rotation=(0, math.radians(90), 0), vertices=32, bevel=0.002, parent=root)
for i, (x, y) in enumerate([(-0.112, -0.058), (0.012, -0.058),
                            (-0.112, 0.058), (0.012, 0.058)]):
    cylinder("TERMINAL_LID_SCREW_%02d" % (i + 1), (x, y, 0.513), 0.005, 0.008,
             M_GALV, vertices=6, bevel=0.001, parent=root)

# Nameplate: deliberately blank
plate = cube("NAMEPLATE_BLANK", (0.065, -0.133, 0.325), (0.090, 0.004, 0.055),
             M_NAME, bevel=0.001, parent=root)
for i, x in enumerate((0.031, 0.099)):
    cylinder("NAMEPLATE_SCREW_%02d" % (i + 1), (x, -0.137, 0.345),
             0.004, 0.006, M_GALV, vertices=6, bevel=0.001, parent=root)

# Lifting eye supported by the master visual
torus("LIFTING_EYE", (-0.100, 0.0, 0.568), 0.025, 0.006, M_DARK,
      rotation=(0, math.radians(90), 0), parent=root)
cube("LIFTING_EYE_BASE", (-0.100, 0.0, 0.542), (0.065, 0.045, 0.018),
     M_DARK, bevel=0.005, parent=root)

# Mounting feet
for i, x in enumerate((-0.145, 0.145)):
    for side in (-1, 1):
        cube("MOUNTING_FOOT_%02d" % (i * 2 + (1 if side < 0 else 2)),
             (x, side * 0.165, 0.075), (0.140, 0.075, 0.050),
             M_BLUE, bevel=0.012, parent=root)
        cylinder("MOUNTING_HOLE_%02d" % (i * 2 + (1 if side < 0 else 2)),
                 (x, side * 0.165, 0.102), 0.012, 0.006, M_DARK,
                 vertices=32, bevel=0.002, parent=root)

# Side and housing fasteners
for i in range(12):
    angle = 2 * math.pi * i / 12
    y = math.cos(angle) * 0.142
    z = 0.245 + math.sin(angle) * 0.142
    cylinder("HOUSING_FASTENER_%02d" % (i + 1), (0.220, y, z), 0.004, 0.008,
             M_GALV, vertices=6, bevel=0.001, parent=root)

# Save blockout and primary modeling versions
bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.length_unit = 'METERS'
bpy.context.scene.unit_settings.scale_length = 1.0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJECT, "04_blockout", "IP001_blockout.blend"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJECT, "05_primary_modeling", "IP001_primary.blend"))

# Fine detailing pass
for obj in bpy.context.scene.objects:
    if obj.type == 'MESH':
        obj.select_set(True)
bpy.context.view_layer.objects.active = bpy.context.scene.objects.get("MOTOR_HOUSING")
apply_bevels()

# Textures
make_image("IP001_BaseColor_Blue", 1024, (0.018, 0.19, 0.38, 1.0))
make_image("IP001_Normal", 1024, (0.5, 0.5, 1.0, 1.0))
make_image("IP001_Metallic", 1024, (0.72, 0.72, 0.72, 1.0))
make_image("IP001_Roughness", 1024, (0.34, 0.34, 0.34, 1.0))
make_image("IP001_AO", 1024, (0.78, 0.78, 0.78, 1.0))

smart_uv()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJECT, "06_fine_detailing", "IP001_fine_detail.blend"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLENDER, "IP001_motor_final.blend"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJECT, "07_retopology_uv_pbr", "IP001_uv_pbr.blend"))

# Export GLB
bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT, "IP001_Industrial_Electric_Motor.glb"),
                           export_format='GLB', export_apply=True,
                           export_yup=True, export_cameras=False, export_lights=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(EXPORT, "IP001_Industrial_Electric_Motor.fbx"),
                          use_selection=False, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                          add_leaf_bones=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLENDER, "IP001_motor_final.blend"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJECT, "09_presentation", "IP001_presentation.blend"))

# Geometry report
mesh_objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
verts = sum(len(o.data.vertices) for o in mesh_objects)
faces = sum(len(o.data.polygons) for o in mesh_objects)
tris = sum(len(p.vertices) - 2 for o in mesh_objects for p in o.data.polygons)
report_path = os.path.join(PROJECT, "reports", "IP001_geometry_report.txt")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("Asset: IP001 Industrial Electric Motor\n")
    f.write("Units: meters\n")
    f.write("Up axis: Z\n")
    f.write("Shaft axis: local +X\n")
    f.write("Root origin: %s\n" % root.location)
    f.write("Mesh objects: %d\n" % len(mesh_objects))
    f.write("Vertices: %d\n" % verts)
    f.write("Faces: %d\n" % faces)
    f.write("Triangles: %d\n" % tris)
    f.write("UV maps: %d mesh objects with UVs\n" % sum(1 for o in mesh_objects if o.data.uv_layers))
    f.write("GLB: %s\n" % os.path.exists(os.path.join(EXPORT, "IP001_Industrial_Electric_Motor.glb")))
    f.write("FBX: %s\n" % os.path.exists(os.path.join(EXPORT, "IP001_Industrial_Electric_Motor.fbx")))
print("IP001_BUILD_COMPLETE")
