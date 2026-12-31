# Outside of the Mazdaspeed car of 2004-05, run by body_nb.py: lip under the nose, lip and dark insert under the tail, wing on the boot lid, letters. Shapes read from eight photos of one car; sizes are estimates.
b_ = K.CURVES['bot_f']; b_ = b_[np.argsort(b_[:, 0])]
def lip_front():
    """Painted lip under the nose: about 19 mm further forward, a fin on each side that runs up to the corner of the mouth."""
    e = b_[b_[:, 0] < .752]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]; u = np.linspace(0, l[-1], 90); e = np.stack([np.interp(u, l, e[:, i]) for i in range(3)], 1); T = np.gradient(e[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([T[:, 1], -T[:, 0]], 1); R = [[] for _ in range(9)]
    for (x, y, z), m in zip(e, n):
        fin = math.exp(-((x - .475) / .050) ** 2); zt = .250 + .034 * fin + .010 * float(ss((x - .60) / .10)); ys = float(K.front_y(x, zt)) if x < .66 else None; end = float(ss((x - .700) / .045)); o = .019 * (1 - .6 * end)
        top_ = A([x, ys, zt]) if ys is not None and abs(ys - y) < .06 else A([x + m[0] * .012, y + m[1] * .012, zt]); base = A([x, y, z])
        P = [top_ + A([m[0], m[1], 0]) * .0008, top_ + A([m[0], m[1], 0]) * .0040 - A([0, 0, .004]), base + A([m[0], m[1], 0]) * (o * .75 + .012 + .006 * fin) + A([0, 0, .006]), base + A([m[0], m[1], 0]) * (o + .014) + A([0, 0, -.012]), base + A([m[0], m[1], 0]) * (o + .014) + A([0, 0, -.022]), base + A([m[0], m[1], 0]) * (o + .008) + A([0, 0, -.028]), base + A([m[0], m[1], 0]) * .004 + A([0, 0, -.026]), base - A([m[0], m[1], 0]) * .010 + A([0, 0, -.018]), base - A([m[0], m[1], 0]) * .012 + A([0, 0, -.006])]
        for r, q in zip(R, P): r.append(q)
    R = [np.array(r) for r in R]
    for r in R: r[0, 0] = 0
    return strip([full(r) for r in R], 'paint', thick=.002)
part('bd_lip_front', lip_front(), smooth=40)
r_ = K.CURVES['bot_r']; r_ = r_[(r_[:, 1] > 2.62)]; r_ = r_[np.argsort(r_[:, 0])] if r_[0, 0] > r_[-1, 0] else r_
def tail_line(x0, x1, k=70):
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r_, axis=0), axis=1))]; u = np.linspace(0, l[-1], 400); e = np.stack([np.interp(u, l, r_[:, i]) for i in range(3)], 1); e = e[(e[:, 0] >= x0) & (e[:, 0] <= x1)]; i = np.linspace(0, len(e) - 1, k).astype(int); e = e[i]; T = np.gradient(e[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([T[:, 1], -T[:, 0]], 1); n *= np.sign((n * (e[:, :2] - [0, 2.2])).sum(1))[:, None]; return e, np.c_[n, n[:, 0] * 0]
def lip_rear(s):
    """The painted corners: the lower edge swells out and ends beside the dark insert, on the right with room for the pipe."""
    e, n = tail_line(.40 if s > 0 else .57, 1); t = np.linspace(0, 1, len(e))[:, None]; w = np.minimum(1, t / .12) ** .7; z = A([[0, 0, 1.]])
    return strip([(q) * [s, 1, 1] for q in (e + n * .0045 + z * .062, e + n * (.0060 + .004 * w) + z * .050, e + n * (.008 + .011 * w) + z * .010, e + n * (.008 + .011 * w) - z * .010, e + n * .006 - z * .018 * w, e - n * .010 - z * .012 * w)], 'paint', thick=.002)
def insert_rear():      # dark lower piece between the corners, with two upright steps
    e, n = tail_line(0, .43); e2, n2 = tail_line(0, .43); e = np.vstack([e[::-1] * [-1, 1, 1], e2[1:]]); n = np.vstack([n[::-1] * [-1, 1, 1], n2[1:]]); z = A([[0, 0, 1.]]); f = sum(np.exp(-((e[:, 0] - c) / .018) ** 4) for c in (-.235, .235))[:, None] * .006
    return strip([e + n * .0035 + z * .034, e + n * (.007 + f) + z * .030, e + n * (.004 + f) - z * .020, e - n * (.006 - f) - z * .038, e - n * .020 - z * .040], 'black_plastic', thick=.002)
part('bd_lip_rear', lip_rear(1), lip_rear(-1), insert_rear(), smooth=40)
def wing():
    """Low wing on the edge of the lid: it grows out of the lid in front, ends in a lip behind and runs out at both sides; the high brake lamp stays free below it."""
    xs_ = np.linspace(0, .42, 60); ed = np.array([max((y for y in np.linspace(2.90, 3.10, 201) if float(K.top_z(q, y)) > float(K.top_z(q, 2.90)) - .012), default=2.98) for q in xs_]); pf = np.polyfit(xs_ ** 2, ed, 3)      # the lid's rear edge as one smooth line
    S = []
    for x in np.linspace(-.418, .418, 97):
        a = abs(x); yr = float(np.polyval(pf, a * a)); k = 1 - ss((a - .325) / .095); h = .004 + .026 * float(k); y0, y1 = yr - .150 + .045 * (a / .418) ** 3, yr + .004 + .008 * float(k); t_ = lambda y: float(K.top_z(a, y)); zr = t_(yr - .030) - .004
        up = [(y0, t_(y0) + .0012)] + [(y0 + (y1 - y0) * q, t_(min(y0 + (y1 - y0) * q, yr - .030)) + .0012 + h * q ** 1.6) for q in (.2, .4, .6, .8, .94, 1)]; ze = up[-1][1]
        S.append([(x, y, z) for y, z in up + [(y1 + .001, ze - .0045), (y1 - .006, ze - .0085), (yr - .012, max(zr + .0035, ze - .016 - h * .3)), (yr - .030, zr + .0055), (yr - .060, t_(yr - .060) + .0008), (y0 + .02, t_(y0 + .02) + .0006)]])
    return loft(S, 'paint')
part('bd_trunk_spoiler', wing(), smooth=40)
def letters(s, x, z, h, w=1.):
    o, u, v, n = tailbadge(.0008, x, z); t = text(s, o + n * .0012, h, u, v, .0012, 'chrome'); return t
part('bd_badge_miata', letters('MX-5', .338, .611, .026)); part('bd_badge_mazda', letters('MAZDASPEED', -.338, .611, .021))
