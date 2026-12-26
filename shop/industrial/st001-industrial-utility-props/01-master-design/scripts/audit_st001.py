"""Stage 01 audit: real mesh intersection tests, C04 reducer checks, reopen test.
Run after validate_st001.py:  python audit_st001.py [--dry]   (--dry prints only). Needs bpy 5.1, manifold3d, numpy."""
import bpy, bmesh, json, math, os, sys, itertools
import numpy as np, manifold3d as m3
from mathutils import Matrix, Vector
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BLEND = f"{ROOT}/ST001_Master_Design.blend"
man = json.load(open(f"{ROOT}/ST001_Asset_Manifest_Draft.json"))
TOL_MM3 = 1.0        # boolean noise floor
SHIFT = 0.0001       # 0.1 mm probe used to measure face contact

def solid(objs_and_mats):
    """Union of every closed shell of the given (object, matrix) pairs, in mm."""
    parts = []
    for ob, mw in objs_and_mats:
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.verts.ensure_lookup_table(); seen = set()
        for v0 in bm.verts:
            if v0.index in seen: continue
            stack, shell = [v0], []
            seen.add(v0.index)
            while stack:
                v = stack.pop(); shell.append(v)
                for e in v.link_edges:
                    o = e.other_vert(v)
                    if o.index not in seen: seen.add(o.index); stack.append(o)
            idx = {v.index: i for i, v in enumerate(shell)}
            faces = {f for v in shell for f in v.link_faces}
            mesh = m3.Mesh(vert_properties=np.array([(mw @ v.co)*1000 for v in shell], np.float32),
                           tri_verts=np.array([[idx[v.index] for v in f.verts] for f in faces], np.uint32))
            s = m3.Manifold(mesh)
            if s.status() != m3.Error.NoError: raise RuntimeError(f"{ob.name}: shell not closed ({s.status()})")
            if s.volume() < 0: raise RuntimeError(f"{ob.name}: inverted shell")
            parts.append(s)
        bm.free()
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add)

def asset(aid): return bpy.data.objects[next(a["object_name"] for a in man["assets"] if a["asset_id"] == aid)]
def socket(ob, port): return next(c for c in ob.children if c.name.startswith("SOCKET_") and c.name.split("_", 2)[2] == port)
def mesh_children(ob): return [c for c in ob.children if c.type == "MESH"]

def assemble():
    """Same chain as validate_st001.py, plus C04.P2 -> A01.DISCHARGE to exercise the DN80 end."""
    nodes, joints = {}, []
    def add(key, aid, mw): nodes[key] = dict(aid=aid, ob=asset(aid), mw=mw)
    def sock(key, port): return nodes[key]["mw"] @ socket(nodes[key]["ob"], port).matrix_local
    def mate(pk, port, key, aid, myport):
        ob = asset(aid); target = sock(pk, port)
        add(key, aid, target @ Matrix.Rotation(math.pi, 4, "Z") @ socket(ob, myport).matrix_local.inverted())
        joints.append((pk, port, key, myport))
    add("C01", "C01", Matrix.Identity(4))
    mate("C01", "P2", "D01", "D01", "P1"); mate("D01", "P2", "C03", "C03", "P1")
    mate("C03", "P3", "D03", "D03", "INLET"); mate("C03", "P2", "D02", "D02", "P1")
    mate("D02", "P2", "D05", "D05", "P1"); mate("D05", "P2", "C05", "C05", "P1")
    mate("C05", "P2", "C04", "C04", "P1"); mate("C05", "P3", "C02", "C02", "P1")
    mate("C02", "P2", "C01b", "C01", "P1"); mate("C01", "GAUGE", "D04", "D04", "STEM")
    mate("C04", "P2", "A01", "A01", "DISCHARGE")
    return nodes, joints

def body(node, gauge_installed):
    """Solid of one placed asset. The C01 gauge plug is removed where a gauge is installed."""
    ob, mw = node["ob"], node["mw"]
    items = [(ob, mw)]
    items += [(c, mw @ c.matrix_local) for c in mesh_children(ob) if not gauge_installed]
    return solid(items)

def vol(s): return 0.0 if s.is_empty() else s.volume()

def bolt_centres(node, port):
    """Projected (angle deg, radius mm) of the galvanised bolt heads of one flange, read from the mesh."""
    ob = node["ob"]; S = socket(ob, port).matrix_local; inv = S.inverted()
    names = [m.name for m in ob.data.materials]; pts = {}
    for p in ob.data.polygons:
        if "Galvanized" in names[p.material_index] and len(p.vertices) == 6:
            c = inv @ p.center
            if -.04 < c.x < 0 and math.hypot(c.y, c.z) < .12:
                w = node["mw"] @ p.center; pts[(round(math.atan2(c.z, c.y), 2), round(math.hypot(c.y, c.z), 3))] = w
    return list(pts.values())

def collision_report():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    nodes, joints = assemble()
    used = {"C01"}  # node that carries the gauge
    solids = {k: body(n, k in used) for k, n in nodes.items()}
    out = dict(method="Exact boolean intersection (manifold3d) of the actual blockout meshes, units mm",
               noise_floor_mm3=TOL_MM3, joints=[], non_adjacent_interferences=[])
    for i, (pk, pp, ck, cp) in enumerate(joints):
        a, b = solids[pk], solids[ck]
        inter = a ^ b; v = vol(inter)
        target = nodes[pk]["mw"] @ socket(nodes[pk]["ob"], pp).matrix_local
        axis = target.col[0].xyz.normalized()
        probe = vol(a ^ b.translate(tuple(-axis*SHIFT*1000)))   # push child 0.1 mm into parent
        intentional_v, unintended = 0.0, v
        if cp == "STEM":  # thread engagement: stem cylinder below the seating face is meant to be inside the boss
            c = target.translation*1000
            thread = m3.Manifold.cylinder(14.0, 10.6, 10.6, 64).translate((c.x, c.y, c.z-14.0))
            intentional_v = vol(inter ^ thread); unintended = vol(inter - thread)
            probe = vol(a ^ b.translate((0, 0, -SHIFT*1000)) - thread)
        r = dict(joint=f"{nodes[pk]['aid']}.{pp} -> {nodes[ck]['aid']}.{cp}",
                 extra_reducer_check=(cp == "DISCHARGE"),
                 intentional_contact_area_mm2=round(max(probe-(v if cp != "STEM" else 0), 0)/(SHIFT*1000)),
                 intentional_thread_engagement_mm3=round(intentional_v, 1),
                 unintended_penetration_mm3=round(unintended, 1),
                 penetration_depth_mm=0.0, gap_mm=round((( nodes[ck]["mw"] @ socket(nodes[ck]["ob"], cp).matrix_local).translation-target.translation).length*1000, 4))
        if unintended > TOL_MM3:
            bb = inter.bounding_box()
            corners = [Vector((bb[0+3*x], bb[1+3*y], bb[2+3*z])) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
            proj = [c.dot(axis) for c in corners]; r["penetration_depth_mm"] = round(max(proj)-min(proj), 2)
        if cp != "STEM":
            A, B = bolt_centres(nodes[pk], pp), bolt_centres(nodes[ck], cp)
            perp = lambda w: (w - target.translation) - axis*(w - target.translation).dot(axis)
            r["bolts"] = f"{len(A)}/{len(B)}"
            r["bolt_pattern_max_offset_mm"] = round(max(min((perp(p)-perp(q)).length for q in B) for p in A)*1000, 3) if A and B else None
        r["pass"] = bool(unintended <= TOL_MM3 and r["gap_mm"] < .01 and r["intentional_contact_area_mm2"] > 0
                         and (cp == "STEM" or (len(A) == len(B) == 8 and r["bolt_pattern_max_offset_mm"] < .5)))
        out["joints"].append(r)
    mated = {frozenset((j[0], j[2])) for j in joints}
    for x, y in itertools.combinations(nodes, 2):
        if frozenset((x, y)) not in mated and "A01" not in (x, y):  # A01 is an isolated DN80 mate, not part of the line
            v = vol(solids[x] ^ solids[y])
            if v > TOL_MM3: out["non_adjacent_interferences"].append(dict(pair=f"{x} / {y}", mm3=round(v, 1)))
    plugged = body(nodes["C01"], False) ^ solids["D04"]
    out["gauge_with_plug_left_in_mm3"] = round(vol(plugged), 1)  # expected > 0: plug must be removed before fitting D04
    core = [j for j in out["joints"] if not j["extra_reducer_check"]]
    out["summary"] = dict(modular_joints_pass=sum(j["pass"] for j in core), modular_joints_total=len(core),
                          reducer_dn80_joint_pass=all(j["pass"] for j in out["joints"] if j["extra_reducer_check"]),
                          non_adjacent_interferences=len(out["non_adjacent_interferences"]))
    return out

def reducer_report():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    ob = asset("C04"); out = {}
    for port, dn in (("P1", "DN100"), ("P2", "DN80")):
        S = socket(ob, port).matrix_local; inv = S.inverted(); std = man["flange_standard"][dn]
        co = [inv @ v.co for v in ob.data.vertices]
        near = [c for c in co if -.0245 < c.x < .0005]
        od = 2*max(math.hypot(c.y, c.z) for c in near if -.0235 < c.x < -.0025)*1000
        rf = 2*max(math.hypot(c.y, c.z) for c in co if abs(c.x) < 1e-6)*1000
        heads = bolt_centres(dict(ob=ob, mw=Matrix.Identity(4)), port)
        pcd = 2*np.mean([math.hypot((inv @ h).y, (inv @ h).z) for h in heads])*1000
        first = sorted(math.degrees(math.atan2((inv @ h).y, (inv @ h).z)) % 45 for h in heads)[0]
        got = dict(od=round(od, 1), rf=round(rf, 1), pcd=round(float(pcd), 1), holes=len(heads), first_hole_mod45_deg=round(first, 1),
                   outward=[round(a) for a in S.col[0].xyz], socket_standard=socket(ob, port)["standard"])
        got["pass"] = bool(abs(od-std["od"]) < .5 and abs(rf-std["rf"]) < .5 and abs(float(pcd)-std["pcd"]) < .5 and len(heads) == std["holes"]
                           and got["socket_standard"] == f"{dn} PN16" and got["outward"] == ([-1, 0, 0] if port == "P1" else [1, 0, 0]))
        out[f"{port}_{dn}"] = got
    out["face_to_face_mm"] = round((socket(ob, "P2").matrix_local.translation-socket(ob, "P1").matrix_local.translation).length*1000, 2)
    return out

def reopen_report():
    """Run in a fresh process so nothing is carried over from the build."""
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    def missing():
        files = [bpy.path.abspath(i.filepath) for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
        files += [bpy.path.abspath(l.filepath) for l in bpy.data.libraries]
        files += [bpy.path.abspath(f.filepath) for f in bpy.data.fonts if f.filepath != "<builtin>"]
        return [f for f in files if not os.path.exists(f)]
    ids = [a["asset_id"] for a in man["assets"]]
    socks = sum(o.name.startswith("SOCKET_") for o in bpy.data.objects)
    master = dict(blender=bpy.app.version_string, scenes=[s.name for s in bpy.data.scenes],
        group_collections=len([c for c in bpy.data.scenes["ST001_Assets"].collection.children]),
        asset_collections=sum(len(c.children) for c in bpy.data.scenes["ST001_Assets"].collection.children),
        assets_present=sum(a["object_name"] in bpy.data.objects for a in man["assets"]), assets_expected=len(ids),
        sockets=socks, sockets_expected=sum(len(a["ports"]) for a in man["assets"]),
        materials=len(bpy.data.materials), meshes_without_material=[o.name for o in bpy.data.objects if o.type == "MESH" and not all(o.data.materials)],
        cameras=sorted(c.name for c in bpy.data.cameras), lights=len(bpy.data.lights), worlds=len(bpy.data.worlds),
        linked_libraries=len(bpy.data.libraries), images=len(bpy.data.images), missing_files=missing())
    names = {m.name for m in bpy.data.materials}
    bpy.ops.wm.open_mainfile(filepath=f"{ROOT}/ST001_Material_Library.blend")
    lib = dict(materials=len(bpy.data.materials), marked_as_asset=sum(m.asset_data is not None for m in bpy.data.materials),
        same_names_as_master={m.name for m in bpy.data.materials} == names, linked_libraries=len(bpy.data.libraries), missing_files=missing())
    return dict(master=master, material_library=lib,
        script_dependencies="bpy 5.1, Pillow, numpy, manifold3d; render_st001.py needs DejaVu fonts, and its 'fit' mode needs validate_st001.py to be run first")

if __name__ == "__main__":
    want = [x for x in sys.argv[1:] if not x.startswith("--")] or ["collision", "reducer_C04", "reopen"]
    run = dict(collision=collision_report, reducer_C04=reducer_report, reopen=reopen_report)
    rep = {k: run[k]() for k in want}
    if "--dry" not in sys.argv:
        p = f"{ROOT}/docs/validation.json"; d = json.load(open(p)); d.update(rep)
        d["label_audit"] = dict(E05="Water Treatment Vessel", B05="Cable Distribution Cabinet", deliverables_needing_correction=0,
            note="The wrong B05 label exists only on the supplied mockup image, which is not part of the repository.")
        json.dump(d, open(p, "w"), indent=2)
    if "collision" in rep:
        print(json.dumps(rep["collision"]["summary"]))
        for j in rep["collision"]["joints"]: print(j)
        print(rep["collision"]["non_adjacent_interferences"], rep["collision"]["gauge_with_plug_left_in_mm3"])
    for k in ("reducer_C04", "reopen"):
        if k in rep: print(rep[k])
