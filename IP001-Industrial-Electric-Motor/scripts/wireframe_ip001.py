import bpy
import os
from mathutils import Vector

PROJECT = r"E:\shop\IP001-Industrial-Electric-Motor"
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJECT, "source", "IP001_motor_final.blend"))

bpy.ops.object.camera_add(location=(0.95, -1.05, 0.72))
camera = bpy.context.object
camera.name = "CAM_WIREFRAME"
camera.data.lens = 55
bpy.context.scene.camera = camera
direction = Vector((0, 0, 0.22)) - camera.location
camera.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 8
scene.render.resolution_x = 512
scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = True
scene.render.use_freestyle = True
scene.render.filepath = os.path.join(PROJECT, "renders", "IP001_wireframe.png")
bpy.ops.render.render(write_still=True)
print("IP001_WIREFRAME_COMPLETE")
