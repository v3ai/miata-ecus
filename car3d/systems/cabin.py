"""Cabin: dashboard, cluster, vents and ducts, heater panel, radio, switches, console, steering wheel, air bags, column switches. See SPEC.md.
   Shapes and proportions after photos of stock 1996-97 US cars and Mazda's drawings; sizes scaled from the 370 mm steering wheel and the 180 mm radio slot.
   CABIN_DO=dash,cluster,centre,switch,column,wheel,glove,console,duct builds only these groups (into _ca_<groups>.glb)."""
from lib import *
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
reset()
ALL = 'dash cluster centre switch column wheel glove console duct'.split(); DO = os.environ.get('CABIN_DO', '').replace(',', ' ').split() or ALL

# --- helpers
class Frame:
    """A plane one looks at: u = to the viewer's right, v = up, w = towards the viewer. The driver looks forward, so u is the car's right (-x)."""
    def __init__(s, at, tilt=0, u=(-1, 0, 0), v=None, k=1):
        s.k = k; t = math.radians(tilt); s.at = V(at); s.u = V(u).normalized(); s.v = V(v).normalized() if v else V((0, -math.sin(t), math.cos(t))); s.w = s.u.cross(s.v).normalized()
    def p(s, a, b, d=0): return s.at + (s.u * a + s.v * b + s.w * d) * s.k
    def sub(s, a, b, d=0, rot=0): t = math.radians(rot); return Frame(s.p(a, b, d), u=s.u * math.cos(t) + s.v * math.sin(t), v=s.v * math.cos(t) - s.u * math.sin(t), k=s.k)
    def plate(s, outline, thick, d=0, material='black_plastic', holes=(), bevel=.0008, seg=2): q = s.k; return plate([(a * q, b * q) for a, b in outline], thick * q, s.p(0, 0, d), s.u, s.v, [tuple(x * q for x in h) if isinstance(h[0], (int, float)) else [(a * q, b * q) for a, b in h] for h in holes], material, bevel * q, 'pl', seg)
    def text(s, t, a, b, size, d=0, material='gauge_mark', depth=0, align='CENTER', wide=1):
        o = text(t, s.p(a, b, d), size * s.k, s.u, s.v, depth, material, 'tx', align); m = s.p(a, b, d)
        if wide != 1:
            for v in o.data.vertices: v.co += s.u * ((v.co - m).dot(s.u) * (wide - 1))
        return o
    def cyl(s, a, b, d0, d1, r, material='black_plastic', seg=32, bevel=.0006, r2=None): return cyl(s.p(a, b, d0), s.p(a, b, d1), r * s.k, material, seg, 'cy', bevel, r2 and r2 * s.k)
    def lathe(s, prof, a=0, b=0, d=0, material='black_plastic', seg=48, closed=False): 
        if not closed: closed = prof[0][1] > 0 and prof[-1][1] > 0; prof = prof if closed else ([(prof[0][0], 0)] if prof[0][1] > 0 else []) + list(prof) + ([(prof[-1][0], 0)] if prof[-1][1] > 0 else [])
        return lathe([((x + d) * s.k, r * s.k) for x, r in prof], s.p(a, b), s.w, seg, material, 'la', closed)
    def quads(s, Q, d, material='gauge_mark'):
        vs, fs = [], []
        for q in Q:
            q = q if sum(a * d - b * c for (a, b), (c, d) in zip(q, [*q[1:], q[0]])) >= 0 else q[::-1]; fs.append(tuple(range(len(vs), len(vs) + len(q)))); vs += [s.p(a, b, d) for a, b in q]
        return new('q', vs, fs, material)
    def lines(s, L, a, b, d, k, w, material='gauge_mark'):
        """Icon from strokes: L = polylines in units, k = size of a unit, w = stroke width."""
        Q = []
        for P in L:
            for p, q in zip(P, P[1:]):
                p, q = V((*p, 0)) * k, V((*q, 0)) * k; t = (q - p); n = t.length
                if n < 1e-9: continue
                t /= n; m = V((-t.y, t.x, 0)) * w / 2; e = t * w * .4; Q.append([(a + z.x, b + z.y) for z in (p - e - m, q + e - m, q + e + m, p - e + m)])
        return s.quads(Q, d, material)
def rr(a0, b0, a1, b1, r, n=5): return round_poly([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], r, n)
def oval(a, b, w, h, n=10):
    r = min(w, h) / 2; return rr(a - w / 2, b - h / 2, a + w / 2, b + h / 2, r * .999, n)
def circ(r, a=0, b=0, n=32, f=0, t=TAU): return [(a + r * math.cos(f + t * k / n), b + r * math.sin(f + t * k / n)) for k in range(n + (t < TAU - .01))]
def arc(r, f, t, n=10, a=0, b=0): return [(a + r * math.cos(math.radians(f + (t - f) * k / n)), b + r * math.sin(math.radians(f + (t - f) * k / n))) for k in range(n + 1)]
def ss(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def table(T, x):
    """Smooth (Catmull-Rom with real spacing) through the rows [x, v1, v2 ...]."""
    if x <= T[0][0]: return list(T[0][1:])
    if x >= T[-1][0]: return list(T[-1][1:])
    i = next(k for k in range(len(T) - 1) if T[k][0] <= x <= T[k + 1][0]); a, b = T[i], T[i + 1]; h = b[0] - a[0]; t = (x - a[0]) / h; o = []
    for j in range(1, len(a)):
        s = (b[j] - a[j]) / h; m0 = (b[j] - T[i - 1][j]) / (b[0] - T[i - 1][0]) if i else s; m1 = (T[i + 2][j] - a[j]) / (T[i + 2][0] - a[0]) if i + 2 < len(T) else s
        if i and (a[j] - T[i - 1][j]) * s <= 0: m0 = 0
        if i + 2 < len(T) and (T[i + 2][j] - b[j]) * s <= 0: m1 = 0
        o.append(a[j] * (2 * t ** 3 - 3 * t * t + 1) + h * m0 * (t ** 3 - 2 * t * t + t) + b[j] * (3 * t * t - 2 * t ** 3) + h * m1 * (t ** 3 - t * t))
    return o
def wrap(o, f, da=.01, db=.01, more=()):
    """Bend a flat part: vertex (a, b, d) -> f(a, b, d). Its rims are cut into strips and its two flat faces filled anew with an even net, so that it can bend."""
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data)
    if da and db:
        hi, lo = max(v.co.z for v in bm.verts), min(v.co.z for v in bm.verts); caps = [x for x in bm.faces if all(abs(v.co.z - hi) < 1e-7 for v in x.verts) or all(abs(v.co.z - lo) < 1e-7 for v in x.verts)]; mi = caps[0].material_index if caps else 0
        bmesh.ops.delete(bm, geom=caps, context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    for ax, st, ex in ((0, da, more), (1, db, ())):
        if not st: continue
        l0, h0 = min(v.co[ax] for v in bm.verts), max(v.co[ax] for v in bm.verts); n = V([float(i == ax) for i in range(3)]); k = math.ceil(l0 / st)
        while k * st < h0 - 1e-5:
            if k * st > l0 + 1e-5: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * (k * st), plane_no=n, dist=1e-6)
            k += 1
        for q in ex: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * q, plane_no=n, dist=1e-6)
    if da and db and caps:
        for z in (hi, lo):
            es = [e for e in bm.edges if len(e.link_faces) == 1 and all(abs(v.co.z - z) < 1e-7 for v in e.verts)]; vs = list({v for e in es for v in e.verts})
            if not vs: continue
            ix = {v: i for i, v in enumerate(vs)}; P = np.array([(v.co.x, v.co.y) for v in vs]); E = np.array([[ix[v] for v in e.verts] for e in es]); A, B = P[E[:, 0]], P[E[:, 1]]
            def inside(Q):
                c = np.zeros(len(Q), int)
                for (ax_, ay), (bx, by) in zip(A, B):
                    if ay != by: c += ((Q[:, 1] > ay) != (Q[:, 1] > by)) & (Q[:, 0] < (bx - ax_) * (Q[:, 1] - ay) / (by - ay) + ax_)
                return c % 2 == 1
            (x0, y0), (x1, y1) = P.min(0), P.max(0); g = np.array([(q, j * db) for q in [i * da for i in range(math.floor(x0 / da), math.ceil(x1 / da) + 1)] + list(more) for j in range(math.floor(y0 / db), math.ceil(y1 / db) + 1)]); g = g[inside(g)]
            if len(g):
                near = np.full(len(g), 9.); ab = B - A; L2 = (ab ** 2).sum(1) + 1e-18
                for a_, d_, l_ in zip(A, ab, L2): t = np.clip(((g - a_) @ d_) / l_, 0, 1); near = np.minimum(near, np.hypot(*(g - a_ - t[:, None] * d_).T))
                g = g[near > (.0012 if more else .4 * min(da, db))]
            pts = [Vector(p) for p in P] + [Vector(p) for p in g]; r_ = delaunay_2d_cdt(pts, [tuple(map(int, e)) for e in E], [], 0, 1e-7); out, tri, org = r_[0], r_[2], r_[3]
            use = [vs[q[0]] if q and q[0] < len(vs) else bm.verts.new((p.x, p.y, z)) for p, q in zip(out, org)]; ce = np.array([[sum(out[i][k] for i in t) / 3 for k in (0, 1)] for t in tri]); ok = inside(ce)
            for t, k in zip(tri, ok):
                if k:
                    try: fc = bm.faces.new([use[i] for i in t]); fc.material_index = mi; fc.smooth = True
                    except ValueError: pass
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 4])
    for v in bm.verts: v.co = f(*v.co)
    bm.to_mesh(o.data); bm.free(); return fix_normals(o)
def onto(f, F, pts, x, b):
    """Outline in frame F, seen along its axis, as points (x, b) of the surface f; x, b = where to begin."""
    o = []
    for u, v in pts:
        X_, B_ = x, b
        for _ in range(12):
            q = f(X_, B_) - F.at; e = (q.dot(F.u) - u, q.dot(F.v) - v); h = .0008; dx = (f(X_ + h, B_) - f(X_ - h, B_)) / (2 * h); db = (f(X_, B_ + h) - f(X_, B_ - h)) / (2 * h); a11, a12, a21, a22 = dx.dot(F.u), db.dot(F.u), dx.dot(F.v), db.dot(F.v); D = a11 * a22 - a12 * a21
            if abs(D) < 1e-6 or abs(e[0]) + abs(e[1]) < 1e-6: break
            X_ -= max(-.01, min(.01, (e[0] * a22 - e[1] * a12) / D)); B_ -= max(-.01, min(.01, (a11 * e[1] - a21 * e[0]) / D))
        o.append((X_, B_))
    return o
def flat(outline, thick, d=0, holes=(), material='vinyl_dash', bevel=.0015, seg=3): return plate(outline, thick, (0, 0, d), (1, 0, 0), (0, 1, 0), holes, material, bevel, 'fl', seg)
def offp(P, e):
    """Closed outline (counterclockwise) moved outwards by e."""
    o = []; n = len(P)
    for i in range(n):
        (a, b), (c, d), (f, g) = P[i - 1], P[i], P[(i + 1) % n]; u, w = V((c - a, d - b, 0)).normalized(), V((f - c, g - d, 0)).normalized(); n1, n2 = V((u.y, -u.x, 0)), V((w.y, -w.x, 0)); k = (n1 + n2) / max(.3, 1 + n1.dot(n2)); o.append((c + k.x * e, d + k.y * e))
    return o
def bent(out, holes, f, thick=.003, d=0, da=.010, db=.010, c=.0008, more=(), material='vinyl_dash', dots=()):
    """Closed panel with openings, bent over the surface f(a, b, d): outline (counterclockwise) and holes, two skins with an even net (dots = more points of it), rims with a small round."""
    area = lambda P: sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(P, [*P[1:], P[0]])); L_ = []; vs, fs = [], []; tops, bots = [], []; pts2, seg_ = [], []
    for k, P in enumerate([out, *holes]):
        P = [p for p, q in zip(P, [P[-1], *P[:-1]]) if math.hypot(p[0] - q[0], p[1] - q[1]) > 4e-5]; P = P if (area(P) > 0) == (k == 0) else P[::-1]; Q = []
        for p, q in zip(P, [*P[1:], P[0]]): n = max(1, math.ceil(math.hypot((q[0] - p[0]) / da, (q[1] - p[1]) / db))); Q += [(lerp(p[0], q[0], j / n), lerp(p[1], q[1], j / n)) for j in range(n)]
        I = offp(Q, -c); M = offp(Q, -c * .3); n = len(Q); b0 = len(vs); h = thick / 2; vs += [(*p, d + z) for R_, z in ((I, h), (M, h - c * .3), (Q, h - c), (Q, c - h), (M, c * .3 - h), (I, -h)) for p in R_]
        fs += [(b0 + r_ * n + j, b0 + (r_ + 1) * n + j, b0 + (r_ + 1) * n + (j + 1) % n, b0 + r_ * n + (j + 1) % n) for r_ in range(5) for j in range(n)]; m = len(pts2); pts2 += I; seg_ += [(m + j, m + (j + 1) % n) for j in range(n)]; tops += range(b0, b0 + n); bots += range(b0 + 5 * n, b0 + 6 * n)
    P = np.array(pts2); E = np.array(seg_); A, B = P[E[:, 0]], P[E[:, 1]]
    def inside(Q):
        n = np.zeros(len(Q), int)
        for (ax_, ay), (bx, by) in zip(A, B):
            if ay != by: n += ((Q[:, 1] > ay) != (Q[:, 1] > by)) & (Q[:, 0] < (bx - ax_) * (Q[:, 1] - ay) / (by - ay) + ax_)
        return n % 2 == 1
    (x0, y0), (x1, y1) = P.min(0), P.max(0); g = np.array([(q, j * db) for q in [i * da for i in range(math.floor(x0 / da), math.ceil(x1 / da) + 1)] + list(more) for j in range(math.floor(y0 / db), math.ceil(y1 / db) + 1)]); g = np.concatenate([g, np.array(dots)]) if len(dots) else g; g = g[inside(g)]
    if len(g):
        near = np.full(len(g), 9.); ab = B - A; L2 = (ab ** 2).sum(1) + 1e-18
        for a_, d_, l_ in zip(A, ab, L2): t = np.clip(((g - a_) @ d_) / l_, 0, 1); near = np.minimum(near, np.hypot(*(g - a_ - t[:, None] * d_).T))
        g = g[near > (.0008 if len(dots) else .0012 if more else .4 * min(da, db))]
    r_ = delaunay_2d_cdt([Vector(p) for p in P] + [Vector(p) for p in g], [tuple(map(int, e)) for e in E], [], 0, 1e-8); po, tri, org = r_[0], r_[2], r_[3]; up, dn_ = [], []; mid = np.array([[sum(po[i][k] for i in t) / 3 for k in (0, 1)] for t in tri])
    for p, q in zip(po, org):
        if q and q[0] < len(P): up.append(tops[q[0]]); dn_.append(bots[q[0]])
        else: up.append(len(vs)); dn_.append(len(vs) + 1); vs += [(p.x, p.y, d + thick / 2), (p.x, p.y, d - thick / 2)]
    key = [q[0] if q else -1 for q in org]; wall = {frozenset(map(int, e)) for e in E}; by = {}; comp = [-1] * len(tri)      # regions between the outlines; slivers of no size outside them are left out
    for k, t in enumerate(tri):
        for i in range(3): by.setdefault(frozenset((t[i], t[(i + 1) % 3])), []).append(k)
    size = lambda t: abs((po[t[1]] - po[t[0]]).cross(po[t[2]] - po[t[0]]))
    for k in range(len(tri)):
        if comp[k] >= 0: continue
        comp[k] = k; q = [k]
        for m in q:
            t = tri[m]
            for i in range(3):
                e = (t[i], t[(i + 1) % 3])
                if frozenset((key[e[0]], key[e[1]])) in wall and -1 not in (key[e[0]], key[e[1]]): continue
                for h in by[frozenset(e)]:
                    if comp[h] < 0: comp[h] = k; q.append(h)
        big = max(q, key=lambda m: size(tri[m]))
        if size(tri[big]) > 1e-9 and inside(mid[big:big + 1])[0]: fs += [x for m in q for x in (tuple(up[i] for i in tri[m]), tuple(dn_[i] for i in tri[m][::-1]))]
    used = sorted({i for q in fs for i in q}); ix = {i: k for k, i in enumerate(used)}; o = new('bent', [f(*vs[i]) for i in used], [tuple(ix[i] for i in q) for q in fs], material); return fix_normals(o)
def sweep(path, secs, material='black_plastic', n=20, up=(0, 0, 1), p=2.6, wall=0):
    """Tube of flattened section along a path. secs = (width, height) per path point or one pair; p = squareness."""
    P = [V(x) for x in path]; m = len(P); S = []; S2 = []
    for i in range(m):
        t = (P[min(m - 1, i + 1)] - P[max(0, i - 1)]).normalized(); a = t.cross(V(up)).normalized(); b = a.cross(t); w, h = secs[i] if isinstance(secs, list) else secs; q = lambda c: math.copysign(abs(c) ** (2 / p), c)
        for L, k in ((S, 0), (S2, wall)): L.append([P[i] + a * (q(math.cos(TAU * j / n)) * (w / 2 - k)) + b * (q(math.sin(TAU * j / n)) * (h / 2 - k)) for j in range(n)])
    return loft(S + S2[::-1], material, 'sw', False, True) if wall else loft(S, material)
def spath(pts, n=6): return smooth_path(pts, n)
def ssec(pts, n=6): return [tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in pts], n)]
def screw(at, axis, r=.0035, l=.012, material='black_paint'):
    a, u, w = _fr(axis); o = [cyl(at, V(at) + a * r * .55, r, material, 14, bevel=r * .3), cyl(V(at) - a * l, at, r * .5, material, 8)]; t = V(at) + a * r * .56
    for d in (u, w): e = a.cross(d); o.append(loft([[t + a * h + d * i * r * .55 + e * j * r * .12 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h in (-r * .10, r * .01)], 'rubber'))
    return join(o)
def _fr(axis):
    a = V(axis).normalized(); r = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0)); u = a.cross(r).normalized(); return a, u, a.cross(u).normalized()
def plug(at, axis, up, w, h, l, n=4, material='white_plastic'):
    """Fixed half of an electrical plug, open towards axis."""
    a = V(axis).normalized(); F = Frame(at, u=V(up).cross(a), v=up); o = [F.plate(rr(-w / 2, -h / 2, w / 2, h / 2, .001), l, 0, material, [rr(-w / 2 + .0012, -h / 2 + .0012, w / 2 - .0012, h / 2 - .0012, .0006)], .0003, 1), F.plate(rr(-w / 2, -h / 2, w / 2, h / 2, .001), .002, -l / 2, material, bevel=.0003)]
    for i in range(n): o.append(box(F.p((i % ((n + 1) // 2) - ((n + 1) // 2 - 1) / 2) * w / ((n + 1) // 2 + .3), (h * .22 if i * 2 < n else -h * .22) if n > 2 else 0, 0), (.0008, l * .8, .0022) if abs(a.y) > .7 else (.0016, .0016, .0016), 'brass', 0))
    return join(o)

# icons in units, about 1 high
I_BEAM = [arc(.42, 90, -90, 10, .1), [(.1, .42), (-.1, .42), (-.22, .3), (-.28, 0), (-.22, -.3), (-.1, -.42), (.1, -.42)]]
I_BEAM = [[(-x, y) for x, y in l] for l in I_BEAM]
I_HI = I_BEAM + [[(.42, y), (.95, y)] for y in (-.36, -.12, .12, .36)]; I_LO = I_BEAM + [[(.42, y), (.92, y - .18)] for y in (-.3, -.1, .1, .3)]
I_RET = I_BEAM + [[(.5, -.35), (.42, 0), (.5, .35)], [(.4, .2), (.5, .38), (.62, .24)], [(.4, -.2), (.5, -.38), (.62, -.24)]]
I_HAZ = [[(-.55, -.4), (.55, -.4), (0, .55), (-.55, -.4)], [(-.28, -.24), (.28, -.24), (0, .24), (-.28, -.24)]]
I_ARROW = [(-.55, 0), (0, .5), (0, .24), (.5, .24), (.5, -.24), (0, -.24), (0, -.5)]                       # pointing to the viewer's left
I_FUEL = [[(-.3, -.5), (-.3, .45), (.12, .45), (.12, -.5), (-.36, -.5)], [(-.2, .12), (-.2, .33), (.02, .33), (.02, .12), (-.2, .12)], [(.12, .25), (.36, .05), (.36, -.3), (.28, -.36), (.22, -.3), (.22, -.05), (.12, -.05)]]
I_OIL = [[(-.75, .12), (-.5, .2), (-.3, .02), (-.3, -.28), (.3, -.28), (.85, .2), (.4, .08), (-.3, .08)], [(0, .08), (0, .28)], [(-.16, .3), (.16, .3)], [(1.0, .02), (1.0, -.12)]]
I_TEMP = [[(0, -.1), (0, .55)], [(0, .5), (.2, .5)], [(0, .3), (.2, .3)], [(0, .1), (.2, .1)], arc(.1, 0, 360, 8, 0, -.12), [(-.7, -.15), (-.55, -.05), (-.38, -.15), (-.2, -.05)], [(.2, -.05), (.38, -.15), (.55, -.05), (.7, -.15)], [(-.6, -.4), (-.42, -.3), (-.22, -.4), (0, -.3), (.22, -.4), (.42, -.3), (.6, -.4)]]
I_BATT = [[(-.6, -.38), (-.6, .25), (.6, .25), (.6, -.38), (-.6, -.38)], [(-.42, .25), (-.42, .4), (-.22, .4), (-.22, .25)], [(.42, .25), (.42, .4), (.22, .4), (.22, .25)], [(-.42, -.02), (-.18, -.02)], [(.18, -.02), (.42, -.02)], [(.3, -.14), (.3, .1)]]
I_BRAKE = [arc(.34, 0, 360, 18), arc(.52, 40, -40, 8), arc(.52, 140, 220, 8), [(0, .2), (0, -.06)], [(0, -.17), (0, -.2)]]
I_BELT = [arc(.13, 0, 360, 10, 0, .4), [(-.26, -.5), (-.26, .1), (-.12, .22), (.12, .22), (.26, .1), (.26, -.5)], [(-.22, .16), (.24, -.34)], [(-.3, -.36), (.3, -.36)]]
I_MIL = [[(-.45, -.3), (-.45, .2), (-.25, .2), (-.1, .34), (.25, .34), (.25, .2), (.42, .2), (.42, .05), (.56, .05), (.56, -.25), (.42, -.25), (.42, -.12), (.3, -.3), (-.45, -.3)], [(-.62, -.15), (-.62, .12)], [(-.62, 0), (-.45, 0)], [(-.1, .46), (.2, .46)]]
I_WASH = [[(-.45, .1), (-.5, -.45), (.5, -.45), (.45, .1), (-.45, .1)], [(0, .1), (0, .4)], arc(.2, 180, 90, 5, .0, .3), arc(.2, 90, 0, 5, 0, .3)]
I_WIPE = [arc(.95, 40, 140, 8, 0, -.45), arc(.35, 40, 140, 5, 0, -.45), [(.73, .16), (.27, -.22)], [(-.73, .16), (-.27, -.22)], [(.08, -.5), (-.1, .42)]]
I_DEFR = [[(-.6, -.4), (-.6, .4), (.6, .4), (.6, -.4), (-.6, -.4)]] + [[(x, -.6), (x + .08, -.35), (x - .08, -.1), (x, .2)] for x in (-.28, 0, .28)]
I_DEFF = [arc(1.0, 50, 130, 8, 0, -.45), [(.64, .32), (.42, -.36), (-.42, -.36), (-.64, .32)]] + [[(x, -.6), (x + .08, -.35), (x - .08, -.1), (x, .25)] for x in (-.25, 0, .25)]
I_MAN = [arc(.12, 0, 360, 8, .12, .42), [(.1, .24), (-.02, -.12), (-.38, -.08), (-.52, -.42)], [(.06, .1), (-.24, .06)]]
def I_AIR(up, dn): return I_MAN + ([[(-.95, .3), (-.42, .3)], [(-.58, .42), (-.42, .3), (-.58, .18)]] if up else []) + ([[(-1.0, -.35), (-.72, -.35)], [(-.84, -.25), (-.7, -.35), (-.84, -.47)]] if dn else [])
I_CAR = [[(-.95, -.25), (-.95, -.02), (-.55, .08), (-.3, .38), (.25, .38), (.5, .08), (.95, .02), (.95, -.25), (-.95, -.25)]]
I_REC = I_CAR + [[(.1, 0), (-.25, 0), (-.25, .2), (.2, .2)], [(.0, .1), (.12, 0), (0, -.1)]]; I_FRE = I_CAR + [[(-.9, .5), (-.1, .06)], [(-.3, .06), (-.08, .05), (-.16, .26)]]
I_BULB = [arc(.24, -50, 230, 12, 0, -.05), [(-.13, -.25), (-.13, -.45), (.13, -.45), (.13, -.25)], [(-.08, -.05), (0, -.12), (.08, -.05)], arc(.62, 40, 140, 8, 0, -.1), [(.36, .2), (.48, .3)], [(-.36, .2), (-.48, .3)], [(0, .38), (0, .52)]]
I_FAN = [arc(.16, 0, 360, 8, .22 * math.cos(k * 1.571), .22 * math.sin(k * 1.571)) for k in range(4)]
I_HORN = [[(-.5, .1), (-.5, -.1), (-.2, -.1), (.3, -.32), (.3, .32), (-.2, .1), (-.5, .1)], [(-.35, -.1), (-.35, -.3), (0, -.3), (0, -.18)]]
I_SMALL = [arc(.2, 90, -90, 6, .1), [(.1, .2), (.02, .1), (.02, -.1), (.1, -.2)], arc(.2, 90, 270, 6, -.1), [(-.1, .2), (-.02, .1), (-.02, -.1), (-.1, -.2)]] + [[(s * .4, y), (s * .62, y * 1.8)] for s in (-1, 1) for y in (-.14, 0, .14)]

# --- the planes of the cabin
C = Frame((STEER[0], .850, .785), 20)                 # instrument cluster, centre between the big dials
W = Frame(STEER, COLUMN_TILT)                                    # steering wheel
N = Frame((0, .9910, .5205), 20.5, k=1.0225)                       # centre panel: radio front 187 mm wide and 59 mm high (DIN front plate), the rest from ten photos solved together
HW = [(-.008, .1100), (.0035, .1120), (.060, .1172), (.115, .1192), (.175, .1204), (.240, .1212), (.262, .1205), (.283, .1172), (.296, .1108), (.3075, .1005), (.3165, .0875), (.3230, .0715), (.3265, .0525), (.3278, .0290), (.3283, 0)] if YEAR >= 1994 else [(-.008, .1118), (.0123, .1128), (.041, .1140), (.1155, .1153), (.1693, .1160), (.2215, .1159), (.240, .1147), (.2532, .1124), (.2673, .1076), (.2798, .0990), (.2877, .0890), (.2932, .0755), (.2957, .0560), (.2965, .0290), (.2966, 0)]      # its half width by height; narrower and lower until 1993
BW_ = [(0, 0), (.0040, .0040), (.0540, .0616), (.0544, .0626), (.1046, .1207), (.30, .3161)]
def BW(b): i = next((k for k in range(len(BW_) - 1) if b <= BW_[k + 1][0]), len(BW_) - 2); (a0, b0), (a1, b1) = BW_[i], BW_[i + 1]; return b0 + (b - a0) * (b1 - b0) / (a1 - a0)
def grow(o, at=None):
    """The radio faces are drawn on 50 mm high fronts; the car's are 58 mm. Stretch along the panel, or only shift (round knobs, at = their height)."""
    apply(o); o.data = o.data.copy() if o.data.users > 1 else o.data
    for v in o.data.vertices: b = (v.co - N.at).dot(N.v) / N.k if at is None else at; v.co += N.v * (BW(b) - b) * N.k
    return o
#                                        # centre panel; b runs from the lower edge of the CD player's slot upwards
YF = lambda x: WS_BASE[1] + .028 + (.735 - WS_BASE[1]) * (abs(x) / .66) ** 1.9      # front edge, follows the windscreen's foot

def dn(y, z): w = ss((.850 - z) / .115) if z > .655 else ss((z - .48) / .175); return y + .027 * w, z + .025 * w      # the seam and what hangs on it: 27 mm further back, 25 mm higher (photos)
def dnv(P): return [V((p[0], *dn(p[1], p[2]))) for p in P]

# --- the padded upper dash as a surface S(x, b), b = 0 at the windscreen, .45 at the lower seam
R_C = [(.700, .860), (.765, .851), (.806, .838), (.828, .815), (.836, .765), (.848, .710), (.856, .655)]      # heights: Mazda's side elevation and one frontal photo solved for its camera
R_P = [(.700, .858), (.765, .841), (.815, .805), (.845, .764), (.878, .722), (.876, .684), (.856, .653)]
R_O = [(.775, .815), (.812, .806), (.848, .792), (.874, .769), (.892, .732), (.888, .692), (.858, .653)]
R_E = [(.785, .812), (.824, .804), (.867, .789), (.895, .767), (.908, .732), (.904, .690), (.870, .651)]
R_F = [(.782, .806), (.814, .798), (.850, .786), (.878, .765), (.893, .732), (.888, .692), (.860, .651)]
def st(x, R, k=0): return [x] + [v for y, z in (dn(*q) for q in R) for v in (y + k, z)]
PAD = [st(-.630, R_F), st(-.620, R_E), st(-.607, R_O), st(-.575, R_O), st(-.545, R_O), st(-.46, [(.735, .838)] + R_P[1:]), st(-.23, R_P), st(-.155, R_C, .003), st(-.10, R_C), st(.10, R_C), st(.155, R_C), st(.35, R_C), st(.46, [(.735, .838)] + R_C[1:]), st(.545, R_O), st(.575, R_O), st(.607, R_O), st(.620, R_E), st(.630, R_F)]
_rows = {}
def rows(x):
    k = round(x, 5)
    if k not in _rows:
        q = table(PAD, x); Q = [(q[2 * i], q[2 * i + 1]) for i in range(7)]; y = YF(x); z1 = .853 - .043 * (abs(x) / .66) ** 2
        _rows[k] = [(y + .001, z1 - .010), (y + .003, z1), (lerp(y, Q[0][0], .5), lerp(z1, Q[0][1], .62) + .001)] + Q
    return _rows[k]
def cr(P, t):
    n = len(P) - 1; t = min(max(t, 0), n); i = min(int(t), n - 1); f = t - i; a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n)]
    return tuple(.5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f ** 3) for j in range(2))
def surf(R):
    def pos(x, b): y, z = cr(R(x), b / .05); return V((x, y, z))
    def f(x, b, d=0):
        e = .002; t1 = pos(x + e, b) - pos(x - e, b); t2 = pos(x, b + e) - pos(x, b - e); n = t1.cross(t2).normalized()
        return pos(x, b) + n * d
    return f
S = surf(rows)
def hit(f, x, F, s, hi=.45, lo=.04):
    """b at which the surface, seen along the frame's axis, has the height s in frame F."""
    b = hi; g = lambda b: (f(x, b) - F.at).dot(F.v) - s * F.k; g0 = g(b)
    while b > lo:
        b1 = b - .003; g1 = g(b1)
        if g0 <= 0 <= g1: return b1 + .003 * g1 / (g1 - g0 + 1e-12)
        b, g0 = b1, g1
    return hi if g(hi) > 0 else lo
# lower dash, below the seam
LOW_P = [(.856 if YEAR >= 1994 else .863, .655), (.864, .642), (.858, .604), (.838, .566), (.804, .532), (.770, .510)]
LOW_D = [(.856, .655), (.870, .619), (.8684, .5995), (.838, .572), (.788, .5385), (.738, .503)]
LOW_F = [(.856, .655), (.869, .620), (.8684, .6015), (.864, .587), (.855, .5795), (.8466, .5755)]
LOWT = [st(-.630, LOW_P, .012), st(-.585, LOW_P, .005), st(-.20, LOW_P), st(-.12, LOW_P), st(.12, LOW_D), st(.30, LOW_D), st(.426, LOW_D), st(.446, LOW_F), st(.590, LOW_F), st(.630, LOW_F, .008)]
OD_ = round_poly([(-.2085, .003), (-.5585, .003), (-.5785, .150), (-.5600, .247), (-.1885, .247), (-.1735, .165)], [.004, .004, .05, .008, .008, .05], 6) if YEAR >= 1994 else round_poly([(-.2115, .003), (-.5465, .003), (-.5465, .060), (-.5170, .247), (-.2030, .247), (-.2055, .120)], [.005, .005, .05, .010, .005, .05], 6)      # lid of the glove box; 1990-93 after three photos
def _odx(b): return min(-lerp(p[0], q[0], (b - p[1]) / (q[1] - p[1])) for p, q in zip(OD_, [*OD_[1:], OD_[0]]) if (p[1] - b) * (q[1] - b) <= 0 and p[1] != q[1] and p[0] > -.35)
XO = {1: [(0, .2425), (.30, .2425)], -1: [(0, .2060)] + [(b, _odx(b) - .0025) for b in (.02, .05, .075, .1, .125, .14, .15, .16, .17, .18, .19, .205, .22, .238)] + [(.30, _odx(.238) - .0025)]}      # outer edge of the side pieces by b
def flank(z):                                                      # half width and place of the centre panel's side at height z
    b = (z - .5055) / (.9367 * N.k); return .0004 + N.k * table(HW[:7], b)[0], .991 - .3739 * (z - .5055) - .030
def _fa(sx, b):
    z = L(sx * .125, min(b, .05)).z; z = z if b <= .05 else lerp(z, .452, (b - .05) / .197); w, y = flank(z); return V((sx * w, y, z))
def FW(sx, x, b): a = abs(_fa(sx, b).x); return .12 * (abs(x) - a) / (table(XO[sx], b)[0] - a)
def flow(sx):
    """Side piece as f(s, b, d): s 0 at the centre panel, .12 at the outer edge; above it follows L, below it turns into a wall along the tunnel."""
    def pos(s, b):
        t = s / .12; A1 = _fa(sx, b); B = L(sx * table(XO[sx], b)[0], b); m = ss((b - .055) / .09); A = L(A1.x, b).lerp(A1, m)
        c1 = lerp(A, B, 1 / 3).lerp(V((A.x + sx * .004, lerp(A.y, B.y, .72), lerp(A.z, B.z, .04))), m); c2 = lerp(A, B, 2 / 3).lerp(V((lerp(B.x, A.x, .72), B.y + .010, lerp(B.z, A.z, .40))), m); u = 1 - t
        return A * u ** 3 + c1 * (3 * u * u * t) + c2 * (3 * u * t * t) + B * t ** 3
    def f(s, b, d=0):
        e = .0006; n = (pos(s, b + e) - pos(s, b - e)).cross(pos(s + e, b) - pos(s - e, b)).normalized(); n = n if n.dot(V((sx, 1, .1))) > 0 else -n; return pos(s, b) + n * d
    return f
def lrows(x): q = table(LOWT, x); return [(q[2 * i], q[2 * i + 1]) for i in range(6)]
L = surf(lrows)                                                   # b 0 .. .25

def panel_outline(e=0):
    """Edge of the centre panel in frame N, clockwise from the lower left; e = grow."""
    R_ = ssec([(w, b) for b, w in HW], 2); o = []
    for k, (a, b) in enumerate(R_): (a0, b0), (a1, b1) = R_[max(k - 1, 0)], R_[min(k + 1, len(R_) - 1)]; h = math.hypot(a1 - a0, b1 - b0); na, nb = (b1 - b0) / h, -(a1 - a0) / h; na, nb = (0, 1) if k == len(R_) - 1 else (na, nb); o.append((a + na * e, b + (nb * e if b > .14 else -e if e > 0 and b < 0 else -e * .4 if b < 0 else 0)))
    Q = o + [(-a, b) for a, b in o[-2::-1]]
    return Q

_TR = [(.60, .490), (.66, .485), (.80, .468), (.92, .452), (1.00, .446), (1.06, .448), (1.15, .450), (1.33, .450), (1.40, .462), (1.50, .476), (1.60, .480), (1.81, .480)]
TR = lambda y: table(_TR, y)[0]                                    # roof of the tunnel (shell)
# D shaped loop of the meter hood and cluster: half width, top, bottom, height of the widest point
def dloop(hw, top, bot, v0, n=112, lo=5.0, up=2.15, notch=0):
    o = []
    for k in range(n):
        t = TAU * k / n; c, s_ = math.cos(t), math.sin(t); p = up if s_ >= 0 else lo; q = lambda z: math.copysign(abs(z) ** (2 / p), z); a = hw * q(c); b = v0 + ((top - v0) if s_ >= 0 else (v0 - bot)) * q(s_)
        if notch and s_ < 0 and b < v0 - (v0 - bot) * .5: b += notch * ss((.088 - abs(a)) / .016)
        o.append((a, b))
    return o
WIN = (.168, .073, -.0545, -.025)

HOOD = (.188, .092, -.114, -.062)                     # outer line of the meter hood
def hood_line(d, e=0):
    """Outer line of the hood d behind (-) or in front of the dials' plane; behind the seam it draws in so that it clears the panels below."""
    i = table([[-.075, .0045, .030], [-.040, .0025, .020], [-.005, .0010, .005], [.0, 0, 0], [1, 0, 0]], d); return dloop(HOOD[0] - i[0] + e, HOOD[1] - i[0] + e, HOOD[2] + i[1] - e, HOOD[3])
def run(P):
    """The points of a loop between two gaps (None), from the car's left to its right."""
    k = next(i for i, p in enumerate(P) if p is None); Q = [p for p in P[k:] + P[:k] if p]; return Q if Q[0][0] > Q[-1][0] else Q[::-1]
# front edge of the pad: it runs under the rubber below the glass over the whole width (photos from above and from the seats); x, way forward, way up of the edge; it stays behind the blocks under the glass (x .45) and the clips of the moulding (x .196, .392, .588)
REACH = [(0, 0, 0), (0.05, -0.0036, -0.0007), (0.1, -0.0123, -0.0021), (0.15, -0.0214, -0.003), (0.178, -0.0215, -0.0029), (0.196, -0.0224, -0.0028), (0.212, -0.0235, -0.0027), (0.25, -0.0282, -0.0022), (0.3, -0.0311, -0.0016), (0.35, -0.0334, -0.0009), (0.372, -0.0294, -0.001), (0.392, -0.0298, -0.0011), (0.406, -0.0299, -0.001), (0.42, -0.0292, -0.0005), (0.432, -0.0225, 0.0), (0.45, -0.031, 0.0007), (0.469, -0.0348, 0.0011), (0.485, -0.0357, 0.0013), (0.5, -0.0356, 0.0015), (0.54, -0.035, 0.0023), (0.565, -0.0338, 0.003), (0.582, -0.029, 0.0027), (0.6, -0.0286, 0.0022), (0.612, -0.0323, 0.0023), (0.622, -0.0329, 0.0026), (0.63, -0.0318, 0.004)]
def reach(f, b1=.076, T=REACH):
    """Surface f with its front edge (b below .05) drawn forward; from b1 (a number, or by |x|) on it is f itself."""
    bx = b1 if callable(b1) else lambda a: b1
    def pos(x, b): w = 1 - ss((b - .05) / (bx(abs(x)) - .05)); e = table(T, abs(x)); return f(x, b) + V((0, e[0] * w, e[1] * w))
    def g(x, b, d=0):
        if not d: return pos(x, b)
        e = .002; n = (pos(x + e, b) - pos(x - e, b)).cross(pos(x, b + e) - pos(x, b - e)).normalized(); return pos(x, b) + n * d
    return g
def dash_pad():
    # upper pad: one skin with the openings for the centre panel, the cluster and the air bag, bent over the surface
    co = run([p if p and p[1] < .4495 else None for p in [(-a * N.k, hit(S, -a * N.k, N, b)) if b > .12 else None for a, b in panel_outline(.0012)]])
    hd = run([(C.at.x - a, hit(S, C.at.x - a, C, b)) if b > -.090 else None for a, b in dloop(.180, .083, -.115, -.06)])
    out = [(-.629, .012), (-.629, .0), (.629, 0), (.629, .45), (hd[0][0], .45)] + hd + [(hd[-1][0], .45), (co[0][0], .45)] + co + [(co[-1][0], .45), (-.629, .45)]
    bag = [(-x, b) for x, b in round_poly([(.190, .126), (.515, .134), (.530, .306), (.206, .312)], [.05, .06, .03, .03], 9)]
    slots = []
    for sx in (1, -1):
        for k in range(16): x0 = sx * (.062 + k * .0225); slots.append(rr(min(x0, x0 + sx * .019), .078, max(x0, x0 + sx * .019), .0875, .002, 2))
    pad = bent(out, [bag] + slots + [onto(S, vent_f(sx), circ(.0375, n=96), .577 * sx, .328) for sx in (1, -1)] + [onto(S, vent_d(sx), DEM(.001, sx), .573 * sx, .190) for sx in (1, -1)], reach(S), .0045, -.00225, .0150, .0120, .0014, [sx * q for sx in (1, -1) for q in (.6055, .6085, .6110, .6135, .6160, .6180, .6200, .6220, .6240, .6260, .6275)], dots=[(sx * (.6055 + .0017 * i), .262 + .0032 * j) for sx in (1, -1) for i in range(13) for j in range(43)])
    pad = neat(pad, lambda e: [loft([[C.p(a, b, d) for a, b in hood_line(d, .0004 + e)] for d in (-.090, -.075, -.040, -.005, .0, .070)], 'vinyl_dash')])      # edge cut to the meter hood
    o = [pad, wrap(flat([(x + (.010 if x > -.36 else -.010), b + (.010 if b > .22 else -.010)) for x, b in bag], .0014, -.0065, [[(x - (.012 if x > -.36 else -.012), b - (.012 if b > .22 else -.012)) for x, b in bag]], 'black_plastic', .0003, 1), S, .012, .010)]
    # dish round the outer vents
    for sx in (1, -1): F = vent_f(sx); o.append(F.lathe([(.004, .0385), (.0015, .0378), (-.004, .0368), (-.016, .036), (-.016, .0375), (-.004, .0385)], material='vinyl_dash', closed=True))
    # rolled edge round the centre opening
    o.append(tube([S(x, b, -.0015) for x, b in co if b < .447], .0038, 'vinyl_dash', 10))
    # ends of the pad: closed down to the seam
    for sx in (1, -1): x = .6285 * sx; ring_ = [S(x, .45 * k / 40, -.001) for k in range(41)]; m = V((x, .82, .742)); o.append(new('e', ring_ + [m], [(k, k + 1, 41) for k in range(40)] + [(40, 0, 41)], 'vinyl_dash'))
    part('ca_dash_pad', *o)
def end_line(sx): return [dn(*p) for p in ((.800, .792), (.848, .781), (.874, .762), (.891, .732), (.886, .690))]
def top(sx): return [(0, .001), (.12, .001)]                       # upper edge of the side pieces
def g_dash():
    dash_pad()
    # defroster grille ribs are in the skin; the cap over the middle fixing bolt sits between the two slots
    part('ca_dash_hole_cover', wrap(flat(rr(-.022, .060, .022, .084, .006), .003, .0012, material='black_plastic', bevel=.001), S, .01, .01))
    # lower dash, driver's side, with three switch openings and the bonnet lever's recess
    ho = [rr(c - .0295, .034 - .0185, c + .0295, .034 + .0185, .008) for c in SWX]
    outl = [(.6295, .001), (.4365, .001), (.4365, .2485), (.6165, .2485), (.6295, .2035)]
    lo = bent(outl, ho + [rr(.535, .206, .605, .232, .004)], L, .003, -.0015, .012, .010, .001)
    F = Frame(L(.57, .219), 20); rec = join([F.plate(rr(-.036, -.012, .036, .013, .004), .0015, -.022, bevel=.0004, material='black_plastic')] + [box(F.p(s * .0355, 0, -.011), (.0015, .024, .028), 'black_plastic', .0003) for s in (-1, 1)])
    side = lambda sx, R, fy: new('s', [p for k in range(26) for p in (V((sx * .6555, *cr(R(sx * .655), 5 * k / 25))), V((sx * .6555, fy, cr(R(sx * .655), 5 * k / 25)[1])))], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(25)], 'black_plastic')
    part('ca_dash_lower_l', lo, rec, wrap(flat([(.446, .004), (.427, .004), (.427, .240), (.446, .240)], .0012, -.0050, material='black_plastic', bevel=.0002, seg=1), L, .010, .010))
    # end panels beside the doors with the two bolt covers each
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        F = Frame((sx * .6305, 0, 0), u=(0, -sx, 0), v=(0, 0, 1)); q = -sx; ol = [(.7632, .802)] + end_line(sx) + [dn(*p) for p in ((.862, .655), (.866, .620), (.846, .582) if sx > 0 else (.838, .566), (.818, .560) if sx > 0 else (.782, .512))] + [(.7632, .548), (.7628, .660)]      # front edge flush with the covers, right behind the welt
        ol = round_poly([(q * y, z) for y, z in ol], .012 if YEAR >= 1994 else [.012] + [0] * (len(ol) - 7) + [.012] * 6, 4); hs = [round_poly([(q * .765, a), (q * .795, a), (q * .795, a + .045), (q * .765, a + .045)], .003, 3) for a in (.575, .700)]
        # front edge bent outwards, its lip stands right behind the welt of the door opening (welt's rear end y .763; x .6485 to .6605, above z .67 x .6395 to .6515)
        fe = [(.560, .7637, .6525), (.645, .7637, .6525), (.668, .7637, .6435), (.768 if sx > 0 else .790, .7637, .6435)]      # left: ends below the roof loom, which crosses here at z .775 to .795
        lip = loft([[V((sx * x, y, z)) for x, y in ((.6305, y0), (x1, y0), (x1, y0 + .002), (.6305, y0 + .002))] for z, y0, x1 in fe], 'black_plastic')
        lip = join([lip, F.plate([(q * y, z) for y, z in ((.7385, .708), (.7650, .708), (.7650, .790), (.7385, .790))], .0024, -.0010, 'black_plastic', bevel=.0005)])      # flap inboard of the loom: closes the view past the welt to the frame and the plugs
        part('ca_dash_end_' + n_, F.plate(ol, .003, -.0015 , 'black_plastic', hs, .0008) if YEAR >= 1994 else cut(F.plate(ol, .003, -.0015, 'black_plastic', bevel=.0008), [F.plate(h, .012, 0, 'black_plastic', bevel=0) for h in hs]), lip)
        for k, a in enumerate((.700, .575)): part(f'ca_dash_side_cover_{n_}{k + 1}', F.plate(round_poly([(q * 0.7655, a + .0005), (q * 0.7945, a + .0005), (q * 0.7945, a + .0445), (q * 0.7655, a + .0445)], .003, 3), .003, -.0030, 'black_plastic', bevel=.001), F.plate(round_poly([(q * 0.7690, a + .004), (q * 0.7910, a + .004), (q * 0.7910, a + .041), (q * 0.7690, a + .041)], .002, 2), .007, .0010, 'black_plastic', [round_poly([(q * 0.7710, a + .006), (q * 0.7890, a + .006), (q * 0.7890, a + .039), (q * 0.7710, a + .039)], .001, 1)], .0003))
    # knee panel under the column: wide, smooth, with a deep bay for the column that reaches up to the seam on both sides
    sg = lambda v, q: math.copysign(abs(v) ** q, v); sco = [(.33775 + .0788 * sg(math.cos(math.radians(a)), .50), .030 + .115 * sg(math.sin(math.radians(a)), .72)) for a in range(0, 181, 9)]
    kn = bent([(.4335, .004), (.4165, .004)] + sco + [(.259, .004), (.2445, .004), (.2445, .240), (.2525, .250), (.4255, .250), (.4335, .240)], [], L, .003, -.0015, .012, .010)
    part('ca_lower_panel', kn, tube([L(x, b, .0014) for x, b in [(.4165, .006)] + sco + [(.259, .006)]], .0032, 'black_plastic', 10), bent([(.262, .2425), (.416, .2425), (.416, .2500), (.262, .2500)], [], L, .0012, -.0042, .02, .01, .0003, material='zinc'), *[screw(L(x, .241, .0005), L(x, .241, 1) - L(x, .241)) for x in (.2560, .4225)], *[box(L(x, .06, -.008), (.008, .016, .010), 'black_plastic', .001) for x in (.2520, .4260)])
    # the two side pieces: from the seam (mirror switch and lighter, coin pocket) in one sweep down to the tunnel beside the centre panel
    F = LT(); to = lambda sx, P: [(FW(sx, x, b), b) for x, b in P]; ol = lambda sx: top(sx) + [(.12, .235), (.112, .247), (0, .247)]
    G = flow(1); part('ca_dash_lower_c', loft([[V((x, y, z)) for y, z in ((.8765, .668), (.8765, .694), (.8752, .694), (.8752, .668))] for x in (.134, .146, .158)], 'black_plastic'), bent(ol(1), ([to(1, rr(.196, .013, .2385, .051, .007))] if YEAR >= 1993 else []) + ([MAP(1)[1]] if YEAR < 1994 else []) + [to(1, onto(L, F, circ(.0195, n=40), .157, .030))], G, .003, -.0015, .008, .009), wrap(flat(rr(.012, .188, .042, .213, .003, 3), .0030, .0014, material='black_plastic', bevel=.001), G, .01, .01))
    pk = round_poly([(-.140, .016), (-.196, .014), (-.190, .056), (-.148, .056)], .003, 3); F = Frame(L(-.168, .036), 5); G = flow(-1); q = [(lerp(-.168, x, .82), lerp(.036, b, .82)) for x, b in pk]; q2 = [(lerp(-.168, x, .86), lerp(.036, b, .86)) for x, b in pk]
    rim = lambda P, d: [F.p(-(x + .168), .036 - b, d) for x, b in P]; edge = lambda P, e: [L(lerp(-.168, x, 1 + e), lerp(.036, b, 1 + e), -.0022) for x, b in P]
    st = [(k * .0235 + .003, table(XO[-1], k * .0235 + .003)[0]) for k in range(11)]
    lip = lambda a, b: loft([[V((x, y, z)) for y, z in ((.8765, .668), (.8765, .694), (.8752, .694), (.8752, .668))] for x in (a, lerp(a, b, .5), b)], 'black_plastic')
    pocket = [cut(loft([edge(pk, .06), rim(q2, -.030)], 'black_plastic'), [loft([[p + (a - b) * .2 for p, a, b in zip(edge(pk, -.02), edge(pk, -.02), rim(q, -.028))], rim(q, -.028)], 'black_plastic')])] if YEAR >= 1996 else []      # 1990-95: a lamp sits there
    part('ca_dash_lower_r', lip(-.134, -.207), bent([(-w - .008, b) for b, w in st] + [(.006 - w, b) for b, w in st[::-1]], [], L, .0012, -.0062, .010, .012, .0003, material='black_plastic'), bent(ol(-1), [to(-1, pk) if YEAR >= 1996 else MAP(-1)[1]], G, .003, -.0015, .008, .009), *pocket, wrap(flat(rr(.012, .188, .042, .213, .003, 3), .0030, .0014, material='black_plastic', bevel=.001), G, .01, .01))
    if YEAR < 1996: map_lamps()
    frame()

SWX = (.5945, .5325, .4705)                                       # cruise, dimmer, rear defroster
def vent_f(sx): x = .577 * sx; b = .328; p = S(x, b); return Frame(p, 15)
_DO = [(.0293, .0309), (.0280, .0392), (.0244, .0451), (.0176, .0461), (.0093, .0424), (-.0010, .0341), (-.0098, .0201), (-.0169, .0045), (-.0232, -.0136), (-.0267, -.0260), (-.0271, -.0353), (-.0240, -.0439), (-.0185, -.0482), (-.0064, -.0499), (.0080, -.0507), (.0193, -.0494), (.0252, -.0444), (.0287, -.0333), (.0297, -.0109)]
_DI = [(.0250, .0301), (.0235, .0371), (.0177, .0391), (.0103, .0348), (.0022, .0274), (-.0065, .0128), (-.0137, -.0028), (-.0193, -.0195), (-.0217, -.0304), (-.0207, -.0368), (-.0172, -.0401), (-.0081, -.0411), (.0040, -.0416), (.0168, -.0404), (.0213, -.0366), (.0236, -.0264), (.0249, -.0039)]
def side(P, sx): return P if sx > 0 else [(a, -b) for a, b in P[::-1]]                             # the right nozzle is the left one's mirror picture
def _loop(P, e): return offp([tuple(p[:2]) for p in smooth_path([(a, b, 0) for a, b in P], 2, True)], e)
def DEM(e=0, sx=1): return side(_loop(_DO, e - .0025), sx)         # side window nozzle of 1994-97: straight towards the middle and at the rear, round outside
def DEMI(e=0, sx=1): return side(_loop(_DI, e), sx)
def dem_ribs(F, sx):                                              # five blades across, slanting forward to the outside
    o = []
    for (a0, b0), (a1, b1) in (((.0244, .0176), (.0099, .0334)), ((.0240, -.0018), (.0014, .0236)), ((.0228, -.0222), (-.0061, .0109)), ((.0172, -.0390), (-.0125, -.0037)), ((-.0027, -.0398), (-.0181, -.0209))):
        l = math.hypot(a1 - a0, b1 - b0); u, v = (a1 - a0) / l, (b1 - b0) / l; a0, b0, a1, b1 = a0 - u * .002, b0 - v * .002, a1 + u * .002, b1 + v * .002
        o.append(loft([[F.p(a - v * q, sx * (b + u * q), d) for q, d in ((-.0006, -.0012), (.0006, -.0012), (.0044, -.0100), (.0032, -.0100))] for a, b in ((a0, b0), (a1, b1))], 'black_plastic'))
    return o
def vent_d(sx):
    x = .573 * sx; b = .190; e = .004; p = S(x, b); n = (S(x, b, 1) - p).normalized(); u = V((-sx, 0, 0)); u = (u - n * u.dot(n)).normalized(); f = Frame(p, u=u, v=n.cross(u)); f.w = n; return f
def LT(): return Frame(L(.157, .030), 14)

def frame():
    """Steel frame inside the dash: bent tube, end plates, the U shaped centre bracket, the two straps for the air bag, the column brackets."""
    Pa = spath([(-.614, .825, .765), (-.55, .787, .748), (-.40, .763, .738), (-.24, .765, .735), (-.15, .775, .722), (-.07, .780, .702), (.07, .780, .702), (.15, .770, .722), (.22, .748, .738), (.35, .738, .740), (.52, .752, .748), (.614, .825, .765)], 9); o = [tube(Pa, .0175, 'zinc_yellow', 18)]
    for sx in (1, -1):
        F = Frame((sx * .6225, 0, 0), u=(0, -sx, 0), v=(0, 0, 1)); q = -sx; pl = round_poly([(q * y, z) for y, z in [(.800, .815), (.845, .815), (.862, .755), (.850, .600), (.788, .595), (.786, .70)]], .008, 4)
        o += [cyl((sx * .6215, .7935, z), (sx * x1, .7935, z), .0055, 'zinc_yellow', 18) for z, x1 in ((.735, .6365), (.655, .6400))]            # spacers to the body side
        o += [F.plate(pl, .0025, 0, 'zinc_yellow', [(q * .825, .7595, .006), (q * .825, .6345, .006), (q * .828, .69, .008)], .0004), box((sx * .6105, .7885, .713 if YEAR > 1998 else .68875), (.025, .0025, .225 if YEAR > 1998 else .1765), 'zinc_yellow', .001), box((sx * .6105, .848, .690), (.025, .0025, .17), 'zinc_yellow', .001)]
    for sx in (1, -1):                                             # legs of the centre bracket
        q = [V((sx * .104, .775, .735)), V((sx * .106, .815, .640)), V((sx * .106, .905, .540))]; w = V((0, .017, .009))
        o += [loft([[p - w, p + w, p + w + V((sx * .0025, 0, 0)), p - w + V((sx * .0025, 0, 0))] for p in smooth_path(q, 6)], 'zinc_yellow'), loft([[p - w * 1.0 - V((sx * .008, 0, 0)), p - w - V((0, 0, 0)), p - w + V((0, .002, .001)), p - w + V((-sx * .008, .002, .001))] for p in smooth_path(q, 6)], 'zinc_yellow')]
    o += [box((s * .1065, .905, .5310), (.019, .035, .0025), 'zinc_yellow', .001) for s in (-1, 1)] + [box((s * .1065, .888, .5370), (.019, .0025, .014), 'zinc_yellow', .001) for s in (-1, 1)]
    for x in (-.41, -.27): o += [box((x, .772, .7615), (.030, .066, .0028), 'zinc_yellow', .001), box((x, .748, .752), (.026, .0028, .020), 'zinc_yellow', .001), box((x, .776, .752), (.026, .0028, .020), 'zinc_yellow', .001)]
    for x in (.29, .41): o.append(sweep(fillet_path([(x, .737, .757), (x, .757, .750), (x, .765, .727), (x, .785, .724)], .008), (.024, .0028), 'zinc_yellow', 12, up=(0, .5, 1), p=8))
    o.append(box((.35, .782, .7225), (.15, .030, .0025), 'zinc_yellow', .001)); D = (0, -.045, -.037); [move(x, D) for x in o]
    part('ca_dash_frame', *o)
    b = [bolt((s * .1095, .905, .545), (s, 0, 0), .010, .010, 'zinc_yellow') for s in (1, -1)] + [bolt((s * .6240, .825, z), (s, 0, 0), .006, .016, 'zinc_yellow') for s in (1, -1) for z in (.7595, .6345)]; [move(x, D) for x in b]; b += [bolt((0, YF(0) + .055, .8495), (0, 0, 1), .006, .016, 'zinc_yellow')]
    part('ca_dash_bolts', *b)

# --- round eyeball vents
def eyeball(F, turn=0):
    r = .0355; o = [F.lathe([(-.0186, r + .0022), (-.0172, r + .0022), (-.0172, r - .004), (-.0186, r - .004)], material='black_plastic', closed=True, seg=40), F.lathe([(-.014, r - .001), (-.004, r - .0002), (.0015, r), (.0035, r - .0012), (.0042, r - .0032), (.003, r - .006), (-.001, r - .0085), (-.010, r - .0095), (-.026, r - .0075), (-.030, r - .006), (-.030, r - .0045), (-.014, r - .003)], closed=True, seg=56)]
    G = F.sub(0, 0, -.006, turn); R = .0262
    o.append(G.lathe([(.0045, R * .93), (.0048, R * .97), (.0030, R * 1.0), (-.004, R * 1.02), (-.014, R * .97), (-.022, R * .83), (-.022, R * .80), (-.013, R * .93), (-.003, R * .95)], material='black_plastic_gloss', closed=True, seg=56))
    for k in range(4):                                           # curved bars and the deep blades behind them
        t = k * TAU / 4; c, s_ = math.cos(t), math.sin(t); P = [(R * .94 * q, .0045 + .003 * (1 - q * q)) for q in (0, .25, .5, .75, 1)]
        o.append(tube([G.p(c * a, s_ * a, d) for a, d in P], .0009, 'black_plastic_gloss', 8)); o.append(loft([[G.p(c * R * .9 * i - s_ * j * .0006, s_ * R * .9 * i + c * j * .0006, d) for i, j in ((0, -1), (1, -1), (1, 1), (0, 1))] for d in (.004, -.016)], 'black_plastic'))
    o += [tube([G.p(math.cos(TAU * k / 40) * R * .55, math.sin(TAU * k / 40) * R * .55, .0062) for k in range(40)], .0009, 'black_plastic_gloss', 8, closed=True), G.lathe([(-.006, .0028), (.0075, .0030), (.0105, .0026), (.0112, .0014), (.0114, 0)], material='black_plastic_gloss', seg=20)]
    o.append(G.lathe([(-.016, R * .56), (.003, R * .56), (.003, R * .52), (-.016, R * .52)], material='black_plastic', closed=True, seg=40)); return join(o)

def dem_cup(F, sx, e):
    P = DEMI(.0030 - e, sx); q = lambda b: (sx * b + .044) / .085; up, lo = (-.0132, lambda b: -.0150 - .0235 * q(b)) if not e else (-.0100, lambda b: -.0150 + e - .0235 * q(b)); return loft([[F.p(a, b, lo(b)) for a, b in P], [F.p(a, b, up) for a, b in P]], 'black_plastic')
def dem_duct(F, sx, wall):
    a = S(sx * .392, .083, -.018) + V((0, .010, -.002)); u, w = (.012, .034) if YEAR >= 1994 else (-.001, .021); e = F.p(u, sx * .038, -.0225); m = V((sx * .505, .722, .812)); d = (e - m).normalized(); P = [a, a + V((sx * .05, .012, -.004)), m, e - d * .014, e + d * .004]; Q = [(.022, .016), (.026, .016), (.030, .020), (w, .0205), (w, .0205)]
    return [sweep(spath(P, 6), ssec(Q, 6), 'black_plastic', 18, wall=.0012)] if wall else [sweep([P[-2], P[-1] + d * .001], (w - .0012, .0193), 'black_plastic', 18)]
def g_duct():
    part('ca_vent_l', eyeball(vent_f(1), 6)); part('ca_vent_r', eyeball(vent_f(-1), 40)); part('ca_vent_cl', eyeball(N.sub(-VA, VB), 8)); part('ca_vent_cr', eyeball(N.sub(VA, VB), 45))
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        F = vent_d(sx); o = [F.plate(DEM(.0025, sx), .004, .0008, 'black_plastic', [DEMI(0, sx)], .0013, 3), F.plate(DEM(-.0005, sx), .014, -.007, 'black_plastic', [DEMI(.0006, sx)], .0004, 1)]
        o += dem_ribs(F, sx); cup = dem_cup(F, sx, 0); cut(cup, [dem_cup(F, sx, .0012), dem_duct(F, sx, 0)[-1]])      # a shallow box behind the blades, its floor falling towards the front; the duct enters there
        part('ca_demister_' + n_, *o, cup)
    pb = 'black_plastic'
    # centre duct: from the heater's top outlet to the two middle vents, with a neck on each side
    dc = lambda e: loft([[V((a, y + (e * 2 if y > .8 else -e * 4 if y < .72 else 0) * -1, z)) for a, z in rr(-w + e, z0 + e, w - e, z1 - e, .008 - e)] for y, w, z0, z1 in ((.7085, .100, .700, .768), (.735, .099, .700, .774), (.785, .096, .692, .774), (.846, .0985, .676, .757))], pb)
    nook = lambda e: box((0, .838 - e / 2, .704), (.030 + 2 * e, .054 + e, .080 + 2 * e), pb, 0); ho = cut(dc(0), [nook(0)]); cut(ho, [cut(dc(.0014), [nook(.0014)])] + [N.cyl(sx * VA, VB, -.090, -.040, .0265, pb, 40, 0) for sx in (-1, 1)]); o = [ho]
    for sx in (-1, 1):
        F = N.sub(sx * VA, VB); o.append(F.lathe([(-.028, .033), (-.034, .0335), (-.050, .030), (-.062, .028), (-.062, .0262), (-.050, .0282), (-.034, .0317), (-.028, .0315)], material=pb, closed=True)); o.append(ring((sx * .104, .742, .736), (1, 0, 0), .026, .0225, .016, pb, 32))
    o += [box((0, .7065, .734), (.204, .004, .070), 'gasket', .0015)]; part('ca_duct_centre', *o)
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        F = vent_f(sx); e = F.p(0, 0, -.034); e2 = F.p(0, 0, -.060); y = .700 if sx > 0 else .700
        P = [(.100, .742, .736), (.130, .738, .744), (.175, .722, .768), (.24, .696, .790), (.38, .686, .794), (.482, .698, .772), (.552, .768, .748), e2, e] if sx > 0 else [(-.100, .742, .736), (-.130, .735, .752), (-.170, .700, .795), (-.235, .664, .822), (-.38, .646, .792), (-.480, .650, .776), (-.550, .758, .755), e2, e]; Q = [(.044, .044), (.046, .044), (.052, .036), (.052, .030), (.052, .030), (.054, .032), (.054, .042), (.056, .056), (.060, .060)]
        part('ca_duct_' + n_, sweep(spath(P, 5), ssec(Q, 5), pb, 22, wall=.0014), ring(e, F.w, .0315, .0290, .006, pb, 36), box((sx * .32, .686 if sx > 0 else .660, .8135 if sx > 0 else .8375), (.014, .010, .006), pb, .001))
        # defroster nozzle under the long slot, and the side window duct that branches from its end
        X = [.055 + k * .034 for k in range(11)]; top = [S(sx * x, .083, -.0055) for x in X]; mid = V((sx * .15, .574, .8345)); Ls = []
        for f, wd, hw in ((0, .0085, 1), (.35, .012, .8), (.8, .017, .32), (1, .021, .13)):
            row = [p.lerp(V((lerp(mid.x, p.x, .13 if f == 1 else hw), mid.y + .02 * (f < 1) * (1 - f), mid.z)), f) if f else p for p in top]; Ls.append([p + V((0, -wd, 0)) for p in row] + [p + V((0, wd, 0)) for p in row[::-1]])
        o = [loft(Ls, pb, cap=False), sweep(spath([mid + V((0, 0, .004)), (sx * .138, .567, .8375), (sx * .105, .562, .8375), (sx * .060, .558, .8375)], 5), (.046, .012), pb, 20, wall=.0014, p=2.4)]
        part('ca_duct_defrost_' + n_, *o)
        part('ca_duct_demist_' + n_, *dem_duct(vent_d(sx), sx, 1))
    part('ca_duct_defrost_hose', loft([[V((a, b, z)) for a, b in rr(-w, y0, w, y1, .006)] for z, w, y0, y1 in ((.8155, .070, .524, .586), (.820, .068, .527, .584), (.841, .060, .534, .582))], pb), box((0, .555, .8140), (.150, .070, .003), 'gasket', .001))

# --- instrument cluster
TA, SP, OI, FU, TE = (-.069, .003), (.069, .003), (0, .0405), (-.1410, -.0215), (.1410, -.0205)
FACE = -.021                                                      # depth of the dials behind the mask
def polar(c, r, deg): t = math.radians(deg); return (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
def tick(c, deg, r0, r1, w): t = math.radians(deg); n = (-math.sin(t) * w / 2, math.cos(t) * w / 2); p, q = polar(c, r0, deg), polar(c, r1, deg); return [(p[0] - n[0], p[1] - n[1]), (q[0] - n[0], q[1] - n[1]), (q[0] + n[0], q[1] + n[1]), (p[0] + n[0], p[1] + n[1])]
def interp(T, v):
    for (a, x), (b, y) in zip(T, T[1:]):
        if a <= v <= b: return x + (y - x) * (v - a) / (b - a)
MPH = [(0, 221), (20, 188), (40, 152.5), (60, 116), (80, 77.5), (100, 37.5), (120, -4.5), (140, -44.5)]; RPM = [(0, 226), (8000, -39.5)]
HUB = {'fu': (FU[0] - .003, FU[1] - .0085), 'te': (TE[0] + .0025, TE[1] - .0085), 'oi': (OI[0] + .0005, OI[1] - .0105)}
SMALL = {'fu': (124, 47), 'te': (143, 62), 'oi': (131, 54)}
def dial(c, r, holes=(), sc=()):
    o = [C.plate(circ(r, *c, 72), .0010, FACE - .0005, 'gauge_face', list(holes), .0001, 1)]
    for a, b in sc: o.append(C.lathe([(0, .0021), (.0008, .0019), (.0012, .0012), (.0012, 0)], a, b, FACE, 'black_paint', 14)); o.append(C.quads([[(a - .0014, b - .0003), (a + .0014, b - .0003), (a + .0014, b + .0003), (a - .0014, b + .0003)], [(a - .0003, b - .0014), (a + .0003, b - .0014), (a + .0003, b + .0014), (a - .0003, b + .0014)]], FACE + .0022, 'black_plastic_gloss'))
    return o
def movement(c, w, h, dep=.030, shaft=None):
    """Works behind a dial: frame, coil housing, shaft to the needle."""
    s = shaft or c; return [C.plate(rr(c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2, .004), .004, FACE - .0035, 'white_plastic', bevel=.0006), C.cyl(s[0], s[1], FACE - .006, FACE - dep, min(w, h) * .36, 'steel', 32, .001), C.cyl(s[0], s[1], FACE - dep, FACE - dep - .004, .006, 'brass', 16), C.cyl(s[0], s[1], FACE - .004, FACE + .0035, .0008, 'steel', 10, 0)]
def needle(c, deg, ln, r, wd, tail):
    F = C.sub(c[0], c[1], FACE, deg); d = .0052; o = [F.plate([(-.0005, -wd / 2), (ln, -wd * .33), (ln, wd * .33), (-.0005, wd / 2)], .0010, d, 'gauge_mark', bevel=.0002, seg=1)]
    if tail: o.append(F.plate([(-tail, -wd * .75), (0, -wd * .6), (0, wd * .6), (-tail, wd * .75)], .0010, d, 'gauge_mark', bevel=.0002, seg=1))
    o.append(F.lathe([(.0030, r * .8), (.0032, r), (.0078, r), (.0086, r - .0008), (.0088, r - .002), (.0084, 0)], material='gauge_face', seg=40)); return o
def lamp(pid, a, b, L=None, k=.006, txt=(), w=.0006, holder=True, d=.0, back=None, extra=()):
    """A warning lamp: its sign in clear lens material and the bulb with its socket behind it on the back of the case."""
    o = list(extra); 
    if L: o.append(C.lines(L, a, b, d, k, w, 'lens_clear'))
    for s, y, z in txt: o.append(C.text(s, a, b + y, z, d, 'lens_clear'))
    x, y = back or (a, b); o += bulb(x, y); part(pid, *o)
def bulb(x, y, big=0):
    k = 1.45 if big else 1; D = -.074
    return [C.lathe([(-.0035, 0), (-.0035, .0042 * k), (.0005, .0046 * k), (.0005, .0060 * k), (.0025, .0060 * k), (.0025, .0036 * k), (.009, .0034 * k), (.009, 0)], x, y, D, 'black_plastic', 18), box(C.p(x, y, D - .005), (.0030 * k, .004, .0085 * k), 'black_plastic', .0006, rot=Matrix.Rotation(math.radians(-20), 3, 'X')), C.lathe([(.009, .0024 * k), (.016, .0025 * k), (.0195, .0018 * k), (.0205, 0)], x, y, D, 'glass_clear', 14), tube([C.p(x - .0012, y, D + .010), C.p(x - .0009, y, D + .0155), C.p(x, y, D + .0165), C.p(x + .0009, y, D + .0155), C.p(x + .0012, y, D + .010)], .00018, 'filament', 6)]
def g_cluster():
    m = FACE + .0006; SQ = rr(-.0165, -.0465, .0165, -.0120, .0045); RD = [(0, .0015, .0074), (-.0262, -.0405, .0070), (.0262, -.0405, .0070)]
    AR = [[(-.034 + x * .0125, .0545 + y * .0125) for x, y in I_ARROW], [(.034 - x * .0125, .0545 + y * .0125) for x, y in I_ARROW]]; SM = rr(-.1412, .0085, -.1298, .0190, .002); KN = (.1190, -.0395)
    Lp = dloop(WIN[0] + .002, WIN[1] + .002, WIN[2] - .0015, WIN[3], 120)
    mask = C.plate(Lp, .0026, -.0033, 'black_plastic', [(*TA, .0503), (*SP, .0503), (*OI, .0252), (*FU, .0213), (*TE, .0213), SQ, *RD, *AR, SM, (*KN, .0062)][5:] + [circ(r, *c, 72) for c, r in ((TA, .0503), (SP, .0503), (OI, .0252), (FU, .0213), (TE, .0213))], .0005, 2); o = [mask]
    for c, r, q in ((TA, .0503, .0462), (SP, .0503, .0462), (OI, .0252, .0222), (FU, .0213, .0188), (TE, .0213, .0188)): o.append(C.lathe([(-.0030, r + .0006), (-.0014, r + .0007), (-.0012, r - .0002), (-.0022, r - .0010), (FACE + .0002, q), (FACE + .0002, q + .0012), (-.0046, r + .0004)], *c, material='black_plastic_gloss', seg=80, closed=True))
    if YEAR < 1996: o += [C.lathe([(-.0004 + .00055 * math.sin(math.radians(t)), .0499 + .0007 * math.cos(math.radians(t))) for t in range(0, 360, 45)], *c, material='chrome', seg=80, closed=True) for c in (TA, SP)]      # bright rings round the two big dials
    o.append(loft([[C.p(a, b, d) for a, b in Lp] for d in (-.0040, -.0245)], 'black_plastic', cap=False)); part('ca_cluster_mask', *o)
    # clear window: slightly bulged, inside its frame; hole for the trip knob
    wn = dloop(WIN[0] - .0004, WIN[1] - .0004, WIN[2] + .0004, WIN[3], 96); g = flat([(a, b) for a, b in wn], .0014, 0, [(*KN, .0075)], 'glass_clear', .0002, 1)
    bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.delete(bm, geom=[x for x in bm.faces if x.calc_center_median().z < .0005], context='FACES'); bm.to_mesh(g.data); bm.free()      # one clear skin
    part('ca_cluster_lens', wrap(g, lambda a, b, d: C.p(a, b, .0008 + d + .008 * (1 - (a / WIN[0]) ** 2) * (1 - ((b - .009) / .065) ** 2)), .02, .012), C.plate(dloop(WIN[0] + .0018, WIN[1] + .0018, WIN[2] - .0014, WIN[3], 96), .0026, .0006, 'black_plastic', [wn], .0006, 2))
    # case, printed circuit, lights
    cs = []
    for d, e in ((-.0245, .003), (-.030, .0030), (-.032, .0012), (-.070, -.004), (-.073, -.008)): cs.append([C.p(a, b, d) for a, b in dloop(WIN[0] + e, WIN[1] + e, WIN[2] - e, WIN[3], 96)])
    ca = [loft(cs, 'white_plastic', cap=False), C.plate(dloop(WIN[0] - .008, WIN[1] - .008, WIN[2] + .008, WIN[3], 96), .002, -.073, 'white_plastic', bevel=.0004)]
    for a, b, w, h in ((-.030, .0810, .0048, .0052), (.030, .0810, .0048, .0052), (-.10, -.058, .010, .008), (.10, -.058, .010, .008)): ca += [C.plate(rr(a - w, b - h, a + w, b + h, .002), .003, -.028, 'white_plastic', [(a, b, .0026)], .0005), screw(C.p(a, b, -.0265), C.w, .0038, .014, 'zinc_yellow')]
    for a, b in ((-.104, .012), (.104, .012), (0, -.030)): ca.append(C.plate(rr(a - .001, b - .02, a + .001, b + .02, .0004), .030, -.050, 'white_plastic', bevel=.0003, seg=1))
    part('ca_cluster_case', *ca)
    il = [(.016, .012), (-.033, .030), (.116, .009), (-.113, .009)]; wl = [(-.0092, -.0375), (.0092, -.0375), (-.0092, -.0210), (.0092, -.0210), (-.0262, -.0405), (.0262, -.0405), (-.004, .0005), (-.081, -.031), (-.063, -.031), (-.047, -.031), (-.034, .0545), (.034, .0545)]
    pc = [C.plate(dloop(WIN[0] - .010, WIN[1] - .010, WIN[2] + .010, WIN[3], 96), .0006, -.0745, 'pcb', [(a, b, .0052) for a, b in wl] + [(a, b, .0072) for a, b in il], .0001, 1)]; tr = []
    for i, (a, b) in enumerate(wl[:10] + il): e = (-.074 if a < 0 else .074) + (i % 5 - 2) * .006; tr += [[(a, b), (a, b - .006), (e, b - .006 - .001 * i), (e, .050 - abs(e - (-.074 if a < 0 else .074)) * .6)]]
    pc.append(C.lines(tr, 0, 0, -.07485, 1, .0014, 'copper'))
    for s in (-1, 1): F = C.sub(s * .074, .044, -.076, -s * 33); pc.append(plug(F.p(0, 0, -.004), -F.w, F.v, .044, .013, .012, 12))
    part('ca_cluster_circuit', *pc)
    for i, (a, b) in enumerate(il): part(f'ca_cluster_bulb_{i + 1}', *bulb(a, b, 1))
    # tachometer
    Q, q2 = [], []
    for k in range(33): g = interp(RPM, k * 250); Q.append(tick(TA, g, .0370 if k % 4 == 0 else .0405, .0445, .0018 if k % 4 == 0 else .0009)) if g > interp(RPM, 7050) or k % 4 == 0 and k < 28 else None
    if YEAR < 1994:                                                # 1.6: striped from 6,500, blocks from 7,000, red marks between them
        Q = [tick(TA, interp(RPM, k * 250), .0370 if k % 4 == 0 else .0405, .0445, .0018 if k % 4 == 0 else .0009) for k in range(26)]
        q2 += [tick(TA, interp(RPM, r), .0385, .0445, .0007) for r in (6500, 6750)] + [tick(TA, interp(RPM, r), .0405, .0445, .00035) for r in range(6540, 6990, 42) if abs(r - 6750) > 20] + [tick(TA, interp(RPM, r), .0365, .0445, .0018) for r in (7000, 8000)] + [tick(TA, interp(RPM, r), .0360, .0445, .0005) for r in (7250, 7500, 7750)]
        for r0, r1 in ((7085, 7215), (7285, 7465), (7535, 7715), (7785, 7915)): a0, a1 = interp(RPM, r0), interp(RPM, r1); q2.append([polar(TA, r, a0 + (a1 - a0) * i / 3) for r, S_ in ((.0385, range(4)), (.0445, range(3, -1, -1))) for i in S_])
    for k in range(8 if YEAR >= 1994 else 0):                      # red zone: 7,000 to 8,000 in blocks
        a0, a1 = (interp(RPM, 7000 + k * 125 + j) for j in (12, 113)); r0 = .0385 if k % 2 else .0385; q2.append([polar(TA, r, a0 + (a1 - a0) * i / 3) for r, S_ in ((r0, range(4)), (.0445, range(3, -1, -1))) for i in S_])
    o = dial(TA, .0474, sc=[(TA[0] - .0165, TA[1] - .001), (TA[0] + .0165, TA[1] - .001), (TA[0] - .0205, TA[1] - .0225)]) + [C.quads(Q, m), C.quads(q2, m, 'needle')]
    for k in range(9): p = polar(TA, .0318, interp(RPM, k * 1000)); o.append(C.text(str(k), *p, .0080, m, wide=1.30))
    o += [C.text('X1000 RPM', TA[0], TA[1] - .0172, .0044, m, wide=1.30)] + movement(TA, .070, .056); part('ca_tach', *o)
    part('ca_tach_needle', *needle(TA, 226, .0405, .0082, .0021, .0185))
    # speedometer with odometer and trip meter windows
    Q, q3 = [], []
    for v in range(0, 141, 5): g = interp(MPH, v); Q.append(tick(SP, g, .0370 if v % 20 == 0 else .0390 if v % 10 == 0 else .0405, .0445, .0022 if v % 20 == 0 else .0017 if v % 10 == 0 else .0009))
    OD, TR = [rr(SP[0] - w, SP[1] + b - .0029, SP[0] + w, SP[1] + b + .0029, .0004, 1) for w, b in ((.0152, .0160), (.0130, -.0145))]
    o = dial(SP, .0474, [OD, TR], [(SP[0] - .0185, SP[1]), (SP[0] + .0115, SP[1])]) + [C.quads(Q, m)]
    for v in range(0, 141, 20): p = polar(SP, .0310 if v in (60, 80) else .0296 if v >= 100 else .0312, interp(MPH, v)); o.append(C.text(str(v), *p, .0072, m, wide=1.25))
    for v in range(20, 221, 20): g = interp(MPH, v * .621371); p = polar(SP, .0205, g); o.append(C.text(str(v), *p, .0033, m, 'grey_plastic', wide=1.2)); q3 += [tick(SP, g, .0240, .0252, .0007)] + ([tick(SP, interp(MPH, (v + 10) * .621371), .0240, .0249, .0005)] if v < 220 else [])
    o += [C.quads(q3, m, 'grey_plastic'), C.text('km/h', SP[0], SP[1] - .0225, .0040, m, 'grey_plastic', wide=1.25), C.text('MPH', SP[0], SP[1] - .0272, .0054, m, wide=1.35), C.text('UNLEADED FUEL ONLY', SP[0], SP[1] - .0338, .0040, m, wide=1.22)] + movement(SP, .066, .056) + [C.cyl(*SP, FACE - .034, -.082, .0085, 'cast_alu', 24), C.cyl(*SP, -.082, -.092, .0065, 'zinc', 20)]; part('ca_speedo', *o)
    part('ca_speedo_needle', *needle(SP, 221, .0405, .0082, .0021, .0185))
    def drums(b, dig, w, last):
        o = []; n = len(dig); r = .0062
        for k, ch in enumerate(dig):
            a = SP[0] + (k - (n - 1) / 2) * w; wh = last and k == n - 1; o.append(cyl(C.p(a - w * .46, SP[1] + b, FACE - r - .0008), C.p(a + w * .46, SP[1] + b, FACE - r - .0008), r, 'gauge_mark' if wh else 'black_plastic', 28, bevel=.0002)); o.append(C.text(ch, a, SP[1] + b, .0052, FACE - .0006, 'gauge_face' if wh else 'gauge_mark'))
        return o + [cyl(C.p(SP[0] - n * w / 2 - .003, SP[1] + b, FACE - r - .0008), C.p(SP[0] + n * w / 2 + .003, SP[1] + b, FACE - r - .0008), .0012, 'steel', 10)]
    part('ca_odometer', *drums(.0160, '096971', .0049, False)); part('ca_trip_meter', *drums(-.0145, '0000', .0060, True))
    o = [C.lathe([(-.018, .0024), (.0125, .0024), (.0132, .0018), (.0132, 0)], *KN, .006, 'black_plastic', 20), tube([C.p(*KN, -.012), C.p(KN[0] - .005, KN[1] + .004, FACE - .004), C.p(SP[0] + .016, SP[1] - .0145, FACE - .008)], .0012, 'steel', 10)]; part('ca_trip_knob', *o)
    part('ca_knob_grommet', C.lathe([(-.004, .0078), (.0045, .0078), (.0060, .0068), (.0060, .0042), (.002, .0030), (-.004, .0030)], *KN, .003, 'rubber', 28, True))
    # three small gauges
    def small(key, c, r, L_, H_, icon, ia, ib, k, marks):
        h = HUB[key]; a0, a1 = SMALL[key]; Q = [tick(h, a0 + (a1 - a0) * f, .0205 if big else .0212, .0238, .0015 if big else .0008) for f, big in marks]; Q = [[(x, y) for x, y in q] for q in Q]
        lx, hx = -r * .62, r * .62; o = dial(c, r - .0022, sc=[(c[0] - .0135 * r / .0213, c[1] - .0060), (c[0] + .0125 * r / .0213, c[1] - .0060)]) + [C.quads(Q, m), C.text(L_, c[0] + lx, c[1] + .0045, .0038, m, wide=1.35), C.text(H_, c[0] + hx, c[1] + .0045, .0038, m, wide=1.35), C.lines(icon, c[0] + ia, c[1] + ib, m, k, .0005)] + movement(c, r * 1.4, r * 1.3, .024, h); return o
    f5 = [(0, 1), (.25, 0), (.5, 1), (.75, 0), (1, 1)]
    part('ca_fuel_gauge', *small('fu', FU, .0213, 'E', 'F', I_FUEL, .0035, .0060, .0062, f5)); part('ca_fuel_needle', *needle(HUB['fu'], SMALL['fu'][0], .0215, .0058, .0017, 0))
    t = small('te', TE, .0213, 'C', 'H', I_TEMP, 0, .0065, .0060, [(0, 1), (1, 1)]); h = HUB['te']; t.append(C.quads([[polar(h, r, SMALL['te'][0] + (SMALL['te'][1] - SMALL['te'][0]) * (k + i) / 24) for r, i in ((.0232, 0), (.0238, 0), (.0238, 1), (.0232, 1))] for k in range(24)], m)); part('ca_temp_gauge', *t); part('ca_temp_needle', *needle(h, SMALL['te'][0], .0205, .0058, .0017, 0))
    if YEAR < 1995:                                                # real gauge, 0 to 90 lb/in2
        num = [C.text(t, OI[0] + a, OI[1] + b, .0042, m, wide=1.3) for t, a, b in (('30', -.0062, .0104), ('60', .0062, .0099), ('lb/in²', .0002, -.0200))]
        og = small('oi', OI, .0252, '0', '90', I_OIL, .0004, .0036, .0050, [(0, 1), (.42, 0), (.80, 0), (1, 1)]) + num
    else: og = small('oi', OI, .0252, 'L', 'H', I_OIL, .0010, .0035, .0056, [(0, 1), (.36, 0), (.70, 0), (1, 1)])
    part('ca_oil_gauge', *og); part('ca_oil_needle', *needle(HUB['oi'], SMALL['oi'][0], .0225, .0066, .0017, 0))
    # warning lamps: dark glass over the windows, the signs, a bulb behind each
    dark = lambda ol, d=-.0030: C.plate(ol, .0010, d, 'black_plastic_gloss', bevel=.0002, seg=1); g = -.0023
    part('ca_lamp_window', dark(SQ), *([dark(circ(.0072, -.0262, -.0405))] if YEAR < 1991 else [])); q = .0092
    lamp('ca_lamp_charge', -.0085, -.0205, I_BATT, .0066, d=g, back=(-q, -.021)); lamp('ca_lamp_brake', .0085, -.0192, I_BRAKE, .0068, [('BRAKE', -.0060, .0032)], d=g, back=(q, -.021)); lamp('ca_lamp_belt', -.0085, -.0375, I_BELT, .0088, d=g, back=(-q, -.0375)); lamp('ca_lamp_mil', .0085, -.0362, I_MIL, .0068, [('CHECK', -.0052, .0028)], d=g, back=(q, -.0375))
    lamp('ca_lamp_beam', 0, .0015, I_HI, .0052, d=g, back=(-.004, .0005), extra=[dark(circ(.0076, 0, .0015))]); YEAR < 1991 or lamp('ca_lamp_abs', -.0262, -.0405, None, txt=[('ABS', 0, .0050)], d=g, extra=[dark(circ(.0072, -.0262, -.0405))]); lamp('ca_lamp_washer', .0262, -.0405, I_WASH, .0080, d=g, extra=[dark(circ(.0072, .0262, -.0405))])
    for s, n_ in ((-1, 'l'), (1, 'r')): ol = AR[0 if s < 0 else 1]; lamp('ca_lamp_turn_' + n_, s * .034, .0545, extra=[C.plate(ol, .0010, -.0032, 'black_plastic_gloss', bevel=.0002, seg=1), C.plate([(s * .034 + (a - s * .034) * .86, .0545 + (b - .0545) * .82) for a, b in ol], .0003, -.00265, 'lens_clear', bevel=0)])
    lamp('ca_lamp_airbag', -.081, -.031, None, txt=[('AIR', .0026, .0044), ('BAG', -.0026, .0044)], d=m); lamp('ca_lamp_retract', -.063, -.031, I_RET, .0068, d=m); lamp('ca_lamp_hold', -.047, -.031, None, txt=[('HOLD', 0, .0044)] if YEAR >= 1994 else [('O/D', .0026, .0044), ('OFF', -.0026, .0044)], d=m)
    part('ca_cluster_blank', C.plate(rr(-.1408, .0089, -.1302, .0186, .0018), .0010, -.0028, 'black_plastic', bevel=.0002, seg=1))
    # speedometer cable to the firewall
    a = C.p(*SP, -.086); part('ca_speedo_cable', cyl(C.p(*SP, -.080), C.p(*SP, -.102), .0095, 'black_plastic', 6, bevel=.001), tube(spath([a, C.p(*SP, -.112), (.262, .660, .712), (.236, .570, .692), (.215, .470, .680), (.205, FIREWALL_Y + .013, .672)], 8), .0034, 'hose', 12), ring((.205, FIREWALL_Y + .0145, .672), (0, 1, .07), .015, .003, .010, 'rubber', 28))
    # meter hood
    O_, I_ = HOOD, (.166, .0705, -.094, -.052); sec = []
    def lp(t, d0, d1): L0 = dloop(*[lerp(a, b, t) for a, b in zip(O_, I_)], notch=0); return [C.p(a, b, lerp(d0, d1, (b + .117) / .209)) for a, b in L0]
    sec += [[C.p(a, b, d) for a, b in hood_line(d)] for d in (-.075, -.040, -.005)] + [lp(.0, .000, .060)] + [lp(.5 - .5 * math.cos(math.pi * k / 7), .016 + .012 * math.sin(math.pi * k / 7), .083 + .012 * math.sin(math.pi * k / 7)) for k in range(8)]
    fr = dloop(WIN[0] + .0025, WIN[1] + .0025, WIN[2] - .002, WIN[3]); Lb = lp(1, .016, .083); sec += [[p.lerp(C.p(a, b, .003), t) for p, (a, b) in zip(Lb, fr)] for t in (.35, .7, 1)] + [[C.p(a, b, -.004) for a, b in fr]]
    hd = loft(sec, 'black_plastic', cap=False); bm = bmesh.new(); bm.from_mesh(hd.data)
    for a, b, n in ((.0675, 0, W.u), (.092, 0, W.u), (-.0675, 0, W.u), (.040, 0, W.u), (-.040, 0, W.u), (.102, 0, W.u), (0, -.022, W.v), (0, .003, W.v), (0, .040, W.v), (0, .044, W.v), (0, 0, W.w)): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=W.p(a, b, -.172 if n == W.w else 0), plane_no=n)
    def free(x):                                                                # room for the column: covers in front, tube and ignition lock behind them
        m = x.calc_center_median() - W.at; a, b, d = m.dot(W.u), m.dot(W.v), m.dot(W.w); return b < .003 and -.0675 < a < (.102 if b < -.022 else .092) or abs(a) < .0675 and b < (.044 if d > -.172 else .003) or abs(a) < .040 and b < .040
    bmesh.ops.delete(bm, geom=[x for x in bm.faces if free(x)], context='FACES'); bm.to_mesh(hd.data); bm.free()
    part('ca_meter_hood', hd, *[screw(C.p(s * .120, -.1140, .016), -C.v + C.w * .5, .0045) for s in (-1, 1)], *[box(C.p(a, b, -.062), (.014, .018, .006), 'steel', .001) for a, b in ((-.1490, .040), (0, .0925), (.1490, .040))])

# --- centre panel
VA, VB = .0615, .2418; HV = (-.0935, .1287, .0945, .1945); KA = -.0633; KB = .1611
def g_centre():
    ho = [circ(.0362, s * VA, VB, 56) for s in (-1, 1)] + [oval(0, .2425, .0300, .0645, 12), round_poly([(HV[0], HV[1]), (HV[2] - .008, HV[1]), (HV[2], HV[3]), (HV[0], HV[3])], [.026, .012, .012, .026], 9), rr(-.0914, .0032, .0914, .1214, .0025, 3)]
    ol = lambda e: panel_outline(-e); q = .012
    sk = [ol(q * (1 - math.sin(math.radians(t)))) for t in (0, 18, 36, 54, 72, 90)]; dp = [-q * (1 - math.cos(math.radians(t))) for t in (0, 18, 36, 54, 72, 90)]
    back = [N.p(a, b, -.058 if b > .10 else lerp(-.070, -.058, max(0, b) / .10)) for a, b in ol(0)]
    o = [N.plate(ol(q), .0028, -.0014, 'black_plastic', ho, .0008, 2), loft([[N.p(a, b, d) for a, b in s] for s, d in zip(sk, dp)] + [back], 'black_plastic', cap=False)]
    o += [N.plate(rr(-.0935, .1218, .0935, .1262, .001), .006, -.004, 'black_plastic', bevel=.001), N.plate(oval(0, .2425, .0325, .0670, 12), .0030, -.0020, 'black_plastic', [oval(0, .2425, .0296, .0641, 12)], .001, 2)]
    for s in (-1, 1): o += [box(N.p(s * .103, .02, -.022), (.004, .030, .040), 'black_plastic', .001), N.cyl(s * (.100 if YEAR >= 1994 else .092), .295 if YEAR >= 1994 else .277, -.030, -.002, .004, bevel=.0005)]
    # foot of the panel, running out over the console
    P = smooth_path([N.p(0, -.004, -.0010), N.p(0, -.012, .0015), V((0, .9960, .5085)), V((0, 1.0022, .5036))], 6); sec = []
    for k, p in enumerate(P):
        q = ss(k / (len(P) - 1)); w = lerp(HW[0][1] * N.k, .1080, q); wb = lerp(HW[0][1] * N.k, .1125, q); c = .007; zb = TR(p.y) + .0022; sec.append([V((sx * a, p.y - .002 * (e > 0), z)) for sx, L_ in ((1, ((0, p.z, 0), (w - c, p.z, 0), (w - c * .3, p.z - c * .3, 0), (w, p.z - c, 0), (wb, zb, 0), (wb - .003, zb, 1), (w - .003, p.z - c, 1), (w - c, p.z - .003, 1), (0, p.z - .003, 1))), (-1, ((w - c, p.z - .003, 1), (w - .003, p.z - c, 1), (wb - .003, zb, 1), (wb, zb, 0), (w, p.z - c, 0), (w - c * .3, p.z - c * .3, 0), (w - c, p.z, 0)))) for a, z, e in L_])
    o.append(loft(sec, 'black_plastic')); o += [Frame((s * (HW[0][1] * N.k - .0013), 0, 0), u=(0, -s, 0), v=(0, 0, 1)).plate([(-s * y, z) for y, z in ((.950, .515), (.994, .515), (1.0005, .502), (1.0005, .449), (.950, .453))][::-s], .0024, 0, 'black_plastic', bevel=.0003, seg=1) for s in (-1, 1)]; o += [box((s * .078, 1.0065, .4972), (.016, .0225, .0024), 'black_plastic', .0005) for s in (-1, 1)]      # two ears under the front edge of the console
    part('ca_centre_panel', *o); part('ca_centre_panel_screws', *[screw(N.p(s * .1025 if YEAR >= 1994 else s * .1010, .2050, -.0315), N.w, .0040) for s in (-1, 1)], *[screw(V((s * .078, 1.0110, .4984)), (0, 0, 1), .0042) for s in (-1, 1)])
    # switch pair between the vents
    o = [N.plate(oval(0, .2425, .0290, .0635, 12), .003, -.0065, 'black_plastic', [(0, .2585, .0114), (0, .2275, .0114)], .0006), N.plate(rr(-.0145, .212, .0145, .273, .003), .040, -.030, 'black_plastic', bevel=.001), N.plate(rr(-.022, .270, .022, .281, .002), .002, -.012, 'black_plastic', [(-.017, .2755, .002), (.017, .2755, .002)], .0004), plug(N.p(0, .2425, -.056), -N.w, N.v, .024, .013, .014, 8)]; part('ca_switch_pair', *o)
    for pid, b, ic, mt, k in (('ca_switch_hazard', .2585, I_HAZ, 'lens_red', .0082), ('ca_switch_lids', .2275, I_RET, 'gauge_mark', .0074)):
        part(pid, N.lathe([(-.012, .0110), (.0030, .0110), (.0046, .0104), (.0052, .0092), (.0048, .0070), (.0042, 0)], 0, b, 0, 'black_plastic_gloss', 40), N.lines(ic, 0, b, .00485 if pid[-1] == 'd' else .0049, k, .0008, mt))
    # heater control
    F = N; hb = round_poly([(HV[0] - .004, HV[1] - .003), (HV[2] - .004, HV[1] - .003), (HV[2] + .004, HV[3] + .004), (HV[0] - .004, HV[3] + .004)], [.025, .011, .011, .025], 9)
    SL = dict(temp=(-.0340, .0775, .1789, .0730, 1), recirc=(-.0090, .0512, .1593, .0455, 0), mode=(-.0340, .0775, .1397, -.0310, 0))      # slot from, to, height, knob at, ...
    slots = [oval((a + b) / 2, h, b - a, .0046, 5) for a, b, h, _, _ in SL.values()]; f = -.0070
    o = [F.plate(hb, .0026, f - .0013, 'black_plastic', [circ(.0112, KA, KB)] + slots, .0005), F.lathe([(0, .0252), (.0012, .0249), (.0014, .0242), (.0014, .0232), (.0002, .0227)], KA, KB, f, 'black_plastic', 56)]
    for t, x in (('OFF', 112), ('1', 78), ('2', 46), ('3', 14), ('4', -16)): p = polar((KA, KB), .0195, x); o.append(F.text(t, *p, .0046, f + .0006))
    p = polar((KA, KB), .0190, 150); o.append(F.lines(I_FAN, *p, f + .0006, .0066, .0009))
    X = [(-.0286 + (a + .030) * 1.2527, w * 1.2527) for a, w in [(-.030, .0165), (-.0120, .0110), (.0003, .0065), (.0083, .0018), (.0121, .0018), (.0160, .0065), (.0242, .0110), (.0370, .0165)]]
    for k, (a, w) in enumerate(X): o.append(F.plate(oval(a + w / 2, .1714, w, .0024, 3), .0003, f + .0002, 'wire_L' if k < 4 else 'wire_R', bevel=.0001, seg=1))
    o += [F.lines(I_REC, -.0187, .1588, f + .0004, .0056, .0006), F.lines(I_FRE, .0659, .1588, f + .0004, .0056, .0006)]
    for k, ic in enumerate((I_AIR(1, 0), I_AIR(1, 1), I_AIR(0, 1), I_AIR(0, 1) + [[(-.95 + x * .55, .3 + y * .55) for x, y in l] for l in I_DEFF[:2]], I_DEFF)): o.append(F.lines(ic, -.0243 + k * .0240, .1494, f + .0004, .0062, .0007))
    part('ca_heater_panel', *o)
    b_ = [F.plate(rr(-.0915, .1292, .0925, .1940, .003), .003, -.0125, 'black_plastic', [circ(.010, KA, KB)] + [oval((a + b) / 2, h, b - a + .004, .007, 4) for a, b, h, _, _ in SL.values()], .0005), F.plate(rr(-.043, .1312, .086, .1922, .003), .062, -.047, 'black_plastic', [rr(-.040, .1342, .083, .1892, .002)], .0006), F.plate(rr(-.043, .1312, .086, .1922, .003), .002, -.079, 'black_plastic', bevel=.0006), F.plate(rr(-.110, .137, -.0905, .186, .002), .0025, -.0125, 'black_plastic', [(-.103, .146, .0025), (-.103, .177, .0025)], .0004), F.plate(rr(.0905, .137, .110, .186, .002), .0025, -.0125, 'black_plastic', [(.103, .146, .0025), (.103, .177, .0025)], .0004)]
    for a in (-.103, .103):
        for b in (.146, .177): b_.append(screw(F.p(a, b, -.0110), F.w, .0036, .012, 'zinc_yellow'))
    part('ca_heater_body', *b_)
    o = [F.lathe([(-.004, .0128), (.0035, .0128), (.0045, .0120), (.0105, .0112), (.0118, .0102), (.0118, .0085), (.0095, .0080), (-.004, .0080)], KA, KB, f, 'black_plastic', 48, True)] + [box(F.p(*polar((KA, KB), .0119, t * 15), f + .0068), (.0015, .0068, .0016), 'black_plastic', .0003, rot=Matrix((F.u * math.cos(math.radians(t * 15)) + F.v * math.sin(math.radians(t * 15)), F.w, (F.u * math.cos(math.radians(t * 15)) + F.v * math.sin(math.radians(t * 15))).cross(F.w))).transposed()) for t in range(24)]
    p = polar((KA, KB), .0095, 112); o.append(F.quads([tick((KA, KB), 112, .0086, .0104, .0011)], f + .0121)); part('ca_fan_knob', *o)
    part('ca_ac_button', F.lathe([(-.010, .0078), (.0125, .0078), (.0140, .0070), (.0143, .0055), (.0143, 0)], KA, KB, f, 'black_plastic', 36), F.text('A/C', KA, KB, .0056, f + .0145), F.lathe([(0, .0011), (.0003, .0010), (.0003, 0)], KA, KB + .0050, f + .01435, 'lens_amber', 12))
    part('ca_fan_switch', F.cyl(KA, KB, -.014, -.045, .0165, 'black_plastic', 32, .001), F.cyl(KA, KB, -.045, -.052, .012, 'black_plastic', 24), F.cyl(KA, KB, -.014, f, .003, 'steel', 14), plug(F.p(KA, KB, -.058), -F.w, F.v, .030, .014, .014, 8), *[tube(spath([F.p(KA + .012 * s, KB - .010, -.045), F.p(KA + .016 * s, KB - .016, -.060), F.p(KA + .02 * s, KB - .012, -.072)], 5), .0012, c, 8) for s, c in ((-1, 'wire_L/W'), (0, 'wire_L/R'), (1, 'wire_L/Y'))])
    part('ca_heater_bulb', *[x for x in [F.lathe([(-.008, .0045), (0, .0045), (.0005, .0030), (.004, .0030), (.004, 0)], .020, .170, -.028, 'black_plastic', 18), F.lathe([(.004, .0024), (.010, .0024), (.0125, .0015), (.013, 0)], .020, .170, -.028, 'glass_clear', 14), tube([F.p(.0188, .170, -.024), F.p(.0191, .170, -.019), F.p(.0209, .170, -.019), F.p(.0212, .170, -.024)], .00018, 'filament', 6)]])
    dest = dict(temp=[(-.1265, .790, .650), (-.1275, .715, .655), (-.1205, .625, .674)], recirc=[(-.140, .790, .655), (-.300, .652, .668), (-.420, .650, .690), (-.4500, .600, .7035)], mode=[(.128, .790, .640), (.131, .720, .650), (.126, .655, .667)])
    for n_, (a, b, h, at, _) in SL.items():
        o = [F.lathe([(-.002, .0022), (.004, .0022), (.0065, .0044), (.0110, .0054), (.0150, .0050), (.0172, .0034), (.0178, 0)], at, h, f, 'black_plastic_gloss', 28), F.plate(rr(at - .0008, h - .0010, at + .0008, h + .0010, .0002, 1), .055, -.034, 'steel', bevel=.0002, seg=1), F.quads([[(at - .0004, h - .0046), (at + .0004, h - .0046), (at + .0004, h + .0046), (at - .0004, h + .0046)]], f + .01745, 'gauge_mark')]; part('ca_lever_' + n_, *o)
        s = F.p(at, h, -.060); d = dest[n_]; o = [tube(spath([s, F.p(lerp(at, -d[0][0], .5), h + .004, -.082), *d], 8), .0022, 'black_plastic', 10), cyl(s, F.p(at, h, -.040), .0008, 'steel', 8), F.plate(rr(at - .006, h - .005, at + .006, h + .005, .001), .002, -.0620, 'zinc', [(at, h, .0015)], .0003)]; e = V(d[-1]); t = (e - V(d[-2])).normalized(); o.append(cyl(e, e + t * .018, .0008, 'steel', 8)); part('ca_cable_' + n_, *o)
    radio()
def radio():
    F = N.sub(0, -.0506); d = -.0030; B = 'black_plastic'; G = 'black_plastic_gloss'
    def unit(b0, b1, holes): return [F.plate(rr(-.0911, b0, .0911, b1, .0012, 2), .0030, d - .0015, B, holes, .0004), F.plate(rr(-.0880, b0 + .0035, .0880, b1 - .0005, .001, 1), .136, d - .0725, 'steel', bevel=.0005, seg=1)]
    b0, b1 = .0546, .1046; LC = rr(-.0445, .0705, .0230, .0815, .0010, 2); TP = rr(-.0455, .0862, .0190, .0985, .0012, 2)
    o = unit(b0, b1, [LC, TP, (-.0660, .0850, .0100)]); o[1] = F.plate(rr(-.0880, b0 + .0005, .0880, b1 - .0005, .001, 1), .130, d - .0805, 'steel', bevel=.0005, seg=1); o.append(F.plate(rr(-.0925, b0 + .0002, .0925, b1 - .0002, .001, 1), .0098, d - .0104, B, bevel=.0003, seg=1))
    o += [F.plate(rr(-.0495, .0665, .0255, .1010, .003, 4), .0012, d + .0004, B, [rr(-.0480, .0680, .0240, .0998, .002, 4)], .0004), F.plate(TP, .0010, d - .0024, G, bevel=.0002, seg=1), F.plate(rr(-.0445, .0915, .0180, .0975, .0008, 1), .0014, d - .0014, B, bevel=.0004), F.text('mazda', -.0130, .0943, .0060, d - .0005, 'grey_plastic'), F.text('ANTI-THEFT', .0100, .0958, .0020, d - .0005, 'grey_plastic'), F.plate(rr(-.0430, .0950, -.0385, .0985, .0008, 2), .0022, d + .0002, G, bevel=.0005)]
    o += [F.text('POWER·VOL', -.0660, .1002, .0032, d + .0001), F.text('ANTI', -.0510, .1010, .0017, d + .0001), F.text('THEFT', -.0510, .0992, .0017, d + .0001), F.lathe([(0, .0009), (.0004, .0006), (.0004, 0)], -.0510, .0970, d, 'lens_red', 10)]
    o += [plug(F.p(.040, .080, d - .1470), -F.w, F.v, .040, .018, .012, 16), F.cyl(-.055, .078, d - .1465, d - .156, .005, 'steel', 16)]
    for s in (-1, 1): o.append(box(N.p(s * .0895, .054, d - .055), (.0015, .10, .040), 'steel', .0004, rot=Matrix.Rotation(math.radians(-21.9), 3, 'X')))
    part('ca_radio', *[grow(x) for x in o])
    part('ca_radio_display', *[grow(x) for x in (F.plate(LC, .0014, d - .0012, 'natural_plastic', bevel=.0002, seg=1), F.plate(LC, .0006, d - .0026, 'leather_tan', bevel=.0001, seg=1))])
    k = [F.lathe([(-.006, .0096), (.0010, .0096), (.0014, .0092), (.0120, .0086), (.0134, .0078), (.0138, .0060), (.0134, 0)], -.0660, .0850, d, B, 48), F.lathe([(-.0052, 0), (-.0052, .0122), (-.0036, .0122), (-.0036, 0)], -.0660, .0850, d, B, 48)] + [cyl(F.p(*polar((-.0660, .0850), .0089, a * 10), d + .002), F.p(*polar((-.0660, .0850), .0086, a * 10), d + .0085), .00035, G, 6) for a in range(36)]; part('ca_radio_knob', *[grow(x, .0344) for x in k])
    bt = []
    def key(a, b, w, h, t, z=.0026, t2=None):
        bt.append(F.plate(rr(a - w / 2, b - h / 2, a + w / 2, b + h / 2, .0008, 2), .0030, d + .0010, G, bevel=.0006)); q = d + .0026
        if t2: bt.append(F.text(t, a, b + h * .22, z, q)); bt.append(F.text(t2, a, b - h * .22, z * .9, q))
        elif t: bt.append(F.text(t, a, b, z, q))
    eject = lambda a, b, k: bt.append(F.quads([[(a - k, b), (a + k, b), (a, b + k * 1.1)], [(a - k, b - k * .7), (a + k, b - k * .7), (a + k, b - k * .3), (a - k, b - k * .3)]], d + .0026))
    for t, a, w in (('AUDIO', -.0775, .0115), ('AM/FM', -.0600, .0145), ('TAPE', -.0425, .0135), ('AUX', -.0255, .0125)): key(a, .0608, w, .0062, t)
    for k_, (t, t2) in enumerate((('1', 'DISC'), ('2', 'RDM'), ('3', 'RPT'), ('4', 'DD'), ('5', 'APC'))): key(-.0088 + k_ * .0136, .0608, .0112, .0070, t, .0026, t2)
    key(.0720, .0608, .0125, .0062, 'SCAN'); key(.0325, .0935, .0080, .0098, None); eject(.0325, .0938, .0024); key(.0452, .0935, .0125, .0098, 'PROG', .0027, 'AUTO-M'); key(.0452, .0755, .0110, .0098, 'CLOCK'); key(.0680, .0830, .0185, .0325, None)
    bt += [F.text('FF', .0680, .0910, .0032, d + .0026), F.text('TUNE', .0680, .0850, .0030, d + .0026), F.text('SEEK', .0680, .0813, .0030, d + .0026), F.text('REW', .0680, .0752, .0032, d + .0026), F.quads([[(.0664, .0940), (.0696, .0940), (.0680, .0966)], [(.0664, .0724), (.0680, .0698), (.0696, .0724)]], d + .0026)]; part('ca_radio_buttons', *[grow(x) for x in bt])
    F = N.sub(0, .0504); b0, b1 = .0040, .0542; SLT = rr(-.0530, .0405, .0690, .0445, .0010, 2); o = unit(b0, b1, [SLT]); o[1] = F.plate(rr(-.0880, b0 + .0035, .0880, b1 - .0005, .001, 1), .118, d - .0825, 'steel', bevel=.0005, seg=1); o.append(F.plate(rr(-.0925, b0 + .0002, .0925, b1 - .0002, .001, 1), .0190, d - .0131, B, [rr(-.0545, .0390, .0705, .0460, .0015, 2)], .0003, 1))
    o += [F.plate(rr(-.0800, .0345, .0770, .0490, .0030, 4), .0010, d + .0003, B, [rr(-.0785, .0360, .0755, .0475, .002, 4)], .0004), loft([[F.p(a, b, d_) for a, b in rr(-.0530 - e, .0405 - e, .0690 + e, .0445 + e, .001, 2)] for d_, e in ((d, .003), (d + .0004, .0028), (d - .0005, .0006), (d - .02, 0))], G, cap=False), F.plate(rr(-.0545, .0390, .0705, .0460, .001, 2), .0012, d - .0205, B, bevel=.0002, seg=1), F.text('disc', -.0700, .0425, .0075, d + .0001), F.text('COMPACT', -.0700, .0462, .0020, d + .0001), F.text('DIGITAL AUDIO', -.0700, .0385, .0016, d + .0001), F.text('COMPACT DISC DECK', -.0350, .0290, .0032, d + .0001), F.text('DISC IN', .0370, .0185, .0026, d + .0001), F.plate(rr(.0345, .0215, .0395, .0228, .0003, 1), .0006, d, 'lens_amber', bevel=.0001, seg=1), F.plate(rr(.0485, .0155, .0635, .0240, .0015, 3), .0030, d + .0010, G, bevel=.0007), F.quads([[(.0538, .0198), (.0582, .0198), (.0560, .0218)], [(.0538, .0182), (.0582, .0182), (.0582, .0189), (.0538, .0189)]], d + .0026), plug(F.p(-.03, .028, d - .1470), -F.w, F.v, .026, .014, .012, 8)]
    part('ca_cd_player', *[grow(x) for x in o])

# --- switches on the lower dash
def sw_frame(x): p = L(x, .034); n = (L(x, .034, 1) - p).normalized(); f = Frame(p, u=(-1, 0, 0), v=n.cross(V((-1, 0, 0)))); return f
def g_switch():
    def bez(F, w=.0580, h=.0360): return [F.plate(rr(-w / 2 - .0015, -h / 2 - .0015, w / 2 + .0015, h / 2 + .0015, .0085, 5), .0035, .0008, 'vinyl_dash', [rr(-w / 2 + .006, -h / 2 + .005, w / 2 - .006, h / 2 - .005, .004, 4)], .0014, 3), F.plate(rr(-w / 2 + .003, -h / 2 + .002, w / 2 - .003, h / 2 - .002, .003), .030, -.0180, 'black_plastic', bevel=.001), plug(F.p(0, 0, -.038), -F.w, F.v, .026, .014, .012, 8)]
    F = sw_frame(SWX[0]); G = 'black_plastic_gloss'
    part('ca_switch_cruise', *bez(F), F.plate(rr(-.0235, -.0125, .0235, .0125, .003, 4), .0040, -.0008, G, bevel=.0012, seg=3), F.text('ON', -.010, .0040, .0052, .00125), F.text('OFF', .0085, .0040, .0052, .00125), F.text('CRUISE MAIN', 0, -.0055, .0046, .00125), *[F.plate(oval(s * .0195, 0, .0045, .018, 5), .0010, .0010, 'black_plastic', [oval(s * .0195, 0, .0032, .0165, 5)], .0003, 1) for s in (-1, 1)], F.plate(oval(-.0195, 0, .0022, .0070, 4), .0006, .0013, 'lens_clear', bevel=.0002, seg=1))
    F = sw_frame(SWX[1]); wh = [cyl(F.p(.0045, 0, -.0060), F.p(.0185, 0, -.0060), .0100, G, 40, bevel=.0006)] + [box(F.p(.0115, .0100 * math.sin(t), -.0060 + .0100 * math.cos(t)), (.0125, .0007, .0007), G, 0, rot=Matrix.Rotation(-t, 3, 'X')) for t in (k * TAU / 40 for k in range(40))]
    part('ca_switch_dimmer', *bez(F), F.plate(rr(-.0225, -.0125, .0225, .0125, .002, 3), .0030, -.0020, G, [rr(.0035, -.0095, .0195, .0095, .001, 1)], .0006), F.lines(I_BULB, -.0110, 0, -.0003, .0115, .0009)); part('ca_dimmer_wheel', *wh)
    F = sw_frame(SWX[2]); o = bez(F) + [loft([[F.p(a, b, d) for b, d in ((-.0125, -.004), (.0125, -.004), (.0125, d1), (.0113, d1 + .001), (-.0113, d1 + .001), (-.0125, d1))] for a, d1 in ((-.0230, .0004), (-.0222, .0014), (-.0020, .0016), (0, .0002), (.0215, -.0018), (.0230, -.0028))], G), F.lines(I_DEFR, .0125, .0005, -.0001, .0062, .0006)]; part('ca_switch_defrost', *o)
    # bonnet release under the dash
    F = Frame(L(.57, .219), 20); part('ca_hood_release', F.plate(rr(-.0300, -.0110, .0300, .0045, .003, 4), .0070, .0075, 'black_plastic', bevel=.002, seg=3), box(F.p(0, .001, -.010), (.016, .036, .0025), 'steel_dark', .0008), F.lines([[(-.6, -.12), (-.6, .05), (-.3, .1), (.35, .1), (.55, .05), (.62, -.12), (-.6, -.12)], [(-.25, .12), (.3, .42)]], 0, -.0035, .0112, .0085, .0008), tube(spath([F.p(0, .002, -.026), F.p(-.004, .010, -.045), (.570, .780, .652), (.590, .690, .652), (.602, .600, .650), (.602, FIREWALL_Y + .012, .650)], 6), .0030, 'hose', 10))
    # door mirrors
    if YEAR >= 1993:
        F = Frame(L(.2172, .032), 14); o = [F.plate(rr(-.0225, -.0190, .0225, .0190, .0070, 5), .0035, .0005, 'black_plastic', [rr(-.0190, -.0155, -.0012, .0100, .003, 3), rr(.0035, -.0140, .0165, .0060, .002, 3)], .0013, 3), F.plate(rr(-.0200, -.0165, .0200, .0165, .003), .024, -.0130, 'black_plastic', bevel=.001), F.text('L', .0045, .0115, .0046, .0024), F.text('R', .0165, .0115, .0046, .0024), F.lathe([(0, .0013), (.0002, 0)], .0105, .0115, .0023, 'gauge_mark', 12), plug(F.p(0, 0, -.029), -F.w, F.v, .022, .012, .010, 6)]; part('ca_switch_mirror', *o)
        part('ca_mirror_pad', loft([[F.p(-.0101 + a * k, -.0028 + b * k, d) for a, b in rr(-.0082, -.0120, .0082, .0120, .0025, 3)] for d, k in ((-.002, 1), (.0040, .96), (.0060, .80), (.0052, .55), (.0044, .15))], G)); part('ca_mirror_selector', F.plate(rr(.0075, -.0110, .0125, .0020, .001, 2), .0070, .0030, G, bevel=.0014, seg=2))
    # lighter
    F = LT(); part('ca_lighter_socket', F.lathe([(-.045, .0098), (-.004, .0100), (-.002, .0150), (.0005, .0185), (.0025, .0205), (.0040, .0198), (.0030, .0165), (-.002, .0125), (-.004, .0108), (-.004, .0108)], material='black_plastic', seg=48), F.lathe([(-.044, .0112), (-.0035, .0112), (-.0025, .0116), (-.0018, .0110), (-.0035, .0103), (-.044, .0103)], material='steel_polished', closed=True, seg=40), F.cyl(0, 0, -.045, -.052, .006, 'brass', 18), F.lathe([(-.030, .0125), (-.006, .0148), (-.006, .0138), (-.030, .0115)], material='natural_plastic', closed=True))
    part('ca_lighter', F.lathe([(-.034, .0090), (-.004, .0094), (-.0035, .0098), (.0060, .0098), (.0075, .0125), (.0125, .0130), (.0150, .0118), (.0162, .0080), (.0164, 0)], material='black_plastic', seg=44), F.lathe([(-.0400, .0085), (-.034, .0090), (-.022, .0092), (-.022, .0080), (-.0400, .0076)], material='steel', closed=True, seg=36), *[tube([F.p(math.cos(t) * r, math.sin(t) * r, -.0392) for t, r in ((k * TAU / 14, .0010 + k * .00012) for k in range(54))], .0004, 'copper', 5)], F.lines([[(-.5, 0), (.35, 0)], [(-.5, .14), (.35, .14)], [(-.5, 0), (-.5, .14)], [(.35, 0), (.35, .14)], [(.5, .05), (.42, .25), (.55, .42)]], 0, 0, .0166, .010, .0006))

# --- column covers, switches on the column, key
# Lock: solved from three photos of one car; its axis is turned about 40 degrees towards the middle of the car
_kz = math.radians(40); _kw = V((-math.sin(_kz) * .985, math.cos(_kz) * .985, .173)).normalized(); _ku = V((-math.cos(_kz), -math.sin(_kz), 0)); KY = Frame(W.p(.0850, -.0550, -.1480), u=_ku, v=_kw.cross(_ku))
COLT = [[-.2130, .064, .086, -.106, .046, .082], [-.195, .065, .091, -.104, .048, .082], [-.175, .066, .097, -.100, .050, .080], [-.150, .066, .096, -.092, .052, .076], [-.125, .065, .089, -.083, .052, .070], [-.100, .063, .078, -.073, .052, .064], [-.075, .061, .066, -.064, .052, .061], [-.058, .060, .061, -.057, .052, .060], [-.0525, .059, .060, -.055, .0505, .059], [-.050, .0565, .0575, -.0525, .048, .0565]]      # along the column: left, right, bottom, top, right at the top
def col_sec(d, e=0):
    wl, wr, vb, h, wu = table(COLT, d); w0 = min(wr, .0645); P = [(w0, vb * .08), (wu, h * .55), (wu * .72, h), (-wl * .72, h), (-wl, h * .55), (-wl, vb * .55), (-wl * .62, vb), (wr * .70, vb), (wr, vb * .66), (wr, vb * .36)]; Q = round_poly(P, [.014, .017, .017, .017, .017, .017, .020, .022, .014, .010], 6); return offp(Q, e) if e else Q
def neat(o, tools):
    """Cuts o with tools(e) using the solver that keeps solids closed; if the result is torn the exact solver has a go with tools moved by a few hundredths of a millimetre."""
    def bad(x):
        bm = bmesh.new(); bm.from_mesh(x.data); n = sum(len(e.link_faces) != 2 for e in bm.edges) if bm.faces else 9999; bm.free(); return n
    apply(o); best = None
    for e, sv in ((0, 'MANIFOLD'), (.00004, 'MANIFOLD'), (0, 'EXACT'), (.00004, 'EXACT'), (-.00004, 'EXACT'), (.00009, 'EXACT')):
        c = copy(o); v0 = [v.co.copy() for v in c.data.vertices]
        for t in tools(e): apply(t); mod(c, 'BOOLEAN', operation='DIFFERENCE', object=t, solver=sv); apply(c); bpy.data.objects.remove(t)
        n = bad(c) + (5000 if len(c.data.vertices) == len(v0) and all((a - b.co).length < 1e-9 for a, b in zip(v0, c.data.vertices)) else 0)
        if best is None or n < best[0]: best and bpy.data.objects.remove(best[1]); best = (n, c)
        else: bpy.data.objects.remove(c)
        if best[0] == 0: break
    bpy.data.objects.remove(o); return best[1]
def g_column():
    B = 'black_plastic'; ring_ = lambda d, e=0, at=None: [W.p(a, b, d if at is None else at) for a, b in col_sec(d, e)]
    out = loft([ring_(t[0]) for t in COLT for _ in (0,)][:1] + [ring_(-.2130 + .0100 * k) for k in range(1, 16)] + [ring_(d) for d in (-.0580, -.0545, -.0525, -.0500)], B); t_ = .0025
    inn = loft([ring_(-.2130, -t_, -.24)] + [ring_(-.2090 + .0100 * k, -t_) for k in range(0, 16)] + [ring_(-.0547, -t_)], B)
    def U(r, x, low): return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 181, 12)] + [(-x, low), (x, low)]
    def poc(e): return loft([[KY.p(a, b, d) for a, b in offp(U(.0245 * k, .0245 * q, -.090), e)] for d, k, q in ((-e, 1, 1), (.004, 1.04, 1.0), (.012, 1.16, 1.02), (.024, 1.42, 1.06), (.045, 1.80, 1.10), (.075, 2.1, 1.12))], B)
    inn = neat(inn, lambda e: [poc(t_ + e)]); out = neat(out, lambda e: [poc(e)]); out = neat(out, lambda e: [move(copy(inn), (e, e * .7, e * 1.3))]); bpy.data.objects.remove(inn); out = neat(out, lambda e: [W.cyl(0, 0, -.070, -.040 + e, .0465 + e, B, 72, 0)])
    Q = lambda b0, b1: loft([[W.p(a, b, d) for a, b in ((-.2, b0), (.2, b0), (.2, b1), (-.2, b1))] for d in (-.3, .02)], B)
    slot = lambda s: loft([[W.p(s * a, b, d) for d, b in rr(-.110, -.004, -.076, .029, .006, 4)] for a in (.045, .10)], B)
    for q in (1, -1): out = neat(out, lambda e: [move(slot(q), (e, e * .7, e))])
    lo = neat(copy(out), lambda e: [Q(-.0002 + e, .2)]); up = neat(out, lambda e: [Q(-.2, .0002 + e)]); up = neat(up, lambda e: [loft([[W.p(a, b, d + e) for d, b in ((-.26, -.01), (-.168, -.01), (-.180, .11), (-.26, .11))] for a in (-.12, .12)], B)])
    Tp = Frame(W.p(0, .0520, -.108), u=W.u, v=-W.w)
    part('ca_column_cover_u', up, *[Frame(W.p(q * .0590, 0, 0), u=W.w * q, v=W.v).plate(round_poly([(min(-.114 * q, -.072 * q), -.0038), (max(-.114 * q, -.072 * q), -.0038), (max(-.114 * q, -.072 * q), .0330), (min(-.114 * q, -.072 * q), .0330)], .003, 3), .0012, 0, 'rubber', [(-.096 * q, .0175, .0072)], .0003, 1) for q in (-1, 1)], Tp.plate(rr(-.032, -.040, .032, .036, .008, 5), .0014, .0002, 'black_plastic', bevel=.0006), W.sub(0, 0, 0).plate(rr(-.028, .0495, .028, .0515, .0008, 2), .002, -.0495, 'black_plastic', bevel=.0005))
    SC = [(.050, -.108), (-.036, -.096), (.010, -.188)]; vb = lambda d: table(COLT, d)[2]
    lo = neat(lo, lambda e: [cyl(KY.p(0, 0, -.02), KY.p(0, 0, .003 + e), .0212 + e, B, 56)])
    for a, d in SC:
        for r_, h_ in ((.0062, .0016), (.0024, .01)): lo = neat(lo, lambda e: [cyl(W.p(a + e, vb(d) - .01, d), W.p(a + e, vb(d) + h_, d), r_, B, 28)])
    o = [lo] + [lathe([(0, .0076), (.0140, .0076), (.0140, .0024), (.0118, .0024), (.0118, .0062), (0, .0062)], W.p(a, vb(d) + .0010, d), W.v, 28, B, 'tw', True) for a, d in SC]      # screw wells
    o += [tube([KY.p(.0238 * math.cos(math.radians(a)), .0238 * math.sin(math.radians(a)), -.0016) for a in range(0, 361, 12)][:-1], .0012, B, 6, closed=True)]
    fl = lambda s, e: [(s * (table(COLT, d)[1 if s > 0 else 0] + .0004 + e), b, d) for d, b in ((-.0790, -.0005), (-.1080, -.0005), (-.1100, -.0300), (-.0820, -.0300))]
    for s in (1, -1): o.append(loft([[W.p(a * lerp(1, .985, -b / .03), b, d) for a, b, d in fl(s, e)] for e in (-.0012, .0008)], B))                                                                      # flap below the lever's slot
    part('ca_column_cover_l', *o); part('ca_column_screws', *[screw(W.p(a, vb(d) + .0120, d), -W.v, .0044, .022, 'zinc_yellow') for a, d in SC])
    # combination switch: body, two switch units, cancel cam, spring, clock spring, the two levers
    B = 'black_plastic'; o = [W.lathe([(-.120, .034), (-.120, .043), (-.070, .043), (-.068, .040), (-.068, .0325), (-.110, .0300), (-.110, .034)], material=B, closed=True)]
    for a, b in ((-.034, .030), (.034, .030), (-.034, -.030), (.034, -.030)): o += [W.cyl(a, b, -.120, -.068, .0045, B, 16), screw(W.p(a, b, -.0675), W.w, .0035, .01, 'zinc_yellow')]
    o.append(W.lathe([(-.136, .0225), (-.136, .029), (-.120, .029), (-.120, .0225)], material='steel', closed=True)); part('ca_combo_body', *o)
    for s, n_ in ((-1, 'light'), (1, 'wiper')):
        G = W.sub(s * .040, .010, -.096); o = [G.plate(rr(-.013, -.020, .013, .022, .003), .034, 0, 'black_plastic', bevel=.001), G.plate(rr(-.010, -.016, .010, .018, .002), .004, -.019, 'brass', bevel=.0005), plug(G.p(0, -.004, -.028), -G.w, G.v, .020, .026, .014, 10)]
        for k in range(4): o.append(tube(spath([G.p(-.006 + k * .004, -.020, -.010), G.p(-.006 + k * .004, -.034, -.018), W.p(s * .02 + k * .003, -.038, -.140)], 5), .0010, ('wire_G/B', 'wire_R/B', 'wire_R/W', 'wire_L/Y')[k] if s < 0 else ('wire_L/W', 'wire_L/R', 'wire_L/O', 'wire_L')[k], 8))
        part('ca_switch_' + n_, *o)
    part('ca_cancel_cam', W.lathe([(-.068, .0265), (-.068, .0300), (-.0575, .0300), (-.0565, .0290), (-.0565, .0236), (-.085, .0236), (-.085, .0265)], material='white_plastic', closed=True), *[box(W.p(s * .0305, 0, -.0625), (.0045, .008, .007), 'white_plastic', .001, rot=Matrix.Rotation(math.radians(COLUMN_TILT), 3, 'X')) for s in (-1, 1)])
    part('ca_cancel_spring', spring(W.p(0, 0, -.108), W.p(0, 0, -.086), .0255, .0018, 3.5, 'steel', 8))
    o = [W.lathe([(-.0555, .0236), (-.0555, .0445), (-.0470, .0445), (-.0455, .0430), (-.0455, .0300), (-.0540, .0300), (-.0540, .0236)], material='black_plastic', closed=True, seg=64), W.plate(rr(-.010, -.052, .010, -.040, .002), .014, -.052, 'black_plastic', bevel=.001), W.quads([[(-.003, .0385), (0, .0335), (.003, .0385)]], -.04540, 'label_white')]
    part('ca_clock_spring_rotor', W.lathe([(-.0535, .0236), (-.0440, .0236), (-.0430, .0242), (-.0430, .0285), (-.0452, .0292), (-.0535, .0292)], material='grey_plastic', closed=True, seg=56), W.plate(rr(-.007, .022, .007, .030, .001), .010, -.040, 'white_plastic', bevel=.0008), W.quads([[(-.002, .0265), (0, .0290), (.002, .0265)]], -.04290, 'label_white'))
    o += [tube(spath([W.p(-.006 + k * .004, -.050, -.056), W.p(-.004 + k * .003, -.054, -.085), W.p(.0 + k * .002, -.050, -.13)], 5), .0010, 'wire_' + c, 8) for k, c in enumerate(('B/R', 'B/Y', 'G/O'))]
    part('ca_clock_spring', *o); part('ca_clock_spring_tape', tube([W.p(math.cos(t) * r, math.sin(t) * r, -.0505) for t, r in ((k * TAU / 40, .0310 + k * .00006) for k in range(200))], .0006, 'copper', 5))
    # levers
    def lever(s, A):
        rod = spath([W.p(s * .046, .018, -.092), W.p(s * .064, .022, -.094), W.p(s * .074, .036, -.094), W.p(s * .084, .0475, -.092), W.p(s * .098, .050, -.0905)], 7); H = Frame(W.p(s * .092, .0495, -.0913), u=(W.u * s * .985 + W.v * .035 * 1 + W.w * .12), v=W.v); return rod, H
    rod, H = lever(-1, 0); A = H.u; X = lambda t, a=0, r=0: H.at + A * t + (H.v * math.sin(a) + H.v.cross(A) * math.cos(a)) * r
    def tap(sec_, material, p=2.0, n=28): return loft([[H.at + A * t + H.v * (h / 2 * math.copysign(abs(math.sin(TAU * k / n)) ** (2 / p), math.sin(TAU * k / n))) + H.v.cross(A) * (w / 2 * math.copysign(abs(math.cos(TAU * k / n)) ** (2 / p), math.cos(TAU * k / n))) for k in range(n)] for t, w, h in sec_], material)
    face = lambda t, d, s: Frame(H.at + A * t + (W.w - A * W.w.dot(A)).normalized() * d, u=A * s, v=(W.w - A * W.w.dot(A)).normalized().cross(A * s))
    part('ca_stalk_light', tube(rod, .0044, 'black_plastic', 14), tap([(0, .012, .012), (.002, .0145, .0145), (.030, .021, .021), (.052, .024, .024), (.0525, .023, .023)], 'black_plastic'), face(.026, .0110, -1).quads([[(a - .0003 + x * .0048 * f, y * .0048) for x, y in I_ARROW] for a, f in ((-.0032, 1), (.0032, -1))], 0), face(.045, .0119, -1).lines(I_SMALL, 0, -.0012, 0, .0070, .0006), face(.045, .0118, -1).lines(I_HI, -.0042, .0050, 0, .0050, .0005), face(.045, .0118, -1).lines(I_HI, .0042, .0050, 0, .0050, .0005), face(.045, .0116, -1).text('OFF', 0, -.0068, .0036, 0))
    kn = [tap([(.0535, .023, .023), (.054, .0240, .0240), (.086, .0252, .0252), (.0885, .0240, .0240), (.0895, .0200, .0200), (.0898, .002, .002)], 'black_plastic_gloss')] + [tube([X(.058, a, .0120), X(.060, a, .0126), X(.084, a, .0129), X(.086, a, .0126)], .0010, 'black_plastic_gloss', 6) for a in (k * TAU / 18 for k in range(18))]; part('ca_stalk_light_knob', *kn)
    rod, H = lever(1, 0); A = H.u; fw = lambda t, d: face(t, d, 1); R4 = 4.0
    o = [tube(rod, .0044, 'black_plastic', 14), tap([(0, .012, .012), (.002, .0145, .0145), (.030, .021, .0205), (.050, .0235, .0225), (.0505, .0230, .0222)], 'black_plastic'), fw(.040, .0112).text('OFF', 0, .0058, .0036, .0004), fw(.040, .0118).text('INT', 0, .0018, .0036, .0003), fw(.040, .0118).text('I', 0, -.0022, .0034, .0003), fw(.040, .0112).text('II', 0, -.0060, .0034, .0003), fw(.024, .0106).lines([[(-.7, -.4), (-.7, .55), (.75, .75)], [(-.55, .2), (.75, .28)], [(-.55, -.05), (.75, -.22)], [(-.55, -.3), (.75, -.72)]], 0, 0, .0004, .0075, .0006)]; part('ca_stalk_wiper', *o)
    o = [tap([(.0515, .0225, .0222), (.052, .0238, .0228), (.088, .0250, .0230), (.0920, .0240, .0220), (.0930, .0200, .0180), (.0932, .002, .002)], 'black_plastic_gloss', R4)]; f1 = fw(.066, .0126)
    o += [f1.lines(I_WIPE, -.0065, 0, 0, .0036, .0005, 'grey_plastic'), f1.lines(I_WIPE, .0040, .0050, 0, .0036, .0005), f1.lines(I_WIPE + [[(-.2, .7), (-.3, .95)], [(.2, .7), (.3, .95)], [(0, .72), (0, 1.0)]], .0040, -.0052, 0, .0034, .0005), f1.quads([[(-.0025, .0035), (.0002, .0035), (-.0025, .0070)], [(-.0025, -.0035), (.0002, -.0035), (-.0025, -.0070)]], 0)]; part('ca_stalk_wiper_end', *o)
    f2 = fw(.0815, .0128); part('ca_switch_cruise_set', f2.plate(rr(-.0065, -.0085, .0085, .0085, .0015, 3), .0024, .0002, 'black_plastic_gloss', bevel=.0008), f2.text('RESUME', .001, .0060, .0024, .0015), f2.text('ACCEL', .001, .0030, .0024, .0015), f2.text('SET', .001, -.0028, .0024, .0015), f2.text('COAST', .001, -.0058, .0024, .0015))
    # key lock: broad satin plate with sunk print, core with the slot, housing that grips the column
    K = KY; o = [K.lathe([(-.0100, .0200), (-.0004, .0200), (.0003, .0193), (.0003, .0080), (-.0005, .0076), (-.0100, .0076)], material='zinc', seg=64, closed=True)]
    for t, t2, a in (('LOCK', '0', 164), ('ACC', 'I', 117), ('ON', 'II', 76), ('START', 'III', 27)):
        for w_, r_, z_ in ((t, .0158, .0040), (t2, .0111, .0028)): p = polar((0, 0), r_, a); o.append(K.sub(*p, .0004, a - 90).text(w_, 0, 0, z_, 0, 'steel_dark', 0))
    p = polar((0, 0), .0150, -62); o += [K.sub(*p, .0004, 28).text('PUSH', 0, 0, .0036, 0, 'steel_dark', 0)]; p = polar((0, 0), .0112, -62); F = K.sub(*p, .0004, 28); o.append(F.quads([[(-.0009, -.0010), (.0009, -.0010), (0, .0010)]], 0, 'steel_dark')); part('ca_key_plate', *o)
    e0, e1 = K.p(0, 0, -.058), W.p(.012, -.020, -.176); wb = V((0, .010, .003)).normalized(); wd = (e1 - e0).normalized(); wc = wd.cross(wb).normalized()
    o = [K.lathe([(-.058, .0165), (-.0105, .0165), (-.0105, .0068), (-.056, .0068), (-.058, .0)], material='cast_alu', seg=40), K.lathe([(-.080, .0), (-.080, .0185), (-.0785, .0200), (-.0585, .0200), (-.0570, .0185), (-.0570, 0)], material='cast_alu', seg=40)]
    o += [loft([[q + wb * a * k + wc * b * k for a, b in rr(-.0145, -.0130, .0145, .0130, .004, 3)] for q, k in ((e0, 1.12), (e0.lerp(e1, .5), 1), (e1, 1.1))], 'cast_alu'), W.lathe([(-.194, .0238), (-.194, .0310), (-.1925, .0325), (-.1615, .0325), (-.160, .0310), (-.160, .0238)], material='cast_alu', closed=True, seg=48)] + [bolt(W.p(a, .0300, d), W.v, .006, .012, 'zinc_yellow') for a in (-.016, .016) for d in (-.177,)]; part('ca_ignition_lock', KY.lathe([(-.0060, .0225), (-.0040, .0225), (-.0040, .0150), (-.0060, .0150)], material='black_plastic', closed=True), *o)
    sl = 164 - 180; part('ca_key_barrel', K.sub(0, 0, 0, sl).plate(circ(.0072, n=40), .0022, -.0008, 'steel', [rr(-.0052, -.0012, .0052, .0012, .0004, 1)], .0004, 2), K.sub(0, 0, 0, sl).plate(circ(.0066, n=36), .0540, -.0290, 'steel_dark', [rr(-.0051, -.0011, .0051, .0011, .0003, 1)], .0003, 1), K.plate(rr(-.0040, -.0010, .0040, .0010, .0004, 1), .006, -.0588, 'brass', bevel=.0002))
    # key: round head with an oval in relief, steel eye at the edge, double-edged blade with a broad shoulder
    k = K.sub(0, 0, 0, sl); kf = Frame(K.p(0, 0, 0), u=k.u, v=K.w); cv = .0215; R = .0155; ea = math.radians(62); ec = (math.cos(ea) * .0150, cv + math.sin(ea) * .0150)
    bit = [(-.0049, .0080), (-.0049, -.0130), (-.0040, -.0150)] + [(-.0040 + q, -.0165 - .0021 * i) for i, q in enumerate((0, .0009, .0004, .0013, .0002, .0011, .0006, .0014, .0003, .0010, .0007))] + [(-.0008, -.0420), (.0008, -.0420)] + [(.0040 - q, -.0165 - .0021 * i) for i, q in reversed(list(enumerate((.0002, .0011, .0006, .0002, .0013, .0004, .0010, .0003, .0012, .0005, .0009))))] + [(.0040, -.0150), (.0049, -.0130), (.0049, .0080)]
    hd = [p for p in circ(R, 0, cv, 72) if math.hypot(p[0] - ec[0], p[1] - ec[1]) > .0062]; k0 = max(range(len(hd)), key=lambda i: math.hypot(hd[i][0] - hd[i - 1][0], hd[i][1] - hd[i - 1][1])); hd = hd[k0:] + hd[:k0]; a1, a0 = math.atan2(hd[0][1] - ec[1], hd[0][0] - ec[0]), math.atan2(hd[-1][1] - ec[1], hd[-1][0] - ec[0]); a1 -= TAU if a1 > a0 else 0
    hd += [(ec[0] + .0060 * math.cos(lerp(a0, a1, q / 9)), ec[1] + .0060 * math.sin(lerp(a0, a1, q / 9))) for q in range(1, 9)]
    o = [kf.plate(bit[::-1], .0021, 0, 'steel_polished', bevel=.0002, seg=1), kf.plate(hd, .0062, 0, 'black_plastic', bevel=.0016, seg=3), kf.plate([(ec[0] + a, ec[1] + b) for a, b in circ(.0052, n=28)], .0020, 0, 'steel_polished', [(ec[0] + .0006, ec[1] + .0010, .0030)], .0003, 1)]
    for s in (1, -1): G = kf.sub(0, cv - .001, 0); o += [G.plate(oval(0, 0, .0140, .0100, 12), .0005, s * .0032, 'black_plastic', [oval(0, 0, .0126, .0086, 12)], .0002, 1), G.plate(oval(0, 0, .0080, .0052, 10), .0005, s * .0032, 'black_plastic', bevel=.0002, seg=1), kf.plate(rr(-.0007, -.030, .0007, .004, .0003, 1), .0002, s * .00108, 'steel_dark', bevel=.0001, seg=1)]
    ep = kf.p(ec[0] + .0006, ec[1] + .0010, 0); rc = ep + K.w * .0045 - V((0, 0, .0105)); o += [tube([rc + K.w * math.cos(t) * r_ + V((0, 0, 1)) * math.sin(t) * r_ + K.u * dx for t in (q * TAU / 44 for q in range(44))], .0007, 'steel_polished', 8, closed=True) for r_, dx in ((.0115, -.0007), (.0115, .0007))]; part('ca_key', *o)
    part('ca_ignition_switch', K.cyl(0, 0, -.096, -.0805, .0165, 'black_plastic', 32, .001), K.plate(rr(-.012, -.028, .012, .012, .003), .012, -.090, 'black_plastic', bevel=.001), plug(K.p(0, -.018, -.102), -K.w, K.v, .020, .015, .014, 6), *[tube(spath([K.p(-.006 + i * .0024, -.018, -.104), K.p(-.006 + i * .0024, -.020, -.114), K.p(-.006 + i * .002, -.012, -.135)], 4), .0013, 'wire_' + c, 8) for i, c in enumerate(('W', 'B/W', 'L', 'B/R', 'B/L', 'W/R'))])
    part('ca_key_switch', box(K.p(.004, .0215, -.034), (.012, .014, .010), 'white_plastic', .001), *[tube(spath([K.p(.004 + s * .002, .0215, -.040), K.p(.003 + s * .002, .0220, -.055), K.p(.0 + s * .002, .0230, -.082)], 4), .0009, 'wire_' + c, 8) for s, c in ((-1, 'L/R'), (1, 'L/Y'))])

# --- steering wheel
def g_wheel():
    R0 = .1695; n, m = 144, 20; B = 'vinyl_dash'
    def fat(t):                                                    # section radius: thumb swellings at ten and two, slim at the top and the bottom
        a = math.degrees(t) % 360; a = a if a <= 180 else 360 - a if a >= 270 else a; x = abs(((math.degrees(t) + 90) % 360) - 180); r = .0142
        r += .0021 * (ss((x - 28) / 14) - ss((x - 74) / 10)) + .0017 * (ss((x - 96) / 8) - ss((x - 132) / 14)); return r
    vs, fs = [], []
    for i in range(n):
        t = TAU * i / n; r = fat(t); c, s_ = math.cos(t), math.sin(t)
        for j in range(m): q = TAU * j / m; vs.append(W.p(c * (R0 + (r + .0015) * math.cos(q) * (.96 if math.cos(q) > 0 else 1.02)), s_ * (R0 + (r + .0015) * math.cos(q) * (.96 if math.cos(q) > 0 else 1.02)), r * 1.02 * math.sin(q)))
        for j in range(m): fs.append((i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j))
    k_ = (STEER_R - (R0 + (.0142 + .0015) * .96)); rim = new('rim', vs, fs, B); o = [rim]
    def slab(P, material=B):                                       # rounded bar through (a, b, width dir, half width, half depth, depth centre)
        Q = []
        for a, b, wa, wb, hw, hd, d in P:
            Q.append([W.p(a + wa * hw * math.copysign(abs(math.cos(q)) ** .55, math.cos(q)), b + wb * hw * math.copysign(abs(math.cos(q)) ** .55, math.cos(q)), d + hd * math.copysign(abs(math.sin(q)) ** .62, math.sin(q))) for q in (TAU * j / 28 for j in range(28))])
        return loft(Q, material)
    def curve(P, k=5): return [tuple(v) for v in _cr(P, k)]
    for s in (-1, 1):
        o.append(slab(curve([(s * .1690, .026, 0, 1, .052, .0115, 0), (s * .1580, .0245, 0, 1, .040, .0130, .0005), (s * .1440, .0225, 0, 1, .0290, .0140, .0010), (s * .1200, .0215, 0, 1, .0265, .0140, .0010), (s * .1010, .0225, 0, 1, .0275, .0130, 0), (s * .080, .022, 0, 1, .026, .010, -.004)])))
        c, d_ = math.cos(math.radians(-47)), math.sin(math.radians(-47)); o.append(slab(curve([(s * .170 * c, .170 * d_, s * -d_, c, .062, .0112, 0), (s * .157 * c, .157 * d_, s * -d_, c, .043, .0125, 0), (s * .143 * c, .143 * d_, s * -d_, c, .030, .0135, .0005), (s * .122 * c, .122 * d_, s * -d_, c, .0265, .0135, 0), (s * .100 * c, .100 * d_, s * -d_, c, .025, .011, -.003)])))
    ring_ = lambda t, e=.0004: tube([W.p(math.cos(t) * (R0 + (fat(t) + .0015 + e) * math.cos(q) * (.96 if math.cos(q) > 0 else 1.02)), math.sin(t) * (R0 + (fat(t) + .0015 + e) * math.cos(q) * (.96 if math.cos(q) > 0 else 1.02)), (fat(t) + e) * 1.02 * math.sin(q)) for q in (TAU * j / 24 for j in range(24))], .0006, 'rubber', 6, closed=True)
    o += [ring_(math.radians(a)) for a in (42, 138, -14, 194)]
    part('ca_wheel', *o, smooth=60)
    # seam stitches along the inside of the rim
    st_ = []
    for a0, a1 in ((44, 136), (232, 308)):
        N_ = int((a1 - a0) / 1.65)
        for i in range(N_ + 1): t = math.radians(a0 + (a1 - a0) * i / N_); r = fat(t); ri = R0 - (r + .0015) * 1.02 + .0009; t2 = t + math.radians(.9); st_.append(tube([W.p(math.cos(t) * ri, math.sin(t) * ri, -.0026), W.p(math.cos(t2) * (ri - .0002), math.sin(t2) * (ri - .0002), .0026)], .0004, 'black_paint', 5))
    part('ca_wheel_stitching', *st_)
    A = 'cast_alu'; o = [tube([W.p(math.cos(TAU * k / 72) * R0, math.sin(TAU * k / 72) * R0, 0) for k in range(72)], .0055, 'steel', 10, closed=True), W.lathe([(-.044, .0108), (-.044, .0170), (-.036, .0190), (-.030, .0300), (-.024, .0310), (-.022, .0290), (-.022, .0190), (-.034, .0180), (-.034, .0108)], material=A, closed=True)]
    for a, b in ((-.160, .024), (.160, .024), (-.112, -.122), (.112, -.122)): o.append(sweep(spath([W.p(a * .13, b * .13, -.026), W.p(a * .5, b * .5, -.020), W.p(a * .85, b * .85, -.004), W.p(a * 1.03, b * 1.03, 0)], 5), (.020, .008), A, 14, up=W.w, p=4))
    for s in (-1, 1):
        for b in (.030, -.055): o.append(box(W.p(s * .070, b, -.016), (.022, .012, .016), A, .002, rot=Matrix.Rotation(math.radians(COLUMN_TILT), 3, 'X')))
    part('ca_wheel_armature', *o); part('ca_wheel_nut', W.lathe([(-.034, .0066), (-.034, .0160), (-.0325, .0160), (-.0325, .0066)], material='zinc_yellow', closed=True, seg=32), loft([[W.p(math.cos(TAU * k / 6) * q_, math.sin(TAU * k / 6) * q_, d) for k in range(6)] for q_, d in ((.0125, -.0325), (.0125, -.0232), (.0117, -.0224))], 'zinc_yellow'))
    # back cover
    wb = W.lathe([(-.0400, .0470), (-.0405, .0500), (-.0340, .0600), (-.0200, .0860), (-.0150, .0900), (-.0130, .0890), (-.0185, .0840), (-.0320, .0580), (-.0380, .0470)], material='black_plastic', closed=True, seg=64)
    for v in wb.data.vertices:
        q = (v.co - W.at).dot(W.v)
        if q > 0: v.co -= W.v * q * .46
    part('ca_wheel_back', wb, *[W.cyl(s * .066, b, -.030, -.012, .006) for s in (-1, 1) for b in (.028, -.050)])
    # driver's air bag: cover, bag, gas generator with its plate
    ol = round_poly([(-.1035, .0500), (.1035, .0500), (.1060, .0120), (.1010, -.0100), (.0985, -.0600), (.1010, -.0830), (.0745, -.1130), (-.0745, -.1130), (-.1010, -.0830), (-.0985, -.0600), (-.1010, -.0100), (-.1060, .0120)], [.009, .009, .012, .02, .03, .012, .010, .010, .012, .03, .02, .012], 6)
    dome = lambda a, b: .0125 + .0085 * (1 - (a / .125) ** 2) * (1 - ((b + .03) / .13) ** 2)
    pad = wrap(flat(ol, .030, 0, bevel=.0085, seg=5), lambda a, b, d: W.p(a, b, d - .0022 + (dome(a, b) - .0125 + .0022) * max(0, min(1, (d + .015) / .03))), .012, .012); on = lambda a, b, e=0: W.p(a, b, dome(a, b) + .0025 + e); o = [pad]
    for s in (-1, 1): o.append(tube([on(a, b, -.0001) for a, b in oval(s * .0735, -.0300, .0330, .1130, 14)], .0008, 'rubber', 6, closed=True)); o.append(wrap(flat(oval(s * .0735, -.0300, .0305, .1105, 10), .0020, 0, bevel=.0008), lambda a, b, d: on(a, b, d - .0004), .012, .012))
    o += [tube([on(-.0565 + .113 * k / 14, -.0335, -.0001) for k in range(15)], .0008, 'rubber', 6)]; T = text('SRS AIRBAG', (0, -.0235, 0), .0088, (1, 0, 0), (0, 1, 0), .0004, 'rubber') if YEAR >= 1994 else text('mazda', (0, -.0165, 0), .0125, (1, 0, 0), (0, 1, 0), .0004, 'rubber'); o.append(wrap(T, lambda a, b, d: on(a, b, d + .0002), 0, 0)); part('ca_airbag_driver', *o)
    part('ca_airbag_driver_bag', *[wrap(flat(rr(-.060, -.078 + k * .0008, .060, .018 - k * .0008, .012, 5), .0052, 0, material='label_white', bevel=.0024), lambda a, b, d, k=k: W.p(a, b, -.0110 + k * .0052 + d + .0006 * math.sin(a * 190 + k)), .010, .02) for k in range(3)])
    o = [W.plate(rr(-.072, -.090, .072, .030, .008), .002, -.0160, 'zinc', [(0, -.045, .030)], .0006), W.lathe([(-.034, 0), (-.034, .026), (-.031, .030), (-.018, .030), (-.018, .040), (-.0162, .040), (-.0162, .030), (-.0148, .028), (-.0148, 0)], 0, -.045, 0, 'steel', 48)] + [W.lathe([(-.0146, .0035), (-.0146, 0)], *polar((0, -.045), .020, k * 45), material='rubber', seg=10) for k in range(8)]
    for a, b in ((-.066, .024), (.066, .024), (-.066, -.084), (.066, -.084)): o.append(nut(W.p(a, b, -.018), -W.w, .006, 'zinc_yellow'))
    o.append(plug(W.p(0, -.045, -.040), -W.w, W.v, .016, .010, .010, 2, 'wire_Y')); part('ca_airbag_driver_inflator', *o)
    for s, n_ in ((-1, 'l'), (1, 'r')):
        F = W.sub(s * .1340, .0225, .0135, s * 6); q = [F.plate(oval(0, 0, .0360, .0255, 10), .0060, -.0008, 'black_plastic', [oval(0, 0, .0315, .0210, 10)], .0009, 3), F.plate(oval(0, 0, .0308, .0203, 10), .0060, -.0010, 'black_plastic_gloss', bevel=.0014, seg=3), F.lines(I_HORN if s < 0 else [[(-x, y) for x, y in l] for l in I_HORN], s * .0072, 0, .00205, .0080, .0005, 'grey_plastic'), F.lathe([(.0021, .0072), (.0013, .0050), (.0008, 0)], -s * .0065, 0, 0, 'black_plastic', 24), F.plate(oval(0, 0, .028, .018, 8), .008, -.007, 'white_plastic', bevel=.0008), tube(spath([F.p(0, 0, -.010), F.p(-s * .03, 0, -.016), W.p(s * .05, .01, -.020), W.p(s * .02, .02, -.034)], 5), .0010, 'wire_G/O', 8)]; part('ca_horn_button_' + n_, *q)
def _cr(P, k):
    o = []; n = len(P)
    for i in range(n - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for j in range(k): t = j / k; o.append([.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in range(len(b))])
    return o + [list(P[-1])]

# --- passenger's side: air bag and glove box
def pass_bag():
    bag = [(-x, b) for x, b in round_poly([(.1915, .1275), (.5135, .1355), (.5283, .3045), (.2075, .3105)], [.0495, .0595, .029, .029], 9)]
    T = text('SRS AIRBAG', (-.462, -.2845, 0), .0125, (-1, 0, 0), (0, 1, 0), .0004, 'rubber'); door = wrap(flat(bag, .0100, 0, bevel=.0042, seg=4), lambda a, b, d: S(a, b, d + .0030), .012, .009)
    part('ca_airbag_pass_door', door, wrap(T, lambda a, b, d: S(a, -b, .0082 + d), 0, 0))
    y, z = .735, .769; o = [loft([[V((x, y + a, z + b)) for a, b in rr(-.052, -.040, .052, .030, .010, 4)] for x in (-.470, -.215)], 'zinc', cap=False)] + [new('c', [V((x, y + a, z + b)) for a, b in rr(-.052, -.040, .052, .030, .010, 4)], [tuple(range(len(rr(-.052, -.040, .052, .030, .010, 4))))], 'zinc') for x in (-.470, -.215)]
    o += [box((x, .735, .7275), (.030, .070, .003), 'zinc', .001) for x in (-.41, -.27)]; part('ca_airbag_pass_can', *o)
    part('ca_airbag_pass_inflator', lathe([(-.246, .0), (-.246, .018), (-.240, .024), (0, .024), (.006, .018), (.006, 0)], (-.2215, .725, .757), (1, 0, 0), 36, 'steel'), cyl((-.4675, .725, .757), (-.480, .725, .757), .010, 'black_plastic', 20), tube(spath([(-.478, .725, .757), (-.497, .731, .746), (-.500, .748, .716), (-.482, .763, .686)], 5), .0035, 'wire_Y', 10), plug((-.477, .767, .681), (.2, .3, -1), (0, 1, .3), .018, .012, .018, 2, 'wire_Y'))
    part('ca_airbag_pass_bag', *[wrap(flat(rr(-.464, -.040, -.220, .040, .012, 4), .0058, 0, material='label_white', bevel=.0027), lambda a, b, d, k=k: V((a, y + b, .783 + k * .0056 + d + .0007 * math.sin(a * 160 + k * 2))), .012, .03) for k in range(3)])
    part('ca_airbag_pass_bolts', *[bolt((x, yy, .7228), (0, 0, -1), .008, .012, 'zinc_yellow') for x in (-.41, -.27) for yy in (.717, .745)])
def g_glove():
    # glove box: door with the bin behind it, lock with its handle
    if YEAR < 1994: return glove()
    pass_bag(); od = OD_; hx = -.392; rc = rr(hx - .047, .062, hx + .047, .090, .006, 4)
    H = Frame(L(hx, .076), 10); o = [bent(od, [rc], L, .004, -.0010, .014, .010, .0014), H.plate(rr(-.049, -.016, .049, .016, .006, 4), .0015, -.0165, 'black_plastic', bevel=.0004), loft([[H.p(a, b, d) for a, b in rr(-.0475, -.0145, .0475, .0145, .006, 4)] for d in (-.001, -.0165)], 'vinyl_dash', cap=False)]
    x0, x1 = -.245, -.525; BN = [dn(*q) for q in [(.846, .638), (.812, .556), (.784, .532), (.700, .534), (.684, .556), (.690, .620), (.700, .638)]]
    bn = [V((x, a, b)) for x in (x0, x1) for a, b in BN]; k = len(BN); inn = lambda x, s: [V((x + s, a + (.003 if a < .78 else -.003), b + (.003 if b < .56 else 0))) for a, b in BN]
    o.append(new('bin', bn, [(i, i + 1, k + i + 1, k + i) for i in range(1, k - 1)] + [tuple(range(k)), tuple(range(k, 2 * k))], 'black_plastic')); o += [box((x, .783, .5165), (.030, .030, .004), 'steel_dark', .001) for x in (-.25, -.50)]
    part('ca_glove_box', *o)
    part('ca_glove_latch', H.plate(rr(-.018, -.0125, .046, .0125, .004, 4), .0050, -.0050, 'black_plastic', bevel=.0018, seg=3), H.lathe([(-.010, .0080), (-.0015, .0080), (-.0005, .0070), (-.0008, 0)], -.032, 0, 0, 'steel_dark', 28), H.quads([[(-.0326, -.004), (-.0314, -.004), (-.0314, .004), (-.0326, .004)]], -.0001, 'rubber'), box(H.p(0, .024, -.020), (.050, .018, .012), 'black_plastic', .002), box(H.p(0, .036, -.018), (.012, .012, .010), 'steel', .001))
    part('ca_glove_striker', tube(fillet_path(dnv([(hx - .014, .818, .657), (hx - .014, .830, .641), (hx + .014, .830, .641), (hx + .014, .818, .657)]), .004), .0022, 'steel', 10), box((hx, *dn(.812, .658)), (.046, .018, .003), 'steel', .0008)); part('ca_glove_screws', *[screw((x, .782, .5135), (0, .15, -1), .0040, .012, 'zinc_yellow') for x in (-.243, -.257, -.493, -.507)])
    outl = round_poly([(-.6295, .001), (-.5615, .003), (-.5815, .150), (-.5630, .246), (-.616, .247), (-.6295, .20)], [.002, .003, .05, .004, .015, .02], 5); st_ = lambda P: wrap(flat([(x + .012, b) for x, b in P] + [(x - .012, b) for x, b in P[::-1]], .0012, -.0055, material='black_plastic', bevel=.0002, seg=1), L, .010, .010); part('ca_dash_lower_e', st_([q for q in od if q[0] < -.553]), bent(outl, [], L, .003, -.0015, .012, .010, .001), screw(L(-.590, .236, .0003), L(-.59, .236, 1) - L(-.59, .236)))

# --- rear console: solved from four photos of stock cars (two sides, two from above; +-4 mm); heights agree with Mazda's side elevation
TT = .4562                                         # floor of the well for ash tray or cup holder, just above the tunnel
XR = [(1.000, -.1085), (1.05, -.0985), (1.09, -.0902), (1.147, -.0765), (1.18, -.0695), (1.233, -.0665), (1.34, -.0655), (1.40, -.0655), (1.448, -.0660), (1.70, -.0695), (1.76, -.068), (1.78, -.063), (1.79, -.053), (1.796, -.040)]
XBR = [(1.000, -.1130), (1.05, -.1030), (1.09, -.0942), (1.167, -.0795), (1.25, -.0735), (1.36, -.0730), (1.47, -.0725), (1.74, -.0745), (1.76, -.0725), (1.78, -.067), (1.79, -.057), (1.796, -.044)]
XL = [(1.000, .1085), (1.06, .0975), (1.12, .0855), (1.160, .0780), (1.1665, .0745), (1.171, .0680), (1.177, .0585), (1.185, .0510), (1.200, .0450), (1.226, .0402), (1.265, .0385), (1.324, .0390), (1.338, .0415), (1.356, .0525), (1.379, .0590), (1.44, .0640), (1.70, .0675), (1.76, .066), (1.78, .061), (1.79, .051), (1.796, .039)]
XBL = [(1.000, .1130), (1.06, .1035), (1.12, .0925), (1.160, .0850), (1.1665, .0815), (1.171, .0745), (1.177, .0640), (1.185, .0560), (1.200, .0490), (1.226, .0440), (1.265, .0418), (1.324, .0422), (1.338, .0450), (1.356, .0565), (1.379, .0635), (1.44, .0685), (1.70, .0725), (1.76, .0705), (1.78, .066), (1.79, .056), (1.796, .043)]
XG = [(1.000, .0880), (1.04, .0785), (1.106, .0620), (1.155, .0475), (1.18, .0400), (1.20, .036)]                              # crease between the flat top and the wing beside the brake lever
ZT = [(1.000, .5035), (1.06, .5030), (1.15, .5005), (1.20, .4992), (1.340, .4990), (1.356, .5018), (1.376, .5130), (1.400, .5290), (1.420, .5400), (1.437, .5452), (1.460, .5468), (1.72, .5468), (1.745, .5455), (1.770, .5385), (1.790, .5200), (1.796, .510)]
ZL = [(1.000, .5033), (1.02, .5010), (1.06, .4925), (1.12, .4775), (1.160, .4680), (1.172, .4680), (1.183, .4800), (1.195, .4920), (1.21, .4978), (1.226, .4990), (1.23, .4990)]
RD = [(1.000, .006, .006), (1.16, .007, .007), (1.19, .006, .0045), (1.33, .007, .0045), (1.36, .010, .009), (1.45, .011, .011), (1.77, .011, .011), (1.796, .010, .010)]
t1 = lambda T, y: table(T, y)[0]
SWF = Frame((-.0125, 1.3795, .5085), u=(1, 0, 0), v=(0, .835, .550))                # floor of the recess for the window switches in the ramp
def con_sec(y, e=0):
    """Outline of the console across the car at y (closed, x-z), e = moved inwards."""
    zb, zt = TR(y) + .0022, t1(ZT, y); xr, xbr, xl, xbl = t1(XR, y), t1(XBR, y), t1(XL, y), t1(XBL, y); zl = min(zt, t1(ZL, y)) if y < 1.23 else zt; r, q = table(RD, y); q = min(q, (zl - zb) * .45); xg = min(t1(XG, y), xl - q - .0006) if y < 1.2 else xl - q - .0006
    P = [(xbr - .0016, zb), (xbr - .0016, zb + .0035), (xbr - .0002, zb + .0050)] + [(lerp(xbr, xr, k / 4), lerp(zb + .005, zt - r, k / 4)) for k in (1, 2, 3)] + [(xr + r - r * math.cos(math.radians(a)), zt - r + r * math.sin(math.radians(a))) for a in (0, 15, 30, 45, 60, 75, 90)]
    a, b = xr + r, xg; P += [(lerp(a, b, k / 13), zt + .0008 * math.sin(math.pi * k / 13)) for k in range(1, 14)]; a, b = xg, xl - q
    P += [(lerp(a, b, k / 8), lerp(zt, zl, ss(k / 8 * 1.45))) for k in range(1, 9)] + [(xl - q + q * math.sin(math.radians(a)), zl - q + q * math.cos(math.radians(a))) for a in (15, 30, 45, 60, 75, 90)]
    P += [(lerp(xl, xbl, k / 4), lerp(zl - q, zb + .005, k / 4)) for k in (1, 2, 3)] + [(xbl + .0002, zb + .0050), (xbl + .0016, zb + .0035), (xbl + .0016, zb)]
    if e:
        Q = []; n = len(P)
        for i, (x, z) in enumerate(P):
            (x0, z0), (x1, z1) = P[max(0, i - 1)], P[min(n - 1, i + 1)]; tx, tz = x1 - x0, z1 - z0; l = math.hypot(tx, tz) or 1; Q.append((x + tz / l * e, z - tx / l * e))
        Q[0] = (Q[1][0], zb - .03); Q[-1] = (Q[-2][0], zb - .03); P = Q
    return P
def g_console():
    B = 'black_plastic'; v3 = lambda P, z: [V((x, y, z)) for x, y in P]
    prism = lambda P, z0, z1, k=1: loft([v3(P, z0), v3(P, z1)], B)
    Y = sorted({round(1.003 + .0085 * k, 4) for k in range(94)} | {1.1655, 1.168, 1.1705, 1.173, 1.176, 1.179, 1.184, 1.190, 1.345, 1.356, 1.762, 1.774, 1.782, 1.788, 1.792, 1.795}); Y = [y for i, y in enumerate(Y) if y <= 1.795 and (i % 2 or not 1.45 < y < 1.75)]
    body = loft([[V((x, y, z)) for x, z in con_sec(y)] for y in Y] + [[V((x * .97, 1.7965, min(z, TR(1.79) + .020))) for x, z in con_sec(1.7955)]], B)
    T_ = .0026; cav = loft([[V((x, 1.003 - .02 if i == 0 else y, z)) for x, z in con_sec(y, T_)] for i, y in enumerate([q for k, q in enumerate(Y) if q < 1.791 and (k % 2 == 0 or 1.16 < q < 1.20)])], B)
    bow = lambda x, y0: y0 + .0095 * (1 - (x / .066) ** 2)                 # rear edge of the lid, curved like the bulkhead
    def lidplan(g, y0=1.4400, y1=1.7175, out=0): ys = [lerp(y0 - g, y1, k / 12) for k in range(13)]; xs = [lerp(-1, 1, k / 14) for k in range(1, 14)]; return [(t1(XR, y) - g - out, y) for y in ys] + [(x * .0685, bow(x * .066, y1) + g) for x in xs] + [(t1(XL, y) + g + out, y) for y in ys[::-1]]
    well = lambda e: rr(-.0588 - e, 1.1697 - e, .0336 + e, 1.3490 + e, .0085 + e, 5)
    ZB = .4830; bo = [(-.0535, 1.4465), (-.0535, 1.4855), (-.0400, 1.4855), (-.0400, 1.5355), (-.0535, 1.5355), (-.0535, 1.6325), (-.0400, 1.6325), (-.0400, 1.6840), (-.0330, 1.6930), (.0340, 1.6930), (.0360, 1.6840), (.0360, 1.6190), (.0545, 1.6190), (.0545, 1.4465)]
    def boxo(e): P = bo; c = (.0, 1.57); return round_poly(offs(P, e), .0050, 4)
    def offs(P, e):
        if not e: return P
        o = []; n = len(P)
        for i in range(n):
            (a, b), (c, d), (f, g) = P[i - 1], P[i], P[(i + 1) % n]; u, w = V((c - a, d - b, 0)).normalized(), V((f - c, g - d, 0)).normalized(); n1, n2 = V((-u.y, u.x, 0)), V((-w.y, w.x, 0)); k = (n1 + n2) / max(.2, 1 + n1.dot(n2)); o.append((c + k.x * e, d + k.y * e))
        return o
    bt = lambda e: round_poly([(-.0612 - e, 1.0225 - e), (.0408 + e, 1.0225 - e), (.0330 + e, 1.1497 + e), (-.0508 - e, 1.1497 + e)], [.015, .015, .013, .013], 6)
    ro = round_poly([(-.0435, -.0315), (.0455, -.0315), (.0355, .0385), (-.0355, .0385)], [.007, .007, .012, .012], 7)
    def rec(e, d0): return loft([[SWF.p(a * k + (math.copysign(e, a)), b * k + (e if b > 0 else -e), d) for a, b in ro] for d, k in ((d0, 1), (.040, 1.13))], B)
    slot = lambda e: prism(rr(-.0425 - e, 1.1595 - e, .0165 + e, 1.1760, .0015, 2), .4925 - e, .52)
    scr = lambda e: [cyl((s * .1200, 1.0146, .4685), (s * (.1078 - e), 1.0146, .4685), .0078 + e, B, 24) for s in (-1, 1)]
    hing = lambda e: [box((-.0505, y, .5190 - e + .02), (.0225 + 2 * e, .0430 + 2 * e, .040), B, 0) for y in (1.5105, 1.6585)]
    lat = lambda e: [box((.0460, 1.6475, .5150 - e + .02), (.0220 + 2 * e, .0480 + 2 * e, .040), B, 0)]
    # material zone: every pocket grown by the wall thickness stays solid in the hollow
    lidc = lambda e: prism(lidplan(.0008 + e, out=.012 if not e else .012), .5255 - e, .62)
    cav = neat(cav, lambda e: [lidc(T_), prism(well(.0022), TT - .0022, .62), prism(boxo(.0022), ZB - .0022, .62), rec(T_, -T_), slot(.0022), *scr(.0022), *hing(.0022), *lat(.0022)])
    body = neat(body, lambda e: [move(copy(cav), (e, e * .7, e * 1.3))]); bpy.data.objects.remove(cav); body = neat(body, lambda e: [lidc(0)]); body = neat(body, lambda e: [prism(well(0), TT, .62), prism(boxo(0), ZB, .62), rec(0, 0), slot(0), prism(bt(0), .40, .62)])
    # room below the floor for the foot of the gearbox's rubber boot, its two rear bolts and the raised place of the tunnel's sheet
    body = neat(body, lambda e: [prism(rr(-.082, 1.12, .082, 1.1965 + e, .006, 3), .44, TT - .0006), prism(rr(-.046, 1.236, .026, 1.297 + e, .006, 3), .44, TT - .0008)] + [cyl((x, 1.1780, .44), (x, 1.1780, .4625), .0085, B, 28) for x in (-.0415, .0415)])
    cut(body, scr(0) + hing(0) + lat(0) + [loft([[SWF.p(a, b, d) for a, b in rr(-.025, -.021, .025, .021, .002, 2)] for d in (-.05, .01)], B)])
    # screw holes, slots of the box floor, hole for the lid's strap, slots for the catch and the lock's tongue, way out of the two release cables
    cut(body, [prism(oval(-.0125 + .0025, 1.2640, .0125, .0165, 5), TT - .01, TT + .01), *[prism(oval(x, 1.5590, .0120, .0190, 5), ZB - .01, ZB + .01) for x in (-.0350, .0255)], box((-.0440, 1.6985, .5250), (.0125, .0060, .02), B, .0005), box((.0480, 1.6475, .5150), (.0070, .0090, .02), B, .0005), box((.0215, 1.7085, .5250), (.0070, .0032, .02), B, .0004), prism(rr(-.012, 1.665, .018, 1.690, .003, 3), ZB - .01, ZB + .01)])
    o = [body] + [lathe([(-.0030, .0022), (.0004, .0022), (.0004, .0036), (.0020, .0031), (.0024, .0012), (.0016, .0009), (.0016, 0)], (x, y, .5255), (0, 0, 1), 18, 'rubber') for x, y in ((.0590, 1.4508), (.0610, 1.6890))]
    for v in body.data.vertices: v.co.y = min(v.co.y, 1.76 + (v.co.y - 1.76) * .60)      # rear end just clear of the bulkhead
    part('ca_console', *o, smooth=32)
    part('ca_console_screws', screw((-.0100, 1.2640, TT - .0006), (0, 0, 1), .0055, .014, 'zinc_yellow'), *[screw((x, 1.5560, ZB - .0006), (0, 0, 1), .0055, .016, 'black_paint') for x in (-.0350, .0255)], *[join([screw((s * .1095, 1.0146, .4685), (s, 0, 0), .0044, .012, 'zinc_yellow'), ring((s * .1085, 1.0146, .4685), (1, 0, 0), .0064, .0024, .0010, 'zinc_yellow', 24, .0002)]) for s in (-1, 1)])
    ztu = lambda y: TR(y) + .0016
    part('ca_console_bracket', *[loft([[V((s * a, 1.0146 + q, z)) for a, z in ((.0810, ztu(1.0146)), (.0810, ztu(1.0146) + .0020), (.0960, ztu(1.0146) + .0020), (.0985, .4600), (.0985, .4760), (.1005, .4760), (.1005, .4585), (.0985, ztu(1.0146)))] for q in (-.010, .010)], 'black_paint') for s in (-1, 1)], *[bolt((s * .0885, 1.0146, ztu(1.0146) + .0020), (0, 0, 1), .005, .012) for s in (-1, 1)])
    # lid of the box: grained shell, inner panel with pressed beads, catch and lock tongue
    def lsec(y, e=0):
        a, b = t1(XR, y) + e, t1(XL, y) - e; z = .5487 - e; r = .0115; P = [(a - .0006, .5268 if not e else .50), (a, .5268 + .004)] + [(a + r - r * math.cos(math.radians(k)), z - r + r * math.sin(math.radians(k))) for k in range(0, 91, 15)] + [(lerp(a + r, b - r, k / 8), z + .0012 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(b - r + r * math.sin(math.radians(k)), z - r + r * math.cos(math.radians(k))) for k in range(0, 91, 15)] + [(b, .5268 + .004), (b + .0006, .5268 if not e else .50)]; return [V((x, y, q)) for x, q in P]
    ys = [1.4355 + .3 * k / 24 for k in range(25)]; ld = cut(loft([lsec(y) for y in ys], B), [prism(lidplan(-.0004, out=.004), .50, .60)], 'INTERSECT'); bevel(ld, .0012, 2, 50)
    hol = cut(loft([lsec(y, .0024) for y in ys], B), [prism(lidplan(-.0028, out=.004), .49, .60)], 'INTERSECT'); cut(ld, [hol])
    pil = [(-.024, 1.466, 1.590), (.018, 1.466, 1.590), (-.024, 1.606, 1.650), (.018, 1.606, 1.632)]
    def bead(x, y): return max(ss(1.6 - math.hypot(x - a, max(b - y, 0, y - c)) / .0085) for a, b, c in pil)
    nx, ny = 28, 60; G = [[(x * 1., y) for x in [lerp(t1(XR, y) + .0027, t1(XL, y) - .0027, i / nx) for i in range(nx + 1)]] for y in [lerp(1.4433, 1.7150, j / ny) for j in range(ny + 1)]]
    R_, C_ = ny + 1, nx + 1; vs = [V((x, y, .5290 + .0055 * bead(x, y) + d)) for d in (0, .0018) for r_ in G for x, y in r_]; q = R_ * C_; f = [(i * C_ + j, i * C_ + j + 1, (i + 1) * C_ + j + 1, (i + 1) * C_ + j) for i in range(R_ - 1) for j in range(C_ - 1)]; fs = f + [tuple(k + q for k in x)[::-1] for x in f]; rim = [j for j in range(C_)] + [i * C_ + C_ - 1 for i in range(1, R_)] + [(R_ - 1) * C_ + j for j in range(C_ - 2, -1, -1)] + [i * C_ for i in range(R_ - 2, 0, -1)]
    fs += [(a, b, b + q, a + q) for a, b in zip(rim, rim[1:] + rim[:1])]; inner = fix_normals(new('ip', vs, fs, B))
    part('ca_console_lid', ld, inner, *[box((x_, y, .5278), (.013, .008, .0030), B, .0012) for x_ in (-.050,) for y in (1.4935, 1.5275)], box((.0440, 1.6475, .5262), (.030, .036, .0045), B, .0012), sweep([(.0480, 1.6475, .5270), (.0480, 1.6475, .5180), (.0472, 1.6475, .5085)], (.0060, .0025), 'steel', 8, (0, 1, 0), 6), sweep([(.0480, 1.6475, .5090), (.0508, 1.6475, .5092)], (.0060, .0020), 'steel', 8, (0, 0, 1), 6), box((.0480, 1.6475, .5240), (.020, .026, .0018), 'steel', .0005), *[screw((x_, 1.6475 + s * .014, .5240), (0, 0, -1), .0026, .004, 'black_paint') for x_ in (.0400,) for s in (-1, 1)], box((.0215, 1.7085, .5190), (.0055, .0018, .0190), 'white_plastic', .0004))
    hg = []
    for y in (1.5105, 1.6585):
        hg += [cyl((-.0585, y - .0080, .5240), (-.0585, y + .0080, .5240), .0026, 'black_paint', 16, bevel=.0004), box((-.0497, y, .5202), (.0190, .0390, .0020), 'black_paint', .0006), box((-.0585, y, .5215), (.0030, .0150, .0040), 'black_paint', .0006), box((-.0525, y, .5268), (.0120, .0150, .0020), 'black_paint', .0006)] + [screw((-.0465, y + s * .0135, .5213), (0, 0, 1), .0034, .006, 'black_paint') for s in (-1, 1)] + [screw((x_, y, .5258), (0, 0, -1), .0028, .005, 'zinc_yellow') for x_ in (-.0510,)]
    part('ca_console_hinges', *hg)
    st_ = spath([(-.0440, 1.6965, .5262), (-.0440, 1.6975, .5180), (-.0440, 1.7010, .5060), (-.0440, 1.7100, .4960), (-.0440, 1.7240, .4915), (-.0440, 1.7400, .4935)], 6); part('ca_console_stay', sweep(st_, (.0095, .0024), 'black_plastic_gloss', 10, (1, 0, 0), 5), box((-.0440, 1.7420, .4940), (.0150, .0060, .0050), 'black_plastic_gloss', .0010))
    nz = V((0, .10, 1)).normalized(); F = Frame((.0060, 1.7560, t1(ZT, 1.7560) + .0008), u=(-1, 0, 0), v=(0, -1, .33)); part('ca_console_lock', F.lathe([(-.0230, 0), (-.0230, .0080), (-.0010, .0080), (-.0010, .0098), (.0008, .0098), (.0014, .0092), (.0014, .0076), (.0004, .0070), (.0004, 0)], material='black_plastic_gloss', seg=36), F.plate(rr(-.0042, -.0011, .0042, .0011, .0004, 1), .0004, .0005, 'rubber', bevel=.0001, seg=1), F.plate(rr(-.0056, -.0024, .0056, .0024, .0012, 3), .0008, .0008, 'steel_dark', [rr(-.0044, -.0012, .0044, .0012, .0004, 1)], .0002, 1), F.cyl(0, 0, -.0275, -.0230, .0030, 'steel', 14), box((.0125, 1.7340, .5140), (.0100, .0440, .0020), 'steel', .0005), box((.0060, 1.7540, .5140), (.0230, .0090, .0020), 'steel', .0005))
    # release levers for the trunk and the fuel door, in their moulded cover
    cv = [[V((x, y, z)) for x, z in ((-w - .002, z0), (-w, z0 + .0015), (-w * .72, z0 + h), (w * .72, z0 + h), (w, z0 + .0015), (w + .002, z0))] for y, w, z0, h in ((1.6440, .0230, ZB + .0003, .0022), (1.6520, .0230, ZB + .0003, .0050), (1.6620, .0215, ZB + .0003, .0120), (1.6700, .0140, ZB + .0003, .0220), (1.6800, .0130, ZB + .0003, .0330), (1.6915, .0130, ZB + .0003, .0400))]; cv = [[p + V((.0030, 0, 0)) for p in s] for s in cv]
    co = loft(cv, 'black_plastic_gloss'); cut(co, [loft([[p + V((0, 0, -.0018)) if 0 < i < 5 else p + V(((.0018 if i == 0 else -.0018), 0, -.01)) for i, p in enumerate(s)] for s in ([p - V((0, .003, 0)) for p in cv[0]], *cv[1:-1], cv[-1] + [] )], B)]); cut(co, [prism(oval(.0030, 1.6740, .0095, .0330, 5), .47, .56)]); part('ca_release_cover', co)
    for k, (n_, ic) in enumerate((('trunk', [[(-.6, -.12), (-.6, .06), (-.3, .1), (-.15, .26), (.2, .26), (.32, .1), (.62, .06), (.62, -.12), (-.6, -.12)], [(.3, .12), (.6, .42)]]), ('fuel', I_FUEL))):
        if YEAR < 1992 and not k: continue                            # 1990, 1991: the boot opens with the key only
        x, y = ((-.0070, 1.6100), (.0150, 1.6420))[k]; xm = .0005 + k * .0050; zk = .5075; F = Frame((x, y, zk + .0050), u=(1, 0, 0), v=(0, 1, 0)); part('ca_release_' + n_, loft([[V((x + a * q_, y + b * q_, zk + d)) for a, b in rr(-.0095, -.0095, .0095, .0095, .0025, 4)] for d, q_ in ((-.0035, .90), (-.0030, 1), (.0030, 1), (.0044, .95), (.0050, .80))], B), F.lines(ic, 0, 0, .0002, .0100 if k else .0105, .0008), sweep(fillet_path([(x, y, zk - .0045), (x, y + .0160, zk - .0045), (xm, y + .0230, zk - .0045), (xm, 1.6800, zk - .0045), (xm, 1.6930, .4880)], .005), (.0024, .0075), 'steel_dark', 10, p=6), tube(spath([(xm, 1.6900, .4900), (xm, 1.7060, .4885), (xm + .003, 1.7300, .4890), (xm + .005, 1.762, .4893)], 5), .0026, 'hose', 10))
    ash_tray() if YEAR < 1994 else cup_holder()
    # lamp of the ash tray, in a clip on the front of the well
    part('ca_ash_tray_bulb', cyl((-.0126, 1.1530, .4760), (-.0126, 1.1600, .4760), .0042, B, 16), box((-.0126, 1.1560, .4830), (.012, .006, .012), B, .0010), cyl((-.0126, 1.1600, .4760), (-.0126, 1.1665, .4760), .0024, 'glass_clear', 14, bevel=.0012), tube([(-.0133, 1.1600, .4760), (-.0133, 1.1635, .4760), (-.0119, 1.1635, .4760), (-.0119, 1.1600, .4760)], .00018, 'filament', 6), tube(spath([(-.0126, 1.1530, .4760), (-.020, 1.1500, .4700), (-.040, 1.1560, .4600), (-.052, 1.1800, .4560)], 5), .0016, 'wire_R/B', 8))
    g_shift(bt)

def cup_holder():
    """Loose insert in the well, in place of the ash tray."""
    B = 'black_plastic'; v3 = lambda P, z: [V((x, y, z)) for x, y in P]
    hx, hy, zt = -.0126, 1.2590, .5165; ho = lambda e, r=.0075: rr(hx - .0444 + e, hy - .0872 + e, hx + .0444 - e, hy + .0872 - e, r, 5); q = .0040; ang = [math.radians(a) for a in (0, 18, 36, 54, 72, 90)]
    cu_ = loft([v3(ho(-.0006), .4890)] + [v3(ho(q * (1 - math.cos(a))), zt - q + q * math.sin(a)) for a in ang], B); pit = .0402; cr_ = .0374
    cut(cu_, [loft([v3(ho(.0018), .48), v3(ho(.0024), zt - .0045), v3(ho(.0050), zt - .0022)], B)]); cut(cu_, [cyl((hx, hy + s * pit, .50), (hx, hy + s * pit, .53), cr_ + .0008, B, 64) for s in (-1, 1)])
    cut(cu_, [box((hx + s * .0448, 1.2668 + (.0015 if s > 0 else 0), .505), (.0088, .0235, .04), B, .0010) for s in (-1, 1)])
    ho_ = [cu_] + [lathe([(-.0230, cr_ + .0015), (0, cr_ + .0015), (.0005, cr_ + .0009), (.0005, cr_ + .0002), (-.0004, cr_ - .0003), (-.0230, cr_ - .0008)], (hx, hy + s * pit, zt), (0, 0, 1), 64, B, 'co', True) for s in (-1, 1)]
    ho_ += [box((hx + s * .0397, 1.2668 + (.0015 if s > 0 else 0), .5015), (.0014, .0240, .0270), B, .0004) for s in (-1, 1)] + [box((hx + s * .0420, 1.2668 + (.0015 if s > 0 else 0) + t * .0112, .5015), (.0050, .0012, .0260), B, .0003) for s in (-1, 1) for t in (-1, 1)]
    pan = lambda e, r=.010: rr(hx - .0412 + e, hy - .0838 + e, hx + .0412 - e, hy + .0838 - e, r, 5); isl = lambda e, r=.007: rr(hx - .0290 + e, hy - .0660 + e, hx + .0270 - e, hy + .0660 - e, r, 5); z0 = TT + .0008
    P_ = [v3(pan(-.0004), zt - .0026), v3(pan(.0022), z0 + .0060), v3(pan(.0040), z0 + .0016), v3(pan(.0060), z0)] ; Pi = [v3(pan(.0076), z0 + .0016), v3(pan(.0056), z0 + .0032), v3(pan(.0040), z0 + .0066), v3(pan(.0014), zt - .0026)]
    pa = cut(loft(P_, B), [loft(Pi + [v3(pan(.0014), zt + .01)], B)])
    o1 = loft([v3(isl(0), z0 + .0010), v3(isl(.0012), z0 + .0046), v3(isl(.0032), z0 + .0062), v3(isl(.0060), z0 + .0066)], B); union(pa, [o1]); cut(pa, [loft([v3(isl(.0020), z0 - .01), v3(isl(.0032), z0 + .0030), v3(isl(.0060), z0 + .0048)], B)]); zf = z0 + .0066
    pa = neat(pa, lambda e: [cyl((-.0415, 1.1780, .44), (-.0415, 1.1780 + e, .4700), .0086, B, 28)]); ho_ += [pa, lathe([(-.0060, .0085), (-.0060, .0102), (-.0008, .0102), (0, .0094), (0, 0), (-.0013, 0), (-.0013, .0085)], (-.0415, 1.1780, .4642), (0, 0, 1), 28, B, 'bo', True)]; T2 = Frame((hx - .001, hy, zf), u=(0, 1, 0), v=(-1, 0, 0))
    bars = [(-.0600, v_, .0600, v_ + .0011) for v_ in (-.0215, -.0075, .0065, .0205)]
    for a0, b0, a1, b1 in bars: ho_ += [T2.plate(rr(p0, b0, p1, b1, .0004, 1), .0014, .0006, B, bevel=.0003, seg=1) for p0, p1 in ((a0, -.0035), (.0035, a1))]
    ho_ += [T2.plate(rr(a, -.0215, a + .0011, .0216, .0004, 1), .0014, .0006, B, bevel=.0003, seg=1) for a in (-.0600, .0589)]
    for c_, L_ in ((-.0318, (('WARNING', .0141, .0060), ('DO NOT DRINK ALCOHOLIC', .0024, .0034), ('BEVERAGES AND DRIVE.', -.0028, .0034), ('DO NOT USE THIS CUP', -.0116, .0034), ('HOLDER AS AN ASH TRAY.', -.0168, .0034))), (.0318, (('WARNING', .0141, .0060), ('WHEN SMOKING, USE THE ORIGINAL', .0024, .0027), ('ASH TRAY IN THE ORIGINAL LOCATION', -.0028, .0026), ('LIGHTED CIGARETTES MAY CAUSE', -.0116, .0028), ('THE CUP HOLDER TO IGNITE.', -.0168, .0030)))):
        ho_ += [T2.text(s, c_, b, k, .0001, 'grey_plastic', .0002) for s, b, k in L_] + [T2.quads([[(c_ - .0145, .0104), (c_ + .0145, .0104), (c_ + .0145, .0108), (c_ - .0145, .0108)]], .0003, 'grey_plastic')] + [T2.lines([[(-.5, -.5), (.5, 0), (-.5, .5), (-.5, -.5)]], c_ + s * .0215, .0141, .0003, s * -.0038, .0004, 'grey_plastic') for s in (-1, 1)]
    part('ca_cup_holder', *ho_, smooth=32)

def g_shift(bt=None):
    """Leather boot in its frame, and the knob."""
    B = 'black_plastic'
    if bt is None: bt = lambda e: round_poly([(-.0612 - e, 1.0225 - e), (.0408 + e, 1.0225 - e), (.0330 + e, 1.1497 + e), (-.0508 - e, 1.1497 + e)], [.015, .015, .013, .013], 6)
    ce = V((-.0095, 1.0865, 0)); top = V((0, SHIFT[1], .5390)); M_ = 96
    def edge(e):                                                   # opening's outline by angle round its middle
        P = bt(e); o = []
        for j in range(M_):
            t = TAU * j / M_; d = V((math.cos(t), math.sin(t), 0)); best = 0
            for a, b in zip(P, P[1:] + P[:1]):
                a_, s = V((*a, 0)) - ce, V((b[0] - a[0], b[1] - a[1], 0)); D = d.x * -s.y + s.x * d.y
                if abs(D) > 1e-12:
                    r = (a_.x * -s.y + s.x * a_.y) / D; k = (d.x * a_.y - d.y * a_.x) / D
                    if r > 0 and -1e-6 <= k <= 1 + 1e-6: best = max(best, r)
            o.append(best)
        return o
    E0 = edge(-.0014); cor = [math.atan2(b - ce.y, a - ce.x) % TAU for a, b in ((.0408, 1.0225), (.0330, 1.1497), (-.0508, 1.1497), (-.0612, 1.0225))]
    part('ca_shift_plate', plate(bt(.0095), .0016, (0, 0, .4945), (1, 0, 0), (0, 1, 0), [bt(-.0012)], 'steel_dark', .0003), *[screw((x, y, .4936), (0, 0, -1), .0024, .0030, 'zinc_yellow') for x, y in ((-.0660, 1.032), (.0460, 1.032), (-.0560, 1.142), (.0380, 1.142))])
    ZS = [(0, .4972), (.05, .5055), (.13, .5108), (.24, .5122), (.40, .5095), (.55, .5090), (.70, .5140), (.85, .5265), (1, .5385)]; ZP = [(0, .4972), (.05, .5060), (.12, .5118), (.20, .5122), (.33, .5070), (.48, .5045), (.66, .5165), (.84, .5265), (1, .5385)]
    RS = [(0, 1), (.05, .985), (.13, .94), (.24, .84), (.40, .66), (.55, .47), (.70, .31), (.85, .20), (1, .150)]
    T_ = [k / 34 for k in range(35)]; wob = lambda q, t: (.0018 * math.sin(5 * q + 9 * t + .6) + .0024 * math.sin(3 * q - 13 * t + 1.9) + .0013 * math.sin(9 * q + 15 * t) + .0007 * math.sin(17 * q - 21 * t)) * math.sin(math.pi * min(1, t * 1.02)) ** 1.5
    def P(j, t, d=0):
        q = TAU * j / M_; da = min(abs((q - c + math.pi) % TAU - math.pi) for c in cor); s = ss(1 - da / .50); zz = lerp(t1(ZP, t), t1(ZS, t), s); k = t1(RS, t); r0 = E0[j % M_]; rn = .0168; r = lerp(rn, r0, (k - .150) / .85); c = ce.lerp(V((top.x, top.y, 0)), ss(t * 1.15)); w = wob(q, t) * (1 - .6 * s); r += w * .6 - (1 - s) * .006 * math.sin(math.pi * t) ** 2 * (1 + .5 * math.sin(2 * q + 1)); return V((c.x + math.cos(q) * r, c.y + math.sin(q) * r, zz + w))
    def ring(a, b, first):                                         # one ring of leather from t = a to b; below a and above b it runs on under its neighbours, so that no gap opens when the lever moves
        n = max(4, round((b - a) * 34)); lap = .125 + .065 * ss((a - .30) / .40); up = .17 if first else .10; rows = ([] if first else [(a - lap * q / 4, .0015 + .0030 * max(0, lap * q / 4 - .1) / .15) for q in range(4, 0, -1)] + [(a, .0006)]) + [(a + (b - a) * k / n, 0) for k in range(0 if first else 1, n + 1)] + ([] if b == 1 else [(b + up * q / 3, .0006 + .0019 * q / 3) for q in range(1, 4)])
        def nn(j, t): e = 1 / 34; d = (P(j, min(1, t + e)) - P(j, max(0, t - e))).cross(P(j + 1, t) - P(j - 1, t)).normalized(); return d
        up_ = 1 if nn(12, .35).z > 0 else -1; nm = lambda j, t: nn(j, t) * up_; m = len(rows); q = m * M_; base = [[P(j, t) for j in range(M_)] for t, _ in rows]; N = [[nm(j, t) for j in range(M_)] for t, _ in rows]
        vs = [p - N[i][j] * rows[i][1] for i in range(m) for j, p in enumerate(base[i])] + [p - N[i][j] * (rows[i][1] + .0011) for i in range(m) for j, p in enumerate(base[i])]
        fo = [(i * M_ + j, i * M_ + (j + 1) % M_, (i + 1) * M_ + (j + 1) % M_, (i + 1) * M_ + j) for i in range(m - 1) for j in range(M_)]; o = [fix_normals(new('bt', vs, fo + [tuple(k + q for k in x)[::-1] for x in fo] + [(i * M_ + j, i * M_ + (j + 1) % M_, q + i * M_ + (j + 1) % M_, q + i * M_ + j) for i in (0, m - 1) for j in range(M_)], 'vinyl_dash'))]
        ts = [max(a, .03) + (b - max(a, .03)) * k / 9 for k in range(10)]
        for c in cor:                                              # seams: a welt and two rows of stitches
            j0 = round(c / TAU * M_) % M_; o.append(tube([P(j0, t) + nm(j0, t) * .0002 for t in ts], .0008, 'vinyl_dash', 6))
            for dj in (-1, 1):
                pt = lambda t: P(j0, t).lerp(P(j0 + dj, t), min(1, .0026 / max(1e-5, (P(j0 + dj, t) - P(j0, t)).length))) + nm(j0, t) * .0003
                line = smooth_path([pt(min(t, .97)) for t in ts], 3); L_ = [0]
                for u, v in zip(line, line[1:]): L_.append(L_[-1] + (v - u).length)
                def at(s): i = next((k for k in range(1, len(L_)) if L_[k] >= s), len(L_) - 1); return line[i - 1].lerp(line[i], (s - L_[i - 1]) / max(1e-9, L_[i] - L_[i - 1]))
                s = .0007
                while s + .0028 < L_[-1]: o.append(tube([at(s), at(s + .0028)], .00040, 'leather_tan', 4)); s += .0042
        return o
    for pid, a, b in (('ca_shift_boot_7', 0, .13), ('ca_shift_boot_6', .13, .244), ('ca_shift_boot_5', .244, .358), ('ca_shift_boot_4', .358, .472), ('ca_shift_boot_3', .472, .586), ('ca_shift_boot_2', .586, .70), ('ca_shift_boot', .70, 1)): part(pid, *ring(a, b, a == 0), smooth=60)
    K = Frame((0, SHIFT[1], .5375), u=(-1, 0, 0), v=(0, -1, 0)); pr = [(0, .0066), (0, .0128), (.0044, .0148), (.0060, .0151), (.0200, .0156), (.0340, .0178), (.0470, .0198), (.0560, .0205), (.0630, .0199), (.0690, .0172), (.0725, .0128), (.0742, .0070), (.0748, 0)]
    pr = [(z, 0 if r == 0 else r) for z, r in [(p.x, p.y) for p in smooth_path([(a, b, 0) for a, b in pr[2:]], 4)]]; pr[-1] = (pr[-1][0], 0); kb = K.lathe([(.0692, 0), (.0692, .0052), (.0600, .0054), (.0425, .0073), (.0225, .0096), (.0044, .0131)] + pr, material='vinyl_dash', seg=48)
    dome = lambda a, b: next(z0_ + (z1_ - z0_) * (r0_ - r) / max(1e-9, r0_ - r1_) for (z0_, r0_), (z1_, r1_) in zip(pr[-24:], pr[-23:]) for r in (math.hypot(a, b),) if r1_ <= r <= r0_) if math.hypot(a, b) < .0195 else .06
    w9 = .0062; g = [[(-1, .62), (-1, -.62)], [(0, .62), (0, -.62)], [(1, .62), (1, -.30)], [(-1, 0), (1.0, 0)], [(1, 0), (1.42, 0), (1.42, -.62)]]; g = [[(-1, .62), (-1, -.62)], [(0, .62), (0, -.62)], [(1, .62), (1, 0)], [(-1, 0), (1.35, 0)], [(1.35, 0), (1.35, -.62)]]
    ln = []
    for L_ in g:
        for (a, b), (c, d) in zip(L_, L_[1:]):
            n = max(2, int(math.hypot(c - a, d - b) * 5)); ln.append(tube([K.p((lerp(a, c, k / n) - .12) * w9, lerp(b, d, k / n) * w9, dome((lerp(a, c, k / n) - .12) * w9, lerp(b, d, k / n) * w9)) for k in range(n + 1)], .00030, 'grey_plastic', 5))
    o = [kb, *ln, K.lathe([(-.0040, .0162), (-.0034, .0168), (.0030, .0166), (.0036, .0160), (.0036, .0139), (-.0040, .0139)], material=B, closed=True)]
    for t, a, b in (('1', -1, 1.02), ('2', -1, -1.02), ('3', 0, 1.02), ('4', 0, -1.02), ('5', 1, 1.02), ('R', 1.35, -1.02)): a_ = (a - .12) * w9; o.append(K.text(t, a_, b * w9, .0036, dome(a_, b * w9) + .0002, 'grey_plastic', .0002))
    part('ca_shift_knob', *o)

PRINT = {'pcb', 'gauge_mark', 'label_white', 'glass_clear', 'glass', 'lens_clear', 'lens_red', 'lens_amber'}
def outward():
    """Gives open skins a wall, then turns closed pieces that came out with their skin facing inwards."""
    def islands(bm):
        left = set(bm.faces); o = []
        while left:
            q = [left.pop()]; o.append(q)
            for g in q:
                for e in g.edges:
                    for h in e.link_faces:
                        if h in left: left.discard(h); q.append(h)
        return o
    for o in {o.data.name: o for o in PARTS.values()}.values():
        bm = bmesh.new(); bm.from_mesh(o.data); n = 0
        for q in islands(bm):                                      # small tears left by the cutting: close them
            rim_ = {e for g in q for e in g.edges if len(e.link_faces) == 1}; small = []
            while rim_ and len(q) > 200:
                lp = [rim_.pop()]
                for e in lp:
                    for v in e.verts:
                        for h in v.link_edges:
                            if h in rim_: rim_.discard(h); lp.append(h)
                if sum(e.calc_length() for e in lp) < .03: small += lp
            if small:
                bmesh.ops.remove_doubles(bm, verts=list({v for e in small for v in e.verts}), dist=2e-4); small = [e for e in small if e.is_valid and len(e.link_faces) == 1]
                if small: bmesh.ops.triangulate(bm, faces=[f for f in bmesh.ops.holes_fill(bm, edges=small, sides=0)['faces'] if len(f.verts) > 3])
        for q in islands(bm):
            rim_ = {e for g in q for e in g.edges if len(e.link_faces) == 1}
            if not rim_ or len(q) > 200 and sum(e.calc_length() for e in rim_) < .03 or o.data.materials[q[0].material_index].name.split('.')[0] in PRINT: continue
            P = np.array([v.co for g in q for v in g.verts]); flatness = np.linalg.svd(P - P.mean(0), compute_uv=False)[-1] / len(P) ** .5
            if flatness > .0006 or sum(g.calc_area() for g in q) > 5e-4: bmesh.ops.recalc_face_normals(bm, faces=q); bmesh.ops.solidify(bm, geom=list({x for f in q for x in [f, *f.edges, *f.verts]}), thickness=.0012); n += 1
        for q in islands(bm):
            if len(q) < 4 or any(len(e.link_faces) != 2 for g in q for e in g.edges): continue
            bmesh.ops.recalc_face_normals(bm, faces=q); c = q[0].verts[0].co
            if sum((g.verts[0].co - c).dot((g.verts[i].co - c).cross(g.verts[i + 1].co - c)) for g in q for i in range(1, len(g.verts) - 1)) < 0: bmesh.ops.reverse_faces(bm, faces=q)
        bm.to_mesh(o.data); bm.free()

if YEAR < 1996: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cabin_1990.py')).read(), 'cabin_1990.py', 'exec'))      # what the cars of 1990-93 and 1994-95 have otherwise
if YEAR >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cabin_nb.py')).read(), 'cabin_nb.py', 'exec'))      # the second generation
for g in DO: globals()['g_' + g]()
outward()
export('cabin' if set(DO) == set(ALL) else '_ca_' + '_'.join(DO))
