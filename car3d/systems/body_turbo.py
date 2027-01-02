# Outside of the Mazdaspeed car of 2004-05, run by body_nb.py: lip under the nose, lip and dark insert under the tail, wing on the boot lid, letters. Shapes read from photos of one car; the wing, the rear lip and the letters with solved cameras in four of them (wing within about 8 mm, lip within about 5 mm), the front lip after one straight photo with a solved camera (within about 8 mm seen from the front; how far it stands out is an estimate).
b_ = K.CURVES['bot_f']; b_ = b_[np.argsort(b_[:, 0])]
def lip_front():
    """Painted lip under the nose, from one straight photo with a solved camera: a rounded edge under the mouth, on each side a band that climbs between mouth and fog lamp to the height of the mouth's corner, outside it a wing that stands out below the lamp and rises to the wheel arch."""
    lo = mouth[int(mouth[:, 0].argmax()):][::-1]; T = np.gradient(lo, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; lo = lo + np.stack([T[:, 1], -T[:, 0]], 1) * .003; lo[0, 0] = 0      # the mouth's lower edge, middle to corner
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(lo, axis=0), axis=1))]; at = lambda q: np.stack([np.interp(q, l / l[-1], lo[:, i]) for i in (0, 1)], 1)
    front = lambda *p: nose_pts(A(p)); side = lambda *p: par([[float(K.half_width(y, z)), y, z] for y, z in p])
    up = np.vstack([at(np.linspace(0, .93, 12)), front((.440, .3765), (.480, .3780), (.512, .3765), (.5175, .3650), (.503, .3400), (.4895, .3130), (.478, .2880), (.487, .2730), (.530, .2690), (.580, .2670), (.630, .2660)), side((-.520, .2680), (-.480, .2740), (-.440, .2840), (-.400, .2980), (-.366, .3160))])
    yb = lambda *x: [float(np.interp(v, b_[:, 0], b_[:, 1])) for v in x]; xs = [0, .035, .07, .105, .14, .175, .21, .245, .28, .315, .35, .385, .412, .426, .438, .450, .460, .470, .480, .495, .530, .580, .630]
    e = b_[:b_[:, 0].argmax() + 1]; base = A([[x, y, float(np.interp(x, e[:, 0], e[:, 2]))] for x, y in zip(xs, yb(*xs))] + [[float(K.half_width(y, .226)), y, .222 + dz] for y, dz in ((-.520, .0), (-.480, .004), (-.440, .012), (-.400, .024), (-.366, .040))])
    assert len(up) == len(base), (len(up), len(base)); dn = par(base); k = np.arange(len(up)); s = np.linspace(0, k[-1], 210); wv = np.exp(-.5 * (np.arange(-8, 9) / 3.2) ** 2); wv /= wv.sum(); soft = lambda q: np.stack([np.convolve(np.r_[2 * q[0, i] - q[8:0:-1, i], q[:, i], 2 * q[-1, i] - q[-2:-10:-1, i]], wv, 'valid') for i in range(q.shape[1])], 1); G = lambda q: soft(np.stack([np.interp(s, k, q[:, i]) for i in range(q.shape[1])], 1)); U, D = G(up), G(dn); U[0, 0] = D[0, 0] = 0
    H = G(A([[.0010, .0022, .0060, .0120, .0180, .0210, .0200]] * 11 + [[.0010, .0060, .0100, .0130, .0170, .0215, .0200]] + [[.0010, .0080, .0115, .0140, .0175, .0220, .0205]] * 5 + [[.0010, .0050, .0100, .0170, .0220, .0250, .0230]] + [[.0010, .0040, .0150, .0270, .0300, .0305, .0270]] * 8 + [[.0010, .0030, .0090, .0160, .0185, .0190, .0170]] * 2))
    tk = [0, .05, .20, .45, .70, .92, 1]; R = []
    for t in (0, .02, .05, .09, .14, .20, .28, .36, .45, .54, .62, .70, .78, .86, .92, .96, 1):
        q = U + (D - U) * t; q[:, 0] = np.maximum(q[:, 0], 0); h = A([np.interp(t, tk, r) for r in H]); N = K.normals(q[:, 0], q[:, 1]); N[:, 2] *= .35; N /= np.linalg.norm(N, axis=1)[:, None]; R.append(K.surf(q[:, 0], q[:, 1]) + N * h[:, None] - A([0, 0, .011]) * max(0, (t - .60) / .40) ** 1.5)
    for h, z in ((.012, -.0135), (.002, -.0120), (-.008, -.0060), (-.010, .0020)): R.append(K.surf(D[:, 0], D[:, 1]) + N * h + A([0, 0, z]))
    for r in R: r[0, 0] = 0
    return strip([full(r) for r in R], 'paint', thick=.002)
part('bd_lip_front', lip_front(), smooth=40)
# --- lip under the tail: one painted edge from wheel to wheel, 26 mm above the cover's lower edge, and a dark insert below it between the corners
_bx = K.CURVES['bot_r']; _bx = _bx[_bx[:, 1] > 2.62]; _bx = _bx[np.argsort(_bx[:, 0])]
def tail_plan():
    """Stations from the wheel opening to the middle: points of the skin at z .335, their outward directions, the distance x of the same station on the cover's lower edge and its height."""
    x = np.linspace(0, .62, 200); P = np.stack([x, K.rear_y(x, x * 0 + .335)], 1); y = np.linspace(P[-1, 1], 2.642, 160)[1:]; P = np.vstack([P, np.stack([K.half_width(y, y * 0 + .335), y], 1)]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, l[-1], 150); P = np.stack([np.interp(u, l, P[:, i]) for i in (0, 1)], 1)
    P = np.vstack([(P * [-1, 1])[8:0:-1], P]); w = np.ones(7) / 7; Q = P.copy(); Q[3:-3] = np.stack([np.convolve(P[:, i], w, 'valid') for i in (0, 1)], 1); T = np.gradient(Q, axis=0)[8:]; P = Q[8:]; P[0, 0] = 0; T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([-T[:, 1], T[:, 0]], 1); n *= np.sign((n * (P - [0, 2.2])).sum(1))[:, None]; n[0] = (0, 1)
    k = np.array([np.linalg.norm(_bx[:, :2] - q, axis=1).argmin() for q in P]); k = np.maximum.accumulate(k); return P[::-1], n[::-1], _bx[k, 0][::-1], _bx[k, 2][::-1]
_P, _N, _xb, _zb = tail_plan()
def even(v, w=5):
    """Takes the small steps out of a row of values along the stations."""
    k = np.exp(-.5 * (np.arange(-3 * w, 3 * w + 1) / w) ** 2); k /= k.sum(); n = 3 * w; return np.convolve(np.r_[2 * v[0] - v[n:0:-1], v, v[-2:-n - 2:-1]], k, 'valid')
_xb, _zb = even(_xb), even(_zb); _xb[-1] = 0; STATIONS = (_P, _N, _xb, _zb)
def on_tail(off, z, S=None):
    """Points off metres outside the cover at height z; below the cover's lower edge its face is continued straight down. S: other stations (points, directions, x and height of the cover's edge)."""
    _P, _N, _xb, _zb = S or STATIONS; z = np.broadcast_to(np.asarray(z, float), _xb.shape); zz = np.maximum(z, np.where(_xb < .69, _zb + .004, np.minimum(_zb + .004, .262))); d = np.zeros(len(zz))
    for _ in range(4): p = np.c_[_P + _N * d[:, None], zz]; a = K.param(p); q, m = K.surf(*a), K.normals(*a); d = d + ((q - p) * m).sum(1) / np.maximum((m[:, :2] * _N).sum(1), .3)      # to the face at this very height
    o = np.c_[_P + _N * (d + off)[:, None], z]; o[-1, 0] = 0; return o
_zc = np.interp(_xb, [0, .27, .41, .53, .60, .65, .67, .685, .70, .735], [.354, .353, .350, .345, .340, .328, .318, .308, .309, .318]); _px = _P[:, 0]; _zc = even(_zc); _cor = ss((_px - .532) / .043)      # height of the painted edge; 0 over the insert, 1 in the corners
_zl = even(np.minimum(np.interp(_xb, [.57, .60, .65, .665, .68, .70, .735], [.280, .275, .264, .255, .234, .238, .250]), _zb - .004))
def lip_rear():
    e = lambda a, b: a * (1 - _cor) + b * _cor; zb = e(.3275, _zl); R = [(.0006, _zc + .012), (.0035, _zc + .0065), (.0085, _zc + .0025), (.0100, _zc - .001), (.0095, _zc - .005), (e(.0060, .0075), _zc * .5 + zb * .5), (e(.0035, .0035), zb + .0025), (e(.0030, .0010), zb), (e(.0014, -.012), zb - e(.0012, .002))]
    return strip([full(on_tail(o, z)[::-1]) for o, z in R], 'paint', thick=.002)
def pipe_arch(x):
    """Lower edge of the insert over the tail pipe (car's right): from the insert's lower edge beside the tip up to 7 mm under the painted edge, and along that down the painted corner. Read from three photos, within about 6 mm."""
    return .288 + (.3205 - .288) * ss((x - .466) / .032)
def insert_rear():
    """Dark lower piece: two upright ribs beside the silencer (photos from below and from behind: narrow under the painted edge, about 45 mm wide at the lower edge, steep outside, flatter towards the middle; how far they stand out is an estimate), its ends run up under the painted corners; on the right an arch over the tail pipe, its edge turned in like the lower edge."""
    def half(right):
        t = np.arange(len(_px)); v = np.linspace(t[0], t[-1], 4 * (len(t) - 1) + 1); q = np.interp(v, t, _px); u = np.unique(np.r_[t, v[((q > .190) & (q < .275)) | (right & (q > .455) & (q < .580))]])      # closer stations at the ribs and the arch
        at = lambda a: np.interp(u, t, a) if a.ndim == 1 else np.stack([np.interp(u, t, a[:, i]) for i in range(a.shape[1])], 1); S = tuple(at(a) for a in STATIONS); px, zl, zb = at(_px), at(_zl), S[3]
        k = px < .572; up = ss((px - .530) / .044); cor = ss((px - .532) / .043); edge = even(np.minimum(.3275 * (1 - cor) + zl * cor - .007, np.maximum(zb, .3292 - 9.2 * (px - .495) ** 2) - .005), 2)      # edge: 7 mm under the painted lip and 5 mm under the notch that the cover has over the tail pipe
        def rib(h):
            s_ = np.clip((.3225 - h) / .031, 0, 1); d = px - .243; return ss(1 - np.where(d > 0, d / (.007 + .009 * s_), -d / (.011 + .022 * s_))) * s_ ** .8
        def z(h):
            q = h * (1 - up) + (zl + .003 + (h - .288) * .35) * up
            q = q - .005 * rib(h)
            if not right: return q
            lo, hi = (c * (1 - up) + (zl + .003 + (c - .288) * .35) * up for c in (.288, .3262)); a = np.maximum(lo, np.minimum(pipe_arch(px), edge)); a = np.minimum(a, hi - .0015); return a + (q - lo) * (hi - a) / (hi - lo)
        w = ss((px - .462) / .022) if right else 0 * px; out = lambda o, h: np.where(z(h) > zb - .003, np.maximum(o, .0010), o)      # never into the cover
        rows = [(.0008, .0008, .3262), (.0024, .0018, .3225), (.0016, .0016, .3150), (-.002, .0010, .306), (-.0060, .0006, .2990), (-.012, .0002, .2915), (-.018, -.0030, .2880), (-.040, -.016 + .006 * cor, .2890 if right else .2915)]      # offsets along the lower edge, in the arch, heights: the arch ends in a level shelf 16 mm deep that stays below the cover's own turned-in edge
        rows = [(a + .011 * rib(h) * (a > -.03), b, h) for a, b, h in rows]
        return [on_tail(a * (1 - w) + b * w if right else out(a, h), z(h), S)[k][::-1] for a, b, h in rows]
    return strip([np.vstack([l[::-1], (r * [-1, 1, 1])[1:]]) for l, r in zip(half(False), half(True))], 'black_plastic', thick=.002)
part('bd_lip_rear', lip_rear(), insert_rear(), smooth=40)
# --- wing: seen from four sides its trailing edge, its front edge on the lid and its foot above the letters are smooth curves over the whole width, 1.24 m
def wing():
    """Low wing that moves with the lid. It lies on the lid, its ends stand over the quarters with a gap of 5 mm; an arch in its rear face leaves the high brake lamp free."""
    XW = .622; pl = lambda c, a: sum(k * (a / .6293) ** e for k, e in zip(c, (0, 2, 4, 8))); sk = lambda q, o: (lambda P: P + K.normal_at(P) * o)(K.nearest(A([q], float)))[0]
    a = np.r_[np.linspace(0, .064, 7), .066 + .0292 * np.sin(np.linspace(.15, 1, 12) * math.pi / 2), np.linspace(.11, .56, 32), XW - .062 * (1 - np.sin(np.linspace(.12, 1, 14) * math.pi / 2))]; S = []
    for x in a:      # the half on the car's left; the other one is its mirror image
        b = x; T = A([x, pl((3.048, -.1387, .0343, -.101), b), pl((.8550, -.0443, -.0044, -.0099), b)]); yf = pl((2.8965, -.0829, -.0118, 0), b); gap = .0010 + .0045 * ss((b - .497) / .010)
        F = sk((x, yf, float(K.top_z(b, yf))), .0010 + gap * .5); zr = pl((.792, -.0527, .0325, 0), b); R0 = A([x, float(K.rear_y(b, zr)), zr]); nt = (1 - min(max((b - .066) / .029, 0), 1) ** 2.5) ** .4; R = R0 + [0, gap + .0006, 0]
        t = max((R[2] - .8225) / (R[2] - T[2]), 0) * nt; Rb = R + (T - R) * t; z2 = zr + .004 + (.8245 - zr - .004) * nt; fr = A([x, float(K.rear_y(b, z2)), z2]); fs = A([x, yf, float(K.top_z(b, yf))])
        top = [F + (T - F) * q + Z_ * (.0035 * math.sin(math.pi * q)) for q in (.12, .28, .46, .64, .80, .92)]; top = [A([x, q[1], max(q[2], float(K.top_z(b, q[1])) + gap + .001)]) if q[1] < 2.96 else A(q) for q in top]
        edge = [T + [0, -.0015, 0], T + [0, 0, -.0030], T + [0, -.0004, -.0075]]; face = [edge[-1] + (Rb - edge[-1]) * .5 - A([0, .0015, 0]), Rb]
        under = [sk(fr + (fs - fr) * q + A([0, .3, 1.]) * .012 * math.sin(math.pi * q), gap) for q in (0, .1, .22, .45, .7, .93)]; s = np.array([F] + top + edge + face + under); s[:, 0] = x
        if b > XW - .062: e = math.sqrt(max(1 - ((b - XW + .062) / .0625) ** 2, 0)); c = s.mean(0); m = .75 + .25 * e; s[:, 1] = c[1] + (s[:, 1] - c[1]) * (.25 + .75 * e) ; s[:, 2] = c[2] + (s[:, 2] - c[2]) * (.30 + .70 * e)
        S.append([tuple(q) for q in s])
    return loft([[(-q[0], q[1], q[2]) for q in s] for s in S[:0:-1]] + S, 'paint')
part('bd_trunk_spoiler', wing(), smooth=40)
def lid_letters(t, x, z, w, h, slant):
    """Letters bent round the boot lid: x, z their middle, w and h the size of the whole word; they read from the car's left to its right."""
    o = text(t, (0, 0, 0), .02, (1, 0, 0), (0, 1, 0), .0011, 'steel'); q = np.array([v.co[:] for v in o.data.vertices]); lo, hi = q.min(0), q.max(0); b = (q[:, 1] - (lo[1] + hi[1]) / 2) * h / (hi[1] - lo[1]); a = (q[:, 0] - (lo[0] + hi[0]) / 2) * (w - h * slant) / (hi[0] - lo[0]) + b * slant; X, Zz = x - a, z + b
    P = np.stack([X, K.rear_y(abs(X), Zz), Zz], 1); n = K.normal_at(P * [np.sign(x), 1, 1]); n[:, 0] *= np.sign(x); P = P + n * (q[:, 2] - lo[2] + .0004)[:, None]
    for v, p_ in zip(o.data.vertices, P): v.co = p_
    fix_normals(o); return o
part('bd_badge_miata', lid_letters('MX-5', .330, .7440, .135, .0175, .45)); part('bd_badge_mazda', lid_letters('MAZDASPEED', -.330, .7445, .165, .0170, .12))
