"""Lamps, wipers, washer, horn and antenna of the second generation (1999-2005). Run by lights.py, whose tools it uses; every place comes from skin.py, which holds the second generation's skin for these years.
Shapes from photos of 1999 cars and of loose lamps (front ones NC10-51-041C, rear ones NC10-51-160C / 150C) and from the 1999 workshop manual, section 09-18."""
LATE = YEAR >= 2001; TURBO = YEAR >= 2004 and 'CAR_TURBO' in os.environ
MATS.update({'lens_amber_mid': ('f07a08', 0, .10, {'alpha': .78}), 'lens_red_low': ('c00a10', 0, .10, {'alpha': .66}), 'lens_red_frame_reflex_7': ('841113', 0, .42, {}), 'lens_red_frame_reflex_6': ('a01314', 0, .42, {}), 'lens_red_ring_reflex': ('d81a1c', 0, .22, {}), **{f'lens_clear_{n}_g{i}': (h, 0, .30, {'alpha': a}) for n in ('amber', 'rib') for i, h, a in ((2, 'ecdcd4', .93), (3, 'a99a94', .84))},
    'lens_projector_clear_g1': ('1c2124', 0, .03, {'alpha': .80}), 'lens_band_clear_g5': ('9aa1a4', 0, .3, {'alpha': .55}), 'bulb_amber': ('d8b48a', .2, .08, {'alpha': .34}), 'bezel_dark': ('26282a', .4, .30, {}), 'reflector_dim_g6': ('8f8d88', 1, .14, {}), 'lens_flute_soft_g5': ('c9cccd', 0, .25, {'alpha': .50})})
if LATE: MATS.update({'lens_red_reflex': ('d41422', 0, .16, {}), 'lens_red_reflex_4': ('5c0d17', 0, .16, {}), 'lens_red_reflex_0': ('e00a1e', 0, .16, {}), 'lens_red_reflex_1': ('c2091c', 0, .16, {}), 'lens_red_reflex_2': ('9c0b19', 0, .16, {}), 'lens_red_reflex_3': ('780c17', 0, .16, {}), 'lens_red_frame_reflex_7': ('500a15', 0, .34, {}), 'lens_red_frame_reflex_6': ('6e1120', 0, .34, {}), 'lens_clear_amber_g2': ('f3d6c6', 0, .24, {'alpha': .92}), 'lens_clear_amber_g3': ('b99582', 0, .24, {'alpha': .84}), 'lens_clear_rib_g2': ('f2d8cb', 0, .24, {'alpha': .90}), 'lens_clear_rib_g3': ('c39c8d', 0, .24, {'alpha': .84}), 'lens_red_ring_reflex': ('b80a1c', 0, .22, {})})
def recolour(pid, a, b):
    for q in ('_l', '_r'):
        for i, m in enumerate(PARTS[pid + q].data.materials):
            if m and m.name.split('.')[0] == a: PARTS[pid + q].data.materials[i] = mat(b)
def from_behind(S, c, r, n):
    """A circle as seen from straight behind the car (that is how the rings of the tail lamps are round), as (u, v) of a lamp."""
    j = len(S.vs) // 2; xs = S.G[:, j, 0]; x0 = float(np.interp(c[0], S.us, xs)); return [(float(np.interp(x0 + r * cos(TAU * k / n), xs, S.us)), c[1] + r * sin(TAU * k / n)) for k in range(n)]
# ------------------------------------------------------------------ surfaces the lamps lie on
class Front(Tail):
    """The nose around the headlamp: u along the skin at the lamp's middle height (x growing), v plain height over that, w out of the car."""
    def __init__(q, loop):
        lo, hi = loop.min(0), loop.max(0); zc = q.z = (lo[2] + hi[2]) / 2; q.out = -1; X_ = np.linspace(lo[0] - .03, hi[0] + .03, 240); Y_ = skin.front_y(X_, np.full(240, zc)); A = np.r_[0, np.cumsum(np.hypot(np.diff(X_), np.diff(Y_)))]; a, b = np.interp([lo[0], hi[0]], X_, A); q.L = b - a; mid = (a + b) / 2
        q.us = np.linspace(-q.L / 2 - .022, q.L / 2 + .022, 120); q.vs = np.linspace(-.092, .092, 48); x = np.interp(q.us + mid, A, X_); xx, zz = np.meshgrid(x, zc + q.vs, indexing='ij'); G = np.stack([xx, skin.front_y(xx.ravel(), zz.ravel()).reshape(xx.shape), zz], -1); q.G = G; q.N = skin.normal_at(G.reshape(-1, 3)).reshape(G.shape)
        c = np.stack([np.interp(loop[:, 0], X_, A) - mid, loop[:, 2] - zc], -1); c = c[:-1] if np.allclose(c[0], c[-1]) else c; c = c if (c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]).sum() > 0 else c[::-1]; c = np.roll(c, -int(c[:, 0].argmax()), 0); c = np.r_[c, c[:1]]; S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; t = np.linspace(0, S_[-1], 97)[:-1]; q.loop = list(zip(np.interp(t, S_, c[:, 0]).tolist(), np.interp(t, S_, c[:, 1]).tolist()))
def on_(S, pts):
    """Points read from the front or rear view, (x, z) in millimetres, as (u, v) of a lamp."""
    j = len(S.vs) // 2; xs = S.G[:, j, 0]; return [(float(np.interp(x / 1000, xs, S.us)), z / 1000 - S.z) for x, z in pts]
def soft(poly, n=64, times=2):
    """Closed line through corners, evenly spaced and rounded."""
    p = np.array(poly + poly[:1]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], n, endpoint=False); p = np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1)
    for _ in range(times): p = (np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4
    return [tuple(map(float, q)) for q in (p if (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum() > 0 else p[::-1])]
def rays(poly, c, n):
    """The outline as seen from c, n points at even angles (for bowls)."""
    o = []
    for k in range(n):
        t = TAU * k / n; e, f = cos(t), sin(t); best = .03
        for a, b in zip(poly, poly[1:] + poly[:1]):
            d = (e * (b[1] - a[1]) - f * (b[0] - a[0])); 
            if abs(d) < 1e-12: continue
            r = ((a[0] - c[0]) * (b[1] - a[1]) - (a[1] - c[1]) * (b[0] - a[0])) / d; w = ((a[0] - c[0]) * f - (a[1] - c[1]) * e) / d
            if r > 0 and -1e-9 <= w <= 1 + 1e-9: best = r; break
        o.append((c[0] + best * e, c[1] + best * f))
    return o
def kept(poly, out, k, n):
    """The outline drawn in where it comes closer than k to the edge `out`, evenly spaced again."""
    lim = inset(out, k); o = []
    for p in poly:
        if not (inside(p, out) and edge_dist(p, out) >= k):
            best = None
            for a, b in zip(lim, lim[1:] + lim[:1]):
                d = (b[0] - a[0], b[1] - a[1]); t = max(0, min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / max(1e-14, d[0] ** 2 + d[1] ** 2))); q = (a[0] + d[0] * t, a[1] + d[1] * t); e = hypot(q[0] - p[0], q[1] - p[1]); best = min(best or (9, q), (e, q))
            p = best[1]
        if not o or hypot(p[0] - o[-1][0], p[1] - o[-1][1]) > .0008: o.append(p)
    return soft(o, n, 1)
def tube_wall(S, prof, material): return loft([[S(u, v, -d) for u, v in o] for o, d in prof], material, cap=False, closed=True)
def socket_at(pid, S, u, v, d, r=.0125): p, a = out_of(S, u, v, d); twist_socket(pid, p, a, r, .030, 'grey_plastic'); return p, a

# ================================================================== tail lamps
_T = skin.CURVES['tail']; _TX = np.linspace(_T[:, 0].min() - .05, _T[:, 0].max() + .05, 400); _TM = (_T[:, 2].min() + _T[:, 2].max()) / 2; _TA = np.r_[0, np.cumsum(np.hypot(np.diff(_TX), np.diff(skin.rear_y(_TX, np.full(400, _TM)))))]
def glass_y(x, z):
    """Outer face of the tail lamp's glass: it swells out of the body skin, most over the brake lamp at the outer end (about 17 mm), 5 mm at the turn lamp, nothing at the rim and at the inner end. From four photos of loose lamps, +-4 mm."""
    x, z = np.asarray(x, float), np.asarray(z, float); a = np.interp([_T[:, 0].min(), _T[:, 0].max()], _TX, _TA); u = (np.interp(x, _TX, _TA) - a.mean()) / (a[1] - a[0]) * 2; v = (z - _TM) / (_T[:, 2].max() - _TM)
    k = 4.6 + 22.9 * u + 20.8 * u * u + 4 * v; k = .5 * (k + np.sqrt(k * k + 9)); d = k * np.clip(1 - np.abs(u / .955) ** 2.4 - np.abs(v / .94) ** 2.4, 0, 1) / 1000
    e = .001; y = skin.rear_y(x, z); gx, gz = (skin.rear_y(x + e, z) - skin.rear_y(x - e, z)) / 2 / e, (skin.rear_y(x, z + e) - skin.rear_y(x, z - e)) / 2 / e; return y + d * np.sqrt(1 + gx * gx + gz * gz)
def tail_nb():
    S = Tail(skin.CURVES['tail'], glass_y); op = S.loop; out = inset(op, .0048); L = S.L; H = max(p[1] for p in out) - min(p[1] for p in out); face = .0012; n_ = len(op)
    j_ = len(S.vs) // 2; xs_ = S.G[:, j_, 0]; ct = on_(S, [(549, 653.5) if LATE else (555.5, 660)])[0]; xc = float(np.interp(ct[0], S.us, xs_)); rt = lambda u, v: hypot(float(np.interp(u, S.us, xs_)) - xc, v - ct[1]); R1, R2, R3, R4, R5 = (.0410, .0424, .0556, .0568, .0584) if LATE else (.0436, .0454, .0585, .0602, .0640)
    round_ = lambda r, n: from_behind(S, ct, r, n)                                                       # places and sizes of the windows: two solved photos each of a 1999 and a 2001 car
    arc_ = lambda r, a, b, n: [(549 + r * cos(math.radians(a + (b - a) * i / n)), 653.5 + r * sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]; clear = soft(on_(S, [(495, 706), (477, 711.5), (456, 709.5), (438, 699), (425, 680), (421, 655), (427, 634), (440, 622), (461, 612.5), (484, 608), (501, 607.5)] + arc_(62.2, 227, 136, 10)), 96, 1) if LATE else soft(on_(S, [(491, 714), (462, 714.5), (437, 703), (422, 680), (422, 654), (436, 629), (464, 613), (495, 611), (489, 635), (486, 663), (487, 691)]), 72)
    arc = sorted([q for q in from_behind(S, ct, .0665, 120) if q[0] > ct[0] and abs(q[1] - ct[1]) < .0515], key=lambda q: -q[1])                                # its inner edge runs round the turn lamp
    red = soft(on_(S, [(614, 694), (629, 698), (649, 698), (669, 692), (690, 677), (703, 657), (703, 633), (695, 610), (678, 592), (656, 583.5), (630, 585), (612, 589), (600, 598), (606, 609), (611, 624), (612, 645), (609, 667), (602.5, 685)]), 96, 1) if LATE else soft(on_(S, [(620, 719), (655, 713), (684, 697), (700, 668), (701, 635), (686, 604), (655, 590), (620, 594)]) + arc[::-1], 84)
    clear, red = kept(clear, out, *((.0098, 96) if LATE else (.0095, 72))), kept(red, out, *((.0085, 96) if LATE else (.0095, 84)))
    rim = resample(out, .0052); rings = [(0, -.0030), (.0003, -.0019), (.0010, -.0010), (.0021, -.0002), (.0040, .0004), (.0080, face)]; T0 = .0026; rb = inset(rim, .0021)
    last = inset(rim, rings[-1][0]); c, f = field(last, grid(-L / 2, L / 2, .0115), grid(-H / 2, H / 2, .0115), (), .004, rim=1.)
    front = [loft([[S(u, v, w) for u, v in inset(rim, d)] for d, w in rings], 'glass_smoke', cap=False), new('f', [S(u, v, face) for u, v in c], f, 'glass_smoke'), loft([[S(u, v, -.0030) for u, v in rim], [S(u, v, -.0135) for u, v in rim], [S(u, v, -.0135) for u, v in rb], [S(u, v, face - T0) for u, v in rb]], 'smoke_groove', cap=False)]
    line = [resample(inset(out, k), .0052) for k in (.0062, .0074)]; red_i, clear_i = resample(inset(red, .0016), .0045), resample(inset(clear, -.0014 if LATE else -.0020), .0045); clear_c, red_c = resample(clear, .0045), resample(red, .0045)
    lines = [round_(r, k) for r, k in ((R1, 72), (R2, 72), (R3, 84), (R4, 84), (R5, 90))] + line + [red_c, red_i, clear_c, clear_i]
    PU, PV, FL = .0024, .0029, .0048; bx = (-L / 2, L / 2, -H / 2, H / 2); pts = np.array(cells(bx, PU, PV, .00055)); r_ = np.hypot(pts[:, 0] - ct[0], pts[:, 1] - ct[1]); in_r, in_c = within(pts[:, :2], red_i), within(pts[:, :2], clear_c); pts = [] if LATE else [tuple(p) for p in pts[in_r | in_c]] + [p for p in cells((-.045, .045, -.045, .045), .0021, .0026, .0005, 0, ct) if rt(*p[:2]) < R1 - .0006]
    pts += [p for p in cells((-.062, .062, -.062, .062), .0026, .0026, .0010, pi / 4, ct) if R2 + .0006 < rt(*p[:2]) < R3 - .0006]
    back_ = [p for p in cells(bx, .0042, .0036, .0004) if rt(*p[:2]) > R5 + .0008]; q = np.array(back_)[:, :2]; ok = within(q, line[1]) & ~within(q, red_c) & ~within(q, clear_i); pts += [p for p, k in zip(back_, ok) if k]
    side = lambda u, v, pu, pv: abs(u / pu - math.floor(u / pu) - .5) > abs(v / pv - math.floor(v / pv) - .5)                       # left or right face of a prism
    chk = lambda u, v, pu, pv: (.0, .55, .8, .3)[(math.floor(u / pu) % 2) + 2 * (math.floor(v / pv) % 2)]
    step = lambda x, k: '_reflex_%d' % min(7, max(0, int(max(0, min(1, x)) * 7 + k))); cs = (on_(S, [(652, 652)])[0])
    def tone(u, v):
        r = rt(u, v)
        if LATE and r < R1: return 'lens_clear_amber_g2' if u / FL % 1 < .5 else 'lens_clear_amber_g3'          # clear, but lit by an amber bulb
        if LATE and inside((u, v), clear_c): return 'lens_clear_rib_g2' if u / FL % 1 < .5 else 'lens_clear_rib_g3'
        if LATE and inside((u, v), red_i): return 'lens_red' + step((hypot((u - cs[0]) / .062, (v - cs[1]) / .066) - .6) * .36, 1.4 * (u / FL % 1 < .5))
        if r < R1: a, b = u - ct[0], v - ct[1]; return 'lens_amber' + step((r / R1 - .2) * .34, .8 * side(a, b, .0021, .0026) + .7 * chk(a, b, .0021, .0026))
        if r < R2: return 'lens_red_reflex_2'
        if r < R3: a, b = u - ct[0], v - ct[1]; return 'lens_red_ring_reflex' if side((a + b) * .7071, (b - a) * .7071, .0026, .0026) else 'lens_red_reflex'
        if r < R4: return 'smoke_groove'
        if r < R5: return 'lens_red_frame_reflex_7'
        if inside((u, v), clear_c): return 'lens_frost_reflex_%d' % (1, 3)[int(side(u, v, PU, PV))]
        if inside((u, v), clear_i): return 'lens_red_reflex_3'
        if inside((u, v), red_i): return 'lens_red' + step((hypot((u - cs[0]) / .062, (v - cs[1]) / .066) - .6) * .36, .8 * side(u, v, PU, PV) + .7 * chk(u, v, PU, PV))
        if inside((u, v), red_c): return 'lens_red_reflex_4'
        if not inside((u, v), line[0]): return 'lens_red_frame_reflex_7'
        if not inside((u, v), line[1]): return 'smoke_groove'
        return 'lens_red_frame_reflex_7' if side(u, v, .0042, .0036) else 'lens_red_frame_reflex_6'
    cr = on_(S, [(460, 662)])[0]
    turn_c = round_(R1, 72); flutes = [q for f_, l in ((lambda P: within(P, turn_c) & (away(P, turn_c) > .0005), 0), (lambda P: within(P, clear_c) & (away(P, clear_c) > .0005), 0), (lambda P: within(P, red_i) & (away(P, red_i) > .0005), 0)) for q in strokes(f_, bx, 90, FL, .0012, .006)] if LATE else []      # from 2001: upright flutes in all three windows
    lens_ = weld(join(front + [(ribbed(rb, lines, flutes, tone, lambda u, v, h: S(u, v, face - T0 - h), pts) if LATE else mosaic(rb, lines, pts, tone, lambda u, v, h: S(u, v, face - T0 - h)))], 'lens'))
    words = [(w, (594 + 9 * i, 718 - 1.4 * i), 34) for i, w in enumerate(('ST', '98', 'AI', 'DOT', 'SAE'))] + [('SAE AIRST 98 DOT', (560, 591), 34)]
    def words_(s):
        o = []
        for w, a, z in words:
            (u, v), = on_(S, [a]); q = S(u, v, face + .00006); n = (S(u, v, face + .01) - q).normalized()
            if s == 'r': q.x, n.x = -q.x, -n.x
            o.append(print_(w, q, n, -X, z * 1e-4, 'lens_red_reflex_4'))
        return o
    right = mirror(lens_, 'lens_r'); part('li_rear_lens_l', lens_, *words_('l'), smooth=24); part('li_rear_lens_r', right, *words_('r'), smooth=24)
    # housing: black tray whose rim shows round the glass, face with three windows, a silvered bowl behind each, back with three round humps for the bulb holders, flange for the screw under the boot lid
    w_t, w_s, w_r = round_(R3 - .0045, 60), rays(inset(red, .0010), (cs[0] - .006, cs[1] - .004), 60), rays(inset(clear, .0004), cr, 60); plate_ = slab(S, inset(out, .0040), [w_t, w_s, w_r], .0088, .0106, 'grey_plastic', rim=.02)
    F, S = S, Tail(skin.CURVES['tail']); op = S.loop; n_ = len(op); out = inset(op, .0048); ct, cs, cr = (on_(S, [(1000 * float(np.interp(c[0], F.us, F.G[:, j_, 0])), 1000 * (c[1] + F.z))])[0] for c in (ct, cs, cr))          # the glass swells, the back of the lamp lies along the body: from here on S is that face
    I = lambda k: inset(out, k); D = .0700
    tub = tube_wall(S, [(I(k), d) for k, d in ((-.0034, .0022), (-.0036, .0040), (-.0034, .0165), (.0015, .0225), (.0120, .0340), (.0250, .0430), (.0250, .0405), (.0135, .0315), (.0052, .0210), (.0048, .0088), (.0030, .0088), (.0030, .0150), (-.0006, .0150), (-.0006, .0016), (-.0020, .0010))], 'black_plastic')
    cs_b, cr_b = (cs[0] - .006, cs[1] - .004), cr; 
    def behind(P, d=.055):
        """Where on the glass a line starts that goes through the point P of the panel behind the lamp. -> u, v, depth"""
        q = np.array([*on_(S, [(P[0] * 1000, P[2] * 1000)])[0], d])
        for _ in range(12):
            f = lambda w: np.array(S(w[0], w[1], -w[2])) - np.array(P); e = f(q); J = np.stack([(f(q + h) - e) / .0005 for h in np.eye(3) * .0005], 1); q = q - np.clip(np.linalg.solve(J, e), -.01, .01)
        return q
    ct_b, cs_n, cr_n = [tuple(behind(P)[:2]) for P in ((.519, 2.920, .640), (.597, 2.864, .631), (.444, 2.958, .654))]; print('ln: tail panel behind the lamp', [behind(P).round(4).tolist() for P in ((.519, 2.920, .640), (.597, 2.864, .631), (.444, 2.958, .654))], 'antenna')       # the bulb holders pass through the round holes of the tail panel
    hump = ((ct, .0370, ct_b, .0205), (cs_b, .0430, cs_n, .0200), (cr_b, .0350, cr_n, .0180))
    fl = slab(S, resample(inset(out, .0235), .012), [circle(r, 40, c) for c, r, _, _ in hump], .0402, .0428, 'black_plastic', rim=.012)
    bowls = [q for w, c in ((w_t, ct_b), (w_s, cs_n), (w_r, cr_n)) for q in (bowl2(F, S, .0096, .0460, w, circle(.0155, 60, c), 'reflector', .0012), loft([[S(u, v, -d) for u, v in circle(r, 60, c)] for r, d in ((.0155, .0458), (.0135, D), (.0147, D), (.0166, .0458))], 'reflector', cap=False, closed=True))]
    mid_ = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    back = [loft([[S(u, v, -d) for u, v in circle(r, 48, mid_(c, cn, t))] for r, d, t in ((r0 + .0010, .0410, 0), (r0 - .0010, .0435, 0), (rn + .0025, .0465, .9), (rn, .0485, 1), (rn, D + .0020, 1), (rn - .0010, D + .0030, 1), (.0140, D + .0030, 1), (.0140, D + .0012, 1), (rn - .0016, D + .0008, 1), (rn - .0016, .0478, 1), (rn + .0010, .0450, .9), (r0 - .0035, .0422, 0), (r0 - .0012, .0408, 0))], 'black_plastic', cap=False, closed=True) for c, r0, cn, rn in hump]
    top = [i for i in range(n_) if op[i][1] > 0 and on_(S, [(424, 0)])[0][0] < op[i][0] < on_(S, [(516, 0)])[0][0]]; top.sort(key=lambda i: op[i][0]); base = [out[i] for i in top]
    fl_ = [[S(u, v, -d) + V((0, y, z)) for u, v in base] for d, y, z in ((.0060, 0, 0), (.0130, -.004, 0), (.0180, -.014, .001), (.0200, -.030, .006), (.0200, -.046, .012))]; flange = sheet(fl_, .0022, 'black_plastic', subdiv=1); hp = (fl_[3][len(base) // 3] + fl_[4][len(base) // 3]) / 2; hn = ((fl_[4][1] - fl_[3][1]).cross(fl_[3][2] - fl_[3][1])).normalized(); hn = hn if hn.z > 0 else -hn
    boss = ring(hp + hn * .0006, hn, .0085, .0034, .0040, 'black_plastic', 28, .0006); ribs = [box(S(u, v, -.0470), (.0022, .012, .030), 'black_plastic', .0004) for u, v in [((ct[0] + cs_b[0]) / 2 + .003, .010), ((ct[0] + cr_b[0]) / 2 - .003, -.006)]]
    st = [min(inset(out, .0300), key=lambda p: hypot(p[0] - u, p[1] - v)) for u, v in on_(S, [(655, 730), (440, 600), (690, 610)])]; studs = [q for u, v in st for q in ((lambda p, a: (cyl(p - a * .024, p, .0025, 'zinc_yellow', 14, bevel=.0004), cyl(p - a * .004, p + a * .003, .0062, 'black_plastic', 18, bevel=.0008)))(*out_of(S, u, v, .0420)))]
    lr('li_rear_housing', tub, plate_, fl, *bowls, *back, flange, boss, *ribs, *studs)
    nuts = []
    for u, v in st: p, a = out_of(S, u, v, .0560); nuts += [nut(p, -a, .005, 'zinc_yellow'), ring(p + a * .0006, a, .0080, .0028, .0012, 'zinc_yellow', 24, .0003)]
    lr('li_rear_nuts', *nuts); lr('li_rear_screw', screw(hp + hn * .0034, hn, .0050, .018, 'black_plastic', 1.0))
    holders = {}
    for (u, v), n2, two, fil in ((cs_n, 'stop', True, ('stop', 'tail')), (ct_b, 'turn', False, ('fil',)), (cr_n, 'rev', False, ('fil',))):
        p, a = socket_at(f'li_rear_{n2}_socket', S, u, v, D + .0034); holders[n2] = (p, a); bulb('li_rear_bulb_' + n2, p - a * .0035, a, two, LATE and n2 == 'turn', fil=fil)
    if LATE: recolour('li_rear_bulb_turn', 'lens_amber', 'bulb_amber')
    # the lamp's own short loom with the rubber plug that closes the hole in the panel
    g = S(ct[0] - .012, ct[1] - .040, -.112); ax = (g - S(ct[0] - .012, ct[1] - .040, -.05)).normalized(); wires = []; e_ = V((.430, 2.900, .562))          # the plug lies behind the end lining of the boot and opens towards the middle
    for k, (n2, cols) in enumerate((('stop', ('R/G', 'W/G', 'B')), ('turn', ('G/W', 'B')), ('rev', ('R/Y', 'B')))):
        p, a = holders[n2]; p = p - a * .030; t = (g - p).normalized()
        for i, w in enumerate(cols): o = V((0, 0, .0022 * i)); wires.append(tube(smooth_path([p + a * .004 + o, p - a * .010 + o, (p + g) / 2 - a * .014 + o, g - ax * .016 + o * .6, g + ax * .004 + o * .6 + X * .002 * k], 8), .0010, 'wire_' + w, 8))
    lr('li_rear_lead', *wires, lathe([(-.014, .0048), (-.010, .0075), (-.004, .0110), (-.004, .0165), (0, .0180), (.003, .0165), (.003, .0120), (.008, .0100), (.016, .0062), (.016, .0044)], g, ax, 36, 'rubber', closed=True), tube(smooth_path([g + ax * .014, g + ax * .024, V((.474, 2.872, .574)), V((.456, 2.893, .571)), e_ + X * .004, e_ - X * .001], 8), .0052, 'rubber', 14), *connector(e_, -X, .022, .012, .018, [(-.3, -.2), (0, -.2), (.3, -.2), (-.3, .2), (0, .2), (.3, .2)], 'white_plastic'))

# ================================================================== headlamps with the turn lamp in one housing
def ribbed(outline, loops, segs, tone, place, pts=()):
    """Like mosaic, for flutes: `segs` = lines [(u, v)], height; they stay edges, so the flutes keep their ridges."""
    P = [tuple(p) for p in outline]; H = [0.] * len(P); E = []; F = [list(range(len(P)))]
    for l in loops: n = len(P); P += [tuple(p) for p in l]; H += [0.] * len(l); E += [(n + i, n + (i + 1) % len(l)) for i in range(len(l))]
    for l, h in segs: n = len(P); P += [tuple(p) for p in l]; H += [h] * len(l); E += [(n + i, n + i + 1) for i in range(len(l) - 1)]
    P += [tuple(p[:2]) for p in pts]; H += [p[2] for p in pts]; co, _, fs, org, *_ = delaunay_2d_cdt([V2(p) for p in P], E, F, 0, 1e-6); c = np.array([[(co[f[0]][i] + co[f[1]][i] + co[f[2]][i]) / 3 for i in (0, 1)] for f in fs]); keep = within(c, outline); fs = [tuple(f) for f, k in zip(fs, keep) if k]; c = c[keep]; h = [max([H[i] for i in o] or [0.]) for o in org]
    names = [tone(*p) for p in c]; ms = sorted(set(names)); o = new('back', [place(p[0], p[1], k) for p, k in zip(co, h)], fs)
    for m in ms: o.data.materials.append(mat(m))
    for p, n in zip(o.data.polygons, names): p.material_index = ms.index(n)
    return o
def strokes(ok, box, deg, pitch, h, d=.004):
    """Lines of flutes at an angle: a groove every pitch and a ridge between them, cut where ok(points) is false."""
    c, s = cos(math.radians(deg)), sin(math.radians(deg)); R = hypot(box[1] - box[0], box[3] - box[2]) / 2; mu, mv = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2; o = []; t = np.arange(-R, R, .0005)
    for k in range(-int(2 * R / pitch), int(2 * R / pitch) + 1):
        a = k * pitch / 2; P = np.stack([mu + t * c - a * s, mv + t * s + a * c], 1); g = ok(P); i = 0
        while i < len(t):
            if not g[i]: i += 1; continue
            j = i
            while j + 1 < len(t) and g[j + 1]: j += 1
            if j - i >= 3: m = max(1, round((t[j] - t[i]) / d)); o.append(([tuple(P[i + round((j - i) * q / m)]) for q in range(m + 1)], h if k % 2 else 0.))
            i = j + 1
    return o
def cover(S, out, loops, segs, tone):
    """The clear cover: smooth outside, on its inside the flutes `segs`; `loops` = borders of the fields."""
    L = S.L; H = max(p[1] for p in out) - min(p[1] for p in out)
    face, T0 = .0010, .0030; rim = resample(out, .0050); rb = inset(rim, .0024); rings = [(0, -.0035), (.0003, -.0021), (.0011, -.0009), (.0025, -.0001), (.0050, .0006), (.0090, face)]; last = inset(rim, rings[-1][0]); c, f = field(last, grid(-L / 2, L / 2, .0110), grid(-H / 2, H / 2, .0110), (), .004, rim=1.)
    front = [loft([[S(u, v, w) for u, v in inset(rim, d)] for d, w in rings], 'glass_lamp', cap=False), new('f', [S(u, v, face) for u, v in c], f, 'glass_lamp'), loft([[S(u, v, -.0035) for u, v in rim], [S(u, v, -.0120) for u, v in rim], [S(u, v, -.0120) for u, v in rb], [S(u, v, face - T0) for u, v in rb]], 'lens_flute_clear_g6', cap=False)]
    return weld(join(front + [ribbed(rb, loops, segs, tone, lambda u, v, h: S(u, v, face - T0 - h))], 'lens'))
def dish(S, main, A, y0, F, PX=.0165, PZ=.0215, tilt_=.035):
    """Reflector behind the field `main`: axis A level to the front, vertex at y0, focal length F, cut into mirrors PX by PZ. -> bowl, its side wall, collar for the bulb"""
    fy = lambda x, z: float(skin.front_y(x, z)); XY = lambda u, v, d=0: S(u, v, -d)
    k_ = lambda x: math.floor((x - A.x) / PX + .5); kz = lambda z: math.floor((z - A.z) / PZ + .5)
    def bowl_y(x, z, i=None, j=None):
        """Depth of the reflector: a paraboloid cut into upright and level facets, each a little flatter than the whole."""
        i, j = (k_(x), kz(z)) if i is None else (i, j); xc, zc = A.x + i * PX, A.z + j * PZ; g = lambda a, b: y0 - ((a - A.x) ** 2 + (b - A.z) ** 2) / (4 * F); d = .55; tilt = tilt_ * ((i * 7 + j * 3) % 5 - 2) / 2
        y = g(xc, zc) + (g(x, z) - g(xc, zc)) * d + tilt * (x - xc) - .0010 * ((i + j) % 2); return max(y, fy(x, z) + .0160)
    e = .00012; m3 = [XY(u, v, .0100) for u, v in inset(main, -.0016)]; mx = [(p.x, p.z) for p in m3]; x0, x1 = min(p[0] for p in mx), max(p[0] for p in mx); lohi = {}
    def span(x):
        z = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(mx, mx[1:] + mx[:1]) if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]]; return (min(z), max(z)) if z else (S.z, S.z)
    xs = sorted({x0 + 1e-5, x1 - 1e-5, x0 + .0015, x0 + .005, x1 - .0015, x1 - .005} | {A.x + (i + .5) * PX + s * e for i in range(-9, 9) for s in (-1, 1) if x0 + .001 < A.x + (i + .5) * PX < x1 - .001} | {A.x + i * PX for i in range(-9, 9) if x0 + .001 < A.x + i * PX < x1 - .001})
    zs = [A.z + (j + .5) * PZ + s * e for j in range(-4, 5) for s in (-1, 1)]; Fg = []
    for x in xs:
        lo, hi = span(x); Fg.append([min(hi, max(lo, z)) for z in [-9] + zs + [9]])
    nx, nz_ = len(xs), len(Fg[0]); V_ = []; idx = []
    for i, x in enumerate(xs):
        for j in range(nz_):
            zz = Fg[i][j]; xm = x + (e * .5 if i + 1 < nx and xs[i + 1] - x < 3 * e else -e * .5 if i and x - xs[i - 1] < 3 * e else 0); jj = kz(zs[min(len(zs) - 1, max(0, j - 1))] + (-e if j % 2 else e)) if 0 < j < nz_ - 1 else kz(zz)
            ii = k_(x - e * .5) if i + 1 < nx and xs[i + 1] - x < 3 * e else k_(x + e * .5); jj = max(-4, min(4, (j - 1) // 2 - 4 + (1 if j % 2 == 0 else 0))) if Fg[i][0] < zz < Fg[i][-1] else kz(zz); V_.append(V((x, bowl_y(x, zz, ii, jj), zz)))
    key = {}; ix = [key.setdefault((round(p.x, 6), round(p.y, 6), round(p.z, 6)), k) for k, p in enumerate(V_)]; m = len(V_); V_ += [p + V((0, .0016, 0)) for p in V_[:m]]; quads = []; sides = {}
    for i in range(nx - 1):
        for j in range(nz_ - 1):
            q = [ix[a] for a in (i * nz_ + j, (i + 1) * nz_ + j, (i + 1) * nz_ + j + 1, i * nz_ + j + 1)]; q = [a for k, a in enumerate(q) if a != q[k - 1]]
            if len(set(q)) < 3 or len(set(q)) < len(q) or (abs(sum(V_[a].x for a in q) / len(q) - A.x) < .0082 and abs(sum(V_[a].z for a in q) / len(q) - A.z) < .0107): continue      # the middle mirror is the opening for the bulb
            quads.append(tuple(q))
            for a, b_ in zip(q, q[1:] + q[:1]): sides[a, b_] = 1
    bowl = weld(new('dish', V_, quads + [tuple(m + a for a in q[::-1]) for q in quads] + [(b_, a, m + a, m + b_) for a, b_ in sides if (b_, a) not in sides], 'reflector'))
    side_w = lambda k, d: [XY(u, v, d) for u, v in inset(main, k)]; ob = lambda k: [V((p.x, max(p.y + .0020, bowl_y(p.x, p.z)) + .0012, p.z)) for p in side_w(k, .0100)]
    wall_ = loft([side_w(-.0012, .0100), ob(-.0012), ob(-.0026), side_w(-.0026, .0100)], 'reflector', cap=False, closed=True); return bowl, wall_, ring(A + Y * (y0 + .0012), Y, .0215, .0150, .0060, 'reflector_g6', 48, .0008)
def box_(S, main, A, y0, F, r1=.0385, r0=.0365, end=.0220):
    """The housing round one reflector: straight back beside it, close behind it to the round neck."""
    fy = lambda x, z: float(skin.front_y(x, z)); XY = lambda u, v, d=0: S(u, v, -d); K = 'black_plastic'; m3 = [XY(u, v, .0100) for u, v in inset(main, -.0016)]
    Bx = lambda k, y, a, b, cx, cz, r=2.8: [V((q[0], y, q[1])) for q in rays([(cx + p[0], cz + p[1]) for p in ellipse(a, b, (0, 0), 96, r)], (cx, cz), 96)]; mc = (float(np.mean([p.x for p in m3])), float(np.mean([p.z for p in m3])))
    def box_sec(t, grow=0.):
        """From the tray's inner edge (t = 0) straight back beside the reflector (t = .001), then behind it to the round neck (t = 1)."""
        o = []; m96 = rays([(p.x, p.z) for p in [XY(u, v, .0100) for u, v in inset(main, -.0042 - grow)]], mc, 96); r = ellipse(r1 + .0015 + grow, r1 + .0015 + grow, (A.x, A.z), 96, 2); r = rays(r, (A.x, A.z), 96)
        for p, q in zip(m96, r):
            x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; back = y0 - ((x - A.x) ** 2 + (z - A.z) ** 2) / (4 * F) + .0048 + (.0085 * abs(x - A.x) + .0110 * abs(z - A.z)) * .45 / (2 * F) + grow
            o.append(V((x, fy(x, z) + .0270 if t == 0 else max(back, fy(x, z) + .0290), z)))
        return o
    outer = [box_sec(t, .0022) for t in (0, .001, .15, .3, .45, .6, .75, .9, 1)] + [Bx(0, y0 + end, r1, r1, A.x, A.z, 2)]; inner_ = [Bx(0, y0 + end, r0, r0, A.x, A.z, 2), Bx(0, y0 + .0050, r0, r0, A.x, A.z, 2)] + [box_sec(t, 0) for t in (1, .9, .75, .6, .45, .3, .15, .001, 0)]
    return loft(outer + inner_, K, cap=False, closed=True)
def aim(pid, q, d, L_, colour): d = V(d).normalized(); lr(pid, cyl(q, q - d * L_, .0024, 'zinc_yellow', 14, bevel=.0004), cyl(q - d * L_, q - d * (L_ + .0045), .0052, 'zinc_yellow', 6, bevel=.0005), lathe([(.012, 0), (.012, .0060), (.004, .0085), (-.004, .0085), (-.006, .0072), (-.016, .0072), (-.018, .0040), (-.018, 0)], q, d, 24, colour), box(q + d * .006, (.022, .012, .010), colour, .0015), cyl(q + d * .010, q + d * .026, .0030, 'zinc_yellow', 14, bevel=.0006))
RUB = .0046 if LATE else .0064            # how much rubber shows round the glass (solved photos)
def mount(S, op, out):
    """What all the headlamps share: rubber round the glass, tray of the housing, its two arms and their bolts. -> pieces of the housing"""
    XY = lambda u, v, d=0: S(u, v, -d); fy = lambda x, z: float(skin.front_y(x, z))
    # rubber round the glass, filling the gap to the paint
    oi = [(p[0], p[1]) for p in inset(op, .0010)]; lr('li_head_gasket', tube_wall(S, [(inset(op, .0010 + (k - .0010) * (RUB - .0008) / .0078), d) for k, d in ((.0088, .0036), (.0082, .0006), (.0070, -.0010), (.0050, -.0012), (.0028, .0002), (.0012, .0030), (.0010, .0075), (.0022, .0090), (.0060, .0090), (.0084, .0085))], 'rubber'), smooth=50)
    I = lambda k: inset(out, k); K = 'black_plastic'; back_ = lambda u, v, w=0: S(u, v, w) if w > -.0100 else S(u, v, -.0100) - Y * (w + .0100); tray = tube_wall(back_, [(I(k), d) for k, d in ((-.0010, .0095), (-.0030, .0105), (-.0030, .0190), (-.0010, .0205), (.0020, .0205), (.0020, .0180), (.0000, .0180), (-.0010, .0170))], K)
    # broad ribbed arm over the lamp to the curved strip behind it, and a flat lug at the inner end on the cross panel (loose lamps headlamp_left_1 to _6, bay ae99_058)
    x_ = .586; zt = max(p.z for p in (XY(*q) for q in inset(out, .0060)) if abs(p.x - x_) < .006); yt = fy(x_, zt); e1 = V((.606, -.290, .6785)); ears = []; P0 = V((x_, yt + .026, zt - .0050)); n1 = 10
    mid = [P0.lerp(e1, t) + Z * (.0070 * sin(pi * t)) for t in [i / n1 * .93 for i in range(n1 + 1)]]; hw = lambda i: .034 - .017 * min(1, i / (n1 - 2)); d_ = (e1 - P0).normalized(); wd = d_.cross(Z).normalized(); wd = wd if wd.x > 0 else -wd
    ears.append(loft([[p + wd * a + Z * h for a, h in ((-hw(i), -.0011), (hw(i), -.0011), (hw(i), .0011), (-hw(i), .0011))] for i, p in enumerate(mid)], K))
    for f_ in (-.96, -.48, 0, .48, .96): ears.append(loft([[p + wd * (hw(i) * f_ + a) + Z * h for a, h in ((-.0010, 0), (.0010, 0), (.0007, .0058 if 0 < i < n1 - 1 else .0014), (-.0007, .0058 if 0 < i < n1 - 1 else .0014))] for i, p in enumerate(mid[:-1])], K))
    ears.append(plate([(a, b - .0045) for a, b in rrect(.036, .027, .4)], .0036, e1, X, Y, holes=[[(a, b) for a, b in stadium(.010, .0068, 6)]], material=K, bevel=.0006))
    xi, zi = min(((XY(*p).x, XY(*p).z) for p in op), key=lambda q: q[0] - .25 * q[1]); yi = fy(xi, zi); e2 = V((.332, -.560, .5886)); q0 = V((xi + .014, yi + .024, zi + .010)); q1 = V((e2.x + .016, e2.y - .016, e2.z)); hd = V((q1.y - q0.y, q0.x - q1.x, 0)).normalized()
    ears += [loft([[p + hd * a + Z * h for a, h in rrect(.022, .0036, .3)] for p in smooth_path([q0, q0.lerp(q1, .5) + Z * .007, q1 + Z * .0015, e2 + V((.004, -.004, 0))], 4)], K), plate(rrect(.026, .026, .4), .0036, e2 + V((0, .004, 0)), X, Y, holes=[[(a, b) for a, b in stadium(.009, .0066, 6)]], material=K, bevel=.0006)]
    lr('li_head_bolts', *[q for p in (e1, e2 + V((0, .004, 0))) for q in (bolt(p + Z * .0021, Z, .006, .020, 'zinc_yellow'), ring(p + Z * .0026, Z, .0088, .0033, .0010, 'zinc_yellow', 24, .0003))])
    return [tray, *ears]
def head_nb():
    S = Front(skin.CURVES['lamp']); op = S.loop; out = inset(op, RUB); L = S.L; H = max(p[1] for p in out) - min(p[1] for p in out); face = .0010; T0 = .0030; bx = (-L / 2, L / 2, -H / 2, H / 2)
    turn = soft(on_(S, [(463, 607), (456, 618), (442, 625), (423, 626), (404, 619), (390, 607), (386, 592), (394, 577), (411, 564), (434, 559), (452, 563), (461, 574), (465, 590)]), 60)
    main = soft(on_(S, [(473, 585), (473, 608), (485, 631), (503, 647), (535, 660), (573, 666), (624, 667), (666, 657), (691, 636), (702, 604), (698, 576), (682, 562), (652, 553), (612, 550), (566, 550), (519, 552), (494, 558), (480, 569)]), 96)
    turn, main = kept(turn, out, .0045, 60), kept(main, out, .0045, 96); patch = soft(on_(S, [(462, 583), (461, 602), (467, 618), (487, 615), (520, 604), (560, 592), (592, 577), (606, 560), (604, 547), (572, 546), (533, 547), (500, 549), (478, 561)]), 60, 1)
    patch = kept(patch, main, .0010, 60)
    # glass: smooth outside; inside clear before the reflector, flutes round it, level flutes before the turn lamp, a field of fine ones low on the inner side
    rb = inset(resample(out, .0050), .0024); edge = lambda k, *q: np.minimum.reduce([away(k, l) for l in q]); lm, lt, lp = (resample(q, .0045) for q in (main, turn, patch))
    s1 = strokes(lambda P: within(P, rb) & ~within(P, lm) & ~within(P, lt) & (edge(P, rb, lm, lt) > .0005), bx, 62, .0027, .0011, .006); s2 = strokes(lambda P: within(P, lt) & (away(P, lt) > .0006), bx, 3, .0046, .0016, .005); s3 = strokes(lambda P: within(P, lp) & (away(P, lp) > .0005), bx, 28, .0028, .0008, .008)
    along = lambda u, v, deg, p: ((-u + bx[0] / 2 + bx[1] / 2) * sin(math.radians(deg)) + v * cos(math.radians(deg))) / p % 1
    def tone(u, v):
        if inside((u, v), lt): return 'glass_lamp' if along(u, v, 3, .0046) < .5 else 'lens_flute_clear_g3'
        if inside((u, v), lp): return 'glass_lamp' if along(u, v, 28, .0028) < .5 else 'lens_flute_clear_g3'
        if inside((u, v), lm): return 'glass_lamp'
        return 'lens_flute_g5' if along(u, v, 62, .0027) < .5 else 'lens_flute_clear_g5'
    lr('li_head_lens', cover(S, out, [lm, lt, lp], s1 + s2 + s3, tone), smooth=24)
    # places behind the glass: optical axis of the main lamp level to the front
    A = V((.620, 0, .606)); y0 = -.392; F = .0300; fy = lambda x, z: float(skin.front_y(x, z)); XY = lambda u, v, d=0: S(u, v, -d); dish_, wall_, collar = dish(S, main, A, y0, F)
    # face between the two lamps, bowl of the turn lamp
    face_ = slab(S, inset(out, .0036), [inset(main, -.0008), inset(turn, -.0006)], .0088, .0104, 'reflector_g6', rim=.012); tc = on_(S, [(428, 590)])[0]; tw = rays(inset(turn, -.0008), tc, 48); tb = morph(S, tw, circle(.0125, 48, tc), .0098, .0560, 'reflector_g6', .0010, 8)
    lr('li_head_reflector', dish_, wall_, collar, face_, tb)
    # amber cap before the turn bulb: seen through the clear glass
    ti = inset(turn, .0016); dome = lambda u, v: -.0170 + .0045 * min(1, edge_dist((u, v), ti) / .012)
    cap_ = lens(ti, S, pyramid(.0038, .0011, *tc), .0016, ([tc[0] + .0019 * k for k in range(-30, 31)], [tc[1] + .0019 * k for k in range(-26, 27)]), inner='lens_amber_mid', front=dome, rim=.0035, coarse=.009)
    for k, q in enumerate(cap_.data.materials):
        if 'smoke' in q.name: cap_.data.materials[k] = mat('lens_amber_mid')
    lr('li_head_turn_filter', cap_, smooth=22)
    # black housing: tray behind the glass, deep box round the reflector, cup round the turn lamp, neck with the rubber cover, two ears
    K = 'black_plastic'; deep = box_(S, main, A, y0, F); cup = morph(S, rays(inset(turn, -.0040), tc, 48), circle(.0195, 48, tc), .0270, .0590, K, .0018, 6); cp, ca = out_of(S, *tc, .0590); neck = ring(cp, ca, .0205, .0135, .0040, K, 40, .0006)
    lr('li_head_housing', *mount(S, op, out), deep, cup, neck)
    # bulb 9003: two filaments in line with the axis, flange with three lugs, three blades; a dark cap before it hides it from the front
    b = A + Y * y0; f = -Y; B_ = lambda d: b + f * d
    lr('li_head_bulb', lathe([(.006, 0), (.006, .0086), (.043, .0086), (.050, .0070), (.0525, .0030), (.053, 0)], b, f, 36, 'glass_clear'), lathe([(.0425, .0089), (.0500, .0074), (.0530, .0034), (.0535, 0), (.0530, 0), (.0525, .0030), (.0497, .0070), (.0425, .0086)], b, f, 36, 'black_paint', closed=True), lathe([(-.0060, 0), (-.0060, .0110), (-.0010, .0120), (-.0010, .0190), (.0006, .0190), (.0006, .0125), (.0060, .0110), (.0085, .0092), (.0085, 0)], b, f, 40, 'zinc'), *[box(b + V((.0195 * cos(t), 0, .0195 * sin(t))), (.007, .0014, .006), 'zinc', .0004, rot=Matrix.Rotation(-t, 3, 'Y')) for t in (pi / 2, pi / 2 + TAU / 3, pi / 2 - TAU / 3)], cyl(B_(-.0060), B_(-.0130), .0105, 'black_plastic', 32, bevel=.0008), *[box(B_(-.0190) + V((s * .0065, 0, z)), (w, .013, t), 'brass', .0002) for s, z, w, t in ((-1, 0, .0008, .008), (1, 0, .0008, .008), (0, .0062, .008, .0008))])
    for n2, d0, z in (('low', .0330, .0012), ('high', .0240, -.0010)): lr('li_head_bulb_' + n2, spring(B_(d0) + Z * z, B_(d0 + .0055) + Z * z, .0008, .0003, 9, 'filament', 5), leg(B_(.008) + V((.003, 0, z)), B_(d0 - .002) + V((.003, 0, z)), B_(d0) + Z * z), leg(B_(.008) + V((-.003, 0, z)), B_(d0 + .0070) + V((-.003, 0, z)), B_(d0 + .0055) + Z * z), *([sheet([[B_(d0 + d) + V((.0042 * cos(t), 0, -.0042 * sin(t))) for t in [pi * i / 8 for i in range(9)]] for d in (-.001, .003, .0068)], .0003, 'steel', subdiv=0)] if n2 == 'low' else []))
    lr('li_head_shield', lathe([(.0560, .0145), (.0680, .0135), (.0720, .0095), (.0730, 0), (.0722, 0), (.0712, .0090), (.0674, .0127), (.0560, .0137)], b, f, 40, 'reflector'), *[tube([B_(.060) + V((.0139 * cos(t), 0, .0139 * sin(t))), B_(.030) + V((.0200 * cos(t), 0, .0200 * sin(t))), B_(.0015) + V((.0185 * cos(t), 0, .0185 * sin(t)))], .0010, 'reflector', 8) for t in (pi / 2 + .5, -pi / 2 - .5)])
    lr('li_head_bulb_spring', tube(smooth_path([B_(-.0022) + V((.022, 0, .012)), B_(-.0026) + V((.010, 0, .0135)), B_(-.0026) + V((-.010, 0, .0135)), B_(-.0026) + V((-.0165, 0, 0)), B_(-.0026) + V((-.010, 0, -.0135)), B_(-.0026) + V((.010, 0, -.0135)), B_(-.0022) + V((.022, 0, -.012))], 6), .0006, 'steel', 8))
    lr('li_head_bulb_boot', lathe([(.004, .0400), (-.018, .0400), (-.0215, .0380), (-.0220, .0300), (-.0190, .0290), (-.0190, .0240), (-.0230, .0225), (-.0230, .0160), (-.0280, .0150), (-.0280, .0128), (-.0214, .0128), (-.0214, .0212), (-.0172, .0226), (-.0172, .0302), (-.0202, .0312), (-.0200, .0368), (-.0170, .0386), (.004, .0386)], b + Y * .0000, f, 48, 'rubber', closed=True))
    # turn and parking lamp
    p, a = out_of(S, *tc, .0615); twist_socket('li_turn_socket', p, a, .0118, .030); bulb('li_turn_bulb', p - a * .0030, a, True, fil=('turn', 'park'), s=.98)
    # two aiming screws: height at the upper outer corner, sideways low on the inner side
    aim('li_head_aim_out', V((A.x + .050, y0 - .010, A.z + .042)), (-.1, -1, -.05), .062, 'connector_green' if 'connector_green' in MATS else 'white_plastic'); aim('li_head_aim_in', V((A.x - .118, y0 - .022, A.z - .034)), (0, -1, 0), .030, 'white_plastic')

def head_01():
    """2001-05: three fields behind one clear cover: projector for low beam outside, high beam with its own bulb in the middle, turn lamp inside."""
    S = Front(skin.CURVES['lamp']); op = S.loop; out = inset(op, RUB); L = S.L; H = max(p[1] for p in out) - min(p[1] for p in out); bx = (-L / 2, L / 2, -H / 2, H / 2)
    turn = soft(on_(S, [(387, 594), (389, 607), (396, 616), (411, 623), (430, 624), (446, 617), (454, 605), (456, 591), (452, 574), (437, 565), (418, 566), (400, 575), (390, 585)]), 60)      # the three fields: from solved photos of the left and the right lamp, which agree within 4 mm
    high = soft(on_(S, [(460, 597), (462, 614), (471, 630), (486, 643), (506, 651), (528, 655), (550, 655), (567, 650), (578, 641), (582.5, 632), (577, 618), (575.5, 600), (575, 583), (571, 566), (558, 554), (535, 551), (506, 554), (483, 562), (468, 574), (462, 586)]), 96, 1)
    low = soft(on_(S, [(587, 632), (593, 643), (606, 655), (624, 660), (645, 659), (664, 651), (681, 637), (692, 616), (692, 592), (682, 570), (664, 554), (645, 549), (625, 547), (602, 548), (587, 555), (577, 565), (579.5, 583), (580.5, 602), (582, 618)]), 96, 1)
    turn, high, low = kept(turn, out, .0046, 60), kept(high, out, .0046, 96), kept(low, out, .0046, 96); cl = on_(S, [(630, 620)])[0]
    fan_l, band_l = (on_(S, q) for q in ([(505, 648), (512, 642), (522, 637), (540, 632.5), (560, 630.5), (580, 630.5)], [(494, 645), (506, 633), (526, 621), (554, 612.5), (575, 611.5)])); over = lambda P, l: np.asarray(P)[:, 1] > np.interp(np.asarray(P)[:, 0], [q[0] for q in l], [q[1] for q in l])          # upper part clear, a satin band under it, flutes below
    rb = inset(resample(out, .0050), .0024); lt, lh, ll = (resample(q, .0045) for q in (turn, high, low)); sun = circle(.0430, 48, cl); cut_ = [([(q[0], q[1]) for q in smooth_path([(a, b, 0) for a, b in l], 5) if inside((q[0], q[1]), high) and edge_dist((q[0], q[1]), lh) > .0006], 0.) for l in (fan_l, band_l)]; inn = lambda P, *q: np.logical_or.reduce([within(P, l) for l in q])
    edge = lambda k, *q: np.minimum.reduce([away(k, l) for l in q]); G_, P1, P2 = 112, .0036, .0034; tv = on_(S, [(420, 598)])[0][1]; border = '_dark' if TURBO else '_soft'
    s1 = strokes(lambda P: within(P, rb) & ~inn(P, lt, lh, ll) & (edge(P, rb, lt, lh, ll) > .0005), bx, G_, P1, .0012, .006); s2 = strokes(lambda P: within(P, lh) & ~over(P, [(q[0], q[1] - .0006) for q in band_l]) & (away(P, lh) > .0005), bx, G_, P2, .0008, .007) + strokes(lambda P: within(P, ll) & ~within(P, sun) & (away(P, ll) > .0005), bx, G_, P2, .0008, .007) + cut_ + strokes(lambda P: within(P, lt) & (away(P, lt) > .0005) & (P[:, 1] > tv), bx, 97, .0052, .0008, .007)
    along = lambda u, v, p: ((-u) * sin(math.radians(G_)) + v * cos(math.radians(G_))) / p % 1
    def tone(u, v):
        if inside((u, v), lt): return 'glass_lamp' if v < tv or ((-u) * sin(math.radians(97)) + v * cos(math.radians(97))) / .0052 % 1 < .5 else 'lens_flute_clear_g3'
        if inside((u, v), lh):
            if over([(u, v)], fan_l)[0]: return 'glass_lamp'
            return 'lens_band_clear_g5' if over([(u, v)], band_l)[0] else 'glass_lamp' if along(u, v, P2) < .5 else 'lens_flute_clear_g3'
        if inside((u, v), ll): return 'glass_lamp' if inside((u, v), sun) or along(u, v, P2) < .5 else 'lens_flute_clear_g3'
        return f'lens_flute{border}_g5' if along(u, v, P1) < .5 else 'lens_flute_clear_g5'
    lr('li_head_lens', cover(S, out, [lt, lh, ll], s1 + s2, tone), smooth=24)
    # reflectors: mirrors for the high beam, smooth bowl for the turn lamp, silver mask that runs in to the projector's ring
    A = V((.5280, 0, .6020)); y0, F = -.4750, .0240; dish_, wall_, collar = dish(S, high, A, y0, F, .0130, .0220, .05); collar = ring(A - Y * .0002 + Y * (y0 - .0010), Y, .0185, .0094, .0030, 'reflector_g6', 48, .0008); B = V((.6300, 0, .6200)); yl = -.4700; tc = on_(S, [(422, 594)])[0]; DARK = 'bezel_dark' if TURBO else 'reflector_dim_g6'                 # the turbo car's lamps are dark inside round the bowls
    face_ = slab(S, inset(out, .0026), [inset(q, -.0007) for q in (turn, high, low)], .0088, .0104, DARK, rim=.012); tb = morph(S, rays(inset(turn, -.0009), tc, 48), circle(.0125, 48, tc), .0098, .0660, 'reflector_g6', .0010, 8)
    lp = [S(u, v, -.0098) for u, v in inset(low, -.0009)]; ang = [math.atan2(p.z - B.z, p.x - B.x) for p in lp]; ri = lambda r, y: [V((B.x + r * cos(a), y, B.z + r * sin(a))) for a in ang]; mix = lambda a, b, t, k: [p.lerp(q, t) + Y * (k * sin(pi * t)) for p, q in zip(a, b)]; e0 = ri(.0418, yl + .0020)
    m0 = [mix(lp, e0, t / 6, .006) for t in range(7)]; mask = loft(m0 + [[p + Y * .0012 for p in q] for q in m0[::-1]], DARK, cap=False, closed=True)
    lr('li_head_reflector', dish_, wall_, collar, face_, tb, mask)
    # projector: ring, glass lens flat behind and domed before, plate that cuts the beam off, bowl of steel with the bulb at its back
    c = B + Y * yl; f = -Y; dome = [(.0040 + .0140 * (1 - (r / .0305) ** 2), r) for r in np.linspace(0, .0305, 14)]
    lr('li_head_proj_lens', lathe([*dome, (.0010, .0306), (-.0010, .0306), (-.0010, 0)], c, f, 56, 'lens_projector_clear_g1'), smooth=30)
    lr('li_head_projector', lathe([(.0052, .0307), (.0060, .0318), (.0050, .0372), (-.0015, .0372), (-.0015, .0307)], c, f, 56, 'black_paint', closed=True), lathe([(.0048, .0374), (.0056, .0384), (.0010, .0405), (-.0030, .0405), (-.0030, .0388), (-.0460, .0380), (-.0500, .0405), (-.0520, .0405), (-.0525, .0360), (-.0650, .0320), (-.0780, .0240), (-.0860, .0150), (-.0890, .0150), (-.0890, .0135), (-.0850, .0135), (-.0770, .0222), (-.0640, .0302), (-.0510, .0340), (-.0450, .0362), (-.0015, .0374)], c, f, 56, 'reflector_g6', closed=True), smooth=30)
    lr('li_head_shutter', plate([(-.0332, -.0010), *[(.0332 * cos(t), .0332 * sin(t)) for t in np.linspace(pi + .03, TAU - .03, 22)], (.0332, -.0010), (.0060, -.0010), (.0020, .0014), (-.0060, .0014)], .0008, c - f * .0370, X, Z, (), 'black_paint', .0002))
    def capsule(pid, fil, b):
        """Bulb with one filament and its own plug (HB3 or HB4): glass finger, metal collar, plastic foot with three lugs and a plug to the side."""
        Q = lambda d: b + f * d; K2 = 'grey_plastic' if fil.endswith('low') else 'black_plastic'
        lr(pid, lathe([(.008, 0), (.008, .0060), (.040, .0060), (.0440, .0045), (.0462, .0020), (.0465, 0)], b, f, 28, 'glass_clear'), lathe([(.0010, 0), (.0010, .0088), (.0100, .0088), (.0110, .0074), (.0110, .0064), (.0102, 0)], b, f, 32, 'steel'), ring(Q(-.0010), f, .0108, .0085, .0024, 'rubber', 36, .0010), lathe([(-.0250, 0), (-.0250, .0112), (-.0070, .0112), (-.0070, .0160), (-.0030, .0160), (-.0030, .0100), (.0012, .0092), (.0012, 0)], b, f, 40, K2), *[box(Q(-.0050) + V((.0165 * cos(t), 0, .0165 * sin(t))), (.0060, .0036, .0050), K2, .0006, rot=Matrix.Rotation(-t, 3, 'Y')) for t in (.6, .6 + TAU / 3, .6 + 2 * TAU / 3)], *connector(Q(-.0180) - Z * .008, (0, .35, -1), .019, .012, .020, [(-.22, 0), (.22, 0)], K2))
        lr(fil, spring(Q(.0290), Q(.0345), .0009, .0003, 9, 'filament', 5), leg(Q(.010) + V((.003, 0, 0)), Q(.0265) + V((.003, 0, 0)), Q(.0290)), leg(Q(.010) + V((-.003, 0, 0)), Q(.0365) + V((-.003, 0, 0)), Q(.0345)))
    capsule('li_head_bulb', 'li_head_bulb_low', c - f * .0900); capsule('li_head_beam_bulb', 'li_head_bulb_high', A + Y * (y0 + .0040))
    # housing: tray, a box round each lamp, cup for the turn lamp; two rubber covers
    K = 'black_plastic'; yb = yl + .0990; cup = morph(S, rays(inset(turn, -.0040), tc, 48), circle(.0195, 48, tc), .0270, .0690, K, .0018, 6); cp, ca = out_of(S, *tc, .0690)
    lr('li_head_housing', *mount(S, op, out), box_(S, high, A, y0, F, .0330, .0310, .0180), box_(S, low, B, yb, .030, .0385, .0365, .0140), cup, ring(cp, ca, .0205, .0135, .0040, K, 40, .0006))
    lr('li_head_bulb_boot', lathe([(-.004, .0402), (-.016, .0402), (-.0190, .0390), (-.0200, .0330), (-.0300, .0310), (-.0440, .0240), (-.0560, .0215), (-.0580, .0170), (-.0560, .0170), (-.0545, .0198), (-.0425, .0224), (-.0288, .0293), (-.0180, .0313), (-.0172, .0372), (-.004, .0386)], B + Y * yb, f, 48, 'rubber', closed=True))
    lr('li_head_beam_boot', lathe([(-.004, .0346), (-.0190, .0346), (-.0215, .0335), (-.0222, .0260), (-.0190, .0245), (-.0190, .0190), (-.0230, .0180), (-.0230, .0122), (-.0208, .0122), (-.0208, .0162), (-.0170, .0176), (-.0170, .0258), (-.0198, .0272), (-.0196, .0322), (-.004, .0331)], A + Y * y0, f, 48, 'rubber', closed=True))
    p, a = out_of(S, *tc, .0715); twist_socket('li_turn_socket', p, a, .0118, .030); bulb('li_turn_bulb', p - a * .0030, a, True, True, fil=('turn', 'park'), s=.98); recolour('li_turn_bulb', 'lens_amber', 'bulb_amber')
    aim('li_head_aim_out', V((.5830, y0 + .0400, .6420)), (-.1, -1, -.05), .055, 'connector_green' if 'connector_green' in MATS else 'white_plastic'); aim('li_head_aim_in', V((.5000, y0 + .0220, .5480)), (0, -1, 0), .030, 'white_plastic')

# ================================================================== side markers: lamp in the nose, plain reflector at the back
def marker_nb(pid, name, out_, colour, lamp):
    c = skin.OPENINGS[name]; c0 = skin.nearest([c['centre']])[0]; z = float(c0[2]); w, h = c.get('size', (.152, .043)); q_ = [skin.nearest([[float(c0[0]) - d_ * .30 * out_, float(c0[1]) + d_, z]])[0] for d_ in np.linspace(-w / 2, w / 2, 25)]
    S = Skin(sorted((float(p[0]), float(p[1])) for p in q_), z, out_, size=.055); L, H = .1505, .0380; ol = stadium(L, H, 14); crown = lambda u, v: .0020 - .0040 * abs(v / (H / 2)) ** 2.5 - .0010 * abs(u / (L / 2)) ** 8; scr = [(s * (L / 2 - .0145), 0) for s in (-1, 1)]; hol = [circle(.0030, 16, q) for q in scr]; win = lambda u, v: lamp and abs(u) < .0165 and abs(v) < .0065; p_ = .0026
    rel = lambda u, v: .0010 * (1 - (2 * (u / .0052 % 1) - 1) ** 2) if win(u, v) else pyramid(p_, .0011)(u, v)
    lr(pid + '_lens', lens(ol, S, rel, .0024, ([k * p_ for k in range(-30, 31)], [k * p_ for k in range(-8, 9)]), inner=colour, holes=hol, centres=True, wall=.0085, front=crown, rim=.0035, coarse=.009, tone=lambda u, v: colour if win(u, v) or min(hypot(u - a, v - b) for a, b in scr) < .0062 or edge_dist((u, v), ol) < .0032 or abs(u / p_ - math.floor(u / p_) - .5) > abs(v / p_ - math.floor(v / p_) - .5) else colour + '_reflex'), smooth=20)
    bo = resample(inset(ol, .0004), .005); hb = ([circle(.0105, 24)] if lamp else []) + [circle(.0024, 12, q) for q in scr]; c, fa = field(bo, grid(-L / 2, L / 2, .012), grid(-H / 2, H / 2, .012), hb, .002, rim=.005); fl = new('base', [S(u, v, -.0092) for u, v in c], fa, 'grey_plastic'); mod(fl, 'SOLIDIFY', thickness=.0018, offset=0)
    more = [morph(S, circle(.0150, 32), circle(.0098, 32), .0095, .0270, 'grey_plastic', .0020, 5), morph(S, ellipse(.040, .0135, (0, 0), 40, 3), circle(.0104, 40), .0060, .0092, 'white_plastic', .0008, 3)] if lamp else []
    lr(pid + '_housing', fl, *more, *[cyl(S(u, v, -.0095), S(u, v, -.0150), .0016, 'grey_plastic', 12, bevel=.0004) for u, v in ((-.030, .009), (.030, -.009))])
    fo = lambda k, d: [S(u, v, -d) for u, v in inset(ol, k)]; hi = ellipse(.0220, .0148, (0, 0), len(ol), 2.6); lr(pid + '_gasket', loft([fo(.0002, .0102), fo(-.0006, .0125), fo(.0002, .0148), [S(u, v, -.0148) for u, v in hi], [S(u, v, -.0102) for u, v in hi]], 'gasket', cap=False, closed=True))
    lr(pid + '_screws', *[screw(*out_of(S, *q, .0022), .0036, .022, 'steel', .80) for q in scr])
    if lamp: p, n = out_of(S, 0, 0, .0265); twist_socket(pid + '_socket', p, n, .0094, .026); wedge(pid + '_bulb', p - n * .0045, n)

# ================================================================== high brake lamp in the boot lid
def high_nb():
    B = skin.OPENINGS['brake_light']['centre']; c = V((0, float(skin.rear_y(0, B[2])), B[2])); W, H = .1465, .0222; sk = lambda u, v: float(skin.rear_y(abs(u), c.z + min(v, .0200))) - c.y; S = lambda u, v, w=0: c + V((u, w + sk(u, v) * max(0, min(1, (w + .050) / .028)), v)); win = stadium(W, H, 28, .92); G = 'grey_plastic'; ov = lambda k, d, o=0: [S(u, v, -d) for u, v in stadium(W + k, H + k, 28, .92)]
    lens_ = lens(win, S, lambda u, v: .0009 * (1 - (2 * (u / .0030 % 1) - 1) ** 2) if edge_dist((u, v), win) > .0035 else 0, .0026, ([k * .00075 for k in range(-98, 99)], grid(-H / 2, H / 2, .0037)), inner='lens_red', wall=.012, front=lambda u, v: .0026 - .0020 * abs(v / (H / 2)) ** 2.5 - .0010 * abs(u / (W / 2)) ** 6, rim=.0024, tone=lambda u, v: 'lens_red_reflex_5' if edge_dist((u, v), win) < .0035 else 'lens_red_low' if abs(v / .0037 - math.floor(v / .0037) - .5) > .40 else 'lens_red')
    one('li_high_lens', lens_, loft([ov(-.0004, .0095), ov(.0125, .0110), ov(.0125, .0200), ov(.0095, .0200), ov(.0095, .0134), ov(-.0030, .0118)], 'lens_red', cap=False, closed=True), *[box(S(u, .0170, -.0160), (.0016, .008, .0030), 'lens_red', .0004) for u in [-.064 + .016 * k for k in range(9)]], smooth=20)
    one('li_high_gasket', loft([ov(.0014, .0092), ov(.0014, .0012), ov(.0040, .0004), ov(.0052, .0030), ov(.0112, .0078), ov(.0112, .0106)], 'rubber', cap=False, closed=True))
    dep = lambda k: .0210 + .0420 * sin(pi / 2 * k / 8); wd = lambda k, a, b: stadium(max(.036, a * cos(pi / 2 * k / 8) ** .8), b - .008 * sin(pi / 2 * k / 8), 14, .4)
    dome = [[S(u, v, -dep(i)) for u, v in wd(i, .142, .0370)] for i in range(9)] + [[S(u, v, -dep(i) + .0018) for u, v in wd(i, .138, .0335)] for i in range(8, -1, -1)]
    wing = [o for s in (-1, 1) for o in (plate(round_poly([(-.021, -.0140), (.016, -.0140), (.021, -.0100), (.021, .0090), (.014, .0140), (-.021, .0140)], .003), .0024, S(s * .0905, -.0060, -.0240), (1, 0, 0) if s > 0 else (-1, 0, 0), Z, holes=[(.006, 0, .0050)], material=G, bevel=.0005), box(S(s * .0790, -.0060, -.0300), (.0022, .013, .022), G, .0004), box(S(s * .0985, -.0060, -.0180), (.0060, .013, .0100), G, .0012))]
    ribs = [box(S(u, 0, -.0275), (.0014, .013, .034), G, .0003, rot=Matrix.Rotation(a, 3, 'Y')) for u, a in ((-.058, .6), (-.046, -.6), (.046, .6), (.058, -.6))]
    one('li_high_housing', loft(dome, G, cap=False), loft([[S(u, v, -d) for u, v in o] for o, d in ((stadium(.150, .0410, 14, .4), .0196), (stadium(.150, .0410, 14, .4), .0222), (stadium(.137, .0335, 14, .4), .0222), (stadium(.137, .0335, 14, .4), .0196))], G, cap=False, closed=True), loft([[S(u, v, -d) for u, v in o] for o, d in ((stadium(.135, .0325, 14, .4), .0215), (stadium(.036, .0250, 14, .4), .0590), (stadium(.036, .0250, 14, .4), .0598), (stadium(.137, .0330, 14, .4), .0220))], 'reflector', cap=False, closed=True), *wing, *ribs)
    p = S(0, 0, -.0660); twist_socket('li_high_socket', p, Y, .0118, .032, add=one); wedge('li_high_bulb', p - Y * .004, Y, .0074, .0365, add=one)

# ================================================================== plate lamps: small clear boxes in the roof of the recess, pushed sideways and pulled out
def plate_nb():
    P_ = skin.OPENINGS.get('plate_lamp', {}); c = V(P_.get('centre', (.1250, 3.0235, .7408))); n = V(P_.get('n', (0, .30, -.954))).normalized(); t = X; v_ = n.cross(t).normalized(); Q = lambda a, b, w=0: c + t * a * 1.18 + v_ * b + n * w; K = 'black_plastic'; R_ = lambda a, b, w, k=.18: [Q(x, y, w) for x, y in rrect(a, b, k)]
    lr('li_plate_base', loft([R_(.0560, .0300, .0002), R_(.0560, .0300, .0018), R_(.0540, .0280, .0026), R_(.0390, .0220, .0026), R_(.0390, .0220, .0002)], K, cap=False, closed=True), loft([R_(.0420, .0240, .0004), R_(.0410, .0230, -.0140), R_(.0230, .0200, -.0150), R_(.0230, .0200, -.0134), R_(.0390, .0212, -.0126), R_(.0390, .0220, .0004)], K, cap=False, closed=True), *[box(Q(s * .0235, 0, -.0040), (.0030, .010, .0060), K, .0006) for s in (-1, 1)])
    lr('li_plate_lens', loft([R_(.0380, .0214, .0006), R_(.0376, .0210, .0050), R_(.0330, .0170, .0088), R_(.0300, .0140, .0088), R_(.0345, .0182, .0042), R_(.0350, .0186, .0006)], 'glass_clear', cap=False, closed=True), loft([R_(.0331, .0171, .0088), R_(.0331, .0171, .0074)], 'glass_clear'), *[box(Q(-.0120 + .0040 * k, 0, .0070), (.0010, .0120, .0010), 'glass_clear', .0002) for k in range(7)], smooth=25)
    p = Q(0, 0, -.0145); twist_socket('li_plate_socket', p, n, .0068, .022); wedge('li_plate_bulb', p - n * .003, n, .0040, .0190)

# ================================================================== fog lamps (an option): the earlier car's lamp in the corner of the nose, on a flat steel ring bracket
def shift(prefix, d, rot=0, about=None):
    for k, o in list(PARTS.items()):
        if k.startswith(prefix): s = -1 if k.endswith('_r') else 1; apply(o); a = V(about) if about else V((0, 0, 0)); a.x *= s; T = Matrix.Translation(V((s * d[0], d[1], d[2]))) @ Matrix.Translation(a) @ Matrix.Rotation(rot * s, 4, 'Z') @ Matrix.Translation(-a); o.data.transform(T)
def fogs_nb():
    fogs(); gone('li_fog_bracket_l', 'li_fog_bracket_r'); O = skin.OPENINGS['fog']; c0 = V((.235, -.660, .322)); x, y, z = O['centre']; c = V((x, float(skin.front_y(x, z)) + .056, z))
    if 'fog_lamp' in skin.OPENINGS: x, y, z = skin.OPENINGS['fog_lamp']['centre']; c = V((x, y + .0015, z))          # 2001-05: seat in the new nose, solved from two road photos
    shift('li_fog_', c - c0); K = 'black_paint'; q = c + V((0, .0300, 0))
    if LATE:          # from 2001 the lamp sits in a black plastic plate with a screw in every corner and one below that sets the beam
        # a deep smooth glass that stands free of the plate; behind it a bowl of eight flat fields and a round shade before the bulb, all seen through the glass
        gone(*[k + q_ for k in ('li_fog_lens', 'li_fog_reflector', 'li_fog_housing') for q_ in ('_l', '_r')]); R8, tm = .0400, TAU / 8
        lr('li_fog_lens', lathe([(-.0016, 0), (-.0012, .0180), (-.0003, .0320), (.0012, .0405), (.0036, .0434), (.0235, .0443), (.0240, .0455), (.0268, .0455), (.0268, .0422), (.0060, .0412), (.0036, .0385), (.0022, .0310), (.0013, .0175), (.0009, 0)], c, Y, 72, 'glass_clear'))
        dep = lambda r, t: .0095 + .0410 * (1 - (r * cos((t + tm / 2) % tm - tm / 2) / R8) ** 2); bowl8 = lambda r, e: [c + V((r * cos(t), dep(r, t) + e, r * sin(t))) for t in [TAU * k / 96 for k in range(96)]]; rr = [R8 * k / 12 for k in range(12, 2, -1)]
        lr('li_fog_reflector', loft([bowl8(r, 0) for r in rr] + [bowl8(r, .0012) for r in rr[::-1]], 'reflector', cap=False, closed=True), lathe([(.0222, 0), (.0224, .0110), (.0232, .0130), (.0246, .0130), (.0246, 0)], c, Y, 40, 'reflector'), *[tube([c + V((j * .0060, .0240, -.0112)), c + V((j * .0120, .0222, -.0322))], .0009, 'reflector', 8) for j in (-1, 1)], smooth=18)
        lr('li_fog_housing', lathe([(.0272, .0405), (.0272, .0458), (.0300, .0462), (.0390, .0455), (.0560, .0270), (.0660, .0240), (.0680, .0220), (.0680, 0), (.0655, 0), (.0655, .0215), (.0555, .0240), (.0378, .0430), (.0300, .0430), (.0290, .0405)], c, Y, 64, 'black_plastic'))
        cn = [(sx * .0465, sz * .0465) for sx in (-1, 1) for sz in (-1, 1)]; W2 = 'black_plastic'
        lr('li_fog_bracket', plate(rrect(.1140, .1140, .17), .0045, q, X, Z, [[(.0466 * cos(TAU * k / 48), .0466 * sin(TAU * k / 48)) for k in range(48)], *[(a, b, .0030) for a, b in cn]], W2, .0010), ring(q - Y * .0035, Y, .0530, .0468, .0070, W2, 56, .0008), box(q + V((0, .0010, -.0660)), (.0180, .0090, .0200), W2, .0010), *[bolt(q + V((a, -.0024, b)), -Y, .005, .014, 'zinc') for a, b in cn], cyl(q + V((0, -.0050, -.0670)), q + V((0, .0300, -.0670)), .0024, 'zinc', 14, bevel=.0004)); return
    # 1999-2000: the glass is 81 mm across (three photos), smaller than the earlier car's; a black ring fills the gap to the seat in the nose
    for k, o in PARTS.items():
        if k.startswith(('li_fog_lens', 'li_fog_reflector')): a = V((-c.x if k.endswith('_r') else c.x, c.y, c.z)); o.data.transform(Matrix.Translation(a) @ Matrix.Diagonal((.92, 1, .92, 1)) @ Matrix.Translation(-a))
    gone('li_fog_housing_l', 'li_fog_housing_r')
    lr('li_fog_housing', lathe([(.0012, .0412), (.0012, .0448), (.0032, .0454), (.0032, .0485), (.0070, .0495), (.0200, .0490), (.0380, .0390), (.0560, .0260), (.0660, .0240), (.0680, .0220), (.0680, 0), (.0655, 0), (.0655, .0215), (.0555, .0235), (.0370, .0365), (.0190, .0465), (.0130, .0448), (.0100, .0412)], c, Y, 64, 'black_plastic'), *[cyl(c + V((s * .046, .024, 0)), c + V((s * .056, .024, 0)), .0070, 'black_plastic', 20, bevel=.001) for s in (-1, 1)])
    lr('li_fog_bracket', plate([(r * cos(t), r * sin(t)) for r, t in [(.0610, TAU * k / 48) for k in range(48)]], .0025, q, X, Z, [[(.0480 * cos(TAU * k / 40), .0480 * sin(TAU * k / 40)) for k in range(40)]], K, .0005), plate(round_poly([(-.026, -.022), (.026, -.022), (.026, .026), (-.018, .030)], .006), .0025, q + V((-.066, .0028, -.030)), X, Z, [(-.010, .008, .0035), (.012, -.008, .0035)], K, .0005), loft([[p + V((0, a * .9, a * .3)) + X * h for a, h in rrect(.016, .0025, .3)] for p in smooth_path([q + V((-.020, .002, .056)), q + V((-.026, .006, .080)), q + V((-.030, .020, .100))], 4)], K), *[bolt(q + V((x_, .0045, z_)), Y, .006, .014, 'zinc') for x_, z_ in ((-.076, -.022), (-.054, -.038))], *[bolt(q + V((.0540 * cos(t), .0016, .0540 * sin(t))), Y, .005, .012, 'zinc') for t in (.2, .2 + TAU / 3, .2 + 2 * TAU / 3)])

def antenna_nb():
    """On the left rear deck: the same unit, mirrored."""
    ANT[:] = [float(a) for a in skin.POINTS['ant']]; LEAN[:] = [.11, .09, 1]; DRUM[:] = [-.002, .028, -.004]; MOTOR[:] = [(0, .010, .034), (0, .10, .99)]; antenna()          # drum further out, clear of the lining of the trunk
    for k in [k for k in PARTS if k.startswith('li_ant_')]: o = PARTS.pop(k); q = mirror(o, 'tmp_ant'); bpy.data.objects.remove(o); q.name = k; PARTS[k] = q
def side_lamps(): marker_nb('li_mark_front', 'marker_f', -1, 'lens_amber', True); marker_nb('li_mark_rear', 'marker_r', 1, 'lens_red', False)
def boot_nb(): boot_lamp(); shift('li_boot_switch', (.120, -.012, .021))          # its switch on the left of the lock, pressed by the lid's cross member (z .7755)
def washer_nb():
    """Without ABS the tank stands in the right rear corner of the engine bay. With it (the turbo car; for the others the pieces op_abs_wash_*) at the left rear."""
    tank_left()
    if YEAR >= 2004 and 'CAR_TURBO' in os.environ: return
    for k in [k for k in PARTS if k.startswith('li_wash_')]:
        if 'nozzle' in k: gone(k)
        else: o = PARTS.pop(k); o.name = 'op_abs' + k[2:]; PARTS[o.name] = o
    washer(); tank_right()
def tank_left():
    """Cars with ABS: the tank stands at the left rear of the engine bay, between the engine and the brake master cylinder (1999 workshop manual 09-19, photo of a 2004 car). The pump is the earlier one, on the tank's outer side."""
    W = 'white_plastic'; washer(); pc = V((.3340, .1850, .5800)); M = Matrix.Translation(pc) @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Translation(-V((.501, -.474, .315)))
    for k in ('li_wash_pump', 'li_wash_pump_grommet'): apply(PARTS[k]); PARTS[k].data.transform(M)
    gone('li_wash_tank', 'li_wash_tank_bolts', 'li_wash_pipe', 'li_wash_clip', 'li_wash_cap', 'li_wash_shield', 'li_wash_hose')
    R_ = lambda x0, x1, y0, y1, z, k=.30: [V(((x0 + x1) / 2 + a, (y0 + y1) / 2 + b, z)) for a, b in rrect(x1 - x0, y1 - y0, k)]; nk = V((.2660, .1830, 0)); unit = [(a / hypot(a, b), b / hypot(a, b)) for a, b in rrect(1, 1, .30)]; C_ = lambda r, z: [V((nk.x + a * r, nk.y + b * r, z)) for a, b in unit]; top = .7640
    one('li_wash_tank', loft([R_(.2480, .3080, .1480, .2160, .5380), R_(.2430, .3130, .1430, .2210, .5430), R_(.2400, .3150, .1400, .2220, .5900), R_(.2380, .3160, .1380, .2230, .6500), R_(.2200, .3160, .1360, .2230, .6780), R_(.2180, .3160, .1360, .2230, .7180), R_(.2230, .3120, .1410, .2200, .7280, .34), R_(.2300, .3020, .1480, .2160, .7340, .4), C_(.0325, .7380), C_(.0295, .7430), C_(.0285, .7500), C_(.0285, top)], W),
        ring(nk + Z * (top - .010), Z, .0300, .0280, .0030, W, 40, .0008), *[plate(rrect(.024, .022, .45), .0036, q, u, Z, holes=[(0, .003, .0036)], material=W, bevel=.0008) for q, u in ((V((.2300, .2215, .7220)), X), (V((.2990, .1375, .7220)), X))])
    one('li_wash_tank_bolts', *[bolt(V((x, y, .7250)), Y * d, .006, .014) for x, y, d in ((.2300, .2198, -1), (.2990, .1392 - .0035, -1))])
    t = nk + Z * top; one('li_wash_cap', lathe([(-.010, .0288), (0, .0296), (.0008, .0318), (.0030, .0318), (.0042, .0305), (.0042, .0008), (.0024, .0008), (.0020, .0270), (-.010, .0274)], t + Z * .0004, Z, 56, W, closed=True), box(t + V((.0355, .004, .0022)), (.0130, .0150, .0024), W, .0008, rot=Matrix.Rotation(.2, 3, 'Z')), ring(t + V((0, 0, .0047)), Z, .0205, .0193, .0008, W, 40, .0002))
    s0 = pc + V((0, -.030, -.031)); hp = [s0, s0 + V((0, -.012, .004)), s0 + V((.003, -.014, .030)), V((.3360, .1420, .6600)), V((.3300, .1500, .7100)), V((.3240, .2150, .7540)), V((.3020, .3000, .7620)), V((.3020, .3600, .7620)), V((.3300, .3790, .7650)), V((.4600, .3800, .7680)), V((.5400, .3740, .7750)), V((.6050, .4000, .7900)), V((.6150, .4200, .7960))]
    one('li_wash_hose', tube(smooth_path(hp, 10), .0034, 'rubber', 12), box(V((.5400, .3740, .7750)), (.010, .008, .010), 'black_plastic', .001))
def horns():
    """One horn; the 2005 workshop manual names two, left and right, behind the bumper: the second as the mirror image (its place is an estimate)."""
    horn()
    if YEAR >= 2005:
        for k in [k for k in PARTS if k.startswith('li_horn_')]: n = 'li_horn2_' + k[8:]; PARTS[n] = mirror(PARTS[k], n)
for n_, f_ in dict(rear=tail_nb, hl=head_01 if LATE else head_nb, front=side_lamps, high=high_nb, plate=lambda: (plate_nb(), shift('li_plate_', (0, .0005, .0045))), boot=boot_nb, fog=fogs_nb, wipers=wipers, washer=washer_nb, horn=horns, ant=antenna_nb).items():
    if ONLY == [''] or n_ in ONLY:
        try: f_()
        except Exception:
            if not os.environ.get('LI_TRY'): raise
            import traceback; traceback.print_exc()
