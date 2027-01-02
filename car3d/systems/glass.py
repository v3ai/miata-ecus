"""Glass, soft top, seals, mirrors, visors, tow hooks, licence plate of the 1996-97 car. Ids start with gl_.
First part: pure geometry (numpy only), so that pivots in the records can be computed from the same numbers. Second part: the pieces."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from hard import *
import skin
A = np.array; YEAR = int(os.environ.get('CAR_YEAR') or 1996)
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
WS_C0, WS_C1, WS_BASE, WS_TOP = skin.WS_C0, skin.WS_C1, skin.WS_BASE, skin.WS_TOP; GLASS_UP = float(np.linalg.norm(WS_TOP - WS_BASE))
def WS(u, v, off=0.): return skin.WS(u, v, off)
def WSN(u, v): return skin.ws_normal(u, v)
_U, _V = [g.reshape(-1) for g in np.meshgrid(np.linspace(-1.03, 1.03, 261), np.linspace(-.05, 1.03, 141))]; _G = skin.WS(_U, _V)
def on_glass(p):
    """(u, v) of the point of the glass nearest to p."""
    i = int(((_G - p) ** 2).sum(1).argmin()); u, v = float(_U[i]), float(_V[i])
    for _ in range(4):
        q = WS(u, v); a, b = (WS(u + 1e-3, v) - q) / 1e-3, (WS(u, v + 1e-3) - q) / 1e-3; d = np.linalg.lstsq(np.stack([a, b], 1), A(p) - q, rcond=None)[0]; u += d[0]; v += d[1]
    return u, v
# the painted frame's inner edge from the left foot over the header to the right foot; for each point: place on the glass, direction inwards along the glass, normal, height of the paint above the glass
_E = np.vstack([S_WS[:-1], S_WS[::-1] * (-1, 1, 1)]); _d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_E, axis=0), axis=1))]; ED_L = _d[-1]; ED = smooth(np.stack([np.interp(np.linspace(0, ED_L, 221), _d, _E[:, i]) for i in range(3)], 1), 5)
_uv = [on_glass(p) for p in ED]; ED_G, ED_N = A([WS(*q) for q in _uv]), A([WSN(*q) for q in _uv]); _t = np.gradient(ED, axis=0); ED_S = A([unit(np.cross(n, t)) for n, t in zip(ED_N, _t)]); ED_S *= 1 if ED_S[110][1] < 0 else -1; ED_H = np.einsum('ij,ij->i', ED - ED_G, ED_N)
ED_W = np.interp(np.abs(np.linspace(-1, 1, 221)), [0, .16, .30, .42, 1], [.0085, .0085, .0125, .0140, .0140])       # width of the black moulding: from close-ups, 6 to 9 mm along the header, 13 to 16 mm in the corner and on the post
def ws_ring(k, kb, r=.030, n=150, m=60):
    """Closed outline on the glass in (u, v): k metres inside the paint's edge at the sides and above, kb metres above the glass's lower edge."""
    q = A([on_glass(g + s * k) for g, s in zip(ED_G, ED_S)]); vb = kb / GLASS_UP; q = q[q[:, 1] > vb + .002]; w = A((WS_C0[0], GLASS_UP)); q = q * w; lo = lambda c, d: A((c[0] + (c[0] - d[0]) * (c[1] - vb * w[1]) / (d[1] - c[1]), vb * w[1])); L, R = lo(q[0], q[4]), lo(q[-1], q[-5])
    def bend(c, a, b): a, b = unit(a - c) * r, unit(b - c) * r; return [c + a * (1 - t) ** 2 + b * t ** 2 for t in np.linspace(0, 1, 9)]
    q = q[(np.linalg.norm(q - L, axis=1) > r) & (np.linalg.norm(q - R, axis=1) > r)]; c1, c2 = bend(R, q[-1], L), bend(L, R, q[0]); up = A([c2[4 + i] for i in range(5)] + list(q) + c1[:5]); dn = A(c1[4:] + c2[:5])
    def ev(P, n): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, d[-1], n + 1)[:-1], d, P[:, i]) for i in (0, 1)], 1)
    return [tuple(p) for p in np.vstack([ev(up, n), ev(dn, m)]) / w]

# ---- soft top. t: 0 = centre line, 1 = lower edge. Stations p from the header (0) to the rear bow's seam (1)
TK = [0, .20, .40, .55, .68, .78, .90, 1]; SEAM_T = .55
def edge(y, z, o=.013): return tuple(GP(y, z, o))
def _st(yc, ye, zc, k, tail):
    f = lambda x: (x, yc + (ye - yc) * (x / .59) ** 2.2, zc - k * x * x); return [f(0.), f(.17), f(.34), f(.47)] + tail
HY0, HY1 = HDY[0] + .009, HDY[0] + HDY[1] + .009; HZ0, HZK = HDZ[0] + .002, -HDZ[1]        # front edge of the fabric: centre, side
PK = [0, .30, .50, .62, .80, 1]
STN = [_st(HY0, HY1, HZ0, HZK, [(.545, HY1 - .008, HZ0 - HZK * .297 - .016), edge(HY1 - .004, 1.131, .009), edge(HY1 - .007, 1.121, .012), edge(HY1 - .014, 1.106, .012)]),
       _st(1.470, 1.478, 1.2215, .165, [(.548, 1.477, 1.164), edge(1.478, 1.142, .016), edge(1.478, 1.124, .017), edge(1.478, 1.104)]),
       _st(1.620, 1.640, 1.2215, .165, [(.553, 1.640, 1.162), edge(1.650, 1.138, .017), edge(1.655, 1.120, .018), edge(1.660, 1.102)]),
       _st(1.720, 1.720, 1.2185, .165, [(.560, 1.722, 1.156), edge(1.722, 1.130, .017), edge(1.722, 1.102, .018), edge(1.722, 1.066)]),
       _st(1.805, 1.798, 1.208, .170, [(.575, 1.795, 1.143), edge(1.788, 1.098, .020), edge(1.772, .970, .020), edge(1.752, belt_z(1.73) + .010, .016)]),
       _st(1.885, 1.872, 1.190, .155, [(.566, 1.867, 1.112), edge(1.852, 1.030, .012), edge(1.826, .930, .010), edge(1.806, float(np.interp(1.806, S_DECK[::-1][:, 1][::-1], S_DECK[::-1][:, 2][::-1])) + .004, .014)])]
if YEAR >= 1999:      # the later top is stretched tight; heights from a level side photo whose camera was worked out from the door, the arches and the lamps: level from just behind the header to the third bow, then lower at the rear bow, which is flatter across
    STN[3] = _st(1.720, 1.720, 1.2160, .158, STN[3][4:]); STN[4] = _st(1.805, 1.798, 1.1895, .115, STN[4][4:]); STN[5] = _st(1.885, 1.872, 1.1710, .100, STN[5][4:])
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
    if YEAR >= 1999: q[2] += fade * (.0080 * r(.075, .045) + .0060 * r(.17, .095) + .0010 * r(.30, .022) + .0012 * r(.62, .024) - .0010 * r(.46, .080) - .0010 * r(.81, .070))
    else: q[2] += fade * (.0034 * r(.30, .022) + .0040 * r(.62, .024) - .0055 * r(.15, .085) - .0050 * r(.46, .080) - .0055 * r(.81, .090))                    # bows press up, the cloth hangs a little between
    if a > .55: q[0] += .0030 * r(.64 + .10 * (a - .55), .030) * math.sin(math.pi * min(1, (a - .55) / .42)); q[0] += .0022 * math.sin(p * 46 + a * 9) * math.exp(-((p - .55) / .16) ** 2) * math.sin(math.pi * min(1, (a - .55) / .42)) + .0016 * math.sin(p * 60 - a * 14) * math.exp(-((p - .05) / .08) ** 2) * math.sin(math.pi * min(1, (a - .55) / .42))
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
    if YEAR >= 1999: k = min(1, max(0, (a - .22) / .30)); s2 = 1 - abs(2 * min(1, max(0, q)) - 1) ** 4; p = p - n * (.0170 * (1 - k * k * (3 - 2 * k)) * s2 - .0012 * s * k)      # the heavy pane hangs a little inside the two seams beside it, which are stretched straight from the rear bow to the body: from the side they are the outline, as on the photo
    else: p = p - n * s * (.0070 - .004 * min(1, a / .5))
    p = p + n * s * .0022 * math.sin(31 * a + 3 * q) * min(1, max(0, (a - .5) / .15)) * min(1, (1 - a) / .1)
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
P_A = A((.655, 1.748, .800)); P_B = A((.556, 1.706, 1.112)); P_C = A((.545, 1.530, 1.138)); P_H = A((.536, HY1 + .006, 1.130)); P_4 = A((.612, 1.762, 1.000))
X_ = A((1., 0, 0)); H_SUM, H_TURN = (3.445, 1.992), -176.0      # folded, the header bar and the cloth on it lie upside down: the front rail's end P_H comes to H_SUM - P_H, turned by H_TURN
def _joint():
    """Folded place of joint B: where the pillar's circle round A meets the rear rail's circle round the folded C, the point farther back."""
    a, b, c = P_A[1:], P_B[1:], P_C[1:]; h_ = P_H[1:]; k_ = math.radians(H_TURN); v_ = c - h_; cf = A(H_SUM) - h_ + A((v_[0] * math.cos(k_) - v_[1] * math.sin(k_), v_[0] * math.sin(k_) + v_[1] * math.cos(k_))); r1, r2, d = math.dist(a, b), math.dist(b, c), math.dist(cf, a); q = (r1 * r1 - r2 * r2 + d * d) / 2 / d; h = math.sqrt(r1 * r1 - q * q); u = (cf - a) / d; n = A((-u[1], u[0])); bf = max((a + u * q + n * h, a + u * q - n * h), key=lambda v: v[0])
    an = lambda v: math.degrees(math.atan2(v[1], v[0])); w = lambda x: (x + 180) % 360 - 180; return bf, w(an(bf - a) - an(b - a)), w(an(cf - bf) - an(c - b))
_bf, F_PILLAR, _rr = _joint(); F_REAR = _rr - F_PILLAR; F_FRONT = H_TURN - _rr; F_BOW4 = -51.0 - F_PILLAR      # degrees from shut to folded: pillar on the body, rear rail on the pillar, front rail on the rear rail, rear bow on the pillar
# the cloth folds in pieces. The second one slides under the first, inside up; the middle and rear ones end the right way up below them (shift in y, z); the window lies down on the shelf
FOLD2, FOLD_M, FOLD_M2 = (3.636, 1.990), (.680, -.462), (.495, -.455); WIN_AT, WIN_DEG, WIN_BY = (0., RAIL[0][1], RAIL[0][2]), 36.0, (0., .055, -.118); WIN_Y, WIN_BACK = 2.168, (0., .264, .029)      # the window bends over at WIN_Y; its upper half then comes to lie on the lower one
P_J, T_J, P_K = .17, .55, .37      # first fold behind the header; seam between roof and sides; where the side cloth passes joint C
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
_mz = np.linspace(.70, .80, 81)
def door_z(x, y): return float(np.interp(-x, -skin.half_width(_mz * 0 + y, _mz), _mz))      # height of the door skin at x on its shoulder
MIR = A((.731, 1.096, door_z(.731, 1.096) - .002))                         # foot of the left mirror on the door
# ==== build ====
from lib import *
import bmesh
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
        fs += [(o + i, o + (i + 1) % 4, o + 4 + (i + 1) % 4, o + 4 + i) for i in range(4)] + [(o + 4, o + 5, o + 6, o + 7), (o + 3, o + 2, o + 1, o)]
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
def dens(P, m):
    o = []
    for a, b in zip(P, P[1:] + P[:1]):
        k = max(1, round(math.dist(a, b) / m)); o += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return o
wo = ws_ring(.0035, .0); wi = ws_ring(.0365, .052, .045)      # edge of the glass; inner edge of the printed black border
_c0 = np.mean(A(wi), axis=0); _mix = lambda p, q, r: (p[0] + (q[0] - p[0]) * r, p[1] + (q[1] - p[1]) * r)
glass = shell([[WS(*(_c0 + (A(p) - _c0) * r)) for p in wi] for r in [max(.02, i / 10) for i in range(11)]] + [[WS(*_mix(q, p, r)) for p, q in zip(wo, wi)] for r in np.linspace(0, 1, 6)[1:]], .0048, 'glass', (0, 1.6, .5), True, True, None, 'disc')      # with the border's own points, so that the black always stands proud of the clear
band = shell([[WS(p[0] + (q[0] - p[0]) * r, p[1] + (q[1] - p[1]) * r, .0005) for p, q in zip(wo, wi)] for r in np.linspace(0, 1, 6)], .0057, 'black_plastic_gloss', (0, 1.6, .5), True)
n0 = WSN(.80, .10); ulab = unit(WS(.82, .1) - WS(.78, .1)); vlab = unit(np.cross(n0, ulab)); lab = [text(s, tv(WS(.80, .115, .0002) - vlab * .006 * i), .0048, tv(ulab), tv(vlab), .0001) for i, s in enumerate(('MAZDA', 'LAMINATED', 'AS1'))]
part('gl_windscreen', glass, band, *lab)
w1, w2 = ws_ring(.0135, .012), ws_ring(.0245, .024)
part('gl_windscreen_seal', sweep([WS(*p, -.0094) for p in w1], [(-.006, -.004), (.006, -.004), (.005, .0040), (-.005, .0040)], [WSN(*p) for p in w1], 'rubber', True), sweep([WS(*p, -.0096) for p in w2], [(-.003, -.0035), (.003, -.0035), (.003, .0040), (-.003, .0040)], [WSN(*p) for p in w2], 'rubber', True))
part('gl_windscreen_spacers', *[x for s in (-1, 1) for x in (obox(WS(s * .453 / WS_C0[0], -.012, -.012), (.034, .018, .014), (1, 0, 0), (0, .5, .3), 'black_plastic', .002), obox(WS(s * .453 / WS_C0[0], -.022, -.004), (.026, .006, .016), (1, 0, 0), (0, .5, .3), 'black_plastic', .0015))])
# mouldings: a black strip with two ribs and a fine lip, from the paint's edge down onto the glass; it runs round both upper corners in one piece
def ws_mould(i0, i1):
    S = []
    for i in range(i0, i1 + 1):
        g, s, n, h, w = ED_G[i], ED_S[i], ED_N[i], max(.0030, ED_H[i]), ED_W[i]; f = lambda a, b: tv(g + s * a + n * b)
        S.append([f(*q) for q in ((-.0012, h - .0052), (-.0008, h - .0012), (.0006, h - .0002), (w * .26, h - .0003), (w * .33, h - .0011), (w * .40, h * .70), (w * .47, h * .74), (w * .60, h * .70), (w * .68, h * .56), (w * .74, h * .40), (w * .80, h * .44), (w * .90, .0018), (w * .985, .0011), (w, .0003), (w * .8, .0003), (w * .45, .0003), (.0050, .0003), (.0044, -.0060), (.0024, -.0060), (.0020, .0002))])
    return loft(S, 'rubber')
_c = [int(np.argmin(np.linalg.norm(ED - S_WS[k], axis=1))) for k in (int(np.argmin(abs(S_WS[:, 2] - 1.02))),)][0]; part('gl_ws_moulding_top', ws_mould(_c, 220 - _c))
_f = next(i for i in range(60) if _uv[i][1] > .012); part('gl_ws_moulding_l', ws_mould(_f, _c)); part('gl_ws_moulding_r', ws_mould(220 - _c, 220 - _f))
def ws_strip(a, b, n): Q = [(a + (b - a) * i / n, -.006) for i in range(n + 1)]; return [WS(*q, .001) for q in Q], [WSN(*q) for q in Q]
p, n = ws_strip(-1.014, 1.014, 56); part('gl_ws_moulding_bottom', sweep(p, [(-.016, -.003), (-.015, .001), (0, .0035), (.010, .003), (.014, -.003), (0, -.005)], n), *[cyl(tv(WS(u, -.004, -.006)), tv(WS(u, -.004, -.020)), .003, 'white_plastic', 10) for u in (-.9, -.6, -.3, 0, .3, .6, .9)])

# inside mirror: foot on the header, ball arm, dimming head
mb = A((0, WS_TOP[1] + .052, WS_TOP[2] - .016)); mc = A((0, WS_TOP[1] + .040, WS_TOP[2] - .108))
if YEAR < 1996: part('gl_inside_mirror_foot', obox(mb, (.052, .034, .012), (1, 0, 0), (0, 1, -.1), 'black_plastic', .004), obox(mb + (0, 0, -.004), (.078, .046, .016), (1, 0, 0), (0, 1, -.1), 'black_plastic', .006), tube([tv(q) for q in (mb + (0, -.002, -.004), mb + (0, -.012, -.030), mc + (0, .012, .022), mc + (0, .010, .004))], lambda t: .0085 - .003 * t, 'black_plastic', 16), cyl(tv(mc + (0, .002, 0)), tv(mc + (0, .012, .005)), .008, 'black_plastic', 16, bevel=.002))      # under a tray-shaped cover
else: part('gl_inside_mirror_foot', obox(mb, (.052, .034, .012), (1, 0, 0), (0, 1, -.1), 'black_plastic', .004), tube([tv(q) for q in (mb + (0, -.002, -.004), mb + (0, -.012, -.030), mc + (0, .012, .022), mc + (0, .010, .004))], lambda t: .0085 - .003 * t, 'black_plastic', 16), cyl(tv(mc + (0, .002, 0)), tv(mc + (0, .012, .005)), .008, 'black_plastic', 16, bevel=.002), screw(mb + (.017, .004, -.0055), (0, 0, -1), .004, 'black_paint'), screw(mb + (-.017, .004, -.0055), (0, 0, -1), .004, 'black_paint'))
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
    if YEAR < 1995:      # two leaves, hinged along the lower edge: the second folds down below the first
        bpy.data.objects.remove(body); nf = -unit(fw); wn = unit(np.cross(u, nf)); dn = wn if wn[2] < 0 else -wn; lf = lambda k, o: [(sc(k + .004), o - .0032), (sc(k), o - .0018), (sc(k), o + .0018), (sc(k + .004), o + .0032)]
        hy = -.0585; body = join([slab(c, u, nf, lf(0, 0), 'vinyl_dash'), slab(c + dn * .0072, u, nf, lf(.003, 0), 'vinyl_dash'), *[cyl(tv(c + nf * hy + dn * .0036 + u * (q - .035)), tv(c + nf * hy + dn * .0036 + u * (q + .035)), .0040, 'black_plastic', 14, bevel=.0008) for q in (-L * .3, L * .27)]]); c = c + dn * .0032
    rod = tube(fillet_path([tv(a + u * .02), tv(b + u * .010), tv(b + u * .030 + A((0, .012, .012)))], .012), .0038, 'steel_dark', 12); foot = lathe([(0, 0), (0, .016), (.003, .016), (.007, .011), (.010, .006), (.010, 0)], tv(b + u * .032 + A((0, .013, .017))), (0, .05, -1), 24, 'black_plastic')
    clip = [obox(a + u * .012 + A((0, .006, .006)), (.016, .014, .020), u, (0, 1, 0), 'black_plastic', .004), cyl(tv(a - u * .002), tv(a + u * .03), .0055, 'black_plastic', 14, bevel=.001)]
    ww = unit(np.cross(u, -unit(fw))); ww = ww if ww[2] < 0 else -ww; q = c + ww * .0077; lb = [obox(q + u * .05, (.105, .060, .0003), u, fw, 'label_white', 0)] + [obox(q + u * .05 + unit(fw) * (.022 - .006 * i) + ww * .0002, (.088 - .02 * (i % 3 == 2), .0014, .0002), u, fw, 'gauge_face', 0) for i in range(8)] + [obox(q + u * .05 - unit(fw) * .026 + ww * .0002, (.105, .008, .0002), u, fw, 'lens_amber', 0)]
    return [body, rod, foot, *clip, *(lb if s else [])]
part('gl_visor_l', *visor(1)); t = visor(0); part('gl_visor_r', *[(lambda m: (bpy.data.objects.remove(o), m)[1])(mirror(o, 'm')) for o in t])

# ==== seals on the windscreen frame ====
_e = np.vstack([S_HDR[::-1], S_APO[1:]]); _d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_e, axis=0), axis=1))]; OE = smooth(np.stack([np.interp(np.linspace(0, _d[-1], 170), _d, _e[:, i]) for i in range(3)], 1), 7)      # outer edge of the painted band: from the middle of the header round the corner to the foot of the post
_in = A([S_WS[((S_WS - q) ** 2).sum(1).argmin()] for q in OE]); OD = OE - _in; _t = np.gradient(OE, axis=0); _t /= np.linalg.norm(_t, axis=1)[:, None]; OD -= _t * (OD * _t).sum(1)[:, None]; OD = smooth(OD / np.linalg.norm(OD, axis=1)[:, None], 15); OD /= np.linalg.norm(OD, axis=1)[:, None]; ON = np.cross(_t, OD); ON *= np.where(ON[:, 2:] + ON[:, :1] > 0, 1, -1); OC = OE + OD * .0052 - ON * .0052
_k = int(np.argmin(abs(OE[:, 2] - 1.098) + (OE[:, 0] < .5) * 9))      # here the seal of the header ends and that of the post begins
_mx = lambda P: P[::-1] * (-1, 1, 1); hb, hn_ = np.vstack([_mx(OC[1:_k + 1]), OC[:_k + 1]]), np.vstack([_mx(ON[1:_k + 1]), ON[:_k + 1]])
lipd = [(-.0050, -.0080), (.0050, -.0080), (.0056, -.0010), (.0044, .0030), (.0012, .0048), (-.0024, .0042), (-.0050, .0010)]
part('gl_seal_header', sweep(hb, lipd, list(hn_)))
AP = [(float(y) + .004, float(np.polyval(APZ, y)) - .004) for y in np.linspace(.768, 1.190, 8)]      # front line of the quarter window frame (y, z)
def apost(o, dy=0): return [GP(a + dy, b, o) for a, b in [(float(q[0]), float(q[1])) for q in pchip(range(len(AP)), A(AP), np.linspace(0, len(AP) - 1, 34))]]
ap_n = [GN(p[1], p[2]) for p in apost(0)]
both('gl_seal_apost', sweep(OC[_k:-6], lipd, list(ON[_k:-6])), loft([[tv(OC[_k + 1] + OD[_k + 1] * (.0125 + a_ * w_) + _t[_k + 1] * (b_ * w_) + ON[_k + 1] * d_) for a_, b_ in rp(.024, .030, .005, 4)] for w_, d_ in ((.90, -.0235), (1, -.0215), (1, .0010), (.92, .0036), (.70, .0046))], 'rubber'))

# ==== side glass, left; the right side is its mirror image ====
def gl_side(out2, th, m, rings=10, **k): return disc(lambda y, z: GP(y, z), out2, th, m, rings, **k)
def slant(z): return 1.110 + .25 * (z - BELT_Z)              # centre line of the division bar: runs exactly the way the glass moves
dg = round_poly([(slant(.772) + .004, .772), (1.285, .772), (1.325, .732), (1.475, .732), (1.530, .774), (1.640, .780), (1.742, .845), (1.739, 1.060), (1.700, 1.1165), (1.45, 1.1185), (slant(1.112) + .004, 1.113)], [.006, .015, .010, .010, .015, .02, .03, .060, .040, .5, .008], 7)
gd = dens(dg, .02); g1 = gl_side(gd, .0034, 'glass', 12)
ln_ = GN(1.60, .86); mk = [text(s, tv(GP(1.60, .872 - .0065 * i, .0002)), .005, (0, 1, 0), tv(np.cross(ln_, (0, 1, 0)) * -1) if np.cross(ln_, (0, 1, 0))[2] < 0 else tv(np.cross(ln_, (0, 1, 0))), .0001) for i, s in enumerate(('MAZDA', 'TEMPERED', 'AS2'))]
both('gl_door_glass', g1, *mk)
def knob(y, z): p, n = GP(y, z), GN(y, z); return lathe([(-.014, 0), (-.014, .011), (-.0125, .013), (-.0092, .013), (-.0085, .017), (-.0045, .019), (-.0034, .019), (-.0034, .0), ], tv(p), tv(n), 28, 'natural_plastic'), lathe([(0, 0), (0, .012), (.0022, .011), (.0026, 0)], tv(p), tv(n), 24, 'black_plastic'), screw(p - n * .0139, -n, .0055, 'zinc_yellow')
both('gl_glass_knobs', *knob(1.300, .792), *knob(1.585, .792))
fr = [(slant(z) - .013, z) for z in (belt_z(1.10) + .020, 1.080)] + [(y + .028, z - .014) for y, z in [tuple(q) for q in pchip(range(len(AP)), A(AP), np.linspace(6.3, 1.2, 22))]] + [(.850, belt_z(.85) + .020)]
qg = dens(fr, .02); both('gl_quarter_glass', gl_side(qg, .0034, 'glass', 8))
qp = [GP(a, b, -.0017) for a, b in qg]; qn = [GN(a, b) for a, b in qg]
both('gl_quarter_seal', sweep(qp, [(-.006, -.0055), (.006, -.0055), (.007, 0), (.006, .0055), (-.006, .0055), (-.007, 0)], qn, 'rubber', True))
# frame: black painted, double-ridged as on the car
chan = [(-.011, -.012), (.011, -.012), (.0125, -.010), (.0125, .003), (.010, .0062), (.005, .0062), (.0035, .004), (-.0035, .004), (-.005, .0062), (-.010, .0062), (-.0125, .003), (-.0125, -.010)]
fa = apost(-.002, .014); fb = [GP(slant(z), z, -.002) for z in np.linspace(1.112, .470, 40)]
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
mz = -.030; ma = unit(dv * .9 + du * -.45); mp_ = dp(-.019, .010, mz); mo = mp_ - np.cross(dn, ma) * .010               # line of the armature, 22.5 mm beside the shaft of the worm wheel; the plug stays on its old line
mside = np.cross(dn, ma)
both('gl_window_motor', lathe([(-.0150, .006), (-.0150, .0285), (.0105, .0285), (.0115, .0275), (.0115, .0245), (.0105, .0235), (-.0105, .0235), (-.0105, .006)], tv(DRUM), tv(dn), 56, 'cast_alu', closed=True), *[obox(e - du * .012 + dn * 0, (.018, .014, .015), du, dv, 'cast_alu', .003) for e in (ex_t - du * .048, ex_b - du * .048)], lathe([(-.0135, 0), (-.0135, .024), (-.0115, .027), (.011, .027), (.0145, .025), (.0145, .010), (.0165, .009), (.0165, 0)], tv(dp(0, 0, mz)), tv(dn), 48, 'cast_alu'), cyl(tv(mo - ma * .034), tv(mo + ma * .030), .0105, 'cast_alu', 24, bevel=.002), lathe([(.026, 0), (.026, .0165), (.029, .0185), (.031, .0165), (.0315, .0165), (.080, .0165), (.084, .0145), (.086, .008), (.090, .0075), (.091, 0)], tv(mo), tv(ma), 40, 'black_paint'), obox(mo + ma * .029, (.050, .040, .004), mside, dn, 'cast_alu', .002),
     *[bolt(tv(mo + ma * .031 + mside * k), tv(ma), .004, .008, 'zinc') for k in (-.021, .021)], *[cyl(tv(dp(a, b, -.018)), tv(dp(a, b, .0145)), .0062, 'cast_alu', 18, bevel=.001) for a, b in mbolts], *[bolt(tv(dp(a, b, .0175)), tv(dn), .006, .012) for a, b in mbolts], *[obox(dp(a * .72, b * .72, -.006), (.030, .008, .014), dp(a, b, 0) - DRUM, dn, 'cast_alu', .002) for a, b in mbolts],
     tube(smooth_path([tv(mo + ma * .034 + mside * .012 - dn * .010), tv(mo + ma * .050 + mside * .030 - dn * .012), tv(mp_ + ma * .110 + mside * .034 - dn * .004)], 8), .0032, 'black_plastic', 10), obox(mp_ + ma * .120 + mside * .034 - dn * .004, (.024, .015, .011), ma, dn, 'white_plastic', .0015), *[obox(mp_ + ma * .1335 + mside * (.034 + k) - dn * .004, (.006, .002, .0008), ma, mside, 'brass', 0) for k in (-.0035, .0035)])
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
if YEAR >= 1999: dq = [p + A((0, 0, .014 * min(1, max(0, 1 - (p[2] - .285) / .08)))) for p in dq]      # the later door reaches 12 mm lower outside, the sill's tread is where it was
both('gl_seal_door', sweep([p + unit((0, *(ctr - p)[1:])) * .016 + A((-.010, 0, 0)) for p in dq], [(-.0075, -.0030), (.0075, -.0030), (.0075, .0010), (.0050, .0020), (.0075, .0070), (.0050, .0125), (-.0010, .0140), (-.0065, .0110), (-.0070, .0040)], (-1, 0, 0)), *[cyl(tv(dq[i] + unit((0, *(ctr - dq[i])[1:])) * .016 + A((-.009, 0, 0))), tv(dq[i] + unit((0, *(ctr - dq[i])[1:])) * .016 + A((.004, 0, 0))), .0028, 'white_plastic', 8) for i in range(4, len(dq) - 3, 5)])
wq = [p + A((-.034, 0, 0)) - unit((0, *(ctr - p)[1:])) * .004 for p in dq]
_low = [i for i, p in enumerate(wq) if p[2] < .350]; _iu = lambda p: unit((0, *(ctr - p)[1:]))      # none along the sill: the scuff plate covers the flange there
WELT = [(-.0065, -.0075), (-.0040, -.0085), (-.0030, .0015), (.0005, .0015), (.0015, -.0085), (.0045, -.0075), (.0050, .0020), (.0030, .0055), (-.0040, .0060), (-.0068, .0030)]
def welt_(P, e): P = smooth(dens3([*P, A(e)], .012), 5); return sweep(list(P), WELT, [_iu(p) for p in P], 'rubber')
def dens3(P, m): P = A(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = np.linspace(0, d[-1], max(2, int(d[-1] / m))); return np.stack([np.interp(x, d, P[:, k]) for k in range(3)], 1)
# front post: on the rear edge of its painted face, behind the hinges; the edge as in JOINTS.md, from the tread plate up to the windscreen post
_pe = A([(.6560, .842, .3340), (.6560, .820, .3369), (.6560, .799, .3455), (.6560, .782, .3592), (.6560, .768, .3770), (.6560, .760, .3977), (.6560, .757, .4200), (.6560, .757, .6500), (.6465, .757, .6700), (.6465, .757, .7350), (.6475, .755, .7530), (.6590, .750, .7760)])
if YEAR >= 1999: _pe = A([(.6582, .842, .3340), (.6582, .820, .3367), (.6573, .7995, .3455), (.6548, .7819, .3592), (.6501, .7684, .3770), (.6465, .7599, .3978), (.6465, .757, .4200), (.6465, .757, .7350), (.6475, .755, .7530), (.6590, .750, .7760)])
_pe = smooth(dens3(_pe, .005), 5); _pu = [_iu(p) for p in _pe]; _sx = np.sign(np.cross(_pe[40] - _pe[38], _pu[39])[0]); _pw = sweep([p + A((.00125 * _sx - .0007, 0, 0)) for p in _pe], WELT, _pu, 'rubber')
both('gl_welt', _pw, welt_(wq[_low[-1] + 1:][::-1], (.6565, 1.7005, .3460)))

# ==== door mirrors ====
mm = A((.815, 1.169, .866)); mo2 = lambda a, b, n=40: [(a * abs(math.cos(t)) ** .88 * math.copysign(1, math.cos(t)), b * (1 - .05 * math.cos(t)) * abs(math.sin(t)) ** .88 * math.copysign(1, math.sin(t))) for t in [TAU * k / n for k in range(n)]]
mu, mv = unit((1, -.05, 0)), A((0, 0, 1.)); MB, MH = .0895, .0625                       # half width, half height; mu x mv looks forward
mw = np.cross(mu, mv); mw = mw if mw[1] < 0 else -mw
def mrow(a, b, d, sh=0, up=0): return [tv(mm + mu * (x + sh) + mv * (y + up) + mw * d) for x, y in mo2(a, b)]
sh_ = [(1.0, -.018), (1.007, -.012), (1.010, -.002), (1.006, .012), (.990, .028), (.960, .042), (.905, .056), (.825, .068), (.720, .078), (.580, .0865), (.420, .0930), (.250, .0972), (.090, .0988)]      # one egg-shaped shell, measured on seven photos: 180 wide, 126 high, 117 deep
def mloft(rows, mats):
    """Closed solid from rows, with one material per band; caps take the first and last."""
    n = len(rows[0]); vs = [p for r in rows for p in r]; fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n)]; idx = [i for i in range(len(rows) - 1) for k in range(n)]; fs += [tuple(range(n))[::-1], tuple((len(rows) - 1) * n + k for k in range(n))]; idx += [0, len(rows) - 2]
    o = new('mloft', vs, fs, None); u = list(dict.fromkeys(mats)); [o.data.materials.append(mat(m)) for m in u]
    for f, i in zip(o.data.polygons, idx): f.material_index = u.index(mats[i])
    return fix_normals(o)
if YEAR >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glass_nb_mirror.py')).read(), 'glass_nb_mirror.py', 'exec'))
else:
    M_N = 56; mr = lambda a, b, d: [tv(mm + mu * x + mv * y + mw * d) for x, y in mo2(a, b, M_N)]
    m_out = [mr(MB * k, MH * k, d) for k, d in sh_]; m_in = [mr(MB * k - .0026, MH * k - .0026, d - .0026 * (d > 0)) for k, d in sh_[:-1]]; m_in[0] = mr(MB - .0026, MH - .0026, -.0180)
    house = mloft(m_out[::-1] + [mr(MB - .0008, MH - .0008, -.0192), mr(MB - .0020, MH - .0020, -.0192)] + m_in, ['paint'] * (len(m_out) - 1) + ['black_plastic'] * (len(m_in) + 2))
    def m_ell(cx, cy, z, a, b, n=48): return [tv((cx + a * math.sin(TAU * k / n), cy + b * math.cos(TAU * k / n), z)) for k in range(n)]
    neck = [(.7450, 1.0960, .7895, .0243, .0450), (.7462, 1.0966, .7935, .0240, .0438), (.7490, 1.0985, .8010, .0232, .0410), (.7540, 1.1020, .8100, .0230, .0388), (.7610, 1.1070, .8200, .0245, .0385), (.7690, 1.1120, .8310, .0275, .0395), (.7780, 1.1170, .8430, .0310, .0400)]
    nk_ = loft([m_ell(*q) for q in neck], 'paint'); nk_ = cut(nk_, [loft([mr(MB * k - .0020, MH * k - .0020, d - .0020 * (d > 0)) for k, d in sh_[:-1]], 'paint'), loft([m_ell(x, y, z + dz, a - .0060, b - .0070) for (x, y, z, a, b), dz in zip(neck, (-.004, 0, 0, 0, 0, 0, .004))], 'paint')])      # hollow: the wires run through it
    both('gl_mirror_housing', house, nk_, smooth=45)
    def foot_(k, dz=0.): return [tv((x, y, door_z(x, y) + dz)) for x, y in [(.7310 + .0312 * k * math.sin(TAU * i / 48), 1.0955 + .0555 * k * math.cos(TAU * i / 48)) for i in range(48)]]
    _ft, _fb = m_ell(.7450, 1.0960, .7888, .0246, .0454), foot_(1, .0016); mixr = lambda t, s_: [a * (1 - t) + b * t + V((a.x - .7380, (a.y - 1.0955) * .5, 0)) * s_ for a, b in zip(_fb, _ft)]
    foot = loft([foot_(.93, .0016), _fb, mixr(.18, -.05), mixr(.45, -.07), mixr(.75, -.04), mixr(.97, 0), [a.lerp(V((.7450, 1.0960, .7888)), .06) for a in _ft], [V((.7450 + (a.x - .7450) * .70, 1.0960 + (a.y - 1.0960) * .80, .7888)) for a in _ft]], 'paint')
    both('gl_mirror_base', foot, loft([foot_(1.0, -.0014), foot_(1.035, -.0004), foot_(1.035, .0008), foot_(1.0, .0015)], 'rubber'),
         lathe([(-.0010, .0095), (-.0010, .0140), (.0010, .0140), (.0010, .0095)], tv((.7450, 1.0960, .7892)), (0, 0, 1), 32, 'zinc', closed=True), *[cyl(tv(MIR + A((-.002, .004 + k, .002))), tv(MIR + A((-.008, .004 + k, -.022))), .003, 'zinc_yellow', 10) for k in (-.018, .018)], obox(MIR + A((-.0085, .004, -.018)), (.055, .018, .002), (0, 1, 0), (1, 0, -.3), 'zinc', .0006), nut(tv(MIR + A((-.0088, -.014, -.0195))), (-.3, 0, -1), .006), nut(tv(MIR + A((-.0088, .022, -.0195))), (-.3, 0, -1), .006))
    both('gl_mirror_glass', loft([mrow(MB * k, MH * k * .985, d) for k, d in ((.925, -.0135), (.93, -.0125), (.93, -.0115), (.925, -.0105))], 'reflector'), loft([mrow(MB * k, MH * k * .985, d) for k, d in ((.925, -.0104), (.94, -.0095), (.93, -.0070), (.40, -.0065))], 'black_plastic'))
    W1, W2 = A((.7560, 1.1020, .8120)), A((.7450, 1.0970, .7895))      # the wires' way through the neck
bc = mm + mw * .010
MS = .85 if YEAR >= 1999 else 1      # the later shell is shallower: a smaller drive
def mp(a, b, d): return mm + mu * (a * MS) + mv * (b * MS) + mw * (d * MS)
if YEAR < 1993:      # set by hand: only the ball joint behind the glass
    both('gl_mirror_actuator', loft([mrow(a, b, d) for a, b, d in ((.030, .030, .002), (.034, .034, .004), (.034, .034, .007), (.030, .030, .009))], 'natural_plastic'), lathe([(0, 0), (0, .008), (.004, .0085), (.006, .0065), (.0085, .0055), (.0085, 0)], tv(mp(0, 0, .003)), tv(-mw), 24, 'natural_plastic'), lathe([(.006, 0), (.006, .017), (.020, .014), (.034, .012), (.034, 0)], tv(mp(0, 0, 0)), tv(mw), 28, 'black_plastic'), *[screw(mp(a, b, .0015), -mw, .0034, 'zinc') for a, b in ((-.024, -.012), (.024, -.012), (0, .026))])
else: both('gl_mirror_actuator', loft([mrow(a, b, d) for a, b, d in ((.030, .030, .002), (.034, .034, .004), (.035, .035, .022), (.032, .032, .025))], 'natural_plastic'), lathe([(0, 0), (0, .008), (.004, .0085), (.006, .0065), (.0085, .0055), (.0085, 0)], tv(mp(0, 0, .003)), tv(-mw), 24, 'natural_plastic'), obox(mp(0, 0, .030), (.060, .046, .003), mu, mv, 'black_plastic', .001), *[screw(mp(a, b, .0015), -mw, .0034, 'zinc') for a, b in ((-.024, -.012), (.024, -.012), (0, .026))],
     *[cyl(tv(mp(a * .9, b * .9, .031)), tv(mp(a * 1.55, b * 1.55, .045)), .004, 'black_plastic', 10) for a, b in ((-.022, 0), (.022, 0))], tube(smooth_path([tv(mp(-.010, -.024, .024)), tv(mp(-.020, -.040, .034)), tv(W1), tv(W2), tv(MIR + A((.004, .004, .002))), tv(MIR + A((-.012, .012, -.050)))], 8), .0028, 'black_plastic', 10), obox(MIR + A((-.013, .012, -.060)), (.016, .020, .010), (0, 1, 0), (0, 0, 1), 'white_plastic', .0015))
def jack(a, b): return [lathe([(-.009, 0), (-.009, .0022), (-.006, .0034), (-.003, .0022), (.012, .0022), (.012, 0)], tv(mp(a, b, .0045)), tv(mw), 16, 'white_plastic'), gear(tv(mp(a, b, .0125)), tv(mw), 18, .0062, .003, .0018, material='white_plastic')]
def tiny(a, b, sx): return [lathe([(0, 0), (0, .0052), (.001, .0058), (.019, .0058), (.020, .0052), (.020, .0015), (.026, .0015), (.026, 0)], tv(mp(a, b, .0165)), tv(mu * sx), 20, 'zinc'), cyl(tv(mp(a + sx * .0205, b, .0165)), tv(mp(a + sx * .0255, b, .0165)), .0024, 'brass', 12)]
if YEAR >= 1993: both('gl_mirror_motor_tilt', *jack(0, -.021), *tiny(-.024, -.013, 1)); both('gl_mirror_motor_pan', *jack(.021, 0), *tiny(-.006, .012, 1))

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
def roof(p0, p1, n, t0=-1., t1=1., m=34): return shell([[top_pt(p, t) for t in np.linspace(t0, t1, max(8, int(m * (t1 - t0))) + 1)] for p in np.linspace(p0, p1, n + 1)], .0013, 'soft_top', CR)
def sides(p0, p1, n, h=1.):      # seam between roof and side, turned hem along the side window; left
    q = [(p, SEAM_T) for p in np.linspace(p0, p1, n)]; return [ridge(top_pt, q, .012), *seam(top_pt, q, k=(-.003,)), *(hem([(p, .9995) for p in np.linspace(p0, min(p1, h), n)]) if p0 < h else [])]
pl = lambda p, a: [(p, t) for t in np.linspace(-a, a, 60)]
fold_ = [top_pt(0, t) + A((0, .0015, -.0010)) for t in np.linspace(-.985, .985, 70)]
_f = sides(0, P_J, 20); part('gl_top_cloth_front', roof(0, P_J, 9), *[mirror(copy(o, 'm_'), 'n_') for o in _f], *_f, sweep(fold_, rp(.0055, .0045, .002, 3), [A((0, -.2, 1))] * 70, 'soft_top'))
part('gl_top_cloth_front_2', roof(P_J, SP, 9, -T_J, T_J), ridge(top_pt, pl(SP - .004, .53), .016, .0008))
q1 = lambda a, b, n=70: [(1 - .0035, t) for t in np.linspace(a, b, n)]
part('gl_top_cloth_mid', roof(SP, PK[3], 16, -T_J, T_J), ridge(top_pt, pl(PK[3] - .009, .53), .016, .0008))
part('gl_top_cloth_mid_2', roof(PK[3], 1, 24, -T_J, T_J), ridge(top_pt, q1(-T_J, T_J), .013), *seam(top_pt, q1(-T_J, T_J), k=(.0025, -.0025)))
both('gl_top_cloth_side_front', roof(P_J, P_K, 12, T_J, 1.), *sides(P_J, P_K, 26)); both('gl_top_cloth_side_rear', roof(P_K, PK[3], 14, T_J, 1.), *sides(P_K, PK[3], 30))
# rear cloth: window and zip are lines in (t, q)
def rf(t, q): return rear_pt(t, q)
def trap(xt, xb, q0, q1, rt, rb, m=.03):
    ol = round_poly([(-xb, q1), (xb, q1), (xt, q0), (-xt, q0)], [rb, rb, rt, rt], 8); return [(rear_x(x, q), q) for x, q in dens(ol, m)]
def pane_(xt, xb, q0, q1, rt, rb, L=.505): ol = round_poly([(-xb, q1 * L), (xb, q1 * L), (xt, q0 * L), (-xt, q0 * L)], [rb, rb, rt, rt], 10); return [(rear_x(x, q / L), q / L) for x, q in dens(ol, .022)]      # radii in metres on the cloth
win = pane_(.367, .412, .235, .875, .082, .092) if YEAR >= 1999 else trap(.400, .449, .185, .925, .070, .070, .034); W0 = np.mean(A(win), axis=0)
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
if YEAR >= 1999: zip_, zipo = zipo, [(rear_x(x, q), q) for x, q in dens(round_poly([(-.375, 1), (.375, 1), (.415, .79), (.5095, .68), (.462, .085), (-.462, .085), (-.5095, .68), (-.415, .79)], [0, 0, .02, .02, .10, .10, .02, .02], 6), .025)]      # with the glass window the two lower corners of the cloth around it are pieces of their own: folded down they would lie in the pockets of the trunk hinges
rim = sorted({(round(a, 5)): (a, b) for a, b in win + zipo + [(1, 1), (1, 0), (-1, 1), (-1, 0)] + [(s * t, q) for s in (-1, 1) for t in np.linspace(.6, .98, 12) for q in (0, 1)]}.items()); rim = [v for _, v in rim]
allp = win + zipo + full + [(s * t, q) for s in (-1, 1) for t in np.linspace(.05, .98, 20) for q in (0, 1)] + [(s, q) for s in (-1, 1) for q in np.linspace(.05, .95, 14)]
_ang = lambda t, q: math.atan2(q - W0[1], t - W0[0]); cut_t, cut_b = _ang(T_J, 0), _ang(rear_x(.535, 1), 1); keep_ = [cut_t, cut_b, _ang(-T_J, 0), _ang(-rear_x(.535, 1), 1)] + ([_ang(*q) for q in [(rear_x(x, q), q) for x, q in ((.375, 1), (-.375, 1), (.5095, .68), (-.5095, .68))]] if YEAR >= 1999 else [])
ang = sorted([a for a in set(round(_ang(t, q), 2) for t, q in allp) if min(abs(a - k) for k in keep_) > .006] + keep_); dirs = [(W0[0] + math.cos(a), W0[1] + math.sin(a)) for a in ang]
rw = [ray(win, d) for d in dirs]; rz = [ray(zipo, d) for d in dirs]; ro = [ray(full, d) for d in dirs]
def ann(a, b, n, th=.0013, m='soft_top'): return shell([[rf(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for p, q in zip(a, b)] for i in range(n + 1)], th, m, CR, True)
def halves(pid, *o):
    """Two closed pieces, cut where the window bends over when the top is down: pid (lower half) and pid_upper."""
    o = join(list(o), pid + '_whole'); p0 = A(WIN_AT) + rot(A((0, WIN_Y, 0)) - A(WIN_BY) - A(WIN_AT), X_, A((0, 0, 0)), -WIN_DEG); n = rot(A((0, 1., 0)), X_, A((0, 0, 0)), -WIN_DEG)
    for q, sg in ((pid, 1), (pid + '_upper', -1)):
        c = copy(o, q + '_cut'); bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p0, plane_no=n * sg, clear_inner=True); cut_ = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and len(e.link_faces) == 1]
        old = set(bm.faces); bmesh.ops.holes_fill(bm, edges=cut_, sides=0); new_ = [f for f in bm.faces if f not in old]
        for f in new_: f.material_index = next((g.material_index for e in f.edges for g in e.link_faces if g is not f), 0)
        bmesh.ops.recalc_face_normals(bm, faces=new_); bmesh.ops.triangulate(bm, faces=[f for f in new_ if len(f.verts) > 4]); bm.to_mesh(c.data); bm.free(); part(q, c)
    bpy.data.objects.remove(o)
grow = lambda P, k: [(W0[0] + (t - W0[0]) * (1 + k), W0[1] + (q - W0[1]) * (1 + k)) for t, q in P]
if YEAR >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glass_nb.py')).read(), 'glass_nb.py', 'exec'))
else:
    halves('gl_top_window', shell([[rf(W0[0] + (t - W0[0]) * r, W0[1] + (q - W0[1]) * r) - A((0, .0006, .0008)) for t, q in rw] for r in (.02, .35, .7, .92, 1.0, 1.045)], .0007, 'glass_clear', CR, True, True), *[text(s, tv(rf(rear_x(.385, .70 + .03 * i), .70 + .03 * i) + A((0, .0004, .0006))), .0062, tuple(-unit(rf(.32, .7) - rf(.36, .7)) * -1), tuple(unit(rf(.33, .6) - rf(.33, .7))), .0001) for i, s in enumerate(('KEEP CLEAN', 'WASH WITH WATER', 'DO NOT FOLD COLD'))])
    wl = grow(rw, .02); P, N = on(rf, wl)
    halves('gl_top_window_border', ann(rw, rz, 5), sweep([p - n * .0002 for p, n in zip(P, N)], [(-.0075, 0), (.0075, 0), (.0066, .0013), (-.0066, .0013)], N, 'soft_top', True), stitches([p + n * .0012 for p, n in zip(P, N)], N))
    rear_cloth = []
sm = lambda s: [(rear_x(s * (.478 + .030 * k), .885 + .108 * k), .885 + .108 * k) for k in np.linspace(0, 1, 14)]
bs = [(s * t, .004) for s in (1,) for t in np.linspace(-.99, .99, 120)]
below = [[rail_pt(t) + A((0, 0, -.0) ) - unit((rail_pt(t) - A((0, 1.8, rail_pt(t)[2])))) * .004 * k - A((0, 0, .014 * k)) for t in np.linspace(-1, 1, 110)] for k in range(4)]
def strip_(a0, a1, n, th=.0013): k = [i for i, a in enumerate(ang) if a0 - 1e-9 <= a <= a1 + 1e-9]; return shell([[rf(rz[j][0] + (ro[j][0] - rz[j][0]) * i / n, rz[j][1] + (ro[j][1] - rz[j][1]) * i / n) for j in k] for i in range(n + 1)], th, 'soft_top', CR)
if YEAR >= 1999:
    border_, rz = rz, [ray(zip_, d) for d in dirs]; k_ = [i for i, a in enumerate(ang) if _ang(rear_x(.5095, .68), .68) - .03 <= a <= _ang(rear_x(.375, 1), 1) + 1e-3]; k_ = [i for i in k_ if math.dist(border_[i], rz[i]) > 2e-3]; k_.append(k_[-1] + 1)
    both('gl_top_cloth_corner', shell([[rf(border_[j][0] + (rz[j][0] - border_[j][0]) * i / 4, border_[j][1] + (rz[j][1] - border_[j][1]) * i / 4) for j in k_] for i in range(5)], .0013, 'soft_top', CR))
part('gl_top_cloth_rear', strip_(keep_[2], cut_t, 5), *rear_cloth); clamped = shell(below, .0014, 'soft_top', CR)      # strip above the window; hem of the cloth, clamped under the rain rail
both('gl_top_cloth_quarter', strip_(cut_t, cut_b, 14), roof(PK[3], 1, 24, T_J, 1.), *sides(PK[3], 1, 40, .80), ridge(rf, sm(1), .010), *seam(rf, sm(1), k=(.002,)), ridge(top_pt, q1(T_J, .995, 34), .013), *seam(top_pt, q1(T_J, .995, 34), k=(.0025, -.0025)))
# zip on the inner side, along the line where the window part comes off
if YEAR < 1999:
    i0 = min(range(len(zipo)), key=lambda i: math.dist(zipo[i], (rear_x(.535, 1), 1))); order = zipo[i0:] + zipo[:i0]; zl = [p for p in order if p[1] < .985]; zP, zN = on(rf, zl); zP = [p - n * .0022 for p, n in zip(zP, zN)]
    cum = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(zP, zP[1:])])]); at_ = lambda s, Z: A([np.interp(s, cum, A(Z)[:, i]) for i in range(3)])
    halves('gl_top_zip_tapes', sweep(zP, [(-.016, -.0004), (-.003, -.0006), (-.003, .0004), (-.016, .0004)], zN, 'cloth_seat'), sweep(zP, [(.003, -.0006), (.016, -.0004), (.016, .0004), (.003, .0004)], zN, 'cloth_seat'), stitches([p - n * .0004 + np.cross(unit(zP[1] - zP[0]), n) * 0 for p, n in zip(zP, zN)], [-n for n in zN], .006, .004))
    vs, fs = [], []; pitch = .0042
    for i in range(int(cum[-1] / pitch)):
        s = (i + .5) * pitch; p, n = at_(s, zP), unit(at_(s, zN)); t = unit(at_(min(cum[-1], s + .003), zP) - at_(max(0, s - .003), zP)); c = np.cross(t, n); sd = 1 if i % 2 else -1; o = len(vs)
        for a in (-.0016, .0016):
            for x, z in ((-.0012, -.0024), (.0052, -.0024), (.0052, .0006), (-.0012, .0006)): vs.append(p + t * a + c * x * sd + n * z)
        fs += [(o, o + 1, o + 2, o + 3), (o + 7, o + 6, o + 5, o + 4)] + [(o + k, o + 4 + k, o + 4 + (k + 1) % 4, o + (k + 1) % 4) for k in range(4)]
    halves('gl_top_zip_teeth', fix_normals(new('teeth', vs, fs, 'black_plastic')))
    zs, zn = at_(.02, zP), unit(at_(.02, zN)); zt = unit(at_(.03, zP) - at_(.01, zP)); zc = np.cross(zt, zn)
    part('gl_top_zip_slider', loft([[tv(zs + zt * a + zc * x * w + zn * z) for x, z in ((-1, -.0052), (1, -.0052), (1, .0016), (-1, .0016))] for a, w in ((-.010, .0050), (-.004, .0062), (.006, .0085), (.010, .0080))], 'zinc'), obox(zs - zn * .0062, (.010, .0024, .0026), zt, zc, 'zinc', .0006), obox(zs - zn * .0076 + zt * .014, (.026, .0085, .0016), zt, zc, 'zinc', .0006))

# ==== soft top: rain rail, clamping strips, body moulding ====
def rl_in(t, inn, dz): p = rail_pt(t); d = unit((p - A((0, 1.80, p[2]))) * A((1.25, 1, 0))); return p - d * inn + A((0, 0, dz)), d
tr = np.linspace(-.995, .995, 130)
def ring_sw(inn, dz, prof, m, ts=tr): q = [rl_in(t, inn, dz) for t in ts]; return sweep([a for a, _ in q], prof, (0, 0, 1), m)
sg = 1 if np.cross(unit(rl_in(.01, 0, 0)[0] - rl_in(-.01, 0, 0)[0]), A((0, 0, 1.)))[1] > 0 else -1             # which way 'side' points: + = outwards here
pf = lambda P: [(sg * a, b) for a, b in P][::sg]
part('gl_top_rain_rail', clamped, ring_sw(.016, -.032, pf([(.004, .030), (.0055, .030), (.0060, -.004), (-.006, -.012), (-.026, -.014), (-.034, -.006), (-.036, -.006), (-.028, -.0165), (-.004, -.0145), (.0085, -.006)]), 'rubber'), *[tube(smooth_path([tv(rl_in(s * .93, .032, -.045)[0]), tv(rl_in(s * .93, .040, -.075)[0]), tv(rl_in(s * .95, .036, -.140)[0])], 6), .008, 'rubber', 14, wall=.0015) for s in (-1, 1)])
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
part('gl_top_seal_header', sweep([A((x, hy(x) + .010, hz(x) - .0225)) for x in np.linspace(-.552, .552, 62)], [(-.009, -.009), (-.005, -.0125), (.003, -.0125), (.009, -.007), (.010, .002), (-.009, .002)], (0, 0, 1)))
gp0 = hs(0, .043); cup = [(.043 * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), .0165 * math.copysign(abs(math.sin(t)) ** .8, math.sin(t))) for t in [TAU * k / 40 for k in range(40)]]
if YEAR >= 1999:      # grey shell with a bridge over its front half; the fingers reach in from the rear (photo of a 2004 car)
    gp0 = hs(0, .0410); oval = lambda a, b, y=0: [(a * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), y + b * math.copysign(abs(math.sin(t)) ** .85, math.sin(t))) for t in [TAU * k / 48 for k in range(48)]]
    dish = loft([[tv(gp0 + A((a, b, z))) for a, b in oval(.0430 * k, .0245 * m)] for k, m, z in ((.98, .97, .0060), (1.0, 1.0, -.0010), (.985, .97, -.0045), (.93, .88, -.0052), (.88, .78, -.0036), (.84, .70, -.0006))], 'grey_plastic')
    bx = np.linspace(-1, 1, 25); arch = [[tv(gp0 + A((.0385 * u + 0 * a, -.0095 - .0035 * (1 - u * u) + a * (.55 + .45 * (1 - u ** 4)) + .0060 * u * u, -.0030 - .0125 * (1 - u ** 4) ** .8 + b)))  for a, b in rp(.0200, .0046, .0019, 4)] for u in bx]
    part('gl_top_pull', dish, loft(arch, 'grey_plastic'), screw(gp0 + A((.008, .0040, -.0010)), (0, 0, -1), .0042, 'zinc_yellow'))
else: part('gl_top_pull', loft([[tv(gp0 + A((a * k, b * k, z))) for a, b in cup] for k, z in ((.94, .001), (1.0, -.0015), (.97, -.0040), (.86, -.0048), (.78, -.0036), (.72, .0005))], 'black_plastic'), *[screw(gp0 + A((s * .020, 0, -.0002)), (0, 0, -1), .0035, 'zinc') for s in (-1, 1)])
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
sf = gl_line((HY1 + .003, 1.1070), (P_C[1] - .002, 1.1100), 12); sr = gl_line((P_C[1] + .001, 1.1100), (1.662, 1.1035), 12)
cor = [(1.664, 1.1030), (1.690, 1.096), (1.708, 1.080), (1.716, 1.055), (1.722, 1.000), (1.727, .930), (1.733, .880), (1.738, .838)]; sp = [GP(p.y, p.z, -.0158) for p in smooth_path([(0, *q) for q in cor], 5)]
gn = lambda P: [GN(p[1], p[2]) for p in P]
both('gl_top_seal_front', *fseal(sf, gn(sf)), *([obox(A((.5600, 1.2180, 1.1235)), (.0240, .0200, .0190), (1, 0, -.12), (0, 1, 0), 'rubber', .0045)] if YEAR >= 1999 else [])); both('gl_top_seal_rear', *fseal(sr, gn(sr))); both('gl_top_seal_pillar', *fseal(sp, gn(sp)))
# side tension cable in the hem of the cloth, spring at its rear end
ca = [top_pt(p, .975) - nrm(top_pt, p, .97, ref=CR) * .0042 for p in np.linspace(.012, .60, 40)]; cbk = [GP(1.700, 1.085, .0050), GP(1.724, 1.030, .0040), GP(1.730, .960, .0040)]
cw = [tv(p) for p in ca] + [tv(p) for p in cbk]; e_ = cbk[-1]; e1 = GP(1.734, .905, .0040); _kc = min(range(len(cw)), key=lambda i: abs(cw[i].y - 1.632) + (cw[i].z < 1.05))
both('gl_top_cable', tube(cw[:_kc + 1], .0011, 'steel', 8), cyl(tv(ca[0]), tv(ca[0] + unit(ca[1] - ca[0]) * .010), .0026, 'zinc', 12, bevel=.0005), ring(tv(ca[0] - unit(ca[1] - ca[0]) * .003), (0, 0, 1), .0055, .0028, .0016, 'zinc', 20))
both('gl_top_cable_rear', tube(cw[_kc:], .0011, 'steel', 8), spring(tv(e_), tv(e1), .0040, .0009, 14, 'steel', 6), ring(tv(e1 + unit(e1 - e_) * .004), (1, 0, 0), .0048, .0026, .0014, 'zinc', 18))
gd_ = GP(1.722, 1.045, -.022)
both('gl_top_cable_guide', lathe([(-.004, 0), (-.004, .013), (-.002, .0135), (0, .0105), (.002, .0135), (.004, .013), (.004, 0)], tv(gd_ + A((0, -.010, 0))), tv(GN(1.722, 1.045)), 28, 'natural_plastic'), pin(gd_ + A((-.004, -.010, 0)), GN(1.722, 1.045), .016, .003, .006))
ST_ = P_A + A((-.022, .016, .100))
both('gl_top_open_stopper', obox(ST_, (.026, .034, .040), (1, 0, 0), (0, 1, 0), 'rubber', .006), obox(ST_ + A((.006, -.018, 0)), (.030, .003, .044), (1, 0, 0), (0, 1, 0), 'black_paint', .001), bolt(tv(ST_ + A((-.0132, -.004, 0))), (-1, 0, 0), .006, .012))
both('gl_top_end_plate', plate(round_poly([(-.030, -.022), (.034, -.022), (.034, .012), (.010, .024), (-.030, .024)], .006, 4), .002, tv(GP(1.772, .800, -.012)), (0, 1, 0), (0, 0, 1), [(.018, .000, .004), (-.012, .008, .004)], 'black_paint', .0005), obox(GP(1.772, .780, -.028), (.034, .062, .002), (1, 0, 0), (0, 1, 0), 'black_paint', .0006), *[lathe([(0, 0), (0, .0045), (.0012, .0040), (.0022, .002), (.0024, 0)], tv(GP(1.772 + a, .800 + b, -.011)), (1, 0, 0), 14, 'zinc') for a, b in ((.018, .0), (-.012, .008))], screw(GP(1.785, .781, -.030), (0, 0, 1), .005))

# ==== latches ==== sold as one piece for 1990 to 2000; only the sign on the button differs later
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glass_nb_latch.py')).read(), 'glass_nb_latch.py', 'exec'))

# ==== other seals of the body ====
def loop(P, n): return [A(tuple(q)) for q in smooth_path([tv(p) for p in P], n, True)]
_ts, _te = [A(skin.CURVES[k]) for k in ('trunk_s', 'trunk_e')]; _te = _te[_te[:, 0] < .47]; _ts = _ts[(_ts[:, 1] > 2.45) & (_ts[:, 1] < 2.90)]
_ey, _ez = [np.polyfit(_te[:, 0] ** 2, _te[:, i], 3) for i in (1, 2)]; _sx, _sz = np.polyfit(_ts[:, 1], _ts[:, 0], 2), np.polyfit(_ts[:, 1], _ts[:, 2], 3)      # both edges of the lid as smooth curves
_dz = .026 if YEAR < 1999 else .032; _c = [A((x, np.polyval(_ey, x * x) + .022, np.polyval(_ez, x * x) - _dz)) for x in np.linspace(0, .40, 9)]; _s = [A((np.polyval(_sx, y) - .026, y, np.polyval(_sz, y) - _dz)) for y in np.linspace(2.51, 2.83, 9)]
_w = [A((_s[-1][0] - .012, 2.868, _s[-1][2] - .008)), A((_s[-1][0] - .045, 2.893, _s[-1][2] - .012))] + [A((x, 2.905 + .012 * (1 - (x / .40) ** 2), _s[-1][2] - .012)) for x in (.38, .25, .12, 0)]
if YEAR < 1999: _w = [A((_s[-1][0] - .012, 2.868, _s[-1][2] - .014)), A((.448, 2.902, .7440))] + [A((x, y, .742)) for x, y in ((.40, 2.925), (.35, 2.936), (.25, 2.947), (.12, 2.956), (0, 2.958))]      # behind the latch, on the top edge of the tail panel
if YEAR >= 1999: _w = [A((_s[-1][0] - .010, 2.876, _s[-1][2] - .008)), A((.462, 2.918, .757))] + [A((x, y, .763)) for x, y in ((.44, 2.940), (.40, 2.955), (.35, 2.955), (.25, 2.948), (.12, 2.945), (0, 2.939))]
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
_ry = [float(skin.rear_y(0., z)) for z in (.61, .73)]; PU, PV = A((-1., 0, 0)), unit((0, (_ry[1] - _ry[0]) / .12, 1)); zpl, dpl = (.645, .0287) if YEAR >= 1999 else (.659, .0305); PC = A((0, _ry[0] + (_ry[1] - _ry[0]) * (zpl - .61) / .12, zpl)) - np.cross(PU, PV) * dpl; PW = np.cross(PU, PV)      # faces the rear
pw, ph = .3048, .1524
pl0 = plate(round_poly([(-pw / 2, -ph / 2), (pw / 2, -ph / 2), (pw / 2, ph / 2), (-pw / 2, ph / 2)], .012, 6), .0010, tv(PC), tv(PU), tv(PV), [round_poly([(s * .0889 - .0085, t * .0605 - .0035), (s * .0889 + .0085, t * .0605 - .0035), (s * .0889 + .0085, t * .0605 + .0035), (s * .0889 - .0085, t * .0605 + .0035)], .0034, 4) for s in (-1, 1) for t in (-1, 1)], 'label_white', .0003)
part('gl_licence_plate', pl0, sweep([PC + PU * a + PV * b + PW * .0006 for a, b in round_poly([(-pw / 2 + .004, -ph / 2 + .004), (pw / 2 - .004, -ph / 2 + .004), (pw / 2 - .004, ph / 2 - .004), (-pw / 2 + .004, ph / 2 - .004)], .010, 6)], circ(.0009, 8), tuple(PW), 'label_white', True), text(f'MX5 {YEAR}', tv(PC + PW * .0007 - PV * .004), .060, tv(PU), tv(PV), .0006, 'gauge_face'), text('SAMPLE PLATE', tv(PC + PW * .0007 - PV * .061), .013, tv(PU), tv(PV), .0003, 'wire_L'))
part('gl_licence_plate_screws', *[screw(PC + PU * s * .0889 + PV * .0605 + PW * .0006, PW, .0065, 'zinc', .018) for s in (-1, 1)])
def outward(o):          # turns every closed shell whose faces look inwards
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set()
    for f0 in bm.faces:
        if f0 in seen: continue
        isl, st = [], [f0]; seen.add(f0)
        while st:
            f = st.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        c = f0.verts[0].co.copy(); vol = sum((f.verts[0].co - c).dot((f.verts[k].co - c).cross(f.verts[k + 1].co - c)) for f in isl for k in range(1, len(f.verts) - 1))
        if vol < 0: bmesh.ops.reverse_faces(bm, faces=isl)
    bm.to_mesh(o.data); bm.free()
for k in ('gl_top_rain_rail', 'gl_top_cable_rear_l', 'gl_top_cable_rear_r'): outward(PARTS[k])
if YEAR < 1999: from lean import lean; lean(.05, 'gl_window_motor_wheel.*', 'gl_mirror_motor_(pan|tilt).*', 'gl_window_motor_armature.*', 'gl_regulator_adjusters.*')      # they stand inside closed housings
export('glass')
