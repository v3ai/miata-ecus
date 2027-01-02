"""Outer painted body of 1999-2005 (second generation): panels cut from its own measured skin (skin_nb.json, read by skin.py from CAR_YEAR 1999 on) along its shut lines.
Run by systems/body.py. Ids are those of the first body where the piece has the same job; only a piece without a counterpart has a new id."""
import os, bpy
import numpy as np
from lib import *
import skin as K
from susp_if import _cut
from mathutils import Matrix, Vector as V
from panelkit import *
import panelkit
reset()

# ------------------------------------------------------------------ curves in the skin's own (a, b) plane
C_ = {k: par(K.CURVES[k]) for k in ('hood_e', 'hood_s', 'cowl', 'nose', 'arch_f', 'arch_r', 'seam_r', 'trunk_e', 'trunk_s', 'trunk_b', 'deck_e', 'belt', 'door_f', 'door_r', 'lamp', 'tail', 'fuel', 'fog', 'bot_f', 'bot_r')}
for k in ('hood_e', 'cowl', 'trunk_e', 'trunk_b', 'deck_e', 'bot_f', 'bot_r'): C_[k][-1, 0] = 0
def bez(p, d, q, e, n=24):
    """Rounded corner between two lines: leaves p along d, arrives at q along e."""
    p, d, q, e = map(A, (p, d, q, e)); d = d / np.linalg.norm(d); e = e / np.linalg.norm(e); L = np.linalg.norm(q - p) * .42; t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 3 * p + 3 * t * (1 - t) ** 2 * (p + d * L) + 3 * t * t * (1 - t) * (q - e * L) + t ** 3 * q
def onto(c, p, end):
    """The curve c with its last (end = -1) or first (0) point moved to p, the change fading over a fifth of its length."""
    c = c.copy(); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; l = l[-1] - l if end else l; w = np.clip(1 - l / (l.max() * .2), 0, 1); w = w * w * (3 - 2 * w); return c + w[:, None] * (A(p) - c[end])
def arc(L, a, b, key):
    """The closed line L from index a to b, the way whose middle is highest in key."""
    n = len(L); f = [(a + i) % n for i in range((b - a) % n + 1)]; g = [(a - i) % n for i in range((a - b) % n + 1)]; h = lambda s: key(K.surf(*L[s[len(s) // 2]])); return L[f if h(f) > h(g) else g]
lamp, tail, fuel, fog = [C_[k][:-1] for k in ('lamp', 'tail', 'fuel', 'fog')]
iE, LE = near(lamp, C_['hood_e'][0]); iH, LH_ = near(lamp, C_['hood_s'][0]); iN, LN = near(lamp, C_['nose'][0]); c_e = onto(C_['hood_e'], LE, 0); c_s = onto(C_['hood_s'], LH_, 0); c_cowl = onto(C_['cowl'], c_s[-1], 0); HR = c_s[-1]
lamp_top, lamp_out, lamp_low = arc(lamp, iE, iH, lambda x: x[2]), arc(lamp, iH, iN, lambda x: x[0]), arc(lamp, iE, iN, lambda x: -x[2])
_n3, _a3 = K.surf(*C_['nose'].T), K.surf(*C_['arch_f'].T); _k = int(np.where(np.linalg.norm(_n3 - _n3[-1], axis=1) > .024)[0][-1]); iFA = int((abs(_a3[:, 2] - _n3[_k, 2]) + 9 * (_a3[:, 1] > 0)).argmin()); FA = C_['arch_f'][iFA]; c_nose = onto(np.vstack([C_['nose'][:_k + 1], FA]), LN, 0)      # the seam runs level into the arch; the fitted line ends in a small hook there
bot = C_['bot_f']; bot = onto(bot, C_['arch_f'][0], 0); af_low = C_['arch_f'][:iFA + 1]
LATE = YEAR >= 2001; TURBO = YEAR >= 2004 and 'CAR_TURBO' in os.environ      # 2001: another nose; Mazdaspeed of 2004-05: lips, wing and letters
SILL = .267; LOW = .166; panelkit.SILL = SILL
c_sill = side_line(SILL, .30, 2.02, 200); sy = K.surf(c_sill[:, 0], c_sill[:, 1])[:, 1]; at_sill = lambda y: int(abs(sy - y).argmin())
i1, i2 = at_sill(.708), at_sill(1.515); DFB, DRB = c_sill[i1], c_sill[i2]
DFT, DRT = C_['belt'][0], C_['belt'][-1]; zf = lambda c: K.surf(c[:, 0], c[:, 1])[:, 2]; c_df = onto(onto(C_['door_f'], DFT, 0), DFB, -1); c_dr = onto(onto(C_['door_r'], DRT, 0), DRB, -1); c_belt = C_['belt']
low_f = par([(K.half_width(.398, LOW), .398, LOW)])[0]; low_r = par([(K.half_width(1.900, LOW), 1.900, LOW)])[0]; c_low = side_line(LOW, .398, 1.900); jf = near(c_low, par([(K.half_width(.700, LOW), .700, LOW)])[0])[0]
af_up = C_['arch_f'][iFA:]; af_up = np.vstack([af_up[:-1], bez(af_up[-1], af_up[-1] - af_up[-5], low_f, low_f - af_up[-1], 12)])
iRA, RA = near(C_['arch_r'], C_['seam_r'][0]); ar = C_['arch_r']; k0 = int(np.where(zf(ar) > SILL + .004)[0][0]); i4 = at_sill(K.surf(*ar[k0])[1]); RR_ = c_sill[i4]; ar_up = np.vstack([RR_, ar[k0:iRA + 1]]); ar_low = ar[iRA:]
iT1, T1 = near(tail, C_['trunk_s'][-1]); iT2, T2 = near(tail, C_['trunk_b'][0]); iT3, T3 = near(tail, C_['seam_r'][-1]); c_te = C_['trunk_e']; TF = c_te[0]; c_ts = onto(onto(C_['trunk_s'], TF, 0), T1, -1); c_tb = onto(C_['trunk_b'], T2, 0); c_sm = onto(onto(C_['seam_r'], RA, 0), T3, -1)
tail_out, tail_in, tail_low = arc(tail, iT3, iT1, lambda x: x[0]), arc(tail, iT1, iT2, lambda x: -x[0]), arc(tail, iT2, iT3, lambda x: -x[2])
c_deck = onto(C_['deck_e'], DRT, 0); dx = K.surf(c_deck[:, 0], c_deck[:, 1]); j = np.where(dx[:, 1] > 2.1)[0]; iDT = j[abs(dx[j, 0] - .508).argmin()]; DT = c_deck[iDT]; c_ditch = seg(TF, DT, 14); wl = c_sill[i2:i4 + 1] if i4 > i2 else c_sill[i4:i2 + 1][::-1]
bot_r = onto(C_['bot_r'], ar_low[-1], 0)

# ------------------------------------------------------------------ surface detail: the bonnet's raised middle, the number plate's recess
def rec_k(P):
    """How far down the walls of the number plate's recess a point lies: 0 at the outer edge, 1 on the floor. Read from three photos from behind: floor 0.262 to each side, z 0.536 up to the boot lid, its lower lip cut into the ledge."""
    X = K.surf(P[:, 0], P[:, 1]); mn = lambda a, b, h=.9: np.minimum(a, b) - np.maximum(h - abs(a - b), 0) ** 2 / (4 * h); return mn((.280 - abs(X[:, 0])) / .018, (X[:, 2] - .524) / .012)
def rec_f(k, h=.14): up = lambda u: np.where(u < -h, 0, np.where(u > h, u, (u + h) ** 2 / (4 * h))); return up(k) - up(k - 1)
RECD = .030; zlid = lambda x: np.interp(abs(x), K.CURVES['trunk_b'][::-1, 0], K.CURVES['trunk_b'][::-1, 2])
def disp(P):
    X = K.surf(P[:, 0], P[:, 1]); x, y = X[:, 0], X[:, 1]; r = np.hypot(x / .200, (y - .03) / .330); d = np.where((P[:, 0] < .5) & (y < .47) & (y > -.45), .0065 * ss((1.15 - r) / .70) * ss((.45 - y) / .20), 0)
    e = np.minimum(abs(poly_dist(P, C_['arch_f'])[0]), abs(poly_dist(P, C_['arch_r'])[0])); d = d + .005 * ss(1 - e / .036) * ss((X[:, 2] - .20) / .12)      # the sheet flares out a little along the wheel openings: the bright band round them in the straight side photo
    return d
_ya, _yb = float(K.rear_y(0., .60)), float(K.rear_y(0., .72))
def floor_y(x, z): return _ya + (_yb - _ya) * (z - .60) / .12 - RECD - .145 * x * x      # the recess has a nearly flat floor, so that a flat plate lies on it
def rec_in(P, X):
    """How far a point goes straight forward (against y) into the recess."""
    x, z = K.surf(P[:, 0], P[:, 1])[:, [0, 2]].T; y = X[:, 1]; m = (y > 2.8) & (z < zlid(x) + .002) & (z > .50) & (P[:, 0] < .4); return np.where(m, rec_f(rec_k(P)) * np.maximum(y - floor_y(x, z), 0), 0)
TAIL3 = K.surf(tail[:, 0], tail[:, 1]); TAIL_E = np.roll(TAIL3, -1, 0) - TAIL3
# the ledge of the rear bumper: under the lamps and the plate the cover stands nearly upright, turns in a narrow hollow and runs out some 40 degrees below level to a small nose just above the side marker; below it the face is upright. The fitted skin smooths this away. LEDGE: what is missing from it at each height (+ outwards), from the outline of a brochure photo straight from the side, whose camera was worked out from door, arch, seam and lamp (+-4 mm), set 4 mm higher after a photo from behind
LEDGE = A([(.4, 0), (.474, .0005), (.484, .0015), (.493, .0035), (.502, .0055), (.5085, .0040), (.518, -.0045), (.532, -.0140), (.543, -.0230), (.553, -.0300), (.56, -.0315), (.568, -.0295), (.576, -.0250), (.586, -.0175), (.604, -.0075), (.62, -.0015), (.635, 0), (.7, 0)])
_lz = np.linspace(.40, .70, 601); _ld = np.interp(_lz, LEDGE[:, 0], LEDGE[:, 1]); _w = np.exp(-(np.arange(-24, 25) * .0005 / .0032) ** 2 / 2); _ld = np.convolve(np.pad(_ld, 24, 'edge'), _w / _w.sum(), 'valid')
def shoulder(P, X, N):
    x, y, z = abs(X[:, 0]), X[:, 1], X[:, 2]; d = np.interp(z, _lz, _ld); c = ss((x - .50) / .14); q = (y > 2.60) & (z > .45); away = np.ones(len(X))
    if q.any(): w = X[q][:, None] - TAIL3; w -= np.clip((w * TAIL_E).sum(2) / (TAIL_E ** 2).sum(1), 0, 1)[..., None] * TAIL_E; away[q] = ss((np.linalg.norm(w, axis=2).min(1) - .002) / .013)
    round_ = ss((y - 2.66) / .16); d = np.where(d > 0, d * (1 + .2 * c), d * (1 - .25 * ss((x - .34) / .12) - .25 * c)) * away * round_
    h = N * [1, 1, 0]; return h / np.maximum(np.linalg.norm(h, axis=1), 1e-9)[:, None] * d[:, None]
# 2001-05: a fold runs from the inner corner of each headlamp down over the cover and fades out. Its course is solved from a photo from the front (+-6 mm), its depth is judged from the reflections
CRE = A([(.3370, -.5730), (.3225, -.5995), (.3060, -.6340), (.2920, -.6780), (.2885, -.7025), (.2900, -.7235)]); CRE = np.stack([np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 6), CRE[:, i]) for i in (0, 1)], 1); CRE = np.stack([np.convolve(np.pad(CRE[:, i], 9, mode='reflect', reflect_type='odd'), np.ones(19) / 19, 'valid') for i in (0, 1)], 1)
_u = np.linspace(0, 59, 500); _f = [np.polynomial.Polynomial.fit(np.arange(60), CRE[:, i], 7)(_u) for i in (0, 1)]; CRF = np.stack(_f, 1); CRE = CRF[::9]
def crease(P):
    """Out of the skin (+) or into it (-): a low crest along the line, a steep face on the side of the lamp, then slowly back to the skin."""
    e = CRF[1:] - CRF[:-1]; L = np.r_[0, np.cumsum(np.linalg.norm(e, axis=1))]; h = np.clip(((P[:, None] - CRF[:-1]) * e).sum(2) / (e * e).sum(1), 0, 1); q = CRF[:-1] + h[..., None] * e; d = np.linalg.norm(P[:, None] - q, axis=2); i = d.argmin(1); k = np.arange(len(P)); v = P - q[k, i]; s = np.where(e[i, 1] * v[:, 0] - e[i, 0] * v[:, 1] < 0, 1, -1) * d[k, i]
    t = (L[i] + h[k, i] * np.linalg.norm(e[i], axis=1)) / L[-1]; room = poly_dist(q[k, i], C_['lamp'])[0]; w = .005 + .019 * np.tanh(.75 * room / .019) * (1 - .45 * ss((t - .45) / .55)); size = ss(t / .30) * ss((1 - t) / .60)
    low = -.0022 * (1 - ss((s - w) / .085)) * ss(abs(poly_dist(P, C_['lamp'])[0]) / .050); side = np.where(s > 0, .0030 + (low - .0030) * ss(s / w * .5 + .5) * 2 - (low - .0030), .0030 * (1 - ss(-s / .085))); side = np.where(s > w, low, side); return np.where(d[k, i] < .12, side * size, 0)      # at the lamp's glass the cover stays flush
def place(P, extra=0): X, N = K.surf(P[:, 0], P[:, 1]), K.normals(P[:, 0], P[:, 1]); Q = X + N * (disp(P) + extra + (crease(P) if LATE else 0))[:, None]; Q += shoulder(P, X, N); Q[:, 1] -= rec_in(P, Q); return Q, N
_zx = lambda x, z: par(np.stack([A(x, float), K.rear_y(A(x, float), A(z, float)), A(z, float)], 1))
def rec_row(k):
    """Line along the recess at one depth: down the side wall from the boot lid's edge, round the corner, along the bottom to the middle."""
    xs, zb = .280 - .018 * k, .524 + .012 * k; r = .016; P = [(xs, z) for z in np.linspace(.722, zb + r, 22)] + [(xs - r + r * math.cos(t), zb + r - r * math.sin(t)) for t in np.linspace(.15, 1.45, 7)] + [(x, zb) for x in np.linspace(xs - r, 0, 36)]; P = A(P); q = _zx(P[:, 0], P[:, 1]); q[-1, 0] = 0; return q
REC_K = (-.14, 0, .14, .5, .86, 1, 1.14)
panelkit.MAIN = Skin(K.surf, K.normals, place, [], []); PLAIN = Skin(K.surf, K.normals, lambda P, e=0: (K.surf(P[:, 0], P[:, 1]) + K.normals(P[:, 0], P[:, 1]) * np.broadcast_to(e, (len(P),))[:, None], K.normals(P[:, 0], P[:, 1])), [], [])
def round_row(x0, z, n=.0055):
    """A level line on the skin from x0 out to the corner and round it to where the ledge has faded."""
    x = np.linspace(x0, .735, 200); y = np.linspace(float(K.rear_y(.735, z)) - .002, 2.645, 90); X = np.vstack([np.stack([x, K.rear_y(x, x * 0 + z), x * 0 + z], 1), np.stack([K.half_width(y, y * 0 + z), y, y * 0 + z], 1)]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; t = np.linspace(0, l[-1], int(l[-1] / n)); q = par(np.stack([np.interp(t, l, X[:, k]) for k in range(3)], 1)); q[:, 0] = np.where(t == 0, 0 if x0 == 0 else q[:, 0], q[:, 0]); return q
HOLLOW, NOSE_R = round_row(.305, .562), round_row(0, .503)[::-1]      # rows of points along the ledge's hollow and its nose
REAR = Skin(K.surf, K.normals, place, [rec_row(k) for k in REC_K] + [HOLLOW, NOSE_R], [[0]] * len(REC_K) + [[-.023, -.019, -.015, -.0105, -.007, -.0035, 0, .0035, .007, .0105, .015], [-.010, -.0065, -.003, 0, .003, .0065, .010, .015, .020]])

# ------------------------------------------------------------------ the panels
from_ = lambda c, d=.004: (lambda q: abs(poly_dist(q, c)[0]) < d)
near_cowl, near_df, near_te = from_(c_cowl), from_(c_df), from_(c_te)
part('bd_hood_skin', panel('hood', cat(A([c_e[-1]]), c_e[::-1], lamp_top, c_s, c_cowl), mirror_a0=True, fl_at=lambda q: np.where(near_cowl(q), .003, FL)), smooth=50)
# the mouth: its outer edge, read from three photos of two cars with solved cameras, and the inner end of its duct
MZ = A([(0, .400), (.09, .399), (.18, .397), (.27, .3955), (.34, .393), (.383, .386), (.407, .371), (.4185, .348), (.4155, .325), (.4035, .3035), (.384, .2865), (.355, .2730), (.310, .2610), (.250, .2510), (.165, .2440), (.080, .2408), (0, .2400)])
MI = A([(0, .400), (.09, .399), (.18, .397), (.27, .396), (.34, .395), (.377, .388), (.399, .371), (.4085, .350), (.401, .322), (.376, .302), (.339, .287), (.285, .274), (.233, .2635), (.16, .2525), (.08, .2445), (0, .242)])
def nose_pts(q):      # where the skin's search lands on the tail, the neighbours give the depth
    y = K.front_y(q[:, 0], q[:, 1]); ok = y < 0; i = np.arange(len(q)); return par(np.stack([q[:, 0], np.interp(i, i[ok], y[ok]), q[:, 1]], 1))
mouth = nose_pts(MZ)
if LATE:      # sharp upper edge and rounded lower edge meet in a corner on each side: both lines from two photos of cars on the road
    qt, qb = par(K.CURVES['mouth_t'])[::-1], par(K.CURVES['mouth_b']); d_ = np.linalg.norm(qt[:, None] - qb[None], axis=2); i_, j_ = np.unravel_index(d_.argmin(), d_.shape); mouth = np.vstack([qt[:i_], qb[j_ + 1:]]); mouth[[0, -1], 0] = 0
def even(q, n):      # a closed line, mirrored about the middle, without its small waves
    f = np.vstack([q, (q * [-1, 1])[::-1][1:-1]]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([f, f[:1]]), axis=0), axis=1))]; t /= t[-1]; u = np.linspace(0, 1, 512, endpoint=False)
    z = np.interp(u, t, np.r_[f[:, 0], f[0, 0]]) + 1j * np.interp(u, t, np.r_[f[:, 1], f[0, 1]]); w = np.fft.fft(z); w *= np.exp(-(np.fft.fftfreq(512, 1 / 512) / n) ** 4); z = np.fft.ifft(w)[:257]; q = np.stack([np.maximum(z.real, 0), z.imag], 1); q[0, 0] = q[-1, 0] = 0; return q
mouth = even(mouth, 24 if LATE else 13)
def mk(k, L=.1529, H=.0404, n=12):
    """Hole of a side marker: a stadium 1.2 mm larger than the lens all round, laid out along the body's level line (not in the sheet's own plane, which is warped here)."""
    c = K.nearest([K.OPENINGS[k]['centre']])[0]; y = np.linspace(c[1] - .095, c[1] + .095, 400); P = np.stack([K.half_width(y, y * 0 + c[2]), y], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; l -= np.interp(c[1], y, l); r = H / 2 - 1e-5; t = np.radians(np.linspace(-90, 90, n + 1))
    u = np.r_[np.linspace(-(L / 2 - r), L / 2 - r, 14)[1:-1], L / 2 - r + r * np.cos(t), np.linspace(L / 2 - r, -(L / 2 - r), 14)[1:-1], -(L / 2 - r) - r * np.cos(t)]; v = np.r_[np.full(12, -r), r * np.sin(t), np.full(12, r), -r * np.sin(t)]
    return np.stack(K.param(np.stack([np.interp(u, l, P[:, 0]), np.interp(u, l, y), c[2] + v], 1), (1, 2)), 1)
nose_ln = cat(A([c_e[-1]]), c_e[::-1], lamp_low, c_nose, af_low[::-1], bot); nose_ln = np.vstack([nose_ln, mouth[::-1]]); near_m, near_b = from_(mouth, 1e-3), from_(bot, 1e-3); near_n = from_(c_nose, 1e-3); tight = lambda q: np.where(near_n(q), .0014, panelkit.GAP / 2)      # cover and wing stand closer than the opening panels do
if LATE: panelkit.MAIN.lines = [CRE]; panelkit.MAIN.offs = {id(CRE): [-.018, -.0145, -.0115, -.0085, -.0055, -.0027, 0, .0027, .0055, .0085, .0115, .0145, .018]}
nose_ = lambda name, holes: panel(name, nose_ln, [*holes, mk('marker_f')], mirror_a0=True, gap=tight, fine=[(K.surf(*FA), K.surf(*C_['arch_f'][iFA - 3]))], hole_flange=.02, fl_at=lambda q: np.where(near_m(q), .002, np.where(near_b(q), .030, FL)))
nose = nose_('nose', [fog] if LATE else [])      # 1999-2000: closed and smooth; the cover with openings came with the fog lamps
panelkit.MAIN.lines = []; panelkit.MAIN.offs = {}
def mouth_duct():
    q = mouth[::4]; tq = np.gradient(q, axis=0); tq[[0, -1], 1] = 0; tq /= np.linalg.norm(tq, axis=1)[:, None]; nq = np.stack([tq[:, 1], -tq[:, 0]], 1); nq *= np.sign((nq * (q - [0, q[:, 1].mean()])).sum(1).mean()); X0 = K.surf(q[:, 0] + nq[:, 0] * .0030, q[:, 1] + nq[:, 1] * .0030); X = K.surf(q[:, 0], q[:, 1]); wide = X0 - X; wide[[0, -1], 0] = 0; N = K.normals(q[:, 0], q[:, 1]); X[:, 0] = np.maximum(X[:, 0], 0); X[[0, -1], 0] = 0; w = ss((.365 - X[:, 2]) / .07); rows = []
    if not LATE:      # the duct narrows from the wide edge to its inner end
        e = even(nose_pts(MI), 13); ln = lambda p: np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; h = ln(q); g = ln(e); e = np.stack([np.interp(h / h[-1], g / g[-1], e[:, k]) for k in (0, 1)], 1); inner = K.surf(e[:, 0], e[:, 1]) - X; inner[[0, -1], 0] = 0
    for t in (0, .15, .4, .7, 1): d = np.stack([-.035 * t * (X[:, 0] / .39), t * (.060 + .015 * w), -.012 * w * t ** 1.3 - .004 * (1 - w) * t], 1); inw = np.stack([X[:, 0] * 0, X[:, 0] * 0, w - .5], 1) * .0045; rows.append(X - N * (.0030 if t == 0 else .002) + d + wide * max(1 - t / .4, 0) + (0 if LATE else inner * A([1, 0, 1]) * t ** .8))
    if TURBO:      # the Mazdaspeed's floor runs on to the lower edge of the charge air cooler (straight photo, solved camera)
        r = rows.pop(); w = ss((.352 - r[:, 2]) / .05)[:, None]; end = np.stack([r[:, 0], np.full(len(r), -.629), np.interp(r[:, 0], [0, .10, .22, .33, .368, .41], [.2555, .2570, .2700, .2870, .3040, .3420])], 1); r = r + (rows[-1] - r) * w; rows += [r + (end - r) * w * [1, u, u ** 1.6] for u in (.12, .26, .42, .58, .74, .88, 1)]
    f_ = [np.vstack([r, (r * [-1, 1, 1])[::-1][1:]]) for r in rows]; m = len(f_[0]); return new('duct', [tuple(p) for r in f_ for p in r], [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(rows) - 1) for k in range(m - 1)], 'paint')
def rim_at(x):      # rear edge of the cover's underside, 2001-05: from the loose cover, 15 mm higher as it hangs lower off the car
    a = np.interp(abs(x), [0, .125, .213, .326, .42, .472, .532], [-.590, -.586, -.580, -.562, -.531, -.500, -.445]); return float(a), .205
def underside():
    e = K.CURVES['bot_f']; e = e[np.argsort(e[:, 0])]; S = []
    for x in np.linspace(-.530, .530, 107):
        y0, z0 = float(np.interp(abs(x), e[:, 0], e[:, 1])), float(np.interp(abs(x), e[:, 0], e[:, 2])); y1, z1 = rim_at(x); S.append([(x, y0 + .004 + (y1 - y0 - .004) * t, z0 + .0025 + (z1 - z0) * (t ** .8)) for t in np.linspace(0, 1, 9)])
    return strip([[S[i][k] for i in range(len(S))] for k in range(9)], 'paint', thick=.0025)
def fog_pocket(s):
    """Deep pocket in the corner: its inner side runs out as a scoop towards the mouth, at its back stands the round seat of the lamp."""
    q = resample(fog, .004)[0]; T = np.roll(q, -1, 0) - np.roll(q, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([T[:, 1], -T[:, 0]], 1); n *= np.sign((n * (q - q.mean(0))).sum(1).mean())
    F_ = K.OPENINGS['fog_lamp']; c, r_ = F_['centre'], F_['radius']; X0 = K.surf(q[:, 0] - n[:, 0] * .0018, q[:, 1] - n[:, 1] * .0018) - K.normals(q[:, 0], q[:, 1]) * .0022; t = np.arctan2(X0[:, 2] - c[2], X0[:, 0] - c[0]); o_ = np.stack([np.cos(t), t * 0, np.sin(t)], 1); at = lambda r, y: A(c) + o_ * r + A([0, y, 0])
    E_ = at(r_ + .0050, .001); far = np.linalg.norm((X0 - E_)[:, [0, 2]], axis=1)[:, None]; R = [X0 + (E_ - X0) * A([1, 0, 1]) * u ** 1.15 + (E_ - X0) * A([0, 1, 0]) * (u ** (1 + 6 * np.minimum(far, .06))) for u in np.linspace(0, 1, 12)] + [at(r_ + .0035, -.0012), at(r_ + .0010, -.0012), at(r_, .0006), at(r_, .012)]
    return strip([np.vstack([r, r[:1]]) * [s, 1, 1] for r in R], 'paint', thick=.0016)
def seam_strip(s, q=None, ends=(.008, .014), up=.0025):
    """Black holder behind the seam between cover and wing: the two folds meet on it, so the seam is dark all along."""
    q = c_nose if q is None else q; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(ends[0], d[-1] - ends[1], 40); q = np.stack([np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1])], 1); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([T[:, 1], -T[:, 0]], 1)
    return strip([(K.surf(q[:, 0] + n[:, 0] * o, q[:, 1] + n[:, 1] * o) - K.normals(q[:, 0], q[:, 1]) * (FL + up)) * [s, 1, 1] for o in (-.009, 0, .009)], 'black_plastic', thick=.0015)
lip_flap = lambda: [] if LATE else [box((0, -.6335, .2310), (.200, .033, .002), 'black_plastic', .0005)]      # lengthens the fold of the lower lip over the gap to the under cover
part('bd_bumper_cover_f', nose, mouth_duct(), seam_strip(1), seam_strip(-1), *lip_flap(), *([underside(), fog_pocket(1), fog_pocket(-1)] if LATE else []), smooth=50)
if not LATE: part('bd_bumper_cover_f_fog', nose_('nose_fog', [fog]), mouth_duct(), seam_strip(1), seam_strip(-1), *lip_flap(), smooth=50)      # stands in for the closed one when the fog lamps are shown
# air guides: black plates from the corners of the mouth past the front member to the sides of the radiator
_gb = .2175 if LATE else .2335      # the ends of the mouth are closed down to just above the cover's floor (photo of a 1999 car: black panels at both ends, the towing eyes in front of them)
_wall = [box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, .002, z1 - z0), 'black_plastic', .0005) for x0, x1, y, z0, z1 in ((.3530, .3625, -.5905, .2580, .3960), (.3615, .5060, -.5905, _gb, .3960), (.3060, .3660, -.5240, .2540, .4120), *([(.2620, .3625, -.5905, .2165, .2620)] if LATE and not TURBO else []))]
both('bd_air_guide', box((.361, -.638, .3735), (.078, .002, .041), 'black_plastic', .0005), box((.361, -.6635, .3875 if LATE else .3935), (.078, .053, .002), 'black_plastic', .0005), box((.324, -.611, .3865), (.002, .054, .051), 'black_plastic', .0005), box((.324, -.572, .4117), (.012, .134, .0014), 'black_plastic', .0005), box((.324, -.537, .3855), (.002, .064, .053), 'black_plastic', .0005), *_wall)      # above the towing eye, upright in front of the front member's end plate, and beside the condenser
def fog_ring(s):
    """Fog lamps came with an option package: the opening is closed by a ring of its own in body colour, a flat raised rim and a wall that narrows back to the round lamp (three photos)."""
    q = resample(fog, .004)[0]; T = np.roll(q, -1, 0) - np.roll(q, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([T[:, 1], -T[:, 0]], 1); n *= np.sign((n * (q - q.mean(0))).sum(1).mean())
    row = lambda o, h: K.surf(q[:, 0] + n[:, 0] * o, q[:, 1] + n[:, 1] * o) + K.normals(q[:, 0] + n[:, 0] * o, q[:, 1] + n[:, 1] * o) * h
    c = K.OPENINGS['fog']['centre']; ye = float(K.front_y(c[0], c[2])) + .0545; X0 = row(-.0045, -.002); t = np.arctan2(X0[:, 2] - c[2], X0[:, 0] - c[0]); E_ = np.stack([c[0] + .0468 * np.cos(t), t * 0 + ye, c[2] + .0468 * np.sin(t)], 1)
    big = (q - q.mean(0)) * [1.225, 1.150] + q.mean(0) - [.0007, 0]; to = lambda f, h: (lambda p: K.surf(p[:, 0], p[:, 1]) + K.normals(p[:, 0], p[:, 1]) * h)(q + (big - q) * f)      # the rim is wider at the sides than above and below the lamp
    R = [to(1, .0004), to(.95, .0028), to(.84, .0036), to(.06, .0036), row(-.0030, .0022)] + [X0 + (E_ - X0) * A([u ** 1.25, u, u ** 1.25]) for u in (0, .15, .35, .6, .85, 1)]
    return strip([np.vstack([r, r[:1]]) * [s, 1, 1] for r in R], 'paint', thick=.0016)
if not LATE: part('bd_fog_ring_l', fog_ring(1), smooth=40); part('bd_fog_ring_r', fog_ring(-1), smooth=40)
fen = cat(c_s, seg(HR, DFT), c_df, seg(DFB, c_low[jf]), c_low[:jf + 1][::-1], af_up[::-1], c_nose[::-1], lamp_out[::-1]); both('bd_wing_f', panel('fender', fen, gap=tight, fl_at=lambda q: np.where(near_df(q), .0025, FL)))
door_ln = cat(c_df, c_sill[i1:i2 + 1], c_dr[::-1], c_belt[::-1])
sill = cat(c_sill[i1:i4 + 1], seg(RR_, low_r), c_low[jf:][::-1], seg(c_low[jf], DFB)); both('bd_sill', panel('sill', sill, weld=[wl]), smooth=50)
quarter = cat(c_dr, wl, ar_up, c_sm, tail_out, c_ts[::-1], c_ditch, c_deck[:iDT + 1][::-1]); ant = K.POINTS['ant']
import bootkit
_te, _ts = K.surf(c_te[:, 0], c_te[:, 1]), K.surf(c_ts[:, 0], c_ts[:, 1]); _ts = _ts if _ts[0, 1] < _ts[-1, 1] else _ts[::-1]; _e = np.interp(2.83, _ts[:, 1], _ts[:, 0]); _ez = np.interp(2.83, _ts[:, 1], _ts[:, 2])
def fold(q, up, dep=.0150, w=.010, at=None):
    """Folded edge behind a joint: hangs on the return of the panel on the side away from up and reaches w behind the other one, so no light comes through. at: the points of the joint where the sheet stands back from the skin (plate recess)."""
    X, N = K.surf(q[:, 0], q[:, 1]), K.normals(q[:, 0], q[:, 1]); t = np.gradient(X, axis=0); X = X if at is None else at; s = np.cross(t, N); s /= np.linalg.norm(s, axis=1)[:, None]; s *= np.sign(s @ A(up, float))[:, None]
    return [X + s * o - N * z for o, z in ((-.0046, .0060), (-.0046, dep - .002), (-.0030, dep), (w, dep))]
CHN = bootkit.channel(_te, _ts, [(_e - .036, 2.876, _ez - .040), (.462, 2.918, .757)], min(2.925, float(_ts[-1, 1]) - .010), .032); _nc = bootkit.N_FRONT - 1
_sb = fold(c_ts[K.surf(c_ts[:, 0], c_ts[:, 1])[:, 1] > min(2.925, float(_ts[-1, 1]) - .010)], (-1, 0, 0), .0155)
part('bd_quarter_l', panel('quarter_l', quarter, [fuel, slot(A(ant) + [.0010, 0, 0], .0285, .0285)], hole_flange=[FL, .0006], weld=[wl, c_ditch]), strip([q[_nc:] for q in CHN], 'paint', 'channel'), strip(_sb, 'paint', 'seam_back'), smooth=50); part('bd_quarter_r', mirror(panel('quarter_r', quarter, weld=[wl, c_ditch]), 'qr'), strip([q[_nc:] * [-1, 1, 1] for q in CHN], 'paint', 'channel'), strip([q * [-1, 1, 1] for q in _sb], 'paint', 'seam_back'), smooth=50)
fl_te = lambda q: np.where(near_te(q), .0035, FL)
part('bd_rear_deck', panel('deck', cat(A([c_te[-1]]), c_te[::-1], c_ditch, c_deck[iDT:]), mirror_a0=True, weld=[c_ditch], fl_at=fl_te), strip([full(q[:_nc + 1]) for q in CHN], 'paint', 'channel'), smooth=50)
BLZ = .8017; BLR = .0124; bl = [(.0630 + .0111 * math.cos(t), BLZ + BLR * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, 21)]; bl = _zx([0] + [q[0] for q in bl] + [0], [BLZ + BLR] + [q[1] for q in bl] + [BLZ - BLR]); bl[[0, -1], 0] = 0; near_bl = from_(bl, .0005)
def softer(a_, b_, r):
    """Joins line a_ to line b_ with a small round in place of the corner between them."""
    la = np.linalg.norm(a_ - a_[-1], axis=1); lb = np.linalg.norm(b_ - b_[0], axis=1); a1, b1 = a_[la > r], b_[lb > r]; c_ = a_[-1]; p_, q_ = [c_ + (x - c_) / np.linalg.norm(x - c_) * r for x in (a1[-1], b1[0])]; t = np.linspace(0, 1, 9)[:, None]; return np.vstack([a1, p_ * (1 - t) ** 2 + 2 * c_ * t * (1 - t) + q_ * t * t, b1])
trunk_ln = cat(A([c_te[-1]]), softer(c_te[::-1], c_ts, .007), tail_in, c_tb); trunk_ln = np.vstack([trunk_ln, bl[::-1]])      # round corner and short fold there: they swing past the deck's corner
part('bd_trunk_skin', panel('trunk', trunk_ln, mirror_a0=True, tight=near_bl, fl_at=lambda q: np.where(near_bl(q) | (np.linalg.norm(q - TF, axis=1) < .022), .0015, fl_te(q)), n_at=lambda q, N: np.where(near_bl(q)[:, None], A([[0, 1., 0]]), N)), smooth=50)
part('bd_fuel_door', panel('fuel', fuel, gap=.0015), smooth=50)
_x = K.surf(c_tb[:, 0], c_tb[:, 1]); _lb = fold(c_tb, (0, 0, 1), at=place(_zx(_x[:, 0], _x[:, 2] - .006))[0] + A([0, 0, .006])); _sm = c_sm if np.linalg.norm(c_sm[0] - RA) < np.linalg.norm(c_sm[-1] - RA) else c_sm[::-1]; _sX = K.surf(_sm[:, 0], _sm[:, 1]); _far = np.linalg.norm(_sX - _sX[0], axis=1) > .014; _bs = [q[_far] for q in fold(_sm, (0, 0, 1))]      # behind the lid's lower edge and behind the seam under the quarter
PIPE_CUT = [(-.4285, .285), (-.4300, .3060), (-.4430, .3130), (-.4570, .3215), (-.4740, .3280), (-.4940, .3310), (-.5140, .3285), (-.5300, .3200), (-.5420, .3075), (-.5480, .285)]      # room for the tail pipe in the lower edge, x and z: read from a loose cover and a straight photo from behind
def pipe_cut(o):
    """Cuts the arch for the tail pipe out of the cover's lower edge (an open sheet, so by planes and not with a solid) and folds the cut's edge inwards."""
    import bmesh
    L = smooth_path([V((x, 0, z)) for x, z in PIPE_CUT], 5); L = [(q[0], q[2]) for q in L]; bm = bmesh.new(); bm.from_mesh(o.data); near_ = lambda f: f.calc_center_median().y > 2.90 and -.60 < f.calc_center_median().x < -.38 and f.calc_center_median().z < .37
    for (x0, z0), (x1, z1) in zip(L, L[1:]):
        g = [f for f in bm.faces if near_(f) and min(v.co.x for v in f.verts) < max(x0, x1) + .004 and max(v.co.x for v in f.verts) > min(x0, x1) - .004]
        bmesh.ops.bisect_plane(bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), plane_co=(x0, 3, z0), plane_no=(z1 - z0, 0, -(x1 - x0)), dist=1e-6)
    R = A(L); ins = lambda x, z: sum(((a_[1] > z) != (b_[1] > z)) and x < (b_[0] - a_[0]) * (z - a_[1]) / (b_[1] - a_[1]) + a_[0] for a_, b_ in zip(R, np.roll(R, -1, 0))) % 2 == 1
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if near_(f) and ins(f.calc_center_median().x, f.calc_center_median().z)], context='FACES'); bm.to_mesh(o.data); bm.free()
    e_ = K.CURVES['bot_r'][::-1]; q = A([(-x, 3.06, z) for x, z in L if z > np.interp(-x, e_[:90, 0], e_[:90, 2]) + .0012])
    for _ in range(10): r = K.nearest(q); m = K.normal_at(q); q[:, 1] += ((r - q) * m).sum(1) / np.maximum(m[:, 1], .3)
    q = q * [-1, 1, 1]; return [o, strip([q + [0, -.0004, 0], q + [0, -.003, -.0008], q + [0, -.014, -.0012]], 'paint', 'pipe_edge', thick=.0012)]
part('bd_bumper_cover_r', *pipe_cut(panel('rear', cat(A([c_tb[-1]]), c_tb[::-1], tail_low, c_sm[::-1], ar_low, bot_r), [mk('marker_r')], mirror_a0=True, sk=REAR, tie=True, fine=[(K.surf(*RA), K.surf(*ar[iRA + 3]))], hole_flange=.02, fl_at=lambda q: np.where(from_(bot_r, 1e-3)(q), .025, FL))), strip([full(q[::-1]) for q in _lb], 'paint', 'fold_lid'), strip(_bs, 'paint', 'fold_l'), strip([q * [-1, 1, 1] for q in _bs], 'paint', 'fold_r'), *[seam_strip(s, _sm, (.003, .020), .0175 - FL) for s in (1, -1)], smooth=50)

# ------------------------------------------------------------------ outer door handle: a flap over a drop shaped bowl, both in body colour, the key at the rear end. Traced from a straight close-up; the scale from the key's place and the bowl's 183 mm
hpx = lambda q: sidep([(1.6296 + (a - 455) * .000407, .6720 + (1585 - b) * .000407) for a, b in q])
def soft(q, k=9, m=120):
    """Closed line through the points q with its corners softened."""
    q = A(q, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; u = np.linspace(0, s[-1], 512, endpoint=False); z = np.interp(u, s, np.r_[q[:, 0], q[0, 0]]) + 1j * np.interp(u, s, np.r_[q[:, 1], q[0, 1]]); f = np.fft.fft(z) / 512; w = np.fft.fftfreq(512, 1 / 512); f *= np.exp(-(w / k) ** 4); t = np.linspace(0, 1, m, endpoint=False); z = (f[None] * np.exp(2j * np.pi * t[:, None] * w[None])).sum(1); return np.stack([z.real, z.imag], 1)
HPX = [(80, 1590), (86, 1568), (106, 1536), (138, 1502), (175, 1480), (220, 1470), (300, 1465), (400, 1463), (470, 1465), (508, 1475), (526, 1497), (532, 1530), (530, 1565), (520, 1597), (500, 1621), (468, 1633), (400, 1637), (300, 1638), (180, 1638), (130, 1631), (97, 1614)]
hole_h = hpx(soft(HPX, 14)); FLAP = [(100, 1560), (112, 1541), (142, 1508), (178, 1486), (222, 1476), (300, 1471), (400, 1469), (468, 1471), (503, 1480), (519, 1500), (525, 1530), (526, 1553), (420, 1555), (300, 1558), (180, 1560)]
FRAME = [(86, 1590), (92, 1566), (180, 1565), (300, 1563), (420, 1560), (525, 1558), (524, 1575), (514, 1596), (496, 1616), (466, 1627), (400, 1631), (300, 1632), (180, 1632), (132, 1625), (101, 1609)]
CAV = [(118, 1590), (150, 1571), (220, 1568), (400, 1565), (412, 1575), (405, 1598), (385, 1611), (340, 1615), (200, 1615), (150, 1610)]; KEYC = hpx([(455, 1587)])[0]; key_h = hpx([(455 + 25 * math.cos(t), 1587 + 25 * math.sin(t)) for t in np.linspace(0, TAU, 32, endpoint=False)])
flap = panel('flap', hpx(soft(FLAP, 16)), gap=.0004, roll=.0022, flange=.006, step=.006, bstep=.005, lift=.0024, sk=PLAIN); cav = hpx(soft(CAV, 9)); frame_ = panel('hframe', hpx(soft(FRAME, 16)), [cav, key_h], gap=.0004, roll=.0016, flange=.007, hole_flange=.003, step=.005, bstep=.005, lift=.0006, sk=PLAIN)
def off_skin(q, d): X, N = K.surf(q[:, 0], q[:, 1]), K.normals(q[:, 0], q[:, 1]); return X + N * d
cm = cav.mean(0); bowl = strip([np.vstack([r, r[:1]]) for r in (off_skin(cav, -.0024), off_skin(cm + (cav - cm) * .97, -.009), off_skin(cm + (cav - cm) * [[.90, .92]], -.018), off_skin(cm + (cav - cm) * [[.72, .80]], -.0235), off_skin(cm + (cav - cm) * [[.35, .45]], -.025), off_skin(cm + (cav - cm) * [[.02, .02]], -.025))], 'paint')
both('bd_door_handle', frame_, bowl, smooth=45)
hc_ = V(K.surf(*KEYC)); hn = V(K.normals(*KEYC)); hu = V((0, 1, 0)); hu = (hu - hn * hu.dot(hn)).normalized(); hv = hn.cross(hu); hv = hv if hv.z > 0 else -hv; HP = lambda a, b, d: hc_ + hu * a + hv * b + hn * d; rl_ = Matrix((hu, hv, hn)).transposed()
pv0, pv1 = HP(-.108, .040, -.020), HP(-.020, .040, -.020); lug = lambda p: plate(round_poly([(-.007, -.026), (.007, -.026), (.007, .006), (-.007, .006)], .004), .005, p, hn, hv, material='black_plastic')
both('bd_door_handle_lever', flap, smooth=45); both('bd_door_handle_crank', cyl(pv0, pv1, .0028, 'zinc_yellow', 16), spring(pv0 + hu * .006, pv0 + hu * .040, .0062, .0011, 9, 'zinc_yellow'), lug(pv0), lug(pv1), box(HP(-.064, .026, -.012), (.070, .006, .012), 'black_plastic', .001, rot=rl_))
kc = hc_; both('bd_door_lock', lathe([(.0002, .0092), (.0016, .0090), (.0018, .0080), (-.0004, .0062), (-.0040, .0060), (-.0040, .0098)], kc, hn, 40, 'black_plastic', closed=True), cut(cyl(kc - hn * .0290, kc - hn * .0010, .00585, 'steel', 40, bevel=.0004), [box(kc - hn * .0010, (.0027, .0104, .0050), 'steel', 0, rot=rl_)]), box(kc - hn * .0027, (.0025, .0102, .0012), 'steel_dark', .0002, rot=rl_), cyl(kc - hn * .0290, kc - hn * .0310, .0085, 'zinc', 24, bevel=.0004), box(kc - hn * .0318 - hv * .008, (.008, .026, .0018), 'zinc', .0005, rot=rl_))

# ------------------------------------------------------------------ doors behind the skin
both('bd_door_skin', panel('door', door_ln, [hole_h], hole_flange=.006))
def x_in(z): return np.interp(z, [.25, .35, .50, .68, .76, .82], [.700, .698, .695, .690, .672, .655])
def level(N): N = N * [1, 1, 0]; return N / np.linalg.norm(N, axis=1)[:, None]
def door_in(P, e=0):      # moved level inwards: at the shoulder the sheet's own normal points up, the window needs its slot; the lower edge climbs inwards over the sill's tread
    X, N = K.surf(P[:, 0], P[:, 1]), level(K.normals(P[:, 0], P[:, 1])); e = np.broadcast_to(e, (len(P),)); Q = X + N * e[:, None]; Q[:, 2] += .036 * np.clip(-e / .10, 0, 1) * (1 - ss((X[:, 2] - .30) / .11)); return Q, N
DOOR_IN = Skin(K.surf, lambda a, b: level(K.normals(a, b)), door_in, [], [])
def door_depth(P): X, N = K.surf(P[:, 0], P[:, 1]), level(K.normals(P[:, 0], P[:, 1])); return np.maximum((X[:, 0] - x_in(X[:, 2])) / np.maximum(N[:, 0], .6), .012)
circ = lambda y, z, r, n=28: sidep([(y + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]); rect = lambda y0, y1, z0, z1, r=.018: sidep(round_poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r))
def notch(o, x, y, z):
    """Takes the corner in front of y, above z and inside x out of a sheet."""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data)
    for co, no in (((0, y, 0), (0, 1, 0)), ((0, 0, z), (0, 0, 1)), ((x, 0, 0), (1, 0, 0))): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, dist=1e-6)
    bmesh.ops.delete(b, geom=[f for f in b.faces if (c := f.calc_center_median()).x < x and c.y < y and c.z > z], context='FACES'); b.to_mesh(o.data); b.free(); return o
both('bd_door_shell', notch(panel('door_in', door_ln, [circ(.869, .461, .080) if YEAR >= 2001 else circ(.8725, .457, .080), rect(1.02, 1.26, .455, .665, .03), rect(1.40, 1.60, .44, .60, .03), rect(1.36, 1.50, .705, .735, .012), rect(.80, .90, .69, .72, .012), circ(1.32, .36, .016), circ(.680, .56, .012), circ(1.60, .37, .014)], gap=.013, roll=.007, flange=.03, hole_flange=.004, step=.011, bstep=.009, sk=DOOR_IN, lift=lambda P, l: -door_depth(P), fl_at=lambda q: np.where(abs(poly_dist(q, c_belt)[0]) < .02, .004, np.maximum(door_depth(q) - .010, .004)), rise=-1), .757, .795, .752))      # notch: the corner ends below the foot of the windscreen post; no flange along the belt: the window passes there
def tbeam(z0, z1, r=.0155):      # the maker's drawing shows two tubes with flattened ends; they end in front of the window's rear guide
    P = [V((float(K.half_width(y, z0 + (z1 - z0) * (y - .70) / .96)) - .030, y, z0 + (z1 - z0) * (y - .70) / .96)) for y in np.linspace(.70, 1.578, 15)]; return join([tube(P, r, 'steel_dark', 18, wall=.002), box(tuple(P[0] + V((0, .015, 0))), (.004, .045, .060), 'steel_dark', .001), box(tuple(P[-1]), (.004, .075, .060), 'steel_dark', .001)])      # the front plate ends short of the hinge
both('bd_door_beam', tbeam(.455, .520), tbeam(.385, .415), smooth=30)
yl = float(np.interp(-.640, -K.CURVES['door_r'][:, 2], K.CURVES['door_r'][:, 1])) - .022; LZ = .640; door_hardware(yl, LZ, .656, .6045, True)
both('bd_door_handle_rod', tube(fillet_path([HP(-.062, .022, -.020), HP(-.044, .006, -.036), (.734, 1.632, .678), (.734, yl - .030, LZ + .046), (.734, yl - .026, LZ + .030)], .005), .0020, 'zinc', 10), tube(fillet_path([kc - hn * .0325 - hv * .018, kc - hn * .0400 - hv * .019, (.733, kc.y + .012, kc.z - .022), (.732, yl - .040, LZ + .040), (.730, yl - .034, LZ + .024)], .004), .0018, 'zinc', 10))

# ------------------------------------------------------------------ bonnet: inner frame after a photo from below, hinges, latch, prop
fx = lambda y: .125 + .40 * (y + .42); w_ = .030; two = lambda q, r=.022: [poly(q, r), poly([(-a, b) for a, b in q[::-1]], r)][:1]      # the ribs spread from the lock to the rear corners
HPK = [poly([(0, -.44), (fx(-.44) - w_, -.44), (fx(-.17) - w_, -.17), (0, -.17)]), poly([(0, -.11), (fx(-.11) - w_, -.11), (fx(.085) - w_, .085), (0, .085)], .03), poly([(.020, .135), (fx(.135) - w_, .135), (fx(.225) - w_, .225), (.020, .225)]), poly([(.020, .265), (fx(.265) - w_, .265), (fx(.36) - w_, .36), (.020, .36)]),
       poly([(fx(-.40) + w_, -.40), (.40, -.43), (.52, -.33), (.535, -.23), (fx(-.23) + w_, -.23)], .03), poly([(fx(-.17) + w_, -.17), (.545, -.17), (.560, .07), (fx(.07) + w_, .07)], .03), poly([(fx(.115) + w_, .115), (.560, .115), (.550, .30), (fx(.25) + w_, .25)], .022)]
hol = [ell((.165, -.52), .012, .012), ell((.300, -.50), .012, .012), ell((.575, -.10), .007, .022), ell((.575, .05), .007, .022), ell((.578, .22), .007, .022), ell((.150, .392), .014, .014)]
_ac = [par(A([[x, y, K.top_z(x, y)]]))[0, 0] for x, y in ((.020, .440), (.555, .575))]; cow_in = c_cowl - np.stack([c_cowl[:, 0] * 0, .036 * sum(1 - ss((abs(c_cowl[:, 0] - a) - .022) / .025) for a in _ac)], 1); NZ = par(np.stack([[.150, .150], [.36, .395], [K.top_z(.150, .36), K.top_z(.150, .395)]], 1))
def roomy(lift, boxes):
    """Raises a frame over things that stand below it. boxes: x0, x1, y0, y1 and the height that must stay free."""
    def f(P, l):
        X, N = K.surf(P[:, 0], P[:, 1]), K.normals(P[:, 0], P[:, 1]); d = -lift(P, l)
        for x0, x1, y0, y1, z in boxes: o = np.hypot(np.maximum(np.maximum(x0 - X[:, 0], X[:, 0] - x1), 0), np.maximum(np.maximum(y0 - X[:, 1], X[:, 1] - y1), 0)); d = np.minimum(d, np.maximum((X[:, 2] - z - .002) / N[:, 2], .003) + .6 * o)
        return -d
    return f
hood_ln = lambda cw_: cat(A([c_e[-1]]), c_e[::-1], lamp_top, c_s, cw_)
part('bd_hood_frame', panel('hood_in', hood_ln(cow_in), hol, gap=.013, roll=.001, flange=0, hole_flange=0, step=.0085, sk=PLAIN, mirror_a0=True, lift=roomy(rib_lift(HPK, .021, keep=[(lamp_top, .022), (c_cowl, .030), (NZ, .018)]), [(.385, .512, .306, .406, .8325)] + ([(.040, .150, -.165, -.105, .795), (.040, .110, -.130, -.030, .806)] if LATE and not TURBO else []))), smooth=60)      # second and third place: oil control valve with its plug, and the pipe behind it, 2001-05
LY = float(K.CURVES['hood_e'][-1][1]) + .050; sz = K.top_z(0, LY) - .016
part('bd_hood_striker', tube(fillet_path([(-.018, LY, sz), (-.018, LY, sz - .045), (.018, LY, sz - .045), (.018, LY, sz)], .008), .0045, 'zinc_yellow', 14), plate(round_poly([(-.045, -.020), (.045, -.020), (.045, .022), (-.045, .022)], .006), .003, (0, LY, sz - .0125), X_, Y_, material='zinc_yellow'), *[bolt((x, LY + y, sz - .014), (0, 0, -1), .006, .010) for x in (-.036, .036) for y in (-.010, .012)])
zl = sz - .040; part('bd_hood_latch', plate(round_poly([(-.045, -.070), (.045, -.070), (.045, .010), (.030, .022), (.010, .022), (.010, -.014), (-.010, -.014), (-.010, .022), (-.030, .022), (-.045, .010)], .003), .0025, (0, LY + .011, zl), X_, Z_, material='zinc_yellow'), cyl((.022, LY + .004, zl - .050), (.022, LY + .015, zl - .050), .006, 'steel', 16), cyl((-.024, LY + .004, zl - .004), (-.024, LY + .015, zl - .004), .006, 'steel', 16), spring((-.030, LY + .004, zl - .010), (.018, LY + .004, zl - .052), .005, .0012, 9), plate(round_poly([(-.030, -.010), (.026, -.010), (.026, .002), (-.012, .002), (-.012, .010), (.026, .010), (.026, .018), (-.030, .018)], .003), .004, (0, LY + .007, zl - .008), X_, Z_, material='steel_dark'))
part('bd_hood_safety_hook', tube(smooth_path([(.034, LY, zl - .040), (.036, LY - .006, zl + .002), (.036, LY - .012, zl + .024), (.030, LY - .006, zl + .032), (.020, LY, zl + .028)], 6), .003, 'zinc_yellow', 12), plate(round_poly([(-.010, -.020), (.012, -.020), (.012, .006), (-.010, .006)], .004), .0025, (.036, LY - .012, zl + .004), X_, Y_, material='zinc_yellow'))
HAX = K.HINGES['hood']['at']
def hhinge():      # stamped arm with an upturned rim, two bolts into the bonnet (photo of a loose pair)
    a = top(.590, .52, .024); pv = V((.622, HAX[1], HAX[2])); S = []
    for p, w in zip(smooth_path([a + V((0, -.078, .005)), a, a + V((.012, .050, -.016)), pv + V((0, -.035, -.012)), pv], 6), np.linspace(.015, .011, 25)): S.append([tuple(p + V(q)) for q in ((-w, 0, .0095), (-w, 0, -.0025), (w, 0, -.0025), (w, 0, 0), (-w + .0025, 0, 0), (-w + .0025, 0, .0095))])
    return join([loft(S, 'paint'), ring(pv, X_, .013, .005, .028, 'paint')] + [bolt(tuple(a + V((.004, y, -.004))), (0, 0, -1), .008, .012) for y in (-.060, -.012)])
both('bd_hood_hinge_arm', hhinge()); both('bd_hood_hinge_base', cyl((.602, HAX[1], HAX[2]), (.642, HAX[1], HAX[2]), .0048, 'steel', 16), plate(round_poly([(-.020, -.024), (.020, -.024), (.020, .050), (.004, .050), (-.020, .020)], .008), .0035, (.622, HAX[1] + .012, HAX[2] - .026), X_, Y_, material='paint'), box((.604, HAX[1] + .006, HAX[2] - .012), (.003, .036, .030), 'paint', .001), box((.640, HAX[1] + .006, HAX[2] - .012), (.003, .036, .030), 'paint', .001), *[bolt((.622 + x, HAX[1] + y, HAX[2] - .024), (0, 0, 1), .008, .015) for x, y in ((.006, .004), (.008, .046))])
p0_, p1_ = V((.315, -.474, .6490)), V((-.315, -.530, .6440)); part('bd_hood_prop', tube(fillet_path([p0_ - Z_ * .014, p0_ + Z_ * .006, p1_, p1_ - Z_ * .022], .008), .0038, 'zinc', 12)); part('bd_hood_prop_clip', box(p0_.lerp(p1_, .88) - Z_ * .001, (.016, .014, .014), 'black_plastic', .003), ring(p0_ - Z_ * .006, Z_, .010, .0042, .014, 'black_plastic'))      # in front of the radiator's top tank, between the lamps
e0 = K.nearest(K.CURVES['hood_e'][::-1]); e0[0, 0] = 0; e0 = e0[e0[:, 0] < .345][::4]; e0[:, 0] = np.maximum(e0[:, 0], 0)
def retainer(mat):      # stamped plate behind the cover's edge with a rubber lip along the front (four photos of a loose one; scale from the lip's length between the lamps). 1999-2000 have the same plate in bare metal: on a photo from above its holes stand at the same places within 2 %
    ye = lambda x: float(np.interp(abs(x), e0[:, 0], e0[:, 1]))
    dy_ = lambda x, y: y - ye(.29) + (ye(.29) - ye(x)) * .55; R = [(0, dy_(0, LY - .008)), (.013, dy_(.013, LY - .008)), (.017, dy_(.017, LY - .021)), (.050, dy_(.050, LY - .021)), (.056, dy_(.056, LY - .008)), (.070, .062), (.072, .090), (.082, .098), (.163, .098), (.176, .092), (.215, .100), (.252, .098), (.264, .112), (.274, .124), (.290, .128), (.304, .120), (.316, .090), (.338, .062), (.345, .042), (.338, .014)]
    yb0 = -.557; z0_ = .5925; zf = float(np.interp(.29, e0[:, 0], e0[:, 2])) - .026; v = V((0, ye(.29) - yb0, zf - z0_)).normalized(); o_ = V((0, yb0, z0_)); k_ = v.y
    front = [(x, (ye(x) + .006 - yb0) / k_) for x in np.linspace(-.338, .338, 41)]; back = [(x, (ye(.29) + d - yb0) / k_ - (ye(.29) - ye(x)) / k_ * .55) for x, d in R]
    pl_ = plate(front + back[::-1][1:] + [(-x, w) for x, w in back[1:-1]], .0014, o_, X_, v, [*[(s * .290, 0, .0050) for s in (-1, 1)], *[(s * .120, (ye(.29) + .070 - yb0) / k_ - (ye(.29) - ye(.12)) / k_ * .55, .0050) for s in (-1, 1)], *[[(s * a, (ye(.29) + d - yb0) / k_ - (ye(.29) - ye(a)) / k_ * .55) for a, d in ((.176, .050), (.196, .046), (.214, .052), (.222, .070), (.210, .086), (.180, .084))][::s] for s in (-1, 1)]], mat, .0004)
    ribs = [box(o_ + v * ((ye(.29) + .052 - yb0) / k_ - (ye(.29) - ye(x)) / k_ * .55) + X_ * (s * x) + v.cross(X_) * .0006, (.007, .046, .0030), mat, .0012, rot=Matrix((X_, v, X_.cross(v))).transposed()) for s in (-1, 1) for x in (.102, .142)]
    lip = strip([full(np.stack([e0[:, 0], e0[:, 1] + dy, e0[:, 2] + dz], 1)) for dy, dz in ((.010, -.0245), (.004, -.0235), (-.0015, -.019), (-.0005, -.012), (.003, -.0085))], 'rubber', thick=.0022)
    if not LATE:      # the beads and plugs of that photo (+-5 mm)
        q_ = lambda x, d: o_ + X_ * x + v * ((ye(.29) + d - yb0) / k_ - (ye(.29) - ye(abs(x))) / k_ * .55); ribs += [box(q_(s * x, d) + v.cross(X_) * .0006, (.007, l, .0030), mat, .0012, rot=Matrix((X_, v, X_.cross(v))).transposed()) for s in (-1, 1) for x, d, l in ((.208, .030, .024), (.255, .034, .024))]
        ribs += [cyl(q_(s * .289, .088) + Z_ * -.002, q_(s * .289, .088) + Z_ * .0022, .0095, 'black_plastic', 24, bevel=.0008) for s in (-1, 1)] + [bolt(q_(s * .120, .070) + Z_ * .0008, (0, 0, 1), .006, .012) for s in (-1, 1)] + [bolt(q_(0, -.003) + Z_ * .0008, (0, 0, 1), .006, .012)]
    return [pl_, *ribs, lip, *[bolt(o_ + X_ * (s * .290) + V((0, 0, .0008)), (0, 0, 1), .006, .014) for s in (-1, 1)]]
part('bd_nose_retainer', *retainer('steel_dark' if LATE else 'zinc'), smooth=40)
# no piece may leave its place: a wrong outline once made the nose as long as the car
for k_, y_ in dict(bd_bumper_cover_f=-.10, bd_hood_skin=.78, bd_wing_f_l=.85, bd_wing_f_r=.85).items():
    m_ = max((bpy.data.objects[k_].matrix_world @ v.co).y for v in bpy.data.objects[k_].data.vertices)
    if m_ > y_: raise ValueError(f'{k_} reaches back to y {m_:.3f}')

# ------------------------------------------------------------------ boot lid: inner frame after a photo of the open lid, hinges, crossed springs, latch below, striker on the lid, lock in the plate's recess
g_ = lambda y: .095 + .30 * (2.86 - y) / .36; TP = [poly([(.022, 2.555), (g_(2.555) - .028, 2.555), (g_(2.83) - .028, 2.83), (.022, 2.83)], .025), poly([(g_(2.60) + .028, 2.60), (.420, 2.56), (.425, 2.83), (g_(2.83) + .028, 2.83)], .025)]
_tp = lambda q: par(A([[x, y, float(K.top_z(x, y))] for x, y in q]))
bl_in = np.vstack([_tp([(0, 2.950), (.03, 2.950), (.06, 2.950), (.085, 2.950), (.105, 2.952), (.117, 2.960), (.122, 2.972)]), _zx([.123, .128, .140, .148, .150, .150, .145, .135, .118, .108, .102, .098, .090, .06, .03, 0], [.806, .797, .792, .787, .778, .766, .759, .757, .757, .759, .764, .771, .774, .774, .774, .774])]); bl_in[[0, -1], 0] = 0      # bay for the high brake lamp's case and the holders of the plate lamps' bulbs
trunk_in = np.vstack([cat(A([c_te[-1]]), c_te[::-1], c_ts, tail_in, c_tb), bl_in[::-1]])
def seal_bead():      # low bead across the frame that presses on the rubber seal; the striker is bolted under it
    x = np.linspace(0, .43, 60); y = np.interp(x, *zip(*bootkit.SEAL_NB)); q = lambda dy, z: np.stack([x, y + dy, np.broadcast_to(z, x.shape)], 1); zf = np.array([float(np.ravel(K.top_z(a, b))[0]) for a, b in zip(x, y)]) - .023; return strip([full(k) for k in (q(-.042, zf), q(-.030, .7770), q(-.026, .7755), q(.014, .7755), q(.018, .7770), q(.030, np.where(x < .128, .7785, np.minimum(zf, .797))))], 'paint', 'bead')
part('bd_trunk_frame', wall_hole(seal_bead(), (.046, 2.903, .7930), (0, -.924, -.382), .0062), panel('trunk_in', trunk_in, [ell((.455, 2.66), .007, .022), ell((.455, 2.74), .008, .010), ell((.12, 2.505), .024, .008)], gap=.012, roll=.001, flange=0, hole_flange=0, step=.0085, sk=PLAIN, mirror_a0=True, lift=rib_lift(TP, .020)), smooth=60)      # leaves room for the plate lamps at (+-.125, 3.016), z up to .745
TAX = K.HINGES['trunk']['at']; TAB = (0, 2.360, .810)      # the lid's pin; the torsion bars are laid out from TAB
ARM = [(0.444, 2.605, 0.8101), (0.4438, 2.5887, 0.8139), (0.4437, 2.5721, 0.8157), (0.4438, 2.5553, 0.8154), (0.444, 2.5389, 0.8121), (0.4441, 2.5241, 0.8044), (0.4437, 2.5158, 0.7903), (0.4436, 2.514, 0.7737), (0.4444, 2.5109, 0.7572), (0.4456, 2.5058, 0.7414), (0.447, 2.4985, 0.7263), (0.4484, 2.4888, 0.7128), (0.4496, 2.4763, 0.7018), (0.4505, 2.4614, 0.6942), (0.4513, 2.4454, 0.6895), (0.4523, 2.4289, 0.6869), (0.4539, 2.4122, 0.6862), (0.4583, 2.3964, 0.6885), (0.464, 2.3845, 0.6985), (0.467, 2.3754, 0.7122), (0.4689, 2.3687, 0.7275), (0.4703, 2.3642, 0.7435), (0.4716, 2.3613, 0.7599), (0.4728, 2.3597, 0.7766), (0.4739, 2.3594, 0.7933), (0.475, 2.36, 0.81)]
def thinge():
    """Hinge arm: from the pin down behind the rain channel, a round bend that leans inboard and up again inside the rubber seal. Clear of all of them from 0 to 60 degrees."""
    e = V((.444, 2.505, K.top_z(.444, 2.505) - .024)); pv = V((.475, TAX[1], TAX[2]))
    return join([tube(smooth_path([V(q) for q in ARM] + [pv], 4), .0085, 'paint', 14), box(tuple(e + V((0, .055, -.005))), (.030, .095, .005), 'paint', .0015), ring(pv, X_, .012, .0055, .024, 'paint')] + [bolt(tuple(e + V((0, y, -.0065))), (0, 0, -1), .006, .012) for y in (.025, .085)])
both('bd_trunk_hinge', thinge()); _hb = lambda x, y, z, *d: box((x, TAX[1] + y, TAX[2] + z), d, 'paint', .001)      # open below: the arm swings through between the two side plates
both('bd_trunk_hinge_base', _hb(.475, -.0195, -.002, .052, .004, .040), _hb(.452, -.002, -.004, .003, .030, .032), _hb(.498, 0, -.004, .003, .034, .032), _hb(.505, 0, -.0185, .016, .034, .003), _hb(.4455, -.004, -.0185, .013, .026, .003), cyl((.448, TAX[1], TAX[2]), (.502, TAX[1], TAX[2]), .0052, 'steel', 16))
def tbar(s):
    """Torsion bar: its lever presses from the front against its own hinge arm; the far end is a loop held by two saddles on the wall behind."""
    y, z = (TAB[1] + .020, TAB[2] - .044) if s > 0 else (TAB[1] + .010, TAB[2] - .032); ye, ze = TAB[1] + (.0595 if s > 0 else .0570), TAB[2] - (.053 if s > 0 else .025)
    return join([tube(fillet_path([(s * .4835, 2.3479, .7670), (s * .452, 2.3479, .7670), (s * .428, y, z), (-s * .405, y, z), (-s * .405, ye, ze), (-s * .362, ye, ze)], .006), .0032, 'steel_dark', 12)] + [box((-s * x, ye + .0002, ze), (.008, .0078, .012), 'zinc_yellow', .001) for x in (.394, .370)])
part('bd_trunk_bar_l', tbar(1)); part('bd_trunk_bar_r', tbar(-1)); part('bd_trunk_bar_clip', box((0, TAB[1] + .015, TAB[2] - .038), (.014, .022, .030), 'white_plastic', .003))
LT = V((0, 2.9300, .690)); part('bd_trunk_latch', plate(round_poly([(-.032, -.040), (.032, -.040), (.032, .034), (.010, .034), (.010, .004), (-.010, .004), (-.010, .034), (-.032, .034)], .004), .003, LT, X_, Z_, material='zinc_yellow'), plate(round_poly([(-.024, -.020), (.018, -.020), (.018, -.012), (-.010, -.006), (-.010, .010), (-.024, .010)], .003), .005, LT - Y_ * .005, X_, Z_, material='steel_dark'), cyl(LT + V((-.018, -.010, -.004)), LT + V((-.018, .003, -.004)), .005, 'steel', 14), spring(LT + V((.022, -.006, -.030)), LT + V((.022, -.006, .010)), .005, .0011, 9), *[cyl(LT + V((x, .0015, -.030)), LT + V((x, .0125, -.030)), .0055, 'zinc_yellow', 16) for x in (-.022, .022)], *[bolt(LT + V((x, -.0015, -.030)), (0, -1, 0), .006, .012) for x in (-.022, .022)])
zt = .7735; part('bd_trunk_striker', tube(fillet_path([(-.013, 2.929, zt), (-.013, 2.929, .694), (.013, 2.929, .694), (.013, 2.929, zt)], .008), .0042, 'zinc_yellow', 14), plate(round_poly([(-.036, -.012), (.036, -.012), (.036, .010), (-.036, .010)], .006), .003, (0, 2.922, zt), X_, Y_, material='zinc_yellow'), *[bolt((x, 2.921, zt - .0015), (0, 0, -1), .006, .012) for x in (-.026, .026)])
nk = V((-.058, 1., -.045)).normalized(); pk = V((-.200, float(floor_y(.200, .578)), .578)); _u = V((-1, 0, 0)); _u = (_u - nk * nk.dot(_u)).normalized(); _r = Matrix((_u, nk.cross(_u), nk)).transposed()
part('bd_trunk_lock', lathe([(.0002, .0130), (.0022, .0128), (.0030, .0112), (.0010, .0078), (-.0060, .0076), (-.0060, .0130)], pk, nk, 44, 'chrome', closed=True), cut(cyl(pk - nk * .034, pk - nk * .0005, .0072, 'steel', 40, bevel=.0005), [box(pk - nk * .0005, (.0027, .0104, .0044), 'steel', 0, rot=_r)]), box(pk - nk * .0350, (.030, .012, .0020), 'zinc_yellow', .0006, rot=_r))
part('bd_trunk_lock_rod', tube(fillet_path([pk - nk * .036 + V((.010, 0, 0)), pk + V((.050, -.060, .030)), (-.050, 2.922, .664), (-.024, 2.922, .672)], .010), .0018, 'zinc', 10))
both('bd_trunk_buffer', lathe([(0, 0), (0, .008), (.004, .010), (.012, .0095), (.017, .006), (.0175, 0)], (.445, 2.86, K.top_z(.445, 2.86) - .024), (0, 0, -1), 24, 'rubber'))

# ------------------------------------------------------------------ fuel lid's pocket, beams behind the covers, badges, plates for the hardtop
fuel_fittings(fuel)
def skirt():      # separate strip under the middle of the front cover (exploded view: five screws from below; its height from a photo)
    S = []
    for x in np.linspace(-.42, .42, 85):
        if LATE:      # a low strip of rubber under the rear edge of the cover's underside
            y0, z0 = rim_at(x); h = .015 * (1 - ss((abs(x) - .33) / .09) * .7); S.append([(x, y0 - .012, z0 - .0015), (x, y0 + .010, z0 - .0015), (x, y0 + .010, z0 - .0045), (x, y0 - .006, z0 - .0045), (x, y0 - .001, z0 - h - .004), (x, y0 - .005, z0 - h - .004)]); continue
        z0 = float(np.interp(abs(x), K.CURVES['bot_f'][::-1, 0], K.CURVES['bot_f'][::-1, 2])) if K.CURVES['bot_f'][0, 0] > K.CURVES['bot_f'][-1, 0] else float(np.interp(abs(x), K.CURVES['bot_f'][:, 0], K.CURVES['bot_f'][:, 2])); y0 = float(K.front_y(abs(x), z0 + .004)); h = .030 * (1 - ss((abs(x) - .34) / .08) * .75)
        S.append([(x, y0 + .006, z0 + .006), (x, y0 + .026, z0 + .006), (x, y0 + .026, z0 + .003), (x, y0 + .0095, z0 + .001), (x, y0 + .0145, z0 - h), (x, y0 + .0110, z0 - h)])
    return loft(S, 'black_plastic')
part('bd_air_dam_skirt', skirt(), *[bolt((x, rim_at(x)[0] + .004, .2005) if LATE else (x, float(K.front_y(abs(x), .235)) + .020, .2245 + .075 * x * x), (0, 0, -1), .006, .010) for x in (-.36, -.18, 0, .18, .36)], smooth=40)
def fbeam():      # stamped tray after the maker's exploded view: top plate with ribs across, front flange that follows the cover, short lip below
    S = []
    for x in np.linspace(-.58, .58, 117):
        yf = float(K.front_y(abs(x), .46)) + .034; yb_ = max(-.6845, yf + .030); f_ = min(1, (yb_ - yf) / .055); r_ = .005 * sum(1 - ss((abs(abs(x) - c) - .010) / .008) for c in (.045, .135, .225)); e_ = .022 * ss((abs(x) - .47) / .10); zt_, zb_ = .507 - e_ * .4, .432 + e_
        S.append([(x, yf, zt_), (x, yf + .020 * f_, zt_), (x, yf + .028 * f_, zt_ + r_), (x, yb_ - .024 * f_, zt_ + r_), (x, yb_ - .016 * f_, zt_), (x, yb_, zt_), (x, yb_, zt_ - .002), (x, yb_ - .016 * f_, zt_ - .002), (x, yb_ - .024 * f_, zt_ + r_ - .002), (x, yf + .028 * f_, zt_ + r_ - .002), (x, yf + .020 * f_, zt_ - .002), (x, yf + .002, zt_ - .002), (x, yf + .002, zb_ + .002), (x, yf + .020 * f_, zb_ + .002), (x, yf + .020 * f_, zb_), (x, yf, zb_)])
    return loft(S, 'steel_dark')
part('bd_beam_f', fbeam(), *[bolt((s * .392, -.6845, .506), (0, 0, 1), .008, .016) for s in (-1, 1)], smooth=35)      # sits on the tips of the body's two bracket plates (sh_bumper_bracket): no stays of its own
def stay_r(s):      # its foot lies on the tail panel, which leans back towards the top
    yt = lambda z: 2.9535      # rear face of the tail panel and its bracket
    y1 = float(yb(.30)) - .062 - .040; arm = [(-.040, .431), (.040, .431), (.040, .499), (-.040, .499)]
    return join([loft([[(s * .300 + a, yt(z), z) for a, z in arm], [(s * .300 + a, y1, z) for a, z in arm]], 'steel_dark'), loft([[(s * .300 + a * .130, yt(z) + d, z) for a, d in ((-.5, 0), (.5, 0), (.5, .005), (-.5, .005))] for z in (.418, .512)], 'steel_dark')] + [bolt((s * .300 + dx, yt(.465 + dz) + .005, .465 + dz), (0, 1, 0), .008, .02) for dx in (-.052, .052) for dz in (-.036, .036)])
xs = np.linspace(-.56, .56, 41); yb = lambda x: float(K.rear_y(abs(x), .47)); part('bd_beam_r', beam([(x, yb(x) - .062) for x in xs], .420, .505, .050, 'cast_alu'), smooth=40); part('bd_beam_stay_r_l', stay_r(1)); part('bd_beam_stay_r_r', stay_r(-1))
def winged(p, w=.052, h=.040):
    """The maker's emblem as a plain shape: a flat ring with two wings that meet in a V. p: its middle on the skin."""
    p = A(p); n = V(K.normal_at([p])[0]); n.x = 0; n.normalize(); u = X_; v = n.cross(u); v = v if v.z > 0 else -v; o = V(p) + n * .0016; el = lambda a, b, m=72: [(a * math.copysign(abs(math.cos(t)) ** .86, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** .86, math.sin(t))) for t in np.linspace(0, TAU, m, endpoint=False)]      # a little squarer than an ellipse
    hw_ = [(-.36, .34), (-.19, .23), (-.06, .15), (0, .05), (.06, .15), (.19, .23), (.36, .34), (.45, .23), (.33, .18), (.19, .09), (.08, -.03), (0, -.18), (-.08, -.03), (-.19, .09), (-.33, .18), (-.45, .23)]; wing = [(a * w, c * h) for a, c in hw_]
    return [plate(el(w / 2, h / 2), .0032, o, u, v, [el(w / 2 * .865, h / 2 * .895)], 'chrome', .0010), plate(round_poly(wing, [.001, .004, .003, .0015, .003, .004, .001, .001, .004, .004, .002, .0015, .002, .004, .004, .001], 4), .0032, o, u, v, material='chrome', bevel=.0010)]
part('bd_badge_nose', *winged(*(((0, -.7361, .5846), .087, .068) if LATE else (K.POINTS['badge'], .062, .048)))); part('bd_badge_rear', *winged((0, float(K.rear_y(0, .761)), .761), .058, .046))
def cover_y(x, z):      # the badges sit on the cover as built, above the ledge
    x, z = [q * 1. for q in np.broadcast_arrays(np.atleast_1d(abs(A(x, float))), np.atleast_1d(A(z, float)))]; a = x.copy()
    for _ in range(6): q = place(_zx(a, z))[0]; a = a + x - q[:, 0]
    return q[:, 1] if len(q) > 1 else q[0, 1]
panelkit.TAIL_Y = cover_y
if not TURBO: part('bd_badge_miata', *miata_plate(.338, .611, .0015, 'black_plastic_gloss', 'MX-5', .0082, 'zinc')); part('bd_badge_mazda', maker_letters(-.338, .611, .0006, .0165))
if YEAR >= 2001:
    part('bd_trunk_actuator', box((.066, 2.9265, .684), (.044, .026, .040), 'black_plastic', .004), cyl((.044, 2.926, .688), (.022, 2.923, .688), .0022, 'zinc', 12), box((.066, 2.9445, .684), (.060, .003, .030), 'zinc', .001), box((.086, 2.922, .672), (.014, .012, .014), 'white_plastic', .002))
if YEAR >= 2002:      # T handle inside the boot (owner's book of 2002): hangs folded in the dish that the lining carries at (-.446, 2.853, .7225)
    h_ = V((-.446, 2.838, .7225)); part('bd_trunk_escape_handle', plate(round_poly([(-.028, -.006), (.028, -.006), (.028, .006), (.006, .008), (.005, .034), (-.005, .034), (-.006, .008), (-.028, .006)], [.004, .004, .004, .003, .003, .003, .003, .004]), .005, h_ - Z_ * .012, X_, Z_, material='label_yellow' if 'label_yellow' in MATS else 'white_plastic', bevel=.0015), tube(smooth_path([h_ + Z_ * .020, h_ + V((0, .010, .024)), h_ + V((0, .030, .018)), (-.300, 2.915, .705), (-.120, 2.918, .690), (-.030, 2.920, .688)], 8), .0012, 'steel', 8))
if TURBO: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(K.__file__)), 'systems', 'body_turbo.py')).read(), 'body_turbo.py', 'exec'))
TF_, DT_ = K.surf(*TF), K.surf(*DT); both('bd_hardtop_striker', *hardtop_plate(DT_, TF_, False), smooth=40)

part('bd_ws_frame', windscreen_frame(), smooth=50); part('bd_cowl_grille', cowl_grille(True), smooth=50)
flat_normals_all([k for k in ('bd_hood_skin', 'bd_bumper_cover_f', *(() if LATE else ('bd_bumper_cover_f_fog',)), 'bd_bumper_cover_r', 'bd_wing_f_l', 'bd_wing_f_r', 'bd_door_skin_l', 'bd_door_skin_r', 'bd_sill_l', 'bd_sill_r', 'bd_quarter_l', 'bd_quarter_r', 'bd_rear_deck', 'bd_trunk_skin', 'bd_fuel_door')])
export('body')
