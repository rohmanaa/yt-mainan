"""python render.py Front Rear Left Right Top Bottom Hero Exploded"""
import bpy, os, sys
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Blockout.blend"))
sc=bpy.context.scene; parts=[o for o in bpy.data.collections["SHADOW_PROTOCOL"].all_objects if o.type=='MESH' and not o.name.startswith("REF")]
sc.render.film_transparent=True
CL={"NoseVolume":((3.8,-3.2,2.4),(0,.8,1.2)),"CockpitFit":((6.5,-3.5,4.6),(0,2.6,1.9)),"RotorHubPivot":((3.4,.4,4.3),(0,4,3.0)),"TailFanDuct":((5.0,9.6,2.6),(0,11.9,2.0)),"GearMount":((6.4,3.2,1.0),(1.3,5.9,.8))}
for v in sys.argv[1:]:
    if v.startswith("Close_"):
        l,t=CL[v[6:]]; c=bpy.data.cameras.new(v); c.lens=70; o=bpy.data.objects.new(v,c); sc.collection.objects.link(o); o.location=l
        o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.resolution_x,sc.render.resolution_y=900,700; sc.cycles.samples=16
        p=os.path.join(ROOT,"renders",f"SP_03_{v}.png"); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
        from PIL import Image
        im=Image.open(p).convert("RGBA"); Image.alpha_composite(Image.new("RGBA",im.size,(38,44,56,255)),im).convert("RGB").save(p); continue
    sc.render.resolution_x,sc.render.resolution_y=(1600,900); sc.cycles.samples=16
    if v in("Top","Bottom"): sc.render.resolution_y=1100
    if v=="Exploded":
        bpy.context.view_layer.update(); base={o:o.matrix_world.copy() for o in parts}
        for o in parts:
            k=o.users_collection[0].name[:2]; n=o.name; s=1 if ("_L_" in n or n.endswith("_L")) else -1 if ("_R_" in n or n.endswith("_R")) else 0
            d=Vector({"02":(.9*s,-.5,2.0),"03":(2.4*s,0,0),"04":(0,0,3.6),"05":(0,2.4,0),"06":(0,4.8,0),"07":(0,0,-2.0),"08":(0,1.0,1.8)}.get(k,(0,0,0)))
            if n=="Nose_Assembly": d=Vector((0,-2,0))
            if n=="Lower_Fuselage": d=Vector((0,0,-.9))
            if n.startswith("Air_Intake"): d=Vector((3.8*s,0,0))
            if n=="Rotor_Fairing": d=Vector((0,0,2.4))
            M=base[o].copy(); M.translation+=d; o.matrix_world=M; bpy.context.view_layer.update()
        c=bpy.data.objects["CAM_Hero"]; c.location=(34,-24,20); c.rotation_euler=(Vector((0,6,1.6))-c.location).to_track_quat('-Z','Y').to_euler(); c.data.lens=70
        sc.render.resolution_x,sc.render.resolution_y=(1800,1200)
    if v=="Hero":
        from mathutils import Matrix
        T=Matrix.Translation((0,4,0)); M=T@Matrix.Rotation(-0.576,4,'Z')@T.inverted()
        for o in bpy.data.collections["04_Main_Rotor"].objects:
            if o.name!="Rotor_Fairing": o.matrix_world=M@o.matrix_world
        bpy.data.objects["CAM_Hero"].data.lens=62
    sc.camera=bpy.data.objects["CAM_Hero" if v in("Hero","Exploded") else "CAM_"+v]
    p=os.path.join(ROOT,"renders",f"SP_03_{v}.png"); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    from PIL import Image
    im=Image.open(p).convert("RGBA")
    if v in("Left","Front","Top"): im.getchannel("A").save(f"/tmp/mask_{v}.png")
    Image.alpha_composite(Image.new("RGBA",im.size,(38,44,56,255)),im).convert("RGB").save(p)
