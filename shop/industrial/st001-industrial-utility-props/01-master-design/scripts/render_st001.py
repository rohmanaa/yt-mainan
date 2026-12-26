"""Renders: 8K catalog, orthographic reference sheets (A-F), modular fit test. Usage: render_st001.py catalog|ortho|fit"""
import bpy, json, math, os, sys, tempfile
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageDraw, ImageFont, ImageCms
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BLEND = f"{ROOT}/ST001_Master_Design.blend"; TMP = tempfile.mkdtemp()
man = json.load(open(f"{ROOT}/ST001_Asset_Manifest_Draft.json"))
BG, INK, MUTED, ACC = (28, 33, 40), (240, 242, 245), (160, 170, 182), (242, 179, 0)
ICC = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
def font(px, bold=False):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", px)
def save(img, name):
    img.convert("RGB").save(f"{ROOT}/renders/{name}", quality=96, subsampling=0, dpi=(300, 300), icc_profile=ICC); print("saved", name, img.size)
def render(sc, w, h, samples):
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = w, h, samples
    sc.render.film_transparent = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = f"{TMP}/r.png"; bpy.context.window.scene = sc; bpy.ops.render.render(write_still=True, scene=sc.name)
    return Image.open(sc.render.filepath).convert("RGBA")
def onbg(img, color=BG):
    b = Image.new("RGBA", img.size, color+(255,)); b.alpha_composite(img); return b
def text_c(d, xy, s, f, fill): d.text(xy, s, font=f, fill=fill, anchor="ma")

def catalog():
    bpy.ops.wm.open_mainfile(filepath=BLEND); sc = bpy.data.scenes["ST001_Catalog"]
    W, H = 7680, 4320
    # 4 tiles of 3840x2160: a single 33 MP render runs out of memory on an 8 GB machine
    cam = sc.camera; full = cam.data.ortho_scale; home = cam.location.copy(); img = Image.new("RGBA", (W, H))
    for ix, iz in ((0, 0), (1, 0), (0, 1), (1, 1)):
        cam.data.ortho_scale = full/2
        cam.location = home + Vector(((ix-.5)*full/2, 0, (.5-iz)*full*H/W/2))
        img.paste(render(sc, W//2, H//2, 24), (ix*W//2, iz*H//2))
    cam.data.ortho_scale = full; cam.location = home; sc.render.resolution_x, sc.render.resolution_y = W, H
    img = onbg(img); d = ImageDraw.Draw(img)
    d.text((110, 70), "ST001  INDUSTRIAL UTILITY PROPS PACK", font=font(130, True), fill=INK)
    d.text((110, 240), "Stage 01 Master Design Foundation  |  PROXY BLOCKOUT (not final models)  |  display sizes not to scale  |  dimensions proposed, W x D x H mm",
           font=font(58), fill=ACC)
    bpy.context.view_layer.update()
    for a in man["assets"]:
        o = bpy.data.objects[f"CAT_{a['asset_id']}"]
        pts = [world_to_camera_view(sc, sc.camera, o.matrix_world @ Vector(c)) for c in o.bound_box]
        g = "ABCDEF".index(a["asset_id"][0]); row = g//2
        cx = (min(p.x for p in pts)+max(p.x for p in pts))/2*W
        y = H/2 - ((1-row)*1.32+.08)*W/10.8 + .40*W/10.8 + 45  # fixed baseline under each catalog row
        text_c(d, (cx, y), a["asset_id"], font(60, True), ACC)
        text_c(d, (cx, y+72), a["asset_name"], font(38), INK)
        text_c(d, (cx, y+122), f"{a['width_x_mm']} x {a['depth_y_mm']} x {a['height_z_mm']}", font(36), MUTED)
    save(img, "ST001_Catalog_8K.jpg")

def ortho():
    bpy.ops.wm.open_mainfile(filepath=BLEND); sc = bpy.data.scenes["ST001_Assets"]
    views = ("Front", "Side", "Top", "Back"); cell = 620
    for g in "ABCDEF":
        items = [a for a in man["assets"] if a["asset_id"][0] == g]
        sheet = Image.new("RGB", (330+cell*4, 190+cell*5), (246, 247, 249)); d = ImageDraw.Draw(sheet)
        d.text((40, 30), f"ST001 Orthographic Reference - Group {g}: {items[0]['category']}", font=font(46, True), fill=BG)
        d.text((40, 95), "Proxy blockout. Each row has its own scale. Dimensions in mm (proposed).", font=font(26), fill=(90, 98, 110))
        for i, v in enumerate(views): text_c(d, (330+cell*i+cell//2, 145), v, font(32, True), BG)
        for r, a in enumerate(items):
            target = bpy.data.objects[a["object_name"]]
            for o in sc.objects:
                if o.type == "MESH": o.hide_render = o != target and o.parent != target
            co = [target.matrix_world @ Vector(c) for c in target.bound_box]
            mid = sum(co, Vector())/8
            span = max(a["width_x_mm"], a["depth_y_mm"], a["height_z_mm"])/1000*1.18
            y0 = 190+cell*r
            d.line((0, y0, sheet.width, y0), fill=(200, 204, 210), width=2)
            d.text((30, y0+220), a["asset_id"], font=font(44, True), fill=BG)
            words, lines = a["asset_name"].split(), [""]
            for w in words:
                t = (lines[-1]+" "+w).strip()
                if d.textlength(t, font=font(24)) > 280: lines.append(w)
                else: lines[-1] = t
            for k, t in enumerate(lines): d.text((30, y0+285+k*32), t, font=font(24), fill=BG)
            d.text((30, y0+370), f"W {a['width_x_mm']}\nD {a['depth_y_mm']}\nH {a['height_z_mm']}", font=font(26), fill=(90, 98, 110))
            for i, v in enumerate(views):
                cam = bpy.data.objects[f"CAM_Ortho_{v}"]
                dirv = {"Front": (0, -1, 0), "Back": (0, 1, 0), "Side": (1, 0, 0), "Top": (0, 0, 1)}[v]
                cam.location = mid + Vector(dirv)*12; cam.data.ortho_scale = span; sc.camera = cam
                im = onbg(render(sc, cell, cell, 8), (246, 247, 249)); sheet.paste(im.convert("RGB"), (330+cell*i, y0+1))
        save(sheet, f"ST001_Ortho_{g}.jpg")

def fit():
    path = open(f"{tempfile.gettempdir()}/st001_fit.txt").read()
    bpy.ops.wm.open_mainfile(filepath=path); sc = bpy.data.scenes["FIT"]
    bpy.context.window.scene = sc; bpy.context.view_layer.update()
    sc.world = bpy.data.worlds["Catalog"]
    for o in bpy.data.scenes["ST001_Catalog"].objects:
        if o.type == "LIGHT": sc.collection.objects.link(o)
    pts = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == "MESH" for c in o.bound_box]
    mid = Vector([(min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in range(3)])
    c = bpy.data.cameras.new("fitcam"); c.type = "ORTHO"; cam = bpy.data.objects.new("fitcam", c); sc.collection.objects.link(cam)
    dirv = Vector((-.35, -1, .45)).normalized(); cam.location = mid+dirv*15
    cam.rotation_euler = (-dirv).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted(); q = [inv @ p for p in pts]
    w = max(p.x for p in q)-min(p.x for p in q); h = max(p.y for p in q)-min(p.y for p in q)
    c.ortho_scale = max(w*1.08, h*16/9*1.25)
    cx = (max(p.x for p in q)+min(p.x for p in q))/2; cy = (max(p.y for p in q)+min(p.y for p in q))/2
    cam.location += cam.matrix_world.to_3x3() @ Vector((cx, cy, 0))
    sc.render.engine = "CYCLES"; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"
    img = onbg(render(sc, 3840, 2160, 32)); d = ImageDraw.Draw(img)
    d.text((80, 60), "ST001 Modular Fit Test - C01-C05, D01-D05 snapped by socket transforms only", font=font(62, True), fill=INK)
    d.text((80, 150), "Proxy blockout. Provisional DN100 PN16 line, C04 reducer to DN80, gauge on C01 G1/2 boss.", font=font(40), fill=ACC)
    save(img, "ST001_Modular_Fit_Test.jpg")

{"catalog": catalog, "ortho": ortho, "fit": fit}[sys.argv[1]]()
