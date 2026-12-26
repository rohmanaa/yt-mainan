"""SHADOW PROTOCOL - Stage 01 builder. Run: python build_shadow_protocol.py  (bpy 5.0)
Axes: nose = -Y direction (y=0 at nose), tail = +Y, up = +Z, metres."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1.0

top = bpy.data.collections.new("SHADOW_PROTOCOL"); sc.collection.children.link(top)
C = {}
for n in ["01_Fuselage","02_Cockpit","03_Armor_Panels","04_Main_Rotor","05_Tail_Assembly","06_Tail_Fan",
          "07_Landing_Gear","08_Engine_Housing","09_Lighting","10_Materials","11_Studio"]:
    C[n[:2]] = bpy.data.collections.new(n); (top if n[:2] != "11" else sc.collection).children.link(C[n[:2]])

def mat(name, col, metal=0.0, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*col, 1); return m
GRA = mat("SP_Graphite_Matte", (0.045,0.052,0.063), .55, .48)
TIT = mat("SP_Titanium_Metallic", (0.30,0.32,0.35), .9, .34)
DRK = mat("SP_Dark_SemiGloss", (0.016,0.019,0.025), .7, .3)
CRB = mat("SP_Carbon_Fiber", (0.02,0.02,0.022), .3, .4)
GLS = mat("SP_DarkBlue_Glass", (0.008,0.045,0.11), .6, .05)
CYN = mat("SP_Cyan_Emissive", (0.0,0.65,1.0), 0, .4, 6)
AMB = mat("SP_Amber_Emissive", (1.0,0.32,0.0), 0, .4, 5)
nt = CRB.node_tree; chk = nt.nodes.new("ShaderNodeTexChecker"); tc = nt.nodes.new("ShaderNodeTexCoord")
chk.inputs["Scale"].default_value = 28; chk.inputs["Color1"].default_value = (.012,.012,.014,1); chk.inputs["Color2"].default_value = (.055,.058,.065,1)
nt.links.new(tc.outputs["Object"], chk.inputs["Vector"]); nt.links.new(chk.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])

def obj(name, verts, faces, m, col, bevel=0.0, origin=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C[col].objects.link(o); me.materials.append(m)
    o_ = Vector(origin) if origin else sum((Vector(v) for v in verts), Vector())/len(verts)
    me.transform(Matrix.Translation(-o_)); o.location = o_
    if smooth:
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(35))
    if bevel:
        md = o.modifiers.new("Bevel", 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    return o

def loft(name, rings, m, col, **kw):
    n = len(rings[0]); V = [v for r in rings for v in r]; F = []
    for i in range(len(rings)-1):
        for j in range(n):
            a=i*n+j; b=i*n+(j+1)%n; F.append((a,b,b+n,a+n))
    F.append(tuple(range(n))[::-1]); F.append(tuple(range((len(rings)-1)*n, len(rings)*n)))
    return obj(name, V, F, m, col, **kw)

# ---------- fuselage surface ----------
# y, half-width, z-bottom, z-top
ST = [(0.85,.50,.82,1.38),(1.5,.82,.72,1.78),(2.3,1.08,.66,2.18),(3.2,1.22,.62,2.46),(4.2,1.30,.62,2.52),
      (5.6,1.30,.66,2.52),(6.8,1.08,.82,2.46),(7.7,.70,1.20,2.36),(8.5,.34,1.62,2.22)]
PROF = [(0,0),(.62,0),(.90,.17),(1.0,.42),(.88,.68),(.56,.91),(0,1.0)]   # (x/hw, z/h): keel -> spine
def station(y):
    if y <= ST[0][0]: return ST[0][1:]
    for a,b in zip(ST,ST[1:]):
        if y <= b[0]:
            t=(y-a[0])/(b[0]-a[0]); return tuple(a[i]+(b[i]-a[i])*t for i in (1,2,3))
    return ST[-1][1:]
def P(y,k,side=1,off=0.0):
    w,zb,zt = station(y); i=min(int(k),5); t=k-i
    fx = PROF[i][0]+(PROF[i+1][0]-PROF[i][0])*t; fz = PROF[i][1]+(PROF[i+1][1]-PROF[i][1])*t
    p = Vector((side*w*fx, y, zb+(zt-zb)*fz))
    d = Vector((p.x/max(w,.01)**2, 0, (p.z-(zb+zt)/2)/(((zt-zb)/2)**2))).normalized()
    return p + d*off

loft("Fuselage_Body", [[P(y,k,1) for k in range(7)] + [P(y,k,-1) for k in range(5,0,-1)] for y,*_ in ST], GRA, "01", bevel=.02)

def nose_ring(y,w,zb,zt):
    return [Vector((s*w*PROF[k][0], y, zb+(zt-zb)*PROF[k][1])) for s,ks in ((1,range(7)),(-1,range(5,0,-1))) for k in ks]
loft("Nose_Assembly", [nose_ring(0,.10,.98,1.12), nose_ring(.32,.30,.90,1.22), nose_ring(.86,.515,.81,1.39)], TIT, "01", bevel=.015)

def shell(name, ys, kl, side, m, col, off=.035, th=.03, bevel=.008):
    """panel following the hull: ys = stations, kl(y)->(k0,k1)"""
    full = sorted(set(ys)|{s[0] for s in ST if ys[0]<s[0]<ys[-1]})
    rows=[]
    for y in full:
        k0,k1 = kl(y)
        ks = [k0] + [k for k in range(1,6) if k0 < k < k1]
        ks += [k1]
        while len(ks) < 6: 
            g = max(range(len(ks)-1), key=lambda i: ks[i+1]-ks[i]); ks.insert(g+1,(ks[g]+ks[g+1])/2)
        rows.append([P(y,k,side,off) for k in ks[:6]])
    V=[v for r in rows for v in r]; F=[]
    for i in range(len(rows)-1):
        for j in range(5):
            a=i*6+j; F.append((a,a+1,a+7,a+6))
    o = obj(name,V,F,m,col)
    s = o.modifiers.new("Solidify",'SOLIDIFY'); s.thickness=th; s.offset=0; s.use_even_offset=False
    if bevel: md=o.modifiers.new("Bevel",'BEVEL'); md.width=bevel; md.limit_method='ANGLE'
    return o
def lerp(pts):
    def f(y):
        if y<=pts[0][0]: return pts[0][1]
        for a,b in zip(pts,pts[1:]):
            if y<=b[0]: return a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0])
        return pts[-1][1]
    return f

def line(name, pts, r, m, col):
    cu = bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; cu.use_fill_caps=True
    s = cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,v in zip(s.points,pts): p.co=(*v,1)
    o = bpy.data.objects.new(name,cu); C[col].objects.link(o); cu.materials.append(m); return o

# ---------- cockpit ----------
lo = lerp([(1.05,4.6),(2.0,3.7),(3.0,3.45),(3.9,3.9)]); hi = lerp([(1.05,6),(3.2,6),(3.9,4.9)])
for side,tag in ((1,"L"),(-1,"R")):
    ys=[1.05,1.5,2.0,2.3,2.7,3.2,3.55,3.9]
    shell(f"Canopy_Glass_{tag}", ys, lambda y:(lo(y),hi(y)), side, GLS, "02", off=.025, th=.02, bevel=0)
    line(f"Canopy_Frame_Lower_{tag}", [P(y,lo(y),side,.045) for y in ys], .032, DRK, "02")
    line(f"Canopy_Frame_Rear_{tag}", [P(3.9,k,side,.045) for k in (lo(3.9),4,4.5,4.9)]+[P(3.55,hi(3.55),side,.045),P(3.2,6,side,.045)], .032, DRK,"02")
    for n,y in (("A",2.0),("B",2.9)):
        line(f"Canopy_Frame_{n}_{tag}", [P(y,k,side,.045) for k in [lo(y),4,4.5,5,5.5,6]], .028, DRK, "02")
line("Canopy_Frame_Center",[P(y,6,1,.05) for y in (1.05,1.5,2.3,3.2)], .028, DRK, "02")

# ---------- armor ----------
for side,tag in ((1,"L"),(-1,"R")):
    A = lambda n,ys,k,m,o=.045: shell(f"Armor_{n}_{tag}", ys, k, side, m, "03", off=o, th=.045)
    A("Nose_Cheek",[.9,1.5,2.3,3.0], lambda y:(lerp([(.9,2.1),(3,1.7)])(y), lerp([(.9,4.3),(2,3.45),(3,3.2)])(y)), TIT)
    A("Door_Upper",[3.95,4.5,5.1], lambda y:(lerp([(3.95,3.0),(5.1,3.3)])(y), lerp([(3.95,4.7),(5.1,5.2)])(y)), TIT)
    A("Side_Mid",[3.1,4.2,5.6,6.3], lambda y:(1.6, lerp([(3.1,3.0),(4.2,2.75),(6.3,3.1)])(y)), GRA, .07)
    A("Aft_Shoulder",[5.2,5.6,6.8,7.6], lambda y:(lerp([(5.2,3.4),(7.6,2.6)])(y), lerp([(5.2,5.0),(7.6,4.2)])(y)), TIT)
    A("Belly_Skirt",[2.4,3.4,4.6,5.6], lambda y:(1.02,1.55), DRK)
    A("Keel_Carbon",[2.0,3.2,4.2,5.6,6.5], lambda y:(.15,.92), CRB, .03)
    A("Lower_Aft",[5.8,6.8,7.6], lambda y:(1.15,2.45), DRK)
    for n,pts in (("Seam_A",[(y,3.0) for y in (3.0,3.9,4.6)]),("Seam_B",[(5.3,1.7),(6.0,2.9),(6.7,2.9)])):
        line(f"Armor_{n}_{tag}", [P(y,k,side,.1) for y,k in pts], .012, DRK, "03")
    for i,(y,k) in enumerate([(4.05,3.2),(4.95,3.45),(4.05,4.55),(4.95,5.0),(5.45,3.6),(7.3,2.9)]):
        p=P(y,k,side,.085); line(f"Fastener_{tag}_{i}", [p, p+Vector((side*.012,0,0))], .022, DRK, "03")

# ---------- engine housing + intakes ----------
def cowl(y,w,zb,zt):
    return [Vector((x,y,z)) for x,z in ((-w,zb),(w,zb),(w*.96,zb+(zt-zb)*.55),(w*.6,zt),(-w*.6,zt),(-w*.96,zb+(zt-zb)*.55))]
loft("Engine_Housing", [cowl(3.0,.40,2.34,2.54),cowl(3.55,.82,2.30,2.86),cowl(5.6,.86,2.28,2.90),cowl(6.7,.62,2.24,2.74),cowl(7.6,.30,2.12,2.42)], GRA, "08", bevel=.035)
loft("Engine_TopCover", [cowl(4.6,.44,2.86,2.93),cowl(5.0,.48,2.86,3.05),cowl(6.0,.34,2.80,2.98),cowl(6.5,.20,2.76,2.82)], TIT, "08", bevel=.02)
for s,tag in ((1,"L"),(-1,"R")):
    def plate(name, pts, x, m, col="08", th=.06):
        V=[Vector((s*x,y,z)) for y,z in pts]+[Vector((s*(x+th),y,z)) for y,z in pts]; n=len(pts)
        obj(name, V, [tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)], m, col, bevel=.012)
    plate(f"Intake_Upper_{tag}", [(3.65,2.42),(4.05,2.74),(5.2,2.74),(4.85,2.42)], .83, DRK)
    for i in range(4):
        y=3.98+i*.24; line(f"Intake_Upper_Louver_{tag}_{i}", [(s*.9,y,2.45),(s*.9,y+.25,2.71)], .022, TIT, "08")
    plate(f"Intake_Side_Frame_{tag}", [(4.95,1.42),(5.2,2.02),(6.35,2.02),(6.15,1.42)], 1.22, DRK, th=.13)
    for i in range(4):
        z=1.52+i*.13; line(f"Intake_Side_Louver_{tag}_{i}", [(s*1.37,5.15,z),(s*1.37,6.12,z)], .024, TIT, "08")

# ---------- tail ----------
def oct_ring(y,w,zc,h):
    return [Vector((w*math.cos(a),y,zc+h*math.sin(a))) for a in [math.pi/8+i*math.pi/4 for i in range(8)]]
loft("Tail_Boom", [oct_ring(7.9,.50,1.92,.46), oct_ring(9.2,.30,2.02,.30), oct_ring(10.3,.23,2.02,.25), oct_ring(11.0,.24,2.02,.34)], GRA, "05", bevel=.02)
CY,CZ = 11.9, 1.95
K = .87  # duct/fan radial scale
def revolve(name, prof, m, col, n=40, a0=0, a1=2*math.pi, smooth=True):
    closed = abs(a1-a0-2*math.pi)<1e-6; steps = n if closed else n+1; k=len(prof); V=[]
    for i in range(steps):
        a=a0+(a1-a0)*i/n; V += [Vector((x, CY+r*K*math.cos(a), CZ+r*K*math.sin(a))) for x,r in prof]
    F=[]
    for i in range(n):
        for j in range(k):
            a=i*k+j; b=i*k+(j+1)%k; c=((i+1)%steps)*k+(j+1)%k; d=((i+1)%steps)*k+j; F.append((a,b,c,d))
    if not closed: F += [tuple(range(k)), tuple(range((steps-1)*k, steps*k))]
    return obj(name,V,F,m,col,origin=(0,CY,CZ),smooth=smooth)
revolve("Fan_Duct", [(-.30,.76),(-.34,.90),(-.24,1.06),(.24,1.06),(.34,.90),(.30,.76)], GRA, "05")
for s,tag in ((1,"L"),(-1,"R")):
    revolve(f"Fan_Duct_Trim_{tag}", [(s*.29,.92),(s*.36,.93),(s*.33,1.00),(s*.28,.99)], TIT, "05")
    revolve(f"Fan_Light_Ring_{tag}", [(s*.325,.775),(s*.355,.775),(s*.355,.825),(s*.325,.825)], CYN, "09", n=24, a0=math.radians(-85), a1=math.radians(55))
revolve("Fan_Hub", [(-.22,0.001),(-.22,.20),(-.12,.25),(.12,.25),(.22,.20),(.22,0.001)], DRK, "06", n=24)
for i in range(11):
    a=2*math.pi*i/11; R=Matrix.Rotation(a,4,'X'); c=Vector((0,CY,CZ)); R=R@Matrix.Scale(K,4)@Matrix.Diagonal((1/K,1,1,1))
    pts=[(-.07,-.05,.22),(.05,.07,.22),(.08,.13,.775),(-.08,-.11,.775)]
    V=[c+R@Vector(p) for p in pts]+[c+R@(Vector(p)+Vector((.03,0,0))) for p in pts]
    obj(f"Fan_Blade_{i+1:02d}", V, [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], TIT, "06", origin=(0,CY,CZ))
for i,a in enumerate((90,210,330)):
    r=math.radians(a); line(f"Fan_Stator_{i+1}", [(-.2,CY,CZ),(-.2,CY+.78*K*math.cos(r),CZ+.78*K*math.sin(r))], .03, DRK, "06")
def slab(name, yz, t, m, col="05", x=0):
    n=len(yz); V=[Vector((x-t/2,y,z)) for y,z in yz]+[Vector((x+t/2,y,z)) for y,z in yz]
    return obj(name,V,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,col,bevel=.035)
slab("Tail_Fin", [(11.05,2.72),(12.35,3.40),(12.98,3.40),(12.62,2.50),(11.9,2.80)], .16, GRA)
slab("Tail_Fin_Leading_Armor", [(11.2,2.78),(12.3,3.375),(12.55,3.37),(11.6,2.79)], .2, TIT)
slab("Tail_Ventral_Skeg", [(11.3,1.20),(12.0,1.07),(12.65,.95),(12.35,1.20)], .14, DRK)
slab("Tail_Boom_Fairing", [(8.9,2.25),(11.1,2.26),(11.2,2.6),(10.4,2.42)], .12, TIT)
for s,tag in ((1,"L"),(-1,"R")):
    pts=[(.2,9.7),(1.05,10.35),(1.05,10.75),(.2,10.5)]
    V=[Vector((s*x,y,z)) for z in (1.98,2.06) for x,y in pts]
    obj(f"Stabilizer_{tag}",V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],GRA,"05",bevel=.02)
    slab(f"Stabilizer_Endplate_{tag}", [(10.3,1.86),(10.55,2.3),(10.85,2.3),(10.75,1.86)], .06, TIT, x=s*1.07)

# ---------- main rotor ----------
HY, HZ = 4.0, 3.22
def cyl(name, p0, p1, r, m, col, n=24, origin=None, r1=None):
    p0,p1=Vector(p0),Vector(p1); d=(p1-p0).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); r1=r if r1 is None else r1
    V=[p+(u*math.cos(2*math.pi*i/n)+v*math.sin(2*math.pi*i/n))*q for p,q in ((p0,r),(p1,r1)) for i in range(n)]
    F=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n)),tuple(range(n,2*n))]
    return obj(name,V,F,m,col,bevel=min(.015,r*.2),origin=origin,smooth=True)
cyl("Rotor_Fairing",(0,HY,2.78),(0,HY,2.98),.46,GRA,"04",r1=.30)
cyl("Rotor_Mast",(0,HY,2.9),(0,HY,3.16),.14,DRK,"04")
cyl("Rotor_Hub",(0,HY,3.12),(0,HY,3.28),.44,DRK,"04")
cyl("Rotor_Hub_Light",(0,HY,3.245),(0,HY,3.27),.455,CYN,"09")
cyl("Rotor_Hub_Cap",(0,HY,3.28),(0,HY,3.34),.50,TIT,"04",r1=.40)
cyl("Rotor_Hub_Dome",(0,HY,3.34),(0,HY,3.40),.40,GRA,"04",r1=.14)
for i in range(4):
    a=math.radians(45+90*i); d=Vector((math.cos(a),math.sin(a),0)); q=Vector((-d.y,d.x,0)); h=Vector((0,HY,HZ))
    cyl(f"Blade_Grip_{i+1}", h+d*.36, h+d*1.05, .085, TIT, "04")
    cyl(f"Pitch_Link_{i+1}", h+d*.5+q*.14+Vector((0,0,-.32)), h+d*.6+q*.1, .022, TIT, "04", n=8)
    def blade(name, r0, r1, m, th, c0, c1):
        V=[h+d*r+q*s*c/2+Vector((0,0,z)) for r,c in ((r0,c0),(r1,c1)) for s,z in ((-1,0),(-.3,th),(1,0),(-.3,-th*.6))]
        F=[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]+[(0,1,2,3),(4,5,6,7)]
        return obj(name,V,F,m,"04",origin=tuple(h))
    b=blade(f"Rotor_Blade_{i+1}",.95,6.62,DRK,.035,.34,.34)
    t=blade(f"Rotor_Blade_{i+1}_Tip",6.62,7.0,AMB,.03,.34,.20); t.parent=b; t.matrix_parent_inverse=Matrix.Translation(-b.location)

# ---------- landing gear ----------
def wheel(name, x, y, r, w):
    cyl(name+"_Tyre",(x-w/2,y,r),(x+w/2,y,r),r,GRA,"07")
    cyl(name+"_Rim",(x-w/2-.012,y,r),(x+w/2+.012,y,r),r*.55,TIT,"07")
    cyl(name+"_Cap",(x-w/2-.03,y,r),(x+w/2+.03,y,r),r*.17,DRK,"07")
for s,tag in ((-1,"R"),(1,"L")): wheel(f"Wheel_Nose_{tag}", s*.17, 1.85, .28, .18)
cyl("Nose_Axle",(-.2,1.85,.28),(.2,1.85,.28),.05,TIT,"07")
cyl("Nose_Strut_Lower",(0,1.85,.28),(0,1.95,.58),.06,TIT,"07")
cyl("Nose_Strut_Upper",(0,1.95,.54),(0,2.02,.82),.10,DRK,"07")
for s,tag in ((1,"L"),(-1,"R")):
    for i,x in enumerate((1.43,1.76)): wheel(f"Wheel_Main_{tag}_{i+1}", s*x, 6.0, .38, .26 if i==0 else .28)
    cyl(f"Main_Axle_{tag}",(s*1.4,6.0,.38),(s*1.8,6.0,.38),.065,TIT,"07")
    cyl(f"Main_Strut_Lower_{tag}",(s*1.6,6.0,.40),(s*1.24,5.75,.90),.075,TIT,"07")
    cyl(f"Main_Strut_Upper_{tag}",(s*1.32,5.8,.79),(s*.95,5.55,1.30),.12,DRK,"07")
    cyl(f"Main_Drag_Brace_{tag}",(s*1.55,6.0,.42),(s*.8,6.5,.95),.045,DRK,"07")
    # sponson / mount: outer face defines 3.2 m body width
    def sp(y,xo,zb,zt): return [Vector((s*x,y,z)) for x,z in ((.85,zb),(xo,zb+.08),(xo,zt-.1),(.85,zt))]
    loft(f"Gear_Sponson_{tag}", [sp(4.3,1.30,1.02,1.30),sp(4.9,1.60,.92,1.40),sp(6.0,1.60,.94,1.40),sp(6.6,1.05,1.10,1.34)], GRA,"07",bevel=.03)
    line(f"Light_Sponson_{tag}", [(s*1.615,5.05,1.14),(s*1.615,5.8,1.14)], .025, AMB, "09")
    # lights
    line(f"Light_Nose_Cyan_{tag}", [P(y,k,s,.11) for y,k in ((1.05,2.9),(1.6,2.75),(2.25,2.65))], .032, CYN, "09")
    line(f"Light_Chin_Amber_{tag}", [(s*.33,.36,.97),(s*.45,.66,.95)], .025, AMB, "09")
    line(f"Light_Belly_Amber_{tag}", [P(y,1.75,s,.09) for y in (2.55,3.15)], .022, AMB, "09")
    line(f"Light_Shoulder_Amber_{tag}", [P(y,4.0,s,.1) for y in (6.25,6.75)], .032, AMB, "09")
    line(f"Light_Duct_Amber_{tag}", [(s*.2,11.75,1.02),(s*.2,12.2,1.03)], .025, AMB, "09")
line("Light_Fin_Amber",[(0,12.4,3.375),(0,12.9,3.375)], .025, AMB, "09")

# ---------- studio ----------
def cam(name, loc, target, ortho=None, lens=70, up=None):
    c=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,c); C["11"].objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.lens=lens
    return o
M=(0,5.6,1.7)
cam("CAM_Front",(0,-40,1.7),(0,5,1.7),ortho=12); cam("CAM_Rear",(0,50,1.7),(0,5,1.7),ortho=12)
cam("CAM_Left",(40,5,1.7),(0,5,1.7),ortho=17); cam("CAM_Right",(-40,5,1.7),(0,5,1.7),ortho=17)
t=cam("CAM_Top",(0,5,50),(0,5,0),ortho=19); t.rotation_euler=(0,0,math.pi/2)
b=cam("CAM_Bottom",(0,5,-50),(0,5,0),ortho=19); b.rotation_euler=(math.pi,0,math.pi/2)
sc.camera=cam("CAM_Hero_34",(19.5,-12,6.0),(0,4.8,1.6),lens=62)
fl=obj("Studio_Floor",[(-600,-600,-.005),(600,-600,-.005),(600,600,-.005),(-600,600,-.005)],[(0,1,2,3)],mat("SP_Studio_Floor",(.012,.017,.027),.2,.3),"11")
w=bpy.data.worlds.new("SP_World"); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value=(.09,.12,.18,1); bg.inputs["Strength"].default_value=.9
for n,loc,e,size,col in (("Key",(10,-6,12),2200,7,(1,.97,.93)),("Fill",(-12,0,6),900,8,(.6,.75,1)),("Rim",(-5,17,9),2200,5,(.45,.7,1)),
                         ("Top",(0,6,13),1000,9,(1,1,1)),("Side",(14,9,5),900,6,(.8,.87,1))):
    l=bpy.data.lights.new("SP_"+n,'AREA'); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new("SP_"+n,l); C["11"].objects.link(o); o.location=loc; o.rotation_euler=(Vector(M)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True
sc.render.resolution_x=1600; sc.render.resolution_y=900
for scr in bpy.data.screens: pass
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Master.blend"), compress=True)
print("objects", len(bpy.data.objects))
