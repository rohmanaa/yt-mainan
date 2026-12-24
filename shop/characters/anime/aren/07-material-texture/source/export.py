"""Stage 6 - ekspor GLB (2K dan 1K), FBX statis, layout UV, preview, data QC."""
import os, io, json, struct, zlib, math, subprocess, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import uv as U


def merged(prims, name):
    g = [p for p in prims if p['set'] == name]
    off = np.cumsum([0] + [len(p['vP']) for p in g])
    d = {k: np.concatenate([p[k] for p in g]) for k in ('vP', 'vN', 'vTg', 'vW', 'vUV', 'vJ', 'vWt')}
    d['vT'] = np.concatenate([p['vT'] + o for p, o in zip(g, off)])
    return d


# ---------- GLB ----------
def glb(path, j, binary, prims, texdir, res_div):
    old = j['nodes']
    keep = [i for i, n in enumerate(old) if 'mesh' not in n]
    assert all('children' not in n for n in old if 'mesh' in n)
    remap = {o: i for i, o in enumerate(keep)}
    nodes = [dict(old[i]) for i in keep]
    for n in nodes:
        if 'children' in n:
            n['children'] = [remap[c] for c in n['children'] if c in remap]
    mesh_old = next(i for i, n in enumerate(old) if 'mesh' in n)
    parent = next((i for i, n in enumerate(old) if mesh_old in n.get('children', [])), None)
    roots = [remap[c] for c in j['scenes'][0]['nodes'] if c in remap]
    out = bytearray()
    views, accs = [], []

    def view(data, target=None):
        while len(out) % 4:
            out.append(0)
        v = dict(buffer=0, byteOffset=len(out), byteLength=len(data))
        if target:
            v['target'] = target
        out.extend(data)
        views.append(v)
        return len(views) - 1

    def acc(a, typ, ct, target=34962, minmax=False):
        d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if minmax:
            d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        accs.append(d)
        return len(accs) - 1

    skin = dict(j['skins'][0])
    ibm = U.accessor(j, binary, skin['inverseBindMatrices']).astype(np.float32)
    skin['inverseBindMatrices'] = acc(ibm, 'MAT4', 5126, None)
    skin['joints'] = [remap[x] for x in skin['joints']]
    if 'skeleton' in skin:
        skin['skeleton'] = remap[skin['skeleton']]
    meshes, materials, images, textures = [], [], [], []

    def tex(name, suffix, res):
        im = Image.open(os.path.join(texdir, 'T_AREN_%s_%s.png' % (name.capitalize(), suffix)))
        if res_div > 1:
            im = im.resize((res // res_div,) * 2, Image.LANCZOS)
        b = io.BytesIO()
        im.save(b, 'PNG', optimize=True)
        images.append(dict(bufferView=view(b.getvalue()), mimeType='image/png', name='%s_%s' % (name, suffix)))
        textures.append(dict(source=len(images) - 1, sampler=0))
        return len(textures) - 1

    for name, res in U.SETS.items():
        d = merged(prims, name)
        bc, nm, orm = tex(name, 'BaseColor', res), tex(name, 'Normal', res), tex(name, 'ORM', res)
        materials.append(dict(name='M_AREN_' + name.capitalize(), doubleSided=True,
                              pbrMetallicRoughness=dict(baseColorTexture=dict(index=bc), metallicRoughnessTexture=dict(index=orm),
                                                        metallicFactor=1.0, roughnessFactor=1.0),
                              normalTexture=dict(index=nm), occlusionTexture=dict(index=orm)))
        W = d['vWt'] / np.maximum(d['vWt'].sum(1), 1e-9)[:, None]
        attrs = dict(POSITION=acc(d['vP'].astype(np.float32), 'VEC3', 5126, minmax=True),
                     NORMAL=acc(d['vN'].astype(np.float32), 'VEC3', 5126),
                     TANGENT=acc(np.concatenate([d['vTg'], d['vW'][:, None]], 1).astype(np.float32), 'VEC4', 5126),
                     TEXCOORD_0=acc(d['vUV'].astype(np.float32), 'VEC2', 5126),
                     JOINTS_0=acc(d['vJ'].astype(np.uint16), 'VEC4', 5123),
                     WEIGHTS_0=acc(W.astype(np.float32), 'VEC4', 5126))
        idx = acc(d['vT'].ravel().astype(np.uint32), 'SCALAR', 5125, 34963)
        meshes.append(dict(name='AREN_' + name.capitalize(), primitives=[dict(attributes=attrs, indices=idx, material=len(materials) - 1)]))
        nodes.append(dict(name='AREN_' + name.capitalize(), mesh=len(meshes) - 1, skin=0))
        if parent is None:
            roots.append(len(nodes) - 1)
        else:
            nodes[remap[parent]].setdefault('children', []).append(len(nodes) - 1)
    while len(out) % 4:
        out.append(0)
    doc = dict(asset=dict(version='2.0', generator='AREN stage6 pipeline'), scene=0, scenes=[dict(nodes=roots)], nodes=nodes,
               meshes=meshes, skins=[skin], materials=materials, images=images, textures=textures,
               samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)],
               accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(out))])
    js = json.dumps(doc, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(out)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A) + js)
        f.write(struct.pack('<II', len(out), 0x004E4942) + bytes(out))


# ---------- FBX 7.4 binary (statis) ----------
class L(int):
    pass


class N:
    def __init__(self, name, *props, c=None):
        self.name, self.props, self.c = name, props, list(c or [])


def prop(v):
    if isinstance(v, bool):
        return b'C' + struct.pack('<?', v)
    if isinstance(v, L):
        return b'L' + struct.pack('<q', v)
    if isinstance(v, int):
        return b'I' + struct.pack('<i', v)
    if isinstance(v, float):
        return b'D' + struct.pack('<d', v)
    if isinstance(v, str):
        b = v.encode()
        return b'S' + struct.pack('<I', len(b)) + b
    if isinstance(v, bytes):
        return b'R' + struct.pack('<I', len(v)) + v
    t = b'd' if v.dtype.kind == 'f' else b'i'
    z = zlib.compress(v.astype('<f8' if t == b'd' else '<i4').tobytes())
    return t + struct.pack('<III', len(v), 1, len(z)) + z


def emit(node, off):
    pb = b''.join(prop(p) for p in node.props)
    head = 13 + len(node.name)
    body = bytearray()
    pos = off + head + len(pb)
    for ch in node.c:
        b = emit(ch, pos)
        body += b
        pos += len(b)
    if node.c or not node.props:
        body += b'\0' * 13
        pos += 13
    return struct.pack('<IIIB', pos, len(node.props), len(pb), len(node.name)) + node.name.encode() + pb + bytes(body)


def P(name, t, label, flag, *v):
    return N('P', name, t, label, flag, *v)


def fbx(path, prims):
    objs, conns = [], []
    uid = [1000000]

    def new():
        uid[0] += 1
        return L(uid[0])
    for name in U.SETS:
        d = merged(prims, name)
        T = d['vT']
        C = name.capitalize()
        poly = T.copy()
        poly[:, 2] = -poly[:, 2] - 1
        uvs = d['vUV'].copy()
        uvs[:, 1] = 1 - uvs[:, 1]
        gid, mid, matid = new(), new(), new()
        objs.append(N('Geometry', gid, 'AREN_%s\x00\x01Geometry' % C, 'Mesh', c=[
            N('Vertices', d['vP'].ravel()), N('PolygonVertexIndex', poly.ravel()), N('GeometryVersion', 124),
            N('LayerElementNormal', 0, c=[N('Version', 101), N('Name', ''), N('MappingInformationType', 'ByPolygonVertex'),
                                          N('ReferenceInformationType', 'Direct'), N('Normals', d['vN'][T.ravel()].ravel())]),
            N('LayerElementUV', 0, c=[N('Version', 101), N('Name', 'UVMap'), N('MappingInformationType', 'ByPolygonVertex'),
                                      N('ReferenceInformationType', 'IndexToDirect'), N('UV', uvs.ravel()), N('UVIndex', T.ravel())]),
            N('LayerElementMaterial', 0, c=[N('Version', 101), N('Name', ''), N('MappingInformationType', 'AllSame'),
                                            N('ReferenceInformationType', 'IndexToDirect'), N('Materials', np.array([0]))]),
            N('Layer', 0, c=[N('Version', 100)] + [N('LayerElement', c=[N('Type', t), N('TypedIndex', 0)]) for t in
                                                    ('LayerElementNormal', 'LayerElementUV', 'LayerElementMaterial')])]))
        objs.append(N('Model', mid, 'AREN_%s\x00\x01Model' % C, 'Mesh', c=[N('Version', 232), N('Properties70'), N('Shading', True), N('Culling', 'CullingOff')]))
        objs.append(N('Material', matid, 'M_AREN_%s\x00\x01Material' % C, '', c=[
            N('Version', 102), N('ShadingModel', 'phong'), N('MultiLayer', 0),
            N('Properties70', c=[P('DiffuseColor', 'Color', '', 'A', 1.0, 1.0, 1.0), P('DiffuseFactor', 'Number', '', 'A', 1.0)])]))
        conns += [('OO', mid, L(0)), ('OO', gid, mid), ('OO', matid, mid)]
        for suffix, slot in (('BaseColor', 'DiffuseColor'), ('Normal', 'NormalMap'), ('Roughness', 'ShininessExponent'), ('Metallic', 'ReflectionFactor')):
            fn = 'textures/T_AREN_%s_%s.png' % (C, suffix)
            tn = 'T_AREN_%s_%s' % (C, suffix)
            tid, vid = new(), new()
            objs.append(N('Video', vid, tn + '\x00\x01Video', 'Clip', c=[N('Type', 'Clip'), N('FileName', fn), N('RelativeFilename', fn)]))
            objs.append(N('Texture', tid, tn + '\x00\x01Texture', '', c=[N('Type', 'TextureVideoClip'), N('Version', 202),
                          N('TextureName', tn + '\x00\x01Texture'), N('Media', tn + '\x00\x01Video'), N('FileName', fn), N('RelativeFilename', fn)]))
            conns += [('OO', vid, tid), ('OP', tid, matid, slot)]
    settings = [P('UpAxis', 'int', 'Integer', '', 1), P('UpAxisSign', 'int', 'Integer', '', 1), P('FrontAxis', 'int', 'Integer', '', 2),
                P('FrontAxisSign', 'int', 'Integer', '', 1), P('CoordAxis', 'int', 'Integer', '', 0), P('CoordAxisSign', 'int', 'Integer', '', 1),
                P('UnitScaleFactor', 'double', 'Number', '', 100.0)]
    types = {}
    for o in objs:
        types[o.name] = types.get(o.name, 0) + 1
    top = [N('FBXHeaderExtension', c=[N('FBXHeaderVersion', 1003), N('FBXVersion', 7400), N('Creator', 'AREN stage6')]),
           N('GlobalSettings', c=[N('Version', 1000), N('Properties70', c=settings)]),
           N('Definitions', c=[N('Version', 100), N('Count', len(objs) + 1), N('ObjectType', 'GlobalSettings', c=[N('Count', 1)])] +
             [N('ObjectType', k, c=[N('Count', v)]) for k, v in types.items()]),
           N('Objects', c=objs), N('Connections', c=[N('C', *c) for c in conns])]
    buf = bytearray(b'Kaydara FBX Binary  \x00\x1a\x00' + struct.pack('<I', 7400))
    for t in top:
        buf += emit(t, len(buf))
    buf += b'\0' * 13
    buf += bytes.fromhex('fabcab09d0c8d466b1761cfb1cf2800b') + b'\0' * 4
    buf += b'\0' * (16 - len(buf) % 16)
    buf += struct.pack('<I', 7400) + b'\0' * 120 + bytes.fromhex('f85a8c6adef5d97eece90ce3758f290b')
    open(path, 'wb').write(buf)


# ---------- layout UV ----------
def layouts(out, prims):
    d = os.path.join(out, 'uv-layout')
    os.makedirs(d, exist_ok=True)
    for name, res in U.SETS.items():
        S = 2048
        im = Image.new('RGB', (S, S), (16, 20, 30))
        dr = ImageDraw.Draw(im, 'RGBA')
        for p in prims:
            if p['set'] != name:
                continue
            for t, ch in zip(p['uv'], p['chart']):
                col = tuple(int(255 * v) for v in colorsys.hsv_to_rgb((ch * .618) % 1, .6, 1))
                dr.polygon([tuple(x) for x in t * S], fill=col + (60,), outline=col + (255,))
        im.save(os.path.join(d, 'UV_AREN_%s.png' % name.capitalize()), optimize=True)


# ---------- preview ----------
def font(sz):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', sz)


def sheet(path, items, cols, cell, title):
    w, h = cell
    rows = math.ceil(len(items) / cols)
    im = Image.new('RGB', (cols * w, rows * h + 56), (12, 16, 26))
    d = ImageDraw.Draw(im)
    d.text((18, 14), title, fill=(235, 240, 250), font=font(26))
    for i, (p, label) in enumerate(items):
        x, y = i % cols * w, i // cols * h + 56
        t = Image.open(p).convert('RGB')
        t.thumbnail((w - 6, h - 6), Image.LANCZOS)
        im.paste(t, (x + 3, y + 3))
        d.text((x + 14, y + h - 32), label, fill=(245, 248, 255), font=font(18), stroke_width=3, stroke_fill=(10, 12, 20))
    im.save(path, optimize=True)


def render(out, only=None):
    TMP = os.environ['AREN_TMP']
    pv = os.path.join(out, 'previews')
    os.makedirs(pv, exist_ok=True)
    jobs = []

    def shot(name, ang, at, height, res, rig=0, elev=0):
        a, e = math.radians(ang), math.radians(elev)
        eye = (at[0] + 3 * math.sin(a) * math.cos(e), at[1] + 3 * math.sin(e), at[2] + 3 * math.cos(a) * math.cos(e))
        jobs.append((name, eye, at, height, res, rig))
    F, Q = (800, 1200), (900, 900)
    for n, a in (('studio_front', 0), ('studio_34', 35), ('studio_side', 90), ('studio_back', 180)):
        shot(n, a, (0, .765, 0), 1.62, F)
    for n, rig in (('light_studio', 0), ('light_hard_side', 1), ('light_warm_top', 2)):
        shot(n, 25, (0, .765, 0), 1.62, F, rig)
    shot('close_face', 14, (0, 1.362, 0), .30, Q)
    shot('close_eye', 8, (.034, 1.330, .08), .070, Q)
    shot('close_hair', 140, (0, 1.40, 0), .30, Q, 0, 22)
    shot('close_jacket', 18, (.02, 1.055, 0), .32, Q)
    shot('close_back_emblem', 180, (-.14, .60, -.14), .24, Q)
    shot('close_pants', 28, (.10, .50, 0), .34, Q)
    shot('close_boot', 40, (.12, .12, -.03), .30, Q, 0, 10)
    shot('close_glove', 55, (.415, .84, 0), .18, Q)
    shot('close_goggles', 22, (0, 1.43, .08), .13, Q, 0, 8)
    if only:
        jobs = [x for x in jobs if x[0] in only]
    with open(os.path.join(TMP, 'jobs.txt'), 'w') as f:
        for name, eye, at, h, (W, H), rig in jobs:
            f.write('%s %f %f %f %f %f %f 0 %f %d %d %d\n' % ((os.path.join(TMP, name + '.ppm'),) + eye + at + (h, W, H, rig)))
    subprocess.run([os.path.join(TMP, 'rt'), 'render', os.path.join(TMP, 'mesh.bin'), TMP, os.path.join(TMP, 'jobs.txt')], check=True)
    for name, *_ in jobs:
        Image.open(os.path.join(TMP, name + '.ppm')).save(os.path.join(pv, name + '.png'), optimize=True)
    if only:
        return
    pj = lambda n: os.path.join(pv, n + '.png')
    sheet(os.path.join(pv, 'sheet_studio.png'), [(pj('studio_front'), 'Front'), (pj('studio_34'), '3/4'), (pj('studio_side'), 'Side'), (pj('studio_back'), 'Back')], 4, (480, 720), 'AREN - Stage 6 - Studio')
    sheet(os.path.join(pv, 'sheet_lighting.png'), [(pj('light_studio'), 'Studio 3 titik'), (pj('light_hard_side'), 'Samping keras'), (pj('light_warm_top'), 'Atas hangat')], 3, (600, 900), 'AREN - Uji pencahayaan')
    cl = ['face', 'eye', 'hair', 'jacket', 'back_emblem', 'pants', 'boot', 'glove', 'goggles']
    sheet(os.path.join(pv, 'sheet_closeups.png'), [(pj('close_' + c), c.replace('_', ' ')) for c in cl], 3, (600, 600), 'AREN - Close-up material')
    for suffix in ('BaseColor', 'Normal', 'ORM'):
        sheet(os.path.join(pv, 'sheet_tex_%s.png' % suffix), [(os.path.join(out, 'textures', 'T_AREN_%s_%s.png' % (n.capitalize(), suffix)), n) for n in U.SETS], 3, (512, 512), 'Texture set - ' + suffix)


def export_all(out, j, binary, prims, info):
    tdir = os.path.join(out, 'textures')
    glb(os.path.join(out, 'AREN_Textured_v04.glb'), j, binary, prims, tdir, 1)
    glb(os.path.join(out, 'AREN_Textured_v04_1K.glb'), j, binary, prims, tdir, 2)
    fbx(os.path.join(out, 'AREN_Textured_v04_static.fbx'), prims)
    layouts(out, prims)
    json.dump(info, open(os.path.join(out, 'quality_data.json'), 'w'), indent=1)
    render(out)
