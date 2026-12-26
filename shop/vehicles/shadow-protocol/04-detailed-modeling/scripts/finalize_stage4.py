"""UVs + textures for the editable master, then the export-ready file (bevels applied, ngons audited)."""
import bpy, bmesh, os, json, math
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=bpy.data
ED=os.path.join(ROOT,"SHADOW_PROTOCOL_Stage04R_Editable.blend"); EX=os.path.join(ROOT,"SHADOW_PROTOCOL_Stage04R_Export.blend")
for d in("textures","uv"): os.makedirs(os.path.join(ROOT,d),exist_ok=True)
def parts(): return [o for o in D.collections["SHADOW_PROTOCOL"].all_objects if o.type=='MESH' and not o.name.startswith("REF")]
def select_all_parts():
    for o in bpy.context.view_layer.objects: o.select_set(False)
    P=parts()
    for o in P: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=P[0]; return P
def unwrap():
    P=select_all_parts(); ts=bpy.context.scene.tool_settings; ts.use_uv_select_sync=True
    for o in P:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.001)
    names=sorted({m.name for o in P for m in o.data.materials if m})
    for n in names:
        for o in P:
            bm=bmesh.from_edit_mesh(o.data)
            for v in bm.verts: v.select=False
            for e in bm.edges: e.select=False
            for f in bm.faces: f.select=False
            for f in bm.faces:
                if o.data.materials[f.material_index].name==n: f.select_set(True)
            bmesh.update_edit_mesh(o.data,loop_triangles=False,destructive=False)
        bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.003,rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
def triangles():
    T={}; area={}; uva={}
    for o in parts():
        me=o.data; me.calc_loop_triangles(); uv=me.uv_layers.active.data; mw=o.matrix_world
        for t in me.loop_triangles:
            n=me.materials[t.material_index].name; a=np.array([uv[l].uv[:] for l in t.loops]); p=[mw@me.vertices[v].co for v in t.vertices]
            T.setdefault(n,[]).append(a); area[n]=area.get(n,0)+((p[1]-p[0]).cross(p[2]-p[0])).length/2
            e1,e2=a[1]-a[0],a[2]-a[0]; uva[n]=uva.get(n,0)+abs(e1[0]*e2[1]-e1[1]*e2[0])/2
    return T,area,uva
def overlap(tris,res=2048):
    cnt=np.zeros((res,res),np.uint8)
    for a in tris:
        p=a*res; x0,y0=np.floor(p.min(0)).astype(int); x1,y1=np.ceil(p.max(0)).astype(int)
        x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,res),min(y1,res)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(d)<1e-9: continue
        u=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d; v=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d
        inside=(u>1e-4)&(v>1e-4)&(u+v<1-1e-4); cnt[y0:y1,x0:x1]+=inside.astype(np.uint8)
    used=(cnt>0).sum(); return round(100*float((cnt>1).sum())/max(used,1),3)
SPEC={"SP_Graphite":((.085,.095,.11),.85,.38),"SP_Titanium":((.30,.32,.35),.95,.33),"SP_Dark_Alloy":((.025,.028,.034),.9,.42),
      "SP_Rubber":((.008,.008,.009),0,.82),"SP_Interior":((.07,.14,.24),.1,.5),"SP_Tip_Amber":((.9,.38,.02),.3,.4)}
def srgb(x): return np.where(x<=.0031308,x*12.92,1.055*np.power(x,1/2.4)-.055)
def noise(res,cells,seed):
    a=(np.random.default_rng(seed).random((cells,cells))*255).astype(np.uint8)
    return np.array(Image.fromarray(a).resize((res,res),Image.BICUBIC)).astype(np.float32)/255-.5
def textures(sizes):
    for i,(n,(col,met,rough)) in enumerate(SPEC.items()):
        r=sizes[n]; k=noise(r,48,i)*.7+noise(r,r//8,i+20)*.3
        def save(tag,a): Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8)).save(f"{ROOT}/textures/{n}_{tag}.png",optimize=True)
        save("BaseColor",srgb(np.clip(np.array(col,np.float32)[None,None,:]*(1+k[...,None]*.06),0,1)))
        save("Roughness",rough+k*.035); save("Metallic",np.full((r,r),met,np.float32))
        h=noise(r,r//6,i+40); gx=np.gradient(h,axis=1)*.03; gy=-np.gradient(h,axis=0)*.03
        nz=1/np.sqrt(gx*gx+gy*gy+1); save("Normal",np.dstack((-gx*nz,-gy*nz,nz))*.5+.5)
def wire():
    for n in SPEC:
        m=D.materials[n]; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
        for x in [x for x in nt.nodes if x.type in('TEX_IMAGE','NORMAL_MAP')]: nt.nodes.remove(x)
        for tag,inp in (("BaseColor","Base Color"),("Roughness","Roughness"),("Metallic","Metallic"),("Normal","Normal")):
            im=D.images.load(f"{ROOT}/textures/{n}_{tag}.png",check_existing=True)
            if tag!="BaseColor": im.colorspace_settings.name='Non-Color'
            t=nt.nodes.new("ShaderNodeTexImage"); t.image=im
            if tag=="Normal":
                nm=nt.nodes.new("ShaderNodeNormalMap"); nm.uv_map="UVMap"; nt.links.new(t.outputs[0],nm.inputs["Color"]); nt.links.new(nm.outputs[0],b.inputs[inp])
            else: nt.links.new(t.outputs[0],b.inputs[inp])
def save(path): 
    bpy.ops.wm.save_as_mainfile(filepath=path,compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
def planar_dev(f):
    c=f.calc_center_median(); return max(abs((v.co-c).dot(f.normal)) for v in f.verts)
# ---- export file first: its final topology decides texture sizes ----
bpy.ops.wm.open_mainfile(filepath=ED)
bev=[(o.name,m.name,round(m.width,4),m.segments,[x.type for x in o.modifiers]) for o in parts() for m in o.modifiers if m.type=='BEVEL']
dg=bpy.context.evaluated_depsgraph_get(); new={o:D.meshes.new_from_object(o.evaluated_get(dg)) for o in parts()}
audit={"ngons_before":0,"triangulated_nonplanar":0,"triangulated_fuselage":0,"ngons_planar_kept":0,"per_object":{}}
for o,me in new.items():
    o.modifiers.clear(); name=o.data.name; o.data=me; me.name=name
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    ng=[f for f in bm.faces if len(f.verts)>4]; audit["ngons_before"]+=len(ng)
    fus=o.name in("Fuselage_Main","Lower_Fuselage")
    fix=[f for f in ng if fus or planar_dev(f)>1e-4]
    audit["triangulated_fuselage" if fus else "triangulated_nonplanar"]+=len(fix)
    audit["ngons_planar_kept"]+=len(ng)-len(fix)
    if ng: audit["per_object"][o.name]=dict(ngons=len(ng),triangulated=len(fix))
    if fix: bmesh.ops.triangulate(bm,faces=fix,quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me); bm.free()
bpy.context.view_layer.update(); unwrap()
T,area,uva=triangles(); sizes={}; report={}
for n in sorted(T):
    d1=math.sqrt(uva[n]/area[n]); sizes[n]=min((512,1024,2048,4096),key=lambda r:abs(math.log(r*d1/200)))
textures(sizes); wire()
for n in sorted(T):
    pts=np.concatenate(T[n]); res=sizes[n]
    report[n]=dict(texture_px=res if n in SPEC else None,world_area_m2=round(area[n],2),uv_fill_pct=round(100*uva[n],1),texel_px_per_m=round(res*math.sqrt(uva[n]/area[n])),
      overlap_pct=overlap(T[n]),out_of_bounds=int(((pts<-1e-4)|(pts>1+1e-4)).any(1).sum()),zero_area_tris=int(sum(abs(np.linalg.det(np.array([a[1]-a[0],a[2]-a[0]])))<1e-12 for a in T[n])),tris=len(T[n]))
    im=Image.new("RGB",(2048,2048),(16,20,28)); d=ImageDraw.Draw(im)
    for a in T[n]: d.polygon([(float(x)*2047,(1-float(y))*2047) for x,y in a],outline=(80,200,255))
    im.save(f"{ROOT}/uv/UV_{n}.png",optimize=True)
save(EX)
json.dump(dict(uv=report,topology=audit,bevels=bev),open(f"{ROOT}/docs/uv_topology_audit.json","w"),indent=1)
# ---- editable master: same textures, modifiers stay live ----
bpy.ops.wm.open_mainfile(filepath=ED); unwrap(); wire(); save(ED)
# ---- reopen check ----
chk={}
for p in(ED,EX):
    bpy.ops.wm.open_mainfile(filepath=p)
    ims=[i for i in D.images if i.source=='FILE']
    chk[os.path.basename(p)]=dict(images=len(ims),loaded=sum(1 for i in ims if i.size[0]>0),relative=all(i.filepath.startswith("//") for i in ims),
      meshes_without_uv=[o.name for o in parts() if not o.data.uv_layers])
json.dump(chk,open(f"{ROOT}/docs/texture_reload_check.json","w"),indent=1)
print(json.dumps(report)); print({k:v for k,v in audit.items() if k!="per_object"}); print(chk)
