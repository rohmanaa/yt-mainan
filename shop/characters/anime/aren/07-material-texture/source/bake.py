"""Stage 6 - bake tekstur PBR prosedural (posisi 3D -> texel), AO ray traced, ekspor GLB.
Jalankan: python3 bake.py   (butuh numpy, Pillow, g++)"""
import os, json, struct, subprocess, tempfile, math
import numpy as np
from PIL import Image
import uv as U

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
SRC = os.path.join(OUT, '..', '06-detailed-model', 'AREN_Detail_v03_LOD0.glb')
TMP = os.environ.get('AREN_TMP') or tempfile.mkdtemp()
os.makedirs(TMP, exist_ok=True)
SIDX = {n: i for i, n in enumerate(U.SETS)}


# ---------- noise ----------
def _hash(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 1442695041 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1103515245) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffff) / float(0xffffff)


def noise(p, seed=0):
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                r = r + w * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return r


def fbm(p, seed=0, oct=3):
    r, a, t = 0, 1.0, 0
    for o in range(oct):
        r = r + a * noise(p * 2 ** o, seed + o)
        t += a
        a *= 0.5
    return r / t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (np.asarray(b) - a) * t[:, None]


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


def l2s(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


# ---------- geometri ----------
def split_and_tangents(pr):
    """pecah vertex per chart, hitung tangent sesuai konvensi glTF."""
    T = pr['T']
    key = np.stack([T.ravel(), np.repeat(pr['chart'], 3)], 1)
    uniq, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    src = uniq[:, 0]
    P, N = pr['P'][src], pr['N'][src]
    UV = pr['uv'].reshape(-1, 2)[first]
    Tn = inv.reshape(-1, 3)
    if pr['kind'] == 'thread':  # swatch bersama: tangent arbitrer
        Tg = np.cross(N, [0.3, 0.9, 0.3])
        W = np.ones(len(P))
    else:
        e1, e2 = P[Tn[:, 1]] - P[Tn[:, 0]], P[Tn[:, 2]] - P[Tn[:, 0]]
        d1, d2 = UV[Tn[:, 1]] - UV[Tn[:, 0]], UV[Tn[:, 2]] - UV[Tn[:, 0]]
        det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
        det = np.where(np.abs(det) < 1e-14, 1e-14, det)
        tu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]
        tv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]
        Tg, Bv = np.zeros_like(P), np.zeros_like(P)
        area = np.linalg.norm(np.cross(e1, e2), axis=1)[:, None]
        for k in range(3):
            np.add.at(Tg, Tn[:, k], tu / np.maximum(np.linalg.norm(tu, axis=1), 1e-9)[:, None] * area)
            np.add.at(Bv, Tn[:, k], tv / np.maximum(np.linalg.norm(tv, axis=1), 1e-9)[:, None] * area)
    N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    Tg = Tg - N * (Tg * N).sum(1)[:, None]
    bad = np.linalg.norm(Tg, axis=1) < 1e-9
    Tg[bad] = np.cross(N[bad], [0.3, 0.9, 0.3])
    Tg /= np.linalg.norm(Tg, axis=1)[:, None]
    if pr['kind'] != 'thread':
        W = np.where((np.cross(N, Tg) * -Bv).sum(1) < 0, -1.0, 1.0)
    pr.update(vP=P, vN=N, vUV=UV, vTg=Tg, vW=W, vT=Tn, vJ=pr['J'][src], vWt=pr['W'][src])


def feature_edges(pr):
    P, T = pr['P'], pr['T']
    _, weld = np.unique(np.round(P, 6), axis=0, return_inverse=True)
    weld = weld.ravel()
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-20)[:, None]
    E = {}
    for f, t in enumerate(T):
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            E.setdefault(tuple(sorted((weld[a], weld[b]))), []).append((f, a, b))
    segs = [(P[v[0][1]], P[v[0][2]]) for v in E.values() if len(v) == 1 or fn[v[0][0]] @ fn[v[1][0]] < math.cos(math.radians(38))]
    return np.array(segs) if segs else None


def edge_dist(Q, segs):
    """jarak texel ke edge tajam terdekat + koordinat sepanjang edge."""
    d = np.full(len(Q), 1.0)
    s = np.zeros(len(Q))
    for a, b in segs:
        ab = b - a
        L2 = ab @ ab
        if L2 < 1e-12:
            continue
        lo, hi = np.minimum(a, b) - 0.006, np.maximum(a, b) + 0.006
        m = np.nonzero(((Q >= lo) & (Q <= hi)).all(1))[0]
        if not len(m):
            continue
        t = np.clip((Q[m] - a) @ ab / L2, 0, 1)
        dd = np.linalg.norm(Q[m] - a - t[:, None] * ab, axis=1)
        k = dd < d[m]
        d[m[k]] = dd[k]
        u = ab / math.sqrt(L2)
        u = u * np.sign(u[np.argmax(np.abs(u))])
        s[m[k]] = Q[m[k]] @ u
    return d, s


def rasterize(prims, res):
    owner = np.full((res, res), -1, np.int32)
    hits = np.zeros((res, res), np.uint8)
    bary = np.zeros((res, res, 2), np.float32)
    inside = np.zeros((res, res), bool)
    table = []  # (prim index, tri index)
    for pi, pr in enumerate(prims):
        if pr['kind'] == 'thread':
            continue
        for ti, t in enumerate(pr['vT']):
            a, b, c = pr['vUV'][t] * res
            gid = len(table)
            table.append((pi, ti))
            x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - 1).astype(int)
            x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + 1).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0)
            x1, y1 = min(x1, res - 1), min(y1, res - 1)
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
            w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
            w0 = 1 - w1 - w2
            strict = (w0 > 1e-4) & (w1 > 1e-4) & (w2 > 1e-4)
            la = abs(det) / max(np.linalg.norm(c - b), 1e-9)
            lb = abs(det) / max(np.linalg.norm(c - a), 1e-9)
            lc = abs(det) / max(np.linalg.norm(b - a), 1e-9)
            near = (w0 * la > -0.75) & (w1 * lb > -0.75) & (w2 * lc > -0.75)
            sl = (slice(y0, y1 + 1), slice(x0, x1 + 1))
            np.add.at(hits, (Y[strict].astype(int), X[strict].astype(int)), 1)
            take = strict | (near & ~inside[sl])
            owner[sl][take] = gid
            bary[sl][take] = np.stack([w1, w2], -1)[take]
            inside[sl] |= strict
    return owner, bary, np.array(table), int((hits > 1).sum()), int((hits > 0).sum())


def gather(prims, res):
    owner, bary, table, over, strict = rasterize(prims, res)
    ys, xs = np.nonzero(owner >= 0)
    gid = owner[ys, xs]
    pi = table[gid, 0]
    n = len(ys)
    P, N, Tg, W = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 3)), np.ones(n)
    for k in np.unique(pi):
        m = np.nonzero(pi == k)[0]
        pr = prims[k]
        t = pr['vT'][table[gid[m], 1]]
        w1, w2 = bary[ys[m], xs[m], 0].astype(float), bary[ys[m], xs[m], 1].astype(float)
        w = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1)
        w /= w.sum(1)[:, None]
        for dst, key in ((P, 'vP'), (N, 'vN'), (Tg, 'vTg')):
            dst[m] = (pr[key][t] * w[:, :, None]).sum(1)
        W[m] = pr['vW'][t[:, 0]]
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    Tg -= N * (Tg * N).sum(1)[:, None]
    Tg /= np.maximum(np.linalg.norm(Tg, axis=1), 1e-12)[:, None]
    return dict(y=ys, x=xs, prim=pi, P=P, N=N, T=Tg, B=np.cross(N, Tg) * W[:, None], overlap=over, strict=strict)


# ---------- material ----------
HEAD = np.array([0, 1.375, -0.008])
STITCHED = ('L03_', 'L04_', 'L05_Panel', 'L06_Panel', 'U07_', 'U09_', 'L02_Belt', 'F04_', 'F05_Strap', 'U03_Collar', 'A04_Cuff', 'U04_Trim', 'U05_Cuff')


def material(kind, pr, P, N, ed):
    """kembalikan (basecolor sRGB, rough, metal, height fn)"""
    n = len(P)
    ones = np.ones(n)
    m = np.zeros(n)
    d, s = ed
    zero_h = lambda Q: np.zeros(len(Q))
    H = zero_h
    if kind == 'skin':
        c = np.tile(l2s((0.847, 0.521, 0.352)), (n, 1))
        c = c * (1 + (fbm(P * 140, 3) - .5)[:, None] * .05)
        blush = 0
        for sx in (-1, 1):
            q = (P - [sx * .047, 1.297, .072]) / [.021, .010, .03]
            blush = blush + np.exp(-(q ** 2).sum(1))
        c = mix(c, rgb('e8847a'), np.clip(blush, 0, 1) * .34)
        nose = np.exp(-(((P - [0, 1.297, .098]) / .009) ** 2).sum(1))
        c = mix(c, rgb('e39a82'), nose * .25)
        for sx in (-1, 1):  # lipatan kelopak
            q = (P - [sx * .034, 1.346, .085]) / [.022, .006, .025]
            c = mix(c, rgb('c98470'), np.exp(-(q ** 2).sum(1)) * .28)
        if 'Finger' in pr['name'] or 'Tip' in pr['name']:
            c = mix(c, rgb('e2917e'), smooth(.0, 1.0, N[:, 1] * -1) * .2)
        r = .56 + (fbm(P * 260, 5) - .5) * .12 - nose * .10
        H = lambda Q: (noise(Q * 700, 11) - .5) * .00007 + (fbm(Q * 160, 12) - .5) * .00012
    elif kind == 'lip':
        c = np.tile(l2s((0.462, 0.162, 0.114)), (n, 1))
        r = .38 * ones
        H = lambda Q: (noise(Q * [900, 200, 200], 13) - .5) * .00015
    elif kind in ('sclera', 'iris', 'pupil', 'glint'):
        cx = np.where(P[:, 0] > 0, .0335, -.0335)
        dx, dy = (P[:, 0] - cx) / .0105, (P[:, 1] - 1.328) / .013
        rr = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        r = ones * .14
        if kind == 'sclera':
            c = mix(np.tile(rgb('f3f4f7'), (n, 1)), rgb('9aa6c2'), smooth(1.330, 1.343, P[:, 1]))
            r = ones * .28
        elif kind == 'iris':
            c = mix(np.tile(rgb('5cc8ff'), (n, 1)), rgb('2663c9'), smooth(-.75, .1, dy))
            c = mix(c, rgb('0b1b4a'), smooth(.0, .8, dy))
            fib = noise(np.stack([ang * 14, rr * 2.5, np.sign(cx) * 3], 1), 21)
            c = c * (1 + (fib - .5)[:, None] * .55 * smooth(.3, .6, rr)[:, None])
            c = mix(c, rgb('9fe6ff'), np.exp(-((rr - .52) / .09) ** 2) * smooth(.1, -.5, dy) * .8)
            c = mix(c, rgb('07102e'), smooth(.78, .98, rr))
        elif kind == 'pupil':
            c = mix(np.tile(rgb('05071a'), (n, 1)), rgb('173a80'), smooth(-.1, -.5, dy) * .7)
        else:
            c = np.ones((n, 3))
            r = ones * .25
    elif kind == 'hair':
        def strand(Q):
            v = Q - HEAD
            az = np.arctan2(v[:, 0], v[:, 2])
            el = np.arctan2(v[:, 1], np.hypot(v[:, 0], v[:, 2]))
            return (noise(np.stack([az * 42, el * 4, ones[:len(Q)] * 1.5], 1), 31) * .6 +
                    noise(np.stack([az * 110, el * 7, ones[:len(Q)] * 4.5], 1), 32) * .4)
        v = P - HEAD
        rad = np.linalg.norm(v, axis=1)
        el = v[:, 1] / np.maximum(rad, 1e-6)
        st = strand(P)
        c = mix(np.tile(rgb('17161d'), (n, 1)), rgb('262838'), smooth(.09, .15, rad))
        band = np.exp(-((el - .66 - (st - .5) * .35) / .13) ** 2)
        c = mix(c, rgb('35518f'), np.clip(band * smooth(.42, .72, st) * 1.1, 0, .75))
        c = mix(c, rgb('33406c'), smooth(.11, .17, rad) * smooth(.55, .8, st) * .7)
        c = c * (1 + (st - .5)[:, None] * .3)
        r = .44 + (st - .5) * .28
        H = lambda Q: (strand(Q) - .5) * .0008
    elif kind == 'lash':
        c, r = np.tile(rgb('100e14'), (n, 1)), .6 * ones
    elif kind in ('gold', 'lens', 'emblem'):
        if kind == 'gold':
            c = np.tile(l2s((0.82, 0.50, 0.11)), (n, 1))
            def scratch(Q):
                out = 0
                for k, (ax, seed) in enumerate(((0.5, 41), (1.9, 42), (2.8, 43))):
                    ca, sa = math.cos(ax), math.sin(ax)
                    R = np.array([[ca, -sa, 0], [sa * .8, ca * .8, -.6], [sa * .6, ca * .6, .8]])
                    q = Q @ R.T
                    line = np.abs(noise(q * [55, 900, 900], seed) - .5) < .022
                    out = np.maximum(out, line * smooth(.55, .7, noise(Q * 70, seed + 9)))
                return out * 1.0
            sc = scratch(P)
            wear = smooth(.0022, .0004, d)
            c = mix(c * (1 + (fbm(P * 90, 44) - .5)[:, None] * .12), rgb('ffe7a6'), np.clip(sc * .55 + wear * .25, 0, .7))
            r = np.clip(.27 + (fbm(P * 150, 45) - .5) * .18 + sc * .2 - wear * .06, .12, .6)
            m = ones
            H = lambda Q: -scratch(Q) * .00009
        elif kind == 'lens':
            c = mix(np.tile(rgb('0d4aa8'), (n, 1)), rgb('57c2ff'), smooth(1.415, 1.445, P[:, 1]))
            r, m = .07 * ones, .35 * ones
        else:
            c = np.tile(rgb('f2f5fb'), (n, 1))
            r = .48 * ones
    else:  # kain, kulit, karet, sintetis, benang
        base = {'cloth_white': l2s((.807, .823, .871)), 'cloth_blue': l2s((.0176, .093, .479)), 'cloth_black': rgb('181a22'),
                'pants': rgb('1d1f28'), 'boot_white': rgb('e6e8ee'), 'boot_blue': l2s((.0176, .093, .479)), 'rubber': rgb('222126'),
                'synth_black': rgb('22242b'), 'glove_leather': rgb('2b2829'), 'leather': rgb('2c2729'), 'leather_brown': rgb('4b362c'),
                'thread': l2s((.35, .38, .45))}[kind]
        c = np.tile(base, (n, 1))
        if kind.startswith('cloth') or kind == 'pants':
            white = kind == 'cloth_white'
            def folds(Q):
                y = Q[:, 1]
                if kind == 'pants':
                    w = .08 + np.exp(-((y - .43) / .09) ** 2) + np.exp(-((y - .74) / .06) ** 2) + np.exp(-((y - .32) / .04) ** 2)
                    amp = .0014
                else:
                    w = .10 + np.exp(-((y - .96) / .045) ** 2) + np.exp(-((np.abs(Q[:, 0]) - .14) / .04) ** 2)
                    amp = .0008
                warp = fbm(Q * 14, 51, 2) * 1.2
                ridge = 1 - np.abs(noise(np.stack([Q[:, 0] * 17 + warp, Q[:, 1] * 52 + warp * 2, Q[:, 2] * 17], 1), 52) * 2 - 1)
                return ridge ** 3 * w * amp
            def weave(Q):
                a = noise(Q * [650, 150, 650], 53) - .5
                b = noise(Q * [150, 650, 150], 54) - .5
                return (a + b) * (.00022 if kind != 'cloth_blue' else .0001)
            H = lambda Q: folds(Q) + weave(Q)
            tone = (fbm(P * 420, 55) - .5) * (.05 if white else .12) + (fbm(P * 25, 56) - .5) * (.04 if white else .10)
            c = c * (1 + tone[:, None])
            c = c * (1 - (.0009 - np.minimum(folds(P), .0009))[:, None] * (25 if white else 60))
            if kind == 'pants':
                rv = fbm(P * [16, 9, 16], 57)
                r = np.clip(.72 + (rv - .5) * .55 + (noise(P * 400, 58) - .5) * .08, .5, .95)
                knee = np.exp(-(((P[:, 1] - .43) / .05) ** 2)) * smooth(.2, .9, N[:, 2])
                c = mix(c, rgb('363945'), knee * .35)
            else:
                r = {'cloth_white': .76, 'cloth_blue': .56, 'cloth_black': .82}[kind] + (fbm(P * 90, 59) - .5) * .12
        elif kind in ('leather', 'leather_brown', 'glove_leather'):
            def grain(Q):
                return np.abs(noise(Q * 430, 61) - .5) * 1.0 + np.abs(noise(Q * 190, 62) - .5) * .7
            g = grain(P)
            c = c * (1 + (g - .25)[:, None] * .35 + (fbm(P * 40, 63) - .5)[:, None] * .22)
            wear = smooth(.003, .0005, d)
            c = mix(c, base * 1.9, wear * .45)
            r = np.clip(.5 + (fbm(P * 120, 64) - .5) * .25 + wear * .12 - (g - .25) * .15, .3, .85)
            H = lambda Q: grain(Q) * .00045
        elif kind == 'rubber':
            c = c * (1 + (noise(P * 500, 71) - .5)[:, None] * .3)
            dust = smooth(.035, .0, P[:, 1]) * smooth(.4, .7, fbm(P * 90, 72))
            c = mix(c, rgb('55504a'), dust * .5)
            r = .86 + (noise(P * 300, 73) - .5) * .12
            H = lambda Q: (noise(Q * 520, 74) - .5) * .0003
        elif kind == 'synth_black':
            def knit(Q):
                q = Q * 2 * math.pi / .0042
                return (np.sin(q[:, 0] + q[:, 2]) * np.sin(q[:, 1]) + 1) * .5
            k = knit(P)
            c = c * (1 + (k - .5)[:, None] * .14)
            r = .54 + (k - .5) * .1 + (fbm(P * 100, 81) - .5) * .12
            H = lambda Q: knit(Q) * .00025
        elif kind in ('boot_white', 'boot_blue'):
            c = c * (1 + (noise(P * 450, 91) - .5)[:, None] * .035)
            scuff = smooth(.13, .03, P[:, 1]) * smooth(.52, .75, fbm(P * [60, 130, 60], 92))
            c = mix(c, rgb('8a857d'), scuff * .35)
            r = np.clip(.40 + (fbm(P * 110, 93) - .5) * .16 + scuff * .3, .2, .9)
            H = lambda Q: (noise(Q * 420, 94) - .5) * .0002 + (fbm(Q * 70, 95) - .5) * .0004
        else:
            r = .8 * ones
    r = r * ones
    # jahitan + alur di sepanjang tepi panel
    if any(k in pr['name'] for k in STITCHED) and kind not in ('gold', 'thread'):
        line = np.exp(-((d - .0030) / .00075) ** 2)
        dash = smooth(.0, .12, np.sin(s * 2 * math.pi / .0065) + .35)
        light = c.mean(1) < .5
        thread = np.where(light[:, None], np.minimum(c * 1.6 + .2, 1), c * .62)
        c = c + (thread - c) * (line * dash)[:, None]
        base_h = H

        def H(Q, base_h=base_h, d=d, s=s):
            ln = np.exp(-((d - .0030) / .0012) ** 2)
            return base_h(Q) - ln * .00035 + np.exp(-((d - .0030) / .0006) ** 2) * smooth(.0, .5, np.sin(s * 2 * math.pi / .0065) + .35) * .0004
    return np.clip(c, 0, 1), np.clip(r, .04, 1), m * ones, H


# ---------- utilitas gambar ----------
def dilate(img, mask, it):
    img, mask = img.copy(), mask.copy()
    for _ in range(it):
        acc = np.zeros_like(img)
        cnt = np.zeros(mask.shape, np.float32)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            mm = np.roll(mask, sh, ax)
            acc += np.roll(img, sh, ax) * mm[..., None]
            cnt += mm
        new = (~mask) & (cnt > 0)
        img[new] = acc[new] / cnt[new][:, None]
        mask |= new
    return img, mask


def fill(img, mask, bg):
    img, m = dilate(img, mask, 10)
    img[~m] = bg
    return img


def to8(a):
    return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)


def write_mesh(path, prims):
    n = sum(len(p['vT']) for p in prims)
    with open(path, 'wb') as f:
        f.write(struct.pack('<i', n))
        for p in prims:
            V = np.concatenate([p['vP'], p['vN'], p['vTg'], p['vW'][:, None], p['vUV']], 1).astype(np.float32)
            rec = np.zeros(len(p['vT']), dtype=[('v', np.float32, (3, 12)), ('s', np.int32)])
            rec['v'] = V[p['vT']]
            rec['s'] = SIDX[p['set']]
            f.write(rec.tobytes())


def main():
    j, binary, prims = U.load(SRC)
    info = U.unwrap(prims)
    for p in prims:
        split_and_tangents(p)
    rt = os.path.join(TMP, 'rt')
    subprocess.run(['g++', '-O3', '-ffast-math', '-pthread', '-o', rt, os.path.join(HERE, 'rt.cpp')], check=True)
    mesh = os.path.join(TMP, 'mesh.bin')
    write_mesh(mesh, prims)
    with open(os.path.join(TMP, 'sets.txt'), 'w') as f:
        f.write(''.join('%d %d\n' % (SIDX[s], r) for s, r in U.SETS.items()))
    tdir = os.path.join(OUT, 'textures')
    os.makedirs(tdir, exist_ok=True)
    edges = {id(p): feature_edges(p) for p in prims if p['kind'] == 'gold' or p['kind'] in ('leather', 'leather_brown', 'glove_leather') or any(k in p['name'] for k in STITCHED)}
    for name, res in U.SETS.items():
        group = [p for p in prims if p['set'] == name]
        g = gather(group, res)
        n = len(g['y'])
        col, rough, metal, ntex = np.zeros((n, 3)), np.zeros(n), np.zeros(n), np.zeros((n, 3))
        for k in np.unique(g['prim']):
            m = np.nonzero(g['prim'] == k)[0]
            pr = group[k]
            P, N, T, B = g['P'][m], g['N'][m], g['T'][m], g['B'][m]
            segs = edges.get(id(pr))
            ed = edge_dist(P, segs) if segs is not None else (np.full(len(m), 1.0), np.zeros(len(m)))
            c, r, me, H = material(pr['kind'], pr, P, N, ed)
            col[m], rough[m], metal[m] = c, r, me
            e = .0005
            h0 = H(P)
            hu, hv = H(P + T * e), H(P + B * e)
            su, sv = np.clip((hu - h0) / e, -1.2, 1.2), np.clip((hv - h0) / e, -1.2, 1.2)
            v = np.stack([-su, -sv, np.ones(len(m))], 1)
            ntex[m] = v / np.linalg.norm(v, axis=1)[:, None]
        # AO pada setengah resolusi
        mask = np.zeros((res, res), bool)
        mask[g['y'], g['x']] = True
        sel = (g['y'] % 2 == 0) & (g['x'] % 2 == 0)
        pts = np.concatenate([g['P'][sel], g['N'][sel]], 1).astype(np.float32)
        pp, ap = os.path.join(TMP, 'pts.bin'), os.path.join(TMP, 'ao.bin')
        with open(pp, 'wb') as f:
            f.write(struct.pack('<i', len(pts)) + pts.tobytes())
        subprocess.run([rt, 'ao', mesh, pp, ap], check=True)
        ao = np.fromfile(ap, np.float32)
        half = np.zeros((res // 2, res // 2, 1), np.float32)
        hm = np.zeros((res // 2, res // 2), bool)
        half[g['y'][sel] // 2, g['x'][sel] // 2, 0] = ao
        hm[g['y'][sel] // 2, g['x'][sel] // 2] = True
        half, hm = dilate(half, hm, 6)
        half[~hm] = 1
        soft = sum(np.roll(np.roll(half, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
        aof = np.asarray(Image.fromarray(soft[:, :, 0].astype(np.float32), 'F').resize((res, res), Image.BILINEAR))[g['y'], g['x']]
        floor = {'eyes': .65, 'skin': .45, 'hair': .35}.get(name, .25)
        aof = floor + (1 - floor) * np.clip(aof, 0, 1)

        def img(vals, ch, bg):
            a = np.zeros((res, res, ch), np.float32)
            a[g['y'], g['x']] = vals.reshape(n, ch)
            return fill(a, mask, bg)
        base = img(col, 3, col.mean(0))
        nor = img(ntex * .5 + .5, 3, (.5, .5, 1))
        ro = img(rough, 1, rough.mean())
        mt = img(metal, 1, 0)
        oc = img(aof, 1, 1)
        orm = np.concatenate([oc, ro, mt], 2)
        pre = 'T_AREN_%s_' % name.capitalize()
        for suffix, a in (('BaseColor', base), ('Normal', nor), ('Roughness', ro[:, :, 0]), ('Metallic', mt[:, :, 0]), ('AO', oc[:, :, 0]), ('ORM', orm)):
            Image.fromarray(to8(a)).save(os.path.join(tdir, pre + suffix + '.png'), optimize=True)
        for k, a in (('c', base), ('n', nor), ('o', orm)):
            to8(a).tofile(os.path.join(TMP, '%d_%s.raw' % (SIDX[name], k)))
        info[name].update(overlap_texel=g['overlap'], covered_texel=g['strict'], coverage_pct=round(100 * g['strict'] / res ** 2, 1))
        print(name, 'baked; overlap', g['overlap'], 'dari', g['strict'], flush=True)

    import export
    export.export_all(OUT, j, binary, prims, info)


if __name__ == '__main__':
    main()
