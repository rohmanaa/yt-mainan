import numpy as np, trimesh, cv2
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d, gaussian_filter
base=open('base.py').read()
exec(base.split("tris=[]")[0].replace("NX,xs=260,None","NX,xs=520,None").replace("NX=","NX=") )
# -------- clean source art --------
sa=np.array(side)
def heal(a,poly_or_circle):
    m=np.zeros(a.shape[:2],np.uint8)
    if len(poly_or_circle)==3: cv2.circle(m,poly_or_circle[:2],poly_or_circle[2],255,-1)
    else: cv2.fillPoly(m,[np.array(poly_or_circle,np.int32)],255)
    return cv2.inpaint(a,m,9,cv2.INPAINT_TELEA),m
body_side=sa.copy()
for c in((473,481,196),(1832,465,202)):
    m=np.zeros(sa.shape[:2],np.uint8); cv2.circle(m,c[:2],c[2],255,-1)
    body_side=cv2.inpaint(body_side,m,7,cv2.INPAINT_TELEA)
body_side,_=heal(body_side,[(805,200),(930,200),(932,258),(872,266),(856,298),(805,298),(835,255),(808,245)])
fa=np.array(front); ra=np.array(rear)
# -------- own crisp top-view art (from blueprint lines) --------
PX=400; TW,TH=int(4.8*PX),int(2.2*PX)
def tm(u,v): return ((663.5-u)*4.72/1273,(236-v)*.99/231)
def tpx(u,v): x,y=tm(u,v); return ((x+2.4)*PX,(y+1.1)*PX)
top_im=Image.new('RGB',(TW,TH),(9,40,138)); D=ImageDraw.Draw(top_im)
def poly(p,c,mir=False):
    D.polygon([tpx(*q) for q in p],fill=c)
    if mir: D.polygon([tpx(u,472-v) for u,v in p],fill=c)
def line(p,c,w,mir=True):
    D.line([tpx(*q) for q in p],fill=c,width=w,joint='curve')
    if mir: D.line([tpx(u,472-v) for u,v in p],fill=c,width=w,joint='curve')
poly([(305,236),(312,170),(340,120),(385,82),(450,64),(600,98),(760,138),(930,145),(942,236),(930,327),(760,334),(600,374),(450,408),(385,390),(340,352),(312,302)],(7,10,18))
line([(540,100),(525,190),(525,236)],(40,48,62),5)
poly([(440,55),(600,92),(750,116),(905,118),(930,128),(1070,135),(1185,162),(1215,188),(1218,236),(1192,236),(1180,200),(1060,168),(940,148),(760,138),(600,100)],(196,203,214),True)
poly([(945,155),(1070,168),(1180,196),(1185,236),(1180,276),(1070,304),(945,317)],(16,17,21))
for v in(186,212,236,260,286): line([(965,v),(1170,v)],(48,52,62),7,False)
line([(75,185),(160,170),(310,135)],(3,18,70),6); line([(150,198),(230,160),(330,112)],(60,130,255),4)
top_art=np.array(top_im.filter(__import__('PIL.ImageFilter').ImageFilter.GaussianBlur(.8)))
# -------- loft surface --------
V0={s:np.stack([np.repeat(xs[:,None],M,1),Sec[:,:,0]*s,Sec[:,:,1]],2) for s in(1,-1)}
for s in(1,-1):
    V=V0[s]
    for _,xw,zw,r in WH:
        R=r+.035; d=np.abs(V[:,:,0]-xw); lim=zw+np.sqrt(np.clip(R*R-d*d,0,None))
        V[:,:,2]=np.where((d<R)&(np.abs(V[:,:,1])>.55)&(V[:,:,2]<lim),lim,V[:,:,2])
def gridnormals(V):
    a=np.gradient(V,axis=0); b=np.gradient(V,axis=1); n=np.cross(a,b); n/=np.linalg.norm(n,axis=2)[:,:,None]+1e-12
    return n
k_f=1.21/843
def F_(p): return [((840-u)*k_f,(888-v)*k_f) for u,v in p]
def Sd(p): return [(X(u),Z(v)) for u,v in p]
CAV={'side':[(Sd([(1392,462),(1462,400),(1610,378),(1596,535),(1500,508)]),.12)],
     'front':[(F_([(270,645),(535,695),(430,775),(215,785)]),.14),(F_([(600,705),(840,705),(840,785),(525,795)]),.09)],
     'top':[([(1.28,.17),(1.70,.30),(1.64,.44),(1.22,.33)],.05),([(-1.86,-.02),(-1.86,.30),(-1.30,.36),(-1.30,-.02)],.045)]}
def inpoly(poly,a,b):
    from matplotlib.path import Path
    return Path(poly).contains_points(np.c_[a.ravel(),b.ravel()]).reshape(a.shape)
def cavmask(P,segf):
    x,y,z=P[...,0],np.abs(P[...,1]),P[...,2]; out={}
    out['side']=[(inpoly(p,x,z)&(y>.55)&(segf<6.3),d) for p,d in CAV['side']]
    out['front']=[(inpoly(p,y,z)&(x>1.6),d) for p,d in CAV['front']]
    out['top']=[(inpoly(p,x,y)&(segf>=7),d) for p,d in CAV['top']]
    return out
# -------- bake one texture per half: smooth blends, no per-triangle seams --------
def sample(img,u,v):
    return cv2.remap(img,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
def sm(e0,e1,v): t=np.clip((v-e0)/(e1-e0),0,1); return t*t*(3-2*t)
AW,AH=2600,1400
gi=np.linspace(0,NX-1,AW,dtype=np.float32); gj=np.linspace(0,M-1,AH,dtype=np.float32); MJ,MI=np.meshgrid(gj,gi)
def upg(G): return np.stack([cv2.remap(G[:,:,k].astype(np.float32),MJ,MI,cv2.INTER_LINEAR) for k in range(3)],2)
def bake(s):
    V=V0[s]; N=gridnormals(V)*(-s)
    P=upg(V); n=upg(N); n/=np.linalg.norm(n,axis=2)[:,:,None]+1e-9
    if np.median(n[:,:,1]*s)<0: n=-n
    x,y,z=P[...,0],P[...,1],P[...,2]; segf=MJ/8
    cs=sample(body_side,UC-x/S,G-z/S)
    kf=1.21/843; cf=sample(fa,840+y/kf,888-z/kf)
    kr=1.21/802; cr=sample(ra,836-y/kr,870-z/kr)
    ct=sample(top_art,(x+2.4)*PX,(y+1.1)*PX)
    wt=sm(6.3,7.2,segf)*(1-sm(.30,.48,np.abs(n[...,1])))
    c=cs*(1-wt[...,None])+ct*wt[...,None]
    wf=sm(1.38,1.52,x)*(1-sm(.82,.92,np.abs(n[...,1])))
    c=c*(1-wf[...,None])+cf*wf[...,None]
    wr=sm(1.90,2.0,-x)*sm(.30,.55,-n[...,0]); wr=np.maximum(wr,(x<-2.297).astype(float))
    c=c*(1-wr[...,None])+cr*wr[...,None]
    cm=cavmask(P,segf)
    for l in cm.values():
        for m,d in l: c=np.where(m[...,None],c*.55,c)
    c=np.where((segf<1.7)[...,None],np.array([14,15,19],np.float32),c)
    return Image.fromarray(c.clip(0,255).astype(np.uint8).transpose(1,0,2))
tex={'bodyL':bake(1),'bodyR':bake(-1),'side':side}
for k,c in{'black':(11,12,15),'tyre':(17,17,20),'carbon':(27,29,35),'silver':(176,184,198),'blue':(12,50,160),'cyan':(55,225,255),'white':(225,245,255),'glass':(8,12,20)}.items():
    tex[k]=Image.new('RGB',(8,8),c)
def dig(s):
    V=V0[s].copy(); segf=np.arange(M)[None,:]/8*np.ones((NX,1))
    cm=cavmask(V0[s],segf)
    for axis,key in((1,'side'),(0,'front'),(2,'top')):
        for m,d in cm[key]:
            f=gaussian_filter(m.astype(float),1.1)*d
            V[:,:,axis]-=f*(s if axis==1 else 1)
    return V
parts={}
def put(n,k,p,u=None,nr=None):
    if u is None: u=np.zeros((3,2))
    if nr is None:
        f=np.cross(p[1]-p[0],p[2]-p[0]); f=f/(np.linalg.norm(f)+1e-12); nr=np.repeat(f[None],3,0)
    l=parts.setdefault((n,k),[[],[],[]]); l[0].append(p); l[1].append(u); l[2].append(nr)
def comp(c,seg,s):
    x,y,z=c; S_='L' if s>0 else 'R'
    if seg<2: return 'Floor'
    if x>1.85: return 'Front_Bumper'
    if x<-1.9: return 'Rear_Fascia'
    if seg>=7: return 'Hood' if x>.85 else 'Engine_Deck' if x<-1.1 else 'Roof_Panel'
    if x>.8: return 'Front_Fender_'+S_
    if x<-.7: return 'Rear_Fender_'+S_
    return ('Side_Skirt_' if z<.3 else 'Door_')+S_
for s in(1,-1):
    V=dig(s); N=gridnormals(V)*(-s)
    if np.median(N[:,:,1]*s)<0: N=-N
    UVg=np.stack(np.meshgrid(np.arange(M)/(M-1),np.arange(NX)/(NX-1)),2)[:,:,::-1]  # u=length, v=section
    bk='bodyL' if s>0 else 'bodyR'
    for i in range(NX-1):
        for j in range(M-1):
            for t in([(i,j),(i+1,j+1),(i+1,j)],[(i,j),(i,j+1),(i+1,j+1)]):
                if s<0: t=t[::-1]
                p=np.array([V[a] for a in t]); u=np.array([UVg[a] for a in t]); nr=np.array([N[a] for a in t])
                put(comp(p.mean(0),j//8,s),bk,p,u,nr)
    for i in(0,NX-1):
        c=np.array([xs[i],0,V[i,:,2].mean()]); nx_=np.array([1.0 if i else -1.0,0,0])
        for j in range(M-1):
            p=np.array([c,V[i,j],V[i,j+1]]); u=np.array([UVg[i,M//2],UVg[i,j],UVg[i,j+1]])
            img='front' if i else 'rear'
            tex.setdefault('front',Image.fromarray(fa)); tex.setdefault('rear',Image.fromarray(ra))
            k=1.21/843 if i else 1.21/802; cu,g_=(840,888) if i else (836,870); sg=1 if i else -1
            u=np.c_[(cu+sg*p[:,1]/k)/1672,(g_-p[:,2]/k)/941]
            put('Front_Bumper' if i else 'Rear_Fascia',img,p,u,np.repeat(nx_[None],3,0))
# -------- solids --------
def solid(n,k,m,smooth=False):
    for f,fn in zip(m.faces,m.face_normals):
        put(n,k,m.vertices[f],nr=m.vertex_normals[f] if smooth else np.repeat(fn[None],3,0))
def hull(n,k,pts): h=trimesh.Trimesh(pts).convex_hull; h.fix_normals(); solid(n,k,h)
def tube(n,k,path,r,sec=10):
    path=np.array(path,float)
    for a,b in zip(path[:-1],path[1:]):
        if np.linalg.norm(b-a)>1e-4:
            solid(n,k,trimesh.creation.cylinder(r,segment=[a,b],sections=sec),True)
def blade(n,k,q,th,axis=2):
    o=np.zeros(3); o[axis]=th/2; hull(n,k,[np.array(p,float)+d for p in q for d in(o,-o)])
def ys(x,z):
    i=int(np.clip(np.searchsorted(xs,x),0,NX-1)); c=Sec[i][16:57]; return float(np.interp(z,np.maximum.accumulate(c[:,1]),c[:,0]))
def zt(x,y):
    i=int(np.clip(np.searchsorted(xs,x),0,NX-1)); c=Sec[i][48:][::-1]; return float(np.interp(y,np.maximum.accumulate(c[:,0]),c[:,1]))
# wheels: smooth tyre, silver lip, textured rim, smooth arch trim
def revolve(n,k,prof,xw,yo,zw,s):
    g=trimesh.creation.revolve(np.array(prof,float),sections=120); v=g.vertices.copy()
    m=trimesh.Trimesh(np.c_[v[:,0]+xw,yo+s*v[:,2],v[:,1]+zw],g.faces if s<0 else g.faces[:,::-1],process=False)
    solid(n,k,m,True)
for fr,xw,zw,r in WH:
    for s,S_ in((1,'L'),(-1,'R')):
        nm=f'Wheel_{fr}{S_}'; yo=float(W(xw))*.985*s
        revolve(nm,'tyre',[(r*.74,-.30),(r*.93,-.31),(r,-.26),(r,-.04),(r*.965,-.005),(r*.80,.004),(r*.775,-.02),(r*.74,-.30)],xw,yo,zw,s)
        revolve(nm,'silver',[(r*.755,-.03),(r*.80,.006),(r*.775,.018),(r*.745,-.03),(r*.755,-.03)],xw,yo,zw,s)
        cu,cv_=(473,481) if fr=='F' else (1832,465); rp=132 if fr=='F' else 138; rr=r*.765
        a=np.linspace(0,2*np.pi,121)
        for a0,a1 in zip(a[:-1],a[1:]):
            p=np.array([(xw,yo,zw)]+[(xw+np.cos(t)*rr,yo,zw+np.sin(t)*rr) for t in(a0,a1)])
            q=np.array([(cu,cv_)]+[(cu-s*np.cos(t)*rp,cv_-np.sin(t)*rp) for t in(a0,a1)])/[side.width,side.height]
            put(nm,'side',p,q,np.repeat([[0,s,0]],3,0))
        R=r+.035
        a=np.linspace(-.12,np.pi+.12,80)
        arch=[(xw+np.cos(t)*(R+.008),s*(ys(xw+np.cos(t)*(R+.008),max(zw+np.sin(t)*(R+.02),.2))-.004),max(.17,zw+np.sin(t)*(R+.008))) for t in a]
        sw=trimesh.creation.sweep_polygon(__import__('shapely.geometry').geometry.Point(0,0).buffer(.015,quad_segs=3),np.array(arch)); solid('Arch_Trim_'+fr+S_,'carbon',sw,True)
        for a0,a1 in zip(a[:-1],a[1:]):
            o=lambda t,y:(xw+np.cos(t)*R,y,max(.17,zw+np.sin(t)*R))
            y0,y1=s*.55,yo-s*.03
            for p in([o(a0,y0),o(a1,y0),o(a1,y1)],[o(a0,y0),o(a1,y1),o(a0,y1)],[(xw,y0,zw),o(a0,y0),o(a1,y0)]):
                put('Wheel_Well_'+fr+S_,'black',np.array(p))
def shell(n,k,scale,at):
    g=trimesh.creation.icosphere(4); v=g.vertices.copy(); v[:,0]=np.where(v[:,0]>0,v[:,0]*.65,v[:,0]*1.4); v[:,2]*=1-.4*np.clip(-v[:,0],0,1)
    g=trimesh.Trimesh(v*scale+at,g.faces,process=False); solid(n,k,g,True)
lip=[(2.37,.0),(2.35,.30),(2.25,.58),(2.05,.84),(1.82,.95)]
lx=np.array([p[1] for p in lip]); z0=float(bot(2.0))
yy=np.linspace(0,.95,30); xx_=np.interp(yy,lx,[p[0] for p in lip])
for s in(1,-1):
    S_='L' if s>0 else 'R'
    for i in range(len(yy)-1):
        hull('Front_Splitter','carbon',[(xx_[j]-d,s*yy[j],z) for j in(i,i+1) for d in(0,.34) for z in(z0-.03,z0+.02)])
    tube('Front_Splitter','cyan',[(x+.006,s*y,z0-.005) for x,y in zip(xx_,yy)],.010)
    # mirrors on a solid stalk rooted on the door
    at=np.array((X(880),s*1.07,.885))
    shell('Mirror_'+S_,'blue',(.095,.14,.046),at); shell('Mirror_'+S_,'silver',(.082,.12,.020),at+(0,0,.034))
    blade('Mirror_'+S_,'carbon',[(X(835),s*(ys(X(835),.78)-.03),.77),(X(875),s*(ys(X(875),.78)-.03),.77),(at[0]+.02,s*1.02,.87),(at[0]-.04,s*1.02,.87)],.022)
    atp=lambda x,z,o:(x,s*(ys(x,z)+o),z)
    for zc,x0,x1 in((.34,2.08,1.82),(.45,1.97,1.76)):
        blade('Canard_'+S_,'carbon',[atp(x0,zc-.02,-.03),atp(x1,zc+.02,-.03),atp(x1-.02,zc+.035,.065),atp(x0-.14,zc+.005,.06)],.012)
        tube('Canard_'+S_,'cyan',[atp(x0-.01,zc-.018,.004),atp(x0-.14,zc+.008,.062)],.005)
    # diffuser: solid plates joined by a floor
    for y in(.16,.44,.70):
        blade('Rear_Diffuser','carbon',[(-1.90,s*y,.22),(-2.34,s*y,.16),(-2.34,s*y,.36),(-2.10,s*y,.36)],.026,1)
    blade('Rear_Diffuser','carbon',[(-1.90,0,.22),(-1.90,s*.72,.22),(-2.28,0,.17),(-2.28,s*.72,.17)],.025)
    tube('Rear_Diffuser','cyan',[(-2.345,s*.21,.345),(-2.345,s*.39,.345),(-2.345,s*.40,.20)],.010)
    for i in range(3):
        xx=1.34+i*.11; y0_,y1_=.21+i*.022,.36+i*.022
        tube('Hood','carbon',[(xx,s*y0_,zt(xx,y0_)-.022),(xx-.02,s*y1_,zt(xx,y1_)-.018)],.008)
ylip=np.linspace(-.76,.76,40)
top_e=[(-2.29,y,zt(-2.29,abs(y))+.04) for y in ylip]
for a,b in zip(ylip,ylip[1:]):
    hull('Rear_Wing','carbon',[(x,y,zt(x,abs(y))+h) for y in(a,b) for x,h in((-2.14,-.012),(-2.29,.028),(-2.29,.045),(-2.14,.004))])
tube('Rear_Wing','silver',top_e,.007)
# -------- export + preview --------
mats={k:trimesh.visual.material.PBRMaterial(name=k,baseColorTexture=im,metallicFactor=.2,roughnessFactor=.35,doubleSided=True) for k,im in tex.items()}
data={k:(np.array(v[0]),np.array(v[1]),np.array(v[2])) for k,v in parts.items()}
A=np.array([[0,1,0],[0,0,1],[1,0,0]],float); scene=trimesh.Scene()
for n in sorted({n for n,_ in data}): scene.graph.update(frame_to=n,frame_from='world',matrix=np.eye(4))
for (n,k),(p,u,nr) in data.items():
    vv=p.reshape(-1,3)@A.T; uu=u.reshape(-1,2)
    m=trimesh.Trimesh(vv,np.arange(len(vv)).reshape(-1,3),vertex_normals=nr.reshape(-1,3)@A.T,process=False)
    m.visual=trimesh.visual.TextureVisuals(uv=np.c_[uu[:,0],1-uu[:,1]],material=mats[k])
    m.merge_vertices(merge_tex=False,merge_norm=False)
    scene.add_geometry(m,node_name=n+'__'+k,geom_name=n+'__'+k,parent_node_name=n)
scene.export('NEXUS01_V4_Hypercar.glb')
TX={k:np.array(v).astype(float) for k,v in tex.items()}
def render(az,el,w,h,scale,tgt=(0,0,.6)):
    a,e=np.radians([az,el]); d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
    rt=np.array([-np.sin(a),np.cos(a),0]); up=np.cross(d,rt); W2,H2=w*2,h*2; tgt=np.array(tgt)
    zb=np.full((H2,W2),-1e9); img=np.zeros((H2,W2,3))+np.linspace(68,22,H2)[:,None,None]*np.array([.8,.95,1.18])
    Lg=np.array([.45,.3,.84]); Lg/=np.linalg.norm(Lg)
    for (n,k),(P_,U_,N_) in data.items():
        im=TX[k]; th,tw=im.shape[:2]
        PXs=(P_-tgt)@rt*scale*2+W2/2; PYs=H2/2-(P_-tgt)@up*scale*2; PZ=P_@d
        vis=(PXs.max(1)>=0)&(PXs.min(1)<W2)&(PYs.max(1)>=0)&(PYs.min(1)<H2)
        for px,py,pz,u,nn in zip(PXs[vis],PYs[vis],PZ[vis],U_[vis],N_[vis]):
            x0,x1=max(int(px.min()),0),min(int(px.max())+1,W2-1); y0,y1=max(int(py.min()),0),min(int(py.max())+1,H2-1)
            den=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
            if x1<x0 or y1<y0 or abs(den)<1e-9: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
            l0=((py[1]-py[2])*(gx-px[2])+(px[2]-px[1])*(gy-py[2]))/den; l1=((py[2]-py[0])*(gx-px[2])+(px[0]-px[2])*(gy-py[2]))/den; l2=1-l0-l1
            z=l0*pz[0]+l1*pz[1]+l2*pz[2]
            ok=(l0>=-1e-4)&(l1>=-1e-4)&(l2>=-1e-4)&(z>zb[y0:y1+1,x0:x1+1])
            if not ok.any(): continue
            l=np.c_[l0[ok],l1[ok],l2[ok]]; q=l@u
            c=im[np.clip((q[:,1]*th).astype(int),0,th-1),np.clip((q[:,0]*tw).astype(int),0,tw-1)]
            if k!='cyan' and k!='side':
                m=l@nn; m/=np.linalg.norm(m,axis=1)[:,None]+1e-9; m*=np.where(m@d<0,-1,1)[:,None]
                dif=np.clip(m@Lg,0,1)
                if k in('bodyL','bodyR','front','rear'): c=c*(.86+.2*dif)[:,None]
                else:
                    H=(Lg+d)/np.linalg.norm(Lg+d); c=c*(.6+.65*dif)[:,None]+(np.clip(m@H,0,1)**30*70)[:,None]
            zb[gy[ok],gx[ok]]=z[ok]; img[gy[ok],gx[ok]]=c
    return Image.fromarray(img.clip(0,255).astype(np.uint8)).resize((w,h),Image.LANCZOS)
out=Image.new('RGB',(1600,1800))
out.paste(render(38,14,1600,900,300),(0,0))
for i,(az,el) in enumerate([(90,0),(142,14),(0,5),(180,7)]):
    out.paste(render(az,el,800,450,160),(i%2*800,900+i//2*450))
out.save('NEXUS01_V4_Hypercar.png')
c=Image.new('RGB',(1600,800))
c.paste(render(125,18,800,800,520,(-1.2,.5,.6)),(0,0)); c.paste(render(40,20,800,800,520,(1.5,.5,.5)),(800,0)); pass
print(len({n for n,_ in data}),sum(len(v[0]) for v in data.values()))
