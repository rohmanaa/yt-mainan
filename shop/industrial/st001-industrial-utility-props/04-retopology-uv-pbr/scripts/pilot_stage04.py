"""ST001 Stage 04 pilot: cleanup, UV atlas, procedural PBR bake, GLB round trip, previews.
One asset per category. Stage 03 blend is read only. Run: python scripts/pilot_stage04.py"""
import os, sys, math, json
import bpy, bmesh, numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S3 = f"{os.path.dirname(OUT)}/03-primary-modeling/ST001_Stage03_Primary_Modeling.blend"
for d in "source glb textures uv renders reports materials".split(): os.makedirs(f"{OUT}/{d}", exist_ok=True)
# family: (sRGB base, metallic, roughness)
FAM = {"Stainless_Brushed": ((168, 170, 172), 1, .36), "Painted_Blue": ((28, 78, 150), 0, .42),
       "PowderCoat_Neutral": ((138, 142, 144), 0, .55), "Rubber_Dark": ((34, 34, 36), 0, .80),
       "GaugeGlass": ((235, 242, 245), 0, .05), "Plastic_Insulation": ((28, 29, 32), 0, .48),
       "ContactPad": ((62, 62, 60), 0, .90), "DialFace_White": ((225, 225, 218), 0, .55), "SafetyYellow": ((232, 180, 20), 0, .50)}
ST, BL, PW, RU, GL, PL = list(FAM)[:6]
PILOT = {"A05": dict(Frame=PW, HubMotor=BL, Blades=ST, GuardRings=ST, GuardSpokes=ST),
         "B04": dict(BoxBody=PW, Cover=PW, CoverLatch=ST, CableGlands=RU, CoverScrews=ST),
         "C01": dict(PipeBody=ST, Flange_P1=ST, Flange_P2=ST, GaugeBoss=ST, GaugePlug=ST),
         "D04": dict(ThreadStem=ST, HexNut=ST, Neck=ST, Case=ST, Lens=GL, Needle=PL, DialPlate="DialFace_White"),
         "E04": dict(BasePlate=PW, Legs=PW, Shell=BL, ClampRing=ST, Lid=ST, Nozzle_In=BL, Flange_In=ST, Nozzle_Out=BL, Flange_Out=ST),
         "F03": dict(BoxBody=PW, Door=BL, Handle=PL, WarningSymbol="SafetyYellow", Hinges=ST)}

def noise(p, seed):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f)
    def h(a):
        n = (a[:, 0] * 374761393 + a[:, 1] * 668265263 + a[:, 2] * 1274126177 + seed * 1442695041) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff
        return (n ^ (n >> 16)) / 4294967295.
    r = 0
    for c in np.ndindex(2, 2, 2):
        r = r + h(i + c) * np.prod(np.where(np.array(c), f, 1 - f), axis=1)
    return r

def material(name, fam, maps=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; rgb, met, rough = FAM[fam]
    lin = [((c / 255 + .055) / 1.055) ** 2.4 for c in rgb]
    b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
    def tex(k, data=True):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = maps[k]
        if data: n.image.colorspace_settings.name = "Non-Color"
        return n.outputs["Color"]
    if fam == GL:
        b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.02
        b.inputs["Alpha"].default_value = .12; m.surface_render_method = "BLENDED"
    elif maps:
        L = nt.links.new
        L(tex("BaseColor", False), b.inputs["Base Color"]); L(tex("Metallic"), b.inputs["Metallic"]); L(tex("Roughness"), b.inputs["Roughness"])
        nm = nt.nodes.new("ShaderNodeNormalMap"); L(tex("Normal"), nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
        g = bpy.data.node_groups.get("glTF Material Output")
        if not g:
            g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
            g.interface.new_socket("Occlusion", socket_type="NodeSocketFloat")
        gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = g; L(tex("AO"), gn.inputs["Occlusion"])
    return m

def stats(obs):
    s = dict(verts=0, faces=0, tris_faces=0, quads=0, ngons=0, triangles=0, non_manifold_edges=0, zero_area=0)
    for o in obs:
        bm = bmesh.new(); bm.from_mesh(o.data)
        s["verts"] += len(bm.verts); s["faces"] += len(bm.faces)
        for f in bm.faces:
            n = len(f.verts); s["tris_faces" if n == 3 else "quads" if n == 4 else "ngons"] += 1
            s["triangles"] += n - 2; s["zero_area"] += f.calc_area() < 1e-12
        s["non_manifold_edges"] += sum(not e.is_manifold for e in bm.edges); bm.free()
    return s

def cleanup(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.5), verts=bm.verts[:], edges=bm.edges[:], delimit={"SHARP"})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.join_triangles(bm, faces=bm.faces[:], angle_face_threshold=math.radians(1), angle_shape_threshold=math.radians(60))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = not (e.is_manifold and e.calc_face_angle(0) > math.radians(35))
    bm.to_mesh(o.data); bm.free()

def triangles(obs, fams):
    P, U, F, W, N = [], [], [], [], []
    for o in obs:
        me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active.data; mw = o.matrix_world
        co = [mw @ v.co for v in me.vertices]
        bm = bmesh.new(); bm.from_mesh(me)
        sharp = {frozenset(v.index for v in e.verts) for e in bm.edges if e.is_manifold and e.is_convex and e.calc_face_angle(0) > math.radians(35)}
        bm.free()
        for t in me.loop_triangles:
            v = list(t.vertices); P.append([co[i] for i in v]); U.append([uv[l].uv[:] for l in t.loops])
            F.append(list(FAM).index(fams[o.name.split("_", 3)[3]]))
            W.append([frozenset((v[1], v[2])) in sharp, frozenset((v[2], v[0])) in sharp, frozenset((v[0], v[1])) in sharp])
    return np.array(P), np.array(U), np.array(F), np.array(W)

def raster(U, res):
    """Per texel: triangle index, barycentrics, and how many triangles strictly contain the centre."""
    tri = np.full((res, res), -1); bar = np.zeros((res, res, 3)); cover = np.zeros((res, res), np.int16)
    for k, uv in enumerate(U * res):
        lo = np.maximum(np.floor(uv.min(0)).astype(int), 0); hi = np.minimum(np.ceil(uv.max(0)).astype(int), res)
        a, b, c = uv; den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-9 or (hi <= lo).any(): continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        w0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
        w1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
        w = np.stack([w0, w1, 1 - w0 - w1], -1); m = (w >= -1e-6).all(-1)
        yy, xx = np.nonzero(m); tri[yy + lo[1], xx + lo[0]] = k; bar[yy + lo[1], xx + lo[0]] = w[m]
        cover[lo[1]:hi[1], lo[0]:hi[0]] += (w > 1e-4).all(-1)
    return tri, bar, cover

def uv_metrics(P, U, res):
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    area = np.linalg.norm(np.cross(e1, e2), axis=1) / 2; ua = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2
    ok = (area > 1e-10) & (ua > 1e-12)
    x = e1 / np.maximum(np.linalg.norm(e1, axis=1)[:, None], 1e-12); n = np.cross(e1, e2); n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-20); y = np.cross(n, x)
    E = np.stack([np.stack([(e1 * x).sum(1), (e2 * x).sum(1)], 1), np.stack([(e1 * y).sum(1), (e2 * y).sum(1)], 1)], 1)
    D = np.stack([d1, d2], 2)
    s = np.linalg.svd(D[ok] @ np.linalg.inv(E[ok]), compute_uv=False); an = s[:, 0] / s[:, 1]; w = area[ok] / area[ok].sum()
    dens = np.sqrt(ua[ok] / area[ok]) * res
    mean = float((dens * w).sum())
    return dict(texel_density_px_per_m=round(mean), density_cv_pct=round(float(np.sqrt((w * (dens - mean) ** 2).sum()) / mean * 100), 1),
                stretch_mean=round(float((an * w).sum()), 3), area_pct_stretch_over_1_5=round(float(w[an > 1.5].sum() * 100), 2),
                uv_fill_pct=round(float(ua.sum() * 100), 1), degenerate_uv_tris=int((~ok).sum()))

def dilate(img, mask, n):
    img, mask = img.copy(), mask.copy()
    for _ in range(n):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
            m = np.roll(mask, s, ax) & ~mask; img[m] = np.roll(img, s, ax)[m]; mask |= m
    return img

def save(arr, path):
    Image.fromarray(np.clip(arr[::-1] + .5, 0, 255).astype(np.uint8)).save(path, optimize=True)
    return bpy.data.images.load(path)

def bake_ao(obs, res, path):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 8
    img = bpy.data.images.new("ao", res, res); img.colorspace_settings.name = "Non-Color"
    m = bpy.data.materials.new("bake"); m.use_nodes = True; n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; m.node_tree.nodes.active = n
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(m); o.select_set(True)
    glass = [o for o in obs if o.name.endswith("_Lens")]
    for o in glass: o.hide_render = True; o.select_set(False)
    bpy.context.view_layer.objects.active = [o for o in obs if o not in glass][0]
    if not sc.world: sc.world = bpy.data.worlds.new("w")
    sc.world.light_settings.distance = .15
    bpy.ops.object.bake(type="AO", margin=8)
    for o in glass: o.hide_render = False
    img.filepath_raw = path; img.file_format = "PNG"; img.save()
    return bpy.data.images.load(path)

def render(obs, path):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 20; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 800, 680; sc.render.filepath = path
    sc.render.image_settings.file_format = "JPEG"; sc.view_settings.view_transform = "AgX"
    keep = set(obs)
    for o in bpy.data.objects: o.hide_render = o.type == "MESH" and o not in keep
    V = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    mid = (Vector(map(min, zip(*V))) + Vector(map(max, zip(*V)))) / 2; R = max((v - mid).length for v in V)
    if not sc.world: sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[1].default_value = 1
    nt = sc.world.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1
    nt.links.new(sx.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
    els = rp.color_ramp.elements; els[0].position, els[0].color = .3, (.05, .05, .06, 1); els[1].position, els[1].color = .95, (.9, .92, .95, 1)
    els.new(.55).color = (.22, .24, .27, 1)
    made = []
    for rot, e in (((45, 0, -35), 2.8), ((65, 0, 60), 1.2)):
        l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy = e; l.data.angle = .3
        l.rotation_euler = [math.radians(a) for a in rot]; sc.collection.objects.link(l); made.append(l)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); cam.data.lens = 70; sc.collection.objects.link(cam); made.append(cam); sc.camera = cam
    d = Vector((.55, -1, .45)).normalized(); cam.location = mid + d * R / math.sin(math.atan(36 / 2 / 70 * .85))
    cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    bpy.ops.render.render(write_still=True)
    for o in made: bpy.data.objects.remove(o)

def bbox_mm(obs):
    V = np.array([(o.matrix_world @ v.co)[:] for o in obs for v in o.data.vertices]); return [round(float(x) * 1000, 1) for x in V.max(0) - V.min(0)]

def run(aid, fams):
    bpy.ops.wm.open_mainfile(filepath=S3)
    obs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(f"SM_ST001_{aid}_")]
    assert {o.name.split("_", 3)[3] for o in obs} == set(fams), (aid, [o.name for o in obs])
    r = dict(asset=aid, source=stats(obs), dims_source_mm=bbox_mm(obs))
    socks = {o.name: [round(x, 6) for x in o.matrix_world.translation] for o in bpy.data.objects if o.name.startswith(f"SOCKET_") and o.parent == obs[0].parent}
    for o in obs: o.data = o.data.copy(); cleanup(o)
    r["optimized"] = stats(obs); r["dims_optimized_mm"] = bbox_mm(obs); r["sockets"] = len(socks)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=.004, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    P, U, F, W = triangles(obs, fams)
    d1 = uv_metrics(P, U, 1)["texel_density_px_per_m"] if False else None
    probe = uv_metrics(P, U, 4096)["texel_density_px_per_m"]
    res = next((s for s in (512, 1024, 2048) if probe * s / 4096 >= 900), 2048)
    r["resolution"] = res; r["uv"] = uv_metrics(P, U, res)
    tri, bar, cover = raster(U, res); m = tri >= 0
    r["uv"]["overlap_texels"] = int((cover > 1).sum()); r["uv"]["covered_texels"] = int(m.sum())
    k = tri[m]; b = bar[m]; pos = (P[k] * b[:, :, None]).sum(1); fam = F[k]
    # distance to own sharp convex edges -> edge wear
    dist = np.full(len(k), 1.0)
    for e, (i, j) in enumerate(((1, 2), (2, 0), (0, 1))):
        a, c = P[k, i], P[k, j]; ab = c - a
        d = np.linalg.norm(np.cross(pos - a, ab), axis=1) / np.maximum(np.linalg.norm(ab, axis=1), 1e-9)
        dist = np.where(W[k, e], np.minimum(dist, d), dist)
    wear = np.clip(1 - dist / .0025, 0, 1) * np.clip((noise(pos * 180, 3) - .45) * 4, 0, 1)
    mott = noise(pos * 14, 1) - .5; fine = noise(pos * 350, 2) - .5
    scratch = np.clip((noise(pos * np.array([60, 60, 900]), 5) - .78) * 6, 0, 1)
    base = np.array([FAM[f][0] for f in FAM], float)[fam]; met = np.array([FAM[f][1] for f in FAM], float)[fam]
    rough = np.array([FAM[f][2] for f in FAM], float)[fam]
    base = base * (1 + .05 * mott + .03 * fine)[:, None]
    brushed = fam == 0
    rough = rough + .10 * mott + .05 * fine + .10 * scratch + brushed * .12 * (noise(pos * np.array([25, 25, 1200]), 7) - .5)
    paint = (fam == 1) | (fam == 2) | (fam == 8)
    base = np.where((paint * wear)[:, None] > 0, base + (np.array([150, 150, 148]) - base) * (.65 * wear * paint)[:, None], base)
    base = base + (brushed * wear * 28)[:, None]; met = np.maximum(met, paint * (wear > .6)); rough = rough - .08 * wear
    if aid == "D04":
        dial = [o for o in obs if o.name.endswith("DialPlate")][0]
        front = min((dial.matrix_world @ v.co).y for v in dial.data.vertices)
        tick = (fam == list(FAM).index("DialFace_White")) & (pos[:, 1] < front + .0008); base[tick] = (20, 20, 20)
    # normal map: gradient of a very shallow height field in the triangle's tangent frame
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; u1, u2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    det = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]
    T = (e1 * u2[:, 1:2] - e2 * u1[:, 1:2]) / det; B = (e2 * u1[:, 0:1] - e1 * u2[:, 0:1]) / det
    T /= np.maximum(np.linalg.norm(T, axis=1)[:, None], 1e-12); B /= np.maximum(np.linalg.norm(B, axis=1)[:, None], 1e-12)
    height = lambda p: (.000012 * noise(p * 400, 9) + .00002 * noise(p * 60, 11))
    h0 = height(pos); eps = .0005
    g = np.stack([(height(pos + B_ * eps) - h0) / eps for B_ in (T[k], B[k])], 1)
    nrm = np.stack([-g[:, 0], -g[:, 1], np.ones(len(k))], 1); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    td = f"{OUT}/textures/{aid}"; os.makedirs(td, exist_ok=True)
    def img(vals, fill):
        a = np.full((res, res) + vals.shape[1:], fill, float); a[m] = vals; return dilate(a, m, 8)
    ao = bake_ao(obs, res, f"{td}/T_ST001_{aid}_AO.png")
    maps = dict(BaseColor=save(img(base, 128), f"{td}/T_ST001_{aid}_BaseColor.png"), Metallic=save(img(met * 255, 0), f"{td}/T_ST001_{aid}_Metallic.png"),
                Roughness=save(img(np.clip(rough, .05, 1) * 255, 128), f"{td}/T_ST001_{aid}_Roughness.png"),
                Normal=save(img(nrm * 127.5 + 127.5, 128) , f"{td}/T_ST001_{aid}_Normal.png"), AO=ao)
    lay = Image.new("RGB", (1024, 1024), (24, 26, 30)); dr = ImageDraw.Draw(lay)
    for uv, f in zip(U, F):
        pts = [(x * 1023, (1 - y) * 1023) for x, y in uv]; dr.polygon(pts, fill=tuple(int(c * .6) for c in list(FAM.values())[f][0]))
    for o in obs:
        L = o.data.uv_layers.active.data
        for p in o.data.polygons:
            pts = [(L[i].uv[0] * 1023, (1 - L[i].uv[1]) * 1023) for i in p.loop_indices]; dr.line(pts + pts[:1], fill=(230, 230, 230))
    lay.save(f"{OUT}/uv/ST001_{aid}_UV.png")
    atlas = material(f"MI_ST001_{aid}_Atlas", ST, maps); glass = material("M_ST001_GaugeGlass", GL) if GL in fams.values() else None
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(glass if fams[o.name.split("_", 3)[3]] == GL else atlas)
    render(obs, f"{OUT}/renders/ST001_{aid}_preview.jpg")
    # GLB round trip
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.hide_render = False; o.select_set(True)
    glb = f"{OUT}/glb/ST001_{aid}.glb"
    bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_format="GLB", export_yup=True)
    names = sorted(o.name for o in obs); dims = bbox_mm(obs); tris = r["optimized"]["triangles"]
    _sc = bpy.data.scenes.new(f"ST001_{aid}"); [_sc.collection.objects.link(o) for o in obs]
    bpy.data.libraries.write(f"{OUT}/source/ST001_{aid}_optimized.blend", {_sc}, path_remap="RELATIVE_ALL", compress=True); bpy.data.scenes.remove(_sc)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb)
    io = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in io: o.data.calc_loop_triangles()
    r["glb"] = dict(bytes=os.path.getsize(glb), objects_match=sorted(o.name for o in io) == names,
                    triangles_match=sum(len(o.data.loop_triangles) for o in io) == tris,
                    max_dim_error_mm=round(max(abs(a - b) for a, b in zip(bbox_mm(io), dims)), 3),
                    materials=sorted(mm.name for mm in bpy.data.materials), images=len(bpy.data.images))
    print("DONE", aid, json.dumps(r)); return r

if __name__ == "__main__":
    ids = sys.argv[1:] or list(PILOT)
    path = f"{OUT}/reports/pilot_metrics.json"
    res = json.load(open(path)) if os.path.exists(path) else {}
    for a in ids:
        res[a] = run(a, PILOT[a]); json.dump(res, open(path, "w"), indent=1)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in FAM: material(f"M_ST001_{f}", f).use_fake_user = True
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/materials/ST001_PBR_Material_Library.blend", compress=True)
