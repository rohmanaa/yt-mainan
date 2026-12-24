import numpy as np,trimesh,json
from scipy.interpolate import PchipInterpolator as P
from PIL import Image,ImageDraw
X=[-2.29,-2.0,-1.37,-.7,0,.7,1.38,1.9,2.15,2.29]
T=lambda v:P(X,v)
W =T([.90,.99,1.02,.94,.92,.96,1.01,.93,.79,.52])
ZB=T([.32,.22,.14,.14,.14,.14,.14,.15,.17,.21])
ZS=T([.66,.75,.83,.72,.65,.69,.75,.59,.48,.34])
ZF=T([.80,.91,.99,.87,.77,.80,.88,.69,.55,.37])
ZD=T([.78,.85,.87,.83,.77,.72,.64,.49,.43,.36])
ZR=P([-2.29,-1.75,-1.15,-.55,0,.5,1.0,2.29],[0,.8,1.06,1.20,1.17,.99,.68,0])
WHEELS={'FL':(1.38,.90),'FR':(1.38,-.90),'RL':(-1.37,.91),'RR':(-1.37,-.91)}
RW,RA,ZW=.36,.43,.36
def section(x):
    w,zb,zs,zf,zd=(float(f(x)) for f in (W,ZB,ZS,ZF,ZD))
    za=zb+.10
    for xw in (1.38,-1.37):
        d=abs(x-xw)
        if d<RA: za=max(za,ZW+(RA*RA-d*d)**.5)
    zs=max(zs,za+.05);zf=max(zf,zs+.03)
    zr=max(float(ZR(x)),zd+.012);k=min(1,max(0,(zr-zd)/.3))
    yg=w*(.50+.08*k)
    return np.array([(0,zb),(w*.60,zb),(w*.62,min(za,zd-.06)),(w*.97,za),(w,(za+zs)/2),(w*.985,zs),
      (w*.82,zf),(yg,zd),(yg*.80,zd+(zr-zd)*.72),(yg*.45,zd+(zr-zd)*.97),(0,zr)])
NS=8
def resample(c):
    out=[]
    for i in range(len(c)-1):
        p0,p1,p2,p3=c[max(i-1,0)],c[i],c[i+1],c[min(i+2,len(c)-1)]
        sharp=i<4
        for t in np.arange(NS)/NS:
            q=p1+(p2-p1)*t if sharp else .5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
            out.append(q)
    out.append(c[-1]);return np.array(out)
xs=np.linspace(-2.29,2.29,240)
S=np.array([resample(section(x)) for x in xs]);M=S.shape[1]
parts={}
def add(name,mat,tri): parts.setdefault((name,mat),[]).append(tri)
def classify(x,k,side,z):
    s='L' if side>0 else 'R';seg=k//NS
    mat='blue'
    if seg==0: return 'Floor','carbon'
    if seg in(1,2): return ('Floor','carbon')
    if x>1.88: n='Front_Bumper'
    elif x<-1.86: n='Rear_Fascia'
    elif seg>=7:
        if x>.95: n='Hood'
        elif x<-1.3: n='Engine_Deck'
        else: n='Roof_Panel'
    elif x>.78: n='Front_Corner_'+s if seg<6 else 'Hood'
    elif x<-.72: n='Rear_Fender_'+s
    elif seg==3 and z<.34: n,mat='Side_Skirt_'+s,'carbon'
    else: n='Door_'+s
    if seg>=7 and -1.25<x<.93 and float(ZR(x))-float(ZD(x))>.05: mat='glass'
    # silver C-line
    c=-.62+.55*((z-.62)/.42)**2
    
    if seg==7 and -1.45<x<.25: mat='silver'
    if x<-.95 and x>-1.0+-.0 and False: pass
    # side intake
    if 3<=seg<=4 and -.92<x-(z-.4)*.5<-.66 and .27<z<.6: mat='carbon'
    if x>2.06 and seg in(3,4) : mat='carbon'
    if x<-2.02 and seg in(3,4): mat='carbon'
    return n,mat
for side in(1,-1):
    V=np.zeros((len(xs),M,3));V[:,:,0]=xs[:,None];V[:,:,1]=S[:,:,0]*side;V[:,:,2]=S[:,:,1]
    for i in range(len(xs)-1):
        for k in range(M-1):
            q=[V[i,k],V[i+1,k],V[i+1,k+1],V[i,k+1]]
            if side<0:q=q[::-1]
            c=np.mean(q,0);n,m=classify(c[0],k,side,c[2])
            add(n,m,[q[0],q[2],q[1]]);add(n,m,[q[0],q[3],q[2]])
    for i,nm in((0,'Rear_Fascia'),(len(xs)-1,'Front_Bumper')):
        r=V[i];c=np.array([xs[i],0,r[:,2].mean()])
        for k in range(M-1):
            t=[c,r[k],r[k+1]]
            if (side>0)!=(i==0):t=[c,r[k+1],r[k]]
            add(nm,'carbon',t)
exec(open('detail.py').read())
COL={'white':((235,250,255),0,.4),'seam':((5,6,9),0,.9),'mesh':((70,76,86),.6,.5),'disc':((120,120,125),1,.45),'blue':((12,52,150),.85,.25),'silver':((178,186,198),.9,.3),'carbon':((24,26,30),.3,.5),'glass':((8,12,20),.6,.08),'tyre':((14,14,16),0,.8),
 'cyan':((40,225,255),0,.4),'red':((255,35,30),0,.4),'gold':((212,170,70),1,.3)}
def build():
    out={}
    for (n,m),t in parts.items():
        t=np.array(t,float);f=np.clip((t[:,:,0]-1.3)/.99,0,1)**2
        t[:,:,0]+=.20*f*(1-np.clip(np.abs(t[:,:,1])/.9,0,1)**1.6);g=trimesh.Trimesh(t.reshape(-1,3),np.arange(len(t)*3).reshape(-1,3),process=False)
        g.merge_vertices();g.update_faces(g.nondegenerate_faces());out[n,m]=g
    return out
G=build()
sc=trimesh.Scene();A=np.array([[0,1,0,0],[0,0,1,0],[1,0,0,0],[0,0,0,1]],float)
names=sorted({n for n,_ in G})
for n in names:
    xw=[g for (a,_),g in G.items() if a==n];c=trimesh.util.concatenate(xw).bounds.mean(0)
    sc.graph.update(frame_to=n,frame_from='world',matrix=trimesh.transformations.translation_matrix((A@np.r_[c,1])[:3]))
    for (a,m),g in G.items():
        if a!=n:continue
        h=g.copy();h.apply_transform(A);h.apply_translation(-(A@np.r_[c,1])[:3])
        col,me,ro=COL[m]
        h.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=m,baseColorFactor=[*col,255],metallicFactor=me,roughnessFactor=ro,emissiveFactor=[v/255 for v in col] if m in('cyan','red','white') else None,doubleSided=True))
        sc.add_geometry(h,node_name=n+'__'+m,geom_name=n+'__'+m,parent_node_name=n)
sc.export('NEXUS01_V2_Hypercar_blockout.glb')
def render(az,el,w,h,scale):
    a,e=np.radians(az),np.radians(el)
    d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
    rt=np.array([-np.sin(a),np.cos(a),0]);up=np.cross(d,rt)
    W2,H2=w*2,h*2;zb=np.full((H2,W2),-1e9);img=np.zeros((H2,W2,3))+np.linspace(46,18,H2)[:,None,None]*[.8,1,1.25]
    for (n,m),g in G.items():
        col,me,ro=COL[m];col=np.array(col,float)
        V=g.vertices;F=g.faces
        sm=trimesh.graph.smooth_shade(g,angle=np.radians(35)) if len(F)>0 else g
        V,F,N=sm.vertices,sm.faces,sm.vertex_normals
        px=(V@rt)*scale*2+W2/2;py=H2/2-((V@up)-.55*up[2])*scale*2;pz=V@d
        for f in F:
            x,y=px[f],py[f]
            x0,x1=max(int(x.min()),0),min(int(x.max())+1,W2-1);y0,y1=max(int(y.min()),0),min(int(y.max())+1,H2-1)
            den=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if x1<x0 or y1<y0 or abs(den)<1e-9: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
            l0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/den
            l1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/den;l2=1-l0-l1
            z=l0*pz[f[0]]+l1*pz[f[1]]+l2*pz[f[2]]
            ok=(l0>=-1e-6)&(l1>=-1e-6)&(l2>=-1e-6)&(z>zb[y0:y1+1,x0:x1+1])
            if not ok.any():continue
            nn=l0[ok,None]*N[f[0]]+l1[ok,None]*N[f[1]]+l2[ok,None]*N[f[2]]
            nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
            nn*=np.sign(nn@d+1e-9)[:,None]
            if m in('cyan','red','white'): c=np.tile(col,(len(nn),1))
            else:
                L=np.array([.35,.45,.82]);L/=np.linalg.norm(L)
                dif=np.clip(nn@L,0,1);H=(L+d)/np.linalg.norm(L+d)
                refl=2*(nn@d)[:,None]*nn-d
                env=np.exp(-((refl[:,2]-.45)/.16)**2)+.35*np.clip(refl[:,2],0,1)
                c=col*(.35+.8*dif)[:,None]+(1-ro)**2*(np.clip(nn@H,0,1)**40*200+env*75)[:,None]
            zb[gy[ok],gx[ok]]=z[ok];img[gy[ok],gx[ok]]=c
    return Image.fromarray(img.clip(0,255).astype(np.uint8)).resize((w,h),Image.LANCZOS)
def lab(im,t): ImageDraw.Draw(im).text((20,18),t,fill=(220,230,240));return im
sheet=Image.new('RGB',(1600,1900),(20,24,32))
sheet.paste(lab(render(38,15,1600,800,320),'NEXUS-01 Hypercar V2'),(0,0))
for k,(az,el,t) in enumerate([(142,15,'Rear 3/4'),(90,2,'Samping'),(0,8,'Depan'),(180,8,'Belakang')]):
    sheet.paste(lab(render(az,el,800,450,160),t),((k%2)*800,800+(k//2)*450))
sheet.paste(lab(render(90,89.9,1600,200+0,75),'Atas'),(0,1700))
sheet.save('NEXUS01_V2_Hypercar.png')
man=[{'id':'NX01-%02d'%(i+1),'name':n,'vehicle_position_yup':[round(float(v),3) for v in sc.graph.get(n)[0][:3,3]]} for i,n in enumerate(names)]
json.dump({'status':'hypercar draft; not rigged','components':man},open('component_manifest.json','w'),indent=1)
print(names,sum(len(g.faces) for g in G.values()))
