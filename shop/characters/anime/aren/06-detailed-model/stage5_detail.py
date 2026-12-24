import bpy,bmesh,math,json
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import os
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/' if '06-detailed-model' in __file__ else '/home/claude/yt-mainan/shop/characters/anime/aren/'
OUT=BASE+'06-detailed-model/'
bpy.ops.wm.open_mainfile(filepath=BASE+'05-anatomy-test/AREN_Anatomy_v02.blend')
S=bpy.context.scene; D=bpy.data
R=D.objects['AREN_TestRig']
for pb in R.pose.bones: pb.rotation_quaternion=(1,0,0,0); pb.rotation_euler=(0,0,0)
R.location=(0,0,0); bpy.context.view_layer.update()
def O(n): return D.objects['AREN_'+n]
def MAT(n): return D.materials[n]
def newmat(n,c,rough=.6,metal=0):
    m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    m.diffuse_color=(*c,1); return m
thread=newmat('Thread',(.35,.38,.45),.8); white=newmat('EyeHighlight',(1,1,1),.3)

def weight_from(o,src):
    kd=KDTree(len(src.data.vertices))
    for v in src.data.vertices: kd.insert(v.co,v.index)
    kd.balance(); names=[g.name for g in src.vertex_groups]
    for v in o.data.vertices:
        i=kd.find(v.co)[1]
        for g in src.data.vertices[i].groups:
            n=names[g.group]; (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index],g.weight,'REPLACE')
    o.parent=R; o.modifiers.new('rig','ARMATURE').object=R
def mesh(name,verts,faces,mat,src):
    me=D.meshes.new(name); me.from_pydata(verts,[],faces)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(mat); o=D.objects.new('AREN_'+name,me); S.collection.objects.link(o); weight_from(o,src); return o
def join(parts):
    vs=[];fs=[]
    for v,f in parts:
        k=len(vs); vs+=v; fs+=[tuple(i+k for i in t) for t in f]
    return vs,fs
def tube(path,r,n=6,closed=False):
    vs=[];fs=[]; L=len(path); radii=r if isinstance(r,list) else [r]*L
    for i,p in enumerate(path):
        t=(path[(i+1)%L if closed else min(i+1,L-1)]-path[(i-1)%L if closed else max(i-1,0)]).normalized()
        a=t.orthogonal().normalized() if i==0 else (a-t*a.dot(t)).normalized(); b=t.cross(a)
        vs+=[p+(a*math.cos(2*math.pi*k/n)+b*math.sin(2*math.pi*k/n))*radii[i] for k in range(n)]
    for i in range(L if closed else L-1):
        j=(i+1)%L
        fs+=[(i*n+k,i*n+(k+1)%n,j*n+(k+1)%n,j*n+k) for k in range(n)]
    if not closed: fs+=[tuple(range(n))[::-1],tuple((L-1)*n+k for k in range(n))]
    return vs,fs
def box(c,sx,sy,sz,bev=.25):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=V((v.co.x*sx,v.co.y*sy,v.co.z*sz))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(sx,sy,sz)*bev,segments=2,affect='EDGES',profile=.5)
    bm.verts.index_update()
    r=([v.co+V(c) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces]); bm.free(); return r
def bvh(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def project(o,pts,direction,off=.0015):
    t=bvh(o); d=V(direction).normalized(); out=[]
    for p in pts:
        h=t.ray_cast(V(p)-d*.6,d)
        if h[0] is not None: out.append(h[0]-d*off)
    return out
def stitches(path,step=.009,ln=.0055,r=.00065):
    parts=[];acc=0
    for a,b in zip(path,path[1:]):
        L=(b-a).length
        if L<1e-6 or L>.05: continue
        u=(b-a)/L
        while acc<L:
            p=a+u*acc; parts.append(tube([p,p+u*ln],r,3)); acc+=step
        acc-=L
    return parts
def line(a,b,n=24): return [V(a).lerp(V(b),i/n) for i in range(n+1)]
def stitch_on(name,src,a,b,d):
    p=project(O(src),line(a,b),d)
    s=stitches(p)
    if s: mesh(name,*join(s),thread,O(src))
def subdiv(o,smooth=.0,cuts=1):
    bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True,smooth=smooth); bm.to_mesh(o.data); bm.free()

# ---- 1. baggy pants with folds, crotch no longer intersects
def legdef(c,s):
    k=1 if s=='L' else -1; z=c.z
    ax=V((k*(.072+(.80-z)*.085),0,z))
    g=math.exp(-((z-.43)/.13)**2)
    d=c-ax; d.z=0
    f=1+.24*g
    ang=math.atan2(d.y,d.x)
    fold=0
    for zc,amp in((.34,.0055),(.375,.0045),(.50,.0035),(.54,.0028)):
        fold+=amp*math.exp(-((z-zc-.012*math.sin(2*ang+zc*40))/.010)**2)
    n=d.normalized() if d.length>1e-5 else V((k,0,0))
    p=ax+d*f+n*fold
    if z<.33: p=ax+d*(1+.24*g*max(0,(z-.296)/.034))+n*fold*.4
    p.x=k*max(k*p.x,.0025)
    return p
for s in 'LR':
    o=O('L01_Pants_'+s); subdiv(o,.0)
    for v in o.data.vertices: v.co=legdef(v.co,s)
    for n in('Cargo','Flap','Snap'):
        q=O('L03_%s_%s'%(n,s)); c=sum((v.co for v in q.data.vertices),V())/len(q.data.vertices)
        delta=legdef(V((c.x*.93,c.y,c.z)),s)-V((c.x*.93,c.y,c.z))
        for v in q.data.vertices: v.co+=V((delta.x,0,0))
    src=O('L01_Pants_'+s); k=1 if s=='L' else -1
    stitch_on('D_StitchPantsFront_'+s,'L01_Pants_'+s,(k*.075,0,.72),(k*.11,0,.34),(0,1,0))
    stitch_on('D_StitchPantsBack_'+s,'L01_Pants_'+s,(k*.075,0,.72),(k*.11,0,.34),(0,-1,0))
    piping=project(src,line((0,-.015,.47),(0,.035,.32)),(-k,0,0),.002)
    if len(piping)>2: mesh('D_PantsGoldSeam_'+s,*tube(piping,.0028),MAT('Gold'),src)
    # pocket button, flap stitching
    fl=O('L03_Flap_'+s); cg=O('L03_Cargo_'+s)
    xo=max(k*v.co.x for v in cg.data.vertices)
    mesh('D_CargoStitch_'+s,*join(stitches([V((k*(xo+.0008),y,z)) for y,z in((-.05,.57),(-.05,.497),(.025,.497),(.025,.57))])),thread,cg)
# jacket / sleeves folds
for n,amp,freq in(('U04_Jacket',.0022,34),('U05_Sleeve_L',.002,45),('U05_Sleeve_R',.002,45),('U06_Hood',.003,30)):
    o=O(n); subdiv(o,.0); me=o.data; me.update()
    nr=[v.normal.copy() for v in me.vertices]
    for v,nn in zip(me.vertices,nr):
        v.co+=nn*amp*noise.noise(V((v.co.x*freq,v.co.y*freq,v.co.z*freq*1.8)))

# ---- 2. layered hair
hc=V((0,.008,1.375))
spikes=[o for o in D.objects if o.name.startswith(('AREN_H05_','AREN_H06_')) and o.name!='AREN_H05_HairCap']
for o in spikes:
    pts=[v.co.copy() for v in o.data.vertices]
    base=sorted(pts,key=lambda p:(p-hc).length)[:5]; b=sum(base,V())/5
    for i,(sc,ang,dz) in enumerate(((.72,13,-.006),(.55,-15,.004))):
        M=Matrix.Translation(hc+V((0,0,dz)))@Matrix.Rotation(math.radians(ang),4,'Z')@Matrix.Translation(-hc)
        nv=[M@(b+(p-b)*sc) for p in pts]
        mesh('%s_layer%d'%(o.name[5:],i),nv,[tuple(p.vertices) for p in o.data.polygons],MAT('Hair'),o)

# ---- 3. face: eye highlights, upper lids, ear inner
for s,k in(('L',1),('R',-1)):
    ir=O('H03_Iris_'+s); y=min(v.co.y for v in O('H03_Pupil_'+s).data.vertices)-.0008
    mesh('D_EyeGlint_'+s,*join([box((k*.033-.0042,y,1.3335),.0055,.0012,.0062,.45),box((k*.033+.004,y,1.3232),.0028,.001,.0028,.45)]),white,ir)
    lid=[V((k*x,yy,z)) for x,yy,z in((.012,-.094,1.339),(.023,-.0975,1.344),(.037,-.0965,1.346),(.050,-.091,1.343),(.060,-.084,1.337))]
    mesh('D_UpperLid_'+s,*tube(lid,[.0012,.0022,.0026,.0022,.0009],6),MAT('Black'),O('H04_Lash_'+s))
    ear=[V((k*.1005,.007+.009*math.cos(a),1.322+.017*math.sin(a))) for a in [i*.45 for i in range(3,12)]]
    mesh('D_EarHelix_'+s,*tube(ear,.0022,5),MAT('Skin'),O('H01_Ear_'+s))

# ---- 4. goggles mechanism
for s,k in(('L',1),('R',-1)):
    fr=O('H08_Frame_'+s)
    parts=[box((k*x,-.1315,z),.006,.005,.006,.35) for x,z in((.013,1.448),(.061,1.448),(.013,1.414),(.061,1.414))]
    parts.append(box((k*.078,-.114,1.43),.013,.016,.02))
    mesh('D_GoggleRivets_'+s,*join(parts),MAT('Gold'),fr)
    mesh('D_GoggleGlint_'+s,*tube([V((k*.024,-.1295,1.437)),V((k*.045,-.1295,1.441))],.0016,4),white,fr)

# ---- 5. upper body hardware
jk=O('U04_Jacket')
zp=[box((0 ,-.0775 ,.918+i*.0062),.0085 if i%2 else .0075,.003,.0032,.2) for i in range(27)]
mesh('D_ZipTeeth',*join(zp),MAT('Gold'),O('D02_Zip'))
def frame(c,w,h,r=.0038):
    x,y,z=c
    return tube([V((x-w,y,z-h)),V((x+w,y,z-h)),V((x+w,y,z+h)),V((x-w,y,z+h))],r,6,True)
for s,k in(('L',1),('R',-1)):
    st=O('U07_Strap_'+s); t=bvh(st); parts=[]
    for z in(1.12,1.005):
        h=t.ray_cast(V((k*.084,-.6,z)),V((0,1,0)))
        if h[0]: parts.append(frame((h[0].x,h[0].y-.003,z),.017,.013))
    if parts: mesh('D_StrapBuckle_'+s,*join(parts),MAT('Gold'),st)
    stitch_on('D_StitchJacketFront_'+s,'U04_Jacket',(k*.108,0,.94),(k*.108,0,1.13),(0,1,0))
    stitch_on('D_StitchHem_'+s,'U04_Jacket',(k*.065,0,.945),(k*.135,0,.945),(0,1,0))
    stitch_on('D_StitchBack_'+s,'U04_Jacket',(k*.09,0,.945),(k*.09,0,1.04),(0,-1,0))
    sl=O('U05_Sleeve_'+s)
    stitch_on('D_StitchSleeve_'+s,'U05_Sleeve_'+s,(k*.13,0,1.14),(k*.245,0,1.04),(0,1,0))
    h=bvh(sl).ray_cast(V((k*.19,-.6,1.08)),V((0,1,0)))
    if h[0]:
        x,y,z=h[0]; mesh('D_SleeveBand_'+s,*join([box((x,y-.001,z),.042,.006,.013),frame((x,y-.005,z),.008,.008,.0024)]),MAT('Black'),sl)
        o=D.objects['AREN_D_SleeveBand_'+s]; o.data.materials.append(MAT('Gold'))
        n=len(box((0,0,0),1,1,1)[1])
        for p in o.data.polygons[n:]: p.material_index=1
    # hood drawstring + metal tip
    ds=[V((k*x,y,z)) for x,y,z in((.038,-.072,1.158),(.045,-.096,1.12),(.043,-.101,1.085),(.046,-.103,1.055))]
    mesh('D_Drawcord_'+s,*tube(ds,.0026,6),MAT('Blue'),jk)
    mesh('D_DrawTip_'+s,*tube([ds[-1],ds[-1]+V((0,0,-.02))],.0042,8),MAT('Gold'),jk)
# belt ring and loops
bt=O('L02_Belt')
mesh('D_BeltRing',*tube([V((.078+.017*math.cos(a),-.083,.866+.019*math.sin(a))) for a in [i*math.pi/10 for i in range(20)]],.0032,6,True),MAT('Gold'),bt)
mesh('D_BeltLoops',*join([box((x,y,.901),.012,.007,.047) for x,y in((.05,-.077),(-.05,-.077),(.05,.077),(-.05,.077))]),MAT('Black'),bt)

# ---- 6. back emblem on blue panel
pb=O('L05_PanelBack_R'); t=bvh(pb)
cz=.60
pv=[v.co for v in pb.data.vertices if abs(v.co.z-cz)<.06]
if pv:
    cx=sum(p.x for p in pv)/len(pv)
    def glyph(pts,r=.004):
        p=project(pb,[V((cx+x,0,cz+z)) for a,b in zip(pts,pts[1:]) for x,z in [(a[0]+(b[0]-a[0])*i/8,a[1]+(b[1]-a[1])*i/8) for i in range(9)]],(0,-1,0),.004)
        return tube(p,r,6) if len(p)>2 else ([],[])
    mesh('D_BackEmblem',*join([glyph([(0,.05),(.018,.015),(0,-.045),(-.018,.015),(0,.05)]),glyph([(-.034,.035),(-.026,0),(0,-.022),(.026,0),(.034,.035)]),glyph([(0,.028),(0,-.02)],.003)]),white,pb)

# ---- 7. gloves: knuckle plate, strap, finger seams
for s,k in(('L',1),('R',-1)):
    g=O('A04_Glove_'+s); xo=max(k*v.co.x for v in g.data.vertices)
    mesh('D_GloveStrap_'+s,*join([box((k*(.391),.006,.869),.012,.06,.011),box((k*.398,-.026,.866),.012,.006,.014)]),MAT('Black'),O('A04_Cuff_'+s))
    mesh('D_Knuckles_'+s,*join([box((k*(xo-.004),y,.822),.008,.0105,.012,.4) for y in(-.017,-.002,.014,.028)]),MAT('Black'),g)
    for i in range(1,5):
        f=O('A05_Finger%d_%s'%(i,s)); c=sum((v.co for v in f.data.vertices),V())/len(f.data.vertices)
        mesh('D_FingerSeam%d_%s'%(i,s),*tube([c+V((.0085*math.cos(a),.0085*math.sin(a),-.008)) for a in [j*math.pi/5 for j in range(10)]],.0011,4,True),thread,f)

# ---- 8. boots: toe cap, heel counter, straps, treads
for s,k in(('L',1),('R',-1)):
    cx=k*.116; foot=O('F04_Foot_'+s); sole=O('F06_Sole_'+s); sh=O('F04_Shaft_'+s)
    mesh('D_Tread_'+s,*join([box((cx,y,.002),.115,.014,.008,.2) for y in(-.185,-.155,-.125,-.095,-.035,-.005,.025,.055)]),MAT('Leather'),sole)
    mesh('D_HeelCounter_'+s,*box((cx,.071,.085),.095,.018,.075,.35),MAT('Blue'),foot)
    mesh('D_HeelBand_'+s,*join([box((cx,.079,.105),.10,.008,.012),box((cx,.078,.15),.018,.008,.05)]),MAT('Gold'),foot)
    bumper=[V((cx+.068*math.sin(a),-.135-.062*math.cos(a),.047)) for a in [(-1.6+i*.2) for i in range(17)]]
    mesh('D_ToeBumper_'+s,*tube(bumper,.0065,6),MAT('White'),O('F04_Toe_'+s))
    parts=[]
    for z in(.205,.228,.251):
        p=project(O('F04_Tongue_'+s),[V((cx-.028,0,z-.007)),V((cx,0,z)),V((cx+.028,0,z+.007))],(0,1,0),.002)
        if len(p)>1: parts.append(tube(p,.0033,5))
    if parts: mesh('D_Laces_'+s,*join(parts),MAT('Black'),sh)
    p=project(sh,line((cx+k*.01,0,.1),(cx+k*.01,0,.26)),(-k,0,0))
    st=stitches(p)
    if st: mesh('D_BootStitch_'+s,*join(st),thread,sh)

# ---- normals
for o in [o for o in S.objects if o.type=='MESH']:
    for p in o.data.polygons: p.use_smooth=not any(k in o.name for k in('H05_','H06_'))  or 'HairCap' in o.name
    if any(p.use_smooth for p in o.data.polygons): o.data.set_sharp_from_angle(angle=math.radians(42))

for n in('H04_Brow_R','H04_Brow_L','U03_CollarTrim','D02_ZipPull'):
    o=O(n); others={x.name:bvh(x) for x in S.objects if x.type=='MESH' and x!=o and x.data.polygons and x.name.startswith(('AREN_H01_Head','AREN_U02','AREN_U03_Collar','AREN_D02_Zip','AREN_D_ZipTeeth'))}
    best=None
    for t in others.values():
        for v in o.data.vertices:
            h=t.find_nearest(v.co)
            if h[0] is not None and (best is None or h[3]<best[0]): best=(h[3],h[0]-v.co)
    if best and best[0]>.001:
        d=best[1]*(1+.001/best[0])
        for v in o.data.vertices: v.co+=d

# ---- QA
for o in [o for o in S.objects if o.type=='MESH' and not o.data.polygons]: print('EMPTY',o.name); D.objects.remove(o)
ms=[o for o in S.objects if o.type=='MESH']
def tris(): return sum(len(p.vertices)-2 for o in ms for p in o.data.polygons)
qa=dict(objects=len(ms),tris=tris(),quads=0,faces=0,boundary_edges={},nonmanifold={},loose_verts=0,zero_faces=0,unweighted=0,floating={})
trees={o.name:bvh(o) for o in ms}
for o in ms:
    bm=bmesh.new(); bm.from_mesh(o.data)
    b=sum(e.is_boundary for e in bm.edges); n=sum(len(e.link_faces)>2 for e in bm.edges)
    if b: qa['boundary_edges'][o.name]=b
    if n: qa['nonmanifold'][o.name]=n
    qa['loose_verts']+=sum(not v.link_faces for v in bm.verts)
    qa['zero_faces']+=sum(f.calc_area()<1e-10 for f in bm.faces)
    qa['faces']+=len(bm.faces); qa['quads']+=sum(len(f.verts)==4 for f in bm.faces); bm.free()
    qa['unweighted']+=sum(not v.groups for v in o.data.vertices)
    pts=[v.co for v in o.data.vertices][::max(1,len(o.data.vertices)//60)]
    best=9
    for n2,t in trees.items():
        if n2==o.name: continue
        if trees[o.name].overlap(t): best=0; break
        best=min(best,min(t.find_nearest(p)[3] for p in pts))
        if best<.004: break
    if best>=.004: qa['floating'][o.name]=round(best,4)
# ---- save + LOD
bpy.ops.wm.save_as_mainfile(filepath=OUT+'AREN_Detail_v03.blend',compress=True)
def export(n): bpy.ops.export_scene.gltf(filepath=OUT+n+'.glb',export_apply=False)
export('AREN_Detail_v03_LOD0'); qa['lod']={'LOD0':qa['tris']}
for name,ratio,drop in(('LOD1',.55,('Stitch','FingerSeam','Tread')),('LOD2',.35,('Stitch','FingerSeam','Tread','ZipTeeth','Laces','Glint','Rivets','layer1'))):
    bpy.ops.wm.open_mainfile(filepath=OUT+'AREN_Detail_v03.blend'); S=bpy.context.scene
    for o in [o for o in S.objects if o.type=='MESH']:
        if any(d in o.name for d in drop): bpy.data.objects.remove(o); continue
        if len(o.data.polygons)>60:
            bpy.context.view_layer.objects.active=o
            m=o.modifiers.new('dec','DECIMATE'); m.ratio=ratio
            bpy.ops.object.modifier_move_to_index(modifier='dec',index=0); bpy.ops.object.modifier_apply(modifier='dec')
    qa['lod'][name]=sum(len(p.vertices)-2 for o in S.objects if o.type=='MESH' for p in o.data.polygons)
    export('AREN_Detail_v03_'+name)
json.dump(qa,open(OUT+'quality_data.json','w'),indent=1)
print(json.dumps(qa))
