"""Lamps, pop-up headlights, horn, wipers, washer and power antenna. Prefix li_. See car3d/SPEC.md.
LI_ONLY=hl,rear,... builds only some sections (for trying things out)."""
from lib import *
from lib import _frame
import numpy as np, skin, json, bmesh
from mathutils.geometry import delaunay_2d_cdt
V2 = Vector
reset()
ONLY = os.environ.get('LI_ONLY', '').split(','); do = lambda s: YEAR < 1999 and (ONLY == [''] or s in ONLY)
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); mm = .001
sin, cos, pi, hypot = math.sin, math.cos, math.pi, math.hypot

def spring(p0, p1, r, wire, turns, material='steel', seg=6, **_):
    """Coil spring with closed ends, light enough for the many small ones here."""
    p0, p1 = V(p0), V(p1); a, u, w = _frame(p1 - p0); L = (p1 - p0).length; n = int(turns * 14); f = lambda k: min(k, 1) * wire + max(0, k - turns + 1) * wire + min(1, max(0, (k - 1) / (turns - 2))) * (L - 3 * wire)
    return tube([p0 + a * (wire / 2 + f(turns * i / n)) + (u * cos(TAU * turns * i / n) + w * sin(TAU * turns * i / n)) * r for i in range(n + 1)], wire / 2, material, seg)
def shut(o):
    """Makes a piece solid: equal corners joined, open rims closed (two rims alike: with a wall between them), faces turned outwards. Leaves closed pieces as they are."""
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); rim = [e for e in bm.edges if e.is_boundary]
    if rim:
        todo, rings = set(rim), []
        while todo:
            e = todo.pop(); ring_, stack = [e], [e]
            while stack:
                for v in stack.pop().verts:
                    for q in v.link_edges:
                        if q in todo: todo.remove(q); ring_.append(q); stack.append(q)
            rings.append(ring_)
        mid = lambda r_: sum((v.co for e in r_ for v in e.verts), V((0, 0, 0))) / (2 * len(r_)); size = lambda r_: max((v.co - mid(r_)).length for e in r_ for v in e.verts); rings.sort(key=size, reverse=True)
        while rings:
            a = rings.pop(0); m = next((b for b in rings if len(b) == len(a) and (mid(a) - mid(b)).length < .6 * size(a) and size(b) > .45 * size(a)), None)
            if m: rings.remove(m); bmesh.ops.bridge_loops(bm, edges=a + m)
            else: bmesh.ops.holes_fill(bm, edges=a, sides=0)
        bmesh.ops.triangulate(bm, faces=[p for p in bm.faces if len(p.verts) > 4])
    if rim or bm.calc_volume(signed=True) < 0 or not all(e.is_contiguous for e in bm.edges): bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return o
def slim(pid, objs):
    """Halves the triangles of the larger pieces; lenses, springs and filaments keep theirs."""
    if any(k in pid for k in ('lens', 'fil', 'spring', '_stop_', 'bulb_turn_', 'bulb_park', 'blade', 'rubber_')): return [shut(o) for o in objs]
    for o in objs:
        shut(o)
        if tris(o) > 260: mod(o, 'DECIMATE', ratio=.40 if tris(o) > 700 else .6); apply(o)
    return objs
def lr(pid, *objs, smooth=35):
    """Left piece from the objects, right piece as its mirror image."""
    part(pid + '_l', *slim(pid, objs), smooth=smooth); PARTS[pid + '_r'] = mirror(PARTS[pid + '_l'], pid + '_r')
def one(pid, *objs, smooth=35): part(pid, *slim(pid, objs), smooth=smooth)

# ------------------------------------------------------------------ outer skin: where the units sit
def curve(pts):
    """y(x) through points, monotone cubic."""
    xs, ys = zip(*pts); n = len(xs); d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]; m = [d[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1]]
    def f(x):
        i = max(0, min(n - 2, sum(x >= q for q in xs[1:-1]))); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        if x < xs[0]: return ys[0] + m[0] * (x - xs[0])
        if x > xs[-1]: return ys[-1] + m[-1] * (x - xs[-1])
        return ys[i] * (1 + 2 * t) * (1 - t) ** 2 + h * m[i] * t * (1 - t) ** 2 + ys[i + 1] * t * t * (3 - 2 * t) + h * m[i + 1] * t * t * (t - 1)
    return f
class Bumper:
    """The rear bumper cover's outer face (left half), with the same two questions as the body's skin."""
    G = None
    @classmethod
    def par(c, P):
        P = np.atleast_2d(np.asarray(P, float)); f = lambda t, v: skin.rear_bumper(np.clip(t, 0, 1), v)
        if c.G is None: c.T, c.V = [a.ravel() for a in np.meshgrid(np.linspace(0, 1, 260), np.linspace(.02, 2.9, 130), indexing='ij')]; c.G = f(c.T, c.V)
        i = np.array([((c.G - p) ** 2).sum(1).argmin() for p in P]); t, v = c.T[i].copy(), c.V[i].copy(); h = 4e-3
        for _ in range(5):
            o = f(t, v); a, b = (f(t + h, v) - o) / h, (f(t, v + h) - o) / h; e = P - o; aa, ab, bb = (a * a).sum(1), (a * b).sum(1), (b * b).sum(1); D = np.maximum(aa * bb - ab * ab, 1e-12); p, q = (a * e).sum(1), (b * e).sum(1)
            t = np.clip(t + (bb * p - ab * q) / D, 0, 1 - h); v = np.clip(v + (aa * q - ab * p) / D, .01, 2.95)
        n = np.cross(f(t + h, v) - f(t, v), f(t, v + h) - f(t, v)); n /= np.linalg.norm(n, axis=1)[:, None]; n *= np.sign((n * (o - [0, 2.2, .45])).sum(1))[:, None]; return o, n
    nearest = classmethod(lambda c, P: c.par(P)[0]); normal_at = classmethod(lambda c, P: c.par(P)[1])
class Skin:
    """A strip of the body's skin: u runs along a level line of the skin from its middle (x growing), v goes up along the skin, w comes out of the car. Everything is read from skin.py, so a unit follows its opening."""
    def __init__(q, pts, z, out, loop=None, size=.17, on=skin):
        q.P = [tuple(p) for p in pts]; q.z, q.out = z, out; q.S = [0]
        for a, b in zip(q.P, q.P[1:]): q.S.append(q.S[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        q.L = q.S[-1]; q.us = np.linspace(-q.L / 2 - .025, q.L / 2 + .025, 90); q.vs = np.linspace(-size / 2 - .01, size / 2 + .01, 36); mid = q._base(0)
        n = on.normal_at([[mid[0].x, mid[0].y, z]])[0]; lean = n[2] / max(.2, hypot(n[0], n[1])); G = []
        for u in q.us:
            p, t_ = q._base(u); m = q._n(t_); G += [p + Z * z + (Z - m * lean).normalized() * float(v) for v in q.vs]
        G = np.array([tuple(p) for p in G]); q.G = on.nearest(G).reshape(len(q.us), len(q.vs), 3); q.N = on.normal_at(G).reshape(len(q.us), len(q.vs), 3)
        if loop is not None:
            F = q.G.reshape(-1, 3); uv = []
            for p in np.array(loop)[:-1]:
                k = int(((F - p) ** 2).sum(1).argmin()); u, v = q.us[k // len(q.vs)], q.vs[k % len(q.vs)]
                for _ in range(4):
                    o = np.array(q(u, v)); a, b = (np.array(q(u + .002, v)) - o) / .002, (np.array(q(u, v + .002)) - o) / .002; d = p - o; aa, ab, bb = a @ a, a @ b, b @ b; D = aa * bb - ab * ab; u += float((bb * (a @ d) - ab * (b @ d)) / D); v += float((aa * (b @ d) - ab * (a @ d)) / D)
                uv.append((float(u), float(v)))
            if sum(uv[i - 1][0] * uv[i][1] - uv[i][0] * uv[i - 1][1] for i in range(len(uv))) < 0: uv = uv[::-1]
            k = max(range(len(uv)), key=lambda i: uv[i][0]); uv = uv[k:] + uv[:k]
            for _ in range(3): uv = [tuple((uv[i - 1][c] + 2 * uv[i][c] + uv[(i + 1) % len(uv)][c]) / 4 for c in (0, 1)) for i in range(len(uv))]      # takes the wobble out of the measured line
            n = 72; S_ = [0]
            for a, b in zip(uv, uv[1:] + uv[:1]): S_.append(S_[-1] + hypot(b[0] - a[0], b[1] - a[1]))
            c = uv + uv[:1]; q.loop = [(float(np.interp(S_[-1] * i / n, S_, [p[0] for p in c])), float(np.interp(S_[-1] * i / n, S_, [p[1] for p in c]))) for i in range(n)]
    def _base(q, u):
        s = u + q.L / 2; i = max(0, min(len(q.P) - 2, sum(s >= t for t in q.S[1:-1]))); t = (s - q.S[i]) / (q.S[i + 1] - q.S[i]); a, b = q.P[i], q.P[i + 1]
        return V((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0)), V((b[0] - a[0], b[1] - a[1], 0)).normalized()
    def _n(q, t): n = t.cross(Z); return n if n.y * q.out > 0 else -n
    def mid(q, u):
        """Height of the opening's middle at u."""
        v = [a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(q.loop, q.loop[1:] + q.loop[:1]) if (a[0] - u) * (b[0] - u) < 0]; return (max(v) + min(v)) / 2
    def __call__(q, u, v, w=0):
        a = (u - q.us[0]) / (q.us[1] - q.us[0]); b = (v - q.vs[0]) / (q.vs[1] - q.vs[0]); i = max(0, min(len(q.us) - 2, int(math.floor(a)))); j = max(0, min(len(q.vs) - 2, int(math.floor(b)))); a -= i; b -= j
        f = lambda M: M[i, j] * (1 - a) * (1 - b) + M[i + 1, j] * a * (1 - b) + M[i, j + 1] * (1 - a) * b + M[i + 1, j + 1] * a * b
        return V(f(q.G)) + V(f(q.N)).normalized() * w
def level(f, a, b, n=60): return [(a + (b - a) * i / n, float(f(a + (b - a) * i / n))) for i in range(n + 1)]

# ------------------------------------------------------------------ lens making
def inside(p, poly):
    c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[i - 1]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def edge_dist(p, poly):
    d = 9.; x, y = p[0], p[1]
    for i in range(len(poly)):
        ax, ay = poly[i - 1][:2]; bx, by = poly[i][:2]; dx, dy = bx - ax, by - ay; t = max(0., min(1., ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-14))); d = min(d, hypot(x - ax - dx * t, y - ay - dy * t))
    return d
def resample(poly, d):
    out = []
    for i in range(len(poly)):
        a, b = V2(poly[i]), V2(poly[(i + 1) % len(poly)]); n = max(1, round((b - a).length / d)); out += [tuple(a.lerp(b, k / n)) for k in range(n)]
    return out
def field(outline, xs, zs, holes=(), gap=.0008, centres=False, rim=.003):
    """Flat triangle mesh over an outline, with its points on the lines xs, zs (so that ridges of flutes stay sharp). Returns points and triangles."""
    out = resample(outline, rim); hs = [resample(h, rim) for h in holes]; P = [V2(p) for p in out]; F = [list(range(len(P)))]
    for h in hs: F.append(list(range(len(P), len(P) + len(h)))); P += [V2(p) for p in h]
    ok = lambda p: inside(p, out) and edge_dist(p, out) > gap and not any(inside(p, h) or edge_dist(p, h) < gap for h in hs)
    idx = {}; E = []
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            if ok((x, z)): idx[i, j] = len(P); P.append(V2((x, z)))
    for (i, j), k in idx.items():
        for q in ((i + 1, j), (i, j + 1)):
            if q in idx: E.append((k, idx[q]))
    if centres:
        for i in range(len(xs) - 1):
            for j in range(len(zs) - 1):
                if all(q in idx for q in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))): P.append(V2(((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2)))
    co, _, fs, *_ = delaunay_2d_cdt(P, E, F, 0, 1e-6); mid = lambda f: (sum(co[i].x for i in f) / len(f), sum(co[i].y for i in f) / len(f))
    fs = [f for f in fs if inside(mid(f), out) and not any(inside(mid(f), h) for h in hs)]
    return [tuple(c) for c in co], [tuple(f) for f in fs]
def grid(a, b, d): n = max(1, round((b - a) / d)); return [a + (b - a) * i / n for i in range(n + 1)]
def lens(outline, place, relief, t=.0028, step=(.0015, .004), skin='glass_clear', inner='lens_red', holes=(), centres=False, wall=0, front=None, rim=.003, name='lens', coarse=.010, tone=None):
    """A moulded lens: smooth outside, relief(u, v) >= 0 standing out on the inside, closed edge, wall = depth of a skirt round it."""
    front = front or (lambda u, v: 0); us, vs_ = [p[0] for p in outline], [p[1] for p in outline]; bx = min(us), max(us), min(vs_), max(vs_); objs = []
    c, f = field(outline, grid(bx[0], bx[1], coarse), grid(bx[2], bx[3], coarse), holes, .002, rim=rim); 
    objs.append(new(name, [place(u, v, front(u, v)) for u, v in c], f, skin if inner.startswith('lens_') and 'clear' in inner else 'glass_smoke'))
    xs, zs = step if isinstance(step[0], (list, tuple)) else (grid(bx[0], bx[1], step[0]), grid(bx[2], bx[3], step[1])); edges = [resample(outline, rim)] + [resample(h, rim) for h in holes]
    skirt = []; c, f = field(outline, xs, zs, holes, .0006, centres, rim); objs.append(new(name, [place(u, v, front(u, v) - t - (relief(u, v) if min(edge_dist((u, v), e) for e in edges) > 1e-5 else 0)) for u, v in c], f, inner))
    if tone:                                                                     # its own material for every prism face
        o = objs[-1]; ns = [tone(sum(c[i][0] for i in q) / len(q), sum(c[i][1] for i in q) / len(q)) or inner for q in f]; ms = sorted(set(ns)); o.data.materials.clear()
        for m in ms: o.data.materials.append(mat(m))
        for q, n in zip(o.data.polygons, ns): q.material_index = ms.index(n)
    for k, e in enumerate(edges):
        objs.append(loft([[place(u, v, front(u, v) - d) for u, v in e] for d in (0, t)], inner, cap=False))
        if wall and k == 0:
            mu, mv = sum(p[0] for p in e) / len(e), sum(p[1] for p in e) / len(e); s = lambda u, v: 1 - .0018 / max(1e-4, hypot(u - mu, v - mv)); g = [(mu + (u - mu) * s(u, v), mv + (v - mv) * s(u, v)) for u, v in e]
            skirt = [loft([[place(u, v, front(u, v) - d) for u, v in q] for q, d in ((e, t - .0004), (e, wall), (g, wall), (g, t - .0004))], inner, cap=False, closed=True)]
    return join([shut(o) for o in [join(objs, name)] + skirt], name)
def flute(p, h): return lambda u, v: h * (1 - (2 * (u / p - math.floor(u / p)) - 1) ** 2)
def pyramid(p, h, u0=0, v0=0): return lambda u, v: h * (1 - 2 * max(abs((u - u0) / p - math.floor((u - u0) / p) - .5), abs((v - v0) / p - math.floor((v - v0) / p) - .5)))
def stadium(w, h, n=14, k=1.0, c=(0, 0)):
    """Long hole or oval; k > 1 makes the ends longer than half circles."""
    r = h / 2; a = w / 2 - r * k; return [(c[0] + a + r * k * cos(t), c[1] + r * sin(t)) for t in [-pi / 2 + pi * i / n for i in range(n + 1)]] + [(c[0] - a - r * k * cos(t), c[1] - r * sin(t)) for t in [-pi / 2 + pi * i / n for i in range(n + 1)]]
def circle(r, n=40, c=(0, 0)): return [(c[0] + r * cos(TAU * k / n), c[1] + r * sin(TAU * k / n)) for k in range(n)]
def inset(poly, d):
    """The outline moved inwards by d (outwards if negative)."""
    out = []; n = len(poly); A = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(n)); s = 1 if A > 0 else -1
    for i in range(n):
        a, b, c = V2(poly[i - 1]), V2(poly[i]), V2(poly[(i + 1) % n]); e, f = (b - a), (c - b); e = e.normalized() if e.length > 1e-9 else f.normalized(); f = f.normalized() if f.length > 1e-9 else e; m = e + f; m = m.normalized() if m.length > 1e-6 else e; out.append((b.x - m.y * s * d, b.y + m.x * s * d))
    return out
def turned(o, M): apply(o); o.data.transform(M); return o
def frame(at, axis, up=None):
    """Matrix that puts something built at the origin along +y (out of its holder) on to `axis` at `at`; its z goes to `up`."""
    a = V(axis).normalized(); u = V(up) if up else (Z if abs(a.z) < .9 else X); x = a.cross(u).normalized(); M = Matrix((x, a, x.cross(a))).transposed().to_4x4(); M.translation = V(at); return M

# ------------------------------------------------------------------ bulbs, built along +y with the base at y = 0
def coil(a, b, r, wire=.00028, turns=9): return spring(a, b, r, wire, turns, 'filament', 5)
def leg(*p, r=.0003): return tube(list(p), r, 'steel_dark', 6)
def bulb(pid, at, axis, two=False, amber=False, add=lr, up=None, fil=('fil',), side='', s=1.0):
    """S25 bayonet lamp (1156 / 1157): glass, brass cap with its pins; the filaments are pieces of their own."""
    M = frame(at, axis, up); g = 'lens_amber' if amber else 'glass_clear'
    env = [(.0135, .0072), (.019, .0080), (.0225, .0105), (.027, .0126), (.032, .0132), (.038, .0126), (.043, .0098), (.0465, .0056), (.0480, 0)]
    pr = [(p.x * s, max(0, p.y) * s) for p in smooth_path([(a, b, 0) for a, b in env], 4)]
    cap = [lathe([(0, 0), (0, .0052), (.0012, .0072), (.0020, .0075), (.0145, .0075), (.0152, .0078), (.0162, .0076), (.0162, .0070)], seg=36, material='brass'), cyl((0, .0008, 0), (0, -.0008, 0), .0052, 'black_plastic', 24)]
    cap += [cyl((x, 0, 0), (x, -.0022, 0), .0019, 'zinc', 12, bevel=.0006) for x in ((-.0028, .0028) if two else (0,))]
    cap += [cyl((k * .0070, .0055 if k > 0 or not two else .0085, 0), (k * .0088, .0055 if k > 0 or not two else .0085, 0), .0010, 'brass', 10, bevel=.0003) for k in (-1, 1)] + [cyl((0, .014, 0), (0, .0215, 0), .0040, 'glass_clear', 16, r2=.0020)]
    add(pid, *[turned(o, M) for o in [lathe(pr, seg=36, material=g), *cap]])
    for (y, z, w, r), n in zip([(.0345, 0, .0040, .0009)] if not two else [(.0350, .0020, .0040, .0009), (.0290, -.0030, .0034, .0006)], fil):
        add(pid + '_' + n, *[turned(q, M) for q in [coil((-w, y, z), (w, y, z), r)] + [leg((k * .0011, .0200, z * .3), (k * (w + .0014) * .8, .027 if y > .03 else .024, z), (k * (w + .0004), y, z)) for k in (-1, 1)]])
def wedge(pid, at, axis, r=.0050, L=.0268, add=lr, up=None, clear='glass_clear'):
    """Glass wedge-base lamp (194; a bigger one for the high brake light): glass with its flat foot, and the filament."""
    M = frame(at, axis, up); k = r / .0050; secs = []
    for y, a, b in ((0, 1.02, .24), (.10, 1.02, .24), (.12, 1.05, .30), (.30, 1.02, .30), (.36, .80, .62), (.42, .92, .92), (.55, 1, 1), (.76, 1, 1), (.87, .86, .86), (.95, .55, .55), (.99, .18, .18)):
        e = .5 if b < .4 else 1; secs.append([V((a * r * math.copysign(abs(cos(t)) ** e, cos(t)), y * L, b * r * math.copysign(abs(sin(t)) ** e, sin(t)))) for t in [TAU * i / 28 for i in range(28)]])
    wires = [tube([(j * r * .5, .33 * L, 0), (j * r * .5, .02 * L, r * .1), (j * r * .5, 0, r * .28), (j * r * .5, .14 * L, r * .30)], .0003, 'zinc', 6) for j in (-1, 1)]
    add(pid, *[turned(o, M) for o in [loft(secs, clear), *wires]])
    y = .66 * L; w = r * .52; add(pid + '_fil', *[turned(o, M) for o in [coil((-w, y, 0), (w, y, 0), .0005 * k)] + [leg((j * r * .5, .33 * L, 0), (j * r * .55, .5 * L, 0), (j * w, y, 0)) for j in (-1, 1)]])
def rrect(w, h, k=.2): return round_poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], min(w, h) * k)
def connector(c, d, w, h, L, pins, material='black_plastic', up=None):
    """Open plug housing with its blades; c = middle of its back, d = the way it opens."""
    M = frame(c, d, up); o = [loft([[V((a, y, b)) for a, b in rrect(w, h)] for y in (0, L)] + [[V((a * .86, y, b * .82)) for a, b in rrect(w, h)] for y in (L, L * .35)], material), box((0, L * .55, h / 2 + .0012), (w * .4, L * .5, .0024), material, .0006), box((0, L * .72, h / 2 + .0028), (w * .32, L * .12, .0016), material, .0004)]
    return [turned(q, M) for q in o + [box((x * w, L * .62, z * h), (.0020, L * .5, .0007), 'brass', .0002) for x, z in pins]]
def twist_socket(pid, at, axis, r=.0105, L=.026, mat_='grey_plastic', add=lr, up=None, plug=True):
    """Quarter-turn bulb holder: collar with three lugs, sealing ring, barrel, plug housing with its two blades. `at` = plane of the lamp housing."""
    M = frame(at, axis, up); o = [ring((0, .003, 0), Y, r, r - .0022, .0120, mat_, 36, .0005), lathe([(-.003, 0), (-.003, r + .0035), (-.0022, r + .0045), (-.0006, r + .0045), (0, r + .0035), (0, 0)], seg=40, material=mat_)]
    o += [box(((r + .0007) * cos(t), .0070, (r + .0007) * sin(t)), (.0042, .0030, .0026), mat_, .0006, rot=Matrix.Rotation(-t, 3, 'Y')) for t in (0.3, 0.3 + TAU / 3, 0.3 + 2 * TAU / 3)]
    o += [ring((0, .0012, 0), Y, r + .0026, r - .0002, .0024, 'rubber', 40, .0009), lathe([(-.003, 0), (-.003, r * .86), (-L * .55, r * .80), (-L * .60, r * .62), (-L * .60, 0)], seg=32, material=mat_)]
    o += [box((j * r * .52, .0015, 0), (.0008, .012, r * .9), 'copper', .0002) for j in (-1, 1)]
    if plug: o += connector((0, -L * .52, 0), (0, -1, 0), r * 1.35, r * .95, L * .48, [(-.22, 0), (.22, 0)], mat_)
    add(pid, *[turned(q, M) for q in o])
def screw(at, axis, d=.004, L=.012, material='steel_dark', head=1.0):
    """Pan head with a cross slot."""
    r = d * head; hd = lathe([(0, 0), (0, r), (d * .25, r * .97), (d * .50, r * .70), (d * .58, r * .3), (d * .58, 0)], seg=20, material=material)
    hd = cut(hd, [box((0, d * .5, 0), s, material, 0) for s in ((r * 1.1, d * .40, r * .24), (r * .24, d * .401, r * 1.1))]); return turned(join([hd, cyl((0, -L, 0), (0, .0002, 0), d / 2, material, 10)]), frame(at, axis))

# ================================================================== pop-up headlights. Built raised, then folded down about the hinge
if YEAR < 1999: HINGE = V((.500, *skin.HINGES['lids']['at'][1:])); UP = -skin.HINGES['lids']['deg'][1]
LC = V((.500, -.463, .714)); R = .0890        # hinge axis along x; lens centre with the lamp raised; lens radius
def headlights():
    down = lambda o: move(o, rot=0 if os.environ.get('LI_UP') else UP, axis='X', about=HINGE)      # LI_UP: for a look at the raised lamp
    def hl(pid, *objs, smooth=35): lr(pid, down(join(list(objs))), smooth=smooth)
    # the raised lid, from the skin: height of its underside, its side edges
    ca_, sa_ = cos(math.radians(UP)), sin(math.radians(UP)); gx = np.linspace(.36, .68, 17); gy = np.linspace(-.62, -.24, 60); TZ = skin.top_z(gx[:, None], gy[None, :]); RY = HINGE.y + (gy - HINGE.y) * ca_ + (TZ - HINGE.z) * sa_; RZ = HINGE.z - (gy - HINGE.y) * sa_ + (TZ - HINGE.z) * ca_
    def lid_z(y, x=.5): f = max(0, min(15.999, (x - .36) / .02)); i = int(f); a, b = (float(np.interp(y, RY[k], RZ[k])) for k in (i, i + 1)); return a + (b - a) * (f - i) - .010
    shut = lambda y: float(np.interp(y, RY[7], gy)); c_ = skin.CURVES['lid']; c_ = c_[(c_[:, 0] < .45) & (c_[:, 1] < c_[:, 1].max() - .025)]; c_ = c_[np.argsort(c_[:, 1])]; h_ = skin.CURVES['hood_s']; h_ = h_[np.argsort(h_[:, 1])]
    xi = lambda y: float(np.interp(shut(y), c_[:, 1], np.convolve(np.pad(c_[:, 0], 7, 'edge'), np.ones(15) / 15, 'valid'))) + .0105; xo = lambda y: float(np.interp(shut(y), h_[:, 1], h_[:, 0])) - .0105
    sag = lambda r: .0150 * (r / R) ** 2                                       # the glass bulges 15 mm
    place = lambda u, v, w: LC + V((u, -w, v))
    def relief(u, v):
        """Blocks of upright flutes; every block has its own pitch and depth, with a step between blocks, as on a moulded sealed beam."""
        U, W = u / mm, v / mm; bands = [-90, -56, -28, -6, 16, 44, 90]; j = sum(W > b for b in bands[1:-1]); cols = [(-90, -45, -15, 15, 45, 90), (-90, -60, -30, 0, 30, 60, 90), (-90, -50, -20, 20, 50, 90), (-90, -65, -25, 25, 65, 90), (-90, -55, -25, 0, 25, 55, 90), (-90, -40, 0, 40, 90)][j]
        i = sum(U > c for c in cols[1:-1]); p = (5, 7.5, 5, 10, 7.5, 5)[(i * 2 + j) % 6]; d = (1.5, 2.1, 1.3, 2.4, 1.8, 1.4)[(i + 2 * j) % 6]; f = ((U - cols[i]) / p) % 1; h = d * (1 - (2 * f - 1) ** 2)
        if j in (2, 3): h = h * .7 + .9 * ((W - bands[j]) / (bands[j + 1] - bands[j]))
        return (.25 + h) * mm * min(1, max(0, (88 - hypot(U, W)) / 3))
    R0 = R - .0022
    glass = lens(circle(R0, 96), place, relief, .0032, ([k * 1.25 * mm for k in range(-71, 72)], sorted([k * 4 * mm for k in range(-22, 23)] + [(b + e) * mm for b in (-56, -28, -6, 16, 44) for e in (-.25, .25)])), inner='lens_clear', front=lambda u, v: -sag(hypot(u, v)), rim=.0060)
    pads = [cyl(LC + V((r * cos(a), sag(r) + .0005, r * sin(a))), LC + V((r * cos(a), sag(r) - .0030, r * sin(a))), .0042, 'lens_clear', 20, bevel=.001) for r, a in ((.066, pi / 2), (.066, pi * 7 / 6), (.066, -pi / 6))]
    flange = lathe([(.0150, R0), (.0125, R), (.0205, R), (.0225, R - .001), (.0225, R - .006), (.0190, R - .006)], LC, Y, 96, 'lens_clear')
    hl('li_hl_lens', glass, *pads, flange, text('HALOGEN', LC + V((0, .0002 + sag(.052), .052)), .0065, depth=.0003, material='lens_clear'), text('SEALED BEAM', LC + V((0, .0002 + sag(.044), .044)), .0045, depth=.0003, material='lens_clear'), smooth=22)
    par = lambda r: .0225 + .0640 * (1 - (r / (R - .004)) ** 2)
    prof = [(par(r), r) for r in [(R - .004) * k / 18 for k in range(18, 2, -1)]]; back = [(d + .0034, r + .0010) for d, r in reversed(prof)]
    hl('li_hl_reflector', lathe(prof + [(par(0) - .002, .0125), (par(0) + .012, .0125), (par(0) + .012, .016)] + back + [(.0240, R - .0015)], LC, Y, 80, 'reflector', closed=True),
       *[lathe([(par(.045) + .002, .010), (par(.045) + .008, .0085), (par(.045) + .008, 0)], LC + V((.036 * cos(a), 0, .036 * sin(a))), Y, 20, 'grey_plastic') for a in (pi / 2, pi * 7 / 6, -pi / 6)], cyl(LC + V((0, par(0) + .009, 0)), LC + V((0, par(0) + .015, 0)), .0165, 'grey_plastic', 32, bevel=.002))
    BB = LC + V((0, par(0) + .012, 0)); T3 = ((-.0098, 0, 1), (.0098, 0, 1), (0, .0085, 0))
    hl('li_hl_terminals', *[box(BB + V((x, .010, z)), (.0008, .016, .0078) if s else (.0078, .016, .0008), 'brass', .0002) for x, z, s in T3], *[box(BB + V((x, .0035, z)), (.0016, .003, .0095) if s else (.0095, .003, .0016), 'zinc', .0003) for x, z, s in T3])
    c = LC + V((0, .036, 0))
    hl('li_hl_capsule', lathe([(-.0020, 0), (-.0005, .0045), (.004, .0072), (.010, .0078), (.034, .0078), (.040, .0075), (.0445, .0060)], c, Y, 32, 'glass_clear'), lathe([(.040, 0), (.040, .0079), (.050, .0100), (.052, .0118), (.062, .0118), (.062, 0)], c, Y, 32, 'white_plastic'),
       *[leg(c + V((x, .044, z)), c + V((x, .020, z)), c + V((x * .9, .013, z))) for x, z in ((-.0045, -.002), (.0045, -.002), (0, .0050))])
    for n, y, z, r, e in (('low', .0115, .0026, .00085, V((0, .022, .0050))), ('high', .0165, -.0012, .00095, V((.0045, .024, -.002)))):
        a, b = c + V((-.0038, y, z)), c + V((.0038, y, z)); hl('li_hl_fil_' + n, coil(a, b, r, .0003, 11), leg(a, c + V((-.0045, .022, -.002))), leg(b, c + e))

    # retaining ring with three ears and screws; bucket that holds the lamp and is aimed by two screws against a spring
    A3 = [pi / 2 + .35 + k * TAU / 3 for k in range(3)]; ear = lambda a, d, r, pts, t, m, hr: turned(plate(round_poly(pts, .0035), t, holes=[(0, .0035, hr)], material=m, bevel=min(.0005, t * .3)), Matrix.Translation(LC + V((0, d, 0))) @ Matrix.Rotation(-(a - pi / 2), 4, 'Y') @ Matrix.Translation((0, 0, r))); at3 = lambda a, d: LC + V(((R + .0090) * cos(a), d, (R + .0090) * sin(a)))
    hl('li_hl_ring', lathe([(.0110, R - .0045), (.0098, R - .003), (.0098, R + .0005), (.0115, R + .0030), (.0235, R + .0034), (.0235, R + .0020), (.0125, R + .0016), (.0112, R - .001), (.0118, R - .0045)], LC, Y, 96, 'chrome', closed=True), *[ear(a, .0225, R + .0055, [(-.009, -.004), (.009, -.004), (.007, .009), (-.007, .009)], .0012, 'chrome', .0024) for a in A3])
    hl('li_hl_ring_screws', *[screw(at3(a, .0215), (0, -1, 0), .0042, .014, 'zinc', 1.0) for a in A3])
    bk = [(.0232, R + .013), (.0232, R - .001), (.0250, R - .003), (.034, R - .008), (.052, R - .020), (.072, R - .040), (.080, R - .046), (.0815, R - .0445), (.0735, R - .0385), (.0535, R - .0185), (.0355, R - .0062), (.0265, R - .0010), (.0252, R + .013)]
    AH, AV, SP = V((-.0925, 0, .0440)), V((.0600, 0, -.0840)), V((.0770, 0, .0690))               # side aim screw (inboard), up-down aim screw, spring
    hl('li_hl_bucket', lathe(bk, LC, Y, 80, 'black_plastic', closed=True), *[ear(math.atan2(p.z, p.x), .0242, hypot(p.x, p.z) - .0035, [(-.013, -.012), (.013, -.012), (.010, .015), (-.010, .015)], .0022, 'black_plastic', .0032) for p in (AH, AV, SP)], *[cyl(at3(a, .0245), at3(a, .036), .0048, 'black_plastic', 16, bevel=.0008) for a in A3])
    FY = .044                                                                  # the plate of the swinging frame lies this far behind the lens apex
    hl('li_hl_aim_screws', *[o for p in (AH, AV) for o in (screw(LC + p + V((0, .0215, 0)), (0, -1, 0), .0048, .038, 'zinc', 1.15), ring(LC + p + V((0, .0265, 0)), Y, .0045, .0022, .0022, 'zinc', 20, .0004))])
    hl('li_hl_aim_nuts', *[o for p in (AH, AV) for o in (box(LC + p + V((0, FY + .0055, 0)), (.0095, .012, .0095), 'white_plastic', .001), box(LC + p + V((0, FY - .003, 0)), (.0145, .005, .0145), 'white_plastic', .0012))])
    s0, s1 = LC + SP + V((0, .0255, 0)), LC + V((.086, FY + .020, .060)); d = s1 - s0
    hl('li_hl_spring', spring(s0 + d * .14, s1 - d * .14, .0040, .0011, 11, 'steel', 8, ends=0), tube([s0 + V((0, -.004, 0)), s0 + V((.002, .001, .003)), s0 + d * .14 + V((.0036, 0, 0))], .00055, 'steel', 8), tube([s1 - d * .14 + V((.0036, 0, 0)), s1 + V((.001, .001, -.002)), s1 + V((-.001, .004, 0))], .00055, 'steel', 8))

    # swinging frame: painted stamping. Plate round the lamp, side cheeks back to the hinge, lever for the link
    pl = round_poly([(-.098, -.097), (.075, -.099), (.087, -.062), (.099, -.024), (.104, .064), (.094, .080), (-.094, .080), (-.104, .064), (-.100, -.03)], [.022, .016, .02, .02, .012, .012, .012, .012, .02]); at2 = lambda P: [(LC.x + a, LC.z + b) for a, b in P]
    face = plate(at2(pl), .0014, (0, LC.y + FY, 0), holes=[at2(circle(R - .006, 64)), (LC.x - .084, LC.z - .078, .005), (LC.x + .064, LC.z - .083, .004)], material='paint_under', bevel=.0005)
    lip = tube([place(u, v, -FY - .0012) for u, v in circle(R - .0045, 64)], .0018, 'paint_under', 8, closed=True); side = lambda o, x, t, holes: plate(o, t, (x, 0, 0), (0, 1, 0), (0, 0, 1), holes=holes, material='paint_under', bevel=t * .3)
    def under(pts, x):                                                         # keeps an outline of the swinging frame inside the shut lid's skin
        out = []
        for q in resample(pts, .004):
            dy, dz = q[0] - HINGE.y, q[1] - HINGE.z; y, z = dy * ca_ - dz * sa_, dy * sa_ + dz * ca_; m = .0035 + .0060 * min(1, math.hypot(dy, dz) / .03); z = min(z, float(skin.top_z(x, HINGE.y + y)) - m - HINGE.z)
            out.append((HINGE.y + y * ca_ + z * sa_, HINGE.z - y * sa_ + z * ca_))
        return out
    def cheek(x, s):
        """One side arm in the plane x = const, from the plate back to the pivot."""
        y0 = LC.y + FY; zl = LC.z - (.085 if s > 0 else .038); zm = LC.z - (.060 if s > 0 else .050); o = round_poly([(y0, zl), (y0 + .030, zm), (HINGE.y - .030, HINGE.z - .020), (HINGE.y + .006, HINGE.z - .017), (HINGE.y + .017, HINGE.z), (HINGE.y + .006, HINGE.z + .015), (y0 + .06, HINGE.z + .050), (y0, LC.z + .062)], [.002, .02, .02, .012, .012, .012, .03, .002])
        win = round_poly([(y0 + .022, LC.z - (.040 if s > 0 else .032)), (HINGE.y - .052, HINGE.z - .008), (HINGE.y - .052, HINGE.z + .014), (y0 + .030, LC.z + .018)], .008)
        return [side(under(o, x), x, .0014, [win, (HINGE.y, HINGE.z, .0036)]), tube(smooth_path([(x, y0 + .001, zl + .002), (x + s * .001, y0 + .030, zm + .0005), (x, HINGE.y - .034, HINGE.z - .0195)], 8), .0022, 'paint_under', 8), box((x + s * .0045, y0 + .0012, LC.z - .012), (.010, .0016, .140), 'paint_under', .0005)]
    # crank and link: the shaft stands behind the hinge; lever pin below it. The middle of the pin's path is seen from the shaft at a right angle to that path, so half a turn moves the frame exactly from stop to stop
    CC = V((0, -.2200, .5800)); h2 = math.radians(UP / 2); R4 = .0550; dh = R4 * cos(h2); rc = R4 * sin(h2); v_ = CC - V((0, HINGE.y, HINGE.z)); nn = math.atan2(v_.z, v_.y) - math.acos(dh / v_.length)
    A0, A1 = (V((0, HINGE.y + R4 * cos(nn + s * h2), HINGE.z + R4 * sin(nn + s * h2))) for s in (1, -1)); P0 = CC - (A0 - CC).normalized() * rc; LK = (A0 - P0).length      # lever pin folded and raised, crank pin with the lid down, link length
    CX = .3870; XI, XO = .4190, .5920                                          # plane of crank and link; inner and outer cheek
    lev = side([(A1.y + .0135 * cos(a), A1.z + .0135 * sin(a)) for a in [nn - h2 - pi / 2 + pi * k / 14 for k in range(15)]] + [(HINGE.y + .011 * cos(a), HINGE.z + .011 * sin(a)) for a in [nn - h2 + pi / 2 + pi * k / 14 for k in range(15)]], XI - .0017, .0020, [(A1.y, A1.z, .004), (HINGE.y, HINGE.z, .0036)])
    tabs = [o for x, s in ((XI, 1), (XO, -1)) for y in (-.414, -.364) for o in (box((x + s * .010, y, lid_z(y, x) - (.0010 if s > 0 else .0034)), (.020, .016, .0016), 'paint_under', .0005), box((x, y, (lid_z(y, x) - (.0014 if s > 0 else .0040) + HINGE.z + .035) / 2), (.0016, .014, max(.004, lid_z(y, x) - (.0014 if s > 0 else .0040) - HINGE.z - .035)), 'paint_under', .0004))]
    hl('li_hl_frame', face, lip, *cheek(XI, 1), *cheek(XO, -1), lev, *tabs, box(((XI + XO) / 2, HINGE.y - .051, HINGE.z + .037), (XO - XI, .018, .0016), 'paint_under', .0006), box(((XI + XO) / 2, HINGE.y - .0595, HINGE.z + .0335), (XO - XI, .0016, .009), 'paint_under', .0005))
    print('lids: hinge', tuple(HINGE), 'crank shaft', [round(q, 4) for q in CC], 'crank pin', [round(q, 4) for q in P0], 'lever pin', [round(q, 4) for q in A0], 'x', CX)
    ball = [(0, .0040), (.001, .0052), (.0065, .0052), (.0085, .0036), (.0095, 0)]; p1 = lambda x: V((x, A1.y, A1.z))
    hl('li_hl_link_pin', cyl(p1(XI - .0008), p1(XI + .004), .0065, 'zinc', 20, bevel=.001), cyl(p1(XI - .002), p1(CX + .003), .0040, 'zinc', 20, bevel=.0008), lathe(ball, p1(CX + .0045), -X, 20, 'zinc'))

    # bezel: black plastic with the round opening and a cheek on both sides under the lid
    TOP, HW, BOT = .136, .1275, R + .0310; flank = lambda v: .1055 + (HW - .1055) * max(0, v / TOP) ** 2.2      # seen from the front: lid width on top, hollow flanks, nearly square belly
    def outer(a):
        ca, sa = cos(a), sin(a); s = 1 if ca >= 0 else -1
        if sa <= 0: r = (abs(ca / (.1055 + (.0090 * sa if ca < 0 else 0))) ** 5.5 + abs(sa / BOT) ** 5.5) ** (-1 / 5.5); return r * ca, r * sa
        v = 0
        for _ in range(40): v = min(.3, flank(v) * sa / max(1e-6, abs(ca)))
        return (TOP * ca / sa, TOP) if v > TOP else (s * flank(v), v)
    a0 = math.atan2(TOP, HW); a1 = -pi / 2 + .52; ang = [a1 + (a0 - a1) * k / 22 for k in range(22)] + [a0 + (pi - 2 * a0) * k / 26 for k in range(26)] + [pi - a0 + (a0 - a1) * k / 22 for k in range(22)] + [pi - a1 + (2 * a1 + pi) * k / 20 for k in range(20)]; r0 = R + .0042
    def rim(a, t):
        ca, sa = cos(a), sin(a); u, v = outer(a); q = V((r0 * ca, 0, r0 * sa)).lerp(V((u, 0, v)), t); up = max(0, q.z) / TOP; low = 1 - min(1, max(0, sa) / .8) ** 2; dish = .0125 * (1 - max(0, 1 - t / .55) ** 2) * low; k = max(0, (t - .62) / .38); roll = (.0165 if abs(ca) > .6 or sa > 0 else .0120) * (1 - math.sqrt(max(0, 1 - k * k))) * low; p = V((q.x, .0130 - .055 * up ** 1.7 * (.35 + .65 * t) - dish + roll + .150 * q.x * up * t, q.z)); b_ = min(1, max(0, (-q.z - .050) / .025)); p.y = max(p.y, .0085 * b_ + p.y * (1 - b_)); zl = lid_z(LC.y + p.y, LC.x + p.x) + .0030 - LC.z; p.z = min(p.z + max(0, zl - p.z) * (t * max(0, up - .70) / .30) ** 2, zl); k_ = up ** 1.5 * t; p.x += k_ * ((xo(LC.y + p.y) + .0040 - LC.x - HW) * max(0, q.x) / HW + (LC.x - HW - xi(LC.y + p.y) + .0040) * min(0, q.x) / HW * 1.0); return LC + p       # below, it stays behind the bonnet's prop rod
    S = [[LC + V((rr * cos(a), d_, rr * sin(a))) for a in ang] for rr, d_ in ((r0, .040), (r0, .0165), (r0 + .0012, .0145))] + [[rim(a, t_) for a in ang] for t_ in (.06, .16, .28, .42, .56, .68, .78, .86, .92, .965, .99, 1)]
    S += [[p + V((0, .0025, 0)) for p in S[-1]], [p + V((-.002 * cos(a), .026 if sin(a) < -.5 else .003, -.002 * min(0, sin(a)))) for p, a in zip(S[-1], ang)]]
    shell_ = loft(S, 'black_plastic', cap=False); mod(shell_, 'SOLIDIFY', thickness=.0018, offset=1); bz = [shell_]; yr = -.298
    def wing(q):
        """Keeps a point of the outer cheek inside the inner wing once the lamp is down (limits from the shell's list of clear surfaces)."""
        dy, dz = q.y - HINGE.y, q.z - HINGE.z; y, z = HINGE.y + dy * ca_ - dz * sa_, HINGE.z + dy * sa_ + dz * ca_; zs_ = (.55, .60, .65, .70, .75); f = max(0, min(1, (y + .44) / .20)); w = float(np.interp(z, zs_, (.611, .619, .627, .640, .655))) * (1 - f) + float(np.interp(z, zs_, (.553, .574, .604, .629, .660))) * f
        q.x = min(q.x, w - .004) if y > -.40 else q.x; q.x = min(q.x, .6195 + max(0, -.316 - q.y) * 1.2); return q      # second limit: the raised rear corner beside the inner wing
    for s in (-1, 1):                                                          # cheeks: they start on the rim of the front
        fr = [rim(a if s > 0 else pi - a, 1) for a in [a0 + (a1 - a0) * k / 16 for k in range(17)]]; g = []
        for i in range(15):
            t_ = i / 14; row = []
            for k, p in enumerate(fr):
                f = k / 16; e = V(((xo(yr) if s > 0 else xi(yr)) - s * .006 * f, yr, lid_z(yr, xo(yr) if s > 0 else xi(yr)) - .0015 * f - .012 * f)); q = p.lerp(e, t_); q.z += .012 * sin(pi * t_) * f; q.x = p.x + (e.x - p.x) * (1 - (1 - t_) ** 1.8)
                if k == 0: q.z = lid_z(q.y, q.x) + .0030 - .0030 * max(0, t_ - .5) / .5
                row.append(wing(q) if s > 0 else q)
            g.append(row)
        bz += [sheet(g, .0020, 'black_plastic', subdiv=1), tube([q[-1] for q in g], .0017, 'black_plastic', 8), tube([q[0] for q in g], .0014, 'black_plastic', 8)]
    bx = lambda s, y: (xo(y) if s > 0 else xi(y)) - s * .0035
    bs = [(s, y, lid_z(y, bx(s, y)) - d) for s in (-1, 1) for y, d in ((-.4240, .032), (-.3640, .026))]
    hl('li_hl_bezel', *bz, *[lathe([(-.0050, .0030), (-.0050, .0085), (.0012, .0085), (.0020, .0078), (.0020, .0050), (-.0025, .0050), (-.0025, .0030)], V((bx(s, y), y, z)), X * s, 24, 'black_plastic', closed=True) for s, y, z in bs])
    hl('li_hl_bezel_screws', *[screw(V((bx(s, y) - s * .0018, y, z)), X * s, .0045, .013, 'black_paint', .95) for s, y, z in bs], *[box(V((bx(s, y) - s * .0085, y, z)), (.0060, .0130, .0130), 'steel_dark', .0008) for s, y, z in bs])
    st = V((LC.x - .068, LC.y + FY, LC.z - .083)); hl('li_hl_stop', lathe([(.001, 0), (.001, .0060), (.005, .0075), (.011, .0062), (.014, .003), (.0145, 0)], st, Y, 20, 'rubber'), cyl(st - Y * .004, st + Y * .002, .0035, 'rubber', 14))

    # fixed bracket: bolted to the body, carries both pivots and the motor
    BX = .4190; Mb = [V((0, CC.y + a, CC.z + b)) for a, b in ((-.038, .026), (.040, .022), (.004, -.046))]     # plane of the motor plate; motor bolts
    mo = round_poly([(-.2780, .6910), (-.2530, .6910), (-.2220, .6500), (-.2180, .6180), (-.1720, .6090), (-.1710, .5850), (-.1800, .5450), (-.1860, .5210), (-.2500, .5210), (-.2500, .5600), (-.2555, .5920), (-.2670, .6060), (-.2720, .6300)], [.003, .003, .015, .006, .008, .012, .012, .008, .008, .02, .012, .008, .012])
    ear_ = [(-.012, -.010), (-.009, .002), (0, .0044), (.009, .002), (.012, -.012), (.022, -.030), (.032, -.037), (.045, -.034), (.060, -.0245), (.0765, -.0230), (.0765, -.0265), (.0530, -.0400), (.034, -.050), (.018, -.044), (0, -.028)]      # dips under the rear edge of the raised lid
    pe_ = lambda x: side(round_poly([(HINGE.y + a, HINGE.z + b) for a, b in ear_], .004), x, .0020, [(HINGE.y, HINGE.z, .0033)]); ZR = .6913; x0_, x1_ = XI - .0055, XO + .0075
    rail = [box(((x0_ + x1_) / 2, -.2655, ZR), (x1_ - x0_, .0250, .0020), 'paint_under', .0007), box(((x0_ + x1_) / 2, -.2770, ZR - .0060), (x1_ - x0_, .0020, .0130), 'paint_under', .0007)]
    foot = [plate(round_poly([(-.2480, 0), (-.1880, 0), (-.1940, .026), (-.2420, .026)], .006), .0020, (BX + .0008, 0, .5218), (0, 1, 0), (-1, 0, 0), holes=[(y, .015, .0045) for y in (-.2360, -.2000)], material='paint_under', bevel=.0006), box((XO + .0165, -.2500, ZR), (.021, .0300, .0020), 'paint_under', .0007)]
    lr('li_hl_bracket', side(mo, BX, .0020, [(CC.y, CC.z, .0205), *[(m.y, m.z, .0038) for m in Mb]]), pe_(XI - .0045), pe_(XO + .0065), *rail, *foot, tube([(BX + .0004, CC.y + a, CC.z + b) for a, b in circle(.023)], .0016, 'paint_under', 8, closed=True))
    lr('li_hl_bracket_bolts', *[bolt((BX - .0142, y, .5228), (0, 0, 1), .006, .012) for y in (-.2360, -.2000)], bolt((XO + .0170, -.2470, ZR + .0010), (0, 0, 1), .006, .012))
    hy = lambda x: V((x, HINGE.y, HINGE.z)); piv = lambda x, s: [bolt(hy(x + s * .0012), X * s, .006, .018, 'zinc_yellow'), ring(hy(x - s * .0036), X, .0060, .0031, .0046, 'white_plastic', 28, .0004), nut(hy(x - s * .0090), -X * s, .006)]
    lr('li_hl_pivots', *piv(XI - .0045, -1), *piv(XO + .0065, 1))

    # motor: drawn with the gearbox on the inner side of its plate and the crank outside, then turned over in the plane of the gearbox face: gearbox outside, over the front rail; crank inside
    def ml(pid, *objs, smooth=35): o = join(list(objs)); apply(o); o.data.transform(Matrix.Translation((2 * GX, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0))); o.data.flip_normals(); lr(pid, o, smooth=smooth)
    GX = BX + .0010; WX = GX - .0165; MY = .0280; ay = CC.y + MY; z0, z1 = CC.z + .033, CC.z + .0945          # face of the gearbox, middle plane of the wheel, armature axis, ends of the can
    bow = lambda r, n=48: [(CC.y + r * cos(t), CC.z + r * sin(t)) for t in [TAU * k / n for k in range(n)]]; ys = lambda x, pts: [V((x, a, b)) for a, b in pts]; zs = lambda z, pts, k=1: [V((WX + a * k, ay + b * k, z)) for a, b in pts]; wa = lambda a, b, z: V((WX + a, ay + b, z))
    case = [loft([ys(GX, bow(.0360)), ys(GX - .004, bow(.0380)), ys(GX - .0250, bow(.0390)), ys(GX - .0250, bow(.0355)), ys(GX - .0045, bow(.0345)), ys(GX - .0045, bow(.0075)), ys(GX, bow(.0085))], 'cast_alu', closed=True, cap=False)]
    neck = round_poly([(-.0135, -.0100), (.0135, -.0100), (.0135, .014), (-.0135, .014)], .006); fl = round_poly([(-.021, -.022), (.021, -.022), (.021, .024), (-.021, .024)], .010)
    case += [loft([zs(z, neck) for z in (CC.z - .033, CC.z - .030, CC.z + .026)], 'cast_alu'), loft([zs(CC.z + .022, fl, .62), zs(CC.z + .029, fl), zs(z0, fl)], 'cast_alu')]
    case += [cyl((GX - .024, m.y, m.z), (GX, m.y, m.z), .0072, 'cast_alu', 22, bevel=.0012) for m in Mb] + [box((GX - .0140, (m.y + CC.y) / 2, (m.z + CC.z) / 2), (.018, .006, (V((0, m.y - CC.y, m.z - CC.z))).length * .9), 'cast_alu', .002, rot=Matrix.Rotation(-math.atan2(m.y - CC.y, m.z - CC.z), 3, 'X')) for m in Mb]
    case += [cyl((GX - .0005, CC.y, CC.z), (GX + .0100, CC.y, CC.z), .0115, 'cast_alu', 32, bevel=.0012)] + [box((GX - .013, CC.y + .0385 * cos(a), CC.z + .0385 * sin(a)), (.020, .005, .0035), 'cast_alu', .001, rot=Matrix.Rotation(a, 3, 'X')) for a in (-2.6, -2.2, -.5, .1, .6)]
    ml('li_hl_gearcase', cut(join(case), [cyl((GX - .0260, CC.y, CC.z), (GX - .0046, CC.y, CC.z), .0342, 'cast_alu', 48), cyl((GX - .01, CC.y, CC.z), (GX + .02, CC.y, CC.z), .0052, 'cast_alu', 24)]))
    hx = round_poly([(-.0205, -.0100), (-.0110, -.0215), (.0110, -.0215), (.0205, -.0100), (.0205, .0100), (.0110, .0215), (-.0110, .0215), (-.0205, .0100)], .006)
    ml('li_hl_motor_can', loft([zs(z, hx, k) for k, z in ((1, z0), (1, z1 - .004), (.95, z1), (.55, z1 + .0015), (.52, z1 + .009), (.24, z1 + .010), (.24, z1 + .008), (.44, z1 + .0075), (.47, z1 + .0002), (.90, z1 - .0016), (.93, z1 - .005), (.93, z0))], 'black_paint', closed=True, cap=False), loft([zs(z, hx, k) for k, z in ((1, z0), (1.04, z0), (1.04, z0 + .0018), (1, z0 + .0022))], 'black_paint', cap=False, closed=True), *[bolt(wa(a, b, z0 + .0018), (0, 0, 1), .0040, .010, 'zinc', False) for a, b in ((.0165, -.0205), (-.0165, .0205))])
    def shell(a0, a1, r0, r1, za, zb, material, n=14):
        pts = [(r * cos(t), r * sin(t)) for r, ts in ((r1, range(n + 1)), (r0, range(n, -1, -1))) for t in [a0 + (a1 - a0) * k / n for k in ts]]; return bevel(loft([zs(z, pts) for z in (za, zb)], material), .0004, 1)
    ml('li_hl_motor_magnets', *[shell(a - .95, a + .95, .0142, .0184, z0 + .016, z1 - .010, 'steel_dark') for a in (0, pi)])
    arm = [cyl(wa(0, 0, CC.z - .028), wa(0, 0, z1 + .026), .0025, 'steel_polished', 20, bevel=.0005), cyl(wa(0, 0, z0 + .022), wa(0, 0, z1 - .016), .0048, 'steel_dark', 20), cyl(wa(0, 0, CC.z - .018), wa(0, 0, CC.z + .018), .0036, 'steel', 20)]
    q = [(.0040, -.0016), (.0095, -.0016), (.0100, -.0060), (.0122, -.0066), (.0132, 0), (.0122, .0066), (.0100, .0060), (.0095, .0016), (.0040, .0016)]
    for k in range(5):
        t = TAU * k / 5; arm.append(loft([zs(z, [(a * cos(t) - b * sin(t), a * sin(t) + b * cos(t)) for a, b in q]) for z in (z0 + .022, z1 - .016)], 'steel_dark')); tg, rd = V((-sin(t), cos(t), 0)), V((cos(t), sin(t), 0))
        arm.append(tube([wa(0, 0, z) + rd * (.0052 + i * .00045) + tg * s * (.0026 + .0004 * (i % 2)) for i in range(9) for s, z in ((-1, z0 + .021), (-1, z1 - .015), (1, z1 - .015), (1, z0 + .021))], .00035, 'copper', 6))
    arm += [shell(TAU * k / 5 + .06, TAU * (k + 1) / 5 - .06, .0024, .0066, z0 + .003, z0 + .0145, 'copper', 5) for k in range(5)] + [tube([wa(.0042 * cos(TAU * k / 14), .0042 * sin(TAU * k / 14), CC.z - .017 + .034 * k / 126) for k in range(127)], .0010, 'steel', 6)]
    ml('li_hl_armature', *arm)
    zb = z0 + .0088; ml('li_hl_brushes', *[o for s in (-1, 1) for o in (box(wa(s * .0112, 0, zb), (.0088, .0046, .0060), 'steel_dark', .0004), box(wa(s * .0132, 0, zb), (.0058, .0070, .0084), 'brass', .0006), spring(wa(s * .0156, 0, zb), wa(s * .0186, 0, zb), .0018, .0005, 3, ends=0))], ring(wa(0, 0, z0 + .0030), Z, .0188, .0095, .0020, 'black_plastic', 32, .0004))
    cx = lambda x: V((x, CC.y, CC.z))
    ml('li_hl_wheel', gear(cx(WX), X, 38, abs(MY) - .0046, .0100, .0050, 8, 'white_plastic', seg=3, web=(.0100, .0220, .0025)), cyl(cx(WX - .0060), cx(GX + .0185), .0050, 'steel_polished', 24, bevel=.0008), ring(cx(WX - .0056), X, .0098, .0048, .0014, 'white_plastic', 28, .0003), lathe([(0, .0125), (.0006, .0125), (.0006, .0195), (0, .0195)], cx(WX - .0050), -X, 48, 'copper', closed=True))
    # cover on the inner side: contact board with the cam switches and diodes, and the relay
    VX = GX - .0252; lob = round_poly([(-.005, -.040), (.045, -.034), (.050, .012), (.020, .036), (-.010, .030)], .010); lb = lambda k: [(CC.y + .020 + (a - .020) * k, CC.z + b * k) for a, b in lob]
    ml('li_hl_gear_cover', loft([ys(VX - .0056, bow(.0300)), ys(VX - .0020, bow(.0360)), ys(VX, bow(.0370)), ys(VX, bow(.0395)), ys(VX - .0020, bow(.0395)), ys(VX - .0032, bow(.0380)), ys(VX - .0060, bow(.0330)), ys(VX - .0068, bow(.0310))], 'black_plastic'), loft([ys(VX - .0158, lb(.90)), ys(VX - .002, lb(.94)), ys(VX - .002, lb(1)), ys(VX - .0150, lb(1)), ys(VX - .0175, lb(.93))], 'black_plastic'), *[bolt((VX - .0020, CC.y + .0370 * cos(a), CC.z + .0370 * sin(a)), -X, .0032, .008, 'zinc', False) for a in (.9, 2.4, 3.9, 5.6)])
    arc = lambda r0, r1, a0, a1: plate([(CC.y + r * cos(t), CC.z + r * sin(t)) for r, ts in ((r1, range(19)), (r0, range(18, -1, -1))) for t in [a0 + (a1 - a0) * k / 18 for k in ts]], .0003, (VX + .0023, 0, 0), (0, 1, 0), (0, 0, 1), material='brass', bevel=.00005); pt = lambda x, r, a: V((VX + x, CC.y + r * cos(a), CC.z + r * sin(a)))
    pcb = [side(bow(.0330), VX + .0015, .0012, [(CC.y, CC.z, .0065)])]; pcb[0].data.materials.clear(); pcb[0].data.materials.append(mat('pcb')); pcb += [arc(.0135, .0155, .2, 3.0), arc(.0135, .0155, 3.4, 6.1), arc(.0175, .0190, 0, 6.2)]
    pcb += [tube([pt(.0024, r, a), pt(.0030, r + .003, a), pt(.0024, .026, a)], .0006, 'copper', 8) for r, a in ((.0145, 1.0), (.0145, 4.6), (.0182, 2.6))]
    pcb += [o for y, z in ((.016, .019), (-.018, -.020)) for o in (cyl((VX + .0040, CC.y + y - .003, CC.z + z), (VX + .0040, CC.y + y + .003, CC.z + z), .0014, 'black_plastic', 12, bevel=.0003), tube([(VX + a, CC.y + y + b, CC.z + z) for a, b in ((.002, -.006), (.004, -.005), (.004, .005), (.002, .006))], .0003, 'zinc', 6))]
    ml('li_hl_cam_switch', *pcb)
    rl = lambda a, b, c_: V((VX - .0080 + a, CC.y + .026 + b, CC.z + c_))
    ml('li_hl_motor_relay', box(rl(0, 0, -.010), (.0105, .0190, .0230), 'black_plastic_gloss', .0010), cyl(rl(0, 0, .0015), rl(0, 0, .0095), .0052, 'copper', 24), ring(rl(0, 0, .0100), Z, .0064, .0020, .0008, 'white_plastic', 24, .0002), cyl(rl(0, 0, .001), rl(0, 0, .0125), .0018, 'steel', 12), box(rl(0, 0, .0130), (.0060, .0150, .0009), 'steel', .0002), *[box(rl(.0063, a, -.010 + b), (.0040, .0008, .0030), 'brass', .0002) for a in (-.006, .006) for b in (-.007, .007)])
    # crank with its ball pin, link, hand knob under a rubber cap, bolts, plug
    KX = GX + .0115; CM = 2 * GX - CX; tw = Matrix.Translation((0, CC.y, CC.z)) @ Matrix.Rotation(math.atan2(P0.z - CC.z, P0.y - CC.y) + pi / 2, 4, 'X') @ Matrix.Translation((0, -CC.y, -CC.z)); ao = [(CC.y + .0095 * cos(t), CC.z + .0095 * sin(t)) for t in [pi * k / 14 for k in range(15)]] + [(CC.y + .0070 * cos(t), CC.z - rc + .0070 * sin(t)) for t in [pi + pi * k / 14 for k in range(15)]]; pp = lambda x: V((x, P0.y, P0.z))
    ml('li_hl_crank', bevel(loft([[tw @ p for p in ys(KX + d, ao)] for d in (0, .0060)], 'zinc_yellow'), .0010, 2), nut(cx(KX + .0058), X, .008, 'zinc'), cyl(pp(KX - .001), pp(CM + .0030), .0040, 'steel', 20), cyl(pp(KX - .002), pp(KX + .001), .0055, 'steel', 20, bevel=.0008), lathe(ball, pp(CM - .0045), X, 20, 'steel'))
    la, lb_ = V((CX, P0.y, P0.z)), V((CX, A0.y, A0.z)); lu = (lb_ - la).normalized(); ln = X.cross(lu); bar = [la + ln * a + lu * b for a, b in [(.0062, .010), (.0050, .022), (.0050, LK - .022), (.0062, LK - .010), (-.0062, LK - .010), (-.0050, LK - .022), (-.0050, .022), (-.0062, .010)]]
    eye = lambda c_: [ring(c_, X, .0110, .0068, .0062, 'spring_paint', 32, .0010), lathe([(-.0050, .0050), (-.0050, .0078), (-.0040, .0086), (-.0034, .0070), (.0034, .0070), (.0040, .0086), (.0060, .0078), (.0062, .0050)], c_, X, 28, 'white_plastic', closed=True)]
    lr('li_hl_link', bevel(loft([[p + X * s for p in bar] for s in (-.0022, .0022)], 'spring_paint'), .0009, 2), *eye(la), *eye(lb_), *[tube([la + lu * .024 + X * s, lb_ - lu * .024 + X * s], .0012, 'spring_paint', 8) for s in (-.0022, .0022)])
    kz = z1 + .010; rib = lambda r, d, z: [wa((r + d * (k % 2)) * cos(TAU * k / 36), (r + d * (k % 2)) * sin(TAU * k / 36), z) for k in range(36)]
    ml('li_hl_knob', loft([rib(.0068, 0, kz + .0008), rib(.0078, .0008, kz + .0020), rib(.0078, .0008, kz + .0165), rib(.0068, .0004, kz + .0180), rib(.0030, 0, kz + .0184)], 'black_plastic'))
    ml('li_hl_boot', lathe([(-.0065, .0116), (-.0065, .0146), (-.0040, .0152), (.0015, .0150), (.0030, .0128), (.0205, .0118), (.0225, .0104), (.0232, .0060), (.0232, 0), (.0216, 0), (.0214, .0092), (.0200, .0104), (.0030, .0112), (.0005, .0116)], (WX, ay, kz), Z, 40, 'rubber'))
    ml('li_hl_motor_bolts', *[bolt((GX + .0022, m.y, m.z), X, .006, .020) for m in Mb])
    pz = V((VX - .010, CC.y - .002, CC.z + .028)); pe = V((.3930, -.2400, .6400)); path = smooth_path([pz, pz + V((0, -.003, .014)), pe], 8)
    ml('li_hl_motor_plug', tube(path, .0042, 'black_plastic', 14), *[tube([path[0] + V((q_, r, -.012)), path[0] + V((q_ * .6, r * .6, 0))], .0010, 'wire_' + w, 8) for q_, r, w in ((-.002, .002, 'BR'), (.002, .002, 'R/Y'), (-.002, -.002, 'R/G'), (.002, -.002, 'B'), (0, 0, 'G/L'))], *connector(pe, (0, -.15, 1), .021, .0135, .026, [(x, z) for x in (-.25, 0, .25) for z in (-.2, .2)]))
    # stone deflectors: black strips under the front and rear edge of the lid opening
    strip = lambda pts, d, h: sheet([[V(p) + V(o) for p in pts] for o in ((0, 0, 0), (0, d * .4, -h * .3), (0, d * .5, -h))], .0018, 'black_plastic', subdiv=1); EX = [.385 + .245 * k / 8 for k in range(9)]
    for n, y, z, d, h, xs in (('front', -.5640, .6420, .012, .018, (.43, .58)), ('rear', -.2560, .7380, -.010, .016, (.42, .51, .60))):
        zd = lambda x: min(z - .05 * (x - .5) ** 2, float(skin.top_z(x, y)) - .022)
        lr('li_hl_deflector_' + n, strip([(x, y, zd(x)) for x in EX], d, h), *[plate(round_poly([(-.009, -.006), (.009, -.006), (.006, .010), (-.006, .010)], .003), .0018, (x, y + .001, zd(x) - .002), (1, 0, 0), (0, .3, 1), holes=[(0, .003, .0026)], material='black_plastic', bevel=.0004) for x in xs])
if do('hl'): headlights()

# ================================================================== rear lamps
def ellipse(a, b, c=(0, 0), n=48, e=2.0): return [(c[0] + a * math.copysign(abs(cos(t)) ** (2 / e), cos(t)), c[1] + b * math.copysign(abs(sin(t)) ** (2 / e), sin(t))) for t in [TAU * k / n for k in range(n)]]
def morph(S, a, b, da, db, material, wall=.0015, steps=6, hole=True):
    """Bowl from outline a at depth da to outline b at depth db (same number of points)."""
    f = lambda t, k: [S(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, -(da + (db - da) * sin(t * pi / 2) ** 1.3) - k) for p, q in zip(a, b)]
    return loft([f(i / steps, 0) for i in range(steps + 1)] + [f(i / steps, wall) for i in range(steps, -1, -1)], material, cap=False, closed=True)
def out_of(S, u, v, d): o = S(u, v, -d); return o, (S(u, v, -d + .01) - o).normalized()

_t = lambda n, c, **k: {f'{n}_{i}': (h, 0, .42, k) for i, h in enumerate(c)}
MATS.update({**_t('lens_amber_reflex', ('ff9a16', 'f58a12', 'e27b10', 'cb6b0f', 'b05b0f', '914b10', '713a10', '542b10')), **_t('lens_red_reflex', ('f0261d', 'd91d18', 'bd1716', 'a01314', '841113', '690f12', '510d11', '3f0b10')),
             'reflector_g6': ('f2f3f4', 1, .06, {}), 'glass_lamp': ('ffffff', 0, .02, {'alpha': .15}), 'smoke_tile': ('3a0a10', 0, .75, {}), 'smoke_groove': ('26070b', 0, .75, {}), 'lens_frost': ('c6cacd', 0, .4, {'alpha': .75}), 'lens_frost_reflex_1': ('e2e6e8', 0, .4, {'alpha': .94}), 'lens_frost_reflex_3': ('c2c8cb', 0, .4, {'alpha': .94}), 'lens_frost_reflex_4': ('8d9599', 0, .4, {'alpha': .95}),
             **{f'lens_flute{n}_g{i}': (h, 0, g, {'alpha': a}) for n, h, g, a in (('', 'eef2f3', .25, .62), ('_dark', '5d666b', .25, .5), ('_amber', 'f08214', .25, .72), ('_clear', 'f4f6f6', .06, .3)) for i in range(8)},                # _g0 to _g7: how much light of the bulb reaches it
             'lens_red_reflex': ('e8241c', 0, .16, {}), 'lens_red_ring_reflex': ('b01512', 0, .16, {}), 'lens_amber_reflex': ('e07a12', 0, .16, {}), 'glass_smoke': ('16070a', 0, .02, {'alpha': .14})})       # prisms scatter the light: seen from outside they are a satin layer, brightest before the middle of a bowl, near black over the housing
def within(P, poly):
    P = np.atleast_2d(P); q = np.array(poly)[:, :2]; r = np.roll(q, 1, 0); x, y = P[:, :1], P[:, 1:2]; c = ((q[:, 1] > y) != (r[:, 1] > y)) & (x < (r[:, 0] - q[:, 0]) * (y - q[:, 1]) / (r[:, 1] - q[:, 1] + 1e-15) + q[:, 0]); return c.sum(1) % 2 == 1
def away(P, poly):
    P = np.atleast_2d(P); q = np.array(poly)[:, :2]; d = np.roll(q, -1, 0) - q; w = P[:, None] - q[None]; t = np.clip((w * d).sum(2) / np.maximum((d * d).sum(1), 1e-14), 0, 1); return np.sqrt(((w - t[..., None] * d) ** 2).sum(2)).min(1)
def weld(o):
    """Joins the pieces of one closed body at their common edges and turns all faces outwards."""
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def mosaic(outline, loops, points, tone, place):
    """Inside of a moulded lens: `points` [(u, v, height)] between the closed lines `loops`, every triangle with the material tone(u, v). place(u, v, height)."""
    P = [tuple(p) for p in outline]; E = []; H = [0.] * len(P); F = [list(range(len(P)))]
    for l in loops: n = len(P); P += [tuple(p) for p in l]; H += [0.] * len(l); E += [(n + i, n + (i + 1) % len(l)) for i in range(len(l))]
    q = np.array([p[:2] for p in points]); ok = within(q, outline)
    for l in [outline] + loops: ok &= away(q, l) > .0007
    for p, k in zip(points, ok):
        if k: P.append(tuple(p[:2])); H.append(p[2])
    co, _, fs, org, *_ = delaunay_2d_cdt([V2(p) for p in P], E, F, 0, 1e-7); c = np.array([[(co[f[0]][i] + co[f[1]][i] + co[f[2]][i]) / 3 for i in (0, 1)] for f in fs]); keep = within(c, outline); fs = [tuple(f) for f, k in zip(fs, keep) if k]; c = c[keep]; h = [max([H[i] for i in o] or [0.]) for o in org]
    names = [tone(*p) for p in c]; ms = sorted(set(names)); o = new('back', [place(p[0], p[1], k) for p, k in zip(co, h)], fs)
    for m in ms: o.data.materials.append(mat(m))
    assert len(o.data.polygons) == len(names)
    for p, n in zip(o.data.polygons, names): p.material_index = ms.index(n)
    return o
def cells(box, pu, pv, h, turn=0, mid=(0, 0)):
    """Corners and raised middles of small pillow-shaped prisms."""
    c, s = cos(turn), sin(turn); R = max(map(abs, box)) * (1.5 if turn else 1); nu, nv = int(R / pu) + 1, int((R if turn else max(abs(box[2]), abs(box[3]))) / pv) + 1; o = []
    for i in range(-nu, nu + 1):
        for j in range(-nv, nv + 1):
            for d, e in ((0, 0), (.5, h)): x, y = (i + d) * pu, (j + d) * pv; o.append((mid[0] + x * c - y * s, mid[1] + x * s + y * c, e))
    return o
def tiles(box, pu, pv, g, h, mid=(0, 0)):
    """Corners of small square prisms with a groove 2g wide between them."""
    nu, nv = int((box[1] - box[0]) / 2 / pu) + 2, int((box[3] - box[2]) / 2 / pv) + 2; return [(mid[0] + (i + d) * pu, mid[1] + (j + e) * pv, h) for i in range(-nu, nu) for j in range(-nv, nv) for d in (g / pu, 1 - g / pu) for e in (g / pv, 1 - g / pv)]
def slab(S, outline, holes, d0, d1, material, rim=.006, grid_=.02):
    """Closed plate that follows the skin, from depth d0 to d1, with holes."""
    ol = resample(outline, rim); hs = [resample(h, rim) for h in holes]; xs, ys = [p[0] for p in ol], [p[1] for p in ol]; c, f = field(ol, grid(min(xs), max(xs), grid_), grid(min(ys), max(ys), grid_), hs, .003, rim=1.)
    return weld(join([new('s', [S(u, v, -d) for u, v in c], f, material) for d in (d0, d1)] + [loft([[S(u, v, -d) for u, v in e] for d in (d0, d1)], material, cap=False) for e in [ol] + hs]))
def print_(s, p, n, right, size, material):
    """A few letters standing out of a lens by a hair."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = .00012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 1; t = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(t); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    r = (V(right) - n * n.dot(V(right))).normalized(); M = Matrix((r, n.cross(r), n)).transposed().to_4x4(); M.translation = p; me.transform(M); me.materials.clear(); me.materials.append(mat(material)); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); return weld(o)
class Tail(Skin):
    """The tail panel's skin with v = plain height over the lamp's middle, so that sizes read from straight views hold."""
    def __init__(q, loop, ry=None):
        ry = ry or (skin.rear_y if skin.NB_CAR else skin.lens_y)         # until 1997 the lens has a face of its own that bulges everywhere
        lo, hi = loop.min(0), loop.max(0); zc = q.z = (lo[2] + hi[2]) / 2; q.out = 1; X_ = np.linspace(lo[0] - .03, hi[0] + .03, 240); Y_ = ry(X_, np.full(240, zc)); A = np.r_[0, np.cumsum(np.hypot(np.diff(X_), np.diff(Y_)))]; a, b = np.interp([lo[0], hi[0]], X_, A); q.L = b - a; mid = (a + b) / 2
        q.us = np.linspace(-q.L / 2 - .025, q.L / 2 + .025, 120); q.vs = np.linspace(-.105, .105, 48); x = np.interp(q.us + mid, A, X_); xx, zz = np.meshgrid(x, zc + q.vs, indexing='ij'); G = np.stack([xx, ry(xx.ravel(), zz.ravel()).reshape(xx.shape), zz], -1); q.G = G; q.N = skin.normal_at(G.reshape(-1, 3)).reshape(G.shape)
        if ry is not skin.rear_y: e = .0005; q.N = np.stack([-(ry(xx + e, zz) - ry(xx - e, zz)) / 2 / e, xx * 0 + 1, -(ry(xx, zz + e) - ry(xx, zz - e)) / 2 / e], -1); q.N /= np.linalg.norm(q.N, axis=-1, keepdims=True)
        c = np.stack([np.interp(loop[:, 0], X_, A) - mid, loop[:, 2] - zc], -1)[:-1]; c = c if (c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]).sum() > 0 else c[::-1]; c = np.roll(c, -int(c[:, 0].argmax()), 0); c = np.r_[c, c[:1]]; S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; t = np.linspace(0, S_[-1], 97)[:-1]; q.loop = list(zip(np.interp(t, S_, c[:, 0]).tolist(), np.interp(t, S_, c[:, 1]).tolist()))
BACK = ((0, 0, 2.9177), (0, 1, -.0097), (0, 2, .0466), (0, 3, -.0243), (0, 4, .0150), (1, 0, -.1017), (1, 1, -.0397), (1, 2, .0207), (1, 3, .0297), (1, 4, -.0223), (2, 0, .0588), (2, 1, -.0529), (2, 2, -.1132), (2, 3, .0276), (2, 4, -.0223), (3, 0, .0518), (3, 1, .0046), (3, 2, -.0601), (3, 3, -.0169), (4, 0, -.0158), (4, 1, .0092), (4, 2, .0293), (5, 0, -.0603), (5, 1, .0014), (6, 0, -.0495))
def back_y(x, z):
    """The back of the tail lamp does not follow the bulge of the lens: box, foam seal and bulb carrier lie along the tail panel. This face lies 43 mm rearward of that seal."""
    a, b = (np.asarray(x, float) - .51) / .2, (np.asarray(z, float) - .662) / .1; return sum(c * a ** i * b ** j for i, j, c in BACK)
BACK_LOOP = np.array([(.3349, .6678), (.3404, .6855), (.3494, .7018), (.3613, .7160), (.3760, .7273), (.3929, .7349), (.4110, .7391), (.4295, .7409), (.4481, .7414), (.4667, .7419), (.4853, .7428), (.5039, .7438), (.5225, .7448), (.5410, .7453), (.5596, .7451), (.5782, .7440), (.5967, .7418), (.6150, .7384), (.6329, .7336), (.6503, .7269), (.6664, .7176), (.6794, .7045), (.6874, .6878), (.6910, .6696), (.6914, .6511), (.6883, .6328), (.6801, .6162), (.6670, .6032), (.6508, .5941), (.6332, .5879), (.6151, .5841), (.5966, .5820), (.5780, .5809), (.5594, .5806), (.5408, .5805), (.5222, .5802), (.5036, .5797), (.4850, .5792), (.4664, .5789), (.4478, .5789), (.4292, .5796), (.4107, .5811), (.3924, .5845), (.3751, .5912), (.3596, .6014), (.3469, .6149), (.3381, .6312), (.3340, .6493), (.3349, .6678)])
def bowl2(A, B, da, db, a, b, material, wall=.0015, steps=8):
    """Bowl from outline a at depth da of the face A to outline b at depth db of the face B (same number of points)."""
    P, Q = [A(u, v, -da) for u, v in a], [B(u, v, -db) for u, v in b]; m = lambda L_: sum(L_, V((0, 0, 0))) / len(L_); mp, mq = m(P), m(Q); ax = (mq - mp).normalized()
    f = lambda t, k: [p + (mp + (q - mq) - p) * t + (mq - mp) * sin(t * pi / 2) ** 1.3 + ax * k for p, q in zip(P, Q)]
    return loft([f(i / steps, 0) for i in range(steps + 1)] + [f(i / steps, wall) for i in range(steps, -1, -1)], material, cap=False, closed=True)
def rear_lamps():
    S = Tail(skin.CURVES['tail']); L = S.L; at = lambda s: -L / 2 + s * L / .39      # u of a point s metres from the inner end on a lamp 0.39 long
    U = lambda s: -L / 2 + s; op = S.loop; n_ = len(op); nrm = [(V2(op[(i + 1) % n_]) - V2(op[i - 1])).normalized() for i in range(n_)]; up_ = [max(0, -t.x) for t in nrm]                         # 1 on the upper side
    out = [(p[0] - t.y * d, p[1] + t.x * d) for p, t, k in zip(op, nrm, up_) for d in (.0048 + .0026 * k ** 1.5,)]
    H = max(p[1] for p in out) - min(p[1] for p in out); face = .0008                                    # the lens lies as good as flush with the panels
    cr, ct, cs = (U(.0755), .0015), (U(.2925), -.0020), (U(.1715), .0005); amb = ellipse(.0850, .0434, ct, 64, 2.25)          # four straight photos solved on the bulging face: lens within 1 mm
    half = lambda v: .0235 + .0125 * min(1, abs(v) / .054) ** 2.4
    stop = round_poly([(cs[0] + half(v), v) for v in np.linspace(-.053, .054, 13)] + [(cs[0] - half(v), v) for v in np.linspace(.054, -.053, 13)], .004, 2)
    # lens: one closed moulding. Smooth outside; prisms inside in four fields; its rim stands in the groove of the housing
    rim = resample(out, .0052); rings = [(0, -.0030), (.0003, -.0019), (.0010, -.0010), (.0021, -.0002), (.0040, .0004), (.0080, face)]; T0 = .0026; rb = inset(rim, .0021)
    top = [[S(u, v, w) for u, v in inset(rim, d)] for d, w in rings]; last = inset(rim, rings[-1][0]); c, f = field(last, grid(-L / 2, L / 2, .0115), grid(-H / 2, H / 2, .0115), (), .004, rim=1.)
    front = [loft(top, 'glass_smoke', cap=False), new('f', [S(u, v, face) for u, v in c], f, 'glass_smoke'), loft([[S(u, v, -.0030) for u, v in rim], [S(u, v, -.0135) for u, v in rim], [S(u, v, -.0135) for u, v in rb], [S(u, v, face - T0) for u, v in rb]], 'smoke_groove', cap=False)]
    lines = [circle(r, k, cr) for r, k in ((.0303, 60), (.0340, 60), (.0374, 64), (.0530, 84), (.0544, 84))] + [resample(stop, .0052), resample(inset(stop, .0024), .0052)] + [resample(amb, .0052), resample(inset(amb, .0026), .0052)]; PU, PV, GR = .0030, .0032, .00038; ra = lambda p: hypot(p[0] - cr[0], p[1] - cr[1]); bx = (-L / 2, L / 2, -H / 2, H / 2)
    pts = [p for p in tiles(bx, PU, PV, GR, .0005) if ra(p) > .0544]; inner = np.array(lines[-1]); a_in = within(np.array(pts)[:, :2], lines[-2]); a_core = within(np.array(pts)[:, :2], inner); pts = [p for p, i, j in zip(pts, a_in, a_core) if j or not i]
    s_in, s_core = (within(np.array(pts)[:, :2], np.array(lines[k])) for k in (-4, -3)); pts = [p for p, i, j in zip(pts, s_in, s_core) if j or not i]
    pts += [p for p in tiles((-.036, .036, -.036, .036), PU, PV, GR, .0005, cr) if ra(p) < .0303] + [p for p in cells((-.056, .056, -.056, .056), .0026, .0026, .0010, pi / 4, cr) if .0374 < ra(p) < .0530]
    def cell(u, v): i, j = math.floor(u / PU), math.floor(v / PV); a, b = u / PU - i, v / PV - j; return (.125, .625, .875, .375)[i % 2 + 2 * (j % 2)], not (GR / PU < a < 1 - GR / PU and GR / PV < b < 1 - GR / PV), (i + .5) * PU, (j + .5) * PV
    def flank(u, v, pu, pv): return abs(u / pu - math.floor(u / pu) - .5) > abs(v / pv - math.floor(v / pv) - .5)               # the left and right face of a prism
    def shade_(x, k, gr): return '_reflex_%d' % min(7, int(max(0, min(1, x)) * 7 + .35 + .3 * k) + 2 * gr)
    def tone(u, v):
        r = hypot(u - cr[0], v - cr[1])
        if r < .0303: k, gr, *_ = cell(u - cr[0], v - cr[1]); return 'lens_frost_reflex_%d' % (1, 3, 4)[min(2, int(r > .024) + gr)]
        if r < .0340: return 'lens_frost'
        if r < .0374: return 'smoke_groove'
        if r < .0530: return 'lens_red_ring_reflex' if flank(((u - cr[0]) + (v - cr[1])) * .7071, ((v - cr[1]) - (u - cr[0])) * .7071, .0026, .0026) else 'lens_red_reflex'          # corner prisms: they throw the light back
        if r < .0544: return 'smoke_groove'
        s_ = within([(u, v)], np.array(lines[-4]))[0]; t_ = s_ and not within([(u, v)], np.array(lines[-3]))[0]
        a_ = within([(u, v)], lines[-2])[0]; b_ = a_ and within([(u, v)], inner)[0]; k, gr, u, v = cell(u, v)              # every prism has one tone; the oval has a plain edge
        if a_:
            if not b_: return 'lens_amber_reflex_7'
            return 'lens_amber' + shade_((hypot((u - ct[0] + .011) / .084, (v - ct[1] + .005) / .041) - .18) / .95, k, gr)
        if t_: return 'lens_red_reflex_7'
        if s_: return 'lens_red' + shade_((hypot((u - cs[0]) / .030, (v + .018) / (.041 if v > -.018 else .037)) - .25) / .95, k, gr)
        return 'smoke_groove' if gr else 'smoke_tile'
    lens_ = weld(join(front + [mosaic(rb, lines, pts, tone, lambda u, v, h: S(u, v, face - T0 - h))], 'lens'))
    words = [('2Q R-S1 I AR', .154, .0640, 40), ('01 01 00 00', .154, .0585, 38), ('e2', .1552, .0500, 40), ('88102', .1568, .0350, 38), ('88102', .1290, .0655, 38), ('E2', .1290, .0575, 40), ('R-S1', .1030, .0655, 38), ('02', .1030, .0600, 38), ('2Q', .2520, .0160, 38), ('01', .2532, .0105, 38)] + [(w, .2470 - .0170 * i, -.0690, 36) for i, w in enumerate(('DOT', 'SAE', 'AIRST', '87', '4568', 'JAPAN', 'L'))]
    def words_(s):
        o = []
        for w, a, v, z in words:
            a, v = .0755 + (a - .081) * 1.0458, .0015 + v * .925
            q = S(U(a) if w != 'L' or s == 'l' else U(a), v, face + .00006); n = (S(U(a), v, face + .01) - q).normalized()
            if s == 'r': q.x, n.x = -q.x, -n.x
            o.append(print_('R' if w == 'L' and s == 'r' else w, q, n, -X, z * 1e-4, 'lens_red_reflex_5'))
        return o
    right = mirror(lens_, 'lens_r'); part('li_rear_lens_l', lens_, *words_('l'), smooth=24); part('li_rear_lens_r', right, *words_('r'), smooth=24)
    # black ring in the gap, all the way round. Towards the wing it is the rubber strip, flush and with two ribs; the rest is a lip of the housing: along the tail panel, which lies deeper towards the middle of the car, and under the edge of the boot lid, which must open past it
    wing = [u > (U(.1900) if v > 0 else U(.2625)) for u, v in op]; lid = [u < U(.1900) and S(u, v, 0).z > .7300 for u, v in op]; x_ = [S(u, v, 0).x for u, v in op]; ease = lambda q: [sum(q[(i + k) % n_] for k in range(-1, 2)) / 3 for i in range(n_)]
    deep = ease([.0004 if w else .0046 if l else float(np.interp(x, (.360, .437, .516), (.0043, .0034, .0004))) for w, l, x in zip(wing, lid, x_)]); over = ease([.0004 if l else -.0017 for l in lid]); rib = ease([1. if w else .35 for w in wing])
    prof = [(0, .0064, 0), (0, .0008, 0), (.08, .0002, 0), (.30, 0, 0), (.40, .0009, 1), (.50, .0002, 0), (.68, .0005, 0), (.78, .0015, 1), (.86, .0012, 1), (1, .0030, 1), (1, .0064, 1)]
    A_, B_ = [inset(op, o)[i] for i, o in enumerate(over)], [(p[0] + t.y * .0004, p[1] - t.x * .0004) for p, t in zip(out, nrm)]
    edge = lambda ids, base, m: loft([[S(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -(base if d > .006 else max(.0002, d * (r if k else 1) + g * (1 - t)))) for t, d, k in prof] for a, b, g, r in ((A_[i], B_[i], deep[i], rib[i]) for i in ids)], m)
    j = next(i for i in range(n_) if wing[i] and not wing[i - 1]); path = [(j + i) % n_ for i in range(sum(wing))]; rest = [(path[-1] + i) % n_ for i in range(n_ - len(path) + 2)]; lr('li_rear_seal', edge(path, .0064, 'rubber'), smooth=50); lip_ = edge(rest, .0074, 'black_plastic')
    # housing: black moulding with the groove for the lens, a face with three windows, silvered bowls behind them, a box at the back for the bulb carrier and a tube for the reversing lamp
    B = Tail(np.stack([BACK_LOOP[:, 0], back_y(*BACK_LOOP.T), BACK_LOOP[:, 1]], -1), back_y); FR, fop, fout, fcr, I = S, op, out, cr, lambda k: inset(fout, k)          # FR: the face, B: the back
    w_a, w_s, w_r = inset(ellipse(.0850, .0434, ct, 48, 2.25), .0045), None, circle(.0340, 48, cr); front_ = [(FR, o, d) for o, d in ((I(-.0006), .0068), (inset(op, .0014), .0068), (inset(op, .0014), .0086), (I(-.0020), .0092), (I(-.0016), .0165), (I(.0020), .0205))]
    S, op, L = B, B.loop, B.L; n_ = len(op); nb = [(V2(op[(i + 1) % n_]) - V2(op[i - 1])).normalized() for i in range(n_)]; out = [(p[0] - t.y * d, p[1] + t.x * d) for p, t in zip(op, nb) for d in (.0048 + .0026 * max(0, -t.x) ** 1.5,)]; cr = (U(.0810), -.0015)
    bx = [(at(.224) + u, v) for u, v in rrect(.196, .076, .22)]; D = .062; J = lambda k: inset(out, k)
    tub = loft([[F_(u, v, -d) for u, v in o] for F_, o, d in front_ + [(B, J(.0130), .0325), (B, J(.0225), .0410), (B, J(.0225), .0385), (B, J(.0148), .0305), (FR, I(.0050), .0190), (FR, I(.0048), .0088), (FR, I(.0030), .0088), (FR, I(.0030), .0150), (FR, I(-.0006), .0150)]], 'black_plastic', cap=False, closed=True)
    polar = lambda poly, c, n: [(lambda r: (c[0] + r * cos(t), c[1] + r * sin(t)))(min((abs((a[0] - c[0]) * (b[1] - a[1]) - (a[1] - c[1]) * (b[0] - a[0])) / abs(cos(t) * (b[1] - a[1]) - sin(t) * (b[0] - a[0]) or 1e-12) for a, b in zip(poly, poly[1:] + poly[:1]) if (lambda s1, s2: s1 * s2 <= 0)(cos(t) * (a[1] - c[1]) - sin(t) * (a[0] - c[0]), cos(t) * (b[1] - c[1]) - sin(t) * (b[0] - c[0])) and cos(t) * (a[0] + b[0] - 2 * c[0]) + sin(t) * (a[1] + b[1] - 2 * c[1]) > 0), default=.03)) for t in [TAU * k / n for k in range(n)]]
    w_s = polar(stop, cs, 48); plate_ = slab(FR, inset(fout, .0040), [w_a, w_s, w_r], .0088, .0106, 'black_plastic', rim=.02)
    floor_o = resample(inset(out, .021), .012); hb = [(at(.224) + u, v) for u, v in rrect(.188, .068, .22)]; hr = circle(.0200, 32, cr); fl = slab(S, floor_o, [resample(hb, .012), hr], .0373, .0397, 'black_plastic', rim=.012)
    box_ = loft([[S(u, v, -d) for u, v in o] for o, d in ((bx, .0385), (bx, D), (hb, D), (hb, .0385))], 'black_plastic', cap=False, closed=True); tube_ = loft([[S(u, v, -d) for u, v in o] for o, d in ((circle(.0225, 32, cr), .0385), (circle(.0225, 32, cr), .050), (circle(.0140, 32, cr), .050), (circle(.0140, 32, cr), .0480), (circle(.0205, 32, cr), .0480), (circle(.0205, 32, cr), .0385))], 'black_plastic', cap=False, closed=True)
    bowls = [bowl2(FR, B, .0096, .0460, w_r, circle(.0136, 48, cr), 'reflector'), bowl2(FR, B, .0096, .0560, w_a, ellipse(.0190, .0200, (at(.272), 0), 48, 2.6), 'reflector'), bowl2(FR, B, .0096, .0560, w_s, ellipse(.0190, .0200, (at(.170), 0), 48, 2.6), 'reflector')]
    def flap(ok, w):                                                                                                       # water lip under the edge of the boot lid
        op = fop; n_ = len(op); k1 = [i for i in range(n_) if ok(*op[i])]; j = next(i for i in k1 if (i - 1) % n_ not in k1); k1 = [(j + i) % n_ for i in range(len(k1))]; lip = lambda k: [inset(op, k)[i] for i in k1]
        return loft([list(q) for q in zip(*[[FR(u, v, -d) for u, v in lip(k)] for k, d in ((.0014, .0086), (.0010 - w, .0110), (-w, .0190), (.0018 - w, .0190), (.0026 - w, .0125), (.0014, .0104))])], 'black_plastic')
    flaps = flap(lambda u, v: v > .012 and .004 < u + FR.L / 2 < .181, .0020), flap(lambda u, v: v <= .010 and u + FR.L / 2 < .268, .0010)
    band = inset(out, .0280); st = [min(band, key=lambda p: hypot(p[0] - u, p[1] - v)) for u, v in ((at(.030), -.042), (at(.150), .054), (at(.345), .036), (at(.330), -.044))]; studs = [q for u, v in st for q in ((lambda p, a: (cyl(p - a * .022, p, .0025, 'zinc_yellow', 14, bevel=.0004), cyl(p - a * .004, p + a * .003, .0060, 'black_plastic', 18, bevel=.0008)))(*out_of(S, u, v, .0400)))]
    clips = [turned(box((0, -.004, 0), (.014, .012, .0022), 'black_plastic', .0005), frame(*out_of(S, at(.224), s * .0395, D - .004), up=(0, 0, 1))) for s in (-1, 1)]
    lr('li_rear_housing', tub, lip_, plate_, fl, box_, tube_, *bowls, *flaps, *studs, *clips)
    nuts = []
    for u, v in st: p, a = out_of(S, u, v, .0475); nuts += [nut(p, -a, .005, 'zinc_yellow'), ring(p + a * .0006, a, .0080, .0028, .0012, 'zinc_yellow', 24, .0003)]
    lr('li_rear_nuts', *nuts)
    # foam seal between lamp and body, round the box and the tube
    gk = lambda k, d: [S(u, v, -d) for u, v in resample(inset(out, k), .008)]; m_ = min(len(gk(.0240, .042)), len(gk(.0340, .042)))
    seal = lambda o, i, d0, d1: loft([[S(u, v, -d) for u, v in p] for p, d in ((inset(out, i), d0), (inset(out, o), d0 + .0006), (inset(out, o), d1 - .0006), (inset(out, i), d1))], 'gasket', cap=False, closed=True)
    lr('li_rear_gasket', seal(.0232, .0330, .0400, .0452))
    # bulb carrier: white plate with two bayonet cups, contact springs, clips
    bk = [(at(.224) + u, v) for u, v in rrect(.194, .074, .2)]; W1 = 'white_plastic'; pos = [(at(.170), 0), (at(.272), 0)]
    car = [slab(S, inset(bk, .0004), [], D + .0085, D + .0110, W1, rim=.012, grid_=.03), loft([[S(u, v, -d) for u, v in o] for o, d in ((inset(bk, .002), D + .0092), (inset(bk, .002), D + .0010), (bk, D + .0010), (bk, D + .0092))], W1, cap=False, closed=True)]
    for u, v in pos:
        p, a = out_of(S, u, v, D); car += [lathe([(-.0090, .0078), (.0065, .0078), (.0070, .0084), (.0070, .0095), (.0060, .0100), (-.0090, .0104)], p, a, 32, W1, closed=True), cyl(p - a * .0092, p - a * .0072, .0092, W1, 28)]
    for (u, v), n2 in zip(pos, (2, 1)):
        p, a = out_of(S, u, v, D + .0012); t = (S(u + .01, v) - S(u, v)).normalized(); car += [cyl(p + t * s * .0028 - a * .001, p + t * s * .0028 + a * .0030, .0014, 'copper', 12, bevel=.0004) for s in ((-1, 1) if n2 == 2 else (0,))]
    clip = [turned(box((0, .004, 0), (.030, .020, .0020), W1, .0006), frame(*out_of(S, at(.224), s * .0385, D + .002), up=(0, 0, 1))) for s in (-1, 1)]
    rib = [loft([[S(u, v, -d) for u, v in o] for o, d in (([(at(.224) + a_, b_) for a_, b_ in rrect(.052, .046, .12)], D + .0105), ([(at(.224) + a_, b_) for a_, b_ in rrect(.050, .044, .12)], D + .0160))], W1)]
    p, a = out_of(S, at(.224), 0, D + .015); plug = connector(p, -a, .024, .013, .016, [(-.36, 0), (-.18, 0), (0, 0), (.18, 0), (.36, 0)], W1)
    lead = [tube(smooth_path([S(at(.130) - k * .001, -.006 + k * .003, -D - .004), S(at(.112), -.012 + k * .003, -D - .012), S(at(.085), -.008 + k * .003, -.092), S(at(.064), -.002 + k * .003, -.078)], 8), .0011, 'wire_' + w, 8) for k, w in ((0, 'R/G'), (1, 'B'))]
    lr('li_rear_carrier', *car, *clip, *rib, *plug, *lead)
    p, a = out_of(S, *cr, .0490); lr('li_rear_rev_socket', *[turned(q, frame(p, a)) for q in (lathe([(.0120, .0078), (.0120, .0100), (.0020, .0112), (.0010, .0165), (-.0030, .0165), (-.0036, .0128), (-.0200, .0118), (-.0226, .0095), (-.0226, .0005), (-.0205, .0005), (-.0205, .0078)], seg=36, material=W1, closed=True), *[box((.0150 * cos(t), .0025, .0150 * sin(t)), (.006, .0024, .0050), W1, .0006, rot=Matrix.Rotation(-t, 3, 'Y')) for t in (.4, .4 + pi)], ring((0, .0016, 0), Y, .0168, .0118, .0022, 'rubber', 36, .0008), cyl((0, -.0200, 0), (0, -.0168, 0), .0018, 'copper', 12, bevel=.0005))])
    for (u, v), n2, two, fil, d in (((pos[0]), 'stop', True, ('stop', 'tail'), D + .0040), (pos[1], 'turn', False, ('fil',), D + .0040), (cr, 'rev', False, ('fil',), .0490 + .0150)):
        p, a = out_of(S, u, v, d); bulb('li_rear_bulb_' + n2, p, a, two, fil=fil)
if do('rear'): rear_lamps()

# ================================================================== front turn and parking lamps, side markers
def front_lamps():
    O = skin.OPENINGS['turn']; zc = (O['min'][2] + O['max'][2]) / 2; S = Skin(level(lambda x: skin.front_y(x, zc), O['min'][0], O['max'][0]), zc, -1, skin.CURVES['turn'], .09); L = S.L; H = max(p[1] for p in S.loop) - min(p[1] for p in S.loop) - .005; out = inset(S.loop, .0025); L = max(p[0] for p in out) - min(p[0] for p in out); crown = lambda u, v: .0022 - .0050 * abs(v / (H / 2)) ** 2.4 - .0025 * abs(u / (L / 2)) ** 8
    scr = [(u, S.mid(u)) for u in (-L / 2 + .0165, L / 2 - .0165)]; hol = [circle(.0036, 16, c) for c in scr]; uB = .030; D = .052
    def rel(u, v): p = .0050 if abs(u - uB) < .070 else .00375; return .0003 + (.0021 if edge_dist((u, v), out) > .0040 else 0) * (1 - (2 * (u / p % 1) - 1) ** 2) * (1 if abs(abs(u) - (L / 2 - .030)) > .0008 else 0)
    def streak(u, v):                                          # each flute shows the bright bowl on one side, the dark housing on the other; before the bulb it turns amber
        if edge_dist((u, v), out) < .0040 or min(hypot(u - a, v - b) for a, b in scr) < .0075: return 'lens_flute_clear_g6'
        p = .0050 if abs(u - uB) < .070 else .00375; k = int(u / p % 1 * p / .00125 + 1e-6); near = abs(u - uB) + .35 * abs(v); g_ = 2 + min(4, int(near / .021))
        if near < .034 and k == 1 or near < .021 and k == 2: return 'lens_flute_amber_g%d' % (g_ - 1)
        return 'lens_flute_g%d' % g_ if k == 1 else 'lens_flute_dark_g%d' % min(7, g_ + 2) if k == 3 or (p < .004 and k == 2) else 'lens_flute_clear_g%d' % min(7, g_ + 1)
    lr('li_turn_lens', lens(out, S, rel, .0026, ([k * .00125 for k in range(-int(L / .0025), int(L / .0025) + 1)], grid(-H / 2, H / 2, .0050)), inner='lens_flute_clear_g6', holes=hol, skin='glass_lamp', wall=.010, front=crown, rim=.0045, coarse=.012, tone=streak), *[lathe([(0, .0036), (0, .0062), (-.0070, .0062), (-.0070, .0036)], *((lambda p, a: (p, a))(*out_of(S, *c, -.0005))), 20, 'lens_flute_clear_g6', closed=True) for c in scr], smooth=22)
    o3 = inset(out, .0025); mid = ellipse(.050, .026, (uB, 0), len(out), 2.4)
    tub = loft([[S(u, v, -d) for u, v in o] for o, d in ((inset(out, .0019), .0070), (inset(out, .0019), .0102), (out, .0104), (out, .0135), (o3, .0140), (inset(out, .006), .022), (inset(out, .012), .030), (inset(out, .012), .0275), (inset(out, .008), .021), (inset(out, .0045), .0135), (inset(out, .0035), .0070))], 'black_plastic', cap=False, closed=True)
    a = ellipse(L / 2 - .025, H / 2 - .0060, (0, 0), 48, 2.8); bowl = morph(S, a, circle(.0118, 48, (uB, 0)), .0050, D - .0015, 'reflector_g6', wall=.0008, steps=9)
    back = morph(S, ellipse(L / 2 - .020, H / 2 - .0030, (0, 0), 48, 2.8), circle(.0170, 48, (uB, 0)), .0270, D - .001, 'black_plastic', steps=8); p, n = out_of(S, uB, 0, D); col = ring(p, n, .0172, .0116, .0060, 'black_plastic', 40, .0006)
    tabs = [turned(lathe([(-.022, .0052), (-.006, .0060), (0, .0060), (0, .0022), (-.022, .0022)], seg=18, material='black_plastic', closed=True), frame(*out_of(S, *c, .0080))) for c in scr]
    lr('li_turn_housing', tub, bowl, back, col, *tabs)
    lr('li_turn_screws', *[screw(*out_of(S, *c, .0062), .0042, .024, 'zinc', .75) for c in scr])
    twist_socket('li_turn_socket', p - n * .0030, n, .0112, .030); bulb('li_turn_bulb', p - n * .0040, n, True, amber=True, fil=('turn', 'park'), s=.98)

def marker(pid, name, out_, colour):
    c = skin.OPENINGS[name]; (_, y, z), (w, h) = c['centre'], c['size']; on = skin if out_ < 0 else Bumper; c0 = on.nearest([c['centre']])[0]; z = float(c0[2]); q_ = [on.nearest([[x_, y + d_, z]])[0] for d_ in np.linspace(-w / 2, w / 2, 25) for x_ in [float(c0[0]) - d_ * .33 * out_]]; S = Skin(sorted((float(p[0]), float(p[1])) for p in q_), z, out_, size=.05, on=on); L, H = .1235, .0335; out = stadium(L, H, 14); crown = lambda u, v: .0016 - .0036 * abs(v / (H / 2)) ** 2.5 - .0010 * abs(u / (L / 2)) ** 8; scr = [(s * (L / 2 - .0135), 0) for s in (-1, 1)]; hol = [circle(.0030, 16, c) for c in scr]; win = lambda u, v: abs(u) < .0165 and abs(v) < .0065
    p_ = .0026; rel = lambda u, v: .0010 * (1 - (2 * (u / .0052 % 1) - 1) ** 2) if win(u, v) else pyramid(p_, .0011)(u, v)
    lr(pid + '_lens', lens(out, S, rel, .0024, ([k * p_ for k in range(-26, 27)], [k * p_ for k in range(-7, 8)]), inner=colour, holes=hol, centres=True, wall=.0085, front=crown, rim=.0035, coarse=.009, tone=lambda u, v: colour if win(u, v) or min(hypot(u - a, v - b) for a, b in scr) < .0062 or edge_dist((u, v), out) < .0032 or abs(u / p_ - math.floor(u / p_) - .5) > abs(v / p_ - math.floor(v / p_) - .5) else colour + '_reflex'), tube([S(u, v, crown(u, v)) for u, v in resample([(-.0165, -.0065), (.0165, -.0065), (.0165, .0065), (-.0165, .0065)], .003)], .0005, colour, 6, closed=True), smooth=20)
    bo = resample(inset(out, .0004), .005); hb = [circle(.0105, 24), *[circle(.0024, 12, c) for c in scr]]; c, fa = field(bo, grid(-L / 2, L / 2, .012), grid(-H / 2, H / 2, .012), hb, .002, rim=.005); fl = new('base', [S(u, v, -.0092) for u, v in c], fa, 'grey_plastic'); mod(fl, 'SOLIDIFY', thickness=.0018, offset=0)
    tb = morph(S, circle(.0150, 32), circle(.0098, 32), .0095, .0270, 'grey_plastic', .0020, 5); re = morph(S, ellipse(.040, .0135, (0, 0), 40, 3), circle(.0104, 40), .0060, .0092, 'white_plastic', .0008, 3); pins = [cyl(S(u, v, -.0095), S(u, v, -.0150), .0016, 'grey_plastic', 12, bevel=.0004) for u, v in ((-.030, .009), (.030, -.009))]
    lr(pid + '_housing', fl, tb, re, *pins)
    fo = lambda k, d: [S(u, v, -d) for u, v in inset(out, k)]; hi = ellipse(.0220, .0148, (0, 0), len(out), 2.6); lr(pid + '_gasket', loft([fo(.0002, .0102), fo(-.0006, .0125), fo(.0002, .0148), [S(u, v, -.0148) for u, v in hi], [S(u, v, -.0102) for u, v in hi]], 'gasket', cap=False, closed=True))
    lr(pid + '_screws', *[screw(*out_of(S, *q, .0022), .0036, .022, 'steel', .80) for q in scr]); p, n = out_of(S, 0, 0, .0265); twist_socket(pid + '_socket', p, n, .0094, .026); wedge(pid + '_bulb', p - n * .0045, n)
if do('front'):
    front_lamps()
    marker('li_mark_front', 'marker_f', -1, 'lens_amber')
    marker('li_mark_rear', 'marker_r', 1, 'lens_red')

# ================================================================== fog lights (an option), high brake light, licence, boot
def fogs():
    c = V((.235, -.660, .322)); f = V((0, -1, 0)); r = .0440; pl = lambda u, v, w: c + V((u, -w, v)); sg = lambda u, v: -.0060 * (hypot(u, v) / r) ** 2
    lr('li_fog_lens', lens(circle(r, 64), pl, lambda u, v: .0015 * (1 - (2 * (u / .0060 % 1) - 1) ** 2), .0030, (grid(-r, r, .0015), grid(-r, r, .006)), inner='lens_clear', front=sg, wall=.012, rim=.0045), smooth=22)
    pr = lambda q: .0085 + .0420 * (1 - (q / .0425) ** 2); rf = [(pr(q), q) for q in [.0425 * k / 12 for k in range(12, 2, -1)]]
    lr('li_fog_reflector', lathe(rf + [(d + .0012, q + .0006) for d, q in rf[::-1]], c, Y, 56, 'reflector', closed=True))
    lr('li_fog_housing', lathe([(.0050, r + .0008), (.0032, r + .0010), (.0032, r + .0045), (.0070, r + .0055), (.0200, r + .0050), (.0380, .0390), (.0560, .0260), (.0660, .0240), (.0680, .0220), (.0680, 0), (.0655, 0), (.0655, .0215), (.0555, .0235), (.0370, .0365), (.0190, r + .0025), (.0120, r + .0008)], c, Y, 64, 'black_plastic'), *[cyl(c + V((s * .046, .024, 0)), c + V((s * .056, .024, 0)), .0070, 'black_plastic', 20, bevel=.001) for s in (-1, 1)])
    br = [V((s * .0575, .024, 0)) for s in (-1, 1)]
    lr('li_fog_bracket', *[box(c + b + V((0, 0, .026)), (.0025, .018, .070), 'black_paint', .0008) for b in br], box(c + V((0, .024, .0600)), (.1175, .018, .0025), 'black_paint', .0008), *[bolt(c + b + V((math.copysign(.0014, b.x), 0, 0)), X * math.copysign(1, b.x), .006, .012, 'zinc') for b in br], bolt(c + V((0, .024, .0590)), (0, 0, -1), .008, -.0001 + .022, 'zinc'))
    lr('li_fog_bulb', lathe([(-.0260, 0), (-.0250, .0030), (-.0225, .0052), (-.0080, .0052), (-.0060, .0046)], c + Y * .0540, Y, 24, 'glass_clear'), lathe([(-.0080, .0048), (-.0060, .0060), (-.0030, .0060), (-.0030, .0100), (-.0018, .0100), (-.0018, .0060), (.0060, .0050), (.0060, 0)], c + Y * .0540, Y, 24, 'zinc'))
    y = .0540 - .0165; lr('li_fog_bulb_fil', coil(c + V((-.0030, y, 0)), c + V((.0030, y, 0)), .0007), *[leg(c + V((s * .0030, y, 0)), c + V((s * .0034, y + .004, 0)), c + V((s * .002, y + .009, 0))) for s in (-1, 1)])

def high_lamp():
    B = skin.OPENINGS['brake_light']['centre']; c = V((0, float(skin.rear_y(0, B[2])) - .0045, B[2])); W, H = .1530, .0300; nz = skin.normal_at([[0, c.y, c.z]])[0]; ln = float(nz[2] / max(.3, nz[1])); bow = float(skin.rear_y(0, B[2]) - skin.rear_y(.08, B[2])) / .0064; S = lambda u, v, w=0: c + V((u, w - ln * v * 1.05 - bow * u * u, v)); win = stadium(W, H, 28); p_ = .0030
    bk = rrect(.180, .046, .12)
    one('li_high_lens', lens(win, S, lambda u, v: .0010 * (1 - (2 * (v / .0034 % 1) - 1) ** 2) if edge_dist((u, v), win) > .0030 else 0, .0026, (grid(-W / 2, W / 2, .0120), [k * .00068 for k in range(-22, 23)]), inner='lens_red', wall=.010, front=lambda u, v: .0010 - .0015 * abs(v / (H / 2)) ** 2.5, rim=.0018),
        loft([[S(u, v, -d) for u, v in o] for o, d in ((stadium(W, H, 28), .0060), (stadium(W + .0145, H + .015, 28, .30), .0070), (stadium(W + .0145, H + .015, 28, .30), .0220), (stadium(W + .0110, H + .0115, 28, .30), .0220), (stadium(W + .0110, H + .0115, 28, .30), .0095), (stadium(W - .003, H - .003, 28), .0085))], 'lens_red', cap=False, closed=True), *[box(S(u, .0225, -.0145), (.0016, .013, .0030), 'lens_red', .0004) for u in [-.080 + .02 * k for k in range(9)]], smooth=20)
    ov = lambda k, d: [S(u, v, -d) for u, v in stadium(W + k, H + k, 28)]; one('li_high_gasket', loft([ov(.0014, .0066), ov(.0014, .0044), ov(.0046, .0036), ov(.0130, .0036), ov(.0130, .0066)], 'rubber', cap=False, closed=True))
    dome = []; N = 20
    for i in range(9):
        a = pi / 2 * i / 8; r = .0800; dome.append([S(u, v, -.0230 - .0720 * sin(a)) for u, v in stadium(max(.034, .156 * cos(a) ** .8), .0385 - .006 * sin(a), 14, .35)])
    din = [[p + V((0, .0018, 0)) for p in [S(u, v, -.0230 - .0700 * sin(pi / 2 * i / 8)) for u, v in stadium(max(.030, .152 * cos(pi / 2 * i / 8) ** .8), .0350 - .006 * sin(pi / 2 * i / 8), 14, .35)]] for i in range(8, -1, -1)]
    G = 'grey_plastic'; ears = [o for s in (-1, 1) for o in (box(S(s * .1070, 0, -.0235), (.034, .0036, .040), G, .0008), box(S(s * .1070, .0185, -.0290), (.034, .013, .0028), G, .0006), box(S(s * .1070, -.0185, -.0290), (.034, .013, .0028), G, .0006), box(S(s * .1228, 0, -.0290), (.0028, .013, .040), G, .0006), cyl(S(s * .1130, .004, -.0220), S(s * .1130, .004, -.0060), .0024, 'zinc_yellow', 14, bevel=.0005))]
    one('li_high_housing', loft(dome + din, G, cap=False), loft([[S(u, v, -d) for u, v in o] for o, d in ((stadium(.186, .0455, 14, .3), .0215), (stadium(.186, .0455, 14, .3), .0250), (stadium(.150, .0360, 14, .35), .0250), (stadium(.150, .0360, 14, .35), .0215))], G, cap=False, closed=True), loft([[S(u, v, -d) for u, v in o] for o, d in ((stadium(.148, .0345, 14, .35), .0240), (stadium(.040, .0270, 14, .35), .0880), (stadium(.040, .0270, 14, .35), .0888), (stadium(.150, .0350, 14, .35), .0245))], 'reflector', cap=False, closed=True), *ears)
    one('li_high_nuts', *[nut(S(s * .1130, .004, -.0256), (0, -1, 0), .005) for s in (-1, 1)])
    p = S(0, 0, -.0950); twist_socket('li_high_socket', p, Y, .0118, .032, add=one); wedge('li_high_bulb', p - Y * .004, Y, .0074, .0365, add=one)

def licence():
    """It lies flush in an upright slot in the side wall of the recess (trim/bat97_59_142): t across the wall, v up, w out of the wall."""
    c = V((.1852, 3.0175, .6625)); v_ = V((0, -.204, .979)).normalized(); n = V((-.0310, .0132, 0)); n = (n - v_ * n.dot(v_)).normalized(); t = v_.cross(n); c -= n * .0010; P = lambda u, v, w=0: c + t * u + v_ * v + n * w
    def rings(*q): return [[P(a, b, w(a, b) if callable(w) else w) for a, b in (rrect(x, y, .2) if y else [(x * a_ / hypot(a_, b_), x * b_ / hypot(a_, b_)) for a_, b_ in rrect(1, 1, .2)])] for x, y, w in q]
    W_ = lambda e: lambda a, b: .0018 + .018 * b + a * (.101 - max(0, b)) + e          # the painted wall stands 6 degrees askew to the lamp: lip, flange and seal follow it, or one looks past the lamp into the boot
    lr('li_plate_base', loft(rings((.0190, .0945, W_(-.0006)), (.0190, .0945, W_(-.0030)), (.0300, .1060, W_(-.0030)), (.0300, .1060, -.0055), (.0240, .0980, -.0055), (.0235, .0975, -.0240), (.0095, 0, -.0240), (.0095, 0, -.0225), (.0205, .0945, -.0225), (.0210, .0950, -.0055), (.0145, .0880, -.0055), (.0145, .0880, -.0008)), 'black_plastic', cap=False, closed=True), smooth=30)
    lr('li_plate_gasket', loft(rings((.0290, .1050, W_(-.0014)), (.0290, .1050, W_(-.0029)), (.0215, .0975, W_(-.0029)), (.0215, .0975, W_(-.0014))), 'gasket', cap=False, closed=True))
    rib = [box(P(0, -.0405 + .0045 * k, -.0056), (.0110, .0012, .0012), 'glass_clear', .0003, rot=Matrix((t, v_, n)).transposed()) for k in range(19)]
    lr('li_plate_lens', loft(rings((.0132, .0867, -.0014), (.0141, .0876, -.0020), (.0141, .0876, -.0050)), 'glass_clear'), loft(rings((.0180, .0920, -.0058), (.0180, .0920, -.0068), (.0130, .0865, -.0068), (.0130, .0865, -.0046)), 'glass_clear', cap=False, closed=True), *rib, smooth=25)
    lr('li_plate_shade', loft(rings((.0265, .1005, -.0243), (.0265, .1005, -.0258), (.0110, 0, -.0258), (.0110, 0, -.0243)), 'black_plastic', cap=False, closed=True))
    lr('li_plate_screws', *[screw(P(0, s * .0508, -.0057), -n, .0030, .0032, 'steel', .9) for s in (-1, 1)]); p = P(0, 0, -.0262); twist_socket('li_plate_socket', p, n, .0068, .022); wedge('li_plate_bulb', p - n * .003, n, .0040, .0205)

def boot_lamp():
    c = V((-.10, 2.478, .7930)); S = lambda u, v, w=0: c + V((u, v, -w)); o = rrect(.062, .030, .25); f = [S(u, v, .0) for u, v in o]
    one('li_boot_lens', lens(rrect(.054, .024, .2), S, flute(.0040, .0011), .0018, (grid(-.027, .027, .001), grid(-.012, .012, .006)), inner='lens_clear', wall=.009, front=lambda u, v: .0090, rim=.003), smooth=22)
    one('li_boot_base', loft([[S(u, v, w) for u, v in q] for q, w in ((inset(o, .003), .0002), (inset(o, .003), .0020), (o, .0020), (o, -.0010), (inset(o, .002), -.0100), (inset(o, .004), -.0100), (inset(o, .004), -.0015), (inset(o, .0055), .0002))], 'white_plastic', cap=False, closed=True), box(S(0, 0, -.0092), (.056, .024, .0016), 'white_plastic', .0004), *[box(S(s * .0195, 0, -.0045), (.0008, .009, .0085), 'copper', .0002) for s in (-1, 1)], *connector(S(.0, 0, -.0095), Z, .013, .008, .012, [(-.2, 0), (.2, 0)], 'white_plastic'))
    b = S(0, 0, .0010); one('li_boot_bulb', cyl(b - X * .0125, b + X * .0125, .0048, 'glass_clear', 28, bevel=.002), *[lathe([(0, .0050), (.0050, .0050), (.0062, .0042), (.0075, .0018), (.0080, 0)], b + X * s * .0112, X * s, 24, 'zinc') for s in (-1, 1)]); one('li_boot_bulb_fil', coil(b - X * .0095, b + X * .0095, .0005, .0002, 16))
    k = V((-.060, 2.922, .742)); one('li_boot_switch', box(k, (.014, .010, .022), 'black_plastic', .001), cyl(k + Z * .010, k + Z * .0120, .0028, 'white_plastic', 16, bevel=.0005), tube([k + V((-.006, -.0058, .0112)), k + V((0, -.0058, .0116)), k + V((.0065, -.0058, .0117))], .0006, 'steel', 8), plate(rrect(.034, .012, .3), .0012, k + V((.004, .0055, -.004)), holes=[(-.011, 0, .0020), (.011, 0, .0020)], material='zinc_yellow', bevel=.0003), *connector(k - Z * .010, -Z, .010, .0065, .011, [(-.2, 0), (.2, 0)]))
if do('small'): fogs(); high_lamp(); licence(); boot_lamp()

# ================================================================== wipers
B0 = V((0, .500, .860))                                                          # lower middle of the glass; NW, UW: square to it and up along it
NW = V((0, -.46, .888)).normalized(); UW = V((0, .888, .46)).normalized()
def glass_at(x, up):
    """Point of the windscreen's outer face over a flat board: x across, up = metres up the glass from its lower middle point."""
    u, v = x / skin.WS_C0[0], up / .644
    for _ in range(8): p = V(skin.WS(u, v).tolist()); u += (x - p.x) / (skin.WS_C0[0] + (skin.WS_C1[0] - skin.WS_C0[0]) * v); v += (up - (p - B0).dot(UW)) / .644
    return p
SWEEP = 82
WP = {'l': (V((.555, .599, .812)), .345, 3.), 'r': (V((.020, .461, .826)), .400, 18.5)}      # spindle tips, arm length, how the parked blade lies (degrees above a level line, pointing to the car's right)
CRK = V((-.440, .418, .790)); LEV = .0340; RC = LEV * sin(math.radians(SWEEP / 2)); DEPTH = .0365
def lever_dir(a): a = math.radians(a); return X * sin(a) - UW * cos(a)
def wipers():
    B = 'black_paint'; pins = {}
    for s, (P, LA, ang) in WP.items():
        far = s == 'l'; a = math.radians(ang); d = -X * cos(a) + UW * sin(a); side = NW.cross(d); o0 = (P - B0).dot(UW)
        on = lambda t, h, w=0: (lambda q: glass_at(q.x, max(.012, (q - B0).dot(UW))) + NW * h)(P + d * t + side * w)
        # spindle: shaft with taper and thread, alloy housing with two bolt ears, lever with one or two ball pins
        L0 = P - NW * DEPTH; ld = lever_dir(SWEEP / 2); lp = L0 + ld * LEV
        one('li_wip_spindle_' + s, lathe([(-.0400, 0), (-.0400, .0050), (.0, .0050), (.0, .0060), (.010, .0052), (.0105, .0040), (.0215, .0040), (.0225, .0032), (.0225, 0)], P - NW * .004, NW, 28, 'zinc'))
        ears = [X * k * .022 - UW * k * .004 for k in (-1, 1)]; hs = [lathe([(-.034, .0052), (-.034, .0100), (-.022, .0110), (-.020, .0140), (-.012, .0140), (-.010, .0090), (-.0015, .0085), (-.0015, .0052)], P, NW, 36, 'cast_alu', closed=True), plate([(q[0], q[1]) for q in stadium(.064, .022, 10)], .0070, P - NW * .0195, X, UW, holes=[(-.022, 0, .0034), (.022, 0, .0034), (0, 0, .0054)], material='cast_alu', bevel=.0010)]
        one('li_wip_pivot_' + s, *hs, *[ring(P + e - NW * .0185, NW, .0075, .0036, .0100, 'rubber', 24, .0010) for e in (X * .022, -X * .022)], ring(P - NW * .0010, NW, .0088, .0052, .0020, 'rubber', 28, .0006)); one('li_wip_pivot_bolts_' + s, *[bolt(P + e - NW * .0130, NW, .006, .020, 'zinc_yellow') for e in (X * .022, -X * .022)])
        ends = [(L0 + ld * LEV)] ; lo = V(L0) - NW * .0030; w2 = NW.cross(ld)
        lev = [plate([(.0078 * cos(t), .0078 * sin(t)) for t in [pi / 2 + pi * i / 10 for i in range(11)]] + [(LEV + .0065 * cos(t), .0065 * sin(t)) for t in [-pi / 2 + pi * i / 10 for i in range(11)]], .0030, lo, ld, w2, holes=[(0, 0, .0049)], material='zinc_yellow', bevel=.0006), ring(lo, NW, .0078, .0049, .0056, 'zinc_yellow', 24, .0006)]
        balls = [lathe([(-.0085, 0), (-.0080, .0030), (-.0050, .0050), (-.0020, .0035), (0, .0035), (0, .0050), (.0008, .0050), (.0008, 0)], lp - NW * .0045, NW, 20, 'steel')] + ([lathe([(-.0085, 0), (-.0080, .0030), (-.0050, .0050), (-.0020, .0035), (0, .0035), (0, .0050), (.0008, .0050), (.0008, 0)], lp - NW * .0015, -NW, 20, 'steel')] if far else [])
        one('li_wip_lever_' + s, *lev, *balls); pins[s] = lp
        # arm: cast head, sheet channel with its spring, flat rod with the hook
        hd = [lathe([(-.0020, .0052), (-.0020, .0100), (.0010, .0110), (.0130, .0110), (.0145, .0098), (.0145, .0075), (.0080, .0072), (.0080, .0044)], P + NW * .004, NW, 36, B, closed=True)]; rise = (P - on(0, 0)).dot(NW); hh = lambda t: max(0, 1 - t / .11)
        path = lambda t, h: (lambda g: g * (1 - hh(t) ** 1.5) + (P + d * t + NW * (.008 + .016 * min(1, t / .05))) * hh(t) ** 1.5)(on(t, h)); tk = LA * .28; te = LA * .74
        rows = [(.004, .0085, .0100), (.018, .0070, .0110), (.035, .0068, .0110), (tk - .012, .0078, .0110), (tk, .0090, .0110)]; H = lambda t: .024 - .006 * t / LA
        nec = loft([[path(t, H(t)) + side * w * y_ + NW * z_ * h for y_, z_ in rrect(1.9, 1, .3)] for t, w, h in rows], B)
        sec = [(-1, -1), (-1, 0), (-.9, .15), (.9, .15), (1, 0), (1, -1), (.86, -1), (.86, -.05), (-.86, -.05), (-.86, -1)]; N = 12
        chan = loft([[path(t, H(t) + .004) + side * (y_ * w) + NW * (z_ * h) for y_, z_ in sec] for t, w, h in [(tk - .010 + (te - tk + .010) * i / N, .0095 - .0045 * i / N, .0125 - .0055 * i / N) for i in range(N + 1)]], B)
        rod = [path(te - .035 + (LA - te + .035) * i / 9, H(te) * (1 - i / 9) + .021 * i / 9 + .0005) for i in range(10)]; e = rod[-1]; hk = [e + d * .0055 * sin(pi * k / 6) - NW * .0055 * (1 - cos(pi * k / 6)) for k in range(1, 7)]; hk.append(hk[-1] - d * .018)
        rp = rod + hk; hook = loft([[p + side * a_ * .0044 + n_ * b_ * .0014 for a_, b_ in rrect(2, 2, .25)] for p, n_ in [(rp[i], side.cross((rp[min(len(rp) - 1, i + 1)] - rp[max(0, i - 1)]).normalized())) for i in range(len(rp))]], B)
        one('li_wip_arm_head_' + s, *hd, nec); print('arm', s, 'hinge', [round(float(e_), 4) for e_ in path(tk, H(tk) - .002)], 'pin', [round(float(e_), 4) for e_ in on(LA + .004, .0195)], 'side', [round(float(e_), 5) for e_ in side])
        one('li_wip_arm_' + s, chan, hook, cyl(path(tk, H(tk) - .002) - side * .0108, path(tk, H(tk) - .002) + side * .0108, .0021, 'steel', 14, bevel=.0004))
        one('li_wip_arm_spring_' + s, spring(path(tk + .006, H(tk) - .0015), path(tk + .075, H(tk) - .0015), .0032, .0008, 26, 'steel'))
        one('li_wip_nut_' + s, nut(P + NW * .0125, NW, .008, 'zinc')); one('li_wip_cap_' + s, lathe([(.0145, .0088), (.0180, .0086), (.0235, .0076), (.0265, .0050), (.0272, 0), (.0255, 0), (.0225, .0068), (.0145, .0076)], P + NW * .004, NW, 32, 'black_plastic'))
        # blade: main bow, two secondary bows, two claws bows, spine and rubber
        BL = .450; onb = lambda q, h, w=0: on(LA + .004 + q, h + .0040 * (q / .225) ** 2, w)      # the ends stand a little higher: the glass is flatter further up
        bow_ = lambda q0, q1, h0, h1, w, n=14, th=.0060, m_=B: loft([[onb(q, h) + side * y_ * w * (.55 + .45 * k) + NW * z_ * th for y_, z_ in ((-1, -1), (-1, 0), (-.5, .3), (.5, .3), (1, 0), (1, -1), (.8, -1), (.75, -.12), (-.75, -.12), (-.8, -1))] for q, h, k in [(q0 + (q1 - q0) * i / n, h0 + (h1 - h0) * (1 - abs(2 * i / n - 1) ** 2.0), 1 - abs(2 * i / n - 1) ** 1.5) for i in range(n + 1)]], m_)
        claw = [box(onb(q, .0088), (.0100, .0076, .0050), B, .0008, rot=Matrix((side, d, NW)).transposed()) for q in (-.215, -.130, -.065, .065, .130, .215)]
        yk = [box(onb(0, .0200) + side * k * .0062, (.0016, .040, .0110), B, .0006, rot=Matrix((side, d, NW)).transposed()) for k in (-1, 1)] + [cyl(onb(0, .0195) - side * .0072, onb(0, .0195) + side * .0072, .0024, 'steel', 16, bevel=.0004)]
        one('li_wip_blade_' + s, bow_(-.145, .145, .0135, .0215, .0055, 20, .0080), bow_(-.215, -.065, .0105, .0165, .0046), bow_(.065, .215, .0105, .0165, .0046), *claw, *yk, *[cyl(onb(q, .0140) - side * .0058, onb(q, .0140) + side * .0058, .0016, 'steel', 12, bevel=.0003) for q in (-.140, .140)])
        qs = [-BL / 2 + BL * i / 40 for i in range(41)]; rb = [(-.0030, .0092), (.0030, .0092), (.0030, .0076), (.0010, .0070), (.0010, .0062), (.0030, .0056), (.0026, .0044), (.0005, .0030), (.0004, .0004), (-.0004, .0004), (-.0005, .0030), (-.0026, .0044), (-.0030, .0056), (-.0010, .0062), (-.0010, .0070), (-.0030, .0076)]
        one('li_wip_rubber_' + s, loft([[onb(q, h, w) for w, h in rb] for q in qs], 'rubber'), *[loft([[onb(q, h, w) for w, h in ((k * .0030, .0072), (k * .0042, .0072), (k * .0042, .0064), (k * .0030, .0064))] for q in qs[1:-1]], 'steel') for k in (-1, 1)])
    # motor on the firewall, shaft through it, crank inside the cowl
    c = CRK; cp = c + X * RC; an = math.radians(200); ax = V((cos(an), 0, sin(an))); up = V((-ax.z, 0, ax.x)); up = up if up.z > 0 else -up; M = frame(c + V((0, -.066, 0)) + ax * .046, ax, up)
    one('li_wm_can', turned(lathe([(.000, .0300), (.004, .0305), (.082, .0305), (.090, .0270), (.092, .0160), (.103, .0150), (.106, .0110), (.106, 0), (.104, 0), (.104, .0100), (.090, .0140), (.088, .0260), (.081, .0290), (.000, .0290)], seg=56, material='black_paint'), M), turned(lathe([(-.003, .0290), (-.003, .0335), (.0005, .0335), (.0005, .0290)], seg=56, material='black_paint', closed=True), M))
    one('li_wm_magnets', *[turned(loft([[V((r * cos(t), y, r * sin(t))) for r, t in [(.0288, t0 + 2.1 * i / 12) for i in range(13)] + [(.0225, t0 + 2.1 * i / 12) for i in range(12, -1, -1)]] for y in (.022, .076)], 'friction'), M) for t0 in (-1.05, pi - 1.05)])
    lam = []
    for i in range(12):
        t = TAU * i / 12
        for dt, r in ((-.055, .0100), (-.055, .0190), (-.200, .0195), (-.200, .0215), (.200, .0215), (.200, .0195), (.055, .0190), (.055, .0100)): lam.append((r * cos(t + dt), r * sin(t + dt)))
    one('li_wm_armature', turned(plate(lam, .040, (0, .049, 0), (1, 0, 0), (0, 0, 1), material='steel_dark', bevel=.0003), M), *[turned(tube([V((r * cos(t), y, r * sin(t))) for r, y, t in ((.0150, .027, a0), (.0165, .022, a0 + .5), (.0150, .027, a0 + 1.05), (.0150, .071, a0 + 1.05), (.0165, .076, a0 + .5), (.0150, .071, a0))], .0022, 'copper', 8, closed=True), M) for a0 in [TAU * i / 12 + .26 for i in range(0, 12)]],
        turned(join([box((.0088 * cos(TAU * i / 12), .012, .0088 * sin(TAU * i / 12)), (.0030, .012, .0040), 'copper', .0003, rot=Matrix.Rotation(-TAU * i / 12, 3, 'Y')) for i in range(12)]), M), turned(cyl((0, -.052, 0), (0, .101, 0), .0040, 'steel', 20, bevel=.0005), M), turned(tube([V((.0050 * cos(t), -.046 + .030 * t / (TAU * 7), .0050 * sin(t))) for t in [TAU * 7 * i / 84 for i in range(85)]], .0011, 'steel', 6), M))
    one('li_wm_brushes', *[turned(box((.0135 * cos(t), .012, .0135 * sin(t)), (.0070, .0060, .0046), 'steel_dark', .0004, rot=Matrix.Rotation(-t, 3, 'Y')), M) for t in (0, pi, pi / 2 + .5)], turned(ring((0, .0045, 0), Y, .0275, .0110, .0020, 'connector_brown' if 'connector_brown' in MATS else 'black_plastic', 40, .0004), M))
    ox = lambda a, b, y: c + ax * a + up * b + V((0, y, 0)); drop_ = -.0310
    # gear housing: wheel beside the worm; its shaft is the crank's shaft
    out = round_poly([(-.036, -.033), (.030, -.034), (.046, -.052), (.046, .014), (.030, .034), (-.030, .034), (-.040, .018)], .010); M2 = frame(ox(.046, drop_, -.066), ax, up)
    for n_ in ('li_wm_can', 'li_wm_magnets', 'li_wm_armature', 'li_wm_brushes'): move(PARTS[n_], up * drop_)
    one('li_wm_gearcase', move(turned(lathe([(-.004, .0060), (-.004, .0310), (.0008, .0310), (.0008, .0060)], seg=48, material='cast_alu', closed=True), M), up * drop_), loft([[ox(a_, b_, y) for a_, b_ in q] for q, y in ((inset(out, .003), -.0880), (out, -.0860), (out, -.0480), (inset(out, .004), -.0450), (inset(out, .014), -.0420), (inset(out, .014), -.0440), (inset(out, .0065), -.0475), (inset(out, .0030), -.0500), (inset(out, .0030), -.0860), (inset(out, .003), -.0880))][:-1], 'cast_alu', cap=False, closed=True), lathe([(-.0500, .0052), (-.0500, .0130), (-.0440, .0130), (-.0300, .0110), (-.0180, .0100), (-.0180, .0052)], c, Y, 36, 'cast_alu', closed=True), *[box(ox(a_, .0, -.0455), (.0022, .0050, .046), 'cast_alu', .0006, rot=Matrix((ax, Y, up)).transposed()) for a_ in (-.020, -.010, .010, .020)])
    one('li_wm_wheel', turned(gear((0, 0, 0), (0, 1, 0), 45, .0262, .0100, .0052, helix=.10, material='white_plastic'), frame(c + V((0, -.066, 0)), Y)), cyl(c + V((0, -.084, 0)), c + V((0, .0100, 0)), .0050, 'steel', 24, bevel=.0008))
    cov = inset(out, .001); one('li_wm_cam_switch', loft([[ox(a_, b_, y) for a_, b_ in q] for q, y in ((cov, -.0890), (cov, -.0930), (inset(cov, .004), -.0985), (inset(cov, .007), -.0985), (inset(cov, .004), -.0930), (inset(cov, .004), -.0890))], 'black_plastic', cap=False, closed=True), loft([[ox(a_, b_, y) for a_, b_ in inset(cov, .005)] for y in (-.0965, -.0980)], 'black_plastic'), *[turned(ring((0, 0, 0), Y, r + .0016, r, .0010, 'copper', 40, .0002), frame(c + V((0, -.0785, 0)), Y)) for r in (.0100, .0150)], *[box(ox(.004, r + .0008, -.0800), (.018, .0006, .0024), 'copper', .0002, rot=Matrix((ax, Y, up)).transposed()) for r in (.0100, .0150)], *connector(ox(-.004, .008, -.0950), (up * -.25 + V((0, -1, 0))).normalized(), .024, .014, .018, [(-.32, .2), (0, .2), (.32, .2), (-.18, -.22), (.18, -.22)], 'black_plastic', up=up), tube(smooth_path([ox(.020, .010, -.0980), ox(.044, .006, -.1010), ox(.058, -.012, -.0930), ox(.052, -.024, -.0800)], 8), .0026, 'black_plastic', 10))
    mt = [V((-.058, .016)), V((.050, .018)), V((.006, -.046))]; bk = round_poly([(-.066, .008), (-.066, .024), (-.040, .027), (.040, .028), (.059, .026), (.059, .008), (.034, -.018), (.017, -.052), (-.005, -.054), (-.028, -.022)], .006)
    P3 = lambda a_, b_, y: c + V((a_, y, b_)); one('li_wm_bracket', plate(bk, .0025, P3(0, 0, -.0400), (1, 0, 0), (0, 0, 1), holes=[(0, 0, .0150)] + [(m[0], m[1], .0075) for m in mt] + [(-.024, .004, .003), (.022, -.012, .003), (.018, .018, .003)], material='zinc_yellow', bevel=.0006), tube([P3(a_, b_, -.0400) for a_, b_ in inset(bk, .0010)], .0016, 'zinc_yellow', 8, closed=True))
    one('li_wm_mounts', *[lathe([(-.0500, .0040), (-.0500, .0100), (-.0480, .0110), (-.0430, .0110), (-.0415, .0074), (-.0385, .0074), (-.0370, .0110), (-.0320, .0110), (-.0300, .0100), (-.0300, .0040)], P3(m[0], m[1], 0), Y, 28, 'rubber', closed=True) for m in mt]); one('li_wm_bolts', *[bolt(P3(m[0], m[1], -.0505), (0, -1, 0), .006, .030, 'zinc_yellow') for m in mt], *[bolt(P3(a_, b_, -.0385), (0, 1, 0), .005, .012, 'zinc_yellow') for a_, b_ in ((-.024, .004), (.022, -.012), (.018, .018))])
    one('li_wm_crank', plate([(.0100 * cos(t), .0100 * sin(t)) for t in [pi / 2 + pi * i / 10 for i in range(11)]] + [(RC + .0070 * cos(t), .0070 * sin(t)) for t in [-pi / 2 + pi * i / 10 for i in range(11)]], .0040, c + V((0, .0030, 0)), (1, 0, 0), (0, 0, 1), holes=[(0, 0, .0050)], material='zinc_yellow', bevel=.0008), nut(c + V((0, .0055, 0)), Y, .008, 'zinc_yellow'), lathe([(0, 0), (0, .0050), (.0050, .0050), (.0050, .0035), (.0105, .0035), (.0135, .0050), (.0165, .0032), (.0170, 0)], cp + V((0, .0030, 0)), Y, 20, 'steel'))
    K1 = cp + V((0, .0165, 0)); la = pins['l'] - NW * .0095; lb = pins['l'] + NW * .0035; rb_ = pins['r'] - NW * .0095
    def rod(pid, a, b, na, nb):
        d = (b - a).normalized(); L = (b - a).length; bow = [(.05, -.004), (.12, .002), (.22, .024), (.32, .046), (.42, .063), (.47, .069), (.52, .068), (.62, .064), (.72, .061), (.82, .050), (.92, .027)] if 'long' in pid else [(.2, .010), (.35, .017), (.5, .019), (.65, .016), (.8, .007)]; o = [tube(smooth_path([a + d * .010, a + d * .022] + [a + d * L * k - Y * q for k, q in bow] + [b - d * .022, b - d * .010], 4), .0042, 'black_paint', 14)]
        for p, n_ in ((a, na), (b, nb)): o.append(lathe([(-.0048, .0052), (-.0055, .0080), (-.0045, .0098), (.0030, .0098), (.0052, .0080), (.0056, 0), (.0040, 0), (.0036, .0052)], p, n_, 24, 'black_plastic')); o.append(cyl(p + d * .004 * (1 if p is a else -1), p + d * .020 * (1 if p is a else -1), .0050, 'black_plastic', 16, bevel=.001))
        one(pid, *o)
    rod('li_wip_link_long', K1, la, Y, -NW); rod('li_wip_link_short', rb_, lb, -NW, NW)
    r3 = lambda v: [round(float(x), 4) for x in v]; print('wipers:', dict(n=r3(NW), pl=r3(WP['l'][0]), pr=r3(WP['r'][0]), crank=r3(c), K1=r3(K1), la=r3(la), lb=r3(lb), rb=r3(rb_)))

# ================================================================== washer, horn, antenna
def tuck(ring_, m, mid=(.545, -.435)):
    """Draws points that come closer than m to the inside of the painted skin level towards the middle, until they are clear."""
    P = np.array([tuple(p) for p in ring_]); Q = P.copy(); k = np.zeros(len(P)); clear = lambda A: ((A - skin.nearest(A)) * skin.normal_at(A)).sum(1) < -m
    for s in np.linspace(0, .7, 29): bad = ~clear(Q); k = np.where(bad, s, k); Q[:, :2] = P[:, :2] + (np.array(mid) - P[:, :2]) * k[:, None]
    n = len(k); k = np.array([max(k[max(0, i - 1):i + 2]) for i in range(n)]); k = np.convolve(np.pad(k, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); Q[:, :2] = P[:, :2] + (np.array(mid) - P[:, :2]) * k[:, None]
    return [V(tuple(p)) for p in Q]
def washer():
    W = 'white_plastic'; up_ = .045; c = V((.580, -.462, .300 + up_)); R_ = lambda x, y, w, d, z, k=.28: tuck([V((c.x + x + a, c.y + y + b, z + up_)) for a, b in rrect(w, d, k)], .025)
    sec = [(0, .008, .110, .110, .254, .3), (0, .006, .128, .128, .260, .3), (0, .004, .134, .134, .290, .3), (-.002, .002, .130, .132, .345, .3), (-.010, .012, .104, .108, .378, .32), (-.012, .024, .080, .080, .402, .4), (-.012, .034, .058, .056, .412, .5)]
    # filler: leaves the tank high on its inner side, runs under the side rail and stands up behind the nose (cap: factory photo of a 1995 car with ABS seen from above)
    neck = [V((c.x - .040, c.y + .016, .400)), V((c.x - .066, c.y + .018, .400)), V((c.x - .092, c.y + .020, .401))]; top_ = V((.245, -.557, .6335))
    one('li_wash_tank', loft([R_(*s) for s in sec], W), tube(neck, .0165, W, 32, wall=.0022), *[ring(neck[-1] + X * t, X, .0187, .0160, .003, W, 36, .0008) for t in (.002, .012)], *[plate(rrect(.030, .024, .4), .0035, c + V(p), u, v, holes=[(e, 0, .0040)], material=W, bevel=.0008) for p, u, v, e in (((-.076, .030, .070), (1, 0, 0), (0, 0, 1), -.006), ((.0, .078, -.040), (1, 0, 0), (0, 0, 1), 0))])
    one('li_wash_tank_bolts', bolt(c + V((-.082, .0320, .070)), Y, .006, .016), bolt(c + V((0, .0800, -.040)), Y, .006, .016)); j = neck[-1]
    pipe = smooth_path([j + X * .014, j - X * .020, V((.420, -.442, .402)), V((.350, -.462, .403)), V((.283, -.494, .404)), V((.247, -.518, .416)), V((.241, -.525, .450)), V((.241, -.531, .500)), V((.243, -.544, .550)), V((.245, -.556, .590)), top_ - Z * .010, top_], 8); one('li_wash_pipe', tube(pipe, .0192, W, 32, wall=.0020), ring(top_ - Z * .004, Z, .0240, .0178, .005, W, 36, .001))
    one('li_wash_clip', ring(j - X * .001, X, .0212, .0196, .008, 'zinc_yellow', 40, .0004))
    one('li_wash_cap', lathe([(-.013, .0246), (.000, .0246), (.0010, .0305), (.0036, .0310), (.0050, .0295), (.0050, .0195), (.0062, .0180), (.0062, .0008), (.0042, .0008), (.0030, .0190), (.0008, .0225), (-.013, .0232)], top_ + Z * .002, Z, 56, W, closed=True), *[box(top_ + V((s_ * .0350, 0, .0042)), (.0120, .0140, .0030), W, .001) for s_ in (-1, 1)])
    pc = c + V((-.079, -.012, -.030)); one('li_wash_pump', lathe([(-.030, 0), (-.030, .0100), (-.028, .0118), (.022, .0118), (.024, .0140), (.036, .0140), (.040, .0110), (.040, 0)], pc, (0, 0, -1), 36, 'black_plastic'), cyl(pc + V((.006, 0, -.030)), pc + V((.026, 0, -.030)), .0050, 'black_plastic', 18, bevel=.0006), lathe([(0, .0032), (.014, .0030), (.016, .0038), (.020, .0026), (.020, 0)], pc + V((0, .012, -.031)), Y, 16, 'black_plastic'), *connector(pc + V((0, 0, .029)), (0, -.4, 1), .014, .009, .013, [(-.22, 0), (.22, 0)], 'black_plastic')); one('li_wash_pump_grommet', ring(pc + V((.0115, 0, -.030)), X, .0100, .0052, .0050, 'rubber', 28, .0012))
    s0 = pc + V((0, .030, -.031)); hp = [s0, s0 + V((-.002, .030, .010)), V((.515, -.330, .420)), V((.575, -.235, .560)), V((.578, -.110, .700)), V((.585, .120, .775)), V((.600, .300, .792)), V((.615, .420, .796))]; one('li_wash_hose', tube(smooth_path(hp, 10), .0034, 'rubber', 12), *[box(p, (.010, .008, .010), 'black_plastic', .001) for p in (V((.578, -.110, .700)), V((.585, .120, .775)))])
    nz = [V(tuple(skin.nearest([[s * skin.POINTS['noz'][0], skin.POINTS['noz'][1], skin.POINTS['noz'][2]]])[0])) * 1 for s in (1,)][0]; nn = V(tuple(skin.normal_at([list(nz)])[0])); under = lambda x, y, dz=.041: V((x, y, skin.top_z(abs(x), y) - dz))
    hh = [V((.615, .420, .796)), under(.590, .390, .042), under(.480, .360), under(.330, .358), under(nz.x + .010, .362, .040), nz - nn * .017 + X * .010]; mid_ = [nz - nn * .017 - X * .010, under(nz.x - .010, .362, .040), under(.12, .356), under(0, .354), under(-.12, .356), under(-nz.x + .010, .362, .040), V((-nz.x, nz.y, nz.z)) - V((-nn.x, nn.y, nn.z)) * .017 + X * .010]
    one('li_wash_hood_hose', tube(smooth_path(hh, 8), .0030, 'rubber', 12), tube(smooth_path(mid_, 8), .0030, 'rubber', 12), cyl(hh[0] + V((0, .010, 0)), hh[0] - V((0, .012, 0)), .0044, 'white_plastic', 14, bevel=.0006), *[box(under(x, .356, .036), (.012, .010, .008), 'black_plastic', .001) for x in (.42, .10, -.10)])
    M = frame(nz, nn, up=(0, 1, 0)); lr('li_wash_nozzle', *[turned(q, M) for q in (loft([[V((a, h, b)) for a, b in rrect(w, d, .32)] for h, w, d in ((0, .0130, .0160), (.0022, .0136, .0166), (.0034, .0162, .0200), (.0068, .0166, .0204), (.0098, .0150, .0186), (.0114, .0112, .0140))], 'black_plastic'), cyl((0, -.014, 0), (0, .0005, 0), .0052, 'black_plastic', 20, bevel=.0005), box((.0060, -.0050, 0), (.0040, .008, .0030), 'black_plastic', .0006, rot=Matrix.Rotation(.35, 3, 'Z')), box((-.0060, -.0050, 0), (.0040, .008, .0030), 'black_plastic', .0006, rot=Matrix.Rotation(-.35, 3, 'Z')), cyl((-.010, -.0165, 0), (.010, -.0165, 0), .0032, 'black_plastic', 14, bevel=.0005), *[ball_((x, .0066, .0094), .0017, 'steel') for x in (-.0030, .0030)])])
    # stone shield over the tank
    g = []
    for z, k in ((.234, .90), (.244, 1), (.300, 1), (.360, .98)): g.append(tuck([V((c.x + .084 * sin(t) * k, c.y + .006 + .084 * k * cos(t), z + up_)) for t in [-.55 + 2.75 * i / 14 for i in range(15)]], .0180))
    one('li_wash_shield', sheet(g, .0018, 'black_plastic', subdiv=1), *[tube([g[i][j] * .985 + V((c.x, c.y, g[i][j].z)) * .015 for j in range(1, 14)], .0014, 'black_plastic', 8) for i in (2,)], *[bolt(g[2][j] + (g[2][j] - V((c.x, c.y + .006, g[2][j].z))).normalized() * .0012, (g[2][j] - V((c.x, c.y + .006, g[2][j].z))), .006, .010, 'zinc_yellow') for j in (2, 12)])
def ball_(c, r, m): return lathe([(r * -cos(pi * i / 8), r * sin(pi * i / 8)) for i in range(9)], c, Y, 14, m)

def horn():
    c = V((-.200, -.545, .495)); zt = min(.628, float(skin.top_z(.2, -.52)) - .034) - .0036; f = V((0, -.94, -.34)).normalized(); K = 'black_paint'; n = 48
    one('li_horn_shell', lathe([(-.034, 0), (-.034, .0180), (-.030, .0225), (-.012, .0235), (-.010, .0300), (-.006, .0420), (-.0015, .0440), (-.0015, .0465), (.0005, .0465), (.0005, .0415), (-.004, .0405), (-.0085, .0290), (-.0105, .0215), (-.029, .0205), (-.032, .0170), (-.032, 0)], c, f, 64, K))
    one('li_horn_diaphragm', lathe([(-.0010, .0455), (-.0018, .0400), (-.0002, .0360), (-.0018, .0320), (-.0008, .0200), (-.0008, .0040), (-.0014, .0040), (-.0014, .0200), (-.0024, .0320), (-.0008, .0360), (-.0024, .0400), (-.0016, .0455)], c, f, 64, 'steel', closed=True), cyl(c - f * .0200, c + f * .0040, .0042, 'steel', 18, bevel=.0005))
    gr = [lathe([(.0006, .0462), (.0016, .0470), (.0060, .0440), (.0105, .0330), (.0115, .0180), (.0125, .0100), (.0125, .0008), (.0113, .0008), (.0113, .0100), (.0103, .0180), (.0093, .0325), (.0050, .0428), (.0006, .0445)], c, f, 64, K, closed=True)]; Mx = frame(c, f, up=(0, 0, 1)); g0 = gr[0]
    g0 = cut(g0, [turned(box((.0300 * cos(t), .008, .0300 * sin(t)), (.018, .020, .0055), K, .0015, rot=Matrix.Rotation(-t, 3, 'Y')), Mx) for t in [TAU * i / 12 for i in range(12)]]); one('li_horn_grille', g0, *[turned(cyl((.0450 * cos(t), -.0035, .0450 * sin(t)), (.0450 * cos(t), .0022, .0450 * sin(t)), .0022, 'zinc', 12, bevel=.0004), Mx) for t in [TAU * i / 6 + .26 for i in range(6)]])
    one('li_horn_coil', lathe([(-.0290, .0055), (-.0290, .0185), (-.0130, .0185), (-.0130, .0055)], c, f, 40, 'copper', closed=True), *[ring(c - f * d, f, .0200, .0052, .0014, 'white_plastic', 40, .0003) for d in (.0300, .0120)]); one('li_horn_points', turned(box((.013, -.0095, 0), (.014, .0010, .006), 'copper', .0002), Mx), turned(box((.013, -.0115, 0), (.016, .0010, .006), 'copper', .0002), Mx), turned(cyl((.008, -.0118, 0), (.008, -.0085, 0), .0018, 'brass', 14, bevel=.0003), Mx)); b = c - f * .034
    one('li_horn_terminals', *connector(b - f * -.001 + V((.010, 0, -.006)), -f, .016, .010, .013, [(-.22, 0), (.22, 0)], 'black_plastic'), cyl(b + V((-.010, 0, -.006)) + f * .002, b + V((-.010, 0, -.006)) - f * .005, .0034, 'brass', 6, bevel=.0004))
    s1 = b - f * .0005; pts = [s1 + V((0, 0, .000)), s1 - f * .002 + V((0, 0, .030)), s1 + V((0, .010, .055)), V((c.x, -.5080, zt - .012)), V((c.x, -.4990, zt - .0005)), V((c.x, -.4850, zt))]; one('li_horn_bracket', *[loft([[p + X * a + (t_.cross(X)).normalized() * h for a, h in rrect(.018, .0018, .2)] for p, t_ in [(q[i], (q[min(len(q) - 1, i + 1)] - q[max(0, i - 1)]).normalized()) for i in range(len(q))]], 'zinc_yellow') for q in (smooth_path(pts, 6), smooth_path([p - f * .0019 for p in pts[:3]], 5))]); one('li_horn_bolts', bolt(V((c.x, -.4930, zt + .0036)), Z, .008, .018, 'zinc_yellow'), nut(s1 - f * .0036, -f, .008, 'zinc_yellow'))

ANT = [.600, 2.400, .867]
LEAN, DRUM, MOTOR = [-.03, .06, 1], [.004, .040, -.004], [(0, .030, .030), (0, .55, .83)]
def antenna():
    b = V(tuple(skin.nearest([ANT])[0])); b.x = -b.x; nn = V(tuple(skin.normal_at([[-b.x, b.y, b.z]])[0])); nn.x = -nn.x; a = V(LEAN).normalized(); print('antenna', [round(float(x), 4) for x in b], [round(float(x), 4) for x in a])
    one('li_ant_base', lathe([(-.0015, .0105), (-.0015, .0160), (.0010, .0165), (.0060, .0135), (.0120, .0090), (.0140, .0075), (.0140, .0050), (-.0015, .0050)], b, (a + nn).normalized(), 40, 'black_plastic', closed=True)); one('li_ant_gasket', ring(b - nn * .0010, nn, .0170, .0100, .0018, 'rubber', 40, .0005)); one('li_ant_nut', ring(b + a * .0165, a, .0088, .0048, .0065, 'chrome', 6, .0006), ring(b + a * .0128, a, .0098, .0048, .0014, 'chrome', 32, .0003))
    R = (.0040, .0031, .0022, .0013); L = .177; top = .019
    for i, r in enumerate(R[:3]): one('li_ant_mast_%d' % (i + 1), lathe([(top - .001 * i - L, r - .0006), (top - .001 * i - L, r), (top - .0015 + .0012 * i, r), (top + .0012 * i, r - .0003), (top + .0012 * i, r - .0006)], b, a, 24, 'chrome', closed=True))
    one('li_ant_mast_4', cyl(b + a * (top - L), b + a * (top + .0055), .0013, 'chrome', 16), lathe([(top + .0040, 0), (top + .0042, .0020), (top + .0060, .0034), (top + .0080, .0036), (top + .0100, .0026), (top + .0108, 0)], b, a, 24, 'chrome'))
    one('li_ant_tube', lathe([(-.177, .0062), (-.177, .0085), (-.020, .0085), (-.016, .0098), (-.004, .0098), (-.004, .0062)], b, a, 32, 'black_plastic', closed=True), lathe([(-.194, .0040), (-.194, .0100), (-.162, .0105), (-.160, .0086), (-.160, .0084), (-.177, .0084), (-.179, .0040)], b, a, 32, 'black_plastic', closed=True))
    e = b - a * .194; dc = e + V(DRUM); one('li_ant_drum', cyl(dc - X * .0140, dc + X * .0140, .0400, 'black_plastic', 56, bevel=.003), cyl(dc - X * .0170, dc - X * .0140, .0120, 'black_plastic', 32, bevel=.001), box(e + V((.004, .006, .006)), (.022, .022, .026), 'black_plastic', .002), *[box(dc + V((.0150, .030 * cos(t), .030 * sin(t))), (.0020, .012, .0020), 'black_plastic', .0004, rot=Matrix.Rotation(t, 3, 'X')) for t in [TAU * i / 8 for i in range(8)]])
    m0 = dc + V(MOTOR[0]); one('li_ant_motor', lathe([(-.004, .0170), (0, .0175), (.056, .0175), (.060, .0150), (.062, .0070), (.066, .0060), (.066, 0), (.058, 0), (.056, .0160), (-.004, .0160)], m0, MOTOR[1], 40, 'zinc')); one('li_ant_cable', tube([b - a * .158, b - a * .184, e + V((.002, .004, .004))] + [dc + V((0, .0300 * cos(t), .0300 * sin(t))) for t in [pi - .3 + TAU * i / 24 for i in range(60)]], .0011, 'white_plastic', 6))
    one('li_ant_bracket', plate(round_poly([(-.020, -.014), (.050, -.014), (.050, .014), (-.020, .014)], .004), .0022, dc + V((.0165, .010, .030)), (0, 1, 0), (0, 0, 1), holes=[(.038, 0, .0035)], material='zinc_yellow', bevel=.0005), bolt(dc + V((.0178, .048, .030)), X, .006, .014)); one('li_ant_plug', *connector(dc + V((-.0165, .008, -.012)), (-.5, -.6, 0), .016, .010, .014, [(-.25, 0), (0, 0), (.25, 0)], 'white_plastic'))
if do('wipers'): wipers()
if YEAR < 1994 or YEAR >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lights_1990.py')).read(), 'lights_1990.py', 'exec'))
if do('rest'):
    washer(); horn()
    if YEAR < 1994: tank_right()
    mast_fixed() if YEAR < 1992 else antenna()
if YEAR >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lights_nb.py')).read(), 'lights_nb.py', 'exec'))

if os.environ.get('LI_CHECK'):                                                 # which pieces stand outside the painted skin, and how far (mm)
    for k, o in PARTS.items():
        co = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]); co = co[::max(1, len(co) // 400)]; co[:, 0] = abs(co[:, 0]); q = skin.nearest(co); d = ((co - q) * skin.normal_at(co)).sum(1); i = int(d.argmax())
        if d[i] > .0015: print('OUT', k, round(float(d[i]) * 1000, 1), co[i].round(3).tolist())
export('lights')
