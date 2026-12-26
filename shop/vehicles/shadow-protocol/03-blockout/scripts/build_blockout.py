"""Stage 3 blockout. nose=-Y, tail=+Y, up=+Z, metres. All meshes closed, mostly quads."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=1.0
top=bpy.data.collections.new("SHADOW_PROTOCOL"); sc.collection.children.link(top); C={}
for n in ["01_Fuselage","02_Cockpit","03_Armor_Panels","04_Main_Rotor","05_Tail_Assembly","06_Tail_Fan","07_Landing_Gear","08_Engine_Housing","09_Blockout_Ref"]:
    C[n[:2]]=bpy.data.collections.new(n); top.children.link(C[n[:2]])
def mat(n,v):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(v,v,v,1); b.inputs["Roughness"].default_value=.55; return m
CLAY=mat("SP_Clay",.34); DARK=mat("SP_Clay_Dark",.09)
def finish(name,bm,col,m=CLAY,origin=None):
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o=bpy.data.objects.new(name,me); C[col].objects.link(o)
    if origin is None: origin=sum((v.co for v in me.vertices),Vector())/len(me.vertices)
    origin=Vector(origin); me.transform(Matrix.Translation(-origin)); o.location=origin
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(30)); return o
def strip_cap(bm,vs):
    n=len(vs)
    for i in range((n-1)//2):
        f=[vs[i],vs[i+1],vs[n-2-i],vs[n-1-i]]
        if len(set(f))==4 and vs[i+1]!=vs[n-2-i]: bm.faces.new(f)
        else: bm.faces.new(list(dict.fromkeys(f)))
def loft_bm(rings):
    bm=bmesh.new(); R=[[bm.verts.new(p) for p in r] for r in rings]; n=len(rings[0])
    for a,b in zip(R,R[1:]):
        for j in range(n): bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
    strip_cap(bm,R[0]); strip_cap(bm,R[-1]); return bm
def loft(name,rings,col,**kw): return finish(name,loft_bm(rings),col,**kw)
# ---- hull surface (unchanged from Stage 1) ----
ST=[(0.85,.50,.82,1.38),(1.5,.82,.72,1.78),(2.3,1.08,.66,2.18),(3.2,1.22,.62,2.46),(4.2,1.30,.62,2.52),
    (5.6,1.30,.66,2.52),(6.8,1.08,.82,2.46),(7.7,.70,1.20,2.36),(8.5,.34,1.62,2.22)]
PROF=[(0,0),(.62,0),(.90,.17),(1.0,.42),(.88,.68),(.56,.91),(0,1.0)]
def station(y):
    if y<=ST[0][0]: return ST[0][1:]
    for a,b in zip(ST,ST[1:]):
        if y<=b[0]:
            t=(y-a[0])/(b[0]-a[0]); return tuple(a[i]+(b[i]-a[i])*t for i in (1,2,3))
    return ST[-1][1:]
def P(y,k,side=1,off=0.0):
    w,zb,zt=station(y); i=min(int(k),5); t=k-i
    fx=PROF[i][0]+(PROF[i+1][0]-PROF[i][0])*t; fz=PROF[i][1]+(PROF[i+1][1]-PROF[i][1])*t
    p=Vector((side*w*fx,y,zb+(zt-zb)*fz))
    d=Vector((p.x/max(w,.01)**2,0,(p.z-(zb+zt)/2)/(((zt-zb)/2)**2))).normalized()
    return p+d*off
# upper + lower fuselage, split on the chine (k=2)
loft("Fuselage_Main",[[P(y,k,1) for k in (2,3,4,5,6)]+[P(y,k,-1) for k in (5,4,3,2)] for y,*_ in ST],"01")
loft("Lower_Fuselage",[[P(y,k,-1) for k in (2,1)]+[P(y,k,1) for k in (0,1,2)] for y,*_ in ST],"01")
def nose_ring(y,w,zb,zt):
    return [Vector((s*w*PROF[k][0],y,zb+(zt-zb)*PROF[k][1])) for s,ks in ((1,range(7)),(-1,range(5,0,-1))) for k in ks]
loft("Nose_Assembly",[nose_ring(0,.10,.98,1.12),nose_ring(.32,.30,.90,1.22),nose_ring(.6,.42,.855,1.31),nose_ring(.86,.515,.81,1.39)],"01")
def lerp(pts):
    def f(y):
        if y<=pts[0][0]: return pts[0][1]
        for a,b in zip(pts,pts[1:]):
            if y<=b[0]: return a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0])
        return pts[-1][1]
    return f
def shell_bm(ys,kl,side,inner,outer,ncol=12):
    """closed all-quad panel that follows the hull between offsets inner..outer"""
    full=sorted(set(ys)|{s[0] for s in ST if ys[0]<s[0]<ys[-1]})
    full=[v for a,b in zip(full,full[1:]) for v in ([a,(a+b)/2] if b-a>.35 else [a])]+[full[-1]]
    bm=bmesh.new(); G=[]
    for off in (inner,outer):
        g=[]
        for y in full:
            k0,k1=kl(y); g.append([bm.verts.new(P(y,k0+(k1-k0)*j/ncol,side,off)) for j in range(ncol+1)])
        G.append(g)
    I,O_=G; n=len(full)
    for g in G:
        for i in range(n-1):
            for j in range(ncol): bm.faces.new((g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]))
    edge=[(0,j) for j in range(ncol+1)]+[(i,ncol) for i in range(1,n)]+[(n-1,j) for j in range(ncol-1,-1,-1)]+[(i,0) for i in range(n-2,0,-1)]
    for (a,b),(c,d) in zip(edge,edge[1:]+edge[:1]): bm.faces.new((I[a][b],I[c][d],O_[c][d],O_[a][b]))
    return bm
def tube(name,pts,r,col,n=10,m=DARK):
    pts=[Vector(p) for p in pts]; rings=[]; up=Vector((1,0,0))
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u=t.orthogonal().normalized() if i==0 else (u-t*u.dot(t)).normalized(); v=t.cross(u)
        rings.append([p+(u*math.cos(2*math.pi*j/n)+v*math.sin(2*math.pi*j/n))*r for j in range(n)])
    return loft(name,rings,col,m=m)
# ---- cockpit ----
lo=lerp([(1.05,4.6),(2.0,3.7),(3.0,3.45),(3.9,3.9)]); hi=lerp([(1.05,5.98),(3.2,5.98),(3.9,4.9)])
for side,tag in ((1,"L"),(-1,"R")):
    for nm,ys in (("Windshield",[1.05,1.5,2.0]),("Side_Glass",[2.0,2.3,2.7,3.2,3.55,3.9])):
        finish(f"{nm}_{tag}",shell_bm(ys,lambda y:(lo(y),hi(y)),side,-.008,.022),"02",m=DARK)
    ys=[1.05,1.5,2.0,2.3,2.7,3.2,3.55,3.9]
    tube(f"Frame_Lower_{tag}",[P(y,lo(y),side,.028) for y in ys],.034,"02",m=CLAY)
    tube(f"Frame_Rear_{tag}",[P(3.9,k,side,.028) for k in (lo(3.9),4,4.5,4.9)]+[P(3.55,hi(3.55),side,.028),P(3.2,5.98,side,.028)],.034,"02",m=CLAY)
    tube(f"Frame_A_{tag}",[P(2.0,k,side,.028) for k in [lo(2.0),4,4.5,5,5.5,5.98]],.03,"02",m=CLAY)
    tube(f"Frame_B_{tag}",[P(2.9,k,side,.028) for k in [lo(2.9),4,4.5,5,5.5,5.98]],.03,"02",m=CLAY)
tube("Frame_Center",[P(y,6,1,.03) for y in (1.05,1.5,2.3,3.2)],.034,"02",m=CLAY)
# ---- armor (non-overlapping) ----
for side,tag in ((1,"L"),(-1,"R")):
    def A(n,ys,kl,out=.04): finish(f"Armor_{n}_{tag}",shell_bm(ys,kl,side,-.006,out),"03")
    A("Nose_Cheek",[.9,1.5,2.3,3.0],lambda y:(lerp([(.9,2.1),(3,1.7)])(y),lerp([(.9,4.2),(2,3.4),(3,3.2)])(y)))
    A("Door_Upper",[3.98,4.5,4.9],lambda y:(lerp([(3.98,3.0),(5.1,3.2)])(y),lerp([(3.98,4.3),(5.1,4.6)])(y)))
    A("Side_Mid",[3.1,3.65,4.25],lambda y:(1.62,lerp([(3.1,2.93),(4.25,2.75)])(y)))
    A("Aft_Shoulder",[6.42,6.8,7.6],lambda y:(lerp([(6.42,3.0),(7.6,2.6)])(y),lerp([(6.42,4.2),(7.6,4.0)])(y)))
    A("Belly_Skirt",[2.4,3.4,4.6,5.45],lambda y:(1.05,1.55))
    A("Keel",[2.3,3.2,4.2,5.6,6.3],lambda y:(.3,.92),.03)
    A("Lower_Aft",[6.68,7.1,7.6],lambda y:(1.15,2.4))
    # fuselage side intake with real recess
    bm=shell_bm([5.0,5.45,5.9,6.3],lambda y:(3.05,3.85),side,-.008,.12,ncol=6)
    bm.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    outer=[f for f in bm.faces if all((v.co-P(v.co.y,2.5,side)).length<9 for v in f.verts)]
    def is_outer(f):
        for v in f.verts:
            y=v.co.y; d=min((v.co-P(y,3.05+.8*j/6,side,.12)).length for j in range(7))
            if d>.004: return False
        return True
    face=[f for f in bm.faces if is_outer(f)]
    bmesh.ops.inset_region(bm,faces=face,thickness=.09,use_even_offset=True)
    for v in {v for f in face for v in f.verts}:
        w,zb,zt=station(v.co.y); v.co+=Vector((-side*.085,0,0))
    finish(f"Air_Intake_Side_{tag}",bm,"08",m=CLAY)
# ---- engine housing with recessed intake + exhaust ----
def cowl(y,w,zb,zt):
    mid=zb+(zt-zb)*.55
    return [Vector((x,y,z)) for x,z in ((-w,zb),(w,zb),(w*.96,mid),(w*.6,zt),(-w*.6,zt),(-w*.96,mid))]
CW=[(3.97,.45,2.34,2.56),(4.4,.82,2.30,2.86),(5.6,.86,2.28,2.90),(6.7,.66,2.24,2.76),(7.5,.40,2.14,2.50)]
bm=loft_bm([cowl(*c) for c in CW]); bm.normal_update()
def side_faces(y0,y1):
    return [f for f in bm.faces if abs(min(v.co.y for v in f.verts)-y0)<1e-4 and abs(max(v.co.y for v in f.verts)-y1)<1e-4 and abs(f.normal.x)>.7 and sum(v.co.z for v in f.verts)/len(f.verts)<2.6]
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
for y0,y1,dep in ((4.4,5.6,.14),(6.7,7.5,.11)):
    fs=side_faces(y0,y1); assert len(fs)==2,(y0,len(fs))
    bmesh.ops.inset_individual(bm,faces=fs,thickness=.07,use_even_offset=True)
    bm.normal_update()
    for f in fs:
        n=f.normal.copy(); r=bmesh.ops.extrude_discrete_faces(bm,faces=[f])["faces"][0]
        bmesh.ops.translate(bm,verts=r.verts[:],vec=-n*dep); r.material_index=0
finish("Engine_Housing",bm,"08")
loft("Engine_TopCover",[cowl(4.75,.44,2.84,2.93),cowl(5.1,.48,2.84,3.04),cowl(6.0,.34,2.76,2.98),cowl(6.5,.20,2.70,2.82)],"08")
# ---- main rotor ----
HY,HZ=4.0,3.22
def revolve(name,prof,col,axis,center,n=32,m=CLAY,origin=None,k=1.0):
    """closed profile [(axial, radius)]; radius 0 makes a pole"""
    bm=bmesh.new(); c=Vector(center); rings=[]
    for h,r in prof:
        if r==0: v=bm.verts.new(c+(Vector((0,0,h)) if axis=='Z' else Vector((h,0,0)))); rings.append([v]*n)
        else:
            rr=[]
            for i in range(n):
                a=2*math.pi*i/n
                p=Vector((r*math.cos(a),r*math.sin(a),h)) if axis=='Z' else Vector((h,r*k*math.cos(a),r*k*math.sin(a)))
                rr.append(bm.verts.new(c+p))
            rings.append(rr)
    closed = prof[0][1]!=0
    pairs=list(zip(rings,rings[1:]))+([(rings[-1],rings[0])] if closed else [])
    for a,b in pairs:
        for i in range(n):
            f=list(dict.fromkeys([a[i],a[(i+1)%n],b[(i+1)%n],b[i]])); bm.faces.new(f)
    return finish(name,bm,col,m=m,origin=origin if origin is not None else center)
HUB=(0,HY,0)
revolve("Rotor_Fairing",[(2.42,0),(2.42,.50),(2.62,.44),(2.98,.28),(2.98,0)],"04",'Z',HUB,origin=(0,HY,2.7))
revolve("Rotor_Mast",[(2.9,0),(2.9,.14),(3.16,.14),(3.16,0)],"04",'Z',HUB,m=DARK,origin=(0,HY,HZ))
revolve("Rotor_Hub",[(3.12,0),(3.12,.40),(3.15,.44),(3.27,.44),(3.29,.50),(3.33,.47),(3.34,.40),(3.385,.28),(3.40,.14),(3.40,0)],"04",'Z',HUB,origin=(0,HY,HZ))
for i in range(4):
    a=math.radians(45+90*i); d=Vector((math.cos(a),math.sin(a),0)); q=Vector((-d.y,d.x,0)); h=Vector((0,HY,HZ))
    def sec(r,w,t): return [h+d*r+q*x+Vector((0,0,z)) for x,z in ((-w,0),(-w*.35,t),(w*.45,t*.8),(w,0),(w*.45,-t*.5),(-w*.35,-t*.6))]
    o=loft(f"Blade_Grip_{i+1:02d}",[[h+d*r+q*s*math.cos(2*math.pi*j/12)+Vector((0,0,s*math.sin(2*math.pi*j/12))) for j in range(12)] for r,s in ((.36,.08),(.55,.095),(.9,.08),(1.05,.055))],"04",origin=h)
    loft(f"Rotor_Blade_{i+1:02d}",[sec(r,w,t) for r,w,t in ((.95,.11,.03),(1.3,.17,.038),(3.0,.17,.036),(5.0,.17,.033),(6.6,.17,.03),(7.0,.10,.018))],"04",m=DARK,origin=h)
# ---- tail ----
def oct_ring(y,w,zc,h): return [Vector((w*math.cos(a),y,zc+h*math.sin(a))) for a in [math.pi/8+i*math.pi/4 for i in range(8)]]
loft("Tail_Boom",[oct_ring(7.9,.50,1.92,.46),oct_ring(8.6,.40,1.97,.38),oct_ring(9.2,.30,2.02,.30),oct_ring(10.3,.23,2.02,.25),oct_ring(11.12,.24,2.02,.34)],"05")
CY,CZ,K=11.9,1.95,.87
revolve("Fan_Duct",[(-.30,.76),(-.34,.90),(-.24,1.06),(.24,1.06),(.34,.90),(.30,.76)],"05",'X',(0,CY,CZ),n=48,k=K)
def slab(name,yz,t,col="05",x=0):
    return loft(name,[[Vector((x+dx,y,z)) for y,z in yz] for dx in (-t/2,t/2)],col)
slab("Tail_Fin",[(11.05,2.72),(12.35,3.40),(12.98,3.40),(12.62,2.50),(11.9,2.80)],.18)
slab("Tail_Ventral_Skeg",[(11.3,1.20),(12.0,1.07),(12.65,.95),(12.35,1.20)],.14)
slab("Tail_Boom_Fairing",[(8.9,2.22),(11.1,2.22),(11.2,2.6),(10.4,2.42)],.12)
for s,tag in ((1,"L"),(-1,"R")):
    pts=[(.18,9.7),(1.05,10.35),(1.05,10.75),(.18,10.5)]
    loft(f"Stabilizer_{tag}",[[Vector((s*x,y,z)) for x,y in pts] for z in (1.98,2.06)],"05")
    slab(f"Stabilizer_Endplate_{tag}",[(10.3,1.86),(10.55,2.3),(10.85,2.3),(10.75,1.86)],.06,x=s*1.07)
FC=(0,CY,CZ)
revolve("Fan_Hub",[(-.22,0),(-.22,.20),(-.12,.25),(.12,.25),(.22,.20),(.22,0)],"06",'X',FC,n=24,m=DARK,k=K)
for i in range(11):
    R=Matrix.Rotation(2*math.pi*i/11,3,'X'); c=Vector(FC)
    def ring(r,y0,y1,x0,x1): return [c+R@Vector((x0,y0-.012,r)),c+R@Vector((x1,y1+.012,r)),c+R@Vector((x1+.03,y1,r)),c+R@Vector((x0+.03,y0,r))]
    loft(f"Fan_Blade_{i+1:02d}",[ring(.20,-.04,.05,-.07,.05),ring(.42,-.07,.08,-.075,.065),ring(.643,-.09,.10,-.08,.08)],"06",origin=FC)
for i,a in enumerate((90,210,330)):
    r=math.radians(a); tube(f"Fan_Stator_{i+1:02d}",[(-.2,CY,CZ),(-.2,CY+.68*math.cos(r),CZ+.68*math.sin(r))],.03,"05")
# ---- landing gear ----
def wheel(name,x,y,r,w):
    h=w/2
    revolve(name,[(-h-.025,0),(-h-.025,r*.17),(-h,r*.2),(-h,r*.55),(-h-.0,r*.62),(-h,r*.86),(-h*.6,r),(h*.6,r),(h,r*.86),(h,r*.62),(h,r*.55),(h,r*.2),(h+.025,r*.17),(h+.025,0)],"07",'X',(x,y,r),n=32,m=DARK)
def strut(name,p0,p1,r): return tube(name,[p0,p1],r,"07",n=16,m=CLAY)
for s,tag in ((-1,"R"),(1,"L")): wheel(f"Wheel_Nose_{tag}",s*.17,1.85,.28,.18)
strut("Nose_Axle",(-.2,1.85,.28),(.2,1.85,.28),.05)
strut("Nose_Strut_Lower",(0,1.85,.28),(0,1.95,.58),.055)
strut("Nose_Strut_Upper",(0,1.94,.54),(0,2.02,.80),.085)
for s,tag in ((1,"L"),(-1,"R")):
    wheel(f"Wheel_Main_{tag}_Inner",s*1.40,6.0,.38,.26); wheel(f"Wheel_Main_{tag}_Outer",s*1.735,6.0,.38,.28)
    strut(f"Main_Axle_{tag}",(s*1.08,6.0,.38),(s*1.75,6.0,.38),.065)
    strut(f"Main_Strut_Lower_{tag}",(s*1.13,6.0,.38),(s*1.15,5.9,.72),.07)
    strut(f"Main_Strut_Upper_{tag}",(s*1.15,5.91,.68),(s*1.18,5.8,1.06),.085)
    strut(f"Main_Drag_Brace_{tag}",(s*1.13,6.0,.45),(s*1.1,6.25,1.12),.04)
    def sp(y,xo,zb,zt): return [Vector((s*x,y,z)) for x,z in ((.85,zb),(xo,zb+.08),(xo,zt-.1),(.85,zt))]
    loft(f"Gear_Sponson_{tag}",[sp(4.3,1.30,1.02,1.30),sp(4.9,1.60,.92,1.40),sp(6.0,1.60,.94,1.40),sp(6.6,1.05,1.10,1.34)],"07")
ref=slab("REF_Human_1.75m",[(1.0,0),(1.4,0),(1.4,1.75),(1.0,1.75)],.25,"09",x=-4); ref.hide_render=True
# ---- pivots / hierarchy ----
def empty(name,loc,parent=None):
    e=bpy.data.objects.new(name,None); C["09"].objects.link(e); e.location=loc; e.empty_display_size=.3
    bpy.context.view_layer.update()
    if parent: e.parent=parent; e.matrix_parent_inverse=parent.matrix_world.inverted()
    bpy.context.view_layer.update(); return e
root=empty("SP_ROOT",(0,0,0)); V={k:empty(n,l,root) for k,n,l in (("B","PIVOT_Body",(0,4.2,1.6)),("R","PIVOT_Main_Rotor",(0,4,HZ)),("T","PIVOT_Tail",(0,7.9,1.92)),
 ("GN","PIVOT_Gear_Nose",(0,2.02,.8)),("GL","PIVOT_Gear_Main_L",(1.18,5.8,1.06)),("GR","PIVOT_Gear_Main_R",(-1.18,5.8,1.06)))}
V["F"]=empty("PIVOT_Tail_Fan",FC,V["T"])
def group(o):
    n=o.name; k=o.users_collection[0].name[:2]
    if k=="04": return "B" if n=="Rotor_Fairing" else "R"
    if k=="06": return "F"
    if k=="05": return "T"
    if n.startswith(("Wheel_Nose","Nose_Axle","Nose_Strut")): return "GN"
    if n.startswith(("Wheel_Main","Main_")): return "GL" if ("_L_" in n or n.endswith("_L")) else "GR"
    return "B"
bpy.context.view_layer.update()
for o in [o for o in top.all_objects if o.type=='MESH' and not o.name.startswith("REF")]:
    p=V[group(o)]; mw=o.matrix_world.copy(); o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted(); o.matrix_world=mw
# ---- cameras and lights ----
S=bpy.data.collections.new("Studio"); sc.collection.children.link(S)
def cam(name,loc,tgt,scale):
    c=bpy.data.cameras.new(name); c.type='ORTHO'; c.ortho_scale=scale; o=bpy.data.objects.new(name,c); S.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
cam("CAM_Front",(0,-40,1.7),(0,5,1.7),19); cam("CAM_Rear",(0,50,1.7),(0,5,1.7),19)
cam("CAM_Left",(40,5,1.7),(0,5,1.7),19); cam("CAM_Right",(-40,5,1.7),(0,5,1.7),19)
cam("CAM_Top",(0,5,50),(0,5,0),19).rotation_euler=(0,0,math.pi/2); cam("CAM_Bottom",(0,5,-50),(0,5,0),19).rotation_euler=(math.pi,0,math.pi/2)
h=cam("CAM_Hero",(20,-12,7),(0,5,1.7),18); h.data.type='PERSP'; h.data.lens=66
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value=(.3,.3,.32,1); bg.inputs["Strength"].default_value=.7
for n,l,e in (("Key",(12,-8,12),2200),("Fill",(-13,0,5),900),("Rim",(-5,17,9),1600),("Top",(0,6,13),900),("Under",(5,3,-9),700),("Side",(14,9,5),700)):
    li=bpy.data.lights.new(n,'AREA'); li.energy=e; li.size=7; o=bpy.data.objects.new(n,li); S.objects.link(o); o.location=l
    o.rotation_euler=(Vector((0,5.5,1.7))-Vector(l)).to_track_quat('-Z','Y').to_euler()
sc.camera=h; sc.render.engine='CYCLES'; sc.cycles.use_denoising=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Blockout.blend"),compress=True)
