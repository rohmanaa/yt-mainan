"""ST001 Stage 03 revision gate: moving-part sweep, ring-spanner clearance, body vs envelope dimensions.
Reads the saved blend only. Run: python scripts/gate_checks.py"""
import os, json, math, csv
import bpy, bmesh, numpy as np, manifold3d as m3
from mathutils import Matrix, Vector
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REP = f"{OUT}/reports"
bpy.ops.wm.open_mainfile(filepath=f"{OUT}/ST001_Stage03_Primary_Modeling.blend")
assets = {}
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("SM_ST001_"):
        _, _, aid, part = o.name.split("_", 3); assets.setdefault(aid, {})[part] = o

def solid(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    v = np.array([(o.matrix_world @ x.co)[:] for x in bm.verts]) * 1000
    t = np.array([[x.index for x in f.verts] for f in bm.faces], np.uint32); bm.free()
    return m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=t))

def centre(o):
    c = [o.matrix_world @ Vector(b) for b in o.bound_box]
    return (Vector(map(min, zip(*c))) + Vector(map(max, zip(*c)))) / 2

def about(s, p, axis, deg):
    p = np.array(p) * 1000; R = np.array(Matrix.Rotation(math.radians(deg), 3, axis))
    return s.transform(np.column_stack([R, p - R @ p]))

# (asset, label, moving parts, pivot object (None = per-rotor centre), axis, angles, excluded mates)
A = lambda a, b: list(range(a, b + 1, 5 if abs(b - a) > 30 else 1))
MOVES = [
    ("D01", "handwheel", ["Handwheel"], "Handwheel", "Z", A(0, 360), ["Stem"]),
    ("D02", "lever +90", ["Lever", "LeverGrip"], "Stem", "Z", [1*x for x in A(0, 90)], ["Stem"]),
    ("D02", "disc +90", ["Disc"], "Stem", "Z", [1*x for x in A(0, 90)], ["Stem"]),
    ("D02", "lever -90", ["Lever", "LeverGrip"], "Stem", "Z", [-1*x for x in A(0, 90)], ["Stem"]),
    ("D02", "disc -90", ["Disc"], "Stem", "Z", [-1*x for x in A(0, 90)], ["Stem"]),
    ("D03", "test lever 0..+20", ["TestLever"], "TestLever", "X", A(0, 20), ["Cap"]),
    ("D03", "test lever 0..-20", ["TestLever"], "TestLever", "X", [-x for x in A(0, 20)], ["Cap"]),
    ("A05", "fan", ["Blades"], "Blades", "Y", A(0, 360), ["HubMotor"]),
    ("A04", "fans (3 rotors)", ["FanDiscs"], None, "Z", A(0, 360), []),
    ("F01", "crank + reel", ["CrankHandle", "SideDiscs", "Drum", "Cable"], "Drum", "Y", A(0, 360), ["Axle"]),
    ("F04", "crank + reel", ["CrankHandle", "ReelDiscs", "Drum"], "Drum", "Y", A(0, 360), ["Hub", "Hose"]),
]
moves = []
for aid, label, parts, piv, axis, angles, mates in MOVES:
    obs = assets[aid]
    static = {n: solid(o) for n, o in obs.items() if n not in parts and n not in mates}
    if piv:
        groups = [(solid(obs[p]), obs[piv].matrix_world.translation) for p in parts]
    else:
        groups = []
        for s in solid(obs[parts[0]]).decompose():
            bb = np.array(s.bounding_box()); groups.append((s, (bb[:3] + bb[3:]) / 2000))
    base, hits = {}, {}
    for ang in angles:
        for s, p in groups:
            r = about(s, p, axis, ang)
            for n, st in static.items():
                v = (r ^ st).volume()
                if ang == 0: base[n] = max(base.get(n, 0), v)
                elif v > base.get(n, 0) + 5: hits.setdefault(n, ang)
    moves.append(dict(asset=aid, motion=label, axis=axis, range_deg=[angles[0], angles[-1]], excluded_mates=mates,
                      first_hit_deg=hits, contact_at_0={n: round(v, 1) for n, v in base.items() if v > 5}))
    print("MOVE", aid, label, "hits", hits, "base", moves[-1]["contact_at_0"])

# ring spanner: annulus 13.5-18 mm x 12 mm around every head behind every flange
wrench = []
PCD = {"DN100": .180, "DN80": .160}
for aid, obs in sorted(assets.items()):
    sol = {n: solid(o) for n, o in obs.items()}
    for n, o in obs.items():
        if not n.startswith("Flange"): continue
        V = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
        ext = V.max(0) - V.min(0); ax = int(np.argmin(ext)); lat = [i for i in range(3) if i != ax]
        mid = (V.max(0) + V.min(0)) / 2; od = ext[lat].max()
        rad = lambda x: np.linalg.norm(V[np.abs(V[:, ax] - x) < 1e-5][:, lat] - mid[lat], axis=1).max()
        lo, hi = V[:, ax].min(), V[:, ax].max()
        sign = 1 if rad(hi) < rad(lo) else -1; face = hi if sign > 0 else lo
        dn = "DN100" if od > .21 else "DN80"
        # thickness + raised face, from the builder table
        back = .023
        u, w = np.eye(3)[lat[0]], np.eye(3)[lat[1]]
        blocked = {}
        heads = [v for v in V if abs(v[ax] - (face - sign * (back + .012))) < 2e-4]
        if not heads: wrench.append(dict(asset=aid, flange=n, error="heads not found")); continue
        H = np.array(heads)[:, lat] - mid[lat]
        ang = np.arctan2(H[:, 1], H[:, 0]); r = np.median(np.linalg.norm(H, axis=1))
        off = math.atan2(np.sin(8 * ang).mean(), np.cos(8 * ang).mean()) / 8
        for i in range(8):
            a = off + i * math.pi / 4
            c = mid.copy(); c[ax] = face - sign * (back + .012); c = c + (u * math.cos(a) + w * math.sin(a)) * PCD[dn] / 2
            d = np.eye(3)[ax] * sign
            ring = m3.Manifold.cylinder(12, 18, 18, 32) - m3.Manifold.cylinder(12, 13.5, 13.5, 32)
            x = np.cross([0, 0, 1] if ax != 2 else [1, 0, 0], d); x = x / np.linalg.norm(x)
            ring = ring.transform(np.column_stack([x, np.cross(d, x), d, c * 1000]))
            for m, s in sol.items():
                if m != n and (ring ^ s).volume() > 5: blocked[m] = blocked.get(m, 0) + 1
        wrench.append(dict(asset=aid, flange=n, heads=8, blocked_heads=blocked))
        if blocked: print("WRENCH", aid, n, blocked)
print("flanges tested", len(wrench), "errors", [w for w in wrench if "error" in w])

# main body = principal pressure shell / housing / structure; envelope = every component
BODY = dict(A01="Motor VoluteCasing", A02="ReceiverTank", A03="Enclosure", A04="Casing", A05="Frame",
 B01="CabinetBody", B02="CabinetBody", B03="MainTank", B04="BoxBody", B05="CabinetBody",
 C01="PipeBody", C02="ElbowBody", C03="TeeRun TeeBranch", C04="ReducerBody", C05="CrossRun CrossBranch",
 D01="ValveBody", D02="ValveBody", D03="InletBody", D04="Case", D05="MeterBody",
 E01="Shell", E02="Shell", E03="Bottle", E04="Shell", E05="Vessel_1 Vessel_2 Vessel_3",
 F01="Drum SideDiscs", F02="Mast Crossbar", F03="BoxBody", F04="Drum ReelDiscs", F05="CabinetBody")
def dims(objs):
    V = np.array([(o.matrix_world @ v.co)[:] for o in objs for v in o.data.vertices])
    return [round(float(x) * 1000, 1) for x in V.max(0) - V.min(0)]
rows = [dict(asset_id=a, main_body_parts=BODY[a], **{f"body_{k}_mm": v for k, v in zip("xyz", dims([assets[a][p] for p in BODY[a].split()]))},
             **{f"envelope_{k}_mm": v for k, v in zip("xyz", dims(assets[a].values()))}) for a in sorted(assets)]
with open(f"{REP}/ST001_Body_vs_Envelope_Dimensions.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
json.dump(dict(motion=moves, ring_spanner=wrench), open(f"{REP}/ST001_Gate_Checks.json", "w"), indent=1)
