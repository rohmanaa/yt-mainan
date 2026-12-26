"""Annotate blueprint renders (run after blueprint_renders.py)."""
import os, json, csv, collections
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J=lambda f: json.load(open(os.path.join(ROOT,"docs",f)))
M=J("component_manifest.json"); ID={r["object_name"]:r["id"] for r in M}; D=J("checks.json")["dimensions_m"]
PO=J("projection_ortho.json"); EX=J("projection_exploded.json")
BG=(14,24,42,255); CY=(70,220,255); AM=(255,170,50); WH=(225,235,250); GR=(34,52,80)
F=lambda s,b=False: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf",s)
def base(img):
    w,h=img.size; c=Image.new("RGBA",(w,h),BG); d=ImageDraw.Draw(c)
    for x in range(0,w,50): d.line([(x,0),(x,h)],fill=(21,34,56))
    for y in range(0,h,50): d.line([(0,y),(w,y)],fill=(21,34,56))
    return Image.alpha_composite(c,img)
def dim(d,a,b,label,off,vertical=False):
    if vertical:
        x=off; p,q=(x,a[1]),(x,b[1]); ext=[(a,p),(b,q)]
    else:
        y=off; p,q=(a[0],y),(b[0],y); ext=[(a,p),(b,q)]
    for s,e in ext: d.line([tuple(s),e],fill=(150,110,50),width=1)
    d.line([p,q],fill=AM,width=2)
    for t,o in ((p,q),(q,p)):
        vx,vy=o[0]-t[0],o[1]-t[1]; L=max((vx*vx+vy*vy)**.5,1); ux,uy=vx/L,vy/L
        d.polygon([t,(t[0]+ux*12-uy*5,t[1]+uy*12+ux*5),(t[0]+ux*12+uy*5,t[1]+uy*12-ux*5)],fill=AM)
    mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2; f=F(18,True); w=d.textlength(label,font=f)
    d.rectangle([mx-w/2-5,my-13,mx+w/2+5,my+13],fill=BG); d.text((mx-w/2,my-11),label,font=f,fill=AM)
def centerline(d,a,b):
    n=60
    for i in range(0,n,2):
        d.line([(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n),(a[0]+(b[0]-a[0])*(i+1)/n,a[1]+(b[1]-a[1])*(i+1)/n)],fill=(110,140,190),width=1)
def callouts(d,anchors,names,W,H,left_x,right_x,y0=110,y1=None,short=False):
    y1=y1 or H-110
    items=[(anchors[n],n) for n in names if n in anchors]
    xs=sorted(a[0][0] for a in items); mid=xs[len(xs)//2] if xs else W/2
    items.sort(key=lambda t:t[0][0]); half=len(items)//2
    for col,x,right in ((items[:half],left_x,False),(items[half:],right_x,True)):
        col.sort(key=lambda t:t[0][1])
        step=(y1-y0)/max(len(col),1)
        for i,(a,n) in enumerate(col):
            y=y0+step*(i+.5); f=F(15,True); t=ID[n]+("" if short else "  "+n.replace("_"," ")); w=d.textlength(t,font=f)+14
            bx=x-w if right else x; end=(bx if right else bx+w, y)
            d.line([tuple(a),end],fill=(90,160,210),width=1); d.ellipse([a[0]-3,a[1]-3,a[0]+3,a[1]+3],fill=CY)
            d.rectangle([bx,y-12,bx+w,y+12],fill=BG,outline=AM); d.text((bx+7,y-9),t,font=f,fill=WH)
def title(d,w,t,sub):
    d.rectangle([0,0,w,62],fill=(9,16,30)); d.text((22,8),"SHADOW PROTOCOL  |  "+t,font=F(24,True),fill=WH); d.text((22,40),sub,font=F(14),fill=CY)
def scalebar(d,x,y,px):
    for i in range(5): d.rectangle([x+i*px,y,x+(i+1)*px,y+8],fill=WH if i%2==0 else GR,outline=WH)
    d.text((x,y+12),"0",font=F(13),fill=WH); d.text((x+5*px-14,y+12),"5 m",font=F(13),fill=WH)
CALL={"Front":["Windshield_L","Nose_Assembly","Rotor_Blade_1","Wheel_Main_L_2_Tyre","Wheel_Nose_R_Tyre","Gear_Sponson_R","Rotor_Hub_Cap","Light_Nose_Cyan_R"],
"Rear":["Tail_Fin","Fan_Duct","Stabilizer_L","Stabilizer_R","Wheel_Main_R_2_Tyre","Rotor_Blade_2","Rotor_Mast","Light_Duct_Amber_L"],
"Left":["Nose_Assembly","Windshield_L","Side_Glass_L","Engine_Housing","Intake_Side_Frame_L","Tail_Boom","Fan_Duct","Tail_Fin","Wheel_Nose_L_Tyre","Main_Strut_Lower_L","Gear_Sponson_L","Armor_Door_Upper_L"],
"Right":["Nose_Assembly","Windshield_R","Side_Glass_R","Engine_TopCover","Intake_Upper_R","Tail_Boom","Fan_Hub","Stabilizer_Endplate_R","Wheel_Main_R_2_Tyre","Nose_Strut_Upper","Armor_Aft_Shoulder_R","Armor_Nose_Cheek_R"],
"Top":["Nose_Assembly","Windshield_L","Rotor_Hub_Cap","Rotor_Blade_1","Rotor_Blade_4","Engine_TopCover","Stabilizer_L","Fan_Duct","Tail_Boom","Side_Glass_R"],
"Bottom":["Fuselage_Body","Nose_Assembly","Armor_Keel_Carbon_L","Wheel_Nose_L_Tyre","Wheel_Main_L_1_Tyre","Wheel_Main_R_1_Tyre","Tail_Ventral_Skeg","Stabilizer_R"],
"ThreeQuarter":["Nose_Assembly","Windshield_L","Rotor_Hub_Cap","Engine_Housing","Intake_Side_Frame_L","Gear_Sponson_L","Tail_Boom","Fan_Duct","Tail_Fin","Wheel_Main_L_2_Tyre"]}
def view(n,calls=True,dims=True):
    v=PO[n]; P=v["P"]; im=base(Image.open(os.path.join(ROOT,"renders",f"BP_{n}.png")).convert("RGBA")); H=im.size[1]; d=ImageDraw.Draw(im)
    m=lambda k:f"{D[k]:.2f} m"
    if n in("Left","Right"):
        centerline(d,(P["hub"][0],80),(P["hub"][0],830))
        if dims:
            dim(d,P["tip"],P["tail"],"OVERALL "+m("overall_length_blade_forward")+" *",800)
            dim(d,P["nose"],P["tail"],"FUSELAGE "+m("fuselage_length"),750)
            dim(d,(P["nose"][0],P["ground"][1]),(P["nose"][0],P["top"][1]),m("height_ground_to_top"),P["nose"][0]+(70 if n=="Right" else -70),True)
    elif n in("Front","Rear"):
        centerline(d,(800,80),(800,830))
        if dims:
            dim(d,P["rl"],P["rr"],"ROTOR Ø "+m("rotor_diameter"),P["rl"][1]-70)
            dim(d,P["bwl"],P["bwr"],"BODY "+m("body_width"),750); dim(d,P["gl"],P["gr"],"GEAR "+m("gear_track_outer"),800)
            dim(d,(800,P["ground"][1]),(800,P["top"][1]),m("height_ground_to_top"),1360,True)
    elif n in("Top","Bottom"):
        centerline(d,P["cl"],P["cl2"])
        if dims:
            dim(d,P["nose"],P["tail"],"FUSELAGE "+m("fuselage_length"),1010)
    if calls: callouts(d,v["anchors"],CALL[n],1600,H,20,1580,y0=90,y1=700 if n in("Left","Right","Front","Rear") else (950 if n in("Top","Bottom") else 790))
    title(d,1600,f"ORTHOGRAPHIC — {n.upper()}","Generated from Blender geometry | metres | equal scale all views ("+f"{v['px_per_m']:.1f} px/m)"+(" | * one blade pointing forward (model pose is 45°)" if n in("Left","Right") else ""))
    if n!="ThreeQuarter": scalebar(d,30,H-50,v["px_per_m"])
    im.convert("RGB").save(os.path.join(ROOT,"sheets",f"SP_02_Ortho_{n}.png")); return im
V={n:view(n) for n in CALL}
S=Image.new("RGB",(3200,3800),BG[:3])
for i,n in enumerate(["Front","Rear","Left","Right","Top","Bottom","ThreeQuarter"]): S.paste(V[n].convert("RGB"),((i%2)*1600,(0,900,1800,2900)[i//2]))
d=ImageDraw.Draw(S)
for i,t in enumerate(["TECHNICAL BLUEPRINT — STAGE 02","Units: metres | Orthographic cameras","Component IDs: docs/component_manifest.csv","Design unchanged from Stage 1"]):
    d.text((1700,3100+i*60),t,font=F(36 if i==0 else 28,i==0),fill=WH)
S.save(os.path.join(ROOT,"sheets","SP_02_Technical_Blueprint.png"))
# dimension sheet
S=Image.new("RGB",(3200,2000),BG[:3])
for i,n in enumerate(["Left","Front","Top"]): S.paste(view(n,calls=False).convert("RGB"),((i%2)*1600,(i//2)*900))
for n in CALL: pass
d=ImageDraw.Draw(S); d.text((1660,930),"DIMENSIONS MEASURED IN BLENDER (m)",font=F(28,True),fill=WH)
for i,(k,v) in enumerate(D.items()):
    x=1660+(i//11)*760; y=1000+(i%11)*66
    d.text((x,y),k.replace("_"," "),font=F(22),fill=WH); d.text((x+560,y),f"{v:.2f}",font=F(22,True),fill=AM); d.line([(x,y+36),(x+640,y+36)],fill=GR)
S.save(os.path.join(ROOT,"sheets","SP_02_Dimension_Sheet.png")); [view(n) for n in ("Left","Front","Top")]
# exploded
im=base(Image.open(os.path.join(ROOT,"renders","SP_02_Exploded_raw.png")).convert("RGBA")); d=ImageDraw.Draw(im)
callouts(d,EX["anchors"],["Fuselage_Body","Nose_Assembly","Windshield_L","Side_Glass_L","Armor_Door_Upper_L","Armor_Keel_Carbon_R","Rotor_Hub_Cap","Rotor_Blade_1","Blade_Grip_2","Engine_Housing","Engine_TopCover",
 "Intake_Side_Frame_L","Tail_Boom","Fan_Duct","Fan_Blade_01","Tail_Fin","Gear_Sponson_L","Wheel_Main_L_2_Tyre","Wheel_Nose_L_Tyre","Light_Nose_Cyan_L","Light_Sponson_R","Pitch_Link_1"],2000,1300,20,1980,y0=90,y1=1280)
title(d,2000,"EXPLODED ASSEMBLY","Actual Blender geometry, translated along installation direction (no rotation, no rescale)")
im.convert("RGB").save(os.path.join(ROOT,"sheets","SP_02_Exploded_Assembly.png"))
# hierarchy
T=collections.defaultdict(list)
for r in M:
    if r["assembly"]!="PLANNED": T[r["parent"]].append(r["object_name"])
piv=[("PIVOT_Body","SP_ROOT"),("PIVOT_Cockpit","SP_ROOT"),("PIVOT_Main_Rotor","SP_ROOT"),("PIVOT_Tail","SP_ROOT"),("PIVOT_Tail_Fan","PIVOT_Tail"),("PIVOT_Gear_Nose","SP_ROOT"),("PIVOT_Gear_Main_L","SP_ROOT"),("PIVOT_Gear_Main_R","SP_ROOT")]
S=Image.new("RGB",(1600,1060),BG[:3]); d=ImageDraw.Draw(S); title(d,1600,"OBJECT HIERARCHY","Parent-child pivots; full object list in docs/OBJECT_HIERARCHY.md")
d.rectangle([680,90,920,140],outline=AM,width=2); d.text((755,103),"SP_ROOT",font=F(20,True),fill=WH)
top=[p for p,q in piv if q=="SP_ROOT"]
for i,p in enumerate(top):
    x=20+i*225; y=240
    d.line([(800,140),(800,190),(x+105,190),(x+105,y)],fill=CY,width=2)
    def box(p,x,y):
        d.rectangle([x,y,x+210,y+56],outline=CY,width=2); d.text((x+8,y+8),p.replace("PIVOT_",""),font=F(17,True),fill=WH); d.text((x+8,y+32),f"{len(T[p])} objects",font=F(14),fill=AM)
        for j,n in enumerate(T[p][:14]): d.text((x+6,y+68+j*20),n[:26],font=F(12),fill=(180,200,230))
        if len(T[p])>14: d.text((x+6,y+68+14*20),f"+{len(T[p])-14} more",font=F(12),fill=AM)
    box(p,x,y)
    if p=="PIVOT_Tail": d.line([(x+105,610),(x+105,660)],fill=CY,width=2); box("PIVOT_Tail_Fan",x,660)
S.save(os.path.join(ROOT,"sheets","SP_02_Object_Hierarchy.png"))
with open(os.path.join(ROOT,"docs","OBJECT_HIERARCHY.md"),"w") as f:
    f.write("# Object Hierarchy\n\n```mermaid\nflowchart TD\n"+"".join(f"  {q} --> {p}\n" for p,q in piv)+"```\n")
    for p,_ in piv: f.write(f"\n## {p} ({len(T[p])})\n"+"".join(f"- {ID[n]} {n}\n" for n in T[p]))
# material sheet
use=collections.defaultdict(list)
for r in M:
    if r["assembly"]!="PLANNED": use[r["material"]].append(r["id"]+" "+r["object_name"])
with open(os.path.join(ROOT,"docs","MATERIAL_ASSIGNMENT.md"),"w") as f:
    f.write("# Material Assignment Sheet\nDefinisi nilai: ../../01-master-design/docs/MATERIAL_REFERENCE.md\n")
    for k,v in sorted(use.items()): f.write(f"\n## {k} ({len(v)} objek)\n{', '.join(v)}\n")
