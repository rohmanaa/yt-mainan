"""Buat file .blend dari hasil Stage 6 (BELUM diuji: Blender tidak tersedia saat pembuatan).
blender -b -P import_to_blender.py"""
import bpy, os
out = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(out, 'AREN_Textured_v04.glb'))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'AREN_Textured_v04.blend'), compress=True)
