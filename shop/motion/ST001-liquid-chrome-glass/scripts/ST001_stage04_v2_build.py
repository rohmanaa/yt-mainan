"""ST001 Stage 04 v2 - visual correction build (Blender 4.5).

python ST001_stage04_v2_build.py -- [--still NAME] [--frame N] [--samples N] [--check]
Reads blender/ST001_stage04.blend (never overwritten),
writes blender/ST001_stage04_v2.blend.
Geometry is laid out in Master Visual pixels (1672x941) plus a depth.
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGV = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def arg(k, d=None): return ARGV[ARGV.index(k)+1] if k in ARGV else d

W, H, F = 1672, 941, 1672*50/36     # master size, focal length in px
HOR, CAMH, N = 630, 1.04, 300       # horizon row, camera height, frames
TAU = 2*math.pi

def P(px, py, d):                   # master pixel + depth -> world
    return Vector(((px-W/2)*d/F, d, CAMH-(py-HOR)*d/F))

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "blender", "ST001_stage04.blend"))
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in {"CURVE", "LIGHT", "EMPTY"}: bpy.data.objects.remove(o)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)

# ---------------- materials
def mat(name, color, metal=1.0, rough=0.1, trans=0.0, ior=1.45):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = (*color, 1)
    b["Metallic"].default_value, b["Roughness"].default_value = metal, rough
    b["Transmission Weight"].default_value, b["IOR"].default_value = trans, ior
    return m
chrome = mat("MAT_LiquidChrome", (0.80, 0.83, 0.90), rough=0.10)
chrome2 = mat("MAT_DarkChrome", (0.50, 0.57, 0.72), rough=0.12)
gold = mat("MAT_ChampagneGold", (0.95, 0.60, 0.22), rough=0.18)
_g = gold.node_tree.nodes["Principled BSDF"].inputs     # Blueprint: emissive accent
_g["Emission Color"].default_value = (1.0, 0.48, 0.12, 1); _g["Emission Strength"].default_value = 0.40
glass = mat("MAT_OpticalGlass", (0.97, 0.985, 1.0), 0, 0.0, 1.0, 1.45)
floor = mat("MAT_DeepNavy", (0.09, 0.16, 0.34), 0.95, 0.065)

def emit(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0]); return m

def mesh_obj(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = smooth
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

# ---------------- ribbons
def catmull(pts, steps=28):
    pts = [pts[0]*2-pts[1]] + pts + [pts[-1]*2-pts[-2]]
    out = []
    for i in range(1, len(pts)-2):
        a, b, c, d = pts[i-1:i+3]
        for s in range(steps):
            t = s/steps
            out.append(0.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t))
    out.append(pts[-2]); return out

class V(list):                      # vector of floats for the spline
    def __add__(s, o): return V(a+b for a, b in zip(s, o))
    def __sub__(s, o): return V(a-b for a, b in zip(s, o))
    def __mul__(s, k): return V(a*k for a in s)
    __rmul__ = __mul__

def frames(keys):
    """keys: (px, py, depth, width_px, twist_deg) -> [(centre, side, normal, width)]"""
    sm = catmull([V(k) for k in keys])
    c = [P(*s[:3]) for s in sm]
    out = []
    for i, s in enumerate(sm):
        t = (c[min(i+1, len(c)-1)] - c[max(i-1, 0)]).normalized()
        view = c[i] - Vector((0, 0, CAMH))
        side = t.cross(view).normalized()
        nor = side.cross(t).normalized()
        a = math.radians(s[4])
        out.append((c[i], side*math.cos(a)+nor*math.sin(a),
                    nor*math.cos(a)-side*math.sin(a), s[3]*s[2]/F*1.12))
    return out

def sweep(name, fr, m, offset=0.0, scale=1.0, thick=0.32, tube=None, lift=0.0, tip=0):
    n = 8 if tube else 32
    verts, faces = [], []
    for i, (c, side, nor, w) in enumerate(fr):
        if tip: w *= max(0.02, min(1.0, i/tip))**1.3
        r_k = max(0.05, min(1.0, i/tip)) if tip else 1.0
        base = c + side*(offset*w/2) + nor*(lift*w)
        for k in range(n):
            a = TAU*k/n
            u, v = math.cos(a), math.sin(a)
            if tube:
                r = tube*c.y/F*r_k
                verts.append(base + side*u*r + nor*v*r)
            else:           # rounded thick edges, thinner waist: several highlights
                ww = w*scale
                th = ww*thick*(0.42 + 0.58*abs(u)**3)
                verts.append(base + side*u*ww/2 + nor*v*th/2)
    for i in range(len(fr)-1):
        for k in range(n):
            a, b = i*n+k, i*n+(k+1) % n
            faces.append((a, b, b+n, a+n))
    faces += [tuple(range(n))[::-1], tuple(range((len(fr)-1)*n, len(fr)*n))]
    return mesh_obj(name, verts, faces, m)

# name: (material, wave phase, gold edge offsets, keys)
RIBBONS = {
 "Main": (chrome, 0.0, (0.99, -0.55), [
    (-190,455,20.5,66,20),(40,385,20.4,70,35),(200,430,20.3,66,62),(330,530,20.2,70,35),
    (460,598,20.2,86,5),(575,570,20.3,105,-20),(680,478,20.4,128,-30),(780,370,20.6,120,-15),
    (880,283,20.8,96,20),(1000,245,21.0,76,55),(1120,270,21.0,62,62),(1230,335,20.8,66,35),
    (1350,440,20.5,88,0),(1470,535,20.3,104,-22),(1590,590,20.2,88,5),(1840,625,20.2,80,30)]),
 "Upper": (chrome, 2.1, (-0.99,), [
    (-190,410,23.0,52,25),(30,292,22.8,58,30),(170,262,22.6,56,48),(300,305,22.5,52,62),
    (420,395,22.5,56,38),(520,465,22.6,68,8),(630,520,23.0,66,-28),(740,585,23.5,54,-5),
    (850,615,24.0,44,35),(960,588,24.2,42,52),(1080,540,25.6,44,20),(1250,530,29.0,40,30),
    (1500,530,30.0,40,30),(1850,560,30.0,40,30)]),
 "Back": (chrome2, 4.0, (0.99,), [
    (-190,250,27.5,30,30),(150,350,27.3,34,45),(400,470,27.0,34,20),(560,540,26.8,36,0),
    (700,543,26.6,46,-25),(820,485,26.5,50,-10),(930,440,26.5,42,30),(1040,405,26.6,36,55),
    (1180,360,27.0,30,20),(1400,470,27.5,28,30),(1850,600,28.0,34,30)]),
 "RightHigh": (chrome, 1.2, (-0.55,), [
    (800,590,29.0,30,40),(950,540,28.5,34,40),(1100,475,27.8,46,35),(1215,378,23.5,62,10),
    (1315,268,23.2,82,-20),(1420,170,23.0,86,5),(1540,135,23.0,70,42),(1650,150,23.2,64,55),
    (1850,235,23.5,66,30)]),
 "RightMid": (chrome, 5.2, (0.99,), [
    (900,640,31.0,26,30),(1100,615,29.0,30,30),(1250,575,25.8,40,45),(1370,485,23.8,58,8),
    (1480,385,23.6,76,-22),(1600,292,23.8,72,8),(1700,248,24.0,62,45),(1850,215,24.2,56,55)]),
}
objs = {}
for name, (m, ph, edges, keys) in RIBBONS.items():
    fr = frames(keys)
    tip = 110 if name in ("RightHigh", "RightMid") else 0
    parts = [sweep("GEO_Ribbon_"+name, fr, m, tip=tip)]
    for j, off in enumerate(edges):
        inner = abs(off) < 0.9
        parts.append(sweep(f"GEO_Gold_{name}_{j}", fr, gold, offset=off,
                           tube=8.0 if inner else 7.4, lift=0.17 if inner else 0.0, tip=tip))
    # fine chrome rail floating beside the band (layering)
    parts.append(sweep(f"GEO_Rail_{name}", fr, chrome, offset=-edges[0]*1.34, tube=2.6, tip=tip))
    objs[name] = (ph, parts)

# periodic travelling wave: two shape keys per object, exact loop
def disp(co, ph):
    k = co.x*0.62 + ph
    amp = 0.20
    return (Vector((0, 0.3*amp*math.sin(k), amp*math.sin(k))),
            Vector((0, 0.3*amp*math.cos(k), amp*math.cos(k))))
for ph, parts in objs.values():
    for o in parts:
        base = [v.co.copy() for v in o.data.vertices]
        o.shape_key_add(name="Basis", from_mix=False)
        for j, kn in enumerate(("waveS", "waveC")):
            sk = o.shape_key_add(name=kn, from_mix=False)
            sk.slider_min, sk.slider_max = -2.0, 2.0
            for i, co in enumerate(base): sk.data[i].co = co + disp(co, ph)[j]
        keys = o.data.shape_keys.key_blocks
        for f in range(1, N+1):
            t = TAU*(f-1)/N
            keys["waveS"].value = math.cos(t)-1; keys["waveC"].value = -math.sin(t)
            keys["waveS"].keyframe_insert("value", frame=f)
            keys["waveC"].keyframe_insert("value", frame=f)

# ---------------- spheres: hollow optical glass (outer + inverted inner wall)
def sphere(o, centre, r, wall):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=r)
    inner = bmesh.new()
    bmesh.ops.create_uvsphere(inner, u_segments=128, v_segments=64, radius=r*wall)
    bmesh.ops.reverse_faces(inner, faces=inner.faces)
    tmp = bpy.data.meshes.new("tmp"); inner.to_mesh(tmp); bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp); inner.free()
    old = o.data; me = bpy.data.meshes.new(o.name+"_mesh"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(glass); o.data = me; bpy.data.meshes.remove(old)
    o.location, o.rotation_euler, o.scale = centre, (0, 0, 0), (1, 1, 1)

# name: (px, py, depth, radius_px, wall, float amplitude, phase)
SPH = {"GEO_Sphere_Hero_01":   (1193,540,17.3,229,0.965,0.0,0.0),
       "GEO_Sphere_Medium_01": (523,157,18.0,90,0.90,0.13,0.4),
       "GEO_Sphere_Medium_02": (1180,155,19.0,58,0.89,0.11,2.3),
       "GEO_Sphere_Small_01":  (598,333,19.0,36,0.87,0.09,4.1),
       "GEO_Sphere_Small_02":  (208,607,42.0,58,0.90,0.0,0.0)}
for name, (px, py, d, rp, wall, amp, ph) in SPH.items():
    o = bpy.data.objects[name]; c = P(px, py, d); r = rp*d/F
    if name.endswith("Hero_01"): c.z = r + 0.004        # rests on the floor
    sphere(o, c, r, wall)
    if name.endswith("Hero_01"):     # blue-tinted body gives the hero optical depth
        o.data.materials[0] = mat("MAT_OpticalGlass_Hero", (0.66, 0.77, 0.95), 0, 0.0, 1.0, 1.45)
    if amp:
        for f in range(1, N+1):
            t = TAU*(f-1)/N
            o.location = c + Vector((0, 0, amp*(math.sin(t+ph)-math.sin(ph))))
            o.keyframe_insert("location", frame=f)

# champagne filament suspended inside the hero sphere (as in the Master Visual)
hc = bpy.data.objects["GEO_Sphere_Hero_01"].location.copy()
def inside(px, py):                 # shrink toward centre: glass magnifies it
    return (1193+(px-1193)*0.80, 538+(py-538)*0.80, hc.y, 0, 0)
fil = frames([inside(*p) for p in [(975,585),(1040,628),(1130,612),(1225,560),(1320,532),(1420,552)]])
sweep("GEO_Gold_HeroFilament", fil, gold, tube=5.5)

# ---------------- floor and horizon line
bpy.data.objects["GEO_Floor"].data.materials[0] = floor
def card(name, centre, sx, sz, color, strength, camera=False, soft=False):
    x, y, z = centre
    o = mesh_obj(name, [(x-sx/2,y,z-sz/2),(x+sx/2,y,z-sz/2),(x+sx/2,y,z+sz/2),(x-sx/2,y,z+sz/2)],
                 [(0,1,2,3)], emit("MAT_"+name, color, strength), False)
    o.visible_camera = camera; o.visible_shadow = False
    if not camera: o.visible_transmission = False
    if soft:                        # feather across and along the card
        nt = o.data.materials[0].node_tree
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sp.inputs[0])
        def m(op, a, b):
            n = nt.nodes.new("ShaderNodeMath"); n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: nt.links.new(v, n.inputs[i])
            return n.outputs[0]
        def hump(v): return m("MULTIPLY", m("MULTIPLY", v, m("SUBTRACT", 1.0, v)), 4.0)
        u = m("ADD", m("DIVIDE", m("SUBTRACT", sp.outputs[0], x), sx), 0.5)
        v = m("ADD", m("DIVIDE", m("SUBTRACT", sp.outputs[2], z), sz), 0.5)
        f = m("MULTIPLY", m("POWER", hump(u), 4.0), m("POWER", hump(v), 0.7))
        nt.links.new(m("MULTIPLY", f, strength), nt.nodes["Emission"].inputs[1])
        add = nt.nodes.new("ShaderNodeAddShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        nt.links.new(nt.nodes["Emission"].outputs[0], add.inputs[0])
        nt.links.new(tr.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], nt.nodes["Material Output"].inputs[0])
    return o
WARM, COOL, WHITE = (1.0,0.50,0.17), (0.18,0.42,1.0), (0.70,0.82,1.0)
# upright light cards behind the set: unseen by camera, they streak the floor and glass
for i,(px,w,col,s) in enumerate([(70,22,WARM,9),(150,10,WHITE,5),(250,14,WARM,4),(400,30,WARM,7),
        (530,16,COOL,8),(680,22,WARM,5),(820,40,COOL,4),(1000,14,WHITE,4),(1340,24,COOL,9),
        (1480,16,WARM,8),(1600,30,WARM,10),(1650,12,WHITE,5)]):
    d = 55
    card(f"CARD_{i}", ((px-W/2)*d/F, d, 2.6), w*d/F*6.0, 4.2, col, s*0.06, soft=True)
card("LINE_Horizon", (0, 70, 0.045), 90, 0.03, (0.25,0.48,1.0), 0.22, camera=True)
def glint(name, px, py, wpx, color, strength):     # thin soft streak on the floor
    d = CAMH*F/(py-HOR); x = (px-W/2)*d/F; sx = wpx*d/F; sy = 14.0*d*d/(CAMH*F)
    o = mesh_obj(name, [(x-sx/2,d-sy/2,0.002),(x+sx/2,d-sy/2,0.002),(x+sx/2,d+sy/2,0.002),(x-sx/2,d+sy/2,0.002)],
                 [(0,1,2,3)], emit("MAT_"+name, color, strength), False)
    o.visible_shadow = False
    nt = o.data.materials[0].node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeVectorMath")
    gr.operation = "DISTANCE"; gr.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(tc.outputs["Generated"], gr.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = 0.0, 0.5
    mr.inputs[3].default_value, mr.inputs[4].default_value = strength, 0.0
    nt.links.new(gr.outputs["Value"], mr.inputs[0]); nt.links.new(mr.outputs[0], nt.nodes["Emission"].inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ad = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(nt.nodes["Emission"].outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], nt.nodes["Material Output"].inputs[0])
for i, (px, py, wpx, col, st) in enumerate([(150,700,520,WARM,2.2),(560,716,700,(0.3,0.55,1.0),1.4),
        (860,738,620,WARM,1.0),(1560,690,420,WARM,1.8),(1500,735,500,(0.3,0.55,1.0),1.1),(330,668,380,(0.5,0.7,1.0),1.0)]):
    glint(f"FLOOR_Glint_{i}", px, py, wpx, col, st*0.22)
# art direction: keep the hero's interior clean, as in the Master Visual
for o in sc.objects:
    if o.name.startswith(("GEO_Ribbon_", "GEO_Rail_", "GEO_Gold_", "FLOOR_")) and o.name != "GEO_Gold_HeroFilament":
        o.visible_transmission = False

# cool caustic glow where the hero meets the floor
hero = bpy.data.objects["GEO_Sphere_Hero_01"]
g = glint("FLOOR_HeroGlow", 1193, 772, 380, (0.5,0.72,1.0), 2.4)
g = bpy.data.objects["FLOOR_HeroGlow"]; g.visible_camera = False

# ---------------- lights
def area(name, loc, target, sx, sy, power, color):
    l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"
    l.size, l.size_y, l.energy, l.color = sx, sy, power, color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    o.visible_camera = False
    return o
area("LIGHT_Key_Top",   (-2,12,10),  (0,21,2),  12, 2.0, 650, (0.78,0.86,1.0))
area("LIGHT_Warm_Left", (-12,14,2.5),(-2,21,2), 9, 0.5, 520, WARM)
area("LIGHT_Cool_Right",(12,13,3.5), (3,20,2),  9, 0.7, 500, (0.45,0.65,1.0))
area("LIGHT_Warm_Right",(11,22,0.8), (3,19,2),  6, 0.4, 330, WARM)
area("LIGHT_Rim_Back",  (0,31,8),    (0,21,2),  16, 0.6, 600, (0.35,0.55,1.0))

# ---------------- environment: navy backdrop to camera, studio strips to reflections
w = sc.world; nt = w.node_tree; nt.nodes.clear()
def node(t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math_(op, a, b=None):
    n = node("ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
tc = node("ShaderNodeTexCoord"); sep = node("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
x, y, z = sep.outputs
az = math_("ARCTAN2", x, y)          # 0 = straight ahead
el = math_("ARCSINE", z)
def bump(v, c, width):               # soft-edged band around c
    q = math_("DIVIDE", math_("SUBTRACT", v, c), width)
    return math_("POWER", 2.718, math_("MULTIPLY", math_("POWER", math_("ABSOLUTE", q), 4), -1))
total = None
def add_color(fac, color, strength):
    global total
    bg = node("ShaderNodeBackground"); bg.inputs[0].default_value = (*color, 1)
    nt.links.new(math_("MULTIPLY", fac, strength), bg.inputs[1])
    if total is None: total = bg.outputs[0]; return
    s = node("ShaderNodeAddShader")
    nt.links.new(total, s.inputs[0]); nt.links.new(bg.outputs[0], s.inputs[1])
    total = s.outputs[0]
# backdrop: near-black navy with a blue glow behind the centre
glow = math_("MULTIPLY", bump(az, 0.02, 0.13), bump(el, 0.29, 0.19))
add_color(math_("ADD", 1.0, 0.0), (0.0008, 0.0021, 0.0085), 1.0)
add_color(glow, (0.003, 0.022, 0.095), 1.0)
add_color(math_("MULTIPLY", bump(el, 0.0, 0.09), bump(az, 0.0, 0.7)), (0.0015, 0.008, 0.032), 1.0)
backdrop = total; total = None
# studio strips seen only by reflection/refraction rays (all outside the camera view)
add_color(math_("ADD", 1.0, 0.0), (0.004, 0.012, 0.045), 1.0)
def strip(a, aw, e, ew, color, s): add_color(math_("MULTIPLY", bump(az,a,aw), bump(el,e,ew)), color, s)
strip(0.0, 1.5, 0.95, 0.07, WHITE, 1.5)      # overhead softbox
strip(0.3, 2.6, 0.52, 0.035, WHITE, 2.6)     # long thin upper line
strip(-1.9, 1.0, 0.22, 0.11, WARM, 5.5)      # warm left
strip(2.2, 0.9, 0.12, 0.09, WARM, 5.0)       # warm right-rear
strip(1.45, 0.14, 0.35, 0.6, COOL, 4.0)      # upright cool right
strip(-1.15, 0.10, 0.30, 0.6, WHITE, 3.0)    # upright white left
strip(3.14, 0.55, 0.42, 0.16, WHITE, 0.8)    # behind camera: front glints
strip(-2.6, 1.2, -0.02, 0.07, WARM, 0.7)
strip(2.5, 1.4, 0.72, 0.05, COOL, 3.0)
strip(-2.25, 0.55, 0.72, 0.22, WHITE, 3.2)   # broad softbox on the hero
reflect = total
lp = node("ShaderNodeLightPath"); mix = node("ShaderNodeMixShader"); out = node("ShaderNodeOutputWorld")
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
nt.links.new(reflect, mix.inputs[1]); nt.links.new(backdrop, mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs[0])

# ---------------- static camera, colour, bloom
cam = bpy.data.objects["CAM_Main"]
cam.constraints.clear(); cam.animation_data_clear(); cam.data.animation_data_clear()
cam.location, cam.rotation_euler = (0, 0, CAMH), (math.pi/2, 0, 0)
cam.data.lens, cam.data.sensor_width = 50, 36
cam.data.shift_x, cam.data.shift_y = 0, (HOR-H/2)/W
cam.data.dof.use_dof = False
sc.view_settings.view_transform = "Filmic"
sc.view_settings.look = "Medium High Contrast"
sc.view_settings.exposure = -0.05
sc.use_nodes = True
ct = sc.node_tree; ct.nodes.clear()
rl = ct.nodes.new("CompositorNodeRLayers"); gl = ct.nodes.new("CompositorNodeGlare")
cp = ct.nodes.new("CompositorNodeComposite")
gl.glare_type, gl.quality, gl.size, gl.threshold, gl.mix = "FOG_GLOW", "HIGH", 7, 0.7, -0.2
ct.links.new(rl.outputs["Image"], gl.inputs["Image"]); ct.links.new(gl.outputs["Image"], cp.inputs["Image"])

sc.frame_start, sc.frame_end, sc.render.fps = 1, N, 30
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 3840, 2160, 100
sc.cycles.samples, sc.cycles.use_denoising = 128, True
sc.cycles.transmission_bounces = sc.cycles.max_bounces = 16
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "ST001_stage04_v2.blend"))

if "--still" in ARGV:                # preview overrides are not saved
    sc.frame_set(int(arg("--frame", 1)))
    r.resolution_x, r.resolution_y = 854, 480
    sc.cycles.samples = int(arg("--samples", 32))
    r.filepath = os.path.join(ROOT, "exports", "preview", arg("--still"))
    bpy.ops.render.render(write_still=True)
