"""F01 cable reel verification on the Stage 03 geometry (read only): crank sweep, clearance, cable corridor, dimensions."""
import os, json, math
import bpy, bmesh, numpy as np, manifold3d as m3
from mathutils import Matrix
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=f"{os.path.dirname(OUT)}/03-primary-modeling/ST001_Stage03_Primary_Modeling.blend")
obs = {o.name.split("_", 3)[3]: o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("SM_ST001_F01_")}
def verts(o): return np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]) * 1000
def solid(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    t = np.array([[x.index for x in f.verts] for f in bm.faces], np.uint32); bm.free()
    return m3.Manifold(m3.Mesh(vert_properties=verts(o).astype(np.float32), tri_verts=t))
S = {n: solid(o) for n, o in obs.items()}
piv = np.array(obs["Drum"].matrix_world.translation) * 1000
def turn(s, deg):
    R = np.array(Matrix.Rotation(math.radians(deg), 3, "Y")); return s.transform(np.column_stack([R, piv - R @ piv]))
moving = ["CrankHandle", "SideDiscs", "Drum", "Cable"]; static = ["Legs", "FootBars"]
hits, gap, zmin = [], 1e9, 1e9
for a in range(0, 361):
    crank = turn(S["CrankHandle"], a); zmin = min(zmin, crank.bounding_box()[2])
    for n in static:
        gap = min(gap, crank.min_gap(S[n], 100))
        for m in moving:
            if (turn(S[m], a) ^ S[n]).volume() > 5: hits.append((a, m, n))
V = {n: verts(o) for n, o in obs.items()}
def dims(names):
    P = np.concatenate([V[n] for n in names]); return [round(float(x), 1) for x in P.max(0) - P.min(0)]
base_y = obs["Drum"].matrix_world.translation.y * 1000
crank_y = V["CrankHandle"][:, 1] - base_y; cable_y = V["Cable"][:, 1] - base_y
res = dict(sweep_deg="0-360 in 1 deg steps (covers the required 90 deg)", collisions=hits[:10], collision_count=len(hits),
           min_gap_crank_to_frame_mm=round(float(gap), 2), crank_lowest_point_mm=round(float(zmin), 1),
           crank_y_mm=[round(float(crank_y.min()), 1), round(float(crank_y.max()), 1)],
           cable_corridor_y_mm=[round(float(cable_y.min()), 1), round(float(cable_y.max()), 1)],
           lateral_margin_cable_to_crank_mm=round(float(cable_y.min() - crank_y.max()), 1),
           envelope_mm=dims(obs), main_body_drum_and_discs_mm=dims(["Drum", "SideDiscs"]))
json.dump(res, open(f"{OUT}/reports/ST001_Stage04_F01_Check.json", "w"), indent=1); print(json.dumps(res))
