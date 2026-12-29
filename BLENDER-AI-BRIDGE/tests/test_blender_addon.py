from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BLENDER_EXE = Path(r"D:\Blender Foundation\Blender 5.3\blender.exe")


def test_addon_registers_and_queries_live_blender() -> None:
    assert BLENDER_EXE.is_file(), f"Blender executable not found: {BLENDER_EXE}"
    expression = f"""
import bpy, json, sys
sys.path.insert(0, {str(PROJECT_ROOT)!r})
import blender_addon
blender_addon.register()
status = blender_addon.execute_command({{"request_id": "status-test", "tool": "blender_get_status", "arguments": {{}}}})
scene = blender_addon.execute_command({{"request_id": "scene-test", "tool": "blender_get_scene_info", "arguments": {{}}}})
assert status["status"] == "ok" and status["result"]["blender_version"] == "5.3.1"
assert scene["status"] == "ok" and scene["result"]["object_count"] == 3
print("ADDON_STAGE03_TEST=" + json.dumps({{"status": status, "scene": scene}}))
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
    marker = next((line for line in result.stdout.splitlines() if line.startswith("ADDON_STAGE03_TEST=")), None)
    assert marker is not None, result.stdout + result.stderr
    payload = json.loads(marker.partition("=")[2])
    assert payload["status"]["result"]["python_version"] == "3.13.13"
    assert payload["scene"]["result"]["object_count"] == 3
