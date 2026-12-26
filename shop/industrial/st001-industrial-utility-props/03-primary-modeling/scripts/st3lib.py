"""Solid-modelling helpers for ST001 Stage 03. All coordinates are metres in the Stage 01 builder frame;
solids are stored in millimetres. manifold3d guarantees closed, consistently wound solids."""
import math
import numpy as np
import manifold3d as m3

MM = 1000.0
SEG = 48


def _v(p):
    return np.asarray(p, float)


def basis(d):
    """Right-handed frame whose +Z is d."""
    z = _v(d) / np.linalg.norm(d)
    ref = np.array([0, 0, 1.0]) if abs(z[2]) < .9 else np.array([1.0, 0, 0])
    x = np.cross(ref, z); x /= np.linalg.norm(x)
    return x, np.cross(z, x), z


def place(solid, origin, d):
    x, y, z = basis(d)
    return solid.transform(np.column_stack([x, y, z, _v(origin) * MM]))


def union(items):
    items = [i for i in items if i is not None]
    return m3.Manifold.batch_boolean(items, m3.OpType.Add) if len(items) > 1 else items[0]


def revolve(profile, origin, d, seg=SEG):
    """profile: [(r, z)] metres, closed loop, revolved about axis d from origin."""
    pts = [(r * MM, z * MM) for r, z in profile]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts = pts[::-1]
    return place(m3.Manifold.revolve(m3.CrossSection([pts]), seg), origin, d)


def cyl(r, p0, p1, bevel=.003, seg=SEG):
    p0, p1 = _v(p0), _v(p1)
    h = float(np.linalg.norm(p1 - p0))
    c = min(bevel, r * .25, h * .25)
    prof = [(0, 0), (r - c, 0), (r, c), (r, h - c), (r - c, h), (0, h)] if c > 0 else [(0, 0), (r, 0), (r, h), (0, h)]
    return revolve(prof, p0, p1 - p0, seg)


def tube(ri, ro, p0, p1, bevel=.0015, seg=SEG):
    p0, p1 = _v(p0), _v(p1)
    h = float(np.linalg.norm(p1 - p0))
    c = min(bevel, (ro - ri) * .3, h * .25)
    return revolve([(ri, 0), (ro - c, 0), (ro, c), (ro, h - c), (ro - c, h), (ri, h)], p0, p1 - p0, seg)


def hexprism(r, p0, p1):
    return cyl(r, p0, p1, bevel=.001, seg=6)


def box(size, loc, bevel=.004):
    """Chamfered box (convex hull of 24 points)."""
    half = _v(size) / 2
    c = min(bevel, float(half.min()) * .4)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = np.array([sx, sy, sz])
                corner = half * s
                for ax in range(3):
                    p = corner - s * c
                    p[ax] = corner[ax]
                    pts.append((_v(loc) + p) * MM)
    return m3.Manifold.hull_points(np.array(pts))


def prism(poly_xz, y0, y1):
    """Extrude an (x, z) polygon along Y from y0 to y1."""
    pts = [(x * MM, z * MM) for x, z in poly_xz]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts = pts[::-1]
    s = m3.CrossSection([pts]).extrude((y1 - y0) * MM)
    # local (x, y, z) -> world (x, y1 - z, y)
    return s.transform(np.array([[1, 0, 0, 0], [0, 0, -1, y1 * MM], [0, 1, 0, 0]], float))


def dome(r, depth, wall, center, d, seg=64, n=12):
    """Elliptical head of given depth bulging along d from its flat seam at center. wall=0 -> solid."""
    outer = [(r * math.cos(a), depth * math.sin(a)) for a in np.linspace(0, math.pi / 2, n)]
    outer[-1] = (0, depth)
    if not wall:
        return revolve([(0, 0)] + outer, center, d, seg)
    ri, di = r - wall, depth - wall
    inner = [(ri * math.cos(a), di * math.sin(a)) for a in np.linspace(0, math.pi / 2, n)]
    inner[-1] = (0, di)
    return revolve(outer + inner[::-1], center, d, seg)


def vessel(r, p0, p1, depth, wall):
    """Hollow cylinder with two elliptical heads. Returns (shell, outer_envelope)."""
    p0, p1 = _v(p0), _v(p1)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    outer = union([cyl(r, p0, p1, 0, 64), dome(r, depth, 0, p1, d), dome(r, depth, 0, p0, -d)])
    ri, di = r - wall, depth - wall
    inner = union([cyl(ri, p0, p1, 0, 64), dome(ri, di, 0, p1, d), dome(ri, di, 0, p0, -d)])
    return outer - inner, outer


def sweep(pts, ro, ri=0, seg=32, closed=False):
    """Round sweep along a polyline, optionally hollow."""
    P = [_v(p) * MM for p in pts]
    n = len(P)
    tang = []
    for i in range(n):
        a = P[(i - 1) % n] if (closed or i > 0) else P[i]
        b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
        t = b - a
        tang.append(t / np.linalg.norm(t))
    normals, prev = [], None
    for t in tang:
        if prev is None:
            prev = basis(t)[0]
        nv = prev - t * np.dot(prev, t)
        prev = nv / np.linalg.norm(nv)
        normals.append(prev)
    V, F = [], []
    radii = [ro * MM] + ([ri * MM] if ri else [])
    for r in radii:
        for p, t, nv in zip(P, tang, normals):
            bv = np.cross(t, nv)
            V += [p + (nv * math.cos(a) + bv * math.sin(a)) * r for a in np.arange(seg) * 2 * math.pi / seg]
    ring = lambda k, i: k * n * seg + i * seg
    spans = n if closed else n - 1
    for k in range(len(radii)):
        for i in range(spans):
            a, b = ring(k, i), ring(k, (i + 1) % n)
            for j in range(seg):
                q = [a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j]
                if k == 1:
                    q = q[::-1]
                F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    if not closed:
        for end, i in ((0, 0), (1, n - 1)):
            if ri:
                o, inr = ring(0, i), ring(1, i)
                for j in range(seg):
                    q = [o + j, inr + j, inr + (j + 1) % seg, o + (j + 1) % seg]
                    if end:
                        q = q[::-1]
                    F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            else:
                o = ring(0, i)
                for j in range(1, seg - 1):
                    f = [o, o + j + 1, o + j]
                    F.append(f[::-1] if end else f)
    s = m3.Manifold(m3.Mesh(vert_properties=np.array(V, np.float32), tri_verts=np.array(F, np.uint32)))
    if s.status() != m3.Error.NoError:
        raise RuntimeError(f"sweep not manifold: {s.status()}")
    return s if s.volume() > 0 else m3.Manifold(m3.Mesh(np.array(V, np.float32), np.array([f[::-1] for f in F], np.uint32)))


def torus(R, r, center, axis, seg=48):
    x, y, _ = basis(axis)
    pts = [_v(center) + (x * math.cos(a) + y * math.sin(a)) * R for a in np.arange(seg) * 2 * math.pi / seg]
    return sweep(pts, r, seg=12, closed=True)
