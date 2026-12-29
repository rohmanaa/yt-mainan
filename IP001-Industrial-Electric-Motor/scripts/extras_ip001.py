import bpy
import os

PROJECT = r"E:\shop\IP001-Industrial-Electric-Motor"
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJECT, "source", "IP001_motor_final.blend"))

renders = os.path.join(PROJECT, "renders")
os.makedirs(renders, exist_ok=True)

selected = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for obj in selected:
    obj.select_set(True)
bpy.context.view_layer.objects.active = selected[0] if selected else None
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
try:
    bpy.ops.uv.export_layout(
        filepath=os.path.join(renders, "IP001_uv_layout.svg"),
        export_all=True,
        mode='SVG',
        size=(1024, 1024),
        opacity=0.75
    )
except Exception as exc:
    with open(os.path.join(PROJECT, "reports", "IP001_uv_layout_error.txt"), "w", encoding="utf-8") as f:
        f.write(str(exc))
bpy.ops.object.mode_set(mode='OBJECT')
print("IP001_EXTRAS_COMPLETE")
