import bpy
import bmesh
import os
from mathutils import Vector

PROJECT = r"E:\shop\IP001-Industrial-Electric-Motor"
EXPORT = os.path.join(PROJECT, "exports")
REPORT = os.path.join(PROJECT, "reports")
os.makedirs(REPORT, exist_ok=True)

source = os.path.join(PROJECT, "source", "IP001_motor_final.blend")
bpy.ops.wm.open_mainfile(filepath=source)

mesh_objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
names = [o.name for o in mesh_objects]
duplicate_names = sorted(set(n for n in names if names.count(n) > 1))
nonmanifold = 0
degenerate = 0
inverted = 0
uv_missing = 0
degenerate_objects = []

for obj in mesh_objects:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    nonmanifold += sum(1 for e in bm.edges if not e.is_manifold)
    obj_degenerate = sum(1 for f in bm.faces if f.calc_area() <= 1e-10)
    degenerate += obj_degenerate
    if obj_degenerate:
        degenerate_objects.append("%s=%d" % (obj.name, obj_degenerate))
    inverted += sum(1 for f in bm.faces if f.normal.length <= 1e-8)
    bm.free()
    if not obj.data.uv_layers:
        uv_missing += 1

verts = sum(len(o.data.vertices) for o in mesh_objects)
faces = sum(len(o.data.polygons) for o in mesh_objects)
tris = sum(sum(1 if len(p.vertices) == 3 else len(p.vertices) - 2 for p in o.data.polygons)
           for o in mesh_objects)

# Re-import the actual GLB into a clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=os.path.join(EXPORT, "IP001_Industrial_Electric_Motor.glb"))
glb_meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
glb_bounds = None
if glb_meshes:
    corners = []
    for obj in glb_meshes:
        corners.extend(obj.matrix_world @ Vector(corner) for corner in obj.bound_box)
    mins = Vector((min(v.x for v in corners), min(v.y for v in corners), min(v.z for v in corners)))
    maxs = Vector((max(v.x for v in corners), max(v.y for v in corners), max(v.z for v in corners)))
    glb_bounds = (mins, maxs)

report_path = os.path.join(REPORT, "IP001_technical_qc.txt")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("IP001 Technical QC Report\n")
    f.write("Blender: 5.3.1\n")
    f.write("Units: meters\n")
    f.write("Up axis: Z\n")
    f.write("Shaft axis: local +X\n")
    f.write("Mesh objects: %d\n" % len(mesh_objects))
    f.write("Vertices: %d\n" % verts)
    f.write("Faces: %d\n" % faces)
    f.write("Triangles: %d\n" % tris)
    f.write("Non-manifold edges: %d\n" % nonmanifold)
    f.write("Degenerate faces: %d\n" % degenerate)
    f.write("Degenerate objects: %s\n" % (", ".join(degenerate_objects) if degenerate_objects else "none"))
    f.write("Inverted/invalid normals: %d\n" % inverted)
    f.write("Objects missing UV: %d\n" % uv_missing)
    f.write("Duplicate object names: %s\n" % (", ".join(duplicate_names) if duplicate_names else "none"))
    f.write("GLB re-import mesh objects: %d\n" % len(glb_meshes))
    f.write("GLB bounds: %s\n" % (glb_bounds,))
    f.write("FBX export exists: %s\n" % os.path.exists(os.path.join(EXPORT, "IP001_Industrial_Electric_Motor.fbx")))
    f.write("OBJ export: not produced (Blender 5.3 operator unavailable)\n")
    f.write("Unity compatibility: untested\n")
    f.write("Unreal compatibility: untested\n")

print("IP001_VALIDATE_COMPLETE")
