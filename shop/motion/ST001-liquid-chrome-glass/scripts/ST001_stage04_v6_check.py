"""Motion QA over all 300 frames of ST001_stage04_v6.blend."""
import bpy, os, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "blender", "ST001_stage04_v6.blend"))
sc = bpy.context.scene
rib = [o for o in sc.objects if o.name.startswith(("GEO_Ribbon_","GEO_Gold_")) and o.name!="GEO_Gold_HeroFilament"]
balls = [o for o in sc.objects if o.name.startswith("GEO_Sphere_")]
def verts(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh(); v = [e.matrix_world @ x.co for x in m.vertices]
    p = [list(f.vertices) for f in m.polygons]; e.to_mesh_clear(); return v, p
def snap(f):
    sc.frame_set(f); return {o.name: verts(o) for o in rib+balls}
pairs, clear, first, prev, steps = {}, 1e9, None, None, []
cam0 = bpy.data.objects["CAM_Main"].matrix_world.copy(); cam_move = False
for f in range(1, 301):
    s = snap(f); first = first or s
    cam_move |= bpy.data.objects["CAM_Main"].matrix_world != cam0
    t = {o.name: BVHTree.FromPolygons(*s[o.name]) for o in rib}
    names = sorted(t)
    for i, a in enumerate(names):
        for b in names[i+1:]:
            if t[a].overlap(t[b]): pairs.setdefault(a[4:]+"/"+b[4:], []).append(f)
    for o in balls:
        v = s[o.name][0]; c = sum(v, Vector())/len(v); r = max((p-c).length for p in v)
        clear = min([clear]+[x.find_nearest(c)[3]-r for x in t.values()])
    if prev: steps.append(max((a-b).length for n in s for a, b in zip(s[n][0], prev[n][0])))
    prev = s
wrap = max((a-b).length for n in first for a, b in zip(first[n][0], prev[n][0]))
print("QA", json.dumps({"ribbon_intersections_frames": {k: len(v) for k, v in pairs.items()},
    "min_sphere_ribbon_clearance": round(clear, 3), "camera_moves": cam_move,
    "step_300_to_1": round(wrap, 4), "step_max": round(max(steps), 4), "step_1_to_2": round(steps[0], 4)}))
