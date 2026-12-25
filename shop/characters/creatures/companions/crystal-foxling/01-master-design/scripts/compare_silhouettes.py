import sys,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy import ndimage as nd
OUT=sys.argv[1]; SIL=OUT+'/silhouettes'
im=np.array(Image.open(sys.argv[2]).convert('RGB')).astype(float)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
def ref(box):
    x0,y0,x1,y1=box; a=Image.fromarray(im[y0:y1,x0:x1].astype(np.uint8)).resize(((x1-x0)*4,(y1-y0)*4),Image.LANCZOS); a=np.array(a).astype(float)
    bg=np.median(np.concatenate([a[:,:12],a[:,-12:]],1).reshape(-1,3),0)
    m=np.linalg.norm(a-bg,axis=2)>62
    m=nd.binary_fill_holes(nd.binary_closing(nd.binary_opening(m,iterations=2),iterations=3))
    l,n=nd.label(m); m=l==1+np.argmax(nd.sum(m,l,range(1,n+1)))
    ys,xs=np.where(m); return m[ys.min():ys.max()+1,xs.min():xs.max()+1]
def model(p):
    m=np.array(Image.open(p))[:,:,3]>128; ys,xs=np.where(m); return m[ys.min():ys.max()+1,xs.min():xs.max()+1]
def canvas(m,dx=0,W=800,H=640):
    c=np.zeros((H,W),bool); h,w=m.shape; x=(W-w)//2+dx; c[H-20-h:H-20,x:x+w]=m; return c
res={}; tiles=[]
for view,box in (('front',(515,42,648,232)),('side',(660,42,848,232))):
    r=ref(box); m=model(f'{SIL}/model_{view}.png'); s=600/r.shape[0]
    rs=lambda a,f: np.array(Image.fromarray(a.astype(np.uint8)*255).resize((round(a.shape[1]*f),round(a.shape[0]*f))))>127
    r=rs(r,s); m=rs(m,600/m.shape[0]); R_=canvas(r)
    best=max(((R_&canvas(m,d)).sum()/(R_|canvas(m,d)).sum(),d) for d in range(-60,61,2)); M_=canvas(m,best[1]); res[view]=round(float(best[0]),3)
    for label,a in ((f'{view}: referensi',R_),(f'{view}: model',M_),(f'{view}: overlay IoU {res[view]:.2f}',None)):
        t=np.full((640,800,3),245,np.uint8)
        if a is None: t[R_&M_]=(70,70,80); t[R_&~M_]=(230,90,70); t[M_&~R_]=(50,120,230)
        else: t[a]=(25,25,35)
        t=Image.fromarray(t); ImageDraw.Draw(t).text((14,8),label,fill=(0,0,0),font=font); tiles.append(t)
S=Image.new('RGB',(2400,1310),'white')
for i,t in enumerate(tiles): S.paste(t,((i%3)*800,(i//3)*640))
ImageDraw.Draw(S).text((14,1283),'Merah = hanya di referensi, biru = hanya di model, abu gelap = keduanya',fill=(0,0,0),font=font)
S.save(SIL+'/comparison_reference_vs_model.png')
E=Image.new('RGB',(2400,1600),(245,245,245)); d=ImageDraw.Draw(E)
for i,k in enumerate(('A_measured','B_chibi','C_slender')):
    for j,v in enumerate(('front','side')):
        t=Image.open(f'{SIL}/var_{k}_{v}.png'); b=Image.new('RGB',t.size,(245,245,245)); b.paste((25,25,35),(0,0),t.split()[3]); E.paste(b,(i*800,j*800))
    d.text((i*800+20,14),k,fill=(0,0,0),font=font)
E.save(SIL+'/exploration_variants.png')
import glob,os
for f in glob.glob(SIL+'/var_*.png')+glob.glob(SIL+'/model_*.png'): os.remove(f)
json.dump(res,open(OUT+'/docs/silhouette_iou.json','w'),indent=2); print(res)
