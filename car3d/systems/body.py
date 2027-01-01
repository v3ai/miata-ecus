"""Outer painted body: panels cut from the measured skin (skin.py) along the measured shut lines, with rolled edges; inner frames, hinges, latches, beams."""
import sys, os
import numpy as np
from lib import *
if YEAR >= 1999: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'body_nb.py')).read(), 'body_nb.py', 'exec')); sys.exit(0)      # the second generation has its own body
import skin as K
from susp_if import _cut
from mathutils import Matrix, Vector as V
from panelkit import *
import panelkit
reset()

# ------------------------------------------------------------------ curves in the skin's own (a, b) plane
HF, HR = par(K.CURVES['hood_s'][0])[0], par(K.CURVES['hood_s'][-1])[0]
c_e = level(par(K.CURVES['hood_e']), 6, HF); c_e[-1, 0] = 0; c_s = cu('hood_s', 7, (HF, HR)); c_cowl = level(par(K.CURVES['cowl']), 6, HR); c_cowl[-1, 0] = 0
c_cf = level(par(K.CURVES['crease_f']), 8); c_cf[-1, 0] = 0; FA = c_cf[0]; iNB, NB_ = near(c_cf, par(K.CURVES['nose'][-1])[0]); c_nose = cu('nose', 6, (HF, NB_))
q = par(K.CURVES['lid']); iLF, LFI = near(c_e, q[0]); iLR, LRO = near(c_s, q[-1]); n = len(q)
def fitline(p): m = p.mean(0); return m, np.linalg.svd(p - m)[2][0]
def exact(P, closed=False, k=3):
    """A measured curve in the plane, point by point, k steps between two points (Catmull-Rom): lamp opening and bumper seam lie within 0.1 mm of it."""
    q = par(P); n = len(q); e = (lambda i: q[i % n]) if closed else (lambda i: q[i] if 0 <= i < n else 2 * q[0] - q[-i] if i < 0 else 2 * q[-1] - q[2 * n - 2 - i]); t = np.arange(k)[:, None] / k
    o = [.5 * (2 * e(i) + (e(i + 1) - e(i - 1)) * t + (2 * e(i - 1) - 5 * e(i) + 4 * e(i + 1) - e(i + 2)) * t ** 2 + (3 * e(i) - e(i - 1) - 3 * e(i + 1) + e(i + 2)) * t ** 3) for i in range(n if closed else n - 1)]; return np.vstack(o + ([] if closed else [q[-1:]]))
(m1, d1), (m2, d2) = fitline(q[4:int(n * .42)]), fitline(q[int(n * .62):-4]); tt = np.linalg.solve(np.stack([d1, -d2], 1), m2 - m1); corner = m1 + d1 * tt[0]; c_lid = rounded([LFI, corner, LRO], .028)
c_belt = cu('belt', 6); DFT, DRT = c_belt[0], c_belt[-1]; c_df = cu('door_f', 9, (DFT, None)); c_dr = cu('door_r', 9, (DRT, None)); SILL = .279; c_sill = side_line(SILL, .30, 2.02); c_mold = side_line(.4865, .22, 2.1)
i1, DFB = near(c_sill, c_df[-1]); i2, DRB = near(c_sill, c_dr[-1]); c_df = fair(c_df, 9, (DFT, DFB)); c_dr = fair(c_dr, 9, (DRT, DRB))
c_af = cu('arch_f', 9, (FA, None)); i3, RF = near(c_sill, c_af[-1]); c_af = fair(c_af, 9, (FA, RF)); c_sm = exact(K.CURVES['seam_r']); c_sm[-1, 0] = 0; RA = c_sm[0]
v = K.CURVES['arch_r']; k = ((v - K.CURVES['seam_r'][0]) ** 2).sum(1).argmin(); q = par(v[:k + 1]); i4, RR_ = near(c_sill, q[0]); c_ar = fair(q, 9, (RR_, RA))
c_deck = level(par(K.CURVES['deck_e']), 10, DRT); c_deck[-1, 0] = 0; c_te = level(par(K.CURVES['trunk_e']), 6); c_te[-1, 0] = 0; TF = c_te[0]; tail = exact(K.CURVES['tail'][:-1], True); iTL, TKL = near(tail, par(K.CURVES['trunk_s'][-1])[0]); c_ts = cu('trunk_s', 7, (TF, TKL))
xt = K.surf(tail[:, 0], tail[:, 1]); low = np.where(xt[:, 2] < xt[:, 2].mean())[0]; iTB = low[abs(xt[low, 0] - .583).argmin()]; TBT = tail[iTB]; sx = K.surf(c_sm[:, 0], c_sm[:, 1]); iTK = abs(sx[:, 0] - .583).argmin(); TKB = c_sm[iTK]; _e = K.surf(A([TBT[0], TKB[0]]), A([TBT[1], TKB[1]])); _x, _z = np.linspace(_e[0, 0], _e[1, 0], 14), np.linspace(_e[0, 2], _e[1, 2], 14); c_tkb = par(np.stack([_x, K.rear_y(_x, _z), _z], 1)); c_tkb[0], c_tkb[-1] = TBT, TKB
dx = K.surf(c_deck[:, 0], c_deck[:, 1]); j = np.where(dx[:, 1] > 2.1)[0]; iDT = j[abs(dx[j, 0] - .508).argmin()]; DT = c_deck[iDT]; c_ditch = np.stack([TF + (DT - TF) * t for t in np.linspace(0, 1, 14)])
def arc(a, b, inner):       # tail loop from index a to b, the way that contains the lamp's inner (inner=True) or outer end
    n = len(tail); f = [(a + i) % n for i in range((b - a) % n + 1)]; g = [(a - i) % n for i in range((a - b) % n + 1)]; fx = lambda s: xt[s, 0].min(); s = f if (fx(f) < fx(g)) == inner else g; return tail[s]
turn, fuel = loop('turn'), loop('fuel'); MZ = A([(0, .392), (.07, .3915), (.14, .390), (.21, .388), (.275, .3855), (.33, .381), (.366, .371), (.389, .352), (.3965, .332), (.386, .314), (.357, .300), (.308, .279), (.25, .264), (.18, .252), (.10, .245), (0, .243)])
mouth = par(np.stack([MZ[:, 0], K.front_y(MZ[:, 0], MZ[:, 1]), MZ[:, 1]], 1)); _i = mouth[:, 0].argmax(); _fl = np.vstack([mouth, (mouth * [-1, 1])[::-1][1:-1]]); _t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([_fl, _fl[:1]]), axis=0), axis=1))]; _t /= _t[-1]; _u = np.linspace(0, 1, 512, endpoint=False)
_z = np.interp(_u, _t, np.r_[_fl[:, 0], _fl[0, 0]]) + 1j * np.interp(_u, _t, np.r_[_fl[:, 1], _fl[0, 1]]); _f = np.fft.fft(_z); _k = np.fft.fftfreq(512, 1 / 512); _f *= np.exp(-(_k / 11) ** 4); _z = np.fft.ifft(_f)[:257]; mouth = np.stack([np.maximum(_z.real, 0), _z.imag], 1); mouth[0, 0] = mouth[-1, 0] = 0      # smooth closed loop, symmetric about the middle
bot = level(par(K.CURVES['bot_f']), 5); bot[-1, 0] = 0; bot = bot[K.surf(bot[:, 0], bot[:, 1])[:, 0] < .688]; fedge = fair(np.vstack([FA, par([(.775, -.312, .38), (.757, -.322, .315), (.746, -.327, .276), (.735, -.332, .256), (.716, -.342, .2465)]), bot[0]]), 4, (FA, bot[0]))      # rounded lower corner at the wheel
LOW = .172; low_f = par([(K.half_width(.40, LOW), .40, LOW)])[0]; low_r = par([(K.half_width(1.905, LOW), 1.905, LOW)])[0]; c_low = side_line(LOW, .40, 1.905); jf = near(c_low, par([(K.half_width(.645, LOW), .645, LOW)])[0])[0]

# ------------------------------------------------------------------ surface detail: feature-line groove, sill ledge, bonnet bulge
ss_ = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
_zx = lambda x, z: par(np.stack([A(x, float), K.rear_y(A(x, float), A(z, float)), A(z, float)], 1))
SEAM_Z = .732      # lower edge of the boot lid between the lamps, measured in a solved photo from behind; below it stands the fixed rear finisher
_up = [i for i in range(len(tail)) if xt[i, 0] < .45 and xt[i, 2] > .66]; iSE = min(_up, key=lambda i: abs(xt[i, 2] - SEAM_Z)); SE = tail[iSE]      # where the seam meets the lamp
c_step = fair(_zx(np.linspace(0, xt[iSE, 0], 40), np.r_[np.full(39, SEAM_Z), xt[iSE, 2]]), 5); c_step[0, 0] = 0; c_step[-1] = SE; STEPD, RECD = .0015, .0355; BADGE = -STEPD
def rec_k(P, g=0):
    """How far down the walls of the number plate's recess a point lies: 0 at the outer edge, 1 on the floor. g: the same recess, larger all round."""
    X = K.surf(P[:, 0], P[:, 1]); mn = lambda a, b, h=.9: np.minimum(a, b) - np.maximum(h - abs(a - b), 0) ** 2 / (4 * h); return mn((.1925 + g - abs(X[:, 0])) / .0145, (X[:, 2] - .566 + g) / .020)      # open at the top: the lid's edge covers it
def rec_f(k, h=.12): up = lambda u: np.where(u < -h, 0, np.where(u > h, u, (u + h) ** 2 / (4 * h))); return up(k) - up(k - 1)
def rec_row(k, g=0):
    """Line along the recess at one depth, from the middle of the car round to the middle."""
    t = np.linspace(.45, math.pi, 500); lo, hi = np.zeros(500), np.full(500, .23); at = lambda r: _zx(np.maximum(r * np.sin(t), 0), .66 + r * np.cos(t))
    for _ in range(26): m = (lo + hi) / 2; q = rec_k(at(m), g) > k; lo, hi = np.where(q, m, lo), np.where(q, hi, m)
    q = at(lo); q[-1, 0] = 0; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; o = np.linspace(0, l[-1], 100); return np.stack([np.interp(o, l, q[:, i]) for i in (0, 1)], 1)
def disp_boot(P): X = K.surf(P[:, 0], P[:, 1]); return -STEPD * ss_((.52 - X[:, 0]) / .12) * ss_((X[:, 2] - .547) / .026) - RECD * rec_f(rec_k(P))      # the finisher lies a little deeper than the lid; at the bumper it comes out level with the seam
# the painted lip under the door, one line from wheel to wheel: it stands 4 mm outside the door's lower edge and ends at z .262 (four solved photos); the black band starts 9 mm further in, 3 mm outside the shell's sill
LIP_S, LIP_D = A([0, .0025, .0055, .0090, .0115, .0132, .0146, .0160, .0170]), A([0, .0035, .0070, .0088, .0095, .0092, .0074, .0034, .0030]); LIP_Z = .2612
def lip(s, y):
    """Outward run of the skin s metres below (above: s < 0) the door's lower edge. Beside the door, wing and quarter bend into the lip over 14 mm."""
    w = np.maximum(ss((.640 - y) / .04), ss((y - 1.66) / .04)); return np.where(s < 0, .0035 * w * ss((s + .014) / .014), np.maximum(np.interp(s, LIP_S, LIP_D), w * (.0035 + .59 * s) * (s < .009))) * ss((y - .315) / .06) * ss((1.970 - y) / .06)
FEAT = [(c_mold, .0032, 1), (c_cf, .0042, -1)]
def disp(P, extra=None):
    d = np.zeros(len(P)); y = P[:, 1]
    for L, dep, sgn in FEAT:
        s, at = poly_dist(P, L); s = s * sgn * -1; near_ = (abs(s) < .03); g = np.where(s < 0, 0, np.where(s < .0032, ss(s / .0032), 1 - ss((s - .0032) / .0065))); d -= np.where(near_, g * dep * ss(at / .004) * ss((1 - at) / .004 if L is c_mold else at * 0 + 1), 0)
    X = K.surf(P[:, 0], P[:, 1]); m = (y > .3) & (y < 2.05) & (X[:, 2] < .30) & (X[:, 0] > .55)
    d += np.where(m, lip(SILL - X[:, 2], y), 0)
    x, yy = X[:, 0], X[:, 1]; r = np.hypot(x / .175, (yy - .07) / .285); d += np.where((P[:, 0] < .4) & (yy < .46) & (yy > -.40), .0085 * ss((1.12 - r) / .62) * ss((.47 - yy) / .34), 0)       # the oval bulge of the bonnet
    return d
def place(P, extra=0):
    X, N = K.surf(P[:, 0], P[:, 1]), K.normals(P[:, 0], P[:, 1]); return X + N * (disp(P) + extra)[:, None], N

# ------------------------------------------------------------------ cutting a panel
_gr = (-.0005, .0016, .0032, .0055, .0097, .015); panelkit.MAIN = Skin(K.surf, K.normals, place, [c_mold, c_cf, c_sill], [[-s for s in _gr], list(_gr), [-.842 * s for s in (-.014, -.009, -.004, *LIP_S, .020)]])
PLAIN = Skin(K.surf, K.normals, lambda P, e=0: (K.surf(P[:, 0], P[:, 1]) + K.normals(P[:, 0], P[:, 1]) * np.broadcast_to(e, (len(P),))[:, None], K.normals(P[:, 0], P[:, 1])), [], [])
# ------------------------------------------------------------------ the panels
lid_line = cat(c_e[:iLF + 1], c_lid[::-1][::-1])                                                                       # hood front corner .. lid front inner
hood_ln = cat(A([c_e[-1]]), c_e[::-1][:len(c_e) - iLF], c_lid, c_s[iLR:], c_cowl)
hood = panel('hood', hood_ln, mirror_a0=True, fl_at=lambda q: np.where(abs(poly_dist(q, c_cowl)[0]) < .004, .003, FL)); part('bd_hood_skin', hood, smooth=50)
lid_ln = cat(c_lid, c_s[:iLR + 1][::-1], c_e[:iLF + 1]); lid_front = lambda q: K.surf(q[:, 0], q[:, 1])[:, 1] < -.345
both('bd_lid', panel('lid', lid_ln, fl_at=lambda q: np.where(lid_front(q), .0045, FL)))      # a hem of 4.5 mm in front and at the sides
mk = lambda k: slot(K.OPENINGS[k]['centre'], .127, .037)
nose_ln = cat(A([c_e[-1]]), c_e[::-1], c_nose, c_cf[:iNB + 1][::-1], fedge, bot)
nose_ln = np.vstack([nose_ln, mouth[::-1]]) if 1 else nose_ln
def nose_fl(q): return np.where(abs(poly_dist(q, mouth)[0]) < 1e-3, .002, np.where(abs(poly_dist(q, bot)[0]) < 1e-3, .040, FL))
nose = panel('nose', nose_ln, [turn, mk('marker_f')], mirror_a0=True, hole_flange=.02, fl_at=nose_fl)
def mouth_duct():
    q = mouth[::4]; tq = np.gradient(q, axis=0); tq[[0, -1], 1] = 0; tq /= np.linalg.norm(tq, axis=1)[:, None]; nq = np.stack([tq[:, 1], -tq[:, 0]], 1); nq *= np.sign((nq * (q - [0, q[:, 1].mean()])).sum(1).mean()); X0 = K.surf(q[:, 0] + nq[:, 0] * .0030, q[:, 1] + nq[:, 1] * .0030); X = K.surf(q[:, 0], q[:, 1]); wide = X0 - X; wide[[0, -1], 0] = 0; N = K.normals(q[:, 0], q[:, 1]); X[:, 0] = np.maximum(X[:, 0], 0); X[[0, -1], 0] = 0; n = len(X); w = ss((.365 - X[:, 2]) / .07); rows = []
    for t in (0, .15, .4, .7, 1):          # the floor falls away behind the lip, the roof runs level
        d = np.stack([-.035 * t * (X[:, 0] / .39), t * (.060 + .015 * w), -.016 * w * t ** 1.3 - .004 * (1 - w) * t], 1); inw = np.stack([X[:, 0] * 0, X[:, 0] * 0, w - .5], 1) * .0045; rows.append(X - N * (.0030 if t == 0 else .002) + d + wide * max(1 - t / .4, 0))
    full = [np.vstack([r, (r * [-1, 1, 1])[::-1][1:]]) for r in rows]; m = len(full[0]); vs = [tuple(p) for r in full for p in r]; fs = [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(rows) - 1) for k in range(m - 1)]
    o = new('duct', vs, fs, 'paint'); return o
def lip_tab(x, yl, zl):
    """Painted tab of the lower lip under the black nose plate, with a hole for its bolt: place from one solved photo from below (+-20 mm), top face flush under the plate, held by the plate's bolts from below."""
    ye, r, rows = -.5460, .012, []
    for y in np.r_[np.linspace(yl - .005, ye - r, 12), ye - r + r * np.sin(np.linspace(.2, math.pi / 2, 8))]:
        w = .0235 - r * (1 - math.sqrt(max(0, 1 - max(0, (y - ye + r) / r) ** 2))); u = float(np.clip((y - yl) / (-.578 - yl), 0, 1)); z = zl + (.2384 - zl) * u * u * (3 - 2 * u); rows.append([(x + k * w, y, z) for k in np.linspace(-1, 1, 9)])
    from susp_if import _cut
    return _cut(strip(rows, 'paint', 'lip_tab', thick=.0022), cyl((x, -.560, .20), (x, -.560, .27), .0035, seg=24))
part('bd_bumper_cover_f', nose, mouth_duct(), *[lip_tab(s * x, y, z) for s in (1, -1) for x, y, z in ((.113, -.6110, .2323), (.329, -.6234, .2432))], smooth=50)
blk = (lambda c: c[2] < LIP_Z and .3 < c[1] < 2.05, 'black_paint'); c_wj = seg(DFB, c_low[jf]); wj_gap = lambda q: np.where(abs(poly_dist(q, c_wj)[0]) < .0015, .0005 + .0015 * np.clip(1 - np.linalg.norm(q - DFB, axis=1) / .012, 0, 1), GAP / 2)      # the wing's joint on the sill: a fine line through the lip
fen = cat(c_s, seg(HR, DFT), c_df, seg(DFB, c_low[jf]), c_low[:jf + 1][::-1], seg(low_f, RF), c_af[::-1], c_cf[:iNB + 1], c_nose[::-1]); both('bd_wing_f', panel('fender', fen, matfn=blk, gap=wj_gap, tie=True, fl_at=lambda q: np.where(abs(poly_dist(q, c_df)[0]) < .004, .0025, FL)))      # short return beside the door, whose front edge swings in behind it
hnd = slot(K.OPENINGS['handle']['centre'], .1270, .0370); door_ln = cat(c_df, c_sill[i1:i2 + 1], c_dr[::-1], c_belt[::-1]); both('bd_door_skin', panel('door', door_ln, [hnd]))
sill = cat(c_sill[i1:i2 + 1], c_sill[i2:i4 + 1], seg(RR_, low_r), c_low[jf:][::-1], seg(c_low[jf], DFB)); wl = c_sill[i2:i4 + 1]
both('bd_sill', panel('sill', sill, weld=[wl], matfn=blk, gap=wj_gap, near_=.0009, tie=True), smooth=78)
quarter = cat(c_dr, wl, c_ar, c_sm[:iTK + 1], c_tkb[::-1], arc(iTB, iTL, False), c_ts[::-1], c_ditch, c_deck[:iDT + 1][::-1])
def seam_back(q, side, dep, w=.010):
    """Folded edge behind a joint: it hangs on the return of the panel at one side (side 1: the outer one) and reaches below the other, so no light comes through."""
    X, N = K.surf(q[:, 0], q[:, 1]), K.normals(q[:, 0], q[:, 1]); t = np.gradient(X, axis=0); s = np.cross(t, N); s /= np.linalg.norm(s, axis=1)[:, None]; s *= np.sign(s[:, :1]) * side
    return [X + s * o - N * z for o, z in ((.0046, .0060), (.0046, dep - .002), (.0030, dep), (-w, dep))]
def black_inside(o, y0=1.83, y1=2.47, z0=.56):      # the inner face is black where one looks into the well of the folded top
    me = o.data; me.materials.append(mat('black_paint')); k = len(me.materials) - 1; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); fs = [f for f in bm.faces if y0 < f.calc_center_median().y < y1 and f.calc_center_median().z > z0]; vs = {}
    for f in fs:
        for v in f.verts:
            if v not in vs: vs[v] = None
    for v in list(vs): vs[v] = bm.verts.new(v.co - v.normal * .0014)
    for f in fs: g = bm.faces.new([vs[v] for v in reversed(f.verts)]); g.material_index = k; g.smooth = True
    bm.to_mesh(me); bm.free(); return o
# ---- rain channel round the boot opening: the sheet of deck and quarters folds down beside the lid; the inner upright edge carries the rubber seal (gl_seal_trunk: same line)
def channel():
    te, ts_ = K.surf(c_te[:, 0], c_te[:, 1]), K.surf(c_ts[:, 0], c_ts[:, 1]); te = te[np.argsort(te[:, 0])]; hz = lambda P, i, v, k: np.interp(v, P[:, i], P[:, k])
    f = lambda x: A([x, hz(te, 0, x, 1), hz(te, 0, x, 2)]); g = lambda y: A([hz(ts_, 1, y, 0), y, hz(ts_, 1, y, 2)]); q = lambda a, b, c, t: a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t ** 2
    O = [f(x) for x in np.linspace(0, .40, 21)]; I = [p + [0, .022, -.026] for p in O]; s0 = g(2.51); a, c = I[-1], s0 + [-.026, 0, -.026]; crn = np.vstack([[f(x) for x in np.linspace(.41, te[-1, 0], 9)], [g(y) for y in np.linspace(ts_[0, 1] + .004, 2.50, 6)]])
    O += list(crn); I += [q(a, A([c[0], a[1] + .004, (a[2] + c[2]) / 2]), c, t) for t in np.linspace(0, 1, 17)[1:-1]]
    sd = [g(y) for y in np.linspace(2.51, 2.83, 17)]; O += sd; I += [p + [-.026, 0, -.026] for p in sd]; e = I[-1]
    rr = [g(y) for y in np.linspace(2.845, 2.925, 9)]; O += rr; w = A([e, [e[0] - .012, 2.868, e[2] - .014], [.448, 2.902, .744], [.425, 2.9175, .742]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]; I += [A([np.interp(t, l / l[-1], w[:, k]) for k in range(3)]) for t in np.linspace(0, 1, 10)[1:]]
    O, I = A(O), A(I); I = np.stack([np.convolve(np.pad(I[:, k], 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid') for k in range(3)], 1); I[:, 0] = np.where(np.arange(len(I)) < 3, O[:, 0], I[:, 0]); d = (I - O) * [1, 1, 0]; d /= np.linalg.norm(d, axis=1)[:, None]; fl = np.minimum(I[:, 2] - .0112, O[:, 2] - .016); Z = lambda P, z: np.stack([P[:, 0], P[:, 1], z], 1)
    return [Z(O - d * .0022, O[:, 2] - .010), Z(O - d * .0020, fl + .004), Z(O + d * .002, fl), Z(I - d * .0035, fl), Z(I - d * .0005, fl + .003), Z(I - d * .0005, I[:, 2] + .001)]
CHN = channel(); _nc = 21
fl_ = black_inside(panel('quarter_l', quarter, [fuel], weld=[wl, c_ditch])); fr_ = mirror(black_inside(panel('quarter_r', quarter, [slot((.60, 2.40, float(K.top_z(.60, 2.40))), .02, .02)], weld=[wl, c_ditch])), 'qr'); _sb = seam_back(c_ts[K.surf(c_ts[:, 0], c_ts[:, 1])[:, 1] > 2.905], 1, .0155); part('bd_quarter_l', fl_, strip([q[_nc - 1:] for q in CHN], 'paint', 'channel'), strip(_sb, 'paint', 'seam_back'), smooth=50); part('bd_quarter_r', fr_, strip([q[_nc - 1:] * [-1, 1, 1] for q in CHN], 'paint', 'channel'), strip([q * [-1, 1, 1] for q in _sb], 'paint', 'seam_back'), smooth=50)
near_te = lambda q: np.where(abs(poly_dist(q, c_te)[0]) < .004, .0035, FL)      # short returns where the boot lid's front edge swings forward
part('bd_rear_deck', panel('deck', cat(A([c_te[-1]]), c_te[::-1], c_ditch, c_deck[iDT:]), mirror_a0=True, weld=[c_ditch], fl_at=near_te), strip([full(q[:_nc]) for q in CHN], 'paint', 'channel'), smooth=50)
def lamp_arc(a, b): n = len(tail); f = [(a + i) % n for i in range((b - a) % n + 1)]; g = [(a - i) % n for i in range((a - b) % n + 1)]; return tail[f if len(f) < len(g) else g]
c_lamp = lamp_arc(iTL, iSE); trunk_ln = cat(A([c_te[-1]]), c_te[::-1], c_ts, c_lamp, c_step[::-1])      # the lid ends above the lamps
def blunt(p, q, d=.007):
    """Two lines that meet in a needle point: cut back by d metres and joined by a small round."""
    m = lambda l: np.r_[0, np.cumsum(np.linalg.norm(np.diff(K.surf(l[:, 0], l[:, 1]), axis=0), axis=1))]; at = lambda l, u: A([np.interp(u, m(l), l[:, i]) for i in (0, 1)]); a, b, c = at(p, m(p)[-1] - d), p[-1], at(q, d); t = np.linspace(0, 1, 7)[:, None]
    return np.vstack([p[m(p) < m(p)[-1] - d - .0015], a * (1 - t) ** 2 + (b * .55 + (a + c) * .225) * 2 * t * (1 - t) + c * t ** 2, q[m(q) > d + .0015]])
fin_ln = cat(blunt(c_step, arc(iSE, iTB, True)), c_tkb, c_sm[iTK:])
REC_K = (-.13, -.04, .05, .14, .5, .86, .95, 1.04, 1.13)
def boot_place(P, e=0): N = K.normals(P[:, 0], P[:, 1]); return K.surf(P[:, 0], P[:, 1]) + N * (disp_boot(P) + e)[:, None], N
BOOT = Skin(K.surf, K.normals, boot_place, [rec_row(k) for k in REC_K], [[0]] * len(REC_K))
_b = K.OPENINGS['brake_light']; _bz = _b['centre'][2]; bl = [A(q) for q in np.stack([[.0775 - .0160 + .0160 * math.cos(t), .0160 * math.sin(t)] for t in np.linspace(math.pi / 2, -math.pi / 2, 15)])]; bl = _zx([0] + [q[0] for q in bl] + [0], [_bz + .0160] + [_bz + q[1] for q in bl] + [_bz - .0160]); bl[[0, -1], 0] = 0
# the lamp slot crosses the middle: the lid's half outline goes round it
_o = trunk_ln; trunk_sl = np.vstack([_o, bl[::-1]]) if _o[-1, 1] > _o[0, 1] else np.vstack([_o, bl])
near_bl = lambda q: abs(poly_dist(q, bl)[0]) < .0005      # the lamp slot's edge is short and points straight forward
# openings for the number plate lamps in the side walls of the recess
_sl = A([(sx * (.0039 - .0016) + .0016 * math.cos(t), sz * (.047 - .004) + .004 * math.sin(t)) for sx, sz, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in np.linspace(t0, t0 + 1, 5) * math.pi / 2])
pl_hole = _zx(.1852 + _sl[:, 0], .6669 + _sl[:, 1]); pl_open = _zx([.168, .245, .245, .168], [.600, .600, .726, .726])      # the slot is 20 x 96 mm on the slanting wall
LKX, LKZ, LKR, LKD = .306, .671, .0170, .0082; LKN = V(K.normal_at([(LKX, float(K.rear_y(LKX, LKZ)), LKZ)])[0] * [-1, 1, 1]).normalized(); LKP = V((-LKX, float(K.rear_y(LKX, LKZ)), LKZ)) - LKN * STEPD
def lock_dish(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); near_ = lambda p, r: ((p - LKP) - LKN * (p - LKP).dot(LKN)).length < r and abs((p - LKP).dot(LKN)) < .006
    for r, n in ((LKR * 1.9, 3), (LKR * 1.25, 2)): fs = [f for f in bm.faces if near_(f.calc_center_median(), r) and f.normal.dot(LKN) > .7]; bmesh.ops.subdivide_edges(bm, edges=list({e for f in fs for e in f.edges}), cuts=n, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update()
    hole = [f for f in bm.faces if near_(f.calc_center_median(), .0072) and f.normal.dot(LKN) > .7]; bmesh.ops.delete(bm, geom=hole, context='FACES')
    for v in bm.verts:
        if near_(v.co, LKR + .004): d = v.co - LKP; r = (d - LKN * d.dot(LKN)).length; v.co -= LKN * LKD * float(ss((LKR + .0015 - r) / .0085) * .55 + np.clip((LKR - r) / .0095, 0, 1) * .45)
    bm.to_mesh(o.data); bm.free(); return o
part('bd_trunk_skin', panel('trunk', trunk_sl, fl_at=lambda q: np.where(near_bl(q), .0015, near_te(q)), n_at=lambda q, N: np.where(near_bl(q)[:, None], A([[0, 1., 0]]), N), mirror_a0=True, sk=PLAIN, tie=True), smooth=50)
# the fixed panel between the lamps, with a ledge at the top that runs forward to the edge of the boot opening
SEAL_Y = lambda x: np.interp(abs(x), [0, .12, .25, .35, .42, .47], [2.958, 2.956, 2.947, 2.936, 2.918, 2.895])
near_st = lambda q: abs(poly_dist(q, c_step)[0]) < 1e-3
def ledge():
    q = np.stack([np.interp(np.linspace(0, 1, 150), np.linspace(0, 1, len(c_step)), c_step[:, i]) for i in (0, 1)], 1); q[:, 1] += GAP / 2 + .0012; e = boot_place(q, -.0012)[0]; x = e[:, 0]; ye = SEAL_Y(x) + .0105
    g = lambda dy, z: np.stack([x, np.maximum(e[:, 1] - dy, ye), z], 1); zl = np.full(len(x), .7303); return strip([full(e), full(g(.002, e[:, 2] + .0010)), full(g(.009, zl)), full(np.stack([x, ye, zl], 1)), full(np.stack([x, ye, zl - .013], 1))], 'paint', 'ledge')
_tb = seam_back(c_tkb, -1, .0150); part('bd_rear_finisher', lock_dish(panel('finisher', fin_ln, [pl_hole], bstep=.005, hstep=.0014, hole_flange=0, hole_gap=-ROLL, fl_at=lambda q: np.where(near_st(q), .0005, FL), mirror_a0=True, sk=BOOT, tie=True)), ledge(), strip(_tb, 'paint', 'tongue_l'), strip([q * [-1, 1, 1] for q in _tb], 'paint', 'tongue_r'), *[cyl((x, y0, z), (x, 2.957 - .06 * x * x, z), .0028, 'zinc', 12) for x, y0, z in ((.225, 2.995, .640), (-.225, 2.995, .640), (.225, 3.000, .590), (-.225, 3.000, .590))], smooth=50)
part('bd_fuel_door', panel('fuel', fuel, gap=.0015), smooth=50)

# ------------------------------------------------------------------ rear bumper cover
_kr = K._K; LB = float(np.linalg.norm(np.diff(_kr, axis=0), axis=1).sum()); BV = A([0, .060, .068, .300]); VV = A([0, 1, 1.2, 3.])
def rb_surf(a, b, da=0, db=0):
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); h = 1.5e-3; ac, bc = np.clip(a, h - LB, LB - h), np.clip(b, h, .3 - h)
    if da or db: return (rb_surf(ac + h * da, bc + h * db) - rb_surf(ac - h * da, bc - h * db)) / (2 * h)
    a0, b0 = np.clip(a, -LB, LB), np.clip(b, 0, .3); P = K.rear_bumper(1 - abs(a0) / LB, np.interp(b0, BV, VV)).copy(); P[..., 0] *= np.where(a0 < 0, -1, 1)
    if (abs(a) > LB).any() or (b < 0).any() or (b > .3).any(): P = P + rb_surf(a0, b0, 1, 0) * (a - a0)[..., None] + rb_surf(a0, b0, 0, 1) * (b - b0)[..., None]       # straight on past the edges
    return P
RBS = 1
def rb_norm(a, b): n = np.cross(rb_surf(a, b, 1, 0), rb_surf(a, b, 0, 1)); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12); return n * RBS
RBS = float(np.sign(rb_norm(.05, .15)[1])) or 1.
def rb_place(P, e=0): N = rb_norm(P[:, 0], P[:, 1]); q = P[:, 1] - .060; e = e - .0026 * ss(q / .0027) * (1 - ss((q - .0027) / .040)); return rb_surf(P[:, 0], P[:, 1]) + N * np.broadcast_to(e, (len(P),))[:, None], N
_ln = seg(A([0, .06]), A([LB, .06]), 180); _l1 = _ln - A([0, .045]); _l2 = _ln - A([0, .020]); REAR = Skin(rb_surf, rb_norm, rb_place, [_ln, _l1, _l2], [[-.012, -.006, -.002, .0005, .0027, .0053, .008, .014], [-.006, 0, .006, .012], [-.007, 0, .007]])
_ga, _gb = np.meshgrid(np.linspace(0, LB, 260), np.linspace(0, .3, 100), indexing='ij'); _gx = rb_surf(_ga, _gb)
def rb_par(p): i = np.unravel_index(((_gx - A(p)) ** 2).sum(-1).argmin(), _ga.shape); return A([_ga[i], _gb[i]])
ar = K.CURVES['arch_r']; ar = ar[((ar - K.CURVES['seam_r'][0]) ** 2).sum(1).argmin():]; ed = [(LB, 0)]
for b in np.linspace(.02, .285, 12):
    s_ = np.linspace(LB * .6, LB, 200); x = rb_surf(s_, b); y = np.interp(-x[:, 2], -ar[:, 2], ar[:, 1]); i = np.where(x[:, 1] - y >= 0)[0]; ed.append((s_[i[-1]] if len(i) else LB, b))
ed = fair(A(ed), 5, lam=.05); NOT = (.494, .055, .285)                                                  # tail pipe notch: x, radius, height of its round top's centre (Mazda's rear view and four-view drawing)
def rb_outline(notch):
    s = np.linspace(ed[-1][0], 0, 900); b = ed[-1][1] + (.299 - ed[-1][1]) * ss((LB - s) / (LB * .45)); x = rb_surf(s, b)
    if notch:
        r = NOT[1]; bb = np.linspace(.09, .3, 240); S_, B_ = np.meshgrid(s, bb, indexing='ij'); Q = rb_surf(S_, B_); cut_ = (abs(Q[..., 0] - NOT[0]) < r) & (Q[..., 2] < NOT[2] + np.sqrt(np.maximum(r * r - (Q[..., 0] - NOT[0]) ** 2, 0)))
        b = np.where(cut_.any(1), np.minimum(b, bb[cut_.argmax(1)]), b)
    return cat(A([[0, 0]]), seg(A([0, 0]), A([LB, 0]), 60), ed, np.stack([s, b], 1))
c_mk = rb_par(K.OPENINGS['marker_r']['centre']); mk_r = slot(None, .127, .037, c=c_mk, S=REAR); mid_ = A([[0, 0], [0, .3]])
rbL = panel('rbl', rb_outline(False), [mk_r], sk=REAR, weld=[mid_], hole_flange=.02); rbR = mirror(panel('rbr', rb_outline(True), [mk_r], sk=REAR, weld=[mid_], hole_flange=.02), 'rbm')
def seam_mid(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x) < 2e-4], dist=4e-4); bm.to_mesh(o.data); bm.free(); return o
part('bd_bumper_cover_r', seam_mid(join([rbL, rbR])), smooth=50)
both('bd_mouth_post', plate(round_poly([(-.640, .236), (-.592, .236), (-.602, .330), (-.612, .424), (-.632, .424), (-.634, .330)], .006), .004, (.135, 0, 0), (0, 1, 0), (0, 0, 1), material='black_plastic', bevel=.0008), plate(round_poly([(.126, .236), (.144, .236), (.142, .424), (.128, .424)], .002), .004, (0, -.6365, 0), (1, 0, 0), (0, .02, 1), material='black_plastic', bevel=.0008))      # uprights in the nose opening
xs = np.linspace(-.60, .60, 41); part('bd_beam_f', beam([(x, float(K.front_y(abs(x), .47)) + .024) for x in xs], .418, .512, .062, 'black_plastic'), smooth=40)
stay = lambda s: join([box((s * .25, -.660, .465), (.075, .085, .080), 'steel_dark', .004), box((s * .25, -.618, .470), (.120, .006, .110), 'steel_dark', .002)] + [bolt((s * .25 + dx, -.621, .470 + dz), (0, -1, 0), .008, .02) for dx in (-.048, .048) for dz in (-.038, .038)])
part('bd_beam_stay_f_l', stay(1)); part('bd_beam_stay_f_r', stay(-1))
_rx = rb_surf(np.linspace(0, LB, 200), .10); pl = [(x, float(np.interp(abs(x), _rx[:, 0], _rx[:, 1])) - .026) for x in np.linspace(-.56, .56, 41)]
part('bd_beam_r', beam(pl, .405, .493, .062, 'black_paint'), smooth=40)
sr = lambda s: join([box((s * .332, 3.000, .470), (.085, .058, .075), 'steel_dark', .004), box((s * .332, 2.976, .500), (.125, .006, .130), 'steel_dark', .002), box((s * .332, 3.008, .512), (.095, .040, .004), 'zinc_yellow', .001)] + [bolt((s * .332 + dx, 2.979, .500 + dz), (0, 1, 0), .010, .025) for dx in (-.050, .050) for dz in (-.045, .045)])
part('bd_beam_stay_r_l', sr(1)); part('bd_beam_stay_r_r', sr(-1))
sm = K.CURVES['seam_r'][::-1][:117][::4].copy(); sm[0, 0] = 0; nn = sm * [1, 1, 0] - [0, 2.2, 0]; nn /= np.linalg.norm(nn, axis=1)[:, None]; _w = np.interp(sm[:, 0], [.50, .56], [.028, .017])[:, None]; r0 = sm - nn * .001 - [0, 0, .010]; r1 = sm - nn * _w - [0, 0, .010]; r2 = r1 + [0, 0, 1] * np.interp(sm[:, 0], [.50, .55], [.018, .0165])[:, None]      # the upright back edge closes the joint to the light
part('bd_retainer_r', strip([full(r0), full(r1), full(r2)], 'black_paint', thick=.0015), *[bolt(tuple((p + q) / 2 * [s, 1, 1] + [0, 0, .001]), (0, 0, 1), .006, .014, 'black_paint') for p, q in zip(r0[2::4], r1[2::4]) for s in (1, -1)])

# ------------------------------------------------------------------ bonnet: inner frame, hinges, latch, prop, buffers
f_ = lambda b: .10 + .43 * (b + .46); w_ = .033
HP = [poly([(-f_(-.41) + w_, -.41), (f_(-.41) - w_, -.41), (f_(-.20) - w_, -.20), (-f_(-.20) + w_, -.20)]), poly([(-f_(-.14) + w_, -.14), (f_(-.14) - w_, -.14), (f_(.075) - w_, .075), (-f_(.075) + w_, .075)], .03)]
HP += [poly([(.022, .12), (f_(.12) - w_, .12), (f_(.215) - w_, .215), (.022, .215)]), poly([(.022, .25), (f_(.25) - w_, .25), (f_(.36) - w_, .36), (.022, .36)]), poly([(f_(-.45) + w_, -.46), (.300, -.46), (.300, -.27), (f_(-.27) + w_, -.27)], .025), poly([(f_(-.14) + w_, -.145), (.535, -.145), (.550, .08), (f_(.08) + w_, .08)], .03), poly([(f_(.125) + w_, .125), (.550, .125), (.545, .30), (f_(.24) + w_, .24)], .025)]
hol = [ell((.245, -.335), .030, .022), ell((.235, -.425), .040, .016), ell((.565, -.03), .007, .022), ell((.568, .20), .007, .022)]
hol += [ell((.254, .388), .014, .014)]                     # washer nozzle
_pc_ = lambda q: par(np.stack([A(q)[:, 0], A(q)[:, 1], K.top_z(A(q)[:, 0], A(q)[:, 1])], 1)); rl = 0
def hood_low(P, l):                # stays high over the wiper motor, the vapour canister, along the washer hoses, at the lamp linkage's knob and along the cowl seal
    f = rib_lift(HP, .021, keep=[(c_lid, .030)])(P, l); w = ss((sdist(P, WM) + .008) / .012)
    for L, r in ((HS1, .013), (HS2, .013), (KN, .014), (c_cowl, .034), (NZ, .018), (WC, .024), (VC, .020)): w = np.maximum(w, 1 - ss((abs(poly_dist(P, L)[0]) - r) / .010))
    return -.003 + (f + .003) * (1 - w)
WM = poly([(.370, .296), (.522, .296), (.522, .402), (.370, .402)], .012); HS1 = _pc_([(0, .354), (.15, .355), (.26, .360), (.46, .359), (.54, .372), (.58, .386), (.622, .415)]); HS2 = _pc_([(.584, .13), (.592, .225), (.601, .31), (.608, .42)]); KN = _pc_([(.330, -.388), (.330, -.372)]); NZ = _pc_([(.254, .36), (.254, .395)]); WC = _pc_([(.410, .432), (.470, .432)]); VC = _pc_([(.395, -.149), (.438, -.149)])      # WC: the wiper crank's end in mid-sweep
_ac = [par(A([[x, y, K.top_z(x, y)]]))[0, 0] for x, y in ((.020, .440), (.555, .575))]; cow_in = c_cowl - np.stack([c_cowl[:, 0] * 0, .036 * sum(1 - ss((abs(c_cowl[:, 0] - a) - .022) / .025) for a in _ac)], 1)      # inner edge set back round the two wiper pivots
hood_in_ln = cat(A([c_e[-1]]), c_e[::-1][:len(c_e) - iLF], c_lid, c_s[iLR:], cow_in)
part('bd_hood_frame', panel('hood_in', hood_in_ln, hol, gap=.013, roll=.001, flange=0, hole_flange=0, step=.0085, sk=PLAIN, mirror_a0=True, lift=hood_low), smooth=60)
SK_ = top(0, -.560); sz = SK_.z - .012; loop_ = tube(fillet_path([(-.018, -.560, sz), (-.018, -.560, sz - .045), (.018, -.560, sz - .045), (.018, -.560, sz)], .008), .0045, 'zinc_yellow', 14)
part('bd_hood_striker', loop_, plate(round_poly([(-.045, -.022), (.045, -.022), (.045, .022), (-.045, .022)], .006), .003, (0, -.560, sz - .0125), X_, Y_, material='zinc_yellow'), *[bolt((x, y, sz - .014), (0, 0, -1), .006, .010) for x in (-.036, .036) for y in (-.572, -.548)])
zl = sz - .040; body_ = plate(round_poly([(-.045, -.070), (.045, -.070), (.045, .010), (.030, .022), (.010, .022), (.010, -.014), (-.010, -.014), (-.010, .022), (-.030, .022), (-.045, .010)], .003), .0025, (0, -.549, zl), X_, Z_, material='zinc_yellow'); fork = plate(round_poly([(-.030, -.010), (.026, -.010), (.026, .002), (-.012, .002), (-.012, .010), (.026, .010), (.026, .018), (-.030, .018)], .003), .004, (0, -.553, zl - .008), X_, Z_, material='steel_dark')
part('bd_hood_latch', body_, cyl((.022, -.556, zl - .050), (.022, -.545, zl - .050), .006, 'steel', 16), cyl((-.024, -.556, zl - .004), (-.024, -.545, zl - .004), .006, 'steel', 16), spring((-.030, -.556, zl - .010), (.018, -.556, zl - .052), .005, .0012, 9), fork)
part('bd_hood_safety_hook', tube(smooth_path([(.034, -.560, zl - .040), (.036, -.566, zl + .002), (.036, -.572, zl + .024), (.030, -.566, zl + .032), (.020, -.560, zl + .028)], 6), .003, 'zinc_yellow', 12), plate(round_poly([(-.010, -.040), (.012, -.040), (.012, .006), (-.010, .006)], .004), .0025, (.036, -.590, zl + .004), X_, Y_, material='zinc_yellow'))
HAX = K.HINGES['hood']['at']
def hhinge():
    a = top(.585, .52, .024); pv = V((.622, HAX[1], HAX[2])); arm = loft([[tuple(V(p) + V(q)) for q in ((-.013, 0, -.0025), (.013, 0, -.0025), (.013, 0, .0025), (-.013, 0, .0025))] for p in smooth_path([a + V((0, -.075, .005)), a, a + V((.012, .050, -.016)), pv + V((0, -.035, -.012)), pv], 6)], 'paint'); return join([arm, ring(pv, X_, .013, .005, .028, 'paint')] + [bolt(tuple(a + V((.004, y, -.004))), (0, 0, -1), .008, .012) for y in (-.055, -.012)])
def hbase(): return join([cyl((.602, HAX[1], HAX[2]), (.642, HAX[1], HAX[2]), .0048, 'steel', 16), box((.622, HAX[1] + .016, HAX[2] - .026), (.036, .040, .004), 'paint', .001), box((.604, HAX[1] + .006, HAX[2] - .012), (.003, .036, .030), 'paint', .001), box((.640, HAX[1] + .006, HAX[2] - .012), (.003, .036, .030), 'paint', .001)] + [bolt((.622, HAX[1] + .024, HAX[2] - .024), (0, 0, 1), .008, .015)])
both('bd_hood_hinge_arm', hhinge()); both('bd_hood_hinge_base', hbase())
part('bd_hood_prop', tube(fillet_path([(-.560, -.470, .612), (-.560, -.470, .632), (-.535, -.500, .634), (.30, -.512, .634), (.335, -.512, .634), (.335, -.512, .614)], .012), .0038, 'zinc', 12)); part('bd_hood_prop_clip', box((.24, -.512, .632), (.016, .014, .014), 'black_plastic', .003), ring((-.560, -.470, .620), Z_, .010, .0042, .014, 'black_plastic'))
e0 = K.nearest(K.CURVES['hood_e'][::-1]); e0[0, 0] = 0; e0 = e0[e0[:, 0] < .345][::4]; e0[:, 0] = np.maximum(e0[:, 0], 0); sh = [full(e0 + A([0, dy, dz])) for dy, dz in ((-.004, -.017), (.010, -.020), (.040, -.024), (.075, -.030), (.080, -.036))]
if YEAR < 1994:      # only a strip along the edge of the bumper cover with bolted tongues; the lock panel is in view, the cover beside the lock belongs to the crash sensor (electric)
    P_ = lambda x, k=0: V((x, float(np.interp(abs(x), e0[:, 0], e0[:, 1])) + .010 + k, float(np.interp(abs(x), e0[:, 0], e0[:, 2])) - .022 - k * .05)); tg = round_poly([(-.042, 0), (.042, 0), (.034, .026), (.026, .058), (-.026, .058), (-.034, .026)], [.004, .004, .02, .02, .02, .02])
    part('bd_nose_shield', strip([full(e0 + A([0, dy, dz])) for dy, dz in ((-.004, -.017), (.006, -.0195), (.016, -.0205), (.024, -.024))], 'black_plastic', thick=.002), *[plate(tg, .002, P_(x, .010), X_, V((0, 1, -.05)), material='black_plastic') for x in (-.325, .325)], *[bolt(P_(x, .047) + Z_ * .001, (0, 0, 1), .006, .012, 'black_paint') for x in (-.325, .325)], smooth=40)
else: part('bd_nose_shield', _cut(strip(sh, 'black_plastic', thick=.002), cyl((.245, -.557, .55), (.245, -.557, .75), .027, 'black_plastic', 40)), smooth=40)      # round hole for the washer filler

# ------------------------------------------------------------------ boot lid: frame, hinges, bars, latch, lock
g_ = lambda b: .13 + .27 * (2.90 - b) / .40; TP = [poly([(.016, 2.545), (g_(2.545) - .03, 2.545), (g_(2.86) - .03, 2.86), (.016, 2.86)], .025), poly([(.405, 2.58), (.415, 2.87), (g_(2.87) + .03, 2.87)], .02)]
_cut = 2.885; _k = int(np.argmax(K.surf(c_ts[:, 0], c_ts[:, 1])[:, 1] > _cut)); _cx = np.linspace(K.surf(*c_ts[_k - 1:_k].T)[0, 0], 0, 30); c_cut = par(np.stack([_cx, np.full(30, _cut), [float(np.ravel(K.top_z(x, _cut))[0]) for x in _cx]], 1)); c_cut[0] = c_ts[_k - 1]; c_cut[-1, 0] = 0; trunk_in_ln = cat(A([c_te[-1]]), c_te[::-1], c_ts[:_k], c_cut)      # up to the rear cross member
def rib_in(P, l): t = ss_((K.surf(P[:, 0], P[:, 1])[:, 1] - 2.836) / .014); return rib_lift(TP, .020)(P, l) * (1 - t) - .016 * t
def socket_hole(o):
    """Opening in the lid's frame behind the high brake lamp: its bulb socket with plug and wires comes out here."""
    bm = bmesh.new(); bm.from_mesh(o.data); x0, y0, y1, z0, z1 = .0215, 2.8600, 2.9315, .7568, .7990
    for co, no in (((x0, 0, 0), (1, 0, 0)), ((-x0, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, 1, 0)), ((0, y1, 0), (0, 1, 0)), ((0, 0, z0), (0, 0, 1))): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-6)
    d = [f for f in bm.faces if abs((c := f.calc_center_median()).x) < x0 and y0 < c.y < y1 and z0 < c.z < z1]; assert d, 'no opening'; print('socket hole', len(d)); bmesh.ops.delete(bm, geom=d, context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def rear_member():
    """The low cross member at the rear edge of the lid: it presses on the rubber seal and carries the striker."""
    n = 90; rs = lambda q: np.stack([np.interp(np.linspace(0, 1, n), np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))] / np.linalg.norm(np.diff(q, axis=0), axis=1).sum(), q[:, i]) for i in (0, 1)], 1)
    r0 = rs(c_cut[::-1] - [0, .0150]); eq = rs(cat(c_step, c_lamp[::-1])); eq[:, 1] -= .0045; eq[:, 0] = np.minimum(eq[:, 0], TKL[0] - .006)
    at = lambda q, d: K.surf(q[:, 0], q[:, 1]) + K.normals(q[:, 0], q[:, 1]) * d; a, e = at(r0, -.0158), at(eq, -.0025); u = np.linspace(0, 1, n); x = a[:, 0] * .5 + e[:, 0] * .5; w = ss_((x - .435) / .06); rows = [a]
    for dy, z in ((-.034, .7565), (-.028, .7545), (.012, .7545), (.017, .7520)):
        y = np.minimum(SEAL_Y(x) + dy, e[:, 1] - .006); k = np.clip((y - a[:, 1]) / (e[:, 1] - a[:, 1]), .05, .97)[:, None]; rows.append(np.stack([x, y, np.full(n, z)], 1) * (1 - w[:, None]) + (a + (e - a) * k) * w[:, None])
    k = ss_((.030 - x) / .012)[:, None] * A([0, -.35, -1]); rows[1:1] = [a + (rows[1] - a) * .30 + k * .009, a + (rows[1] - a) * .75 + k * .009]      # a dent in the middle: room for the bulb holder of the high brake lamp
    return strip([full(q) for q in rows + [e]], 'paint', 'rear_member')
part('bd_trunk_frame', panel('trunk_in', trunk_in_ln, [ell((.45, 2.70), .007, .022), ell((.10, 2.475), .024, .008), ell((.22, 2.485), .024, .008)], gap=.014, roll=.001, flange=0, hole_flange=0, step=.0085, sk=PLAIN, mirror_a0=True, tie=True, lift=rib_in), socket_hole(rear_member()), smooth=60)
TAX = K.HINGES['trunk']['at']
ARM = [(0.464, 2.615, 0.8216), (0.4638, 2.599, 0.8229), (0.4637, 2.5829, 0.8241), (0.4638, 2.5669, 0.8245), (0.464, 2.5509, 0.8231), (0.4641, 2.5361, 0.817), (0.4639, 2.5264, 0.8044), (0.4634, 2.5215, 0.7892), (0.463, 2.5176, 0.7736), (0.4631, 2.5125, 0.7583), (0.4636, 2.5052, 0.7441), (0.4644, 2.4954, 0.7314), (0.4652, 2.4837, 0.7204), (0.4659, 2.4707, 0.711), (0.4664, 2.4567, 0.7031), (0.4669, 2.4418, 0.6971), (0.4675, 2.426, 0.6943), (0.4681, 2.4107, 0.6981), (0.4689, 2.4007, 0.7104), (0.4695, 2.3953, 0.7255), (0.4702, 2.3917, 0.7412), (0.4709, 2.3888, 0.757), (0.4716, 2.3857, 0.7727), (0.4725, 2.3812, 0.7881), (0.4736, 2.3735, 0.8021), (0.475, 2.36, 0.81)]
def thinge():
    """Hinge arm: from the pin down behind the rain channel, a round bend above the spare wheel and up again inside the rubber seal. Clear of all of them from 0 to 60 degrees."""
    e = V((.464, 2.515, K.top_z(.464, 2.515) - .024)); pv = V((.475, TAX[1], TAX[2]))
    return join([tube(smooth_path([V(q) for q in ARM], 4), .0085, 'paint', 14), box(tuple(e + V((0, .055, -.004))), (.030, .095, .005), 'paint', .0015), ring(pv, X_, .012, .0055, .024, 'paint')] + [bolt(tuple(e + V((0, y, -.0065))), (0, 0, -1), .006, .012) for y in (.025, .085)])
both('bd_trunk_hinge', thinge()); _hb = lambda x, y, z, *d: box((x, TAX[1] + y, TAX[2] + z), d, 'paint', .001)      # open below: the arm swings through between the two side plates
both('bd_trunk_hinge_base', _hb(.475, -.0195, -.002, .052, .004, .040), _hb(.452, -.002, -.004, .003, .030, .032), _hb(.498, 0, -.004, .003, .034, .032), _hb(.505, 0, -.0185, .016, .034, .003), _hb(.4455, -.004, -.0185, .013, .026, .003), cyl((.448, TAX[1], TAX[2]), (.502, TAX[1], TAX[2]), .0052, 'steel', 16))
def tbar(s):
    """Torsion bar: its lever presses from the front against its own hinge arm; the far end is a loop held by two saddles on the wall behind."""
    y, z = (TAX[1] + .020, TAX[2] - .044) if s > 0 else (TAX[1] + .010, TAX[2] - .032); ye, ze = TAX[1] + (.0595 if s > 0 else .0570), TAX[2] - (.053 if s > 0 else .025)
    return join([tube(fillet_path([(s * .4835, 2.3735, .7699), (s * .452, 2.3735, .7699), (s * .428, y, z), (-s * .405, y, z), (-s * .405, ye, ze), (-s * .362, ye, ze)], .006), .0032, 'steel_dark', 12)] + [box((-s * x, ye + .0002, ze), (.008, .0078, .012), 'zinc_yellow', .001) for x in (.394, .370)])
part('bd_trunk_bar_l', tbar(1)); part('bd_trunk_bar_r', tbar(-1)); part('bd_trunk_bar_clip', box((0, TAX[1] + .015, TAX[2] - .038), (.014, .022, .030), 'white_plastic', .003))
LT = V((0, 2.936, .690)); part('bd_trunk_latch', plate(round_poly([(-.032, -.040), (.032, -.040), (.032, .034), (.010, .034), (.010, .004), (-.010, .004), (-.010, .034), (-.032, .034)], .004), .003, LT, X_, Z_, material='zinc_yellow'), plate(round_poly([(-.024, -.020), (.018, -.020), (.018, -.012), (-.010, -.006), (-.010, .010), (-.024, .010)], .003), .005, LT - Y_ * .005, X_, Z_, material='steel_dark'), cyl(LT + V((-.018, -.010, -.004)), LT + V((-.018, .003, -.004)), .005, 'steel', 14), spring(LT + V((.022, -.006, -.030)), LT + V((.022, -.006, .010)), .005, .0011, 9), *[cyl(LT + V((x, .0015, -.030)), LT + V((x, .0145, -.030)), .0055, 'zinc_yellow', 16) for x in (-.022, .022)], *[bolt(LT + V((x, -.0015, -.030)), (0, -1, 0), .006, .012) for x in (-.022, .022)])
zt = .7525; part('bd_trunk_striker', tube(fillet_path([(-.013, 2.936, zt), (-.013, 2.936, .686), (.013, 2.936, .686), (.013, 2.936, zt)], .008), .0042, 'zinc_yellow', 14), plate(round_poly([(-.034, -.013), (.034, -.013), (.034, .010), (-.034, .010)], .006), .003, (0, 2.930, zt), X_, Y_, material='zinc_yellow'), *[bolt((x, 2.929, zt - .0015), (0, 0, -1), .006, .012) for x in (-.025, .025)])
nk = LKN; pk = LKP - nk * LKD; _u = V((-1, 0, 0)); _u = (_u - nk * nk.dot(_u)).normalized(); _r = Matrix((_u, nk.cross(_u), nk)).transposed()
part('bd_trunk_lock', cut(cyl(pk - nk * .034, pk + nk * .0012, .0072, 'steel', 40, bevel=.0005), [box(pk + nk * .0012, (.0027, .0104, .0044), 'steel', 0, rot=_r)]), box(pk - nk * .0004, (.0025, .0102, .0012), 'steel_dark', .0002, rot=_r), ring(pk - nk * .0065, nk, .0120, .0073, .0100, 'cast_alu', 40), box(pk - nk * .0350, (.030, .012, .0020), 'zinc_yellow', .0006, rot=_r))
part('bd_trunk_lock_rod', tube(fillet_path([pk - nk * .044 + V((.010, 0, 0)), pk + V((.030, -.060, .004)), (-.040, 2.930, .668), (-.024, 2.930, .672)], .008), .0018, 'zinc', 10))
both('bd_trunk_buffer', lathe([(0, .008), (.004, .010), (.012, .0095), (.017, .006), (.0175, 0)], (.445, 2.862, K.top_z(.445, 2.862) - .024), (0, 0, -1), 24, 'rubber'))

# ------------------------------------------------------------------ headlight lids: frame; fuel door: pocket, hinge, catch
both('bd_lid_frame', panel('lid_in', lid_ln, gap=lambda q: np.where(lid_front(q), .0155, .006), roll=.0005, flange=0, sk=PLAIN, step=.007, lift=rib_lift([poly([(.385, -.475), (.560, -.485), (.560, -.262), (.375, -.262)], .02)], .0030, lo=.0012, deep=.9)))
fuel_fittings(fuel)

# ------------------------------------------------------------------ doors
def x_in(z): return np.interp(z, [.25, .35, .50, .68, .76, .82], [.700, .698, .695, .692, .676, .664])
def door_depth(P): X, N = K.surf(P[:, 0], P[:, 1]), K.normals(P[:, 0], P[:, 1]); return np.maximum((X[:, 0] - x_in(X[:, 2])) / np.maximum(N[:, 0], .6), .012)
circ = lambda y, z, r, n=28: sidep([(y + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])
rect = lambda y0, y1, z0, z1, r=.018: sidep(round_poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r))
dho = [circ(.770, .469, .066), rect(1.02, 1.26, .455, .665, .03), rect(1.40, 1.60, .44, .60, .03), rect(1.36, 1.52, .705, .735, .012), rect(.80, .90, .69, .72, .012), circ(1.32, .36, .016), circ(.672, .56, .012), circ(1.63, .36, .014)]
both('bd_door_shell', panel('door_in', door_ln, dho, gap=.013, roll=.007, flange=.03, hole_flange=.004, step=.011, bstep=.009, sk=PLAIN, lift=lambda P, l: -door_depth(P), fl_at=lambda q: np.maximum(door_depth(q) - .010, .004), rise=-1))
def dbeam():
    S = []
    for y in np.linspace(.70, 1.665, 26):
        z = .435 + .030 * (y - .70); q = []
        for u, d in ((-.062, .020), (-.040, .020), (-.030, .044), (-.010, .044), (0, .022), (.010, .044), (.030, .044), (.040, .020), (.062, .020), (.062, .0185), (.041, .0185), (.031, .0425), (.0095, .0425), (0, .0205), (-.0095, .0425), (-.031, .0425), (-.041, .0185), (-.062, .0185)): q.append((float(K.half_width(y, z + u)) - d - .004, y, z + u))
        S.append(q)
    return loft(S, 'paint')
if YEAR >= 1994: both('bd_door_beam', dbeam(), smooth=30)
yl = float(np.interp(-.640, -K.CURVES['door_r'][:, 2], K.CURVES['door_r'][:, 1])) - .022; LZ = .640; door_hardware(yl, LZ, .656)
hc_, hu, hv, hn = frame3(K.surf(*par(K.OPENINGS['handle']['centre'])[0]), (0, 1, 0)); hv = hv if hv.z > 0 else -hv
stad = lambda w, h, n=14: [((w - h) / 2 * s + h / 2 * math.cos(t), h / 2 * math.sin(t)) for s, a in ((1, -math.pi / 2), (-1, math.pi / 2)) for t in np.linspace(a, a + math.pi, n)]
hp = lambda q, d: [tuple(hc_ + hu * a + hv * b + hn * d) for a, b in q]
# measured on straight close-ups: gasket 133 x 43, chrome frame 128.6 x 40, cup opening 94.5 x 30 set 13 mm forward, lever 61 long, lock dish 22.7 wide 48 mm behind the middle
CUP, KEY, R0 = -.0130, .0480, .0143; sh = lambda q, a: [(x + a, y) for x, y in q]; HP = lambda a, b, d: hc_ + hu * a + hv * b + hn * d
gsk = cut(loft([hp(stad(.1328, .0428), -.0030), hp(stad(.1334, .0434), -.0020), hp(stad(.1334, .0434), .0004), hp(stad(.1322, .0422), .0012)], 'rubber'), [loft([hp(stad(.1215, .0335), d) for d in (-.006, .004)], 'rubber')]); both('bd_door_handle_gasket', gsk)
face = loft([hp(stad(*q), d) for q, d in (((.1270, .0385), -.0022), ((.1286, .0400), -.0014), ((.1286, .0400), .0024), ((.1280, .0394), .0036), ((.1262, .0376), .0046), ((.1222, .0336), .0054), ((.1130, .0244), .0060), ((.0980, .0100), .0062))], 'chrome')
face = cut(face, [loft([hp(sh(stad(.0948, .0303), CUP), d) for d in (-.02, .02)], 'chrome'), cyl(HP(KEY, 0, -.02), HP(KEY, 0, .02), .01085, 'chrome', 56)])
rim = loft([[tuple(HP(CUP, 0, 0) + hu * (x * (1 + 2 * o / .0945)) + hv * (y * (1 + 2 * o / .030)) + hn * d) for x, y in stad(.0945, .030)] for o, d in ((.0000, .0030), (.0000, .0058), (.0004, .0065), (.0011, .0065), (.0017, .0058), (.0017, .0030))], 'chrome', cap=False, closed=True)
bowl = loft([hp(sh(stad(w, h), CUP), d) for w, h, d in ((.060, .008, -.0222), (.080, .020, -.0198), (.0915, .0275, -.0120), (.0970, .0330, -.0010), (.0966, .0326, .0020), (.0946, .0301, .0044), (.0940, .0296, .0010), (.0885, .0248, -.0115), (.0775, .0175, -.0184), (.058, .006, -.0207))], 'cast_alu')
bowl = cut(bowl, [box(HP(-.0555, .0, -.012), (.012, .008, .013), 'cast_alu', 0, rot=Matrix((hu, hv, hn)).transposed())])      # window for the lever's tail
dish = lathe([(.0066, .0116), (.0068, .0108), (.0060, .0102), (.0010, .0076), (-.0035, .0060), (-.0040, .0060), (-.0040, .0086), (-.0008, .0098), (.0030, .0112)], HP(KEY, 0, 0), hn, 56, 'chrome', closed=True)
tubl = lathe([(-.0030, .0088), (-.0030, .0112), (-.0080, .0118), (-.0230, .0118), (-.0230, .0100), (-.0080, .0088)], HP(KEY, 0, 0), hn, 40, 'cast_alu', closed=True)
STUD = [(.026, .0025), (-.047, .0145)]; posts = [q for a_, b_, d_ in ((*STUD[0], -.0192), (*STUD[1], -.0150)) for q in (cyl(HP(a_, b_ * .8, d_), HP(a_, b_ * .8, -.0215), .0050, 'cast_alu', 20, bevel=.0006), cyl(HP(a_, b_ * .8, -.0205), HP(a_, b_ * .8, -.0330), .0030, 'zinc', 16, bevel=.0005))]
piv = [cyl(HP(-.014, -.0125, -.0170), HP(-.014, -.0125, -.0262), .0055, 'cast_alu', 20, bevel=.0005)]
both('bd_door_handle', face, rim, bowl, dish, tubl, *posts, *piv, smooth=40)
def lever():      # half-barrel shell: round nose that follows the cup, free rear edge with hollow behind for the fingers
    S = []; a0, a1 = -.0588, .0022
    for t in np.linspace(0, 1, 26):
        x = R0 * (1 - math.cos(min(1, t / .42) * math.pi / 2)) if t < .42 else R0 + (a1 - a0 - R0) * (t - .42) / .58; h = max(.0030, math.sqrt(max(0, R0 ** 2 - max(0, R0 - x) ** 2))); h -= .0021 * float(ss((x - R0) / (a1 - a0 - R0))); top = .0002 + .0078 * min(1, h / R0) ** .55
        o, i_ = [], []
        for k in np.linspace(-1, 1, 21): an = k * 1.30; o.append(HP(a0 + x - .0020 * (1 - k * k) * t ** 6, h * math.sin(an) / math.sin(1.30), -.0026 + (top + .0026) * (math.cos(an) - math.cos(1.30)) / (1 - math.cos(1.30))))
        hh, tp = h - .0014, top - .0015
        for k in np.linspace(1, -1, 21): an = k * 1.30; i_.append(HP(a0 + x - .0020 * (1 - k * k) * t ** 6, max(.0012, hh) * math.sin(an) / math.sin(1.30), -.0030 + (max(.0006, tp + .0030)) * (math.cos(an) - math.cos(1.30)) / (1 - math.cos(1.30))))
        S.append([tuple(p) for p in o + i_])
    return loft(S, 'chrome')
PINL = (-.0505, -.0075); rl_ = Matrix((hu, hv, hn)).transposed()
both('bd_door_handle_lever', lever(), cyl(HP(PINL[0], -.0132, PINL[1]), HP(PINL[0], .0132, PINL[1]), .0016, 'steel', 14), *[box(HP(PINL[0], b_, -.0040), (.0070, .0022, .0105), 'chrome', .0008, rot=rl_) for b_ in (-.0070, .0070)], box(HP(-.0525, 0, -.0125), (.0050, .0060, .0190), 'chrome', .0010, rot=rl_), box(HP(-.0390, -.0015, -.0246), (.0330, .0090, .0024), 'zinc', .0008, rot=rl_), smooth=50)
kc = HP(KEY, 0, 0); bar = cut(cyl(kc - hn * .0290, kc - hn * .0026, .00575, 'steel', 40, bevel=.0004), [box(kc - hn * .0026, (.0027, .0104, .0050), 'steel', 0, rot=rl_)])
both('bd_door_lock', bar, box(kc - hn * .0043, (.0025, .0102, .0012), 'steel_dark', .0002, rot=rl_), cyl(kc - hn * .0290, kc - hn * .0310, .0085, 'zinc', 24, bevel=.0004), box(kc - hn * .0318 - hv * .008, (.008, .026, .0018), 'zinc', .0005, rot=rl_))
PIN_ = (.0065, -.0065); CR = [(-.0225, -.0200), (-.0065, -.0205), (.0110, -.0095), (.0080, -.0015), (-.0195, .0055), (-.0265, .0010)]
crank = plate(round_poly(CR, .005, 5), .0022, HP(0, 0, -.0282), hu, hv, holes=[(-.014, -.0125, .0032)], material='zinc', bevel=.0004); sc_ = HP(-.014, -.0125, -.0293)
both('bd_door_handle_crank', crank, lathe([(0, .0030), (0, .0070), (.0008, .0070), (.0030, .0045), (.0033, 0), (-.0085, 0), (-.0085, .0030)], sc_, -hn, 24, 'zinc_yellow'), *[box(sc_ - hn * .0030, (.0060, .0012, .0012) if i_ else (.0012, .0060, .0012), 'steel_dark', 0, rot=rl_) for i_ in (0, 1)], cyl(HP(*PIN_, -.0275), HP(*PIN_, -.0375), .0026, 'zinc', 16, bevel=.0004), tube([HP(-.014 + (.0068 + .0006 * i / 12) * math.cos(TAU * i / 12), -.0125 + (.0068 + .0006 * i / 12) * math.sin(TAU * i / 12), -.0185 - .0075 * i / 44) for i in range(45)] + [HP(-.0235, -.0035, -.0262), HP(-.0245, -.0015, -.0300)], .0007, 'steel', 8))
both('bd_door_handle_nuts', *[q for a_, b_ in STUD for q in (lathe([(.0216, .0033), (.0216, .0075), (.0236, .0075), (.0236, .0033)], HP(a_, b_ * .8, 0), -hn, 28, 'rubber', closed=True), nut(HP(a_, b_ * .8, -.0237), -hn, .006, 'zinc_yellow'))])
both('bd_door_handle_rod', tube(fillet_path([HP(PIN_[0], PIN_[1] - .0045, -.0350), HP(PIN_[0], PIN_[1] + .0045, -.0350), HP(PIN_[0] + .020, .004, -.0370), (.744, yl - .030, LZ + .046), (.738, yl - .026, LZ + .030)], .005), .0020, 'zinc', 10), tube(fillet_path([kc - hn * .0325 - hv * .018, kc - hn * .0385 - hv * .019, (.732, yl - .040, LZ + .040), (.730, yl - .034, LZ + .024)], .004), .0018, 'zinc', 10))

# ------------------------------------------------------------------ windscreen frame, cowl grille
part('bd_ws_frame', windscreen_frame(), smooth=50); part('bd_cowl_grille', cowl_grille(True), smooth=50)

# ------------------------------------------------------------------ badges
eb = A([0, float(K.front_y(0, .612)), .612]); bn = V((0, *K.normal_at([eb])[0][1:])).normalized(); bu = -X_; bv = bn.cross(bu); bv = bv if bv.z > 0 else -bv; bo = V(eb) + bn * .0015; EL = lambda a, b, n=48: [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
fl_o = round_poly([(-.0195, .0040), (-.0125, .0150), (.0125, .0150), (.0195, .0040), (.0050, -.0125), (.0035, -.0200), (-.0035, -.0200), (-.0050, -.0125)], [.006, .008, .008, .006, .004, .001, .001, .004])
if YEAR >= 1993: part('bd_badge_nose', plate(EL(.0285, .0225), .003, bo, bu, bv, [EL(.0235, .0178)], 'chrome', .0010), plate(fl_o, .003, bo, bu, bv, [EL(.0078, .0068, 28)], 'chrome', .0010))
part('bd_badge_miata', *miata_plate(.271, .592, BADGE + .0015))
def grown(P, k):
    q = A(P); d0 = q - np.roll(q, 1, 0); d1 = np.roll(q, -1, 0) - q; n = lambda d: np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]; sg = 1 if area(q) > 0 else -1; a, b = n(d0) * sg, n(d1) * sg; m = (a + b) / np.maximum(1 + (a * b).sum(1), .35)[:, None]; return [tuple(v) for v in q + m * k]
def nose_letters(xc=.429, zc=.4435, h=.0230, gr=.0013):
    """1990-92: the maker's name flat on the left of the bumper cover, letters in body colour inside a grey outline (two red cars and a silver one: pale on red, dark on silver)."""
    x = -(1.75 + 1.05 + 1.10 + 1.10 + 1.05 + 4 * .11) / 2; o_ = []
    for c in 'mazda':
        w_, ol, r_, hl = LETT[c]; q = [((x + a) * h, (b - .5) * h) for a, b in ol]; o_ += [plate(round_poly(grown(q, gr), [max(k * h + gr * .6, .0004) for k in r_], 4), .0006, (0, 0, 0), X_, Y_, material='grey_plastic', bevel=0), plate(round_poly(q, [k * h for k in r_], 4), .0006, (0, 0, .0005), X_, Y_, material='paint', bevel=0)]
        for m in hl:      # the eye of a and d has its own outline
            e = [((x + a) * h, (b - .5) * h) for a, b in m]; o_ += [plate(round_poly(e, .07 * h, 4), .0006, (0, 0, .0010), X_, Y_, material='grey_plastic', bevel=0), plate(round_poly(grown(e, -gr * .8), .03 * h, 4), .0006, (0, 0, .0015), X_, Y_, material='paint', bevel=0)]
        x += w_ + .11
    o_ = join(o_); bm = bmesh.new(); bm.from_mesh(o_.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .009], cuts=2); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    L_ = A([v.co[:] for v in bm.verts]); p = np.stack([xc + L_[:, 0], np.full(len(L_), -.72), zc + L_[:, 1]], 1)
    for _ in range(8): q = K.nearest(p); n = K.normal_at(p); p[:, 1] += ((q - p) * n).sum(1) / np.minimum(n[:, 1], -.2)      # straight on to the face of the nose, never on to the tail
    assert p[:, 1].max() < -.5
    for v, r in zip(bm.verts, p + n * (L_[:, 2:] + .0005)): v.co = V(tuple(r))
    bm.normal_update(); bm.to_mesh(o_.data); bm.free(); return o_
if YEAR < 1993: part('bd_badge_nose', nose_letters(), smooth=20)
part('bd_badge_mazda', maker_letters(-.293, .5975, BADGE + .0006))
TF_, DT_ = K.surf(TF[0], TF[1]), K.surf(DT[0], DT[1]); print('deck seam', TF_.round(3), DT_.round(3)); both('bd_hardtop_striker', *hardtop_plate(DT_, TF_), smooth=40)
flat_normals_all(('bd_hood_skin', 'bd_lid_l', 'bd_lid_r', 'bd_bumper_cover_f', 'bd_bumper_cover_r', 'bd_wing_f_l', 'bd_wing_f_r', 'bd_door_skin_l', 'bd_door_skin_r', 'bd_quarter_l', 'bd_quarter_r', 'bd_rear_deck', 'bd_trunk_skin', 'bd_rear_finisher', 'bd_fuel_door'))
export('body')
