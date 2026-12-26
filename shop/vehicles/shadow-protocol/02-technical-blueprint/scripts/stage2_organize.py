"""Stage 2: reorganise the Stage 1 model (no design change), IDs, pivots, manifest, checks."""
import bpy, bmesh, os, re, csv, json, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"..","01-master-design","SHADOW_PROTOCOL_Master.blend"))
top=bpy.data.collections["SHADOW_PROTOCOL"]
def C(prefix): return next(c for c in top.children if c.name.startswith(prefix))
C("10_Mat").name="12_Materials"; C("09_Light").name="10_Lighting"
for n in ("09_Air_Intakes","11_Mechanical_Details"): top.children.link(bpy.data.collections.new(n))
def move(o,p):
    for c in list(o.users_collection): c.objects.unlink(o)
    C(p).objects.link(o)
O=bpy.data.objects
for o in list(O):
    n=o.name
    if n.startswith("Intake_"): move(o,"09_")
    elif n.startswith(("Fastener_","Pitch_Link_","Armor_Seam_")): move(o,"11_")
# clearance correction: Stage 1 fan blade tips (r 0.674) cut into duct bore (r 0.661)
c=Vector((0,11.9,1.95)); changed=[]
for i in range(1,12):
    o=O[f"Fan_Blade_{i:02d}"]
    for v in o.data.vertices:
        w=o.matrix_basis@v.co - c; r=math.hypot(w.y,w.z)
        if r>.4:
            f=.645/max(r,.645); w.y*=f; w.z*=f
            v.co=o.matrix_basis.inverted()@(c+w)
# split canopy into windshield + side glass along the existing frame at y=2.0
for tag in ("L","R"):
    o=O[f"Canopy_Glass_{tag}"]; o.name=f"Windshield_{tag}"
    side=o.copy(); side.data=o.data.copy(); side.name=f"Side_Glass_{tag}"; C("02_").objects.link(side)
    for ob,front in ((o,True),(side,False)):
        bm=bmesh.new(); bm.from_mesh(ob.data); yc=2.0-ob.location.y
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,yc,0),plane_no=(0,1,0),clear_outer=front,clear_inner=not front)
        bm.to_mesh(ob.data); bm.free()
bpy.context.view_layer.update()
def recenter(o):
    """put origin at geometry centre without moving geometry"""
    if o.type=='MESH': pts=[v.co.copy() for v in o.data.vertices]
    else: pts=[Vector(p.co[:3]) for s in o.data.splines for p in s.points]
    mid=Vector([(min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in range(3)])
    if o.type=='MESH': o.data.transform(Matrix.Translation(-mid))
    else:
        for s in o.data.splines:
            for p in s.points: p.co=(*(Vector(p.co[:3])-mid),1)
    o.location=o.location+mid
for o in [x for c in top.children for x in c.objects]:
    if o.type=='CURVE' or o.name.startswith(("Windshield","Side_Glass")): recenter(o)
bpy.context.view_layer.update()
# hierarchy of pivot empties
def empty(name,loc,parent,col="11_"):
    e=bpy.data.objects.new(name,None); C(col).objects.link(e); e.location=loc; e.empty_display_size=.3
    bpy.context.view_layer.update()
    if parent: e.parent=parent; e.matrix_parent_inverse=parent.matrix_world.inverted()
    bpy.context.view_layer.update(); return e
root=empty("SP_ROOT",(0,0,0),None)
PV={"BODY":empty("PIVOT_Body",(0,4.2,1.6),root),"COCKPIT":empty("PIVOT_Cockpit",(0,3.9,2.2),root),
    "ROTOR":empty("PIVOT_Main_Rotor",(0,4,3.22),root),"TAIL":empty("PIVOT_Tail",(0,7.9,1.92),root)}
PV["FAN"]=empty("PIVOT_Tail_Fan",(0,11.9,1.95),PV["TAIL"])
PV["GN"]=empty("PIVOT_Gear_Nose",(0,2.02,.82),root)
for s,t in ((1,"L"),(-1,"R")): PV["G"+t]=empty(f"PIVOT_Gear_Main_{t}",(s*.95,5.55,1.30),root)
def side(n): return "L" if re.search(r"_L(_|$)",n) else "R"
def group(o):
    n=o.name; k=o.users_collection[0].name[:2]
    if n=="Rotor_Fairing": return "BODY"
    if k=="04" or n.startswith(("Pitch_Link","Rotor_Hub")): return "ROTOR"
    if k=="06": return "FAN"
    if k=="05" or n.startswith(("Light_Fin","Light_Duct","Fan_Light")): return "TAIL"
    if n.startswith(("Wheel_Nose","Nose_Axle","Nose_Strut")): return "GN"
    if n.startswith(("Wheel_Main","Main_")): return "G"+side(n)
    if k=="02": return "COCKPIT"
    return "BODY"
parts=[x for c in top.children for x in c.objects if x.type in ('MESH','CURVE')]
GR={o.name:group(o) for o in parts}
for o in parts:
    mw=o.matrix_world.copy(); p=o.parent if o.name.endswith("_Tip") else PV[GR[o.name]]
    bpy.context.view_layer.update(); o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted(); o.matrix_world=mw
bpy.context.view_layer.update()
# evaluated geometry
dg=bpy.context.evaluated_depsgraph_get(); G={}
for o in parts:
    e=o.evaluated_get(dg); me=e.to_mesh(); V=[e.matrix_world@v.co for v in me.vertices]
    G[o.name]=dict(V=V,T=BVHTree.FromPolygons(V,[list(p.vertices) for p in me.polygons]),
        lo=Vector([min(v[i] for v in V) for i in range(3)]),hi=Vector([max(v[i] for v in V) for i in range(3)]),
        tris=len(me.loop_triangles),closed=None)
    e.to_mesh_clear()
FUNC=[("Fuselage_Body","Main shell: central body, lower fuselage, rear transition"),("Nose_Assembly","Aerodynamic nose module"),("Windshield","Front windshield"),
("Side_Glass","Side glass panel"),("Canopy_Frame","Window frame / cockpit structure"),("Armor_Nose","Nose protection panel"),("Armor_Door","Upper armor / door panel"),
("Armor_Aft","Upper aft armor panel"),("Armor_Side","Side armor panel"),("Armor_Belly","Lower side armor"),("Armor_Keel","Lower keel armor"),("Armor_Lower","Lower aft armor"),
("Armor_Seam","Structural panel boundary"),("Fastener","Panel fastener"),("Engine_Housing","Engine housing"),("Engine_TopCover","Engine cover panel"),
("Intake_Upper_Louver","Upper ventilation grille"),("Intake_Side_Louver","Side ventilation grille"),("Intake","Air intake frame"),
("Rotor_Fairing","Mast fairing"),("Rotor_Mast","Rotor mast"),("Rotor_Hub_Light","Hub accent light"),("Rotor_Hub_Cap","Rotor cap"),("Rotor_Hub_Dome","Rotor cap dome"),("Rotor_Hub","Rotor hub"),
("Blade_Grip","Blade root connection"),("Pitch_Link","Mechanical joint (pitch link)"),("Rotor_Blade","Main rotor blade"),
("Tail_Boom_Fairing","Tail boom dorsal fairing"),("Tail_Boom","Tail boom structural shell"),("Tail_Fin","Tail fin"),("Tail_Ventral","Ventral skeg"),("Stabilizer","Horizontal stabilizer"),
("Fan_Duct","Ducted fan housing"),("Fan_Light","Duct accent light"),("Fan_Hub","Central fan hub"),("Fan_Blade","Tail fan blade"),("Fan_Stator","Fan stator / hub mount"),
("Wheel","Wheel assembly part"),("Gear_Sponson","Main gear mounting structure"),("Light","Navigation / accent light strip"),("Nose_","Front gear axle / suspension strut"),("Main_","Main gear axle / strut / brace")]
ANIM={"Rotor":"spin Z about PIVOT_Main_Rotor","Blade_Grip":"spin with rotor","Pitch_Link":"spin with rotor","Fan_Blade":"spin X about PIVOT_Tail_Fan",
"Fan_Hub":"spin X about PIVOT_Tail_Fan","Wheel":"roll X about axle"}
rows=[]
for i,o in enumerate(sorted(parts,key=lambda o:(o.users_collection[0].name,o.name)),1):
    g=G[o.name]; sid=f"SP-{i:03d}"; o["sp_id"]=sid; d=g['hi']-g['lo']; w=o.matrix_world.translation
    anim=next((v for k,v in ANIM.items() if o.name.startswith(k)),"none")
    if o.name in("Rotor_Fairing",) or o.name.startswith("Rotor_Hub_Light"): anim="none" if o.name=="Rotor_Fairing" else "spin with rotor"
    mats=[m.name for m in o.data.materials]
    rows.append(dict(id=sid,object_name=o.name,collection=o.users_collection[0].name,assembly=GR[o.name],parent=o.parent.name,
      function=next(v for k,v in FUNC if o.name.startswith(k)),geometry="curve (bevelled tube)" if o.type=='CURVE' else ("panel shell (solidify)" if any(m.type=='SOLIDIFY' for m in o.modifiers) else "polygon mesh"),
      material=";".join(mats),dim_x_m=round(d.x,3),dim_y_m=round(d.y,3),dim_z_m=round(d.z,3),origin_xyz_m=" ".join(f"{v:.3f}" for v in w),
      pivot=o.parent.name,separate_mesh="yes",animation=anim,status="modelled (blockout)",modelling_stage="3-6 (refine)"))
# planned components: in the brief, no geometry yet
for name,col,func,pos,dim,st in [
 ("Cockpit_Structural_Frame","02_Cockpit","Inner structure under canopy","y 1.1-3.9","2.2 x 2.8 x 1.0","3"),
 ("Maintenance_Panel_Side_L/R","03_Armor_Panels","Maintenance access panel","aft side, y 6.0-6.8","0.05 x 0.60 x 0.40","4"),
 ("Engine_Access_Panel_L/R","08_Engine_Housing","Mechanical access panel","engine side, y 5.3-6.0","0.04 x 0.70 x 0.30","4"),
 ("Exhaust_Outlet_L/R","08_Engine_Housing","Engine exhaust outlet","engine aft, y 6.8-7.4","0.25 x 0.50 x 0.25","4"),
 ("Tail_Exhaust_Detail","05_Tail_Assembly","Rear exhaust detail","boom root, y 8.0-8.6","0.40 x 0.60 x 0.15","4"),
 ("Light_Housing_Set","10_Lighting","Recessed housing per light strip","at each strip","strip length +0.04","5"),
 ("Bracket_And_Connector_Set","11_Mechanical_Details","Mounting brackets, hydraulic/electrical connectors","gear and rotor joints","0.05-0.20","5")]:
    rows.append(dict(id=f"SP-{len(rows)+1:03d}",object_name=name,collection=col,assembly="PLANNED",parent="",function=func,geometry="planned: "+pos,material="TBD",
      dim_x_m=dim,dim_y_m="",dim_z_m="",origin_xyz_m="",pivot="",separate_mesh="yes",animation="none",status="PLANNED - no geometry",modelling_stage=st))
with open(os.path.join(ROOT,"docs","component_manifest.csv"),"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
json.dump(rows,open(os.path.join(ROOT,"docs","component_manifest.json"),"w"),indent=1)
# ---- checks ----
names=list(G)
def near(a,b,tol=.06):
    A,B=G[a],G[b]
    if any(A['lo'][i]>B['hi'][i]+tol or B['lo'][i]>A['hi'][i]+tol for i in range(3)): return False
    return bool(A['T'].overlap(B['T'])) or any(B['T'].find_nearest(v,tol)[0] for v in A['V']) or any(A['T'].find_nearest(v,tol)[0] for v in B['V'])
seen={"Fuselage_Body"}; st=["Fuselage_Body"]
while st:
    a=st.pop()
    for b in names:
        if b not in seen and near(a,b): seen.add(b); st.append(b)
inter=[]
for i,a in enumerate(names):
    for b in names[i+1:]:
        if GR[a]!=GR[b] and G[a]['T'].overlap(G[b]['T']): inter.append((a,b,GR[a]+"-"+GR[b]))
def sweep(pre,piv,axis,step,span):
    mov=[n for n in names if n.startswith(pre)]; hits=set(); fixed=[n for n in names if GR[n]!=GR[mov[0]]]
    for k in range(0,span,step):
        M=Matrix.Translation(piv)@Matrix.Rotation(math.radians(k),4,axis)@Matrix.Translation(-Vector(piv))
        for n in mov:
            me=[M@v for v in G[n]['V']]
            T=BVHTree.FromPolygons(me,[(j,j+1,j+2) for j in range(0,0)]) if False else None
            o=O[n]; e=o.evaluated_get(dg); m=e.to_mesh(); T=BVHTree.FromPolygons(me,[list(p.vertices) for p in m.polygons]); e.to_mesh_clear()
            hits|={(n,f) for f in fixed if T.overlap(G[f]['T'])}
    return sorted(hits)
def box(ns): return Vector([min(G[n]['lo'][i] for n in ns) for i in range(3)]),Vector([max(G[n]['hi'][i] for n in ns) for i in range(3)])
def dim(pred): lo,hi=box([n for n in names if pred(n)]); return hi-lo
air=box([n for n in names if GR[n]!="ROTOR"]); R=max(math.hypot(v.x,v.y-4) for n in names if n.startswith("Rotor_Blade") for v in G[n]['V'])
cock=dim(lambda n:n.startswith(("Windshield","Side_Glass"))); boom=dim(lambda n:n=="Tail_Boom"); gear=dim(lambda n:n.startswith("Wheel"))
duct=dim(lambda n:n=="Fan_Duct")
dims={"overall_length_blade_forward":air[1].y-(4-R),"fuselage_length":air[1].y-air[0].y,"overall_width_rotor_45deg":dim(lambda n:True).x,
"body_width":dim(lambda n:n.startswith(("Gear_Sponson","Fuselage","Armor"))).x,"height_ground_to_top":box(names)[1].z,
"body_height_keel_to_engine_top":box(["Fuselage_Body","Engine_Housing","Engine_TopCover"])[1].z-G["Fuselage_Body"]['lo'].z,
"rotor_diameter":2*R,"rotor_blade_length":7.0-.95,"tail_boom_length":boom.y,"cockpit_length":cock.y,"cockpit_width":cock.x,"cockpit_height":cock.z,
"gear_track_outer":gear.x,"wheelbase":6.0-1.85,"nose_wheel_diameter":.56,"main_wheel_diameter":.76,
"tail_duct_outer_diameter":duct.z,"tail_fan_blade_diameter":2*.645}
dims={k:round(v,3) for k,v in dims.items()}
chk={"objects":len(names),"manifest_rows":len(rows),"planned_rows":sum(r["assembly"]=="PLANNED" for r in rows),"triangles":sum(g['tris'] for g in G.values()),
"floating":sorted(set(names)-seen),"cross_assembly_intersections":inter,
"rotor_sweep_hits":sweep("Rotor_Blade",(0,4,3.22),'Z',5,90),"fan_sweep_hits":sweep("Fan_Blade",(0,11.9,1.95),'X',3,33),"dimensions_m":dims}
json.dump(chk,open(os.path.join(ROOT,"docs","checks.json"),"w"),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Blueprint.blend"),compress=True)
print(json.dumps({k:v for k,v in chk.items() if k!="cross_assembly_intersections"}))
for x in inter: print(*x)
