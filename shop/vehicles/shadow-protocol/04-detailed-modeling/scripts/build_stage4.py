"""Stage 4: detail pass on top of the Stage 3 .blend (nothing earlier is rewritten)."""
import bpy, bmesh, math, os, ast
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE=os.path.dirname(ROOT)
# reuse Stage 3 helper functions and hull tables without re-running its build
src=open(os.path.join(BASE,"03-blockout","scripts","build_blockout.py")).read()
keep=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) or (isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None) in("ST","PROF","CW"))]
CLAY=DARK=None
exec(compile(ast.Module(keep,[]),"s3","exec"))
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"03-blockout","SHADOW_PROTOCOL_Blockout.blend"))
sc=bpy.context.scene; D=bpy.data; bpy.context.view_layer.update()
C={c.name[:2]:c for c in D.collections["SHADOW_PROTOCOL"].children}
def mat(n,col,met=0,rough=.4,emit=0,trans=0):
    m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; I=b.inputs
    I["Base Color"].default_value=(*col,1); I["Metallic"].default_value=met; I["Roughness"].default_value=rough
    if emit: I["Emission Color"].default_value=(*col,1); I["Emission Strength"].default_value=emit
    if trans: I["Transmission Weight"].default_value=trans
    return m
GRA=mat("SP_Graphite",(.085,.095,.11),.85,.38); TIT=mat("SP_Titanium",(.30,.32,.35),.95,.33)
ALY=mat("SP_Dark_Alloy",(.025,.028,.034),.9,.42); RUB=mat("SP_Rubber",(.008,.008,.009),0,.82)
GLS=mat("SP_Glass_Blue",(.30,.58,.85),0,.03,trans=1); GLS.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value=1.08; INT=mat("SP_Interior",(.07,.14,.24),.1,.5)
CYN=mat("SP_Cyan_Emit",(.0,.65,1),0,.3,emit=3); AMB=mat("SP_Amber_Emit",(1,.32,0),0,.3,emit=2.5)
TIP=mat("SP_Tip_Amber",(.9,.38,.02),.3,.4); CLAY=GRA; DARK=ALY
def parts(): return [o for o in D.collections["SHADOW_PROTOCOL"].all_objects if o.type=='MESH' and not o.name.startswith("REF")]
def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m); [setattr(p,'material_index',0) for p in o.data.polygons]
for o in parts():
    n=o.name
    m=(GLS if n.startswith(("Windshield","Side_Glass")) else RUB if n.startswith("Wheel") else
       TIT if n.startswith(("Armor","Nose_Assembly","Fan_Duct","Rotor_Fairing","Rotor_Hub","Main_Strut","Nose_Strut","Frame_Center")) and not n.startswith("Armor_Keel") else
       ALY if n.startswith(("Fan_Blade","Fan_Stator","Fan_Hub","Rotor_Mast","Blade_Grip","Lower_","Armor_Keel","Frame_","Main_Axle","Main_Drag","Nose_Axle")) else GRA)
    setmat(o,m)
def adopt(o,host):
    h=D.objects[host]; p=h.parent; mw=o.matrix_world.copy(); o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted(); o.matrix_world=mw
    o["host"]=host; o["stage"]=4; bpy.context.view_layer.update(); return o
def make(name,bm,m,host,col=None,origin=None,bev=0):
    col=col or D.objects[host].users_collection[0].name[:2]
    o=finish(name,bm,col,m,origin); bpy.context.view_layer.update()
    if bev: md=o.modifiers.new("Bevel",'BEVEL'); md.width=bev; md.segments=2; md.limit_method='ANGLE'; md.harden_normals=False
    return adopt(o,host)
# ---- cockpit tub (verified correction: hull was solid under the glass) ----
lo=lerp([(1.05,4.6),(2.0,3.7),(3.0,3.45),(3.9,3.9)]); hi=lerp([(1.05,5.98),(3.2,5.98),(3.9,4.9)])
def floor_z(y): w,zb,zt=station(y); return zb+(zt-zb)*.36
rings=[]
for y in (1.12,1.5,2.0,2.3,2.7,3.2,3.55,3.84):
    k0=lo(y); ks=[k0+(6-k0)*j/5 for j in range(6)]
    def side(s): 
        e=P(y,k0,s,-.012); return [Vector((e.x*.9,y,floor_z(y))),e]+[P(y,k,s,.25) for k in ks[:-1]]
    rings.append(side(1)+[P(y,6,1,.25)]+side(-1)[::-1])
cut=finish("CUT_Cockpit",loft_bm(rings),"09",ALY)
fus=D.objects["Fuselage_Main"]; fus.data.materials.append(INT); cut.data.materials.clear(); cut.data.materials.append(INT)
bpy.context.view_layer.update()
md=fus.modifiers.new("tub",'BOOLEAN'); md.object=cut; md.operation='DIFFERENCE'; md.solver='EXACT'; md.material_mode='TRANSFER'
bpy.context.view_layer.objects.active=fus; bpy.ops.object.modifier_apply(modifier="tub"); D.objects.remove(cut)
# ---- surface-projected details ----
def tree(name):
    o=D.objects[name]; M=o.matrix_world
    return BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons])
def hit(T,p,d):
    d=Vector(d).normalized(); h,n,_,_=T.ray_cast(Vector(p)-d*6,d)
    if h is None: return None
    return h,(n if n.dot(d)<0 else -n)
AX={'x':((1,0,0),(0,1,0),(0,0,1)),'z':((0,0,1),(1,0,0),(0,1,0)),'y':((0,1,0),(1,0,0),(0,0,1))}
missed=[]
def patch(name,host,c,axis,sgn,w,h,m,off=.012,depth=.006,nu=6,nv=3,bev=.003,col=None):
    """closed plate that follows the host surface; c = point near surface, ray comes from the sgn side"""
    n,u,v=(Vector(a) for a in AX[axis]); T=tree(host); d=-n*sgn; bm=bmesh.new(); G=[[],[]]
    for i in range(nu+1):
        R=[[],[]]
        for j in range(nv+1):
            r=hit(T,Vector(c)+u*w*(i/nu-.5)+v*h*(j/nv-.5),d)
            if r is None: bm.free(); missed.append(name); return None
            p,nn=r; R[0].append(bm.verts.new(p-d*(-depth))); R[1].append(bm.verts.new(p-d*off))
        G[0].append(R[0]); G[1].append(R[1])
    I,O=G
    for g in G:
        for i in range(nu):
            for j in range(nv): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    e=[(i,0) for i in range(nu+1)]+[(nu,j) for j in range(1,nv+1)]+[(i,nv) for i in range(nu-1,-1,-1)]+[(0,j) for j in range(nv-1,0,-1)]
    for (a,b),(cc,dd) in zip(e,e[1:]+e[:1]): bm.faces.new((I[a][b],I[cc][dd],O[cc][dd],O[a][b]))
    return make(name,bm,m,host,col,bev=bev)
def add_disc(bm,p,n,r,h,seg=8):
    u=n.orthogonal().normalized(); v=n.cross(u)
    A=[bm.verts.new(p-n*.006+(u*math.cos(a)+v*math.sin(a))*r) for a in (2*math.pi*i/seg for i in range(seg))]
    B=[bm.verts.new(a.co+n*(h+.006)) for a in A]
    for i in range(seg): bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
    bm.faces.new(A[::-1]); bm.faces.new(B)
def fasteners(name,host,pts,axis,sgn,r=.018,m=TIT,col=None):
    T=tree(host); d=-Vector(AX[axis][0])*sgn; bm=bmesh.new(); k=0
    for p in pts:
        q=hit(T,p,d)
        if q: add_disc(bm,q[0],q[1],r,.007); k+=1
    if k: return make(name,bm,m,host,col)
    bm.free(); missed.append(name)
def hatch(name,host,c,axis,sgn,w,h,m=TIT,hinge=True):
    n,u,v=(Vector(a) for a in AX[axis]); c=Vector(c)
    patch(name+"_Gap",host,c,axis,sgn,w+.035,h+.035,ALY,.003,bev=0)
    o=patch(name,host,c,axis,sgn,w,h,m,.011)
    if not o: return
    fasteners(name+"_Screws",name,[c+u*a*(w/2-.04)+v*b*(h/2-.04) for a in(-1,1) for b in(-1,1)],axis,sgn,.014,ALY)
    if hinge:
        for i,a in enumerate((-.25,.25)): patch(f"{name}_Hinge_{i+1}",name,c+u*a*w+v*(h/2-.035),axis,sgn,w*.16,.028,ALY,.016,nu=2,nv=1,col=o.users_collection[0].name[:2])
    patch(name+"_Latch",name,c-v*(h/2-.07),axis,sgn,.11,.035,ALY,.008,nu=2,nv=1)
def seam(name,host,c,axis,sgn,w,h): patch(name,host,c,axis,sgn,w,h,ALY,.0025,.004,nu=10 if w>h else 1,nv=1 if w>h else 10,bev=0)
def light(name,host,c,axis,sgn,w,h,m):
    if patch(name+"_Bezel",host,c,axis,sgn,w+.03,h+.03,ALY,.006,nu=6,nv=1,bev=0): patch(name,name+"_Bezel",c,axis,sgn,w,h,m,.006,.002,nu=6,nv=1,bev=0)
for s,t in ((1,"L"),(-1,"R")):
    A=f"Armor_Door_Upper_{t}"; 
    hatch(f"Hatch_Door_{t}",A,(s*3,4.45,1.72),'x',s,.55,.30)
    hatch(f"Hatch_Cheek_{t}",f"Armor_Nose_Cheek_{t}",(s*3,2.45,1.12),'x',s,.55,.17)
    hatch(f"Cover_Mid_{t}",f"Armor_Side_Mid_{t}",(s*3,3.68,1.10),'x',s,.62,.22,GRA)
    hatch(f"Cover_Aft_{t}",f"Armor_Aft_Shoulder_{t}",(s*3,6.95,1.72),'x',s,.48,.24,GRA)
    for nm,ys,z in (("Nose_Cheek",(1.15,1.7,2.3,2.85),1.22),("Side_Mid",(3.2,4.15),1.12),("Belly_Skirt",(2.6,3.4,4.3,5.2),.75),("Aft_Shoulder",(6.55,7.45),1.72)):
        fasteners(f"Fasteners_{nm}_{t}",f"Armor_{nm}_{t}",[(s*3,y,z) for y in ys],'x',s)
    seam(f"Seam_Hull_{t}","Fuselage_Main",(s*3,6.6,1.55),'x',s,.018,.55)
    seam(f"Seam_Nose_Ring_{t}","Nose_Assembly",(s*2,.58,1.08),'x',s,.016,.30)
    seam(f"Seam_Boom_A_{t}","Tail_Boom",(s*2,8.85,1.98),'x',s,.016,.36)
    seam(f"Seam_Boom_B_{t}","Tail_Boom",(s*2,10.15,2.02),'x',s,.016,.28)
    hatch(f"Cover_Boom_{t}","Tail_Boom",(s*2,9.5,2.01),'x',s,.75,.17)
    fasteners(f"Fasteners_Boom_{t}","Tail_Boom",[(s*2,y,z) for y in (8.3,8.7,10.45,10.8) for z in (1.93,2.09)],'x',s,.012)
    light(f"Light_Cyan_Nose_{t}",f"Armor_Nose_Cheek_{t}",(s*3,1.55,1.04),'x',s,.95,.045,CYN)
    light(f"Light_Amber_Nose_{t}","Nose_Assembly",(s*2,.56,1.00),'x',s,.22,.035,AMB)
    light(f"Light_Amber_Sponson_{t}",f"Gear_Sponson_{t}",(s*3,5.45,1.14),'x',s,.34,.04,AMB)
    light(f"Light_Amber_Belly_{t}",f"Armor_Belly_Skirt_{t}",(s*3,3.0,.74),'x',s,.18,.03,AMB)
    light(f"Light_Amber_Endplate_{t}",f"Stabilizer_Endplate_{t}",(s*3,10.65,2.08),'x',s,.16,.04,AMB)
    seam(f"Seam_Sponson_{t}",f"Gear_Sponson_{t}",(s*3,4.95,1.17),'x',s,.016,.30)
    # side intake louvres inside the recess
    for i,z in enumerate((0,1,2,3,4)):
        o=D.objects[f"Air_Intake_Side_{t}"]
        T=tree(o.name); zz=[p for p in [o.matrix_world@v.co for v in o.data.vertices] if 5.2<p.y<6.1]
        z0,z1=min(p.z for p in zz),max(p.z for p in zz); zc=z0+(z1-z0)*(.25+.125*i)
        if i==0: patch(f"Intake_Dark_{t}",o.name,(s*3,5.65,(z0+z1)/2),'x',s,.95,(z1-z0)*.62,ALY,.004,bev=0)
        patch(f"Intake_Louver_{t}_{i+1}",f"Intake_Dark_{t}",(s*3,5.65,zc),'x',s,.90,.038,TIT,.040,.002,nu=8,nv=1)
    # engine housing recesses
    for tag,yc,w,nl in (("Mid",5.0,.92,4),("Aft",7.1,.55,3)):
        T=tree("Engine_Housing"); q=hit(T,(s*3,yc,2.5),(-s,0,0))
        patch(f"Engine_Grille_{tag}_Back_{t}","Engine_Housing",(s*3,yc,2.47),'x',s,w,.13,ALY,.004,bev=0)
        for i in range(nl):
            patch(f"Engine_Louver_{tag}_{t}_{i+1}",f"Engine_Grille_{tag}_Back_{t}",(s*3,yc+(i-(nl-1)/2)*w/(nl+.3),2.47),'x',s,.045,.12,TIT,.035,.002,nu=1,nv=3)
    hatch(f"Hatch_Engine_{t}","Engine_Housing",(s*3,6.1,2.43),'x',s,.58,.17,GRA,False)
# top / belly
for i,y in enumerate((5.35,5.55,5.75,5.95)):
    patch(f"Engine_Top_Vent_{i+1}","Engine_TopCover",(0,y,4),'z',1,.46,.06,ALY,.008,nv=1)
hatch("Hatch_Boom_Top","Tail_Boom",(0,9.4,4),'z',1,.18,.60,GRA)
hatch("Hatch_Belly_A","Lower_Fuselage",(0,1.6,0),'z',-1,.45,.42,GRA)
hatch("Hatch_Belly_B","Lower_Fuselage",(0,6.55,0),'z',-1,.40,.42,GRA)
seam("Seam_Nose_Center","Nose_Assembly",(0,.6,3),'z',1,.012,.42)
seam("Seam_Aft_Deck","Engine_Housing",(0,6.75,4),'z',1,.70,.016)
# ---- nose sensor (enclosed, unarmed) ----
def rev(name,prof,axis,center,m,host,n=24,bev=0,k=1.0):
    o=revolve(name,prof,D.objects[host].users_collection[0].name[:2],axis,center,n=n,m=m,k=k)
    if bev: md=o.modifiers.new("Bevel",'BEVEL'); md.width=bev; md.segments=2; md.limit_method='ANGLE'
    bpy.context.view_layer.update(); return adopt(o,host)
q=hit(tree("Lower_Fuselage"),(0,1.05,0),(0,0,1))[0]
rev("Sensor_Housing",[(-.085,0),(-.085,.07),(-.05,.13),(.04,.15),(.04,0)],'Z',(0,1.05,q.z),ALY,"Lower_Fuselage",bev=.006)
rev("Sensor_Lens",[(-.1,0),(-.1,.035),(-.078,.055),(-.078,0)],'Z',(0,1.05,q.z),GLS,"Sensor_Housing")
# ---- cockpit interior ----
def box(name,c,size,m,host="Fuselage_Main",rx=0,bev=.025):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    bmesh.ops.transform(bm,matrix=Matrix.Translation(c)@Matrix.Rotation(rx,4,'X')@Matrix.Diagonal((*size,1)),verts=bm.verts)
    return make(name,bm,m,host,"02",bev=bev)
def stick(name,a,b,r,host="Fuselage_Main",m=ALY,col="02"):
    o=tube(name,[a,b],r,col,n=10,m=m); bpy.context.view_layer.update(); return adopt(o,host)
for s,t in ((1,"L"),(-1,"R")):
    x=s*.36; y=2.80; f=floor_z(y)
    box(f"Seat_Base_{t}",(x,y,f+.08),(.30,.36,.18),ALY); box(f"Seat_Pan_{t}",(x,y-.03,f+.21),(.46,.50,.11),INT)
    box(f"Seat_Back_{t}",(x,y+.27,f+.52),(.46,.13,.62),INT,rx=-.2); box(f"Seat_Headrest_{t}",(x,y+.35,f+.90),(.28,.11,.16),INT,rx=-.2)
    for i,dx in enumerate((-.2,.2)): box(f"Seat_Bolster_{t}_{i+1}",(x+dx,y+.21,f+.48),(.08,.16,.48),ALY,rx=-.2)
    stick(f"Cyclic_{t}",(x,2.38,floor_z(2.38)-.02),(x,2.45,floor_z(2.38)+.34),.022)
    box(f"Cyclic_Grip_{t}",(x,2.455,floor_z(2.38)+.37),(.055,.06,.10),RUB)
    box(f"Dash_Screen_{t}",(s*.30,2.062,floor_z(1.95)+.30),(.27,.018,.15),CYN,rx=-.35,bev=0)
    box(f"Dash_Bezel_{t}",(s*.30,2.040,floor_z(1.95)+.30),(.33,.04,.20),ALY,rx=-.35,bev=.008)
box("Dashboard",(0,1.93,floor_z(1.95)+.17),(1.12,.24,.36),ALY,bev=.06)
box("Dash_Glareshield",(0,1.94,floor_z(1.95)+.40),(1.18,.32,.05),INT)
box("Center_Console",(0,2.55,floor_z(2.55)+.10),(.20,.95,.24),ALY)
for i in range(4): box(f"Console_Switch_{i+1}",(0,2.3+i*.14,floor_z(2.55)+.235),(.11,.07,.03),TIT,bev=.008)
box("Cockpit_Bulkhead",(0,3.66,floor_z(3.66)+.30),(1.5,.08,.62),INT)
# ---- main rotor details (hub cap stays at 3.40 m) ----
HY,HZ=4.0,3.22
rev("Swashplate_Lower",[(2.99,0),(2.99,.27),(3.02,.30),(3.035,.27),(3.035,0)],'Z',(0,HY,0),ALY,"Rotor_Mast",32)
rev("Swashplate_Upper",[(3.04,0),(3.04,.25),(3.055,.28),(3.075,.25),(3.075,0)],'Z',(0,HY,0),TIT,"Rotor_Mast",32)
rev("Hub_Cyan_Ring",[(3.19,.435),(3.19,.452),(3.23,.452),(3.23,.435)],'Z',(0,HY,0),CYN,"Rotor_Hub",48)
for i in range(4):
    a=math.radians(45+90*i); d=Vector((math.cos(a),math.sin(a),0)); q=Vector((-d.y,d.x,0)); c=Vector((0,HY,0))
    stick(f"Pitch_Link_{i+1:02d}",c+d*.25+q*.07+Vector((0,0,3.055)),c+d*.55+q*.11+Vector((0,0,3.19)),.018,"Rotor_Mast",TIT,"04")
    stick(f"Pitch_Horn_{i+1:02d}",c+d*.55+q*.12+Vector((0,0,3.18)),c+d*.55+Vector((0,0,HZ)),.028,f"Blade_Grip_{i+1:02d}",ALY,"04")
    for j,(r,rr) in enumerate(((.50,.108),(.80,.098))):
        stick(f"Grip_Collar_{i+1:02d}_{j+1}",c+d*(r-.03)+Vector((0,0,HZ)),c+d*(r+.03)+Vector((0,0,HZ)),rr,f"Blade_Grip_{i+1:02d}",ALY if j else TIT,"04")
    bm=bmesh.new()
    for r in (.18,.32): add_disc(bm,c+d*r+Vector((0,0,3.383 if r>.25 else 3.39)),Vector((0,0,1)),.028,.010)
    make(f"Hub_Bolts_{i+1:02d}",bm,ALY,"Rotor_Hub")
    b=D.objects[f"Rotor_Blade_{i+1:02d}"]; b.data.materials.append(TIP); M=b.matrix_world
    for p in b.data.polygons:
        if ((M@p.center)-Vector((0,HY,HZ))).dot(d)>6.55: p.material_index=1
# ---- ducted fan ----
CY,CZ,K=11.9,1.95,.87
for s,t in ((1,"L"),(-1,"R")):
    rev(f"Duct_Cyan_Ring_{t}",[(s*.306,.815),(s*.306,.85),(s*.334,.85),(s*.334,.815)],'X',(0,CY,CZ),CYN,"Fan_Duct",64,k=K)
    rev(f"Duct_Lip_{t}",[(s*.325,.90),(s*.325,.95),(s*.358,.95),(s*.358,.90)],'X',(0,CY,CZ),ALY,"Fan_Duct",64,k=K)
    bm=bmesh.new()
    for i in range(12):
        a=2*math.pi*(i+.5)/12; add_disc(bm,Vector((s*.294,CY+1.0*K*math.cos(a),CZ+1.0*K*math.sin(a))),Vector((s,0,0)),.022,.012)
    make(f"Duct_Bolts_{t}",bm,TIT,"Fan_Duct")
    rev(f"Fan_Spinner_{t}",[(s*.21,0),(s*.21,.15),(s*.27,.11),(s*.31,.05),(s*.315,0)],'X',(0,CY,CZ),TIT,"Fan_Hub",24,k=K)
light("Light_Amber_Skeg_L","Tail_Ventral_Skeg",(2,11.95,1.15),'x',1,.20,.03,AMB)
light("Light_Amber_Skeg_R","Tail_Ventral_Skeg",(-2,11.95,1.15),'x',-1,.20,.03,AMB)
# ---- landing gear ----
def wheel_detail(w,s,x,y,r,h,host):
    rev(f"{w}_Rim",[(s*(h-.01),r*.40),(s*(h-.01),r*.56),(s*(h+.012),r*.54),(s*(h+.012),r*.42)],'X',(x,y,r),TIT,host,32)
    rev(f"{w}_Cap",[(s*(h-.01),0),(s*(h-.01),r*.2),(s*(h+.03 if h<.1 else h+.028),r*.12),(s*(h+.03 if h<.1 else h+.028),0)],'X',(x,y,r),ALY,host,20)
    bm=bmesh.new()
    for i in range(6):
        a=math.pi*i/3; add_disc(bm,Vector((x+s*h,y+r*.31*math.cos(a),r+r*.31*math.sin(a))),Vector((s,0,0)),r*.045,.012)
    make(f"{w}_Lugs",bm,TIT,host)
for s,t in ((1,"L"),(-1,"R")):
    wheel_detail(f"Wheel_Nose_{t}",s,s*.17,1.85,.28,.09,f"Wheel_Nose_{t}")
    wheel_detail(f"Wheel_Main_{t}",s,s*1.735,6.0,.38,.14,f"Wheel_Main_{t}_Outer")
    def sh(n,a,b,r,host,m): stick(n,(s*a[0],a[1],a[2]),(s*b[0],b[1],b[2]),r,host,m,"07")
    for i,(a,b,r,h,m) in enumerate((((1.147,5.93,.65),(1.153,5.89,.76),.10,"Upper",ALY),((1.17,5.83,.95),(1.183,5.79,1.05),.11,"Upper",ALY),
        ((1.128,6.01,.36),(1.133,5.98,.46),.095,"Lower",ALY))):
        sh(f"Main_Shock_Collar_{t}_{i+1}",a,b,r,f"Main_Strut_{h}_{t}",m)
    sh(f"Main_Damper_Rod_{t}",(1.13,5.78,.45),(1.14,5.68,.74),.028,f"Main_Strut_Lower_{t}",TIT)
    sh(f"Main_Damper_Body_{t}",(1.14,5.68,.70),(1.16,5.60,1.06),.048,f"Main_Strut_Upper_{t}",ALY)
    sh(f"Main_Damper_Clevis_{t}",(1.12,5.99,.45),(1.13,5.775,.45),.035,f"Main_Strut_Lower_{t}",ALY)
    sh(f"Main_Bracket_{t}",(1.18,5.55,1.07),(1.18,5.88,1.07),.055,f"Gear_Sponson_{t}",ALY)
stick("Nose_Shock_Collar_1",(0,1.945,.565),(0,1.955,.61),.10,"Nose_Strut_Upper",ALY,"07")
stick("Nose_Shock_Collar_2",(0,2.008,.755),(0,2.022,.80),.115,"Nose_Strut_Upper",ALY,"07")
stick("Nose_Torque_Link_A",(0,1.90,.40),(0,2.12,.52),.026,"Nose_Strut_Lower",TIT,"07")
stick("Nose_Torque_Link_B",(0,2.12,.52),(0,2.00,.66),.026,"Nose_Strut_Upper",TIT,"07")
# small controlled bevels on the Stage 3 hard-surface shells
for o in parts():
    if o.get("stage")!=4 and o.name.startswith(("Armor","Engine_","Gear_Sponson","Tail_Fin","Tail_Ventral","Tail_Boom_F","Stabilizer","Fan_Duct")):
        md=o.modifiers.new("Bevel",'BEVEL'); md.width=.008; md.segments=2; md.limit_method='ANGLE'
sc.render.engine='CYCLES'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Stage04_Detailed.blend"),compress=True)
print("objects",len(parts()),"missed",missed)
