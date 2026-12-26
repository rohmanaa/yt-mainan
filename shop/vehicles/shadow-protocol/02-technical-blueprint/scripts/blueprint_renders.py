"""python blueprint_renders.py ortho|exploded|closeups  -> renders/ + projection data"""
import bpy, os, sys, json, math
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Blueprint.blend"))
sc=bpy.context.scene; mode=sys.argv[1]; O=bpy.data.objects
top=bpy.data.collections["SHADOW_PROTOCOL"]
parts=[o for c in top.children for o in c.objects if o.type in('MESH','CURVE')]
O["Studio_Floor"].hide_render=True; sc.render.film_transparent=True
def cam(loc,tgt,scale):
    c=bpy.data.cameras.new("bp"); c.type='ORTHO'; c.ortho_scale=scale; o=bpy.data.objects.new("bp",c); sc.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; return o
def pr(p):
    v=world_to_camera_view(sc,sc.camera,Vector(p)); return [v.x*sc.render.resolution_x,(1-v.y)*sc.render.resolution_y]
def render(name,samples):
    sc.cycles.samples=samples; sc.render.filepath=os.path.join(ROOT,"renders",name+".png"); bpy.ops.render.render(write_still=True)
def blueprint_look():
    m=bpy.data.materials.new("TMP_bp"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=.5
    ramp=nt.nodes.new("ShaderNodeValToRGB"); e=ramp.color_ramp.elements; e[0].color=(.022,.055,.12,1); e[1].color=(.09,.19,.34,1)
    em=nt.nodes.new("ShaderNodeEmission"); out=nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(lw.outputs["Facing"],ramp.inputs[0]); nt.links.new(ramp.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],out.inputs[0])
    for o in parts: o.data.materials.clear(); o.data.materials.append(m)
    sc.view_settings.view_transform='Standard'
    sc.render.use_freestyle=True; sc.render.line_thickness=1.0
    fs=bpy.context.view_layer.freestyle_settings; fs.crease_angle=math.radians(150)
    ls=fs.linesets[0] if fs.linesets else fs.linesets.new("L")
    if not ls.linestyle: ls.linestyle=bpy.data.linestyles.new("S")
    ls.select_silhouette=ls.select_border=ls.select_crease=True; ls.linestyle.color=(.62,.82,1.0)
data={}
W,H,SCALE=1600,900,19.0
VIEWS={"Front":((0,-40,1.7),(0,5,1.7)),"Rear":((0,50,1.7),(0,5,1.7)),"Left":((40,5,1.7),(0,5,1.7)),"Right":((-40,5,1.7),(0,5,1.7)),
"Top":((0,5,50),(0,5,0)),"Bottom":((0,5,-50),(0,5,0)),"ThreeQuarter":((30,-22,22),(0,5,1.7))}
def anchors(): 
    bpy.context.view_layer.update()
    out={}
    for o in parts:
        pts=[o.matrix_world@Vector(c) for c in o.bound_box]; out[o.name]=pr(sum(pts,Vector())/8)
    return out
if mode=="ortho":
    sc.render.resolution_x,sc.render.resolution_y=W,H; blueprint_look()
    for n,(l,t) in VIEWS.items():
        if len(sys.argv)>2 and n not in sys.argv[2:]: continue
        sc.render.resolution_y=1100 if n in("Top","Bottom") else H
        c=cam(l,t,SCALE)
        if n=="Top": c.rotation_euler=(0,0,math.pi/2)
        if n=="Bottom": c.rotation_euler=(math.pi,0,math.pi/2)
        bpy.context.view_layer.update()
        data[n]={"px_per_m":W/SCALE,"anchors":anchors(),"origin":pr((0,0,0))}
        P={}
        for k,p in dict(nose=(0,0,0),tail=(0,12.967,0),tip=(0,-3,3.22),ground=(0,0,0),top=(0,0,3.4),hub=(0,4,3.22),
             bwl=(-1.6,5.5,0),bwr=(1.6,5.5,0),gl=(-1.93,6,0),gr=(1.93,6,0),rl=(-7,4,3.22),rr=(7,4,3.22),rf=(0,-3,3.22),rb=(0,11,3.22),cl=(0,0,1.7),cl2=(0,13,1.7)).items(): P[k]=pr(p)
        data[n]["P"]=P
        render("BP_"+n,6)
elif mode=="exploded":
    sc.render.resolution_x,sc.render.resolution_y=2000,1300; sc.view_settings.view_transform='AgX'
    off={"01_":(0,0,0),"02_":(0,-.4,2.0),"04_":(0,0,3.6),"05_":(0,2.4,0),"06_":(0,4.8,.0),"07_":(0,0,-2.0),"08_":(0,1.0,1.7),"09_":(0,0,0),"10_":(0,0,0),"11_":(0,0,0)}
    bpy.context.view_layer.update(); base={o:o.matrix_world.copy() for o in parts}
    for o in sorted(parts,key=lambda o:bool(o.parent and o.parent.type=='MESH')):
        k=o.users_collection[0].name[:3]; n=o.name; s=1 if ("_L_" in n or n.endswith("_L")) else -1 if ("_R_" in n or n.endswith("_R")) else 0
        d=Vector(off.get(k,(0,0,0)))
        if k in("03_","09_","10_"): d=Vector(((2.4 if k=="03_" else 3.6 if k=="09_" else 4.6)*s,0,0))
        if k=="02_": d.x=.9*s
        if k=="11_": d=Vector((0,0,3.6)) if n.startswith(("Pitch","Rotor")) else Vector((3.0*s,0,0))
        if n=="Nose_Assembly": d=Vector((0,-2.0,0))
        M=base[o].copy(); M.translation+=d
        if not (o.parent and o.parent.type=='MESH'): o.matrix_world=M
        bpy.context.view_layer.update()
    for l in ("SP_Key","SP_Top","SP_Side","SP_Fill"): O[l].data.energy*=1.5
    cam((34,-24,20),(0,6,1.8),23); bpy.context.view_layer.update()
    data={"anchors":anchors()}; render("SP_02_Exploded_raw",20)
else:
    sc.render.resolution_x,sc.render.resolution_y=900,600; sc.render.film_transparent=False; O["Studio_Floor"].hide_render=False
    for n,l,t,lens in [v for v in (("RotorHub",(3.2,.6,4.6),(0,4,3.1),70),("Cockpit",(6,-4,4.2),(0,2.4,1.7),70),("TailFan",(4.6,8.6,2.8),(0,11.9,2.0),70),
      ("MainGear",(6.5,2.8,1.1),(1.3,5.8,.8),70),("Intake",(6.5,2.0,3.2),(1.0,5.2,2.1),70),("NoseGear",(3.8,-1.2,.9),(0,1.9,.6),70)) if len(sys.argv)<3 or v[0] in sys.argv[2:]]:
        c=bpy.data.cameras.new(n); c.lens=lens; o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.location=l
        o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; render("SP_02_Close_"+n,20)
if mode=="ortho" and len(sys.argv)>2: data={**json.load(open(os.path.join(ROOT,"docs","projection_ortho.json"))),**data}
if data: json.dump(data,open(os.path.join(ROOT,"docs",f"projection_{mode}.json"),"w"))
