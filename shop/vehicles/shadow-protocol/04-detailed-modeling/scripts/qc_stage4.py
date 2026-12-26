import bpy, bmesh, os, json, csv, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE=os.path.dirname(ROOT)
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Stage04_Detailed.blend")); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
parts=[o for o in bpy.data.collections["SHADOW_PROTOCOL"].all_objects if o.type=='MESH' and not o.name.startswith("REF")]
G={}; rows=[]; sig={}
for o in parts:
    ev=o.evaluated_get(dg); me=ev.to_mesh(); bm=bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); ev.to_mesh_clear()
    V=[v.co.copy() for v in bm.verts]; bm.verts.index_update(); F=[[v.index for v in f.verts] for f in bm.faces]
    rows.append(dict(object=o.name,collection=o.users_collection[0].name,parent=o.parent.name,host=o.get("host",""),vertices=len(V),faces=len(F),
      triangles=sum(len(f)-2 for f in F),quads=sum(len(f)==4 for f in F),ngons=sum(len(f)>4 for f in F),non_manifold_edges=sum(not e.is_manifold for e in bm.edges),
      signed_volume_m3=round(bm.calc_volume(signed=True),6),unit_scale=all(abs(s-1)<1e-5 for s in o.scale),material="+".join(m.name for m in o.data.materials if m)))
    sig.setdefault(tuple(sorted((round(v.x,3),round(v.y,3),round(v.z,3)) for v in V)),[]).append(o.name)
    lo=Vector([min(v[i] for v in V) for i in range(3)]); hi=Vector([max(v[i] for v in V) for i in range(3)])
    G[o.name]=dict(V=V,F=F,T=BVHTree.FromPolygons(V,F),lo=lo,hi=hi); bm.free()
names=list(G)
def boxes(a,b,t=0): return all(G[a]['lo'][i]<=G[b]['hi'][i]+t and G[b]['lo'][i]<=G[a]['hi'][i]+t for i in range(3))
def near(a,b,tol=.015):
    A,B=G[a],G[b]
    if not boxes(a,b,tol): return False
    return bool(A['T'].overlap(B['T'])) or any(B['T'].find_nearest(v,tol)[0] for v in A['V']) or any(A['T'].find_nearest(v,tol)[0] for v in B['V'])
seen={"Fuselage_Main"}; st=["Fuselage_Main"]
while st:
    a=st.pop()
    for b in names:
        if b not in seen and near(a,b): seen.add(b); st.append(b)
inter=sorted((a,b) for i,a in enumerate(names) for b in names[i+1:] if boxes(a,b) and G[a]['T'].overlap(G[b]['T']))
def sweep(col_prefix,piv,axis,step,span,pivot_name):
    mov=[n for n in names if bpy.data.objects[n].parent.name==pivot_name]; fix=[n for n in names if n not in mov]; hit=set()
    for k in range(0,span,step):
        M=Matrix.Translation(piv)@Matrix.Rotation(math.radians(k),4,axis)@Matrix.Translation(-Vector(piv))
        for n in mov:
            T=BVHTree.FromPolygons([M@v for v in G[n]['V']],G[n]['F']); hit|={(n,f) for f in fix if T.overlap(G[f]['T'])}
    return sorted(hit)
box=lambda ns:(Vector([min(G[n]['lo'][i] for n in ns) for i in range(3)]),Vector([max(G[n]['hi'][i] for n in ns) for i in range(3)]))
blades=[n for n in names if n.startswith("Rotor_Blade")]; R=max(math.hypot(v.x,v.y-4) for n in blades for v in G[n]['V'])
air=box([n for n in names if bpy.data.objects[n].parent.name!="PIVOT_Main_Rotor"]); al=box(names); wh=box([n for n in names if n.startswith("Wheel")])
dims=dict(total_length=air[1].y-(4-R),fuselage_length=air[1].y-air[0].y,height=al[1].z,rotor_diameter=2*R,gear_span=wh[1].x-wh[0].x,ground_contact_z=wh[0].z,
  body_width=(lambda b:b[1].x-b[0].x)(box([n for n in names if n.startswith(("Fuselage","Lower_","Gear_Sponson","Armor","Air_Intake","Light_Amber_Sponson"))])))
iou={}
try:
    from PIL import Image; import numpy as np
    for v in ("Front","Left","Right","Rear","Top"):
        a=np.array(Image.open(f"{BASE}/03-blockout/renders/SP_03_{v}.png").convert("RGB")).astype(int)
        a=(np.abs(a-np.array((38,44,56))).sum(2)>3); b=np.array(Image.open(f"/tmp/mask4_{v}.png"))>0
        iou[v]=round(100*float((a&b).sum()/(a|b).sum()),1)
except Exception as e: iou["error"]=str(e)
tot={k:sum(r[k] for r in rows) for k in ("vertices","faces","triangles","quads","ngons","non_manifold_edges")}
tot.update(objects=len(rows),quad_percent=round(100*tot["quads"]/tot["faces"],1))
out=dict(totals=tot,dimensions_m={k:round(v,3) for k,v in dims.items()},silhouette_iou_vs_stage3=iou,
  inverted=[r["object"] for r in rows if r["signed_volume_m3"]<=0],open_meshes=[r["object"] for r in rows if r["non_manifold_edges"]],
  duplicates=[v for v in sig.values() if len(v)>1],unapplied_scale=[r["object"] for r in rows if not r["unit_scale"]],
  missing_material=[r["object"] for r in rows if not r["material"]],floating=sorted(set(names)-seen),
  rotor_sweep_hits=sweep("",(0,4,3.22),'Z',3,90,"PIVOT_Main_Rotor"),fan_sweep_hits=sweep("",(0,11.9,1.95),'X',2,33,"PIVOT_Tail_Fan"),
  intersection_pairs=len(inter),intersections=inter)
json.dump(out,open(f"{ROOT}/docs/qc.json","w"),indent=1)
def wcsv(p,rs):
    with open(p,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rs[0].keys()); w.writeheader(); w.writerows(rs)
wcsv(f"{ROOT}/docs/geometry_statistics.csv",rows)
old=list(csv.DictReader(open(f"{BASE}/02-technical-blueprint/docs/component_manifest.csv"))); byname={r["object_name"]:r for r in old}; man=[]
for i,n in enumerate(names):
    o=bpy.data.objects[n]; g=G[n]; d=g['hi']-g['lo']; prev=byname.get(n)
    man.append(dict(id=prev["id"] if prev else f"SP4-{i+1:03d}",object_name=n,collection=o.users_collection[0].name,parent=o.parent.name,host=o.get("host",""),
      material=rows[i]["material"],dim_x_m=round(d.x,3),dim_y_m=round(d.y,3),dim_z_m=round(d.z,3),origin_xyz_m=" ".join(f"{v:.3f}" for v in o.matrix_world.translation),
      modelling_stage=4 if o.get("stage")==4 else 3))
wcsv(f"{ROOT}/docs/component_manifest.csv",man)
gone=[r["object_name"] for r in old if r["object_name"] not in G]
json.dump(dict(stage2_names_not_in_model=gone),open(f"{ROOT}/docs/manifest_name_gaps.json","w"),indent=1)
print(json.dumps({k:v for k,v in out.items() if k!="intersections"})); print("stage2 rows",len(old),"missing",len(gone),gone[:30])
for p in inter:
    if any(x.startswith(("Seat","Cyclic","Dash","Pitch","Swash","Main_Damper","Nose_Torque","Hub_","Rotor")) for x in p): print(p)
