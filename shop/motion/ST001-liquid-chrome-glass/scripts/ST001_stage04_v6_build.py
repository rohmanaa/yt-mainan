"""ST001 Stage 04 v6 - ribbons as thick glossy folded fabric (Blender 4.5).

python ST001_stage04_v6_build.py -- [--still NAME] [--frame N] [--samples N] [--check]
Reads blender/ST001_stage04_v2.blend (never overwritten),
writes blender/ST001_stage04_v6.blend.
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

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "blender", "ST001_stage04_v2.blend"))
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in {"CURVE", "LIGHT", "EMPTY"} or o.name.startswith(("GEO_Ribbon_","GEO_Gold_","GEO_Rail_","CARD_","LINE_","FLOOR_")):
        bpy.data.objects.remove(o)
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
chrome = mat("MAT_LiquidChrome", (0.68, 0.74, 0.88), rough=0.21)
chrome2 = mat("MAT_DarkChrome", (0.50, 0.57, 0.72), rough=0.10)
gold = mat("MAT_ChampagneGold", (0.95, 0.60, 0.22), rough=0.18)
_g = gold.node_tree.nodes["Principled BSDF"].inputs     # Blueprint: emissive accent
_g["Emission Color"].default_value = (1.0, 0.48, 0.12, 1); _g["Emission Strength"].default_value = 0.40
glass = mat("MAT_OpticalGlass", (0.97, 0.985, 1.0), 0, 0.0, 1.0, 1.45)
floor = mat("MAT_DeepNavy", (0.11, 0.17, 0.34), 1.0, 0.06)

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
def catmull(pts, steps=44):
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
        a = math.radians(s[4]*1.5)
        out.append((c[i], side*math.cos(a)+nor*math.sin(a),
                    nor*math.cos(a)-side*math.sin(a), s[3]*s[2]/F*1.55))
    return out

def sweep(name, fr, m, offset=0.0, scale=1.0, thick=0.70, tube=None, lift=0.0, tip=0, warm=None):
    n = 12 if tube else 96
    verts, faces, cols = [], [], []
    for i, (c, side, nor, w) in enumerate(fr):
        if tip: w *= max(0.02, min(1.0, i/tip))**1.3
        r_k = max(0.05, min(1.0, i/tip)) if tip else 1.0
        base = c + side*(offset*w/2) + nor*(lift*w)
        q = i/len(fr)
        for k in range(n):
            a = TAU*k/n
            u, v = math.cos(a), math.sin(a)
            if tube:
                r = tube*c.y/F*r_k*(0.75+0.25*math.sin(q*17))
                verts.append(base + side*u*r + nor*v*r)
            else:
                ww = w*scale*(1.0+0.03*math.sin(q*7+offset))
                su = u                      # smooth profile: sharp flutes made zigzag reflections
                flute = 0.90 + 0.10*math.exp(-((abs(u)-0.62)/0.34)**2)
                th = ww*thick*flute
                edge = max(0.0, 1.0-abs(u)**6)**0.5
                th = ww*(0.13 + 0.13*edge + 0.07*math.exp(-((abs(u)-0.82)/0.14)**2))
                fold = ww*0.13*math.sin(u*3.6 + q*6.0 + offset + (warm or 0))*(0.55+0.45*math.sin(q*6.0+(warm or 0)))
                verts.append(base + side*su*ww/2*1.12 + nor*(fold + v*th/2))
                # warm reflection band that drifts across the surface
                d1 = math.atan2(math.sin(a-(1.9+0.3*math.sin(q*3))), math.cos(a-(1.9+0.3*math.sin(q*3))))
                d2 = math.atan2(math.sin(a+1.2+0.2*math.sin(q*3)), math.cos(a+1.2+0.2*math.sin(q*3)))
                along = max(0.0, math.sin(q*7+(warm or 0)))**1.5
                cols.append(min(1.0, (math.exp(-(d1/0.42)**2)+0.8*math.exp(-(d2/0.30)**2))*along))
    for i in range(len(fr)-1):
        for k in range(n):
            a, b = i*n+k, i*n+(k+1) % n
            faces.append((a, b, b+n, a+n))
    faces += [tuple(range(n))[::-1], tuple(range((len(fr)-1)*n, len(fr)*n))]
    o = mesh_obj(name, verts, faces, m)
    if cols:
        att = o.data.attributes.new("warm", "FLOAT", "POINT")
        att.data.foreach_set("value", cols)
    return o

# chrome with gold melted into it (driven by the "warm" vertex attribute)
def melt(m):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "warm"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs[6].default_value = b.inputs["Base Color"].default_value
    mx.inputs[7].default_value = (1.0, 0.52, 0.15, 1)
    nt.links.new(at.outputs["Fac"], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "POWER"; mu.inputs[1].default_value = 6.0
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 1.8
    nt.links.new(at.outputs["Fac"], mu.inputs[0]); nt.links.new(mu.outputs[0], ml.inputs[0])
    b.inputs["Emission Color"].default_value = (1.0, 0.45, 0.10, 1)
    nt.links.new(ml.outputs[0], b.inputs["Emission Strength"])
chrome.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.21
melt(chrome); melt(chrome2)

# name: (material, wave phase, gold edge offsets, keys)
RIBBONS = {
 # front: the single dominant ribbon
 "Main": (chrome, 0.0, (), [
    (-190,455,20.5,70,10),(40,385,20.4,76,15),(200,438,20.3,74,28),(330,530,20.2,78,15),
    (460,598,20.2,90,0),(575,572,20.3,108,-10),(680,482,20.4,128,-15),(780,375,20.6,122,-8),
    (880,286,20.8,100,8),(1000,243,21.0,80,28),(1120,262,21.0,66,30),(1230,335,20.8,70,18),
    (1350,440,20.5,90,0),(1470,535,20.3,104,-10),(1590,592,20.2,90,3),(1840,628,20.2,80,15)]),
 # middle: one crossing with Main, then ends hidden behind the hero
 "Upper": (chrome, 2.1, (), [
    (-190,400,23.0,52,12),(30,292,22.8,58,15),(170,262,22.6,58,24),(300,305,22.5,54,30),
    (420,395,22.5,56,20),(520,465,22.6,62,5),(630,532,23.0,58,-12),(740,590,23.5,52,-3),
    (850,615,24.0,46,15),(960,585,24.3,44,18),(1100,520,24.6,40,10),(1200,470,25.0,36,5)]),
 # back: born behind Main, ends behind the hero
 "Back": (chrome2, 4.0, (), [
    (600,520,27.0,34,0),(700,522,26.8,38,-10),(820,478,26.6,44,-5),(940,420,26.5,44,12),
    (1060,395,26.6,38,15),(1200,430,27.0,32,5)]),
 # right pair: both emerge from behind the hero and never cross each other
 "RightHigh": (chrome, 1.2, (), [
    (1150,470,26.0,50,10),(1260,325,25.0,68,0),(1370,210,24.0,82,-8),(1470,148,23.5,80,5),
    (1570,135,23.5,72,18),(1690,160,23.6,66,20),(1850,240,23.8,66,12)]),
 "RightMid": (chrome, 5.2, (), [
    (1250,560,29.0,44,5),(1380,470,28.0,60,0),(1490,365,27.5,74,-10),(1600,278,27.5,72,0),
    (1710,245,27.6,64,15),(1850,250,28.0,58,20)]),
}
objs = {}
for wi, (name, (m, ph, edges, keys)) in enumerate(RIBBONS.items()):
    fr = frames(keys)
    tip = 0
    parts = [sweep("GEO_Ribbon_"+name, fr, m, tip=tip, warm=wi*1.7)]
    if False:     # gold now lives only as reflection inside the chrome
        parts.append(sweep(f"GEO_Gold_{name}", fr, gold, offset=-1.22,
                           tube=3.6, tip=tip))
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

def optic(name, small):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    def M(op, a, b=0.0):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sp.inputs[0])
    nx, _, nz = sp.outputs
    r = M("SQRT", M("ADD", M("MULTIPLY", nx, nx), M("MULTIPLY", nz, nz)))
    ang = M("ARCTAN2", nz, nx)
    def g(v, c, w, p=2.0):
        return M("POWER", 2.718, M("MULTIPLY", M("POWER", M("ABSOLUTE", M("DIVIDE", M("SUBTRACT", v, c), w)), p), -1.0))
    def arc(rad, rw, a0, aw): return M("MULTIPLY", g(r, rad, rw, 4), g(ang, a0, aw, 6))
    M_soft = 0.9 if small else 1.5
    layers = [
        (M("POWER", r, 70.0),        (0.70,0.84,1.0), 1.5),   # thin outline
        (M("POWER", r, 14.0),        (0.10,0.24,0.65), 0.22), # soft blue falloff
        (M("MULTIPLY", g(r,0.70,0.15,24), g(ang,2.25,0.40,24)), (0.55,0.72,1.0), M_soft),   # softbox window
        (arc(0.86,0.018,0.05,0.55),   (0.55,0.72,1.0), 0.9),   # fine inner edge
        (arc(0.89,0.055,-1.45,0.48), (0.45,0.70,1.0), 0.9 if small else 3.2),
        (M("MULTIPLY", g(r,0.79,0.09), g(ang,-1.35,0.55,4)), (0.30,0.58,1.0), 0.45 if small else 1.5),  # caustic pool
        (M("MULTIPLY", g(nz,0.02,0.07), g(r,0.45,0.48,8)), (0.20,0.36,0.75), 0.0),  # no band across the small spheres (QC point 1)   # bottom crescent
        (arc(0.91,0.045,0.50,0.22),  (1.0,0.55,0.18), 3.0),   # warm kiss right
        (arc(0.93,0.035,-2.65,0.30), (1.0,0.60,0.22), 2.0),   # warm kiss left
    ]
    ref = nt.nodes.new("ShaderNodeBsdfRefraction")
    dim = nt.nodes.new("ShaderNodeMix"); dim.data_type = "RGBA"
    dim.inputs[6].default_value = (0.22,0.28,0.42,1); dim.inputs[7].default_value = (0.92,0.95,1.0,1)
    nt.links.new(M("POWER", r, 3.0), dim.inputs[0]); nt.links.new(dim.outputs[2], ref.inputs["Color"])
    ref.inputs["Roughness"].default_value, ref.inputs["IOR"].default_value = 0.0, 1.05 if small else 1.018
    total = ref.outputs[0]
    for fac, col, st in layers:
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1)
        nt.links.new(M("MULTIPLY", fac, st), e.inputs[1])
        ad = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(total, ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); total = ad.outputs[0]
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(total, out.inputs[0])
    return m
SPH = {"GEO_Sphere_Hero_01":   (1194,541,17.3,220,0.0,0.0),
       "GEO_Sphere_Medium_01": (523,157,18.0,90,0.13,0.4),
       "GEO_Sphere_Medium_02": (1180,155,19.0,58,0.11,2.3),
       "GEO_Sphere_Small_01":  (598,333,19.0,36,0.09,4.1),
       "GEO_Sphere_Small_02":  (208,607,42.0,58,0.0,0.0)}
gl_hero, gl_small = optic("MAT_Optic_Hero", False), optic("MAT_Optic_Small", True)
for name, (px, py, d, rp, amp, ph) in SPH.items():
    o = bpy.data.objects[name]; c = P(px, py, d); r = rp*d/F
    hero_ = name.endswith("Hero_01")
    if hero_: c.z = r + 0.004
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=r)
    me = bpy.data.meshes.new(name+"_v3"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(gl_hero if hero_ else gl_small); old = o.data; o.data = me
    bpy.data.meshes.remove(old)
    o.animation_data_clear(); o.location, o.rotation_euler, o.scale = c, (0,0,0), (1,1,1)
    if amp:
        for f in range(1, N+1):
            t = TAU*(f-1)/N
            o.location = c + Vector((0, 0, amp*(math.sin(t+ph)-math.sin(ph))))
            o.keyframe_insert("location", frame=f)

# champagne filament suspended inside the hero sphere (as in the Master Visual)
hc = bpy.data.objects["GEO_Sphere_Hero_01"].location.copy()
def inside(px, py):                 # shrink toward centre: glass magnifies it
    return (px, py, hc.y, 0, 0)
fil = frames([inside(*p) for p in [(990,598),(1065,628),(1155,608),(1260,548),(1345,530),(1404,548)]])
sweep("GEO_Gold_HeroFilament", fil, gold, tube=7.0)

# ---------------- floor and horizon line
for l_ in list(floor.node_tree.nodes["Principled BSDF"].inputs):
    for k_ in list(l_.links): floor.node_tree.links.remove(k_)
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
for i,(px,w,col,s) in enumerate([(70,22,WARM,6),(400,26,WARM,4),(1340,22,COOL,5),(1600,26,WARM,6)]):
    d = 55
    card(f"CARD_{i}", ((px-W/2)*d/F, d, 1.6), w*d/F*4.0, 2.4, col, s*0.075, soft=True)
card("LINE_Horizon", (0, 60, 0.12), 80, 0.34, (0.10,0.26,0.85), 0.16, camera=True, soft=True)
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
for i, (px, py, wpx, col, st) in enumerate([(150,700,300,WARM,1.2),(1560,690,260,WARM,1.0),(330,668,300,(0.5,0.7,1.0),0.0)]):
    if i < 0: glint(f"FLOOR_Glint_{i}", px, py, wpx, col, st*0.22)
# art direction: keep the hero's interior clean, as in the Master Visual
for o in sc.objects:
    if o.name.startswith(("GEO_Ribbon_", "GEO_Rail_", "GEO_Gold_", "FLOOR_")) and o.name != "GEO_Gold_HeroFilament":
        o.visible_transmission = False
for o in sc.objects:
    if o.name == "GEO_Floor": o.visible_transmission = True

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
    o.visible_transmission = False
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
add_color(math_("ADD", 1.0, 0.0), (0.002, 0.007, 0.028), 1.0)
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
nt.links.new(math_("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Transmission Ray"]), mix.inputs[0])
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
sc.view_settings.look = "High Contrast"
sc.view_settings.exposure = -0.18
sc.use_nodes = True
ct = sc.node_tree; ct.nodes.clear()
rl = ct.nodes.new("CompositorNodeRLayers"); gl = ct.nodes.new("CompositorNodeGlare")
cp = ct.nodes.new("CompositorNodeComposite")
gl.glare_type, gl.quality, gl.size, gl.threshold, gl.mix = "FOG_GLOW", "HIGH", 7, 1.15, -0.25
ct.links.new(rl.outputs["Image"], gl.inputs["Image"]); ct.links.new(gl.outputs["Image"], cp.inputs["Image"])

sc.frame_start, sc.frame_end, sc.render.fps = 1, N, 30
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 3840, 2160, 100
sc.cycles.samples, sc.cycles.use_denoising = 128, True
sc.cycles.transmission_bounces = sc.cycles.max_bounces = 16
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "ST001_stage04_v6.blend"))

if "--still" in ARGV:                # preview overrides are not saved
    sc.frame_set(int(arg("--frame", 1)))
    r.resolution_x, r.resolution_y = 854, 480
    sc.cycles.samples = int(arg("--samples", 32))
    r.filepath = os.path.join(ROOT, "exports", "preview", arg("--still"))
    bpy.ops.render.render(write_still=True)
