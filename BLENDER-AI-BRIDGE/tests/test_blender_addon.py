from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BLENDER_EXE = Path(r"D:\Blender Foundation\Blender 5.3\blender.exe")


def test_addon_registers_and_executes_live_blender_operations() -> None:
    assert BLENDER_EXE.is_file(), f"Blender executable not found: {BLENDER_EXE}"
    expression = f"""
import bpy, json, sys
sys.path.insert(0, {str(PROJECT_ROOT)!r})
import blender_addon
blender_addon.register()
status = blender_addon.execute_command({{"request_id": "status-test", "tool": "blender_get_status", "arguments": {{}}}})
scene = blender_addon.execute_command({{"request_id": "scene-test", "tool": "blender_get_scene_info", "arguments": {{}}}})
created = blender_addon.execute_command({{"request_id": "create-test", "tool": "blender_create_object", "arguments": {{"primitive": "CUBE", "name": "BridgeTest_Cube", "location": [1, 2, 3]}}}})
transformed = blender_addon.execute_command({{"request_id": "transform-test", "tool": "blender_set_transform", "arguments": {{"name": "BridgeTest_Cube", "location": [3, 4, 5], "rotation_degrees": [0, 0, 90], "scale": [2, 2, 2]}}}})
modified = blender_addon.execute_command({{"request_id": "modify-test", "tool": "blender_modify_object", "arguments": {{"name": "BridgeTest_Cube", "modifiers": [{{"type": "BEVEL", "name": "Bridge Bevel", "settings": {{"width": 0.1, "segments": 2}}}}]}}}})
mesh_created = blender_addon.execute_command({{"request_id": "custom-mesh-test", "tool": "blender_create_object", "arguments": {{"primitive": "CUSTOM_MESH", "name": "BridgeTest_Mesh", "vertices": [[0, 0, 0], [1, 0, 0], [0, 1, 0]], "faces": [[0, 1, 2]], "collection": "BridgeTestCollection", "parent": "Camera"}}}})
updated = blender_addon.execute_command({{"request_id": "updated-scene", "tool": "blender_get_scene_info", "arguments": {{}}}})
deleted = blender_addon.execute_command({{"request_id": "delete-test", "tool": "blender_delete_object", "arguments": {{"name": "BridgeTest_Cube"}}}})
mesh_deleted = blender_addon.execute_command({{"request_id": "custom-mesh-delete-test", "tool": "blender_delete_object", "arguments": {{"name": "BridgeTest_Mesh", "recursive": True}}}})
final_scene = blender_addon.execute_command({{"request_id": "final-scene", "tool": "blender_get_scene_info", "arguments": {{}}}})
assert status["status"] == "ok" and status["result"]["blender_version"] == "5.3.1"
assert scene["status"] == "ok" and scene["result"]["object_count"] == 3
assert created["status"] == transformed["status"] == modified["status"] == deleted["status"] == mesh_created["status"] == mesh_deleted["status"] == "ok"
item = next(obj for obj in updated["result"]["objects"] if obj["name"] == "BridgeTest_Cube")
mesh_item = next(obj for obj in updated["result"]["objects"] if obj["name"] == "BridgeTest_Mesh")
assert item["location"] == [3.0, 4.0, 5.0] and item["dimensions"] == [2.0, 2.0, 2.0]
assert any(mod["name"] == "Bridge Bevel" for mod in item["modifiers"])
assert mesh_item["parent"] == "Camera" and mesh_item["collections"] == ["BridgeTestCollection"]
assert mesh_deleted["result"]["deleted_count"] == 1
assert final_scene["result"]["object_count"] == 3
print("ADDON_STAGE06_TEST=" + json.dumps({{"status": status, "created": created, "transformed": transformed, "modified": modified, "deleted": deleted, "mesh_created": mesh_created, "mesh_deleted": mesh_deleted, "final_scene": final_scene}}))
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
    assert result.returncode == 0, result.stdout + result.stderr
    marker = next((line for line in result.stdout.splitlines() if line.startswith("ADDON_STAGE06_TEST=")), None)
    assert marker is not None, result.stdout + result.stderr
    payload = json.loads(marker.partition("=")[2])
    assert payload["status"]["result"]["python_version"] == "3.13.13"
    assert payload["created"]["result"]["name"] == "BridgeTest_Cube"
    assert payload["deleted"]["result"]["deleted_count"] == 1
    assert payload["final_scene"]["result"]["object_count"] == 3
