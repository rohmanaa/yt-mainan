import sys,glob,os,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(__file__)); from sheet import sheet
d,ex=sys.argv[1],sys.argv[2]
sheet(f'{d}/renders/CF2_turnaround_sheet.png',[[(f'{d}/renders/CF2_view_{v}.png',v) for v in r] for r in (['Front','Side','Back'],['Top','34','34Back'])],600)
for k in ('head','horn','ear','tail','paw'):
    sheet(f'{d}/exploration/CF2_explore_{k}.png',[[(f'{ex}/{k}_{p}.png',f'{k} {p}'+('  (dipilih)' if p==dict(head='A',horn='B',ear='B',tail='A',paw='A')[k] else '')) for p in 'ABC']])
sheet(f'{d}/closeups/CF2_closeup_sheet.png',[[(f'{d}/closeups/CF2_close_{n}.png',n) for n in r] for r in (['face','horns','tail'],['paw','accessory'])],500)
s=f'{d}/silhouettes'; res={}
W=Image.new('RGB',(2400,1240),(244,244,244)); dr=ImageDraw.Draw(W); f=ImageFont.load_default(size=22)
for y,(tag,label) in enumerate((('s1','Stage 1'),('s2','Stage 2'))):
    for x,v in enumerate(['Front','Side','Back','34']):
        a=np.array(Image.open(f'{s}/_{tag}_{v}.png'))[:,:,3]>128
        W.paste((22,24,32),(x*600,y*620),Image.fromarray((a*255).astype(np.uint8))); dr.text((x*600+12,y*620+10),f'{label} - {v}',fill=(0,0,0),font=f)
        if v in('Front','Back') and tag=='s2':
            b=a[:,::-1]; res[v+'_simetri_IoU']=round(float((a&b).sum()/(a|b).sum()),3)
W.save(f'{s}/CF2_silhouette_comparison.png')
for p in glob.glob(f'{s}/_s*.png'): os.remove(p)
json.dump(res,open(f'{d}/docs/silhouette_metrics.json','w'),indent=2); print(res)
