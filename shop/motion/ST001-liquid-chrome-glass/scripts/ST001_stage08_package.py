"""Check the existing final video with ffprobe, then pack ST001_DELIVERY.zip. Renders nothing.
Usage: python scripts/ST001_stage08_package.py path/to/final.mp4 [--force]"""
import json, subprocess, sys, zipfile
from fractions import Fraction
from pathlib import Path

if len(sys.argv) < 2 or not Path(sys.argv[1]).is_file():
    sys.exit(__doc__)
video, root = Path(sys.argv[1]), Path(__file__).resolve().parent.parent
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)]))
v = next(s for s in info["streams"] if s["codec_type"] == "video")
checks = {
    "3840x2160": (v["width"], v["height"]) == (3840, 2160),
    "30 fps": Fraction(v["avg_frame_rate"]) == 30,
    "10 s": abs(float(info["format"]["duration"]) - 10) < 0.05,
    "H.264": v["codec_name"] == "h264",
    "Rec.709 tags": all(v.get(k) == "bt709" for k in ("color_space", "color_primaries", "color_transfer")),
    "no audio": not any(s["codec_type"] == "audio" for s in info["streams"]),
}
report = "\n".join(f"{'PASS' if ok else 'FAIL'}  {name}" for name, ok in checks.items())
print(report)
if not all(checks.values()) and "--force" not in sys.argv:
    sys.exit("ZIP not created. Fix the failures or rerun with --force.")
files = [p for d in ("blender/ST001_stage04_v6.blend", "scripts", "metadata", "documentation", "qc")
         for p in ([root / d] if (root / d).is_file() else (root / d).rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
out = root / "ST001_DELIVERY.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in files:
        z.write(p, p.relative_to(root))
    z.write(video, f"final/{video.name}")
    z.writestr("qc/technical_check.txt", report + "\n")
print("Created", out)
