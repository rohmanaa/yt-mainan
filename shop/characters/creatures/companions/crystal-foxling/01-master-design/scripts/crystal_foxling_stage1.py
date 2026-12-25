"""Crystal Foxling - Stage 1 blockout. Run: python build_crystal_foxling.py <output_dir>  (needs bpy 5.x)
Character faces -Y, Z up, +X = character's left. Table values are in centimetres."""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix
OUT=os.path.abspath(sys.argv[-1]); R=OUT+'/renders'; SIL=OUT+'/silhouettes'
for d in (R,SIL,OUT+'/docs'): os.makedirs(d,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.name='CF_Stage01'
sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=1.0; sc.unit_settings.length_unit='CENTIMETERS'
V=lambda p:Vector(p)*0.01

def lin(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def mat(name,hexv,rough=0.7,metal=0.0,emit=None,es=0.0):
    m=bpy.data.materials.new('CF_MAT_'+name); m.use_nodes=True
    col=tuple(lin(int(hexv[i:i+2],16)/255) for i in (0,2,4))+(1,)
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=col
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit:
        b.inputs['Emission Color'].default_value=tuple(lin(int(emit[i:i+2],16)/255) for i in (0,2,4))+(1,)
        b.inputs['Emission Strength'].default_value=es
    m.diffuse_color=col; return m
FUR=mat('FurWhite','EEEAF2',.8); BLUE=mat('MarkingBlue','3A66D0',.7); EARB=mat('EarBackBlue','2A55B8',.7); EARI=mat('EarInner','E4A082',.7)
CRY=mat('Crystal','1B86EE',.16,0,'169DFB',.28); CRY2=mat('CrystalLight','7FD8FF',.14,0,'7FD8FF',.35); CRY3=mat('CrystalDeep','0B55D0',.18,0,'0B5BDD',.2)
GOLD=mat('Gold','E0A52E',.3,1); GEM=mat('Gem','3FD6FF',.08,0,'3FD6FF',.7); EYEW=mat('EyeWhite','F4F6FA',.15); IRIS=mat('Iris','109BF0',.08,0,'109BF0',.15)
PUP=mat('Pupil','08144A',.05); NOSE=mat('NoseToe','363E93',.45); HI=mat('EyeHighlight','FFFFFF',.1,0,'FFFFFF',1.5)

def coll(name,parent):
    c=bpy.data.collections.new(name); parent.children.link(c); return c
CHAR=coll('CF_Character',sc.collection)
COL={n:coll('CF_'+n,CHAR) for n in ['Body','Head','Face','Ears','Horns','Legs','Paws','Tail','Accessories']}
CAMS=coll('CF_Cameras',sc.collection); LIGHTS=coll('CF_Lights',sc.collection); STUDIO=coll('CF_Studio',sc.collection)
EXPL=coll('CF_Exploration',sc.collection)

def obj(name,bm,col,mats,smooth=True):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    o=bpy.data.objects.new(name,me); col.objects.link(o); return o

def catmull(pts,n):
    out=[]
    for i in range(len(pts)-1):
        p0,p1,p2,p3=[pts[max(0,min(len(pts)-1,j))] for j in (i-1,i,i+1,i+2)]
        for s in range(n):
            t=s/n
            out.append([0.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)])
    out.append(list(pts[-1])); return out

def loft(name,col,secs,mats,seg=32,sub=6,smooth=True,paint=None,side=(1,0,0),cap=0.35):
    """secs: (x,y,z, radius_side, radius_other) along a path; radius 0 at an end = sharp tip."""
    S=catmull(secs,sub) if sub>1 else [list(s) for s in secs]
    C=[V(s[:3]) for s in S]; bm=bmesh.new(); rings=[]; sv=Vector(side)
    for i,s in enumerate(S):
        t=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized()
        u=(sv-t*sv.dot(t)).normalized(); v=t.cross(u)
        rx,ry=max(s[3],0)*.01,max(s[4],0)*.01
        if (i in (0,len(S)-1)) and rx<1e-6 and ry<1e-6: rings.append([bm.verts.new(C[i])]); continue
        rx,ry=max(rx,.0005),max(ry,.0005)
        rings.append([bm.verts.new(C[i]+u*math.cos(a)*rx+v*math.sin(a)*ry) for a in (2*math.pi*k/seg for k in range(seg))])
    for a,b in zip(rings,rings[1:]):
        for k in range(seg):
            j=(k+1)%seg
            if len(a)==1: bm.faces.new((a[0],b[k],b[j]))
            elif len(b)==1: bm.faces.new((a[k],b[0],a[j]))
            else: bm.faces.new((a[k],b[k],b[j],a[j]))
    for i,ring,d in ((0,rings[0],-1),(len(rings)-1,rings[-1],1)):
        if len(ring)>1:
            t=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized()
            c=bm.verts.new(C[i]+t*d*min(S[i][3],S[i][4])*.01*cap)
            for k in range(seg): bm.faces.new((ring[k],ring[(k+1)%seg],c))
    if paint:
        for f in bm.faces: f.material_index=paint(f.calc_center_median()*100)
    return obj(name,bm,col,mats,smooth)

def ell(name,col,c,r,mats,seg=40,rings=24,smooth=True,paint=None,rot=None):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=rings,radius=1)
    bmesh.ops.scale(bm,vec=V(r),verts=bm.verts)
    if rot: bmesh.ops.rotate(bm,cent=(0,0,0),matrix=rot,verts=bm.verts)
    bmesh.ops.translate(bm,vec=V(c),verts=bm.verts)
    if paint:
        for f in bm.faces: f.material_index=paint(f.calc_center_median()*100)
    return obj(name,bm,col,mats,smooth)

def tuft(name,col,base,tip,w,t,mats,bend=(0,0,0),side=(1,0,0),paint=None):
    b,e=Vector(base),Vector(tip); m=b.lerp(e,.45)+Vector(bend)
    return loft(name,col,[(*b,w*.55,t*.6),(*b.lerp(m,.6),w,t),(*m,w*.85,t*.85),(*e,0,0)],mats,seg=12,sub=4,side=side,paint=paint)

def tube(name,col,pts,rad,mats,seg=8):
    return loft(name,col,[(*p,rad,rad) for p in pts],mats,seg=seg,sub=8,side=(0,0,1))

def build(P,suffix=''):
    """P: exploration parameters. Returns dict of objects."""
    hs,ls,es,ts=P['head'],P['leg'],P['ear'],P['tail']; O={}
    lift=(ls-1)*14          # leg length moves the whole upper body
    def nm(n): return f'CF_GEO_{n}{suffix}'
    def add(n,o,parent): O[n]=(o,parent); return o
    cols={k:(EXPL if suffix else v) for k,v in COL.items()}
    Z=lambda p:(p[0],p[1],p[2]+lift)
    HC=Vector((0,-11,40+lift))
    H=lambda x,y,z: tuple(HC+(Vector((x,y,z+lift))-HC)*hs) if False else tuple(HC+Vector((x,y+11,z-40))*hs)
    # ---- torso / neck
    def torso_paint(c):
        x,y,z=c; z-=lift
        saddle = z>19.5+1.6*math.sin(y*.55)+abs(x)*.12 and -8<y<10
        return 1 if saddle else 0
    add('Torso',loft(nm('Torso'),cols['Body'],[(*Z((0,-16,19)),3,4),(*Z((0,-13,19)),7.8,7.6),(*Z((0,-8,19)),9.2,8.0),(*Z((0,-2,18.5)),7.4,6.4),(*Z((0,4,18.5)),8,7),(*Z((0,9,19)),6.4,6),(*Z((0,12,19)),3,3)],[FUR,BLUE],seg=128,sub=20,paint=torso_paint),'ROOT')
    add('Neck',loft(nm('Neck'),cols['Body'],[(*Z((0,-9,21)),7,6),(*Z((0,-11,27)),5.6,5),(*H(0,-11,36),5.6*hs,5*hs)],[FUR]),'Torso')
    # ---- head
    def head_paint(c):
        p=(c-HC)/hs; x,y,z=p; ax=abs(x)
        if y<2 and ax<1.0+max(0,z-2)*.12 and -1<z: return 1            # nose bridge stripe
        if z>6.2+abs(ax-7)*.35 and y<6: return 1                      # brow patches
        return 0
    add('Head',ell(nm('Head_Main'),cols['Head'],HC,(14*hs,12*hs,11.5*hs),[FUR,BLUE],160,120,paint=head_paint),'Neck')
    add('Muzzle',ell(nm('Head_Muzzle'),cols['Head'],H(0,-20.5,35.5),(6.4*hs,6.6*hs,4.6*hs),[FUR]),'Head')
    add('Jaw',ell(nm('Head_Jaw'),cols['Head'],H(0,-19.3,32.3),(4.6*hs,5*hs,2.4*hs),[FUR]),'Head')
    add('Nose',ell(nm('Face_Nose'),cols['Face'],H(0,-27,37),(1.5*hs,1.1*hs,1.0*hs),[NOSE],20,12),'Head')
    add('Mouth',tube(nm('Face_Mouth'),cols['Face'],[H(-2.8,-26.3,34.8),H(-1.3,-27.1,33.9),H(0,-27.3,34.7),H(1.3,-27.1,33.9),H(2.8,-26.3,34.8)],.22*hs,[NOSE]),'Head')
    for s,sfx in ((1,'L'),(-1,'R')):
        d=Vector((s*.46,-.88,.03)).normalized()
        # point on the head ellipsoid along d
        k=1/math.sqrt((d.x/14)**2+(d.y/12)**2+(d.z/11.5)**2); E=HC+d*k*hs
        rot=d.to_track_quat('-Y','Z').to_matrix()
        def disc(n,off,r,m,shift=(0,0,0)):
            c=E+d*off*hs+rot@Vector(shift)*hs
            add(n+sfx,ell(nm(f'Face_{n}.{sfx}'),cols['Face'],c,[v*hs for v in r],[m],28,16,rot=rot),'Head')
        disc('EyeWhite',-.5,(4.0,1.6,4.4),EYEW); disc('Iris',.65,(3.25,.75,3.7),IRIS,(-s*.25,0,-.1))
        disc('Pupil',1.25,(1.7,.4,2.15),PUP,(-s*.3,0,.1)); disc('Glint',1.65,(.75,.25,.85),HI,(.9,0,1.4))
        add('Lid'+sfx,tube(nm(f'Face_Eyelid.{sfx}'),cols['Face'],[tuple(E+d*.55*hs+rot@Vector(p)*hs) for p in ((-4*s,.2,.9),(-2.7*s,-.5,3.1),(0,-.9,4.1),(2.8*s,-.5,3.3),(4.8*s,.4,1.7))],.42*hs,[PUP]),'Head')
        # ---- ears: blue shell + peach inner
        base=Vector(H(s*9,-7,46)); tip=base+(Vector(H(s*22,0,65.5))-base)*es
        mid=base.lerp(tip,.42); sd=(1,0,0)
        add('Ear'+sfx,loft(nm(f'Ear_Outer.{sfx}'),cols['Ears'],[(*(base-Vector((s*1,0,3))),6*es,3*es),(*mid,7.4*es,2.3*es),(*base.lerp(tip,.75),3.4*es,1.3*es),(*tip,0,0)],[EARB,FUR],seg=24,side=sd,
            paint=lambda c,b=mid: 1 if c.z<b.z-2.5 else 0),'Head')
        off=Vector((0,-2.1*es,0))
        add('EarIn'+sfx,loft(nm(f'Ear_Inner.{sfx}'),cols['Ears'],[(*(base.lerp(tip,.08)+off*.7),2.6*es,.8),(*(mid+off),5*es,.8),(*(base.lerp(tip,.72)+off*.75),2.2*es,.6),(*(base.lerp(tip,.88)+off*.3),0,0)],[EARI],seg=20,side=sd),'Head')
        for i,(a,b) in enumerate((((9,-12,38),(22.5,-8,39)),((8,-11,35),(19,-8,31.5)),((9,-9,42),(19.5,-4,45.5)))):
            add(f'Cheek{i}{sfx}',tuft(nm(f'Fur_Cheek{i+1}.{sfx}'),cols['Head'],H(s*a[0],a[1],a[2]),H(s*b[0],b[1],b[2]),5.2*hs,3.0*hs,[FUR],side=(0,1,0)),'Head')
        # ---- horns: 6-sided, flat shaded
        hb=Vector(H(s*4.2,-18,47.5)); ht=Vector(H(s*6.2,0,65))
        add('Horn'+sfx,loft(nm(f'Horn.{sfx}'),cols['Horns'],[(*hb,2.4*hs,2.4*hs),(*(hb.lerp(ht,.35)+Vector((0,-.6,1))),2.5*hs,2.1*hs),(*(hb.lerp(ht,.68)+Vector((0,-.5,.7))),1.6*hs,1.3*hs),(*ht,0,0)],[CRY,CRY2,CRY3],seg=6,sub=1,smooth=False,
            paint=lambda c:int(c.y*1.3+c.z*.9+abs(c.x)*2)%3),'Head')
    # forehead tufts behind head
    for i,(a,b) in enumerate((((0,-4,49),(0,7,53)),((4,-3,47),(8,7,47)),((-4,-3,47),(-8,7,47)),((0,-2,43),(0,9,40)),((6,-3,41),(11,6,37)),((-6,-3,41),(-11,6,37)),((0,-3,37),(0,6,31)))):
        add(f'BackTuft{i}',tuft(nm(f'Fur_HeadBack{i+1}'),cols['Head'],H(*a),H(*b),5.4*hs,2.4*hs,[FUR]),'Head')
    k=1/math.sqrt((.88/12)**2+(.47/11.5)**2); I=HC+Vector((0,-.88,.47))*k*hs
    rot=Vector((0,-.88,.47)).to_track_quat('-Y','Z').to_matrix(); bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bmesh.ops.scale(bm,vec=V((1.7*hs,.7*hs,3*hs)),verts=bm.verts)
    bmesh.ops.rotate(bm,cent=(0,0,0),matrix=rot,verts=bm.verts); bmesh.ops.translate(bm,vec=V(I+Vector((0,-.2,.1))),verts=bm.verts)
    add('Inlay',obj(nm('Face_ForeheadInlay'),bm,cols['Face'],[GOLD],False),'Head')
    # ---- legs, paws, anklets (quadruped joints: hip/shoulder, knee, hock/wrist)
    for s,sfx in ((1,'L'),(-1,'R')):
        for tag,pts in (('Front',[(5.6,-10,19,4.3),(5.9,-9.4,12,3.1),(6,-9.8,6,2.5),(6,-10,2.5,2.8)]),
                        ('Hind',[(4.8,5,19,5.0),(6,5.6,13,4.0),(6.1,10.5,8,2.4),(6.1,8.8,2.5,2.6)])):
            secs=[(s*x,y,z*ls,r,r*(1.25 if (tag=='Hind' and z>10) else 1)) for x,y,z,r in pts]
            n=f'{tag}{sfx}'
            add('Leg'+n,loft(nm(f'Leg_{tag}.{sfx}'),cols['Legs'],secs,[FUR],seg=24),'Torso')
            px,py=s*pts[-1][0],pts[-1][1]
            add('Paw'+n,ell(nm(f'Paw_{tag}.{sfx}'),cols['Paws'],(px,py-.8,2.3),(3.5,3.9,2.3),[FUR]),'Leg'+n)
            for i,dx in enumerate((-2.3,0,2.3)):
                add(f'Toe{n}{i}',ell(nm(f'Paw_{tag}_Toe{i+1}.{sfx}'),cols['Paws'],(px+dx,py-4+abs(dx)*.3,1.6),(1.35,2,1.6),[NOSE],16,10),'Paw'+n)
            bm=bmesh.new(); N=16; rings=[]
            for k_ in range(N):
                a=2*math.pi*k_/N; top=6.4 if k_%2==0 else 5.0
                rings.append([bm.verts.new(V((px+math.cos(a)*r,py-.2+math.sin(a)*r*1.05,z))) for r,z in ((3.45,3.3),(3.3,top),(2.55,top),(2.65,3.3))])
            for k_ in range(N):
                a,b=rings[k_],rings[(k_+1)%N]
                for j in range(4): bm.faces.new((a[j],b[j],b[(j+1)%4],a[(j+1)%4]))
            add('Anklet'+n,obj(nm(f'Acc_Anklet_{tag}.{sfx}'),bm,cols['Accessories'],[GOLD],False),'Leg'+n)
        # hip marking (V)
        add('HipMark'+sfx,tube(nm(f'Body_HipMark.{sfx}'),cols['Body'],[Z((s*10,3,20)),Z((s*11,5,16.8)),Z((s*10,7,19.5))],.55,[BLUE]),'Torso')
    # ---- chest fur ruff + necklace
    for i,(a,b,w) in enumerate((((0,-14,27),(0,-17.5,17),3.6),((3.5,-13.5,27),(6.5,-16,19),3),((-3.5,-13.5,27),(-6.5,-16,19),3),((5.5,-11,28),(10,-11,22),3),((-5.5,-11,28),(-10,-11,22),3),((4,-7,28),(7,-4,24),3),((-4,-7,28),(-7,-4,24),3))):
        add(f'Ruff{i}',tuft(nm(f'Fur_Chest{i+1}'),cols['Body'],Z(a),Z(b),w*1.3,2.4,[FUR]),'Neck')
    strap=[(0,-18.8,19),(5,-17.2,22),(8,-13,25.5),(8,-8,27.5),(4.5,-4.5,28),(0,-3.5,28),(-4.5,-4.5,28),(-8,-8,27.5),(-8,-13,25.5),(-5,-17.2,22),(0,-18.8,19)]
    add('Strap',tube(nm('Acc_NeckStrap'),cols['Accessories'],[Z(p) for p in strap],.95,[GOLD],10),'Neck')
    def gem(n,c,r,m,d):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
        bm.clear()
        vs=[bm.verts.new(V((c[0]+x,c[1]+y,c[2]+z))) for x,y,z in ((r,0,0),(0,0,r*1.25),(-r,0,0),(0,0,-r*1.25),(0,-d,0),(0,d,0))]
        for i in range(4):
            bm.faces.new((vs[i],vs[(i+1)%4],vs[4])); bm.faces.new((vs[(i+1)%4],vs[i],vs[5]))
        add(n,obj(nm(f'Acc_{n}'),bm,cols['Accessories'],[m],False),'Strap')
    gem('GemFrame',Z((0,-19.4,19)),4.2,GOLD,1.0); gem('Gem',Z((0,-20.2,19)),2.7,GEM,1.4)
    # ---- tail: fur root, fur tufts, crystal cluster
    T=Vector((0,10,19+lift))
    TP=lambda y,z,x=0: tuple(T+(Vector((x,y,z+lift))-T)*ts)
    add('TailRoot',loft(nm('Tail_FurRoot'),cols['Tail'],[(*TP(9,19),3,3),(*TP(15,17),5,5),(*TP(21,15),6,6.2),(*TP(27,17),3,3)],[FUR]),'Torso')
    def crystal(n,base,tip,r,parent='TailRoot',bulge=.38):
        b,e=Vector(base),Vector(tip); m=b.lerp(e,bulge); u=b.lerp(e,.7)
        add(n,loft(nm(f'Tail_{n}'),cols['Tail'],[(*b,r*.55,r*.5),(*m,r,r*.85),(*b.lerp(e,.62),r*.93,r*.78),(*b.lerp(e,.82),r*.58,r*.48),(*e,0,0)],[CRY,CRY2,CRY3],seg=7,sub=1,smooth=False,
            paint=lambda c:int(abs(c.x)*.9+c.y*.55+c.z*.35)%3),parent)
    crystal('CrystalMain',TP(20,12),TP(23,46),12.6*ts)
    crystal('CrystalRear',TP(22,11),TP(36.3,30),6.4*ts)
    crystal('CrystalFront',TP(17,19),TP(13.5,34),3.4*ts)
    crystal('CrystalSideL',TP(20,15,3),TP(27,37,9),4.4*ts); crystal('CrystalSideR',TP(20,15,-3),TP(27,37,-9),4.4*ts)
    for i,(a,b,w) in enumerate((((0,17,13),(0,32,14),7),((3,17,15),(11,28,21),5.6),((-3,17,15),(-11,28,21),5.6),((0,15,19),(0,21,28),3.4),((0,16,13),(0,24,8.5),3.8))):
        add(f'TailTuft{i}',tuft(nm(f'Tail_Tuft{i+1}'),cols['Tail'],TP(a[1],a[2],a[0]),TP(b[1],b[2],b[0]),w*ts,3.4*ts,[FUR]),'TailRoot')
    return O

BASE=dict(head=1.0,leg=1.0,ear=1.0,tail=1.0)
O=build(BASE)
root=bpy.data.objects.new('CF_ROOT',None); CHAR.objects.link(root); root.empty_display_size=.1
for key,(o,par) in O.items():
    p=root if par=='ROOT' else O[par][0]
    o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted() if p is root else Matrix()
# ---- studio, cameras, renders (appended to the build)
def area(name,loc,power,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); LIGHTS.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,.3))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area('CF_LGT_Key',(-.9,-1.2,1.2),17,.8,(1,.95,.9)); area('CF_LGT_Fill',(1.3,-.6,.6),7,1.2,(.82,.88,1))
area('CF_LGT_Rim',(.7,1.2,1.0),18,.5,(.55,.75,1)); area('CF_LGT_Top',(0,0,1.6),4,1.0)
w=bpy.data.worlds.new('CF_World'); sc.world=w; w.use_nodes=True
nt=w.node_tree; bg=nt.nodes['Background']; bg.inputs['Color'].default_value=(.32,.36,.45,1); bg.inputs['Strength'].default_value=.75
lp=nt.nodes.new('ShaderNodeLightPath'); back=nt.nodes.new('ShaderNodeBackground'); back.inputs['Color'].default_value=(.012,.024,.05,1)
mix=nt.nodes.new('ShaderNodeMixShader'); out=nt.nodes['World Output']
nt.links.new(lp.outputs['Is Camera Ray'],mix.inputs['Fac']); nt.links.new(bg.outputs[0],mix.inputs[1]); nt.links.new(back.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],out.inputs['Surface'])
bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,radius=.55,segments=96)
floor=obj('CF_STUDIO_Floor',bm,STUDIO,[mat('Floor','1A2740',.9)],False); floor.location.z=-.001
def cam(name,loc,target,ortho=None,lens=70):
    c=bpy.data.cameras.new(name)
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.lens=lens
    o=bpy.data.objects.new(name,c); CAMS.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
MID=(0,.04,.325)
CAM={'front':cam('CF_CAM_Front',(0,-2,.325),(0,0,.325),.8),'side':cam('CF_CAM_Side',(2,.04,.325),(0,.04,.325),.8),
     'back':cam('CF_CAM_Back',(0,2,.325),(0,0,.325),.8),'top':cam('CF_CAM_Top',(0,.04,2),(0,.04,0),.8),
     'persp':cam('CF_CAM_Persp',(1.05,-1.55,.72),(0,.02,.305),lens=80)}
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=40; sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard'
def render(path,camk,w,h):
    sc.camera=CAM[camk]; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
EXPL.hide_render=True
def finals(q=1.0):
    render(R+'/CF_master_perspective.png','persp',int(1400*q),int(1400*q))
    for k in ('front','side','back','top'):
        floor.hide_render=True; render(f'{R}/CF_view_{k}.png',k,int(900*q),int(900*q)); floor.hide_render=False
# ---- exploration, silhouettes, validation, hierarchy, save
import shutil
finals()
# clay + wire preview (geometry check)
clay=mat('Clay','B9BEC8',.9); vl=bpy.context.view_layer; vl.material_override=clay; render(R+'/CF_preview_clay.png','persp',1000,1000); vl.material_override=None
VAR={'A_measured':BASE,'B_chibi':dict(head=1.14,leg=.8,ear=1.08,tail=1.0),'C_slender':dict(head=.88,leg=1.25,ear=1.0,tail=1.18)}
built={k:build(p,'__'+k) for k,p in VAR.items()}
sc.render.film_transparent=True; sc.cycles.samples=4; sc.cycles.use_denoising=False; floor.hide_render=True
CHAR.hide_render=True; EXPL.hide_render=False
for k,o in built.items():
    for kk,oo in built.items():
        for obj_,_ in oo.values(): obj_.hide_render=(kk!=k)
    for view in ('front','side'): render(f'{SIL}/var_{k}_{view}.png',view,800,800)
CHAR.hide_render=False; EXPL.hide_render=True
for view in ('front','side','back'): render(f'{SIL}/model_{view}.png',view,800,800)
sc.render.film_transparent=False; sc.cycles.samples=40; sc.cycles.use_denoising=True; floor.hide_render=False
for k,o in built.items():
    off=(list(VAR).index(k)+1)*.75
    empty=bpy.data.objects.new('CF_EXP_'+k,None); EXPL.objects.link(empty); empty.location.x=off
    for obj_,_ in o.values(): obj_.hide_render=False; obj_.parent=empty
bpy.context.view_layer.update()
# ---- validation
parts=[o for c in COL.values() for o in c.objects]
dg=bpy.context.evaluated_depsgraph_get(); pts=[]; report={}; tris=0; bad={}
for o in parts:
    bm=bmesh.new(); bm.from_mesh(o.data)
    n=sum(1 for e in bm.edges if not e.is_manifold); t=len(bm.calc_loop_triangles()); tris+=t
    if n: bad[o.name]=n
    pts+=[o.matrix_world@v.co for v in bm.verts]; bm.free()
ext=[(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
def names(tag): return sorted(o.name.rsplit('.',1)[0] for o in parts if o.name.endswith(tag))
report={'blender':bpy.app.version_string,'objek_mesh':len(parts),'segitiga_blockout':tris,
 'lebar_X_cm':round((ext[0][1]-ext[0][0])*100,1),'panjang_Y_cm':round((ext[1][1]-ext[1][0])*100,1),'tinggi_Z_cm':round((ext[2][1]-ext[2][0])*100,1),
 'titik_terendah_Z_cm':round(ext[2][0]*100,2),'objek_non_manifold':bad,'pasangan_LR_lengkap':names('.L')==names('.R'),'jumlah_pasangan_LR':len(names('.L'))}
json.dump(report,open(OUT+'/docs/validation.json','w'),indent=2); print(json.dumps(report))
def tree(o,d=0): return ['  '*d+o.name]+[l for c in sorted(o.children,key=lambda c:c.name) for l in tree(c,d+1)]
def ctree(c,d=0): return ['  '*d+f'{c.name} ({len(c.objects)} objek)']+[l for x in c.children for l in ctree(x,d+1)]
open(OUT+'/docs/HIERARCHY.md','w').write('# Struktur Collection dan Hierarki Objek\n\n## Collections\n```\n'+'\n'.join(ctree(sc.collection))+'\n```\n\n## Object hierarchy\n```\n'+'\n'.join(tree(root))+'\n```\n\n## Penamaan\n`CF_<TIPE>_<Bagian>[.L|.R]`: GEO (mesh), MAT, CAM, LGT, STUDIO, EXP (eksplorasi). `.L` = sisi kiri karakter (+X). Karakter menghadap -Y, Z ke atas.\n')
sc.camera=CAM['persp']; sc.render.resolution_x=sc.render.resolution_y=1400; sc.render.filepath='//renders/render.png'
EXPL.hide_viewport=True
for s in bpy.data.screens:
    for a in s.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.shading.type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/CF_MasterDesign_v001.blend',compress=True)
