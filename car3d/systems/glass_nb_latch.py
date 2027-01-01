# Top latches of the second generation (1999-2005), run from glass.py, whose names it uses: bracket with lock button, hollow lever, pulling loop and the striker block on the windscreen header.
# Shape from straight photos of loose latches and of a striker pair; place and direction from a photo of a shut roof and from the owner's manual: lock button to the rear, free end of the lever to the front, two bolts on the inner side, one on the outer.
# No photo carries a scale: the size follows from the bolt holes (M6 with clearance) and from the depth of the windscreen header, so lengths are good to about a tenth.
LK = .9e-3; LY = 1.272; LZ = 1.1340; LX = .440; LT = math.atan(2 * HZK * .440)      # size factor of the drawing below; rear edge; top of the bracket's face; middle of the lever; slope of the header across the car
def lp(u, v, h): return A((LX - v * LK, LY - u * LK, LZ - h))      # u forward from the rear edge, v to the middle of the car, h downward in metres
M_T = Matrix.Translation(V((LX, 0, LZ))) @ Matrix.Rotation(LT, 4, 'Y') @ Matrix.Translation(V((-LX, 0, -LZ)))
def tilt(o): o.data.transform(M_T); return o
def stadium(u0, u1, w, n=18, e=2.35):
    """Outline of the lever seen from below, widest in the middle, as (u, v)."""
    c, r = (u0 + u1) / 2, (u1 - u0) / 2; f = lambda t, a: math.copysign(abs(t) ** a, t); R = r - w; o = []
    for k in range(4 * n): t = TAU * (k + .5) / (4 * n); a, b = f(math.cos(t), 2 / e), f(math.sin(t), 2 / e); o.append((c + math.copysign(R, a) + w * a, b * w))
    return o
P0, R0, BAR = lp(54, 0, .0068), lp(34, 0, .0083), lp(92.7, 0, .0100)      # axle of the lever in the bracket; axle of the loop in the lever; bar of the loop. Shut, R0 lies just below the line P0-BAR: past the dead centre
def bracket():
    ol = round_poly([(0, -6), (7.4, -15), (25.8, -18.5), (64, -25.5), (72.7, -22), (83, -7), (87.6, 13.5), (95, 29.5), (94, 38), (88, 42.4), (23.5, 44.4), (9.7, 38.7), (1.1, 22.7)], 4, 4); B = [(61.3, -20.3), (59, 31.3), (81.9, 30.7)]; k = LK * 1000
    q = lambda p: (-p[1] * LK, -p[0] * LK); o = [plate([q(p) for p in ol], .0030, (LX, LY, LZ - .0015), (1, 0, 0), (0, 1, 0), [(*q((39.5, 0)), .0128)] + [(*q(b), .0036) for b in B], 'black_plastic', .0008)]
    n = len(ol); j = [i for i in range(n) if ol[i][0] < 47]; s = next(i for i in range(len(j)) if j[i] - j[i - 1] != 1 and j[i] != 0 or j[i] == 0 and ol[-1][0] >= 47); j = j[s:] + j[:s]; w = [lp(ol[i][0] * .985 + .8, ol[i][1] * .97, -.0050) for i in j]; o.append(sweep(w, rp(.0020, .0104, .0004), (0, 0, 1), 'black_plastic'))      # the wall behind the header
    for u, v in B:
        t = lp(u, v, 0); top = hz(t[0]) - .0250 + math.tan(LT) * (t[0] - LX); o += [lathe([(0, .0036), (0, .0068), (top - LZ, .0060), (top - LZ, .0036)], tv(t), (0, 0, 1), 28, 'black_plastic', closed=True), ring(lp(u, v, .0033), (0, 0, 1), .0078, .0052, .0014, 'black_plastic', 32), screw(lp(u, v, .0030), (0, 0, -1), .0050, 'zinc')]
    r = [(1.5, -13), (21, -13.5), (24, -8), (24, 8), (21, 13.5), (1.5, 13)]; r = round_poly(r, 5, 5); o.append(loft([[tv(lp(u if u > 12 else 12 - (12 - u) * m, v * m, h)) for u, v in r] for m, h in ((1.08, .0020), (1.0, .0050), (.94, .0078), (.84, .0092), (.60, .0094))], 'black_plastic'))
    b = [(5, -7.2), (20, -7.2), (20, 7.2), (5, 7.2)]; b = round_poly(b, 1.2, 3); o.append(loft([[tv(lp(u, v, h + (.0014 if u < 12 else 0))) for u, v in b] for h in (.0070, .0101)] + [[tv(lp(12 + (u - 12) * .9, v * .9, .0107 + (.0014 if u < 12 else 0))) for u, v in b]], 'black_plastic_gloss')); o.append(obox(lp(23.5, 0, .0093), (.0062, .0060, .0030), (1, 0, 0), (0, 1, 0), 'black_plastic_gloss', .0006))
    if YEAR < 2001:      # the sign on the button: a padlock ring and its hook
        g = lambda u, v: lp(u, v, .01085 + (.0014 if u < 12 else 0)); o.append(sweep([g(u, v) for u, v in ((8.0, -3.2), (8.0, .6), (11.2, .6), (11.2, -3.2), (8.0, -3.2), (8.0, .6))], rp(.0006, .0002, .00008, 1), (0, 0, 1), 'white_plastic')); o.append(sweep([g(u, v) for u, v in ((9.6, .6), (9.6, 3.2), (9.0, 4.2), (7.6, 4.4), (6.6, 3.6))], rp(.0006, .0002, .00008, 1), (0, 0, 1), 'white_plastic'))
    else: o += [obox(lp(6.5 + 1.1 * i, 0, .0122), (.0060, .0005, .0004), (1, 0, 0), (0, 1, 0), 'black_plastic_gloss', .0001) for i in range(5)]
    for s_ in (-1, 1): o += [obox(lp(54, s_ * 14.6, .0052), (.0026, .0110, .0076), (1, 0, 0), (0, 1, 0), 'black_plastic', .0008), cyl(tv(lp(54, s_ * 15.6, .0068)), tv(lp(54, s_ * 8.2, .0068)), .0026, 'zinc', 16, bevel=.0004)]
    return o
def lever():
    ring_ = lambda m, h, d=0: [tv(lp(72 + (u - 72) * m - .2, v * m, (h if d else max(h, .0049 + .0110 * float(np.clip((u - 86) / 12, 0, 1)))))) for u, v in stadium(26.5, 118, 25)]      # the wall is lower at the front, where the striker block lies inside
    out = [(.985, .0049), (1.0, .0062), (1.0, .0172), (.985, .0205), (.945, .0232), (.87, .0250), (.70, .0260), (.35, .0263)]; inn = [(.35, .0238), (.72, .0235), (.86, .0222), (.925, .0198), (.935, .0165), (.935, .0049)]
    o = [loft([ring_(m, h) for m, h in out + inn], 'black_plastic', cap=False, closed=True)]
    for s_ in (-1, 1):      # the two arms under the cover, from the axle to the loop's axle
        pl = [(R0[1] + .0036, R0[2] + .0005), (R0[1], R0[2] + .0036), (P0[1], P0[2] + .0042), (P0[1] - .0042, P0[2]), (P0[1] - .0075, LZ - .0240), (R0[1] + .0010, LZ - .0240)]; o.append(plate(round_poly(pl, .002, 3), .0022, (LX - s_ * .0066, 0, 0), (0, 1, 0), (0, 0, 1), [], 'black_plastic', .0004))
    o.append(cyl(tv(R0 - JX * .0085), tv(R0 + JX * .0085), .0023, 'zinc', 16, bevel=.0004))
    o.append(loft([ring_(.36, .0237, 1), ring_(.36, .0263, 1)], 'black_plastic'))      # closes the shell in the middle
    return o
def loop_():
    o = []; d = unit(BAR - R0); c = lp(63.5, 0, 0); c = R0 + d * ((c - R0) @ d)
    for s_ in (-1, 1):
        o.append(plate(round_poly([(-.0030, -.0030), (.0140, -.0022), (.0140, .0022), (-.0030, .0030)], .0014, 3), .0016, tv(R0 - JX * s_ * .0035), tv(d), (0, 0, 1), [], 'zinc', .0003))
        a, b = c + d * .0008 - JX * s_ * .0098, BAR + d * .0006 - JX * s_ * .0125; w = unit(b - a); L = math.dist(a, b); n = 8; z = A((0, 0, 1.)); o.append(loft([[tv(a + w * x + z * zz + JX * xx) for xx, zz in ((-.0009, -hh), (.0009, -hh), (.0009, hh), (-.0009, hh))] for x, hh in ((-.0040, .0018), (-.0025, .0034), (.0020, .0036), (L * .5, .0030), (L - .0030, .0038), (L + .0025, .0034), (L + .0040, .0016))], 'zinc'))
    o += [cyl(tv(c + d * .0008 - JX * .0112), tv(c + d * .0008 + JX * .0112), .0030, 'zinc', 18, bevel=.0004), cyl(tv(BAR - JX * .0142), tv(BAR + JX * .0142), .0026, 'zinc', 18, bevel=.0004), cyl(tv(R0 + d * .0100), tv(c - d * .0020), .0022, 'zinc', 14), nut(tv(R0 + d * .0140), tv(d), .0042, 'zinc'), obox(R0 + d * .0090, (.0054, .0050, .0054), (1, 0, 0), tv(d), 'zinc', .0006)]
    return o
def striker_():
    """Black block under the windscreen header; at its rear a groove for the loop's bar and behind it the worn steel lip that holds the bar."""
    fr = lambda x: (hz(x) - hz(LX), hy(x) - hy(LX)); X = np.linspace(LX - .0190, LX + .0190, 9); sec = [(1.1070, 1.1325), (1.1150, 1.1318), (1.1370, 1.1352), (1.1580, 1.1430), (1.1690, 1.1425), (1.1735, 1.1345), (1.1800, 1.1340), (1.1800, 1.1235), (1.1770, 1.1212), (1.1100, 1.1212), (1.1070, 1.1240)]
    o = [loft([[(x, y + fr(x)[1] * .45, z + fr(x)[0]) for y, z in (sec if 0 < i < 8 else [(1.143 + (y - 1.143) * .985, 1.131 + (z - 1.131) * .93) for y, z in sec])] for i, x in enumerate(X)], 'black_plastic')]
    lip = [(1.1730, .0052), (1.1835, .0052), (1.1860, .0064), (1.1890, .0066), (1.1915, .0060), (1.1938, .0078), (1.1945, .0112), (1.1930, .0142)]; o.append(sweep([A(tuple(q)) for q in smooth_path([(LX, y, LZ - h) for y, h in lip], 4)], rp(.0190, .0024, .0007), (0, .3, 1), 'steel'))
    for y in (1.1260, 1.1500): o += [ring((LX, y, 1.1210), (0, 0, 1), .0088, .0058, .0016, 'black_plastic', 32), screw(A((LX, y, 1.1210)), (0, 0, -1), .0052, 'zinc')]
    return o
base, lever, hook = [[tilt(o) for o in f()] for f in (bracket, lever, loop_)]; striker = striker_()
both('gl_top_latch_base', *base); both('gl_top_latch_lever', *lever); both('gl_top_latch_hook', *hook); both('gl_top_striker', *striker)
_w = lambda p: [round(float(c), 4) for c in M_T @ V(tuple(p))]; print('LATCH axis', [round(math.cos(LT), 4), 0, round(-math.sin(LT), 4)], 'lever at', _w(P0), 'loop at', _w(R0), 'bar', _w(BAR))
