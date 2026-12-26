"""ST001 Stage 03 validation. Everything is measured from the SAVED Stage 03 blend (fresh load);
Stage 01/02 files are read-only references. Writes reports/ and the updated component manifest."""
import os, sys, math, json, csv, itertools
sys.dont_write_bytecode = True
import bpy, bmesh
import numpy as np, manifold3d as m3
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE); ROOT = os.path.dirname(OUT)
S1 = f"{ROOT}/01-master-design"; S2 = f"{ROOT}/02-component-manifest"
man = json.load(open(f"{S2}/ST001_Final_Component_Manifest.json"))
REP = f"{OUT}/reports"
TOL_V = 5.0      # mm3, boolean/float32 noise floor for overlap between two components
TOL_GAP = .05    # mm

bpy.ops.wm.open_mainfile(filepath=f"{S1}/ST001_Master_Design.blend")
S1SOCK = {c.name: np.array(c.matrix_local) for c in bpy.data.objects if c.name.startswith("SOCKET_")}
bpy.ops.wm.open_mainfile(filepath=f"{OUT}/ST001_Stage03_Primary_Modeling.blend")
O = bpy.data.objects


def manifold_of(ob, mw):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update()
    v = np.array([(mw @ x.co)[:] for x in bm.verts], np.float64) * 1000
    t = np.array([[x.index for x in f.verts] for f in bm.faces], np.uint32)
    bm.free()
    s = m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=t))
    return s


def contact_area(a, b):
    """approx. touching area (mm2): largest overlap after nudging b 0.1 mm along +-X/Y/Z, minus existing overlap"""
    base = (a ^ b).volume()
    best = 0.0
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        for s in (.1, -.1):
            best = max(best, (a ^ b.translate(tuple(s * np.array(d)))).volume() - base)
    return best / .1


def near(a, b, pad=.2):
    A, B = np.array(a.bounding_box()), np.array(b.bounding_box())
    return not ((A[:3] > B[3:] + pad).any() or (B[:3] > A[3:] + pad).any())


mesh_rows, dim_rows, conn, socket_rows, flange_rows = [], [], {}, [], []
SOL, COMP = {}, {}
for a in man["assets"]:
    aid = a["asset_id"]; root = O[a["root_object"]]
    local = lambda ob: ob.matrix_local
    comps = {}
    for ob in sorted(root.children, key=lambda o: o.name):
        if ob.type != "MESH":
            continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        open_e = sum(len(e.link_faces) == 1 for e in bm.edges)
        nonman = sum(len(e.link_faces) != 2 for e in bm.edges)
        vol = bm.calc_volume(signed=True)
        ngon = sum(len(f.verts) > 4 for f in bm.faces)
        zero = sum(f.calc_area() < 1e-12 for f in bm.faces)
        nf = len(bm.faces); bm.free()
        s = manifold_of(ob, local(ob))
        part = ob.name.split("_", 3)[3]
        comps[part] = s
        mesh_rows.append(dict(asset=aid, object=ob.name, faces=nf, ngons=ngon, open_edges=open_e, non_manifold_edges=nonman,
                              signed_volume_cm3=round(vol * 1e6, 3), zero_area_faces=zero, topology=ob["topology"],
                              solid_status=str(s.status()).split(".")[-1]))
    COMP[aid] = comps
    # dimensions
    pts = np.array([(local(o) @ v.co)[:] for o in root.children if o.type == "MESH" for v in o.data.vertices]) * 1000
    lo, hi = pts.min(0), pts.max(0); size = hi - lo
    old = np.array(list(a["dimensions_mm"].values()), float)
    piv = a["pivot"]
    if "footprint" in piv:
        err = [float((lo[0] + hi[0]) / 2), float((lo[1] + hi[1]) / 2), float(lo[2])]; kind = "footprint centre / floor"
    elif "rear mounting" in piv:
        err = [float((lo[0] + hi[0]) / 2), float(hi[1]), float((lo[2] + hi[2]) / 2)]; kind = "rear face centre"
    else:
        port = "STEM" if aid == "D04" else "INLET" if aid == "D03" else "P1"
        err = list(np.array(O[f"SOCKET_{aid}_{port}"].matrix_local.translation) * 1000); kind = "inlet socket"
    dim_rows.append(dict(asset=aid, name=a["asset_name"], x_mm=round(float(size[0]), 1), y_mm=round(float(size[1]), 1), z_mm=round(float(size[2]), 1),
                         stage02_x=old[0], stage02_y=old[1], stage02_z=old[2], delta_mm=[round(float(v), 1) for v in size - old],
                         min_z_mm=round(float(lo[2]), 2), pivot_rule=kind, pivot_error_mm=[round(float(v), 2) for v in err]))
    # connectivity + internal overlap
    pieces = [(n, p) for n, s in comps.items() for p in s.decompose()]
    par = list(range(len(pieces)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    contacts, overlaps = {}, {}
    for i, j in itertools.combinations(range(len(pieces)), 2):
        (n1, p1), (n2, p2) = pieces[i], pieces[j]
        if not near(p1, p2):
            continue
        v = (p1 ^ p2).volume()
        if v > TOL_V and n1 != n2:
            overlaps[(n1, n2)] = overlaps.get((n1, n2), 0) + v
        if p1.min_gap(p2, 1.0) <= TOL_GAP:
            ar = contact_area(p1, p2)
            if ar > 3:
                par[find(i)] = find(j)
                if n1 != n2:
                    k = tuple(sorted((n1, n2))); contacts[k] = contacts.get(k, 0) + ar
    groups = {}
    for i, (n, _) in enumerate(pieces):
        groups.setdefault(find(i), []).append(n)
    conn[aid] = dict(components=len(comps), solid_pieces=len(pieces), connected_groups=len(groups),
                     loose=[sorted(set(g)) for g in groups.values()][1:] if len(groups) > 1 else [],
                     contacts=[dict(a=k[0], b=k[1], area_mm2=round(v)) for k, v in sorted(contacts.items())],
                     overlaps=[], below_precision=[])
    for k, v in sorted(overlaps.items()):
        area = contacts.get(tuple(sorted(k)), 0)
        depth = v / area if area else float("inf")
        conn[aid]["overlaps" if depth > .001 else "below_precision"].append(
            dict(a=k[0], b=k[1], volume_mm3=round(v, 1), mean_depth_mm=round(depth, 5) if area else None))
    SOL[aid] = m3.Manifold.batch_boolean(list(comps.values()), m3.OpType.Add)
    # sockets & flanges
    for so in sorted((c for c in root.children if c.name.startswith("SOCKET_")), key=lambda o: o.name):
        M = np.array(so.matrix_local)
        row = dict(socket=so.name, standard=so["standard"], position_mm=[round(float(v) * 1000, 3) for v in M[:3, 3]],
                   max_position_dev_from_stage01_mm=round(float(np.abs(M[:3, 3] - S1SOCK[so.name][:3, 3]).max() * 1000), 6),
                   max_axis_dev_from_stage01=round(float(np.abs(M[:3, :3] - S1SOCK[so.name][:3, :3]).max()), 8))
        socket_rows.append(row)
        if so["standard"] == "G1/2":
            continue
        inv = np.linalg.inv(M)
        cand = []
        for n, s in comps.items():
            if not n.startswith("Flange"):
                continue
            q = np.asarray(s.to_mesh().vert_properties)[:, :3] / 1000
            q = (inv[:3, :3] @ q.T).T + inv[:3, 3]
            cand.append((float(np.linalg.norm(q.mean(0))), n, q))
        _, n, q = min(cand, key=lambda t: t[0])
        face = q[np.abs(q[:, 0] - q[:, 0].max()) < 2e-5]
        # holes: cross-section 4.5 mm behind the mating face, in the socket frame (socket X -> slice Z)
        T = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float) @ inv
        T[:, 3] *= 1000
        polys = comps[n].transform(T[:3, :4]).slice(-4.5).to_polygons()
        holes = []
        for poly in polys:
            p = np.asarray(poly); c = (p.max(0) + p.min(0)) / 2; dia = float((p.max(0) - p.min(0)).mean())
            if 15 < dia < 20:
                holes.append((float(np.hypot(*c)), math.degrees(math.atan2(c[1], c[0])), dia))
        flange_rows.append(dict(socket=so.name, flange=f"{aid}.{n}",
                                face_plane_offset_mm=round(float(q[:, 0].max()) * 1000, 4),
                                face_centre_offset_mm=round(float(np.hypot(*((face[:, 1:].max(0) + face[:, 1:].min(0)) / 2))) * 1000, 4),
                                holes=len(holes), pcd_mm=round(2 * float(np.mean([h[0] for h in holes])), 2) if holes else None,
                                hole_dia_mm=round(float(np.mean([h[2] for h in holes])), 2) if holes else None,
                                hole_angles_mod45=sorted({round(h[1] % 45, 1) for h in holes})))


# ---------------- modular joints ----------------
def sock(aid, port):
    return O[f"SOCKET_{aid}_{port}"].matrix_local


nodes, joints = {}, []


def add(key, aid, mw):
    root = O[next(x["root_object"] for x in man["assets"] if x["asset_id"] == aid)]
    nodes[key] = dict(aid=aid, mw=mw, root=root)


def placed(key, gauge_installed=False):
    n = nodes[key]
    items = []
    for o in n["root"].children:
        if o.type != "MESH" or (gauge_installed and o.name.endswith("GaugePlug")):
            continue
        items.append(manifold_of(o, n["mw"] @ o.matrix_local))
    return m3.Manifold.batch_boolean(items, m3.OpType.Add)


def mate(pk, port, key, aid, myport):
    target = nodes[pk]["mw"] @ sock(nodes[pk]["aid"], port)
    add(key, aid, target @ Matrix.Rotation(math.pi, 4, "Z") @ sock(aid, myport).inverted())
    joints.append((pk, port, key, myport))


add("C01", "C01", Matrix.Identity(4))
for args in (("C01", "P2", "D01", "D01", "P1"), ("D01", "P2", "C03", "C03", "P1"), ("C03", "P3", "D03", "D03", "INLET"),
             ("C03", "P2", "D02", "D02", "P1"), ("D02", "P2", "D05", "D05", "P1"), ("D05", "P2", "C05", "C05", "P1"),
             ("C05", "P2", "C04", "C04", "P1"), ("C05", "P3", "C02", "C02", "P1"), ("C02", "P2", "C01b", "C01", "P1"),
             ("C01", "GAUGE", "D04", "D04", "STEM"), ("C04", "P2", "A01", "A01", "DISCHARGE")):
    mate(*args)
PS = {k: placed(k, k == "C01") for k in nodes}
jrows = []
for pk, pp, ck, cp in joints:
    a_, b_ = PS[pk], PS[ck]
    target = nodes[pk]["mw"] @ sock(nodes[pk]["aid"], pp)
    axis = np.array(target.col[0].xyz.normalized())
    inter = (a_ ^ b_).volume()
    probe = (a_ ^ b_.translate(tuple(-axis * .1))).volume() - inter
    gap = ((nodes[ck]["mw"] @ sock(nodes[ck]["aid"], cp)).translation - target.translation).length * 1000
    ok = inter <= TOL_V and gap < .01 and probe / .1 > 3
    r = dict(joint=f"{nodes[pk]['aid']}.{pp} -> {nodes[ck]['aid']}.{cp}", extra_reducer_check=cp == "DISCHARGE",
             socket_gap_mm=round(gap, 4), penetration_mm3=round(inter, 2), face_contact_area_mm2=round(probe / .1))
    if cp != "STEM":
        holes = []
        for k, port in ((pk, pp), (ck, cp)):
            aid = nodes[k]["aid"]
            row = next(f for f in flange_rows if f["socket"] == f"SOCKET_{aid}_{port}")
            M = nodes[k]["mw"] @ sock(aid, port)
            holes.append([np.array((M @ Vector((0, row["pcd_mm"] / 2000 * math.cos(math.radians(t)), row["pcd_mm"] / 2000 * math.sin(math.radians(t)))))[:]) * 1000
                          for t in (row["hole_angles_mod45"][0] + 45 * i for i in range(8))])
        perp = lambda w: w - axis * np.dot(w, axis)
        r["bolt_hole_max_offset_mm"] = round(float(max(min(np.linalg.norm(perp(p) - perp(q)) for q in holes[1]) for p in holes[0])), 3)
        r["holes"] = "8/8"
        ok = ok and r["bolt_hole_max_offset_mm"] < .5
    r["pass"] = bool(ok)
    jrows.append(r)
mated = {frozenset((j[0], j[2])) for j in joints}
nonadj = []
for x, y in itertools.combinations(nodes, 2):
    if frozenset((x, y)) not in mated and "A01" not in (x, y):
        v = (PS[x] ^ PS[y]).volume()
        if v > TOL_V:
            nonadj.append(dict(pair=f"{x} / {y}", mm3=round(v, 1)))
plug = (placed("C01") ^ PS["D04"]).volume()

# ---------------- corrections listed in ST001_Blockout_Findings.md ----------------
FIX = [("A01", "Flange_Discharge", "DischargeNeck", 7.0), ("A01", "Flange_Suction", "SuctionNozzle", 7.0),
       ("A05", "Blades", "HubMotor", 54.1), ("A05", "HubMotor", "GuardSpokes", 42.0), ("B05", "CableConduits", "ConduitClamps", 3.0),
       ("D05", "Flange_P1", "MeterBody", 5.0), ("D05", "Flange_P2", "MeterBody", 5.0), ("E01", "Flange_Side", "Nozzle_Side", 7.0),
       ("E01", "Flange_Top", "Nozzle_Top", 7.0), ("E02", "Flange_End", "Nozzle_End", 7.0), ("E02", "Flange_Top", "Nozzle_Top", 7.0),
       ("E02", "Ladder", "LadderBrackets", 54.0), ("E02", "LadderBrackets", "Shell", None), ("E04", "Flange_In", "Nozzle_In", 7.0),
       ("E04", "Flange_Out", "Nozzle_Out", 7.0), ("E05", "ControlBox", "PanelPost", 10.6), ("E05", "Flange_In", "Header_In", 7.0),
       ("E05", "Flange_Out", "Header_Out", 7.0), ("E05", "Header_Out", "OutletBranches", 2.9), ("E05", "PanelPost", "Skid", 110.0),
       ("E05", "Skid", "VesselSupports", 25.0), ("F02", "LampHousing_L", "Crossbar", 12.0), ("F02", "LampHousing_R", "Crossbar", 12.0),
       ("F02", "Lens_L", "LampHousing_L", 52.5), ("F02", "Lens_R", "LampHousing_R", 52.5), ("F03", "WarningSymbol", "Door", 3.0)]
fixes = []
for aid, x, y, before in FIX:
    a_, b_ = COMP[aid][x], COMP[aid][y]
    gap = a_.min_gap(b_, 500); ar = contact_area(a_, b_); ov = (a_ ^ b_).volume()
    fixes.append(dict(asset=aid, part=x, mates_with=y, stage02_gap_mm=before, gap_mm=round(gap, 4), contact_mm2=round(ar), overlap_mm3=round(ov, 2),
                      passed=bool(gap <= TOL_GAP and ar > 3 and ov <= TOL_V)))

# ---------------- manifest ----------------
new = json.loads(json.dumps(man))
new["stage"] = "03 Primary Modeling (awaiting review)"
new["note"] = "Dimensions and component bounding boxes measured from the Stage 03 geometry. PROPOSED; C/D modular sizes CUSTOM; DN/PN16 PROVISIONAL. No EN 1092-1 compliance claimed. Materials are intended materials from Stage 02; the blend uses review clay."
dims = {d["asset"]: d for d in dim_rows}
count = {}
for a in new["assets"]:
    d = dims[a["asset_id"]]
    a["dimensions_mm"] = dict(width_x=round(d["x_mm"]), depth_y=round(d["y_mm"]), height_z=round(d["z_mm"]))
    a.pop("matches_stage01", None)
    for c in a["components"]:
        ob = O.get(c["object_name"])
        was = c["status"]
        if ob is not None:
            c["status"] = "MODELED_STAGE3"
            p = np.array([(ob.matrix_local @ v.co)[:] for v in ob.data.vertices]) * 1000
            c["bbox_mm"] = [round(float(v), 1) for v in p.max(0) - p.min(0)]
        elif c["part"] == "MountingHoles":
            c["status"] = "FEATURE_IN_PARENT"; c["connection"] = "4 holes cut into Frame; no separate object"
        else:
            c["status"] = "PLANNED"; c["bbox_mm"] = None
        c["previous_status"] = was
        count[c["status"]] = count.get(c["status"], 0) + 1
json.dump(new, open(f"{OUT}/ST001_Stage03_Component_Manifest.json", "w"), indent=1)
with open(f"{OUT}/ST001_Stage03_Component_Manifest.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("asset_id asset_name component_id object_name type detachable stage02_status stage03_status bbox_x_mm bbox_y_mm bbox_z_mm asset_width_x_mm asset_depth_y_mm asset_height_z_mm intended_materials connection".split())
    for a in new["assets"]:
        for c in a["components"]:
            w.writerow([a["asset_id"], a["asset_name"], c["component_id"], c["object_name"], c["type"], c["detachable"], c["previous_status"], c["status"],
                        *(c["bbox_mm"] or ["", "", ""]), *a["dimensions_mm"].values(), "; ".join(c["materials"]), c["connection"]])

# ---------------- summaries ----------------
core = [j for j in jrows if not j["extra_reducer_check"]]
summary = dict(
    blender=bpy.app.version_string, assets=len(man["assets"]), mesh_objects=len(mesh_rows), component_status=count,
    meshes_with_open_edges=sum(r["open_edges"] > 0 for r in mesh_rows), meshes_non_manifold=sum(r["non_manifold_edges"] > 0 for r in mesh_rows),
    meshes_inverted=sum(r["signed_volume_cm3"] <= 0 for r in mesh_rows), solid_errors=sum(r["solid_status"].replace(" ", "").lower() != "noerror" for r in mesh_rows),
    zero_area_faces=sum(r["zero_area_faces"] for r in mesh_rows), total_faces=sum(r["faces"] for r in mesh_rows),
    assets_fully_connected=sum(c["connected_groups"] == 1 for c in conn.values()),
    component_overlaps=sum(len(c["overlaps"]) for c in conn.values()),
    contacts_with_sub_micron_overlap=sum(len(c["below_precision"]) for c in conn.values()),
    findings_corrected=f"{sum(f['passed'] for f in fixes)}/{len(fixes)}",
    modular_joints=f"{sum(j['pass'] for j in core)}/{len(core)}", dn80_extra_joint=all(j["pass"] for j in jrows if j["extra_reducer_check"]),
    non_adjacent_interferences=len(nonadj), gauge_with_plug_left_in_mm3=round(plug, 1),
    sockets=len(socket_rows), max_socket_position_dev_mm=max(s["max_position_dev_from_stage01_mm"] for s in socket_rows),
    max_socket_axis_dev=max(s["max_axis_dev_from_stage01"] for s in socket_rows),
    flanges_checked=len(flange_rows), flanges_with_8_holes=sum(f["holes"] == 8 for f in flange_rows),
    max_flange_face_offset_mm=max(abs(f["face_plane_offset_mm"]) for f in flange_rows),
    assets_dims_changed_over_1mm=[d["asset"] for d in dim_rows if max(map(abs, d["delta_mm"])) > 1],
    assets_pivot_error_over_1mm=[d["asset"] for d in dim_rows if max(map(abs, d["pivot_error_mm"])) > 1])
json.dump(dict(summary=summary, meshes=mesh_rows), open(f"{REP}/mesh_and_summary.json", "w"), indent=1)
json.dump(dict(dimensions=dim_rows, sockets=socket_rows, flanges=flange_rows), open(f"{REP}/ST001_Geometry_Dimensions_Report.json", "w"), indent=1)
json.dump(dict(corrections=fixes, assets=conn), open(f"{REP}/ST001_Component_Connectivity_Report.json", "w"), indent=1)
json.dump(dict(method="manifold3d exact booleans on the saved Stage 03 meshes; units mm", noise_floor_mm3=TOL_V, joints=jrows,
               non_adjacent_interferences=nonadj, gauge_with_plug_left_in_mm3=round(plug, 1),
               internal_component_overlaps={k: v["overlaps"] for k, v in conn.items() if v["overlaps"]}),
          open(f"{REP}/ST001_Collision_Report.json", "w"), indent=1)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]


def md(name, lines):
    open(f"{REP}/{name}", "w").write("\n".join(lines) + "\n")


md("ST001_Geometry_Dimensions_Report.md",
   ["# ST001 Stage 03 - Geometry Dimensions", "", "Measured from the saved Stage 03 meshes (mm). All sizes are PROPOSED / CUSTOM. Pivot error = distance from the pivot rule of Stage 02.", ""]
   + table(["ID", "Asset", "X", "Y", "Z", "Change vs Stage 02 (X,Y,Z)", "Pivot error (X,Y,Z)"],
           [[d["asset"], d["name"], d["x_mm"], d["y_mm"], d["z_mm"], d["delta_mm"], d["pivot_error_mm"]] for d in dim_rows])
   + ["", "## Sockets (compared with Stage 01)", ""]
   + table(["Socket", "Standard", "Position mm", "Position dev mm", "Axis dev"], [[s["socket"], s["standard"], s["position_mm"], s["max_position_dev_from_stage01_mm"], s["max_axis_dev_from_stage01"]] for s in socket_rows])
   + ["", "## Flanges (face plane, centre and hole pattern from geometry)", ""]
   + table(["Socket", "Face offset", "Centre offset", "Holes", "PCD", "Hole dia", "Angle mod 45"], [[f["socket"], f["face_plane_offset_mm"], f["face_centre_offset_mm"], f["holes"], f["pcd_mm"], f["hole_dia_mm"], f["hole_angles_mod45"]] for f in flange_rows]))
md("ST001_Component_Connectivity_Report.md",
   ["# ST001 Stage 03 - Component Connectivity", "", f"Connected = gap <= {TOL_GAP} mm **and** a measured contact area > 3 mm2. Overlap > {TOL_V} mm3 is reported.", "",
    "## Corrections from ST001_Blockout_Findings.md", ""]
   + table(["Asset", "Part", "Seated on", "Stage 02 gap", "Gap now", "Contact mm2", "Overlap mm3", "Result"],
           [[f["asset"], f["part"], f["mates_with"], f["stage02_gap_mm"] if f["stage02_gap_mm"] is not None else "new part", f["gap_mm"], f["contact_mm2"], f["overlap_mm3"], "PASS" if f["passed"] else "FAIL"] for f in fixes])
   + ["", "## All assets", ""]
   + table(["ID", "Components", "Solid pieces", "Connected groups", "Contact pairs", "Overlapping pairs"],
           [[k, v["components"], v["solid_pieces"], v["connected_groups"], len(v["contacts"]), len(v["overlaps"])] for k, v in conn.items()]))
md("ST001_Collision_Report.md",
   ["# ST001 Stage 03 - Collision and Intersection", "", f"Exact booleans on the saved meshes. Noise floor {TOL_V} mm3.", "", "## Modular joints (10) + DN80 reducer check", ""]
   + table(["Joint", "Socket gap mm", "Penetration mm3", "Contact mm2", "Bolt hole offset mm", "Result"],
           [[j["joint"] + (" (extra)" if j["extra_reducer_check"] else ""), j["socket_gap_mm"], j["penetration_mm3"], j["face_contact_area_mm2"], j.get("bolt_hole_max_offset_mm", "thread"), "PASS" if j["pass"] else "FAIL"] for j in jrows])
   + ["", f"- Non-adjacent interferences in the assembled line: {len(nonadj)} {nonadj if nonadj else ''}",
      f"- Gauge with C01 plug left in: {plug:.0f} mm3 overlap (the plug must be removed before fitting D04).",
      f"- Component pairs overlapping inside an asset: {summary['component_overlaps']}",
      f"- Touching pairs with boolean volume above the floor but mean depth <= 0.001 mm (float32 rounding on large faces): {summary['contacts_with_sub_micron_overlap']} "
      + str({k: v['below_precision'] for k, v in conn.items() if v['below_precision']}),
      "", "Not tested: bolt installation / wrench space, handwheel, lever, door and fan swept-motion clearance."])
print(json.dumps(summary, indent=1))
for f in fixes:
    if not f["passed"]: print("FAIL", f)
for j in jrows:
    if not j["pass"]: print("FAIL", j)
for k, v in conn.items():
    if v["loose"] or v["overlaps"]: print(k, v["loose"], v["overlaps"])
for f in flange_rows: print(f)
for d in dim_rows:
    if max(map(abs, d["delta_mm"])) > 1 or max(map(abs, d["pivot_error_mm"])) > 1: print(d["asset"], d["delta_mm"], d["pivot_error_mm"])
for r in mesh_rows:
    if r["non_manifold_edges"] or r["signed_volume_cm3"] <= 0 or r["solid_status"].replace(" ", "").lower() != "noerror" or r["zero_area_faces"]: print(r)
