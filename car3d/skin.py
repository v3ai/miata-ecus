"""The outer skin of the car's left half, measured on photographs (cameras solved from 11 pictures, curves drawn in 3 or more of them, checked with Mazda's elevation).
Metres, car coordinates (x+ = left). Mirror x for the right side. Needs numpy only; data in skin.json.

  half_width(y, z)  outer x of the body side at that place       top_z(x, y)  height of the upper skin (bonnet, wings, doors' shoulder, rear deck)
  front_y(x, z), rear_y(x, z)  the nose and the tail panel        normal_at(p)  outward normal of the skin nearest to p
  nearest(p)  the point of the skin nearest to p                 CURVES[name]  3D polylines, left half (span the middle at x = 0)
CURVES: hood_e bonnet front edge, hood_s bonnet side edge, cowl bonnet rear edge, nose wing/nose seam, lid headlight lid outline (inner and rear edge; the outer edge is hood_s, the front edge hood_e),
  door_f door_r door shut lines, belt door top edge at the glass, mold_f, crease_f, crease_r the feature line, arch_f arch_r wheel arch lips, deck_e the soft top's lower edge on the body, trunk_s trunk_e boot lid edges,
  seam_r body / rear bumper seam, turn tail fuel openings (closed loops), ws edge of the windscreen's black trim against the painted frame, hdr painted header's rear edge, apo A post's outer rear edge.
From 1999 on the data come from skin_nb.json, from 2001 from skin_nb01.json (another nose, the same behind the front wheels): no lids, no feature line; lamp = headlamp opening, mouth_t mouth_b the nose's mouth, trunk_b the lid's lower edge, bot_f bot_r the covers' lower edges; rear_bumper() is not used, the cover is part of the skin.
WS(u, v, off)  the windscreen's outer face, u -1..1 across, v 0..1 up; glass_at(x, up)  the same by metres across and metres up from its lower middle point; ws_normal(u, v)."""
import json, os
import numpy as np
NB_CAR, NB_LATE = (int(os.environ.get('CAR_YEAR') or 1996) >= y for y in (1999, 2001))      # second generation: its own skin, the same windscreen
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skin_nb01.json' if NB_LATE else 'skin_nb.json' if NB_CAR else 'skin.json')))
CURVES = {k: np.array(v) for k, v in _D['curves'].items()}; POINTS = {k: np.array(v) for k, v in _D['points'].items()}; HINGES = _D['hinges']; OPENINGS = _D['openings']
C = np.array(_D['C']); H, B0 = _D['H'], _D['B0']; NA, NB = _D['NA'], _D['NB']
def _b(t, d):
    if d == 0: return np.stack([(1 - t) ** 3 / 6, (3 * t ** 3 - 6 * t * t + 4) / 6, (-3 * t ** 3 + 3 * t * t + 3 * t + 1) / 6, t ** 3 / 6], -1)
    return np.stack([-(1 - t) ** 2 / 2, (9 * t * t - 12 * t) / 6, (-9 * t * t + 6 * t + 3) / 6, t * t / 2], -1) / H
def surf(a, b, da=0, db=0):
    """The skin (or its derivative) at parameters a (0 = middle of the car, growing over the shoulder down the side) and b (lengthwise)."""
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); sh = a.shape; a, b = a.ravel(), b.ravel()
    i = np.floor(a / H).astype(int); f = (b - B0) / H; j = np.clip(np.floor(f).astype(int), 1, NB - 3); wa, wb = _b(a / H - i, da), _b(f - j, db)
    I = i[:, None] + np.arange(-1, 3); s = np.sign(I); I = np.minimum(abs(I), NA - 1); J = np.clip(j[:, None] + np.arange(-1, 3), 0, NB - 1); w = wa[:, :, None] * wb[:, None, :]; P = C[I[:, :, None], J[:, None, :]]
    o = (P * w[..., None] * np.stack([s, s * 0 + 1, s * 0 + 1], -1)[:, :, None, :]).sum((1, 2)); return o.reshape(sh + (3,))
def normals(a, b):
    n = np.cross(surf(a, b, 1, 0), surf(a, b, 0, 1)); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
_ga, _gb = np.meshgrid(np.arange(0, 1.5, .02), np.arange(-1.6, 3.95, .02), indexing='ij'); _A, _B = _ga.ravel(), _gb.ravel(); _X = surf(_A, _B); _N = normals(_A, _B)
def param(P, axes=None):
    """Parameters (a, b) of the skin points nearest to P (n x 3). axes: compare only these coordinates, e.g. (1, 2)."""
    P = np.atleast_2d(np.asarray(P, float)); ax = list(axes or (0, 1, 2)); k = {(1, 2): 0, (0, 1): 2}.get(tuple(ax)); ok = np.ones(len(_X), bool) if axes is None else _X[:, 2] > .15
    if axes is not None: ok &= (_N[:, 0] > .05) if tuple(ax) == (1, 2) else (_N[:, 2] > .05) if tuple(ax) == (0, 1) else (_N[:, 1] < -.05) if axes_front[0] else (_N[:, 1] > .05)
    Q, qa, qb = _X[ok][:, ax], _A[ok], _B[ok]; i = np.array([((Q - p[ax]) ** 2).sum(1).argmin() for p in P]); a, b = qa[i].copy(), qb[i].copy()
    for _ in range(6):
        e = (P - surf(a, b))[:, ax]; U, W = surf(a, b, 1, 0)[:, ax], surf(a, b, 0, 1)[:, ax]; g, h, m = (U * U).sum(1), (U * W).sum(1), (W * W).sum(1); D = np.maximum(g * m - h * h, 1e-9); r, s = (U * e).sum(1), (W * e).sum(1)
        a = np.clip(a + np.clip((m * r - h * s) / D, -.02, .02), 0, 1.5); b = np.clip(b + np.clip((g * s - h * r) / D, -.02, .02), -1.6, 3.9)
    return a, b
axes_front = [True]
def nearest(P): return surf(*param(P))
def normal_at(P): return normals(*param(P))
def _one(ax, k, u, v, front=True):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); P = np.zeros((u.size, 3)); P[:, ax[0]], P[:, ax[1]] = u.ravel(), v.ravel(); axes_front[0] = front; o = surf(*param(P, ax))[:, k].reshape(u.shape); return float(o) if o.ndim == 0 else o
def half_width(y, z): return _one((1, 2), 0, y, z)
def top_z(x, y): return _one((0, 1), 2, np.abs(x), y)
def front_y(x, z): return _one((0, 2), 1, np.abs(x), z)
def rear_y(x, z): return _one((0, 2), 1, np.abs(x), z, False)
_L = _D.get('lens')
def lens_y(x, z):
    """1990-97: the tail lamp lens's outer face as one smooth surface that bulges everywhere (upright and level), measured in four photographs; within 1 mm of the skin on the lamp's outline."""
    u, w = (np.abs(np.asarray(x, float)) - _L['at'][0]) / _L['per'][0], (np.asarray(z, float) - _L['at'][1]) / _L['per'][1]; return sum(c * t for c, t in zip(_L['g'], (1, u, w, u * u, u * w, w * w, u ** 3, u * u * w, u ** 4, w ** 3)))

# --- rear bumper cover: a shelf from the body seam out to the feature line, a small step, then the face curling under
def _res(p, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, s[-1], n), s, p[:, k]) for k in range(3)], 1)
def _smooth(p, w):          # gaussian smoothing of a half curve; the far end is mirrored over the middle of the car, the start kept
    m = 3 * w; g = np.exp(-.5 * (np.arange(-m, m + 1) / w) ** 2); g /= g.sum(); q = np.vstack([2 * p[0] - p[m:0:-1], p, (p[-m - 1:-1] * [-1, 1, 1])[::-1]]); return np.stack([np.convolve(q[:, k], g, 'valid') for k in range(3)], 1)
_K = _res(_smooth(_res(CURVES['seam_r' if NB_CAR else 'crease_r'], 161), 7), 161); _S = _res(_smooth(_res(CURVES['seam_r'], 161), 7), 161); _K[-1, 0] = _S[-1, 0] = 0
_T = np.gradient(_K, axis=0); _T[:, 2] = 0; _T[-1] = (-1, 0, 0); _T /= np.linalg.norm(_T, axis=1)[:, None]; _n = np.stack([-_T[:, 1], _T[:, 0], _T[:, 2]], 1); _n *= np.sign((_n * (_K - [0, 2.2, .5])).sum(1))[:, None]; _n = _smooth(_n, 5); _n[-1, 0] = 0; _n /= np.linalg.norm(_n, axis=1)[:, None]
STEP = .005                                                              # depth of the feature line's step
_dd = np.linspace(0, .232, 30)      # below the line: the face's inward run at the wheel arch and in the middle (Mazda's square side photograph; smooth curves through 13 points read there, within 0.6 and 1.8 mm)
_fs = np.array([[0.0, 1e-05, 4e-05, 0.00015, 0.00036, 0.00069, 0.00116, 0.00178, 0.00257, 0.00352, 0.00466, 0.00598, 0.0075, 0.00926, 0.01131, 0.01369, 0.01645, 0.01965, 0.02332, 0.02753, 0.03232, 0.03773, 0.04382, 0.05063, 0.05822, 0.06665, 0.07598, 0.08628, 0.0976, 0.11], [0.0, 0.0001, 0.00038, 0.0008, 0.00131, 0.0019, 0.00259, 0.00339, 0.00432, 0.00549, 0.00702, 0.00904, 0.01168, 0.01504, 0.01922, 0.02433, 0.03034, 0.03713, 0.04455, 0.05248, 0.06079, 0.06932, 0.07796, 0.08661, 0.09525, 0.1039, 0.11255, 0.12122, 0.12994, 0.13875]]) + STEP
def rear_bumper(t, v):
    """Left half of the rear bumper's outer skin. t: 0 at the wheel arch .. 1 in the middle; v: 0 seam .. 1 feature line .. 1.2 under the step .. 3 lower lip."""
    t, v = np.broadcast_arrays(np.asarray(t, float), np.asarray(v, float)); q = np.clip(t, 0, 1) * 160; g = lambda A: np.stack([np.interp(q, np.arange(161), A[:, k]) for k in range(3)], -1); K, S, n = g(_K), g(_S), g(_n); e = v[..., None]
    L = ((K - S)[..., :2] * n[..., :2]).sum(-1)[..., None]; dz = np.array([0, 0, 1.]) * (S - K)[..., 2:]; u = np.clip(e, 0, 1); m1, m2 = S + n * L * .62 - dz * .18, K + dz * .55
    a = (1 - u) ** 3 * S + 3 * u * (1 - u) ** 2 * m1 + 3 * u * u * (1 - u) * m2 + u ** 3 * K; w = np.clip((v - 1) / .2, 0, 1); w = w * w * (3 - 2 * w); d = np.clip((v - 1.2) / 1.8, 0, 1) * _dd[-1]
    mx = np.clip(t / .42, 0, 1); mx = mx * mx * (3 - 2 * mx); from_line = _pc(d, _fs[0]) * (1 - mx) + _pc(d, _fs[1]) * mx; inn = np.where(v <= 1, 0, np.where(v < 1.2, w * STEP, from_line)); down = np.where(v <= 1, 0, np.clip((v - 1) / .2, 0, 1) * .005 + d); return a - n * inn[..., None] - np.stack([down * 0, down * 0, down], -1)
def _pc(d, y):
    x = _dd; m = np.gradient(y, x); i = np.clip(np.searchsorted(x, d) - 1, 0, len(x) - 2); h = x[i + 1] - x[i]; s = (d - x[i]) / h
    return (2 * s ** 3 - 3 * s * s + 1) * y[i] + (s ** 3 - 2 * s * s + s) * h * m[i] + (3 * s * s - 2 * s ** 3) * y[i + 1] + (s ** 3 - s * s) * h * m[i + 1]

# --- the windscreen's outer face: 6 mm under the painted frame's inner edge (curve ws), at the bottom on the hidden lower edge. Lines u = const run nearly straight from the lower to the upper edge.
WS_C0, WS_C1, WS_BASE, WS_TOP = np.array([.659, .722, .826]), np.array([.544, 1.096, 1.101]), np.array([0, .500, .860]), np.array([0, 1.060, 1.1755]); _WN = np.array([0, -.46, .888])
def WS(u, v, off=0.):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = np.abs(u); xb, xt = WS_C0[0] * u, WS_C1[0] * u; b = np.stack([xb, WS_BASE[1] + (WS_C0[1] - WS_BASE[1]) * a ** 2.2, WS_BASE[2] + (WS_C0[2] - WS_BASE[2]) * a ** 2], -1)
    t = np.stack([xt, WS_TOP[1] + .108 * xt ** 2 + (WS_C1[1] - WS_TOP[1] - .108 * WS_C1[0] ** 2) * a ** 10, WS_TOP[2] - .104 * xt ** 2 + (WS_C1[2] - WS_TOP[2] + .104 * WS_C1[0] ** 2) * a ** 10], -1)
    p = b + (t - b) * v[..., None] + _WN * (.010 * np.sin(np.pi * np.clip(v, 0, 1)) * (1 + .15 * a ** 4))[..., None]; return p + ws_normal(u, v) * np.asarray(off, float)[..., None] if np.any(off) else p
def ws_normal(u, v):
    e = 1e-3; n = np.cross(WS(np.asarray(u) + e, v) - WS(np.asarray(u) - e, v), WS(u, np.asarray(v) + e) - WS(u, np.asarray(v) - e)); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def glass_at(x, up):
    """Outer face over a flat board: x across, up = metres up the glass from its lower middle point."""
    d = WS_TOP - WS_BASE; L = np.linalg.norm(d); d = d / L; u, v = x / WS_C0[0], up / L
    for _ in range(8): p = WS(u, v); u += (x - p[0]) / (WS_C0[0] + (WS_C1[0] - WS_C0[0]) * v); v += (up - (p - WS_BASE) @ d) / L
    return WS(u, v)
