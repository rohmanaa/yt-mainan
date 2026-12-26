import bpy, bmesh, math, sys, json
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
blend, out = sys.argv[sys.argv.index("--")+1], sys.argv[sys.argv.index("--")+2]
bpy.ops.wm.open_mainfile(filepath=blend)
dg = bpy.context.evaluated_depsgraph_get()
def bvh_of(ob, M=None):
    bm = bmesh.new(); bm.from_object(ob, dg)
    bm.transform(M if M is not None else ob.matrix_world); bm.normal_update()
    t = BVHTree.FromBMesh(bm); bm.free(); return t
parts = {o.name.split("B05_")[1]: o for o in bpy.data.objects
         if o.type == "MESH" and o.parent and o.parent.get("asset_id") == "B05"}
others = {n: o for n, o in parts.items() if not n.startswith("Door") and not n.startswith("Handle") and n != "Hinges"}
obvh = {n: bvh_of(o) for n, o in others.items()}
res = {}
for dn in [n for n in parts if n.startswith("Door")]:
    door = parts[dn]; W = door.matrix_world.copy(); hinge = W.to_translation()
    lc = sum((v.co for v in door.data.vertices), Matrix().to_3x3() @ door.data.vertices[0].co * 0) / len(door.data.vertices)
    cy = (W @ lc).y
    rot_pos = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(60), 4, "Z") @ Matrix.Translation(-hinge)
    sign = -1 if (rot_pos @ (W @ lc)).y > cy else 1          # outward = toward -Y
    first = {}
    for deg in range(0, 121):
        R = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(sign * deg), 4, "Z") @ Matrix.Translation(-hinge)
        bd = bvh_of(door, R @ W)
        for n, t in obvh.items():
            if n in first: continue
            if bd.overlap(t) and not (n == "CabinetBody" and deg == 0):
                first[n] = deg
    # clear swing: largest angle before any part (excluding body contact at closed) is hit
    cand = {k: v for k, v in first.items()}
    clear = min(cand.values()) - 1 if cand else 120
    res[dn] = dict(hinge_world_m=[round(x, 4) for x in hinge], opens_outward=True,
                   first_collision_deg_per_part=first, clear_swing_deg=clear)
    print(dn, json.dumps(res[dn]))
json.dump(res, open(out, "w"), indent=1)
