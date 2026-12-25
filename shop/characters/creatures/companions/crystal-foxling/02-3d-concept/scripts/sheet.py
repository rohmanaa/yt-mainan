import sys
from PIL import Image, ImageDraw, ImageFont
def sheet(out,rows,cell=420):
    f=ImageFont.load_default(size=20)
    im=Image.new('RGB',(cell*max(len(r) for r in rows),cell*len(rows)),(24,34,52)); d=ImageDraw.Draw(im)
    for y,r in enumerate(rows):
        for x,(path,label) in enumerate(r):
            a=Image.open(path).convert('RGBA').resize((cell,cell)); im.paste(a,(x*cell,y*cell),a); d.text((x*cell+10,y*cell+8),label,fill='white',font=f)
    im.save(out)
