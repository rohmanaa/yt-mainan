"""Stage 6 - muat GLB Stage 5, bagi ke texture set, unwrap UV, pack atlas."""
import json, struct, math, re
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

SETS = {'skin': 2048, 'eyes': 1024, 'hair': 2048, 'cloth': 2048, 'gear': 2048, 'metal': 1024}
PAD = 6


def read_glb(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    binary = b[28 + n:]
    return j, binary


def accessor(j, binary, i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    t, c = CT[a['componentType']], NC[a['type']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    size = t().itemsize * c
    stride = v.get('byteStride', size)
    if stride == size:
        arr = np.frombuffer(binary, t, a['count'] * c, off).reshape(a['count'], c)
    else:
        raw = np.frombuffer(binary, np.uint8, stride * (a['count'] - 1) + size, off)
        arr = np.stack([np.frombuffer(raw[k * stride:k * stride + size].tobytes(), t) for k in range(a['count'])])
    return arr.copy()


def classify(name, mat):
    """return (texture set, surface kind)"""
    n = name[5:]
    if mat == 'Thread':
        return ('cloth' if re.search('Pants|Jacket|Hem|Back|Sleeve', n) else 'gear'), 'thread'
    if mat == 'Skin':
        return 'skin', 'skin'
    if mat == 'Lip':
        return 'skin', 'lip'
    if mat == 'Sclera':
        return 'eyes', 'sclera'
    if mat == 'Eye':
        return 'eyes', 'iris'
    if 'Pupil' in n:
        return 'eyes', 'pupil'
    if 'EyeGlint' in n:
        return 'eyes', 'glint'
    if mat == 'Hair':
        return 'hair', 'hair'
    if 'UpperLid' in n or 'Lash' in n:
        return 'hair', 'lash'
    if mat == 'Gold':
        return 'metal', 'gold'
    if mat == 'Lens':
        return 'metal', 'lens'
    if mat == 'EyeHighlight':
        return 'metal', ('emblem' if 'Emblem' in n else 'glint')
    if re.match('F0[456]|D_(Tread|Heel|ToeBumper|Laces|Boot)', n):
        if mat == 'White':
            return 'gear', 'boot_white'
        if mat == 'Blue':
            return 'gear', 'boot_blue'
        if mat == 'Leather':
            return 'gear', 'rubber'
        return 'gear', 'synth_black'
    if re.match('A0[45]|D_(Glove|Knuckle)', n):
        return 'gear', ('synth_black' if mat == 'Black' else 'glove_leather')
    if mat in ('Leather', 'Brown'):
        return 'gear', ('leather_brown' if mat == 'Brown' else 'leather')
    if mat == 'White':
        return 'cloth', 'cloth_white'
    if mat == 'Blue':
        return 'cloth', 'cloth_blue'
    if re.match('L0|F03|D_Cargo', n):
        return 'cloth', 'pants'
    return 'cloth', 'cloth_black'


KINDS = ['skin', 'lip', 'sclera', 'iris', 'pupil', 'glint', 'hair', 'lash', 'gold', 'lens', 'emblem', 'boot_white',
         'boot_blue', 'rubber', 'synth_black', 'glove_leather', 'leather', 'leather_brown', 'cloth_white',
         'cloth_blue', 'cloth_black', 'pants', 'thread']


def load(path):
    j, binary = read_glb(path)
    prims = []
    for ni, nd in enumerate(j['nodes']):
        if 'mesh' not in nd:
            continue
        for k in ('translation', 'rotation', 'scale', 'matrix'):
            assert k not in nd or np.allclose(nd[k], {'translation': 0, 'rotation': [0, 0, 0, 1], 'scale': 1}.get(k, np.eye(4).ravel()), atol=1e-6), nd['name']
        for pr in j['meshes'][nd['mesh']]['primitives']:
            a = pr['attributes']
            mat = j['materials'][pr['material']]['name']
            s, kind = classify(nd['name'], mat)
            p = accessor(j, binary, a['POSITION']).astype(np.float64)
            tri = accessor(j, binary, pr['indices']).astype(np.int64).reshape(-1, 3)
            prims.append(dict(name=nd['name'], set=s, kind=kind, P=p,
                              N=accessor(j, binary, a['NORMAL']).astype(np.float64),
                              J=accessor(j, binary, a['JOINTS_0']), W=accessor(j, binary, a['WEIGHTS_0']).astype(np.float32),
                              T=tri))
    return j, binary, prims


def tri_overlap(a, b):
    """SAT 2D; True bila interior dua segitiga benar-benar tumpang tindih."""
    for t, o in ((a, b), (b, a)):
        for i in range(3):
            x0, y0 = t[i]
            x1, y1 = t[(i + 1) % 3]
            nx, ny = y1 - y0, x0 - x1
            L = math.hypot(nx, ny)
            if L < 1e-12:
                continue
            nx /= L
            ny /= L
            pa = [nx * x + ny * y for x, y in t]
            pb = [nx * x + ny * y for x, y in o]
            if min(pa) >= max(pb) - 2e-5 or min(pb) >= max(pa) - 2e-5:
                return False
    return True


def charts_of(pr):
    P, T = pr['P'], pr['T']
    _, weld = np.unique(np.round(P, 6), axis=0, return_inverse=True)
    weld = weld.ravel()
    W = weld[T]
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    area = np.linalg.norm(fn, axis=1)
    fn = fn / np.maximum(area, 1e-20)[:, None]
    edges = {}
    for f, t in enumerate(W):
        for i in range(3):
            edges.setdefault(tuple(sorted((t[i], t[(i + 1) % 3]))), []).append(f)
    adj = [set() for _ in T]
    for fs in edges.values():
        for f in fs:
            adj[f].update(g for g in fs if g != f)
    done = np.zeros(len(T), bool)
    out = []
    cos_max = math.cos(math.radians(62))
    for seed in np.argsort(-area, kind='stable'):
        if done[seed]:
            continue
        n = fn[seed] if area[seed] > 1e-14 else np.array([0, 0, 1.0])
        ref = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([0, 0, -1.0])
        u = np.cross(ref, n)
        u /= np.linalg.norm(u)
        v = np.cross(u, n)  # v ke bawah (origin UV glTF kiri-atas)
        faces, uvs, grid = [], [], {}
        cell = max(math.sqrt(area.mean()) * 1.5, 1e-4)
        queue = [int(seed)]
        seen = {int(seed)}
        while queue:
            f = queue.pop(0)
            if done[f] or (faces and fn[f] @ n < cos_max):
                continue
            q = [(float(P[i] @ u), float(P[i] @ v)) for i in T[f]]
            xs = [p[0] for p in q]
            ys = [p[1] for p in q]
            keys = [(a, b) for a in range(int(math.floor(min(xs) / cell)), int(math.floor(max(xs) / cell)) + 1)
                    for b in range(int(math.floor(min(ys) / cell)), int(math.floor(max(ys) / cell)) + 1)]
            cand = set()
            for k in keys:
                cand.update(grid.get(k, ()))
            if any(tri_overlap(q, uvs[c]) for c in cand):
                continue
            for k in keys:
                grid.setdefault(k, []).append(len(faces))
            faces.append(f)
            uvs.append(q)
            done[f] = True
            for g in sorted(adj[f]):
                if not done[g] and g not in seen:
                    seen.add(g)
                    queue.append(g)
        uv = np.array(uvs)  # F,3,2 (meter)
        # putar ke bounding box minimum
        pts = uv.reshape(-1, 2)
        best = None
        for ang in np.linspace(0, math.pi / 2, 19)[:-1]:
            c, s = math.cos(ang), math.sin(ang)
            r = pts @ np.array([[c, s], [-s, c]])
            e = r.max(0) - r.min(0)
            if best is None or e[0] * e[1] < best[0]:
                best = (e[0] * e[1], r, e)
        _, r, e = best
        r = r - r.min(0)
        if e[1] > e[0]:
            r = np.stack([r[:, 1], e[0] - r[:, 0]], 1)
            e = e[::-1]
        out.append(dict(faces=np.array(faces), uv=r.reshape(-1, 3, 2), ext=e))
    return out


def shelf(sizes, W):
    order = sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0]))
    pos = [None] * len(sizes)
    shelves = []  # [y, height, x]
    top = 0
    for i in order:
        w, h = sizes[i]
        if w > W or h > W:
            return None
        for s in shelves:
            if h <= s[1] and s[2] + w <= W:
                pos[i] = (s[2], s[0])
                s[2] += w
                break
        else:
            if top + h > W:
                return None
            shelves.append([top, h, w])
            pos[i] = (0, top)
            top += h
    return pos


def unwrap(prims):
    """isi pr['uv'] (T,3,2) 0..1 origin kiri-atas, dan pr['chart'] per segitiga."""
    info = {}
    for name, res in SETS.items():
        group = [p for p in prims if p['set'] == name]
        charts = []
        for p in group:
            p['uv'] = np.zeros((len(p['T']), 3, 2))
            p['chart'] = np.zeros(len(p['T']), int)
            if p['kind'] == 'thread':
                continue
            for c in charts_of(p):
                c['prim'] = p
                charts.append(c)
        # skala texel; wajah, mata diberi prioritas
        for c in charts:
            boost = 1.0
            if c['prim']['name'] in ('AREN_H01_Head', 'AREN_H01_Nose'):
                boost = 1.5
            c['boost'] = boost
        lo, hi = 10.0, 60000.0
        swatch = 24
        for _ in range(30):
            mid = (lo + hi) / 2
            sizes = [(int(math.ceil(c['ext'][0] * mid * c['boost'])) + PAD, int(math.ceil(c['ext'][1] * mid * c['boost'])) + PAD) for c in charts]
            sizes.append((swatch + PAD, swatch + PAD))
            if shelf(sizes, res) is None:
                hi = mid
            else:
                lo = mid
                best = (mid, sizes, shelf(sizes, res))
        scale, sizes, pos = best
        for i, (c, (x, y)) in enumerate(zip(charts, pos)):
            px = c['uv'] * scale * c['boost'] + np.array([x + PAD / 2, y + PAD / 2])
            c['prim']['uv'][c['faces']] = px / res
            c['prim']['chart'][c['faces']] = i
        sx, sy = pos[-1]
        for p in group:
            if p['kind'] == 'thread':
                base = np.array([[4, 4], [20, 4], [4, 20]]) + np.array([sx, sy])
                p['uv'][:] = base / res
                p['chart'][:] = len(charts)
        info[name] = dict(resolution=res, charts=len(charts), texel_per_cm=round(scale / 100, 1),
                          swatch=[int(sx), int(sy), swatch], triangles=int(sum(len(p['T']) for p in group)))
        print(name, info[name], flush=True)
    return info
