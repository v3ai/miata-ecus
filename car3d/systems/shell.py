"""System `shell`: the unibody under the outer skin. Every pressing is a real sheet: a surface through measured cross sections (Surf), cut to its outline with
holes, beads and embossed fields (panel), given its gauge and flanges. Left-hand pieces are drawn at x > 0 and mirrored; what differs left and right is drawn twice.
Side members, reference holes and mounting points follow Mazda's underbody dimensions (1990 workshop manual): z = height + 0.104, y = station - 0.621.
The numbers below are drawn with y = station - 0.638; everything moves YS = 0.017 to the rear at the end, and what comes from hard.py or susp_if.py is taken back by YS first."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lib import *
import lib
import susp_if
import numpy as np, random
from mathutils.geometry import delaunay_2d_cdt
reset(); random.seed(96)
YS = .017; _b = lambda p: (p[0], p[1] - YS, *p[2:])
class SI:                                               # susp_if in the drawing's own stations
    F_SUB_STUDS, F_SUB_REAR, R_SUB_STUDS = [[_b(p) for p in q] for q in (susp_if.F_SUB_STUDS, susp_if.F_SUB_REAR, susp_if.R_SUB_STUDS)]; JOINT_LOW, JOINT_UP = _b(susp_if.JOINT_LOW), _b(susp_if.JOINT_UP)
    F_PAD_Z, R_PAD_Z, F_TOP_HOLE_R, F_TOP_STUDS_R, F_TOP_STUDS_DIR, FIREWALL_SHAFT_HOLE_R = susp_if.F_PAD_Z, susp_if.R_PAD_Z, susp_if.F_TOP_HOLE_R, susp_if.F_TOP_STUDS_R, susp_if.F_TOP_STUDS_DIR, susp_if.FIREWALL_SHAFT_HOLE_R
TOWER_F, TOWER_R, SHIFT = _b(TOWER_F), _b(TOWER_R), _b(SHIFT); FIREWALL_Y -= YS; DOOR_Y = tuple(y - YS for y in DOOR_Y)
TANK_FLANGE, TANK_TOP = [[(y - YS, z) for y, z in q] for q in (TANK_FLANGE, TANK_TOP)]
PU, US, ZN, PL, RU = 'paint_under', 'underseal', 'zinc', 'black_plastic', 'rubber'
A = np.array
unit = lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)

# ------------------------------------------------------------------------------------------------ sheet metal kit
class Surf:
    """Surface through cross sections (each a list of 3D corners, same count). u runs from section to section (its values: us), v along the section in metres;
    corners are rounded over rv, sections blended over ru. `up` = the side the stampings rise to and the first material lies on."""
    def __init__(s, secs, us=None, rv=.012, ru=.03, up=(0, 0, 1)):
        s.C = A(secs, float); m = s.C.shape[1]
        s.us = A(us, float) if us is not None else np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.C, axis=0), axis=2).mean(1))])
        s.vs = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(s.C, axis=1), axis=2).mean(0), 1e-4))])
        rv = rv if hasattr(rv, '__len__') else [rv] * m; s.rv = [min(r, *(.48 * d for d in (np.diff(s.vs)[max(0, i - 1):i + 1]))) for i, r in enumerate(rv)]
        s.ru = [min(ru, *(.48 * d for d in np.diff(s.us)[max(0, i - 1):i + 1])) for i in range(len(s.us))]
        s.flip = 1; q = A([[a, b] for a in np.linspace(s.us[0], s.us[-1], 9) for b in np.linspace(s.vs[0], s.vs[-1], 9)]); s.flip = 1 if (s.N(q) @ A(up, float)).sum() > 0 else -1
    @staticmethod
    def _w(x, k, r):                   # weights of the knots: straight between them, rounded near them
        n = len(k); W = np.zeros((len(x), n)); i = np.clip(np.searchsorted(k, x, 'right') - 1, 0, n - 2); done = np.zeros(len(x), bool)
        for j in range(1, n - 1):
            q = np.where(np.abs(x - k[j]) < r[j])[0]
            if len(q) and r[j] > 1e-6:
                t = (x[q] - k[j] + r[j]) / (2 * r[j]); a = 1 - r[j] / (k[j] - k[j - 1]); b = r[j] / (k[j + 1] - k[j])
                W[q, j - 1] += (1 - t) ** 2 * (1 - a); W[q, j] += (1 - t) ** 2 * a + 2 * t * (1 - t) + t ** 2 * (1 - b); W[q, j + 1] += t ** 2 * b; done[q] = True
        q = np.where(~done)[0]; j = i[q]; t = (x[q] - k[j]) / (k[j + 1] - k[j]); W[q, j] += 1 - t; W[q, j + 1] += t; return W
    def P(s, q): q = np.atleast_2d(A(q, float)); return np.einsum('ni,nj,ijk->nk', s._w(q[:, 0], s.us, s.ru), s._w(q[:, 1], s.vs, s.rv), s.C)
    def N(s, q):
        q = np.atleast_2d(A(q, float)); e = 2e-4; n = np.cross(s.P(q + [e, 0]) - s.P(q - [e, 0]), s.P(q + [0, e]) - s.P(q - [0, e])); return unit(n) * s.flip
    def p(s, q): return V(s.P(q)[0])
    def n(s, q): return V(s.N(q)[0])
    def lines(s):
        f = lambda k, r: [x for j in range(1, len(k) - 1) for x in ([k[j] + r[j] * t for t in ((-1, -.33, .33, 1) if r[j] > .013 else (-1, 0, 1))] if r[j] > 1e-6 else [k[j]])]
        return f(s.us, s.ru), f(s.vs, s.rv)
    def at(s, x=None, y=None, z=None):
        """(u, v) of the point of the surface nearest to the coordinates given (leave one or two out)."""
        w = A([c is not None for c in (x, y, z)], float); p = A([c or 0. for c in (x, y, z)]); lo, hi = A([s.us[0], s.vs[0]]), A([s.us[-1], s.vs[-1]]); a, b = lo, hi
        for k in range(5):
            q = A([[i, j] for i in np.linspace(a[0], b[0], 33) for j in np.linspace(a[1], b[1], 33)]); c = q[np.argmin((((s.P(q) - p) * w) ** 2).sum(1))]; d = (b - a) / 12; a, b = np.maximum(lo, c - d), np.minimum(hi, c + d)
        return tuple(c)
    def rect(s): return [(s.us[0], s.vs[0]), (s.us[-1], s.vs[0]), (s.us[-1], s.vs[-1]), (s.us[0], s.vs[-1])]

class F:
    """A field: rounded rectangle centre c, half sizes hx, hy, corner radius r, turned by rot degrees. Used for holes, beads, domes."""
    def __init__(s, c, hx, hy=None, r=None, h=.004, ramp=.006, rot=0):
        hy = hx if hy is None else hy; s.c, s.hx, s.hy, s.r, s.h, s.k = c, hx, hy, min(hx, hy) if r is None else r, h, min(ramp, min(hx, hy) * .98); a = math.radians(rot); s.a, s.b = math.cos(a), math.sin(a)
    def sd(s, q):
        d = q - A(s.c); x = np.abs(d[:, 0] * s.a + d[:, 1] * s.b) - s.hx + s.r; y = np.abs(-d[:, 0] * s.b + d[:, 1] * s.a) - s.hy + s.r
        return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - s.r
    def loop(s, d=0):
        hx, hy, r = s.hx - d, s.hy - d, max(s.r - d, 0); o = []
        if hx < 2e-4 or hy < 2e-4: return []
        n = max(2, min(7, int(2 + r * 95)))
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(n + 1 if r > 1e-4 else 1):
                t = math.radians(a0 + 90 * k / n); x, y = sx * (hx - r) + r * math.cos(t), sy * (hy - r) + r * math.sin(t); o.append((s.c[0] + x * s.a - y * s.b, s.c[1] + x * s.b + y * s.a))
        return [p for i, p in enumerate(o) if math.dist(p, o[i - 1]) > 1e-5]
    def hgt(s, q): t = np.clip(-s.sd(q) / s.k, 0, 1); return s.h * t * t * (3 - 2 * t)

def bead(p, q, w=.022, h=.004, ramp=.007):
    p, q = A(p, float), A(q, float); d = q - p; L = np.linalg.norm(d); return F(tuple((p + q) / 2), L / 2, w / 2, w / 2, h, ramp, math.degrees(math.atan2(d[1], d[0])))
def lipped(c, hx, hy=None, r=None, h=.004, w=.007, rot=0):        # collar drawn round a hole
    hy = hx if hy is None else hy; return F(c, hx + w, hy + w, (min(hx, hy) if r is None else r) + w, h, w, rot)

def inside(poly, q):
    P = A(poly); x, y = q[:, 0], q[:, 1]; c = np.zeros(len(q), bool); j = len(P) - 1
    for i in range(len(P)):
        a, b = P[i], P[j]; m = (a[1] > y) != (b[1] > y); c ^= m & (x < (b[0] - a[0]) * (y - a[1]) / ((b[1] - a[1]) or 1e-12) + a[0]); j = i
    return c

def panel(S, outline=None, holes=(), feats=(), t=.0011, top=PU, bot=US, step=.07, name='panel', paint=None):
    """The sheet. outline: polygon in (u, v), default the whole surface. holes: F or polygons. feats: F, raised by h along the `up` side. paint(p, n) may name the material of a face."""
    out = outline or S.rect(); V2, E2 = [], []
    def add(L, closed=True, st=step):
        n = len(L); pts = []
        for i in range(n if closed else n - 1):
            a, b = A(L[i], float), A(L[(i + 1) % n], float); m = max(1, int(math.dist(a, b) / st + .5)); pts += [a + (b - a) * k / m for k in range(m)]
        if not closed: pts.append(A(L[-1], float))
        b0 = len(V2); V2.extend(pts); E2.extend((b0 + i, b0 + (i + 1) % len(pts)) for i in range(len(pts) if closed else len(pts) - 1))
    add(out); lo, hi = A(out).min(0), A(out).max(0); ul, vl = S.lines()
    for x in ul:
        if lo[0] < x < hi[0]: add([(x, lo[1]), (x, hi[1])], False, step * 1.5)
    for y in vl:
        if lo[1] < y < hi[1]: add([(lo[0], y), (hi[0], y)], False, step * 1.5)
    for f in feats:
        for d in ((0, f.k * .3, f.k * .7, f.k) if f.k > .0095 else (0, f.k * .5, f.k)):
            L = f.loop(d + 1e-5)
            if len(L) > 2: add(L, True, max(step, .03))
    hp = [h.loop() if isinstance(h, F) else list(h) for h in holes]
    for L in hp: add(L)
    nx, ny = [max(2, int((hi - lo)[i] / step + .5)) for i in (0, 1)]; g = A([[lo[0] + (hi - lo)[0] * (i + .5 * (j % 2)) / nx, lo[1] + (hi - lo)[1] * j / ny] for i in range(nx) for j in range(1, ny)])
    ok = inside(out, g)
    for f in list(feats) + [h for h in holes if isinstance(h, F)]: ok &= f.sd(g) > step * .3
    for x in ul: ok &= np.abs(g[:, 0] - x) > step * .25
    for y in vl: ok &= np.abs(g[:, 1] - y) > step * .25
    V2.extend(g[ok]); r = delaunay_2d_cdt([Vector((float(p[0]), float(p[1]))) for p in V2], E2, [], 0, 2e-5, False); q = A([[p.x, p.y] for p in r[0]]); T = A([list(f) for f in r[2] if len(f) == 3])
    c = q[T].mean(1); k = inside(out, c)
    for L in hp: k &= ~inside(L, c)
    a = q[T]; area = np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1])); T = T[k & (area > 1e-11)]
    ids = np.unique(T); mp = -np.ones(len(q), int); mp[ids] = range(len(ids)); q = q[ids]; T = mp[T]
    p = S.P(q); n = S.N(q); h = sum((f.hgt(q) for f in feats), np.zeros(len(q))); p = p + n * h[:, None]
    fn = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]); w = (fn * n[T].mean(1)).sum(1) < 0; T[w] = T[w][:, ::-1]; fn[w] *= -1; vn = np.zeros_like(p)
    for i in range(3): np.add.at(vn, T[:, i], fn)
    vn = unit(vn); k = len(p); verts = np.concatenate([p, p - vn * t]); faces = T.tolist() + (T[:, ::-1] + k).tolist(); ec = set()
    for f in T.tolist():
        for i in range(3): ec.add((f[i], f[(i + 1) % 3]))
    rim = [(a, b) for a, b in ec if (b, a) not in ec]; faces += [(b, a, a + k, b + k) for a, b in rim]
    names = [top] + ([bot] if bot != top else []); m = len(T); mi = [0] * m + [len(names) - 1] * m + [len(names) - 1 if bot == US and p[a][2] < .30 else 0 for a, b in rim]
    if paint:
        fc, fu = p[T].mean(1), unit(fn)
        for i in range(m):
            for side, j in ((1, i), (-1, m + i)):
                x = paint(fc[i], fu[i] * side)
                if x:
                    if x not in names: names.append(x)
                    mi[j] = names.index(x)
    return mesh(name, verts, faces, names, mi)
def mesh(name, verts, faces, names, mi):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces); [me.materials.append(mat(x)) for x in names]; me.polygons.foreach_set('material_index', mi); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def spots(S, a, b, pitch=.055, r=.0034, material=PU, side=1):
    """Row of spot welds from (u, v) a to b: shallow dished rounds pressed by the electrodes."""
    a, b = A(a, float), A(b, float); L = np.linalg.norm(S.P(b)[0] - S.P(a)[0]); m = max(1, int(L / max(pitch, .05))); vs, fs = [], []
    q = A([a + (b - a) * (k + .5) / m for k in range(m)]); P, Nn = S.P(q), S.N(q) * side; off = 0 if side > 0 else .0013
    for p, n in zip(P, Nn):
        _, u, w = lib._frame(n); i = len(vs); rg = lambda rr, h: [V(p) + (u * math.cos(TAU * k / 6) + w * math.sin(TAU * k / 6)) * rr + V(n) * (h + off) for k in range(6)]
        vs += rg(r * 1.25, -.0001) + rg(r, .0005) + [V(p) + V(n) * (.00015 + off)]; fs += [(i + k, i + (k + 1) % 6, i + 6 + (k + 1) % 6, i + 6 + k) for k in range(6)] + [(i + 6 + k, i + 6 + (k + 1) % 6, i + 12) for k in range(6)]
    return mesh('spots', vs, fs, [material], [0] * len(fs))
def seal(pts, r=.0045, material=PU, seg=5, n=3):
    """Seam sealer, laid by hand: an uneven string pressed into the joint."""
    P = smooth_path(pts, n); return tube([p + V([random.uniform(-.0006, .0006) for _ in 'xyz']) for p in P], [r * random.uniform(.8, 1.15) for _ in P], material, seg, 'seal')
def seal_uv(S, a, b, r=.0045, n=14, material=PU): a, b = A(a, float), A(b, float); return seal([S.p(a + (b - a) * k / n) + S.n(a + (b - a) * k / n) * (r * 1.15 + .0004) for k in range(n + 1)], r, material, n=2)
def plug(p, axis, r, material=RU, h=.004):
    """Rubber plug snapped into a hole of radius r: flat brim with a dished middle."""
    return lathe([(-.006, 0), (-.006, r - .002), (-.004, r + .0015), (-.0015, r - .0002), (0, r - .0002), (0, r + .006), (h * .5, r + .0065), (h, r + .004), (h, r * .8), (h * .45, r * .7), (h * .45, r * .3), (h * .9, r * .2), (h * .9, 0)], p, axis, 24, material, 'plug')
def plug_at(S, q, r): return plug(S.p(q), S.n(q), r)
def grommet(p, axis, r, material=RU, tube_r=0):
    q = tube_r or r * .55; return lathe([(-.007, q), (-.007, r + .003), (-.003, r + .005), (-.001, r - .001), (.001, r - .001), (.002, r + .006), (.006, r + .004), (.011, q + .003), (.012, q)], p, axis, 24, material, 'grommet', True)
def weldnut(p, axis, d=.008, material=PU): return nut(V(p), V(axis).normalized(), d, material)
def pair(pid, make, smooth=35):
    """Left piece from make(1), right piece from make(-1), both drawn at x > 0; the right one is mirrored."""
    for s, e in ((1, '_l'), (-1, '_r')):
        o = join([x for x in make(s) if x], 'tmp' + pid + e)
        if s < 0: o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); o.data.flip_normals()
        part(pid + e, o, smooth=smooth)
def ringsheet(rings, t=.0012, top=PU, bot=US, name='rings'):
    """Closed drawn cup: rings of 3D points (same count); `top` lies outside, the thickness goes inwards."""
    n = len(rings[0]); R = A(rings, float); m = len(R); p = R.reshape(-1, 3); T = A([(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)])
    fn = np.cross(p[T[:, 2]] - p[T[:, 0]], p[T[:, 3]] - p[T[:, 1]]); c = p[T].mean(1) - p.mean(0)
    if (fn * c).sum() < 0: T = T[:, ::-1]; fn = -fn
    vn = np.zeros_like(p)
    for i in range(4): np.add.at(vn, T[:, i], fn)
    q = p - unit(vn) * t; k = len(p); T = np.concatenate([T[:, [0, 1, 2]], T[:, [0, 2, 3]]]); f = T.tolist() + (T[:, ::-1] + k).tolist() + [(i * n + j, i * n + (j + 1) % n, k + i * n + (j + 1) % n, k + i * n + j) for i in (0, m - 1) for j in range(n)]
    return fix_normals(mesh(name, np.concatenate([p, q]), f, [top, bot], [0] * len(T) + [1] * len(T) + [0] * (2 * n)))
def rr(cx, cy, hx, hy, r, n=7):       # rounded rectangle as points, always the same count
    return [(cx + sx * (hx - r) + r * math.cos(math.radians(a0 + 90 * k / n)), cy + sy * (hy - r) + r * math.sin(math.radians(a0 + 90 * k / n))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for k in range(n + 1)]
def flat(z, x0, x1, y0, y1, up=(0, 0, 1)): return Surf([[(x0, y0, z), (x0, y1, z)], [(x1, y0, z), (x1, y1, z)]], [x0, x1], up=up)      # u = x, v = y - y0
def zat(S, x, y): return float(S.P(S.at(x, y))[0][2])
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def ip(y, tab, i=1): return float(np.interp(y, [q[0] for q in tab], [q[i] for q in tab]))
import skin as SK, functools                                # the outer skin; everything here stays inside it
SKW = min(1, WIDTH / 2 / max(SK.half_width(y, z) for y in (0, .1, 1., 1.3) for z in (.45, .5, .55)))      # no wider than the published width
@functools.lru_cache(None)
def _sk(k, a, b): return SK.top_z(abs(a) / SKW, b) if k else SK.half_width(a, b) * SKW
def skin(x, y): return _sk(1, round(abs(x), 4), round(y + YS, 4))          # height of the skin at (x, y)
def skin_x(y, z): return _sk(0, round(y + YS, 4), round(z, 4))            # its half width at (y, z)
# ------------------------------------------------------------------------------------------------ engine bay
# side member and its sloping rear part: y, inner edge, outer edge, underside, upper edge
RF = [(-.636, .346, .454, .435, .5195), (.13, .346, .454, .433, .5195), (.21, .346, .454, .402, .500), (.27, .346, .452, .352, .425), (.33, .286, .450, .303, .378), (.379, .263, .448, .267, .345), (.44, .263, .448, .224, .290), (.501, .263, .448, .183, .245), (.548, .276, .448, .163, .216), (.588, .350, .448, .160, .2045), (.62, .350, .447, .160, .2045), (.74, .346, .447, .160, .2045)]
def rail_f(s):
    S = Surf([[(b, y, z1), (b, y, z0), (a, y, z0), (a, y, z1), (a - .001, y, z1 + .001)] for y, a, b, z0, z1 in [(*q[:4], q[4] - .0020) for q in RF]], [q[0] for q in RF], rv=[0, .008, .008, .001, 0], ru=.028, up=(0, 0, -1)); st = SI.F_SUB_STUDS
    at = lambda y, z, x: S.at(x, y, z); H = [F(at(-.468, .435, .400), .008), F(at(.132, .433, .400), .009, .006), F(at(.607, .160, .400), .006), F(at(-.58, .435, .37), .005, .008)] + [F(at(y, z, .30), .0065) for _, y, z in SI.F_SUB_REAR]
    H += [F(at(y, .478, .346), r) for y, r in ((-.59, .006), (-.52, .010), (-.44, .006), (-.33, .012), (-.22, .006), (-.12, .006), (.10, .010))] + [F(at(y, .478, .454), r) for y, r in ((-.52, .010), (-.38, .006), (-.20, .012), (.12, .012))]
    f = [bead(at(-.29, .478, .346), at(-.24, .478, .346), .022, .003), bead(at(-.09, .478, .346), at(.06, .478, .346), .020, -.003)] + [F(at(y, z, .30), .020, h=.0015, ramp=.004) for _, y, z in SI.F_SUB_REAR]
    o = [panel(S, None, H, f, .0016, US, US, paint=lambda p, n: PU if n[0] < -.5 and p[1] < .30 else None)]
    # seat of the subframe: doubled plate with the two studs' nuts behind it
    x, y, z = st[0][0], (st[0][1] + st[1][1]) / 2, SI.F_PAD_Z; R = [[(a, b, zz) for a, b in rr(x - .006, y, hx, hy, .010)] for zz, hx, hy in ((z, .020, .050), (z, .038, .068), (z + .003, .042, .072), (.433, .046, .078))]; o.append(ringsheet(R, .002, US, US)); o.append(plate(rr(0, 0, .038, .068, .010), .0025, (x - .006, y, z + .0013), (1, 0, 0), (0, 1, 0), [(.006, a - y, .007) for _, a, _ in st], US, .0004))
    o += [weldnut((a, b, z + .003), (0, 0, 1), .012) for a, b, _ in st] + [weldnut((a, b, c + .0025), (0, .5, 1), .010) for a, b, c in SI.F_SUB_REAR]
    o.append(plate([(.336, .372), (.462, .372), (.462, .566), (.336, .566)], .003, (0, -.6385, 0), (1, 0, 0), (0, 0, 1), [(.400, .545, .005), (.352, .405, .005), (.446, .405, .005), (.40, .475, .024)], PU))      # end plate for the bumper bracket
    return o + [spots(S, (-.62, S.vs[1] * .10), (.12, S.vs[1] * .10), .04, material=US)]
pair('sh_rail_f', rail_f)

LZ = .5205                                             # the flat land inside the engine bay
LIP = [(.346, -.636), (.346, .235), (.335, .285), (.285, .335), (.262, .366), (.256, .3765)]
LAND_E = [(.619, -.636)], [0], -.62                    # front outer corner: points, their radii, first weld spot
def land(s):                                          # upper plate of the side member and the wide shelf in front of the firewall
    X0, Y0 = .19, -.636; S = flat(LZ, X0, .650, Y0, .612); q = lambda x, y: (x, y - Y0)
    o = [q(*p) for p in round_poly(LIP + [(.256, .3775), (.622, .3775), (.578, .300), (.508, .215), (.474, .130), (.474, .098), (.446, .085), (.446, -.065), (.474, -.078), (.474, -.100), (.502, -.165), (.560, -.270), (.603, -.365), (.618, -.465)] + LAND_E[0], [0, .05, .05, .04, .02, .002, 0, .004, .04, .04, .012, .012, .012, .012, .04, .05, .06, .06, .05, .04] + LAND_E[1], 5)]
    H = [F(q(x, y), r) for x, y, r in ((.39, -.56, .007), (.365, -.48, .011), (.43, -.47, .006), (.375, -.36, .008), (.43, -.30, .011), (.365, -.19, .006), (.39, -.14, .006), (.365, .06, .009), (.40, .165, .011), (.36, .22, .006), (.45, .245, .007), (.515, -.44, .012), (.50, -.57, .007), (.555, -.42, .005), (.31, .352, .006), (.49, .285, .011), (.565, .335, .009))] + [F(q(.375, .115), .010, .006)]
    f = [F(q(.40, .325), .045, .026, .02, .004), F(q(.565, .335), .020, h=.0025), F(q(.49, .285), .022, h=.0025), bead(q(.410, -.60), q(.410, -.22), .018, .0025), F(q(.515, -.44), .034, .055, .016, .003), bead(q(.545, -.60), q(.545, -.53), .018, .003), F(q(.40, .165), .024, h=-.0025), F(q(.365, -.48), .022, h=-.0025)]
    if s > 0: H = [h for h in H if not (.29 < h.c[0] < .41 and h.c[1] > .25 - Y0)] + [F(q(.349, .334), .042, .060, .034)]          # lower steering joint
    r = [panel(S, o, H, f, .0014, PU, US)]
    pp = smooth_path([(x, y, LZ) for x, y in LIP], 5); L = Surf([[(p.x, p.y, LZ + .0003), (p.x - .003, p.y, LZ - .012)] for p in pp], up=(-1, 0, 0), ru=0, rv=0); i = [k for k, p in enumerate(pp) if p.y < .262]; r.append(panel(L, [(0, 0), (L.us[i[-1]], 0), (L.us[i[-1]], L.vs[-1]), (0, L.vs[-1])] if s > 0 else None, t=.0014, top=PU, bot=PU, step=.08))
    r += [spots(S, q(.354, -.62), q(.354, .20), .035), spots(S, q(.608, LAND_E[2]), q(.608, -.48), .035), *[seal([(x, FIREWALL_Y - .003, LZ + .002) for x in np.linspace(a, b, 8)], .006) for a, b in (((.260, .300), (.402, .590)) if s > 0 else ((.260, .420), (.420, .590)))]]
    r += [bolt((x, y, LZ + .0007), (0, 0, 1), .010, .02, 'zinc_yellow') for x, y in ((.39, -.56), (.45, .245))]
    return r + [plug((.49, .285, LZ + .0025), (0, 0, 1), .011), plug((.565, .335, LZ + .0025), (0, 0, 1), .009), plug((.365, -.48, LZ - .0025), (0, 0, 1), .011), plug((.40, .165, LZ - .0025), (0, 0, 1), .011)]
pair('sh_rail_plate', land)

# inner wing, stations along the car: foot, bulge over the wheel, shoulder, upper edge; it swells inwards round the spring tower (after photos of bare 1994 cars)
AP = [(-.56, .604, (.612, .545), (.616, .568), (.618, .582), .622), (-.46, .602, (.611, .548), (.616, .582), (.619, .606), .626), (-.36, .588, (.606, .552), (.617, .605), (.623, .645), .630), (-.26, .545, (.560, .560), (.594, .630), (.620, .686), .632), (-.165, .490, (.508, .568), (.565, .625), (.624, .700), .637), (-.09, .460, (.483, .585), (.545, .672), (.630, .722), .642), (.12, .460, (.483, .585), (.545, .680), (.632, .734), .648),
      (.215, .490, (.512, .582), (.565, .685), (.634, .741), .652), (.30, .560, (.574, .592), (.600, .698), (.638, .748), .656), (.3765, .608, (.614, .600), (.622, .700), (.642, .756), .659)]
AU = AP + [(.50, 0, 0, 0, 0, .664), (.598, 0, 0, 0, 0, .665)]          # the box above it runs on to the hinge pillar
WT = lambda x, y: ip(y, ((-.56, .600), (-.46, .628), (-.275, .702), (-.10, .750), (0, .764), (.245, .781), (.40, .785), (.60, .787)))      # height of the edge the front wing is bolted to
def apron_secs():
    out = []
    for y, a, b, c, d, xt in AP: zt = WT(xt, y); dz = min(d[1], zt - .012); out.append([(a - .022, y, LZ + .0012), (a, y, LZ + .003), (b[0], y, b[1]), (c[0], y, min(c[1], dz - .012)), (d[0], y, dz), (xt, y, zt), (xt + .020, y, zt + .001)])
    return out
APRON = Surf(apron_secs(), [q[0] for q in AP], rv=[0, .010, .030, .05, .014, .004, 0], ru=.05, up=(-1, 0, 1))
def cut(o, tools):                                      # as in lib, but a cut that eats the sheet is undone and reported
    m = o.data.copy(); n = len(m.polygons); lib.cut(o, tools)
    if len(o.data.polygons) < .6 * n: print('CUT FAILED', o.name, n, len(o.data.polygons)); o.data = m
    return o
def hole(p, d, r, l=.035):                              # cutter for a pipe or cable: point on the car, direction, radius, half length
    p, d = V(p) - V((0, YS, 0)), V(d).normalized(); return cyl(tuple(p - d * l), tuple(p + d * l), r, PU, 24)
def rim(p, d, r): return grommet(tuple(V(p) - V((0, YS, 0))), V(d).normalized(), r, tube_r=r * .72)
TCH = lambda: hole((.278, .391, .722), (.024, .020, -.026), .011, .026)          # throttle cable
def apron(s):
    S = APRON; at = S.at; T = TOWER_F; v0, v1 = S.vs[1] + .006, at(.560, T[1])[1]; ve = S.vs[-1]
    H = []; oa = round_poly([(S.us[0], 0), (T[1] - .086, 0), (T[1] - .086, v1), (T[1] + .086, v1), (T[1] + .086, 0), (S.us[-1], 0), (S.us[-1], ve), (S.us[0], ve)], [0, .004, .03, .03, .004, 0, 0, 0], 6)      # open to the inside of the spring tower
    f = [F(at(x, y, None if x else .600), r, h=h, ramp=.012) for y, x, r, h in ((-.275, .575, .036, .005), (-.175, .535, .034, .006), (.195, .565, .036, -.006), (-.41, None, .018, .004))] + [bead(at(.622, -.06), at(.626, .18), .018, .004), F(at(None, .303, .646), .084, .038, .020, -.024, .018) if s > 0 else F(at(None, .230, .694), .094, .046, .020, -.036, .018), bead(at(None, .335, .57), at(None, .335, .71), .018, .004)]
    H += [F(at(.575, -.275), .020), F(at(.535, -.175), .006), F(at(None, -.41, .590), .006), F(at(None, -.50, .570), .007), F(at(.565, .195), .015 if s > 0 else .020), F(at(None, .238, .634), .027) if s < 0 else F(at(None, .285, .64), .011), F(at(None, .305, .575), .010), F(at(None, -.33, .640), .005), F(at(.612, .15), .005)]
    ys = (-.50, -.275, -.16, .06, .28); H += [F((y, ve - .010), .0042) for y in ys]
    p0 = panel(S, oa, H, f, .0010, PU, US); o = [cut(p0, ([] if s > 0 else [hole((.545, .108, .663), (1, 0, 0), .021, .06)]) + [box(tuple(V((.636, -.296, .686)) - V((0, YS, 0))), (.044, .044, .034), PU, .006)]), spots(S, (-.55, .012), (-.10, .012), .04), spots(S, (.12, .012), (.37, .012), .04), seal_uv(S, (-.55, S.vs[1] + .003), (-.09, S.vs[1] + .003)), seal_uv(S, (.11, S.vs[1] + .003), (.37, S.vs[1] + .003))]      # box: room for the raised headlight lid's corner
    vm = (v0 + v1) / 2; o.append(seal([S.p((T[1] + a, v)) for a, v in ((-.092, v0), (-.094, vm), (-.080, v1), (0, v1 + .008), (.080, v1), (.094, vm), (.092, v0))]))
    return o + [plug_at(S, at(None, .305, .575), .010)] + [nut(S.p((y, ve - .010)) - V((0, 0, .0075)), (0, 0, 1), .006, 'zinc') for y in ys]
pair('sh_apron', apron)

LIP_F = -.003                                          # collar round the hole, down
def tower_f(s):
    x, y, z = TOWER_F; z += .0033; zb = LZ + .0015; S = flat(z, x - .1, x + .1, y - .1, y + .1); q = lambda a, b: (x + a, b + .1); d = SI.F_TOP_STUDS_DIR; k = SI.F_TOP_STUDS_R; studs = [(d[0] * k * j, d[1] * k * j) for j in (1, -1)]; ho = max(SI.F_TOP_HOLE_R, .031)
    o = [panel(S, [q(a, b) for a, b in rr(0, 0, .061, .072, .036)], [F(q(0, 0), ho)] + [F(q(*p), .0053) for p in studs], [lipped(q(0, 0), ho, h=LIP_F, w=.006)] + [F(q(*p), .0115, h=.0015, ramp=.003) for p in studs], .0023, PU, US, .03)]
    R = [[(a, b, zz) for a, b in rr(x + dx, y, hx, hy, r)] for zz, dx, hx, hy, r in ((z, 0, .061, .072, .036), (z - .0025, 0, .0655, .0765, .040), (z - .010, 0, .0685, .0795, .042), (z - (z - zb) * .5, -.001, .0715, .0835, .043), (zb + .012, -.002, .0750, .0875, .045), (zb + .003, -.003, .0790, .0915, .048), (zb + .0008, -.004, .0900, .1025, .056))]
    if YEAR > 2000:                                     # 16 inch tyre at full lock: towards the wheel the wall runs straight down without a flare, outside the spring, and both its corners are drawn in (shape: an estimate)
        xl = lambda b: ip(b + YS, [(-.060, .5310), (-.037, .5422), (-.031, .5530), (-.012, .5668), (.081, .5668), (.090, .5550), (.096, .5480)]); k = next(i for i, r_ in enumerate(R) if r_[0][2] < .540); t_ = (.5485 - R[k][0][2]) / (R[k - 1][0][2] - R[k][0][2])
        R.insert(k, [(a + (c - a) * t_, b + (d - b) * t_, .5485) for (a, b, _), (c, d, _) in zip(R[k], R[k - 1])]); R = [r_ + [tuple(V(r_[-1]).lerp(V(r_[0]), f_)) for f_ in (.15, .3, .5, .7, .85)] for r_ in R]      # more points along the side to the wheel
        mid = lambda a, b: a > .530 and -.031 < b + YS < .090; R = [[((xl(b) if mid(a, b) else min(a, xl(b))) if zz < .549 else max(a, xl(b) - .0008) if zz < .600 and mid(a, b) and -.012 <= b + YS <= .081 else a, b, zz) for a, b, zz in r_] for r_ in R]
    o.append(cut(ringsheet(R, .0023), [box((.503, .1375 - YS, .520), (.050, .045, .060), PU, 0)]))      # foot free of the brake pipe behind the tower
    for y1, sg in ((y - .088, -1), (y + .088, 1)):       # stiffeners standing against the tower, front and rear, each with its folded edge
        zt = z - .010; xa, xb = .352, x - .050; pl = round_poly([(xa, zb), (xa, zb + .022), (.388, zb + .050), (xb - .012, zt), (xb, zt), (xb, zb)], [0, .006, .02, .012, .004, 0], 4); o.append(plate(pl, .0016, (0, y1, 0), (1, 0, 0), (0, 0, 1), [(.392, zb + .030, .006)], PU, .0004)); ed = sorted((a, b) for a, b in pl if b > zb + .016 and a < xb - .002)
        if YEAR > 1993 or s < 0 or sg > 0: o.append(panel(Surf([[(a, y1, b), (a, y1 + sg * .012, b)] for a, b in ed], up=(-.5, 0, 1), ru=0, rv=0), t=.0016, top=PU, bot=PU))      # not at the left front until 1993: the 1.6's air box stands there
        o += [panel(Surf([[(a, y1, zb + .0012), (a, y1 + sg * .016, zb + .0012)] for a in (xa, xb)]), t=.0014, top=PU, bot=PU)]
    return o + [seal([(a, b, zb + .003) for a, b in rr(x - .003, y, .081, .094, .050)][8:24], .004)] + [cyl((x - .089, y - .05 + .02 * k, zb + .0008), (x - .089, y - .05 + .02 * k, zb + .0018), .0034, PU, 10, bevel=.0005) for k in range(6)]
pair('sh_tower_f', tower_f)

def upper(s):                                          # box along the top edge of the inner wing
    secs = []
    for y, *_, x in AU:
        z = WT(x, y); w = min(.034, max(.006, skin_x(y, z - .03) - .012 - x - .012)); secs.append([(x + .0205, y, z - .0014), (x + .014, y, z - .004), (x + .012 + w, y, z - .030), (x + .012 + w, y, z - .060), (x - .002, y, z - .068)])
    S = Surf(secs, [q[0] for q in AU], rv=.006, ru=.05, up=(1, 0, 0)); m = (S.vs[2] + S.vs[3]) / 2
    return [(panel(S, None, [F((y, m), r) for y, r in ((-.44, .006), (-.30, .009), (-.05, .006), (.10, .009), (.25, .006), (.38, .011))], [bead((-.12, m), (-.06, m), .012, .002)], .0012, US, US)), spots(S, (-.55, .004), (.59, .004), .05, .0026, US)]
pair('sh_apron_upper', upper)

def lamp_bracket(s):                                   # triangular shelf on the inner wing behind the lamp
    ax = lambda y, z: float(S0.P(S0.at(None, y, z))[0][0]); S0 = APRON; Y = [a - YS for a in (-.140, -.165, -.200, -.240, -.262)]; xi = [min(ax(y, .672) - .004, ip(y, [(Y[0], .614), (Y[-1], .603)])) for y in Y]
    S = Surf([[(ax(y, .690) + .002, y, .690), (max(x + .004, ax(y, .690) - .004), y, .686), (x, y, .670), (x - .001, y, .658)] for x, y in zip(xi, Y)], rv=[0, .003, .004, 0], up=(-.3, 0, 1)); h = S.at(.613, -.238 - YS)
    B = Surf([[(ax(Y[-1], z) + .002, Y[-1], z), (min(ax(Y[-1], z) - .001, xi[-1] + k), Y[-1], z)] for z, k in ((.690, .020), (.670, 0), (.640, .008), (.615, .016))], up=(0, -1, 0), ru=0)
    p0 = panel(S, None, [F(h, .006)], [], .0014, PU, PU, .03); return [p0, panel(B, None, [], [], .0014, PU, PU, .03), bolt(S.p(h) + S.n(h) * .002, S.n(h), .006, .012)]
pair('sh_lamp_bracket', lamp_bracket)

ZS = lambda x: min(.628, skin(x, -.52) - .034)
def rad_support():
    o = []; xs = [-.572, -.52, -.41, -.36, -.30, -.13, -.09, .09, .13, .30, .36, .41, .52, .572]; secs = []
    for x in xs:                                         # flat bar at the rear edge, two lower plates with the round openings in front of it, ends in front of the lamps
        a = abs(x); z = ZS(x) if a < .38 else ZS(.38) - .010 - (a - .38) * .20; mid = a < .38; lo = .022 if .1 < a < .38 else .008; yf = -.606 if a > .55 else -.618 if a > .1 else -.552
        secs.append([(x, yf, z - lo - .014), (x, yf, z - lo), (x, -.548 if mid else -.590, z - lo), (x, -.534 if mid else -.578, z), (x, -.474 if mid else -.553, z), (x, -.471 if mid else -.550, z - .022)])
    S = Surf(secs, xs, rv=.006, ru=.022); at = S.at
    H = [F(at(s * .245, -.576), .0325) for s in (1, -1)] + [F(at(x, -.500), r) for x, r in ((-.20, .006), (-.13, .005), (0, .006), (.05, .005), (.10, .006), (.15, .005), (.33, .005))] + [F(at(s * x, -.585), r) for s in (1, -1) for x, r in ((.44, .005), (.50, .006), (.548, .007), (.155, .004), (.325, .004))]
    f = [lipped(at(s * .245, -.576), .0325, h=-.003, w=.005) for s in (1, -1)] + [F(at(s * .290, -.505), .021, h=.003) for s in (1, -1)] + [bead(at(-.09, -.503), at(-.03, -.503), .014, .002)]
    o.append(panel(S, None, H, f, .0012, PU, PU))
    for s in (1, -1):
        zz = ZS(.38) - .022; T = Surf([[(s * (.486 + a), -.598, zz - .084), (s * (.486 + a), -.612, zz - .082), (s * (.486 + a), -.612, zz - .012 - max(0, a) * .2), (s * (.486 + a), -.606, zz - .003 - max(0, a) * .2)] for a in (-.102, 0, .084)], [-.102, 0, .084], rv=.004, up=(0, -1, 0)); c = (0, T.vs[-1] / 2)      # lamp window frame under each end
        o.append(panel(T, None, [F(c, .072, .024, .022), F((-.091, c[1] + .015), .004), F((.074, c[1] + .034), .0035)], [lipped(c, .072, .024, .022, h=-.005, w=.006)], .0012, PU, PU))
        L = Surf([[(s * .384, -.613, zv), (s * .384, -.560, zv), (s * .366, -.480, zv)] for zv in (zz - .084, zz + .006)], up=(-s, 0, 0), rv=.01); o.append(panel(L, None, [F((L.us[-1] * .5, .06), .014)], t=.0012, top=PU, bot=PU))
        B = Surf([[(s * x, -.606, zz - .084), (s * x, -.553, zz - .085)] for x in (.385, .566)], up=(0, 0, -1)); o.append(panel(B, None, [F((.11, .027), .014)], [bead((.03, .027), (.07, .027), .014, .003)], .0012, PU, PU))
        o.append(panel(Surf([[(s * .567, y, zz - .086), (s * .571, y, zz - .042)] for y in (-.606, -.552)], up=(s, 0, 0)), t=.0012, top=PU, bot=PU))
        o.append(panel(Surf([[(s * (.570 - d), y, zq), (s * (.592 - d), y, zq + .002), (s * (.600 - d), y, zq + .024)] for y, zq, d in ((-.585, zz - .050, .020), (-.54, LZ + .002, 0))], up=(-s, 0, 1)), t=.0012, top=PU, bot=PU))
        o.append(plate(round_poly([(-.016, 0), (.016, 0), (.012, -.060), (-.012, -.060)], [0, 0, .010, .010]), .0016, (s * .32, -.612, ZS(.3) - .030), (1, 0, 0), (0, 0, 1), [(0, -.046, .0045)], PU, .0004))
        o.append(plate(round_poly([(.356, .515), (.392, .515), (.392, ZS(.38) - .018), (.356, ZS(.38) - .018)], .003), .0016, (0, -.560, 0), (s, 0, 0), (0, 0, 1), [(.374, .56, .006)], PU, .0004))      # foot on the side member
    return o
part('sh_rad_support', *rad_support())
for s, e in ((1, '_l'), (-1, '_r')): part('sh_bonnet_stop' + e, lathe([(-.010, 0), (-.010, .006), (0, .006), (0, .0145), (.003, .016), (.012, .0155), (.013, .013), (.016, .013), (.018, .0135), (.0215, .011), (.022, .004), (.020, 0)], (s * .290, -.505, ZS(.29) + .003), (0, 0, 1), 32, RU))

# ---- what one sees through the mouth, 1990-97: cross member, lock stay and the plastic air guide. Heights and depths here are the car's own; W_ takes them into this file's stations
W_ = lambda q: [[(x, y - YS, z) for x, y, z in s] for s in q]
def front_member_hi():
    """Mazda's catalogue, group 5310 (53-160B), and photos of a bare 1994 shell: a wide sheet at the height of the bumper brackets with a groove along its middle, its ends behind the flanges of the
    side members; below it at each end a plate with two windows that carries the towing eye. Nothing of it stands in the mouth."""
    xs = [-.3422, -.326, -.312, 0, .312, .326, .3422]; f = lambda x: -.6192 if abs(x) > .32 else -.6145
    S = Surf(W_([[(x, -.5915, .5345), (x, f(x), .5345), (x, f(x), .494), (x, f(x) + .008, .485), (x, f(x) + .008, .464), (x, f(x), .455), (x, f(x), .428), (x, -.6040, .428)] for x in xs]), xs, rv=[0, .005, .005, .004, .004, .005, .005, 0], ru=.006, up=(0, -1, 0)); at = S.at
    o = [] if YEAR > 1998 else [panel(S, None, [F(at(x, z=z), r) for x, z, r in ((.285, .512, .0045), (-.285, .512, .0045), (.110, .512, .0035), (-.110, .512, .0035), (.018, .512, .0042), (-.018, .512, .0042), (.060, .4745, .006), (-.060, .4745, .006), (.165, .4745, .005), (-.165, .4745, .005))], [], .0014, PU, PU)]
    for s in (1, -1):
        T = Surf(W_([[(s * x, -.5670, z), (s * x, -.5830, z), (s * x, -.5830, .4332), (s * x, -.5750, .4348)] for x, z in ((.300, .2912), (.345, .2912), (.400, .2912), (.462, .3070))]), [0, .045, .100, .162], rv=[0, .004, .004, 0], ru=.012, up=(0, -1, 0)); w = lambda x, z: T.at(s * x, None, z); v0, v1, v2, e = w(.31, .2913)[1], w(.31, .362)[1], w(.31, .406)[1], T.vs[-1]
        o.append(panel(T, [(0, 0), (.162, 0), (.162, v2), (.126, v2 + .004), (.122, v2 + .008), (.122, e), (.046, e), (.0445, e - .004), (.0430, v1 + .016), (.036, v1 + .004), (.028, v1), (.004, v1), (0, v1 - .004)], [F(w(.372, .360), .013, .028, .005), F(w(.425, .368), .014, .022, .005), F(w(.330 - .018, .343), .0066), F(w(.330 + .018, .343), .0066), F((.065, .008), .0038)],
                       [lipped(w(.425, .368), .014, .022, .005, h=.004, w=.005)], .0016, US, PU, .03))
    return o
part('sh_front_member', *front_member_hi())

def bumper_bracket(s):
    y = -.6402; B = ((.400, .545), (.352, .405), (.446, .405)); o = [plate(rr(.400, .470, .062, .094, .014), .0030, (0, y - .0015, 0), (1, 0, 0), (0, 0, 1), [(a, b, .005) for a, b in B], PU)]
    R = [[(a, y - d, b) for a, b in rr(.400, .470, hx, hz, .012)] for d, hx, hz in ((.0030, .044, .050), (.006, .040, .046), (.040, .036, .042), (.058, .036, .040), (.0605, .034, .038), (.0610, .012, .014))]; o.append(ringsheet(R, .0018, PU, PU))
    return o + [bolt((a, y - .003, b), (0, -1, 0), .008, .018) for a, b in B]
pair('sh_bumper_bracket', bumper_bracket)

zt = ZS(0)
_st = [(-.024, -.5360, zt - .010), (-.028, -.5380, zt - .050), (-.030, -.5430, .5560), (-.033, -.5960, .5415), (-.034, -.6168, .5372), (-.034, -.6168, .4600)]
S = Surf(W_([[(x - .010, y - (.010 if k < 2 else .0055 if k == 2 else 0), z + (0 if k < 2 else .0055 if k == 2 else .008 if k == 3 else 0)), (x, y, z), (-x, y, z), (-x + .010, y - (.010 if k < 2 else .0055 if k == 2 else 0), z + (0 if k < 2 else .0055 if k == 2 else .008 if k == 3 else 0))] for k, (x, y, z) in enumerate(_st)]), rv=.004, ru=.007, up=(0, -1, 0)); m = S.vs[-1] / 2
part('sh_latch_stay', panel(S, None, [F((S.us[0] + .013, m), .005)] + [F((S.us[-1] - .050, m + a), .0042) for a in (-.018, .018)], [bead((S.us[2] + .012, m), (S.us[3] - .008, m), .022, .0025)], .0020, 'black_paint', 'black_paint', .02),
     *[bolt((x, -.6180 - YS, .5100), (0, -1, 0), .006, .014) for x in (-.018, .018)], bolt((0, -.5555, zt - .023), (0, -1, 0), .006, .014))

# ------------------------------------------------------------------------------------------------ firewall
FY = FIREWALL_Y; XE = .634; FZ = .2055; FB = FZ + .0025
def dash_profile(x): return [(x, .585, FB), (x, .558, FB + .001), (x, .501, .2475), (x, .440, .2925), (x, FY + .010, .348), (x, FY, .400), (x, FY, .752), (x, FY - .010, .763)]
DX = [-XE, -.50, -.27, .27, .50, XE]; DASH = Surf([dash_profile(x) for x in DX], DX, rv=[0, .012, .020, .020, .025, .020, .006, 0], up=(0, -1, 0))
DV = lambda z: DASH.at(.4, None, z)[1]
STX = SI.JOINT_UP[0]; STZ = SI.JOINT_UP[2] + (FY - SI.JOINT_UP[1]) * math.tan(math.radians(COLUMN_TILT))       # column at the firewall
HP = HEATER_PIPES
CMX, CMZ = .545, .640                                   # clutch master cylinder
def dash_lower():
    S = DASH; at = lambda x, z: (x, DV(z)); m = [(.250, FB), (.243, .260), (.238, .300), (.2205, .400), (.2035, .500), (.170, .5285)]; e = S.vs[-1]
    o = [(-XE, 0), (-.250, 0), *[at(-x, z) for x, z in m[1:]], *[at(x, z) for x, z in m[1:][::-1]], (.250, 0), (XE, 0), (XE, e), (-XE, e)]
    BX_, BZ_ = .410, .640; H = [F(at(BX_, BZ_), .025)] + [F(at(BX_ + a, BZ_ + b), .0045) for a in (.038, -.038) for b in (.040, -.040)] + [F(at(CMX, CMZ), .021), F(at(CMX, CMZ + .034), .0045), F(at(CMX, CMZ - .034), .0045)]         # booster; clutch master cylinder; accelerator cable
    H += [F(at(x, z), .017) for x, z in HP] + [F(at(STX, STZ), SI.FIREWALL_SHAFT_HOLE_R)]
    H += [F(at(-.330, .628), .021), F(at(-.372, .600), .014), F(at(-.265, .675), .030, .026, .010), F(at(-.560, .690), .017 if YEAR < 1999 else .020), F(at(-.455, .640), .006), F(at(-.545, .610), .042), F(at(-.10, .690), .005), F(at(.03, .600), .005), F(at(-.1855, .534), .0165, .029, .006), F(at(.587, .700), .015 if YEAR < 1999 else .020), F(at(-.262, .410), .013), F(at(.490, .715), .006), F(at(-.40, .260), .015), F(at(.50, .260), .015)] + ([F(at(.085, .712), .020)] if YEAR > 1998 else [F(at(.205, .672), .013)])      # last: harness of the engine computer, 1999-2005
    f = [F(at(BX_, BZ_), .062, .056, .020, .0006), F(at(CMX, CMZ), .028, .046, .014, .0006), F(at((HP[0][0] + HP[1][0]) / 2, HP[0][1]), .062, .030, .02, .004), F(at(-.352, .615), .066, .046, .018, .005), F(at(-.545, .610), .052, h=.004, ramp=.008), F(at(.045, .690), .062, .040, .018, -.013, .012), F(at(-.110, .690), .070, .032, .014, -.004), F(at(-.455, .640), .022, .045, .012, -.004), F(at(STX, STZ), .050, .044, .016, .004)]
    f += [bead(at(-.14, .580), at(.08, .580), .018, .004), bead(at(-.12, .552), at(.12, .552), .014, .003), bead(at(-.46, .7395), at(-.02, .7395), .016, .005), bead(at(.14, .7395), at(.46, .7395), .016, .005)] + [bead((s * x, DV(.232)), (s * x, DV(.320)), .024, .005) for s in (1, -1) for x in (.31, .36, .41, .46, .55)] + [bead(at(s * .46, .44), at(s * .57, .44), .020, -.004) for s in (1, -1)] + [bead(at(-.30, .44), at(-.42, .44), .020, -.004)]
    w = [spots(S, (-.62, e - .016), (.62, e - .016), .040), spots(S, at(-.62, .508), at(-.21, .508), .045), spots(S, at(.42, .508), at(.62, .508), .045), seal_uv(S, (-.63, e - .006), (.63, e - .006), .004, 40)] + [seal([S.p(at(s * x, z)) for x, z in ((.262, .211), (.238, .300), (.2205, .400), (.2035, .500), (.170, .5285), (.08, .531), (0, .531))], .005, US) for s in (1, -1)]
    w += [weldnut((BX_ + a, FY + .0008, BZ_ + b), (0, 1, 0), .008) for a in (.038, -.038) for b in (.040, -.040)]
    return [cut(panel(S, o, H, f, .0012, PU, PU, .05, paint=lambda p, n: US if n[1] < 0 and p[2] < .420 else None), [TCH(), cyl((-.492, .378 - YS, .755), (-.422, .378 - YS, .755), .012, PU, 20)])] + w
part('sh_dash_lower', *dash_lower())
g = lambda x, z, d=.004: (x, FY - d, z); n = (0, -1, 0)
part('sh_dash_grommets', *[grommet(g(x, z), n, .017, tube_r=.0085) for x, z in HP], grommet(g(-.330, .628, .005), n, .021), plug(g(-.372, .600, .005), n, .014), plug(g(-.545, .610), n, .042), grommet((.2765, .3895 - YS, .7565), V((.024, .020, -.026)).normalized(), .0095, tube_r=.0030),
     *[plug_at(DASH, (x, DV(.260)), .015) for x in (-.40, .50)])
OF = ((0, .010, .012), (0, .007, .011), (0, .007, .011), (0, .009, .006), (0, .010, .001), (0, .010, 0)); S = Surf([[tuple(A(p) + A(d)) for p, d in zip(dash_profile(x)[1:7], OF)] for x in DX], DX, rv=.03, up=(0, 1, 0)); v = lambda z: S.at(.4, None, z)[1]; e = S.vs[-1]
PAD_CUT = [box(((x0 + x1) / 2, .490 - YS, .285), (x1 - x0, .240, .200), 'carpet', .012) for x0, x1 in ([] if YEAR > 1995 else [(-.561, -.215)] if YEAR > 1993 else [(-.612, -.418)])]      # until 1995 the computers lie on the bare toe board, in an opening of the pad
part('sh_dash_pad', cut(panel(S, [(-.60, .02), (-.295, .02), (-.281, v(.30)), (-.281, v(.432)), (-.252, v(.440)), (-.219, v(.525)), (-.212, v(.566)), (-.160, v(.566)), (-.155, v(.545)), (.212, v(.545)), (.258, v(.420)), (.278, v(.30)), (.295, .02), (.60, .02), (.60, v(.547)), (.505, v(.547)), (.505, v(.743)), (.60, v(.743)), (.60, e), (-.60, e)], [F((x, v(z)), r) for x, z, r in ((sum(p[0] for p in HP) / 2, HP[0][1], .052), (STX, STZ, .046), (-.35, .615, .055), (-.56, .69, .024), (-.545, .61, .052))] + [F((.369, v(.650)), .105, .094, .02), F((.205, v(.672)), .017), F((-.265, v(.675)), .046, .042, .016), F((.045, v(.690)), .066, .044, .02), F((-.115, v(.690)), .074, .036, .016), F((-.455, v(.640)), .026, .049, .014)], [F((s * .48, v(.50)), .07, .025, .02, .004) for s in (1, -1)], .0060, 'carpet', 'carpet', .06), [TCH(), hole((.283, .402, .747), (.3, 1, -.3), .017, .02)] + PAD_CUT + ([hole((.450, .406, .4823), (0, .9816, .1908), .004, .03)] if YEAR > 1998 else [])))      # 1999-2005: stud of the engine computer's lower arm

CX = [-.655, -.50, -.30, 0, .30, .50, .655]; CZ = lambda x: .800 - .012 * (abs(x) / .655) ** 2; CR = lambda x: .24 * (abs(x) / .66) ** 2.4 - .012 * max(0, 1 - (abs(x) / .24) ** 4); CB = lambda x: .24 * (abs(x) / .66) ** 2.4
WMS = lambda: cyl((-.440, FY - .04, .790), (-.440, FY + .07, .790), .018, PU, 32)          # room for the wiper motor's shaft
def cowl_front():
    S = Surf([[(x, FY + .001, .742), (x, FY - .0015, .7535), (x, FY - .003, .765), (x, FY - .004, CZ(x) - .008), (x, FY - .001, CZ(x)), (x, FY + .010, CZ(x) + .001)] for x in CX], CX, rv=[0, .004, .010, .006, .004, 0], ru=.08, up=(0, -1, 0)); at = S.at
    H = [F(at(x, z=z), r) for x, z, r in ((-.55, .776, .008), (.55, .776, .008), (-.44, .776, .006), (.44, .776, .006), (-.20, .776, .0075), (.20, .776, .0075), (.10, .776, .005), (-.10, .776, .005))]
    f = [F(at(s * .55, z=.776), .015, h=.002, ramp=.004) for s in (1, -1)] + [F(at(0, z=.776), .07, .010, .005, .002), F(at(-.33, z=.776), .050, .010, .005, .002), F(at(.33, z=.776), .050, .013, .005, .002)]
    o = [panel(S, None, H, f, .0010, PU, PU), spots(S, (-.63 if 1993 < YEAR < 1999 else -.5796, S.vs[-1] - .007), (.63, S.vs[-1] - .007), .05), plug_at(S, at(-.20, z=.776), .0075), plug_at(S, at(.20, z=.776), .0075)]
    o[0] = cut(o[0], [WMS(), TCH()] + ([box((-.5945, .397 - YS, .7865), (.043, .030, .0175), PU, .0085)] if not 1993 < YEAR < 1999 else [])); q, m = S.p(at(.33, z=.776)), S.n(at(.33, z=.776)); r = V((1, 0, 0)); r = (r - m * r.dot(m)).normalized(); u2 = m.cross(r); u2 = u2 if u2.z > 0 else -u2          # riveted plate
    return o + [plate(rr(0, 0, .042, .011, .002), .0008, q + m * .0026, r, u2, [], 'mach_alu', .0002)] + [cyl(q + m * .0024 + r * a, q + m * .0042 + r * a, .0022, 'mach_alu', 10, bevel=.0006) for a in (-.038, .038)]
part('sh_cowl_front', *cowl_front())
def cowl_box():
    def up_(x):                                             # rear flange; 1999-2005 it goes up to the rubber of the windscreen's adhesive, so that no gap shows at the ends of the dash
        a, b = (.478 + CR(x), .799), (.498 + CR(x), .802)
        if YEAR < 1999: return [(x, *a), (x, *b)]
        k = ss(.635, .600, abs(x)); ys, zs = (float(np.interp(abs(x), (0, .30, .50, .60), t)) for t in ((.515 - YS, .553 - YS, .635 - YS, .700 - YS), (.852, .850, .8395, .8340))); m = lambda p, q: tuple(u * (1 - k) + w * k for u, w in zip(p, q))
        gy = float(np.interp(abs(x), (0, .30, .50, .58), (.499, .536, .612, .654))) - YS + .0065; c = ss(.28, .20, abs(x))      # behind the grille's rear lip (measured); in the middle the flange ends before the dash pad
        return [(x, *m((a[0] - .0015, .792), (max(a[0], gy - .004), .790))), (x, *m((a[0] + .004, .8005), (max(ys - .009 + .004 * c, gy + .0005), zs - .010 - .003 * c))), (x, *m(b, (ys + .007 - .009 * c, zs - .0015 - .005 * c)))]
    X_ = CX if YEAR < 1999 else [-.655, -.635, -.600, -.55, -.50, -.40, -.30, -.15, 0, .15, .30, .40, .50, .55, .600, .635, .655]
    S = Surf([[(x, FY - .010, CZ(x) + .0025), (x, FY + .010, CZ(x) + .0022), (x, FY + .018, .752), (x, .455 + CR(x) * .85, .744), (x, .472 + CR(x), .772)] + up_(x) for x in X_], X_, rv=[0, .004, .012, .012, .012] + ([.004, .005, 0] if YEAR > 1998 else [.005, 0]), ru=.08 if YEAR < 1999 else .012); yb = .430; at = lambda x, y: S.at(x, y, .748)
    H = [F(at(-.546, .515), .078, .052, .020), F(at(.42, .455), .014)] + [F(at(-.10, yb), .008, .006), F(at(.10, yb), .006), F(at(.585, .52), .012), F(at(0, yb), .007)]
    f = [lipped(at(-.546, .515), .078, .052, .020, h=.010, w=.009)] + [bead(at(.18, .432), at(.31, .432), .014, .003), bead(at(-.31, .432), at(-.18, .432), .014, .003)]
    return [cut(panel(S, None, H, f, .0010, PU, PU, **({} if YEAR < 1999 else dict(paint=lambda p, n: US if p[2] > .775 and n[1] > .15 else None))), [WMS(), cyl((-.512, .381 - YS, .797), (-.385, .381 - YS, .797), .0125, PU, 20)] + ([hole((-.6045, .4035, .7900), (.75, -.60, -.28), .0085, .016)] if not 1993 < YEAR < 1999 else [])), spots(S, (-.63, S.vs[-1] - .008), (.63, S.vs[-1] - .008), .05)]
part('sh_cowl_box', *cowl_box())

def toe_box(s):                                        # inner wall under the land and cover of the sloping side member: a closed box up to the firewall
    st = [(y, ip(y, [(.13, .346), (.235, .346), (.285, .335), (.335, .285), (.366, .262), (.38, .257)]), ip(y, RF, 4)) for y in (.215, .245, .27, .30, .33, .355, .3755)]; S = Surf([[(a - .0012, y, LZ - .002), (a - .0012, y, z + .012), (a + .012, y, z + .0015), (.440, y, z + .0015), (.4535, y, z + .012), (.4535, y, LZ - .002)] for y, a, z in st], [q[0] for q in st], rv=[0, .004, .006, .006, .004, 0], ru=.012, up=(-.3, 0, -1))
    H = [round_poly([S.at(ip(y, [(.235, .346), (.285, .335), (.335, .285), (.366, .262)]), y, z) for y, z in ((.236, .488), (.247, .468), (.268, .442), (.372, .440), (.372, .512), (.236, .512))], .006, 3)] if s > 0 else [F(S.at(.262, .350, .41), .019)]              # steering shaft
    return [panel(S, None, H, [], .0014, US, US, .04, paint=lambda p, n: PU if n[0] < -.6 else None)]
pair('sh_toe_box', toe_box)
def torque_box(s):
    st = [(.352, .345, .519), (.40, .275, .44), (.44, .235, .36), (.50, .190, .29), (.56, .175, .24), (.66, .172, .206)]; S = Surf([[(.449, y, z0), (.53, y, z0 - .002), (.638, y, z0 + .004), (.644, y, z1)] for y, z0, z1 in st], [q[0] for q in st], rv=.012, ru=.03, up=(0, -1, -1)); f = [bead(S.at(x, .41), S.at(x, .52), .022, .005) for x in (.49, .54, .59)]
    fr = Surf([[(.449, .3505, z), (.606, .3505, z)] for z in (.341, .519)], up=(0, -1, 0)); q = S.at(.59, .60)
    return [panel(S, None, [F(q, .015), F(S.at(.47, .61), .009)], f, .0014, US, US), panel(fr, None, [F((.09, .07), .012), F((.12, .12), .006)], [bead((.05, .04), (.05, .12), .02, .004)], .0014, US, US), spots(S, (.37, .008), (.65, .008), .04, material=US), seal_uv(S, (.36, S.vs[-1] - .002), (.65, S.vs[-1] - .002), .005, material=US), plug_at(S, q, .015)]
pair('sh_torque_box', torque_box)

# ------------------------------------------------------------------------------------------------ passenger floor
TS = [(.379, .250, .206, .531), (.415, .2495, .203, .505), (.56, .248, .188, .495), (.643, .240, .174, .485), (.783, .214, .160, .468), (.903, .194, .149, .452), (.983, .184, .143, .446), (1.133, .167, .132, .450), (1.313, .162, .130, .450), (1.383, .161, .130, .462), (1.483, .160, .130, .476), (1.583, .160, .130, .480), (1.780, .160, .130, .480)]      # foot, shoulder, roof; roof solved from two photos of a stripped 1996 car, +-10 mm
BK = [(FZ, 1.662), (.30, 1.700), (.548, 1.803)]; BYZ = lambda z: ip(z, BK)          # leaning bulkhead: y at height z
TUN = Surf([[(-b - .030, y, FZ + .0017), (-b, y, FZ + .0025), (-t, y, z - .012), (-t + .035, y, z), (t - .035, y, z), (t, y, z - .012), (b, y, FZ + .0025), (b + .030, y, FZ + .0017)] for y, b, t, z in TS], [q[0] for q in TS], rv=[0, .010, .016, .016, .016, .016, .010, 0], ru=.06)
TW = lambda y: ip(y, TS, 1)
def tunnel():
    S = TUN; at = S.at; t = lambda x, y: at(x, y, ip(y, TS, 3)); w = lambda s, y, z: at(s * .17, y, z); sx, sy, _ = SHIFT; vs = S.vs; e = vs[-1]
    fr = lambda s: [(y, at(s * .25, y, z)[1]) for y, z in ((.381, .398), (.440, .291), (.501, .246), (.553, .2105))]; o = [*fr(-1), (.562, 0), (1.640, 0), (1.655, vs[1]), (BYZ(.472), vs[2]), (BYZ(.478), vs[3]), (BYZ(.478), vs[4]), (BYZ(.472), vs[5]), (1.655, vs[6]), (1.640, e), (.562, e), *fr(1)[::-1]]
    LB = [(.0635, 1.004), (-.0635, 1.004), (.0415, 1.161), (-.0415, 1.161)]; H = [F(t(sx, sy), .055)] + [F(t(*q_), .0042) for q_ in LB] + [F(t(-.02, 1.235), .004), F(t(-.02, 1.36), .004), F(t(-.055, 1.47), .006), F(t(.05, .60), .006), F(t(-.05, .60), .006), F(t(0, .84), .010), F(t(.045, 1.62), .006), F(t(-.045, 1.62), .006)] + [F(w(s, 1.24, .33), .010) for s in (1, -1)] + [F(w(1, 1.55, .31), .012), F(w(-1, .76, .38), .010)]
    f = [F(t(sx, sy), .062, h=-.003, ramp=.004), bead(t(-.05, .44), t(.05, .44), .018, .004), bead(t(-.05, .52), t(.05, .52), .018, .004), F(t(0, .70), .035, .045, .012, .004), F(t(0, .885), .012, .026, .010, .004), F((1.280, (w(1, 1.280, .318)[1] + t(.070, 1.280)[1]) / 2), .120, (w(1, 1.280, .318)[1] - t(.070, 1.280)[1]) / 2, .036, -.036, .018), F(t(-.02, 1.235), .026, .026, .008, .003), F(t(-.02, 1.36), .013, h=.002), bead(t(-.06, 1.54), t(.06, 1.54), .018, .004), bead(t(-.06, 1.68), t(.06, 1.68), .018, .004)]
    f += [F(w(s, y, z), a, b, .014, h) for s in (1, -1) for y, z, a, b, h in ((.90, .39, .050, .028, .004), (1.47, .37, .060, .038, .005), (.68, .40, .020, .040, .004))] + [bead(w(s, 1.14, .255), w(s, 1.60, .255), .020, .004) for s in (1, -1)] + [bead(w(-1, 1.17, .33), w(-1, 1.17, .42), .016, .004)]
    CB_ = ((.116, 1.352, .353), (1, 0, 0), .011); r = [cut(panel(S, o, H, f, .0010, PU, US, .06, paint=(lambda p, n: US if p[0] > .070 and 1.165 < p[1] + YS < 1.345 and p[2] > .33 else None) if YEAR > 1998 else None), [hole(*CB_, .022)]), rim(*CB_)]      # the recess beside the hand brake lever is black on photos + [spots(S, (.70, v), (1.63, v), .045) for v in (.012, e - .012)] + [seal_uv(S, (.67, v), (1.63, v), .0045, 30) for v in (.0015, e - .0015)] + [seal_uv(S, (.57, v), (1.63, v), .0045, 30, US) for v in (.031, e - .031)]
    r += [weldnut(S.p(t(*q_)) - V((0, 0, .0062)), (0, 0, 1), .006, US) for q_ in LB]
    for y in (.90, 1.20, 1.50):                            # clips for the lines and cables inside the tunnel
        for s in (1, -1): q = w(s, y, .28); r.append(box(S.p(q) - S.n(q) * .006, (.014, .012, .010), US, .001, 1))
    return r
part('sh_tunnel', *tunnel())
S = Surf([[(x, y, ip(y, TS, 3) + .0012) for x in (-.064, 0, .064)] for y in (.818, .868)], rv=0, ru=0); m = S.vs[-1]
part('sh_console_bracket', panel(S, round_poly([(0, 0), (.050, 0), (.050, m), (0, m)], .006, 4), [F((.025, m / 2), .006), F((.025, m / 2 + .046), .0036), F((.025, m / 2 - .046), .0036)], [], .0014, ZN, ZN, .02), *[spots(S, (u, .010), (u, m - .010), .036, .0024, ZN) for u in (.008, .042)])
FF = (.560, 1.652)
def floor(s):
    S = Surf([[(.150, y, z), (.632, y, z), (.6412, y, z + .014)] for y, z in ((FF[0], FZ), (.62, FZ), (1.62, FZ), (1.64, FZ + .003), (FF[1], FZ + .016))], [FF[0], .62, 1.62, 1.64, FF[1]], rv=.004, ru=.010); q = lambda x, y: (y, x - .150); e = S.vs[-1]
    o = [q(TW(y) + .006, y) for y in (.560, .66, .80, .95, 1.10, 1.30, 1.50, 1.652)] + [(FF[1], e), (FF[0], e)]
    H = [F(q(.545, .820), .0325), F(q(.545, 1.300), .0325), F(q(.310, .745), .011), F(q(.31, 1.590), .030, .030, .004), F(q(.575, 1.60), .011), F(q(.25, 1.25), .006), F(q(.59, 1.02), .006)]
    f = [bead(q(x, .690), q(x, .760), .018, .005) for x in (.500, .545, .590)] + [bead(q(.485, .905), q(.605, .905), .030, .007, .010), *[bead(q(x, a), q(x, b), .020, .005) for x, a, b in ((.495, .955, 1.018), (.545, .955, 1.018), (.592, .955, 1.018), (.495, 1.180, 1.44), (.592, 1.180, 1.44), (.545, 1.180, 1.235))], bead(q(.545, 1.375), q(.545, 1.45), .020, .005)]
    f += [bead(q(.305, .80), q(.315, 1.02), .018, .005), bead(q(.245, 1.18), q(.285, 1.52), .020, .005), bead(q(.318, 1.18), q(.330, 1.50), .020, .005), bead(q(.400, .70), q(.400, 1.02), .030, .004), bead(q(.400, 1.18), q(.400, 1.62), .030, .004)] + [F(q(.545, y), .046, h=-.004, ramp=.008) for y in (.820, 1.300)] + [F(q(.31, 1.590), .042, .042, .010, -.004)]
    return [panel(S, o, H, f, .0009, PU, US, .06), spots(S, q(.338, .69), q(.338, 1.60), .040), spots(S, q(.456, .69), q(.456, 1.60), .040), spots(S, q(.626, .69), q(.626, 1.62), .045), seal_uv(S, q(.633, .67), q(.633, 1.645), .005, 26), seal_uv(S, q(.27, .677), q(.63, .677), .006, 12), seal_uv(S, q(.20, 1.636), q(.63, 1.636), .006, 14)]
pair('sh_floor', floor)

def floor_plugs(s):
    z = FZ - .003; o = [lathe([(-.006, 0), (-.006, .018), (-.003, .021), (-.003, .031), (0, .0322), (.0005, .042), (.003, .0425), (.004, .040), (.002, .030), (.002, .012), (.004, .010), (.004, 0)], (.545, y, z), (0, 0, 1), 36, RU) for y in (.820, 1.300)]
    sq = lambda h, d: [(a, b, z + d) for a, b in rr(.31, 1.590, h, h, .006 + max(0, h - .03) * .5, 4)]; o.append(loft([sq(.026, -.004), sq(.0292, -.003), sq(.0292, .0003), sq(.0385, .0006), sq(.0385, .003), sq(.034, .0038), sq(.027, .002)], RU))
    return o + [plug((.310, .745, FZ), (0, 0, 1), .011), plug((.575, 1.60, FZ), (0, 0, 1), .011)]
pair('sh_floor_plugs', floor_plugs)

def loom_way(make, ya, yb):                              # opening at the sill end for the loom that runs along the sill under the carpet (place from the loom, size an estimate)
    def f(s):
        o = make(s); big = s < 0 and YEAR >= 1996; n = len(o[0].data.polygons) if o[0].modifiers is None or not len(o[0].modifiers) else len(apply(o[0]).data.polygons)
        o[0] = cut(o[0], [cyl((.632, ya - YS, .2295 if big else .2275), (.632, yb - YS, .2295 if big else .2275), .013 if big else .009, PU, 28)]); print('loom way', s, 'faces', n, '->', len(o[0].data.polygons)); return o
    return f
SBF, SBR = [(.205, 1.111), (.532, 1.111)], [(.212, 1.510), (.575, 1.510)]            # seat bolts front and rear, left
def seat_member(s):
    y0, y1 = 1.064, 1.176; w = TW(1.12); st = [(w + .002, .062), (w + .007, .045), (w + .016, .044), (.42, .044), (.585, .046), (.612, .053), (.637, .078)]; z = FZ; e = lambda i, h: h * .5 if i in (0, 6) else 0
    S = Surf([[(x, y0 - .012, z + .0012 + e(i, h)), (x, y0, z + .002 + e(i, h)), (x, y0 + .006, z + h), (x, y1 - .006, z + h), (x, y1, z + .002 + e(i, h)), (x, y1 + .012, z + .0012 + e(i, h))] for i, (x, h) in enumerate(st)], [q[0] for q in st], rv=[0, .004, .008, .008, .004, 0], ru=.006); m = S.vs[-1] / 2; f1, f2 = (S.vs[1] + S.vs[2]) / 2, (S.vs[3] + S.vs[4]) / 2; B = [S.at(x, y, z + .045) for x, y in SBF]
    tp = lambda x, y: S.at(x, y, z + .045); H = [F(q, .0055) for q in B] + [F(tp(x, 1.111), r_) for x, r_ in ((.267, .0062), (.312, .0055), (.360, .0062), (.383, .0040), (.429, .0062))] + [F(tp(.200, 1.148), .0042), F(tp(.537, 1.148), .0070, .0045)] + [F((x, f1), .010) for x in (.27, .37, .47)] + [F((x, f2), r_) for x, r_ in ((.272, .0115), (.407, .0115), (.500, .0115), (.232, .004), (.319, .0055), (.455, .004), (.562, .004))]
    return [panel(S, None, H, [F(q, .016, h=-.002) for q in B], .0014, PU, US), spots(S, (.20, .005), (.60, .005), .04), spots(S, (.20, S.vs[-1] - .005), (.60, S.vs[-1] - .005), .04)] + [weldnut((x, y, FZ + .034), (0, 0, 1), .008) for x, y in SBF]
pair('sh_seat_member', loom_way(seat_member, 1.04, 1.24))
def seat_bracket(x0, x1, xb, h):                            # tongue-shaped pad for a rear seat bolt, one end on the tunnel or sill
    def f(s):
        d = 1 if x1 > x0 else -1; y = SBR[0][1]; L = abs(x1 - x0); secs = [[(x0 + d * a, y + sg * k, zz) for sg, k, zz in ((-1, w + .011, FZ + .0012), (-1, w, FZ + .002), (-1, w * .84, FZ + hh), (1, w * .84, FZ + hh), (1, w, FZ + .002), (1, w + .011, FZ + .0012))]
            for a, hh, w in ((0, h + .030, .042), (.010, h + .006, .040), (.024, h, .038), (L * .62, h, .037), (L * .80, h * .92, .034), (L * .92, h * .62, .027), (L * .985, h * .22, .017), (L, .0025, .010))]
        S = Surf(secs, rv=[0, .004, .009, .009, .004, 0], ru=.006); q = S.at(xb, y); return [panel(S, None, [F(q, .0055), F((L * .72, S.vs[-1] / 2 - .012), .004)], [F(q, .015, h=-.002)], .0016, PU, US, .03), weldnut((xb, y, FZ + h - .012), (0, 0, 1), .008), seal([tuple(A(p) + A([0, 0, .0038])) for p in [c[0] for c in secs] + [c[-1] for c in secs[::-1]]], .0035)]
    return f
pair('sh_seat_bracket_in', seat_bracket(TW(1.51) + .004, .268, SBR[0][0], .0375)); pair('sh_seat_bracket_out', loom_way(seat_bracket(.637, .528, SBR[1][0], .0375), 1.44, 1.62))

def floor_rail(s):
    z = FZ - .0031; S = Surf([[(.329, y, z), (.345, y, z - .001), (.347, y, .160), (.443, y, .160), (.445, y, z - .001), (.462, y, z)] for y in (.7405, .80, 1.55, 1.640)], [.7405, .80, 1.55, 1.640], rv=[0, .003, .006, .006, .003, 0], ru=.02, up=(0, 0, -1)); m = S.vs[-1] / 2; at = lambda x, y: S.at(x, y, .16)
    return [panel(S, None, [F(at(.395, 1.207), .010), F(at(.395, 1.597), .009, .006), F(at(.395, .98), .008), F(at(.395, .80), .006), F(at(.395, 1.42), .008), F((.95, m + .03), .004), F((1.35, m + .03), .004)], [], .0014, US, US, .06), spots(S, (.76, .008), (1.63, .008), .042, material=US), spots(S, (.76, S.vs[-1] - .008), (1.63, S.vs[-1] - .008), .042, material=US)]
pair('sh_floor_rail', floor_rail)

# ------------------------------------------------------------------------------------------------ sills and pillars
PX = .672; SB = .150                                       # pinch weld: x, lower edge
SLT = .302                                                 # shoulder of the inner sill; its weld flange stands to SLT + .032, the tread lies at .310 to .2965
def sill_inner(s):
    st = [(.352, .370, .490), (.42, .255, .470), (.52, .172, .400), (.585, .155, .345), (.640, SB, SLT), (1.700, SB, SLT), (1.752, SB, .330), (1.785, SB + .004, .470), (1.862, SB + .010, .500)]
    S = Surf([[(PX, y, z0), (PX, y, z0 + .013), (PX - .010, y, z0 + .017), (.643, y, z0 + .030), (.6425, y, max(z0 + .036, .2225)), (.6400, y, z1 - .016), (.6430, y, z1 - .003), (.6515, y, z1 + .004), (.6550, y, z1 + .010), (.6550, y, z1 + .032)] for y, z0, z1 in st], [q[0] for q in st], rv=[0, .003, .004, .010, 0, .004, .006, .004, .003, 0], ru=.02, up=(-1, 0, 0)); at = lambda y, z: S.at(.640, y, z); e = S.vs[-1]
    H = [F(at(y, z), r) for y, z, r in ((.75, .262, .011), (.92, .270, .006), (1.02, .255, .009), (1.25, .272, .006), (1.36, .255, .011), (1.55, .266, .009), (1.66, .262, .011))] + [F(at(1.47, .258), .018, .012, .006)] + [F((y, e - .011), .0032) for y in (.74, .98, 1.22, 1.46, 1.66)]
    f = [bead(at(.80, .258), at(.98, .258), .022, .004, .008), bead(at(1.08, .258), at(1.32, .258), .022, .004, .008), F(at(1.47, .258), .034, .022, .010, .003)]
    return [panel(S, None, H, f, .0012, PU, US, .07, paint=lambda p, n: US if p[2] < .2235 or p[1] < .60 else None), spots(S, (.68, .006), (1.84, .006), .05, material=US), spots(S, (.68, e - .007), (1.68, e - .007), .05), plug_at(S, at(.75, .262), .011), plug_at(S, at(1.36, .255), .011)]
pair('sh_sill_inner', sill_inner)
def sill_outer(s):                                       # the step under the door: weld flange, tread for the scuff plate, lip, ledge; rises into the posts at both ends
    pr = [(.6565, .3335), (.6572, .3150), (.6620, .3105), (.7320, .2968), (.7362, .2935), (.7385, .2815), (.7430, .2778), (.7765, .2772), (.7803, .2740), (.7808, .2560)]; w = [1, 1, 1, 1, 1, .95, .9, .55, .5, .3]
    st = [(.586, .066), (.594, .034), (.610, .012), (.640, 0), (.95, 0), (1.25, 0), (1.50, 0), (1.700, 0), (1.738, .010), (1.758, .030), (1.7665, .066)]
    xe = lambda y: min(0, skin_x(y, .268) - .0045 - .7808); S = Surf([[(x + xe(y) * min(1, max(0, (x - .738) / .034)), y, z + d * k) for (x, z), k in zip(pr, w)] for y, d in st], [q[0] for q in st], rv=[0, .004, .005, .004, .004, .004, .005, .004, .003, 0], ru=.012, up=(.2, 0, 1)); at = lambda x, y: S.at(x, y, .304); e = S.vs[-1]
    H = [F(at(.700, y), l, .0035) for y, l in ((.80, .008), (.977, .008), (1.030, .017), (1.080, .009), (1.125, .009), (1.30, .017), (1.46, .009), (1.60, .009))] + [F(at(.676, y), .0032) for y in (.72, .966, 1.156, 1.40, 1.64)] + [F(at(.720, y), .0045) for y in (.88, 1.22, 1.54)]
    return [panel(S, None, H, [], .0010, PU, US, .06), spots(S, (.66, .007), (1.69, .007), .05), spots(S, (.62, e - .009), (1.72, e - .009), .06)]
pair('sh_sill_outer', sill_outer)
def sill_reinf(s):
    S = Surf([[(PX + .0025, y, SB + .002), (PX + .0025, y, SB + .014), (.692, y, SB + .030), (.692, y, .288), (.6945, y, .3005), (.7130, y, .2970)] for y in (.60, .68, 1.64, 1.78)], [.60, .68, 1.64, 1.78], rv=.004, up=(1, 0, 0)); at = lambda y, z: S.at(.692, y, z)
    H = [F(at(y, .236), .034) for y in (.96, 1.10, 1.24, 1.38)] + [F(at(y, .236), .026, .034, .012) for y in (.825, 1.515)] + [F(at(1.66, .236), .022)] + [F(at(y, z), .005) for y, z in ((.74, .27), (.74, .20), (.89, .27), (1.03, .20), (1.17, .20), (1.31, .20), (1.45, .27), (1.60, .20))]
    f = [lipped(at(y, .236), .034, h=-.006, w=.009) for y in (.96, 1.10, 1.24, 1.38)] + [lipped(at(y, .236), .026, .034, .012, h=-.005, w=.008) for y in (.825, 1.515)]
    return [panel(S, None, H, f, .0014, 'primer', 'primer', .07), spots(S, (.62, .006), (1.77, .006), .045, material='primer'), spots(S, (.66, S.vs[-1] - .007), (1.70, S.vs[-1] - .007), .045, material='primer')]
pair('sh_sill_reinf', sill_reinf)
def jack(y0):
    def f(s):
        S = Surf([[(PX - .0015, y, SB - .0012), (PX - .0015, y, SB + .013), (PX - .010, y, SB + .0155), (.644, y, SB + .027)] for y in (y0 - .07, y0 + .07)], rv=.003, up=(-.6, 0, -1)); e = S.vs[-1]
        return [panel(S, round_poly([(0, 0), (.045, 0), (.045, .006), (.095, .006), (.095, 0), (.14, 0), (.14, e), (0, e)], [.002] * 6 + [.01, .01], 2), [F((.07, e - .016), .007)], [bead((.03, e - .016), (.05, e - .016), .01, .002), bead((.09, e - .016), (.11, e - .016), .01, .002)], .0024, US, US, .03)]
    return f
pair('sh_jack_point_f', jack(.760)); pair('sh_jack_point_b', jack(1.690))

def cowl_side(s):                                       # footwell side with the hinge pillar's inner half
    z1 = lambda y: .772; st = [(FY + .002, .47), (.44, .44), (.52, .36), (.62, .225), (.74, .215)]; S = Surf([[(.645, y, z0), (.6445, y, .45), (.6435, y, .60), (.6435, y, z1(y) - .02), (.656, y, z1(y))] for y, z0 in st], [q[0] for q in st], rv=.012, up=(-1, 0, 0)); at = lambda y, z: S.at(.643, y, z)
    return [panel(S, None, [F(at(.67, .34), .024, .036, .014), F(at(.63, .50), .021), F(at(.695, .61), .026, .020, .010), F(at(.50, .62), .011), F(at(.70, .47), .005), F(at(.62, .70), .006), F(at(.69, .71), .006)] + ([F(at(.565 - YS, .418 if YEAR < 1999 else .543), .018 if YEAR > 1998 else .016)]), [F(at(.67, .34), .036, .050, .02, .004), F(at(.695, .61), .034, .030, .014, .004)], .0010, PU, US), plug_at(S, at(.63, .50), .021), seal([(.6425, FY - .001, z) for z in np.linspace(.48, .75, 8)])]
pair('sh_cowl_side', cowl_side)
def hinge_pillar(s):
    y1 = DOOR_Y[0] - .012; zt = .765; st = [(.268, y1 - .104, y1), (.42, y1 - .100, y1), (.60, y1 - .095, y1), (zt - .04, y1 - .086, y1), (zt, y1 - .080, y1)]
    h_ = .030 if YEAR < 1999 else .018; S = Surf([[(.648, a, z), (.664, a, z), (.756, a + .012, z), (.760, b + h_ - .012, z), (.7525, b + h_, z), (.7235, b + h_, z), (.7180, b, z), (.664, b, z), (.648, b, z)] for z, a, b in st], [q[0] for q in st], rv=[0, .004, .010, .006, .004, .004, .003, .004, 0], ru=.03, up=(1, 0, 0))      # step for the door's seal: an estimate made for our door
    ym = y1 - .050; at = lambda z: S.at(.759, ym, z); r = lambda x, z: S.at(x, y1, z); HZ = (.36, .62)
    H = [F(at(z + d), .0055) for z in HZ for d in (.018, -.018)] + [F(r(.702, .31), .008), F(r(.6875, .487), .0035), F(r(.7125, .487), .0035), F(r(.690, .420 if YEAR < 1999 else .545), .014), F(at(.49), .030, .016, .012), F(S.at(.70, y1 - .1, .33), .018), F(r(.70, .69), .008)]
    return [panel(S, None, H, [F(at(z), .036, .030, .010, .0025) for z in HZ], .0014, PU, US), plug_at(S, S.at(.70, y1 - .1, .33), .018), spots(S, (.28, S.vs[-1] - .007), (zt - .03, S.vs[-1] - .007), .045)] + [weldnut((.7525, ym, z + d), (1, 0, 0), .008) for z in HZ for d in (.018, -.018)]
NB_ = YEAR > 1998                                         # from 1999 the door card is thicker in front: behind the hinges the face steps in to the inner sheet
EDGE = [(.6465 if NB_ else .6560, .757, .650), (.6465, .757, .670), (.6465, .757, .735), (.6475, .755, .753), (.6590, .750, .776)]      # rear edge of the post above its curve (JOINTS.md): the door's welt sits on it
def post_face(s):                                        # the post's wide painted face with the hinges on it, from the rear wall back to the welt and in a big curve down into the tread (bare shells 1994/shell/library_targa_074, _012; 2004 car msm04r_074)
    b = DOOR_Y[0] - .012 + .0016; Y_ = lambda y: y - YS; sn, cs = (lambda a: math.sin(math.radians(a))), (lambda a: math.cos(math.radians(a))); rows = []; xe = EDGE[0][0]
    for x, y, z in EDGE[::-1] + [(xe, .757, .420)]: x0 = .6560 if z < .66 else x; rows.append([(x0 + .015, b, z), (x0, b, z), (x0, Y_(.696), z), (x, Y_(.708), z), (x, Y_(y), z)])
    low = {75: (b, .402, .6585), 60: (b, .376, .6585), 45: (Y_(.613), .334, .6585), 30: (Y_(.645), .3165, .6585), 15: (Y_(.735), .3165, .6585), 0: (Y_(.842), .3165, .6585)}
    for a in (75, 60, 45, 30, 15, 0):
        ey, ez, ex = Y_(.842 - .085 * sn(a)), .420 - .086 * cs(a), .6582 + (xe - .6582) * ss(5, 35 if not NB_ else 65, a); ay, az, ax = low[a]; d = V((0, ey - ay, ez - az)); k = (Y_(.696) - ay) / d.y if a > 50 else .55; k2 = min(.9, k + .012 / max(.014, d.length)); xm = .6560 if a > 50 else ax + (ex - ax) * .3; foot = (.6715, ay, az) if a > 50 else (.6715, ay, az - .0070 if a < 40 else az - .006)
        rows.append([foot, (ax, ay, az), (xm, ay + d.y * k, az + d.z * k), (ex if a > 50 else ax + (ex - ax) * .7, ay + d.y * k2, az + d.z * k2), (ex, ey, ez)])
    S = Surf(rows, rv=[0, .004, .004, .004, 0], ru=.006, up=(1, 0, 0)); at = lambda y, z: S.at(None, Y_(y), z); BO = ((.654, .023), (.654, -.023), (.680, 0)) if NB_ else ((.672, .022), (.672, -.022), (.716, 0))      # hinge bolts: places from the body
    H = [F(at(y, zc + d), .0050) for zc in (.387, .610) for y, d in BO] + [F(at(.662, .525), .007), F(at(.676 if NB_ else .708, .700), .006)]
    if NB_: G = [[(.756, .6225, .700), (.722, .6225, .700), (.690, .6070, .700), (.6490, .6070, .700), (.6490, .640, .700), (.6490, .680, .700)], [(.756, .626, .732), (.724, .626, .732), (.694, .611, .732), (.668, .611, .732), (.6505, .622, .732), (.6490, .660, .732)],
         [(.756, .632, .757), (.724, .636, .757), (.696, .636, .757), (.668, .638, .757), (.655, .658, .757), (.6515, .690, .757)], [(.756, .639, .774), (.726, .642, .774), (.698, .643, .774), (.672, .647, .774), (.6665, .670, .774), (.6620, .705, .774)]]
    else: G = [[(.756, .6295, .700), (.722, .6295, .700), (.690, .6002, .700), (.6490, .6002, .700), (.6490, .640, .700), (.6490, .690, .700)], [(.756, .631, .732), (.724, .634, .732), (.694, .618, .732), (.668, .636, .732), (.6505, .662, .732), (.6490, .700, .732)],
         [(.756, .640, .757), (.724, .650, .757), (.696, .668, .757), (.672, .694, .757), (.656, .716, .757), (.6515, .735, .757)], [(.756, .647, .774), (.726, .660, .774), (.698, .682, .774), (.676, .706, .774), (.6665, .728, .774), (.6620, .740, .774)]]
    g = Surf([[(x, Y_(y), z) for x, y, z in q] for q in G], rv=[0, .004, .008, .008, .006, 0], ru=.010, up=(.4, 1, 0))      # the post's rear side runs back in a curve under the windscreen post, clear of the door's corner
    return [panel(S, None, H, [], .0014, PU, PU, .05), panel(g, None, [], [], .0012, PU, PU, .04), seal([tuple(S.p((u, .004))) for u in np.linspace(S.us[7], S.us[-1] - .01, 14)], .003)] + [weldnut((.6560 - .0016, Y_(y), zc + d), (-1, 0, 0), .008) for zc in (.387, .610) for y, d in BO]
_hp = hinge_pillar
def hinge_pillar(s): return _hp(s) + post_face(s)
pair('sh_hinge_pillar', hinge_pillar)
def lock_pillar(s):                                      # door post behind the door
    y0 = DOOR_Y[1] + .010; zt = skin(.66, y0) - .03; st = [(.330, .066), (.40, .078), (.50, .084), (.66, .092), (zt - .03, .096), (zt, .090)]; xo = lambda z: min(.775, max(.655, skin_x(y0, z) - .030))
    S = Surf([[(.655, y0, z), (max(.662, xo(z) - .010), y0, z), (max(.666, xo(z)), y0 + .010, z), (max(.666, xo(z)), y0 + d - .02, z), (max(.662, xo(z) - .006), y0 + d, z)] for z, d in st], [q[0] for q in st], rv=[0, .006, .006, .006, 0], ru=.04, up=(1, 0, 0)); f = lambda x, z: S.at(x, y0, z); r = lambda x, z, a, b: F(f(x, z), a, b, .004)
    H = [F(f(.710, .62), .014, .010, .005), F(f(.710, .655), .005), F(f(.710, .585), .005), F(f(.700, .50), .021), F(f(.695, .72), .009)]; o = [panel(S, None, H, [F(f(.710, .62), .050, .022, .010, .0025)], .0014, PU, US), plug_at(S, f(.700, .50), .021)]
    if YEAR > 1998: o.append(panel(flat(.7650, .7005, xo(.765) - .0024, y0 + .0022, y0 + .0920), None, [], [], .0012, PU, US))      # the wider body keeps the side wall upright up to the top: a lid closes the post beside the foot of the folding top
    return o
pair('sh_lock_pillar', lock_pillar)
def belt_tower(s):
    y0, y1 = 1.782, 1.862; zt = .812; st = [(.515, y0 + .004, y1, .568), (.62, y0 + .006, y1, .562), (.72, y0 + .010, y1, .560), (zt - .010, y0 + .014, y1 - .002, .575), (zt, y0 + .019, y1 - .007, .585)]; S = Surf([[(.652, a, z), (x + .008, a, z), (x, a + .008, z), (x, b - .008, z), (x + .008, b, z), (.652, b, z)] for z, a, b, x in st], [q[0] for q in st], rv=[0, .006, .006, .006, .006, 0], ru=.02, up=(-1, 0, 0)); fr = lambda x, z: S.at(x, y0, z); i = lambda y, z: S.at(.565, y, z)
    o = [panel(S, None, [F(fr(.612, .772), .008), F(fr(.612, .575), .030, .020, .008), F(fr(.612, .675), .006), F(i(1.825, .74), .016, .010, .006)], [F(fr(.612, .772), .022, h=.003), F(fr(.612, .575), .042, .030, .012, .003)], .0016, 'black_paint', 'black_paint', .04), weldnut((.612, y0 + .016, .772), (0, 1, 0), .011, 'black_paint')]
    c = flat(zt, .583, .652, y0 + .017, y1 - .005); return o + [panel(c, None, [F((.617, .030), .006)], [F((.617, .030), .018, h=.002)], .0016, 'black_paint', 'black_paint')]
pair('sh_belt_tower', belt_tower)

# ------------------------------------------------------------------------------------------------ bulkhead, tank well, shelf
SHZ = .551; T0 = SHZ - .0015                               # floor above the side members
HU = lambda y: .6117 + (y - (1.930 - YS)) * .1930          # top of the hump, 19 mm over the tilted tank
BX = [-.648, -.30, .30, .648]; BULK = Surf([[(x, 1.638, FB), (x, 1.662, FB + .002), (x, 1.700, .300), (x, 1.800, .541), (x, 1.808, .5528), (x, 1.836, .5532)] for x in BX], BX, rv=[0, .010, .025, .006, .006, 0], up=(0, -1, 0))
WELL = 'black_paint'                                       # the well of the folded top is black on a red car, too (cabin/bat97_8_069, trim/bat97_59_140)
def bulkhead():
    S = BULK; v = lambda z: S.at(.5, None, z)[1]; at = lambda x, z: (x, v(z)); e = S.vs[-1]
    o = [(-.648, 0), (-.186, 0), at(-.163, .235), at(-.132, .454), at(-.108, .480), at(.108, .480), at(.132, .454), at(.163, .235), (.186, 0), (.648, 0), at(.648, .50), at(.556, .515), (.556, e), (-.556, e), at(-.556, .515), at(-.648, .50)]
    f = [F(at(s * x, z), .034, .040, .008, -.004) for s in (1, -1) for x, z in ((.235, .320), (.325, .320), (.415, .320), (.505, .320), (.590, .320), (.250, .440), (.340, .440), (.505, .440), (.590, .440))] + [F(at(s * .425, .440), .022, .046, .014, .005) for s in (1, -1)] + [bead(at(s * .18, .513), at(s * .52, .513), .018, -.004) for s in (1, -1)] + [F(at(0, .512), .030, .012, .010, .004)]
    H = [F(S.at(-.300, 1.8205), .020, .020, .008)] + [F(at(s * x, z), r) for s in (1, -1) for x, z, r in ((.325, .320, .015), (.505, .320, .011), (.590, .440, .009), (.250, .440, .006))] + [F(at(s * .415, .320), .0215, .0215, .003) for s in (1, -1)] + [F((x, e - .010), .0045) for x in (-.42, -.245, -.14, 0, .14, .28, .42)]
    w = [panel(S, o, H, f, .0010, PU, US, .06, paint=lambda p, n: WELL if p[2] > .47 and abs(p[0]) > .50 else US if abs(p[0]) < .125 and p[1] > 1.76 else None), spots(S, (-.63, .010), (-.20, .010), .045), spots(S, (.20, .010), (.63, .010), .045)]
    for s in (1, -1): w += [plug(S.p(at(s * x, .320)) - S.n(at(s * x, .320)) * .004, S.n(at(s * x, .320)), r) for x, r in ((.325, .015), (.505, .011))] + [seal([S.p(at(s * x, z)) + S.n(at(s * x, z)) * .005 for x, z in ((.186, FB + .001), (.163, .235), (.132, .454), (.108, .480), (0, .480))], material=US)]
    ed = [(z, S.p(at(.647, z))[1]) for z in (.322, .345, .370, .395, .420, .440)]          # turned edges that close the bulkhead against the sill and the door post
    for s in (1, -1): w.append(panel(Surf([[(s * .6472, y + .0005, z), (s * .6500, min(y + .006, 1.7765), z), (s * .6536, max(y + .008, 1.7785), z)] for z, y in ed], up=(-s, 0, 0)), None, [], [], .0010, PU, US))
    return w
part('sh_bulkhead', *bulkhead())

def member3():                                          # cross member at the foot of the bulkhead, going over the tunnel
    P = [(-.630, .200, .040), (-.460, .200, .040), (-.440, .200, .038), (-.225, .200, .036), (-.170, .2005, .030), (-.154, .226, .026), (-.1285, .448, .022), (-.094, .4735, .020), (.094, .4735, .020), (.1285, .448, .022), (.154, .226, .026), (.170, .2005, .030), (.225, .200, .036), (.440, .200, .038), (.460, .200, .040), (.630, .200, .040)]; dr = [(0, -1)] * 3 + [(.0, -1), (.3, -.95), (.7, -.7), (.98, -.2), (.6, -.8)]; dr += [(-a, b) for a, b in dr[::-1]]; P[5] = (-.154, .226, .011); P[6] = (-.1285, .448, .016); P.insert(6, (-.1395, .350, .0012)); dr.insert(6, (.99, -.15))          # flat on the right for the power plant frame
    sh = lambda z: max(0, (z - .21)) * .38; S = Surf([[(x + nx * k * d, y + sh(z), z + nz * k * d) for y, k in ((1.575, 0), (1.586, .05), (1.590, 1), (1.634, 1), (1.638, .05), (1.649, 0))] for (x, z, d), (nx, nz) in zip(P, dr)], rv=[0, .004, .006, .006, .004, 0], ru=.022, up=(0, 0, -1)); m = S.vs[-1] / 2; at = lambda x, z: (S.at(x, 1.612 + sh(z), z)[0], m); U = S.us[-1]
    return [cut(panel(S, None, [F(at(s * x, .162), r) for s in (1, -1) for x, r in ((.30, .013), (.53, .013), (.59, .006))] + [F(at(s * .055, .454), .016, .012) for s in (1, -1)] + [F((S.at(-.317, 1.612, .162)[0], (S.vs[i] + S.vs[i + 1]) / 2 + (-.005 if i == 1 else .005)), .028, .014, .006) for i in (1, 3)], [], .0014, US, US, .06), [hole((-.240, 1.635, .192), (0, 1, 0), .009, .06)]), spots(S, (.02, .006), (U - .02, .006), .05, material=US), spots(S, (.02, S.vs[-1] - .006), (U - .02, S.vs[-1] - .006), .05, material=US)]
part('sh_cross_member_3', *member3())
S = Surf([[(-.055 - a, y, z), (-.045 - a, y - .002, z - .010), (.045 + a, y - .002, z - .010), (.055 + a, y, z)] for y, z, a in ((1.665, .4500, 0), (1.655, .444, 0), (1.612, .440, -.006), (1.594, .474, -.006))], rv=.004, ru=.008, up=(0, 0, -1)); m = S.vs[-1] / 2
part('sh_park_cable_bracket', panel(S, None, [F((.045, m + a), .008) for a in (-.022, .022)], [bead((.018, m), (.050, m), .012, .002)], .0018, US, US, .03), *[bolt((x, 1.6015, .455), (0, -1, -.4), .006, .01) for x in (-.03, .03)])
S = Surf([[(-.06 - a, y, z), (-.05 - a, y - .006, z), (.05 + a, y - .006, z), (.06 + a, y, z)] for y, z, a in ((1.790, .505, .02), (1.768, .455, .01), (1.746, .400, -.005), (1.738, .380, -.005))], rv=.004, ru=.015, up=(0, -1, 0)); m = S.vs[-1] / 2
part('sh_tunnel_gusset', panel(S, None, [F((.055, m), .018), F((.11, m + .03), .005), F((.11, m - .03), .005)], [lipped((.055, m), .018, h=.004)], .0014, US, US, .03))

RX = [-.50, -.30, 0, .30, .50]; WZ = TRUNK_FLOOR_Z + .005; WX = .332; WY = (2.500, 2.892)
DOME = (.336, 1.845, 2.330 - YS)                           # base of the hump over the tank: half width, front, rear
def dome(k, c):                                            # outline of the hump at level k (0 floor, 1 roof): left rear corner cut off for the filler hose, on the right a step round the spare wheel with its middle at c
    a, y0, y1 = DOME; r_ = .272 + .022 * k; yE = y1 - .045 * k; yF = c[1] - r_; xE = c[0] + math.sqrt(r_ * r_ - (yE - c[1]) ** 2); w = a - .024 * k
    P = round_poly([(-w, y0 + .045 * k), (w, y0 + .045 * k), (w, 2.225 - YS - .018 * k), (.222 - .010 * k, yE), (xE, yE), (c[0], yF), (-w, yF)], [.022, .022, .030, .030, 0, 0, .022], 6)
    n = min(range(len(P)), key=lambda i: math.hypot(P[i][0] - xE, P[i][1] - yE)); a0 = math.atan2(yE - c[1], xE - c[0]); return P[:n + 1] + [(c[0] + r_ * math.cos(t), c[1] + r_ * math.sin(t)) for t in [a0 + (-math.pi / 2 - a0) * q / 18 for q in range(1, 18)]] + P[n + 1:]
FILL = lambda: [cyl((.214, 2.260 - YS, .5565), (.318, 2.342 - YS, .5985), .0290, PU, 32), cyl((.256, 2.2335 - YS, .5935), (.291, 2.266 - YS, .6090), .0115, PU, 18), cyl((.284, 2.256 - YS, .6050), (.322, 2.3225 - YS, .6315), .0115, PU, 18)]      # holes for the filler hose and its breather
PUMPH = [(-.205, 1.934), (.273, 1.934), (.273, 2.107), (-.068, 2.107), (-.095, 2.088), (-.145, 2.060), (-.205, 2.038)]      # opening over pump plate and check valve, long, with a narrower right end (Mazda's drawing of 1999, 01-14-3)
PUMPH = round_poly([(x, y - YS) for x, y in PUMPH], [.02, .02, .02, .012, .02, .02, .014], 5)
wellring = lambda d: round_poly([(-WX + d, WY[0] + d * 1.2), (WX - d, WY[0] + d * 1.2), (WX - d, WY[1] - d * .7), (-WX + d, WY[1] - d * .7)], [.10, .15, .05, .05], 6)
PCB = [(x, y - YS) for x, y in ((-.150, 1.9248), (.045, 1.9248), (.240, 1.9248), (.2812, 2.026), (.100, 2.1152), (-.1206, 2.0862))]      # bolts of the pump cover
SPW = (-.264, 2.370 - YS)                                   # middle of the spare wheel
def rear_floor():                                        # one pressing from the bulkhead to the tail; the tank well is its raised part, the wheel well its sunk part
    S = Surf([[(x, y, z) for y, z in ((1.805, T0), (2.000, T0), (2.480, T0), (2.900, .5465), (2.922, .546), (2.9255, .560))] for x in RX], RX, rv=[0, .02, .02, .02, .003, 0]); q = lambda x, y: S.at(x, y); a, y0, y1 = DOME
    lev = lambda k: dome(k, SPW)
    base = lev(0); op = [q(*p) for p in base]
    H = [op, [q(*p) for p in wellring(0)]] + [F(q(s * TOWER_R[0], TOWER_R[1]), .058, .072, .034) for s in (1, -1)] + [F(q(x, y), r) for x, y, r in ((-.42, 1.90, .011), (.42, 1.90, .011), (-.38, 2.45, .009), (.38, 2.45, .009), (-.15, 2.462, .006), (.15, 2.462, .006), (-.41, 2.62, .011), (.41, 2.62, .011), (.41, 2.80, .006), (-.41, 2.80, .006))] + [F(q(-.300, 2.350 - YS), .015), F(q(-.300, 1.835 - YS), .0205, .0165, .008), F(q(.490, 2.405 - YS), .0034), F(q(*SPW), .0075)]
    f = [bead(q(s * .40, 1.95), q(s * .40, 2.12), .026, .005) for s in (1, -1)] + [bead(q(s * .400, 2.68), q(s * .400, 2.76), .020, .004) for s in (1, -1)] + [bead(q(-.30, 2.4625), q(-.19, 2.4625), .018, .004), bead(q(-.10, 2.4625), q(.10, 2.4625), .018, .004), bead(q(.19, 2.4625), q(.30, 2.4625), .018, .004)]
    o = [panel(S, None, H, f, .0009, PU, US, .06)]
    # hump: walls drawn up from the same sheet, tilted roof with the opening over the pump
    R = [[(x, y, T0 + h * (HU(y) - T0)) for x, y in lev(k)] for h, k in ((0, -.04), (.02, .01), (.10, .10), (.35, .33), (.65, .62), (.88, .86), (.965, .95), (.995, 1.02), (1, 1.08))]; W = ringsheet(R, .0009, PU, US)
    o.append(cut(W, FILL()))                                # filler hose
    B = Surf([[(x, 1.86, HU(1.86)), (x, 2.32, HU(2.32))] for x in (-.36, .36)], [-.36, .36]); b = lambda x, y: B.at(x, y); so = [b(*p) for p in PUMPH]
    f = [bead(b(-.262, 1.950), b(-.262, 2.010), .020, .005), bead(b(-.030, 2.165), b(.22, 2.165), .024, .005), bead(b(.005, 2.215), b(.20, 2.215), .024, .005)]
    o.append(panel(B, [b(*p) for p in lev(1.08)], [so] + [F(b(x, y), .003) for x, y in PCB], f, .0009, PU, US, .05))
    # wheel and battery well
    R = [[(x, y, z) for x, y in wellring(d)] for z, d in ((zat(S, 0, 2.7) - .0002, 0), (.5430, .0035), (.530, .009), (WZ + .030, .022), (WZ + .010, .030), (WZ + .001, .046))]; o.append(ringsheet(R, .0009, US, PU))
    B = flat(WZ, -.36, .36, 2.48, 2.92); b = lambda x, y: (x, y - 2.48); PG = [(-.190, 2.795), (.190, 2.795)]
    f = [F(b(*p), .060, h=-.004, ramp=.008) for p in PG] + [bead(b(x, 2.59), b(x, 2.70), .024, .005) for x in (-.16, -.08, .09, .17, .24)] + [bead(b(x, 2.755), b(x, 2.835), .020, .005) for x in (-.075, .075)] + [F(b(0, y), .022, h=.006, ramp=.008) for y in (2.66, 2.79)] + [bead(b(s * .272, 2.74), b(s * .272, 2.83), .020, .005) for s in (1, -1)]
    o.append(panel(B, [b(*p) for p in wellring(.046)], [F(b(*p), .050) for p in PG] + [F(b(0, 2.66), .005), F(b(0, 2.79), .005), F(b(-.25, 2.60), .011)], f, .0009, PU, US)); o += [lathe([(-.006, 0), (-.006, .034), (-.0035, .047), (-.002, .0495), (.001, .0505), (.001, .0555), (.003, .0555), (.004, .049), (-.001, .044), (-.001, .024), (.003, .020), (.003, 0)], (x, y, WZ - .004), (0, 0, 1), 40, RU) for x, y in PG] + [plug((-.25, 2.60, WZ), (0, 0, 1), .011)] + [nut((0, y, WZ + .006), (0, 0, 1), .008, PU) for y in (2.66, 2.79)]
    return o + [spots(S, q(s * .440, 1.86), q(s * .440, 2.20), .045) for s in (1, -1)] + [spots(S, q(s * .440, 2.39), q(s * .440, 2.88), .045) for s in (1, -1)] + [seal([(x, 2.911, .5475) for x in np.linspace(-.48, .48, 22)], .005)]
part('sh_floor_rear', *rear_floor())

LA = lambda y: TANK_FLANGE[0][1] + .0036 + (y - TANK_FLANGE[0][0]) * (TANK_FLANGE[1][1] - TANK_FLANGE[0][1]) / (TANK_FLANGE[1][0] - TANK_FLANGE[0][0])      # land the tank's flange is bolted up to; tilted like the tank
TANK_BOLTS = [(x, y - YS) for x, y in ((.302, 1.827), (-.303, 1.824), (.316, 2.278), (.139, 2.318), (-.267, 2.318))]
def tank_frame():
    a, b = 1.722, (2.345 if YEAR < 1999 else 2.338) - YS; S = Surf([[(x, a, LA(a)), (x, b, LA(b))] for x in (-.3368, .3368)], [-.3368, .3368], up=(0, 0, -1)); q = lambda x, y: S.at(x, y); nn = V((0, -(LA(1) - LA(0)), 1)).normalized()
    out = round_poly([(-.290, a), (.3368, a), (.3368, b), (-.3368, b), (-.3368, 1.800 - YS), (-.290, 1.783)], [.004, .006, .012, .012, .004, .010], 4); inn = round_poly([(x, y - YS) for x, y in ((-.262, 1.812), (.262, 1.812), (.3215, 1.872), (.3215, 2.140), (.290, 2.190), (.180, 2.262), (.160, 2.296), (-.322, 2.296), (-.322, 1.872))], [.03, .03, .03, .03, .02, .02, .010, .03, .03], 5)
    o = [panel(S, [q(*p) for p in out], [[q(*p) for p in inn]] + [F(q(*p), .0048) for p in TANK_BOLTS], [F(q(*p), .011, h=-.0008, ramp=.002) for p in TANK_BOLTS], .0016, US, US)] + [weldnut(V((x, y, LA(y))) + nn * .0014, nn, .008) for x, y in TANK_BOLTS]
    zu = .5488
    if YEAR < 1999: W = Surf([[(x, b - .001, LA(b) + .0005), (x, b + .002, LA(b) + .004), (x, b + .010, zu - .004), (x, b + .026, zu)] for x in (-.3368, 0, .3368)], [-.3368, 0, .3368], rv=.003, up=(0, 1, 0)); m = W.vs[-1] / 2; o.append(cut(panel(W, None, [F((k, m), .012) for k in (-.21, 0, .21)], [bead((-.17, m), (-.05, m), .016, .003), bead((.05, m), (.17, m), .016, .003)], .0014, US, US), [cyl((-.300, 2.350 - YS, .500), (-.300, 2.350 - YS, .600), .025, US, 32)]))      # room for the boot grommet of the battery loom
    ys = np.linspace(1.80, 1.985, 6)
    for s in (1, -1): o.append(panel(Surf([[(s * .3385, y, LA(y) + .0008), (s * .3385, y, max(LA(y) + .022, ip(y, RR, 3) + .012))] for y in ys], ru=.01, up=(s, 0, 0)), t=.0012, top=US, bot=US))      # flanges welded to the side members
    o.append(panel(Surf([[(x, a + .0012, LA(a) + .0005), (x, a + .009, LA(a) + .020)] for x in (-.290, .3368)], [-.290, .3368], up=(0, -1, 0)), t=.0012, top=US, bot=US)); return o
RR = [(1.590, .347, .443, .160, .2035), (1.665, .345, .445, .160, .2060), (1.70, .343, .446, .163, .298), (1.76, .342, .448, .218, .440), (1.803, .341, .449, .270, .546), (1.835, .341, .449, .314, .5485), (1.90, .341, .449, .385, .5485), (1.976, .341, .449, .437, .5485), (2.03, .341, .449, .454, .5485), (2.60, .341, .449, .454, .5480), (2.918, .341, .449, .454, .5460)]
part('sh_tank_frame', *tank_frame())
ABSR = lambda: hole((.459, 2.109, .500), (-.72, -.47, .51), .013, .045)           # plug of the rear ABS sensor
def bead_abs(o): lib.cut(o, [ABSR()]); return o                                   # the bead of sealer stops at the opening
def rail_r(s):
    tx, ty = TOWER_R[:2]; dent = lambda y, b: min(b, tx - math.sqrt(max(0, .068 ** 2 - (y - ty) ** 2))); rr_ = [(y, *[ip(y, RR, k) for k in (1, 2, 3, 4)]) for y in ty + np.array([-.060, -.053, -.045, -.034, -.018, 0, .018, .034, .045, .053, .060])]; RD = sorted(list(RR) + [(y, a, dent(y, b), z0, z1) for y, a, b, z0, z1 in rr_])
    S = Surf([[(a - .001, y, z1), (a, y, z1 - .001), (a + .002, y, z0), (b - .002, y, z0), (b, y, z1 - .001), (b + (.005 if y > 1.80 and abs(y - ty) > .062 else .001), y, z1)] for y, a, b, z0, z1 in [(*q[:4], q[4] - .0022) for q in RD]], [q[0] for q in RD], rv=[0, .001, .008, .008, .004, 0], ru=.025, up=(0, 0, -1)); m = S.vs[-1] / 2; at = lambda y, z=None: S.at(.395, y, z or ip(y, RR, 3))
    H = [F(at(1.932), .006), F(at(2.737), .011, .008), F(at(2.16), .011), F(at(2.30), .009), F(at(2.55), .007), F(at(2.64), .009), F(at(2.85), .009)] + [F(S.at(.341, y, .50), r) for y, r in ((2.24, .011), (2.52, .008), (2.68, .011), (2.80, .008))]
    o = [panel(S, None, H, [bead(at(2.22), at(2.26), .03, -.003)], .0016, US, US, .06), spots(S, (1.84, S.vs[-1] - .007), (2.90, S.vs[-1] - .007), .045, material=US)]
    cut(o[0], [ABSR()])
    for x, y, _ in SI.R_SUB_STUDS:                             # seats of the rear subframe
        z = SI.R_PAD_Z; o += [ringsheet([[(a, b, zz) for a, b in rr(x - .004, y, hx, hy, .010)] for zz, hx, hy in ((z, .012, .012), (z, .034, .034), (z + .003, .038, .038), (.4545, .043, .046))], .002, US, US), weldnut((x, y, z + .002), (0, 0, 1), .012)]
    o.append(plate([(.336, .449), (.454, .449), (.454, .546), (.336, .546)], .003, (0, 2.9185, 0), (1, 0, 0), (0, 0, 1), [(.332 + .020, .519, .006), (.40, .50, .018)], US))
    if s < 0: o.append(tube(fillet_path([(.385, 2.72, .458), (.385, 2.72, .425), (.330, 2.72, .425), (.330, 2.72, .436)], .008, 5), .005, US, 10))       # hook of the silencer's hanger
    return o
pair('sh_rail_r', rail_r)
def member4():                                           # cross member between tank and boot, above the axle
    xs = [-.342, -.31, 0, .31, .342]; z = T0 - .0030; S = Surf([[(x, 2.434, z), (x, 2.446, z - .001), (x, 2.450, .480), (x, 2.486, .480), (x, 2.490, z - .001), (x, 2.4985, z)] for x in xs], xs, rv=[0, .004, .010, .010, .004, 0], up=(0, 0, -1)); m = (S.vs[2] + S.vs[3]) / 2
    return [panel(S, None, [F((x, m), .008) for x in (-.27, -.16, -.05, .05, .16, .27)], [], .0014, US, US, .06), spots(S, (-.33, .006), (.33, .006), .045, material=US)]
part('sh_cross_member_4', *member4())

def side_floor(s):                                       # boot floor beside the well
    st = [(2.50, .5405), (2.66, .5405), (2.782, .5405), (2.826, .500), (2.910, .520)]; xo = lambda y: min(.629 if s > 0 else .655, skin_x(y, .55) - .040); S = Surf([[(.440, y, .5505), (.468, y, .5502), (.485, y, z), (xo(y) - .022, y, z), (xo(y) - .008, y, z + .012), (xo(y), y, z + .045)] for y, z in st], [q[0] for q in st], rv=[0, .006, .012, .010, .010, 0], ru=.025); at = S.at
    return [panel(S, None, [F(at(.56, 2.84), .0145), F(at(.52, 2.74), .006)], [bead(at(.505, 2.56), at(.505, 2.70), .018, .003), bead(at(.590, 2.56), at(.590, 2.70), .018, .003)], .0010, PU, US, .04), plug_at(S, at(.56, 2.84), .0145), seal_uv(S, (2.51, .001), (2.90, .001), .0045, 12), spots(S, (2.52, .010), (2.90, .010), .045)]
pair('sh_floor_side', side_floor)
def jack_pocket():                                       # low place behind the left lip of the boot floor: the jack stands in it (shell/bat96_27_168)
    ys = [2.490, 2.56, 2.64, 2.72, 2.790]; xq = lambda y: min(.752, skin_x(y, .575) - .022) - .0045
    S = Surf([[(.6315, y, .5815), (.6330, y, .5560), (.6370, y, .5525), (xq(y) - .006, y, .5525), (xq(y), y, .5590), (xq(y) + .0005, y, .5800)] for y in ys], ys, rv=[0, .004, .004, .005, .005, 0], ru=.02); y = 2.655 - YS
    return [panel(S, None, [F(S.at(.690, 2.53), .005), F(S.at(.690, 2.76), .005)], [], .0010, PU, US, .04), plate([(y - .020, .5535), (y + .020, .5535), (y + .020, .632), (y + .012, .640), (y - .012, .640), (y - .020, .632)], .0020, (.7030, 0, 0), (0, 1, 0), (0, 0, 1), [(y, .617, .0045)], PU), weldnut((.7042, y, .617), (1, 0, 0), .008)]
part('sh_jack_pocket', *jack_pocket())

RC = (WHEELBASE - YS, WHEEL_Z); WPR = [(.450, .2745), (.515, .278), (.538, .300), (.545, .350), (.578, .3835), (.690, .3875), (.742, .387), (.754, .3965)]
def wheelhouse(s):
    TT = np.linspace(-1, 190, 29); u = lambda a: math.radians(a) * .385; wx = lambda x, y, z: x if x < .58 else min(x, skin_x(y, max(.20, z)) - .0075) if y < 2.15 and z < .32 else x if y < 2.45 else .578 + (x - .578) * min(1, (skin_x(y, min(.5, max(.285, z))) - .013 - .578) / .176)
    S = Surf([[(wx(x, RC[0] + r * math.cos(math.radians(a)), RC[1] + r * math.sin(math.radians(a))), RC[0] + r * math.cos(math.radians(a)), RC[1] + r * math.sin(math.radians(a))) for x, r in WPR] for a in TT], [u(a) for a in TT], rv=[0, .012, .012, .018, .018, .02, .006, 0], ru=0, up=(-1, 0, 0)); e = S.vs[-1]; v1 = S.at(.60, 2.265, .67)[1]; ty = TOWER_R[1]; vt = S.at(.56, ty, .56)[1]
    uc = u(90) - (ty - RC[0]); H = [[(uc - .114, -.01), (uc + .114, -.01), (uc + .114, .035), (uc + .086, .098), (uc - .086, .098), (uc - .114, .035)]] + [F((u(a), v1 + .060), .011) for a in (14, 166)]
    f = [bead((u(a), v1 + .025), (u(a), e - .040), .022, .005) for a in (9, 40, 154, 176)] + [bead((u(60), v1 + .045), (u(140), v1 + .045), .020, .004), F((u(150), .07), .035, .03, .012, .004), F((u(28), .07), .035, .03, .012, .004)] + ([F(S.at(.590, 2.418 - YS, .625), .066, .046, .030, -.042, .024)] if s < 0 else [])
    B1, B2 = ((.490, 2.083, .489), (0, -.658, .753), .017), ((.5235, 1.985, .2437), (.86, .49, .12), .013); T = [hole(*B1), hole(*B2), ABSR()] + ([hole((.475, 2.065, .470), (.05, .05, .034), .014, .045)] if s < 0 else [])      # brake hose, parking brake cable, cross pipe
    if YEAR < 1999:                                       # lower rear corner follows the rounded corner of the bumper cover, 5 mm inside it (measured on the cover)
        co = [(.628, .250), (.630, .2745), (.640, .2835), (.661, .2835), (.670, .2890), (.680, .2980), (.690, .3075), (.700, .3175), (.715, .3330), (.730, .3330), (.730, .250)]
        T.append(loft([[(x, y, z) for x, z in co] for y in (2.600 - YS, 2.720 - YS)], US))
    return [cut(panel(S, None, H, f, .0010, PU, US, .045, paint=lambda p, n: US if p[2] < .52 else WELL if (p[0] > .583 and p[1] < 2.43 or p[1] < 2.115) and (n[2] > .1 or n[0] < -.1) else US if p[1] < 1.90 else None), T), *([rim(*B1)] if s > 0 else []), rim(*B2), spots(S, (u(0), e - .006), (u(189), e - .006), .045), seal([S.p((u(a), .003)) for a in range(40, 60, 6)], .005), bead_abs(seal([S.p((u(a), .003)) for a in range(122, 145, 6)], .005))] + [plug_at(S, (u(a), v1 + .060), .011) for a in (14, 166)]
pair('sh_wheelhouse', wheelhouse)
def tower_r(s):
    x, y, z = TOWER_R; z += .0033; S = flat(z, x - .1, x + .1, y - .1, y + .1); q = lambda a, b: (x + a, b + .1); studs = [(0, .058), (0, -.058)]; zb = z - .075
    o = [panel(S, [q(a, b) for a, b in rr(0, 0, .064, .080, .036)], [F(q(0, 0), .036)] + [F(q(*p), .0053) for p in studs], [lipped(q(0, 0), .036, h=-.004, w=.008)] + [F(q(*p), .012, h=.0018, ramp=.003) for p in studs], .0023, PU, US, .03)]
    R = [[(a, b, zz) for a, b in rr(x + dx, y, hx, hy, r)] for zz, dx, hx, hy, r in ((z, 0, .064, .080, .036), (z - .0025, 0, .0682, .0842, .040), (z - .009, 0, .0705, .0868, .042), (zb + .02, .002, .0725, .0900, .044), (zb + .004, .003, .075, .0925, .046), (zb, .004, .084, .102, .054))]
    C = Surf([[(x + .0765, y + a, .498), (x + .0755, y + a, z - .008), (x + .064, y + a, z + .010), (x + .0530, y + a, z + .068 - 1.4 * a * a)] for a in (-.120, -.06, 0, .06, .120)], rv=.008, ru=.02, up=(-1, 0, 0)); o.append(panel(C, t=.0014, top=PU, bot=US))
    return o + [ringsheet(R, .0023, US, US), seal([(a, b, max(z, SHZ) + .0008) for a, b in rr(x, y, .066, .082, .038)][4:28], .004)]
pair('sh_tower_r', tower_r)

def quarter_inner(s):                                      # inner side wall from the door post to the tail
    ys = [1.862, 2.00, 2.20, 2.40, 2.60, 2.69, 2.775]
    def sec(y): zt = skin(.62, y) - .024; zz = [zt - .245, zt - .15, zt - .085, zt - .050, zt - .046]; x = [min(.752, skin_x(y, a) - .022) for a in zz]; return [(x[0], y, zz[0]), (x[1] - .004, y, zz[1]), (x[2] - .006, y, zz[2]), (x[3] - .020, y, zz[3]), (x[3] - .045, y, zz[4])]
    S = Surf([sec(y) for y in ys], ys, rv=.02, ru=.06, up=(-1, 0, 0)); v = lambda k: S.vs[-1] * k; H = [F((1.98, v(.35)), .040, .026, .014), F((2.20, v(.40)), .011), F((2.42, v(.35)), .050, .028, .016), F((2.66, v(.35)), .036, .028, .014), F((2.55, v(.62)), .006)]
    f = [F((1.98, v(.35)), .052, .038, .02, .004), F((2.42, v(.35)), .062, .040, .02, .004), F((2.66, v(.35)), .048, .040, .02, .004), bead((2.27, v(.2)), (2.27, v(.62)), .02, .004), bead((1.90, v(.80)), (2.05, v(.80)), .014, .003), bead((2.22, v(.80)), (2.72, v(.80)), .014, .003)]
    return [panel(S, None, H, f, .0009, PU, US, .06, paint=lambda p, n: WELL if p[1] < (2.56 if p[2] > .66 else 2.43) else None), spots(S, (1.88, S.vs[-1] - .008), (2.765, S.vs[-1] - .008), .05)]
pair('sh_quarter_inner', quarter_inner)

YP = lambda x: 2.122 - .072 * ip(x, [(-.205, 1), (-.155, .64), (-.10, .222), (-.06, 0)])           # where the boot's front wall stands on the shelf plate; further forward on the right, over the spare wheel
def bx_(x0, x1, y0, y1, z0, z1): return box(((x0 + x1) / 2, (y0 + y1) / 2 - YS, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), PU, 0)
HPX = .4394 if YEAR < 1999 else .4300; HPO = .5106 if YEAR < 1999 else .5172                     # inner wall of the hinge pockets: the arms of 1999-2005 lean further in, and the lid's gutter lies further out
def hinge_pockets():                                      # the wall goes round both hinges of the trunk lid, so they stand in the boot; the spring bars pass through a slot on the inner side
    q = [(2.3240, .7120), (2.3490, .7140), (2.4020, .7200), (2.4370, .7300), (2.4490, .7460), (2.4490, .8105), (2.4110, .8130), (2.4100, .8260), (2.3240, .8260)]; inner = [[(2.3240, .7120), (2.3490, .7140), (2.3620, .7155), (2.3620, .8260), (2.3240, .8260)], [(2.3980, .7195), (2.4020, .7200), (2.4370, .7300), (2.4490, .7460), (2.4490, .8105), (2.4110, .8130), (2.4100, .8260), (2.3980, .8260)]]
    low = [[(2.3240, .7120), (2.3490, .7140), (2.3620, .7155), (2.3620, .7600), (2.3240, .7600)], inner[1]]      # on the left the wall is cut down at its front inner corner: the lid's wires come through there
    qo = q if YEAR < 1999 else q[:5] + [(2.4490, .7980), (2.3960, .7980), (2.3960, .8260), (2.3240, .8260)]      # outer wall: below the gutter of the lid's opening
    wall = lambda s, x, q_: plate([(a - YS, b) for a, b in q_], .0012, (s * x, 0, 0), (0, 1, 0), (0, 0, 1), [], 'black_paint', 0)
    front = [plate([(HPX - .0006, .7120), (HPO + .0006, .7120), (HPO + .0006, .8260), (.4700, .8260), (.4700, .7600), (HPX - .0006, .7600)], .0012, (0, 2.3246 - YS, 0), (1, 0, 0), (0, 0, 1), [], 'black_paint', 0), bx_(-HPO - .0006, -HPX + .0006, 2.3240, 2.3252, .7120, .8260)]
    return front + [wall(s, x, q_) for s in (1, -1) for x, Q in ((HPO, [qo]), (HPX, low if s > 0 else inner)) for q_ in Q]
def partition():                                          # wall between the well of the folded top and the boot
    xs = [-.585, -.50, -.45, -.40, -.340, -.280, -.205, -.155, -.10, -.06, 0, .280, .340, .40, .50, .585]; ax = abs; zt = lambda x: min(.800, skin(x, 2.40) - .056); zb = lambda x: HU(YP(x)) + .0012 if ax(x) < .3 else .664 if .29 < x < .45 else SHZ + .0015 if ax(x) < .45 else .672
    S = Surf([[(x, YP(x) - .006, zb(x) + .0004), (x, YP(x) + .006, zb(x) + .0015), (x, YP(x) + .026, max(.700, zb(x) + .02)), (x, 2.375, .718), (x, 2.430, .734), (x, 2.436, zt(x)), (x, 2.412, zt(x) + .003)] for x in xs], xs, rv=[0, .006, .03, .03, .010, .006, 0], ru=.02, up=(0, 1, -1)); at = lambda x, y: S.at(x, y, .69 + (y - 2.16) * .09); m = S.vs[-1]
    f = [F(at(x, 2.27), .060, .070, .018, .005) for x in (-.33, -.165, 0, .165, .33)] + [bead(at(s * .455, 2.21), at(s * .455, 2.33), .022, .005) for s in (1, -1)] + [bead((-.40, m - .055), (.40, m - .055), .012, .003)]; H = [F(at(s * .52, 2.30), .016) for s in (1, -1)] + [F((x, m - .038), .005) for x in (-.36, -.12, .12, .36)] + [F(at(0, 2.27), .012)]
    return [cut(panel(S, None, H, f, .0009, PU, PU, .06, paint=lambda p, n: WELL if n[2] - n[1] > 0 else None), [cyl((-.5765, 2.392 - YS, .690), (-.5765, 2.392 - YS, .752), .016, PU, 20), *[bx_(*sorted((s * (HPX + .0006), s * (HPO - .0006))), 2.3262, 2.470, .672, .84) for s in (1, -1)]] + ([box((.5900, 2.4500 - YS, .7600), (.0400, .0400, .0360), PU, 0)] if YEAR > 1998 else []) + ([hole((-.535, 2.3534, .7173), (.118, -.886, -.448), .006, .022)] if YEAR < 1992 else [])), spots(S, (-.43, .008), (.43, .008), .045), spots(S, (-.57, S.vs[-1] - .010), (.57, S.vs[-1] - .010), .05), seal([(x, YP(x) + .007, HU(YP(x)) + .001) for x in np.linspace(-.27, .27, 14)], .005), *hinge_pockets()]
part('sh_boot_partition', *partition())

TY = lambda x: 2.930 - .050 * (abs(x) / .59) ** 3; TZ = lambda x: skin(x, ip(abs(x), [(0, 2.94), (0.28, 2.94), (0.32, 2.94), (0.36, 2.94), (0.4, 2.9325), (0.44, 2.9088), (0.48, 2.8842), (0.52, 2.8634), (0.56, 2.8437), (0.6, 2.8258)])) - .078 + ip(abs(x), [(.30, 0), (.48, .011)])
RY = lambda x, zs: min(float(SK.rear_y(max(abs(x), .02) / SKW, z)) for z in zs) - .022 - YS
TL = lambda x: min(TY(x), LAMP(x), RY(x, (.50, .56, .60))); TU = lambda x: min(TY(x) + .024, LAMP(x), RY(x, (TZ(x) - .02, TZ(x))))          # lower and upper part, inside the bumper and the lamps
LAMP = lambda x: ip(abs(x), [(.25, 9.), (.30, 2.950), (.335, 2.946), (.385, 2.938), (.453, 2.922), (.50, 2.898), (.59, 2.852)]) - YS
TZ_o = TZ; TZ = lambda x: min(TZ_o(x), ip(abs(x), [(.390, .7135), (.410, .7300), (.42, .7315), (.44, .95)])); LIP_T = lambda x: ip(abs(x), [(.42, .016), (.50, .044)])      # a narrow lip right behind the latch; the flange of the rear finisher lies on it and carries the rubber seal
def tail():
    xs = [-.590, -.48, -.44, -.42, -.40, -.385, -.30, 0, .30, .385, .40, .42, .44, .48, .590]; lo = lambda x: .425 if abs(x) < .46 else .470
    S = Surf([[(x, TL(x) - .012, lo(x) - .002), (x, TL(x), lo(x)), (x, TL(x), .560), (x, TU(x), TZ(x) - .012), (x, TU(x) - .004, TZ(x)), (x, TU(x) - LIP_T(x), TZ(x) + .002)] for x in xs], xs, rv=[0, .003, .01, .006, .005, 0], ru=.05, up=(0, 1, 0)); at = lambda x, z: S.at(x, None, z)
    H = [F(at(s * .462, .661), .117, .054, .052) for s in (1, -1)] + [F(at(s * .19, .625), .020, .026, .014) for s in (1, -1)] + [F(at(0, .655), .024, .016, .008), F(at(-.055, .655), .005), F(at(.055, .655), .005)] + [F(at(s * x, z), r) for s in (1, -1) for x, z, r in ((.325, .590, .005), (.325, .655, .005), (.534, .565, .004), (.332, .519, .0065), (.42, .505, .011), (.25, .500, .007), (.10, .500, .007), (.255, .665, .005))]
    f = [lipped(at(s * .462, .661), .117, .054, .052, h=-.004, w=.005) for s in (1, -1)] + [F(at(s * .19, .625), .034, .040, .02, -.005) for s in (1, -1)] + [F(at(0, .655), .075, .026, .012, -.004), bead(at(-.29, .455), at(.29, .455), .016, .004), bead(at(-.13, .575), at(.13, .575), .018, .004)]
    o = [panel(S, None, H, f, .0011, PU, PU), spots(S, (-.57, S.vs[-1] - .010), (.57, S.vs[-1] - .010), .05), spots(S, (-.55, at(0, .543)[1]), (.55, at(0, .543)[1]), .045)]
    GX, GZ = np.linspace(.305, .588, 40), np.linspace(.545, .725, 25); GB = np.array([[S.p(at(x, z))[1] for z in GZ] for x in GX]); TZ_ = [TZ(x) - .013 for x in GX]      # the sheet as drawn, before
    def seat(p):                                          # round each lamp opening the metal follows the lamp's foam seal (surface fitted to li_rear_gasket, 6 mm at most, 0.5 mm on average)
        x, z = min(.60, max(.345, abs(p.x))) - .462, min(.725, max(.580, p.z)) - .655; g = 2.8929 - .5181 * x - .1392 * z + .7256 * x * x - .9205 * x * z + 3.3874 * z * z + .4571 * x ** 3 - 5.0254 * x * x * z - .0004 - YS
        q = (max(0, abs(abs(p.x) - .462) - .065), max(0, abs(p.z - .661) - .002)); d = math.hypot(*q) - .052
        if d > .055: return 0
        t_ = [float(np.interp(min(p.z, TZ_[k_]), GZ, r_)) for k_, r_ in enumerate(GB)]; b = float(np.interp(abs(p.x), GX, t_)); return (g - b) * (1 - ss(.032, .055, d))
    import bmesh; bm = bmesh.new(); bm.from_mesh(o[0].data)
    for zc in (.599, .592, .585, .578, .570, .562, .554): fz = [f_ for f_ in bm.faces if .30 < abs(f_.calc_center_median().x) and any(.55 < v.co.z < .606 for v in f_.verts)]; bmesh.ops.bisect_plane(bm, geom=list({e for f_ in fz for e in f_.edges} | {v for f_ in fz for v in f_.verts}) + fz, dist=1e-5, plane_co=(0, 0, zc), plane_no=(0, 0, 1))
    bm.to_mesh(o[0].data); bm.free()
    for i_ in (0, 1):
        for v in o[i_].data.vertices: v.co.y += seat(v.co)
    for s in (1, -1): q = at(s * .325, .590); o += [plug_at(S, at(s * .42, .505), .011), cyl(S.p(q), S.p(q) + S.n(q) * .016, .003, ZN, 10)]
    return o
part('sh_tail_panel', *tail())
def tail_gusset(s):                                       # triangular stay from the boot floor to the wing edge
    S = Surf([[(.400, 2.884, .548), (.408, 2.880, .550), (.500, 2.814, .552), (.508, 2.816, .550)], [(.440, 2.866, .574), (.448, 2.862, .574), (.520, 2.804, .574), (.528, 2.806, .574)], [(.470, 2.846, .600), (.476, 2.844, .600), (.530, 2.796, .600), (.536, 2.798, .600)]], rv=.003, ru=.02, up=(-1, -1, 0)); m = S.vs[-1] / 2; u = S.us[-1]
    return [panel(S, None, [F((u * .5, m + a), .005) for a in (-.03, .03)], [], .0014, PU, PU, .03)]
pair('sh_tail_gusset', tail_gusset)
def rear_bracket(s):                                       # plate under each rear end that carries bumper and towing eye
    p = round_poly([(.335, .452), (.470, .452), (.470, .400), (.430, .360), (.420, .298), (.370, .298), (.360, .360), (.335, .400)], [.004, .004, .02, .02, .012, .012, .02, .02], 5); fl = Surf([[(x, 2.880, .4530), (x, 2.916, .4530), (x, 2.9175, .449)] for x in (.340, .465)], rv=.002, up=(0, 0, -1)); F2 = [(.37, .425), (.44, .425), (.395, .315)]
    return [plate(p, .003, (0, 2.919, 0), (1, 0, 0), (0, 0, 1), [(.395, .375, .010, )] + [(a, b, .0055) for a, b in F2], US), panel(fl, None, [F((.055, .012), .0035)], [], .003, US, US), panel(Surf([[(.395, 2.918, z), (.395, 2.918 - d, z)] for z, d in ((.448, .060), (.330, .012))], up=(1, 0, 0)), t=.0025, top=US, bot=US)]
pair('sh_bumper_bracket_r', rear_bracket)

SHP = lambda y: .655 + (y - 1.843) * .070                    # height of that plate
def shelf_cover():                                          # zinc-plated cover over tank and pump, behind the seats
    xs = [-.500, -.40, -.205, -.155, -.10, -.06, 0, .20, .40, .500]; yf = lambda zz: BYZ(zz) - .006; S = Surf([[(x, yf(.489), .489), (x, yf(.545), .568), (x, 1.843, .655), (x, YP(x) - .008, SHP(YP(x) - .008)), (x, YP(x) + .003, SHP(YP(x)) + .013)] for x in xs], xs, rv=[0, .010, .008, .005, 0], up=(0, -1, 1)); e = S.vs[-1]; v = lambda zz: S.at(0, None, zz)[1]; t = lambda x, y: S.at(x, y, .66)
    H = [F((x, v(.500)), .0035) for x in (-.47, -.26, 0, .26, .47)] + [F((x, e - .006), .0035) for x in (-.46, -.30, -.05, .16, .30, .46)] + [F(t(x, 1.858), .0045) for x in (-.40, -.20, 0, .20, .40)] + [F(t(s * .455, y), .0045) for s in (1, -1) for y in (1.93, 2.02)]
    f = [F((x, v(.542)), .046, .021, .012, .005) for x in (-.44, -.315, -.19, -.065, .065, .19, .315, .44)] + [bead(t(x, 1.885), t(x, YP(x) - .040), .024, .004) for x in (-.36, -.27, .27, .36)] + [F(t(.045, 1.985), .150, .085, .03, .004)] + [bead(t(-.40, 1.868), t(.40, 1.868), .012, .002)]
    w = [panel(S, None, H, f, .0008, ZN, ZN, .06)] + [bolt(S.p((x, v(.500))), S.n((x, v(.500))), .005, .010) for x in (-.47, -.26, 0, .26, .47)] + [bolt(S.p((x, e - .006)), S.n((x, e - .006)), .005, .010) for x in (-.46, -.30, -.05, .16, .30, .46)]
    for s in (1, -1):
        y1 = YP(s * .5) - .012; w.append(panel(Surf([[(s * x, 1.848 - (0 if zz > .6 else .012), zz + (.0 if zz < .6 else 0)), (s * x, y1, zz + (SHP(y1) - .655 if zz > .6 else 0))] for x, zz in ((.4985, .6535), (.5055, .648), (.5065, SHZ + .001))], ru=.005, up=(s, 0, 0)), None, [F((.10, .05), .012), F((.17, .05), .012)], t=.0010, top=ZN, bot=ZN))
    return w
part('sh_shelf_cover', *shelf_cover())
_o = [(.058 * math.cos(math.radians(22.5 + 45 * k)) * (1 if k % 4 in (0, 3) else 1), .052 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
part('sh_spare_anchor', ringsheet([[(SPW[0] + x * k, SPW[1] + y * k, T0 + h) for x, y in _o] for k, h in ((1.0, .0002), (1.0, .0016), (.62, .0018), (.50, .0060), (.30, .0064), (.125, .0064))], .0014, PU, US), nut(V((SPW[0], SPW[1], T0 + .0002)), V((0, 0, 1)), .008, US), *[cyl((SPW[0] + .042 * math.cos(math.radians(a)), SPW[1] + .038 * math.sin(math.radians(a)), T0 + .0012), (SPW[0] + .042 * math.cos(math.radians(a)), SPW[1] + .038 * math.sin(math.radians(a)), T0 + .0020), .0030, PU, 10) for a in range(0, 360, 60)])      # octagonal plate that holds the spare wheel's long bolt (shell/bat96_27_167)
def pump_cover():                                         # low cover with a raised middle (shell/bat96_91_084); its height fits between hoses and shelf plate
    O = round_poly([(x, y - YS) for x, y in ((-.226, 1.918), (.288, 1.918), (.288, 2.122), (-.075, 2.122), (-.100, 2.106), (-.155, 2.074), (-.226, 2.050))], [.022, .022, .022, .014, .03, .03, .016], 6); n_ = len(O)
    def ins(d):                                             # the same outline d further in
        q = []
        for i in range(n_):
            a, b, c = V((*O[i - 1], 0)), V((*O[i], 0)), V((*O[(i + 1) % n_], 0)); t = ((b - a).normalized() + (c - b).normalized()).normalized(); q.append((b.x - t.y * d, b.y + t.x * d))
        for _ in range(int(d / .006)): q = [((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) for a, b, c in zip(q[-1:] + q[:-1], q, q[1:] + q[:1])]
        return q
    za = lambda y: .6563 + (y - (1.950 - YS)) * .045; zt = lambda y: .6605 + (y - (1.980 - YS)) * .055; lv = [(0, lambda y: HU(y) + .0010), (.0030, lambda y: HU(y) + .0012), (.0135, lambda y: HU(y) + .0014), (.0155, lambda y: HU(y) * .72 + za(y) * .28), (.0180, lambda y: HU(y) * .12 + za(y) * .88), (.0215, za), (.0420, lambda y: za(y) + .0004), (.0500, lambda y: zt(y) - .0010), (.0530, zt), (.0640, zt)]
    R = [[(x, y, z(y)) for x, y in ins(d)] for d, z in lv]; o = [ringsheet(R, .0009, ZN, ZN), loft([R[-1], [(x, y, z - .0009) for x, y, z in R[-1]]], ZN)]; up = V((0, -.1930, 1)).normalized()
    for x, y in PCB: o += [bolt(V((x, y, HU(y) + .0025)), up, .005, .010), cyl(V((x, y, HU(y) + .0015)), V((x, y, HU(y) + .0015)) + up * .0012, .0062, ZN, 20)]
    for t_ in [cyl((x0, y0 - YS, z0), (x1, y1 - YS, z1), r_, ZN, 16) for (x0, y0, z0), (x1, y1, z1), r_ in PUMPL]: o[0] = cut(o[0], [t_])          # slots for the lines
    return o
PUMPL = [((-.132, 1.9285, .6215), (-.088, 1.9360, .6245), .0075), ((-.110, 1.927, .6205), (-.040, 1.982, .6455), .0075), ((-.123, 1.895, .6140), (-.040, 1.958, .6385), .0075), ((-.289, 1.998, .6385), (-.185, 2.031, .6425), .0085)] if YEAR < 1999 else [((-.153, 1.910, .6195), (-.020, 1.958, .6340), .0080), ((-.128, 1.9015, .6180), (.000, 1.950, .6340), .0080), ((-.262, 1.972, .6245), (-.172, 1.972, .6245), .0075)]
part('sh_pump_cover', *pump_cover())
BR = [(.612, 1.834, .8165), (.590, 1.848, .8180), (.500, 1.923, .795)]      # brace bar behind the seats (cabin/bat97_66_104, trim/bat97_59_140): from the tower's top back and inwards, then straight across
if YEAR > 1993: part('sh_cockpit_brace', tube(fillet_path([(-BR[1][0], *BR[1][1:]), (-BR[2][0], *BR[2][1:]), BR[2], BR[1]], .055, 9), .0135, 'black_paint', 24, wall=.002), *[plate(rr(0, 0, .021, .026, .008), .0042, (s * .6120, 1.829, .8147), (1, 0, 0), (0, 1, 0), [(0, 0, .0055)], 'black_paint') for s in (1, -1)], *[box((s * .5885, 1.8485, .8165), (.020, .024, .007), 'black_paint', .002) for s in (1, -1)], *[bolt((s * .6120, 1.829, .8168), (0, 0, 1), .010, .016, 'steel_dark') for s in (1, -1)])

# ------------------------------------------------------------------------------------------------ under the car: covers, shields, liners, braces
def under_cover():                                        # places solved on shell/bat97_59_163 (straight from below, +-.02) with rack, arm bolts and bumper edge as measure; heights from the room under pipes, rack clamps and cross member: estimates
    Y = lambda y: ip(y, [(-.690, -.468), (-.674, -.455), (-.570, -.355), (-.296, -.128), (-.214, -.045), (-.195, -.030)]); X = lambda x: x * .80      # from the old drawing of the relief to its place on the car
    xs = [-.388, -.372, -.350, -.25, -.12, 0, .12, .25, .350, .372, .388]; up_ = lambda x: ip(abs(x), [(0, 0), (.350, 0), (.372, .006), (.388, .036)])
    S = Surf([[(x, -.468, .2310), (x, -.440, .2305), (x, -.424, .2010 + up_(x) * .5), (x, -.405, .1970 + up_(x)), (x, -.25, .1625 + up_(x)), (x, -.100, .1255 + up_(x)), (x, -.028, .1250 + up_(x))] for x in xs], xs, rv=[0, .006, .010, .02, .05, .03, 0], ru=.02, up=(0, 0, -1)); at = S.at; q = lambda x, y: at(X(x), Y(y))
    out = round_poly([at(x, y) for x, y in ((-.345, -.4675), (-.362, -.424), (-.386, -.270), (-.3865, -.128), (-.268, -.125), (-.264, -.0285), (.264, -.0285), (.268, -.125), (.3865, -.128), (.386, -.270), (.362, -.424), (.345, -.4675))], [.004, .012, .03, .010, .008, .008, .008, .008, .010, .03, .012, .004], 4)      # cut out for the rubber boots of the steering
    fb = [at(x, -.455) for x in (.216, 0, -.296)]; rb = [at(s * .242, -.045) for s in (1, -1)]
    H = [F(at(0, -.355), .021, .015, .015)] + [F(k, .0045) for k in fb + rb] + [F(at(.266, -.166), .004)]
    f = [F(at(0, -.355), .042, .030, .030, h=.005, ramp=.006), lipped(at(0, -.355), .021, .015, .015, h=-.008, w=.005)] + [bead(at(a, -.402), at(b, -.402), .014, .003) for a, b in ((.240, .062), (-.067, -.256))] + [bead(q(0, -.300), q(0, -.445), .013, .004), bead(q(-.135, -.520), q(-.040, -.520), .022, .003)]
    f += [bead(q(*a), q(*b), .012, .004) for a, b in (((.020, -.238), (.168, -.478)), ((-.020, -.238), (-.163, -.482)), ((-.178, -.486), (-.420, -.486)), ((.270, -.352), (.068, -.262)), ((-.300, -.352), (-.068, -.262)))]
    f += [F(q(.3175, -.468), .070, .078, .040, .003), F(q(.3175, -.482), .035, .050, .024, .003)] + [bead(at(x, -.418), at(x, -.408), .010, .004) for x in (.272, .100, -.108, -.288)]
    return [panel(S, out, H, f, .0025, PL, PL, .05)] + [bolt(S.p(k), S.n(k), .006, .014, 'zinc_yellow') for k in fb] + [bolt(S.p(k), S.n(k), .006, .012) for k in rb] + [bolt(S.p(at(.266, -.166)), S.n(at(.266, -.166)), .005, .012)]
def air_plate(yf=-.589, zf=.2398, tx=(.329, .113, -.113, -.329)):                                          # ribbed plate between the bumper's lower edge and the tray (bat97_59_161); its height is an estimate
    old = YEAR < 1999; X_ = [0, .02, .04, .06, .08, .10, .12, .14, .16, .18, .20, .22, .24] + ([.252, .262, .275, .290, .302, .320, .345, .356] if YEAR < 2001 else [.26, .28, .30, .33, .356, .372]); xs = [-x for x in X_[:0:-1]] + X_; e = lambda x: .010 * (abs(x) > (.35 if YEAR < 2001 else .36))
    # rear edge of the bumper cover's return and its height 6 and 12 mm in front of it, measured on the body: the plate's tip lies on it
    RY = [(0, -.618), (.04, -.6175), (.08, -.615), (.16, -.610), (.20, -.608), (.26, -.608), (.30, -.612), (.356, -.622)] if old else [(0, -.6365), (.10, -.635), (.16, -.632), (.20, -.628), (.24, -.624), (.26, -.620), (.30, -.616), (.356, -.624)] if YEAR < 2001 else [(0, -.592), (.08, -.589), (.135, -.586), (.16, -.584), (.20, -.582), (.24, -.577), (.28, -.571), (.33, -.562), (.356, -.554), (.372, -.549)]
    Z6, Z12 = ((.2303, .2304, .2307, .2311, .2318, .2329, .2345, .2364, .2388, .2417, .2451, .2491, .2538), (.2319, .2319, .2323, .2327, .2334, .2345, .2359, .2379, .2402, .2431, .2464, .2503, .2549)) if old else ((.2326, .2328, .2333, .2342, .2355, .2373, .2393, .2417, .2443, .2473, .2505, .2541, .2581), (.2336, .2338, .2343, .2351, .2364, .2380, .2399, .2421, .2447, .2475, .2505, .2539, .2578))
    ry = lambda x: ip(abs(x), RY) - YS; up_ = lambda x: ip(abs(x), [(.275, 0), (.302, .0052), (.356, .0052)]) if old else 0
    yl = (lambda x: ip(abs(x), [(0, -.625), (.04, -.6235), (.08, -.621), (.12, -.618), (.16, -.616), (.20, -.6145), (.28, -.6145), (.32, -.617), (.356, -.622)])) if old else (lambda x: yf) if YEAR < 2001 else (lambda x: ry(x) + .012)
    zb = lambda y: ip(y, [(yf, zf), (-.500, zf * .4 + .2368 * .6), (-.441, .2368)])
    def tip(x):                                             # the two rows in front of the flat part
        a = abs(x); r = ry(x); q = yl(x)
        if YEAR > 2000: return [(x, r - .018, .2104), (x, r - .004, .2122)]
        if a < .2401: k = X_.index(round(a, 3)); return [(x, r - .012, Z12[k] + .0005), (x, r + (.001 if old else .0035), 2 * Z6[k] - Z12[k] + .0035)]
        if a < .2521: return [(x, r + (.0015 if old else .0030), Z6[-1] + .0040 + (0 if old else .0015)), (x, r + (.005 if old else .0065), Z6[-1] + .0005)]
        if a < .2621: return [(x, r + .004, Z6[-1] - .0015), (x, r + .007, Z6[-1] - .0060)]
        if a < .2751: return [(x, r + .005, zf + .0060), (x, r + .008, zf + .0030)]
        d = .002 if old else .004; return [(x, q - 2 * d, zf + e(x) + up_(x)), (x, q - d, zf + e(x) + up_(x))]
    S = Surf([tip(x) + [(x, yl(x), zb(yl(x)) + e(x) + up_(x)), *([(x, -.591, zf + e(x)), (x, -.555, zf + e(x))] if old else []), (x, -.500, zb(-.500) + e(x)), (x, -.441, .2368 + e(x))] for x in xs], xs, rv=[0, .004, .006, .012, .012, .02, 0] if old else [0, .004, .008, .02, 0], ru=.004, up=(0, 0, -1)); at = S.at; e1 = S.us[-1]; v1 = S.vs[-1]
    fb = [at(x, -.455) for x in (.216, 0, -.296)]; tb = [at(x, (yf if YEAR < 2001 else yl(x) - .005) + .012) for x in tx]
    H = [F(k, .0048) for k in fb + tb]; f = [bead(at(x, yl(x) + .007), at(x, -.470), .005, .0014) for x in (-.285, -.17, -.06, .06, .17, .285)] + [bead(at(-.335, y), at(.335, y), .005, .0014) for y in (-.500, -.540)] + [F(at(x, yl(x) + .023), .016, .013, .006, .003) for x in (-.215, 0, .215)] + [F(at(-.245, -.478), .052, .020, .006, .0016)]
    o = panel(S, None, H, f, .0020, PL, PL, .05)
    return [o] + [bolt(S.p(k) + S.n(k) * (.0024 if YEAR < 1999 else 0), S.n(k), .006, .010, 'zinc_yellow') for k in tb]      # 1990-97 the heads lie under the bumper's tabs
def air_guide_na():
    """NA01-50-A20B, after two dealers' photos of the loose piece and the view into the mouth of two 1996 cars: on the floor stand four uprights, two broad ones and two thin short ones, they carry a bar that
    runs level in the middle and drops to both sides; side walls with an ear under each side member."""
    PM = [(0, -.622, .398), (.120, -.619, .398), (.186, -.614, .398), (.206, -.604, .380), (.236, -.5710, .3498), (.298, -.5710, .2880), (.318, -.5775, .2855), (.3760, -.5775, .2855)]; full = [(-a, b, c) for a, b, c in PM[:0:-1]] + PM
    B = Surf(W_([[(x, y + .0205, z), (x, y, z), (x, y, z + (.0145 if abs(x) < .31 else .0042))] for x, y, z in full]), rv=[0, .0025, 0], ru=.010, up=(0, 1, 1)); e1 = B.us[-1]; hole = lambda s: B.at(s * .3655, -.568 - YS, None)
    o = [panel(B, None, [F(hole(s), .0062, .0038, .0037) for s in (1, -1)] + [F(B.at(s * .075, -.611 - YS, None), .0060, .0038, .0037) for s in (1, -1)], [], .0022, PL, PL, .03)]
    X, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    def post(x, a, b, top, wf, wt, t):      # a: front and rear edge of the foot, b: of the head
        (f0, r0), (f1, r1) = a, b; z0, z1 = .2412, top; L = math.hypot(f1 - f0, z1 - z0); rm = .55 * r1 + .45 * r0 - .006
        o.append(plate([(f0 - YS, z0), (r0 - YS, z0), (rm - YS, z0 + .55 * (z1 - z0)), (r1 - YS, z1), (f1 - YS, z1)], t, (x, 0, 0), Y_, Z_, material=PL, bevel=.0005))
        o.append(plate([(-wf, 0), (wf, 0), (wt, L), (-wt, L)], .0024, (x, f0 - YS, z0), X, (0, (f1 - f0) / L, (z1 - z0) / L), material=PL, bevel=.0005))
    for s in (1, -1):
        post(s * .128, (-.5970, -.5560), (-.6170, -.5985), .3990, .0075, .0055, .0034); post(s * .272, (-.5900, -.5660), (-.5765, -.5600), .3135, .0045, .0035, .0030)
        o.append(plate([(y - YS, z) for y, z in ((-.5960, .2505), (-.5960, .2850), (-.5640, .2850), (-.5560, .345), (-.5480, .4322), (-.5120, .4322), (-.5060, .372), (-.4420, .300), (-.4420, .2505))], .0022, (s * .3572, 0, 0), Y_, Z_, material=PL, bevel=.0005))
        o.append(plate(round_poly([(.3562, -.5480 - YS), (.3900, -.5440 - YS), (.3900, -.5160 - YS), (.3562, -.5120 - YS)], [0, .006, .006, 0]), .0022, (0, 0, .4333), (s, 0, 0), Y_, [(.3750, -.530 - YS, .0036)], PL, .0004))
        o.append(box((s * .1165, -.5590 - YS, .2468), (.030, .026, .0112), PL, .0016))      # hollow foot over the nut of the bumper's tab
        o += [plate([(.3575, .2850), (.3575, .4300), (.3700, .4300)], .0020, (0, y - YS, 0), (s, 0, 0), Z_, material=PL, bevel=.0004) for y in (-.5440, -.5160)]      # stiffening gussets under the ear
        o += [bolt((s * .3655, -.568 - YS, .2833), (0, 0, -1), .006, .014, 'zinc_yellow'), bolt((s * .3750, -.530 - YS, .4322), (0, 0, -1), .006, .012, 'zinc_yellow')]
    o += [plate([(.2930, .2510), (.3575, .2510), (.3575, .3000), (.3190, .2990), (.3190, .2885), (.2930, .2885)], .0020, (0, -.4478 - YS, 0), (s, 0, 0), (0, 0, 1), material=PL, bevel=.0004) for s in (1, -1)]      # the side walls are turned in at the rear, in front of the radiator's feet: estimated, closes the view to the road
    L = Surf(W_([[(x, -.4290, .2376 + e), (x, -.4232, .2390 + e), (x, -.4130, .2640 if abs(x) < .33 else .2535)] for x, e in ((-.3555, .0095), (-.3450, .0095), (-.3350, 0), (-.3180, 0), (.3180, 0), (.3350, 0), (.3450, .0095), (.3555, .0095))]), rv=[0, .004, 0], ru=.003, up=(0, 0, 1)); o.append(panel(L, None, [], [], .0020, PL, PL, .04))      # rear edge, turned up
    return o
def air_guide_nb():
    """NC10-50-A21A. No photo of the loose piece: the places of the four uprights are read from three photos (2004 brochure, two 1999 cars), the shape is taken over from the earlier one and is an estimate. The side walls are in `body` (bd_air_guide)."""
    X, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1); old = YEAR < 2001; f0, r0, za, zb_ = (-.6000, -.5580, .2398, .2398) if old else (-.5780, -.5380, .2182, .2232); f1, r1, z1 = -.6045, -.5860, .4226
    B = Surf(W_([[(x, -.5840, .4247), (x, -.6060, .4247), (x, -.6060, .4150)] for x in (-.300, 0, .300)]), rv=[0, .0025, 0], up=(0, -1, 1)); hole = lambda s: B.at(s * .060, -.5990 - YS, None)
    o = [panel(B, None, [F(hole(s), .0040) for s in (1, -1)], [], .0022, PL, PL, .04)] + [bolt((s * .060, -.5990 - YS, .4225), (0, 0, -1), .006, .010, 'zinc_yellow') for s in (1, -1)]
    for s in (1, -1):
        for x in (.136, .271):
            L = math.hypot(f1 - f0, z1 - za); zm = .55 * z1 + .45 * za; rm = .55 * r1 + .45 * r0 - .005
            o.append(plate([(f0 - YS, za), (r0 - YS, zb_), (rm - YS, zm), (r1 - YS, z1), (f1 - YS, z1)], .0034, (s * x, 0, 0), Y_, Z_, material=PL, bevel=.0005))
            o.append(plate([(-.0070, 0), (.0070, 0), (.0055, L), (-.0055, L)], .0024, (s * x, f0 - YS, za), X, (0, (f1 - f0) / L, (z1 - za) / L), material=PL, bevel=.0005))
    return o
def air_guide_lip():      # rear edge of the floor, turned up in front of the condenser's pipe: estimated, it closes the view down to the road
    z0 = .2445 if YEAR < 2001 else .2440; L = Surf(W_([[(x, -.4520, z0), (x, -.4432, z0 + .0012), (x, -.4400, .2665 if 'CAR_TURBO' in os.environ else .2785)] for x in (-.335, 0, .335)]), rv=[0, .004, 0], up=(0, -1, 1)); o = [panel(L, None, [], [], .0020, PL, PL, .04)]
    # low side walls on the floor, before and behind the bumper's own guide, and turned-in corners at the rear: estimated, they close the view past the floor to the road
    zb = lambda y: .2400 if YEAR < 2001 else .2355 if y > -.455 else .2165 + (.0160 * min(max((y + .575) / .060, 0), 1)); Y_, Z_ = (0, 1, 0), (0, 0, 1); tu = 'CAR_TURBO' in os.environ
    for s in (1, -1):
        for q in ([(-.5880, zb(-.5880)), (-.5265, zb(-.5265)), (-.5265, .2895), (-.5880, .2895)], [(-.5195, zb(-.5195)), (-.4475, zb(-.4475)), (-.4475, .2590 if tu else .2945), (-.4900, .2590 if tu else .3000), (-.5195, .2895)]):
            o.append(plate([(y - YS, z) for y, z in q], .0022, (s * .3572, 0, 0), Y_, Z_, material=PL, bevel=.0005))
        o.append(plate([(.2900, zb(-.4478)), (.3575, zb(-.4478)), (.3575, .2945), (.3195, .2945), (.3195, .2865), (.2900, .2865)] if tu and s > 0 else [(.3195, zb(-.4478)), (.3575, zb(-.4478)), (.3575, .2590 if tu else .2945), (.3195, .2590 if tu else .2945)], .0020, (0, -.4478 - YS, 0), (s, 0, 0), Z_, material=PL, bevel=.0004))
    return o
part('sh_under_cover', *under_cover()); part('sh_air_plate', *(air_plate() + air_guide_na() if YEAR < 1999 else air_plate(-.622, .2390, (.30, 0, -.30)) + air_guide_nb() + air_guide_lip() if YEAR < 2001 else air_plate(-.598, .2170, (.30, 0, -.30)) + air_guide_lip() + ([] if 'CAR_TURBO' in os.environ else air_guide_nb())))

def liner(s):
    prof = [(.600, .366), (.612, .372), (.690, .3735), (.772, .3700), (.780, .362)]; TT = np.linspace(-13, 176, 32); mx = lambda y, z: min(1., (skin_x(y, min(.5, max(.28, z))) - .035 - ip(y, [(-.30, .024), (-.15, 0)])) / .780); u = lambda a: math.radians(a) * .37
    rf = lambda x, r, a: r - (.013 * min(1, max(0, (a - 130) / 14)) if x > .65 else 0)          # behind the edge of the bumper cover
    S = Surf([[(x if x < .65 else .60 + (x - .60) * max(.25, (mx(rf(x, r, a) * math.cos(math.radians(a)) - YS, WHEEL_Z + rf(x, r, a) * math.sin(math.radians(a))) * .780 - .60) / .180), rf(x, r, a) * math.cos(math.radians(a)) - YS, WHEEL_Z + rf(x, r, a) * math.sin(math.radians(a))) for x, r in prof] for a in TT], [u(a) for a in TT], rv=.006, ru=0, up=(0, 0, -1)); e = S.vs[-1]; c = e / 2
    f = [bead((u(a), .040), (u(b), .040), .016, .004) for a, b in ((5, 55), (65, 115), (125, 175))[:2 if s > 0 else 3]] + [bead((u(a), e - .050), (u(b), e - .050), .016, .004) for a, b in ((5, 85), (95, 175))] + [bead((u(a), .06), (u(a), e - .07), .014, .003) for a in ((20, 45) if s > 0 else (20, 45, 135, 160))] + ([F((u(138), .036), .095, .036, .025, .018, .014)] if s > 0 else []); pts = [(-7, c), (12, e - .02), (50, e - .02), (90, e - .02), (130, e - .02), (160, e - .02), (172, c), (70, .02), (110, .02)]
    o = [panel(S, None, [F((u(a), v), .0035) for a, v in pts], f, .0022, PL, PL)] + [lathe([(-.012, 0), (-.012, .0025), (0, .003), (0, .009), (.0015, .0088), (.003, .006), (.0032, 0)], S.p((u(a), v)), S.n((u(a), v)), 16, PL) for a, v in pts]
    if s > 0 and YEAR > 1998: cut(o[0], box((.5980, -.1210 - YS, .6250), (.030, .060, .050), PL, 0))      # notch where the air box's duct comes down
    return o
pair('sh_liner_f', liner)
def splash_rear(s):
    S = Surf([[(.52, y, z), (.60, y - .004, z), (.69, y - .002, z), (.735, y + .012, z)] for y, z in ((1.902, .47), (1.879, .36), (1.875, .25), (1.888, .185), (1.905, .165))], rv=.02, ru=.03, up=(0, 1, 0)); m = S.vs[-1]; e = S.us[-1]
    return [panel(S, round_poly([(0, .06), (.05, .02), (e, 0), (e, m), (.02, m)], [.02, .02, .01, .02, .02]), [F((e * .5, m * .5), .010)], [bead((.05, m * .45), (e - .05, m * .45), .02, .004)], .0020, PL, PL, .04)] + [bolt(S.p(q), S.n(q), .006, .014) for q in ((.03, m * .75), (e - .02, m * .25), (e - .02, m * .8))]
pair('sh_splash_shield_r', splash_rear)
S = Surf([[(-.341, y, .505), (-.343, y, .470), (-.345, y, .430), (-.350, y, .340), (-.329, y, .268), (-.324, y, .266)] for y in (.13, .20, .30)], rv=.012, up=(1, 0, 0)); m = S.vs[-1]
part('sh_splash_engine', panel(S, [(.042, .01), (.13, .01), (.17, m * .35), (.17, m * .85), (.12, m), (.075, m), (.042, m * .7)], [F((.102, m * .55), .012)], [bead((.070, m * .25), (.070, m * .75), .018, .004), bead((.13, m * .40), (.13, m * .75), .018, .004)], .0022, PL, PL, .04), *[lathe([(-.012, 0), (-.012, .003), (0, .003), (0, .009), (.003, .006), (.003, 0)], (-.341, y, .492), (1, 0, 0), 16, PL) for y in (.185, .245)])



RB_K, RB_J, RB_B = (.183, 2.448), (.190, 2.072), (.250, 1.637)          # bolts of the rear brace: the subframe's tabs beside the lower arms' inner bolts (rear, front; tabs' undersides z .179) and the cross member at the floor's end (cars on a lift, 1996)
def member(P, w0=.0195, r=.0125, flat=.0025, ends=(1, 1), n=20):          # round tube with its ends pressed flat, like the brace's five pieces
    P = [V(p) for p in P]; Q = []
    for a, b in zip(P, P[1:]): Q += [a.lerp(b, k / max(1, int((b - a).length / .006))) for k in range(max(1, int((b - a).length / .006)))]
    Q.append(P[-1]); L = [0]
    for a, b in zip(Q, Q[1:]): L.append(L[-1] + (b - a).length)
    ds = sorted(set([0, .002, .005, .009, .014] + [L[-1] - e for e in (0, .002, .005, .009, .014)] + [x for x in L if .018 < x < L[-1] - .018])); f = lambda t: V([float(np.interp(t, L, [q[i] for q in Q])) for i in range(3)]); S_ = []
    for t in ds:
        d = (f(min(t + .004, L[-1])) - f(max(t - .004, 0))).normalized(); u = V((d.y, -d.x, 0)).normalized(); v = u.cross(d).normalized(); e = min(t if ends[0] else 9, L[-1] - t if ends[1] else 9); k = ss(.034, .070, e); w = w0 + (r - w0) * k; h = flat + (r - flat) * k; p = 2 + 3 * (1 - k)
        if e < w0: w = max(.0045, math.sqrt(max(0, w0 ** 2 - (w0 - e) ** 2)))
        S_.append([f(t) + u * w * math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)) + v * h * math.copysign(abs(math.sin(a)) ** (2 / p), math.sin(a)) for a in [2 * math.pi * i / n for i in range(n)]])
    return loft(S_, 'black_paint')
def rear_brace():                                          # 1994-97 (1996 car on a lift from the front and from behind, factory picture of the 1995 running gear): cross tube behind the differential, on each side a tube forward to the front of the subframe and an arm on to the floor's end
    y_ = lambda q: q[1] - YS; e = .0195; o = []; X0 = RB_K[0] + e
    o.append(member([(-X0, y_(RB_K), .1715), (-X0 + .045, y_(RB_K), .1715), (-X0 + .085, y_(RB_K), .1580), (X0 - .085, y_(RB_K), .1580), (X0 - .045, y_(RB_K), .1715), (X0, y_(RB_K), .1715)], r=.0110))
    for s in (1, -1):
        on = lambda a, b, t, z: (s * (a[0] + (b[0] - a[0]) * t), y_(a) + (b[1] - a[1]) * t, z); t1, t2 = e / (RB_K[1] - RB_J[1]), e / (RB_J[1] - RB_B[1])
        o.append(member([on(RB_K, RB_J, -t1, .1765), on(RB_K, RB_J, .12, .1765), on(RB_K, RB_J, .22, .1680), on(RB_K, RB_J, .78, .1680), on(RB_K, RB_J, .88, .1765), on(RB_K, RB_J, 1 + t1, .1765)]))
        o.append(member([on(RB_J, RB_B, -t2, .1715), on(RB_J, RB_B, .09, .1715), on(RB_J, RB_B, .20, .1600), on(RB_J, RB_B, .58, .1400), on(RB_J, RB_B, .908, .1400), on(RB_J, RB_B, .960, .1604), on(RB_J, RB_B, 1 + t2, .1604)]))
        o += [bolt((s * q[0], y_(q), z), (0, 0, -1), .012, .024) for q, z in ((RB_K, .1690), (RB_J, .1642 if YEAR == 2004 and os.environ.get('CAR_TURBO') else .1690), (RB_B, .1579))]
    if YEAR == 2004 and os.environ.get('CAR_TURBO'):        # Mazdaspeed: a flat pressed bar with two small holes ties the front bolts together below the final drive's nose and the pipe (msm04r_210); how far it bows down is an estimate
        ys = y_(RB_J); S = Surf([[(x, ys - w, z + .0070), (x, ys - w + .0015, z), (x, ys + w - .0015, z), (x, ys + w, z + .0070)] for x, z, w in ((-.2130, .1667, .0190), (-.1680, .1667, .0190), (-.1400, .1500, .0170), (.1400, .1500, .0170), (.1680, .1667, .0190), (.2130, .1667, .0190))], [-.2130, -.1680, -.1400, .1400, .1680, .2130], rv=[0, .003, .003, 0], ru=.012, up=(0, 0, -1))
        o.append(panel(S, None, [F(S.at(s * .190, ys), .0066) for s in (1, -1)] + [F(S.at(x, ys), .0040) for x in (-.060, .060)], [], .0025, 'black_paint', 'black_paint', .03))
    return o
def rear_bar():                                            # 1992-93: one flat bar between the rear tabs, bowed to the rear behind the differential (1992 car on a lift); its section is an estimate
    e = .0195; X0 = RB_K[0] + e; o = []; rg = []; xs = sorted(set([-X0, -X0 + .003, -X0 + .008, X0 - .008, X0 - .003, X0] + [-X0 + .014 + (2 * X0 - .028) * k / 48 for k in range(49)]))
    for x in xs:
        d = X0 - abs(x); w = .0160 if d >= .016 else max(.004, math.sqrt(.0160 ** 2 - (.0160 - d) ** 2)); y = RB_K[1] - YS + .018 * ss(.030, .085, d); rg.append([(x, y + a, .1765 + b) for a, b in ((-w, -.0018), (-w + .001, -.0025), (w - .001, -.0025), (w, -.0018), (w, .0018), (w - .001, .0025), (-w + .001, .0025), (-w, .0018))])
    return [loft(rg, 'black_paint')] + [bolt((s * RB_K[0], RB_K[1] - YS, .1740), (0, 0, -1), .012, .022) for s in (1, -1)]
def brace_tabs():                                          # angles on the inner side of the rear subframe's legs, beside the lower arms' inner bolts
    o = []
    for q in (RB_K, RB_J)[:2 if YEAR > 1993 else 1]:
        for s in (1, -1): a = .2218 - q[0]; pl = [(.0195 * math.cos(math.radians(t)), .0195 * math.sin(math.radians(t))) for t in range(90, 271, 12)] + [(a, -.0195), (a, .0195)]; o += [plate([(s * x, y) for x, y in pl][::s], .0040, (s * q[0], q[1] - YS, .1810), (1, 0, 0), (0, 1, 0), [(0, 0, .0064)], 'black_paint'), box((s * .2201, q[1] - YS, .1985), (.0034, .0390, .0335), 'black_paint', .001), nut(V((s * q[0], q[1] - YS, .1830)), V((0, 0, 1)), .012, 'black_paint')]
    return o
if YEAR > 1991: part('sh_brace_tabs', *brace_tabs())
if YEAR > 1993: part('sh_brace_rear', *rear_brace())
elif YEAR > 1991: part('sh_brace_rear_bar', *rear_bar())
def top_drain(s):                                           # drain of the folding top's rain rail, out through the sill's end
    P = smooth_path([(.600, 1.874, .640), (.600, 1.871, .590), (.598, 1.862, .48), (.594, 1.838, .34), (.592, 1.818, .195)], 6); return [tube(P, .0085, RU, 14, wall=.0018), lathe([(0, .0085), (0, .019), (.004, .021), (.010, .020), (.012, .0095)], (.600, 1.8745, .634), (0, 0, 1), 24, RU), lathe([(0, .0088), (0, .012), (.012, .0125), (.030, .008), (.032, .003), (.030, .002), (.012, .006), (0, .006)], (.592, 1.818, .197), (0, -.1, -1), 20, RU)]
pair('sh_top_drain', top_drain)
def rear_corner(s):                                         # closing panel between sill, bulkhead and rear wheel housing
    S = Surf([[(.450, y, z), (.52, y, z), (.640, y, z), (.668, y + .004, z + .004)] for y, z in ((1.652, .203), (1.720, .192), (1.800, .178), (1.846, .195), (1.874, .30), (1.868, .44), (1.856, .555))], rv=.02, ru=.02, up=(0, 1, -.5)); X = lambda a: a - .450; k = lambda z: S.at(.55, None, z)[0]; hz = S.at(.592, 1.818)
    return [panel(S, None, [F(hz, .0125), F((k(.40), X(.55)), .011)], [bead((k(.27), X(x)), (k(.50), X(x)), .024, .005) for x in (.50, .60)], .0012, US, US), plug_at(S, (k(.40), X(.55)), .011)]
pair('sh_sill_end', rear_corner)
if YEAR >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shell_nb.py')).read(), 'shell_nb.py', 'exec'))      # second generation: new front end, tail, boot floor, braces
for o in PARTS.values(): o.data.transform(Matrix.Translation((0, YS, 0)))
export('shell')
