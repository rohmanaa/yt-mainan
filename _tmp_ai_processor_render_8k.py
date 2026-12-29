import bpy

blend_path = r"E:\shop\istock\chip\AI_Processor_001.blend"
render_path = r"E:\shop\istock\chip\AI_Processor_001_WALLPAPER_8K.png"
bpy.ops.wm.open_mainfile(filepath=blend_path)
scene = bpy.context.scene

if scene.camera is None:
    raise RuntimeError("The approved camera is missing")
if scene.render.engine != "CYCLES":
    raise RuntimeError("Expected the approved Cycles render engine")

scene.render.resolution_x = 7680
scene.render.resolution_y = 4320
scene.render.resolution_percentage = 100
scene.render.filepath = render_path
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.cycles.use_denoising = True

bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(
    "STARTING_8K_RENDER",
    scene.camera.name,
    scene.render.resolution_x,
    scene.render.resolution_y,
    scene.cycles.samples,
    scene.cycles.use_denoising,
    render_path,
)
bpy.ops.render.render(write_still=True)
print("8K_RENDER_COMPLETE", render_path)
