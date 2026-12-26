"""Guided (scripted, parametric) retopology of the curved pilot parts. Builds quad-flow meshes from the same
dimensions as the Stage 03 builders; Stage 03 stays untouched as the high-poly / dimensional source.
All coordinates are metres in the asset builder frame."""
import math
import bmesh
from mathutils import Vector

P = .1143 / 2; PI_ = P - .0036; BACK = .023
TAU = 2 * math.pi

class Mesh:
    def __init__(s): s.V, s.F, s.key = [], [], {}
    def v(s, p):
        k = tuple(round(float(c), 5) + 0.0 for c in p)
        if k not in s.key: s.key[k] = len(s.V); s.V.append(Vector([float(c) for c in p]))
        return s.key[k]
    def f(s, *ids):
        out = [i for n, i in enumerate(ids) if i != ids[n - 1]]
        if len(set(out)) >= 3: s.F.append(out)
    def bridge(s, a, b, closed=True):
        for i in range(len(a) if closed else len(a) - 1):
            j = (i + 1) % len(a); s.f(a[i], a[j], b[j], b[i])
    def fan(s, loop, centre):
        c = s.v(centre)
        for i in range(len(loop)): s.f(loop[i], loop[(i + 1) % len(loop)], c)
    def write(s, obj):
        bm = bmesh.new(); inv = obj.matrix_world.inverted()
        vs = [bm.verts.new(inv @ (p + s.shift)) for p in s.V]
        for f in s.F: bm.faces.new([vs[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = not (e.is_manifold and e.calc_face_angle(0) > math.radians(35))
        bm.to_mesh(obj.data); bm.free()
    shift = Vector((0, 0, 0))

def frame(o):
    o = Vector(o).normalized()
    up = Vector((0, 0, 1)) if abs(o.z) < .9 else Vector((1, 0, 0))
    return o, up, o.cross(up)

def flange(face, out):
    """DN100 flange: 8 bore-through holes with a radial quad patch each; studs and hex heads are separate shells."""
    od, pcd, t, rf, h = .220, .180, .020, .158, .003
    ri = PI_; R = od / 2; N = 64; ra, rb = .0805, .1015; k = 8; hr = .009
    M = Mesh(); face = Vector(face); o, up, side = frame(out)
    pt = lambda r, a, z: face + o * z + (up * math.cos(a) + side * math.sin(a)) * r
    ring = lambda r, z: [M.v(pt(r, TAU * i / N, z)) for i in range(N)]
    back, front = -h - t, -h
    for z, rin, rout in ((back, ri, R - .002), (front, rf / 2, R - .002)):
        M.bridge(ring(rin, z), ring(ra, z)); M.bridge(ring(rb, z), ring(rout, z))
    holes = {}
    for z in (back, front):
        for s in range(8):
            a0 = TAU * s / 8; am = a0 + TAU / 16
            bnd = []   # inner arc, radial side, outer arc (reversed), radial side
            bnd += [(ra, a0 + TAU / 8 * i / 8) for i in range(8)]
            bnd += [(ra + (rb - ra) * i / k, a0 + TAU / 8) for i in range(k)]
            bnd += [(rb, a0 + TAU / 8 * (8 - i) / 8) for i in range(8)]
            bnd += [(rb - (rb - ra) * i / k, a0) for i in range(k)]
            outer = [M.v(pt(r, a, z)) for r, a in bnd]
            # hole loop, phase-matched to the boundary (corner of the patch = 45 deg diagonal)
            c_u, c_s = math.cos(am) * pcd / 2, math.sin(am) * pcd / 2
            n = len(bnd); inner = []
            for j in range(n):
                th = am + math.pi * 1.25 + TAU * j / n * 1.0
                # boundary runs with increasing angle on the inner arc: match its turning direction
                th = am + math.atan2(1, -1) - TAU * (j - 4) / n
                th = am + (math.pi - TAU * (j - 4) / n)
                inner.append(M.v(face + o * z + up * (c_u + hr * math.cos(th)) + side * (c_s + hr * math.sin(th))))
            M.bridge(outer, inner); holes[z, s] = inner
    for s in range(8): M.bridge(holes[back, s], holes[front, s])
    M.bridge(ring(ri, back), ring(ri, 0))                      # bore
    M.bridge(ring(ri, 0), ring(rf / 2, 0)); M.bridge(ring(rf / 2, 0), ring(rf / 2, front))
    M.bridge(ring(R - .002, front), ring(R, front - .002)); M.bridge(ring(R, front - .002), ring(R, back + .002))
    M.bridge(ring(R, back + .002), ring(R - .002, back))
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        c = face + (up * math.cos(a) + side * math.sin(a)) * pcd / 2
        def loop(r, z, n, ph=0): return [M.v(c + o * z + (up * math.cos(TAU * j / n + ph) + side * math.sin(TAU * j / n + ph)) * r) for j in range(n)]
        for r, z0, z1, n, ch in ((.012, back - .012, back, 6, .001), (.008, back + .00005, -.006, 16, .001)):
            prof = [(r - ch, z0), (r, z0 + ch), (r, z1 - ch), (r - ch, z1)]
            loops = [loop(rr, zz, n) for rr, zz in prof]
            for a_, b_ in zip(loops, loops[1:]): M.bridge(a_, b_)
            M.fan(loops[0], c + o * z0); M.fan(loops[-1], c + o * z1)
    return M

def holed_wall(M, R, axis_pt, stations, N, holes, hole_r, z_of):
    """Cylinder wall of radius R about local Z, edge loops at `stations`, with circular ports.
    holes: (theta_centre, z_centre, half_segments, half_height, divisions). Returns the port loops."""
    pt = lambda i, z: axis_pt + Vector((R * math.cos(TAU * (i % N) / N), R * math.sin(TAU * (i % N) / N), z))
    zs = sorted(set([round(z, 6) for z in stations] +
                    [round(zc + hh * (2 * j / d - 1), 6) for _, zc, _, hh, d in holes for j in range(d + 1)]))
    skip = []
    for th, zc, hs, hh, d in holes:
        ic = round(th / TAU * N)
        skip.append((ic - hs, ic + hs, round(zc - hh, 6), round(zc + hh, 6)))
    for a, b in zip(zs, zs[1:]):
        for i in range(N):
            if any(((i - i0) % N) < i1 - i0 and a >= z0 - 1e-7 and b <= z1 + 1e-7 for i0, i1, z0, z1 in skip): continue
            M.f(M.v(pt(i, a)), M.v(pt(i + 1, a)), M.v(pt(i + 1, b)), M.v(pt(i, b)))
    loops = []
    for (th, zc, hs, hh, d), (i0, i1, z0, z1) in zip(holes, skip):
        col = [z for z in zs if z0 - 1e-7 <= z <= z1 + 1e-7]
        bnd = [(i, z0) for i in range(i0, i1)] + [(i1, z) for z in col[:-1]] + [(i, z1) for i in range(i1, i0, -1)] + [(i0, z) for z in col[:0:-1]]
        outer = [M.v(pt(i, z)) for i, z in bnd]
        n = len(bnd); thc = TAU * round(th / TAU * N) / N; inner = []
        for j in range(n):
            phi = -math.pi * .75 + TAU * j / n          # starts at the (-theta, -z) corner, same turning sense
            y = hole_r * math.cos(phi); dz = hole_r * math.sin(phi)
            a = thc + math.asin(y / R)
            inner.append(M.v(axis_pt + Vector((R * math.cos(a), R * math.sin(a), zc + dz))))
        M.bridge(outer, inner); loops.append(inner)
    return loops, zs

def pipe_body():
    """C01 pipe, local Z = world X. Port on world +Z (= local +X)."""
    M = Mesh(); N = 64; ro, ri, c = P, PI_, .00108
    L0, L1 = BACK, 1 - BACK
    st = [L0 + c, L1 - c] + [L0 + (L1 - L0) * i / 12 for i in range(1, 12)]
    st = [z for z in st if not (.48 < z < .52)]
    hole = [(0.0, .5, 3, .0160, 6)]
    O, _ = holed_wall(M, ro, Vector(), st, N, hole, .0105, None)
    I, _ = holed_wall(M, ri, Vector(), [L0, L1] + st[2:], N, hole, .0105, None)
    M.bridge(O[0], I[0])
    ring = lambda r, z: [M.v((r * math.cos(TAU * i / N), r * math.sin(TAU * i / N), z)) for i in range(N)]
    for z, zi in ((L0, L0 + c), (L1, L1 - c)):
        M.bridge(ring(ro, zi), ring(ro - c, z)); M.bridge(ring(ro - c, z), ring(ri, z))
    # local (x, y, z) -> world (z, y', x') with +X local = world +Z
    M.V = [Vector((p.z, -p.y, p.x)) for p in M.V]
    return M

def saddle_tube(axis, side_u, side_v, r_in, r_out, end, R_host, host_axis_offset, ch, N, rows=4):
    """Tube that starts on the surface of a host cylinder of radius R_host and ends at distance `end` along axis.
    side_u is the direction curved by the host; side_v runs along the host axis."""
    M = Mesh(); a, u, v = Vector(axis), Vector(side_u), Vector(side_v)
    def loop(r, pos):
        out = []
        for i in range(N):
            t = TAU * i / N; du = r * math.cos(t); dv = r * math.sin(t)
            start = math.sqrt(R_host ** 2 - du ** 2)
            s = start if pos is None else end + pos if pos <= 0 else start + (end - start) * pos
            out.append(M.v(a * s + u * du + v * dv))
        return out
    outer = [loop(r_out, None)] + [loop(r_out, j / rows) for j in range(1, rows)] + [loop(r_out, -ch), loop(r_out - ch, 0.0)]
    inner = [loop(r_in, None)] + [loop(r_in, j / rows) for j in range(1, rows)] + [loop(r_in, 0.0)]
    for x, y in zip(outer, outer[1:]): M.bridge(x, y)
    for x, y in zip(inner, inner[1:]): M.bridge(x, y)
    M.bridge(outer[-1], inner[-1]); M.bridge(outer[0], inner[0])
    M.shift = Vector(host_axis_offset)
    return M

def gauge_boss():
    M = saddle_tube((0, 0, 1), (0, 1, 0), (1, 0, 0), .0105, .022, P + .035, P, (.5, 0, 0), .002, 32, 3)
    return M

def nozzle(sign, z):
    """E04 nozzle from the shell outer surface (R .19) to the flange back face."""
    return saddle_tube((sign, 0, 0), (0, 1, 0), (0, 0, 1), PI_, P, .33 - BACK, .19, (0, 0, z), .00108, 48, 4)

def shell():
    M = Mesh(); N = 96; ro, ri = .19, .184; z0, z1, floor, c = .38, 1.25, .386, .002
    ports = [(math.pi, .55, 6, .075, 8), (0.0, 1.05, 6, .075, 8)]
    st = [z0 + c, z1 - c, .72, .84]
    O, _ = holed_wall(M, ro, Vector(), st + [.45, .65, .95, 1.15], N, ports, PI_, None)
    I, _ = holed_wall(M, ri, Vector(), [floor, z1] + st[2:] + [.45, .65, .95, 1.15], N, ports, PI_, None)
    for a, b in zip(O, I): M.bridge(a, b)
    ring = lambda r, z: [M.v((r * math.cos(TAU * i / N), r * math.sin(TAU * i / N), z)) for i in range(N)]
    M.bridge(ring(ro, z1 - c), ring(ro - c, z1)); M.bridge(ring(ro - c, z1), ring(ri, z1))
    M.bridge(ring(ro, z0 + c), ring(ro - c, z0))
    for z, r in ((z0, ro - c), (floor, ri)):
        M.bridge(ring(r, z), ring(r * .6, z)); M.bridge(ring(r * .6, z), ring(r * .25, z)); M.fan(ring(r * .25, z), (0, 0, z))
    return M

def blades():
    """A05: 7 ruled quad blades whose roots follow the hub ring, plus the ring itself (separate shells)."""
    M = Mesh(); N = 112; r0, r1, y0, y1, c = .10005, .115, -.035, .055, .0015
    ring = lambda r, y: [M.v((r * math.cos(TAU * i / N), y, r * math.sin(TAU * i / N))) for i in range(N)]
    prof = [(r0, y0 + c), (r0 + c, y0), (r1 - c, y0), (r1, y0 + c), (r1, y0 + .03), (r1, y0 + .06), (r1, y1 - c), (r1 - c, y1), (r0 + c, y1), (r0, y1 - c)]
    loops = [ring(r, y) for r, y in prof]
    for i in range(len(loops)): M.bridge(loops[i], loops[(i + 1) % len(loops)])
    lower = [(.1925, -.060), (.30, -.085), (.35, -.070), (.40, -.055)]
    upper = [(.1925, .0475), (.30, .060), (.355, .040), (.41, .020)]
    ct, stt = math.cos(math.radians(20)), math.sin(math.radians(20))
    C = 6
    for k in range(7):
        phi = TAU * k / 7
        def tf(x, z, y):
            yy, zz = y * ct - z * stt + .010, y * stt + z * ct
            return Vector((x * math.cos(phi) + zz * math.sin(phi), yy, -x * math.sin(phi) + zz * math.cos(phi)))
        def station(n, j, y):
            w = j / C
            if n < 0:                                   # root: on the ring surface (radius r1 + 0.05 mm)
                z = -.035 + .070 * w; zz = y * stt + z * ct
                return tf(math.sqrt((r1 + .00005) ** 2 - zz * zz), z, y)
            a, b = lower[n], upper[n]
            return tf(a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, y)
        G = {y: [[M.v(station(n, j, y)) for j in range(C + 1)] for n in range(-1, 4)] for y in (-.004, .004)}
        for g in G.values():
            for n in range(4):
                for j in range(C): M.f(g[n][j], g[n + 1][j], g[n + 1][j + 1], g[n][j + 1])
        lo, hi = G[-.004], G[.004]
        edge = [(n, 0) for n in range(5)] + [(4, j) for j in range(1, C + 1)] + [(n, C) for n in range(3, -1, -1)] + [(0, j) for j in range(C - 1, 0, -1)]
        M.bridge([lo[n][j] for n, j in edge], [hi[n][j] for n, j in edge])
    return M

def fan_housing():
    """A05 frame: chamfered square housing, face plate with fan opening, four through screw holes."""
    M = Mesh(); N = 128; step = TAU / N; yf, yp, yb, c = -.125, -.113, .125, .006
    corners = {N // 8 + i * N // 4: i for i in range(4)}
    def loop(half, y, cut=0.0, circle=None):
        out = []
        for i in range(N):
            a = step * i; ca, sa = math.cos(a), math.sin(a)
            if circle: p = [(circle * ca, circle * sa)] * (2 if i in corners else 1)
            else:
                m = max(abs(ca), abs(sa)); x, z = half * ca / m, half * sa / m
                if i in corners:                     # two vertices so the housing corner can be chamfered
                    q = corners[i]; sx, sz = math.copysign(1, x), math.copysign(1, z)
                    a_, b_ = (sx * half, sz * (half - cut)), (sx * (half - cut), sz * half)
                    p = [a_, b_] if q % 2 == 0 else [b_, a_]
                else:                                # keep side vertices clear of the corner cut
                    lim = half - cut; p = [(max(-half, min(half, x if abs(x) >= half - 1e-9 else max(-lim, min(lim, x)))),
                                            z if abs(z) >= half - 1e-9 else max(-lim, min(lim, z)))]
            out += [M.v((x_, y, z_)) for x_, z_ in p]
        return out
    cir = {y: loop(0, y, circle=.455) for y in (yf, yp)}; sq = {y: loop(.47, y) for y in (yf, yp)}
    idx = lambda i: i % N + sum(1 for k in corners if k < i % N)       # loop index of angle step i
    hw, m, hr = 4, 4, .011; patched = set()
    holes = {}
    for ci in corners:
        a = step * ci; hx, hz = math.copysign(.45, math.cos(a)), math.copysign(.45, math.sin(a))
        for y in (yf, yp):
            def sq_xy(i):
                v = M.V[sq[y][idx(i)]]; return v.x, v.z
            def corner_pt():                          # the sharp .47 corner itself
                return (math.copysign(.47, hx), math.copysign(.47, hz))
            rng = range(ci - hw, ci + hw + 1)
            inner = [(.455 * math.cos(step * i), .455 * math.sin(step * i)) for i in rng]
            outer = [corner_pt() if i == ci else sq_xy(i) for i in rng]
            bnd = inner[:-1] + [tuple(inner[-1][d] + (outer[-1][d] - inner[-1][d]) * t / m for d in (0, 1)) for t in range(m)] \
                  + outer[::-1][:-1] + [tuple(outer[0][d] + (inner[0][d] - outer[0][d]) * t / m for d in (0, 1)) for t in range(m)]
            ob = [M.v((x, y, z)) for x, z in bnd]; n = len(bnd)
            # hole vertex angles follow the boundary (no folded quads), evened out to keep the circle round
            th = [math.atan2(z - hz, x - hx) for x, z in bnd]
            for j in range(1, n):
                while th[j] > th[j - 1]: th[j] -= TAU
            off = sum(t + TAU * j / n for j, t in enumerate(th)) / n
            ih = []
            for j in range(n):
                t = .4 * th[j] + .6 * (off - TAU * j / n)
                ih.append(M.v((hx + hr * math.cos(t), y, hz + hr * math.sin(t))))
            M.bridge(ob, ih); holes[ci, y] = ih
        patched |= set(range(ci - hw, ci + hw))
    for ci in corners: M.bridge(holes[ci, yf], holes[ci, yp])
    for y in (yf, yp):                                # ring between opening and .47 square outside the patches
        for i in range(N):
            if i in patched: continue
            def spoke(k):                             # same radial subdivision as the patch sides
                a_, b_ = M.V[cir[y][idx(k)]], M.V[sq[y][idx(k)]]
                return [M.v([a_[d] + (b_[d] - a_[d]) * t / m for d in range(3)]) for t in range(m + 1)]
            M.bridge(spoke(i), spoke(i + 1), closed=False)
    M.bridge(cir[yf], cir[yp])                        # opening wall
    o0 = loop(.494, yf); o1 = loop(.5, yf + c, cut=c); o2 = loop(.5, yb - c, cut=c); o3 = loop(.494, yb); back = loop(.47, yb)
    for a, b in ((sq[yf], o0), (o0, o1), (o1, o2), (o2, o3), (o3, back), (back, sq[yp])): M.bridge(a, b)
    return M

GUIDED = {
    "A05": {"Blades": blades, "Frame": fan_housing},
    "C01": {"Flange_P1": lambda: flange((0, 0, 0), (-1, 0, 0)), "Flange_P2": lambda: flange((1, 0, 0), (1, 0, 0)),
            "PipeBody": pipe_body, "GaugeBoss": gauge_boss},
    "E04": {"Flange_In": lambda: flange((-.33, 0, .55), (-1, 0, 0)), "Flange_Out": lambda: flange((.33, 0, 1.05), (1, 0, 0)),
            "Shell": shell, "Nozzle_In": lambda: nozzle(-1, .55), "Nozzle_Out": lambda: nozzle(1, 1.05)},
}
