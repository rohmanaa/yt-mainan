"""Compare world bounding boxes of every Stage 1 object with the Stage 2 file."""
import bpy, os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def boxes(p):
    bpy.ops.wm.open_mainfile(filepath=p); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); out={}
    for o in bpy.data.collections["SHADOW_PROTOCOL"].all_objects:
        if o.type not in('MESH','CURVE'): continue
        e=o.evaluated_get(dg); m=e.to_mesh(); V=[e.matrix_world@v.co for v in m.vertices]; e.to_mesh_clear()
        out[o.name]=[f(v[i] for v in V) for f in (min,max) for i in range(3)]
    return out
a=boxes(os.path.join(R,"..","01-master-design","SHADOW_PROTOCOL_Master.blend")); b=boxes(os.path.join(R,"SHADOW_PROTOCOL_Blueprint.blend"))
diff=[n for n in a if n in b and max(abs(x-y) for x,y in zip(a[n],b[n]))>.002]
print("CHANGED",diff); print("RENAMED/REMOVED",sorted(set(a)-set(b))); print("NEW",sorted(set(b)-set(a)))
