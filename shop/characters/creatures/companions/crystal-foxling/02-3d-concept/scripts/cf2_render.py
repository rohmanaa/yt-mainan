"""Resumable renders: existing files are skipped. usage: python cf2_render.py <blend> <dir02> <job>...
jobs: Front Side Back Top 34 34Back hero face horns tail paw accessory clay wire sil"""
import sys,os,bpy
from mathutils import Vector
src,d,jobs=sys.argv[1],sys.argv[2],sys.argv[3:]
bpy.ops.wm.open_mainfile(filepath=src); sc=bpy.context.scene; O=bpy.data.objects; floor=O['CF2_STUDIO_Floor']
def shot(path,cam,res,samples,fl=True,alpha=False):
    if os.path.exists(path): return
    sc.camera=cam; sc.render.resolution_x=sc.render.resolution_y=res; sc.cycles.samples=samples
    floor.hide_render=not fl; sc.render.film_transparent=alpha; sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True); print('done',path,flush=True)
CLOSE={'face':((0,-16,39),(.3,-1,.08),30),'horns':((0,-9,55),(.9,-1,.25),30),'tail':((0,26,28),(1,.35,.2),46),
       'paw':((6.2,-12,4.5),(.55,-1,.45),14),'accessory':((0,-18,21),(.3,-1,.1),23)}
def mat(n,c):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=.9; return m
for j in jobs:
    if j in('Front','Side','Back','Top','34','34Back'): shot(f'{d}/renders/CF2_view_{j}.png',O['CF2_CAM_'+j],900,24,j in('34','34Back'))
    elif j=='hero': shot(f'{d}/renders/CF2_hero.png',O['CF_CAM_Persp'],1200,28)
    elif j in CLOSE:
        t,dr,sz=CLOSE[j]; c=bpy.data.cameras.new(j); c.type='ORTHO'; co=O.new(j,c); sc.collection.objects.link(co)
        t=Vector(t)*.01; co.location=t+Vector(dr).normalized()*2; co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); c.ortho_scale=sz*.01
        shot(f'{d}/closeups/CF2_close_{j}.png',co,800,24)
    elif j=='clay':
        bpy.context.view_layer.material_override=mat('CF2_MAT_Clay',(.46,.48,.52,1))
        shot(f'{d}/renders/CF2_clay.png',O['CF2_CAM_34'],900,16); bpy.context.view_layer.material_override=None
    elif j=='wire':   # temporary, never saved into the .blend
        a=mat('tmpA',(.46,.48,.52,1)); w=mat('tmpW',(.01,.03,.08,1))
        for o in bpy.data.collections['CF2_Character'].all_objects:
            if o.type=='MESH':
                o.data.materials.clear(); o.data.materials.append(a); o.data.materials.append(w)
                md=o.modifiers.new('wire','WIREFRAME'); md.use_replace=False; md.thickness=.0006; md.material_offset=1; md.offset=1
        shot(f'{d}/renders/CF2_wireframe.png',O['CF2_CAM_34'],1200,12)
    elif j=='sil':
        lc=bpy.context.view_layer.layer_collection.children; sc.cycles.use_denoising=False
        V_=('Front','Side','Back','34')
        for v in V_: shot(f'{d}/silhouettes/_s2_{v}.png',O['CF2_CAM_'+v],600,2,False,True)
        lc['CF_Archive_Stage01'].exclude=False; lc['CF2_Character'].exclude=True
        for c in lc['CF_Archive_Stage01'].children: c.exclude=c.name!='CF_Character'
        for v in V_: shot(f'{d}/silhouettes/_s1_{v}.png',O['CF2_CAM_'+v],600,2,False,True)
