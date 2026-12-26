"""Imports every delivered file into an empty Blender scene and compares it. Usage: python verify.py ASSETDIR"""
import bpy,sys,json,os
from mathutils import Vector
D=sys.argv[1];n='NEXUS01_V4_Hypercar';out={}
for key,path in [('blend',f'{D}/source/{n}.blend'),('glb',f'{D}/models/glb/{n}.glb'),('gltf',f'{D}/models/gltf/{n}.gltf'),('fbx',f'{D}/models/fbx/{n}.fbx')]:
    if key=='blend': bpy.ops.wm.open_mainfile(filepath=path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        (bpy.ops.import_scene.fbx if key=='fbx' else bpy.ops.import_scene.gltf)(filepath=path)
    bpy.context.view_layer.update()
    ms=[o for o in bpy.context.scene.objects if o.type=='MESH'];t=v=p=0;pts=[]
    for o in ms:
        o.data.calc_loop_triangles();t+=len(o.data.loop_triangles);v+=len(o.data.vertices);p+=len(o.data.polygons)
        pts+=[o.matrix_world@Vector(c) for c in o.bound_box]
    mats={s.material for o in ms for s in o.material_slots if s.material}
    imgs={x.image for m in mats for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image}
    out[key]=dict(objects_total=len(bpy.context.scene.objects),mesh_objects=len(ms),polygons=p,triangles=t,vertices=v,materials=len(mats),textures=len(imgs),
      textures_loaded=all(len(i.pixels)>0 for i in imgs),dimensions_m_XYZ=[round(max(q[i] for q in pts)-min(q[i] for q in pts),3) for i in range(3)],
      emissive_materials=sorted(m.name for m in mats if m.node_tree.nodes.get('Principled BSDF') and m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value>0 and (m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].is_linked or sum(m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value[:3])>0)))
    print(key,out[key])
json.dump(out,open(f'{D}/qc/import_test.json','w'),indent=1)
