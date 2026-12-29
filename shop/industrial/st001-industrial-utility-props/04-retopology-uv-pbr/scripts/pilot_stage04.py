"""ST001 Stage 04 pilot: cleanup, UV atlas, procedural PBR bake, GLB round trip, previews.
One asset per category. Stage 03 blend is read only (kept as high-poly source). Run in Blender: blender --background --python scripts/pilot_stage04.py -- [ID ...]"""
import os, sys, math, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
deps = os.environ.get("ST001_BLENDER_DEPS")
if deps and deps not in sys.path:
    sys.path.insert(0, deps)
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
import manifold3d as m3
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
import retopo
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
         "F03": dict(BoxBody=PW, Door=BL, Handle=PL, WarningSymbol="SafetyYellow", WarningMarking=PL, Hinges=ST)}
# texel density tiers (px/m) and map sizes
TIER = {"A05": ("Hero", 1500, 2000, 4096), "B04": ("Standard", 1000, 1500, 2048), "C01": ("Hero", 1500, 2000, 2048),
        "D04": ("Small (2K for dial detail)", 800, 1200, 2048), "E04": ("Hero", 1500, 2000, 4096), "F03": ("Standard", 1000, 1500, 2048)}
BASE_XY = {"A05": (12.8, -.125, 0), "C01": (0, -5.6, 0), "D04": (9.6, -8.4, 0), "E04": (9.6, -11.2, 0), "F03": (6.4, -14.125, -.325)}
DIAL_C = Vector((9.6, -8.4, .10)); DIAL_R = .046; POSE_BAR = 5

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
        b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.45
        b.inputs["Alpha"].default_value = 1; m.surface_render_method = "BLENDED"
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

def new_part(like, name, M):
    o = like.copy(); o.data = like.data.copy(); o.name = o.data.name = name
    like.users_collection[0].objects.link(o); M.write(o); return o

def bevel_warning_marking(o):
    bevel = o.modifiers.new("Controlled symbol edge bevel", "BEVEL")
    bevel.width = .00008
    bevel.segments = 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(30)
    bevel.harden_normals = True
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    o.select_set(False)

def extrude_xz(M, loops_front, y_front, y_back):
    """Closed prism(s) between matching outline loops in the XZ plane (builder frame)."""
    F = [M.v((x, y_front, z)) for x, z in loops_front]; B = [M.v((x, y_back, z)) for x, z in loops_front]
    M.bridge(F, B); return F, B

def warning_marking():
    """Black triangle border + lightning bolt, 0.3 mm proud of the yellow triangle."""
    M = retopo.Mesh(); yf, yb = -.1381, -.1378
    out = [(-.07, .39), (.07, .39), (0, .515)]; inn = [(-.0578, .397), (.0578, .397), (0, .5004)]
    Of = [M.v((x, yf, z)) for x, z in out]; Ob = [M.v((x, yb, z)) for x, z in out]
    If = [M.v((x, yf, z)) for x, z in inn]; Ib = [M.v((x, yb, z)) for x, z in inn]
    for a, b in ((Of, If), (If, Ib), (Ib, Ob), (Ob, Of)): M.bridge(a, b)
    bolt = [(-.002, .474), (-.016, .434), (-.003, .434), (-.010, .399), (.015, .444), (.002, .444), (.010, .474)]
    F, B = extrude_xz(M, bolt, yf, yb)
    for q in ((0, 1, 2, 5), (0, 5, 6), (2, 3, 4, 5)): M.F.append([F[i] for i in q][::-1]); M.F.append([B[i] for i in q])
    return M

def dial_plate():
    """Plain 64-sided disc; the Stage 03 raised ticks are replaced by printed dial artwork."""
    M = retopo.Mesh(); N = 64
    ring = lambda r, y: [M.v((r * math.cos(retopo.TAU * i / N), y, .10 + r * math.sin(retopo.TAU * i / N))) for i in range(N)]
    for y, flip in ((.001, 0), (.006, 1)):
        M.bridge(ring(DIAL_R, y), ring(.030, y)); M.bridge(ring(.030, y), ring(.012, y)); M.fan(ring(.012, y), (0, y, .10))
    M.bridge(ring(DIAL_R, .001), ring(DIAL_R, .006))
    for v in M.V:                                  # flat seat on top of the neck (z = 55 mm)
        if abs(v.x) < .0095 and v.z < .05501: v.z = .05501
    return M

def bar_angle(v):
    """Clockwise angle from 12 o'clock seen from the front: 0 bar = -135 deg, 16 bar = +135 deg."""
    return math.radians(-135 + v * 270 / 16)

def dial_art(n=1400):
    im = Image.new("RGB", (n, n), (232, 232, 226)); d = ImageDraw.Draw(im); c = n / 2; k = c / DIAL_R
    pt = lambda r, a: (c + r * k * math.sin(a), c - r * k * math.cos(a))
    font_paths = [os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "arialbd.ttf"),
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    font_path = next((path for path in font_paths if os.path.isfile(path)), None)
    if font_path is None:
        raise FileNotFoundError("Required dial font not found: " + ", ".join(font_paths))
    font = lambda h: ImageFont.truetype(font_path, max(1, int(h * k)))
    def arc(r, a0, a1): d.line([pt(r, a0 + (a1 - a0) * i / 200) for i in range(201)], fill=(20, 20, 20), width=int(.0006 * k))
    arc(.0425, bar_angle(0), bar_angle(16))
    for half in range(33):
        v = half / 2; a = bar_angle(v)
        r0, w = (.0355, .0014) if v % 2 == 0 else (.0378, .0009) if v % 1 == 0 else (.0398, .0005)
        d.line([pt(r0, a), pt(.0425, a)], fill=(20, 20, 20), width=max(2, int(w * k)))
        if v % 2 == 0: d.text(pt(.0288, a), str(int(v)), font=font(.0068), fill=(15, 15, 15), anchor="mm")
    d.text((c, c + .0150 * k), "bar", font=font(.0090), fill=(15, 15, 15), anchor="mm")
    return np.asarray(im, float)

def pose_needle(o):
    piv = o.matrix_world.translation.copy(); a = bar_angle(POSE_BAR)
    R = Matrix.Translation(piv) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(-piv)
    o.data.transform(o.matrix_world.inverted() @ R @ o.matrix_world)

def edge_points(o, step=.00025):
    """Points sampled along every sharp convex edge of one object."""
    bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; out = []
    for e in bm.edges:
        if e.is_manifold and e.is_convex and e.calc_face_angle(0) > math.radians(35):
            a, b = (np.array(mw @ v.co) for v in e.verts)
            n = max(2, int(np.linalg.norm(b - a) / step) + 1); out.append(a + (b - a) * np.linspace(0, 1, n)[:, None])
    bm.free(); return np.concatenate(out) if out else np.full((1, 3), 1e9)

def solid(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    v = np.array([(o.matrix_world @ x.co)[:] for x in bm.verts]) * 1000
    t = np.array([[x.index for x in f.verts] for f in bm.faces], np.uint32); bm.free()
    return m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=t))

def wire_render(obs, path):
    """Topology view: clay plus the real polygon edges as thin black wire."""
    sc = bpy.context.scene; old = [(o, list(o.data.materials)) for o in obs]; extra = []
    def flat(name, v):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (v, v, v, 1)
        if v:
            d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (v, v, v, 1); e = d
        nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0]); return m
    clay, black = flat("clay", .55), flat("wire", 0.0)
    R = max(max(o.dimensions) for o in obs)
    obs = [o for o in obs if not o.name.endswith("_Lens")]
    old = [(o, m) for o, m in old if o in obs]
    for o in bpy.data.objects:
        if o.name.endswith("_Lens"): o.hide_render = True
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(clay)
        w = o.copy(); w.data = o.data.copy(); sc.collection.objects.link(w); w.data.materials.clear(); w.data.materials.append(black)
        md = w.modifiers.new("w", "WIREFRAME"); md.thickness = R * .0011; md.use_even_offset = False; extra.append(w)
    render(obs + extra, path, samples=8)
    for w in extra: bpy.data.objects.remove(w)
    for o, mats in old:
        o.data.materials.clear(); [o.data.materials.append(m) for m in mats]

def glb_check(path):
    """Read the GLB JSON chunk: images must be embedded, every textured material complete."""
    b = open(path, "rb").read(); n = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + n])
    imgs = j.get("images", [])
    mats = {m["name"]: dict(baseColor="baseColorTexture" in m.get("pbrMetallicRoughness", {}), metallicRoughness="metallicRoughnessTexture" in m.get("pbrMetallicRoughness", {}),
                            normal="normalTexture" in m, occlusion="occlusionTexture" in m) for m in j["materials"]}
    return dict(embedded_images=len(imgs), external_uris=sum("uri" in i for i in imgs), textured_slots=mats,
                all_primitives_have_uv=all("TEXCOORD_0" in p["attributes"] for m in j["meshes"] for p in m["primitives"]))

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
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 48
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

def render(obs, path, samples=24, close=None):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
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
    d = Vector((.55, -1, .45)).normalized()
    if close: mid, R, d = mid if close[0] is None else Vector(close[0]), close[1], Vector(close[2]).normalized()
    cam.data.clip_start = .005; cam.location = mid + d * R / math.sin(math.atan(36 / 2 / 70 * .85))
    cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    bpy.ops.render.render(write_still=True)
    for o in made: bpy.data.objects.remove(o)

def bbox_mm(obs):
    V = np.array([(o.matrix_world @ v.co)[:] for o in obs for v in o.data.vertices]); return [round(float(x) * 1000, 1) for x in V.max(0) - V.min(0)]

def run(aid, fams):
    bpy.ops.wm.open_mainfile(filepath=S3)
    obs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(f"SM_ST001_{aid}_")]
    assert {o.name.split("_", 3)[3] for o in obs} == set(fams) - {"WarningMarking"}, (aid, [o.name for o in obs])
    r = dict(asset=aid, source=stats(obs), dims_source_mm=bbox_mm(obs))
    hp = {o.name: solid(o) for o in obs}
    socks = {o.name: [round(x, 6) for x in o.matrix_world.translation] for o in bpy.data.objects if o.name.startswith(f"SOCKET_") and o.parent == obs[0].parent}
    guided = retopo.GUIDED.get(aid, {}); base_off = Vector(BASE_XY.get(aid, (0, 0, 0)))
    for o in obs:
        o.data = o.data.copy(); part = o.name.split("_", 3)[3]
        if part in guided:
            M = guided[part](); M.shift = M.shift + base_off; M.write(o)
        elif part == "DialPlate":
            M = dial_plate(); M.shift = base_off; M.write(o)
        else: cleanup(o)
        if part == "Needle": pose_needle(o)
    bpy.context.view_layer.update()
    if aid == "F03":
        M = warning_marking(); M.shift = base_off
        marking = new_part([o for o in obs if o.name.endswith("WarningSymbol")][0], "SM_ST001_F03_WarningMarking", M)
        bevel_warning_marking(marking)
        obs.append(marking)
    r["guided_retopo"] = sorted(guided)
    sol = {o.name: solid(o) for o in obs}
    r["volume_vs_highpoly_pct"] = {n.split("_", 3)[3]: round((sol[n].volume() / hp[n].volume() - 1) * 100, 2) for n in hp if n.split("_", 3)[3] in guided}
    ks = sorted(sol)
    r["part_overlaps_mm3"] = {f"{a.split('_', 3)[3]}|{b.split('_', 3)[3]}": round(v) for i, a in enumerate(ks) for b in ks[i + 1:] for v in [(sol[a] ^ sol[b]).volume()] if v > 20}
    if aid == "A05":
        blades = [o for o in obs if o.name.endswith("_Blades")][0]; piv = np.array(blades.matrix_world.translation) * 1000; hits = []
        static = [sol[o.name] for o in obs if o is not blades and not o.name.endswith("HubMotor")]
        for ang in range(0, 360, 5):
            R = np.array(Matrix.Rotation(math.radians(ang), 3, "Y")); rot = sol[blades.name].transform(np.column_stack([R, piv - R @ piv]))
            if any((rot ^ s).volume() > 5 for s in static): hits.append(ang)
        r["fan_sweep_hits_deg"] = hits
    r["optimized"] = stats(obs); r["dims_optimized_mm"] = bbox_mm(obs); r["sockets"] = len(socks)
    bpy.ops.object.select_all(action="DESELECT")
    packed = [o for o in obs if fams[o.name.split("_", 3)[3]] != GL]
    for o in obs:
        o.select_set(o in packed)
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    res = TIER[aid][3]
    bpy.context.view_layer.objects.active = packed[0]
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, scale_to_bounds=False)
    if aid == "A05":          # cut the ring-shaped housing UVs into 8 sectors so the atlas packs tighter
        bpy.ops.object.mode_set(mode="OBJECT")
        frame_ob = [o for o in obs if o.name.endswith("_Frame")][0]; L = frame_ob.data.uv_layers.active.data
        c = np.mean([v.co for v in frame_ob.data.vertices], axis=0)
        for f in frame_ob.data.polygons:
            d = np.array(f.center) - c; q = int((math.atan2(d[2], d[0]) + math.pi) / (2 * math.pi) * 8) % 8
            for i in f.loop_indices: L[i].uv.x += 3 * q
        bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=.0012 if res > 2048 else .003, rotate=True, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    P, U, F, W = triangles(packed, fams)
    res = TIER[aid][3]
    r["resolution"] = res; r["uv"] = uv_metrics(P, U, res)
    tri, bar, cover = raster(U, res); m = tri >= 0
    r["uv"]["overlap_texels"] = int((cover > 1).sum()); r["uv"]["covered_texels"] = int(m.sum())
    k = tri[m]; bb = bar[m]; del bar, cover, tri; count = len(k)
    names = list(FAM); part_of = np.concatenate([np.full(len(o.data.loop_triangles), i) for i, o in enumerate(packed)])
    trees = [cKDTree(edge_points(o)) for o in packed]
    axis = [int(np.argmax(o.dimensions)) for o in packed]
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; u1, u2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    det = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]
    T = (e1 * u2[:, 1:2] - e2 * u1[:, 1:2]) / det; B = (e2 * u1[:, 0:1] - e1 * u2[:, 0:1]) / det
    T /= np.maximum(np.linalg.norm(T, axis=1)[:, None], 1e-12); B /= np.maximum(np.linalg.norm(B, axis=1)[:, None], 1e-12)
    base = np.zeros((count, 3), np.float32); met = np.zeros(count, np.float32); rough = np.zeros(count, np.float32); nrm = np.zeros((count, 3), np.float32)
    art = dial_art() if aid == "D04" else None
    height = lambda p: .000006 * noise(p * 400, 9) + .000015 * noise(p * 45, 11)
    for start in range(0, count, 500000):
        sl = slice(start, start + 500000); kk = k[sl]; pos = (P[kk] * bb[sl][:, :, None]).sum(1); fam = F[kk]; part = part_of[kk]
        brushed = fam == names.index(ST); paint = (fam == names.index(BL)) | (fam == names.index(PW))
        col = np.array([FAM[f][0] for f in FAM], float)[fam]; mt = np.array([FAM[f][1] for f in FAM], float)[fam]
        ro = np.array([FAM[f][2] for f in FAM], float)[fam]
        # distance to the nearest sharp convex edge of the same part
        dist = np.ones(len(kk)); across = np.zeros(len(kk))
        for i, tree in enumerate(trees):
            sel = part == i
            if not sel.any(): continue
            dist[sel] = tree.query(pos[sel], distance_upper_bound=.004, workers=-1)[0]
            u, v = [x for x in range(3) if x != axis[i]]
            q = pos[sel]; sc_ = np.full(3, 600.); sc_[axis[i]] = 25
            across[sel] = noise(q * sc_, 7) - .5
        dist = np.where(np.isfinite(dist), dist, 1.0)
        # wear: one continuous band per edge; width and strength vary slowly along it (no thresholded noise)
        width = .0016 + .0018 * noise(pos * 9, 3)
        strength = .45 + .55 * noise(pos * 6, 4)
        t = np.clip(1 - dist / width, 0, 1); wear = t * t * (3 - 2 * t) * strength
        low = noise(pos * 7, 1) - .5; mid = noise(pos * 30, 2) - .5; fine = noise(pos * 220, 5) - .5
        col = col * (1 + .035 * low + .015 * mid)[:, None]
        hard = paint | brushed
        ro = ro + hard * (.11 * low + .07 * mid + .025 * fine) + brushed * .05 * across - .10 * wear * hard
        col = col + (paint * wear * .8)[:, None] * (np.array([188, 188, 184]) - col) + (brushed * wear * 22)[:, None]
        if art is not None:
            dial = (fam == names.index("DialFace_White")) & (pos[:, 1] < DIAL_C.y + .0012)
            n = art.shape[0]; q = pos[dial]
            x = np.clip((q[:, 0] - DIAL_C.x + DIAL_R) / (2 * DIAL_R) * (n - 1), 0, n - 1.001); y = np.clip((DIAL_C.z + DIAL_R - q[:, 2]) / (2 * DIAL_R) * (n - 1), 0, n - 1.001)
            x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]
            col[dial] = (art[y0, x0] * (1 - fx) * (1 - fy) + art[y0, x0 + 1] * fx * (1 - fy) + art[y0 + 1, x0] * (1 - fx) * fy + art[y0 + 1, x0 + 1] * fx * fy)
        h0 = height(pos); eps = .0005
        g = np.stack([(height(pos + B_ * eps) - h0) / eps for B_ in (T[kk], B[kk])], 1)
        nn = np.stack([-g[:, 0], -g[:, 1], np.ones(len(kk))], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]
        base[sl], met[sl], rough[sl], nrm[sl] = col, mt, ro, nn
    del bb
    td = f"{OUT}/textures/{aid}"; os.makedirs(td, exist_ok=True)
    def img(vals, fill):
        a = np.full((res, res) + vals.shape[1:], fill, np.float32); a[m] = vals; return dilate(a, m, 8)
    ao = bake_ao(obs, res // 2, f"{td}/T_ST001_{aid}_AO.png")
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
    off = base_off if aid != "B04" else Vector((9.6, -2.8, 0))
    CLOSE = {"A05": ((.36, -.11, .36), .20, (.45, -1, .35)), "B04": ((.17, -.09, .18), .13, (.7, -1, .5)), "C01": ((.5, 0, .06), .11, (.5, -1, .8)),
             "D04": ((0, 0, .10), .060, (.08, -1, .06)), "E04": ((.26, 0, 1.06), .20, (.8, -1, .45)), "F03": ((0, -.137, .447), .11, (.25, -1, .12))}[aid]
    ref = Vector((9.6, -8.4, 0)) if aid == "D04" else Vector((6.4, -14.125, -.325)) if aid == "F03" else Vector((12.8, -.125, 0)) if aid == "A05" else off
    if aid == "B04":
        V = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]; ref = (Vector(map(min, zip(*V))) + Vector(map(max, zip(*V)))) / 2
    render(obs, f"{OUT}/renders/closeups/ST001_{aid}_closeup.jpg", close=(ref + Vector(CLOSE[0]), CLOSE[1], CLOSE[2]))
    wire_render(obs, f"{OUT}/renders/topology/ST001_{aid}_wire.jpg")
    # GLB round trip
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.hide_render = False; o.select_set(True)
    glb = f"{OUT}/glb/ST001_{aid}.glb"
    bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_format="GLB", export_yup=True)
    names = sorted(o.name for o in obs); dims = bbox_mm(obs); tris = r["optimized"]["triangles"]
    _sc = bpy.data.scenes.new(f"ST001_{aid}"); [_sc.collection.objects.link(o) for o in obs]
    for i in bpy.data.images:          # store texture paths relative to source/
        if i.source == "FILE" and i.filepath and not i.filepath.startswith("//"):
            i.filepath = "//" + os.path.relpath(i.filepath, f"{OUT}/source").replace(os.sep, "/")
    bpy.data.libraries.write(f"{OUT}/source/ST001_{aid}_optimized.blend", {_sc}, path_remap="NONE", compress=True); bpy.data.scenes.remove(_sc)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb)
    io = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in io: o.data.calc_loop_triangles()
    chk = glb_check(glb)
    imgs = [i for i in bpy.data.images if i.type == "IMAGE" and i.source == "FILE"]
    chk["reimported_images_loaded"] = all(i.size[0] > 0 and len(i.pixels) > 0 for i in imgs)
    r["glb_check"] = chk
    r["glb"] = dict(bytes=os.path.getsize(glb), objects_match=sorted(o.name for o in io) == names,
                    triangles_match=sum(len(o.data.loop_triangles) for o in io) == tris,
                    max_dim_error_mm=round(max(abs(a - b) for a, b in zip(bbox_mm(io), dims)), 3),
                    materials=sorted(mm.name for mm in bpy.data.materials), images=chk["embedded_images"])
    bpy.ops.wm.open_mainfile(filepath=f"{OUT}/source/ST001_{aid}_optimized.blend")
    paths = {i.name: i.filepath for i in bpy.data.images if i.source == "FILE"}
    chk["source_blend_image_paths"] = paths
    chk["source_blend_paths_relative_and_exist"] = len(paths) >= 4 and all(p.startswith("//") and os.path.exists(bpy.path.abspath(p)) for p in paths.values())
    print("DONE", aid, json.dumps(r)); return r

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ids = args or list(PILOT)
    path = f"{OUT}/reports/pilot_metrics.json"
    res = json.load(open(path)) if os.path.exists(path) else {}
    for a in ids:
        res[a] = run(a, PILOT[a]); json.dump(res, open(path, "w"), indent=1)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in FAM: material(f"M_ST001_{f}", f).use_fake_user = True
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/materials/ST001_PBR_Material_Library.blend", compress=True)
