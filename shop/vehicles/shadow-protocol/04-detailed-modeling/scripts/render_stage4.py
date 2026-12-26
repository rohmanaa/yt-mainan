"""python render_stage4.py <view> [...]  |  Views: Hero Front Rear Left Right Top Bottom Close_* Exploded Wire_Hero Wire_Left"""
import bpy, os, sys, math
from mathutils import Vector, Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CL={"Cockpit":((5.2,-1.6,4.3),(0,2.45,1.75),70),"RotorHub":((2.7,1.0,4.5),(0,4,3.1),70),"TailFan":((5.8,9.0,2.6),(0,11.83,1.95),70),
    "LandingGear":((5.6,3.4,1.1),(1.35,5.9,.7),70),"ArmorVent":((7.4,3.0,3.3),(.9,5.0,1.9),72)}
def one(v):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Stage04R_Export.blend"))
    sc=bpy.context.scene; D=bpy.data
    parts=[o for o in D.collections["SHADOW_PROTOCOL"].all_objects if o.type=='MESH' and not o.name.startswith("REF")]
    for o in list(D.objects):
        if o.type=='LIGHT': D.objects.remove(o)
    bg=sc.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value=(.16,.18,.23,1); bg.inputs["Strength"].default_value=1.0
    for l,e,s,col in (((10,-6,9),1700,5,(1,.98,.95)),((-11,2,6),900,7,(.7,.8,1)),((-4,16,7),1500,4,(.6,.75,1)),((2,5,11),900,9,(1,1,1)),((13,9,3),600,6,(1,1,1)),((5,3,-7),250,6,(1,1,1))):
        li=D.lights.new("L",'AREA'); li.energy=e; li.size=s; li.color=col; o=D.objects.new("L",li); sc.collection.objects.link(o); o.location=l
        o.rotation_euler=(Vector((0,5,1.7))-Vector(l)).to_track_quat('-Z','Y').to_euler()
    cl=D.lights.new("cab",'AREA'); cl.energy=18; cl.size=.6; cl.color=(.75,.88,1); co=D.objects.new("cab",cl); sc.collection.objects.link(co); co.location=(0,2.55,2.22)
    if v in("Hero","Close_LandingGear"):
        bpy.ops.mesh.primitive_plane_add(size=600,location=(0,5,-.004)); f=D.materials.new("floor"); f.use_nodes=True; b=f.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value=(.012,.015,.021,1); b.inputs["Roughness"].default_value=.28; bpy.context.object.data.materials.append(f)
    sc.render.film_transparent=v not in("Hero","Close_LandingGear"); sc.cycles.samples=24; sc.cycles.use_denoising=True
    ortho=v in("Front","Rear","Left","Right","Top","Bottom")
    def camera(l,t,lens):
        c=D.cameras.new("c"); c.lens=lens; o=D.objects.new("c",c); sc.collection.objects.link(o); o.location=l
        o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    res=(1600,900)
    if v in("Hero","Wire_Hero"):
        T=Matrix.Translation((0,4,0)); M=T@Matrix.Rotation(-0.576,4,'Z')@T.inverted()
        for o in D.collections["04_Main_Rotor"].objects:
            if o.name!="Rotor_Fairing": o.matrix_world=M@o.matrix_world
        camera((20,-12,7),(0,4.6,1.6),72)
    elif ortho or v=="Wire_Left":
        sc.camera=D.objects["CAM_"+("Left" if v=="Wire_Left" else v)]
        if v in("Top","Bottom"): res=(1600,1100)
    elif v.startswith("Close_"): camera(*CL[v[6:]]); res=(1100,800)
    else:
        res=(1800,1200); base={o:o.matrix_world.copy() for o in parts}
        for o in parts:
            h=o
            while h.get("host") and not h.name.startswith("Panel_"): h=D.objects[h["host"]]
            k=h.users_collection[0].name[:2]; n=h.name; s=1 if ("_L_" in n or n.endswith("_L")) else -1 if ("_R_" in n or n.endswith("_R")) else 0
            d=Vector({"02":(.9*s,-.5,2.0),"03":(2.4*s,0,0),"04":(0,0,3.6),"05":(0,2.4,0),"06":(0,4.8,0),"07":(0,0,-2.0),"08":(0,1.0,1.8)}.get(k,(0,0,0)))
            if n=="Nose_Assembly": d=Vector((0,-2,0))
            if n=="Lower_Fuselage": d=Vector((0,0,-.9))
            if n.startswith("Air_Intake"): d=Vector((3.8*s,0,0))
            if n=="Rotor_Fairing": d=Vector((0,0,2.4))
            M=base[o].copy(); M.translation+=d; o.matrix_world=M
        camera((34,-24,20),(0,6,1.6),70)
    if v=="Close_Cockpit":
        for o in D.collections["04_Main_Rotor"].objects:
            if o.name.startswith("Rotor_Blade"): o.hide_render=True
    sc.render.resolution_x,sc.render.resolution_y=res
    if v.startswith("Wire"):
        m=D.materials.new("W"); m.use_nodes=True; N=m.node_tree.nodes; N.remove(N["Principled BSDF"])
        w=N.new("ShaderNodeWireframe"); w.use_pixel_size=True; w.inputs["Size"].default_value=.9; mix=N.new("ShaderNodeMixShader")
        a=N.new("ShaderNodeEmission"); a.inputs["Color"].default_value=(.09,.11,.14,1); b=N.new("ShaderNodeEmission"); b.inputs["Color"].default_value=(.1,.75,1,1)
        L=m.node_tree.links; L.new(w.outputs[0],mix.inputs[0]); L.new(a.outputs[0],mix.inputs[1]); L.new(b.outputs[0],mix.inputs[2]); L.new(mix.outputs[0],N["Material Output"].inputs[0])
        bpy.context.view_layer.material_override=m; sc.cycles.samples=8; sc.view_settings.view_transform='Standard'
    p=os.path.join(ROOT,"renders",f"SP_04R_{v}.png"); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    from PIL import Image
    im=Image.open(p).convert("RGBA")
    if ortho: im.getchannel("A").point(lambda a:255 if a>127 else 0).save(f"/tmp/mask4_{v}.png")
    Image.alpha_composite(Image.new("RGBA",im.size,(20,24,33,255)),im).convert("RGB").save(p)
    print("done",v,flush=True)
for v in sys.argv[1:]: one(v)
