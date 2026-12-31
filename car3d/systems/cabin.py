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
    def __init__(s, at, tilt=0, u=(-1, 0, 0), v=None):
        t = math.radians(tilt); s.at = V(at); s.u = V(u).normalized(); s.v = V(v).normalized() if v else V((0, -math.sin(t), math.cos(t))); s.w = s.u.cross(s.v).normalized()
    def p(s, a, b, d=0): return s.at + s.u * a + s.v * b + s.w * d
    def sub(s, a, b, d=0, rot=0): t = math.radians(rot); return Frame(s.p(a, b, d), u=s.u * math.cos(t) + s.v * math.sin(t), v=s.v * math.cos(t) - s.u * math.sin(t))
    def plate(s, outline, thick, d=0, material='black_plastic', holes=(), bevel=.0008, seg=2): return plate(outline, thick, s.p(0, 0, d), s.u, s.v, holes, material, bevel, 'pl', seg)
    def text(s, t, a, b, size, d=0, material='gauge_mark', depth=0, align='CENTER'): return text(t, s.p(a, b, d), size, s.u, s.v, depth, material, 'tx', align)
    def cyl(s, a, b, d0, d1, r, material='black_plastic', seg=32, bevel=.0006, r2=None): return cyl(s.p(a, b, d0), s.p(a, b, d1), r, material, seg, 'cy', bevel, r2)
    def lathe(s, prof, a=0, b=0, d=0, material='black_plastic', seg=48, closed=False): return lathe([(x + d, r) for x, r in prof], s.p(a, b), s.w, seg, material, 'la', closed)
    def quads(s, Q, d, material='gauge_mark'):
        vs, fs = [], []
        for q in Q: fs.append(tuple(range(len(vs), len(vs) + len(q)))); vs += [s.p(a, b, d) for a, b in q]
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
    for d in (u, w): e = a.cross(d); o.append(new('x', [t + d * i * r * .55 + e * j * r * .12 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], 'rubber'))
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
_t, _b = V((0, .8369, .8146)), V((0, .9470, .5420)); PL = (_t - _b).length
N = Frame(_b, v=_t - _b)                                         # centre panel; b runs from the lower edge of the CD player's slot upwards
YF = lambda x: WS_BASE[1] + .028 + (.735 - WS_BASE[1]) * (abs(x) / .66) ** 1.9      # front edge, follows the windscreen's foot

# --- the padded upper dash as a surface S(x, b), b = 0 at the windscreen, .45 at the lower seam
R_C = [(.700, .860), (.765, .851), (.806, .838), (.828, .815), (.836, .765), (.848, .710), (.856, .655)]      # heights: Mazda's side elevation and one frontal photo solved for its camera
R_P = [(.700, .858), (.765, .841), (.815, .805), (.845, .764), (.878, .722), (.876, .684), (.856, .653)]
R_O = [(.775, .815), (.812, .806), (.848, .792), (.874, .769), (.892, .732), (.888, .692), (.858, .653)]
R_E = [(.785, .812), (.824, .804), (.867, .789), (.895, .767), (.908, .732), (.904, .690), (.870, .651)]
R_F = [(.782, .806), (.814, .798), (.850, .786), (.878, .765), (.893, .732), (.888, .692), (.860, .651)]
def st(x, R, k=0): return [x] + [v for y, z in R for v in (y + k, z)]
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
        e = .002; t1 = pos(x + e, b) - pos(x - e, b); t2 = pos(x, b + e) - pos(x, b - e); n = t2.cross(t1).normalized(); n = n if n.y + n.z > 0 else -n
        return pos(x, b) + n * d
    return f
S = surf(rows)
def hit(f, x, F, s, hi=.45, lo=.04):
    """b at which the surface, seen along the frame's axis, has the height s in frame F."""
    b = hi; g = lambda b: (f(x, b) - F.at).dot(F.v) - s; g0 = g(b)
    while b > lo:
        b1 = b - .003; g1 = g(b1)
        if g0 <= 0 <= g1: return b1 + .003 * g1 / (g1 - g0 + 1e-12)
        b, g0 = b1, g1
    return hi if g(hi) > 0 else lo
# lower dash, below the seam
LOW_P = [(.856, .655), (.864, .642), (.858, .604), (.838, .566), (.804, .532), (.770, .510)]
LOW_D = [(.858, .655), (.888, .641), (.890, .614), (.852, .578), (.792, .538), (.738, .503)]
LOW_F = [(.856, .655), (.872, .643), (.874, .618), (.868, .598), (.858, .586), (.848, .580)]
LOWT = [st(-.630, LOW_P, .012), st(-.585, LOW_P, .005), st(-.20, LOW_P), st(-.12, LOW_P), st(.12, LOW_D, -.006), st(.30, LOW_D), st(.426, LOW_D), st(.446, LOW_F), st(.590, LOW_F), st(.630, LOW_F, .008)]
def lrows(x): q = table(LOWT, x); return [(q[2 * i], q[2 * i + 1]) for i in range(6)]
L = surf(lrows)                                                   # b 0 .. .25

def panel_outline(e=0):
    """Edge of the centre panel in frame N, clockwise from the lower left; e = grow."""
    P = [(-.111, -.008), (.111, -.008), (.122, .20), (.118, PL), (-.118, PL), (-.122, .20)]; Q = round_poly(P, [.004, .004, .3, .088, .088, .3], 10)
    if e: c = V((0, .14, 0)); Q = [((a + math.copysign(e, a)) if abs(a) > .001 else a, b + (e if b > .14 else -e)) for a, b in Q]
    return Q

TR = lambda y: lerp(.4860, .4785, (y - 1.0) / .5) if y > 1 else lerp(.4910, .4860, (y - .82) / .18)       # roof of the tunnel (JOINTS.md)
# D shaped loop of the meter hood and cluster: half width, top, bottom, height of the widest point
def dloop(hw, top, bot, v0, n=112, lo=5.0, up=2.15, notch=0):
    o = []
    for k in range(n):
        t = TAU * k / n; c, s_ = math.cos(t), math.sin(t); p = up if s_ >= 0 else lo; q = lambda z: math.copysign(abs(z) ** (2 / p), z); a = hw * q(c); b = v0 + ((top - v0) if s_ >= 0 else (v0 - bot)) * q(s_)
        if notch and s_ < 0 and b < v0 - (v0 - bot) * .5: b += notch * ss((.088 - abs(a)) / .016)
        o.append((a, b))
    return o
WIN = (.168, .073, -.0545, -.025)

def g_dash():
    # upper pad: one skin with the openings for the centre panel, the cluster and the air bag, bent over the surface
    co = [(-a, hit(S, -a, N, b)) for a, b in panel_outline(.0025) if b > .12]; co = [p for p in co if p[1] < .4495]; co.sort(key=lambda p: -p[0])
    hp = [(-a + C.at.x, b) for a, b in dloop(.180, .083, -.143, -.06) if b > -.090]; hd = [(x, hit(S, x, C, b)) for x, b in hp]; hd.sort(key=lambda p: -p[0])
    out = [(-.629, .012), (-.629, .0), (.629, 0), (.629, .45), (hd[0][0], .45)] + hd + [(hd[-1][0], .45), (co[0][0], .45)] + co + [(co[-1][0], .45), (-.629, .45)]
    bag = [(-x, b) for x, b in round_poly([(.190, .126), (.515, .134), (.530, .306), (.206, .312)], [.05, .06, .03, .03], 9)]
    slots = []
    for sx in (1, -1):
        for k in range(16): x0 = sx * (.062 + k * .0225); slots.append(rr(min(x0, x0 + sx * .019), .078, max(x0, x0 + sx * .019), .0875, .002, 2))
    pad = wrap(flat(out, .0045, -.00225, [bag] + slots + [onto(S, vent_f(sx), circ(.0375, n=48), .577 * sx, .328) for sx in (1, -1)] + [onto(S, vent_d(sx), DEM(.001), .574 * sx, .222) for sx in (1, -1)], bevel=.0016, seg=1), S, .0150, .0120, [sx * q for sx in (1, -1) for q in (.6055, .6085, .6110, .6135, .6160, .6180, .6200, .6220, .6240, .6260, .6275)])
    o = [pad, wrap(flat([(x + (.010 if x > -.36 else -.010), b + (.010 if b > .22 else -.010)) for x, b in bag], .0014, -.0065, [[(x - (.012 if x > -.36 else -.012), b - (.012 if b > .22 else -.012)) for x, b in bag]], 'black_plastic', .0003, 1), S, .012, .010)]
    # dish round the outer vents
    for sx in (1, -1): F = vent_f(sx); o.append(F.lathe([(.004, .0385), (.0015, .0378), (-.004, .0368), (-.016, .036), (-.016, .0375), (-.004, .0385)], material='vinyl_dash', closed=True))
    # rolled edge round the centre opening
    o.append(tube([S(x, b, -.0015) for x, b in co if b < .447], .0038, 'vinyl_dash', 10))
    # ends of the pad: closed down to the seam
    for sx in (1, -1): x = .6285 * sx; ring_ = [S(x, .45 * k / 40, -.001) for k in range(41)]; m = V((x, .81, .730)); o.append(new('e', ring_ + [m], [(k, k + 1, 41) for k in range(40)] + [(40, 0, 41)], 'vinyl_dash'))
    part('ca_dash_pad', *o)
    # defroster grille ribs are in the skin; the cap over the middle fixing bolt sits between the two slots
    part('ca_dash_hole_cover', wrap(flat(rr(-.022, .060, .022, .084, .006), .003, .0012, material='black_plastic', bevel=.001), S, .01, .01))
    # lower dash, driver's side, with three switch openings and the bonnet lever's recess
    ho = [rr(c - .0295, .034 - .0185, c + .0295, .034 + .0185, .008) for c in SWX]
    outl = [(.6295, .001), (.4365, .001), (.4365, .072), (.420, .13), (.432, .232), (.450, .248), (.618, .248), (.6295, .20)]
    lo = wrap(flat(outl, .003, -.0015, ho + [rr(.535, .206, .605, .232, .004)], bevel=.0012), L, .012, .010)
    F = Frame(L(.57, .219), 20); rec = join([F.plate(rr(-.036, -.012, .036, .013, .004), .0015, -.022, bevel=.0004, material='black_plastic')] + [box(F.p(s * .0355, 0, -.011), (.0015, .024, .028), 'black_plastic', .0003) for s in (-1, 1)])
    side = lambda sx, R, fy: new('s', [p for k in range(26) for p in (V((sx * .6555, *cr(R(sx * .655), 5 * k / 25))), V((sx * .6555, fy, cr(R(sx * .655), 5 * k / 25)[1])))], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(25)], 'black_plastic')
    part('ca_dash_lower_l', lo, rec, wrap(flat([(.446, .004), (.427, .004), (.427, .070), (.411, .13), (.423, .234), (.443, .234), (.431, .13), (.446, .074)], .0012, -.0050, material='black_plastic', bevel=0), L, .02, .015))
    # end panels beside the doors with the two bolt covers each
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        F = Frame((sx * .6305, 0, 0), u=(0, -sx, 0), v=(0, 0, 1)); q = -sx; ol = [(.760, .788), (.800, .792), (.848, .781), (.874, .762), (.891, .732), (.886, .690), (.862, .655), (.866, .620), (.846, .582) if sx > 0 else (.838, .566), (.818, .560) if sx > 0 else (.782, .512), (.758, .555), (.757, .620)]
        ol = round_poly([(q * y, z) for y, z in ol], .012, 4); hs = [round_poly([(q * .765, a), (q * .795, a), (q * .795, a + .045), (q * .765, a + .045)], .003, 3) for a in (.575, .700)]
        part('ca_dash_end_' + n_, F.plate(ol, .003, -.0015 , 'black_plastic', hs, .0008))
        for k, a in enumerate((.700, .575)): part(f'ca_dash_side_cover_{n_}{k + 1}', F.plate(round_poly([(q * 0.7655, a + .0005), (q * 0.7945, a + .0005), (q * 0.7945, a + .0445), (q * 0.7655, a + .0445)], .003, 3), .003, .0008, 'black_plastic', bevel=.001), F.plate(round_poly([(q * 0.7690, a + .004), (q * 0.7910, a + .004), (q * 0.7910, a + .041), (q * 0.7690, a + .041)], .002, 2), .010, -.005, 'black_plastic', [round_poly([(q * 0.7710, a + .006), (q * 0.7890, a + .006), (q * 0.7890, a + .039), (q * 0.7710, a + .039)], .001, 1)], .0003))
    # knee panel under the column (US shape: wide, with a cut-out for the column and three ribs)
    outl = [(.4335, .0535)] + [(STEER[0] + .074 * math.cos(math.radians(a)), .046 + .030 * math.sin(math.radians(a))) for a in range(10, 171, 16)] + [(.2435, .0535), (.262, .13), (.250, .232), (.262, .25), (.420, .25), (.429, .232), (.417, .13)]
    kn = wrap(flat(outl, .003, -.0015, bevel=.0012), L, .012, .010); rb = [wrap(flat(oval(x, .185, .007, .075, 5), .0035, .0004, bevel=.0014), L, .02, .012) for x in (.325, .35, .375)]
    part('ca_lower_panel', kn, *rb, *[screw(L(x, .241, .0005), L(x, .241, 1) - L(x, .241)) for x in (.27, .412)], *[box(L(x, .06, -.008), (.008, .016, .010), 'black_plastic', .001) for x in (.262, .424)])
    # right of the column: mirror switch and lighter
    outl = [(.2435, .001), (.1235, .001), (.1235, .120), (.150, .118), (.215, .085), (.2435, .055)]
    F = LT(); lo = wrap(flat(round_poly(outl, [.002, .002, .002, .02, .06, .01], 6), .003, -.0015, [rr(.196, .013, .2385, .051, .007), onto(L, F, circ(.0195, n=40), .157, .034)], bevel=.0012), L, .012, .010); part('ca_dash_lower_c', lo)
    # right of the centre panel: coin pocket and the side wall down to the tunnel
    outl = [(-.1235, .001), (-.206, .001), (-.206, .05), (-.200, .10), (-.170, .150), (-.160, .235), (-.1235, .235)]; pk = [(-.140, .016), (-.196, .014), (-.190, .056), (-.148, .056)]
    F = Frame(L(-.168, .036), 5); a = wrap(flat(round_poly(outl, .003, 3), .003, -.0015, [round_poly(pk, .003, 3)], bevel=.0012), L, .012, .010)
    pc = [[F.p(-(x + .168), .036 - b, d) for x, b in round_poly([(lerp(-.168, x, k), lerp(.036, b, k)) for x, b in pk], .003, 3)] for d, k in ((-.001, 1), (-.028, .82))]; part('ca_dash_lower_r', a, wrap(flat([(-.186, .105), (-.175, .165), (-.190, .243), (-.170, .243), (-.158, .165), (-.170, .105)], .0012, -.0055, material='black_plastic', bevel=.0002, seg=1), L, .010, .010), loft([pc[0], pc[1]], 'black_plastic', cap=False), new('b', pc[1], [tuple(range(len(pc[1])))], 'black_plastic'))
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        F = Frame((sx * .1145, 0, 0), u=(0, -sx, 0), v=(0, 0, 1)); q = -sx; pl = [(.775, .628), (.838, .628), (.905, .560), (.945, .522), (.948, .4925), (.800, .4945), (.766, .512)]
        part('ca_centre_side_' + n_, F.plate(round_poly([(q * y, z) for y, z in pl], .006, 4), .003, 0, 'black_plastic', [(q * .868, .528, .008)]), F.plate(round_poly([(q * .845, .510), (q * .891, .510), (q * .891, .546), (q * .845, .546)], .004, 3), .003, .003, 'black_plastic', bevel=.001))
    frame()

SWX = (.5945, .5325, .4705)                                       # cruise, dimmer, rear defroster
def vent_f(sx): x = .577 * sx; b = .328; p = S(x, b); return Frame(p, 15)
def DEM(e=0): return round_poly([(-.030 - e, -.016 - e), (.026 + e, -.018 - e), (.031 + e, .004), (.018, .018 + e), (-.012, .016 + e), (-.031 - e, .003)], [.007, .008, .01, .008, .014, .01], 5)
def vent_d(sx):
    x = .574 * sx; b = .222; e = .004; p = S(x, b); n = (S(x, b, 1) - p).normalized(); u = V((-sx, 0, 0)); u = (u - n * u.dot(n)).normalized(); f = Frame(p, u=u, v=n.cross(u)); f.w = n; return f
def LT(): return Frame(L(.157, .034), 6)

def frame():
    """Steel frame inside the dash: bent tube, end plates, the U shaped centre bracket, the two straps for the air bag, the column brackets."""
    Pa = spath([(-.614, .825, .765), (-.55, .787, .748), (-.40, .763, .738), (-.24, .765, .735), (-.15, .775, .722), (-.07, .780, .702), (.07, .780, .702), (.15, .770, .722), (.22, .748, .738), (.35, .738, .740), (.52, .752, .748), (.614, .825, .765)], 9); o = [tube(Pa, .0175, 'zinc_yellow', 18)]
    for sx in (1, -1):
        F = Frame((sx * .6225, 0, 0), u=(0, -sx, 0), v=(0, 0, 1)); q = -sx; pl = round_poly([(q * y, z) for y, z in [(.800, .815), (.845, .815), (.862, .755), (.850, .600), (.788, .595), (.786, .70)]], .008, 4)
        o += [cyl((sx * .6215, .7935, z), (sx * .6400, .7935, z), .0055, 'zinc_yellow', 18) for z in (.735, .655)]            # spacers to the body side
        o += [F.plate(pl, .0025, 0, 'zinc_yellow', [(q * .825, .7595, .006), (q * .825, .6345, .006), (q * .828, .69, .008)], .0004), box((sx * .6105, .7885, .713), (.025, .0025, .225), 'zinc_yellow', .001), box((sx * .6105, .848, .690), (.025, .0025, .17), 'zinc_yellow', .001)]
    for sx in (1, -1):                                             # legs of the centre bracket
        q = [V((sx * .104, .775, .735)), V((sx * .106, .815, .640)), V((sx * .106, .905, .540))]; w = V((0, .017, .009))
        o += [loft([[p - w, p + w, p + w + V((sx * .0025, 0, 0)), p - w + V((sx * .0025, 0, 0))] for p in smooth_path(q, 6)], 'zinc_yellow'), loft([[p - w * 1.0 - V((sx * .016, 0, 0)), p - w - V((0, 0, 0)), p - w + V((0, .002, .001)), p - w + V((-sx * .016, .002, .001))] for p in smooth_path(q, 6)], 'zinc_yellow')]
    o += [box((s * .0875, .905, .5310), (.043, .035, .0025), 'zinc_yellow', .001) for s in (-1, 1)] + [box((s * .0875, .888, .5370), (.043, .0025, .014), 'zinc_yellow', .001) for s in (-1, 1)]
    for x in (-.41, -.27): o += [box((x, .772, .7615), (.030, .066, .0028), 'zinc_yellow', .001), box((x, .748, .752), (.026, .0028, .020), 'zinc_yellow', .001), box((x, .776, .752), (.026, .0028, .020), 'zinc_yellow', .001)]
    for x in (.29, .41): o.append(sweep(fillet_path([(x, .737, .757), (x, .757, .750), (x, .765, .727), (x, .785, .724)], .008), (.024, .0028), 'zinc_yellow', 12, up=(0, .5, 1), p=8))
    o.append(box((.35, .782, .7225), (.15, .030, .0025), 'zinc_yellow', .001)); D = (0, -.045, -.037); [move(x, D) for x in o]
    part('ca_dash_frame', *o)
    b = [bolt((s * .1095, .905, .545), (s, 0, 0), .010, .020, 'zinc_yellow') for s in (1, -1)] + [bolt((s * .6240, .825, z), (s, 0, 0), .006, .016, 'zinc_yellow') for s in (1, -1) for z in (.7595, .6345)]; [move(x, D) for x in b]; b += [bolt((0, YF(0) + .055, .8495), (0, 0, 1), .006, .016, 'zinc_yellow')]
    part('ca_dash_bolts', *b)

# --- round eyeball vents
def eyeball(F, turn=0):
    r = .0355; o = [F.lathe([(-.014, r - .001), (-.004, r - .0002), (.0015, r), (.0035, r - .0012), (.0042, r - .0032), (.003, r - .006), (-.001, r - .0085), (-.010, r - .0095), (-.026, r - .0075), (-.030, r - .006), (-.030, r - .0045), (-.014, r - .003)], closed=True, seg=56)]
    G = F.sub(0, 0, -.006, turn); R = .0262
    o.append(G.lathe([(.0045, R * .93), (.0048, R * .97), (.0030, R * 1.0), (-.004, R * 1.02), (-.014, R * .97), (-.022, R * .83), (-.022, R * .80), (-.013, R * .93), (-.003, R * .95)], material='black_plastic_gloss', closed=True, seg=56))
    for k in range(4):                                           # curved bars and the deep blades behind them
        t = k * TAU / 4; c, s_ = math.cos(t), math.sin(t); P = [(R * .94 * q, .0045 + .003 * (1 - q * q)) for q in (0, .25, .5, .75, 1)]
        o.append(tube([G.p(c * a, s_ * a, d) for a, d in P], .0009, 'black_plastic_gloss', 8)); o.append(loft([[G.p(c * R * .9 * i - s_ * j * .0006, s_ * R * .9 * i + c * j * .0006, d) for i, j in ((0, -1), (1, -1), (1, 1), (0, 1))] for d in (.004, -.016)], 'black_plastic'))
    o += [tube([G.p(math.cos(TAU * k / 40) * R * .55, math.sin(TAU * k / 40) * R * .55, .0062) for k in range(40)], .0009, 'black_plastic_gloss', 8, closed=True), G.lathe([(-.006, .0028), (.0075, .0030), (.0105, .0026), (.0112, .0014), (.0114, 0)], material='black_plastic_gloss', seg=20)]
    o.append(G.lathe([(-.016, R * .56), (.003, R * .56), (.003, R * .52), (-.016, R * .52)], material='black_plastic', closed=True, seg=40)); return join(o)

def g_duct():
    part('ca_vent_l', eyeball(vent_f(1), 6)); part('ca_vent_r', eyeball(vent_f(-1), 40)); part('ca_vent_cl', eyeball(N.sub(-VA, VB), 8)); part('ca_vent_cr', eyeball(N.sub(VA, VB), 45))
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        F = vent_d(sx); ol = DEM(.0025); il = DEM(-.004); o = [F.plate(ol, .004, .0008, 'black_plastic', [il], .0013, 3), F.plate(DEM(-.0005), .014, -.007, 'black_plastic', [DEM(-.003)], .0004, 1)]
        for k in range(6): b = -.0125 + k * .0052; o.append(box(F.p(0, b, -.0035), (.0015, .0015, .0015), 'black_plastic', 0)); o.append(loft([[F.p(a, b + .0016 + a * .06, -.001), F.p(a, b + .0026 + a * .06, -.001), F.p(a, b - .0010 + a * .06, -.009), F.p(a, b - .0020 + a * .06, -.009)] for a in ((-.0275, .0275) if k < 4 else (-.021, .021) if k < 5 else (-.011, .016))], 'black_plastic'))
        part('ca_demister_' + n_, *o)
    pb = 'black_plastic'
    # centre duct: from the heater's top outlet to the two middle vents, with a neck on each side
    o = [loft([[V((a, y, z)) for a, z in rr(-w, z0, w, z1, .008)] for y, w, z0, z1 in ((.7085, .100, .700, .768), (.735, .099, .700, .774), (.760, .096, .700, .774), (.780, .093, .700, .752))], pb)]
    for sx in (-1, 1):
        F = N.sub(sx * VA, VB); o.append(F.lathe([(-.028, .033), (-.034, .0335), (-.050, .030), (-.062, .028), (-.062, .0262), (-.050, .0282), (-.034, .0317), (-.028, .0315)], material=pb, closed=True)); o.append(ring((sx * .104, .742, .736), (1, 0, 0), .026, .0225, .016, pb, 32))
    o += [box((0, .7065, .734), (.204, .004, .070), 'gasket', .0015)]; part('ca_duct_centre', *o)
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        F = vent_f(sx); e = F.p(0, 0, -.034); e2 = F.p(0, 0, -.060); y = .700 if sx > 0 else .700
        P = [(.100, .742, .736), (.130, .738, .744), (.175, .722, .768), (.24, .696, .790), (.38, .688, .798), (.49, .705, .784), (.550, .765, .772), e2, e] if sx > 0 else [(-.100, .742, .736), (-.130, .735, .752), (-.170, .700, .795), (-.235, .664, .822), (-.38, .660, .822), (-.480, .680, .806), (-.548, .755, .776), e2, e]; Q = [(.044, .044), (.046, .044), (.052, .036), (.052, .030), (.052, .030), (.054, .032), (.054, .042), (.056, .056), (.060, .060)]
        part('ca_duct_' + n_, sweep(spath(P, 5), ssec(Q, 5), pb, 22, wall=.0014), ring(e, F.w, .0315, .0290, .006, pb, 36), box((sx * .32, .686 if sx > 0 else .660, .8135 if sx > 0 else .8375), (.014, .010, .006), pb, .001))
        # defroster nozzle under the long slot, and the side window duct that branches from its end
        X = [.055 + k * .034 for k in range(11)]; top = [S(sx * x, .083, -.0055) for x in X]; mid = V((sx * .15, .574, .8345)); Ls = []
        for f, wd, hw in ((0, .0085, 1), (.35, .012, .8), (.8, .017, .32), (1, .021, .13)):
            row = [p.lerp(V((lerp(mid.x, p.x, .13 if f == 1 else hw), mid.y + .02 * (f < 1) * (1 - f), mid.z)), f) if f else p for p in top]; Ls.append([p + V((0, -wd, 0)) for p in row] + [p + V((0, wd, 0)) for p in row[::-1]])
        o = [loft(Ls, pb, cap=False), sweep(spath([mid + V((0, 0, .004)), (sx * .138, .567, .8375), (sx * .105, .562, .8375), (sx * .060, .558, .8375)], 5), (.046, .012), pb, 20, wall=.0014, p=2.4)]
        part('ca_duct_defrost_' + n_, *o)
        F = vent_d(sx); a = S(sx * .392, .083, -.018) + V((0, .010, -.002)); b = F.p(0, 0, -.020); part('ca_duct_demist_' + n_, sweep(spath([a, a + V((sx * .05, .012, -.004)), (sx * .51, .722, .812), b + V((-sx * .012, -.02, -.012)), b, F.p(0, 0, -.008)], 5), ssec([(.022, .016), (.026, .016), (.034, .018), (.042, .024), (.050, .030), (.052, .032)], 5), pb, 16, wall=.0012))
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
    for a, b in sc: o.append(C.lathe([(0, .0021), (.0008, .0019), (.0012, .0012), (.0012, 0)], a, b, FACE, 'black_paint', 14)); o.append(C.quads([[(a - .0014, b - .0003), (a + .0014, b - .0003), (a + .0014, b + .0003), (a - .0014, b + .0003)], [(a - .0003, b - .0014), (a + .0003, b - .0014), (a + .0003, b + .0014), (a - .0003, b + .0014)]], FACE + .0013, 'steel'))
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
    o.append(loft([[C.p(a, b, d) for a, b in Lp] for d in (-.0040, -.0245)], 'black_plastic', cap=False)); part('ca_cluster_mask', *o)
    # clear window: slightly bulged, inside its frame; hole for the trip knob
    wn = dloop(WIN[0] - .0004, WIN[1] - .0004, WIN[2] + .0004, WIN[3], 96); g = flat([(a, b) for a, b in wn], .0014, 0, [(*KN, .0075)], 'glass_clear', .0002, 1)
    bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.delete(bm, geom=[x for x in bm.faces if x.calc_center_median().z < .0005], context='FACES'); bm.to_mesh(g.data); bm.free()      # one clear skin
    part('ca_cluster_lens', wrap(g, lambda a, b, d: C.p(a, b, .0008 + d + .008 * (1 - (a / WIN[0]) ** 2) * (1 - ((b - .009) / .065) ** 2)), .02, .012), C.plate(dloop(WIN[0] + .0018, WIN[1] + .0018, WIN[2] - .0014, WIN[3], 96), .0026, .0006, 'black_plastic', [wn], .0006, 2))
    # case, printed circuit, lights
    cs = []
    for d, e in ((-.0245, .003), (-.030, .0030), (-.032, .0012), (-.070, -.004), (-.073, -.008)): cs.append([C.p(a, b, d) for a, b in dloop(WIN[0] + e, WIN[1] + e, WIN[2] - e, WIN[3], 96)])
    ca = [loft(cs, 'white_plastic', cap=False), C.plate(dloop(WIN[0] - .008, WIN[1] - .008, WIN[2] + .008, WIN[3], 96), .002, -.073, 'white_plastic', bevel=.0004)]
    for a, b in ((-.150, .040), (.150, .040), (-.10, -.058), (.10, -.058)): ca += [C.plate(rr(a - .010, b - .008, a + .010, b + .008, .003), .003, -.028, 'white_plastic', [(a, b, .0028)], .0005), screw(C.p(a, b, -.0265), C.w, .0045, .014, 'zinc_yellow')]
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
    for k in range(8):                                             # red zone: 7,000 to 8,000 in blocks
        a0, a1 = (interp(RPM, 7000 + k * 125 + j) for j in (12, 113)); r0 = .0385 if k % 2 else .0385; q2.append([polar(TA, r, a0 + (a1 - a0) * i / 3) for r, S_ in ((r0, range(4)), (.0445, range(3, -1, -1))) for i in S_])
    o = dial(TA, .0474, sc=[(TA[0] - .0165, TA[1] - .001), (TA[0] + .0165, TA[1] - .001), (TA[0] - .0205, TA[1] - .0225)]) + [C.quads(Q, m), C.quads(q2, m, 'needle')]
    for k in range(9): p = polar(TA, .0318, interp(RPM, k * 1000)); o.append(C.text(str(k), *p, .0088, m))
    o += [C.text('X1000 RPM', TA[0], TA[1] - .0172, .0050, m)] + movement(TA, .070, .056); part('ca_tach', *o)
    part('ca_tach_needle', *needle(TA, 226, .0405, .0082, .0021, .0185))
    # speedometer with odometer and trip meter windows
    Q, q3 = [], []
    for v in range(0, 141, 5): g = interp(MPH, v); Q.append(tick(SP, g, .0370 if v % 20 == 0 else .0390 if v % 10 == 0 else .0405, .0445, .0022 if v % 20 == 0 else .0017 if v % 10 == 0 else .0009))
    OD, TR = [rr(SP[0] - w, SP[1] + b - .0029, SP[0] + w, SP[1] + b + .0029, .0004, 1) for w, b in ((.0152, .0160), (.0130, -.0145))]
    o = dial(SP, .0474, [OD, TR], [(SP[0] - .0185, SP[1]), (SP[0] + .0115, SP[1])]) + [C.quads(Q, m)]
    for v in range(0, 141, 20): p = polar(SP, .0310 if v in (60, 80) else .0296 if v >= 100 else .0312, interp(MPH, v)); o.append(C.text(str(v), *p, .0078, m))
    for v in range(20, 221, 20): g = interp(MPH, v * .621371); p = polar(SP, .0205, g); o.append(C.text(str(v), *p, .0036, m, 'grey_plastic')); q3 += [tick(SP, g, .0240, .0252, .0007)] + ([tick(SP, interp(MPH, (v + 10) * .621371), .0240, .0249, .0005)] if v < 220 else [])
    o += [C.quads(q3, m, 'grey_plastic'), C.text('km/h', SP[0], SP[1] - .0225, .0042, m, 'grey_plastic'), C.text('MPH', SP[0], SP[1] - .0272, .0058, m), C.text('UNLEADED FUEL ONLY', SP[0], SP[1] - .0338, .0044, m)] + movement(SP, .066, .056) + [C.cyl(*SP, FACE - .034, -.082, .0085, 'cast_alu', 24), C.cyl(*SP, -.082, -.092, .0065, 'zinc', 20)]; part('ca_speedo', *o)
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
        lx, hx = -r * .62, r * .62; o = dial(c, r - .0022, sc=[(c[0] - .0135 * r / .0213, c[1] - .0060), (c[0] + .0125 * r / .0213, c[1] - .0060)]) + [C.quads(Q, m), C.text(L_, c[0] + lx, c[1] + .0045, .0042, m), C.text(H_, c[0] + hx, c[1] + .0045, .0042, m), C.lines(icon, c[0] + ia, c[1] + ib, m, k, .0005)] + movement(c, r * 1.4, r * 1.3, .024, h); return o
    f5 = [(0, 1), (.25, 0), (.5, 1), (.75, 0), (1, 1)]
    part('ca_fuel_gauge', *small('fu', FU, .0213, 'E', 'F', I_FUEL, .0035, .0060, .0062, f5)); part('ca_fuel_needle', *needle(HUB['fu'], SMALL['fu'][0], .0215, .0058, .0017, 0))
    t = small('te', TE, .0213, 'C', 'H', I_TEMP, 0, .0065, .0060, [(0, 1), (1, 1)]); h = HUB['te']; t.append(C.quads([[polar(h, r, SMALL['te'][0] + (SMALL['te'][1] - SMALL['te'][0]) * (k + i) / 24) for r, i in ((.0232, 0), (.0238, 0), (.0238, 1), (.0232, 1))] for k in range(24)], m)); part('ca_temp_gauge', *t); part('ca_temp_needle', *needle(h, SMALL['te'][0], .0205, .0058, .0017, 0))
    part('ca_oil_gauge', *small('oi', OI, .0252, 'L', 'H', I_OIL, .0010, .0035, .0056, [(0, 1), (.36, 0), (.70, 0), (1, 1)])); part('ca_oil_needle', *needle(HUB['oi'], SMALL['oi'][0], .0225, .0066, .0017, 0))
    # warning lamps: dark glass over the windows, the signs, a bulb behind each
    dark = lambda ol, d=-.0030: C.plate(ol, .0010, d, 'black_plastic_gloss', bevel=.0002, seg=1); g = -.0023
    part('ca_lamp_window', dark(SQ)); q = .0092
    lamp('ca_lamp_charge', -.0085, -.0205, I_BATT, .0066, d=g, back=(-q, -.021)); lamp('ca_lamp_brake', .0085, -.0192, I_BRAKE, .0068, [('BRAKE', -.0060, .0032)], d=g, back=(q, -.021)); lamp('ca_lamp_belt', -.0085, -.0375, I_BELT, .0088, d=g, back=(-q, -.0375)); lamp('ca_lamp_mil', .0085, -.0362, I_MIL, .0068, [('CHECK', -.0052, .0028)], d=g, back=(q, -.0375))
    lamp('ca_lamp_beam', 0, .0015, I_HI, .0052, d=g, back=(-.004, .0005), extra=[dark(circ(.0076, 0, .0015))]); lamp('ca_lamp_abs', -.0262, -.0405, None, txt=[('ABS', 0, .0050)], d=g, extra=[dark(circ(.0072, -.0262, -.0405))]); lamp('ca_lamp_washer', .0262, -.0405, I_WASH, .0080, d=g, extra=[dark(circ(.0072, .0262, -.0405))])
    for s, n_ in ((-1, 'l'), (1, 'r')): ol = AR[0 if s < 0 else 1]; lamp('ca_lamp_turn_' + n_, s * .034, .0545, extra=[C.plate(ol, .0010, -.0032, 'black_plastic_gloss', bevel=.0002, seg=1), C.quads([[(s * .034 + (a - s * .034) * .86, .0545 + (b - .0545) * .82) for a, b in ol]], -.0026, 'lens_clear')])
    lamp('ca_lamp_airbag', -.081, -.031, None, txt=[('AIR', .0026, .0044), ('BAG', -.0026, .0044)], d=m); lamp('ca_lamp_retract', -.063, -.031, I_RET, .0068, d=m); lamp('ca_lamp_hold', -.047, -.031, None, txt=[('HOLD', 0, .0044)], d=m)
    part('ca_cluster_blank', C.plate(rr(-.1408, .0089, -.1302, .0186, .0018), .0010, -.0028, 'grey_plastic', bevel=.0002, seg=1))
    # speedometer cable to the firewall
    a = C.p(*SP, -.086); part('ca_speedo_cable', cyl(C.p(*SP, -.080), C.p(*SP, -.102), .0095, 'black_plastic', 6, bevel=.001), tube(spath([a, C.p(*SP, -.112), (.262, .660, .712), (.236, .570, .692), (.215, .470, .680), (.205, FIREWALL_Y + .013, .672)], 8), .0034, 'hose', 12), ring((.205, FIREWALL_Y + .0145, .672), (0, 1, .07), .015, .003, .010, 'rubber', 28))
    # meter hood
    O_, I_ = (.189, .092, -.145, -.062), (.166, .0705, -.094, -.052); sec = []
    def lp(t, d0, d1): L0 = dloop(*[lerp(a, b, t) for a, b in zip(O_, I_)], notch=.022 * t); return [C.p(a, b, lerp(d0, d1, (b + .145) / .237)) for a, b in L0]
    def back(e, d): return [C.p(a, b, d) for a, b in dloop(O_[0] - e, O_[1] - e, O_[2] + e * .6, O_[3])]
    sec += [back(.012, -.075), back(.006, -.040), back(.002, -.005)] + [lp(.0, .000, .060)] + [lp(.5 - .5 * math.cos(math.pi * k / 7), .016 + .012 * math.sin(math.pi * k / 7), .083 + .012 * math.sin(math.pi * k / 7)) for k in range(8)]
    fr = dloop(WIN[0] + .0025, WIN[1] + .0025, WIN[2] - .002, WIN[3]); Lb = lp(1, .016, .083); sec += [[p.lerp(C.p(a, b, .003), t) for p, (a, b) in zip(Lb, fr)] for t in (.35, .7, 1)] + [[C.p(a, b, -.004) for a, b in fr]]
    hd = loft(sec, 'black_plastic', cap=False); bm = bmesh.new(); bm.from_mesh(hd.data)
    for a, b, n in ((.046, 0, W.u), (-.046, 0, W.u), (0, -.050, W.v), (0, .042, W.v)): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=W.p(a, b, 0), plane_no=n)
    m = lambda x: x.calc_center_median() - W.at; bmesh.ops.delete(bm, geom=[x for x in bm.faces if abs(m(x).dot(W.u)) < .046 and -.050 < m(x).dot(W.v) < .042], context='FACES'); bm.to_mesh(hd.data); bm.free();
    part('ca_meter_hood', hd, *[C.plate([(k * a, b) for a, b in ((.046, -.0615), (.075, -.0615), (.088, -.080), (.046, -.080))][::k], .0014, .0205, 'black_plastic', bevel=.0005) for k in (1, -1)], *[screw(C.p(s * .120, -.1420, .016), -C.v + C.w * .5, .0045) for s in (-1, 1)], *[box(C.p(a, b, -.062), (.014, .018, .006), 'steel', .001) for a, b in ((-.12, .040), (0, .078), (.12, .040))])

# --- centre panel
VA, VB = .0635, .216; HV = (-.0935, .1125, .0935, .1685); KA = -.066; KB = .1405
def g_centre():
    ho = [circ(.0362, s * VA, VB, 56) for s in (-1, 1)] + [oval(0, .2175, .0300, .0660, 12), round_poly([(HV[0], HV[1]), (HV[2] - .008, HV[1]), (HV[2], HV[3]), (HV[0], HV[3])], [.026, .012, .012, .026], 9), rr(-.0912, .0035, .0912, .1050, .0025, 3)]
    ol = lambda e: [((a - math.copysign(e, a)), b - e if b > .14 else b + (e if b < .0 else 0)) for a, b in panel_outline()]; q = .012
    sk = [ol(q * (1 - math.sin(math.radians(t)))) for t in (0, 18, 36, 54, 72, 90)]; dp = [-q * (1 - math.cos(math.radians(t))) for t in (0, 18, 36, 54, 72, 90)]
    back = [N.p(a, b, -.058 if b > .10 else lerp(-.075, -.058, max(0, b) / .10)) for a, b in ol(0)]
    o = [N.plate(ol(q), .0028, -.0014, 'black_plastic', ho, .0008, 2), loft([[N.p(a, b, d) for a, b in s] for s, d in zip(sk, dp)] + [back], 'black_plastic', cap=False)]
    o += [N.plate(rr(-.0935, .1055, .0935, .1095, .001), .006, -.004, 'black_plastic', bevel=.001), N.plate(oval(0, .2175, .0325, .0685, 12), .0030, -.0020, 'black_plastic', [oval(0, .2175, .0296, .0656, 12)], .001, 2)]
    for s in (-1, 1): o += [box(N.p(s * .103, .02, -.022), (.004, .030, .040), 'black_plastic', .001), N.cyl(s * .100, .262, -.030, -.002, .004, bevel=.0005)]
    # foot of the panel, running out over the console
    P = smooth_path([N.p(0, -.004, -.0010), N.p(0, -.012, .0015), V((0, .966, .5180)), V((0, .988, .5055)), V((0, 1.006, .5000))], 6); sec = []
    for k, p in enumerate(P):
        w = lerp(.1105, .1182, ss(k / (len(P) - 1) * 1.6)); c = .007; zb = TR(p.y) + .0022; sec.append([V((sx * a, p.y - .002 * (e > 0), z)) for sx, L_ in ((1, ((0, p.z, 0), (w - c, p.z, 0), (w - c * .3, p.z - c * .3, 0), (w, p.z - c, 0), (w, zb, 0), (w - .003, zb, 1), (w - .003, p.z - c, 1), (w - c, p.z - .003, 1), (0, p.z - .003, 1))), (-1, ((w - c, p.z - .003, 1), (w - .003, p.z - c, 1), (w - .003, zb, 1), (w, zb, 0), (w, p.z - c, 0), (w - c * .3, p.z - c * .3, 0), (w - c, p.z, 0)))) for a, z, e in L_])
    o.append(loft(sec, 'black_plastic'))
    part('ca_centre_panel', *o); part('ca_centre_panel_screws', *[screw(N.p(s * .085, .2160 + .0, -.0315), N.w, .0040) for s in (-1, 1)], *[screw(V((s * .088, .989, .5052)), (0, .45, 1), .0045) for s in (-1, 1)])
    # switch pair between the vents
    o = [N.plate(oval(0, .2175, .0290, .0650, 12), .003, -.0065, 'black_plastic', [(0, .2330, .0114), (0, .2020, .0114)], .0006), N.plate(rr(-.0145, .186, .0145, .249, .003), .040, -.030, 'black_plastic', bevel=.001), N.plate(rr(-.022, .245, .022, .256, .002), .002, -.012, 'black_plastic', [(-.017, .2505, .002), (.017, .2505, .002)], .0004), plug(N.p(0, .2175, -.056), -N.w, N.v, .024, .013, .014, 8)]; part('ca_switch_pair', *o)
    for pid, b, ic, mt, k in (('ca_switch_hazard', .2330, I_HAZ, 'lens_red', .0082), ('ca_switch_lids', .2020, I_RET, 'gauge_mark', .0074)):
        part(pid, N.lathe([(-.012, .0110), (.0030, .0110), (.0046, .0104), (.0052, .0092), (.0048, .0070), (.0042, 0)], 0, b, 0, 'black_plastic_gloss', 40), N.lines(ic, 0, b, .00485 if pid[-1] == 'd' else .0049, k, .0008, mt))
    # heater control
    F = N; hb = round_poly([(HV[0] - .004, HV[1] - .003), (HV[2] - .004, HV[1] - .003), (HV[2] + .004, HV[3] + .004), (HV[0] - .004, HV[3] + .004)], [.025, .011, .011, .025], 9)
    SL = dict(temp=(-.034, .070, .1592, .066, 1), recirc=(-.012, .040, .1405, .034, 0), mode=(-.034, .064, .1215, -.0325, 0))      # slot from, to, height, knob at, ...
    slots = [oval((a + b) / 2, h, b - a, .0046, 5) for a, b, h, _, _ in SL.values()]; f = -.0070
    o = [F.plate(hb, .0026, f - .0013, 'black_plastic', [circ(.0112, KA, KB)] + slots, .0005), F.lathe([(0, .0225), (.0012, .0222), (.0014, .0215), (.0014, .0205), (.0002, .0200)], KA, KB, f, 'black_plastic', 56)]
    for t, x in (('OFF', 112), ('1', 78), ('2', 46), ('3', 14), ('4', -16)): p = polar((KA, KB), .0178, x); o.append(F.text(t, *p, .0044, f + .0006))
    p = polar((KA, KB), .0178, 150); o.append(F.lines(I_FAN, *p, f + .0006, .0066, .0009))
    X = [(-.030, .0165), (-.0120, .0110), (.0003, .0065), (.0083, .0018), (.0121, .0018), (.0160, .0065), (.0242, .0110), (.0370, .0165)]
    for k, (a, w) in enumerate(X): o.append(F.plate(oval(a + w / 2, .1535, w, .0019, 3), .0003, f + .0002, 'wire_L' if k < 4 else 'wire_R', bevel=.0001, seg=1))
    o += [F.lines(I_REC, -.0235, .1412, f + .0004, .0044, .0005), F.lines(I_FRE, .0565, .1412, f + .0004, .0044, .0005)]
    for k, ic in enumerate((I_AIR(1, 0), I_AIR(1, 1), I_AIR(0, 1), I_AIR(0, 1) + [[(-.95 + x * .55, .3 + y * .55) for x, y in l] for l in I_DEFF[:2]], I_DEFF)): o.append(F.lines(ic, -.029 + k * .0232 + (.002 if k < 4 else 0), .1302, f + .0004, .0052, .0006))
    part('ca_heater_panel', *o)
    b_ = [F.plate(rr(-.0915, .1130, .0915, .1680, .003), .003, -.0125, 'black_plastic', [circ(.010, KA, KB)] + [oval((a + b) / 2, h, b - a + .004, .007, 4) for a, b, h, _, _ in SL.values()], .0005), F.plate(rr(-.043, .1150, .078, .1660, .003), .062, -.047, 'black_plastic', [rr(-.040, .118, .075, .163, .002)], .0006), F.plate(rr(-.043, .1150, .078, .1660, .003), .002, -.079, 'black_plastic', bevel=.0006), F.plate(rr(-.112, .119, -.0905, .162, .002), .0025, -.0125, 'black_plastic', [(-.103, .127, .0025), (-.103, .154, .0025)], .0004), F.plate(rr(.0905, .119, .112, .162, .002), .0025, -.0125, 'black_plastic', [(.103, .127, .0025), (.103, .154, .0025)], .0004)]
    for a in (-.103, .103):
        for b in (.127, .154): b_.append(screw(F.p(a, b, -.0110), F.w, .0036, .012, 'zinc_yellow'))
    part('ca_heater_body', *b_)
    o = [F.lathe([(-.004, .0128), (.0035, .0128), (.0045, .0120), (.0105, .0112), (.0118, .0102), (.0118, .0085), (.0095, .0080), (-.004, .0080)], KA, KB, f, 'black_plastic', 48, True)] + [box(F.p(*polar((KA, KB), .0119, t * 15), f + .0068), (.0015, .0068, .0016), 'black_plastic', .0003, rot=Matrix((F.u * math.cos(math.radians(t * 15)) + F.v * math.sin(math.radians(t * 15)), F.w, (F.u * math.cos(math.radians(t * 15)) + F.v * math.sin(math.radians(t * 15))).cross(F.w))).transposed()) for t in range(24)]
    p = polar((KA, KB), .0095, 112); o.append(F.quads([tick((KA, KB), 112, .0086, .0104, .0011)], f + .0121)); part('ca_fan_knob', *o)
    part('ca_ac_button', F.lathe([(-.010, .0078), (.0125, .0078), (.0140, .0070), (.0143, .0055), (.0143, 0)], KA, KB, f, 'black_plastic', 36), F.text('A/C', KA, KB, .0056, f + .0145), F.lathe([(0, .0011), (.0003, .0010), (.0003, 0)], KA, KB + .0050, f + .01435, 'lens_amber', 12))
    part('ca_fan_switch', F.cyl(KA, KB, -.014, -.045, .0165, 'black_plastic', 32, .001), F.cyl(KA, KB, -.045, -.052, .012, 'black_plastic', 24), F.cyl(KA, KB, -.014, f, .003, 'steel', 14), plug(F.p(KA, KB, -.058), -F.w, F.v, .030, .014, .014, 8), *[tube(spath([F.p(KA + .012 * s, KB - .010, -.045), F.p(KA + .016 * s, KB - .016, -.060), F.p(KA + .02 * s, KB - .012, -.072)], 5), .0012, c, 8) for s, c in ((-1, 'wire_L/W'), (0, 'wire_L/R'), (1, 'wire_L/Y'))])
    part('ca_heater_bulb', *[x for x in [F.lathe([(-.008, .0045), (0, .0045), (.0005, .0030), (.004, .0030), (.004, 0)], .020, .150, -.028, 'black_plastic', 18), F.lathe([(.004, .0024), (.010, .0024), (.0125, .0015), (.013, 0)], .020, .150, -.028, 'glass_clear', 14), tube([F.p(.0188, .150, -.024), F.p(.0191, .150, -.019), F.p(.0209, .150, -.019), F.p(.0212, .150, -.024)], .00018, 'filament', 6)]])
    dest = dict(temp=[(-.1265, .790, .650), (-.1275, .715, .655), (-.1205, .625, .674)], recirc=[(-.140, .790, .655), (-.300, .652, .668), (-.420, .650, .690), (-.4500, .600, .7035)], mode=[(.128, .790, .640), (.131, .720, .650), (.126, .655, .667)])
    for n_, (a, b, h, at, _) in SL.items():
        o = [F.lathe([(-.002, .0022), (.004, .0022), (.0065, .0044), (.0110, .0054), (.0150, .0050), (.0172, .0034), (.0178, 0)], at, h, f, 'black_plastic_gloss', 28), F.plate(rr(at - .0008, h - .0010, at + .0008, h + .0010, .0002, 1), .055, -.034, 'steel', bevel=.0002, seg=1), F.quads([[(at - .0004, h - .0046), (at + .0004, h - .0046), (at + .0004, h + .0046), (at - .0004, h + .0046)]], f + .01745, 'gauge_mark')]; part('ca_lever_' + n_, *o)
        s = F.p(at, h, -.060); d = dest[n_]; o = [tube(spath([s, F.p(lerp(at, -d[0][0], .5), h + .004, -.082), *d], 8), .0022, 'black_plastic', 10), cyl(s, F.p(at, h, -.040), .0008, 'steel', 8), F.plate(rr(at - .006, h - .005, at + .006, h + .005, .001), .002, -.0620, 'zinc', [(at, h, .0015)], .0003)]; e = V(d[-1]); t = (e - V(d[-2])).normalized(); o.append(cyl(e, e + t * .018, .0008, 'steel', 8)); part('ca_cable_' + n_, *o)
    radio()
def radio():
    F = N; d = -.0030; B = 'black_plastic'; G = 'black_plastic_gloss'
    def unit(b0, b1, holes): return [F.plate(rr(-.0906, b0, .0906, b1, .0012, 2), .0030, d - .0015, B, holes, .0004), F.plate(rr(-.0880, b0 + .0035, .0880, b1 - .0005, .001, 1), .136, d - .0725, 'steel', bevel=.0005, seg=1)]
    b0, b1 = .0546, .1046; LC = rr(-.0445, .0705, .0230, .0815, .0010, 2); TP = rr(-.0455, .0862, .0190, .0985, .0012, 2)
    o = unit(b0, b1, [LC, TP, (-.0660, .0850, .0100)]); o[1] = F.plate(rr(-.0880, b0 + .0005, .0880, b1 - .0005, .001, 1), .140, d - .0755, 'steel', bevel=.0005, seg=1)
    o += [F.plate(rr(-.0495, .0665, .0255, .1010, .003, 4), .0012, d + .0004, B, [rr(-.0480, .0680, .0240, .0998, .002, 4)], .0004), F.plate(TP, .0010, d - .0024, G, bevel=.0002, seg=1), F.plate(rr(-.0445, .0915, .0180, .0975, .0008, 1), .0014, d - .0014, B, bevel=.0004), F.text('mazda', -.0130, .0943, .0060, d - .0005, 'grey_plastic'), F.text('ANTI-THEFT', .0100, .0958, .0020, d - .0005, 'grey_plastic'), F.plate(rr(-.0430, .0950, -.0385, .0985, .0008, 2), .0022, d + .0002, G, bevel=.0005)]
    o += [F.text('POWER·VOL', -.0660, .1002, .0032, d + .0001), F.text('ANTI', -.0510, .1010, .0017, d + .0001), F.text('THEFT', -.0510, .0992, .0017, d + .0001), F.lathe([(0, .0009), (.0004, .0006), (.0004, 0)], -.0510, .0970, d, 'lens_red', 10)]
    o += [plug(F.p(.040, .080, d - .1470), -F.w, F.v, .040, .018, .012, 16), F.cyl(-.055, .078, d - .1465, d - .156, .005, 'steel', 16)]
    for s in (-1, 1): o.append(box(F.p(s * .0895, .079, d - .055), (.0015, .10, .040), 'steel', .0004, rot=Matrix.Rotation(math.radians(-21.9), 3, 'X')))
    part('ca_radio', *o)
    part('ca_radio_display', F.plate(LC, .0014, d - .0012, 'natural_plastic', bevel=.0002, seg=1), F.plate(LC, .0006, d - .0026, 'leather_tan', bevel=.0001, seg=1))
    k = [F.lathe([(-.006, .0096), (.0010, .0096), (.0014, .0092), (.0120, .0086), (.0134, .0078), (.0138, .0060), (.0134, 0)], -.0660, .0850, d, B, 48)] + [cyl(F.p(*polar((-.0660, .0850), .0089, a * 10), d + .002), F.p(*polar((-.0660, .0850), .0086, a * 10), d + .0085), .00035, G, 6) for a in range(36)]; part('ca_radio_knob', *k)
    bt = []
    def key(a, b, w, h, t, z=.0026, t2=None):
        bt.append(F.plate(rr(a - w / 2, b - h / 2, a + w / 2, b + h / 2, .0008, 2), .0030, d + .0010, G, bevel=.0006)); q = d + .0026
        if t2: bt.append(F.text(t, a, b + h * .22, z, q)); bt.append(F.text(t2, a, b - h * .22, z * .9, q))
        elif t: bt.append(F.text(t, a, b, z, q))
    eject = lambda a, b, k: bt.append(F.quads([[(a - k, b), (a + k, b), (a, b + k * 1.1)], [(a - k, b - k * .7), (a + k, b - k * .7), (a + k, b - k * .3), (a - k, b - k * .3)]], d + .0026))
    for t, a, w in (('AUDIO', -.0775, .0115), ('AM/FM', -.0600, .0145), ('TAPE', -.0425, .0135), ('AUX', -.0255, .0125)): key(a, .0608, w, .0062, t)
    for k_, (t, t2) in enumerate((('1', 'DISC'), ('2', 'RDM'), ('3', 'RPT'), ('4', 'DD'), ('5', 'APC'))): key(-.0088 + k_ * .0136, .0608, .0112, .0070, t, .0026, t2)
    key(.0720, .0608, .0125, .0062, 'SCAN'); key(.0325, .0935, .0080, .0098, None); eject(.0325, .0938, .0024); key(.0452, .0935, .0125, .0098, 'PROG', .0027, 'AUTO-M'); key(.0452, .0755, .0110, .0098, 'CLOCK'); key(.0680, .0830, .0185, .0325, None)
    bt += [F.text('FF', .0680, .0910, .0032, d + .0026), F.text('TUNE', .0680, .0850, .0030, d + .0026), F.text('SEEK', .0680, .0813, .0030, d + .0026), F.text('REW', .0680, .0752, .0032, d + .0026), F.quads([[(.0664, .0940), (.0696, .0940), (.0680, .0966)], [(.0664, .0724), (.0680, .0698), (.0696, .0724)]], d + .0026)]; part('ca_radio_buttons', *bt)
    b0, b1 = .0040, .0542; SLT = rr(-.0530, .0405, .0690, .0445, .0010, 2); o = unit(b0, b1, [SLT])
    o += [F.plate(rr(-.0800, .0345, .0770, .0490, .0030, 4), .0010, d + .0003, B, [rr(-.0785, .0360, .0755, .0475, .002, 4)], .0004), loft([[F.p(a, b, d_) for a, b in rr(-.0530 - e, .0405 - e, .0690 + e, .0445 + e, .001, 2)] for d_, e in ((d, .003), (d + .0004, .0028), (d - .0005, .0006), (d - .02, 0))], G, cap=False), F.text('disc', -.0700, .0425, .0075, d + .0001), F.text('COMPACT', -.0700, .0462, .0020, d + .0001), F.text('DIGITAL AUDIO', -.0700, .0385, .0016, d + .0001), F.text('COMPACT DISC DECK', -.0350, .0290, .0032, d + .0001), F.text('DISC IN', .0370, .0185, .0026, d + .0001), F.plate(rr(.0345, .0215, .0395, .0228, .0003, 1), .0006, d, 'lens_amber', bevel=.0001, seg=1), F.plate(rr(.0485, .0155, .0635, .0240, .0015, 3), .0030, d + .0010, G, bevel=.0007), F.quads([[(.0538, .0198), (.0582, .0198), (.0560, .0218)], [(.0538, .0182), (.0582, .0182), (.0582, .0189), (.0538, .0189)]], d + .0026), plug(F.p(-.03, .028, d - .1470), -F.w, F.v, .026, .014, .012, 8)]
    part('ca_cd_player', *o)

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
    F = Frame(L(.2172, .032), 5); o = [F.plate(rr(-.0225, -.0190, .0225, .0190, .0070, 5), .0035, .0005, 'black_plastic', [rr(-.0190, -.0155, -.0012, .0100, .003, 3), rr(.0035, -.0140, .0165, .0060, .002, 3)], .0013, 3), F.plate(rr(-.0200, -.0165, .0200, .0165, .003), .024, -.0130, 'black_plastic', bevel=.001), F.text('L', .0045, .0115, .0046, .0024), F.text('R', .0165, .0115, .0046, .0024), F.lathe([(0, .0013), (.0002, 0)], .0105, .0115, .0023, 'gauge_mark', 12), plug(F.p(0, 0, -.029), -F.w, F.v, .022, .012, .010, 6)]; part('ca_switch_mirror', *o)
    part('ca_mirror_pad', loft([[F.p(-.0101 + a * k, -.0028 + b * k, d) for a, b in rr(-.0082, -.0120, .0082, .0120, .0025, 3)] for d, k in ((-.002, 1), (.0040, .96), (.0060, .80), (.0052, .55), (.0044, .15))], G)); part('ca_mirror_selector', F.plate(rr(.0075, -.0110, .0125, .0020, .001, 2), .0070, .0030, G, bevel=.0014, seg=2))
    # lighter
    F = LT(); part('ca_lighter_socket', F.lathe([(-.045, .0098), (-.004, .0100), (-.002, .0150), (.0005, .0185), (.0025, .0205), (.0040, .0198), (.0030, .0165), (-.002, .0125), (-.004, .0108), (-.004, .0108)], material='black_plastic', seg=48), F.lathe([(-.044, .0112), (-.0035, .0112), (-.0025, .0116), (-.0018, .0110), (-.0035, .0103), (-.044, .0103)], material='steel_polished', closed=True, seg=40), F.cyl(0, 0, -.045, -.052, .006, 'brass', 18), F.lathe([(-.030, .0125), (-.006, .0148), (-.006, .0138), (-.030, .0115)], material='natural_plastic', closed=True))
    part('ca_lighter', F.lathe([(-.034, .0090), (-.004, .0094), (-.0035, .0098), (.0060, .0098), (.0075, .0125), (.0125, .0130), (.0150, .0118), (.0162, .0080), (.0164, 0)], material='black_plastic', seg=44), F.lathe([(-.0400, .0085), (-.034, .0090), (-.022, .0092), (-.022, .0080), (-.0400, .0076)], material='steel', closed=True, seg=36), *[tube([F.p(math.cos(t) * r, math.sin(t) * r, -.0392) for t, r in ((k * TAU / 14, .0010 + k * .00012) for k in range(54))], .0004, 'copper', 5)], F.lines([[(-.5, 0), (.35, 0)], [(-.5, .14), (.35, .14)], [(-.5, 0), (-.5, .14)], [(.35, 0), (.35, .14)], [(.5, .05), (.42, .25), (.55, .42)]], 0, 0, .0166, .010, .0006))

# --- column covers, switches on the column, key
KY = Frame(W.p(.058, -.030, -.066), 14)
def g_column():
    def sec(up, d, k, bulge):
        o = []; h = .052 * k if up else -.060 * k; w = .060 * k
        P = [(-w, 0), (-w, h * .55), (-w * .72, h), (w * .72, h), (w, h * .55), (w, 0)]
        if not up: P = [(-w, 0), (-w, h * .6), (-w * .75, h), (w * .6, h * 1.02), (w + .024 * bulge, h * .92), (w + .028 * bulge, h * .30), (w, 0)]; 
        Q = round_poly(P, [0] + [.018 * k] * (len(P) - 2) + [0], 7); return [W.p(a, b, d) for a, b in Q]
    def shell_(up, S3):
        a = [sec(up, d, k, b) for d, k, b in S3]; n = [[p + (W.p(0, 0, 0) - p + W.w * W.w.dot(p - W.at)) .normalized() * .0025 for p in s] for s in a]; ga = lambda G: [p for s in G for p in s]
        m = len(a[0]); r = len(a); f = lambda o_: [(o_ + i * m + j, o_ + i * m + j + 1, o_ + (i + 1) * m + j + 1, o_ + (i + 1) * m + j) for i in range(r - 1) for j in range(m - 1)]; vs = ga(a) + ga(n); q = r * m
        fs = f(0) + f(q) + [(i * m + j, i * m + j + 1, q + i * m + j + 1, q + i * m + j) for i in (0, r - 1) for j in range(m - 1)] + [(i * m + j, (i + 1) * m + j, q + (i + 1) * m + j, q + i * m + j) for j in (0, m - 1) for i in range(r - 1)]
        return fix_normals(new('sh', vs, fs, 'black_plastic'))
    S3 = [(-.050, .94, 0), (-.053, .985, 0), (-.058, 1, 0), (-.10, 1, 0), (-.14, .97, 0), (-.206, .88, 0)]
    up = shell_(True, S3); F = W.sub(0, .052, 0); Tp = Frame(W.p(0, .0520, -.108), u=W.u, v=-W.w)
    cuts = [box(W.p(s * .058, .012, -.092), (.030, .030, .034), 'black_plastic', .004, rot=Matrix.Rotation(math.radians(COLUMN_TILT), 3, 'X')) for s in (-1, 1)]; cut(up, [copy(c) for c in cuts])
    part('ca_column_cover_u', up, Tp.plate(rr(-.034, -.034, .034, .042, .008, 5), .0014, .0002, 'black_plastic', bevel=.0006), W.sub(0, 0, 0).plate(rr(-.028, .0495, .028, .0515, .0008, 2), .002, -.0495, 'black_plastic', bevel=.0005))
    S4 = [(-.050, .94, 0), (-.053, .985, 0), (-.058, 1, .55), (-.066, 1, 1), (-.10, 1, 1), (-.125, 1, .6), (-.14, .97, .1), (-.206, .88, 0)]
    lo = shell_(False, S4); cut(lo, cuts + [cyl(KY.p(0, 0, -.03), KY.p(0, 0, .04), .0195, 'black_plastic', 40)])
    part('ca_column_cover_l', lo, *[screw(W.p(a, -.0605, d), -W.v, .004, .014) for a, d in ((-.030, -.075), (.030, -.075), (0, -.150))])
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
    # key
    K = KY; o = [K.lathe([(-.004, .0190), (.0015, .0190), (.0026, .0180), (.0026, .0068), (.0010, .0062), (-.004, .0062)], material='black_plastic', seg=56, closed=True)]
    for t, a in (('LOCK', 160), ('ACC', 112), ('ON', 72), ('START', 28)): p = polar((0, 0), .0145, a); o.append(K.sub(*p, .0026, a - 90).text(t, 0, 0, .0040, .0001, 'grey_plastic', .0002)); o.append(K.quads([tick((0, 0), a, .0085, .0110, .0007)], .0028, 'grey_plastic'))
    o += [K.text('PUSH', 0, -.0140, .0032, .0027, 'grey_plastic', .0002)]; part('ca_key_plate', *o)
    o = [K.cyl(0, 0, -.055, -.005, .0165, 'cast_alu', 32, .001), K.cyl(0, 0, -.075, -.055, .0200, 'cast_alu', 32, .002), box(W.p(.036, -.041, -.128), (.048, .028, .026), 'cast_alu', .004, rot=Matrix.Rotation(math.radians(COLUMN_TILT), 3, 'X')), W.lathe([(-.142, .0235), (-.142, .031), (-.116, .031), (-.116, .0235)], material='cast_alu', closed=True), bolt(W.p(.018, .032, -.129), W.v, .006, .012, 'zinc_yellow')]; part('ca_ignition_lock', *o)
    part('ca_key_barrel', K.lathe([(-.05, .0056), (.0020, .0056), (.0028, .0050), (.0028, 0)], 0, 0, 0, 'steel', 30), K.quads([[(-.0042, -.0008), (.0042, -.0008), (.0042, .0008), (-.0042, .0008)]], .00285, 'rubber'), K.plate(rr(-.0040, -.0010, .0040, .0010, .0004, 1), .004, -.053, 'brass', bevel=.0002))
    k = K.sub(0, 0, 0, 160 - 180); kf = Frame(K.p(0, 0, .030), u=k.u, v=K.w); o = [kf.plate([(-.0040, -.050), (.0040, -.050), (.0040, .004), (-.0040, .004)], .0020, 0, 'steel', bevel=.0003, seg=1), kf.plate(round_poly([(-.0125, .002), (.0125, .002), (.0140, .018), (.0070, .031), (-.0070, .031), (-.0140, .018)], .006, 5), .0085, 0, 'black_plastic', [(0, .0245, .0030)], .0025, 3)]; o += [tube([kf.p(math.cos(t) * .012, .0350 + math.sin(t) * .012, 0) + kf.w * .0 for t in (k_ * TAU / 40 for k_ in range(40))], .0009, 'steel_polished', 8, closed=True)]; part('ca_key', *o)
    part('ca_ignition_switch', K.cyl(0, 0, -.092, -.0755, .0165, 'black_plastic', 32, .001), K.plate(rr(-.012, -.028, .012, .012, .003), .012, -.086, 'black_plastic', bevel=.001), plug(K.p(0, -.018, -.098), -K.w, K.v, .020, .015, .014, 6), *[tube(spath([K.p(-.006 + i * .0024, -.018, -.100), K.p(-.006 + i * .0024, -.020, -.112), K.p(-.02 + i * .002, -.022, -.13)], 4), .0013, 'wire_' + c, 8) for i, c in enumerate(('W', 'B/W', 'L', 'B/R', 'B/L', 'W/R'))])
    part('ca_key_switch', box(K.p(.012, .016, -.030), (.012, .020, .010), 'white_plastic', .001), *[tube(spath([K.p(.012 + s * .002, .016, -.040), K.p(.010 + s * .002, .018, -.055), K.p(.0 + s * .002, .022, -.080)], 4), .0009, 'wire_' + c, 8) for s, c in ((-1, 'L/R'), (1, 'L/Y'))])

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
    o += [tube([on(-.0565 + .113 * k / 14, -.0335, -.0001) for k in range(15)], .0008, 'rubber', 6)]; T = text('SRS AIRBAG', (0, -.0235, 0), .0088, (1, 0, 0), (0, 1, 0), .0004, 'rubber'); o.append(wrap(T, lambda a, b, d: on(a, b, d + .0002), 0, 0)); part('ca_airbag_driver', *o)
    part('ca_airbag_driver_bag', *[wrap(flat(rr(-.060, -.078 + k * .0008, .060, .018 - k * .0008, .012, 5), .0052, 0, material='label_white', bevel=.0024), lambda a, b, d, k=k: W.p(a, b, -.0110 + k * .0052 + d + .0006 * math.sin(a * 190 + k)), .010, .02) for k in range(3)])
    o = [W.plate(rr(-.072, -.090, .072, .030, .008), .002, -.0160, 'zinc', [(0, -.045, .030)], .0006), W.lathe([(-.034, 0), (-.034, .026), (-.031, .030), (-.018, .030), (-.018, .040), (-.0162, .040), (-.0162, .030), (-.0148, .028), (-.0148, 0)], 0, -.045, 0, 'steel', 48)] + [W.lathe([(-.0146, .0035), (-.0146, 0)], *polar((0, -.045), .020, k * 45), material='rubber', seg=10) for k in range(8)]
    for a, b in ((-.066, .024), (.066, .024), (-.066, -.084), (.066, -.084)): o.append(nut(W.p(a, b, -.018), -W.w, .006, 'zinc_yellow'))
    o.append(plug(W.p(0, -.045, -.040), -W.w, W.v, .016, .010, .010, 2, 'wire_Y')); part('ca_airbag_driver_inflator', *o)
    for s, n_ in ((-1, 'l'), (1, 'r')):
        F = W.sub(s * .1340, .0225, .0135, s * 6); q = [F.plate(oval(0, 0, .0360, .0255, 10), .0060, -.0008, 'black_plastic', [oval(0, 0, .0315, .0210, 10)], .0014, 3), F.plate(oval(0, 0, .0308, .0203, 10), .0060, -.0010, 'black_plastic_gloss', bevel=.0014, seg=3), F.lines(I_HORN if s < 0 else [[(-x, y) for x, y in l] for l in I_HORN], s * .0072, 0, .00205, .0080, .0005, 'grey_plastic'), F.lathe([(.0021, .0072), (.0013, .0050), (.0008, 0)], -s * .0065, 0, 0, 'black_plastic', 24), F.plate(oval(0, 0, .028, .018, 8), .008, -.007, 'white_plastic', bevel=.0008), tube(spath([F.p(0, 0, -.010), F.p(-s * .03, 0, -.016), W.p(s * .05, .01, -.020), W.p(s * .02, .02, -.034)], 5), .0010, 'wire_G/O', 8)]; part('ca_horn_button_' + n_, *q)
def _cr(P, k):
    o = []; n = len(P)
    for i in range(n - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for j in range(k): t = j / k; o.append([.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in range(len(b))])
    return o + [list(P[-1])]

# --- passenger's side: air bag and glove box
def g_glove():
    bag = [(-x, b) for x, b in round_poly([(.1915, .1275), (.5135, .1355), (.5283, .3045), (.2075, .3105)], [.0495, .0595, .029, .029], 9)]
    T = text('SRS AIRBAG', (-.462, -.2845, 0), .0125, (-1, 0, 0), (0, 1, 0), .0004, 'rubber'); door = wrap(flat(bag, .0100, 0, bevel=.0042, seg=4), lambda a, b, d: S(a, b, d + .0030), .012, .009)
    part('ca_airbag_pass_door', door, wrap(T, lambda a, b, d: S(a, -b, .0082 + abs(d)), 0, 0))
    y, z = .735, .769; o = [loft([[V((x, y + a, z + b)) for a, b in rr(-.052, -.040, .052, .030, .010, 4)] for x in (-.470, -.215)], 'zinc', cap=False)] + [new('c', [V((x, y + a, z + b)) for a, b in rr(-.052, -.040, .052, .030, .010, 4)], [tuple(range(len(rr(-.052, -.040, .052, .030, .010, 4))))], 'zinc') for x in (-.470, -.215)]
    o += [box((x, .735, .7275), (.030, .070, .003), 'zinc', .001) for x in (-.41, -.27)]; part('ca_airbag_pass_can', *o)
    part('ca_airbag_pass_inflator', lathe([(-.246, .0), (-.246, .018), (-.240, .024), (0, .024), (.006, .018), (.006, 0)], (-.2215, .725, .757), (1, 0, 0), 36, 'steel'), cyl((-.4675, .725, .757), (-.480, .725, .757), .010, 'black_plastic', 20), tube(spath([(-.478, .725, .757), (-.497, .731, .746), (-.500, .748, .716), (-.482, .763, .686)], 5), .0035, 'wire_Y', 10), plug((-.477, .767, .681), (.2, .3, -1), (0, 1, .3), .018, .012, .018, 2, 'wire_Y'))
    part('ca_airbag_pass_bag', *[wrap(flat(rr(-.464, -.040, -.220, .040, .012, 4), .0058, 0, material='label_white', bevel=.0027), lambda a, b, d, k=k: V((a, y + b, .783 + k * .0056 + d + .0007 * math.sin(a * 160 + k * 2))), .012, .03) for k in range(3)])
    part('ca_airbag_pass_bolts', *[bolt((x, yy, .7228), (0, 0, -1), .008, .012, 'zinc_yellow') for x in (-.41, -.27) for yy in (.717, .745)])
    # glove box: door with the bin behind it, lock with its handle
    od = [(-.2085, .003), (-.5585, .003), (-.5785, .150), (-.5600, .247), (-.1885, .247), (-.1735, .165)]; od = round_poly(od, [.004, .004, .05, .008, .008, .05], 6); hx = -.392; rc = rr(hx - .047, .062, hx + .047, .090, .006, 4)
    H = Frame(L(hx, .076), 10); o = [wrap(flat(od, .004, -.0010, [rc], bevel=.0016), L, .014, .010), H.plate(rr(-.049, -.016, .049, .016, .006, 4), .0015, -.0165, 'black_plastic', bevel=.0004), loft([[H.p(a, b, d) for a, b in rr(-.0475, -.0145, .0475, .0145, .006, 4)] for d in (-.001, -.0165)], 'vinyl_dash', cap=False)]
    x0, x1 = -.245, -.525; BN = [(.846, .638), (.812, .556), (.784, .532), (.700, .534), (.684, .556), (.690, .620), (.700, .638)]
    bn = [V((x, a, b)) for x in (x0, x1) for a, b in BN]; k = len(BN); inn = lambda x, s: [V((x + s, a + (.003 if a < .78 else -.003), b + (.003 if b < .56 else 0))) for a, b in BN]
    o.append(new('bin', bn, [(i, i + 1, k + i + 1, k + i) for i in range(1, k - 1)] + [tuple(range(k)), tuple(range(k, 2 * k))], 'black_plastic')); o += [box((x, .783, .5165), (.030, .030, .004), 'steel_dark', .001) for x in (-.25, -.50)]
    part('ca_glove_box', *o)
    part('ca_glove_latch', H.plate(rr(-.018, -.0125, .046, .0125, .004, 4), .0050, -.0050, 'black_plastic', bevel=.0018, seg=3), H.lathe([(-.010, .0080), (-.0015, .0080), (-.0005, .0070), (-.0008, 0)], -.032, 0, 0, 'steel_dark', 28), H.quads([[(-.0326, -.004), (-.0314, -.004), (-.0314, .004), (-.0326, .004)]], -.0001, 'rubber'), box(H.p(0, .024, -.020), (.050, .018, .012), 'black_plastic', .002), box(H.p(0, .036, -.018), (.012, .012, .010), 'steel', .001))
    part('ca_glove_striker', tube(fillet_path([(hx - .014, .818, .657), (hx - .014, .830, .641), (hx + .014, .830, .641), (hx + .014, .818, .657)], .004), .0022, 'steel', 10), box((hx, .812, .658), (.046, .018, .003), 'steel', .0008)); part('ca_glove_screws', *[screw((x, .782, .5135), (0, .15, -1), .0040, .012, 'zinc_yellow') for x in (-.243, -.257, -.493, -.507)])
    outl = round_poly([(-.6295, .001), (-.5615, .003), (-.5815, .150), (-.5630, .246), (-.616, .247), (-.6295, .20)], [.002, .003, .05, .004, .015, .02], 5); st_ = lambda P: wrap(flat([(x + .012, b) for x, b in P] + [(x - .012, b) for x, b in P[::-1]], .0012, -.0055, material='black_plastic', bevel=.0002, seg=1), L, .010, .010); part('ca_dash_lower_e', st_([q for q in od if q[0] < -.553]), wrap(flat(outl, .003, -.0015, bevel=.0012), L, .012, .010), screw(L(-.590, .236, .0003), L(-.59, .236, 1) - L(-.59, .236)))

# --- rear console
CON = [  # y, right edge, left edge, top z, upper corner radius; heights from Mazda's side elevation
 (1.0, -0.1165, 0.1165, 0.4975, 0.008), (1.05, -0.1165, 0.1165, 0.4985, 0.008), (1.11, -0.114, 0.113, 0.4975, 0.008), (1.15, -0.109, 0.096, 0.497, 0.008),
 (1.18, -0.106, 0.068, 0.4965, 0.008), (1.205, -0.1025, 0.05, 0.4965, 0.008), (1.235, -0.101, 0.044, 0.4965, 0.008), (1.345, -0.0985, 0.044, 0.4965, 0.008),
 (1.385, -0.098, 0.05, 0.4985, 0.008), (1.402, -0.0975, 0.059, 0.507, 0.01), (1.418, -0.097, 0.0645, 0.523, 0.012), (1.434, -0.0965, 0.067, 0.533, 0.013),
 (1.465, -0.096, 0.069, 0.536, 0.014), (1.705, -0.093, 0.068, 0.536, 0.014), (1.735, -0.092, 0.067, 0.532, 0.014), (1.752, -0.091, 0.066, 0.52, 0.013),
 (1.765, -0.09, 0.065, 0.5, 0.01)]
TT = .4860                                         # lowest level of the trays: just above the tunnel
def g_console():
    zb = .4825
    def ring_(y, e, z0):
        z0 += TR(y) + .0022 - zb
        a, b, z, r = table(CON, y); a += e; b -= e; z -= e; return [V((x, y, q)) for x, q in round_poly([(a - .004, z0), (b + .004, z0), (b, z), (a, z)], [0, 0, r, r], 6)]
    Y = sorted({round(1.000 + .0118 * k, 4) for k in range(70)} | {r[0] for r in CON}); Y = [y for y in Y if y <= CON[-1][0]]
    body = loft([ring_(y, 0, zb) for y in Y], 'black_plastic'); inner = loft([[p + V((0, -.004 if y == Y[0] else -.0032 if y == Y[-1] else 0, 0)) for p in ring_(y, .003, zb - .02)] for y in Y], 'black_plastic')
    sh = [(-.0555 + .000, 1.033), (.0555, 1.033), (.0555, 1.159), (-.0555, 1.159)]; tr_ = [(-.0890, 1.195), (.0350, 1.195), (.0350, 1.362), (-.0890, 1.362)]; bx = [(-.0830, 1.44), (.0560, 1.44), (.0560, 1.69), (-.0830, 1.69)]
    pr = lambda P, r, z0, z1: loft([[V((x, y, z)) for x, y in round_poly(P, r, 5)] for z in (z0, z1)], 'black_plastic')
    cut(body, [inner]); wsw = box((-.0150, 1.4095, .5170), (.066, .048, .060), 'black_plastic', .004, rot=Matrix.Rotation(math.radians(35), 3, 'X')); cut(body, [pr(sh, .012, .45, .70), pr(tr_, .010, .45, .70), pr(bx, .010, .45, .75)])
    def tub(P, r, z1, z0, s=.93, t=.0022):
        cx, cy = sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4; L_ = lambda k, z, e=0: [V((cx + (x - cx) * k - math.copysign(e, x - cx), cy + (y - cy) * k - math.copysign(e, y - cy), z)) for x, y in round_poly(P, r, 5)]
        return loft([L_(1, z1), L_(1, z1 - .002, t), L_(s, z0 + t, t), L_(s * .97, z0, t), L_(s, z0 - .001), L_(1, z1 - .004)], 'black_plastic', cap=False), new('f', L_(s * .97, z0, t), [tuple(range(len(L_(1, 0))))], 'black_plastic')
    o = [body, *tub(tr_, .010, .4965, TT), *tub(bx, .010, .5335, TT, .97)]
    o += [box((-.076, y, .5085), (.018, .034, .040), 'black_plastic', .003) for y in (1.4994, 1.6393)]
    part('ca_console', *o, smooth=30)
    part('ca_console_screws', *[screw((-.027, y, z), (0, 0, 1), .0048, .016, 'zinc_yellow') for y, z in ((1.3315, TT + .0005), (1.5344, TT + .0005), (1.6568, TT + .0005))], *[screw((s * .1170, 1.012, .4920), (s, 0, 0), .0050, .012, 'zinc_yellow') for s in (-1, 1)])
    part('ca_console_bracket', box((0, 1.012, TR(1.012) + .0022), (.226, .022, .0025), 'black_paint', .0008), *[box((s * .1118, 1.012, .4915), (.0025, .022, .009), 'black_paint', .0008) for s in (-1, 1)], *[bolt((s * .035, 1.012, TR(1.012) + .0036), (0, 0, 1), .005, .012) for s in (-1, 1)])
    # lid: follows the top of the box, pressed ribs under it
    lid = [(-.0950, 1.4376), (.0672, 1.4376), (.0672, 1.6926), (-.0950, 1.6926)]; prof = lambda x: .0015 + .0045 * (1 - ((x + .014) / .082) ** 2) - (.012 * ss((abs(x + .014) - .066) / .0155) ** 1.6)
    ld = wrap(flat(round_poly(lid, .005, 4), .0040, 0, material='black_plastic', bevel=.0014, seg=3), lambda a, b, d: V((a, b, .6545 - .1165 + prof(a) + d)), .006, .03); rb = [box((-.014 + dx, y, .5365), (w, .022, .006), 'black_plastic', .0028) for dx, w, y in ((0, .085, 1.482), (0, .085, 1.5082), (.012, .06, 1.5694), (.012, .06, 1.5956))]
    part('ca_console_lid', ld, *rb, box((.045, 1.6568, .5240), (.010, .030, .026), 'black_plastic', .002))
    part('ca_console_hinges', *[x for y in (1.4994, 1.6393) for x in (cyl((-.079, y - .013, 0.5305), (-.079, y + .013, 0.5305), .0032, 'steel', 14), box((-.070, y, 0.5340), (.018, .022, .0018), 'steel', .0005), box((-.074, y, 0.5270), (.012, .020, .0018), 'steel', .0005), screw((-.066, y, 0.5315), (0, 0, -1), .0028, .004, 'black_paint'))])
    F = Frame((-.013, 1.7215, .5352), u=(-1, 0, 0), v=(0, -1, .06)); part('ca_console_lock', F.lathe([(-.022, .0085), (.0010, .0085), (.0018, .0078), (.0018, .0066), (.0008, .0062), (.0008, 0)], material='steel_dark', seg=32), F.quads([[(-.0007, -.0040), (.0007, -.0040), (.0007, .0040), (-.0007, .0040)]], .00095, 'rubber'), box((-.013, 1.7019, .5190), (.018, .030, .004), 'steel', .001))
    # levers for the trunk and the fuel door in the box
    for k, (n_, ic) in enumerate((('trunk', [[(-.6, -.12), (-.6, .06), (-.3, .1), (-.15, .26), (.2, .26), (.32, .1), (.62, .06), (.62, -.12), (-.6, -.12)], [(.3, .12), (.6, .42)]]), ('fuel', I_FUEL))):
        x = -.028 + k * .032; F = Frame((x, 1.6043, .5130), u=(-1, 0, 0), v=(0, -1, .10)); part('ca_release_' + n_, F.plate(rr(-.0110, -.0085, .0110, .0085, .002, 3), .0060, 0, 'black_plastic', bevel=.0018, seg=3), F.lines(ic, 0, 0, .0031, .0100 if k else .0095, .0008), sweep(fillet_path([(x, 1.6087, .5105), (x, 1.6323, .5095), (x, 1.6500, .4960), (x, 1.6673, .4870)], .006), (.010, .0022), 'steel', 10, p=6), tube(spath([(x, 1.6568, .4935), (x, 1.6874, .4905), (x + .003, 1.7300, .4895), (x + .005, 1.762, .4893)], 5), .0026, 'hose', 10))
    # ash tray in the well in front of the armrest: tub, sliding lid, lamp
    ta = [(-.0885, 1.1955), (.0345, 1.1955), (.0345, 1.3615), (-.0885, 1.3615)]; F = Frame((-.027, 1.2785, .4985), u=(-1, 0, 0), v=(0, -1, 0)); fr = rr(-.0615, -.0845, .0615, .0845, .009, 5); op = rr(-.048, -.0550, .048, .0740, .005, 4)
    part('ca_ash_tray', F.plate(fr, .0055, .0008, 'black_plastic', [op], .0020, 3), loft([[F.p(a * k, .0095 + (b - .0095) * k, d) for a, b in op] for d, k in ((.001, 1), (-.003, .99), (TT + .0045 - .4985, .96), (TT + .0025 - .4985, .92))], 'black_plastic', cap=False), F.plate([(a * .91, .0095 + (b - .0095) * .91) for a, b in op], .0010, TT + .0032 - .4985, 'steel', bevel=.0003), F.plate(rr(-.022, .040, .022, .046, .001), .006, -.0060, 'steel', bevel=.0008))
    part('ca_ash_tray_lid', F.plate(rr(-.0472, -.0542, .0472, .0732, .0045, 4), .0030, .0008, 'black_plastic', bevel=.0010), *[F.plate(oval(0, .052 + k * .0042, .030, .0018, 3), .0012, .0028, 'black_plastic', bevel=.0005) for k in range(4)])
    part('ca_ash_tray_bulb', cyl((.0275, 1.307, .4920), (.0275, 1.3188, .4920), .0042, 'black_plastic', 16), cyl((.0275, 1.3001, .4920), (.0275, 1.307, .4920), .0024, 'glass_clear', 14, bevel=.0012), tube([(.0268, 1.3065, .4920), (.0268, 1.3031, .4920), (.0282, 1.3031, .4920), (.0282, 1.3065, .4920)], .00018, 'filament', 6), tube(spath([(.0275, 1.3188, .4920), (.032, 1.3414, .4900), (.036, 1.3734, .4880)], 5), .0016, 'wire_R/B', 8))
    # surround of the parking brake lever: the rolled edge of the cut-out beside the tray
    P = [];
    for y in [1.141 + .008 * k for k in range(36)]: a, b, z, r = table(CON, y); P.append(V((b + .0010, y, z - r * .95)))
    part('ca_brake_surround', tube(P, .0024, 'black_plastic', 10), loft([[p + V((.0004, 0, 0)), p + V((.0026, 0, -.001)), V((p.x + .0045, p.y, TR(p.y) + .0022)), V((p.x + .0022, p.y, TR(p.y) + .0022))] for p in P], 'black_plastic'))
    # gear lever boot in its plate, and the knob
    bx0, by0 = 0, SHIFT[1] + .008; z0 = .4965; top = V((0, SHIFT[1] - .001, .5555)); M_ = 64; SQ = lambda hx, hy, p=5: [(hx * math.copysign(abs(math.cos(TAU * k / M_)) ** (2 / p), math.cos(TAU * k / M_)), hy * math.copysign(abs(math.sin(TAU * k / M_)) ** (2 / p), math.sin(TAU * k / M_))) for k in range(M_)]
    part('ca_shift_plate', plate([(a, b) for a, b in SQ(.0620, .0690, 8)], .0020, (bx0, by0, z0 - .0038), (1, 0, 0), (0, 1, 0), [[(a, b) for a, b in SQ(.0500, .0570, 7)]], 'steel_dark', .0004), *[screw((s * .0560, by0 + t * .060, z0 - .0050), (0, 0, -1), .0024, .0015, 'zinc_yellow') for s in (-1, 1) for t in (-1, 1)])
    secs = []
    for k in range(30):
        t = k / 29; h = [(-.002, 1.0), (.009, 1.02), (.022, 1.0), (.034, .90), (.044, .73), (.054, .54), (.066, .41), (.080, .32), (.093, .26), (.104, .24)]; u_ = t * 9; i = min(int(u_), 8); f = u_ - i; zz, kk = lerp(h[i][0], h[i + 1][0], ss(f) * .5 + f * .5), lerp(h[i][1], h[i + 1][1], ss(f) * .5 + f * .5); c = V((bx0, by0, 0)).lerp(V((top.x, top.y, 0)), ss(t * 1.2)); p = lerp(6, 2.2, ss(t * 1.3)); ring__ = []
        for j, (a, b) in enumerate(SQ(.0535 * kk, .0610 * kk, p)):
            q = TAU * j / M_; fold = math.cos(4 * q) * .0100 * math.sin(math.pi * min(1, t * 1.25)) ** 1.3 * (1 if t < .8 else 0) + .0022 * math.sin(3 * q + 9 * t) * math.sin(math.pi * t); s_ = 1 - fold / max(.012, math.hypot(a, b)); ring__.append(V((c.x + a * s_, c.y + b * s_, z0 + zz * .60 - (.004 * abs(math.sin(2 * q)) ** 2 * math.sin(math.pi * min(1, t * 1.15)) if t < .87 else 0))))
        secs.append(ring__)
    o = [loft(secs, 'vinyl_dash', cap=False)]
    for j0 in (8, 24, 40, 56):                                     # double white seams on the four corners
        for dj in (-1, 1): 
            j = j0 + dj; P = [secs[k][j % M_] for k in range(2, 28)]; cc = [sum(secs[k], V()) / M_ for k in range(2, 28)]
            for k in range(0, 25): a, b = P[k], P[k + 1]; n_ = ((a + b) / 2 - (cc[k] + cc[k + 1]) / 2); n_.z = abs(n_.z) + .3 * n_.length; n_ = n_.normalized() * .0007; o.append(tube([a.lerp(b, .12) + n_, a.lerp(b, .88) + n_], .00045, 'grey_plastic', 5))
    part('ca_shift_boot', *o, smooth=60)
    K = Frame(top + V((0, 0, .004)), u=(-1, 0, 0), v=(0, -1, 0)); kb = K.lathe([(0, .0070), (0, .0125), (.003, .0138), (.020, .0152), (.040, .0190), (.056, .0224), (.066, .0235), (.074, .0222), (.0800, .0170), (.0826, .0090), (.0832, 0)], material='vinyl_dash', seg=48); kb = wrap(kb, lambda x, y, z: V((x, top.y + (y - top.y) * 1.06, top.z + .004 + (z - top.z - .004) * .84)), 0, 0)
    g = [[(-.62, .45), (-.62, -.45)], [(0, .45), (0, -.45)], [(.62, .45), (.62, -.45)], [(-.62, 0), (.62, 0)]]; o = [kb, K.lines(g, 0, 0, .0703, .0095, .0006), K.lathe([(-.004, .0128), (.004, .0136), (.004, .0120), (-.004, .0110)], material='black_plastic', closed=True)]
    for t, a, b in (('1', -.62, .72), ('2', -.62, -.72), ('3', 0, .72), ('4', 0, -.72), ('5', .62, .72), ('R', .62, -.72)): o.append(K.text(t, a * .0095, b * .0095, .0032, .0701 - (abs(a) > 0) * .0005))
    part('ca_shift_knob', *o)

for g in DO: globals()['g_' + g]()
export('cabin' if set(DO) == set(ALL) else '_ca_' + '_'.join(DO))
