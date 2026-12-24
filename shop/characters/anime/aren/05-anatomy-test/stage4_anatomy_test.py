import bpy,bmesh,math,json,mathutils
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
OUT='/home/claude/out/'; S=bpy.context.scene; V=Vector
def bake():
    dg=bpy.context.evaluated_depsgraph_get()
    ms=[o for o in S.objects if o.type=='MESH']
    new={o:bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in ms}
    for o,m in new.items():
        mw=o.matrix_world.copy(); o.modifiers.clear(); o.data=m; m.transform(mw); o.parent=None; o['grp']=o.get('grp','')
        o.matrix_world=Matrix()
    return ms
groups={o.name:o.parent.name for o in S.objects if o.type=='MESH'}
M=bake()
for e in [o for o in S.objects if o.type!='MESH']: bpy.data.objects.remove(e)
def zr():
    z=[v.co.z for o in M for v in o.data.vertices]; return min(z),max(z)
def measure():
    top=zr()[1]; h=bpy.data.objects['AREN_H01_Head'].data.vertices; chin=min(v.co.z for v in h)
    foot=[v.co.x for v in bpy.data.objects['AREN_F04_Foot_L'].data.vertices]
    return dict(height=round(top,3),head_with_hair=round(top-chin,3),heads_tall=round(top/(top-chin),2),boot_width=round(max(foot)-min(foot),3))
before=measure()
# --- corrections
pivot=V((0,0,min(v.co.z for v in bpy.data.objects['AREN_H01_Head'].data.vertices)))
for o in M:
    n=o.name
    if groups[n] in('Head','Hair','Goggles'):
        for v in o.data.vertices: v.co=pivot+(v.co-pivot)*0.88
    if groups[n]=='Boots':
        cx=0.115 if n.endswith('_L') else -0.115
        for v in o.data.vertices: v.co.x=cx+(v.co.x-cx)*1.18; v.co.y*=1.08
    if any(k in n for k in('Pants_L','Pants_R','Sleeve','Forearm','Legging','PanelBack','PanelFront')):
        bm=bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=1,use_grid_fill=True); bm.to_mesh(o.data); bm.free()
after=measure()
# --- rig
arm=bpy.data.armatures.new('AREN_TestRig'); R=bpy.data.objects.new('AREN_TestRig',arm); S.collection.objects.link(R)
bpy.context.view_layer.objects.active=R; bpy.ops.object.mode_set(mode='EDIT')
def B(n,h,t,p=None):
    b=arm.edit_bones.new(n); b.head=h; b.tail=t
    if p: b.parent=arm.edit_bones[p]
B('root',(0,0,0),(0,0,.1)); B('hips',(0,0,.82),(0,0,.92),'root'); B('spine',(0,0,.92),(0,0,1.04),'hips')
B('chest',(0,0,1.04),(0,0,1.16),'spine'); B('neck',(0,0,1.16),(0,0,1.24),'chest'); B('head',(0,0,1.24),(0,0,1.46),'neck')
J={}
for s,k in(('L',1),('R',-1)):
    sh=V((.115*k,0,1.11)); el=V((.265*k,.005,.985)); wr=V((.39*k,.005,.87))
    hp=V((.07*k,0,.80)); kn=V((.10*k,-.005,.50)); an=V((.115*k,0,.14))
    B('upperarm_'+s,sh,el,'chest'); B('forearm_'+s,el,wr,'upperarm_'+s); B('hand_'+s,wr,wr+V((.07*k,0,-.065)),'forearm_'+s)
    B('thigh_'+s,hp,kn,'hips'); B('shin_'+s,kn,an,'thigh_'+s); B('foot_'+s,an,(.115*k,-.14,.05),'shin_'+s)
    B('cloth_'+s,(.10*k,0,.88),(.16*k,0,.50),'hips')
    J.update({'shoulder_'+s:sh,'elbow_'+s:el,'wrist_'+s:wr,'hip_'+s:hp,'knee_'+s:kn,'ankle_'+s:an})
bpy.ops.object.mode_set(mode='OBJECT')
def clamp(x): return max(0,min(1,x))
def weights(o,v):
    n=o.name; g=groups[n]; c=v.co; s='L' if (n.endswith('_L') or '_L_' in n or (not n.endswith('_R') and '_R_' not in n and c.x>0)) else 'R'
    if g in('Head','Hair','Goggles'): return {'head':1}
    if g=='Hands': return {'forearm_'+s:1} if 'Cuff' in n else {'hand_'+s:1}
    if g=='Boots': return {('shin_' if any(k in n for k in('Shaft','Collar','Ankle','Tongue','BluePatch')) else 'foot_')+s:1}
    if g=='Legs': return {'shin_'+s:1}
    if 'HemTrim' in n: return {'shin_'+s:1}
    if 'Cargo' in n or 'Flap_' in n and 'Pouch' not in n or 'Snap' in n: return {'thigh_'+s:1}
    if 'Pants_Hips' in n:
        t=clamp((.82-c.z)/.12)*clamp(abs(c.x)/.07)*.7; return {'thigh_'+s:t,'hips':1-t}
    if 'Pants_' in n:
        if c.z>.62: t=clamp((c.z-.68)/.12); return {'hips':t,'thigh_'+s:1-t}
        t=clamp((.56-c.z)/.12); return {'shin_'+s:t,'thigh_'+s:1-t}
    if 'Panel' in n:
        t=clamp((.88-c.z)/.3)*.65; return {'cloth_'+s:t,'hips':1-t}
    if g=='Arms' or 'Sleeve' in n or 'U05_Cuff' in n or 'D06' in n:
        d=abs(c.x)
        if 'Forearm' in n: t=clamp((d-.25)/.05); return {'forearm_'+s:t,'upperarm_'+s:1-t}
        if 'UnderSleeve' in n: t=clamp((d-.24)/.05); return {'forearm_'+s:t,'upperarm_'+s:1-t}
        t=clamp((d-.09)/.07); return {'upperarm_'+s:t,'chest':1-t}
    if g in('Belt','LowerBody'): return {'hips':1}
    if 'Neck' in n: t=clamp((c.z-1.17)/.07); return {'head':t,'neck':1-t}
    t=clamp((c.z-.94)/.12); return {'chest':t,'spine':1-t}
for o in M:
    for v in o.data.vertices:
        for b,w in weights(o,v).items():
            if w>0:(o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index],w,'REPLACE')
    o.parent=R; o.modifiers.new('rig','ARMATURE').object=R
# cloth bones follow thigh flexion
for s in 'LR':
    c=R.pose.bones['cloth_'+s].constraints.new('COPY_ROTATION'); c.target=R; c.subtarget='thigh_'+s
    c.target_space=c.owner_space='POSE' ; c.influence=.6
def rot(b,axis,deg):
    pb=R.pose.bones[b]; pb.rotation_mode='QUATERNION'; q=arm.bones[b].matrix_local.to_quaternion()
    pb.rotation_quaternion=(q.inverted()@Quaternion(axis,math.radians(deg))@q)@pb.rotation_quaternion
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def reset():
    for pb in R.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0)
    R.location=(0,0,0)
def A(s,up=0,fwd=0,elbow=0):
    k=1 if s=='L' else -1
    rot('upperarm_'+s,Y,-up*k); rot('upperarm_'+s,X,-fwd)
    if elbow: rot('forearm_'+s,X,-elbow)
def L(s,hip=0,knee=0,ankle=0):
    rot('thigh_'+s,X,-hip); rot('shin_'+s,X,knee); rot('foot_'+s,X,-ankle)
def evald():
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); res={}
    for o in M:
        e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles()
        res[o.name]=([v.co.copy() for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles]); e.to_mesh_clear()
    return res
def tree(E,names,excl=None,r=.075):
    P=[];T=[]
    for n in names:
        vs,ts=E[n]; k=len(P); P+=vs
        T+=[tuple(i+k for i in t) for t in ts if excl is None or (sum((vs[i] for i in t),V())/3-excl).length>r]
    return BVHTree.FromPolygons(P,T)
N=[o.name for o in M]
def sel(*keys,side=None):
    return [n for n in N if any(k in n for k in keys) and (side is None or n.endswith('_'+side) or ('_'+side+'_') in n)]
pairs={}
for s in 'LR':
    pairs['hand%s-paha/pinggul'%s]=(sel('A04_Glove','A05',side=s),sel('Pants','Pouch','Cargo','Panel'))
    pairs['lengan%s-torso'%s]=(sel('A03_Forearm','A04_Glove',side=s),sel('U02_Torso','U04_Jacket'))
    pairs['lengan%s-kepala/rambut'%s]=(sel('U05_Sleeve','U05_Cuff','A02','A03','A04','A05',side=s),sel('H01_Head','H05','H06'))
    pairs['paha%s-torso/jaket'%s]=(sel('L01_Pants_'+s,'L03_Cargo_'+s),sel('U02_Torso','U04_Jacket'))
    pairs['paha%s-panel'%s]=(sel('L01_Pants_'+s),sel('Panel','Pouch'))
pairs['rambut-hoodie']=(sel('H05','H06'),sel('U06'))
pairs['kaki L-R']=(sel('Pants_L','F04','F06',side='L'),sel('Pants_R','F04','F06',side='R'))
def hits():
    E=evald(); return {k:len(tree(E,a).overlap(tree(E,b))) for k,(a,b) in pairs.items()}
reset(); base=hits()
def ground():
    E=evald(); R.location.z=-min(v.z for vs,_ in E.values() for v in vs)
def P_neutral(): A('L',-25);A('R',-25)
def P_apose(): pass
def P_tpose(): A('L',43);A('R',43)
def P_armsup(): A('L',125);A('R',125)
def P_squat():
    for s in 'LR': L(s,95,115,20); A(s,-15,75,15)
    rot('spine',X,20)
def P_run():
    L('L',65,45,10); L('R',-30,95,-15); A('L',-30,-40,85); A('R',-30,55,85); rot('spine',X,12)
def P_kick(): L('L',105,10); A('L',20); A('R',20,30,30)
def P_twist():
    rot('spine',Z,20); rot('chest',Z,20); rot('head',Z,45); rot('head',X,-20); A('L',-15,100,100); A('R',-15,-45,20)
# render setup
S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True
S.view_settings.view_transform='Standard'; w=S.world or bpy.data.worlds.new('w'); S.world=w; w.color=(.18,.21,.27)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; C=bpy.data.objects.new('cam',cam); S.collection.objects.link(C); S.camera=C
def shot(name,a,scale=1.85,res=(500,700)):
    cam.ortho_scale=scale; a=math.radians(a); C.location=(5*math.sin(a),-5*math.cos(a),.82); C.rotation_euler=(math.pi/2,0,a)
    S.render.resolution_x,S.render.resolution_y=res; S.render.filepath=OUT+name+'.png'; bpy.ops.render.render(write_still=True)
report=dict(before=before,after=after,baseline=base,poses={},rom={})
poses=dict(neutral=P_neutral,apose=P_apose,tpose=P_tpose,arms_up=P_armsup,squat=P_squat,run=P_run,high_kick=P_kick,twist=P_twist)
for n,f in poses.items():
    reset(); f(); ground(); h=hits()
    report['poses'][n]={k:h[k]-base[k] for k in h if h[k]-base[k]>4}
    shot('pose_%s_front'%n,0,2.0); shot('pose_%s_34'%n,45,2.0)
reset(); P_neutral(); ground()
for n,a in(('view_front',0),('view_side',90),('view_back',180)): shot(n,a)
# ROM: segment distal vs proximal, triangles near joint ignored
rom=[('bahu abduksi (dari A-pose)','upperarm_L',Y,-1,135,'shoulder_L',sel('A02','A03','A04','A05',side='L'),sel('H01_Head','H05','H06','U02')),
('bahu fleksi depan','upperarm_L',X,-1,170,'shoulder_L',sel('A02','A03','A04','A05',side='L'),sel('H01_Head','H05','H06','U02','U04_Jacket')),
('siku fleksi','forearm_L',X,-1,145,'elbow_L',sel('A03','A04','A05',side='L'),sel('A02','U05_Sleeve_L','A01_Shoulder_L')),
('pergelangan tangan fleksi','hand_L',Y,1,80,'wrist_L',sel('A04_Glove','A05',side='L'),sel('A03_Forearm_L')),
('pergelangan tangan ekstensi','hand_L',Y,-1,70,'wrist_L',sel('A04_Glove','A05',side='L'),sel('A03_Forearm_L')),
('pinggul fleksi','thigh_L',X,-1,120,'hip_L',sel('L01_Pants_L','L03_Cargo_L'),sel('U02','U04_Jacket','L02')),
('pinggul abduksi','thigh_L',Y,-1,60,'hip_L',sel('L01_Pants_L'),sel('L01_Pants_R','Pouch_L')),
('lutut fleksi','shin_L',X,1,140,'knee_L',sel('F03_Legging_L','F04','F05',side='L'),sel('L01_Pants_L','L03')),
('ankle dorsifleksi','foot_L',X,-1,30,'ankle_L',sel('F04_Foot_L','F04_Toe_L','F05_StrapFoot_L'),sel('F04_Shaft_L','F04_Collar_L')),
('ankle plantarfleksi','foot_L',X,1,45,'ankle_L',sel('F04_Foot_L','F04_Toe_L','F05_StrapFoot_L'),sel('F04_Shaft_L','F04_Collar_L'))]
for name,bone,ax,sg,mx,j,a,b in rom:
    reset(); E=evald(); piv=J[j]; rad=.09
    b0=len(tree(E,a,piv,rad).overlap(tree(E,b,piv,rad))); clean=mx
    for d in range(5,mx+1,5):
        reset(); rot(bone,ax,sg*d); E=evald()
        if len(tree(E,a,piv,rad).overlap(tree(E,b,piv,rad)))-b0>4: clean=d-5; break
    report['rom'][name]=dict(tested=mx,clean=clean)
reset(); R.show_in_front=True
json.dump(report,open(OUT+'collision_data.json','w'),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'AREN_Anatomy_v02.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=OUT+'AREN_Anatomy_v02.glb',export_apply=False)
print(json.dumps(report))
