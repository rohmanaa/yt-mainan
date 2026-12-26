"""Blueprint sheets drawn from the measured Stage 01 geometry (hidden-line removal by depth buffer)."""
import pickle, os, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
assets,geo=pickle.load(open("/tmp/st002.pkl","rb"))
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"blueprints")
for d in ("ortho","exploded","category","dimensions"): os.makedirs(f"{OUT}/{d}",exist_ok=True)
BG,FG,AC="#0f1b2d","#e8eef5","#ffc400"
plt.rcParams.update({"text.color":FG,"font.family":"DejaVu Sans","savefig.facecolor":BG,"figure.facecolor":BG})
def basis(v):
    r,u={"front":((1,0,0),(0,0,1)),"side":((0,1,0),(0,0,1)),"top":((1,0,0),(0,1,0))}.get(v,((.819,.574,0),(-.242,.345,.906)))
    r=np.array(r,float); u=np.array(u,float); return r,u,np.cross(u,r)*-1  # third = toward viewer
def viewdir(v):
    r,u,_=basis(v); return np.cross(r,u)
def arrays(faces):
    tris=[];edges={}
    for f in faces:
        P=np.array(f)*1000
        n=np.cross(P[1]-P[0],P[2]-P[0]); l=np.linalg.norm(n); n=n/l if l else n
        for j in range(1,len(P)-1): tris.append((P[0],P[j],P[j+1]))
        for a,b in zip(P,np.roll(P,-1,0)):
            k=tuple(sorted((tuple(a.round(2)),tuple(b.round(2))))); edges.setdefault(k,[]).append(n)
    return tris,edges
def hlr(faces,v,res=1400):
    """visible feature/silhouette segments in view coordinates (mm)"""
    r,u,_=basis(v); d=viewdir(v); M=np.array([r,u,d]); tris,edges=arrays(faces)
    T=np.array(tris)@M.T; lo=T[...,:2].reshape(-1,2).min(0); hi=T[...,:2].reshape(-1,2).max(0)
    s=(res-4)/max((hi-lo).max(),1); W,H=((hi-lo)*s).astype(int)+4
    Z=np.full((H,W),-1e18)
    for t in T:
        p=(t[:,:2]-lo)*s+1; z=t[:,2]
        x0,y0=np.floor(p.min(0)).astype(int); x1,y1=np.ceil(p.max(0)).astype(int)+1
        den=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(den)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1))
        a=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/den
        b=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/den
        c=1-a-b; m=(a>=-1e-6)&(b>=-1e-6)&(c>=-1e-6)&(X<W)&(Y<H)
        zz=a*z[0]+b*z[1]+c*z[2]; Z[Y[m],X[m]]=np.maximum(Z[Y[m],X[m]],zz[m])
    # tolerance: farthest of the 3x3 neighbourhood, so edges on their own silhouette stay visible
    pad=np.pad(Z,1,constant_values=-1e18); Zm=np.min([pad[i:i+H,j:j+W] for i in range(3) for j in range(3)],0)
    segs=[]; tol=2.5/s+.3
    for (a,b),ns in edges.items():
        if len(ns)==2:
            sharp=np.dot(ns[0],ns[1])<.82; sil=(ns[0]@d)*(ns[1]@d)<=0 and abs(ns[0]@d)+abs(ns[1]@d)>1e-6
            if not(sharp or sil): continue
        A,B=M@a,M@b; L=np.linalg.norm((B-A)[:2])*s
        if L<.5: continue
        t=np.linspace(0,1,int(L/2)+2); P=A+(B-A)*t[:,None]; q=((P[:,:2]-lo)*s+1).round().astype(int)
        vis=P[:,2]>=Zm[q[:,1],q[:,0]]-tol
        i=0
        while i<len(t):
            if vis[i]:
                j=i
                while j+1<len(t) and vis[j+1]: j+=1
                if j>i: segs.append([P[i,:2],P[j,:2]])
                i=j+1
            else: i+=1
    return segs,lo,hi
def draw(ax,segs,off=(0,0),color=FG,lw=.55):
    ax.add_collection(LineCollection([[a+off,b+off] for a,b in segs],colors=color,linewidths=lw))
def frame(ax): ax.set_aspect("equal"); ax.axis("off"); ax.autoscale_view()
def dim(ax,p0,p1,off,text):
    p0=np.array(p0,float); p1=np.array(p1,float); off=np.array(off,float); a,b=p0+off,p1+off
    for p,q in ((p0,a),(p1,b)): ax.plot(*zip(p,q),color=AC,lw=.4)
    ax.annotate("",b,a,arrowprops=dict(arrowstyle="<->",color=AC,lw=.8,shrinkA=0,shrinkB=0))
    ax.text(*(a+b)/2,text,color=AC,fontsize=9,ha="center",va="center",rotation=90 if abs(b[1]-a[1])>abs(b[0]-a[0]) else 0,bbox=dict(fc=BG,ec="none",pad=1))
def allfaces(aid): return [f for g in geo[aid] for f in g[1]]
def title(fig,t,sub):
    fig.text(.02,.962,t,fontsize=17,weight="bold",color=AC); fig.text(.02,.95,sub,fontsize=9,va="top")
    fig.text(.02,.015,"mm · measured from Stage 01 blockout · PROPOSED sizes (C/D modular = CUSTOM) · DN/PN16 PROVISIONAL, unverified · no EN 1092-1 claim",fontsize=8,color="#9fb0c3")
def save(fig,p,dpi=130): fig.savefig(f"{OUT}/{p}",dpi=dpi); plt.close(fig)
iso={}
for a in assets:
    aid=a["asset_id"]; D=a["dimensions_mm"]; faces=allfaces(aid); W,Dp,Ht=D["width_x"],D["depth_y"],D["height_z"]
    # orthographic sheet
    fig,axs=plt.subplots(2,2,figsize=(14,10)); fig.subplots_adjust(.02,.05,.98,.91,.05,.08)
    for ax,v,w,h in ((axs[0,0],"front",W,Ht),(axs[0,1],"side",Dp,Ht),(axs[1,0],"top",W,Dp),(axs[1,1],"iso",0,0)):
        segs,lo,hi=hlr(faces,v); draw(ax,segs); ax.set_title(v.upper(),color=FG,fontsize=10)
        if v=="iso": iso[aid]=segs
        else:
            k=max(hi-lo)*.09; lw_,lh=("W" if v!="side" else "D"),("H" if v!="top" else "D")
            dim(ax,lo,(hi[0],lo[1]),(0,-k),f"{lw_} {w}"); dim(ax,lo,(lo[0],hi[1]),(-k,0),f"{lh} {h}")
        frame(ax); ax.margins(.08)
    extra=" · ".join(f"{s['port']}: {s['standard']} at {s['position_mm']}" for s in a["sockets"]) or "no sockets"
    title(fig,f"{aid}  {a['asset_name']}",f"W×D×H = {W} × {Dp} × {Ht} mm · {a['dimension_type']}\nPivot: {a['pivot']}\n{extra}"); save(fig,f"ortho/ST001_{aid}_ortho.png")
    # exploded isometric
    g=geo[aid]
    if len(g)>1:
        r,u,_=basis("iso"); allp=np.array([c for f in faces for c in f])*1000; C=(allp.max(0)+allp.min(0))/2; span=np.ptp(allp,0).max()
        fig=plt.figure(figsize=(16,10)); ax=fig.add_axes([.01,.04,.68,.87]); lines=[]
        for n,(part,fs,mats,_) in enumerate(g,1):
            p=np.array([c for f in fs for c in f])*1000; c=(p.max(0)+p.min(0))/2
            vec=(c-C)*.85
            if np.linalg.norm(vec)<span*.02: vec=np.array([0,0,0.])
            moved=[[tuple(np.array(q)+vec/1000) for q in f] for f in fs]
            segs,_,_=hlr(moved,"iso",700); draw(ax,segs)
            o=np.array([(c+vec)@r,(c+vec)@u]); c0=np.array([c@r,c@u])
            ax.plot(*zip(c0,o),color="#5f7694",lw=.6,ls="--")
            ax.text(*o,str(n),color=BG,fontsize=8,weight="bold",ha="center",va="center",bbox=dict(boxstyle="circle,pad=.25",fc=AC,ec="none"),zorder=5)
            lines.append(f"{n:>2}. {part}")
        frame(ax); ax.margins(.05)
        comps=a["components"]; pl=[c["part"] for c in comps if c["status"]!="IN_BLOCKOUT"]
        fig.text(.71,.88,"\n".join(lines+(["","Planned (not modeled):"]+[" - "+x for x in pl] if pl else [])),va="top",fontsize=10)
        title(fig,f"{aid}  {a['asset_name']} — exploded view","Each group drawn separately and offset from the asset centre (no inter-group occlusion)"); save(fig,f"exploded/ST001_{aid}_exploded.png")
    # progress
    print(aid,flush=True)
# overview and category sheets
def grid(items,cols,rows,name,t,size):
    fig,axs=plt.subplots(rows,cols,figsize=size); fig.subplots_adjust(.02,.04,.98,.9,.08,.2)
    for ax in axs.flat: ax.axis("off")
    for ax,a in zip(axs.flat,items):
        draw(ax,iso[a["asset_id"]]); frame(ax); ax.margins(.05); d=a["dimensions_mm"]
        ax.set_title(f"{a['asset_id']} {a['asset_name']}\n{d['width_x']}×{d['depth_y']}×{d['height_z']}",fontsize=9,color=FG)
    title(fig,t,"Isometric, not to a common scale · label = W×D×H mm"); save(fig,name)
grid(assets,6,5,"ST001_Overview_30_Assets.png","ST001 — 30 asset overview",(18,15))
cats={}
for a in assets: cats.setdefault(a["asset_id"][0],[]).append(a)
for k,v in cats.items():
    grid(v,3,2,f"category/ST001_Category_{k}.png",f"{k} — {v[0]['category']}",(15,10))
    # dimension callout sheet
    rows=[[c["component_id"],c["part"],c["type"],"×".join(f"{x:g}" for x in c["bbox_mm"]) if c["bbox_mm"] else "planned"] for a in v for c in a["components"]]
    n=(len(rows)+1)//2; fig=plt.figure(figsize=(16,max(9,n*.24+2)))
    for i in range(2):
        ax=fig.add_axes([.02+i*.49,.04,.47,.87]); ax.axis("off")
        tb=ax.table(cellText=rows[i*n:(i+1)*n],colLabels=["ID","Component","Type","Envelope X×Y×Z mm"],loc="upper center",colWidths=[.12,.34,.24,.3],cellLoc="left")
        tb.auto_set_font_size(False); tb.set_fontsize(8.5); tb.scale(1,1.15)
        for (r,_),cell in tb.get_celld().items(): cell.set_facecolor("#1a2b45" if r==0 else BG); cell.set_edgecolor("#3a4d6b"); cell.get_text().set_color(AC if r==0 else FG)
    title(fig,f"{k} — component dimension callouts",f"{v[0]['category']} · envelope of each component group, PROPOSED"); save(fig,f"dimensions/ST001_Dimensions_{k}.png")
# modular pipe/valve blueprint: the tested chain, placed with the sockets
A={a["asset_id"]:a for a in assets}
def mat(aid,port):
    s=next(s for s in A[aid]["sockets"] if s["port"]==port); x=np.array(s["x_outward"],float); z=np.array(s["z_up_ref"],float)
    M=np.eye(4); M[:3,:3]=np.column_stack([x,np.cross(z,x),z]); M[:3,3]=np.array(s["position_mm"])/1000; return M
nodes={"C01":("C01",np.eye(4))}; flip=np.diag([-1.,-1,1,1])
for pk,pp,ck,aid,cp in (("C01","P2","D01","D01","P1"),("D01","P2","C03","C03","P1"),("C03","P3","D03","D03","INLET"),("C03","P2","D02","D02","P1"),("D02","P2","D05","D05","P1"),("D05","P2","C05","C05","P1"),("C05","P2","C04","C04","P1"),("C05","P3","C02","C02","P1"),("C02","P2","C01b","C01","P1"),("C01","GAUGE","D04","D04","STEM")):
    pa,T=nodes[pk]; nodes[ck]=(aid,T@mat(pa,pp)@flip@np.linalg.inv(mat(aid,cp)))
def place(f,T): return [tuple((T@np.r_[c,1])[:3]) for c in f]
faces=[]; labels=[]
for k,(aid,T) in nodes.items():
    fs=[place(f,T) for g in geo[aid] if not(k=="C01" and g[0]=="GaugePlug") for f in g[1]]
    faces+=fs; p=np.array([c for f in fs for c in f])*1000; labels.append((aid,(p.max(0)+p.min(0))/2 - (np.array([220,0,0]) if k=="C01" else 0)))
fig,axs=plt.subplots(2,1,figsize=(18,12),height_ratios=[1.4,1]); fig.subplots_adjust(.02,.05,.98,.9)
for ax,v in zip(axs,("front","top")):
    r,u,_=basis(v); segs,lo,hi=hlr(faces,v,2800); draw(ax,segs); ax.set_title(v.upper(),color=FG)
    for n,(aid,c) in enumerate(labels): ax.text(c@r,hi[1]+80+(n%2)*110,aid,color=AC,ha="center",fontsize=10); ax.plot([c@r,c@r],[c@u,hi[1]+60+(n%2)*110],color=AC,lw=.3,ls=":")
    dim(ax,lo,(hi[0],lo[1]),(0,-150),f"{hi[0]-lo[0]:.0f} overall (test layout)"); frame(ax)
title(fig,"Modular pipe / valve assembly — tested socket chain","DN100 main, C04 → DN80 · C01 1000, valves/meter/reducer 250 face-to-face, elbow/tee/cross 250 centre-to-face (CUSTOM) · gauge plug removed under D04 · no gaskets")
save(fig,"ST001_Modular_Pipe_Valve_Blueprint.png",140)
# pivot and socket diagram
show=["C01","C03","C05","C04","D03","D04","E02","A01","B02"]
fig,axs=plt.subplots(3,3,figsize=(16,12)); fig.subplots_adjust(.02,.04,.98,.9)
for ax,aid in zip(axs.flat,show):
    r,u,_=basis("iso"); draw(ax,iso[aid],color="#7f93ad"); L=max(A[aid]["dimensions_mm"].values())*.2
    ax.plot(0,0,"o",color="#ff5252",ms=8,zorder=5)
    for s in A[aid]["sockets"]:
        p=np.array(s["position_mm"]); q=p+np.array(s["x_outward"])*L
        P=(p@r,p@u); ax.annotate("",(q@r,q@u),P,arrowprops=dict(arrowstyle="->",color=AC,lw=1.6)); ax.text(q@r,q@u,s["port"],color=AC,fontsize=8)
    frame(ax); ax.margins(.15); ax.set_title(f"{aid} {A[aid]['asset_name']}",color=FG,fontsize=10)
title(fig,"Pivot and socket diagram","Red dot = root origin · yellow arrow = socket +X (outward) · mating: coincident, opposed, roll n×45°, same standard")
save(fig,"ST001_Pivot_Socket_Diagram.png")
