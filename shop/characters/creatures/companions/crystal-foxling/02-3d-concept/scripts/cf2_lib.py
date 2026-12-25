"""Stage 2 part library. Units in cm (scaled to m), character faces -Y, +X = character left."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
V=lambda p:Vector(p)*0.01
def lin(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def rgb(h): return tuple(lin(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)

def mat(name,hexv,rough=.7,metal=0.,emit=None,es=0.,marks=()):
    """marks: (hex, centre_cm, radii_cm, euler_deg) ellipsoids painted in object space (smooth, resolution independent)."""
    n='CF2_MAT_'+name
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; m.diffuse_color=rgb(hexv)
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Base Color'].default_value=rgb(hexv)
    if emit: b.inputs['Emission Color'].default_value=rgb(emit); b.inputs['Emission Strength'].default_value=es
    if marks:
        tc=nt.nodes.new('ShaderNodeTexCoord'); prev=None
        for col,c,r,rot in marks:
            mp=nt.nodes.new('ShaderNodeMapping'); mp.vector_type='TEXTURE'
            mp.inputs['Location'].default_value=V(c); mp.inputs['Scale'].default_value=V(r)
            mp.inputs['Rotation'].default_value=[math.radians(a) for a in rot]
            ln=nt.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'
            mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=1.04; mr.inputs['From Max'].default_value=.96
            mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=rgb(hexv); mx.inputs[7].default_value=rgb(col)
            nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs[0],ln.inputs[0])
            nt.links.new(ln.outputs['Value'],mr.inputs['Value']); nt.links.new(mr.outputs[0],mx.inputs[0])
            if prev: nt.links.new(prev,mx.inputs[6])
            prev=mx.outputs[2]
        nt.links.new(prev,b.inputs['Base Color'])
    return m

WHITE,BLUE,DEEP,PEACH='F1ECF2','3565D2','1D3F9E','E9A586'
def M():
    return dict(
      fur=mat('Fur',WHITE,.85), ear_back=mat('EarBack','2C58BC',.75), peach=mat('EarInner',PEACH,.75),
      gold=mat('Gold','E5AC38',.28,1), gem=mat('Gem','49D8FF',.08,0,'3FD6FF',.55),
      eyew=mat('EyeWhite','F7F8FC',.25), iris=mat('Iris','1673DD',.12,0,'1673DD',.12), iris2=mat('IrisLight','46C6FF',.12,0,'46C6FF',.35),
      pupil=mat('Pupil','0A1550',.1), lid=mat('Lid','141C52',.55), nose=mat('NoseToe','2F3A8E',.4), pad=mat('Pad','6E8FE0',.6),
      hi=mat('Highlight','FFFFFF',.2,0,'FFFFFF',1.6),
      c1=mat('Crystal','1682EC',.14,0,'1293F5',.22), c2=mat('CrystalLight','6FD6FF',.1,0,'5FCBFF',.35), c3=mat('CrystalDeep','0A4CC8',.16,0,'0A4CC8',.16))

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
            out.append([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)])
    out.append(list(pts[-1])); return out

def loft_bm(bm,secs,seg=24,sub=6,side=(1,0,0),phase=0.):
    """secs (x,y,z,r_side,r_other); zero radius at an end = tip. Appends a closed solid to bm."""
    S=catmull(secs,sub) if sub>1 else [list(s) for s in secs]
    C=[V(s[:3]) for s in S]; rings=[]; sv=Vector(side); new=[]
    for i,s in enumerate(S):
        t=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized()
        u=(sv-t*sv.dot(t)).normalized(); v=t.cross(u); rx,ry=s[3]*.01,s[4]*.01
        if i in (0,len(S)-1) and rx<1e-6: rings.append([bm.verts.new(C[i])]); continue
        rx,ry=max(rx,.0004),max(ry,.0004)
        rings.append([bm.verts.new(C[i]+u*math.cos(a)*rx+v*math.sin(a)*ry) for a in (phase+2*math.pi*k/seg for k in range(seg))])
    for a,b in zip(rings,rings[1:]):
        for k in range(seg):
            j=(k+1)%seg
            if len(a)==1: new.append(bm.faces.new((a[0],b[k],b[j])))
            elif len(b)==1: new.append(bm.faces.new((a[k],b[0],a[j])))
            else: new.append(bm.faces.new((a[k],b[k],b[j],a[j])))
    for i,ring,d in ((0,rings[0],-1),(len(S)-1,rings[-1],1)):
        if len(ring)>1:
            t=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized()
            c=bm.verts.new(C[i]+t*d*min(S[i][3],S[i][4])*.0035)
            for k in range(seg): new.append(bm.faces.new((ring[k],ring[(k+1)%seg],c)))
    return new

def ell_bm(bm,c,r,rot=(0,0,0),u=40,v=24):
    res=bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=1); vs=res['verts']
    R=Euler([math.radians(a) for a in rot]).to_matrix()
    for q in vs: q.co=R@Vector((q.co.x*r[0]*.01,q.co.y*r[1]*.01,q.co.z*r[2]*.01))+V(c)
    return vs

def lock(bm,base,tip,w,t,bend=(0,0,0),side=None):
    """soft pointed fur lock: thick root, curved, sharp tip"""
    b,e=Vector(base),Vector(tip); d=(e-b).normalized(); bd=Vector(bend)
    if side is None:
        side=d.cross(Vector((0,1,0)))
        if side.length<.1: side=Vector((1,0,0))
    loft_bm(bm,[(*(b),w*.6,t*.8),(*(b.lerp(e,.3)+bd*.8),w,t),(*(b.lerp(e,.65)+bd),w*.6,t*.6),(*e,0,0)],seg=10,sub=5,side=side)

def fused(name,bm,col,m,voxel=.32,smooth=5,ratio=.3):
    """separate source volumes fused with a non-destructive modifier stack"""
    o=obj(name,bm,col,[m])
    r=o.modifiers.new('CF_Remesh','REMESH'); r.mode='VOXEL'; r.voxel_size=voxel*.01; r.use_smooth_shade=True
    s=o.modifiers.new('CF_Smooth','SMOOTH'); s.factor=.6; s.iterations=smooth
    d=o.modifiers.new('CF_Decimate','DECIMATE'); d.ratio=ratio
    return o

# ------------------------------------------------------------------ head
HEADS={ # skull radii, muzzle sections (y,z,rx,rz), cheek length factor
 'A':dict(skull=(13.2,11.2,10.8),muz=[(-15,36.5,7.8,5.6),(-20,35.8,5.6,3.9),(-22.8,36,3.3,2.5),(-24.4,36.3,1.2,1.0)],cheek=1.0),
 'B':dict(skull=(12.2,10.8,10.4),muz=[(-16,36.8,6.8,5.2),(-22,35.8,3.9,3.0),(-26,35.8,2.2,1.8),(-28.5,36.2,.9,.8)],cheek=.9),
 'C':dict(skull=(14.4,11.6,11.2),muz=[(-16,36,8.4,5.6),(-20,35,6.4,4.2),(-22,35,4.4,3.0),(-23,35.4,2,1.4)],cheek=1.12)}
HC=Vector((0,-11,40.5))

def head(col,p,sfx=''):
    m=M(); H=HEADS[p]; sk=H['skull']; bm=bmesh.new()
    marks=[]
    for s in (1,-1):
        marks+=[(BLUE,(s*7.2,-17,49.5),(5.2,9,2.9),(0,-s*24,0)),      # brow flame
                (BLUE,(s*2.5,-20,45.5),(1.15,8,7.5),(0,s*10,0)),      # stripe beside inlay
                (BLUE,(s*11.5,-10,47),(6,8,2.2),(0,-s*38,0)),          # temple sweep
                (BLUE,(s*11.2,-18,37.2),(2.6,6,.75),(0,s*18,0))]       # cheek flick
    marks+=[(BLUE,(0,-13,52),(2.6,8,4),(0,0,0))]
    fur=mat('FurHead'+p,WHITE,.85,marks=marks)
    ell_bm(bm,HC,sk,u=64,v=48)
    loft_bm(bm,[(0,y,z,rx,rz) for y,z,rx,rz in H['muz']],seg=32,sub=8)
    for s in (1,-1):
        ell_bm(bm,(s*7,-14.5,36),(6.2,6,4.8))                          # cheek pads
        k=H['cheek']
        for base,tip,w,t,bd in (((8,-13,37),(21.5,-8,39.5),3.6,2.4,(0,0,-1.6)),((8,-12,35),(19.5,-8,32.5),3.2,2.2,(0,0,-1.4)),
                                ((7,-11,33),(14,-8,28.5),2.8,2.0,(0,0,-1)),((9,-10,40.5),(20,-3,45),3.2,2.2,(0,0,-1.2)),
                                ((8,-12,34.5),(15.5,-13,30.5),2.2,1.6,(0,0,-.8))):
            b=Vector((s*base[0],base[1],base[2])); e=b+(Vector((s*tip[0],tip[1],tip[2]))-b)*k
            lock(bm,b,e,w,t,bd,side=(0,1,0))
    for base,tip,w in (((0,-3,49),(0,8,54),4.2),((5,-3,47),(11,6,48),3.8),((-5,-3,47),(-11,6,48),3.8),((0,-2,45),(0,11,44),4.6),
                       ((6,-4,43),(14,5,39),3.8),((-6,-4,43),(-14,5,39),3.8),((3,-2,41),(6,9,35),3.8),((-3,-2,41),(-6,9,35),3.8),
                       ((0,-3,38),(0,7,30),3.8),((5,-5,36),(11,3,28),3.0),((-5,-5,36),(-11,3,28),3.0)):
        lock(bm,base,tip,w,2.6,(0,0,1.0),side=(1,0,0))
    return fused(f'CF2_GEO_Head{sfx}',bm,col,fur,voxel=.3,smooth=4,ratio=.28)

class Surf:
    """ray-project decals onto the evaluated mesh so the face is integrated, not stacked"""
    def __init__(s,o):
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        s.t=BVHTree.FromObject(o,dg)
    def hit(s,p,d,off):
        h=s.t.ray_cast(V(p)+d*.3,-d,1.0)
        if h[0] is None: h=s.t.find_nearest(V(p))
        return h[0]+d*off*.01

def patch(name,col,surf,centre,d,outline,off,dome,m,shift=(0,0),rings=7,n=48):
    """outline(a)->(u,v) cm in the plane facing d"""
    R=d.to_track_quat('Z','Y').to_matrix(); ux=R@Vector((1,0,0)); uy=R@Vector((0,1,0))
    bm=bmesh.new()
    def pt(u,v,f): return bm.verts.new(surf.hit(Vector(centre)+(ux*u+uy*v)*1.0,d,off+dome*(1-f*f)))
    c=pt(*shift,0); prev=None
    for i in range(1,rings+1):
        f=i/rings
        ring=[pt(shift[0]+outline(2*math.pi*k/n)[0]*f,shift[1]+outline(2*math.pi*k/n)[1]*f,f) for k in range(n)]
        for k in range(n):
            j=(k+1)%n
            bm.faces.new((c,ring[k],ring[j]) if prev is None else (prev[k],ring[k],ring[j],prev[j]))
        prev=ring
    o=obj(name,bm,col,[m])
    if o.data.polygons and o.data.polygons[0].normal.dot(d)<0: o.data.flip_normals()
    return o

def stroke(name,col,surf,centre,d,pts,rads,off,m):
    R=d.to_track_quat('Z','Y').to_matrix(); ux=R@Vector((1,0,0)); uy=R@Vector((0,1,0))
    S=catmull([(u,v,r) for (u,v),r in zip(pts,rads)],8); bm=bmesh.new()
    secs=[(*(surf.hit(Vector(centre)+ux*u+uy*v,d,off+r*.3)*100),r,r*.6) for u,v,r in S]
    loft_bm(bm,secs,seg=8,sub=1,side=tuple(d.cross(Vector((0,0,1)))))
    return obj(name,bm,col,[m])

def face(col,h,p,sfx=''):
    m=M(); surf=Surf(h); O=[]; sk=HEADS[p]['skull']
    def nm(n): return f'CF2_GEO_Face_{n}{sfx}'
    for s,t in ((1,'L'),(-1,'R')):
        d=Vector((s*.40,-.915,.02)).normalized()
        c=HC+Vector((s*6.4,-10.2,.3))
        R=d.to_track_quat('Z','Y').to_matrix(); ux=R@Vector((1,0,0)); o_=1 if ux.x*s>0 else -1   # outward in u
        def almond(a,w=4.45,hh=4.3):
            u,v=math.cos(a)*w,math.sin(a)*hh
            v*=1.0 if v>0 else .86; v+=.16*u*o_                         # upward outer corner
            return u,v
        def circ(r,ry=None): return lambda a:(math.cos(a)*r,math.sin(a)*(ry or r))
        O.append(patch(nm(f'EyeWhite.{t}'),col,surf,c,d,almond,.12,.25,m['eyew']))
        sh=(-.25*o_,-.15)
        O.append(patch(nm(f'Iris.{t}'),col,surf,c,d,circ(3.3,3.65),.45,.3,m['iris'],sh))
        O.append(patch(nm(f'IrisGlow.{t}'),col,surf,c,d,circ(2.4,1.45),.80,.2,m['iris2'],(sh[0],sh[1]-1.45)))
        O.append(patch(nm(f'Pupil.{t}'),col,surf,c,d,circ(1.45,2.05),1.05,.15,m['pupil'],(sh[0],sh[1]+.3)))
        O.append(patch(nm(f'Glint.{t}'),col,surf,c,d,circ(.85),1.35,.1,m['hi'],(sh[0]+1.05,sh[1]+1.4),4,20))
        O.append(patch(nm(f'Glint2.{t}'),col,surf,c,d,circ(.4),1.35,.05,m['hi'],(sh[0]-1.1,sh[1]-1.2),3,12))
        top=[almond(a) for a in (math.radians(x) for x in ((180,145,112,82,50,20,0) if o_>0 else (0,35,68,98,130,160,180)))]
        top=top+[(o_*5.7,2.2)]
        O.append(stroke(nm(f'UpperLid.{t}'),col,surf,c,d,top,(.15,.4,.6,.68,.68,.62,.5,.05),1.05,m['lid']))
        O.append(stroke(nm(f'Brow.{t}'),col,surf,c,d,[(-2.0*o_,6.0),(.2*o_,6.8),(2.3*o_,6.4)],(.08,.27,.07),.25,m['lid']))
    mz=HEADS[p]['muz']; tipy=mz[-1][0]
    bm=bmesh.new(); ell_bm(bm,(0,tipy+.25,37.0),(1.7,1.15,1.05),u=24,v=14); ell_bm(bm,(0,tipy+.2,36.4),(.85,.9,.8),u=16,v=10)
    O.append(fused(nm('Nose'),bm,col,m['nose'],voxel=.18,smooth=3,ratio=.4))
    d=Vector((0,-1,-.12)).normalized(); c=Vector((0,tipy+2,34.3))
    O.append(stroke(nm('Mouth'),col,surf,c,d,[(-3,.7),(-1.5,-.35),(0,.3),(1.5,-.35),(3,.7)],(.06,.24,.2,.24,.06),.08,m['lid']))
    # forehead inlay (gold diamond)
    d=Vector((0,-.86,.5)).normalized(); c=HC+Vector((0,-9.6,6.0))
    def diamond(w,h_): return lambda a:(math.copysign(abs(math.cos(a))**1.7,math.cos(a))*w,math.copysign(abs(math.sin(a))**1.7,math.sin(a))*h_)
    O.append(patch(nm('ForeheadInlay'),col,surf,c,d,diamond(2.3,3.9),.2,.7,m['gold']))
    O.append(patch(nm('ForeheadGem'),col,surf,c,d,diamond(.9,1.8),1.0,.5,m['c2']))
    # jaw: separate object for the rig
    bm=bmesh.new(); ell_bm(bm,(0,tipy+7.6,32.9),(3.4,4.2,1.7),(8,0,0))
    O.append(fused(nm('Jaw'),bm,col,m['fur'],voxel=.25,smooth=3,ratio=.3))
    return O

# ------------------------------------------------------------------ crystals
def crystal_bm(bm,path,sides=6,phase=0.,flat=1.0,side=(1,0,0),shade=0):
    """faceted curved blade: path = (x,y,z,radius)"""
    before=len(bm.faces)
    faces=loft_bm(bm,[(x,y,z,r,r*flat) for x,y,z,r in path],seg=sides,sub=1,side=side,phase=phase)
    for i,f in enumerate(faces): f.material_index=(0,1,0,2,0,1,2)[(i*3+i//sides+shade)%7]

def horns(col,p,sfx=''):
    m=M(); out=[]; mats=[m['c1'],m['c2'],m['c3']]
    for s,t in ((1,'L'),(-1,'R')):
        bm=bmesh.new()
        if p=='A':   crystal_bm(bm,[(s*4.6,-17,47,2.0),(s*5.4,-15,54,2.7),(s*6.4,-12,60,1.9),(s*7.2,-9,66,0)])
        elif p=='B':
            crystal_bm(bm,[(s*4.0,-16.8,47,1.9),(s*4.4,-16,54,2.6),(s*5,-11.5,59.5,2.2),(s*5.5,-5,62.5,1.2),(s*5.9,.5,64.5,0)],flat=.75)
            crystal_bm(bm,[(s*5.6,-13.5,49,.8),(s*6.4,-11,52.5,1.1),(s*7,-7.5,54.5,0)],sides=5,shade=2)
        else:
            crystal_bm(bm,[(s*4.6,-17,47,2.2),(s*5.6,-15,55,2.4),(s*7,-13,61,1.4),(s*8,-12,65,0)])
            crystal_bm(bm,[(s*5.5,-15,54,1.3),(s*9,-10,57,1.3),(s*11.5,-7,61,0)],sides=5,shade=3)
        out.append(obj(f'CF2_GEO_Horn.{t}{sfx}',bm,col,mats,False))
    return out

EARS={ # (z along axis 0..1, inner half width, outer half width)
 'A':dict(base=(8.5,-7,47),tip=(17,-3,66),prof=[(0,3.6),(.25,5.2),(.5,4.6),(.75,2.8),(1,0)]),
 'B':dict(base=(10.2,-6,46),tip=(23,-2,64.5),prof=[(0,4.6),(.25,7.6),(.5,6.8),(.75,3.8),(1,0)]),
 'C':dict(base=(8.5,-7,47),tip=(20,0,67),prof=[(0,4.2),(.25,6.0),(.5,7.0),(.7,3.2),(1,0)])}
def ears(col,p,sfx=''):
    m=M(); E=EARS[p]; out=[]
    for s,t in ((1,'L'),(-1,'R')):
        b=Vector((s*E['base'][0],*E['base'][1:])); e=Vector((s*E['tip'][0],*E['tip'][1:])); ax=e-b
        side=ax.cross(Vector((0,1,0))).normalized()
        if side.x<0: side=-side
        fwd=side.cross(ax).normalized()
        if fwd.y>0: fwd=-fwd
        prof=catmull([list(q) for q in E['prof']],6)
        def sheet(name,mats,ws,z0,z1,off,cup,paint=None):
            bm=bmesh.new(); rows=[]; N=14
            sel=[q for q in prof if z0<=q[0]<=z1]
            for z,w in sel:
                c=b+ax*z
                rows.append([bm.verts.new(V(c+side*(w*ws*(k/N*2-1))+fwd*(cup*(k/N*2-1)**2*min(1,w/3)+off))) for k in range(N+1)])
            for a,bb in zip(rows,rows[1:]):
                for k in range(N):
                    f=bm.faces.new((a[k],a[k+1],bb[k+1],bb[k]))
                    if paint: f.material_index=paint(sel[rows.index(a)][0],k/N)
            return obj(name,bm,col,mats)
        outer=sheet(f'CF2_GEO_Ear.{t}{sfx}',[m['ear_back'],m['fur']],1.0,0,1,0,2.6,lambda z,u: 1 if z<.2 else 0)
        so=outer.modifiers.new('CF_Solidify','SOLIDIFY'); so.thickness=.014; so.offset=0
        sb=outer.modifiers.new('CF_Subsurf','SUBSURF'); sb.levels=1; sb.render_levels=1
        inner=sheet(f'CF2_GEO_EarInner.{t}{sfx}',[m['peach']],.68,.06,.86,1.0,1.9)
        si=inner.modifiers.new('CF_Solidify','SOLIDIFY'); si.thickness=.004; si.offset=0
        bm=bmesh.new()
        for z,sd,l,dz in ((.08,-.5,.34,1),(.1,.1,.26,1),(.08,.55,.2,1)):
            root=b+ax*z+side*sd*4*s+fwd*2.0
            lock(bm,root,root+ax*l+side*sd*5*s+fwd*.8,1.7,.9,(0,-.5,0),side=side)
        tf=fused(f'CF2_GEO_EarTuft.{t}{sfx}',bm,col,m['fur'],voxel=.22,smooth=2,ratio=.35)
        out+=[outer,inner,tf]
    return out

# ------------------------------------------------------------------ tail
def tail(col,p,sfx=''):
    m=M(); out=[]; mats=[m['c1'],m['c2'],m['c3']]
    bm=bmesh.new()
    loft_bm(bm,[(0,8,20,2.5,2.5),(0,13,18,4.6,4.6),(0,19,16.5,6.6,6.0),(0,25,18,6.4,5.6),(0,29,21,3,3)],sub=8)
    for base,tip,w in (((0,18,14),(0,37,14),3.8),((3,17,16),(10,34,21),3.4),((-3,17,16),(-10,34,21),3.4),((0,18,13),(0,32,10),3.0),
                       ((3,15,20),(10,24,30),3.0),((-3,15,20),(-10,24,30),3.0),((0,13,21),(0,17,31),2.8),((3,21,13),(8,32,11),2.8),((-3,21,13),(-8,32,11),2.8),
                       ((0,23,20),(0,36,24),3.4)):
        lock(bm,base,tip,w,2.4,(0,0,-1.5),side=(1,0,0))
    fur=mat('FurTail',WHITE,.85,marks=[(BLUE,(0,13,23),(3.5,6,3),(25,0,0))])
    out.append(fused(f'CF2_GEO_Tail_Fur{sfx}',bm,col,fur,voxel=.32,smooth=4,ratio=.28))
    # crystal blades: (name, path, sides, flatten)
    if p=='A':   # flame: one tall leaf with layered blades
        B=[('Main',[(0,20,19,3.5),(0,27,26,10.2),(0,30,35,9),(0,28,43,4.8),(0,24,50,0)],6,.62),
           ('Back',[(0,24,19,3),(0,33,23,5.6),(0,38,30,4),(0,38.5,39,0)],6,.65),
           ('Front',[(0,17,21,2),(0,19,29,3.6),(0,18,35,2.4),(0,15.5,40,0)],5,.7),
           ('Side.L',[(3,21,19,2),(7,27,25,4.4),(9,30,32,2.8),(9.5,30,39,0)],5,.6),
           ('Side.R',[(-3,21,19,2),(-7,27,25,4.4),(-9,30,32,2.8),(-9.5,30,39,0)],5,.6),
           ('Low',[(0,26,17,2.5),(0,33,17,3.6),(0,39,20,2.2),(0,43,25,0)],5,.65)]
    elif p=='B': # radial burst
        B=[(f'Ray{i}',[(x*.15,22,20,2.6),(x*.55,22+dy*.55,20+dz*.55,4.6),(x,22+dy,20+dz,0)],6,1) for i,(x,dy,dz) in
           enumerate(((0,3,28),(9,10,22),(-9,10,22),(12,14,10),(-12,14,10),(0,19,12),(0,14,22)))]
    else:        # one solid gem with chips
        B=[('Gem',[(0,21,18,4),(0,28,27,11),(0,29,37,8),(0,26,47,0)],7,.85),
           ('Chip1',[(5,24,20,2),(10,30,27,3),(12,32,34,0)],5,1),('Chip2',[(-5,24,20,2),(-10,30,27,3),(-12,32,34,0)],5,1)]
    for i,(n,path,sides,flat) in enumerate(B):
        bm=bmesh.new()
        crystal_bm(bm,path,sides=sides,flat=flat,phase=math.pi/sides,shade=i*2)
        o=obj(f'CF2_GEO_Tail_Crystal_{n}{sfx}',bm,col,mats,False)
        bv=o.modifiers.new('CF_Bevel','BEVEL'); bv.width=.0025; bv.segments=1
        out.append(o)
    return out

# ------------------------------------------------------------------ legs / paws
LEGS={'Front':[(5.4,-9,22,4.6,4.8),(6,-9.6,15,3.5,3.6),(6.2,-10,9,2.8,2.9),(6.3,-10.2,3.4,3.0,3.1)],
      'Hind':[(4.6,4,21,5.4,6.6),(6,5.6,15,4.2,5.4),(6.3,9.6,9,2.5,2.8),(6.3,8.8,3.4,2.8,2.9)]}
def leg(col,tag,s,t,sfx=''):
    bm=bmesh.new(); loft_bm(bm,[(s*x,y,z,rx,ry) for x,y,z,rx,ry in LEGS[tag]],seg=24,sub=8)
    px,py=LEGS[tag][-1][0]*s,LEGS[tag][-1][1]
    if tag=='Front': lock(bm,(px,py+1.5,11),(px+s*1.2,py+5,7),1.8,1.1,side=(1,0,0))
    else: lock(bm,(px,py+1.5,13),(px+s*.8,py+5.5,11),2.0,1.2,side=(1,0,0))
    marks=[(BLUE,(s*11,5.2,18.5),(3.5,3.6,1.5),(38,0,0)),(BLUE,(s*11,6.8,15.4),(3.5,1.2,2.6),(18,0,0))] if tag=='Hind' \
          else [(BLUE,(s*9.5,-8,19),(3,2.8,1.2),(-35,0,0))]
    return fused(f'CF2_GEO_Leg_{tag}.{t}{sfx}',bm,col,mat(f'FurLeg{tag}{t}',WHITE,.85,marks=marks),voxel=.3,smooth=4,ratio=.3)

def paw(col,p,tag,s,t,sfx=''):
    m=M(); px,py=LEGS[tag][-1][0]*s,LEGS[tag][-1][1]; out=[]
    bm=bmesh.new(); ell_bm(bm,(px,py-.9,2.5),(3.7,4.2,2.5))
    toes={'A':(-2.3,0,2.3),'B':(-2.6,-.9,.9,2.6),'C':(-1.8,1.8)}[p]
    for dx in toes:
        pass
    fur=mat(f'FurPaw{p}{tag}{t}',WHITE,.85,marks=[])
    out.append(fused(f'CF2_GEO_Paw_{tag}.{t}{sfx}',bm,col,fur,voxel=.22,smooth=3,ratio=.3))
    for i,dx in enumerate(toes):
        r={'A':1.22,'B':.92,'C':1.75}[p]; bm=bmesh.new()
        ell_bm(bm,(px+dx,py-4.3+abs(dx)*.32,1.55),(r,2.1,1.55),(0,0,dx*6),u=20,v=14)
        out.append(obj(f'CF2_GEO_Toe{i+1}_{tag}.{t}{sfx}',bm,col,[m['nose']]))
    bm=bmesh.new(); ell_bm(bm,(px,py-.6,.35),(1.9,1.6,.32),u=20,v=10)
    for dx in toes: ell_bm(bm,(px+dx,py-3.8+abs(dx)*.28,.35),(.75,.9,.3),u=12,v=8)
    out.append(obj(f'CF2_GEO_PawPad_{tag}.{t}{sfx}',bm,col,[m['pad']]))
    return out
