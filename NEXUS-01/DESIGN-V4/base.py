import numpy as np, trimesh
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator as P
U='ref/'
load=lambda p:Image.open(p).convert('RGB')
side=load(U+'side.png'); front=load(U+'front.png'); rear=load(U+'rear.png')
sheet=load(U+'sheet.png')
top=sheet.crop((856,700,1310,922)); top=top.resize((top.width*3,top.height*3),Image.LANCZOS)
# mask of side view for tracing
a=np.array(side).astype(int); import cv2
light=((a.min(2)>212)&(a.max(2)-a.min(2)<14)).astype(np.uint8)
_,lab=cv2.connectedComponents(light,connectivity=4)
e=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]); fg=~np.isin(lab,e[e>0])
_,lab,st,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8),8); fg=lab==1+st[1:,4].argmax()
from scipy.ndimage import distance_transform_edt
def bleed(im):
    a=np.array(im); i=a.astype(int)
    l=((i.min(2)>212)&(i.max(2)-i.min(2)<14)).astype(np.uint8)
    _,lb=cv2.connectedComponents(l,connectivity=4)
    ed=np.unique(np.r_[lb[0],lb[-1],lb[:,0],lb[:,-1]]); bg=np.isin(lb,ed[ed>0]).astype(np.uint8)
    bg=cv2.dilate(bg,np.ones((5,5),np.uint8)).astype(bool)
    idx=distance_transform_edt(bg,return_distances=False,return_indices=True)
    return Image.fromarray(a[idx[0],idx[1]])
side,front,rear=map(bleed,(side,front,rear))
cols=np.where(fg.sum(0)>8)[0]; u0,u1=cols[0],cols[-1]
S=4.6/(u1-u0); UC=(u0+u1)/2; G=655
X=lambda u:(UC-u)*S; Z=lambda v:(G-v)*S
us=np.arange(u0,u1+1); vt=np.array([np.argmax(fg[:,u]) for u in us])
xt=X(us)[::-1]; zt=gaussian_filter1d(Z(vt)[::-1],5)
def PL(pts): p=np.array(pts,float); o=np.argsort(p[:,0]); return P(X(p[o,0]) if False else p[o,0],p[o,1])
def trace(pts): p=np.array([(X(u),Z(v)) for u,v in pts]); p=p[np.argsort(p[:,0])]; return lambda x:np.interp(x,p[:,0],p[:,1])
top_z=lambda x:np.interp(x,xt,zt)
crest=trace([(35,440),(120,385),(330,268),(480,250),(640,262),(800,262),(1100,252),(1330,250),(1500,235),(1700,200),(1850,205),(2000,235),(2150,295)])
bot=trace([(35,565),(200,590),(300,600),(700,590),(1650,588),(2000,580),(2150,460)])
W=P([-2.3,-2.15,-1.8,-1.3,-.8,-.2,.4,.9,1.4,1.9,2.15,2.3],[.82,.92,1.0,1.04,.99,.91,.91,.95,1.02,.93,.76,.45])
WH=[('F',X(473),Z(481),172*S),('R',X(1832),Z(472),178*S)]
NX,xs=260,None
xs=np.linspace(-2.3,2.3,NX)
def section(x):
    w=float(W(x)); zr=float(top_z(x)); zb=float(bot(x)); zf=min(float(crest(x)),zr-.01)
    zf=max(zf,zb+.12); zr=max(zr,zf+.01)
    cabin=np.clip((zr-zf-.02)/.2,0,1)
    zs=zb+(zf-zb)*.74
    yg=w*(.62+.08*cabin)
    ctrl=[(0,zb),(w*.55,zb),(w*.9,zb+.015),(w*.965,zb+(zs-zb)*.3),(w,zs),(w*.94,zf-(zf-zs)*.25),(w*.82,zf),(yg,zf-.035*(1-cabin)+.02*cabin),
          (yg*(.86-.04*cabin),zf+(zr-zf)*.55),(yg*.66,zf+(zr-zf)*.9),(yg*.35,zr-(zr-zf)*.015),(0,zr)]
    c=np.array(ctrl); out=[]
    for i in range(len(c)-1):
        p0,p1,p2,p3=c[max(i-1,0)],c[i],c[i+1],c[min(i+2,len(c)-1)]
        for t in np.arange(8)/8:
            q=.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
            out.append(p1+(p2-p1)*t if i<2 else q)
    out.append(c[-1]); return np.array(out)
Sec=np.array([section(x) for x in xs]); Sec=gaussian_filter1d(Sec,1.2,axis=0); M=Sec.shape[1]
def half(s):
    V=np.zeros((NX,M,3)); V[:,:,0]=xs[:,None]; V[:,:,1]=Sec[:,:,0]*s; V[:,:,2]=Sec[:,:,1]
    # wheel arches: push lower side vertices up to the arch circle
    for _,xw,zw,r in WH:
        R=r+.035; d=np.abs(V[:,:,0]-xw)
        lim=zw+np.sqrt(np.clip(R*R-d*d,0,None))
        m=(d<R)&(np.abs(V[:,:,1])>.55)&(V[:,:,2]<lim)
        V[:,:,2]=np.where(m,lim,V[:,:,2])
    return V
def quad(g,i,j,flip):
    q=[g[i,j],g[i+1,j],g[i+1,j+1],g[i,j+1]]
    if flip:q=q[::-1]
    return [(q[0],q[2],q[1]),(q[0],q[3],q[2])]
tris=[]
for s in(1,-1):
    V=half(s)
    for i in range(NX-1):
        for j in range(M-1):
            for t in quad(V,i,j,s<0): tris.append((np.array(t),j//8,s))
    for i in(0,NX-1):
        c=np.array([xs[i],0,V[i,:,2].mean()])
        for j in range(M-1):
            t=[c,V[i,j],V[i,j+1]]
            if (s>0)!=(i==0): t=[t[0],t[2],t[1]]
            tris.append((np.array(t),j//8 if j//8<2 else (20 if i else 30),s))
tex={'side':side,'front':front,'rear':rear,'top':top}
def uv(kind,p,s=1):
    x,y,z=p.T
    if kind=='side': u=UC-x/S; v=G-z/S; return np.c_[u/side.width,v/side.height]
    if kind=='front': k=1.21/843; return np.c_[(840+y/k)/1672,(888-z/k)/941]
    if kind=='rear': k=1.21/802; return np.c_[(836-y/k)/1672,(870-z/k)/941]
    # top view: nose on the left
    return np.c_[(20+(2.3-x)/4.6*420)/454,(114-y/1.04*100)/222]
parts={}
def put(name,kind,p,u): parts.setdefault((name,kind),[]).append((p,u))
for t,seg,s in tris:
    n=np.cross(t[1]-t[0],t[2]-t[0]); L=np.linalg.norm(n)
    if L<1e-10: continue
    n/=L; c=t.mean(0); x,y,z=c; S_='L' if s>0 else 'R'
    if seg<2: put('Floor','black',t,np.zeros((3,2))); continue
    cap=seg
    if seg>=20: seg=3
    if cap==20: kind='front'
    elif cap==30: kind='rear'
    elif x>1.25 and seg<=6 and abs(n[1])<.72 and n[0]>-.2: kind='front'
    elif x>1.55 and n[0]>.1 and abs(n[1])<.8: kind='front'
    elif x<-1.75 and n[0]<-.45: kind='rear'
    elif seg<=6 or abs(n[1])>.6: kind='side'
    else: kind='top'
    if x>1.85: name='Front_Bumper'
    elif x<-1.9: name='Rear_Fascia'
    elif seg>=7: name='Hood' if x>.85 else 'Engine_Deck' if x<-1.1 else 'Roof_Panel'
    elif x>.8: name='Front_Fender_'+S_
    elif x<-.7: name='Rear_Fender_'+S_
    elif z<.3: name='Side_Skirt_'+S_
    else: name='Door_'+S_
    put(name,kind,t,uv(kind,t))
# wheels: tyre, well and textured rim face
for fr,xw,zw,r in WH:
    for s,S_ in((1,'L'),(-1,'R')):
        nm=f'Wheel_{fr}{S_}'; yo=float(W(xw))*s*.99; yi=yo-.30*s
        prof=[(.02,-.16),(r*.72,-.15),(r*.93,-.15),(r,-.11),(r,.11),(r*.95,.14),(r*.77,.15)]
        g=trimesh.creation.revolve(np.array(prof),sections=72)
        v=g.vertices.copy(); V=np.c_[v[:,0]+xw, yo-s*.15+s*v[:,2], v[:,1]+zw]
        for f in g.faces:
            t=V[f] if s>0 else V[f]; put(nm,'black',t,np.zeros((3,2)))
        cu,cv_=(473,481) if fr=='F' else (1832,465); rp=132 if fr=='F' else 138; rr=r*.78
        ang=np.linspace(0,2*np.pi,73)
        for a0,a1 in zip(ang[:-1],ang[1:]):
            p=np.array([(xw,yo,zw)]+[(xw+np.cos(a)*rr,yo,zw+np.sin(a)*rr) for a in (a0,a1)])
            # image as seen from outside, never mirrored
            q=np.array([(cu,cv_)]+[(cu+np.cos(a)*rp*(-s),cv_-np.sin(a)*rp) for a in (a0,a1)])/[side.width,side.height]
            put(nm,'side',p,q)
        for a0,a1 in zip(ang[:-1],ang[1:]):
            R=r+.035
            o=lambda a,y:(xw+np.cos(a)*R,y,max(.12,zw+np.sin(a)*R))
            y0,y1=s*.55,yo-s*.02
            if np.sin(a0)>-.4:
                for p in([o(a0,y0),o(a1,y0),o(a1,y1)],[o(a0,y0),o(a1,y1),o(a0,y1)],[(xw,y0,zw),o(a0,y0),o(a1,y0)]):
                    put('Wheel_Well_'+fr+S_,'black',np.array(p),np.zeros((3,2)))
# mirrors
for s,S_ in((1,'L'),(-1,'R')):
    for scl,at in(((.11,.13,.05),(X(875),s*1.07,Z(232))),):
        g=trimesh.creation.icosphere(3); g.apply_scale(scl); g.apply_translation(at)
        for f in g.faces:
            t=g.vertices[f]; put('Door_'+S_,'paint',t,np.zeros((3,2)))
    g=trimesh.creation.cylinder(.018,segment=[(X(830),s*.82,Z(285)),(X(870),s*1.03,Z(240))])
    for f in g.faces: put('Door_'+S_,'black',g.vertices[f],np.zeros((3,2)))
tex['paint']=Image.new('RGB',(8,8),(14,45,140))
tex['black']=Image.new('RGB',(8,8),(10,11,14))
# export GLB (Y up)
scene=trimesh.Scene(); A=np.array([[0,1,0],[0,0,1],[1,0,0]],float)
mats={k:trimesh.visual.material.PBRMaterial(name=k,baseColorTexture=im,metallicFactor=.2,roughnessFactor=.35,doubleSided=True) for k,im in tex.items()}
names=sorted({n for n,_ in parts})
for n in names: scene.graph.update(frame_to=n,frame_from='world',matrix=np.eye(4))
for (n,k),l in parts.items():
    V=np.array([p for p,_ in l]).reshape(-1,3); T=np.array([u for _,u in l]).reshape(-1,2)
    m=trimesh.Trimesh(V@A.T,np.arange(len(V)).reshape(-1,3),process=False)
    m.visual=trimesh.visual.TextureVisuals(uv=np.c_[T[:,0],1-T[:,1]],material=mats[k])
    scene.add_geometry(m,node_name=n+'__'+k,geom_name=n+'__'+k,parent_node_name=n)
scene.export('NEXUS01_V4_Hypercar.glb')
# preview renderer: textured, perspective-correct enough for long lens
TX={k:np.array(im).astype(float) for k,im in tex.items()}
def render(az,el,w,h,scale):
    a,e=np.radians([az,el]); d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
    rt=np.array([-np.sin(a),np.cos(a),0]); up=np.cross(d,rt); W2,H2=w*2,h*2
    zb=np.full((H2,W2),-1e9); img=np.zeros((H2,W2,3))+np.linspace(70,24,H2)[:,None,None]*np.array([.8,.95,1.15])
    for (n,k),l in parts.items():
        im=TX[k]; th,tw=im.shape[:2]
        for p,u in l:
            px=p@rt*scale*2+W2/2; py=H2/2-(p@up-.6*up[2])*scale*2; pz=p@d
            x0,x1=max(int(px.min()),0),min(int(px.max())+1,W2-1); y0,y1=max(int(py.min()),0),min(int(py.max())+1,H2-1)
            den=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
            if x1<x0 or y1<y0 or abs(den)<1e-9: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
            l0=((py[1]-py[2])*(gx-px[2])+(px[2]-px[1])*(gy-py[2]))/den
            l1=((py[2]-py[0])*(gx-px[2])+(px[0]-px[2])*(gy-py[2]))/den; l2=1-l0-l1
            z=l0*pz[0]+l1*pz[1]+l2*pz[2]
            ok=(l0>=-1e-6)&(l1>=-1e-6)&(l2>=-1e-6)&(z>zb[y0:y1+1,x0:x1+1])
            if not ok.any(): continue
            q=np.c_[l0[ok],l1[ok],l2[ok]]@u
            c=im[np.clip((q[:,1]*th).astype(int),0,th-1),np.clip((q[:,0]*tw).astype(int),0,tw-1)]
            zb[gy[ok],gx[ok]]=z[ok]; img[gy[ok],gx[ok]]=c
    return Image.fromarray(img.clip(0,255).astype(np.uint8)).resize((w,h),Image.LANCZOS)
out=Image.new('RGB',(1600,1800))
out.paste(render(38,14,1600,900,300),(0,0))
for i,(az,el) in enumerate([(90,0),(142,14),(0,4),(180,6)]):
    out.paste(render(az,el,800,450,160),(i%2*800,900+i//2*450))
out.save('NEXUS01_V4_Hypercar.png'); print(names)
