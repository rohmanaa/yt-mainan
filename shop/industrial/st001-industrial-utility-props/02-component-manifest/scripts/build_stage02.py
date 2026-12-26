"""ST001 Stage 02 generator. Reads Stage 01 read-only; writes manifest, specs, QC into 02-component-manifest.
Run with bpy 5.1.2: python build_stage02.py && python draw_stage02.py"""
import bpy, bmesh, math, json, csv, os, pickle
from mathutils import Vector
import numpy as np, manifold3d as m3
from st002_data import SPEC
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(HERE)
S1=os.path.join(os.path.dirname(OUT),"01-master-design")
man=json.load(open(f"{S1}/ST001_Asset_Manifest_Draft.json"))

# 1. replay Stage 01 builders in memory, recording which top-level call made each face
src=open(f"{S1}/scripts/build_st001.py").read()
ns={"__file__":f"{S1}/scripts/build_st001.py"}
exec(src.split("# ---------------- manifest data")[0],ns)
B=ns["Build"]; depth=[0]
def wrap(fn):
    def f(s,*a,**k):
        depth[0]+=1
        r=fn(s,*a,**k); depth[0]-=1
        if depth[0]==0:
            s.ncall+=1; lay=s.bm.faces.layers.int["call"]
            for fc in s.bm.faces:
                if fc[lay]==0: fc[lay]=s.ncall
        return r
    return f
for n in ("box","cyl","ball","tube","ring","flange","wheel","motor"): setattr(B,n,wrap(getattr(B,n)))
replay={}
for a in man["assets"]:
    b=B(); b.ncall=0; b.bm.faces.layers.int.new("call"); ns[a["asset_id"]](b)
    bmesh.ops.recalc_face_normals(b.bm,faces=b.bm.faces); lay=b.bm.faces.layers.int["call"]
    replay[a["asset_id"]]=[[[tuple(v.co) for v in fc.verts] for fc in b.bm.faces if fc[lay]==i+1] for i in range(b.ncall)]; b.bm.free()

# 2. read the real geometry from the Stage 01 blend
bpy.ops.wm.open_mainfile(filepath=f"{S1}/ST001_Master_Design.blend")
def idx(t):
    out=[]
    for p in t.split(","):
        if "-" in p: x,y=map(int,p.split("-")); out+=range(x,y+1)
        else: out.append(int(p))
    return out
def shells(tris_faces):
    """split a face list (coordinate tuples) into closed manifold shells, mm"""
    key={}; verts=[]; faces=[]
    for f in tris_faces:
        ids=[]
        for c in f:
            k=tuple(round(x*1000,3) for x in c)
            if k not in key: key[k]=len(verts); verts.append(k)
            ids.append(key[k])
        faces.append(ids)
    par=list(range(len(verts)))
    def root(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for f in faces:
        for i in f[1:]: par[root(i)]=root(f[0])
    grp={}
    for f in faces: grp.setdefault(root(f[0]),[]).append(f)
    res=[]
    for fs in grp.values():
        used=sorted({i for f in fs for i in f}); m={v:n for n,v in enumerate(used)}
        tri=[[m[f[0]],m[f[j]],m[f[j+1]]] for f in fs for j in range(1,len(f)-1)]
        s=m3.Manifold(m3.Mesh(vert_properties=np.array([verts[i] for i in used],np.float32),tri_verts=np.array(tri,np.uint32)))
        if s.status()==m3.Error.NoError and not s.is_empty(): res.append(s)
    return res
def bbox(pts):
    a=np.array(pts); return a.min(0),a.max(0)
CLS={"PaintedSteel":"Painted steel","StainlessSteel":"Stainless steel","GalvanizedMetal":"Galvanized steel","Brass":"Brass","Rubber":"Rubber","Plastic":"Industrial plastic","Glass":"Glass"}
def mclass(m): return next(v for k,v in CLS.items() if k in m)
assets=[]; geo={}; qc={"dimension_mismatch":[],"pivot_fail":[],"mapping_fail":[],"disconnected":{},"skipped_open_shells":[]}
TYPES={"F":"fixed","B":"bolted/detachable","M":"moving","R":"removable"}
for a in man["assets"]:
    aid=a["asset_id"]; ob=bpy.data.objects[a["object_name"]]; me=ob.data
    meshpts=[tuple(v.co) for v in me.vertices]; lo,hi=bbox(meshpts)
    calls=replay[aid]; rlo,_=bbox([c for cl in calls for f in cl for c in f]); off=lo-rlo
    # face lookup by centroid to get the real material of each replayed face
    cen={}
    for p in me.polygons: cen[tuple(np.round(np.array(p.center),4))]=me.materials[p.material_index].name
    measured=[int(round(x*1000)) for x in hi-lo]; stated=[a["width_x_mm"],a["depth_y_mm"],a["height_z_mm"]]
    if any(abs(m-s)>1 for m,s in zip(measured,stated)): qc["dimension_mismatch"].append([aid,stated,measured])
    used=[]; comps=[]; g=[]
    for line in SPEC[aid].split(";"):
        part,ix,typ,note=line.split("|")
        faces=[]; groups=[]; mats=set(); inblock=ix!="-"
        if ix=="plug":
            pl=next(c for c in ob.children if c.type=="MESH")
            faces=[[tuple(pl.matrix_local@pl.data.vertices[i].co) for i in p.vertices] for p in pl.data.polygons]; mats={m.name for m in pl.data.materials}; groups=[faces]
            name=pl.name
        else:
            name=f"SM_ST001_{aid}_{part}"
            if inblock:
                for i in idx(ix):
                    used.append(i); groups.append([])
                    for f in calls[i]:
                        ff=[tuple(np.array(c)+off) for c in f]; faces.append(ff); groups[-1].append(ff)
                        k=tuple(np.round(np.mean(ff,axis=0),4)); 
                        if k in cen: mats.add(cen[k])
        rec=dict(component_id=f"{aid}-{len(comps)+1:02d}",object_name=name,part=part,parent=ob.name,type=TYPES[typ],detachable=typ in "BR",
                 status="IN_BLOCKOUT" if inblock else "PLANNED_STAGE3",connection=note)
        if inblock:
            l,h=bbox([c for f in faces for c in f]); rec["bbox_mm"]=[round(float(x)*1000,1) for x in h-l]
            rec["materials"]=sorted(mats); rec["material_classes"]=sorted({mclass(m) for m in mats}); g.append((part,faces,sorted(mats),groups))
        else: rec["bbox_mm"]=None; rec["materials"]=[]; rec["material_classes"]=[]
        comps.append(rec)
    if sorted(used)!=list(range(len(calls))): qc["mapping_fail"].append([aid,len(calls),sorted(set(range(len(calls)))-set(used))])
    # replay must equal the stored mesh
    pts=np.array([c for cl in calls for f in cl for c in f])+off
    miss=sum(np.abs(pts-np.array(c)).max(1).min()>2e-5 for c in meshpts)
    if miss: qc["mapping_fail"].append([aid,"vertex mismatch",int(miss)])
    # sockets
    socks=[]
    for c in sorted(ob.children,key=lambda c:c.name):
        if c.name.startswith("SOCKET_"):
            m=c.matrix_local
            socks.append(dict(name=c.name,port=c.name.split("_",2)[2],standard=c["standard"],position_mm=[round(x*1000,1) for x in m.translation],
                x_outward=[round(x,3)+0 for x in m.col[0].xyz],z_up_ref=[round(x,3)+0 for x in m.col[2].xyz]))
    # pivot check against real geometry
    piv=a["pivot_origin"]
    if "footprint" in piv: ok=abs(lo[2])<1e-3 and abs(lo[0]+hi[0])<2e-3 and abs(lo[1]+hi[1])<2e-3
    elif "rear mounting" in piv: ok=abs(hi[1])<1e-3 and abs(lo[0]+hi[0])<2e-3 and abs(lo[2]+hi[2])<2e-3
    else:
        port="STEM" if aid=="D04" else "INLET" if aid=="D03" else "P1"
        ok=max(abs(x) for x in next(s for s in socks if s["port"]==port)["position_mm"])<.2
        if aid=="D03": piv="Centre of inlet flange face (port INLET); inlet faces -Z, outlet faces +X"
    if not ok: qc["pivot_fail"].append(aid)
    # connectivity: which component groups do not touch (gap > 0.5 mm) the main cluster
    sh=[]
    for part,_,_,groups in g:
        for gi in groups:
            try: sh+=[(part,s) for s in shells(gi)]
            except m3.ManifoldError:
                qc["skipped_open_shells"].append([aid,part]); sh.append((part,m3.Manifold.hull_points(np.array([c for f in gi for c in f])*1000)))
    n=len(sh); par=list(range(n))
    def root(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    boxes=[np.array(s.bounding_box()) for _,s in sh]
    for i in range(n):
        for j in range(i+1,n):
            if root(i)==root(j) or (boxes[i][:3]>boxes[j][3:]+.5).any() or (boxes[j][:3]>boxes[i][3:]+.5).any(): continue
            if sh[i][1].min_gap(sh[j][1],1.0)<=.5: par[root(i)]=root(j)
    vol={}
    for i,(_,s) in enumerate(sh): vol[root(i)]=vol.get(root(i),0)+s.volume()
    main=max(vol,key=lambda r:(len({p for i,(p,_) in enumerate(sh) if root(i)==r}),vol[r]))
    loose=sorted({p for i,(p,_) in enumerate(sh) if root(i)!=main})
    if loose:
        qc["disconnected"][aid]={p:round(min(s.min_gap(b,2000.0) for i,(q,s) in enumerate(sh) if q==p and root(i)!=main for j,(_,b) in enumerate(sh) if root(j)!=root(i)),1) for p in loose}
    plugbox=None
    assets.append(dict(asset_id=aid,asset_name=a["asset_name"],category=a["category"],priority=a["modeling_priority"],
        root_object=ob.name,collection=ob.users_collection[0].name,
        dimensions_mm=dict(width_x=measured[0],depth_y=measured[1],height_z=measured[2]),
        dimension_status="PROPOSED",dimension_type="CUSTOM_MODULAR" if aid[0] in "CD" and aid!="D04" else "PROPOSED_BLOCKOUT",
        interface_standard_status="PROVISIONAL (not verified)" if socks else "NONE",
        matches_stage01=all(abs(m-s)<=1 for m,s in zip(measured,stated)),
        pivot=piv,connection=a["connection"],materials=a["main_materials"],material_classes=sorted({mclass(m) for m in a["main_materials"]}),
        texture_resolution_px=a["texture_resolution_px"],sockets=socks,components=comps))
    geo[aid]=g
pickle.dump((assets,geo),open("/tmp/st002.pkl","wb"))

# 3. write manifests and specifications
note="Dimensions measured from Stage 01 blockout geometry. All are PROPOSED; C/D modular sizes are CUSTOM. DN/PN16 values PROVISIONAL. No EN 1092-1 compliance claimed."
json.dump(dict(product="ST001 Industrial Utility Props Pack",stage="02 Component Manifest",units="mm",note=note,asset_count=len(assets),assets=assets),open(f"{OUT}/ST001_Final_Component_Manifest.json","w"),indent=1)
with open(f"{OUT}/ST001_Final_Component_Manifest.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow("asset_id asset_name category priority component_id object_name parent collection type detachable status bbox_x_mm bbox_y_mm bbox_z_mm asset_width_x_mm asset_depth_y_mm asset_height_z_mm dimension_type dimension_status materials material_classes connection asset_sockets pivot".split())
    for a in assets:
        for c in a["components"]:
            w.writerow([a["asset_id"],a["asset_name"],a["category"],a["priority"],c["component_id"],c["object_name"],"" if c["object_name"]==a["root_object"] else c["parent"],a["collection"],c["type"],c["detachable"],c["status"],*(c["bbox_mm"] or ["","",""]),*a["dimensions_mm"].values(),a["dimension_type"],a["dimension_status"],"; ".join(c["materials"]),"; ".join(c["material_classes"]),c["connection"],"; ".join(f"{s['port']} {s['standard']}" for s in a["sockets"]),a["pivot"]])
def md(name,lines): open(f"{OUT}/{name}","w").write("\n".join(lines)+"\n")
H=["# ST001 Component Hierarchy","","Target structure for Stage 3+. Stage 01 blockouts are one mesh per asset; the split below is **planned**, not yet applied to any .blend.","",
"`ST001_Assets` > `ST001_<Group>` > `ST001_<ID>_<Name>`. The root object keeps the Stage 01 name (empty or main mesh at the pivot); every component and socket is its direct child.",""]
cat=None
for a in assets:
    if a["category"]!=cat: cat=a["category"]; H+=[f"## {cat}",""]
    H+=[f"### {a['asset_id']} {a['asset_name']}",f"Collection `{a['collection']}` · root `{a['root_object']}`",""]
    H+=[f"- `{c['object_name']}` — {c['type']}{'' if c['status']=='IN_BLOCKOUT' else ', **planned**'}: {c['connection']}" for c in a["components"]]
    H+=[f"- `{s['name']}` — socket (empty)" for s in a["sockets"]]+[""]
md("ST001_Component_Hierarchy.md",H)
P=["# ST001 Pivot and Origin Specification","","Metres, Z up, asset front = -Y. Socket local **+X = outward**, +Z = up reference. Positions relative to the root origin (mm). Checked against the Stage 01 geometry. glTF/FBX axis conversion in Unity/Unreal is **not tested**.","",
"| ID | Pivot |","|---|---|"]+[f"| {a['asset_id']} | {a['pivot']} |" for a in assets]+["","## Sockets","","| Socket | Standard | Position | +X outward | +Z ref |","|---|---|---|---|---|"]
P+=[f"| `{s['name']}` | {s['standard']} | {s['position_mm']} | {s['x_outward']} | {s['z_up_ref']} |" for a in assets for s in a["sockets"]]
P+=["","## Placement rules","- Two ports mate when positions coincide, +X axes are opposed, roll differs by a multiple of 45°, and standards match.","- Moving parts (Stage 3+): origin at the rotation axis or hinge line; local Z (handwheel, stem) or the hinge edge as axis."]
md("ST001_Pivot_and_Origin_Specification.md",P)
fl=man["flange_standard"]
C=["# ST001 Connection Specification","","## Status of values","- **PROVISIONAL, unverified:** DN100/DN80 PN16 labels and flange/pipe sizes below. No EN 1092-1 compliance is claimed.","- **CUSTOM:** 250 mm face-to-face / centre-to-face, 1000 mm C01, G1/2 boss position.","- **Verified against a standard document:** none.","",
"| mm | DN100 | DN80 |","|---|---|---|"]+[f"| {k} | {fl['DN100'][k]} | {fl['DN80'][k]} |" for k in fl["DN100"]]
C+=["","## Mating rules","- DN100 PN16 mates only DN100 PN16; DN80 PN16 only DN80 (A01 discharge ↔ C04 P2).","- G1/2: D04 STEM ↔ C01 GAUGE, 14 mm thread engagement. Remove `SM_ST001_C01_GaugePlug` first.","- Flange joints are face to face with **no gasket** (Stage 01 decision).","",
"## Tested blockout joints (10)","C01.P2→D01.P1→C03.P1; C03.P3→D03.INLET; C03.P2→D02→D05→C05.P1; C05.P2→C04; C05.P3→C02→C01; C01.GAUGE→D04. The C04.P2→A01 check is an extra reducer test.","Must be repeated after detailed modeling. Bolt installation space and handwheel/lever clearance are **not tested**.","","## Mechanical connections and detachable parts",""]
for a in assets:
    C+=[f"### {a['asset_id']} {a['asset_name']}",f"External: {a['connection']}"]+[f"- {c['part']}: {c['connection']} ({c['type']})" for c in a["components"]]+[""]
C+=["## Open decisions","- Gaskets: the Stage 02 mockup shows them, Stage 01 has none. Adding them changes face-to-face stack-up.","- A02 air outlet, A03 exhaust/power, E03 drain and electrical cable entries have no socket yet."]
md("ST001_Connection_Specification.md",C)
mats=sorted({m for a in assets for m in a["materials"]})
T=["# ST001 Material Assignment","","Assignments are read from the Stage 01 mesh material slots (flat PBR values, no UV or textures). Planned components get a material in Stage 3.","","| Material | Class | Assets |","|---|---|---|"]
T+=[f"| `{m}` | {mclass(m)} | {', '.join(a['asset_id'] for a in assets if m in a['materials'])} |" for m in mats]
T+=["","## Per component","","| Component | Material(s) |","|---|---|"]+[f"| `{c['object_name']}` | {', '.join(c['materials']) or 'TBD (planned)'} |" for a in assets for c in a["components"]]
T+=["","Note: flange components include galvanized bolt-head markers and a black rubber bore marker; these are blockout markers, not final materials."]
md("ST001_Material_Assignment.md",T)
# QC
ids=[a["asset_id"] for a in assets]; names=[c["object_name"] for a in assets for c in a["components"]]
rows=list(csv.DictReader(open(f"{OUT}/ST001_Final_Component_Manifest.csv")))
qc.update(asset_count=len(ids),duplicate_ids=len(ids)-len(set(ids)),duplicate_component_names=len(names)-len(set(names)),
  csv_json_rows_match=len(rows)==len(names),components=len(names),planned=sum(c["status"]!="IN_BLOCKOUT" for a in assets for c in a["components"]),
  sockets=sum(len(a["sockets"]) for a in assets),
  bad_socket_axes=[s["name"] for a in assets for s in a["sockets"] if abs(np.dot(s["x_outward"],s["z_up_ref"]))>.01],
  E05=next(a["asset_name"] for a in assets if a["asset_id"]=="E05"),B05=next(a["asset_name"] for a in assets if a["asset_id"]=="B05"),
  gauge_plug_separate=any(c["object_name"]=="SM_ST001_C01_GaugePlug" for a in assets for c in a["components"]))
G=["# ST001 Blockout Geometry Findings","","Measured on the Stage 01 mesh (manifold3d). A group is listed when it is not connected (gap > 0.5 mm) to the main cluster (most components); value = smallest gap in mm from its cluster to the nearest other cluster. **Fix in Stage 3+**; Stage 01 is unchanged.","","| Asset | Component | Gap mm |","|---|---|---|"]
G+=[f"| {a} | {p} | {v} |" for a,d in qc["disconnected"].items() for p,v in d.items()]
G+=["","Notes:","- E02 ladder must be physically attached with brackets (approved Stage 3+ correction).","- F03 warning symbol is a proud marker; it becomes a decal at texture stage.","- The Stage 01 joint tests covered mating between assets, not connectivity inside one asset."]
md("ST001_Blockout_Findings.md",G)
json.dump(qc,open(f"{OUT}/qc_report.json","w"),indent=1)
print(json.dumps(qc))
