"""Glass, soft top, seals, mirrors, visors, tow hooks, licence plate of the 1996-97 car. Ids start with gl_.
First part: pure geometry (numpy only), so that pivots in the records can be computed from the same numbers. Second part: the pieces."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hard import *
import skin
A = np.array
def unit(v): v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-12 else v
def pchip(xk, yk, x):
    """Monotone cubic through (xk, yk[k, dim]) at the numbers x."""
    xk = np.asarray(xk, float); yk = np.asarray(yk, float); yk = yk[:, None] if yk.ndim == 1 else yk; x = np.clip(np.atleast_1d(np.asarray(x, float)), xk[0], xk[-1]); h = np.diff(xk)[:, None]; d = np.diff(yk, axis=0) / h
    m = np.zeros_like(yk); m[0], m[-1] = d[0], d[-1]
    if len(xk) > 2:
        w1 = 2 * h[1:] + h[:-1]; w2 = h[1:] + 2 * h[:-1]; ok = d[:-1] * d[1:] > 0
        with np.errstate(all='ignore'): m[1:-1] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, d[:-1], 1) + w2 / np.where(ok, d[1:], 1)), 0)
    i = np.clip(np.searchsorted(xk, x, 'right') - 1, 0, len(xk) - 2); H = h[i]; t = ((x - xk[i])[:, None]) / H
    return (2*t**3 - 3*t**2 + 1) * yk[i] + (t**3 - 2*t**2 + t) * H * m[i] + (-2*t**3 + 3*t**2) * yk[i+1] + (t**3 - t**2) * H * m[i+1]
def rot(p, axis, at, deg):
    a = unit(axis); p = np.asarray(p, float) - at; r = math.radians(deg); return A(at) + p * math.cos(r) + np.cross(a, p) * math.sin(r) + a * a.dot(p) * (1 - math.cos(r))

# ---- lines of the outer skin, smoothed, to which everything here is fitted
def smooth(c, n=9): c = np.asarray(c, float); k = n // 2; q = np.concatenate([np.repeat(c[:1], k, 0), c, np.repeat(c[-1:], k, 0)]); return np.stack([np.convolve(q[:, i], np.ones(n) / n, 'valid') for i in range(3)], 1)
S_WS, S_HDR, S_APO, S_BELT, S_DECK, S_DF, S_DR = [smooth(skin.CURVES[k]) for k in ('ws', 'hdr', 'apo', 'belt', 'deck_e', 'door_f', 'door_r')]
def lsq(x, y, *f): M = np.stack([g(x) for g in f], 1); return np.linalg.lstsq(M, y, rcond=None)[0]
_o = np.ones_like; _m = S_WS[:, 2] < 1.09; WSX, WSY = lsq(S_WS[_m, 2], S_WS[_m, 0], _o, lambda z: z), lsq(S_WS[_m, 2], S_WS[_m, 1], _o, lambda z: z)      # side edge of the screen: x and y as straight lines over z
_m = S_HDR[:, 0] < .56; HDY = lsq(S_HDR[_m, 0], S_HDR[_m, 1], _o, lambda x: (abs(x) / .59) ** 2.2); _m = S_HDR[:, 0] < .50; HDZ = lsq(S_HDR[_m, 0], S_HDR[_m, 2], _o, lambda x: x * x)      # rear edge of the painted header
APZ = np.polyfit(S_APO[:, 1], S_APO[:, 2], 4); APX = np.polyfit(S_APO[:, 1], S_APO[:, 0], 3)
def belt_z(y): return float(np.interp(y, S_BELT[:, 1], S_BELT[:, 2]))
def belt_x(y): return float(np.interp(y, S_BELT[:, 1], S_BELT[:, 0]))

# ---- side glass: every point of it, of the quarter glass and of the rails lies on one cylinder, so the glass can go down along its own curve
G_R = 1.2
def GX(y, z, off=0.):
    """x of the outer face of the left side glass at height z; off = further out along the curve's radius."""
    d = A((1., 0, 0)); w = A((0, y, z)) - G_Q; dp = d - G_AX * d.dot(G_AX); wp = w - G_AX * w.dot(G_AX); a = dp.dot(dp); b = 2 * dp.dot(wp); c = wp.dot(wp) - (G_R + off) ** 2
    return float((-b + math.sqrt(b * b - 4 * a * c)) / (2 * a))
_T = [(.86, float(np.polyval(APZ, .86)) - .01, float(np.polyval(APX, .86)) - .008), (1.18, 1.108, float(np.polyval(APX, 1.18)) - .008), (1.15, .800, belt_x(1.15) - .012), (1.70, .812, belt_x(1.70) - .012), (1.68, 1.112, .580)]
_p = A((.141, -.4407, .4888))                       # tilt of the axis in plan, its x and its height: least squares on the A post and the belt
def _set(p):
    global G_AX, G_Q
    G_AX, G_Q = unit((p[0], 1, -.25)), A((p[1], 1.4, p[2]))
def _err(p): _set(p); return A([GX(y, z) - x for y, z, x in _T])
for _ in range(8):
    e0 = _err(_p); J = np.stack([(_err(_p + d) - e0) / 1e-4 for d in np.eye(3) * 1e-4], 1); _p = _p - np.linalg.lstsq(J, e0, rcond=None)[0]
_set(_p)
_g = [(y, z) for y in (.80, .95, 1.10, 1.25, 1.45, 1.60, 1.73) for z in (.81, .86, .93, 1.0, 1.06, 1.11) if z < np.polyval(APZ, min(y, 1.19)) - .005]; _gx = A([GX(y, z) + .008 * np.clip((1.75 - y) / .6, 0, 1) * np.clip((1 - z) / .2, 0, 1) for y, z in _g])      # a little further out at the front of the belt, where the slot of the door shell is
G_R = 1.45; _p = A((.118, -.854, .392))              # the shut glass stays where it was; the flatter curve keeps the lowered glass away from the door's inner sheet
def _err(p): _set(p); return A([GX(y, z) for y, z in _g]) - _gx
for _ in range(8):
    e0 = _err(_p); J = np.stack([(_err(_p + d) - e0) / 1e-4 for d in np.eye(3) * 1e-4], 1); _p = _p - np.linalg.lstsq(J, e0, rcond=None)[0]
_set(_p)
def GP(y, z, off=0.): return A((GX(y, z, off), y, z))
def GN(y, z): w = GP(y, z) - G_Q; return unit(w - G_AX * w.dot(G_AX))
G_DROP = 15.4 * 1.2 / G_R                                       # degrees about G_AX from shut to fully down
BELT_Z = .800                                       # top of the door's outer panel (Mazda's side elevation)
def drop(p, k): return rot(p, G_AX, G_Q, G_DROP * k)

# ---- windscreen, outer face: u -1..1 across, v 0..1 up
WS_C0, WS_C1 = [A((WSX[0] + WSX[1] * z - .012, WSY[0] + WSY[1] * z, z)) for z in (.828, 1.143)]      # glass corners below and above
def WS(u, v, off=0.):
    a = abs(u); b = A((WS_C0[0] * u, WS_BASE[1] + (WS_C0[1] - WS_BASE[1]) * a ** 2.2, WS_BASE[2] + (WS_C0[2] - WS_BASE[2]) * a * a)); t = A((WS_C1[0] * u, WS_TOP[1] + (WS_C1[1] - WS_TOP[1]) * a ** 2.2, WS_TOP[2] + (WS_C1[2] - WS_TOP[2]) * a * a)); p = b + (t - b) * v
    if off is None: return p
    return p + A((0, -.46, .888)) * (.012 * math.sin(math.pi * min(1, max(0, v))) + off)
def WSN(u, v): e = 1e-3; n = unit(np.cross(WS(u + e, v) - WS(u - e, v), WS(u, v + e) - WS(u, v - e))); return n if n[2] > 0 else -n

# ---- soft top. t: 0 = centre line, 1 = lower edge. Stations p from the header (0) to the rear bow's seam (1)
TK = [0, .20, .40, .55, .68, .78, .90, 1]; SEAM_T = .55
def edge(y, z, o=.013): return tuple(GP(y, z, o))
def _st(yc, ye, zc, k, tail):
    f = lambda x: (x, yc + (ye - yc) * (x / .59) ** 2.2, zc - k * x * x); return [f(0.), f(.17), f(.34), f(.47)] + tail
HY0, HY1 = HDY[0] + .009, HDY[0] + HDY[1] + .009; HZ0, HZK = HDZ[0] + .002, -HDZ[1]        # front edge of the fabric: centre, side
PK = [0, .30, .50, .62, .80, 1]
STN = [_st(HY0, HY1, HZ0, HZK, [(.545, HY1 - .004, HZ0 - HZK * .297 - .010), edge(HY1, 1.132, .015), edge(HY1, 1.119, .016), edge(HY1, 1.103)]),
       _st(1.470, 1.478, 1.2215, .165, [(.548, 1.477, 1.164), edge(1.478, 1.142, .016), edge(1.478, 1.124, .017), edge(1.478, 1.104)]),
       _st(1.620, 1.640, 1.2215, .165, [(.553, 1.640, 1.162), edge(1.650, 1.138, .017), edge(1.655, 1.120, .018), edge(1.660, 1.102)]),
       _st(1.720, 1.720, 1.2185, .165, [(.560, 1.722, 1.156), edge(1.722, 1.130, .017), edge(1.722, 1.102, .018), edge(1.722, 1.066)]),
       _st(1.805, 1.798, 1.208, .170, [(.575, 1.795, 1.143), edge(1.788, 1.098, .020), edge(1.772, .970, .020), edge(1.752, belt_z(1.73) + .010, .016)]),
       _st(1.885, 1.872, 1.190, .155, [(.566, 1.867, 1.112), edge(1.852, 1.030, .012), edge(1.826, .930, .010), edge(1.806, float(np.interp(1.806, S_DECK[::-1][:, 1][::-1], S_DECK[::-1][:, 2][::-1])) + .004, .014)])]
_STN = [A(s) for s in STN]
_N = 480; _g = np.linspace(0, 1, _N + 1); _s = A([pchip(TK, s, _g) for s in _STN]); _TOP = np.stack([pchip(PK, _s[:, j], _g) for j in range(_N + 1)], 1)
def _look(T, p, a):
    x, y = min(max(p, 0), 1) * _N, min(max(a, 0), 1) * _N; i, j = min(int(x), _N - 1), min(int(y), _N - 1); f, g = x - i, y - j
    return (T[i, j] * (1 - g) + T[i, j + 1] * g) * (1 - f) + (T[i + 1, j] * (1 - g) + T[i + 1, j + 1] * g) * f
def top_pt(p, t):
    """Outer face of the fabric, left half (t<0: right half)."""
    a = abs(t); q = _look(_TOP, p, a)
    r = lambda c, w: math.exp(-((p - c) / w) ** 2)
    fade = 1 if a < .75 else max(0, 1 - (a - .75) / .2)
    q[2] += fade * (.0018 * r(.30, .010) + .0022 * r(.62, .012) - .0022 * r(.15, .08) - .0020 * r(.46, .07) - .0025 * r(.80, .08))                    # bows press up, the cloth hangs a little between
    if a > .55: q[0] += .0022 * math.sin(p * 46 + a * 9) * math.exp(-((p - .55) / .16) ** 2) * math.sin(math.pi * min(1, (a - .55) / .42)) + .0016 * math.sin(p * 60 - a * 14) * math.exp(-((p - .05) / .08) ** 2) * math.sin(math.pi * min(1, (a - .55) / .42))
    if t < 0: q[0] = -q[0]
    return q
_dx = S_DECK[S_DECK[:, 1] > 2.03][::-1]; _dy = S_DECK[S_DECK[:, 1] < 2.12]
def _dk(x=None, y=None): return tuple(np.interp(x, _dx[:, 0], _dx[:, i]) if y is None else np.interp(y, _dy[:, 1], _dy[:, i]) for i in range(3))
RAIL = A([(0., S_DECK[-1][1], S_DECK[-1][2]), _dk(.205), _dk(.40), _dk(.54), _dk(.635), _dk(y=2.02), _dk(y=1.90), tuple(STN[-1][-1])])   # where the cloth meets the body
_RAIL = pchip(TK, RAIL, _g)
def rail_pt(t): x = min(abs(t), 1) * _N; j = min(int(x), _N - 1); q = _RAIL[j] * (1 - x + j) + _RAIL[j + 1] * (x - j); q[0] *= 1 if t >= 0 else -1; return q
def rear_pt(t, q):
    """Rear and quarter cloth: stretched between the rear bow and the rail on the body."""
    a = abs(t); b, r = top_pt(1, a), rail_pt(a); p = b + (r - b) * q; s = math.sin(math.pi * min(1, max(0, q))); n = unit((p[0] * .8, .55, .75))
    p = p - n * s * (.0070 - .004 * min(1, a / .5)) + n * s * .0022 * math.sin(31 * a + 3 * q) * min(1, max(0, (a - .5) / .15)) * min(1, (1 - a) / .1)
    if t < 0: p[0] = -p[0]
    return p
def rear_x(x, q):
    """Same, but by distance x from the centre line (only between the shoulders)."""
    lo, hi = 0., .8
    for _ in range(26):
        m = (lo + hi) / 2
        if rear_pt(m, q)[0] < abs(x): lo = m
        else: hi = m
    return math.copysign((lo + hi) / 2, x)

# ---- frame joints, left side, and how it folds. All axes run across the car.
P_A = A((.655, 1.748, .800)); P_B = A((.556, 1.706, 1.112)); P_C = A((.544, 1.472, 1.140)); P_H = A((.536, HY1 + .006, 1.130)); P_4 = A((.612, 1.762, 1.000))
F_PILLAR, F_REAR, F_FRONT = -92.0, 89.5, -168.0      # degrees from shut to folded: pillar on the body, rear rail on the pillar, front rail on the rear rail
F_BOW4 = 78.0
X_ = A((1., 0, 0))
def fold(p, link):
    """Where a point of 'pillar', 'rear' or 'front' lies when the top is down."""
    if link == 'front': p = rot(p, X_, P_C, F_FRONT)
    if link in ('front', 'rear'): p = rot(p, X_, P_B, F_REAR)
    return rot(p, X_, P_A, F_PILLAR)
REAR_HINGE = A((0, RAIL[0][1] - .015, RAIL[0][2] - .005)); LATCH = A((.440, HY1 + .008, 1.134))

# ---- window regulator, left door
def rail_line(z, off): """Point of the lift rail: goes down along the glass's own curve."""; y = 1.415 + .25 * (z - .76); return GP(y, z, off)
DRUM = A((.7335, .925, .575)); DRUM_N = A((-1., 0, 0));                # in front of the glass, behind the loudspeaker
DRUM_DU = unit((0, .70, -.71)); DRUM_R = .0205
_mz = np.linspace(.70, .80, 41); MIR = A((.736, 1.120, float(np.interp(-.736, -skin.half_width(_mz * 0 + 1.120, _mz), _mz)) - .002))                         # foot of the left mirror on the door
# ==== build ====
from lib import *
reset()

def tv(p): return V((float(p[0]), float(p[1]), float(p[2])))
def path(f, a, b, n): return [f(a + (b - a) * i / n) for i in range(n + 1)]
def shell(G, th, m, ref=(0, 1.6, .5), closed=False, hub=False, bands=None, name='shell'):
    """Skin through a grid of points G[i][j], given thickness th away from `ref`'s far side (outer face = G). closed: j runs round. hub: row 0 is shrunk to a point. bands: material per row."""
    P = np.array([[np.asarray(p, float) for p in r] for r in G]); R, C = P.shape[:2]; ref = A(ref)
    du = np.gradient(P, axis=0); dv = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) if closed else np.gradient(P, axis=1); N = np.cross(du, dv); L = np.linalg.norm(N, axis=2, keepdims=True); good = L[..., 0] > 1e-13
    N = np.where(L > 1e-13, N / np.maximum(L, 1e-13), 0); mean = unit(N[good].mean(axis=0)) if good.any() else A((0, 0, 1)); N[~good] = mean
    s = 1 if np.sum(N * (P - ref)) > 0 else -1; N *= s; Q = P - N * th; vs = [tuple(p) for p in P.reshape(-1, 3)] + [tuple(p) for p in Q.reshape(-1, 3)]; o = R * C; fs = []; mi = []; K = C if closed else C - 1; w = 1 if s > 0 else -1
    F = lambda *f: fs.append(f[::w])
    for i in range(R - 1):
        for j in range(K):
            k = (j + 1) % C; a, b, c, d = i * C + j, i * C + k, (i + 1) * C + k, (i + 1) * C + j; F(a, d, c, b); mi.append(i); F(o + a, o + b, o + c, o + d); mi.append(i)
    for i, flip in ((0, 1), (R - 1, -1)):
        if i == 0 and hub: fs.append(tuple(range(C))[::w]); mi.append(0); fs.append(tuple(o + j for j in range(C))[::-w]); mi.append(0); continue
        for j in range(K): k = (j + 1) % C; a, b = i * C + j, i * C + k; f = (a, b, o + b, o + a); fs.append(f[::w * flip]); mi.append(min(i, R - 2))
    if not closed:
        for j, flip in ((0, -1), (C - 1, 1)):
            for i in range(R - 1): a, b = i * C + j, (i + 1) * C + j; f = (a, b, o + b, o + a); fs.append(f[::w * flip]); mi.append(i)
    ob = new(name, vs, fs, None); names = bands or [m] * (R - 1); u = list(dict.fromkeys(names))
    for n in u: ob.data.materials.append(mat(n))
    if len(ob.data.polygons) == len(fs):
        for p, i in zip(ob.data.polygons, mi): p.material_index = u.index(names[i])
    return fix_normals(ob)
def disc(f, out, th, m, rings=10, ref=(0, 1.6, .5), bands=None, radii=None, name='disc'):
    """Sheet inside a closed 2D outline, mapped to space by f(a, b). radii: list of 0..1, last = 1."""
    c = np.mean(A(out), axis=0); radii = radii or [max(.02, i / rings) for i in range(rings + 1)]
    return shell([[f(*(c + (A(p) - c) * r)) for p in out] for r in radii], th, m, ref, True, True, bands, name)
def sweep(P, prof, up, m='rubber', closed=False, name='sweep', cap=True, scale=None):
    """Drag a closed 2D profile [(side, up)] along a path. up: vector or one per point; side = path direction x up."""
    P = [A(p) for p in P]; n = len(P); S = []
    for i in range(n):
        t = unit(P[(i + 1) % n] - P[i - 1]) if closed or 0 < i < n - 1 else unit(P[1] - P[0] if i == 0 else P[-1] - P[-2]); u = A(up[i] if hasattr(up[0], '__len__') else up); u = unit(u - t * t.dot(u)); s = np.cross(t, u); k = scale(i / max(1, n - 1)) if scale else 1
        S.append([tv(P[i] + s * a * k + u * b * k) for a, b in prof])
    return loft(S, m, name, cap, closed)
def rp(w, h, r=.002, n=3, dx=0, dy=0): return [(a + dx, b + dy) for a, b in round_poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, n)]
def circ(r, n=12, dx=0, dy=0): return [(dx + r * math.cos(TAU * k / n), dy + r * math.sin(TAU * k / n)) for k in range(n)]
def stitches(P, N, pitch=.0062, L=.0042, w=.0009, h=.0007, m='cloth_seat'):
    """A row of thread stitches lying on a surface along P with normals N."""
    P = [A(p) for p in P]; d = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]); PA, NA_ = A(P), A(N); vs, fs = [], []; at = lambda x, Z: A([np.interp(x, d, Z[:, i]) for i in range(3)])
    for k in range(int(d[-1] / pitch)):
        s = (k + .15) * pitch; a, b = at(s, PA), at(s + L, PA); n = unit(at(s, NA_)); t = unit(b - a); c = np.cross(t, n) * w / 2; o = len(vs)
        vs += [a - c - n * .0002, a + c - n * .0002, b + c - n * .0002, b - c - n * .0002, a - c * .6 + t * .0006 + n * h, a + c * .6 + t * .0006 + n * h, b + c * .6 - t * .0006 + n * h, b - c * .6 - t * .0006 + n * h]
        fs += [(o + i, o + (i + 1) % 4, o + 4 + (i + 1) % 4, o + 4 + i) for i in range(4)] + [(o + 4, o + 5, o + 6, o + 7)]
    return new('stitch', vs, fs, m)
def nrm(f, a, b, ref=(0, 1.6, .5), e=2e-3):
    p = f(a, b); n = np.cross(f(a + e, b) - f(a - e, b), f(a, b + e) - f(a, b - e)); n = unit(n); return n if n.dot(p - A(ref)) > 0 else -n
def pin(p, ax, L, r=.004, head=.007, m='zinc'):
    p, ax = A(p), unit(ax); return join([cyl(tv(p - ax * L / 2), tv(p + ax * L / 2), r, m, 12), cyl(tv(p + ax * L / 2), tv(p + ax * (L / 2 + .002)), head, m, 16, bevel=.0007), cyl(tv(p - ax * (L / 2 + .002)), tv(p - ax * L / 2), head, m, 16, bevel=.0007)])
def screw(p, ax, r=.0045, m='zinc_yellow', L=.012):
    """Cross-head screw, head up along ax."""
    p, ax = tv(p), tv(unit(ax)); a, u, w = _fr(ax); h = lathe([(0, 0), (0, r), (.0008, r), (.0024, r * .62), (.0026, 0)], p, ax, 16, m); k = [box(p + ax * .0026, (r * 1.1, .0008, .0016) if i else (.0008, r * 1.1, .0016), 'steel_dark', 0, rot=Matrix((u, w, a)).transposed()) for i in (0, 1)]
    return join([h, *k, cyl(p - ax * L, p, r * .5, m, 8)])
def _fr(a): a = V(a).normalized(); r = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0)); u = a.cross(r).normalized(); return a, u, a.cross(u).normalized()
def obox(c, size, u, v, m, bevel=.002, seg=2):
    """Box whose first side runs along u, second along v."""
    u = tv(unit(u)); v = tv(v); v = (v - u * u.dot(v)).normalized(); w = u.cross(v); return box(tv(c), size, m, bevel, seg, rot=Matrix((u, v, w)).transposed())
def mir_part(l, r=None, **k):
    """Right-hand piece as a mirrored copy of the left."""
    r = r or l[:-2] + '_r'; o = PARTS[l]; return part(r, mirror(copy(o, 'tmp_'), 'tmp_m'), **k)
def both(pid, *o, **k):
    """Left and right piece from the left one."""
    part(pid + '_l', *o, **k); t = copy(PARTS[pid + '_l'], 'tmp'); m = mirror(t, 'tmp2'); bpy.data.objects.remove(t); part(pid + '_r', m, **k)

# ==== windscreen ====
def ws_out(k, n=16):      # outline in (u, v), shrunk by k metres
    a, b = 1 - k / .56, k / .66; return round_poly([(-a, b), (a, b), (a, 1 - b), (-a, 1 - b)], [.055, .055, .10, .10], 8)
def dens(P, m):
    o = []
    for a, b in zip(P, P[1:] + P[:1]):
        k = max(1, round(math.dist(a, b) / m)); o += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return o
wo = dens(ws_out(0), .05)
f_ws = lambda a, b: WS(a, b)
glass = disc(f_ws, wo, .0048, 'glass', 10)
def inset(p, k):
    u, v = p; e = 1 - abs(u); q = [u, v]
    if v < .12: q[1] = v + k / .66 * min(1, (.12 - v) / .06)
    if v > .88: q[1] = v - k / .66 * min(1, (v - .88) / .06)
    if e < .12: q[0] = math.copysign(abs(u) - k / .56 * min(1, (.12 - e) / .06), u)
    return q
def fr_in(p, r, k=0.): a, b0, b1 = 1 - (.024 * r + k) / .56, (.052 * r + k) / .66, (.030 * r + k) / .66; return p[0] * a, b0 + p[1] * (1 - b0 - b1)      # inner edge of the black border: wide below, narrow at the sides
band = shell([[WS(*fr_in(p, r), .0002) for p in wo] for r in (0, .5, 1)], .0053, 'black_paint', (0, 1.6, .5), True)
dots = []
for row, (k0, r0) in enumerate(((.005, .0014), (.0095, .0010))):
    pts = [WS(*fr_in(p, 1, k0), .0005) for p in wo]; ds = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(pts, pts[1:] + pts[:1])])]); C_ = A(pts + pts[:1]); vs, fs = [], []
    for i in range(int(ds[-1] / .0056)):
        s = (i + .5 * row) * .0056; c = A([np.interp(s, ds, C_[:, j]) for j in range(3)]); n = A((0, -.46, .888)); u = A((1., 0, 0)); w = np.cross(n, u); o = len(vs); vs += [c + (u * math.cos(TAU * j / 6) + w * math.sin(TAU * j / 6)) * r0 - n * .0002 for j in range(6)]; fs.append(tuple(range(o, o + 6)))
    dots.append(new('dots', vs, fs, 'black_paint'))
n0 = WSN(.80, .10); ulab = unit(WS(.82, .1) - WS(.78, .1)); vlab = unit(np.cross(n0, ulab)); lab = [text(s, tv(WS(.80, .115, .0002) - vlab * .006 * i), .0048, tv(ulab), tv(vlab), .0001) for i, s in enumerate(('MAZDA', 'LAMINATED', 'AS1'))]
part('gl_windscreen', glass, band, *dots, *lab)
ed = lambda k, off, P=None: [WS(*inset(p, k), off) for p in (P or wo)]; no = [WSN(*p) for p in wo]
part('gl_windscreen_seal', sweep(ed(.010, -.0094), [(-.006, -.004), (.006, -.004), (.005, .0040), (-.005, .0040)], no, 'rubber', True), sweep(ed(.022, -.0096), [(-.003, -.0035), (.003, -.0035), (.003, .0040), (-.003, .0040)], no, 'rubber', True))
part('gl_windscreen_spacers', *[x for s in (-1, 1) for x in (obox(WS(s * .453 / WS_C0[0], -.012, -.012), (.034, .018, .014), (1, 0, 0), (0, .5, .3), 'black_plastic', .002), obox(WS(s * .453 / WS_C0[0], -.022, -.004), (.026, .006, .016), (1, 0, 0), (0, .5, .3), 'black_plastic', .0015))])
# mouldings: rubber-lipped strips that hide the gap between glass and frame
def ws_strip(a, b, n, side):
    g = {'t': lambda s: (s, 1.0), 'l': lambda s: (1.0, s), 'b': lambda s: (s, 0.0)}[side]; Q = [g(a + (b - a) * i / n) for i in range(n + 1)]; out = {'t': (0, .009), 'l': (.013, 0), 'b': (0, -.010)}[side]
    return [WS(q[0] + out[0] * .6, q[1] + out[1] * .6, .001) for q in Q], [WSN(*q) for q in Q]
pr = [(-.011, -.001), (-.010, .0012), (-.004, .0034), (.003, .0036), (.009, .0022), (.011, -.001), (.004, -.002), (.002, -.010), (-.001, -.010), (-.002, -.002)]
p, n = ws_strip(-.93, .93, 48, 't'); part('gl_ws_moulding_top', sweep(p, pr, n))
p, n = ws_strip(.04, .965, 36, 'l'); p = p[:-1] + [WS(.985, .985, .001), WS(.955, 1.003, .001)]; n = n[:-1] + [WSN(.98, .98), WSN(.95, .99)]
both('gl_ws_moulding', sweep(p, pr, n))
p, n = ws_strip(-.99, .99, 56, 'b'); part('gl_ws_moulding_bottom', sweep(p, [(-.016, -.003), (-.015, .001), (0, .0035), (.010, .003), (.014, -.003), (0, -.005)], n), *[cyl(tv(WS(u, -.004, -.006)), tv(WS(u, -.004, -.020)), .003, 'white_plastic', 10) for u in (-.9, -.6, -.3, 0, .3, .6, .9)])

# inside mirror: foot on the header, ball arm, dimming head
mb = A((0, WS_TOP[1] + .052, WS_TOP[2] - .016)); mc = A((0, WS_TOP[1] + .040, WS_TOP[2] - .108))
part('gl_inside_mirror_foot', obox(mb, (.052, .034, .012), (1, 0, 0), (0, 1, -.1), 'black_plastic', .004), tube([tv(q) for q in (mb + (0, -.002, -.004), mb + (0, -.012, -.030), mc + (0, .012, .022), mc + (0, .010, .004))], lambda t: .0085 - .003 * t, 'black_plastic', 16), cyl(tv(mc + (0, .002, 0)), tv(mc + (0, .012, .005)), .008, 'black_plastic', 16, bevel=.002), screw(mb + (.017, .004, -.0055), (0, 0, -1), .004, 'black_paint'), screw(mb + (-.017, .004, -.0055), (0, 0, -1), .004, 'black_paint'))
mir_o = lambda w, h, r: round_poly([(-w, -h * .86), (w, -h * .86), (w * .97, h), (-w * .97, h)], r, 7)
def slab(c, u, v, outs, m):      # outs: [(outline, distance along u x v)], lofted
    c, u, v = A(c), unit(u), A(v); v = unit(v - u * u.dot(v)); w = np.cross(u, v); return loft([[tv(c + u * a + v * b + w * d) for a, b in o] for o, d in outs], m)
mh = mc + A((0, .0, 0)); U_, V_ = (1, 0, 0), (0, .10, 1)      # u x v looks to the front; the glass faces the seats
part('gl_inside_mirror_case', slab(mh, U_, V_, [(mir_o(.118, .031, .018), -.012), (mir_o(.121, .034, .020), -.008), (mir_o(.120, .033, .020), .006), (mir_o(.106, .024, .018), .017), (mir_o(.080, .012, .010), .020)], 'black_plastic'), obox(mh + (0, .004, -.036), (.024, .010, .014), (1, 0, 0), (0, 1, 0), 'black_plastic', .003))
part('gl_inside_mirror_glass', slab(mh, U_, V_, [(mir_o(.114, .027, .015), -.0135), (mir_o(.1145, .0275, .015), -.0118)], 'reflector'))

# sun visors, folded up against the header
def visor(s):
    a, b = WS(.115, .955, -.030), WS(.80, .955, -.034); fw = A((0, -.118, -.030)); u = unit(b - a); w = np.cross(u, unit(fw)); L = np.linalg.norm(b - a); c = (a + b) / 2 + fw * .52; ol = round_poly([(-L / 2, -.061), (L / 2 - .015, -.061), (L / 2, .050), (L / 2 - .06, .061), (-L / 2, .061)], [.022, .03, .02, .01, .014], 6)
    sc = lambda k: [(x * (1 - k / .19), y * (1 - k / .061)) for x, y in ol]; body = slab(c, u, -fw, [(sc(.006), -.0075), (sc(.0015), -.0055), (ol, 0), (sc(.0015), .0055), (sc(.006), .0075)], 'vinyl_dash')
    rod = tube(fillet_path([tv(a + u * .02), tv(b + u * .010), tv(b + u * .030 + A((0, .012, .012)))], .012), .0038, 'steel_dark', 12); foot = lathe([(0, 0), (0, .016), (.003, .016), (.007, .011), (.010, .006), (.010, 0)], tv(b + u * .032 + A((0, .013, .017))), (0, .05, -1), 24, 'black_plastic')
    clip = [obox(a + u * .012 + A((0, .006, .006)), (.016, .014, .020), u, (0, 1, 0), 'black_plastic', .004), cyl(tv(a - u * .002), tv(a + u * .03), .0055, 'black_plastic', 14, bevel=.001)]
    ww = unit(np.cross(u, -unit(fw))); ww = ww if ww[2] < 0 else -ww; q = c + ww * .0077; lb = [obox(q + u * .05, (.105, .060, .0003), u, fw, 'label_white', 0)] + [obox(q + u * .05 + unit(fw) * (.022 - .006 * i) + ww * .0002, (.088 - .02 * (i % 3 == 2), .0014, .0002), u, fw, 'gauge_face', 0) for i in range(8)] + [obox(q + u * .05 - unit(fw) * .026 + ww * .0002, (.105, .008, .0002), u, fw, 'lens_amber', 0)]
    return [body, rod, foot, *clip, *(lb if s else [])]
part('gl_visor_l', *visor(1)); t = visor(0); part('gl_visor_r', *[(lambda m: (bpy.data.objects.remove(o), m)[1])(mirror(o, 'm')) for o in t])

# ==== seals on the windscreen frame ====
hb = [A((s * .575, HY0 + (HY1 - HY0) * abs(s) ** 2.2 - .010, HZ0 - .012 - HZK * .33 * s * s)) for s in np.linspace(-.985, .985, 50)]
bulb = [(-.011, -.007), (.010, -.007), (.012, 0), (.008, .008), (0, .0105), (-.007, .008), (-.0105, .001)]
part('gl_seal_header', sweep(hb, bulb, (0, 0, 1)))
AP = [(float(y) + .004, float(np.polyval(APZ, y)) - .004) for y in np.linspace(.768, 1.190, 8)]      # front line of the quarter window frame (y, z)
def apost(o, dy=0): return [GP(a + dy, b, o) for a, b in [(float(q[0]), float(q[1])) for q in pchip(range(len(AP)), A(AP), np.linspace(0, len(AP) - 1, 34))]]
ap_n = [GN(p[1], p[2]) for p in apost(0)]
both('gl_seal_apost', sweep([p + A((-.004, -.014, .010)) for p in apost(-.006)], [(-.010, -.008), (.006, -.009), (.011, -.002), (.009, .007), (.002, .010), (-.006, .006), (-.011, 0)], ap_n), obox(GP(HY1 + .006, 1.124, -.006) + A((-.006, -.006, .006)), (.034, .036, .022), (0, 1, .2), (1, 0, 0), 'rubber', .006))

# ==== side glass, left; the right side is its mirror image ====
def gl_side(out2, th, m, rings=10, **k): return disc(lambda y, z: GP(y, z), out2, th, m, rings, **k)
def slant(z): return 1.110 + .25 * (z - BELT_Z)              # centre line of the division bar: runs exactly the way the glass moves
dg = round_poly([(slant(.772) + .004, .772), (1.285, .772), (1.325, .732), (1.475, .732), (1.530, .774), (1.640, .780), (1.742, .845), (1.739, 1.060), (1.700, 1.1165), (1.45, 1.1185), (slant(1.112) + .004, 1.113)], [.006, .015, .010, .010, .015, .02, .03, .060, .040, .5, .008], 7)
gd = dens(dg, .02); g1 = gl_side(gd, .0034, 'glass', 12)
ln_ = GN(1.60, .86); mk = [text(s, tv(GP(1.60, .872 - .0065 * i, .0002)), .005, (0, 1, 0), tv(np.cross(ln_, (0, 1, 0)) * -1) if np.cross(ln_, (0, 1, 0))[2] < 0 else tv(np.cross(ln_, (0, 1, 0))), .0001) for i, s in enumerate(('MAZDA', 'TEMPERED', 'AS2'))]
both('gl_door_glass', g1, *mk)
def knob(y, z): p, n = GP(y, z), GN(y, z); return lathe([(-.014, 0), (-.014, .011), (-.0125, .013), (-.0092, .013), (-.0085, .017), (-.0045, .019), (-.0034, .019), (-.0034, .0), ], tv(p), tv(n), 28, 'natural_plastic'), lathe([(0, 0), (0, .012), (.0022, .011), (.0026, 0)], tv(p), tv(n), 24, 'black_plastic'), screw(p - n * .0139, -n, .0055, 'zinc_yellow')
both('gl_glass_knobs', *knob(1.300, .792), *knob(1.585, .792))
fr = [(slant(z) - .013, z) for z in (belt_z(1.10) + .020, 1.080)] + [(y + .022, z - .012) for y, z in [tuple(q) for q in pchip(range(len(AP)), A(AP), np.linspace(6.3, 1.2, 22))]] + [(.850, belt_z(.85) + .020)]
qg = dens(fr, .02); both('gl_quarter_glass', gl_side(qg, .0034, 'glass', 8))
qp = [GP(a, b, -.0017) for a, b in qg]; qn = [GN(a, b) for a, b in qg]
both('gl_quarter_seal', sweep(qp, [(-.006, -.0055), (.006, -.0055), (.007, 0), (.006, .0055), (-.006, .0055), (-.007, 0)], qn, 'rubber', True))
# frame: black painted, double-ridged as on the car
chan = [(-.011, -.012), (.011, -.012), (.0125, -.010), (.0125, .003), (.010, .0062), (.005, .0062), (.0035, .004), (-.0035, .004), (-.005, .0062), (-.010, .0062), (-.0125, .003), (-.0125, -.010)]
fa = apost(-.002, .006); fb = [GP(slant(z), z, -.002) for z in np.linspace(1.112, .470, 40)]
foot = GP(.905, .80, -.010)
both('gl_quarter_frame', sweep(fa, chan, [GN(p[1], p[2]) for p in fa], 'black_paint'), sweep(fb, [(a, max(b, -.0055)) if b > -.011 else (a, -.0065 if abs(a) < .0115 else -.0055) for a, b in chan], [GN(p[1], p[2]) for p in fb], 'black_paint'), sweep([GP(y, belt_z(y) + .014, .001) for y in np.linspace(.786, slant(.80), 20)], rp(.020, .016, .003), GN(1, .83), 'black_paint'),
     obox(GP(1.158, 1.093, -.004), (.060, .022, .014), (0, .85, .5), GN(1.15, 1.09), 'black_paint', .004), obox(GP(.900, .782, .006), (.050, .060, .003), (0, 1, 0), (0, 0, 1), 'black_paint', .001), bolt(tv(GP(.900, .767, .0075)), (1, 0, 0), .006, .010), obox(GP(slant(.482) - .012, .484, -.0010), (.050, .028, .003), (0, 1, 0), (0, 0, 1), 'black_paint', .001), bolt(tv(GP(slant(.482) - .026, .484, .0005)), (1, 0, 0), .006, .009))
# run channel: felt-lined U in the division bar and down to the bottom of the door
uu = [(-.001, -.0056), (.0125, -.0056), (.0135, -.0049), (.0125, -.0040), (.002, -.0040), (.002, .0012), (.0125, .0012), (.0135, .0028), (.0125, .0040), (-.001, .0040)]
rc = [GP(slant(z) + .011, z, -.0004) for z in np.linspace(1.108, .475, 40)]
sgn = 1 if np.dot(np.cross(unit(rc[1] - rc[0]), GN(1.13, .8)), (0, 1, 0)) > 0 else -1
both('gl_run_front', sweep(rc, [(a * sgn, b) for a, b in uu], [GN(p[1], p[2]) for p in rc], 'rubber'))
rg = [GP(1.697 + .25 * (z - .80), z, -.0004) for z in np.linspace(.790, .535, 22)]; gu = [(-.012, -.0095), (.004, -.0095), (.004, .0065), (-.012, .0065), (-.012, .0045), (.002, .0045), (.002, -.0075), (-.012, -.0075)]
both('gl_guide_rear', sweep(rg, [(a * sgn, b) for a, b in gu], [GN(p[1], p[2]) for p in rg], 'zinc'), sweep(rg, [(a * sgn, b) for a, b in [(-.0115, -.0072), (.0018, -.0072), (.0018, .0042), (-.0115, .0042), (-.0115, .0020), (-.0005, .0020), (-.0005, -.0050), (-.0115, -.0050)]], [GN(p[1], p[2]) for p in rg], 'rubber'),
     *[q for z in (.735, .560) for q in (obox(GP(1.697 + .25 * (z - .8) + .012, z, -.011), (.040, .028, .0025), (0, 1, 0), (0, 0, 1), 'zinc', .0008), bolt(tv(GP(1.697 + .25 * (z - .8) + .022, z, -.0125)), (-1, 0, 0), .006, .010))])
# belt strips
by = np.linspace(.790, 1.748, 60)
both('gl_belt_outer', sweep([GP(y, belt_z(y) + .002, .010) for y in by], [(-.010, -.0040), (.012, -.0040), (.012, .010), (.009, .0145), (.004, .0165), (-.002, .0150), (-.004, .0100), (-.0105, .0105), (-.0110, .0085), (-.004, .0050), (-.0055, 0)], [A((1., 0, .25))] * 60, 'rubber'),
     sweep([GP(y, belt_z(y) - .002, .0215) for y in by], rp(.010, .003, .001), [A((1., 0, .25))] * 60, 'black_plastic_gloss'), obox(GP(1.754, belt_z(1.73) + .004, .012), (.012, .026, .020), (0, 1, 0), (1, 0, 0), 'rubber', .004))
both('gl_belt_inner', sweep([GP(y, belt_z(y) - .002, -.0175) for y in np.linspace(slant(BELT_Z) + .02, 1.725, 40)], [(-.008, -.004), (.008, -.004), (.008, .004), (.004, .0060), (.0075, .0125), (.0055, .0132), (.001, .0060), (-.006, .0050)], [A((1., 0, .1))] * 40, 'rubber'),
     *[obox(GP(y, belt_z(y) - .014, -.023), (.022, .020, .0015), (0, 1, 0), (0, 0, 1), 'zinc', .0005) for y in (1.20, 1.38, 1.56, 1.70)])

# ==== window regulator ====
zz = np.linspace(.738, .392, 26); rl = [rail_line(z, -.0145) for z in zz]; rn = [GN(p[1], p[2]) for p in rl]
hat = [(-.024, .0005), (-.0225, .0022), (-.012, .0022), (-.012, -.0039), (.012, -.0039), (.012, .0022), (.0225, .0022), (.024, .0005), (.024, .0014), (.0225, .0031), (.0105, .0031), (.0105, -.0030), (-.0105, -.0030), (-.0105, .0031), (-.0225, .0031), (-.024, .0014)]      # flat, so that rail, cable and carrier fit between glass and inner sheet
tt = unit(rl[0] - rl[1]); tb = unit(rl[-1] - rl[-2]); s0 = np.cross(tt, rn[0]); s0 = s0 if s0[1] > 0 else -s0; s1 = np.cross(tb, rn[-1]); s1 = s1 if s1[1] > 0 else -s1
top_c = rl[0] - rn[0] * .0112; bot_c = rl[-1] - rn[-1] * .0112
def ear(c, s, up, n, ol, holes=()): u = tv(s); v = tv(up); return plate(ol, .0022, tv(c), u, v, holes, 'zinc', .0005)
tp = round_poly([(-.086, -.030), (-.086, -.004), (-.070, .002), (.070, .002), (.086, -.004), (.086, -.030), (.050, -.036), (.030, -.070), (-.030, -.070), (-.050, -.036)], .007, 4)
bp = round_poly([(-.024, -.008), (.024, -.008), (.028, .036), (.050, .046), (.050, .066), (-.050, .066), (-.050, .046), (-.028, .036)], .007, 4)
both('gl_regulator_rail', sweep(rl, hat, rn, 'zinc'), ear(top_c, s0, tt, rn[0], tp, [(-.070, -.016, .0045), (.070, -.016, .0045)]), ear(bot_c, s1, -tb, rn[-1], bp, [(-.040, .056, .0045), (.040, .056, .0045)]),
     *[q for c, s, t, n, b, e in ((top_c, s0, tt, rn[0], -.016, .070), (bot_c, s1, -tb, rn[-1], .056, .040)) for a in (-e, e) for q in (bolt(tv(c + s * a + t * b + n * .0011), tv(n), .0068, .018), cyl(tv(c + s * a + t * b - n * .0011), tv(c + s * a + t * b - n * .0125), .0065, 'zinc', 16, bevel=.0005))],
     *[obox(q + s * a - n * .0070, (.004, .012, .0066), s, t, 'zinc', .0006) for q, s, t, n, e in ((rl[0] - tt * .034, s0, tt, rn[0], 1), (rl[-1] - tb * .036, s1, tb, rn[-1], 1)) for a in (-.0095, .0095)])
# carrier: slides on the rail, bolted to the glass with three screws
cz = .746; cc = rail_line(cz, -.0145); cn = GN(cc[1], cz); cu = unit(rail_line(cz + .01, -.03) - rail_line(cz - .01, -.03)); cs = np.cross(cu, cn); cs = cs if cs[1] > 0 else -cs
cp = round_poly([(-.086, -.012), (-.086, .012), (.054, .012), (.054, -.012), (.026, -.014), (.026, -.036), (-.026, -.036), (-.026, -.014)], .005, 4); gb = [(-.073, 0), (-.038, 0), (.040, 0)]
def cat(a, b, d): return cc + cs * a + cu * b + cn * d
both('gl_regulator_carrier', plate(cp, .0022, tv(cat(0, 0, .0072)), tv(cs), tv(cu), [], 'zinc', .0005), obox(cat(0, -.023, .0025), (.019, .025, .0080), cs, cu, 'natural_plastic', .001), *[obox(cat(a, -.023, .0035), (.010, .025, .0066), cs, cu, 'natural_plastic', .001) for a in (-.0195, .0195)],
     *[q for a, b in gb for q in (cyl(tv(cat(a, b, .0082)), tv(cat(a, b, .0110)), .0085, 'rubber', 20, bevel=.0006), bolt(tv(cat(a, b, .0061)), tv(-cn), .0052, .005))], *[obox(cat(0, b, -.0042), (.0045, .0050, .0074), cs, cu, 'zinc', .0006) for b in (-.0215, -.0285)])
# cable guides at both ends: grooved plastic wheel and arc
pu_t = rl[0] - rn[0] * .0072 - tt * .0125 + s0 * -.012; pu_b = rl[-1] - rn[-1] * .0072 - tb * .0080 + s1 * -.012
gp = [(-.0030, 0), (-.0030, .014), (-.0013, .014), (0, .0118), (.0013, .014), (.0030, .014), (.0030, 0)]
both('gl_regulator_pulley_top', lathe(gp, tv(pu_t), tv(rn[0]), 32, 'natural_plastic'), pin(pu_t - rn[0] * .001, rn[0], .008, .003, .0055)); both('gl_regulator_pulley_bottom', lathe(gp, tv(pu_b), tv(rn[-1]), 32, 'natural_plastic'), pin(pu_b - rn[-1] * .001, rn[-1], .008, .003, .0055))
# drum, its case, the two cables
dn = DRUM_N; du = DRUM_DU; dv = np.cross(dn, du); dv = dv if dv[2] > 0 else -dv
def dp(a, b, d): return DRUM + du * a + dv * b + dn * d
gro = [(-.0085, 0), (-.0085, .0215)] + [x for i in range(6) for x in ((-.0075 + .0025 * i, .0215), (-.00625 + .0025 * i, .0198))] + [(.0075, .0215), (.0085, .0215), (.0085, 0)]
spl = [cyl(tv(dp(.0125 * math.cos(TAU * k / 8), .0125 * math.sin(TAU * k / 8), -.0092)), tv(dp(.0125 * math.cos(TAU * k / 8), .0125 * math.sin(TAU * k / 8), -.0083)), .0022, 'steel_dark', 10) for k in range(8)]
both('gl_regulator_drum', lathe(gro, tv(DRUM), tv(dn), 48, 'natural_plastic'), *spl, cyl(tv(dp(0, 0, -.0095)), tv(dp(0, 0, .0095)), .005, 'steel', 20, bevel=.0005))
mbolts = [(-.044, .036), (.050, .040), (.004, -.043)]
ex_t, ex_b = dp(.054, .020, 0), dp(.054, -.012, .0)                                 # where the cables leave
# cover over the drum (two screws), threaded adjusters with springs for the cable tension
cv = round_poly([(-.030, -.012), (-.012, -.030), (.014, -.030), (.032, -.010), (.032, .026), (.010, .034), (-.016, .032), (-.030, .016)], .008, 4)
both('gl_regulator_drum_cover', plate(cv, .0012, tv(dp(0, 0, .0125)), tv(du), tv(dv), [(0, 0, .0085)], 'zinc', .0003), *[screw(dp(a, b, .0132), dn, .0042, 'zinc_yellow') for a, b in ((-.0235, -.002), (.0255, .0125))])
def adj(p): return [cyl(tv(p - du * .004), tv(p + du * .016), .0042, 'zinc_yellow', 14), nut(tv(p + du * .001), tv(du), .0062), nut(tv(p + du * .0085), tv(du), .0062), spring(tv(p + du * .014), tv(p + du * .040), .0056, .0013, 6, 'steel', 8), cyl(tv(p + du * .039), tv(p + du * .050), .0058, 'black_plastic', 16, bevel=.001)]
ex_t = ex_t - du * .010; ex_b = ex_b - du * .010
both('gl_regulator_adjusters', *adj(ex_t), *adj(ex_b)); ex_t, ex_b = ex_t + du * .048, ex_b + du * .048
end_t = pu_t - s0 * .020 + tt * .0112; end_b = pu_b - s1 * .020 + tb * .0112
_in_ = lambda y, z: GP(y, z, -.0125)                                    # between glass and inner sheet; the cables pass below the division bar
ct = [ex_t, ex_t + du * .022, A((.733, 1.045, .437)), _in_(1.120, .432), _in_(1.175, .455), _in_(1.215, .550), _in_(1.262, .660), end_t - s0 * .045 - tt * .020 + rn[0] * .002, end_t]; cb = [ex_b, ex_b + du * .020, A((.731, 1.035, .424)), _in_(1.120, .414), _in_(1.200, .405), end_b - s1 * .035 + tb * .002, end_b]
ends = lambda P: [cyl(tv(P[0] - du * .002), tv(P[0] + du * .012), .0048, 'white_plastic', 14, bevel=.0008), cyl(tv(P[-1]), tv(P[-1] + unit(P[-2] - P[-1]) * .014), .0040, 'black_plastic', 14, bevel=.0008)]
both('gl_regulator_cable_up', tube(smooth_path([tv(p) for p in ct], 12), .0031, 'grey_plastic', 12), *ends(ct)); both('gl_regulator_cable_down', tube(smooth_path([tv(p) for p in cb], 12), .0031, 'grey_plastic', 12), *ends(cb))
wt, wb = pu_t + s0 * .0121, pu_b + s1 * .0121
def around(c, u, a0, a1, n): N_ = rn[0] if c is pu_t else rn[-1]; w = np.cross(N_, u); return [tv(c + (u * math.cos(a0 + (a1 - a0) * i / n) + w * math.sin(a0 + (a1 - a0) * i / n)) * .0121) for i in range(n + 1)]
upv = np.cross(rn[0], s0).dot(tt); q90 = math.pi / 2 * (1 if upv > 0 else -1); dnv = np.cross(rn[-1], s1).dot(tb); r90 = math.pi / 2 * (1 if dnv > 0 else -1)
rin = [rail_line(z, -.0217) for z in zz[2:-2]]; 
wire = lambda P: tube(P, .0009, 'steel', 8)
both('gl_regulator_wire', wire([tv(end_t)] + around(pu_t, s0, q90, 0, 8) + [tv(p) for p in rin] + around(pu_b, s1, 0, r90, 8) + [tv(end_b)]), wire([tv(dp(0, .0207, .001)), tv(ex_t - du * .05)]), wire([tv(dp(0, -.0207, -.001)), tv(ex_b - du * .05)]),
     *[tube([tv(dp(.0207 * math.cos(t), .0207 * math.sin(t), -.004 + .0025 * t / TAU)) for t in np.linspace(-math.pi / 2, math.pi * 6.5 - TAU, 90)], .0009, 'steel', 8)])
# motor: worm gearbox and can. It sits on the inner side of the drum case; its shaft drives the drum
mz = -.030; ma = unit(dv * .9 + du * -.45); mo = dp(-.019, .010, mz)               # line of the armature, beside the worm wheel
mside = np.cross(dn, ma)
both('gl_window_motor', lathe([(-.0150, .006), (-.0150, .0285), (.0105, .0285), (.0115, .0275), (.0115, .0245), (.0105, .0235), (-.0105, .0235), (-.0105, .006)], tv(DRUM), tv(dn), 56, 'cast_alu', closed=True), *[obox(e - du * .012 + dn * 0, (.018, .014, .015), du, dv, 'cast_alu', .003) for e in (ex_t - du * .048, ex_b - du * .048)], lathe([(-.0135, 0), (-.0135, .024), (-.0115, .027), (.011, .027), (.0145, .025), (.0145, .010), (.0165, .009), (.0165, 0)], tv(dp(0, 0, mz)), tv(dn), 48, 'cast_alu'), cyl(tv(mo - ma * .034), tv(mo + ma * .030), .0105, 'cast_alu', 24, bevel=.002), lathe([(.026, 0), (.026, .0165), (.029, .0185), (.031, .0165), (.0315, .0165), (.080, .0165), (.084, .0145), (.086, .008), (.090, .0075), (.091, 0)], tv(mo), tv(ma), 40, 'black_paint'), obox(mo + ma * .029, (.050, .040, .004), mside, dn, 'cast_alu', .002),
     *[bolt(tv(mo + ma * .031 + mside * k), tv(ma), .004, .008, 'zinc') for k in (-.021, .021)], *[cyl(tv(dp(a, b, -.018)), tv(dp(a, b, .0145)), .0062, 'cast_alu', 18, bevel=.001) for a, b in mbolts], *[bolt(tv(dp(a, b, .0175)), tv(dn), .006, .012) for a, b in mbolts], *[obox(dp(a * .72, b * .72, -.006), (.030, .008, .014), dp(a, b, 0) - DRUM, dn, 'cast_alu', .002) for a, b in mbolts],
     tube(smooth_path([tv(mo + ma * .034 + mside * .012 - dn * .010), tv(mo + ma * .050 + mside * .030 - dn * .012), tv(mo + ma * .110 + mside * .034 - dn * .004)], 8), .0032, 'black_plastic', 10), obox(mo + ma * .120 + mside * .034 - dn * .004, (.024, .015, .011), ma, dn, 'white_plastic', .0015), *[obox(mo + ma * .1335 + mside * (.034 + k) - dn * .004, (.006, .002, .0008), ma, mside, 'brass', 0) for k in (-.0035, .0035)])
wh = gear(tv(dp(0, 0, mz)), tv(dn), 38, .0185, .008, .005, 6, 'natural_plastic', seg=2, web=(.008, .0145, .002))
both('gl_window_motor_wheel', wh, cyl(tv(dp(0, 0, mz - .010)), tv(dp(0, 0, -.0088)), .0049, 'steel', 20, bevel=.0004), *[obox(dp(.010 * math.cos(TAU * k / 3), .010 * math.sin(TAU * k / 3), -.0105), (.004, .005, .004), du, dn, 'steel', .0005) for k in range(3)])
worm = tube([tv(mo + ma * (-.020 + .030 * i / 120) + (mside * math.cos(TAU * i / 12) + dn * math.sin(TAU * i / 12)) * .0040) for i in range(121)], .0009, 'steel', 6)
both('gl_window_motor_armature', cyl(tv(mo - ma * .032), tv(mo + ma * .084), .0024, 'steel', 14), cyl(tv(mo - ma * .022), tv(mo + ma * .012), .0040, 'steel', 18), worm, cyl(tv(mo + ma * .024), tv(mo + ma * .036), .0070, 'copper', 24), *[obox(mo + ma * .058 + (mside * math.cos(TAU * k / 8) + dn * math.sin(TAU * k / 8)) * .0085, (.030, .0065, .0052), ma, mside * math.cos(TAU * k / 8) + dn * math.sin(TAU * k / 8), 'steel_dark', .0006) for k in range(8)],
     *[ring(tv(mo + ma * q), tv(ma), .0110, .0050, .005, 'copper', 24, .0015) for q in (.040, .076)])
def stopper(y): p, n = GP(y, .775, -.020), GN(y, .775); u = A((0, 1., 0)); v = np.cross(n, u); v = v if v[2] > 0 else -v; return [obox(p - n * .0025 + v * .0090, (.034, .026, .0022), u, v, 'zinc', .0006), obox(p + n * .0005 + v * .0205, (.034, .012, .0022), u, n, 'zinc', .0006), obox(p + n * .0005 + v * .0155, (.026, .008, .008), u, n, 'rubber', .002), bolt(tv(p - n * .0014 + v * .004), tv(n), .0050, .008)]
both('gl_window_stop_front', *stopper(1.300)); both('gl_window_stop_rear', *stopper(1.585))

# ==== door opening seal, on the body ====
_in = lambda z: float(np.interp(z, [.28, .60, .76, .82], [.062, .066, .034, .012]))
_db = [S_DF[-1] + (S_DR[-1] - S_DF[-1]) * i / 12 - A((0, 0, .004 * math.sin(math.pi * i / 12))) for i in range(1, 12)]; ctr = A((.74, 1.22, .60)); dq = []
for p in [*S_DF[4::3], *_db, *S_DR[::-1][:-4:3]]: d = unit((ctr - p) * A((0, 1, 1))); dq.append(p + d * .012 - A((_in(p[2]), 0, 0)))
dq = list(smooth(A(dq), 5)); dq = dq
both('gl_seal_door', sweep([p + unit((0, *(ctr - p)[1:])) * .016 + A((-.010, 0, 0)) for p in dq], [(-.0075, -.0030), (.0075, -.0030), (.0075, .0010), (.0050, .0020), (.0075, .0070), (.0050, .0125), (-.0010, .0140), (-.0065, .0110), (-.0070, .0040)], (-1, 0, 0)), *[cyl(tv(dq[i] + unit((0, *(ctr - dq[i])[1:])) * .016 + A((-.009, 0, 0))), tv(dq[i] + unit((0, *(ctr - dq[i])[1:])) * .016 + A((.004, 0, 0))), .0028, 'white_plastic', 8) for i in range(4, len(dq) - 3, 5)])
wq = [p + A((-.034, 0, 0)) - unit((0, *(ctr - p)[1:])) * .004 for p in dq]
both('gl_welt', sweep(wq, [(-.0065, -.0075), (-.0040, -.0085), (-.0030, .0015), (.0005, .0015), (.0015, -.0085), (.0045, -.0075), (.0050, .0020), (.0030, .0055), (-.0040, .0060), (-.0068, .0030)], [unit((0, *(ctr - p)[1:])) for p in dq], 'rubber'))

# ==== door mirrors ====
mm = A((.784, 1.166, .873)); mo2 = lambda a, b, n=40: [(a * abs(math.cos(t)) ** .82 * math.copysign(1, math.cos(t)), b * abs(math.sin(t)) ** .86 * math.copysign(1, math.sin(t))) for t in [TAU * k / n for k in range(n)]]
mu, mv = unit((1, -.16, 0)), A((0, 0, 1.)); MB, MH = .0915, .066                       # half width, half height; mu x mv looks forward
mw = np.cross(mu, mv); mw = mw if mw[1] < 0 else -mw
def mrow(a, b, d, sh=0, up=0): return [tv(mm + mu * (x + sh) + mv * (y + up) + mw * d) for x, y in mo2(a, b)]
sh_ = [(1.0, -.018), (1.012, -.010), (1.012, .008), (1.0, .026), (.955, .045), (.86, .062), (.70, .076), (.48, .086), (.22, .091), (.02, .092)]
h1 = loft([mrow(MB * k, MH * k, d, -.004 * (1 - k)) for k, d in sh_], 'paint', cap=False); h2 = loft([mrow(MB * k * .955, MH * k * .94, d - .003, -.004 * (1 - k)) for k, d in sh_], 'black_plastic', cap=False); h3 = loft([mrow(MB, MH, -.018), mrow(MB * .97, MH * .96, -.0195), mrow(MB * .955, MH * .94, -.018)], 'black_plastic', cap=False)
both('gl_mirror_housing', h1, h2, h3)
nk = [(MIR + A((.000, .004, .006)), .030, .019), (MIR + A((.003, .004, .012)), .027, .017), (MIR + A((.008, .004, .022)), .018, .0145), (MIR + A((.016, .003, .032)), .0175, .0145), (MIR + A((.022, .001, .044)), .021, .018)]
both('gl_mirror_base', loft([[tv(c + A((0, 1., 0)) * a * math.cos(TAU * k / 32) + unit(A((1., 0, .35)) if i < 2 else A((1, 0, -.35))) * b * math.sin(TAU * k / 32)) for k in range(32)] for i, (c, a, b) in enumerate(nk)], 'paint'), loft([[tv(MIR + A((-.0005, .004, .0045)) + A((0, 1., 0)) * .032 * r * math.cos(TAU * k / 32) + unit((1, 0, .35)) * .021 * r * math.sin(TAU * k / 32) + A((-.35, 0, 1.)) * h) for k in range(32)] for r, h in ((.96, -.003), (1.03, -.001), (1.0, .002))], 'rubber'),
     lathe([(0, .0165), (.0015, .0180), (.0050, .0180), (.0065, .0165)], tv(MIR + A((.0150, .003, .0310))), (.45, 0, .9), 32, 'rubber', closed=False), *[cyl(tv(MIR + A((-.002, .004 + k, .002))), tv(MIR + A((-.008, .004 + k, -.022))), .003, 'zinc_yellow', 10) for k in (-.018, .018)], obox(MIR + A((-.0085, .004, -.018)), (.055, .018, .002), (0, 1, 0), (1, 0, -.3), 'zinc', .0006), nut(tv(MIR + A((-.0088, -.014, -.0195))), (-.3, 0, -1), .006), nut(tv(MIR + A((-.0088, .022, -.0195))), (-.3, 0, -1), .006))
both('gl_mirror_glass', loft([mrow(MB * k, MH * k * .985, d) for k, d in ((.925, -.0135), (.93, -.0125), (.93, -.0115), (.925, -.0105))], 'reflector'), loft([mrow(MB * k, MH * k * .985, d) for k, d in ((.925, -.0104), (.94, -.0095), (.93, -.0070), (.40, -.0065))], 'black_plastic'))
bc = mm + mw * .010
def mp(a, b, d): return mm + mu * a + mv * b + mw * d
both('gl_mirror_actuator', loft([mrow(a, b, d) for a, b, d in ((.030, .030, .002), (.034, .034, .004), (.035, .035, .022), (.032, .032, .025))], 'natural_plastic'), lathe([(0, 0), (0, .008), (.004, .0085), (.006, .0065), (.0085, .0055), (.0085, 0)], tv(mp(0, 0, .003)), tv(-mw), 24, 'natural_plastic'), obox(mp(0, 0, .030), (.060, .046, .003), mu, mv, 'black_plastic', .001), *[screw(mp(a, b, .0015), -mw, .0034, 'zinc') for a, b in ((-.024, -.012), (.024, -.012), (0, .026))],
     *[cyl(tv(mp(a * .9, b * .9, .031)), tv(mp(a * 1.55, b * 1.55, .045)), .004, 'black_plastic', 10) for a, b in ((-.022, 0), (.022, 0))], tube(smooth_path([tv(mp(-.010, -.024, .024)), tv(mp(-.020, -.040, .034)), tv(MIR + A((.020, .004, .034))), tv(MIR + A((.006, .010, .004))), tv(MIR + A((-.012, .012, -.050)))], 8), .0028, 'black_plastic', 10), obox(MIR + A((-.013, .012, -.060)), (.016, .020, .010), (0, 1, 0), (0, 0, 1), 'white_plastic', .0015))
def jack(a, b): return [lathe([(-.009, 0), (-.009, .0022), (-.006, .0034), (-.003, .0022), (.012, .0022), (.012, 0)], tv(mp(a, b, .0045)), tv(mw), 16, 'white_plastic'), gear(tv(mp(a, b, .0125)), tv(mw), 18, .0062, .003, .0018, material='white_plastic')]
def tiny(a, b, sx): return [lathe([(0, 0), (0, .0052), (.001, .0058), (.019, .0058), (.020, .0052), (.020, .0015), (.026, .0015), (.026, 0)], tv(mp(a, b, .0165)), tv(mu * sx), 20, 'zinc'), cyl(tv(mp(a + sx * .0205, b, .0165)), tv(mp(a + sx * .0255, b, .0165)), .0024, 'brass', 12)]
both('gl_mirror_motor_tilt', *jack(0, -.021), *tiny(-.024, -.013, 1)); both('gl_mirror_motor_pan', *jack(.021, 0), *tiny(-.006, .012, 1))

# ==== soft top: cloth ====
def tgrid(p0, p1, n, t0=0., t1=1., m=34):
    ts = np.linspace(-1, 1, 2 * m + 1) if t0 == 0 else np.linspace(t0, t1, m + 1); return [[top_pt(p, t) for t in ts] for p in np.linspace(p0, p1, n + 1)]
CR = (0, 1.65, .6)
def on(f, prm): return [f(*q) for q in prm], [nrm(f, *q, ref=CR) for q in prm]
def ridge(f, prm, w=.011, h=.0011, m='soft_top'):      # doubled cloth along a seam
    P, N = on(f, prm); return sweep([p - n * .0004 for p, n in zip(P, N)], [(-w / 2, 0), (w / 2, 0), (w / 2 - .0008, h), (-w / 2 + .0008, h)], N, m)
def seam(f, prm, w=.011, off=.0011, k=(0,), side=0):
    P, N = on(f, prm); o = []
    for q in k:
        T = [unit(b - a) for a, b in zip([P[0]] + P[:-1], P[1:] + [P[-1]])]; Q = [p + n * off + np.cross(t, n) * q for p, n, t in zip(P, N, T)]; o.append(stitches(Q, N))
    return o
def hem(prm):              # turned and stitched border along the side window
    P, N = on(top_pt, prm); T = [unit(b - a) for a, b in zip([P[0]] + P[:-1], P[1:] + [P[-1]])]; s = 1 if np.dot(np.cross(T[2], N[2]), top_pt(prm[2][0], .97 * math.copysign(1, prm[2][1])) - P[2]) > 0 else -1
    return [sweep(P, [(s * a, b) for a, b in [(-.0010, -.0030), (.004, -.0032), (.022, -.0026), (.022, .0008), (.019, .0014), (.003, .0014), (-.0014, .0004), (-.0020, -.0014)]][::s], N, 'soft_top'), stitches([p + n * .0014 + np.cross(t, n) * s * .0150 for p, n, t in zip(P, N, T)], N)]
SP = PK[1]
def roof(p0, p1, n): return shell(tgrid(p0, p1, n), .0013, 'soft_top', CR)
def seams(p0, p1, n):
    o = []
    for s in (-1, 1): q = [(p, s * SEAM_T) for p in np.linspace(p0, p1, n)]; o += [ridge(top_pt, q, .012), *seam(top_pt, q, k=(-.003,)), *hem([(p, s * .9995) for p in np.linspace(p0, min(p1, .80), n)])]
    return o
pl = lambda p, a: [(p, t) for t in np.linspace(-a, a, 60)]
fold_ = [top_pt(0, t) + A((0, .0015, -.0010)) for t in np.linspace(-.985, .985, 70)]
part('gl_top_cloth_front', roof(0, SP, 18), *seams(0, SP, 40), ridge(top_pt, pl(SP - .004, .53), .016, .0008), sweep(fold_, rp(.0055, .0045, .002, 3), [A((0, -.2, 1))] * 70, 'soft_top'))
q1 = [(1 - .0035, t) for t in np.linspace(-.995, .995, 120)]
part('gl_top_cloth_mid', roof(SP, 1, 40), *seams(SP, 1, 90), ridge(top_pt, pl(PK[3], .53), .016, .0008), ridge(top_pt, q1, .013), *seam(top_pt, q1, k=(.0025, -.0025)))
# rear cloth: window and zip are lines in (t, q)
def rf(t, q): return rear_pt(t, q)
def trap(xt, xb, q0, q1, rt, rb, m=.03):
    ol = round_poly([(-xb, q1), (xb, q1), (xt, q0), (-xt, q0)], [rb, rb, rt, rt], 8); return [(rear_x(x, q), q) for x, q in dens(ol, m)]
win = trap(.408, .462, .185, .865, .085, .075, .034); W0 = np.mean(A(win), axis=0)
def ray(P, q):          # point of the closed outline P seen from W0 in the direction of q
    a = math.atan2(q[1] - W0[1], (q[0] - W0[0])); best = None
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        dx, dy = math.cos(a), math.sin(a); ex, ey = x1 - x0, y1 - y0; den = dx * ey - dy * ex
        if abs(den) < 1e-12: continue
        s = ((x0 - W0[0]) * ey - (y0 - W0[1]) * ex) / den; r = ((x0 - W0[0]) * dy - (y0 - W0[1]) * dx) / den
        if s > 0 and -1e-9 <= r <= 1 + 1e-9: best = max(best or 0, s)
    return (W0[0] + math.cos(a) * best, W0[1] + math.sin(a) * best)
zipo = [(rear_x(x, q), q) for x, q in dens(round_poly([(-.535, 1), (.535, 1), (.462, .085), (-.462, .085)], [0, 0, .10, .10], 8), .025)]
full = [(-1, 1), (1, 1), (1, 0), (-1, 0)]
rim = sorted({(round(a, 5)): (a, b) for a, b in win + zipo + [(1, 1), (1, 0), (-1, 1), (-1, 0)] + [(s * t, q) for s in (-1, 1) for t in np.linspace(.6, .98, 12) for q in (0, 1)]}.items()); rim = [v for _, v in rim]
allp = win + zipo + full + [(s * t, q) for s in (-1, 1) for t in np.linspace(.05, .98, 20) for q in (0, 1)] + [(s, q) for s in (-1, 1) for q in np.linspace(.05, .95, 14)]
ang = sorted(set(round(math.atan2(q - W0[1], t - W0[0]), 2) for t, q in allp)); dirs = [(W0[0] + math.cos(a), W0[1] + math.sin(a)) for a in ang]
rw = [ray(win, d) for d in dirs]; rz = [ray(zipo, d) for d in dirs]; ro = [ray(full, d) for d in dirs]
def ann(a, b, n, th=.0013, m='soft_top'): return shell([[rf(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for p, q in zip(a, b)] for i in range(n + 1)], th, m, CR, True)
grow = lambda P, k: [(W0[0] + (t - W0[0]) * (1 + k), W0[1] + (q - W0[1]) * (1 + k)) for t, q in P]
part('gl_top_window', shell([[rf(W0[0] + (t - W0[0]) * r, W0[1] + (q - W0[1]) * r) - A((0, .0006, .0008)) for t, q in rw] for r in (.02, .35, .7, .92, 1.0, 1.045)], .0007, 'glass_clear', CR, True, True), *[text(s, tv(rf(rear_x(.385, .70 + .03 * i), .70 + .03 * i) + A((0, .0004, .0006))), .0062, tuple(-unit(rf(.32, .7) - rf(.36, .7)) * -1), tuple(unit(rf(.33, .6) - rf(.33, .7))), .0001) for i, s in enumerate(('KEEP CLEAN', 'WASH WITH WATER', 'DO NOT FOLD COLD'))])
wl = grow(rw, .02); P, N = on(rf, wl)
part('gl_top_window_border', ann(rw, rz, 5), sweep([p - n * .0002 for p, n in zip(P, N)], [(-.0075, 0), (.0075, 0), (.0066, .0013), (-.0066, .0013)], N, 'soft_top', True), stitches([p + n * .0012 for p, n in zip(P, N)], N))
sm = lambda s: [(rear_x(s * (.478 + .030 * k), .885 + .108 * k), .885 + .108 * k) for k in np.linspace(0, 1, 14)]
bs = [(s * t, .004) for s in (1,) for t in np.linspace(-.99, .99, 120)]
below = [[rail_pt(t) + A((0, 0, -.0) ) - unit((rail_pt(t) - A((0, 1.8, rail_pt(t)[2])))) * .004 * k - A((0, 0, .014 * k)) for t in np.linspace(-1, 1, 110)] for k in range(4)]
part('gl_top_cloth_rear', ann(rz, ro, 14), *[x for s in (-1, 1) for x in (ridge(rf, sm(s), .010), *seam(rf, sm(s), k=(.002,)))], shell(below, .0014, 'soft_top', CR))
# zip on the inner side, along the line where the window part comes off
i0 = min(range(len(zipo)), key=lambda i: math.dist(zipo[i], (rear_x(.535, 1), 1))); order = zipo[i0:] + zipo[:i0]; zl = [p for p in order if p[1] < .985]; zP, zN = on(rf, zl); zP = [p - n * .0022 for p, n in zip(zP, zN)]
cum = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(zP, zP[1:])])]); at_ = lambda s, Z: A([np.interp(s, cum, A(Z)[:, i]) for i in range(3)])
part('gl_top_zip_tapes', sweep(zP, [(-.016, -.0004), (-.003, -.0006), (-.003, .0004), (-.016, .0004)], zN, 'cloth_seat'), sweep(zP, [(.003, -.0006), (.016, -.0004), (.016, .0004), (.003, .0004)], zN, 'cloth_seat'), stitches([p - n * .0004 + np.cross(unit(zP[1] - zP[0]), n) * 0 for p, n in zip(zP, zN)], [-n for n in zN], .006, .004))
vs, fs = [], []; pitch = .0042
for i in range(int(cum[-1] / pitch)):
    s = (i + .5) * pitch; p, n = at_(s, zP), unit(at_(s, zN)); t = unit(at_(min(cum[-1], s + .003), zP) - at_(max(0, s - .003), zP)); c = np.cross(t, n); sd = 1 if i % 2 else -1; o = len(vs)
    for a in (-.0016, .0016):
        for x, z in ((-.0012, -.0024), (.0052, -.0024), (.0052, .0006), (-.0012, .0006)): vs.append(p + t * a + c * x * sd + n * z)
    fs += [(o, o + 1, o + 2, o + 3), (o + 7, o + 6, o + 5, o + 4)] + [(o + k, o + 4 + k, o + 4 + (k + 1) % 4, o + (k + 1) % 4) for k in range(4)]
part('gl_top_zip_teeth', fix_normals(new('teeth', vs, fs, 'black_plastic')))
zs, zn = at_(.02, zP), unit(at_(.02, zN)); zt = unit(at_(.03, zP) - at_(.01, zP)); zc = np.cross(zt, zn)
part('gl_top_zip_slider', loft([[tv(zs + zt * a + zc * x * w + zn * z) for x, z in ((-1, -.0052), (1, -.0052), (1, .0016), (-1, .0016))] for a, w in ((-.010, .0050), (-.004, .0062), (.006, .0085), (.010, .0080))], 'zinc'), obox(zs - zn * .0062, (.010, .0024, .0026), zt, zc, 'zinc', .0006), obox(zs - zn * .0076 + zt * .014, (.026, .0085, .0016), zt, zc, 'zinc', .0006))

# ==== soft top: rain rail, clamping strips, body moulding ====
def rl_in(t, inn, dz): p = rail_pt(t); d = unit((p - A((0, 1.80, p[2]))) * A((1.25, 1, 0))); return p - d * inn + A((0, 0, dz)), d
tr = np.linspace(-.995, .995, 130)
def ring_sw(inn, dz, prof, m, ts=tr): q = [rl_in(t, inn, dz) for t in ts]; return sweep([a for a, _ in q], prof, (0, 0, 1), m)
sg = 1 if np.cross(unit(rl_in(.01, 0, 0)[0] - rl_in(-.01, 0, 0)[0]), A((0, 0, 1.)))[1] > 0 else -1             # which way 'side' points: + = outwards here
pf = lambda P: [(sg * a, b) for a, b in P][::sg]
part('gl_top_rain_rail', ring_sw(.016, -.032, pf([(.004, .030), (.0055, .030), (.0060, -.004), (-.006, -.012), (-.026, -.014), (-.034, -.006), (-.036, -.006), (-.028, -.0165), (-.004, -.0145), (.0085, -.006)]), 'rubber'), *[tube(smooth_path([tv(rl_in(s * .93, .032, -.045)[0]), tv(rl_in(s * .93, .040, -.075)[0]), tv(rl_in(s * .95, .036, -.140)[0])], 6), .008, 'rubber', 14, wall=.0015) for s in (-1, 1)])
def clamp(a, b, n):
    ts = np.linspace(a, b, max(12, int(44 * (b - a)))); o = [ring_sw(.0135, -.032, pf([(-.0012, -.010), (.0004, -.010), (.0004, .010), (-.0012, .010)]), 'steel', ts)]
    for t in np.linspace(a + .05, b - .05, n): p, d = rl_in(t, .0150, -.032); o += [nut(tv(p), tv(-d), .006), cyl(tv(p + d * .016), tv(p - d * .008), .003, 'zinc_yellow', 10)]
    return o
part('gl_top_clamp_c', *clamp(-.52, .52, 6)); part('gl_top_clamp_l', *clamp(.56, .975, 5)); part('gl_top_clamp_r', *clamp(-.975, -.56, 5))
mp_ = pf([(-.002, -.014), (.012, -.012), (.0165, -.004), (.0150, .0020), (.0085, .0050), (.0015, .0070), (-.0030, .0060), (-.0035, .0010)])
part('gl_moulding_rear', ring_sw(-.004, .000, mp_, 'rubber', np.linspace(-.80, .80, 100)))
part('gl_moulding_rear_l', ring_sw(-.004, .000, mp_, 'rubber', np.linspace(.803, .995, 24)), obox(rl_in(.99, -.010, .001)[0], (.012, .022, .022), (0, 1, 0), (1, 0, 0), 'rubber', .003)); part('gl_moulding_rear_r', ring_sw(-.004, .000, mp_, 'rubber', np.linspace(-.995, -.803, 24)), obox(rl_in(-.99, -.010, .001)[0], (.012, .022, .022), (0, 1, 0), (1, 0, 0), 'rubber', .003))

# ==== soft top: frame ====
fx = np.linspace(-.545, .545, 56)
def hy(x): return HY0 + (HY1 - HY0) * (abs(x) / .59) ** 2.2
def hz(x): return HZ0 - HZK * x * x - .0040 - .012 * max(0, (abs(x) - .49) / .055) ** 2
sec = [(.0035, -.0020), (.030, .0000), (.066, .0010), (.076, -.0010), (.079, -.0060), (.076, -.0110), (.068, -.0120), (.062, -.0200), (.050, -.0235), (.022, -.0245), (.008, -.0205), (.0030, -.0120)]
part('gl_top_header', loft([[(x, hy(x) + a, hz(x) + b) for a, b in sec] for x in fx], 'black_paint'), sweep([A((x, hy(x) + .070, hz(x) - .0140)) for x in fx], rp(.010, .007, .003), (0, 0, 1), 'black_plastic'), *[screw((x, hy(x) + .068, hz(x) - .0172), (0, 0, -1), .0035, 'black_paint') for x in np.linspace(-.36, .36, 7)])
hs = lambda x, a, d=0: A((x, hy(x) + a, hz(x) - .0245 - d))
part('gl_top_seal_header', sweep([A((x, hy(x) + .010, hz(x) - .0225)) for x in np.linspace(-.535, .535, 60)], [(-.009, -.009), (-.005, -.0125), (.003, -.0125), (.009, -.007), (.010, .002), (-.009, .002)], (0, 0, 1)))
gp0 = hs(0, .043); cup = [(.043 * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), .0165 * math.copysign(abs(math.sin(t)) ** .8, math.sin(t))) for t in [TAU * k / 40 for k in range(40)]]
part('gl_top_pull', loft([[tv(gp0 + A((a * k, b * k, z))) for a, b in cup] for k, z in ((.94, .001), (1.0, -.0015), (.97, -.0040), (.86, -.0048), (.78, -.0036), (.72, .0005))], 'black_plastic'), *[screw(gp0 + A((s * .020, 0, -.0002)), (0, 0, -1), .0035, 'zinc') for s in (-1, 1)])
RP = [(-.0125, .0085), (-.0125, -.0100), (.0125, -.0100), (.0125, .0085), (.0100, .0085), (.0100, -.0075), (-.0100, -.0075), (-.0100, .0085)]
def rail(a, b, h=1.0, n=10, bow=0.): return sweep([a + (b - a) * k / n + A((bow * math.sin(math.pi * k / n), 0, 0)) for k in range(n + 1)], [(x, -z * h) for x, z in RP][::-1], (0, 0, 1), 'black_paint')
JX = A((1., 0, 0)); boss = lambda p, r=.014, w=.026: cyl(tv(p - JX * w / 2), tv(p + JX * w / 2), r, 'black_paint', 28, bevel=.0015)
def flat(a, b, x, w=.014, th=.003, bend=0., m='black_paint'):       # flat link between two pins in the plane x = const
    a, b = A(a), A(b); c = (a + b) / 2; d = unit((b - a) * A((0, 1, 1))); n = A((0, -d[2], d[1])); mid = c + n * bend; P = smooth_path([tv(a), tv(a * .35 + mid * .65 if bend else c * .5 + a * .5), tv(b * .35 + mid * .65 if bend else c * .5 + b * .5), tv(b)], 5)
    P = [A((x, p.y, p.z)) for p in P]; return [sweep(P, [(-w / 2, -th / 2), (w / 2, -th / 2), (w / 2, th / 2), (-w / 2, th / 2)], (1, 0, 0), m), *[cyl((x - th / 2 - .0003, p[1], p[2]), (x + th / 2 + .0003, p[1], p[2]), w * .62, m, 24, bevel=.0006) for p in (a, b)]]
both('gl_top_rail_front', rail(P_H + A((0, -.004, 0)), P_C + A((0, -.012, 0))), obox(P_H + A((-.018, .022, .006)), (.060, .046, .010), (1, 0, 0), (0, 1, 0), 'black_paint', .003), boss(P_C), *[screw(P_H + A((-.030, y, .0005)), (0, 0, -1), .0045, 'zinc_yellow') for y in (.010, .034)])
both('gl_top_rail_rear', rail(P_C + A((0, .013, 0)), P_B + A((0, -.014, 0))), boss(P_B, .015), cyl(tv(P_C - JX * .020), tv(P_C - JX * .0132), .014, 'black_paint', 28, bevel=.001))
PIL = [P_B + A((0, .004, -.013)), A((.572, 1.728, 1.060)), A((.603, 1.742, .990)), A((.632, 1.748, .910)), A((.652, 1.749, .840)), P_A + A((0, 0, .010))]
pp = [A(tuple(p)) for p in smooth_path([tv(p) for p in PIL], 6)]
both('gl_top_pillar', sweep(pp, [(x * 1.25, z * 1.15) for x, z in RP], (0, 1, 0), 'black_paint'), boss(P_A, .017, .030), cyl(tv(P_B + JX * .0135), tv(P_B + JX * .020), .015, 'black_paint', 28, bevel=.001), obox(P_B + A((0, .010, -.018)), (.024, .026, .030), (1, 0, 0), (0, 0, 1), 'black_paint', .004), boss(P_4 + A((-.006, 0, 0)), .012, .030))
both('gl_top_pin_a', pin(P_A + JX * .006, JX, .032, .006, .011)); both('gl_top_pin_b', pin(P_B - JX * .009, JX, .036, .005, .009)); both('gl_top_pin_c', pin(P_C, JX, .042, .005, .009)); both('gl_top_pin_4', pin(P_4 + A((-.008, 0, 0)), JX, .040, .0045, .008))
# bows: steel tube just under the cloth; the middle one wears a cloth sleeve
def bow(p, tmax, dip, r): return [A(tuple(q)) for q in ([(lambda q, n: q - n * (r + .0022))(top_pt(p, t), nrm(top_pt, p if p < 1 else .999, t, ref=CR)) for t in np.linspace(-tmax, tmax, 61)])]
def endpts(c, e): return [e * A((-1, 1, 1))] + [c[0]] + c[1:-1] + [c[-1]] + [e]
c2 = bow(PK[1], .60, 0, .0085); e2 = P_C + A((-.012, .016, .016)); c3 = bow(PK[3], .62, 0, .0095); e3 = P_B + A((-.010, .012, .018)); c4 = bow(1, .66, 0, .0095); c4 = [p - A((0, .006, .003)) for p in c4]
def tb_(c, mids, r, m='black_paint'):
    P = [m_ * A((-1, 1, 1)) for m_ in mids[::-1]] + c + mids; return tube(smooth_path([tv(p) for p in P[:len(mids) + 1]], 6)[:-1] + [tv(p) for p in c[1:-1]] + smooth_path([tv(p) for p in P[-len(mids) - 1:]], 6), r, m, 18)
part('gl_top_bow_2', tb_(c2, [e2], .0085), *[x for s in (-1, 1) for x in (cyl(tv(e2 * A((s, 1, 1)) - JX * .012), tv(e2 * A((s, 1, 1)) + JX * .012), .011, 'black_paint', 20, bevel=.001), obox((e2 + P_C) / 2 * A((s, 1, 1)) + A((0, 0, .002)), (.014, .020, .026), (1, 0, 0), (0, 0, 1), 'black_paint', .003))])
part('gl_top_bow_3', tb_(c3, [e3], .0095), *[x for s in (-1, 1) for x in (obox((e3 * .5 + P_B * .5) * A((s, 1, 1)) + A((0, 0, .002)), (.020, .026, .030), (1, 0, 0), (0, 0, 1), 'black_paint', .004),)])
m4 = [A((.578, 1.838, 1.075)), A((.598, 1.800, 1.035)), P_4 + A((-.026, .002, .003))]
part('gl_top_bow_4', tb_(c4, m4, .0095), *[cyl(tv((P_4 + A((-.030, 0, 0))) * A((s, 1, 1)) - JX * .006), tv((P_4 + A((-.030, 0, 0))) * A((s, 1, 1)) + JX * .006), .012, 'black_paint', 20, bevel=.001) for s in (-1, 1)])
def clip_(r):           # curled sheet strip that grips the hem sewn to the cloth
    o = [(math.cos(t), math.sin(t)) for t in np.linspace(math.radians(70), math.radians(-215), 22)]; return [(a * (r + .0016), b * (r + .0016)) for a, b in o] + [(a * (r + .0006), b * (r + .0006)) for a, b in o[::-1]]
for i, (c, r, w) in ((2, (c2, .0085, .46)), (3, (c3, .0095, .46))): part(f'gl_top_bow_clamp_{i}', sweep([p for p in c if abs(p[0]) < w], clip_(r), (0, 0, 1), 'steel_dark'))
part('gl_top_bow_velcro', sweep([p for p in c4 if abs(p[0]) < .42], clip_(.0098), (0, 0, 1), 'cloth_seat'))
# control links
L1a, L1b = P_A + A((0, .004, .088)), P_B + A((0, .024, -.050)); L2a, L2b = P_B + A((0, -.030, -.040)), P_C + A((0, -.040, -.022))
both('gl_top_link_rear', *flat(L1a, L1b, .600, .015, .0032, -.016), pin(A((.606, *L1a[1:])), JX, .016, .004, .007), pin(A((.587, *L1b[1:])), JX, .018, .004, .007), obox(A((.578, L1b[1] - .012, L1b[2] + .006)), (.026, .042, .010), (1, 0, 0), (0, 1, .2), 'black_paint', .003), cyl(A((.601, *L1a[1:])), A((.634, *L1a[1:])), .0075, 'black_paint', 20, bevel=.001))
both('gl_top_link_front', *flat(L2a, L2b, .518, .013, .0032, -.022), pin(A((.524, *L2a[1:])), JX, .018, .0035, .0065), pin(A((.524, *L2b[1:])), JX, .018, .0035, .0065), obox(A((.532, L2a[1] + .008, L2a[2] + .020)), (.008, .018, .046), (1, 0, 0), (0, 0, 1), 'black_paint', .002), obox(A((.532, L2b[1], L2b[2] + .010)), (.008, .018, .022), (1, 0, 0), (0, 0, 1), 'black_paint', .002))
# foot on the body
fb_ = P_A + A((.017, .012, -.040))
both('gl_top_foot', plate(round_poly([(-.050, -.060), (.055, -.060), (.060, .010), (.020, .056), (-.030, .058), (-.050, .010)], .012, 5), .004, tv(fb_), (0, 1, 0), (0, 0, 1), [(-.012, .040, .0062)], 'black_paint', .001), plate(round_poly([(-.050, -.060), (.055, -.060), (.055, -.044), (-.050, -.044)], .004, 3), .004, tv(fb_ + A((.008, 0, 0))), (0, 1, 0), (0, 0, 1), [], 'black_paint', .001), *[bolt(tv(fb_ + A((-.002, y, z))), (-1, 0, 0), .008, .020) for y, z in ((-.035, -.045), (.038, -.045), (.040, -.004))])
# seals on the frame: they follow the edge of the side glass
def fseal(P, N): return [sweep(P, [(-.012, -.0115), (.012, -.0115), (.013, -.005), (.009, .003), (.0065, .0095), (.001, .0118), (-.004, .0095), (-.008, .003), (-.013, -.004)], N, 'rubber'), sweep([p - unit(n) * .0125 for p, n in zip(P, N)], [(-.0105, -.0012), (.0105, -.0012), (.0105, .0012), (-.0105, .0012)], N, 'black_paint')]
def gl_line(a, b, n, o=-.0158): return [GP(*(A(a) + (A(b) - A(a)) * i / n), o) for i in range(n + 1)]
sf = gl_line((HY1 + .022, 1.1085), (P_C[1] - .002, 1.1100), 12); sr = gl_line((P_C[1] + .001, 1.1100), (1.662, 1.1035), 12)
cor = [(1.664, 1.1030), (1.690, 1.096), (1.708, 1.080), (1.716, 1.055), (1.722, 1.000), (1.727, .930), (1.733, .880), (1.738, .838)]; sp = [GP(p.y, p.z, -.0158) for p in smooth_path([(0, *q) for q in cor], 5)]
gn = lambda P: [GN(p[1], p[2]) for p in P]
both('gl_top_seal_front', *fseal(sf, gn(sf))); both('gl_top_seal_rear', *fseal(sr, gn(sr))); both('gl_top_seal_pillar', *fseal(sp, gn(sp)))
# side tension cable in the hem of the cloth, spring at its rear end
ca = [top_pt(p, .975) - nrm(top_pt, p, .97, ref=CR) * .0042 for p in np.linspace(.012, .60, 40)]; cbk = [GP(1.700, 1.085, .0050), GP(1.724, 1.030, .0040), GP(1.730, .960, .0040)]
cw = [tv(p) for p in ca] + [tv(p) for p in cbk]; e_ = cbk[-1]; e1 = GP(1.734, .905, .0040)
both('gl_top_cable', tube(cw, .0011, 'steel', 8), cyl(tv(ca[0]), tv(ca[0] + unit(ca[1] - ca[0]) * .010), .0026, 'zinc', 12, bevel=.0005), ring(tv(ca[0] - unit(ca[1] - ca[0]) * .003), (0, 0, 1), .0055, .0028, .0016, 'zinc', 20), spring(tv(e_), tv(e1), .0040, .0009, 14, 'steel', 6), ring(tv(e1 + unit(e1 - e_) * .004), (1, 0, 0), .0048, .0026, .0014, 'zinc', 18))
gd_ = GP(1.722, 1.045, -.022)
both('gl_top_cable_guide', lathe([(-.004, 0), (-.004, .013), (-.002, .0135), (0, .0105), (.002, .0135), (.004, .013), (.004, 0)], tv(gd_ + A((0, -.010, 0))), tv(GN(1.722, 1.045)), 28, 'natural_plastic'), pin(gd_ + A((-.004, -.010, 0)), GN(1.722, 1.045), .016, .003, .006))
ST_ = P_A + A((-.022, .016, .100))
both('gl_top_open_stopper', obox(ST_, (.026, .034, .040), (1, 0, 0), (0, 1, 0), 'rubber', .006), obox(ST_ + A((.006, -.018, 0)), (.030, .003, .044), (1, 0, 0), (0, 1, 0), 'black_paint', .001), bolt(tv(ST_ + A((-.0132, -.004, 0))), (-1, 0, 0), .006, .012))
both('gl_top_end_plate', plate(round_poly([(-.030, -.022), (.034, -.022), (.034, .012), (.010, .024), (-.030, .024)], .006, 4), .002, tv(GP(1.772, .800, -.012)), (0, 1, 0), (0, 0, 1), [(.018, .000, .004), (-.012, .008, .004)], 'black_paint', .0005), obox(GP(1.772, .780, -.028), (.034, .062, .002), (1, 0, 0), (0, 1, 0), 'black_paint', .0006), *[lathe([(0, 0), (0, .0045), (.0012, .0040), (.0022, .002), (.0024, 0)], tv(GP(1.772 + a, .800 + b, -.011)), (1, 0, 0), 14, 'zinc') for a, b in ((.018, .0), (-.012, .008))], screw(GP(1.785, .781, -.030), (0, 0, 1), .005))

# ==== latches ====
def latch():
    L = LATCH; b = hs(L[0], .040); y0 = b[1]; z0 = b[2]; x = L[0]; pv = A((x, y0 - .012, z0 - .013))
    ol = round_poly([(-.026, -.036), (.026, -.036), (.026, .026), (.012, .040), (-.012, .040), (-.026, .026)], .008, 5)
    base = [plate(ol, .005, (x, y0, z0 - .0024), (1, 0, 0), (0, 1, 0), [], 'black_paint', .0015), *[obox((x + s * .017, y0 - .012, z0 - .011), (.006, .030, .018), (1, 0, 0), (0, 1, 0), 'black_paint', .002) for s in (-1, 1)], *[screw((x + s * .016, y0 + .020, z0 - .0049), (0, 0, -1), .0050, 'zinc_yellow') for s in (-1, 1)], cyl((x - .022, *pv[1:]), (x + .022, *pv[1:]), .0040, 'zinc', 14, bevel=.0005)]
    pad = []; pl_ = A((x, pv[1] + .052, pv[2] - .006)); sc = [(k, h) for k, h in ((.90, .006), (.98, .004), (1.0, .000), (.98, -.0045), (.90, -.0085), (.70, -.0105))]
    ov = [(.0200 * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)), .050 * math.copysign(abs(math.sin(t)) ** .75, math.sin(t))) for t in [TAU * k / 44 for k in range(44)]]
    lever = [loft([[(pl_[0] + a * k, pl_[1] + b_ * (1 - (1 - k) * .45), pl_[2] + h + .004) for a, b_ in ov] for k, h in sc], 'black_plastic'), cyl((x - .0130, *pv[1:]), (x + .0130, *pv[1:]), .0088, 'black_plastic', 24, bevel=.001), obox((x, pv[1] + .010, pv[2] - .002), (.022, .026, .010), (1, 0, 0), (0, 1, 0), 'black_plastic', .003), obox((x, pv[1] + .030, pv[2] - .0135), (.013, .020, .004), (1, 0, 0), (0, 1, 0), 'black_plastic_gloss', .0015), cyl((x - .011, pv[1] - .006, pv[2] + .003), (x + .011, pv[1] - .006, pv[2] + .003), .0030, 'zinc', 12)]
    hk = [A((x, pv[1] - .006, pv[2] + .003)), A((x, pv[1] - .024, pv[2] + .001)), A((x, pv[1] - .058, pv[2] - .001)), A((x, pv[1] - .078, pv[2] + .001)), A((x, pv[1] - .083, pv[2] + .010))]
    hook = [cyl(tv(hk[0] - JX * .0075), tv(hk[0] + JX * .0075), .0060, 'zinc', 20, bevel=.001), cyl(tv(hk[0]), tv(hk[1]), .0040, 'zinc', 14), nut(tv(hk[1] + A((0, .004, 0))), (0, -1, 0), .007, 'zinc'), sweep([A(tuple(p)) for p in smooth_path([tv(q) for q in hk[1:]], 6)], rp(.012, .0055, .0018), (0, .3, 1), 'zinc')]
    st = hk[-1] + A((0, .001, .003)); striker = [plate(round_poly([(-.024, -.016), (.024, -.016), (.024, .016), (-.024, .016)], .006, 4), .0030, tv(st + A((0, -.010, .0105))), (1, 0, 0), (0, 1, .10), [], 'zinc', .0008), cyl(tv(st + A((-.012, .0045, .0))), tv(st + A((.012, .0045, .0))), .0030, 'zinc', 12), *[obox(st + A((s * .0125, .001, .005)), (.003, .014, .014), (1, 0, 0), (0, 1, 0), 'zinc', .0008) for s in (-1, 1)], *[screw(st + A((s * .0185, -.018, .0088)), (0, -.1, -1), .0040, 'zinc_yellow') for s in (-1, 1)]]
    return base, lever, hook, striker, pv
base, lever, hook, striker, LPV = latch()
both('gl_top_latch_base', *base); both('gl_top_latch_lever', *lever); both('gl_top_latch_hook', *hook); both('gl_top_striker', *striker)

# ==== other seals of the body ====
def loop(P, n): return [A(tuple(q)) for q in smooth_path([tv(p) for p in P], n, True)]
_ts, _te = [A(skin.CURVES[k]) for k in ('trunk_s', 'trunk_e')]; _te = _te[_te[:, 0] < .47]; _ts = _ts[(_ts[:, 1] > 2.45) & (_ts[:, 1] < 2.90)]
_ey, _ez = [np.polyfit(_te[:, 0] ** 2, _te[:, i], 3) for i in (1, 2)]; _sx, _sz = np.polyfit(_ts[:, 1], _ts[:, 0], 2), np.polyfit(_ts[:, 1], _ts[:, 2], 3)      # both edges of the lid as smooth curves
_c = [A((x, np.polyval(_ey, x * x) + .022, np.polyval(_ez, x * x) - .026)) for x in np.linspace(0, .40, 9)]; _s = [A((np.polyval(_sx, y) - .026, y, np.polyval(_sz, y) - .026)) for y in np.linspace(2.51, 2.83, 9)]
_w = [A((_s[-1][0] - .012, 2.868, _s[-1][2] - .008)), A((_s[-1][0] - .045, 2.893, _s[-1][2] - .012))] + [A((x, 2.905 + .012 * (1 - (x / .40) ** 2), _s[-1][2] - .012)) for x in (.38, .25, .12, 0)]
_tq = _c + [A((_s[0][0] - .030, _c[-1][1] + .010, (_c[-1][2] + _s[0][2]) / 2)), A((_s[0][0] - .004, _c[-1][1] + .036, _s[0][2]))] + _s + _w
tq = loop(_tq[:-1] + [_tq[-1]] + [p * A((-1, 1, 1)) for p in _tq[-2:0:-1]], 4)
part('gl_seal_trunk', sweep(tq, [(-.006, -.010), (.004, -.010), (.004, 0), (.009, .002), (.011, .008), (.007, .013), (0, .013), (-.004, .008), (-.006, 0)], (0, 0, 1), 'rubber', True))
_cw = A(skin.CURVES['cowl']); _cp = {i: np.polyfit(_cw[:, 0] ** 2, _cw[:, i], 2) for i in (1, 2)}; cy = lambda x, i: float(np.polyval(_cp[i], x * x)); cx = np.linspace(-.60, .60, 50); cs_ = lambda x, dz=0: A((x, cy(x, 1) - .022, cy(x, 2) - .024 + dz))
part('gl_seal_cowl', sweep([cs_(x) for x in cx], [(-.010, -.008), (.010, -.008), (.010, -.004), (.004, -.002), (.007, .006), (.002, .011), (-.004, .008), (-.004, -.002), (-.010, -.004)], (0, 0, 1)), *[cyl(tv(cs_(x, -.016)), tv(cs_(x, -.006)), .004, 'white_plastic', 10) for x in np.linspace(-.54, .54, 7)])

# ==== tow hooks, licence plate ====
def hook_(c, d, u):
    c, d, u = A(c), unit(d), unit(u); s = np.cross(d, u); P = [c - d * .085 - s * .013, c - d * .045 - s * .013, c - d * .020 - s * .0175] + [c + (-s * math.cos(t) + d * math.sin(t)) * .0185 for t in np.linspace(.05, math.pi - .05, 12)] + [c - d * .020 + s * .0175, c - d * .045 + s * .013, c - d * .085 + s * .013]
    return [tube([tv(p) for p in P], .0055, 'steel_dark', 16), obox(c - d * .070 + u * .0065, (.060, .042, .004), d, s, 'steel_dark', .001), bolt(tv(c - d * .062 + u * .0085), tv(u), .010, .020), bolt(tv(c - d * .084 + u * .0085), tv(u), .010, .020)]
both('gl_tow_hook_front', *hook_((.330, -.640, .345), (0, -1, 0), (0, 0, -1))); part('gl_tow_hook_rear', *hook_((.270, 2.985, .255), (0, 1, -.1), (0, 0, 1)))
_ry = [skin.rear_y(0., z) for z in (.56, .70)]; PC, PU, PV = A((0, max(_ry) + .004, .628)), A((-1., 0, 0)), unit((0, (_ry[1] - _ry[0]) / .14, 1)); PW = np.cross(PU, PV)      # faces the rear
pw, ph = .3048, .1524
pl0 = plate(round_poly([(-pw / 2, -ph / 2), (pw / 2, -ph / 2), (pw / 2, ph / 2), (-pw / 2, ph / 2)], .012, 6), .0010, tv(PC), tv(PU), tv(PV), [round_poly([(s * .0889 - .0085, t * .0605 - .0035), (s * .0889 + .0085, t * .0605 - .0035), (s * .0889 + .0085, t * .0605 + .0035), (s * .0889 - .0085, t * .0605 + .0035)], .0034, 4) for s in (-1, 1) for t in (-1, 1)], 'label_white', .0003)
part('gl_licence_plate', pl0, sweep([PC + PU * a + PV * b + PW * .0006 for a, b in round_poly([(-pw / 2 + .004, -ph / 2 + .004), (pw / 2 - .004, -ph / 2 + .004), (pw / 2 - .004, ph / 2 - .004), (-pw / 2 + .004, ph / 2 - .004)], .010, 6)], circ(.0009, 8), tuple(PW), 'label_white', True), text('MX5 1996', tv(PC + PW * .0007 - PV * .004), .060, tv(PU), tv(PV), .0006, 'gauge_face'), text('SAMPLE PLATE', tv(PC + PW * .0007 - PV * .061), .013, tv(PU), tv(PV), .0003, 'wire_L'))
part('gl_licence_plate_screws', *[screw(PC + PU * s * .0889 + PV * .0605 + PW * .0006, PW, .0065, 'zinc', .018) for s in (-1, 1)])
export('glass')
