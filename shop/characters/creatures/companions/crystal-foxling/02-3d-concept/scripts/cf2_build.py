"""Stage 2 build ON TOP of the Stage 1 file. usage: python cf2_build.py <stage1.blend> <out.blend>"""
import sys,os,math,bpy,bmesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from cf2_lib import *
src,dst=sys.argv[1],os.path.abspath(sys.argv[2])
bpy.ops.wm.open_mainfile(filepath=src); sc=bpy.context.scene; sc.name='CF_Stage02'
def coll(n,parent):
    c=bpy.data.collections.new(n); parent.children.link(c); return c
# keep Stage 1 inside the same file as an archive
arch=coll('CF_Archive_Stage01',sc.collection)
for n in ('CF_Character','CF_Exploration','CF_Studio'):
    c=bpy.data.collections[n]; sc.collection.children.unlink(c); arch.children.link(c)
CHAR=coll('CF2_Character',sc.collection)
C={n:coll('CF2_'+n,CHAR) for n in ['Body','Head','Face','Ears','Horns','Legs','Paws','Tail','Accessories','Rig_Pivots']}
EXP=coll('CF2_Exploration',sc.collection)
STUDIO=coll('CF2_Studio',sc.collection)
m=M()
# ---- torso and neck
bm=bmesh.new()
loft_bm(bm,[(0,-15,20,3,4),(0,-12,19.5,8,7.8),(0,-7,19.5,9,8.2),(0,-1,19,7.4,6.6),(0,4,19.5,8.2,7.4),(0,8,20,6.4,6.2),(0,11,20,3,3)],seg=48,sub=10)
for s in (1,-1):
    lock(bm,(s*6,-9,19),(s*10.5,-4,15),2.6,1.8,(0,0,-1),side=(0,1,0))
    lock(bm,(s*5,-4,15),(s*7,1,11.5),2.2,1.6,side=(0,1,0))
    lock(bm,(s*6,6,23),(s*9,12,22),2.6,1.8,side=(0,1,0))
tm=mat('FurBody',WHITE,.85,marks=[(BLUE,(0,-1,29),(7.6,10.5,6.5),(0,0,0))]+[(BLUE,(s*8.5,0,23),(5,1.4,5),(-28,0,0)) for s in (1,-1)])
torso=fused('CF2_GEO_Torso',bm,C['Body'],tm,voxel=.32,smooth=6,ratio=.25)
bm=bmesh.new()
loft_bm(bm,[(0,-8,22,7.2,6.4),(0,-11,28,6.6,6),(0,-11,35,5.4,5)],seg=40,sub=8)
for base,tip,w,t in (((0,-14,29),(0,-19,14),4.2,2.4),((3,-14,29),(5.5,-18.5,17),3.4,2.2),((-3,-14,29),(-5.5,-18.5,17),3.4,2.2),
    ((5,-12,29),(10.5,-15,19.5),3.2,2.2),((-5,-12,29),(-10.5,-15,19.5),3.2,2.2),((6,-10,30),(12.5,-9,23),3.2,2.2),((-6,-10,30),(-12.5,-9,23),3.2,2.2),
    ((5,-8,31),(9,-2,26),3.0,2.2),((-5,-8,31),(-9,-2,26),3.0,2.2),((0,-6,32),(0,2,28),3.6,2.4),
    ((0,-13,25),(2.5,-19.5,20),2.0,1.4),((0,-13,25),(-2.5,-19.5,20),2.0,1.4)):
    lock(bm,base,tip,w,t,side=(1,0,0) if abs(base[0])<4 else (0,1,0))
neck=fused('CF2_GEO_Neck',bm,C['Body'],m['fur'],voxel=.3,smooth=4,ratio=.25)
# ---- head, face, ears, horns, tail
H=head(C['Head'],'A'); face_o=face(C['Face'],H,'A')
ear_o=ears(C['Ears'],'B'); horn_o=horns(C['Horns'],'B'); tail_o=tail(C['Tail'],'A')
legs={}; paws={}; ank={}
def cuff(name,px,py):
    bm=bmesh.new(); N=24; rings=[]
    for k in range(N):
        a=2*math.pi*k/N; front=max(0,-math.sin(a))
        top=5.6+(1.9*front**6)+(.55 if k%3==0 else 0)
        rings.append([bm.verts.new(V((px+math.cos(a)*r,py-.25+math.sin(a)*r*1.04,z))) for r,z in ((3.45,3.5),(3.75,4.1),(3.3,top),(2.8,top-.2),(2.75,3.5))])
    for k in range(N):
        a,b=rings[k],rings[(k+1)%N]
        for j in range(5): bm.faces.new((a[j],b[j],b[(j+1)%5],a[(j+1)%5]))
    o=obj(name,bm,C['Accessories'],[m['gold']],False); return o
for s,t in ((1,'L'),(-1,'R')):
    for tag in ('Front','Hind'):
        k=f'{tag}.{t}'; legs[k]=leg(C['Legs'],tag,s,t); paws[k]=paw(C['Paws'],'A',tag,s,t)
        ank[k]=cuff(f'CF2_GEO_Acc_Anklet_{k}',s*LEGS[tag][-1][0],LEGS[tag][-1][1])
# ---- V collar + gem, projected on the neck fur
surf=Surf(neck)
def onfur(p,off):
    p=Vector(p); axis=Vector((0,-9,p.z)); d=(p-axis).normalized()
    h=surf.t.ray_cast(V(axis+d*30),-d,1.0)
    return (h[0]*100 if h[0] else p)+d*off
half=[(0,-20,19),(3,-19,21),(6,-16,24),(8.5,-11,26.5),(8,-6,29),(4.5,-3,28),(0,-2,28.3)]
pts=[onfur(q,.7) for q in half]
full=pts+[Vector((-q.x,q.y,q.z)) for q in pts[::-1][1:]]
S=catmull([list(q) for q in full],8); bm=bmesh.new()
loft_bm(bm,[(*q,.55,1.25) for q in S],seg=8,sub=1,side=(0,-1,0.02))
strap=obj('CF2_GEO_Acc_Collar',bm,C['Accessories'],[m['gold']])
gy=pts[0].y-.95   # gem sits in front of the collar
def diamond(name,y,w,h,depth,mt,z=18.5):
    bm=bmesh.new()
    pts=[(w,y,z),(0,y,z+h),(-w,y,z),(0,y,z-h)]
    mid=[bm.verts.new(V(p)) for p in pts]
    table=[bm.verts.new(V((p[0]*.5,y-depth,z+(p[2]-z)*.5))) for p in pts]
    back=bm.verts.new(V((0,y+1.2,z)))
    for i in range(4):
        j=(i+1)%4; bm.faces.new((mid[i],mid[j],table[j],table[i])); bm.faces.new((mid[j],mid[i],back))
    bm.faces.new(table)
    return obj(name,bm,C['Accessories'],[mt],False)
frame=diamond('CF2_GEO_Acc_GemFrame',gy,4.4,5.4,1.0,m['gold'])
gem=diamond('CF2_GEO_Acc_Gem',gy-.9,2.7,3.5,1.5,m['gem'])
# ---- pivots for rigging (meshes keep world-zero origins so painted marks stay put)
def pivot(n,loc,parent=None):
    e=bpy.data.objects.new('CF2_PIVOT_'+n,None); C['Rig_Pivots'].objects.link(e); e.empty_display_size=.02; e.location=V(loc)
    if parent: e.parent=parent; bpy.context.view_layer.update(); e.matrix_parent_inverse=parent.matrix_world.inverted()
    return e
def attach(o,p):
    bpy.context.view_layer.update(); o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted()
root=pivot('Root',(0,0,0)); chest=pivot('Chest',(0,-6,20),root); pn=pivot('Neck',(0,-10,26),chest); ph=pivot('Head',(0,-11,33),pn)
pj=pivot('Jaw',(0,-15,33),ph); pt=pivot('Tail',(0,9,20),chest)
attach(torso,chest); attach(neck,pn); attach(H,ph)
for o in face_o: attach(o,pj if o.name.endswith('_Jaw') else ph)
for t,s in (('L',1),('R',-1)):
    pe=pivot('Ear.'+t,(s*9,-7,47),ph)
    for o in ear_o:
        if o.name.endswith('.'+t): attach(o,pe)
    for o in horn_o:
        if o.name.endswith('.'+t): attach(o,ph)
    for tag in ('Front','Hind'):
        k=f'{tag}.{t}'; x=s*LEGS[tag][-1][0]; y=LEGS[tag][-1][1]
        pl=pivot('Leg_'+k,(s*LEGS[tag][0][0],LEGS[tag][0][1],LEGS[tag][0][2]),chest); pp=pivot('Paw_'+k,(x,y,4),pl)
        attach(legs[k],pl); attach(ank[k],pl)
        for o in paws[k]: attach(o,pp)
for o in tail_o: attach(o,pt)
for o in (strap,frame,gem): attach(o,pn)
# ---- alternatives kept in the file (hidden), one column per letter
for kind,fn in (('head',lambda c,p,s:[head(c,p,s)]),('horn',horns),('ear',ears),('tail',tail),('paw',lambda c,p,s:paw(c,p,'Front',1,'L',s))):
    k=coll('CF2_EXP_'+kind,EXP)
    for i,p in enumerate('ABC'):
        for o in fn(k,p,'__'+p): o.location.x+=.8*(i+1); o.location.z+={'head':0,'horn':.8,'ear':1.6,'tail':2.4,'paw':3.2}[kind]
# ---- studio and cameras
bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,radius=.6,segments=96)
fl=obj('CF2_STUDIO_Floor',bm,STUDIO,[mat('Floor','1A2740',.9)],False); fl.location.z=-.0012
cams=bpy.data.collections['CF_Cameras']
def cam(n,loc,tg,ortho):
    c=bpy.data.cameras.new(n); c.type='ORTHO'; c.ortho_scale=ortho*.01; o=bpy.data.objects.new(n,c); cams.objects.link(o)
    o.location=V(loc); o.rotation_euler=(V(tg)-V(loc)).to_track_quat('-Z','Y').to_euler()
cam('CF2_CAM_Front',(0,-200,33),(0,0,33),80); cam('CF2_CAM_Side',(200,8,33),(0,8,33),80); cam('CF2_CAM_Back',(0,200,33),(0,0,33),80)
cam('CF2_CAM_Top',(0,8,200),(0,8,0),80); cam('CF2_CAM_34',(115,-165,70),(0,4,32),80); cam('CF2_CAM_34Back',(130,165,80),(0,6,31),80)
def layer(n,lc=None):
    lc=lc or bpy.context.view_layer.layer_collection
    if lc.name==n: return lc
    for c in lc.children:
        r=layer(n,c)
        if r: return r
for n in ('CF_Archive_Stage01','CF2_Exploration'): layer(n).exclude=True
sc.camera=bpy.data.objects['CF2_CAM_34']; sc.render.resolution_x=sc.render.resolution_y=1400; sc.render.filepath='//renders/render.png'
sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.render.film_transparent=False
bpy.ops.wm.save_as_mainfile(filepath=dst,compress=True)
print('saved')
