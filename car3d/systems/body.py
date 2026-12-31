"""Outer painted body: panels cut from the measured skin (skin.py) along the measured shut lines, with rolled edges; inner frames, hinges, latches, beams."""
import sys, os
import numpy as np
from lib import *
import skin as K
from mathutils import Matrix, Vector as V
from mathutils.geometry import delaunay_2d_cdt
reset()
A = np.array; GAP = .004; ROLL = .0022; FL = .012

# ------------------------------------------------------------------ curves in the skin's own (a, b) plane
def par(p): a, b = K.param(np.atleast_2d(p)); return np.stack([a, b], 1)
def bs(n, t):
    k = np.r_[[0] * 4, np.arange(1, n - 3) / (n - 3), [1] * 4]; t = np.clip(t, 0, 1 - 1e-9); N = ((t[:, None] >= k[:-1]) & (t[:, None] < k[1:])).astype(float)
    for d in range(1, 4):
        l = k[d:-1] - k[:-d - 1]; r = k[d + 1:] - k[1:-d]; w1 = np.where(l > 0, (t[:, None] - k[:-d - 1]) / np.where(l > 0, l, 1), 0); w2 = np.where(r > 0, (k[d + 1:] - t[:, None]) / np.where(r > 0, r, 1), 0); N = w1 * N[:, :-1] + w2 * N[:, 1:]
    return N
def fair(q, n=7, ends=(None, None), m=200, lam=.02):
    """Smooth curve with n control points through the points q of the plane; the ends may be given."""
    q = np.array(q, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t /= t[-1]; e0, e1 = [q[i] if e is None else np.asarray(e, float) for i, e in zip((0, -1), ends)]
    M = np.vstack([bs(n, t), np.diff(np.eye(n), 3, axis=0) * lam * 10, bs(n, A([0., 1.])) * 1e3]); y = np.vstack([q, np.zeros((n - 3, 2)), A([e0, e1]) * 1e3]); c = np.linalg.lstsq(M, y, rcond=None)[0]; o = bs(n, np.linspace(0, 1, m)) @ c; o[0], o[-1] = e0, e1; return o
def level(q, n, e0=None, lam=.02, m=200):
    """fair() for a curve that ends on the car's middle line: fitted together with its mirror image, so it crosses the middle square."""
    q = np.array(q, float); q[-1, 0] = 0; full_ = np.vstack([q, (q * [-1, 1])[::-1][1:]]); e0 = q[0] if e0 is None else np.asarray(e0, float); c = fair(full_, 2 * n - 1, (e0, e0 * [-1, 1]), 2 * m - 1, lam)[:m]; c[-1, 0] = 0; return c
def cu(name, n=7, ends=(None, None), sl=slice(None)): return fair(par(K.CURVES[name][sl]), n, ends)
def near(c, p): i = ((c - p) ** 2).sum(1).argmin(); return i, c[i]
def loop(name, n=14):
    q = par(K.CURVES[name][:-1]); m = len(q); f = np.fft.fft(q[:, 0] + 1j * q[:, 1]) / m; k = np.fft.fftfreq(m, 1 / m); f[abs(k) > 5] = 0; t = np.linspace(0, 1, 160, endpoint=False); z = (f[None] * np.exp(2j * np.pi * t[:, None] * k[None])).sum(1); return np.stack([z.real, z.imag], 1)
def side_line(z, y0, y1, n=120): y = np.linspace(y0, y1, n); return par(np.stack([K.half_width(y, z), y, y * 0 + z], 1))
def rounded(P, r, n=8):
    """Polyline with its inner corners rounded."""
    o = [A(P[0])]
    for p, c, q in zip(P, P[1:], P[2:]):
        p, c, q = map(A, (p, c, q)); u, w = (p - c) / np.linalg.norm(p - c), (q - c) / np.linalg.norm(q - c); an = np.arccos(np.clip(u @ w, -1, 1)); d = r / np.tan(an / 2); s, e = c + u * d, c + w * d
        o += [s * (1 - t) ** 2 + c * 2 * t * (1 - t) + e * t * t for t in np.linspace(0, 1, n + 1)]
    return A(o + [A(P[-1])])
def slot(centre, w, h, r=None, tilt=0, n=8, c=None, S=None):
    """Rounded slot w along the car's length (or across, for the nose and tail) and h high, round `centre` on the skin."""
    S = S or K; c = par(centre)[0] if c is None else c; Sa, Sb = S.surf(c[0], c[1], 1, 0), S.surf(c[0], c[1], 0, 1); N = S.normals(c[0], c[1]); u = np.cross([0, 0, 1.], N) if abs(N[2]) < .8 else np.cross(N, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(N, u); u, v = u * np.cos(tilt) + v * np.sin(tilt), v * np.cos(tilt) - u * np.sin(tilt)
    J = np.linalg.pinv(np.stack([Sa, Sb], 1)); r = h / 2 - 1e-5 if r is None else r; q = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1): t = math.radians(a0 + 90 * k / n); q.append(u * (sx * (w / 2 - r) + r * math.cos(t)) + v * (sy * (h / 2 - r) + r * math.sin(t)))
    return c + A(q) @ J.T
def cat(*c): 
    o = [c[0]]
    for x in c[1:]: o.append(x[1:] if np.linalg.norm(o[-1][-1] - x[0]) < 1e-4 else x)
    o = np.vstack(o); return o[:-1] if np.linalg.norm(o[0] - o[-1]) < 1e-4 else o

HF, HR = par(K.CURVES['hood_s'][0])[0], par(K.CURVES['hood_s'][-1])[0]
c_e = level(par(K.CURVES['hood_e']), 6, HF); c_e[-1, 0] = 0; c_s = cu('hood_s', 7, (HF, HR)); c_cowl = level(par(K.CURVES['cowl']), 6, HR); c_cowl[-1, 0] = 0
c_cf = level(par(K.CURVES['crease_f']), 8); c_cf[-1, 0] = 0; FA = c_cf[0]; iNB, NB_ = near(c_cf, par(K.CURVES['nose'][-1])[0]); c_nose = cu('nose', 6, (HF, NB_))
q = par(K.CURVES['lid']); iLF, LFI = near(c_e, q[0]); iLR, LRO = near(c_s, q[-1]); n = len(q)
def fitline(p): m = p.mean(0); return m, np.linalg.svd(p - m)[2][0]
(m1, d1), (m2, d2) = fitline(q[4:int(n * .42)]), fitline(q[int(n * .62):-4]); tt = np.linalg.solve(np.stack([d1, -d2], 1), m2 - m1); corner = m1 + d1 * tt[0]; c_lid = rounded([LFI, corner, LRO], .028)
c_belt = cu('belt', 6); DFT, DRT = c_belt[0], c_belt[-1]; c_df = cu('door_f', 9, (DFT, None)); c_dr = cu('door_r', 9, (DRT, None)); SILL = .279; c_sill = side_line(SILL, .30, 2.02); c_mold = side_line(.4865, .22, 2.1)
i1, DFB = near(c_sill, c_df[-1]); i2, DRB = near(c_sill, c_dr[-1]); c_df = fair(c_df, 9, (DFT, DFB)); c_dr = fair(c_dr, 9, (DRT, DRB))
c_af = cu('arch_f', 9, (FA, None)); i3, RF = near(c_sill, c_af[-1]); c_af = fair(c_af, 9, (FA, RF)); c_sm = level(par(K.CURVES['seam_r']), 9); c_sm[-1, 0] = 0; RA = c_sm[0]
v = K.CURVES['arch_r']; k = ((v - K.CURVES['seam_r'][0]) ** 2).sum(1).argmin(); q = par(v[:k + 1]); i4, RR_ = near(c_sill, q[0]); c_ar = fair(q, 9, (RR_, RA))
c_deck = level(par(K.CURVES['deck_e']), 10, DRT); c_deck[-1, 0] = 0; c_te = level(par(K.CURVES['trunk_e']), 6); c_te[-1, 0] = 0; TF = c_te[0]; tail = loop('tail'); iTL, TKL = near(tail, par(K.CURVES['trunk_s'][-1])[0]); c_ts = cu('trunk_s', 7, (TF, TKL))
xt = K.surf(tail[:, 0], tail[:, 1]); low = np.where(xt[:, 2] < xt[:, 2].mean())[0]; iTB = low[abs(xt[low, 0] - .583).argmin()]; TBT = tail[iTB]; sx = K.surf(c_sm[:, 0], c_sm[:, 1]); iTK = abs(sx[:, 0] - .583).argmin(); TKB = c_sm[iTK]; c_tkb = np.stack([TBT + (TKB - TBT) * t for t in np.linspace(0, 1, 12)])
dx = K.surf(c_deck[:, 0], c_deck[:, 1]); j = np.where(dx[:, 1] > 2.1)[0]; iDT = j[abs(dx[j, 0] - .508).argmin()]; DT = c_deck[iDT]; c_ditch = np.stack([TF + (DT - TF) * t for t in np.linspace(0, 1, 14)])
def arc(a, b, inner):       # tail loop from index a to b, the way that contains the lamp's inner (inner=True) or outer end
    n = len(tail); f = [(a + i) % n for i in range((b - a) % n + 1)]; g = [(a - i) % n for i in range((a - b) % n + 1)]; fx = lambda s: xt[s, 0].min(); s = f if (fx(f) < fx(g)) == inner else g; return tail[s]
turn, fuel = loop('turn'), loop('fuel'); MZ = A([(0, .392), (.07, .3915), (.14, .390), (.21, .388), (.275, .3855), (.33, .381), (.366, .371), (.389, .352), (.3965, .332), (.386, .314), (.357, .300), (.308, .279), (.25, .264), (.18, .252), (.10, .245), (0, .243)])
mouth = par(np.stack([MZ[:, 0], K.front_y(MZ[:, 0], MZ[:, 1]), MZ[:, 1]], 1)); _i = mouth[:, 0].argmax(); _fl = np.vstack([mouth, (mouth * [-1, 1])[::-1][1:-1]]); _t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([_fl, _fl[:1]]), axis=0), axis=1))]; _t /= _t[-1]; _u = np.linspace(0, 1, 512, endpoint=False)
_z = np.interp(_u, _t, np.r_[_fl[:, 0], _fl[0, 0]]) + 1j * np.interp(_u, _t, np.r_[_fl[:, 1], _fl[0, 1]]); _f = np.fft.fft(_z); _k = np.fft.fftfreq(512, 1 / 512); _f *= np.exp(-(_k / 11) ** 4); _z = np.fft.ifft(_f)[:257]; mouth = np.stack([np.maximum(_z.real, 0), _z.imag], 1); mouth[0, 0] = mouth[-1, 0] = 0      # smooth closed loop, symmetric about the middle
bot = level(par(K.CURVES['bot_f']), 5); bot[-1, 0] = 0; fedge = fair(np.vstack([FA, par([(.775, -.312, .38), (.745, -.328, .29)]), bot[0]]), 4, (FA, bot[0]))
LOW = .172; low_f = par([(K.half_width(.40, LOW), .40, LOW)])[0]; low_r = par([(K.half_width(1.905, LOW), 1.905, LOW)])[0]; c_low = side_line(LOW, .40, 1.905); jf = near(c_low, par([(K.half_width(.645, LOW), .645, LOW)])[0])[0]
seg = lambda p, q, n=16: np.stack([p + (q - p) * t for t in np.linspace(0, 1, n)])

# ------------------------------------------------------------------ surface detail: feature-line groove, sill ledge, bonnet bulge
def poly_dist(P, L, closed=False):
    """Signed distance (in metres on the skin) from points P to the polyline L, + on the left of its direction."""
    a, d = L[:-1], np.diff(L, axis=0); l2 = np.maximum((d * d).sum(1), 1e-12); best = np.full(len(P), 1e9); sg = np.ones(len(P)); at = np.zeros(len(P))
    for s in range(0, len(P), 4000):
        p = P[s:s + 4000, None]; t = np.clip(((p - a) * d).sum(2) / l2, 0, 1); e = p - a - t[..., None] * d; D = (e ** 2).sum(2); i = D.argmin(1); r = np.arange(len(i)); best[s:s + 4000] = np.sqrt(D[r, i]); sg[s:s + 4000] = np.sign(d[i, 0] * e[r, i, 1] - d[i, 1] * e[r, i, 0]); at[s:s + 4000] = (i + t[r, i]) / len(a)
    return best * sg, at
ss_ = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
_zx = lambda x, z: par(np.stack([A(x, float), K.rear_y(A(x, float), A(z, float)), A(z, float)], 1))
c_step = fair(_zx(np.linspace(0, .345, 30), np.full(30, .752)), 5); c_step[0, 0] = 0; _rc = [(0, .738), (.186, .738), (.186, .578), (0, .578)]; _rq = np.vstack([np.stack([np.linspace(p[0], q[0], 30)[:-1], np.linspace(p[1], q[1], 30)[:-1]], 1) for p, q in zip(_rc, _rc[1:])] + [[_rc[-1]]]); c_rec = _zx(_rq[:, 0], _rq[:, 1]); c_rec = rounded([c_rec[0], c_rec[29], c_rec[58], c_rec[-1]], .014); _s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c_rec, axis=0), axis=1))]; c_rec = np.stack([np.interp(np.linspace(0, _s[-1], 170), _s, c_rec[:, i]) for i in (0, 1)], 1); STEPD, RECD = .0045, .0085; BADGE = -STEPD
def disp_boot(P):
    s, at = poly_dist(P, c_step); s = s * np.sign(P[:, 1] - np.interp(P[:, 0], c_step[:, 0], c_step[:, 1])) * np.sign(s) ; r, _ = poly_dist(P, c_rec); ins = inside(P, np.vstack([c_rec, [[-.5, c_rec[-1, 1]], [-.5, c_rec[0, 1]]]])); r = np.where(ins, 1, -1) * abs(r)
    below = P[:, 1] > np.interp(P[:, 0], c_step[:, 0], c_step[:, 1]); s = np.where(below, 1, -1) * abs(s); return -STEPD * ss_(s / .005) * ss_((.52 - K.surf(P[:, 0], P[:, 1])[:, 0]) / .12) - RECD * ss_((r + .002) / .006)
ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
FEAT = [(c_mold, .0032, 1), (c_cf, .0042, -1)]
def disp(P, extra=None):
    d = np.zeros(len(P)); y = P[:, 1]
    for L, dep, sgn in FEAT:
        s, at = poly_dist(P, L); s = s * sgn * -1; near_ = (abs(s) < .03); g = np.where(s < 0, 0, np.where(s < .0032, ss(s / .0032), 1 - ss((s - .0032) / .0065))); d -= np.where(near_, g * dep * ss(at / .004) * ss((1 - at) / .004 if L is c_mold else at * 0 + 1), 0)
    X = K.surf(P[:, 0], P[:, 1]); m = (y > .3) & (y < 2.05) & (X[:, 2] < .30) & (X[:, 0] > .55); 
    d += np.where(m, .0065 * ss((SILL - X[:, 2]) / .007) * ss((y - .37) / .10) * ss((1.94 - y) / .10), 0)
    x, yy = X[:, 0], X[:, 1]; r = np.hypot(x / .175, (yy - .07) / .285); d += np.where((P[:, 0] < .4) & (yy < .46) & (yy > -.40), .0085 * ss((1.12 - r) / .62) * ss((.47 - yy) / .34), 0)       # the oval bulge of the bonnet
    return d
def place(P, extra=0):
    X, N = K.surf(P[:, 0], P[:, 1]), K.normals(P[:, 0], P[:, 1]); return X + N * (disp(P) + extra)[:, None], N

# ------------------------------------------------------------------ cutting a panel
class Skin:
    """A surface over a plane whose two directions are close to metres: the body's skin or the rear bumper."""
    def __init__(s, surf, normals, place, lines, offs): s.surf, s.normals, s.place, s.lines, s.offs = surf, normals, place, lines, {id(l): o for l, o in zip(lines, offs)}
_gr = (-.0005, .0016, .0032, .0055, .0097, .015); MAIN = SK = Skin(K.surf, K.normals, place, [c_mold, c_cf, c_sill], [[-s for s in _gr], list(_gr), [-s for s in (-.003, 0, .0025, .005, .0075, .012)]])
PLAIN = Skin(K.surf, K.normals, lambda P, e=0: (K.surf(P[:, 0], P[:, 1]) + K.normals(P[:, 0], P[:, 1]) * np.broadcast_to(e, (len(P),))[:, None], K.normals(P[:, 0], P[:, 1])), [], [])
def resample(q, step, closed=True):
    """Even points along a closed line of the plane; corners sharper than 25 degrees stay."""
    q = np.asarray(q, float); q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]]; n = len(q); X = SK.surf(q[:, 0], q[:, 1]); d0 = q - np.roll(q, 1, 0); d1 = np.roll(q, -1, 0) - q; an = np.arccos(np.clip((d0 * d1).sum(1) / np.maximum(np.linalg.norm(d0, axis=1) * np.linalg.norm(d1, axis=1), 1e-12), -1, 1)); c = np.where(an > math.radians(25))[0]
    if len(c) == 0: c = A([0])
    o = []; cor = []
    for a, b in zip(c, np.r_[c[1:], c[0] + n]):
        ix = np.arange(a, b + 1) % n; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[ix], axis=0), axis=1))]; m = max(1, int(round(l[-1] / step))); t = np.linspace(0, l[-1], m + 1)[:-1]; o.append(np.stack([np.interp(t, l, q[ix, 0]), np.interp(t, l, q[ix, 1])], 1)); cor += [True] + [False] * (m - 1)
    return np.vstack(o), A(cor)
def frame_at(q, inward):
    """Along a closed line: tangent, normal, direction out of the panel within the skin, and the metric's inverse."""
    Sa, Sb, N = SK.surf(q[:, 0], q[:, 1], 1, 0), SK.surf(q[:, 0], q[:, 1], 0, 1), SK.normals(q[:, 0], q[:, 1]); X = SK.surf(q[:, 0], q[:, 1])
    t0 = X - np.roll(X, 1, 0); t1 = np.roll(X, -1, 0) - X; t0 /= np.maximum(np.linalg.norm(t0, axis=1), 1e-9)[:, None]; t1 /= np.maximum(np.linalg.norm(t1, axis=1), 1e-9)[:, None]; b0, b1 = np.cross(t0, N), np.cross(t1, N); B = b0 + b1; B /= np.maximum(np.linalg.norm(B, axis=1), 1e-9)[:, None]; mit = 1 / np.maximum((B * b0).sum(1), .35); B *= inward
    g = np.stack([(Sa * Sa).sum(1), (Sa * Sb).sum(1), (Sb * Sb).sum(1)]); D = g[0] * g[2] - g[1] ** 2; u, w = (Sa * B).sum(1), (Sb * B).sum(1); return N, B, mit, np.stack([(g[2] * u - g[1] * w) / D, (g[0] * w - g[1] * u) / D], 1)
def area(q): x, y = q.T; return .5 * (x * np.roll(y, -1) - y * np.roll(x, -1)).sum()
def inside(P, q):
    x, y = P[:, 0], P[:, 1]; a, b = q, np.roll(q, -1, 0); o = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: o ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return o
def panel(name, outline, holes=(), step=.009, bstep=.0075, gap=GAP / 2, flange=FL, roll=ROLL, weld=(), mirror_a0=False, material='paint', matfn=None, lift=0, hole_flange=None, hole_gap=0, fl_at=None, rise=1, sk=None, offs=()):
    """Cut a panel out of the skin. outline, holes: closed lines in the (a, b) plane. weld: lines along which the edge is not rolled and keeps no gap. mirror_a0: the panel crosses the middle of the car (outline runs from a=0 to a=0) and is mirrored."""
    global SK
    SK = sk or MAIN; loops = []; vs = []; fs = []; rim = []; lift_ = (lambda P: lift(P, loops)) if callable(lift) else (lambda P: lift)
    for k, q0 in enumerate([outline] + list(holes)):
        q, cor = resample(q0, bstep if k == 0 else min(bstep, .006)); s = np.sign(area(q)); inward = -s if k == 0 else s        # out of the metal
        N, B, mit, dq = frame_at(q, inward); 
        if (np.einsum('ij,ij->i', SK.surf(q[:, 0] + dq[:, 0] * .001, q[:, 1] + dq[:, 1] * .001) - SK.surf(q[:, 0], q[:, 1]), B) < 0).mean() > .5: raise ValueError(name)
        test = inside(q + dq * .0015, q); good = (~test if k == 0 else test)
        if good.mean() < .5: B, dq = -B, -dq
        w = np.zeros(len(q), bool)
        for L in weld: w |= abs(poly_dist(q, L)[0]) < 5e-4
        half = mirror_a0 or SK.surf not in (K.surf,); mid = (q[:, 0] < 1e-6) if half else np.zeros(len(q), bool); q_edge = np.zeros(len(q), bool)
        if half:                                     # where the edge crosses the middle it stands square to it
            for i in np.where(mid & (~w | (not mirror_a0)))[0]:
                for j in (i - 1, (i + 1) % len(q)):
                    if not mid[j]: sg = np.sign(dq[j, 1]); sb = SK.surf(0., q[i, 1], 0, 1); l = np.linalg.norm(sb); B[i] = sg * sb / l; dq[i] = (0, sg / l); mit[i] = 1; q_edge[i] = True; w[i] = False
        off = np.where(w | (mid & ~q_edge), 0, (gap if k == 0 else hole_gap) + roll) * mit; p = q - dq * off[:, None]
        if mirror_a0: p[mid, 0] = 0; p[:, 0] = np.maximum(p[:, 0], 0); B[mid, 0] = 0
        fl = flange if k == 0 else (flange if hole_flange is None else hole_flange); loops.append(p); rim.append((p, N, B, w, mid, mit, fl if fl_at is None or k else fl_at(q)))
    P = np.vstack(loops); E = []; c = 0
    for l in loops: n = len(l); E += [(c + i, c + (i + 1) % n) for i in range(n)]; c += n
    lo, hi = loops[0].min(0), loops[0].max(0); c0 = loops[0].mean(0); gx = np.arange(max(lo[0], 0) if not mirror_a0 else 0, hi[0], step); gy = np.arange(lo[1], hi[1], step); G = np.stack(np.meshgrid(gx, gy, indexing='ij'), -1); G[:, ::2, 0] += 0; G = G.reshape(-1, 2)
    keep = inside(G + 1e-7, loops[0])
    for h in loops[1:]: keep &= ~inside(G + 1e-7, h)
    G = G[keep]; ext = []
    for L in list(SK.lines):                           # rows of points along the groove and the sill ledge
        Lr = L; t = np.gradient(Lr, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.stack([-t[:, 1], t[:, 0]], 1)
        for o in SK.offs[id(L)]: e_ = Lr + nn * o; m_ = Lr[:, 0] < 1e-7; e_[m_, 0] = 0; e_[m_, 1] = Lr[m_, 1] + np.sign(nn[m_, 1]) * o; ext.append(e_)
    dmin = np.full(len(G), 1e9)
    for l in loops: dmin = np.minimum(dmin, abs(poly_dist(G, np.vstack([l, l[:1]]))[0]))
    G = G[(dmin > step * .55)]
    if ext:
        X_ = np.vstack(ext); m0 = (X_[:, 0] == 0) & bool(mirror_a0 or SK.surf is not K.surf); k_ = inside(X_ + np.where(m0, 1e-6, 0)[:, None] * A([1, 0]), loops[0])
        for h in loops[1:]: k_ &= ~inside(X_, h)
        d_ = np.full(len(X_), 1e9)
        for l in loops: d_ = np.minimum(d_, abs(poly_dist(X_, np.vstack([l, l[:1]]))[0]))
        if m0.any():                                # on the middle line the outline itself is near: only its bends count
            be = np.vstack(loops); d_[m0] = [abs(be[be[:, 0] < 1e-9, 1] - y).min() + .0026 if abs(be[be[:, 0] < 1e-9, 1] - y).min() > 2e-4 else 0 for y in X_[m0, 1]]
        X_ = X_[k_ & (d_ > .0025)]
        if len(X_):
            for L in SK.lines: G = G[abs(poly_dist(G, L)[0]) > .0125]
            G = np.vstack([G, X_])
    if mirror_a0:                                  # keep the middle line clean
        G = G[(G[:, 0] < 1e-9) | (G[:, 0] > step * .45)]
    pts = np.vstack([P, G]); r = delaunay_2d_cdt([V((float(x), float(y))) for x, y in pts], E, [], 0, 1e-7); V2 = A([tuple(v) for v in r[0]]); T = [f for f in r[2] if len(f) == 3]; cen = A([V2[list(f)].mean(0) for f in T]); ok = inside(cen, loops[0])
    for h in loops[1:]: ok &= ~inside(cen, h)
    X, N = SK.place(V2, lift_(V2)); T = [f for f, o in zip(T, ok) if o]; a, b, c_ = [X[[f[i] for f in T]] for i in range(3)]; fn = np.cross(b - a, c_ - a); nn = N[[f[0] for f in T]]; flip = (fn * nn).sum(1) < 0; T = [tuple(f[::-1]) if x else tuple(f) for f, x in zip(T, flip)]
    vs = [tuple(x) for x in X]; fs = list(T); orig = {o: i for i, ol in enumerate(r[3]) for o in ol}; c = 0; ar = np.linalg.norm(fn, axis=1)
    for p, Nn, B, w, mid, mit, fl in rim:
        n = len(p); base = [orig.get(c + i, None) for i in range(n)]; c += n; Xb = A([vs[i] for i in base]); rows = [base]; fl = np.broadcast_to(fl, (n,)); prof = [(roll * math.sin(t), -roll * (1 - math.cos(t))) for t in (math.pi / 6, math.pi / 3, math.pi / 2)] + [(roll, -roll - fl * .5), (roll, -roll - fl)]
        if np.max(fl) <= 0: continue
        for u, d in prof:
            ix = list(range(len(vs), len(vs) + n)); vs += [tuple(x + b * u * m + q * d_ * rise) for x, b, q, m, d_ in zip(Xb, B, Nn, mit, np.broadcast_to(d, (n,)))]; rows.append(ix)
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                if (w[i] and w[j]) or (mid[i] and mid[j]): continue
                f = (r0[i], r0[j], r1[j], r1[i]); x = A([vs[q] for q in f]); nrm = np.cross(x[1] - x[0], x[3] - x[0]); want = B[i] + Nn[i] * .3 * rise; fs.append(f if nrm @ want > 0 else f[::-1])
    if mirror_a0:
        n = len(vs); va = A(vs); mp = [i if abs(va[i, 0]) < 1e-6 else n + i for i in range(n)]; vs += [(-x, y, z) for x, y, z in vs]; fs += [tuple(mp[i] for i in f[::-1]) for f in fs]
    o = new(name, vs, fs, material)
    if matfn:
        o.data.materials.append(mat(matfn[1])); 
        for f in o.data.polygons:
            if matfn[0](f.center): f.material_index = 1
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
def both(pid, *o, smooth=50):
    o = join(list(o)) if len(o) > 1 else o[0]; m = mirror(o, pid + '_x'); part(pid + '_l', o, smooth=smooth); part(pid + '_r', m, smooth=smooth)

# ------------------------------------------------------------------ the panels
lid_line = cat(c_e[:iLF + 1], c_lid[::-1][::-1])                                                                       # hood front corner .. lid front inner
hood_ln = cat(A([c_e[-1]]), c_e[::-1][:len(c_e) - iLF], c_lid, c_s[iLR:], c_cowl)
hood = panel('hood', hood_ln, mirror_a0=True, fl_at=lambda q: np.where(abs(poly_dist(q, c_cowl)[0]) < .004, .003, FL)); part('bd_hood_skin', hood, smooth=50)
lid_ln = cat(c_lid, c_s[:iLR + 1][::-1], c_e[:iLF + 1]); both('bd_lid', panel('lid', lid_ln))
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
part('bd_bumper_cover_f', nose, mouth_duct(), smooth=50)
blk = (lambda c: c[2] < SILL - .0055 and .3 < c[1] < 2.05, 'black_paint')
fen = cat(c_s, seg(HR, DFT), c_df, seg(DFB, c_low[jf]), c_low[:jf + 1][::-1], seg(low_f, RF), c_af[::-1], c_cf[:iNB + 1], c_nose[::-1]); both('bd_wing_f', panel('fender', fen, matfn=blk, fl_at=lambda q: np.where(abs(poly_dist(q, c_df)[0]) < .004, .0025, FL)))      # short return beside the door, whose front edge swings in behind it
hnd = slot(K.OPENINGS['handle']['centre'], .118, .034); door_ln = cat(c_df, c_sill[i1:i2 + 1], c_dr[::-1], c_belt[::-1]); both('bd_door_skin', panel('door', door_ln, [hnd]))
sill = cat(c_sill[i1:i2 + 1], c_sill[i2:i4 + 1], seg(RR_, low_r), c_low[jf:][::-1], seg(c_low[jf], DFB)); wl = c_sill[i2:i4 + 1]
both('bd_sill', panel('sill', sill, weld=[wl], material='black_paint'))
quarter = cat(c_dr, wl, c_ar, c_sm[:iTK + 1], c_tkb[::-1], arc(iTB, iTL, False), c_ts[::-1], c_ditch, c_deck[:iDT + 1][::-1])
fl_ = panel('quarter_l', quarter, [fuel], weld=[wl, c_ditch]); fr_ = mirror(panel('quarter_r', quarter, [slot((.60, 2.40, float(K.top_z(.60, 2.40))), .02, .02)], weld=[wl, c_ditch]), 'qr'); part('bd_quarter_l', fl_, smooth=50); part('bd_quarter_r', fr_, smooth=50)
near_te = lambda q: np.where(abs(poly_dist(q, c_te)[0]) < .004, .0035, FL)      # short returns where the boot lid's front edge swings forward
part('bd_rear_deck', panel('deck', cat(A([c_te[-1]]), c_te[::-1], c_ditch, c_deck[iDT:]), mirror_a0=True, weld=[c_ditch], fl_at=near_te), smooth=50)
trunk_ln = cat(A([c_te[-1]]), c_te[::-1], c_ts, arc(iTL, iTB, True), c_tkb, c_sm[iTK:])
def boot_place(P, e=0): N = K.normals(P[:, 0], P[:, 1]); return K.surf(P[:, 0], P[:, 1]) + N * (disp_boot(P) + e)[:, None], N
BOOT = Skin(K.surf, K.normals, boot_place, [c_step, c_rec], [[-.004, 0, .0017, .0034, .005, .009], [-.0075, -.004, -.002, 0, .002, .004, .0075]])
_b = K.OPENINGS['brake_light']; _bz = _b['centre'][2]; bl = [A(q) for q in np.stack([[.0874 - .019 + .019 * math.cos(t), .019 * math.sin(t)] for t in np.linspace(math.pi / 2, -math.pi / 2, 15)])]; bl = _zx([0] + [q[0] for q in bl] + [0], [_bz + .019] + [_bz + q[1] for q in bl] + [_bz - .019]); bl[[0, -1], 0] = 0
# the lamp slot crosses the middle: the lid's half outline goes round it
_o = trunk_ln; trunk_sl = np.vstack([_o, bl[::-1]]) if _o[-1, 1] > _o[0, 1] else np.vstack([_o, bl])
# openings for the number plate lamps in the side walls of the recess
pl_hole = _zx([.171, .186, .186, .171], [.641, .641, .675, .675]); pl_open = _zx([.155, .215, .215, .155], [.604, .604, .699, .699])
part('bd_trunk_skin', panel('trunk', trunk_sl, [pl_hole], hole_flange=.002, fl_at=near_te, mirror_a0=True, sk=BOOT), smooth=50)
part('bd_fuel_door', panel('fuel', fuel, gap=.0015), smooth=50)

# ------------------------------------------------------------------ small helpers for the parts behind the skin
def top(x, y, d=0): p = A([x, y, K.top_z(x, y)]); return V(p - d * K.normal_at([abs(p)])[0] * [np.sign(x) if x else 1, 1, 1])
def sidep(yz): yz = A(yz, float); return par(np.stack([K.half_width(yz[:, 0], yz[:, 1]), yz[:, 0], yz[:, 1]], 1))
def poly(P, r=.02): return flat(round_poly([tuple(p) for p in P], r))
def flat(q):                       # outline given as (x, y) seen from above -> the skin's plane
    q = A(q, float); x = abs(q[:, 0]); o = par(np.stack([x, q[:, 1], K.top_z(x, q[:, 1])], 1)); o[:, 0] *= np.where(q[:, 0] < 0, -1, 1); return o
def ell(c, ra, rb, n=28): t = np.linspace(0, 2 * np.pi, n, endpoint=False); return flat(np.stack([c[0] + ra * np.cos(t), c[1] + rb * np.sin(t)], 1))
def sdist(P, q): return np.where(inside(P, q), 1, -1) * abs(poly_dist(P, np.vstack([q, q[:1]]))[0])
def rib_lift(pockets, depth, lo=.003, deep=.8, keep=()):
    """Depth of a stamped inner frame under the skin: contact at the rim, deep ribs, shallow pockets."""
    def f(P, loops):
        o = loops[0]; e = np.vstack([o, o[:1]]); d = np.full(len(P), 9.)
        for a, b in zip(e, e[1:]):
            if a[0] < 1e-6 and b[0] < 1e-6: continue
            w = b - a; t = np.clip(((P - a) @ w) / (w @ w), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * w, axis=1))
        D = depth * ss((d - .004) / .016)
        for q in pockets: D = D * (1 - deep * ss((sdist(P, q) + .005) / .013))
        for L, r in keep: D = D * ss((abs(poly_dist(P, L)[0]) - r) / .014)
        return -(lo + D)
    return f
def strip(rows, material, name='strip', thick=0):
    n = len(rows[0]); o = new(name, [tuple(p) for r in rows for p in r], [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)], material)
    if thick: mod(o, 'SOLIDIFY', thickness=thick, offset=0); apply(o)
    fix_normals(o); return o
def full(r): r = np.asarray(r); return np.vstack([r[::-1], (r * [-1, 1, 1])[1:]])      # half row, middle first -> whole row
def frame3(p, dn):               # place and axes on the skin at p with the 'along' direction dn: along, up, out
    n = V(K.normal_at([p])[0]); u = V(dn); u = (u - n * u.dot(n)).normalized(); return V(p), u, n.cross(u), n
X_, Y_, Z_ = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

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
def rb_place(P, e=0): N = rb_norm(P[:, 0], P[:, 1]); return rb_surf(P[:, 0], P[:, 1]) + N * np.broadcast_to(e, (len(P),))[:, None], N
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
def beam(plan, z0, z1, depth, material, crown=.010):
    """Hat-shaped beam along a plan line [(x, y)] (its front face), running across the whole car."""
    P = A(plan); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([T[:, 1], -T[:, 0]], 1); n *= np.sign((n * (P - [0, 1.2])).sum(1))[:, None]; H = z1 - z0; secs = []
    prof = [(0, .12), (crown * .4, .16), (crown * .4, .38), (-.012, .43), (-.012, .57), (crown * .4, .62), (crown * .4, .84), (0, .88), (-.006, .97), (-.02, 1), (-depth, 1), (-depth, .93), (-depth, .07), (-depth, 0), (-.02, 0), (-.006, .03)]
    for p, m in zip(P, n): secs.append([(p[0] + m[0] * u, p[1] + m[1] * u, z0 + H * v) for u, v in prof])
    return loft(secs, material)
xs = np.linspace(-.60, .60, 41); part('bd_beam_f', beam([(x, float(K.front_y(abs(x), .47)) + .024) for x in xs], .418, .512, .062, 'black_plastic'), smooth=40)
stay = lambda s: join([box((s * .25, -.660, .465), (.075, .085, .080), 'steel_dark', .004), box((s * .25, -.618, .470), (.120, .006, .110), 'steel_dark', .002)] + [bolt((s * .25 + dx, -.621, .470 + dz), (0, -1, 0), .008, .02) for dx in (-.048, .048) for dz in (-.038, .038)])
part('bd_beam_stay_f_l', stay(1)); part('bd_beam_stay_f_r', stay(-1))
_rx = rb_surf(np.linspace(0, LB, 200), .10); pl = [(x, float(np.interp(abs(x), _rx[:, 0], _rx[:, 1])) - .026) for x in np.linspace(-.56, .56, 41)]
part('bd_beam_r', beam(pl, .405, .493, .062, 'black_paint'), smooth=40)
sr = lambda s: join([box((s * .332, 3.000, .470), (.085, .058, .075), 'steel_dark', .004), box((s * .332, 2.976, .500), (.125, .006, .130), 'steel_dark', .002), box((s * .332, 3.008, .512), (.095, .040, .004), 'zinc_yellow', .001)] + [bolt((s * .332 + dx, 2.979, .500 + dz), (0, 1, 0), .010, .025) for dx in (-.050, .050) for dz in (-.045, .045)])
part('bd_beam_stay_r_l', sr(1)); part('bd_beam_stay_r_r', sr(-1))
sm = K.CURVES['seam_r'][::-1][:96][::5].copy(); sm[0, 0] = 0; nn = sm * [1, 1, 0] - [0, 2.2, 0]; nn /= np.linalg.norm(nn, axis=1)[:, None]; r0 = sm - nn * .004 - [0, 0, .010]; r1 = sm - nn * .028 - [0, 0, .010]; r2 = r1 - [0, 0, .014]
part('bd_retainer_r', strip([full(r0), full(r1), full(r2)], 'zinc', thick=.0015), *[bolt(tuple((p + q) / 2 * [s, 1, 1] + [0, 0, .001]), (0, 0, 1), .006, .014, 'zinc') for p, q in zip(r0[2::4], r1[2::4]) for s in (1, -1)])

# ------------------------------------------------------------------ bonnet: inner frame, hinges, latch, prop, buffers
f_ = lambda b: .10 + .43 * (b + .46); w_ = .033
HP = [poly([(-f_(-.41) + w_, -.41), (f_(-.41) - w_, -.41), (f_(-.20) - w_, -.20), (-f_(-.20) + w_, -.20)]), poly([(-f_(-.14) + w_, -.14), (f_(-.14) - w_, -.14), (f_(.075) - w_, .075), (-f_(.075) + w_, .075)], .03)]
HP += [poly([(.022, .12), (f_(.12) - w_, .12), (f_(.215) - w_, .215), (.022, .215)]), poly([(.022, .25), (f_(.25) - w_, .25), (f_(.36) - w_, .36), (.022, .36)]), poly([(f_(-.45) + w_, -.46), (.300, -.46), (.300, -.27), (f_(-.27) + w_, -.27)], .025), poly([(f_(-.14) + w_, -.145), (.535, -.145), (.550, .08), (f_(.08) + w_, .08)], .03), poly([(f_(.125) + w_, .125), (.550, .125), (.545, .30), (f_(.24) + w_, .24)], .025)]
hol = [ell((.245, -.335), .030, .022), ell((.235, -.425), .040, .016), ell((.565, -.03), .007, .022), ell((.568, .20), .007, .022)]
hol += [ell((.254, .388), .014, .014)]                     # washer nozzle
_pc_ = lambda q: par(np.stack([A(q)[:, 0], A(q)[:, 1], K.top_z(A(q)[:, 0], A(q)[:, 1])], 1)); rl = 0
def hood_low(P, l):                # stays high over the wiper motor, along the washer hoses, at the lamp linkage's knob and along the cowl seal
    f = rib_lift(HP, .021, keep=[(c_lid, .030)])(P, l); w = ss((sdist(P, WM) + .008) / .012)
    for L, r in ((HS1, .013), (HS2, .013), (KN, .014), (c_cowl, .034), (NZ, .018), (WC, .024)): w = np.maximum(w, 1 - ss((abs(poly_dist(P, L)[0]) - r) / .010))
    return -.003 + (f + .003) * (1 - w)
WM = poly([(.370, .296), (.522, .296), (.522, .402), (.370, .402)], .012); HS1 = _pc_([(0, .354), (.15, .355), (.26, .360), (.46, .359), (.54, .372), (.58, .386), (.622, .415)]); HS2 = _pc_([(.584, .13), (.592, .225), (.601, .31), (.608, .42)]); KN = _pc_([(.330, -.388), (.330, -.372)]); NZ = _pc_([(.254, .36), (.254, .395)]); WC = _pc_([(.410, .432), (.470, .432)])      # WC: the wiper crank's end in mid-sweep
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
part('bd_nose_shield', strip(sh, 'black_plastic', thick=.002), smooth=40)

# ------------------------------------------------------------------ boot lid: frame, hinges, bars, latch, lock
g_ = lambda b: .13 + .27 * (2.90 - b) / .40; TP = [poly([(.016, 2.545), (g_(2.545) - .03, 2.545), (g_(2.86) - .03, 2.86), (.016, 2.86)], .025), poly([(.405, 2.58), (.415, 2.87), (g_(2.87) + .03, 2.87)], .02), np.vstack([_zx([0, .15, .16, .16, .15, 0], [.735, .735, .725, .60, .59, .59]) * [s, 1] for s in (1, -1)][:1])]
bl_in = _zx([0, .06, .108, .114, .114, .108, .06, 0], [.816, .816, .816, .809, .775, .769, .769, .769]); bl_in[[0, -1], 0] = 0; trunk_in_ln = np.vstack([_o, bl_in[::-1]]) if _o[-1, 1] > _o[0, 1] else np.vstack([_o, bl_in])      # wider than the slot: the lamp housing passes
part('bd_trunk_frame', panel('trunk_in', trunk_in_ln, [pl_open, ell((.45, 2.70), .007, .022), ell((.10, 2.475), .024, .008), ell((.22, 2.485), .024, .008)], gap=.014, roll=.001, flange=0, hole_flange=0, step=.0085, sk=PLAIN, mirror_a0=True, lift=lambda P, l: rib_lift(TP, .020)(P, l) - .015 * ss((P[:, 1] - 2.90) / .06)), smooth=60)
TAX = K.HINGES['trunk']['at']
def thinge():
    e = V((.475, 2.515, K.top_z(.475, 2.515) - .024)); pv = V((.475, TAX[1], TAX[2])); p = smooth_path([e + V((0, .10, -.004)), e, e + V((0, -.040, -.018)), e + V((0, -.055, -.060)), pv + V((0, .055, -.045)), pv + V((0, .012, -.022)), pv], 6); return join([tube(p, .0085, 'paint', 14), box(tuple(e + V((0, .055, -.004))), (.030, .095, .005), 'paint', .0015), ring(pv, X_, .012, .0055, .024, 'paint')] + [bolt(tuple(e + V((0, y, -.0065))), (0, 0, -1), .006, .012) for y in (.025, .085)])
both('bd_trunk_hinge', thinge()); both('bd_trunk_hinge_base', box((.475, TAX[1] - .002, TAX[2] - .018), (.052, .040, .004), 'paint', .001), box((.452, TAX[1], TAX[2] - .004), (.003, .034, .032), 'paint', .001), box((.498, TAX[1], TAX[2] - .004), (.003, .034, .032), 'paint', .001), cyl((.448, TAX[1], TAX[2]), (.502, TAX[1], TAX[2]), .0052, 'steel', 16))
def tbar(s):
    y = TAX[1] + .010 + (.010 if s > 0 else 0); z = TAX[2] - .032 - (.012 if s > 0 else 0); return tube(fillet_path([(s * .468, y + .040, z + .012), (s * .468, y + .006, z - .006), (s * .455, y, z), (-s * .440, y, z), (-s * .440, y + .012, z - .050), (-s * .470, y + .012, z - .050)], .008), .0032, 'steel_dark', 12)
part('bd_trunk_bar_l', tbar(1)); part('bd_trunk_bar_r', tbar(-1)); part('bd_trunk_bar_clip', box((0, TAX[1] + .015, TAX[2] - .038), (.014, .022, .030), 'white_plastic', .003))
LT = V((0, 2.952, .690)); part('bd_trunk_latch', plate(round_poly([(-.032, -.040), (.032, -.040), (.032, .034), (.010, .034), (.010, .004), (-.010, .004), (-.010, .034), (-.032, .034)], .004), .003, LT, X_, Z_, material='zinc_yellow'), plate(round_poly([(-.024, -.020), (.018, -.020), (.018, -.012), (-.010, -.006), (-.010, .010), (-.024, .010)], .003), .005, LT - Y_ * .005, X_, Z_, material='steel_dark'), cyl(LT + V((-.018, -.010, -.004)), LT + V((-.018, .003, -.004)), .005, 'steel', 14), spring(LT + V((.022, -.006, -.030)), LT + V((.022, -.006, .010)), .005, .0011, 9), *[bolt(LT + V((x, .0015, -.030)), (0, 1, 0), .006, .012) for x in (-.022, .022)])
zt = K.top_z(0, 2.90) - .026; part('bd_trunk_striker', tube(fillet_path([(-.013, 2.952, zt), (-.013, 2.952, .690), (.013, 2.952, .690), (.013, 2.952, zt)], .006), .0042, 'zinc_yellow', 14), plate(round_poly([(-.034, -.018), (.034, -.018), (.034, .018), (-.034, .018)], .008), .003, (0, 2.944, zt), X_, Y_, material='zinc_yellow'), *[bolt((x, 2.944, zt - .0015), (0, 0, -1), .006, .012) for x in (-.025, .025)])
yk = float(K.rear_y(.262, .665)); nk = V(K.normal_at([(.262, yk, .665)])[0] * [-1, 1, 1]); pk = V((-.262, yk, .665)) - nk * .008; part('bd_trunk_lock', cyl(pk - nk * .040, pk + nk * .0015, .011, 'chrome', 32, bevel=.0008), ring(pk + nk * .001, nk, .0145, .0105, .003, 'black_plastic'), box(pk + nk * .0018, (.0014, .001, .0085), 'black_paint', 0), box(pk - nk * .042, (.030, .004, .012), 'zinc_yellow', .001))
part('bd_trunk_lock_rod', tube(fillet_path([pk - nk * .044 + V((.010, 0, 0)), pk + V((.030, -.060, .004)), (-.040, 2.944, .668), (-.024, 2.944, .672)], .008), .0018, 'zinc', 10))
both('bd_trunk_buffer', lathe([(0, .008), (.004, .010), (.012, .0095), (.017, .006), (.0175, 0)], (.445, 2.90, K.top_z(.445, 2.90) - .024), (0, 0, -1), 24, 'rubber'))

# ------------------------------------------------------------------ headlight lids: frame; fuel door: pocket, hinge, catch
both('bd_lid_frame', panel('lid_in', lid_ln, gap=.006, roll=.0005, flange=0, sk=PLAIN, step=.007, lift=rib_lift([poly([(.385, -.475), (.560, -.485), (.560, -.262), (.375, -.262)], .02)], .0030, lo=.0012, deep=.9)))
F0 = K.surf(fuel[::4, 0], fuel[::4, 1]); FN = K.normals(fuel[::4, 0], fuel[::4, 1]); fc = F0.mean(0); fn = FN.mean(0); fn /= np.linalg.norm(fn)
hole = fc - fn * .047; _c = A([.612, 2.493, .790]) - hole; hole = hole + _c - fn * (_c @ fn); ang = np.arctan2((F0 - fc)[:, 1], (F0 - fc)[:, 0]); u1 = np.cross([0, 1, 0], fn); u1 /= np.linalg.norm(u1); u1 *= np.sign(u1[0]); u2 = np.cross(fn, u1); u2 *= np.sign(u2[1]); rg = lambda r, d: hole + r * (np.cos(ang)[:, None] * u1 + np.sin(ang)[:, None] * u2) - fn * d
rows = [F0 + (F0 - fc) * .03 - FN * .0145, F0 + (F0 - fc) * -.03 - FN * .0145, F0 + (F0 - fc) * -.05 - fn * .032, F0 + (F0 - fc) * -.14 - fn * .046, rg(.043, 0), rg(.037, .001), rg(.037, .005)]
part('bd_fuel_pocket', strip([np.vstack([r, r[:1]]) for r in rows], 'paint'), smooth=40)
p0 = V(F0[F0[:, 1].argmin()]) + V((0, .010, -.012)); part('bd_fuel_hinge', cyl(p0 + V((-.022, 0, -.004)), p0 + V((.022, 0, -.004)), .0030, 'steel', 14), loft([[tuple(V(p) + V(q)) for q in ((-.017, 0, -.0015), (.017, 0, -.0015), (.017, 0, .0015), (-.017, 0, .0015))] for p in smooth_path([p0 + V((0, 0, -.004)), p0 + V((0, .010, -.014)), p0 + V((0, .026, -.002)), p0 + V((0, .046, .004))], 5)], 'paint'))
pl_ = V(F0[F0[:, 1].argmax()]) + V((0, -.012, -.022)); part('bd_fuel_catch', cyl(pl_ + V((0, .030, 0)), pl_, .0035, 'white_plastic', 16), cyl(pl_ + V((0, .034, 0)), pl_ + V((0, .012, 0)), .008, 'black_plastic', 18), box(pl_ + V((0, -.008, .008)), (.012, .003, .018), 'zinc', .0008))

# ------------------------------------------------------------------ doors
def x_in(z): return np.interp(z, [.25, .35, .50, .68, .76, .82], [.700, .698, .695, .692, .676, .664])
def door_depth(P): X, N = K.surf(P[:, 0], P[:, 1]), K.normals(P[:, 0], P[:, 1]); return np.maximum((X[:, 0] - x_in(X[:, 2])) / np.maximum(N[:, 0], .6), .012)
circ = lambda y, z, r, n=28: sidep([(y + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])
rect = lambda y0, y1, z0, z1, r=.018: sidep(round_poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r))
dho = [circ(.858, .435, .066), rect(1.02, 1.26, .455, .665, .03), rect(1.40, 1.60, .44, .60, .03), rect(1.36, 1.52, .705, .735, .012), rect(.80, .90, .69, .72, .012), circ(1.32, .36, .016), circ(.74, .52, .014), circ(1.63, .36, .014)]
both('bd_door_shell', panel('door_in', door_ln, dho, gap=.013, roll=.007, flange=.03, hole_flange=.004, step=.011, bstep=.009, sk=PLAIN, lift=lambda P, l: -door_depth(P), fl_at=lambda q: np.maximum(door_depth(q) - .010, .004), rise=-1))
def dbeam():
    S = []
    for y in np.linspace(.70, 1.665, 26):
        z = .435 + .030 * (y - .70); q = []
        for u, d in ((-.062, .020), (-.040, .020), (-.030, .044), (-.010, .044), (0, .022), (.010, .044), (.030, .044), (.040, .020), (.062, .020), (.062, .0185), (.041, .0185), (.031, .0425), (.0095, .0425), (0, .0205), (-.0095, .0425), (-.031, .0425), (-.041, .0185), (-.062, .0185)): q.append((float(K.half_width(y, z + u)) - d - .004, y, z + u))
        S.append(q)
    return loft(S, 'paint')
both('bd_door_beam', dbeam(), smooth=30)
HX, HY = K.HINGES['door_l']['at'][:2]; HZ = (.360, .610)
def dh(z): return join([cyl((HX, HY, z - .030), (HX, HY, z + .030), .0055, 'steel', 18), box((.669, HY + .030, z), (.007, .080, .072), 'paint', .002), box((.715, HY - .006, z), (.092, .007, .034), 'paint', .002), ring((HX, HY, z), Z_, .0115, .0055, .034, 'paint')] + [bolt((.6725, HY + .030 + dy, z + dz), (1, 0, 0), .008, .012) for dy, dz in ((-.018, .022), (.026, 0), (-.018, -.022))])
def dl(z): return join([ring((HX, HY, z + dz), Z_, .0115, .0055, .012, 'paint') for dz in (.0235, -.0235)] + [box((HX - .012, HY + .018, z + dz), (.007, .032, .012), 'paint', .0015) for dz in (.0235, -.0235)] + [box((HX - .022, HY + .036, z), (.052, .006, .070), 'paint', .002)] + [bolt((HX - .024, HY + .033, z + dz), (0, -1, 0), .008, .012) for dz in (.010, -.010)])
for k, z in (('low', HZ[0]), ('up', HZ[1])): both('bd_door_hinge_body_' + k, dh(z)); both('bd_door_hinge_leaf_' + k, dl(z))
both('bd_door_check', box((.700, HY + .055, .487), (.005, .170, .018), 'zinc', .002), ring((.700, HY - .032, .487), Z_, .008, .003, .020, 'zinc'), box((.700, HY + .138, .487), (.016, .008, .030), 'rubber', .003))
yl = float(np.interp(-.640, -K.CURVES['door_r'][:, 2], K.CURVES['door_r'][:, 1])) - .022; LZ = .640
both('bd_door_latch', box((.742, yl - .008, LZ), (.060, .016, .086), 'zinc', .003), box((.728, yl - .028, LZ), (.030, .030, .070), 'black_plastic', .004), plate(round_poly([(-.020, -.014), (.018, -.014), (.018, -.005), (-.006, -.005), (-.006, .006), (.018, .006), (.018, .016), (-.020, .016)], .003), .006, (.742, yl + .002, LZ), X_, Z_, material='steel_dark'), *[bolt((.742 + dx, yl, LZ + dz), (0, 1, 0), .006, .012, 'zinc') for dx, dz in ((-.022, .034), (.022, .034), (-.022, -.034))])
both('bd_door_striker', cyl((.752, yl + .024, LZ), (.728, yl + .024, LZ), .0045, 'zinc', 16), box((.724, yl + .030, LZ), (.006, .048, .044), 'zinc', .002), *[bolt((.727, yl + .034, LZ + dz), (1, 0, 0), .008, .014, 'zinc') for dz in (.015, -.015)])
hc_, hu, hv, hn = frame3(K.surf(*par(K.OPENINGS['handle']['centre'])[0]), (0, 1, 0)); hv = hv if hv.z > 0 else -hv
stad = lambda w, h, n=14: [((w - h) / 2 * s + h / 2 * math.cos(t), h / 2 * math.sin(t)) for s, a in ((1, -math.pi / 2), (-1, math.pi / 2)) for t in np.linspace(a, a + math.pi, n)]
hp = lambda q, d: [tuple(hc_ + hu * a + hv * b + hn * d) for a, b in q]
esc = loft([hp(stad(.1275, .0435), -.0005), hp(stad(.1270, .0430), .0022), hp(stad(.1235, .0395), .0042), hp(stad(.1155, .0315), .0040), hp(stad(.1120, .0280), .0018), hp(stad(.1080, .0240), -.010), hp(stad(.0980, .0180), -.021), hp(stad(.0700, .0060), -.0235)], 'chrome')
lev = loft([[tuple(hc_ + hu * (a - .0165) + hv * b * s + hn * d) for a, b in round_poly([(-.031, -.0135), (.029, -.0135), (.029, .0135), (-.031, .0135)], .004)] for s, d in ((.80, -.0150), (1, -.0100), (1, .0015), (.93, .0050), (.70, .0064), (.30, .0068))], 'chrome')
both('bd_door_handle', esc, smooth=60); both('bd_door_handle_lever', lev, cyl(hc_ - hu * .046 - hv * .011 - hn * .008, hc_ - hu * .046 + hv * .011 - hn * .008, .0025, 'steel', 12), smooth=50)
kc = hc_ + hu * .041; both('bd_door_lock', cyl(kc - hn * .030, kc + hn * .0008, .0092, 'chrome', 28, bevel=.0006), plate([(-.0042, -.0007), (.0042, -.0007), (.0042, .0007), (-.0042, .0007)], .0006, kc + hn * .0009, hu, hv, material='black_paint', bevel=0))
both('bd_door_handle_rod', tube(fillet_path([hc_ - hn * .026, hc_ - hn * .034 + V((0, .030, -.010)), (.744, yl - .030, LZ + .046), (.738, yl - .026, LZ + .030)], .006), .0018, 'zinc', 10), tube(fillet_path([kc - hn * .030, kc - hn * .036 + V((0, .010, -.012)), (.732, yl - .040, LZ + .040), (.730, yl - .034, LZ + .024)], .006), .0018, 'zinc', 10))

# ------------------------------------------------------------------ windscreen frame, cowl grille
res = lambda p, n: K._res(np.asarray(p, float), n); PV, PF = np.polynomial.polynomial.polyval, np.polynomial.polynomial.polyfit
ws, hdr, apo = [K.CURVES[k] for k in ('ws', 'hdr', 'apo')]; sm3 = lambda c, k: np.stack([PV(np.linspace(0, 1, 60), PF(np.linspace(0, 1, len(c)), c[:, i], k)) for i in range(3)], 1)
def half_edge(c, k): xf = np.r_[c[:, 0], 0]; f = [PF(c[:, 0] ** 2, c[:, i], k) for i in (1, 2)]; x = np.linspace(c[0, 0], 0, 60); return np.stack([x, PV(x * x, f[0]), PV(x * x, f[1])], 1)       # even in x: level in the middle
ic = abs(ws[:, 0] - .515).argmin(); Wa = sm3(res(ws[:ic + 1], 80), 3); Wh = half_edge(ws[ic:], 2); Ea = sm3(res(apo[::-1], 80), 3); Eh = half_edge(hdr[hdr[:, 0] < .545], 2)
def corner(a, h, r):              # two edges joined with a rounded corner: cut both back and bridge by a cubic
    la = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; lh = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1))]; a1 = a[la < la[-1] - r]; h1 = h[lh > r]; ta, th = a1[-1] - a1[-3], h1[2] - h1[0]; ta /= np.linalg.norm(ta); th /= np.linalg.norm(th); L = np.linalg.norm(h1[0] - a1[-1]) * .5; t = np.linspace(0, 1, 26)[:, None]; p0, p1, p2, p3 = a1[-1], a1[-1] + ta * L, h1[0] - th * L, h1[0]; return res(a1, 40), ((1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t * t * (1 - t) * p2 + t ** 3 * p3)[1:-1], res(h1, 40)
Wp, Ep = [np.vstack(corner(a, h, r)) for a, h, r in ((Wa, Wh, .035), (Ea, Eh, .045))]
ext = lambda c, L: np.vstack([c[0] + (c[0] - c[4]) / np.linalg.norm(c[0] - c[4]) * L, c]); Wp, Ep = ext(Wp, .045), ext(Ep, .045)
T = np.gradient((Wp + Ep) / 2, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; D_ = Ep - Wp; wd = np.linalg.norm(D_, axis=1); D_ /= wd[:, None]; Nn = np.cross(T, D_); Nn /= np.linalg.norm(Nn, axis=1)[:, None]; Nn *= np.where(Nn[:, 2:] + Nn[:, :1] * .8 > 0, 1, -1)
Nn = np.stack([np.convolve(np.pad(Nn[:, i], 4, mode='edge'), np.ones(9) / 9, 'valid') for i in range(3)], 1); Nn[-1, 0] = 0; Nn /= np.linalg.norm(Nn, axis=1)[:, None]; secs = []
for w, e, n, d, L in zip(Wp, Ep, Nn, D_, wd):
    q = [w - n * .018, w - n * .004, w + n * .001 + d * .002] + [w + d * L * t + n * (.0105 * math.sin(math.pi * t) ** .8 * min(1, L / .03) + .0015) for t in (.15, .32, .5, .68, .85)] + [e - d * .001 + n * .001, e + d * .0006 - n * .004, e - n * .016, e - d * .006 - n * .030, e - d * L * .55 - n * .036, w + d * .004 - n * .030]; secs.append([tuple(p) for p in q])
half = loft(secs, 'paint', cap=False); part('bd_ws_frame', seam_mid(join([half, mirror(half, 'wsm')])), smooth=50)
cw = np.vstack([K.CURVES['cowl'][::-1][::6], K.CURVES['cowl'][0]]); cw[0, 0] = 0; gx = cw[:, 0]; base = np.stack([gx, .492 + .235 * (gx / .69) ** 2.2, .812 + 0 * gx], 1); r1 = cw + A([0, .012, -.016]); r1[:, 1] = np.minimum(r1[:, 1], base[:, 1] - .012)
_mx = [0, .15, .3, .4, .5, .55, .6, .64, .67, .69]; lip = np.stack([gx, np.interp(gx, _mx, [.498, .506, .534, .566, .610, .636, .664, .690, .710, .724]), np.interp(gx, _mx, [.8545, .8535, .8485, .8435, .8375, .8335, .8295, .8255, .8230, .8210])], 1)      # lip up to the underside of glass's lower moulding
cowl_ = join([strip([full(r) for r in (cw + A([0, -.010, -.022]), r1, r1 * .35 + base * .65 + A([0, 0, -.004]), np.stack([gx, np.minimum(base[:, 1] + .012, lip[:, 1] - .004), base[:, 2] + .003], 1), lip - A([0, 0, 1]) * (lip[:, 2:] - .813), lip)], 'black_plastic', thick=.0025), *[box((x, .478 + .235 * (abs(x) / .69) ** 2.2, .826), (.0035, .022, .006), 'black_plastic_gloss', .0008, 2) for x in np.linspace(-.50, .50, 57)]])
def slot_tool(x, y0, y1, w, r=.014): return plate(round_poly([(x - w, y0), (x + w, y0), (x + w, y1), (x - w, y1)], r), .16, (0, 0, .82), (1, 0, 0), (0, 1, 0), bevel=0)
part('bd_cowl_grille', cut(cowl_, [slot_tool(.555, .540, .628, .036), slot_tool(.020, .400, .495, .036)]), smooth=50)                    # openings for the wiper pivots

# ------------------------------------------------------------------ badges
eb = A([0, float(K.front_y(0, .612)), .612]); bn = V((0, *K.normal_at([eb])[0][1:])).normalized(); bu = -X_; bv = bn.cross(bu); bv = bv if bv.z > 0 else -bv; bo = V(eb) + bn * .0015; EL = lambda a, b, n=48: [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
fl_o = round_poly([(-.0195, .0040), (-.0125, .0150), (.0125, .0150), (.0195, .0040), (.0050, -.0125), (.0035, -.0200), (-.0035, -.0200), (-.0050, -.0125)], [.006, .008, .008, .006, .004, .001, .001, .004]); part('bd_badge_nose', plate(EL(.0285, .0225), .003, bo, bu, bv, [EL(.0235, .0178)], 'chrome', .0010), plate(fl_o, .003, bo, bu, bv, [EL(.0078, .0068, 28)], 'chrome', .0010))
def tailbadge(s, x, z): y = float(K.rear_y(abs(x), z)); n = V(K.normal_at([(abs(x), y, z)])[0] * [np.sign(x), 1, 1]); u = -X_; u = (u - n * u.dot(n)).normalized(); v = n.cross(u); return V((x, y, z)) + n * s, u, (v if v.z > 0 else -v), n
o, u, v, n = tailbadge(BADGE + .0015, .271, .592); part('bd_badge_miata', plate(round_poly([(-.0485, -.0140), (.0485, -.0140), (.0485, .0140), (-.0485, .0140)], .003), .003, o, u, v, material='chrome', bevel=.0008), text('Miata', o + n * .0016 + v * .0035, .0250, (u + v * .05).normalized(), (v + u * .30).normalized(), .0003, 'paint'), text('Mazda MX-5', o + n * .0016 - v * .0098, .0068, u, v, .0003, 'paint'))
o, u, v, n = tailbadge(BADGE + .0012, -.285, .598); tx = text('mazda', (0, 0, 0), .030, X_, Y_, .0013, 'chrome'); mx = max(abs(q.co.x) for q in tx.data.vertices); tx.data.transform(Matrix.Translation(o) @ Matrix((u, v, n)).transposed().to_4x4() @ Matrix.Diagonal((.045 / mx, 1, 1, 1)))
for q in tx.data.vertices: p = q.co; q.co.y += float(K.rear_y(abs(p.x), p.z)) - (o.y - n.y * (BADGE + .0012) - (n.x * (p.x - o.x) + n.z * (p.z - o.z)) / n.y)
part('bd_badge_mazda', tx)
export('body')
