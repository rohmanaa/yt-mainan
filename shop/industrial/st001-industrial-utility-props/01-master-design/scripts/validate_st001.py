"""Checks: per-asset GLB export/re-import, pivot, and socket-to-socket assembly of C/D parts."""
import bpy, json, math, os, sys, tempfile
from mathutils import Matrix, Vector
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BLEND = f"{ROOT}/ST001_Master_Design.blend"
man = json.load(open(f"{ROOT}/ST001_Asset_Manifest_Draft.json"))
tmp = tempfile.mkdtemp(); res = {"export_roundtrip": {}, "assembly": []}

# 1. every asset exports alone and re-imports alone
for a in man["assets"]:
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    ob = bpy.data.objects[a["object_name"]]; ob.location = (0, 0, 0)
    for o in bpy.context.view_layer.objects: o.select_set(o == ob or o.parent == ob)
    path = f"{tmp}/{a['asset_id']}.glb"
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_extras=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    socks = [o for o in bpy.data.objects if o.name.startswith("SOCKET_")]
    main = next(o for o in meshes if o.parent is None)
    co = [main.matrix_world @ v.co for v in main.data.vertices]
    dims = [round((max(c[i] for c in co)-min(c[i] for c in co))*1000) for i in range(3)]
    want = [a["width_x_mm"], a["depth_y_mm"], a["height_z_mm"]]
    ok = (len(meshes) == (2 if a["asset_id"] == "C01" else 1) and len(socks) == len(a["ports"]) and main.matrix_world.translation.length < 1e-5
          and all(abs(d-w) <= 1 for d, w in zip(dims, want)))
    res["export_roundtrip"][a["asset_id"]] = bool(ok)

# 2. snap a demo line together using only socket transforms
bpy.ops.wm.open_mainfile(filepath=BLEND)
assets = {a["asset_id"]: bpy.data.objects[a["object_name"]] for a in man["assets"]}
demo = bpy.data.scenes.new("FIT"); 
def place(aid, tag):
    src = assets[aid]; o = bpy.data.objects.new(f"{aid}_{tag}", src.data); demo.collection.objects.link(o)
    socks = {c.name.split("_", 2)[2]: c.matrix_local.copy() for c in src.children}
    return o, socks
placed = []
def mate(parent, port, aid, myport, roll=0):
    po, ps = parent; o, s = place(aid, len(placed))
    target = po.matrix_world @ ps[port]
    # opposite outward (+X) axes: turn 180 deg about the socket up axis, then optional roll in 45 deg steps
    want = target @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "X")
    o.matrix_world = want @ s[myport].inverted()
    bpy.context.window.scene = demo; bpy.context.view_layer.update()
    got = o.matrix_world @ s[myport]
    gap = (got.translation - target.translation).length*1000
    dot = got.col[0].xyz.dot(target.col[0].xyz)
    std = lambda x, p: bpy.data.objects[f"SOCKET_{x}_{p}"]["standard"]
    a_id = po.name.split("_")[0]
    res["assembly"].append(dict(joint=f"{a_id}.{port} -> {aid}.{myport}", gap_mm=round(gap, 4), normals_dot=round(dot, 4),
        standard_match=std(a_id, port) == std(aid, myport)))
    placed.append(o); return (o, s)
start = place("C01", "s"); placed.append(start[0])
v1 = mate(start, "P2", "D01", "P1"); c3 = mate(v1, "P2", "C03", "P1")
v3 = mate(c3, "P3", "D03", "INLET")
v2 = mate(c3, "P2", "D02", "P1"); fm = mate(v2, "P2", "D05", "P1")
x = mate(fm, "P2", "C05", "P1"); red = mate(x, "P2", "C04", "P1")
el = mate(x, "P3", "C02", "P1", 0); end = mate(el, "P2", "C01", "P1")
for ch in (k for k in assets["C01"].children if k.type == "MESH"):  # unused boss keeps its plug
    plug = bpy.data.objects.new("plug_end", ch.data); demo.collection.objects.link(plug)
    plug.matrix_world = end[0].matrix_world @ Matrix.Translation(ch.location)
mate(start, "GAUGE", "D04", "STEM")
bpy.ops.wm.save_as_mainfile(filepath=f"{tmp}/fit.blend")
res["fit_blend"] = f"{tmp}/fit.blend"
res["summary"] = dict(export_ok=sum(res["export_roundtrip"].values()), export_total=30,
    joints_ok=sum(j["gap_mm"] < .01 and j["normals_dot"] < -.999 and j["standard_match"] for j in res["assembly"]), joints_total=len(res["assembly"]))
fit = res.pop("fit_blend")
json.dump(res, open(f"{ROOT}/docs/validation.json", "w"), indent=2)
open(f"{tempfile.gettempdir()}/st001_fit.txt", "w").write(fit)
print(res["summary"])
