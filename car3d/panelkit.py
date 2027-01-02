"""Tools with which the body scripts (systems/body.py, systems/body_nb.py) cut panels out of the measured skin: smooth curves in its plane, panels with rolled edges, stamped inner frames, small helpers."""
import numpy as np
from lib import *
import skin as K
from mathutils import Matrix, Vector as V
from mathutils.geometry import delaunay_2d_cdt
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

seg = lambda p, q, n=16: np.stack([p + (q - p) * t for t in np.linspace(0, 1, n)])

def poly_dist(P, L, closed=False):
    """Signed distance (in metres on the skin) from points P to the polyline L, + on the left of its direction."""
    a, d = L[:-1], np.diff(L, axis=0); l2 = np.maximum((d * d).sum(1), 1e-12); best = np.full(len(P), 1e9); sg = np.ones(len(P)); at = np.zeros(len(P))
    for s in range(0, len(P), 4000):
        p = P[s:s + 4000, None]; t = np.clip(((p - a) * d).sum(2) / l2, 0, 1); e = p - a - t[..., None] * d; D = (e ** 2).sum(2); i = D.argmin(1); r = np.arange(len(i)); best[s:s + 4000] = np.sqrt(D[r, i]); sg[s:s + 4000] = np.sign(d[i, 0] * e[r, i, 1] - d[i, 1] * e[r, i, 0]); at[s:s + 4000] = (i + t[r, i]) / len(a)
    return best * sg, at
ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))

# ------------------------------------------------------------------ cutting a panel
class Skin:
    """A surface over a plane whose two directions are close to metres: the body's skin or the rear bumper."""
    def __init__(s, surf, normals, place, lines, offs): s.surf, s.normals, s.place, s.lines, s.offs = surf, normals, place, lines, {id(l): o for l, o in zip(lines, offs)}
MAIN = SK = None; SILL = .279; TRUE_N = []      # the body script sets the surface and the height of the sill line
def resample(q, step, closed=True, tight=None):
    """Even points along a closed line of the plane; corners sharper than 25 degrees stay, and the points for which tight(q) is true."""
    q = np.asarray(q, float); q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]]; n = len(q); X = SK.surf(q[:, 0], q[:, 1]); d0 = q - np.roll(q, 1, 0); d1 = np.roll(q, -1, 0) - q; an = np.arccos(np.clip((d0 * d1).sum(1) / np.maximum(np.linalg.norm(d0, axis=1) * np.linalg.norm(d1, axis=1), 1e-12), -1, 1)); c = np.where((an > math.radians(25)) | (tight(q) if tight else False))[0]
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
def panel(name, outline, holes=(), step=.009, bstep=.0075, gap=GAP / 2, flange=FL, roll=ROLL, weld=(), mirror_a0=False, material='paint', matfn=None, lift=0, hole_flange=None, hole_gap=0, fl_at=None, rise=1, sk=None, offs=(), near_=.0025, tie=False, n_at=None, fine=(), hstep=.006, tight=None):
    """Cut a panel out of the skin. outline, holes: closed lines in the (a, b) plane. weld: lines along which the edge is not rolled and keeps no gap. mirror_a0: the panel crosses the middle of the car (outline runs from a=0 to a=0) and is mirrored. fine: sharp corners (point, second point on the leg that must keep its line; car coordinates) where the rolled edge grows thinner towards the tip, so that the two edges do not run through each other."""
    global SK
    SK = sk or MAIN; loops = []; vs = []; fs = []; rim = []; lift_ = (lambda P: lift(P, loops)) if callable(lift) else (lambda P: lift)
    for k, q0 in enumerate([outline] + list(holes)):
        q, cor = resample(q0, bstep if k == 0 else min(bstep, hstep), tight=tight if k == 0 else None); s = np.sign(area(q)); inward = -s if k == 0 else s        # out of the metal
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
        off = np.where(w | (mid & ~q_edge), 0, ((gap(q) if callable(gap) else gap) if k == 0 else hole_gap) + roll); thin = np.ones(len(q)); Xq = SK.surf(q[:, 0], q[:, 1])
        slid = []; gp = off - roll
        for c, c2 in (fine if k == 0 else ()):
            n_ = len(q); i = int(np.linalg.norm(Xq - c, axis=1).argmin()); e_ = -1 if np.linalg.norm(Xq[i - 3] - c2) < np.linalg.norm(Xq[(i + 3) % n_] - c2) else 1; u = [Xq[(i + j) % n_] - Xq[i] for j in (-3, 3)]; an_ = math.acos(np.clip(u[0] @ u[1] / np.linalg.norm(u[0]) / np.linalg.norm(u[1]), -1, 1)); hw = math.tan(an_ / 2) * np.linalg.norm(Xq - Xq[i], axis=1); t_ = np.clip((hw - .0003) / np.maximum(off, 1e-6) / 1.15, .10, 1); thin = np.minimum(thin, t_)
            o_ = [(i + e_ * j) % n_ for j in range(1, 9)]; s_ = (i - e_) % n_; slid.append((i, o_, q[i] + (q[s_] - q[i]) * min(.8, gp[o_[0]] / math.sin(an_) / np.linalg.norm(Xq[s_] - Xq[i]))))
        off = off * thin
        for i, o_, _ in slid: off[o_] = gp[o_] + roll * thin[o_]
        off = off * mit; p = q - dq * off[:, None]
        for i, o_, t_ in slid: p[i] = t_
        if mirror_a0: p[mid, 0] = 0; p[:, 0] = np.maximum(p[:, 0], 0); B[mid, 0] = 0
        fl = flange if k == 0 else (flange if hole_flange is None else hole_flange[k - 1] if isinstance(hole_flange, (list, tuple)) else hole_flange); loops.append(p); rim.append((p, N if n_at is None or k else n_at(q, N), B, w, mid, mit, fl if fl_at is None or k else fl_at(q), thin))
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
        ix_ = np.where(k_ & (d_ > near_))[0]; X_ = X_[ix_]
        if len(X_):
            for L in SK.lines: G = G[abs(poly_dist(G, L)[0]) > .0175]
            if tie: o_ = len(P) + len(G); row_ = np.repeat(np.arange(len(ext)), [len(e) for e in ext]); E = E + [(o_ + i, o_ + i + 1) for i in range(len(ix_) - 1) if ix_[i + 1] == ix_[i] + 1 and row_[ix_[i]] == row_[ix_[i + 1]]]      # edges along the rows: no triangle may bridge the ledge
            G = np.vstack([G, X_])
    if mirror_a0:                                  # keep the middle line clean
        G = G[(G[:, 0] < 1e-9) | (G[:, 0] > step * .45)]
    pts = np.vstack([P, G]); r = delaunay_2d_cdt([V((float(x), float(y))) for x, y in pts], E, [], 0, 1e-7); V2 = A([tuple(v) for v in r[0]]); T = [f for f in r[2] if len(f) == 3]; cen = A([V2[list(f)].mean(0) for f in T]); ok = inside(cen, loops[0])
    for h in loops[1:]: ok &= ~inside(cen, h)
    X, N = SK.place(V2, lift_(V2))
    if not callable(lift):       # the true normals of the surface at the points, for flat_normals
        f_ = lambda a, b: SK.place(np.stack([np.maximum(V2[:, 0] + a, 0) if mirror_a0 else V2[:, 0] + a, V2[:, 1] + b], 1), lift_(V2))[0]; h_ = 3e-4; tn = np.cross(f_(h_, 0) - f_(-h_, 0), f_(0, h_) - f_(0, -h_)); tn *= np.sign((tn * N).sum(1))[:, None]
        if mirror_a0: tn[X[:, 0] < 1e-6, 0] = 0
        TRUE_N.append((X.copy(), tn / np.maximum(np.linalg.norm(tn, axis=1), 1e-15)[:, None]))
    T = [f for f, o in zip(T, ok) if o]; a, b, c_ = [X[[f[i] for f in T]] for i in range(3)]; fn = np.cross(b - a, c_ - a); nn = N[[f[0] for f in T]]; flip = (fn * nn).sum(1) < 0; T = [tuple(f[::-1]) if x else tuple(f) for f, x in zip(T, flip)]
    vs = [tuple(x) for x in X]; fs = list(T); orig = {o: i for i, ol in enumerate(r[3]) for o in ol}; c = 0; ar = np.linalg.norm(fn, axis=1)
    for p, Nn, B, w, mid, mit, fl, thin in rim:
        n = len(p); base = [orig.get(c + i, None) for i in range(n)]; c += n; Xb = A([vs[i] for i in base]); rows = [base]; fl = np.broadcast_to(fl, (n,)); prof = [(roll * math.sin(t), -roll * (1 - math.cos(t))) for t in (math.pi / 6, math.pi / 3, math.pi / 2)] + [(roll, -roll - fl * .5), (roll, -roll - fl)]
        if np.max(fl) <= 0: continue
        for u, d in prof:
            d = np.broadcast_to(d, (n,)) + roll * (1 - thin) * min(1, -np.min(d) / roll) if thin.min() < 1 else d
            ix = list(range(len(vs), len(vs) + n)); vs += [tuple(x + b * u * m + q * d_ * rise) for x, b, q, m, d_ in zip(Xb, B, Nn, mit * thin, np.broadcast_to(d, (n,)))]; rows.append(ix)
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                if (w[i] and w[j]) or (mid[i] and mid[j]): continue
                f = (r0[i], r0[j], r1[j], r1[i]); x = A([vs[q] for q in f]); nrm = np.cross(x[1] - x[0], x[3] - x[0]); want = B[i] + Nn[i] * .3 * rise; fs.append(f if nrm @ want > 0 else f[::-1])
    if mirror_a0:
        n = len(vs); va = A(vs); mp = [i if abs(va[i, 0]) < 1e-6 else n + i for i in range(n)]; vs += [(-x, y, z) for x, y, z in vs]; fs += [tuple(mp[i] for i in f[::-1]) for f in fs]
    o = new(name, vs, fs, material)
    if matfn:
        bm = bmesh.new(); bm.from_mesh(o.data); fs_ = [f for f in bm.faces if .3 < f.calc_center_median().y < 2.05]; bmesh.ops.bisect_plane(bm, geom=list({v for f in fs_ for v in f.verts}) + list({e for f in fs_ for e in f.edges}) + fs_, plane_co=(0, 0, SILL - .0055), plane_no=(0, 0, 1), dist=1e-5); bm.to_mesh(o.data); bm.free()      # clean line between paint and black
        o.data.materials.append(mat(matfn[1])); 
        for f in o.data.polygons:
            if matfn[0](f.center): f.material_index = 1
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
def both(pid, *o, smooth=50):
    o = join(list(o)) if len(o) > 1 else o[0]; m = mirror(o, pid + '_x'); part(pid + '_l', o, smooth=smooth); part(pid + '_r', m, smooth=smooth)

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

def beam(plan, z0, z1, depth, material, crown=.010):
    """Hat-shaped beam along a plan line [(x, y)] (its front face), running across the whole car."""
    P = A(plan); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([T[:, 1], -T[:, 0]], 1); n *= np.sign((n * (P - [0, 1.2])).sum(1))[:, None]; H = z1 - z0; secs = []
    prof = [(0, .12), (crown * .4, .16), (crown * .4, .38), (-.012, .43), (-.012, .57), (crown * .4, .62), (crown * .4, .84), (0, .88), (-.006, .97), (-.02, 1), (-depth, 1), (-depth, .93), (-depth, .07), (-depth, 0), (-.02, 0), (-.006, .03)]
    for p, m in zip(P, n): secs.append([(p[0] + m[0] * u, p[1] + m[1] * u, z0 + H * v) for u, v in prof])
    return loft(secs, material)

# ------------------------------------------------------------------ windscreen frame and cowl grille, the same on both generations
def windscreen_frame():
    res = lambda p, n: K._res(np.asarray(p, float), n); ws, hdr, apo = [K.CURVES[k] for k in ('ws', 'hdr', 'apo')]
    def rows_of(c): i = (c[:, 0] * .62 + c[:, 2]).argmax() if 0 else np.where(c[:, 1] > c[:, 1].max() - .004)[0].min(); return i      # where the post turns into the header
    def even_rows(c, n1, n2): i = rows_of(c); return np.vstack([res(c[:i + 1], n1)[:-1], res(c[i:], n2)])
    Wp, Ep = even_rows(ws, 40, 44), even_rows(np.vstack([apo[::-1], hdr[1:]]), 40, 44)
    def slide(P, Q):                  # partner points on Q square to the band, so that the sections do not lean in the corner
        q = res(Q, 400); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; at = []
        for p, t in zip(P, T): e = q - p; l = np.linalg.norm(e, axis=1); at.append(s[(l + abs(e @ t) * 1.2).argmin()])
        at = np.maximum.accumulate(np.convolve(np.pad(A(at), 6, mode='edge'), np.ones(13) / 13, 'valid')); at[0] = 0; at[-1] = s[-1]; return np.stack([np.interp(at, s, q[:, k]) for k in range(3)], 1)
    Ep = slide(Wp, Ep); ext = lambda c, L: np.vstack([c[0] + (c[0] - c[3]) / np.linalg.norm(c[0] - c[3]) * L, c]); Wp, Ep = ext(Wp, .045), ext(Ep, .045)
    T = np.gradient((Wp + Ep) / 2, axis=0); T[-1] = (-1, 0, 0); T /= np.linalg.norm(T, axis=1)[:, None]; D_ = Ep - Wp; wd = np.linalg.norm(D_, axis=1); D_ /= wd[:, None]; Nn = np.cross(T, D_); Nn /= np.linalg.norm(Nn, axis=1)[:, None]; Nn *= np.where(Nn[:, 2:] + Nn[:, :1] * .8 > 0, 1, -1)
    Nn = np.stack([np.convolve(np.pad(Nn[:, i], 4, mode='edge'), np.ones(9) / 9, 'valid') for i in range(3)], 1); Nn[-1, 0] = 0; Nn /= np.linalg.norm(Nn, axis=1)[:, None]; D_[-1, 0] = 0
    _gu, _gv = [x.ravel() for x in np.meshgrid(np.linspace(0, 1.08, 220), np.linspace(-.12, 1.06, 260))]; _gs = K.WS(_gu, _gv); gn = None
    def over(p):
        nonlocal gn; i = int(((_gs - p) ** 2).sum(1).argmin()); gn = A(K.ws_normal(_gu[i], _gv[i]), float); return float((p - _gs[i]) @ gn)
    so, si = [], []; print('windscreen frame, width of the painted band', np.round(wd[[1, 20, 38, 44, 60, -1]], 4))
    for w, e, n, d, L, x in zip(Wp, Ep, Nn, D_, wd, np.linspace(0, 1, len(Wp))):
        cr = .0100 - .0040 * float(ss((x - .42) / .18)); arc_ = [(L * t, cr * (1 - abs(2 * t - 1) ** 2.3) + .0010) for t in (.05, .12, .22, .34, .46, .58, .70, .80, .89, .955)]      # one broad, rounded band
        q = [(-.0165, -.0125), (-.0165, -.0113), (-.0006, -.0113), (0, -.0104), (0, -.0010), (.0010, .0008)] + arc_ + [(L - .0004, .0004), (L + .0006, -.0020), (L, -.0100), (L - .0040, -.0170), (L - .0120, -.0240), (L * .58, -.0300), (L * .30, -.0290), (.0060, -.0220), (.0012, -.0140), (-.0006, -.0125)]
        c = [(.0014, -.0104), (.0012, -.0016)] + [(u * (1 - .0024 / L) + .0012, v - .0012) for u, v in arc_] + [(L - .0008, -.0022), (L - .0012, -.0098), (L - .0050, -.0161), (L - .0125, -.0228), (L * .58, -.0288), (L * .30, -.0278), (.0070, -.0212), (.0024, -.0136)]
        pt = lambda Q: [tuple(w + d * u + n * v) for u, v in Q]; h0 = over(w); so.append([tuple(A(p) + gn * min(0, h0 + v - over(A(p)))) if u < -.0001 else p for (u, v), p in zip(q, pt(q))]); si.append(pt(c))      # the flange under the glass follows the glass, also at the post's foot
    def tube_of(S, flip): m = len(S[0]); return [tuple(p) for r in S for p in r], [((i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k)[::-1 if flip else 1]) for i in range(len(S) - 1) for k in range(m)]
    def full_rows(S): return S + [[(-x, y, z) for x, y, z in r] for r in S[-2::-1]]
    frm_o, frm_i = loft(full_rows(so), 'paint'), loft(full_rows(si), 'paint'); return cut(frm_o, [frm_i])      # sheet box section, hollow
def wall_hole(o, c, n, r, sides=12):
    """Round hole in an open sheet (the solid cuts need closed bodies): the faces near c are divided along a polygon square to n, the piece inside goes."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); c, n = V(c), V(n).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); D = [u * math.cos(t) + v * math.sin(t) for t in np.linspace(0, TAU, sides, endpoint=False)]
    near = lambda f, d: (f.calc_center_median() - c).length < d and abs((f.calc_center_median() - c).dot(n)) < .003 and abs(f.normal.dot(n)) > .8
    for d in D:
        fs = [f for f in bm.faces if near(f, .024)]; bmesh.ops.bisect_plane(bm, geom=list({e for f in fs for e in f.edges}) + list({w for f in fs for w in f.verts}) + fs, plane_co=c + d * r, plane_no=d, dist=1e-7)
    gone = [f for f in bm.faces if near(f, r) and all((w.co - c).dot(d) < r + 1e-5 for w in f.verts for d in D)]; assert gone, 'no hole'; print('hole in the sheet', o.name, len(gone)); bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def cowl_shape(rows):
    """Closed cowl panel: close rows of points, sunk square to the shaft round the two wiper pivots and raised over the bonnet hinges. Returns the rows and the two pivots' places."""
    R = A(rows); n = len(R); R = np.stack([[R[min(int(t), n - 2)][j] + (R[min(int(t), n - 2) + 1][j] - R[min(int(t), n - 2)][j]) * (t - min(int(t), n - 2)) for j in range(R.shape[1])] for t in np.linspace(0, n - 1, (n - 1) * 5 + 1)])
    m = R.shape[1]; xs = np.unique(np.r_[np.linspace(0, R[0, -1, 0], 100), np.linspace(.515, .595, 33), np.linspace(0, .060, 25)]); xs = xs[np.r_[True, np.diff(xs) > 1e-9]]; xs = xs[np.r_[np.diff(xs) > .0012, True]]; xs[0] = 0; R = np.stack([np.stack([xs] + [np.interp(xs, r[:, 0], r[:, k]) for k in (1, 2)], 1) for r in R])
    for px, py, off in ((.555, .600, .466), (.020, .462, .539)):
        x, y = R[..., 0], R[..., 1]; rho = np.hypot((x - px) / .026, (y - py) / np.where(y < py, .019, .021)); w = 1 - ss((rho - 1) / .55); R[..., 2] += w * np.minimum((off + .4375 * y) / .899 - R[..., 2], 0)
    x, y = R[..., 0], R[..., 1]; w = ss((x - .586) / .014) * ss((y - .632) / .010) * ss((.700 - y) / .012); R[..., 2] += w * np.maximum(.8202 - R[..., 2], 0); return list(R)
def cowl_grille(closed=False):
    cw = np.vstack([K.CURVES['cowl'][::-1][::6], K.CURVES['cowl'][0]]); cw[0, 0] = 0; gx = cw[:, 0]; base = np.stack([gx, .492 + .235 * (gx / .69) ** 2.2, .812 + 0 * gx], 1); r1 = cw + A([0, .012, -.016]); r1[:, 1] = np.minimum(r1[:, 1], base[:, 1] - .012)
    _mx = [0, .15, .3, .4, .5, .55, .6, .64, .67, .69]; lip = np.stack([gx, np.interp(gx, _mx, [.498, .506, .534, .566, .610, .636, .664, .690, .710, .724]), np.interp(gx, _mx, [.8545, .8535, .8485, .8435, .8375, .8335, .8295, .8255, .8230, .8210])], 1)      # lip up to the underside of glass's lower moulding
    rows = (cw + A([0, -.010, -.022]), r1, r1 * .35 + base * .65 + A([0, 0, -.004]), np.stack([gx, np.minimum(base[:, 1] + .012, lip[:, 1] - .004), base[:, 2] + .003], 1), lip - A([0, 0, 1]) * (lip[:, 2:] - .813), lip); rows = cowl_shape(rows) if closed else rows
    top_ = strip([full(r) for r in rows], 'black_plastic', thick=.0025)
    if closed:      # round holes square to the shafts
        from susp_if import _cut
        ax = V((0, -.4375, .899)); top_ = _cut(top_, [cyl(V((x, y, z)) - ax * .03, V((x, y, z)) + ax * .03, .0108, seg=40) for x, y, z in ((.555, .5975, .8125), (.020, .4595, .8265))])
    cowl_ = join([top_, *[box((x, .478 + .235 * (abs(x) / .69) ** 2.2, .826), (.0035, .022, .006), 'black_plastic_gloss', .0008, 2) for x in np.linspace(-.50, .50, 57)]])
    def slot_tool(x, y0, y1, w, r=.014): return plate(round_poly([(x - w, y0), (x + w, y0), (x + w, y1), (x - w, y1)], r), .16, (0, 0, .82), (1, 0, 0), (0, 1, 0), bevel=0)
    if closed: return cowl_
    return cut(cowl_, [slot_tool(.555, .540, .628, .036), slot_tool(.020, .400, .495, .036)])                    # openings for the wiper pivots

# ------------------------------------------------------------------ door hinges, check, latch and striker, the same on both generations
def door_hardware(yl, LZ, seat=None, wall=.598, short=False):
    """yl: the door's rear edge at the latch's height LZ. seat: x of the post's painted face that the hinges stand on, if it is known. wall: y of the post's rear wall. short: plates that end before the thick front edge of the later door card."""
    HX, HY = K.HINGES['door_l']['at'][:2]; HZ = (.387, .610); HA = HX - .0120 + .2 * (.785 - HX)      # the leaf's plate stays on the door's edge wherever the pin is, its two arms reach out to the pin
    def dh(z): return join([cyl((HX, HY, z - .030), (HX, HY, z + .030), .0055, 'steel', 18), box((.669, HY + .030, z), (.007, .080, .072), 'paint', .002), box((.715, HY - .006, z), (.092, .007, .034), 'paint', .002), ring((HX, HY, z), Z_, .0115, .0055, .034, 'paint')] + [bolt((.6725, HY + .030 + dy, z + dz), (1, 0, 0), .008, .012) for dy, dz in ((-.018, .022), (.026, 0), (-.018, -.022))])
    if seat:          # thin plate on the post's face, its bolt heads clear of the shut door's card
        def dh(z): xo = HX - .002; return join([cyl((HX, HY, z - .030), (HX, HY, z + .030), .0055, 'steel', 18), box((seat + .0025, HY + (.006 if short else .030), z), (.005, .052 if short else .080, .072), 'paint', .0015), box(((seat + xo) / 2, HY - .006, z), (xo - seat, .007, .034), 'paint', .002), ring((HX, HY, z), Z_, .0115, .0055, .034, 'paint')] + [bolt((seat + .0050, HY + .030 + dy, z + dz), (1, 0, 0), .008, .012) for dy, dz in (((-.036, .023), (-.010, 0), (-.036, -.023)) if short else ((-.018, .022), (.026, 0), (-.018, -.022)))])
    def dl(z): return join([ring((HX, HY, z + dz), Z_, .0098, .0055, .012, 'paint') for dz in (.0235, -.0235)] + [box((HA, HY + .018, z + dz), (.007, .032, .012), 'paint', .0015) for dz in (.0235, -.0235)] + [box((.763, HY + .036, z), (.052, .006, .070), 'paint', .002)] + [bolt((.761, HY + .033, z + dz), (0, -1, 0), .008, .012) for dz in (.010, -.010)])
    for k, z in (('low', HZ[0]), ('up', HZ[1])): both('bd_door_hinge_body_' + k, dh(z)); both('bd_door_hinge_leaf_' + k, dl(z))
    both('bd_door_check', box((.700, HY + (.055 if short else -.001), .487), (.005, .170 if short else .058, .018), 'zinc', .002), ring((.700, HY - .032, .487), Z_, .008, .003, .020, 'zinc'), box((.700, HY + (.138 if short else .024), .487), (.016, .008, .030), 'rubber', .003), *([box((.700, wall + .0030, .487), (.034, .003, .046), 'zinc', .0008), *[box((.700, (wall + .0030 + HY - .020) / 2, .487 + dz), (.014, HY - .020 - wall - .0030, .0025), 'zinc', .0006) for dz in (.0115, -.0115)], cyl((.700, HY - .032, .472), (.700, HY - .032, .502), .0032, 'steel', 14), *[bolt((.700 + dx, wall + .0045, .487), (0, 1, 0), .006, .012, 'zinc') for dx in (-.0125, .0125)]] if seat else []))      # with its bracket on the post's rear face
    both('bd_door_latch', box((.742, yl - .008, LZ), (.060, .016, .086), 'zinc', .003), box((.728, yl - .028, LZ), (.030, .030, .070), 'black_plastic', .004), plate(round_poly([(-.020, -.014), (.018, -.014), (.018, -.005), (-.006, -.005), (-.006, .006), (.018, .006), (.018, .016), (-.020, .016)], .003), .006, (.742, yl + .002, LZ), X_, Z_, material='steel_dark'), *[bolt((.742 + dx, yl, LZ + dz), (0, 1, 0), .006, .012, 'zinc') for dx, dz in ((-.022, .034), (.022, .034), (-.022, -.034))])
    both('bd_door_striker', cyl((.752, yl + .024, LZ), (.728, yl + .024, LZ), .0045, 'zinc', 16), box((.724, yl + .030, LZ), (.006, .048, .044), 'zinc', .002), *[bolt((.727, yl + .034, LZ + dz), (1, 0, 0), .008, .014, 'zinc') for dz in (.015, -.015)])

# ------------------------------------------------------------------ pieces behind and on the skin that both generations have
def fuel_fittings(fuel):
    F0 = K.surf(fuel[::4, 0], fuel[::4, 1]); FN = K.normals(fuel[::4, 0], fuel[::4, 1]); fc = F0.mean(0); fn = FN.mean(0); fn /= np.linalg.norm(fn)
    hole = fc - fn * .047; _c = A([.612, 2.493, .790]) - hole; hole = hole + _c - fn * (_c @ fn); ang = np.arctan2((F0 - fc)[:, 1], (F0 - fc)[:, 0]); u1 = np.cross([0, 1, 0], fn); u1 /= np.linalg.norm(u1); u1 *= np.sign(u1[0]); u2 = np.cross(fn, u1); u2 *= np.sign(u2[1]); rg = lambda r, d: hole + r * (np.cos(ang)[:, None] * u1 + np.sin(ang)[:, None] * u2) - fn * d
    rows = [F0 + (F0 - fc) * .03 - FN * .0145, F0 + (F0 - fc) * -.03 - FN * .0145, F0 + (F0 - fc) * -.05 - fn * .032, F0 + (F0 - fc) * -.14 - fn * .046, rg(.043, 0), rg(.037, .001), rg(.037, .005)]
    part('bd_fuel_pocket', strip([np.vstack([r, r[:1]]) for r in rows], 'paint'), smooth=40)
    p0 = V(F0[F0[:, 1].argmin()]) + V((0, .010, -.012)); part('bd_fuel_hinge', cyl(p0 + V((-.022, 0, -.004)), p0 + V((.022, 0, -.004)), .0030, 'steel', 14), loft([[tuple(V(p) + V(q)) for q in ((-.017, 0, -.0015), (.017, 0, -.0015), (.017, 0, .0015), (-.017, 0, .0015))] for p in smooth_path([p0 + V((0, 0, -.004)), p0 + V((0, .010, -.014)), p0 + V((0, .026, -.005)), p0 + V((0, .046, -.0005))], 5)], 'paint'))
    pl_ = V(F0[F0[:, 1].argmax()]) + V((0, -.012, -.022)); part('bd_fuel_catch', cyl(pl_ + V((0, .030, 0)), pl_, .0035, 'white_plastic', 16), cyl(pl_ + V((0, .034, 0)), pl_ + V((0, .012, 0)), .008, 'black_plastic', 18), box(pl_ + V((0, -.008, .008)), (.012, .003, .018), 'zinc', .0008))
def hardtop_plate(DT_, TF_, knob=True):
    """Striker plate of the hardtop: chrome, on the seam between deck and quarter, from the top's rubber edge to the boot lid's corner."""
    ys, xs = np.linspace(2.314, 2.402, 14), np.linspace(-.0140, .0140, 6); mx = lambda y: float(np.interp(y, [DT_[1], TF_[1]], [DT_[0], TF_[0]])) - .0165; T_ = lambda x, y, d: tuple(top(x, y, -d)); g1 = [[T_(mx(y) + x * (1 - .25 * max(0, abs(y - 2.358) - .040) / .004), y, .0016 - .0010 * (abs(x) > .0135)) for x in xs] for y in ys]; g0 = [[T_(mx(y) + x, y, -.0004) for x in xs] for y in ys]
    pl_ = loft([a + b[::-1] for a, b in zip(g1, g0)], 'chrome'); b1 = [[T_(mx(y) + x, y, h) for x, h in ((.0142, -.0004), (.0142, .0012), (.0150, .0018), (.0172, .0016), (.0176, -.0004))] for y in ys]
    kn = V(top(mx(2.334), 2.334)); sn = V(top(mx(2.382), 2.382)); kz = V(K.normal_at([(mx(2.334), 2.334, 0)])[0]) if 0 else (V(top(mx(2.334), 2.334, -.01)) - kn).normalized(); sz = (V(top(mx(2.382), 2.382, -.01)) - sn).normalized()
    scr = lambda sn, sz: [lathe([(.0012, 0), (.0012, .0072), (.0021, .0070), (.0030, .0046), (.0034, 0)], sn, sz, 32, 'zinc'), box(sn + sz * .0033, (.0060, .0013, .0008), 'steel_dark', 0), box(sn + sz * .0033, (.0013, .0060, .0008), 'steel_dark', 0)]
    if not knob: return pl_, loft(b1, 'rubber'), *scr(kn, kz), *scr(sn, sz)      # from 1999: two flat screws
    kn_ = lathe([(.0010, 0), (.0010, .0088), (.0030, .0088), (.0042, .0070), (.0052, .0046), (.0110, .0040), (.0160, .0046), (.0185, .0068), (.0205, .0079), (.0232, .0079), (.0250, .0064), (.0256, 0)], kn, kz, 40, 'chrome')
    return pl_, loft(b1, 'rubber'), kn_, *scr(sn, sz)
TAIL_Y = None      # the body script may give a function (x, z) -> y of the finished rear cover, where that differs from the skin
def tail_y(x, z): return TAIL_Y(x, z) if TAIL_Y else K.rear_y(abs(A(x, float)), A(z, float))
def tailbadge(s, x, z):
    y = float(K.rear_y(abs(x), z)); n = V(K.normal_at([(abs(x), y, z)])[0] * [np.sign(x), 1, 1])
    if TAIL_Y:      # a stiff plate: it lies on the cover's highest places within its own size
        a, b = [q.ravel() for q in np.meshgrid(np.linspace(-.045, .045, 13), np.linspace(-.012, .012, 9))]; yy = A(TAIL_Y(x + a, z + b)); c = np.linalg.lstsq(np.stack([a, b, a * 0 + 1], 1), yy, rcond=None)[0]; y = float(c[2] + (yy - c[0] * a - c[1] * b - c[2]).max()); n = V((-c[0], 1, -c[1])).normalized()
    u = V((-n.y, n.x, 0)).normalized() if TAIL_Y else -X_; u = (u - n * u.dot(n)).normalized(); v = n.cross(u); return V((x, y, z)) + n * s, u, (v if v.z > 0 else -v), n
def miata_plate(x, z, off, ink='paint', line='Mazda MX-5', size=.0068, metal='chrome'):
    o, u, v, n = tailbadge(off, x, z); W_ = Matrix((u, v, n)).transposed().to_4x4(); W_.translation = o
    def placed(x, z=0., sq=1.): apply(x); x.data.transform(W_ @ Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((1, 1, sq, 1))); return x
    BR = [[(742, 797), (752, 775), (785, 758), (815, 759), (803, 790), (778, 829)], [(803, 790), (835, 763), (858, 762), (850, 790), (836, 819)], [(850, 790), (880, 775), (900, 785), (892, 812), (884, 834), (905, 836)], [(952, 802), (940, 824), (952, 837), (974, 830)], [(944, 785), (954, 780)], [(1012, 806), (988, 811), (975, 829), (993, 838), (1014, 815), (1014, 836), (1034, 832)], [(1060, 759), (1046, 800), (1040, 832), (1058, 838)], [(1026, 782), (1090, 772)], [(1116, 806), (1092, 811), (1080, 829), (1098, 838), (1121, 813), (1122, 834), (1160, 829)]]      # brush strokes of the script, after a straight close-up
    brush = [placed(tube(smooth_path([V(((a - 949) / 4800, (812 - b) / 4800, 0)) for a, b in q], 5) if len(q) > 2 else [V(((a - 949) / 4800, (812 - b) / 4800, 0)) for a, b in q], .00135, ink, 8), .0015, .30) for q in BR]
    return (plate(round_poly([(-.0485, -.0140), (.0485, -.0140), (.0485, .0140), (-.0485, .0140)], .003), .003, o, u, v, material=metal, bevel=.0008), *brush, text(line, o + n * .0016 - v * .0098 + u * .003, size, u, v, .0003, ink))
LETT = {'m': (1.75, [(0, 0), (0, 1), (1.75, 1), (1.75, 0), (1.35, 0), (1.35, .68), (1.08, .68), (1.08, 0), (.67, 0), (.67, .68), (.40, .68), (.40, 0)], [.03, .10, .26, .03, .03, .04, .04, .03, .03, .04, .04, .03], []),
        'a': (1.05, [(0, 0), (0, .62), (.64, .62), (.64, .75), (.04, .75), (.04, 1), (1.05, 1), (1.05, 0)], [.16, .16, .03, .03, .03, .06, .24, .03], [[(.34, .20), (.66, .20), (.66, .42), (.34, .42)]]),
        'z': (1.10, [(0, 0), (0, .28), (.52, .73), (.06, .73), (.06, 1), (1.10, 1), (1.10, .74), (.56, .27), (1.04, .27), (1.04, 0)], [.03, .04, .03, .03, .06, .05, .05, .03, .03, .05], []),
        'd': (1.10, [(0, 0), (0, 1), (1.10, 1), (1.10, 0)], [.03, .06, .32, .32], [[(.38, .26), (.72, .26), (.72, .74), (.38, .74)]])}
def maker_letters(x, z, off, LH=.0190):
    o, u, v, n = tailbadge(off, x, z)
    x0 = -(1.75 + 1.05 + 1.10 + 1.10 + 1.05 + 4 * .05) / 2; tx = []
    for c in 'mazda':
        w_, ol, r_, hl = LETT[c]; tx.append(plate(round_poly([((x0 + a) * LH, (b - .5) * LH) for a, b in ol], [q * LH for q in r_], 4), .0024, o + n * .0010, u, v, [[((x0 + a) * LH, (b - .5) * LH) for a, b in round_poly(h, .07, 4)] for h in hl], 'chrome', .0005)); x0 += w_ + .05
    tx = join(tx)
    for q in tx.data.vertices: p = q.co; q.co.y += float(tail_y(p.x, p.z)) - (o.y - n.y * (off) - (n.x * (p.x - o.x) + n.z * (p.z - o.z)) / n.y)
    return tx

# ------------------------------------------------------------------ normals
def flat_normals_all(ids):
    """Last step for the painted panels: the true normals of the surface instead of the averaged ones of the mesh."""
    from mathutils import kdtree
    XX, NN = [np.vstack([np.vstack([a[i], a[i] * [-1, 1, 1]]) for a in TRUE_N]) for i in (0, 1)]; KD = kdtree.KDTree(len(XX)); [KD.insert(tuple(x), i) for i, x in enumerate(XX)]; KD.balance()
    for k in ids: flat_normals(PARTS[k], KD, NN)
def flat_normals(o, KD_, NN_):
    """Large faces outweigh the small ones of the rolled edge, so that reflections run straight up to the gaps."""
    m = o.modifiers.new('w', 'WEIGHTED_NORMAL'); m.mode = 'FACE_AREA_WITH_ANGLE'; m.keep_sharp = True; m.weight = 50; bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=m.name)
    me = o.data; n = len(me.loops); cn = np.zeros(n * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); vi = np.zeros(n, int); me.loops.foreach_get('vertex_index', vi); fl = np.repeat(A([tuple(f.normal) for f in me.polygons]), [len(f.vertices) for f in me.polygons], 0); hit = [KD_.find(v.co) for v in me.vertices]; ok = A([h[2] < 3e-5 for h in hit]); tn = NN_[[h[1] for h in hit]]
    use = ok[vi] & ((fl * tn[vi]).sum(1) > .85); cn[use] = tn[vi][use]; print(o.name, 'true normals at', round(use.mean() * 100), '% of the corners'); me.normals_split_custom_set([tuple(v) for v in cn])
