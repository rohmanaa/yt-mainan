"""ST001 Stage 01 - builds proxy blockouts, material library, master .blend and manifest.
Run: python build_st001.py   (needs the bpy 5.1 module). All dimensions are PROPOSED."""
import bpy, bmesh, math, json, csv, os
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------- provisional flange interface (values resemble DN/PN16 nominals; NOT verified, no compliance claimed) ----------------
FL = {
 "DN100": dict(od=.220, pcd=.180, holes=8, hole=.018, thk=.020, rf=.158, rfh=.003, pipe_od=.1143, wall=.0036, bolt="M16"),
 "DN80":  dict(od=.200, pcd=.160, holes=8, hole=.018, thk=.020, rf=.138, rfh=.003, pipe_od=.0889, wall=.0032, bolt="M16"),
}
FIRST_HOLE_DEG = 22.5

# ---------------- materials (flat PBR values, no textures at this stage) ----------------
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)
MATS = {  # key: (name, sRGB hex, metallic, roughness)
 "paint":  ("M_ST001_PaintedSteel_Grey", "9AA0A6", .1, .45),
 "blue":   ("M_ST001_PaintedSteel_Blue", "1F5FAE", .1, .40),
 "yellow": ("M_ST001_PaintedSteel_SafetyYellow", "F2B300", .1, .45),
 "red":    ("M_ST001_PaintedSteel_SafetyRed", "B3261E", .1, .45),
 "inox":   ("M_ST001_StainlessSteel", "C4C7CA", 1.0, .28),
 "galv":   ("M_ST001_GalvanizedMetal", "9DA5AB", 1.0, .50),
 "brass":  ("M_ST001_Brass", "B59045", 1.0, .35),
 "rubber": ("M_ST001_Rubber_Black", "1B1B1D", 0, .80),
 "plastic":("M_ST001_Plastic_Industrial", "D8D6CF", 0, .55),
 "dark":   ("M_ST001_PaintedSteel_Dark", "3A3E44", .2, .50),
 "lens":   ("M_ST001_Glass_Lens", "E8F0F4", 0, .08),
}
M = {}
for k, (n, h, me, ro) in MATS.items():
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(h)
    b.inputs["Metallic"].default_value = me
    b.inputs["Roughness"].default_value = ro
    m.diffuse_color = lin(h); m.metallic = me; m.roughness = ro
    M[k] = m
MKEYS = list(MATS)

# ---------------- geometry helpers: everything goes into one bmesh per asset ----------------
class Build:
    def __init__(s): s.bm = bmesh.new(); s.ports = []
    def _done(s, verts, mat, smooth=False):
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = MKEYS.index(mat); f.smooth = smooth
    def box(s, size, loc, mat):
        r = bmesh.ops.create_cube(s.bm, size=1, matrix=Matrix.LocRotScale(V(loc), None, V(size)))
        s._done(r["verts"], mat)
    def cyl(s, r, p0, p1, mat, r2=None, seg=32):
        p0, p1 = V(p0), V(p1); d = p1-p0
        q = V((0, 0, 1)).rotation_difference(d.normalized())
        res = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=r,
              radius2=r if r2 is None else r2, depth=d.length,
              matrix=Matrix.LocRotScale((p0+p1)/2, q, None))
        s._done(res["verts"], mat)
    def ball(s, r, loc, mat, scale=(1, 1, 1)):
        res = bmesh.ops.create_icosphere(s.bm, subdivisions=3, radius=r,
              matrix=Matrix.LocRotScale(V(loc), None, V(scale)))
        s._done(res["verts"], mat, True)
    def tube(s, pts, r, mat, seg=20):
        pts = [V(p) for p in pts]; rings = []; prev = None
        for i, p in enumerate(pts):
            t = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized()
            if prev is None: n = t.orthogonal().normalized()
            else: n = (prev - t*prev.dot(t)).normalized()
            prev = n; b = t.cross(n)
            rings.append([s.bm.verts.new(p+(n*math.cos(a)+b*math.sin(a))*r)
                          for a in (2*math.pi*j/seg for j in range(seg))])
        for a, b in zip(rings, rings[1:]):
            for j in range(seg):
                s.bm.faces.new((a[j], a[(j+1) % seg], b[(j+1) % seg], b[j]))
        s.bm.faces.new(rings[0][::-1]); s.bm.faces.new(rings[-1])
        s._done([v for ring in rings for v in ring], mat, True)
    def ring(s, p0, p1, r_in, r_out, mat, seg=48):
        p0, p1 = V(p0), V(p1); q = V((0, 0, 1)).rotation_difference((p1-p0).normalized())
        def loop(c, r): return [s.bm.verts.new(c + q @ V((r*math.cos(t), r*math.sin(t), 0))) for t in (2*math.pi*i/seg for i in range(seg))]
        a, b_, c, d = loop(p0, r_out), loop(p1, r_out), loop(p1, r_in), loop(p0, r_in)
        for x, y in ((a, b_), (b_, c), (c, d), (d, a)):
            for i in range(seg): s.bm.faces.new((x[i], x[(i+1) % seg], y[(i+1) % seg], y[i]))
        s._done(a+b_+c+d, mat)
    def flange(s, face, out, dn="DN100", mat="inox", port=True, name=None):
        """face = centre of mating plane, out = outward normal."""
        f = FL[dn]; face = V(face); o = V(out).normalized()
        a = face - o*f["rfh"]
        s.ring(a, face, f["pipe_od"]/2-f["wall"], f["rf"]/2, mat)
        s.cyl(f["od"]/2, a - o*f["thk"], a, mat, seg=48)
        up = V((0, 0, 1)) if abs(o.z) < .9 else V((1, 0, 0))
        side = o.cross(up)
        for i in range(f["holes"]):
            ang = math.radians(FIRST_HOLE_DEG + i*360/f["holes"])
            c = face + (up*math.cos(ang)+side*math.sin(ang))*f["pcd"]/2
            s.cyl(.012, c - o*(f["thk"]+f["rfh"]+.012), c - o*f["rfh"], "galv", seg=6)
        s.cyl(f["pipe_od"]/2-f["wall"], a, a+o*.0002, "rubber", seg=48)  # bore marker, recessed below the mating face
        if port: s.ports.append((name or f"P{len(s.ports)+1}", face, o, up, dn))
    def thread(s, face, out, name):  # G1/2 port
        face = V(face); o = V(out).normalized()
        up = V((0, 0, 1)) if abs(o.z) < .9 else V((1, 0, 0))
        s.ports.append((name, face, o, up, "G1/2"))
    def wheel(s, c, r, mat, axis=(0, 0, 1)):
        c = V(c); q = V((0, 0, 1)).rotation_difference(V(axis))
        pts = [c + q @ V((r*math.cos(a), r*math.sin(a), 0)) for a in (2*math.pi*i/32 for i in range(33))]
        s.tube(pts, .011, mat, 10)
        for i in range(4): s.cyl(.008, c, pts[i*8], mat, seg=10)
    def motor(s, x0, x1, y, z, r, mat):
        s.cyl(r, (x0, y, z), (x1, y, z), mat)
        for i in range(10):
            x = x0 + (x1-x0)*(i+.5)/10
            s.cyl(r*1.1, (x-.008, y, z), (x+.008, y, z), mat)
        s.cyl(r*.9, (x1, y, z), (x1+r*.45, y, z), mat)
        s.box((r*.9, r*.8, r*.45), ((x0+x1)/2, y, z+r*1.2), mat)

P = FL["DN100"]["pipe_od"]/2
S = .25  # modular half-length

def arc(n=16):  # 90 deg bend from +X run into +Z run, centre-to-face 250
    R = .152; st = S-R
    return [(.02, 0, 0)] + [(st+R*math.sin(a), 0, R-R*math.cos(a)) for a in (math.pi/2*i/n for i in range(n+1))] + [(S, 0, S-.02)]

# ---------------- 30 asset blockouts ----------------
def A01(b):
    b.box((1.10, .42, .08), (0, 0, .04), "dark")
    b.motor(.02, .42, 0, .30, .16, "blue"); b.box((.3, .24, .10), (.22, 0, .12), "blue")
    b.cyl(.06, (-.14, 0, .30), (.02, 0, .30), "inox")
    b.cyl(.20, (-.30, 0, .30), (-.14, 0, .30), "blue", seg=48); b.box((.14, .28, .14), (-.22, 0, .12), "blue")
    b.cyl(P, (-.52, 0, .30), (-.30, 0, .30), "blue"); b.flange((-.55, 0, .30), (-1, 0, 0), "DN100", name="SUCTION")
    b.cyl(.045, (-.22, 0, .45), (-.22, 0, .58), "blue"); b.flange((-.22, 0, .61), (0, 0, 1), "DN80", name="DISCHARGE")
def A02(b):
    b.cyl(.24, (-.6, 0, .38), (.6, 0, .38), "paint", seg=48)
    for x in (-.6, .6): b.ball(.24, (x, 0, .38), "paint", (.35, 1, 1))
    for x in (-.45, .45): b.cyl(.08, (x, -.26, .08), (x, .26, .08), "rubber")
    b.box((.62, .34, .08), (0, 0, .65), "dark"); b.motor(-.28, .02, 0, .82, .12, "dark")
    for x in (.12, .24): b.cyl(.085, (x, 0, .68), (x, 0, .94), "paint")
    b.tube([(.6, 0, .6), (.72, 0, .72), (.72, 0, 1.0), (.5, 0, 1.05)], .02, "dark")
def A03(b):
    b.box((2.4, 1.0, .14), (0, 0, .07), "dark"); b.box((2.3, .95, 1.15), (0, 0, .715), "yellow")
    for x in (-.65, -.05, .55): b.box((.5, .012, .85), (x, -.48, .70), "yellow")
    for i in range(9): b.box((.45, .014, .025), (-.65, -.488, .45+i*.055), "dark")
    b.box((.24, .02, .18), (.85, -.485, .95), "dark"); b.cyl(.08, (.8, 0, 1.29), (.8, 0, 1.5), "dark")
def A04(b):
    b.box((2.0, 1.0, .12), (0, 0, .06), "dark"); b.box((1.95, .96, 1.2), (0, 0, .72), "paint")
    for x in (-.65, 0, .65):
        b.cyl(.27, (x, 0, 1.32), (x, 0, 1.45), "paint", seg=48); b.cyl(.23, (x, 0, 1.45), (x, 0, 1.455), "rubber")
    for x in (-.64, 0, .64):
        for i in range(14): b.box((.55, .014, .025), (x, -.487, .25+i*.07), "dark")
def A05(b):
    for z, x in ((.485, 0), (-.485, 0)): b.box((1.0, .25, .03), (x, 0, z), "galv")
    for x in (.485, -.485): b.box((.03, .25, .94), (x, 0, 0), "galv")
    b.cyl(.10, (0, -.07, 0), (0, .09, 0), "dark")
    for i in range(7):
        a = i*2*math.pi/7
        b.tube([(.09*math.cos(a), 0, .09*math.sin(a)), (.41*math.cos(a+.3), 0, .41*math.sin(a+.3))], .045, "yellow", 8)
    for r in (.14, .24, .34, .44):
        b.tube([(r*math.cos(t), -.12, r*math.sin(t)) for t in (2*math.pi*i/48 for i in range(49))], .006, "dark", 8)
    for a in (0, .5, 1, 1.5):
        c, s = math.cos(a*math.pi), math.sin(a*math.pi); b.cyl(.008, (0, -.12, 0), (.48*c, -.12, .48*s), "dark")
def cabinet(b, w, d, h, plinth, mat, doors=1, lamps=True):
    if plinth: b.box((w, d, plinth), (0, 0, plinth/2), "dark")
    zc = plinth+(h-plinth)/2; b.box((w, d, h-plinth), (0, 0, zc), mat)
    dw = w/doors
    for i in range(doors):
        x = -w/2+dw*(i+.5)
        b.box((dw-.03, .012, h-plinth-.05), (x, -d/2-.006, zc), mat)
        b.box((.025, .025, .14), (x+dw*.36, -d/2-.024, zc), "rubber")
    if lamps:
        for i, m in enumerate(("red", "yellow", "brass")):
            x = -w/2+dw*.3+i*dw*.18; b.cyl(.022, (x, -d/2-.012, h*.72), (x, -d/2-.035, h*.72), m)
def B01(b): cabinet(b, 1.2, .5, 2.0, .10, "paint", 2); b.box((.3, .02, .2), (-.3, -.266, 1.7), "dark")
def B02(b): cabinet(b, .6, .22, .9, 0, "paint")
def B03(b):
    b.box((1.2, .9, .1), (0, 0, .05), "dark"); b.box((.9, .62, .95), (0, 0, .575), "paint")
    for side in (-1, 1):
        for i in range(8): b.box((.035, .14, .75), (-.37+i*.106, side*.38, .55), "paint")
    for x in (-.28, 0, .28):
        b.cyl(.035, (x, 0, 1.05), (x, 0, 1.35), "brass")
        for i in range(4): b.cyl(.06, (x, 0, 1.10+i*.055), (x, 0, 1.12+i*.055), "plastic")
def B04(b):
    cabinet(b, .4, .16, .4, 0, "paint", lamps=False)
    for x in (-.12, 0, .12): b.cyl(.025, (x, 0, -.06), (x, 0, 0), "rubber")
def B05(b):
    cabinet(b, .9, .4, 1.8, .10, "paint", 2, lamps=False)
    for i in range(6): b.cyl(.03, (-.33+i*.13, -.245, .0), (-.33+i*.13, -.245, .62), "rubber" if i % 2 else "galv")
def C01(b):
    b.cyl(P, (.02, 0, 0), (.98, 0, 0), "inox")
    b.flange((0, 0, 0), (-1, 0, 0)); b.flange((1, 0, 0), (1, 0, 0))
    b.cyl(.022, (.5, 0, P-.005), (.5, 0, P+.035), "inox"); b.thread((.5, 0, P+.035), (0, 0, 1), "GAUGE")
def C02(b):
    b.tube(arc(), P, "inox", 32); b.flange((0, 0, 0), (-1, 0, 0)); b.flange((S, 0, S), (0, 0, 1))
def C03(b):
    b.cyl(P, (.02, 0, 0), (2*S-.02, 0, 0), "inox"); b.cyl(P, (S, 0, 0), (S, 0, S-.02), "inox")
    b.flange((0, 0, 0), (-1, 0, 0)); b.flange((2*S, 0, 0), (1, 0, 0)); b.flange((S, 0, S), (0, 0, 1))
def C04(b):
    r = FL["DN80"]["pipe_od"]/2
    b.cyl(P, (.02, 0, 0), (.07, 0, 0), "inox"); b.cyl(P, (.07, 0, 0), (.18, 0, 0), "inox", r2=r)
    b.cyl(r, (.18, 0, 0), (.23, 0, 0), "inox")
    b.flange((0, 0, 0), (-1, 0, 0)); b.flange((S, 0, 0), (1, 0, 0), "DN80")
def C05(b):
    b.cyl(P, (.02, 0, 0), (2*S-.02, 0, 0), "inox"); b.cyl(P, (S, 0, -S+.02), (S, 0, S-.02), "inox")
    b.flange((0, 0, 0), (-1, 0, 0)); b.flange((2*S, 0, 0), (1, 0, 0))
    b.flange((S, 0, S), (0, 0, 1)); b.flange((S, 0, -S), (0, 0, -1))
def inline_ends(b): b.flange((0, 0, 0), (-1, 0, 0), mat="paint"); b.flange((S, 0, 0), (1, 0, 0), mat="paint")
def D01(b):
    inline_ends(b); b.cyl(P, (.02, 0, 0), (.23, 0, 0), "paint"); b.box((.11, .17, .24), (.125, 0, .08), "paint")
    b.cyl(.085, (.125, 0, .19), (.125, 0, .24), "paint")
    for y in (-.05, .05): b.box((.025, .018, .17), (.125, y, .325), "paint")
    b.box((.06, .14, .025), (.125, 0, .42), "paint"); b.cyl(.014, (.125, 0, .22), (.125, 0, .52), "inox")
    b.wheel((.125, 0, .46), .125, "blue")
def D02(b):
    inline_ends(b); b.cyl(.085, (.02, 0, 0), (.23, 0, 0), "blue"); b.cyl(.035, (.125, 0, .07), (.125, 0, .21), "blue")
    b.box((.09, .09, .02), (.125, 0, .21), "blue"); b.cyl(.012, (.125, 0, .21), (.125, 0, .27), "inox")
    b.box((.04, .30, .022), (.125, -.13, .27), "dark"); b.cyl(.018, (.125, -.30, .27), (.125, -.20, .27), "rubber")
def D03(b):  # angle relief valve: inlet bottom (-Z), outlet +X
    b.flange((0, 0, 0), (0, 0, -1), mat="paint", name="INLET")
    b.cyl(P, (0, 0, .02), (0, 0, S), "paint"); b.ball(.095, (0, 0, S), "paint")
    b.cyl(P, (0, 0, S), (S-.02, 0, S), "paint"); b.flange((S, 0, S), (1, 0, 0), mat="paint", name="OUTLET")
    b.cyl(.07, (0, 0, .30), (0, 0, .52), "brass"); b.cyl(.045, (0, 0, .52), (0, 0, .60), "brass"); b.cyl(.018, (0, 0, .60), (0, 0, .66), "red")
def D04(b):  # origin = thread seating face, stem below is engaged in the boss
    b.cyl(.0105, (0, 0, -.014), (0, 0, 0), "brass"); b.cyl(.016, (0, 0, 0), (0, 0, .03), "brass", seg=6)
    b.cyl(.009, (0, 0, .03), (0, 0, .05), "brass"); b.cyl(.052, (0, -.02, .10), (0, .02, .10), "inox", seg=48)
    b.cyl(.046, (0, -.021, .10), (0, -.02, .10), "lens", seg=48); b.box((.004, .001, .036), (0, -.022, .115), "red")
    b.thread((0, 0, 0), (0, 0, -1), "STEM")
def D05(b):
    inline_ends(b); b.cyl(.098, (.04, 0, 0), (.21, 0, 0), "blue"); b.cyl(.03, (.125, 0, .09), (.125, 0, .19), "blue")
    b.box((.15, .11, .11), (.125, 0, .24), "blue"); b.box((.09, .004, .05), (.125, -.057, .25), "dark")
def E01(b):
    for a in (45, 135, 225, 315):
        x, y = .34*math.cos(math.radians(a)), .34*math.sin(math.radians(a)); b.cyl(.04, (x, y, 0), (x, y, .55), "galv")
    b.cyl(.45, (0, 0, .5), (0, 0, 1.9), "inox", seg=64)
    for z in (.5, 1.9): b.ball(.45, (0, 0, z), "inox", (1, 1, .45))
    b.cyl(P, (0, 0, 2.08), (0, 0, 2.20), "inox"); b.flange((0, 0, 2.23), (0, 0, 1), name="TOP")
    b.cyl(P, (-.40, 0, .75), (-.55, 0, .75), "inox"); b.flange((-.58, 0, .75), (-1, 0, 0), name="SIDE")
def E02(b):
    for x in (-.65, .65): b.box((.18, .95, .42), (x, 0, .21), "dark")
    b.cyl(.55, (-.95, 0, .9), (.95, 0, .9), "inox", seg=64)
    for x in (-.95, .95): b.ball(.55, (x, 0, .9), "inox", (.35, 1, 1))
    b.cyl(P, (0, 0, 1.44), (0, 0, 1.55), "inox"); b.flange((0, 0, 1.58), (0, 0, 1), name="TOP")
    b.cyl(P, (1.1, 0, .65), (1.22, 0, .65), "inox"); b.flange((1.25, 0, .65), (1, 0, 0), name="END")
    for y in (-.62,):
        for x in (-.22, .22): b.cyl(.016, (x, y, 0), (x, y, 1.45), "yellow")
        for i in range(8): b.cyl(.012, (-.22, y, .18+i*.17), (.22, y, .18+i*.17), "yellow")
def E03(b):
    b.box((1.2, 1.0, .14), (0, 0, .07), "galv"); b.box((1.12, .92, .92), (0, 0, .62), "plastic")
    for x in (-.59, -.3, 0, .3, .59):
        for y in (-.49, .49): b.cyl(.011, (x, y, .14), (x, y, 1.12), "galv", seg=8)
    for y in (-.25, 0, .25):
        for x in (-.59, .59): b.cyl(.011, (x, y, .14), (x, y, 1.12), "galv", seg=8)
    for z in (.4, .7, 1.12):
        for y in (-.49, .49): b.cyl(.011, (-.59, y, z), (.59, y, z), "galv", seg=8)
        for x in (-.59, .59): b.cyl(.011, (x, -.49, z), (x, .49, z), "galv", seg=8)
    b.cyl(.09, (0, 0, 1.08), (0, 0, 1.15), "dark"); b.cyl(.04, (0, -.46, .24), (0, -.55, .24), "red")
def E04(b):
    b.box((.45, .45, .04), (0, 0, .02), "dark")
    for x in (-.14, .14): b.box((.04, .04, .38), (x, 0, .22), "dark")
    b.cyl(.19, (0, 0, .38), (0, 0, 1.25), "blue", seg=48); b.cyl(.22, (0, 0, 1.25), (0, 0, 1.30), "galv", seg=48)
    b.ball(.19, (0, 0, 1.30), "blue", (1, 1, .5))
    for side, n in ((-1, "IN"), (1, "OUT")):
        z = .55 if side < 0 else 1.05
        b.cyl(P, (side*.17, 0, z), (side*.30, 0, z), "blue"); b.flange((side*.33, 0, z), (side, 0, 0), name=n)
def E05(b):
    b.box((1.7, .7, .10), (0, 0, .05), "dark")
    for x in (-.55, -.08, .39):
        b.cyl(.19, (x, 0, .22), (x, 0, 1.45), "blue", seg=48)
        for z in (.22, 1.45): b.ball(.19, (x, 0, z), "blue", (1, 1, .5))
        b.cyl(.04, (x, 0, 1.52), (x, 0, 1.66), "inox")
    b.cyl(P, (-.77, 0, 1.66), (.60, 0, 1.66), "inox"); b.flange((-.80, 0, 1.66), (-1, 0, 0), name="IN")
    b.cyl(P, (-.77, .25, .30), (.60, .25, .30), "inox"); b.flange((-.80, .25, .30), (-1, 0, 0), name="OUT")
    b.box((.06, .06, 1.1), (.72, 0, .65), "dark"); b.box((.26, .14, .42), (.72, -.08, 1.15), "plastic")
def F01(b):
    for y in (-.17, .17):
        b.cyl(.30, (0, y-.012, .36), (0, y+.012, .36), "yellow", seg=48)
        for x in (-.24, .24): b.cyl(.018, (x, y*1.35, 0), (0, y*1.35, .36), "dark")
    b.cyl(.21, (0, -.155, .36), (0, .155, .36), "rubber"); b.cyl(.025, (0, -.25, .36), (0, .25, .36), "galv")
    for x in (-.24, .24): b.cyl(.018, (x, -.23, .018), (x, .23, .018), "dark")
def F02(b):
    for a in (90, 210, 330):
        b.cyl(.018, (.42*math.cos(math.radians(a)), .42*math.sin(math.radians(a)), .02), (0, 0, .55), "yellow")
    b.cyl(.022, (0, 0, .5), (0, 0, 1.55), "yellow"); b.cyl(.018, (-.28, 0, 1.55), (.28, 0, 1.55), "dark")
    for x in (-.24, .24):
        b.box((.32, .09, .24), (x, 0, 1.70), "dark"); b.box((.27, .008, .19), (x, -.048, 1.70), "lens")
def F03(b):
    cabinet(b, .5, .25, .65, 0, "red", lamps=False); b.cyl(.06, (0, -.14, .0), (0, -.17, .0), "yellow", seg=3)
def F04(b):
    b.box((.30, .02, .40), (0, .10, 0), "dark")
    for y in (-.09, .05): b.cyl(.27, (0, y-.01, 0), (0, y+.01, 0), "red", seg=48)
    b.cyl(.19, (0, -.08, 0), (0, .04, 0), "rubber"); b.cyl(.05, (0, -.13, 0), (0, .10, 0), "galv")
    b.tube([(.18, -.02, -.06), (.26, -.02, -.22), (.26, -.02, -.42)], .018, "rubber"); b.cyl(.025, (.26, -.02, -.50), (.26, -.02, -.42), "brass")
def F05(b): cabinet(b, .9, .45, 1.8, .08, "yellow", 2, lamps=False); b.cyl(.09, (-.22, -.235, 1.35), (-.22, -.245, 1.35), "dark", seg=3)

# ---------------- manifest data ----------------
GROUPS = {"A": "Industrial Machinery", "B": "Electrical Systems", "C": "Pipe Systems",
          "D": "Valves & Instruments", "E": "Industrial Storage", "F": "Utility Accessories"}
FLOOR = "Centre of footprint on floor (Z=0); front faces -Y"
WALL = "Centre of rear mounting face (Y=0); front faces -Y"
INL = "Centre of inlet flange face (port P1); run along +X"
# id: (name, pivot type, texture px, priority, connection note)
INFO = {
 "A01": ("Centrifugal Water Pump", "floor", 4096, "P1", "Suction DN100 PN16; discharge DN80 PN16 (use C04 to step to DN100)"),
 "A02": ("Industrial Air Compressor", "floor", 4096, "P2", "Compressed-air outlet, not part of DN pipe system"),
 "A03": ("Diesel Generator", "floor", 4096, "P2", "Exhaust and power outlet, not part of DN pipe system"),
 "A04": ("Industrial Cooling Unit", "floor", 4096, "P3", "No pipe ports proposed (review)"),
 "A05": ("Ventilation Fan", "wall", 2048, "P3", "Wall opening 1000 x 1000 mm"),
 "B01": ("Main Electrical Control Cabinet", "floor", 4096, "P2", "Cable entry from below"),
 "B02": ("Distribution Panel", "wall", 2048, "P2", "Wall mounted"),
 "B03": ("Transformer Unit", "floor", 4096, "P2", "Three top bushings"),
 "B04": ("Industrial Junction Box", "wall", 1024, "P3", "Three bottom cable glands"),
 "B05": ("Cable Distribution Cabinet", "floor", 2048, "P3", "Front cable conduits"),
 "C01": ("Straight Flanged Pipe", "inline", 2048, "P1", "2 x DN100 PN16; face-to-face 1000; G1/2 gauge boss at mid-span; plug is a separate child object, remove it to fit D04"),
 "C02": ("90 Degree Pipe Elbow", "inline", 2048, "P1", "2 x DN100 PN16; centre-to-face 250"),
 "C03": ("T-Junction Pipe", "inline", 2048, "P1", "3 x DN100 PN16; centre-to-face 250"),
 "C04": ("Pipe Reducer", "inline", 1024, "P1", "DN100 to DN80 PN16 concentric; face-to-face 250"),
 "C05": ("Cross Connector", "inline", 2048, "P1", "4 x DN100 PN16; centre-to-face 250"),
 "D01": ("Gate Valve", "inline", 2048, "P1", "2 x DN100 PN16; face-to-face 250"),
 "D02": ("Butterfly Valve", "inline", 2048, "P1", "2 x DN100 PN16 (double flanged); face-to-face 250"),
 "D03": ("Pressure Relief Valve", "inline", 2048, "P1", "Inlet (bottom) and outlet DN100 PN16; centre-to-face 250"),
 "D04": ("Pressure Gauge", "thread", 1024, "P1", "G1/2 bottom stem; seats on C01 gauge boss; dial 100"),
 "D05": ("Flow Meter", "inline", 2048, "P1", "2 x DN100 PN16; face-to-face 250"),
 "E01": ("Vertical Pressure Tank", "floor", 4096, "P2", "Top and side DN100 PN16"),
 "E02": ("Horizontal Storage Tank", "floor", 4096, "P2", "Top and end DN100 PN16"),
 "E03": ("Chemical Storage Container", "floor", 2048, "P3", "IBC-style; bottom drain, not DN system"),
 "E04": ("Industrial Filter Housing", "floor", 2048, "P2", "Inlet and outlet DN100 PN16"),
 "E05": ("Water Treatment Vessel", "floor", 4096, "P3", "Inlet and outlet DN100 PN16"),
 "F01": ("Cable Reel", "floor", 2048, "P3", "Free standing"),
 "F02": ("Industrial Work Light", "floor", 2048, "P3", "Free standing tripod"),
 "F03": ("Emergency Power Box", "wall", 1024, "P3", "Wall mounted"),
 "F04": ("Wall-mounted Hose Reel", "wall", 2048, "P3", "Wall mounted"),
 "F05": ("Industrial Safety Cabinet", "floor", 2048, "P3", "Free standing"),
}
PIV = {"floor": FLOOR, "wall": WALL, "inline": INL, "thread": "Thread seating face; stem along -Z"}

def coll(name, parent):
    c = bpy.data.collections.new(name); parent.children.link(c); return c

scene = bpy.context.scene; scene.name = "ST001_Assets"
scene.unit_settings.system = "METRIC"; scene.unit_settings.scale_length = 1.0; scene.unit_settings.length_unit = "METERS"
gcolls = {g: coll(f"ST001_{g}_{n.replace(' & ', '_').replace(' ', '_')}", scene.collection) for g, n in GROUPS.items()}
rows, objs, acolls = [], {}, {}
for aid, (name, piv, tex, prio, conn) in INFO.items():
    b = Build(); globals()[aid](b)
    bmesh.ops.recalc_face_normals(b.bm, faces=b.bm.faces)
    co = [v.co for v in b.bm.verts]
    lo = V([min(c[i] for c in co) for i in range(3)]); hi = V([max(c[i] for c in co) for i in range(3)])
    off = V((0, 0, 0))
    if piv == "floor": off = V((-(lo.x+hi.x)/2, -(lo.y+hi.y)/2, -lo.z))
    if piv == "wall": off = V((-(lo.x+hi.x)/2, -hi.y, -(lo.z+hi.z)/2))
    bmesh.ops.translate(b.bm, verts=b.bm.verts, vec=off)
    short = name.replace(" ", "").replace("-", "")
    me = bpy.data.meshes.new(f"SM_ST001_{aid}_{short}"); b.bm.to_mesh(me); b.bm.free()
    for k in MKEYS: me.materials.append(M[k])
    ob = bpy.data.objects.new(me.name, me)
    c = coll(f"ST001_{aid}_{short}", gcolls[aid[0]]); c.objects.link(ob); acolls[aid] = c
    used = sorted({p.material_index for p in me.polygons})
    # drop unused slots so each asset imports only its own materials
    remap = {old: new for new, old in enumerate(used)}
    idx = [remap[p.material_index] for p in me.polygons]
    me.materials.clear()
    for i in used: me.materials.append(M[MKEYS[i]])
    me.polygons.foreach_set("material_index", idx)
    if aid == "C01":  # removable plug: hide or delete it when D04 is installed
        pb = Build(); pb.cyl(.016, (0, 0, 0), (0, 0, .012), "brass", seg=6)
        bmesh.ops.recalc_face_normals(pb.bm, faces=pb.bm.faces)
        pm = bpy.data.meshes.new("SM_ST001_C01_GaugePlug"); pb.bm.to_mesh(pm); pb.bm.free()
        pm.materials.append(M["brass"])
        for p in pm.polygons: p.material_index = 0
        plug = bpy.data.objects.new(pm.name, pm); c.objects.link(plug); plug.parent = ob; plug.location = (.5, 0, P+.035)
    ports = []
    for pname, pos, out, up, dn in b.ports:
        e = bpy.data.objects.new(f"SOCKET_{aid}_{pname}", None); e.empty_display_type = "ARROWS"; e.empty_display_size = .08
        x = out.normalized(); z = (up - x*up.dot(x)).normalized(); y = z.cross(x)
        c.objects.link(e); e.parent = ob
        e.matrix_local = Matrix.Translation(pos+off) @ Matrix((x, y, z)).transposed().to_4x4()
        e["standard"] = "G1/2" if dn == "G1/2" else f"{dn} PN16"
        ports.append(dict(name=pname, standard=e["standard"], position_mm=[round(q*1000, 1) for q in pos+off], outward=[round(q) for q in out]))
    size = [round((hi[i]-lo[i])*1000) for i in range(3)]
    ob["asset_id"] = aid; ob["asset_name"] = name; ob["stage"] = "01 proxy blockout"
    g = "ABCDEF".index(aid[0]); n = int(aid[1:])-1
    ob.location = (n*3.2, -g*2.8, 0)
    objs[aid] = ob
    mats = [M[MKEYS[i]].name for i in used]
    rows.append(dict(asset_id=aid, asset_name=name, category=GROUPS[aid[0]], object_name=ob.name,
        width_x_mm=size[0], depth_y_mm=size[1], height_z_mm=size[2], dimension_status="PROPOSED",
        dimension_basis=("Custom modular dimension (proposed), not an industry face-to-face standard" if aid[0] in "CD" and aid != "D04" else "Proposed blockout size"),
        main_materials=mats, pivot_origin=PIV[piv], connection=conn, ports=ports,
        texture_resolution_px=tex, modeling_priority=prio))

json.dump(dict(product="ST001 Industrial Utility Props Pack - Factory Systems Edition", stage="01 Master Design Foundation (draft)",
    units="millimetres",
    standards_status="DN100/DN80 PN16 flange values are provisional and have not been verified against a standard document. No EN 1092-1 compliance is claimed.", dimension_note="All values are proposed; bounding box of the proxy blockout.",
    flange_standard={k: {**{a: (round(v*1000, 1) if isinstance(v, float) else v) for a, v in f.items()}, "first_hole_deg": FIRST_HOLE_DEG} for k, f in FL.items()},
    assets=rows), open(f"{ROOT}/ST001_Asset_Manifest_Draft.json", "w"), indent=2)
with open(f"{ROOT}/ST001_Asset_Manifest_Draft.csv", "w", newline="") as fh:
    keys = list(rows[0]); w = csv.DictWriter(fh, keys); w.writeheader()
    for r in rows:
        r = dict(r); r["main_materials"] = "; ".join(r["main_materials"])
        r["ports"] = "; ".join(f"{p['name']} {p['standard']}" for p in r["ports"]); w.writerow(r)

# ---------------- catalog scene: scaled display instances of the true-size assets ----------------
cat = bpy.data.scenes.new("ST001_Catalog"); cat.unit_settings.system = "METRIC"
CW, CH = 1.0, 1.32  # cell size
TILT = math.radians(18)
for aid, ob in objs.items():
    g = "ABCDEF".index(aid[0]); n = int(aid[1:])-1
    col = n + 5*(g % 2); row = g//2
    pts = [V(c) for c in ob.bound_box]
    rot = Matrix.Rotation(TILT, 4, "X") @ Matrix.Rotation(math.radians(32), 4, "Z")
    pr = [rot @ p for p in pts]
    mn = V([min(p[i] for p in pr) for i in range(3)]); mx = V([max(p[i] for p in pr) for i in range(3)])
    s = min(.82*CW/(mx.x-mn.x), .80/(mx.z-mn.z))
    target = V(((col-4.5)*CW + (.12 if col >= 5 else -.12), 0, (1-row)*CH + .08))
    inst = bpy.data.objects.new(f"CAT_{aid}", ob.data); cat.collection.objects.link(inst)
    inst.matrix_world = Matrix.Translation(target - (mn+mx)/2*s) @ rot @ Matrix.Scale(s, 4)
    for ch in (k for k in ob.children if k.type == "MESH"):
        extra = bpy.data.objects.new(f"CAT_{ch.name}", ch.data); cat.collection.objects.link(extra)
        extra.matrix_world = inst.matrix_world @ Matrix.Translation(ch.location)

def camera(sc, name, loc, target, ortho=None, lens=50):
    c = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, c); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (V(target)-V(loc)).to_track_quat("-Z", "Y").to_euler()
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    else: c.lens = lens
    return o
cat.camera = camera(cat, "CAM_Catalog", (0, -20, 0), (0, 0, 0), ortho=10.8)

def lighting(sc, wname, strength):
    w = bpy.data.worlds.new(wname); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.55, .58, .62, 1); bg.inputs["Strength"].default_value = strength
    sc.world = w
    for n, e, col, rx, rz in (("Key", 2.6, (1, .96, .9), 48, -35), ("Fill", .9, (.82, .88, 1), 62, 55), ("Rim", 1.8, (1, 1, 1), -50, 20)):
        l = bpy.data.lights.new(f"L_{wname}_{n}", "SUN"); l.energy = e; l.color = col; l.angle = math.radians(12)
        o = bpy.data.objects.new(l.name, l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 7680, 4320
lighting(cat, "Catalog", .55); lighting(scene, "Preview", .6)

scene.camera = camera(scene, "CAM_Hero", (-6.5, -26, 13), (6.4, -7, .3), lens=55)
for n, d in (("Front", (0, -1, 0)), ("Back", (0, 1, 0)), ("Side", (1, 0, 0)), ("Top", (0, 0, 1))):
    camera(scene, f"CAM_Ortho_{n}", V(d)*12, (0, 0, 0), ortho=3)
for i, g in enumerate("ABCDEF"):
    camera(scene, f"CAM_Detail_{g}", (6.4, -i*2.8-11, 5), (6.4, -i*2.8, .6), lens=50)

bpy.context.window.scene = scene
bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/ST001_Master_Design.blend", compress=True)

# material library
for m in M.values():
    m.use_fake_user = True; m.asset_mark(); m.asset_data.description = "ST001 Stage 01 base PBR values (no textures yet)"
bpy.data.libraries.write(f"{ROOT}/ST001_Material_Library.blend", set(M.values()), fake_user=True, compress=True)
print("assets", len(rows), "materials", len(M))
for r in rows: print(r["asset_id"], r["width_x_mm"], r["depth_y_mm"], r["height_z_mm"], len(r["ports"]))
