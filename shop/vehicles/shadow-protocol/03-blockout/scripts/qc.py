"""Geometry statistics + QC on the saved blockout."""
import bpy, bmesh, os, json, csv, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Blockout.blend")); bpy.context.view_layer.update()
parts=[o for o in bpy.data.collections["SHADOW_PROTOCOL"].all_objects if o.type=='MESH' and not o.name.startswith("REF")]
G={}; rows=[]
for o in parts:
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    V=[v.co.copy() for v in bm.verts]; F=[[v.index for v in f.verts] for f in bm.faces]
    rows.append(dict(object=o.name,collection=o.users_collection[0].name,parent=o.parent.name,vertices=len(V),faces=len(F),
      triangles=sum(len(f)-2 for f in F),quads=sum(len(f)==4 for f in F),tris=sum(len(f)==3 for f in F),ngons=sum(len(f)>4 for f in F),
      non_manifold_edges=sum(not e.is_manifold for e in bm.edges),signed_volume_m3=round(bm.calc_volume(signed=True),4),
      origin=" ".join(f"{v:.3f}" for v in o.matrix_world.translation)))
    G[o.name]=dict(V=V,F=F,T=BVHTree.FromPolygons(V,F),lo=Vector([min(v[i] for v in V) for i in range(3)]),hi=Vector([max(v[i] for v in V) for i in range(3)])); bm.free()
def near(a,b,tol=.015):
    A,B=G[a],G[b]
    if any(A['lo'][i]>B['hi'][i]+tol or B['lo'][i]>A['hi'][i]+tol for i in range(3)): return False
    return bool(A['T'].overlap(B['T'])) or any(B['T'].find_nearest(v,tol)[0] for v in A['V']) or any(A['T'].find_nearest(v,tol)[0] for v in B['V'])
names=list(G); seen={"Fuselage_Main"}; st=["Fuselage_Main"]
while st:
    a=st.pop()
    for b in names:
        if b not in seen and near(a,b): seen.add(b); st.append(b)
inter=sorted((a,b) for i,a in enumerate(names) for b in names[i+1:] if G[a]['T'].overlap(G[b]['T']))
def sweep(pre,piv,axis,step,span):
    mov=[n for n in names if n.startswith(pre)]; static=[n for n in names if G and bpy.data.objects[n].parent!=bpy.data.objects[mov[0]].parent]; hit=set()
    for k in range(0,span,step):
        M=Matrix.Translation(piv)@Matrix.Rotation(math.radians(k),4,axis)@Matrix.Translation(-Vector(piv))
        for n in mov:
            T=BVHTree.FromPolygons([M@v for v in G[n]['V']],G[n]['F']); hit|={(n,f) for f in static if T.overlap(G[f]['T'])}
    return sorted(hit)
def box(ns): return Vector([min(G[n]['lo'][i] for n in ns) for i in range(3)]),Vector([max(G[n]['hi'][i] for n in ns) for i in range(3)])
def size(*pre): lo,hi=box([n for n in names if n.startswith(pre)]); return hi-lo
air=box([n for n in names if bpy.data.objects[n].users_collection[0].name!="04_Main_Rotor"])
R=max(math.hypot(v.x,v.y-4) for n in names if n.startswith("Rotor_Blade") for v in G[n]['V'])
dims={"total_length_blade_forward":air[1].y-(4-R),"fuselage_length":air[1].y-air[0].y,"body_width":size("Fuselage","Lower_","Gear_Sponson","Armor","Air_Intake").x,
"height":box(names)[1].z,"rotor_diameter":2*R,"rotor_radius":R,"blade_length":R-.95,"gear_span":size("Wheel").x,"tail_fan_diameter":2*.643,
"fan_duct_outer_diameter":size("Fan_Duct").z,"ground_contact_z":box([n for n in names if n.startswith("Wheel")])[0].z}
# mirror symmetry of L/R pairs (bounding boxes)
asym=[]
for n in names:
    m=n.replace("_L_","_R_") if "_L_" in n else (n[:-2]+"_R" if n.endswith("_L") else None)
    if m and m in G:
        a,b=G[n],G[m]
        if max(abs(a['lo'].x+b['hi'].x),abs(a['hi'].x+b['lo'].x),abs(a['lo'].y-b['lo'].y),abs(a['hi'].z-b['hi'].z))>.002: asym.append(n)
tot={k:sum(r[k] for r in rows) for k in ("vertices","faces","triangles","quads","tris","ngons","non_manifold_edges")}
tot.update(objects=len(rows),quad_percent=round(100*tot["quads"]/tot["faces"],1),inverted_meshes=[r["object"] for r in rows if r["signed_volume_m3"]<=0])
out={"totals":tot,"dimensions_m":{k:round(v,3) for k,v in dims.items()},"floating":sorted(set(names)-seen),"asymmetric":asym,
"rotor_sweep_hits":sweep("Rotor_Blade",(0,4,3.22),'Z',3,90),"fan_sweep_hits":sweep("Fan_Blade",(0,11.9,1.95),'X',2,33),"intersections":inter}
json.dump(out,open(os.path.join(ROOT,"docs","qc.json"),"w"),indent=1)
with open(os.path.join(ROOT,"docs","geometry_statistics.csv"),"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(json.dumps({k:v for k,v in out.items() if k!="intersections"}))
print([ (r["object"],r["non_manifold_edges"]) for r in rows if r["non_manifold_edges"]])
for a,b in inter: print(a,"|",b)
