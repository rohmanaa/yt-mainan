import bpy, bmesh, os, json, csv, math, re
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE=os.path.dirname(ROOT); D=bpy.data
def parts(): return [o for o in D.collections["SHADOW_PROTOCOL"].all_objects if o.type=='MESH' and not o.name.startswith("REF")]
def analyse(path):
    bpy.ops.wm.open_mainfile(filepath=path); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    G={}; rows=[]; sig={}
    for o in parts():
        ev=o.evaluated_get(dg); me=ev.to_mesh(); bm=bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); ev.to_mesh_clear()
        bm.verts.index_update(); V=[v.co.copy() for v in bm.verts]; F=[[v.index for v in f.verts] for f in bm.faces]
        rows.append(dict(object=o.name,collection=o.users_collection[0].name,vertices=len(V),faces=len(F),triangles=sum(len(f)-2 for f in F),
          quads=sum(len(f)==4 for f in F),ngons=sum(len(f)>4 for f in F),non_manifold_edges=sum(not e.is_manifold for e in bm.edges),
          signed_volume_m3=round(bm.calc_volume(signed=True),7),unit_scale=all(abs(s-1)<1e-5 for s in o.scale),
          bevel_modifiers=sum(m.type=='BEVEL' for m in o.modifiers),material="+".join(m.name for m in o.data.materials if m),uv_layer=bool(o.data.uv_layers)))
        sig.setdefault(tuple(sorted(tuple(round(c,3) for c in v) for v in V)),[]).append(o.name)
        G[o.name]=dict(V=V,F=F,T=BVHTree.FromPolygons(V,F),lo=Vector([min(v[i] for v in V) for i in range(3)]),hi=Vector([max(v[i] for v in V) for i in range(3)])); bm.free()
    names=list(G)
    def boxes(a,b,t=0): return all(G[a]['lo'][i]<=G[b]['hi'][i]+t and G[b]['lo'][i]<=G[a]['hi'][i]+t for i in range(3))
    def near(a,b,tol=.015):
        A,B=G[a],G[b]
        return boxes(a,b,tol) and (bool(A['T'].overlap(B['T'])) or any(B['T'].find_nearest(v,tol)[0] for v in A['V']) or any(A['T'].find_nearest(v,tol)[0] for v in B['V']))
    seen={"Fuselage_Main"}; st=["Fuselage_Main"]
    while st:
        a=st.pop()
        for b in names:
            if b not in seen and near(a,b): seen.add(b); st.append(b)
    inter=sorted((a,b) for i,a in enumerate(names) for b in names[i+1:] if boxes(a,b) and G[a]['T'].overlap(G[b]['T']))
    def sweep(pivot,piv,axis,step,span,prefix):
        allm=[n for n in names if D.objects[n].parent.name==pivot]; fix=[n for n in names if n not in allm]; hit=set()
        for k in range(0,span,step):
            M=Matrix.Translation(piv)@Matrix.Rotation(math.radians(k),4,axis)@Matrix.Translation(-Vector(piv))
            for n in [n for n in allm if n.startswith(prefix)]:
                T=BVHTree.FromPolygons([M@v for v in G[n]['V']],G[n]['F']); hit|={(n,f) for f in fix if T.overlap(G[f]['T'])}
        return sorted(hit)
    box=lambda ns:(Vector([min(G[n]['lo'][i] for n in ns) for i in range(3)]),Vector([max(G[n]['hi'][i] for n in ns) for i in range(3)]))
    piv=D.objects["PIVOT_Tail_Fan"].matrix_world.translation.copy()
    blades=[n for n in names if n.startswith("Rotor_Blade")]; fans=[n for n in names if n.startswith("Fan_Blade")]
    R=max(math.hypot(v.x,v.y-4) for n in blades for v in G[n]['V']); fr=max(math.hypot(v.y-piv.y,v.z-piv.z) for n in fans for v in G[n]['V'])
    di=min(math.hypot(v.y-piv.y,v.z-piv.z) for v in G["Fan_Duct"]['V'])
    air=box([n for n in names if D.objects[n].parent.name!="PIVOT_Main_Rotor"]); al=box(names); wh=box([n for n in names if n.startswith("Wheel")])
    tot={k:sum(r[k] for r in rows) for k in("vertices","faces","triangles","quads","ngons","non_manifold_edges","bevel_modifiers")}; tot.update(objects=len(rows),quad_percent=round(100*tot["quads"]/tot["faces"],1))
    out=dict(totals=tot,dimensions_m=dict(tail_fan_diameter=round(2*fr,4),fan_tip_clearance=round(di-fr,4),total_length=round(air[1].y-(4-R),3),fuselage_length=round(air[1].y-air[0].y,3),
        height=round(al[1].z,4),rotor_diameter=round(2*R,3),gear_span=round(wh[1].x-wh[0].x,3),ground_contact_z=round(wh[0].z,4)),
      main_rotor_blades=len(blades),fan_blades=len(fans),inverted=[r["object"] for r in rows if r["signed_volume_m3"]<=0],
      open_meshes=[r["object"] for r in rows if r["non_manifold_edges"]],duplicates=[v for v in sig.values() if len(v)>1],
      unapplied_scale=[r["object"] for r in rows if not r["unit_scale"]],no_material=[r["object"] for r in rows if not r["material"]],no_uv=[r["object"] for r in rows if not r["uv_layer"]],
      floating=sorted(set(names)-seen),rotor_blade_sweep_hits=sweep("PIVOT_Main_Rotor",(0,4,3.22),'Z',3,90,"Rotor_Blade"),
      fan_blade_sweep_hits=sweep("PIVOT_Tail_Fan",tuple(piv),'X',2,33,"Fan_Blade"),intersection_pairs=len(inter),intersections=inter)
    return out,rows,G
ed,_,_=analyse(f"{ROOT}/SHADOW_PROTOCOL_Stage04R_Editable.blend")
ex,rows,G=analyse(f"{ROOT}/SHADOW_PROTOCOL_Stage04R_Export.blend")
ex["silhouette_iou_vs_stage3"]={}
from PIL import Image
for v in("Front","Left","Right","Rear","Top"):
    a=np.array(Image.open(f"{BASE}/03-blockout/renders/SP_03_{v}.png").convert("RGB")).astype(int); a=np.abs(a-np.array((38,44,56))).sum(2)>3
    b=np.array(Image.open(f"/tmp/mask4_{v}.png"))>0; ex["silhouette_iou_vs_stage3"][v]=round(100*float((a&b).sum()/(a|b).sum()),1)
json.dump(dict(editable=ed,export=ex),open(f"{ROOT}/docs/qc.json","w"),indent=1)
def wcsv(p,rs):
    with open(p,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rs[0].keys()); w.writeheader(); w.writerows(rs)
wcsv(f"{ROOT}/docs/geometry_statistics.csv",rows)
# ---- reconciliation ----
old=list(csv.DictReader(open(f"{BASE}/02-technical-blueprint/docs/component_manifest.csv"))); cur=set(G)
def starts(p): return sorted(n for n in cur if n.startswith(p))
def target(n):
    if n in cur: return [n],"exact"
    s=n[-1]
    if n=="Fuselage_Body": return ["Fuselage_Main","Lower_Fuselage"],"split"
    if n.startswith("Canopy_Frame_"): return [n.replace("Canopy_","")],"partial"
    if n.startswith("Armor_Keel_Carbon"): return [f"Armor_Keel_{s}"],"partial"
    m=re.fullmatch(r"(Blade_Grip|Pitch_Link|Fan_Stator)_(\d)",n)
    if m: return [f"{m[1]}_0{m[2]}"],"exact"
    m=re.fullmatch(r"Rotor_Blade_(\d)(_Tip)?",n)
    if m: return [f"Rotor_Blade_0{m[1]}"],"merged"
    fixed={"Rotor_Hub_Cap":(["Hub_Cover"],"partial"),"Rotor_Hub_Light":(["Hub_Cyan_Ring"],"partial"),"Cockpit_Structural_Frame":(["Cockpit_Bulkhead"],"partial"),
      "Light_Housing_Set":(sorted(x for x in cur if x.endswith("_Bezel")),"split"),"Bracket_And_Connector_Set":(starts("Main_Bracket"),"partial")}
    if n in fixed: return fixed[n]
    for a,b,st in (("Fan_Duct_Trim_","Duct_Lip_","partial"),("Fan_Light_Ring_","Duct_Cyan_Ring_","partial"),("Light_Nose_Cyan_","Light_Cyan_Nose_","partial"),
        ("Light_Chin_Amber_","Light_Amber_Nose_","partial"),("Light_Belly_Amber_","Light_Amber_Belly_","partial"),("Light_Sponson_","Light_Amber_Sponson_","partial"),
        ("Maintenance_Panel_Side_","Cover_Mid_","partial"),("Engine_Access_Panel_","Hatch_Engine_","partial"),("Exhaust_Outlet_","Engine_Grille_Aft_Back_","partial"),
        ("Intake_Side_Frame_","Air_Intake_Side_","partial"),("Intake_Upper_","Engine_Grille_Mid_Back_","partial")):
        if n==a+s and b+s in cur: return [b+s],st
    m=re.fullmatch(r"Intake_(Side|Upper)_Louver_([LR])_(\d)",n)
    if m:
        t=f"{'Intake_Louver' if m[1]=='Side' else 'Engine_Louver_Mid'}_{m[2]}_{m[3]}"
        if t in cur: return [t],"partial"
    m=re.fullmatch(r"Wheel_Nose_([LR])_Tyre",n)
    if m: return [f"Wheel_Nose_{m[1]}"],"merged"
    m=re.fullmatch(r"Wheel_Main_([LR])_(\d)_(Tyre|Rim|Cap)",n)
    if m:
        row=next(r for r in old if r["object_name"]==n); x=abs(float(row["origin_xyz_m"].split()[0]))
        other=next(r for r in old if r["object_name"]==f"Wheel_Main_{m[1]}_{3-int(m[2])}_{m[3]}")
        outer=x>abs(float(other["origin_xyz_m"].split()[0])) if abs(x-abs(float(other["origin_xyz_m"].split()[0])))>.01 else m[2]=="2"
        side="Outer" if outer else "Inner"
        if m[3]=="Tyre": return [f"Wheel_Main_{m[1]}_{side}"],"merged"
        return ([f"Wheel_Main_{m[1]}_{m[3]}"],"partial") if outer else ([],"missing")
    m=re.fullmatch(r"Fastener_([LR])_\d",n)
    if m: return [x for x in starts("Fasteners_") if x.endswith("_"+m[1])],"merged"
    return [],"missing"
def func(n):
    for k,v in (("Fasteners_","grouped fasteners"),("_Screws","hatch screws"),("_Hinge","hatch hinge"),("_Latch","hatch latch"),("_Bezel","light housing"),("Light_","navigation / accent light"),
      ("Hatch_","access hatch"),("Cover_","service cover"),("Panel_","skin armor panel"),("Armor_","armor panel"),("Louver","ventilation louver"),("Grille","recessed vent backing"),("Intake","side intake"),
      ("Engine","engine housing"),("Rotor_","main rotor"),("Blade_Grip","blade grip"),("Grip_Collar","grip collar"),("Pitch_","pitch control"),("Swashplate","swashplate"),("Hub_","rotor hub"),
      ("Fan_","ducted tail fan"),("Duct_","fan duct trim"),("Tail_","tail structure"),("Stabilizer","stabilizer"),("Wheel_","wheel"),("Main_","main landing gear"),("Nose_Assembly","nose shell"),("Nose_","nose landing gear"),
      ("Gear_","gear sponson"),("Seat_","crew seat"),("Cyclic","flight control"),("Dash","instrument panel"),("Console","center console"),("Cockpit","cockpit structure"),("Sensor","enclosed nose sensor"),
      ("Frame_","canopy frame"),("Windshield","glazing"),("Side_Glass","glazing"),("Fuselage","hull shell")):
        if k in n: return v
    return "unclassified"
rec=[]; used={}
for r in old:
    t,st=target(r["object_name"]); t=[x for x in t if x in cur]
    if not t: st="missing"
    for x in t: used.setdefault(x,[]).append(r["id"])
    rec.append(dict(stage2_id=r["id"],stage2_name=r["object_name"],stage2_function=r["function"],current_objects=";".join(t),current_function=";".join(sorted({func(x) for x in t})),
      collection=";".join(sorted({D.objects[x].users_collection[0].name for x in t})) or r["collection"],match_status=st,recommended_final_name=";".join(t) if t else r["object_name"]+" (not modelled)"))
for i,n in enumerate(sorted(cur-set(used)),1):
    rec.append(dict(stage2_id="",stage2_name="",stage2_function="",current_objects=n,current_function=func(n),collection=D.objects[n].users_collection[0].name,match_status="new",recommended_final_name=n))
wcsv(f"{ROOT}/docs/manifest_reconciliation.csv",rec)
count={k:sum(r["match_status"]==k for r in rec) for k in("exact","partial","merged","split","missing","new")}
with open(f"{ROOT}/docs/MANIFEST_RECONCILIATION.md","w") as f:
    f.write("# Manifest Reconciliation — Stage 2 → Stage 4 revisi\nManifest Stage 2 tidak diubah. Tidak ada objek yang di-rename. Pencocokan berdasarkan nama, fungsi dan posisi; perlu tinjauan Anda untuk baris partial.\n\n")
    f.write("| Status | Baris |\n|---|---|\n"+"".join(f"| {k} | {v} |\n" for k,v in count.items()))
    f.write("\n| ID | Stage 2 | Objek sekarang | Fungsi | Collection | Status | Nama final disarankan |\n|---|---|---|---|---|---|---|\n")
    for r in rec: f.write("| "+" | ".join(str(r[k]).replace(";","<br>") for k in("stage2_id","stage2_name","current_objects","current_function","collection","match_status","recommended_final_name"))+" |\n")
man=[]
for i,r in enumerate(rows,1):
    n=r["object"]; o=D.objects[n]; d=G[n]['hi']-G[n]['lo']
    man.append(dict(id=f"SP4-{i:03d}",object_name=n,function=func(n),collection=r["collection"],parent=o.parent.name,host=o.get("host",""),material=r["material"],
      dim_x_m=round(d.x,3),dim_y_m=round(d.y,3),dim_z_m=round(d.z,3),origin_xyz_m=" ".join(f"{v:.3f}" for v in o.matrix_world.translation),
      vertices=r["vertices"],triangles=r["triangles"],stage2_ids=";".join(used.get(n,[]))))
wcsv(f"{ROOT}/docs/component_manifest.csv",man); json.dump(man,open(f"{ROOT}/docs/component_manifest.json","w"),indent=1)
if os.path.exists(f"{ROOT}/docs/manifest_name_gaps.json"): os.remove(f"{ROOT}/docs/manifest_name_gaps.json")
for k,o in(("editable",ed),("export",ex)): print(k,json.dumps({a:b for a,b in o.items() if a!="intersections"}))
print(count,[r["object"] for r in rows if func(r["object"])=="unclassified"])
