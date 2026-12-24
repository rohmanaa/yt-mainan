import bpy,math,sys
from mathutils import Vector as V
OUT='/home/claude/yt-mainan/shop/characters/anime/aren/06-detailed-model/'
bpy.ops.wm.open_mainfile(filepath=OUT+'AREN_Detail_v03.blend'); S=bpy.context.scene
for o in S.objects:
    if o.type=='ARMATURE': o.hide_render=True
for m in bpy.data.materials:
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        m.diffuse_color=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
S.render.engine='CYCLES'; S.cycles.samples=12; S.cycles.use_denoising=True; S.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('rw'); S.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.16,.2,.28,1); bg.inputs[1].default_value=1.1
for az,el,e in((-35,40,2.6),(60,20,1.0),(160,45,1.8)):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; o=bpy.data.objects.new('s',l); S.collection.objects.link(o)
    o.rotation_euler=(math.radians(90-el),0,math.radians(az))
cam=bpy.data.cameras.new('rc'); cam.type='ORTHO'; C=bpy.data.objects.new('rc',cam); S.collection.objects.link(C); S.camera=C
def shot(n,a,z,scale,res,x=0):
    a=math.radians(a); C.location=(x+5*math.sin(a),-5*math.cos(a),z); C.rotation_euler=(math.pi/2,0,a); cam.ortho_scale=scale
    S.render.resolution_x,S.render.resolution_y=res; S.render.filepath=OUT+'previews/'+n+'.png'; bpy.ops.render.render(write_still=True)
F=(600,900)
Q=(700,700)
shot('close_hand',55,.825,.17,Q,x=.425)
# wireframe
wm=bpy.data.materials.new('wire'); wm.use_nodes=True; b=wm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.015,.03,1)
grey=bpy.data.materials.new('clay'); grey.use_nodes=True; grey.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.57,.6,1)
for o in [o for o in S.objects if o.type=='MESH']:
    o.data.materials.clear(); o.data.materials.append(grey); o.data.materials.append(wm)
    for p in o.data.polygons: p.material_index=0
    m=o.modifiers.new('w','WIREFRAME'); m.thickness=.0006; m.use_replace=False; m.material_offset=1; m.use_even_offset=False
shot('wireframe_front',0,.77,1.62,F); shot('wireframe_34',35,.77,1.62,F);
shot('wireframe_head',18,1.39,.34,Q)
