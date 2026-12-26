"""python render_views.py <View> [View...] ; Views: Hero Front Rear Left Right Top Bottom"""
import bpy, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Master.blend"))
sc=bpy.context.scene
names={"Hero":"CAM_Hero_34"}
from mathutils import Matrix, Vector
rotor=[o for o in bpy.data.collections["04_Main_Rotor"].objects if o.parent is None]
base={o:o.matrix_world.copy() for o in rotor}
for v in sys.argv[1:]:
    # hero only: turn rotor so no blade covers the cockpit (model file keeps the 45-degree pose)
    T=Matrix.Translation((0,4,0)); R=T@Matrix.Rotation(__import__("math").radians(-33 if v=="Hero" else 0),4,'Z')@T.inverted()
    for o in rotor: o.matrix_world=R@base[o]
    sc.camera=bpy.data.objects[names.get(v,"CAM_"+v)]
    bpy.data.objects["Studio_Floor"].hide_render = v!="Hero"
    sc.render.resolution_x, sc.render.resolution_y = (1600,900) if v=="Hero" else (1200,675)
    sc.cycles.samples = 40 if v=="Hero" else 20
    sc.render.film_transparent = v!="Hero"
    if v=="Bottom" and "TMP_under" not in bpy.data.objects:
        l=bpy.data.lights.new("TMP_under",'AREA'); l.energy=1800; l.size=12
        o=bpy.data.objects.new("TMP_under",l); sc.collection.objects.link(o); o.location=(5,3,-8); o.rotation_euler=(__import__("math").pi-0.0,__import__("math").radians(-30),0)
        o.rotation_euler=(Vector((0,5,1.5))-Vector((5,3,-8))).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(ROOT,"renders",f"SP_01_{v}.png"); bpy.ops.render.render(write_still=True)
    if v!="Hero":
        from PIL import Image
        im=Image.open(sc.render.filepath).convert("RGBA"); bgd=Image.new("RGBA",im.size,(17,25,40,255))
        Image.alpha_composite(bgd,im).convert("RGB").save(sc.render.filepath)
