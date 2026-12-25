"""ST001 Stage 05 - resumable 4K PNG sequence. Run only after Stage 04 QC passes.

blender -b -P scripts/ST001_stage05_render.py -- --qc-approved
Options: --start N --end N --samples N --percent N --out DIR
Needs Blender 4.5. Existing valid frames are skipped. The .blend is not saved.
"""
import bpy, os, sys, json, time, struct

A = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
def arg(k, d): return type(d)(A[A.index(k)+1]) if k in A else d
if "--qc-approved" not in A:
    sys.exit("Stage 04 QC belum disetujui. Tambahkan --qc-approved setelah disetujui.")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND = os.path.join(ROOT, "blender", "ST001_stage04_v6.blend")
OUT = os.path.abspath(arg("--out", os.path.join(ROOT, "exports", "4k", "frames")))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 3840, 2160, arg("--percent", 100)
r.fps = 30
r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
r.image_settings.color_depth = "8"
sc.cycles.samples = arg("--samples", 128)
sc.cycles.use_adaptive_sampling, sc.cycles.use_denoising = True, True
sc.cycles.seed = 0; sc.cycles.use_animated_seed = False
r.use_persistent_data = True

device = "CPU"
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
    except Exception:
        continue
    if gpus:
        for d in prefs.devices: d.use = d.type == kind
        sc.cycles.device, device = "GPU", kind
        break

W, H = 3840*r.resolution_percentage//100, 2160*r.resolution_percentage//100
def valid(p):
    """complete PNG with the expected size"""
    try:
        with open(p, "rb") as f:
            head = f.read(24); f.seek(-12, 2); tail = f.read()
        return head[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", head[16:24]) == (W, H) and b"IEND" in tail
    except OSError:
        return False

start, end = arg("--start", 1), arg("--end", 300)
settings = dict(blend=os.path.basename(BLEND), engine=r.engine, device=device, width=W, height=H,
                fps=30, frames=[start, end], samples=sc.cycles.samples, denoise=True,
                view_transform=sc.view_settings.view_transform, look=sc.view_settings.look,
                exposure=round(sc.view_settings.exposure, 3))
with open(os.path.join(OUT, "render_settings.json"), "w") as f: json.dump(settings, f, indent=2)
def log(msg):
    print(msg, flush=True)
    with open(os.path.join(OUT, "render.log"), "a") as f: f.write(time.strftime("%F %T ")+msg+"\n")
log("mulai " + json.dumps(settings))
failed = []
for n in range(start, end+1):
    path = os.path.join(OUT, f"ST001_{n:04d}.png")
    if valid(path): continue
    part = path[:-4] + ".part.png"
    t = time.time()
    try:
        sc.frame_set(n); r.filepath = part
        bpy.ops.render.render(write_still=True)
        if not valid(part): raise RuntimeError("file tidak lengkap")
        os.replace(part, path)
        log(f"frame {n} selesai {time.time()-t:.0f}s")
    except Exception as e:
        failed.append(n); log(f"frame {n} GAGAL: {e}")
missing = [n for n in range(start, end+1) if not valid(os.path.join(OUT, f"ST001_{n:04d}.png"))]
log(f"selesai; gagal={failed} hilang={missing}")
