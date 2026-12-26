"""Clay review renders (Cycles CPU) from the saved Stage 03 blend + labelled sheets.
Run: python render_stage03.py views|exploded|assembly|closeups|sheets [IDs]"""
import os, sys, math, json
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
R = f"{OUT}/renders"
man = json.load(open(f"{OUT}/ST001_Stage03_Component_Manifest.json"))
NAMES = {a["asset_id"]: a for a in man["assets"]}
COMPLEX = "A01 A02 A03 A04 A05 B01 D01 D02 D03 D05 E04 E05 F02 F04".split()
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(n):
    return ImageFont.truetype(FONT, n) if os.path.exists(FONT) else ImageFont.load_default(n)


def setup():
    bpy.ops.wm.open_mainfile(filepath=f"{OUT}/ST001_Stage03_Primary_Modeling.blend")
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("W"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.75, .77, .8, 1); bg.inputs["Strength"].default_value = .75
    sc.world = w
    for n, e, rx, rz in (("Key", 2.2, 48, -35), ("Fill", .7, 65, 55)):
        l = bpy.data.lights.new(n, "SUN"); l.energy = e; l.angle = math.radians(20)
        o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"
    return sc, cam


def meshes(aid):
    return [o for o in bpy.data.objects[NAMES[aid]["root_object"]].children if o.type == "MESH"]


def show(objs):
    keep = {o.name for o in objs}
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o.name not in keep


def shoot(sc, cam, objs, direction, path, w=900, h=900, margin=1.1, focus=None, span=None):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    d = Vector(direction).normalized()
    q = d.to_track_quat("Z", "Y")
    inv = q.inverted()
    loc = [inv @ p for p in pts]
    lo = Vector([min(p[i] for p in loc) for i in range(3)]); hi = Vector([max(p[i] for p in loc) for i in range(3)])
    c = q @ ((lo + hi) / 2)
    ex, ey = hi.x - lo.x, hi.y - lo.y
    scale = max(ex, ey * w / h) * margin if w >= h else max(ex * h / w, ey) * margin
    if focus is not None:
        c, scale = Vector(focus), span
    cam.location = c + d * 20
    cam.rotation_euler = q.to_euler()
    cam.data.ortho_scale = scale
    cam.data.clip_start, cam.data.clip_end = .01, 100
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


TQ = (-.62, -1, .55)


def label(img, text, sub=""):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 46], fill=(28, 32, 38))
    d.text((14, 9), text, font=font(24), fill=(255, 255, 255))
    if sub:
        d.text((img.width - 14, 14), sub, font=font(17), fill=(190, 198, 208), anchor="ra")
    return img


def views(ids):
    sc, cam = setup()
    for aid in ids:
        obs = meshes(aid); show(obs)
        shoot(sc, cam, obs, TQ, f"{R}/three_quarter/{aid}.jpg", margin=1.14)
        for n, d in (("front", (0, -1, 0)), ("side", (1, 0, 0)), ("top", (0, 0, 1))):
            shoot(sc, cam, obs, d, f"{R}/_tmp/{aid}_{n}.jpg", 640, 640, 1.16)
        dm = NAMES[aid]["dimensions_mm"]
        tiles = [Image.open(f"{R}/_tmp/{aid}_{n}.jpg") for n in ("front", "side", "top")]
        sheet = Image.new("RGB", (1920, 686), (28, 32, 38))
        for i, (t, n) in enumerate(zip(tiles, ("FRONT", "SIDE (+X)", "TOP"))):
            sheet.paste(t, (i * 640, 46))
            ImageDraw.Draw(sheet).text((i * 640 + 14, 56), n, font=font(20), fill=(30, 30, 30))
        label(sheet, f"{aid}  {NAMES[aid]['asset_name']}", f"X {dm['width_x']}  Y {dm['depth_y']}  Z {dm['height_z']} mm (proposed)")
        sheet.save(f"{R}/orthographic/{aid}_ortho.jpg", quality=88)
        print("views", aid, flush=True)


def exploded(ids):
    sc, cam = setup()
    for aid in ids:
        obs = meshes(aid); show(obs)
        bpy.context.view_layer.update()
        cent = {o: sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8 for o in obs}
        mid = sum(cent.values(), Vector()) / len(cent)
        size = max((c - mid).length for c in cent.values()) or .2
        saved = {o: o.location.copy() for o in obs}
        order = sorted(obs, key=lambda o: (cent[o] - mid).length)
        for i, o in enumerate(order):
            v = cent[o] - mid
            # radial spread plus a small push toward the viewer side so coaxial parts separate
            push = v * 1.0
            if v.length < size * .25:
                push += Vector((0, -1, .6)).normalized() * size * (.35 + .12 * i)
            o.location = saved[o] + push
        shoot(sc, cam, obs, TQ, f"{R}/exploded/{aid}_exploded.jpg", 1200, 1000, 1.1)
        for o, l in saved.items():
            o.location = l
        label(Image.open(f"{R}/exploded/{aid}_exploded.jpg"), f"{aid}  {NAMES[aid]['asset_name']} - exploded", f"{len(obs)} component objects").save(f"{R}/exploded/{aid}_exploded.jpg", quality=88)
        print("exploded", aid, flush=True)


def assembly():
    sc, cam = setup()
    O = bpy.data.objects
    sock = lambda aid, p: O[f"SOCKET_{aid}_{p}"].matrix_local
    nodes, made = {}, []

    def add(key, aid, mw, gauge=False):
        nodes[key] = (aid, mw)
        for o in meshes(aid):
            if gauge and o.name.endswith("GaugePlug"):
                continue
            c = bpy.data.objects.new(f"ASM_{key}_{o.name}", o.data); sc.collection.objects.link(c)
            c.matrix_world = mw @ o.matrix_local; made.append(c)

    def mate(pk, port, key, aid, mine):
        a, mw = nodes[pk]
        add(key, aid, mw @ sock(a, port) @ Matrix.Rotation(math.pi, 4, "Z") @ sock(aid, mine).inverted())

    add("C01", "C01", Matrix.Identity(4), True)
    for args in (("C01", "P2", "D01", "D01", "P1"), ("D01", "P2", "C03", "C03", "P1"), ("C03", "P3", "D03", "D03", "INLET"),
                 ("C03", "P2", "D02", "D02", "P1"), ("D02", "P2", "D05", "D05", "P1"), ("D05", "P2", "C05", "C05", "P1"),
                 ("C05", "P2", "C04", "C04", "P1"), ("C05", "P3", "C02", "C02", "P1"), ("C02", "P2", "C01b", "C01", "P1"),
                 ("C01", "GAUGE", "D04", "D04", "STEM")):
        mate(*args)
    show(made)
    for name, d in (("assembly_three_quarter", (-.35, -1, .35)), ("assembly_front", (0, -1, 0))):
        shoot(sc, cam, made, d, f"{R}/assembly/{name}.jpg", 1920, 1000, 1.06)
        label(Image.open(f"{R}/assembly/{name}.jpg"), "Modular pipe / valve test line - socket mated", "C01 D01 C03 D03 D02 D05 C05 C04 C02 C01 + D04").save(f"{R}/assembly/{name}.jpg", quality=90)


# (file, asset, parts to show (None = all), parts to frame, view direction, caption)
CLOSE = [
    ("A01_flanges", "A01", None, ["Flange_Suction", "Flange_Discharge", "SuctionNozzle", "DischargeNeck"], (-.5, -1, .45), "A01 suction + discharge flanges on nozzles"),
    ("A05_fan", "A05", None, ["Blades", "HubMotor", "GuardSpokes"], (-.45, -1, .2), "A05 blades on hub motor, motor held by guard spokes"),
    ("B05_conduits", "B05", None, ["CableConduits", "ConduitClamps"], (-.5, -1, .5), "B05 conduits held by clamp rail to cabinet frame"),
    ("D05_flanges", "D05", None, ["Flange_P1", "MeterBody", "Flange_P2"], (-.5, -1, .4), "D05 flanges on meter body"),
    ("E01_flanges", "E01", None, ["Nozzle_Top", "Flange_Top", "Nozzle_Side", "Flange_Side"], (-.3, -1, .35), "E01 top and side flanges on nozzles"),
    ("E02_ladder", "E02", None, ["LadderBrackets"], (-1, -.55, .35), "E02 ladder mounted to shell by brackets"),
    ("E02_flanges", "E02", None, ["Flange_End", "Nozzle_End", "Flange_Top"], (.8, -1, .45), "E02 end and top flanges on nozzles"),
    ("E04_flanges", "E04", None, ["Flange_In", "Flange_Out", "Nozzle_In", "Nozzle_Out"], (-.3, -1, .3), "E04 inlet and outlet flanges"),
    ("E05_connections", "E05", None, ["Header_Out", "OutletBranches", "VesselSupports", "Flange_Out", "Skid"], (-.45, 1, .3), "E05 rear: header, branches, supports, skid"),
    ("E05_panel", "E05", None, ["ControlBox", "PanelPost"], (.6, -1, .3), "E05 control box on post, post on skid"),
    ("F02_lamps", "F02", None, ["LampHousing_L", "LampHousing_R", "Crossbar"], (-.35, -1, .25), "F02 lamp housings and lenses"),
    ("F03_symbol", "F03", None, ["Door", "WarningSymbol"], (-.3, -1, .15), "F03 warning symbol: flush decal placeholder"),
    ("C01_gauge_boss", "C01", None, ["GaugeBoss", "GaugePlug"], (-.5, -1, .6), "C01 G1/2 boss with removable plug"),
]


def closeups():
    sc, cam = setup()
    for name, aid, _, frame, d, cap in CLOSE:
        obs = meshes(aid); show(obs)
        fr = [o for o in obs if o.name.split("_", 3)[3] in frame]
        shoot(sc, cam, fr, d, f"{R}/closeups/{name}.jpg", 1000, 800, 1.3)
        label(Image.open(f"{R}/closeups/{name}.jpg"), cap).save(f"{R}/closeups/{name}.jpg", quality=88)
        print("close", name, flush=True)


def sheets():
    def grid(ids, cols, title, path, cell=600):
        rows = math.ceil(len(ids) / cols)
        img = Image.new("RGB", (cols * cell, rows * cell + 46), (28, 32, 38))
        for i, aid in enumerate(ids):
            t = Image.open(f"{R}/three_quarter/{aid}.jpg").resize((cell, cell), Image.LANCZOS)
            d = ImageDraw.Draw(t)
            d.text((12, cell - 34), f"{aid}  {NAMES[aid]['asset_name']}", font=font(max(16, cell // 30)), fill=(25, 25, 25))
            img.paste(t, ((i % cols) * cell, 46 + (i // cols) * cell))
        label(img, title, "Stage 03 primary modeling - clay review (each tile framed separately, not to scale)").save(path, quality=90)
    grid(list(NAMES), 5, "ST001 Industrial Utility Props - 30 assets", f"{R}/ST001_Overview_30_Assets.jpg", 520)
    for g, n in zip("ABCDEF", ("Industrial Machinery", "Electrical Systems", "Pipe Systems", "Valves & Instruments", "Tanks & Treatment", "Safety & Site Equipment")):
        grid([f"{g}0{i}" for i in range(1, 6)], 3, f"{g}. {n}", f"{R}/categories/ST001_Category_{g}.jpg", 700)


if __name__ == "__main__":
    for s in ("three_quarter", "orthographic", "exploded", "closeups", "assembly", "categories", "_tmp"):
        os.makedirs(f"{R}/{s}", exist_ok=True)
    mode, ids = sys.argv[1], sys.argv[2:]
    if mode == "views": views(ids or list(NAMES))
    elif mode == "exploded": exploded(ids or COMPLEX)
    elif mode == "assembly": assembly()
    elif mode == "closeups": closeups()
    elif mode == "sheets": sheets()
