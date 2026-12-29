from __future__ import annotations

import json
import os
import subprocess
import uuid
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BLENDER_EXE = Path(r"D:\Blender Foundation\Blender 5.3\blender.exe")


def test_addon_runs_model_material_lighting_render_and_file_roundtrip() -> None:
    assert BLENDER_EXE.is_file(), f"Blender executable not found: {BLENDER_EXE}"
    test_id = uuid.uuid4().hex
    texture_file = PROJECT_ROOT / "projects" / f"bridge_test_{test_id}.png"
    render_file = PROJECT_ROOT / "renders" / f"bridge_test_{test_id}.png"
    screenshot_file = PROJECT_ROOT / "renders" / f"bridge_screenshot_{test_id}.png"
    viewport_file = screenshot_file.with_name(screenshot_file.stem + "_viewport.png")
    project_file = PROJECT_ROOT / "projects" / f"bridge_test_{test_id}.blend"
    expression = f"""
import bpy, json, os, sys
sys.path.insert(0, {str(PROJECT_ROOT)!r})
import blender_addon
blender_addon.register()
status = blender_addon.execute_command({{"request_id": "status-test", "tool": "blender_get_status", "arguments": {{}}}})
scene = blender_addon.execute_command({{"request_id": "scene-test", "tool": "blender_get_scene_info", "arguments": {{}}}})
created = blender_addon.execute_command({{"request_id": "create-test", "tool": "blender_create_object", "arguments": {{"primitive": "CUBE", "name": "BridgeTest_Cube", "location": [1, 2, 3]}}}})
transformed = blender_addon.execute_command({{"request_id": "transform-test", "tool": "blender_set_transform", "arguments": {{"name": "BridgeTest_Cube", "location": [3, 4, 5], "rotation_degrees": [0, 0, 90], "scale": [2, 2, 2]}}}})
modified = blender_addon.execute_command({{"request_id": "modify-test", "tool": "blender_modify_object", "arguments": {{"name": "BridgeTest_Cube", "modifiers": [{{"type": "BEVEL", "name": "Bridge Bevel", "settings": {{"width": 0.1, "segments": 2}}}}]}}}})
mesh_created = blender_addon.execute_command({{"request_id": "custom-mesh-test", "tool": "blender_create_object", "arguments": {{"primitive": "CUSTOM_MESH", "name": "BridgeTest_Mesh", "vertices": [[0, 0, 0], [1, 0, 0], [0, 1, 0]], "faces": [[0, 1, 2]], "collection": "BridgeTestCollection", "parent": "Camera"}}}})
texture_path = {str(texture_file)!r}
test_image = bpy.data.images.new("BridgeTestTexture", width=2, height=2, alpha=True)
test_image.pixels.foreach_set([1, 0, 0, 1] * 4)
test_image.filepath_raw = texture_path
test_image.file_format = "PNG"
test_image.save()
bpy.data.images.remove(test_image)
material_created = blender_addon.execute_command({{"request_id": "material-test", "tool": "blender_create_material", "arguments": {{"name": "BridgeTest_Red", "base_color": [0.8, 0.05, 0.02, 1], "metallic": 0.4, "roughness": 0.3, "base_color_texture": texture_path}}}})
material_assigned = blender_addon.execute_command({{"request_id": "assign-material-test", "tool": "blender_assign_material", "arguments": {{"object_name": "BridgeTest_Cube", "material_name": "BridgeTest_Red"}}}})
camera_created = blender_addon.execute_command({{"request_id": "camera-test", "tool": "blender_create_camera", "arguments": {{"name": "BridgeTest_Camera", "location": [4, -4, 3], "target": [0, 0, 0], "lens": 50, "set_active": True}}}})
lighting = blender_addon.execute_command({{"request_id": "lighting-test", "tool": "blender_set_lighting", "arguments": {{"preset": "CUSTOM", "world_strength": 0.3, "lights": [{{"name": "BridgeTest_Area", "type": "AREA", "location": [4, -4, 4], "target": [0, 0, 0], "energy": 500, "size": 2}}, {{"name": "BridgeTest_Point", "type": "POINT", "location": [-2, -2, 1], "energy": 100}}, {{"name": "BridgeTest_Sun", "type": "SUN", "location": [0, 0, 5], "target": [0, 0, 0], "energy": 1, "angle": 0.1}}]}}}})
render_path = {str(render_file)!r}
project_path = {str(project_file)!r}
rendered = blender_addon.execute_command({{"request_id": "render-test", "tool": "blender_render", "arguments": {{"engine": "CYCLES", "device": "CPU", "filepath": render_path, "resolution_x": 64, "resolution_y": 64, "samples": 1, "file_format": "PNG"}}}})
render_info = blender_addon.execute_command({{"request_id": "render-result-test", "tool": "blender_get_render_result", "arguments": {{}}}})
screenshot_path = {str(screenshot_file)!r}
viewport_path = {str(viewport_file)!r}
render_screenshot = blender_addon.execute_command({{"request_id": "render-screenshot-test", "tool": "blender_take_screenshot", "arguments": {{"mode": "RENDER", "filepath": screenshot_path, "engine": "CYCLES", "device": "CPU", "resolution_x": 64, "resolution_y": 64, "samples": 1}}}})
try:
    blender_addon.execute_command({{"request_id": "viewport-screenshot-test", "tool": "blender_take_screenshot", "arguments": {{"mode": "VIEWPORT", "filepath": viewport_path}}}})
except RuntimeError as screenshot_error:
    viewport_error = str(screenshot_error)
else:
    raise AssertionError("background Blender unexpectedly captured a viewport screenshot")
saved = blender_addon.execute_command({{"request_id": "save-test", "tool": "blender_save_project", "arguments": {{"filepath": project_path}}}})
mutated = blender_addon.execute_command({{"request_id": "mutate-before-open", "tool": "blender_set_transform", "arguments": {{"name": "BridgeTest_Cube", "location": [99, 99, 99]}}}})
opened = blender_addon.execute_command({{"request_id": "open-test", "tool": "blender_open_project", "arguments": {{"filepath": project_path}}}})
script_result = blender_addon.execute_command({{"request_id": "approved-script-test", "tool": "blender_run_script", "arguments": {{"source": "result = len(bpy.context.scene.objects)", "timeout_seconds": 3, "_approval_granted": True}}}})
try:
    blender_addon.execute_command({{"request_id": "unapproved-script-test", "tool": "blender_run_script", "arguments": {{"source": "result = 1"}}}})
except PermissionError:
    unapproved_script_blocked = True
else:
    raise AssertionError("script ran without an approval marker")
try:
    blender_addon.execute_command({{"request_id": "loop-script-test", "tool": "blender_run_script", "arguments": {{"source": "while True:\\n    pass", "timeout_seconds": 1, "_approval_granted": True}}}})
except TimeoutError:
    infinite_script_timed_out = True
else:
    raise AssertionError("infinite script did not time out")
class FakeClient:
    def __init__(self):
        import queue
        self.pending = queue.Queue()
        self.connected = True
        self.last_error = None
        self.responses = []
    def send_result(self, response):
        self.responses.append(response)
old_client = blender_addon._client
fake_client = FakeClient()
fake_client.pending.put({{"request_id": "console-probe", "tool": "not_a_real_tool", "arguments": {{}}}})
blender_addon._client = fake_client
blender_addon._pump_commands()
blender_addon._client = old_client
console_errors = blender_addon.execute_command({{"request_id": "console-errors-test", "tool": "blender_get_console_errors", "arguments": {{"clear": True}}}})
updated = blender_addon.execute_command({{"request_id": "updated-scene", "tool": "blender_get_scene_info", "arguments": {{}}}})
deleted = blender_addon.execute_command({{"request_id": "delete-test", "tool": "blender_delete_object", "arguments": {{"name": "BridgeTest_Cube"}}}})
mesh_deleted = blender_addon.execute_command({{"request_id": "custom-mesh-delete-test", "tool": "blender_delete_object", "arguments": {{"name": "BridgeTest_Mesh", "recursive": True}}}})
camera_deleted = blender_addon.execute_command({{"request_id": "camera-delete-test", "tool": "blender_delete_object", "arguments": {{"name": "BridgeTest_Camera"}}}})
light_deletes = [blender_addon.execute_command({{"request_id": "light-delete-" + name, "tool": "blender_delete_object", "arguments": {{"name": name}}}}) for name in ("BridgeTest_Area", "BridgeTest_Point", "BridgeTest_Sun")]
bpy.context.scene.camera = bpy.data.objects.get("Camera")
final_scene = blender_addon.execute_command({{"request_id": "final-scene", "tool": "blender_get_scene_info", "arguments": {{}}}})
assert status["status"] == "ok" and status["result"]["blender_version"] == "5.3.1"
assert scene["status"] == "ok" and scene["result"]["object_count"] == 3
assert all(response["status"] == "ok" for response in (created, transformed, modified, deleted, mesh_created, mesh_deleted, material_created, material_assigned, camera_created, lighting, rendered, render_info, render_screenshot, saved, mutated, opened, script_result, camera_deleted, *light_deletes))
item = next(obj for obj in updated["result"]["objects"] if obj["name"] == "BridgeTest_Cube")
mesh_item = next(obj for obj in updated["result"]["objects"] if obj["name"] == "BridgeTest_Mesh")
assert item["location"] == [3.0, 4.0, 5.0] and item["dimensions"] == [2.0, 2.0, 2.0]
assert "BridgeTest_Red" in item["materials"] and any(mod["name"] == "Bridge Bevel" for mod in item["modifiers"])
assert os.path.basename(material_created["result"]["textures"]["base_color_texture"]) == os.path.basename(texture_path)
assert render_info["result"]["width"] == 64 and render_info["result"]["height"] == 64
assert render_info["result"]["device"] == "CPU" and saved["result"]["bytes"] > 0
assert render_screenshot["result"]["mode"] == "RENDER" and render_screenshot["result"]["width"] == 64
assert opened["result"]["project_file"] == project_path
assert script_result["result"]["result"] >= 3 and unapproved_script_blocked and infinite_script_timed_out
assert console_errors["result"]["count"] == 1 and console_errors["result"]["errors"][0]["tool"] == "not_a_real_tool"
assert "interactive Blender window" in viewport_error
assert mesh_item["parent"] == "Camera" and mesh_item["collections"] == ["BridgeTestCollection"]
assert updated["result"]["active_camera"] == "BridgeTest_Camera"
assert {{light["type"] for light in lighting["result"]["lights"]}} == {{"AREA", "POINT", "SUN"}}
assert mesh_deleted["result"]["deleted_count"] == 1 and final_scene["result"]["object_count"] == 3
os.remove(texture_path)
print("ADDON_STAGE09_TEST=" + json.dumps({{"status": status, "created": created, "transformed": transformed, "modified": modified, "deleted": deleted, "mesh_created": mesh_created, "mesh_deleted": mesh_deleted, "material_created": material_created, "material_assigned": material_assigned, "camera_created": camera_created, "lighting": lighting, "rendered": rendered, "render_info": render_info, "render_screenshot": render_screenshot, "saved": saved, "opened": opened, "script_result": script_result, "console_errors": console_errors, "final_scene": final_scene}}))
blender_addon.unregister()
"""
    env = os.environ.copy()
    env["BLENDER_AI_BRIDGE_ROOT"] = str(PROJECT_ROOT)
    result = subprocess.run(
        [str(BLENDER_EXE), "--background", "--factory-startup", "--python-expr", expression],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    for artifact in (texture_file, render_file, screenshot_file, viewport_file, project_file):
        if artifact.exists():
            artifact.unlink()
    assert result.returncode == 0, result.stdout + result.stderr
    assert not any(artifact.exists() for artifact in (texture_file, render_file, screenshot_file, viewport_file, project_file))
    marker = next((line for line in result.stdout.splitlines() if line.startswith("ADDON_STAGE09_TEST=")), None)
    assert marker is not None, result.stdout + result.stderr
    payload = json.loads(marker.partition("=")[2])
    assert payload["status"]["result"]["python_version"] == "3.13.13"
    assert payload["created"]["result"]["name"] == "BridgeTest_Cube"
    assert payload["deleted"]["result"]["deleted_count"] == 1
    assert payload["final_scene"]["result"]["object_count"] == 3
