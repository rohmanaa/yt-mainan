"""NEXUS-01 Tahap 10, UE 5.4+. BELUM PERNAH DIJALANKAN di Unreal.
Buka unreal/NEXUS01_Episode.uproject, Tools > Execute Python Script > master_sequence/build_episode.py.
Jalankan sekali pada project baru. Satu map berisi tiga environment yang dipisah 1 km."""
import unreal, os, json, math
ROOT = os.path.abspath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
PKG = os.path.abspath(os.path.join(ROOT, ".."))
SRC = os.path.join(ROOT, "SourceAssets")
EP = json.load(open(os.path.join(ROOT, "sequences", "episode_sequences.json")))
LIGHTS = json.load(open(os.path.join(SRC, "lighting_manifest.json")))["levels"]
OFF = {"LV_Research_Facility": (0, 0, 0), "LV_Transformation_Hangar": (-1000, 0, 0), "LV_Futuristic_City": (1000, 0, 0)}
CLIP = {"idle": "Robot_Idle", "look": "Robot_Look_Around", "arm": "Robot_Arm_Movement", "ready": "Robot_Ready_Pose", "walk": "Robot_Walk",
        "car_idle": "Car_Idle", "engine": "Car_Engine_Start", "accel": "Car_Accelerate", "drive": "Car_Drive", "brake": "Car_Brake",
        "turn": "Car_Turn_Left", "r2c": "NEXUS_Robot_To_Car", "c2r": "NEXUS_Car_To_Robot"}
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
LIB = unreal.EditorAssetLibrary

def pos(p, off=(0, 0, 0)):   # Blender (m, Z up) -> UE (cm)
    return unreal.Vector((p[0] + off[0]) * 100, -(p[1] + off[1]) * 100, (p[2] + off[2]) * 100)

def import_file(path, dest):
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.automated, t.save = path, dest, True, True
    TOOLS.import_asset_tasks([t])
    paths = t.get_editor_property("imported_object_paths")
    if not paths:
        unreal.log_warning("Gagal impor: " + path)
        return None
    return LIB.load_asset(paths[0])

SOUNDS = {}
def sound(rel):
    if rel not in SOUNDS:
        folder = "/Game/NEXUS01/Audio/" + os.path.dirname(rel).replace("/", "_")
        SOUNDS[rel] = import_file(os.path.join(PKG, rel), folder)
    return SOUNDS[rel]

def light_dir(rot):
    x, y, z = [math.radians(v) for v in rot]
    v = (0.0, math.sin(x), -math.cos(x))
    v = (v[0] * math.cos(y) + v[2] * math.sin(y), v[1], -v[0] * math.sin(y) + v[2] * math.cos(y))
    v = (v[0] * math.cos(z) - v[1] * math.sin(z), v[0] * math.sin(z) + v[1] * math.cos(z), v[2])
    return unreal.Vector(v[0], -v[1], v[2])

# 1. map tunggal
LES.new_level("/Game/NEXUS01/Maps/LV_Episode001")
manager = unreal.InterchangeManager.get_interchange_manager_scripted()
CLASSES = {"AREA": unreal.RectLight, "SPOT": unreal.SpotLight, "POINT": unreal.PointLight, "SUN": unreal.DirectionalLight}
for name, off in OFF.items():
    before = set(EAS.get_all_level_actors())
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    manager.import_scene("/Game/NEXUS01/Env/" + name, manager.create_source_data(os.path.join(SRC, name + ".glb")), params)
    new = [a for a in EAS.get_all_level_actors() if a not in before]
    for a in new:
        if a.get_attach_parent_actor() is None:
            a.set_actor_location(a.get_actor_location() + pos(off), False, False)
    for L in LIGHTS[name]:
        if L.get("collection") == "Lights_Day":
            continue
        rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(0, 0, 0), light_dir(L["rotation_deg"]))
        actor = EAS.spawn_actor_from_class(CLASSES[L["type"]], pos(L["location"], off), rot)
        comp = actor.get_component_by_class(unreal.LightComponent)
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        if L["type"] != "SUN":
            comp.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
        comp.set_editor_property("intensity", L["energy"] * (20.0 if L["type"] != "SUN" else 2.0))
        comp.set_light_color(unreal.LinearColor(*L["color"][:3], 1.0))
EAS.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))

# 2. karakter
import_file(os.path.join(SRC, "NEXUS01_Transformable_Skinned.glb"), "/Game/NEXUS01/Character")
MESH, ANIMS = None, {}
for p in LIB.list_assets("/Game/NEXUS01/Character", recursive=True):
    a = LIB.load_asset(p)
    if isinstance(a, unreal.SkeletalMesh):
        MESH = a
    elif isinstance(a, unreal.AnimSequence):
        ANIMS[a.get_name()] = a
if MESH is None:
    raise RuntimeError("SkeletalMesh tidak ditemukan")

def new_seq(name, folder, frames):
    s = TOOLS.create_asset(name, folder, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    s.set_display_rate(unreal.FrameRate(24, 1))
    s.set_playback_start(0)
    s.set_playback_end(frames)
    return s

def add_audio(seq, rel, start, frames, row_name, volume=1.0):
    snd = sound(rel)
    if snd is None:
        return
    tr = seq.add_track(unreal.MovieSceneAudioTrack)
    tr.set_display_name(row_name)
    sec = tr.add_section()
    sec.set_range(start, start + max(1, frames))
    sec.set_sound(snd)
    if volume != 1.0:
        ch = sec.get_all_channels()
        if ch:
            ch[0].set_default(volume)

def keys(binding, data):
    sec = binding.add_track(unreal.MovieScene3DTransformTrack).add_section()
    sec.set_range(0, data[-1][0] + 1)
    ch = sec.get_all_channels()
    for f, l, r in data:
        for i, v in enumerate([l.x, l.y, l.z, r.roll, r.pitch, r.yaw]):
            ch[i].add_key(unreal.FrameNumber(f), v, interpolation=unreal.MovieSceneKeyInterpolation.LINEAR)

def actor_pos(s, u):
    lvl, clip = s["level"], s["actor"].split(":")[0]
    p = {"LV_Research_Facility": [3.8, 198, 0], "LV_Transformation_Hangar": [0, 0, 0], "LV_Futuristic_City": [4, 4, 0]}[lvl]
    if lvl == "LV_Transformation_Hangar" and clip == "walk":
        p = [0, 7 - 5 * u, 0]
    if s["preset"] == "car_go":
        p = [0, 3 - 16 * u * u, 0]
    if lvl == "LV_Futuristic_City" and clip in ("drive", "accel", "turn"):
        p = [4 - (1.8 * math.sin(u * math.pi) if clip == "turn" else 0), 14 - 20 * u, 0]
    if lvl == "LV_Futuristic_City" and clip == "brake":
        p = [4, 12 - 8 * (1 - (1 - u) ** 2), 0]
    return p, (-25 if lvl == "LV_Research_Facility" else 0)

def build_scene(sc):
    total = sum(s["frames"] for s in sc["shots"])
    seq = new_seq("SEQ_" + sc["id"], "/Game/NEXUS01/Sequences", total)
    tps = seq.get_tick_resolution().numerator // 24
    cuts = seq.add_track(unreal.MovieSceneCameraCutTrack)
    actor = EAS.spawn_actor_from_object(MESH, unreal.Vector(0, 0, -10000))
    actor.set_actor_label("NEXUS_" + sc["id"])
    char = seq.add_possessable(actor)
    anim = seq.add_possessable(actor.skeletal_mesh_component).add_track(unreal.MovieSceneSkeletalAnimationTrack)
    char_keys, start = [], 0
    add_audio(seq, sc["music"], 0, total, "Music")
    for s in sc["shots"]:
        n, off = s["frames"], OFF[s["level"]]
        cam = EAS.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(0, 0, 0))
        cam.set_actor_label(s["id"])
        cc = cam.get_cine_camera_component()
        cc.set_editor_property("current_focal_length", float(s["lens"]))
        back = cc.get_editor_property("filmback")
        back.sensor_width, back.sensor_height = 36.0, 20.25
        cc.set_editor_property("filmback", back)
        focus = cc.get_editor_property("focus_settings")
        focus.focus_method = unreal.CameraFocusMethod.DISABLE
        cc.set_editor_property("focus_settings", focus)
        bind = seq.add_possessable(cam)
        samples = []
        for i in list(range(0, n - 1, 8)) + [n - 1]:
            u = i / (n - 1)
            e = u * u * (3 - 2 * u)
            c = [s["cam"][0][k] + (s["cam"][1][k] - s["cam"][0][k]) * e for k in range(3)]
            t = [s["target"][0][k] + (s["target"][1][k] - s["target"][0][k]) * e for k in range(3)]
            if s["rel"]:
                ap, rz = actor_pos(s, u)
                a = math.radians(rz)
                rot = lambda v: [v[0] * math.cos(a) - v[1] * math.sin(a) + ap[0], v[0] * math.sin(a) + v[1] * math.cos(a) + ap[1], v[2] + ap[2]]
                c, t = rot(c), rot(t)
            c, t = pos(c, off), pos(t, off)
            samples.append((start + i, c, unreal.MathLibrary.find_look_at_rotation(c, t)))
        keys(bind, samples)
        cut = cuts.add_section()
        cut.set_range(start, start + n)
        bid = unreal.MovieSceneObjectBindingID()
        bid.set_editor_property("guid", bind.get_id())
        cut.set_camera_binding_id(bid)
        if s["actor"] != "-":
            parts = s["actor"].split(":")
            clip = next((a for k, a in ANIMS.items() if CLIP[parts[0]] in k), None)
            if clip:
                sec = anim.add_section()
                sec.set_range(start, start + n)
                prm = sec.get_editor_property("params")
                prm.set_editor_property("animation", clip)
                if len(parts) > 1:
                    a0, a1 = map(int, parts[1].split("-"))
                    prm.set_editor_property("start_frame_offset", unreal.FrameNumber(a0 * tps))
                    prm.set_editor_property("play_rate", (a1 - a0) / n)
                sec.set_editor_property("params", prm)
            for i in list(range(0, n - 1, 8)) + [n - 1]:
                ap, rz = actor_pos(s, i / (n - 1))
                char_keys.append((start + i, pos(ap, off), unreal.Rotator(roll=0, pitch=0, yaw=-rz)))
        else:
            far = unreal.Vector(0, 0, -100000)
            char_keys += [(start, far, unreal.Rotator()), (start + n - 1, far, unreal.Rotator())]
        for l in s["lines"]:
            f = start + round(l["offset"] * 24)
            add_audio(seq, l["file"], f, math.ceil(l["dur"] * 24), "Dialogue")
            unreal.MovieSceneSequenceExtensions.add_marked_frame(seq, unreal.MovieSceneMarkedFrame(frame_number=unreal.FrameNumber(f * tps), label=l["en"][:60]))
        for x in s["sfx"]:
            add_audio(seq, x["file"], start + round(x["offset"] * 24), round(x["dur"] * 24), "SFX", x["gain"])
        start += n
    keys(char, char_keys)
    LIB.save_loaded_asset(seq)
    return seq, total

# 3. master sequence
built = [build_scene(sc) for sc in EP["scenes"]]
master = new_seq("MASTER_PROJECT_GENESIS", "/Game/NEXUS01/Master", sum(t for _, t in built))
track = master.add_track(unreal.MovieSceneSubTrack)
f = 0
for seq, total in built:
    sec = track.add_section()
    sec.set_sequence(seq)
    sec.set_range(f, f + total)
    f += total
LIB.save_loaded_asset(master)
LES.save_current_level()
unreal.log("NEXUS-01 Episode 001 selesai dibangun. Periksa Output Log.")
