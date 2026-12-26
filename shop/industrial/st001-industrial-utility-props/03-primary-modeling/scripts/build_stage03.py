"""ST001 Stage 03 build. Reads Stage 01/02 read-only and writes ST001_Stage03_Primary_Modeling.blend.
Run: python build_stage03.py   (bpy 5.x, manifold3d, numpy)"""
import os, sys, math, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import st3assets as A

OUT = os.path.dirname(HERE)
ROOT = os.path.dirname(OUT)
S1 = os.path.join(ROOT, "01-master-design")
S2 = os.path.join(ROOT, "02-component-manifest")
man = json.load(open(f"{S2}/ST001_Final_Component_Manifest.json"))
BLEND = f"{OUT}/ST001_Stage03_Primary_Modeling.blend"

# Stage 01 pivot offsets: replay its builders in memory and compare with the stored meshes
ns = {"__file__": f"{S1}/scripts/build_st001.py"}
exec(open(ns["__file__"]).read().split("# ---------------- manifest data")[0], ns)
raw_lo = {}
for a in man["assets"]:
    b = ns["Build"](); ns[a["asset_id"]](b)
    raw_lo[a["asset_id"]] = np.min([v.co[:] for v in b.bm.verts], axis=0); b.bm.free()
bpy.ops.wm.open_mainfile(filepath=f"{S1}/ST001_Master_Design.blend")
S1DATA = {}
for a in man["assets"]:
    ob = bpy.data.objects[a["root_object"]]
    lo = np.min([v.co[:] for v in ob.data.vertices], axis=0)
    S1DATA[a["asset_id"]] = dict(
        off=lo - raw_lo[a["asset_id"]], loc=tuple(ob.location),
        sockets={c.name: (np.array(c.matrix_local), c["standard"]) for c in ob.children if c.type == "EMPTY"})

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "ST001_Assets"
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "METERS"


def clay(name, v):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (v, v, v, 1)
    b.inputs["Roughness"].default_value = .62
    m.diffuse_color = (v, v, v, 1); m.roughness = .62
    return m


CLAY = clay("M_ST001_Clay_Review", .36)


def to_object(name, solid, offset_m, origin_b):
    """manifold solid (mm, builder frame) -> Blender mesh in asset space, local to the object origin."""
    mesh = solid.to_mesh()
    verts = np.asarray(mesh.vert_properties)[:, :3].astype(float) / 1000.0 - origin_b
    tris = np.asarray(mesh.tri_verts)

    def make(dissolve):
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in verts]
        for t in tris:
            bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        bm.normal_update()
        if dissolve:
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.15), verts=bm.verts[:], edges=bm.edges[:], delimit={"NORMAL"})
        bm.normal_update()
        return bm

    bm = make(True)
    mode = "planar-dissolved"
    if any(len(e.link_faces) != 2 for e in bm.edges):
        bm.free(); bm = make(False); mode = "triangulated"
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.calc_face_angle(math.pi) < math.radians(33)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(CLAY)
    ob = bpy.data.objects.new(name, me)
    ob.location = Vector(origin_b + offset_m)
    ob["topology"] = mode
    return ob


def coll(name, parent):
    c = bpy.data.collections.new(name); parent.children.link(c); return c


groups, build_log = {}, []
for a in man["assets"]:
    aid = a["asset_id"]
    g = aid[0]
    if g not in groups:
        groups[g] = coll("ST001_" + g + "_" + a["category"].replace(" & ", "_").replace(" ", "_"), scene.collection)
    c = coll(a["collection"], groups[g])
    d = S1DATA[aid]
    root = bpy.data.objects.new(a["root_object"], None)
    root.empty_display_size = .05
    root.location = d["loc"]
    c.objects.link(root)
    root["asset_id"] = aid; root["asset_name"] = a["asset_name"]; root["stage"] = "03 primary modeling"
    asset, parts, log = A.build(aid)
    build_log += log
    info = {x["part"]: x for x in a["components"]}
    if not d["sockets"]:
        # no socket to preserve: put the pivot exactly on the Stage 02 pivot rule for the new geometry
        bb = np.array([s.bounding_box() for s in parts.values()]) / 1000.0
        lo, hi = bb[:, :3].min(0), bb[:, 3:].max(0)
        mid = (lo + hi) / 2
        d["off"] = np.array([-mid[0], -hi[1], -mid[2]]) if "rear mounting" in a["pivot"] else np.array([-mid[0], -mid[1], -lo[2]])
    for part, solid in parts.items():
        rec = info[part]
        origin = np.array(asset.origins.get(part, (0, 0, 0)), float)
        if part not in asset.origins:
            origin = -d["off"]          # static parts: origin on the asset pivot
        ob = to_object(rec["object_name"], solid, d["off"], origin)
        c.objects.link(ob); ob.parent = root
        ob["component_id"] = rec["component_id"]; ob["component_type"] = rec["type"]
        ob["intended_materials"] = "; ".join(rec["materials"]) or "not yet assigned"
        if part in asset.decals:
            ob["decal_placeholder"] = True
    for name, (m, std) in d["sockets"].items():
        e = bpy.data.objects.new(name, None); e.empty_display_type = "ARROWS"; e.empty_display_size = .08
        c.objects.link(e); e.parent = root
        e.matrix_local = Matrix(m.tolist())
        e["standard"] = std

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
json.dump(dict(removed_slivers=[dict(asset=a, part=p, pieces=n, volume_mm3=v) for a, p, n, v in build_log],
               stage01_offsets_m={k: [round(float(x), 6) for x in v["off"]] for k, v in S1DATA.items()}),
          open(f"{OUT}/reports/build_log.json", "w"), indent=1)
print("saved", BLEND, "slivers", build_log)
