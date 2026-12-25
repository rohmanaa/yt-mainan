"""Render 3 alternatives per part. usage: python cf2_explore.py <stage1.blend> <outdir> [kinds...]"""
import sys,math,bpy,os
sys.path.insert(0,os.path.dirname(__file__)); from cf2_lib import *
src,out=sys.argv[1],sys.argv[2]; kinds=sys.argv[3:]
bpy.ops.wm.open_mainfile(filepath=src); sc=bpy.context.scene
for c in list(sc.collection.children):
    if c.name not in('CF_Lights',): c.hide_render=True
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.render.film_transparent=False
sc.render.resolution_x=sc.render.resolution_y=420
cam=bpy.data.cameras.new('x'); cam.type='ORTHO'; co=bpy.data.objects.new('x',cam); sc.collection.objects.link(co); sc.camera=co
def aim(t,d,scale):
    co.location=V(t)+Vector(d).normalized()*2; co.rotation_euler=(V(t)-co.location).to_track_quat('-Z','Y').to_euler(); cam.ortho_scale=scale*.01
for kind in kinds:
    for p in 'ABC':
        col=bpy.data.collections.new('X'); sc.collection.children.link(col)
        if kind in('head','horn','ear'):
            h=head(col,p if kind=='head' else 'A'); face(col,h,p if kind=='head' else 'A')
            horns(col,p if kind=='horn' else 'B'); ears(col,p if kind=='ear' else 'B')
            aim((0,-10,48),(.65,-1,.12),52)
        elif kind=='tail': tail(col,p); aim((0,24,27),(1,.25,.1),50)
        else:
            leg(col,'Front',1,'L'); paw(col,p,'Front',1,'L'); aim((6.2,-11,6),(.55,-1,.5),17)
        sc.render.filepath=f'{out}/{kind}_{p}.png'; bpy.ops.render.render(write_still=True)
        for o in list(col.objects): bpy.data.objects.remove(o)
        bpy.data.collections.remove(col)
