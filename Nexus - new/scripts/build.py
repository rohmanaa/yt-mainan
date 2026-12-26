"""Usage: python build.py SOURCE.glb OUTDIR   (bpy 4.5). The source is only read."""
import bpy,bmesh,sys,os,json,math,hashlib
src,D=sys.argv[1:3]
sha=hashlib.sha256(open(src,'rb').read()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc=bpy.context.scene
log={'source_sha256':sha,'duplicate_faces_removed':{},'vertices_welded':{}}
meshes=[o for o in sc.objects if o.type=='MESH']
def stats():
    t=v=p=0
    for o in meshes:
        o.data.calc_loop_triangles();t+=len(o.data.loop_triangles);v+=len(o.data.vertices);p+=len(o.data.polygons)
    return dict(triangles=t,vertices=v,polygons=p)
log['before']=stats()
for o in meshes:
    bm=bmesh.new();bm.from_mesh(o.data)
    seen={}
    for f in bm.faces:
        seen.setdefault(tuple(sorted(tuple(round(c,5) for c in v.co) for v in f.verts)),[]).append(f)
    kill=[]
    for g in seen.values():
        if len(g)<2: continue
        opposite=any(g[0].normal.dot(h.normal)<0 for h in g[1:])
        kill+=g if opposite else g[1:]      # facing pairs are hidden internal walls
    n0=len(bm.verts)
    if kill: bmesh.ops.delete(bm,geom=kill,context='FACES');log['duplicate_faces_removed'][o.name]=len(kill)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)    # UVs are per corner, so they survive
    if n0-len(bm.verts): log['vertices_welded'][o.name]=n0-len(bm.verts)
    for f in bm.faces: f.smooth=True
    bm.to_mesh(o.data);bm.free();o.data.update()
# Source has no normals. Smooth them with a 40 degree crease; paint panels share one pool so panel seams do not show.
pools={}
for o in meshes:
    k='paint' if o.name.split('__')[1].startswith('body') else o.name
    pools.setdefault(k,[]).append(o)
for group in pools.values():
    at={}
    for o in group:
        M=o.matrix_world;R=M.to_3x3()
        for f in o.data.polygons:
            for vi in f.vertices:
                at.setdefault(tuple(round(c,4) for c in M@o.data.vertices[vi].co),[]).append((R@f.normal,f.area))
    for o in group:
        M=o.matrix_world;R=M.to_3x3();out=[]
        for f in o.data.polygons:
            n=(R@f.normal).normalized()
            for vi in f.vertices:
                acc=n*0
                for m,a in at[tuple(round(c,4) for c in M@o.data.vertices[vi].co)]:
                    if m.length and m.normalized().dot(n)>math.cos(math.radians(40)): acc+=m*a
                out.append((R.inverted()@(acc if acc.length else n)).normalized())
        o.data.normals_split_custom_set(out)
# naming and hierarchy
names={'bodyL':'Paint_Left','bodyR':'Paint_Right','side':'Wheel_Face','front':'Front_Face','rear':'Rear_Face','blue':'Mirror_Blue','silver':'Silver','black':'Black','carbon':'Carbon','cyan':'Cyan_Light','tyre':'Tyre'}
for o in meshes:
    part,m=o.name.split('__');o.name=o.data.name=f'{part}_{names[m]}'
for m in bpy.data.materials:
    old=m.name
    if old not in names: continue
    img=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    m.name='M_'+names[old];img.name='T_'+names[old];m.blend_method='OPAQUE'
    if old=='cyan':
        nt=m.node_tree;b=nt.nodes['Principled BSDF'];tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
        nt.links.new(tex.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.0
world=sc.objects.get('world')
if world: world.name='NEXUS01_Root'
bpy.context.view_layer.update()
log['after']=stats()
# normal direction check: face winding against shading normals
flipped=total=0
for o in meshes:
    me=o.data;cn=me.corner_normals
    for p in me.polygons:
        total+=1
        if sum((cn[i].vector.dot(p.normal) for i in p.loop_indices))<0: flipped+=1
log['faces_winding_vs_normal_mismatch']=[flipped,total]
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=f'{D}/source/NEXUS01_V4_Hypercar.blend',compress=True)
n='NEXUS01_V4_Hypercar'
bpy.ops.export_scene.gltf(filepath=f'{D}/models/glb/{n}.glb',export_format='GLB')
bpy.ops.export_scene.gltf(filepath=f'{D}/models/gltf/{n}.gltf',export_format='GLTF_SEPARATE',export_texture_dir='textures')
# FBX needs one distinct file per image, otherwise packed textures collapse into one
for i in bpy.data.images:
    q=f'{D}/models/gltf/textures/{i.name}.png'
    if os.path.exists(q):
        i.unpack(method='REMOVE') if i.packed_file else None
        i.filepath=q;i.reload()
bpy.ops.export_scene.fbx(filepath=f'{D}/models/fbx/{n}.fbx',path_mode='COPY',embed_textures=True,object_types={'EMPTY','MESH'},mesh_smooth_type='FACE')
assert hashlib.sha256(open(src,'rb').read()).hexdigest()==sha
json.dump(log,open(f'{D}/qc/build_log.json','w'),indent=1)
print(json.dumps(log))
