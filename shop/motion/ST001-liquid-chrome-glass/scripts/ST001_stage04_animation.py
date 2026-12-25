"""ST001 Stage 04 - animation & motion design (Blender 4.x).

CLI : blender -b --python ST001_stage04_animation.py -- [options]
        --in FILE       source (default ../blender/ST001_stage03.blend)
        --check         run motion QA over all 300 frames
        --stills        render first (1) and last (300) frame, 1920x1080
        --preview       render 300 PNG frames at 640x360 and encode the MP4
                        (needs ffmpeg; resumes if frames already exist)
GUI : Scripting workspace > Open > Run Script

All motion is periodic over 300 frames: frame 301 is identical to frame 1.
Frame 1 is the Stage 03 pose, except that the four small spheres are moved
clear of the ribbons (SHIFT) and the gold line is redrawn as a clean S.
Re-running is safe.
Materials, lights and the camera animation are not touched.
"""
import bpy, json, math, os, shutil, subprocess, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
N, KEY_STEP, PREFIX = 300, 10, "[ST001-S04]"
TAU = 2 * math.pi

# amplitude (scene units), twist (deg), phase step per control point, start phase
RIBBONS = {
    "GEO_Ribbon_Main":      (0.30, 11, 0.95, 0.0),
    "GEO_Ribbon_Secondary": (0.26,  9, 1.10, 2.1),
    "GEO_Ribbon_Accent":    (0.16,  0, 0.40, 4.0),
}
# (x amp, z amp, x cycles, z cycles, x phase, z phase, turns about Z, tilt deg)
SPHERES = {
    "GEO_Sphere_Medium_01": (0.10, 0.20, 1, 1, 1.2, 0.3,  1, 8),
    "GEO_Sphere_Medium_02": (0.08, 0.18, 1, 1, 3.6, 2.4, -1, 10),
    "GEO_Sphere_Small_01":  (0.07, 0.13, 1, 2, 5.0, 4.1,  1, 12),
    "GEO_Sphere_Small_02":  (0.06, 0.15, 2, 1, 2.2, 5.3, -1, 12),
}
# (dx, dz) from the Stage 03 position, so the small spheres never sit on a
# ribbon in camera view (refraction there made the curves look broken).
SHIFT = {
    "GEO_Sphere_Medium_01": (-1.8, 0.4),
    "GEO_Sphere_Medium_02": (-0.75, 3.2),
    "GEO_Sphere_Small_01":  (-0.4, 0.8),
    "GEO_Sphere_Small_02":  (-0.4, 0.2),
}
# Gold line redrawn as one clean S (art direction). World X, Y, Z.
ACCENT_POINTS = [(-9.808, 4.8, 2.079), (-5.781, 4.8, 0.769), (-2.733, 4.8, 1.852),
                 (0.0, 4.8, 4.254), (2.419, 4.8, 5.117), (5.953, 4.8, 2.803),
                 (9.808, 4.8, 2.079)]
ACCENT_DIAMETER = 0.13      # round section: same width along the whole line
HERO, HERO_LIFT = "GEO_Sphere_Hero_01", 0.22


def log(msg):
    print(PREFIX, msg, flush=True)

def project_root():
    here = globals().get("__file__", "")
    if not (here and os.path.isfile(here)):
        here = bpy.data.filepath
    if not here:
        raise RuntimeError("Run this script from the project's scripts/ folder.")
    return os.path.dirname(os.path.dirname(os.path.abspath(here)))

def phase(frame):
    return TAU * (frame - 1) / N

def wave(p, cycles, start):
    """Periodic offset that is exactly zero at frame 1."""
    return math.sin(cycles * p + start) - math.sin(start)


# ------------------------------------------------------------------ KEYING
def reset_to_rest():
    """Go to frame 1 (= rest pose) and drop earlier Stage 04 actions."""
    bpy.context.scene.frame_set(1)
    owners = [bpy.data.objects[n].data for n in RIBBONS]
    owners += [bpy.data.objects[n] for n in list(SPHERES) + [HERO]]
    for owner in owners:
        ad = owner.animation_data
        if ad and ad.action:
            action = ad.action
            owner.animation_data_clear()
            if action.users == 0:
                bpy.data.actions.remove(action)

def key_periodic(owner, name, channels, evaluate):
    """Key `channels` [(data_path, index)] with exact-slope Bezier handles.

    evaluate(frame) returns one value per channel.
    """
    frames = list(range(1, N + 2, KEY_STEP))           # includes 301
    values = {f: evaluate(f) for f in frames}
    slopes = {f: [(b - a) / 0.2 for a, b in
                  zip(evaluate(f - 0.1), evaluate(f + 0.1))] for f in frames}
    for f in frames:
        for (path, index), value in zip(channels, values[f]):
            target = owner.path_resolve(path.rsplit(".", 1)[0]) if "." in path else owner
            prop = path.rsplit(".", 1)[-1]
            if index < 0:
                setattr(target, prop, value)
            else:
                getattr(target, prop)[index] = value
            owner.keyframe_insert(path, index=index, frame=f)
    action = owner.animation_data.action
    action.name = "ST001_S04_" + name
    order = {c: i for i, c in enumerate(channels)}
    for fc in action.fcurves:
        key = (fc.data_path, fc.array_index)
        i = order.get(key, order.get((fc.data_path, -1)))
        for k, f in zip(fc.keyframe_points, frames):
            k.co = (f, values[f][i])   # AUTO handles can shift values on insert
            k.interpolation = "BEZIER"
            k.handle_left_type = k.handle_right_type = "FREE"
            dx, dy = KEY_STEP / 3, slopes[f][i] * KEY_STEP / 3
            k.handle_left = (k.co.x - dx, k.co.y - dy)
            k.handle_right = (k.co.x + dx, k.co.y + dy)
        fc.modifiers.new("CYCLES")
        fc.update()


def animate_ribbon(name, amp, twist, step, start):
    cu = bpy.data.objects[name].data
    pts = cu.splines[0].bezier_points
    rest = [(p.co.copy(), p.tilt) for p in pts]

    def pose(frame):
        t = phase(frame)
        for i, (p, (co, tilt)) in enumerate(zip(pts, rest)):
            a = start + i * step
            p.co = co + Vector((0, 0.5 * amp * wave(-t, 1, a + 1.6),
                                amp * wave(-t, 1, a)))     # travels left > right
            p.tilt = tilt + math.radians(twist) * wave(-t, 1, a + 0.8)

    channels = []
    for i in range(len(pts)):
        base = f"splines[0].bezier_points[{i}]"
        for prop in ("co", "handle_left", "handle_right"):
            channels += [(f"{base}.{prop}", k) for k in range(3)]
        channels.append((f"{base}.tilt", -1))

    cache = {}
    def evaluate(frame):
        if frame not in cache:
            pose(frame)                       # AUTO handles recompute here
            out = []
            for p in pts:
                out += [*p.co, *p.handle_left, *p.handle_right, p.tilt]
            cache[frame] = out
        return cache[frame]

    # Sample every frame first, so keying cannot disturb the computed values.
    for f in range(1, N + 2, KEY_STEP):
        for x in (f - 0.1, f, f + 0.1):
            evaluate(x)
    key_periodic(cu, name, channels, evaluate)


def animate_sphere(name):
    obj = bpy.data.objects[name]
    if "st001_origin" not in obj:       # Stage 03 position, kept for re-runs
        obj["st001_origin"] = list(obj.location)
    dx, dz = SHIFT.get(name, (0.0, 0.0))
    loc = Vector(obj["st001_origin"]) + Vector((dx, 0.0, dz))
    if name == HERO:                    # rises from the floor, never below it
        def values(f):
            t = phase(f)
            return [loc.x, loc.y, loc.z + HERO_LIFT * (1 - math.cos(t)) / 2,
                    math.radians(4) * wave(t, 1, 0.7), 0.0, t]
    else:
        ax, az, cx, cz, px, pz, turns, tilt = SPHERES[name]
        def values(f):
            t = phase(f)
            return [loc.x + ax * wave(t, cx, px), loc.y, loc.z + az * wave(t, cz, pz),
                    math.radians(tilt) * wave(t, 1, pz), 0.0, turns * t]
    channels = [("location", i) for i in range(3)]
    channels += [("rotation_euler", i) for i in range(3)]
    key_periodic(obj, name, channels, values)


def shape_accent():
    cu = bpy.data.objects["GEO_Ribbon_Accent"].data
    spline = cu.splines[0]
    if len(spline.bezier_points) != len(ACCENT_POINTS):     # Stage 03 has 6
        spline.bezier_points.add(len(ACCENT_POINTS) - len(spline.bezier_points))
    for p, co in zip(spline.bezier_points, ACCENT_POINTS):
        p.co, p.tilt, p.radius = co, 0.0, 1.0
        p.handle_left_type = p.handle_right_type = "AUTO"
    ring = cu.bevel_object.data.splines[0].points
    for i, q in enumerate(ring):
        a = TAU * i / len(ring)
        q.co = (math.cos(a) * ACCENT_DIAMETER / 2, math.sin(a) * ACCENT_DIAMETER / 2, 0, 1)

def animate():
    sc = bpy.context.scene
    reset_to_rest()
    shape_accent()
    sc.frame_start, sc.frame_end, sc.render.fps = 1, N, 30
    for name, params in RIBBONS.items():
        animate_ribbon(name, *params)
    for name in list(SPHERES) + [HERO]:
        animate_sphere(name)
    sc.frame_set(1)


# ------------------------------------------------------------------ QA
def snapshot(frame):
    """Evaluated world-space meshes of all animated objects and the camera."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    deps = bpy.context.evaluated_depsgraph_get()
    out = {}
    for name in list(RIBBONS) + list(SPHERES) + [HERO]:
        ev = bpy.data.objects[name].evaluated_get(deps)
        me = ev.to_mesh()
        out[name] = ([ev.matrix_world @ v.co for v in me.vertices],
                     [list(p.vertices) for p in me.polygons])
        ev.to_mesh_clear()
    out["cam"] = bpy.data.objects["CAM_Main"].matrix_world.copy()
    return out

def max_delta(a, b):
    return max((p - q).length for n in a if n != "cam"
               for p, q in zip(a[n][0], b[n][0]))

def check():
    sc, cam = bpy.context.scene, bpy.data.objects["CAM_Main"]
    spheres = list(SPHERES) + [HERO]
    hits, clear_rs, clear_ss, floor, margin, end_in = 0, 1e9, 1e9, 1e9, 1.0, 0
    steps, prev, first = [], None, None
    for f in range(1, N + 1):
        s = snapshot(f)
        first = first or s
        trees = {n: BVHTree.FromPolygons(*s[n]) for n in RIBBONS}
        names = list(trees)
        hits += sum(len(trees[a].overlap(trees[b]))
                    for i, a in enumerate(names) for b in names[i + 1:])
        balls = {}
        for n in spheres:
            v = s[n][0]
            lo = Vector([min(p[i] for p in v) for i in range(3)])
            hi = Vector([max(p[i] for p in v) for i in range(3)])
            balls[n] = ((lo + hi) / 2, (hi.z - lo.z) / 2)
            floor = min(floor, lo.z)
            for p in v[::23]:
                q = world_to_camera_view(sc, cam, p)
                margin = min(margin, q.x, 1 - q.x, q.y, 1 - q.y)
        for n, (c, r) in balls.items():
            clear_rs = min([clear_rs] + [t.find_nearest(c)[3] - r for t in trees.values()])
            for m, (c2, r2) in balls.items():
                if m > n:
                    clear_ss = min(clear_ss, (c - c2).length - r - r2)
        for n in RIBBONS:
            v = s[n][0]
            floor = min(floor, min(p.z for p in v))
            # the two ribbon end caps (32-sided profile) must stay off screen
            for cap in (v[:32], v[-32:]):
                xs = [world_to_camera_view(sc, cam, p).x for p in cap]
                end_in += any(0 <= x <= 1 for x in xs)
        if prev:
            steps.append(max_delta(prev, s))
        prev = s
    wrap = max_delta(prev, first)                      # frame 300 > frame 1
    closure = max_delta(first, snapshot(N + 1))        # frame 301 == frame 1
    sc.frame_set(1)
    jumps = [abs(b - a) for a, b in zip(steps, steps[1:])]
    return {
        "ribbon_ribbon_intersections_all_frames": hits,
        "min_sphere_ribbon_clearance": round(clear_rs, 3),
        "min_sphere_sphere_clearance": round(clear_ss, 3),
        "min_height_above_floor": round(floor, 4),
        "min_sphere_frame_margin": round(margin, 4),
        "ribbon_end_visible_count": end_in,
        "frame301_vs_frame1_max_error": round(closure, 6),
        "vertex_step_300_to_1": round(wrap, 4),
        "vertex_step_1_to_2": round(steps[0], 4),
        "vertex_step_299_to_300": round(steps[-1], 4),
        "vertex_step_max_any_frame": round(max(steps), 4),
        "largest_change_in_step": round(max(jumps), 5),
    }


# ------------------------------------------------------------------ RENDER
def render_stills(root):
    sc = bpy.context.scene
    sc.render.resolution_percentage, sc.cycles.samples = 50, 96
    for label, frame in (("first", 1), ("last", N)):
        sc.frame_set(frame)
        sc.render.filepath = os.path.join(root, "exports", "preview",
                                          f"ST001_stage04_{label}_frame.png")
        bpy.ops.render.render(write_still=True)
        log("Still " + sc.render.filepath)

def render_preview(root):
    sc = bpy.context.scene
    r = sc.render
    frames = os.path.join(root, "exports", "preview", "_frames")
    os.makedirs(frames, exist_ok=True)
    r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 360, 100
    sc.cycles.samples, sc.cycles.adaptive_threshold = 24, 0.03
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    r.filepath = os.path.join(frames, "f_")
    r.use_overwrite = False
    bpy.ops.render.render(animation=True)
    movie = os.path.join(root, "exports", "preview", "ST001_stage04_preview.mp4")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("Frames rendered, but ffmpeg is missing for encoding.")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30",
                    "-start_number", "1", "-i", os.path.join(frames, "f_%04d.png"),
                    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-an",
                    movie], check=True)
    log("Movie " + movie)


def main():
    root = project_root()
    source = (ARGV[ARGV.index("--in") + 1] if "--in" in ARGV else
              os.path.join(root, "blender", "ST001_stage03.blend"))
    if "--in" in ARGV or bpy.app.background or HERO not in bpy.data.objects:
        if not os.path.isfile(source):
            raise FileNotFoundError("Scene not found: " + source)
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(source))
    missing = [n for n in list(RIBBONS) + list(SPHERES) + [HERO, "CAM_Main"]
               if n not in bpy.data.objects]
    if missing:
        raise RuntimeError("Missing objects: " + ", ".join(missing))
    animate()
    out = os.path.join(root, "blender", "ST001_stage04.blend")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=out)
    log("Saved " + out)
    if "--check" in ARGV:
        log("QA " + json.dumps(check()))
    if "--stills" in ARGV:            # render overrides below are not saved
        render_stills(root)
    if "--preview" in ARGV:
        render_preview(root)

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        log(f"ERROR: {exc}")
        if bpy.app.background:
            raise SystemExit(1)
        raise
