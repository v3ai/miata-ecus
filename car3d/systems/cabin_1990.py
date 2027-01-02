"""What the cabin of the first years has otherwise; run inside cabin.py for YEAR < 1996.
   1990-93: dashboard without a passenger air bag (black top, a separate padded face below its seam), glove box lid, first radio, ash tray insert.
   Seams and lid solved from three photos of 1990 and 1991 cars (cameras fitted to vents, middle panel, dials and wheel; lines meet within 3 mm);
   which pieces there are after Mazda's 1990 parts catalogue, group 5560."""
# --- map lamps in the dashboard: two until 1993, beside glove box and under the lighter; in 1994-95 the passenger's one
def MAP(sx):
    """Frame of a map lamp and its opening in the side piece."""
    x, b = (.167, .0885) if sx > 0 else ((-.1765, .0365) if YEAR < 1994 else (-.1635, .0560)); G = flow(sx); s = FW(sx, x, b); p = G(s, b); n = (G(s, b, 1) - p).normalized(); u = V((-1, 0, 0)); u = (u - n * u.dot(n)).normalized(); F = Frame(p, u=u, v=n.cross(u))
    return F, onto(G, F, rr(-.0250, -.0152, .0250, .0152, .003, 3), s, b)
def map_lamps():
    B = 'black_plastic'
    for sx, n_ in ((1, 'l'), (-1, 'r')):
        if sx > 0 and YEAR >= 1994: continue
        F = MAP(sx)[0]; win_, sl = rr(-.0208, -.0128, .0208, -.0002, .0015, 3), rr(-.0075, .0045, .0075, .0095, .001, 2)
        tub = cut(F.plate(rr(-.0238, -.0140, .0238, .0140, .002), .0240, -.0120, B, bevel=.0008), [F.plate(rr(-.0222, -.0124, .0222, .0012, .001), .0300, -.0070, B, bevel=0), F.plate(rr(-.0222, .0028, .0222, .0124, .001), .0300, -.0070, B, bevel=0)])
        part('ca_map_lamp_' + n_, F.plate(rr(-.0268, -.0170, .0268, .0170, .0035, 4), .0030, .0012, B, [win_, sl], .0010, 3), tub, F.plate(rr(-.0050, .0050, .0010, .0090, .0008), .0060, .0010, 'black_plastic_gloss', bevel=.0008), F.lathe([(0, .0010), (.0003, .0009), (.0003, 0)], .0046, .0070, .0016, 'gauge_mark', 10), box(F.p(-.0190, -.0056, -.0100), (.0012, .0060, .0080), 'brass', .0002), box(F.p(.0190, -.0056, -.0100), (.0012, .0060, .0080), 'brass', .0002),
             *[tube(spath([F.p(.004 * q, .004, -.0235), F.p(.004 * q + .001, .008, -.034), F.p(.004 * q, .016, -.042)], 5), .0011, c, 8) for q, c in ((-1, 'wire_L/R'), (1, 'wire_R/W'))], plug(F.p(0, .0165, -.0430), -F.w + F.v * .8, F.v, .012, .009, .014, 2))
        o = [F.plate(rr(-.0205, -.0125, .0205, -.0005, .0013, 3), .0018, .0004, 'lens_clear', bevel=.0005)] + [F.plate(rr(-.0200, b - .0003, .0200, b + .0003, .0002, 1), .0010, -.0008, 'lens_clear', bevel=.0001, seg=1) for b in (-.0110 + .0015 * k for k in range(7))]; part('ca_map_lens_' + n_, *o)
        e = lambda s, a, b, r: (F.p(s * a, -.0056, -.0100), F.p(s * b, -.0056, -.0100), r)
        part('ca_map_bulb_' + n_, cyl(F.p(-.0125, -.0056, -.0100), F.p(.0125, -.0056, -.0100), .0044, 'glass_clear', 20, bevel=.0008), *[cyl(*e(s, .0125, .0170, .0046), 'brass', 20, bevel=.0008) for s in (-1, 1)], *[cyl(*e(s, .0170, .0182, .0016), 'brass', 10) for s in (-1, 1)], tube([F.p(-.0122 + .0244 * k / 40, -.0056 + .0005 * math.cos(k * 1.9), -.0100 + .0005 * math.sin(k * 1.9)) for k in range(41)], .00016, 'filament', 5))

if YEAR < 1994:
    # --- the seam between top pad and face; height and place by |x|
    _SEAM = [(0, .8448, .8132), (.12, .8487, .8141), (.20, .8516, .8153), (.30, .8558, .8178), (.40, .8610, .8207), (.50, .8693, .8225), (.55, .8755, .8221), (.607, .8838, .8212)]
    _LOWB = [(-.60, .419), (-.50, .418), (-.40, .414), (-.30, .412), (-.20, .421), (-.12, .431), (.20, .434), (.45, .4470), (.63, .4470)]          # lower edge of the face, as b of S
    _LIFT = [(0, 0, 0), (.35, .0005, .001), (.46, .002, .004), (.55, .007, .0105), (.577, .009, .0150), (.607, .010, .0160)]      # the top lies higher at the ends than in 1994-97
    SBL = lambda x: table(_LOWB, x)[0]
    _edge = lambda a: .0080 * ss((a - .604) / .018) - .0040 * ss((a - .6225) / .0070)            # raised edge beside the door; the side vents lie lower
    def SF(x, b):                                                 # body of the face: same shape on both sides, evenly from the middle panel out to the vents
        a = abs(x); p = S(0, b).lerp(S(-.27, b), .45 + .55 * ss((a - .06) / .21)) if a < .27 else S(-min(a, .600), b); return V((x, p.y + _edge(a), p.z))
    def seam(x):
        y, z = table(_SEAM, min(abs(x), .607)); return y + _edge(abs(x)), z - .0030 * ss((abs(x) - .612) / .017)
    def trow(x):
        r = rows(x); l3, l4 = table(_LIFT, abs(x)); y, z = seam(x); e = (y - .0015, z + .0042); q = (r[4][0], r[4][1] + l4); d = V((e[0] - q[0], e[1] - q[1], 0)).normalized()
        return [r[0], r[1], (r[2][0], r[2][1] + l3 * .5), (r[3][0], r[3][1] + l3), q, e, (e[0] + d.x * .02, e[1] + d.y * .02 - .004)]
    _trow = {}
    def trows(x):
        k = round(x, 5)
        if k not in _trow: _trow[k] = trow(x)
        return _trow[k]
    TS = surf(trows)                                              # top pad, b 0 at the windscreen .. .25 at the seam
    def frow(x):
        y, z = seam(x); a = V((0, y + .0020, z - .0036)); m, m2 = SF(x, .35), SF(x, .355); l = SBL(x); t = (m2 - m); t.x = 0; t.normalize(); m = V((0, m.y, m.z)); g = (m - a).length
        c1, c2 = a + V((0, .93, -.37)) * g * .36, m - t * g * .36; Q = [a * (1 - k) ** 3 + c1 * 3 * k * (1 - k) ** 2 + c2 * 3 * k * k * (1 - k) + m * k ** 3 for k in (0, .25, .5, .75, 1)]
        return [(q.y, q.z) for q in Q] + [(SF(x, b).y, SF(x, b).z) for b in (lerp(.35, l, .5), l)]
    _frow = {}
    def frows(x):
        k = round(x, 5)
        if k not in _frow: _frow[k] = frow(x)
        return _frow[k]
    FS = surf(frows)                                              # face pad, 0 at the seam .. .30 at its lower edge
    # side pieces and glove box surround reach up to the face: a strip of the same panel above L
    _strip = lambda x, b: L(x, 0).lerp(SF(x, SBL(x)), min(1.2, b / (SBL(x) - .45)))
    def off_(pos):
        def f(x, b, d=0):
            e = .0012; n = (pos(x + e, b) - pos(x - e, b)).cross(pos(x, b + e) - pos(x, b - e)).normalized(); n = n if n.y > 0 else -n; return pos(x, b) + n * d
        return f
    _sl = off_(_strip)
    def SL(x, b, d=0): return _sl(x, b, d) if b < 0 else L(x, b, d)
    flow_l = flow
    def flow(sx):
        g = flow_l(sx); a, w = abs(_fa(sx, 0).x), table(XO[sx], 0)[0]; return lambda s, b, d=0: SL(sx * lerp(a, w, s / .12), b, d) if b < 0 else g(s, b, d)
    def top(sx):
        a, w = abs(_fa(sx, 0).x), table(XO[sx], 0)[0]; e = lambda x: SBL(sx * x) - .45 + .0012; s = lambda x: .12 * (x - a) / (w - a)
        return [(s(x), e(x)) for x in np.linspace(a, w, 6)] if sx < 0 else [(0, e(a)), (s(.1690), e(.1690)), (s(.1735), -.0140), (s(.1830), -.0095), (s(.1960), -.0060), (s(.2030), -.0010), (.12, .001)]
    def end_line(sx):                                             # end panels beside the doors: under top pad and face
        x = .6200 * sx; P = [TS(x, b, -.006) for b in (.15, .17, .19, .21, .23, .246)] + [FS(x, .025 + .03 * k, -.006) for k in range(10)]; return [(p.y, p.z) for p in P]
    def vent_d(sx):                                               # side window nozzle, long way fore and aft in the top pad (measured: (0.579, 0.832, 0.829))
        x = .579 * sx; b = .204; p = TS(x, b); n = (TS(x, b, 1) - p).normalized(); u = V((-sx, 0, 0)); u = (u - n * u.dot(n)).normalized(); f = Frame(p, u=u, v=n.cross(u)); f.w = n; return f
    # a long slanted shape with six bars across; a = towards the middle of the car
    def DEM(e=0, sx=1): return side(round_poly([(-.0150 - e, -.0420 - e), (.0160 + e, -.0390 - e), (.0165 + e, .0290 + e * .6), (.0070 + e * .6, .0430 + e), (-.0090 - e * .6, .0430 + e), (-.0180 - e, .0260 + e * .5)], [.006, .006, .012, .010, .010, .014], 5), sx)
    def DEMI(e=0, sx=1): return DEM(-.004 + e, sx)
    def dem_ribs(F, sx): return [loft([[F.p(a, sx * (b + q), d) for q, d in ((.0010, -.0012), (.0024, -.0012), (-.0014, -.0095), (-.0028, -.0095))] for a in (-.0135, .0135)], 'black_plastic') for b in (-.0270, -.0155, -.0040, .0075, .0190, .0305)]
    def walk(f, F, pts, x, b):                                    # onto() from point to point, for outlines that reach far on a steep surface
        o = []; q = (x, b)
        for k, p in enumerate([pts[0], pts[0], *pts]): q = onto(f, F, [p], *q)[0]; o += [q] if k > 1 else []
        return o
    def dash_pad():
        M_ = 'vinyl_dash'; B = 'black_plastic'
        hood = lambda e: [loft([[C.p(a, b, d) for a, b in hood_line(d, .0004 + e)] for d in (-.090, -.075, -.040, -.005, .0, .070)], M_)]
        ends = [sx * q for sx in (1, -1) for q in (.6050, .6090, .6130, .6170, .6205, .6240, .6270)]
        # top pad: windscreen to seam, with the defroster slots and the side window nozzles
        hd = run([(C.at.x - a, hit(TS, C.at.x - a, C, b, .25)) if b > .0 else None for a, b in dloop(.180, .083, -.115, -.06)]); hd = [p for p in hd if p[1] < .2495]
        slots = []
        for sx in (1, -1):
            for k in range(16): x0 = sx * (.062 + k * .0225); slots.append(rr(min(x0, x0 + sx * .019), .078, max(x0, x0 + sx * .019), .0875, .002, 2))
        pad = bent([(-.629, .012), (-.629, 0), (.629, 0), (.629, .25), (hd[0][0], .25)] + hd + [(hd[-1][0], .25), (-.629, .25)], slots + [onto(TS, vent_d(sx), DEM(.001, sx), .579 * sx, .204) for sx in (1, -1)], reach(TS), .0045, -.00225, .0150, .0120, .0014, ends)
        o = [neat(pad, hood)]
        lipx = lambda a, b: [lerp(a, b, k / 60) for k in range(61)]
        o += [tube([TS(x, .2490, -.0040) for x in lipx(a, b)], .0036, M_, 10) for a, b in ((-.6285, hd[-1][0] - .006), (hd[0][0] + .006, .6285))]           # rolled edge
        for sx in (1, -1): x = .6285 * sx; q = [TS(x, .25 * k / 24, -.001) for k in range(25)]; q = [(p.y, p.z) for p in q] + [(p.y, p.z - (.0030 + .011 * min(1, k / 5))) for k, p in enumerate(q[::-1])]; o.append(loft([[V((a, *p)) for p in q] for a in (x, x - .0015 * sx)], M_))
        for a, b in ((-.6250, hd[-1][0] - .012), (hd[0][0] + .012, .6250)): o.append(loft([[TS(x, .2340, -.0050), TS(x, .2420, -.0095), FS(x, .0100, -.0092), FS(x, .0350, -.0092), FS(x, .0350, -.0108), FS(x, .0080, -.0110), TS(x, .2400, -.0115), TS(x, .2320, -.0070)] for x in lipx(a, b)], B))      # closes the seam from behind
        # body of the panel behind the face, with openings for the ducts
        fx = lambda e: [(-.622, .02), (-.622, .285), (-.139 - e, .285), (-.139 - e, .02)]
        o += [bent(fx(0), [walk(FS, vent_f(-1), circ(.0465, n=40), -.577, .19)] + [rr(a, b, a + .085, b + .07, .008, 3) for a in (-.29, -.39, -.49) for b in (.05, .16)], FS, .0025, -.0140, .016, .016, .0006, material=B)]
        part('ca_dash_pad', *o)
        # face pads: the long one from the meter hood over the middle panel to the right vent, the small one round the left vent
        co = run([(-a * N.k, hit(FS, -a * N.k, N, b, .30, 0)) if b > .12 else None for a, b in panel_outline(.0012)]); co = [p for p in co if .001 < p[1] < .2995]
        h2 = [(C.at.x - a, hit(FS, C.at.x - a, C, b, .30, 0)) for a, b in dloop(.180, .083, -.115, -.06, 224)]; h2 = [p for p in h2 if .002 < p[1] < .2985]
        hr, hl = sorted([p for p in h2 if p[0] < C.at.x], key=lambda p: p[1]), sorted([p for p in h2 if p[0] > C.at.x], key=lambda p: p[1])
        def dish(sx):                                             # rim round the vent, sinking to it wherever the pad is lower than the vent's own ring
            F = vent_f(sx); on_ = lambda r: walk(FS, F, circ(r, n=56), .577 * sx, .19); lo = [min(-.0040, (FS(x, t) - F.at).dot(F.w) - .0022) for x, t in on_(.0374)]
            return loft([[FS(x, t, d) for x, t in on_(r)] for r, d in ((.0394, -.0036), (.0390, .0001), (.0383, .0006), (.0374, .0002))] + [[F.p(a, b, d) for (a, b), d in zip(circ(.0368, n=56), lo)]] + [[F.p(a, b, d - e) for (a, b), d in zip(circ(r, n=56), lo)] for r, e in ((.0360, .012), (.0372, .012), (.0382, .002))], M_, closed=True)
        hole = lambda sx: walk(FS, vent_f(sx), circ(.0380, n=56), .577 * sx, .19); cap_ = lambda sx: loft([[V((q * sx, p.y, p.z)) for p in [FS(.6285 * sx, .30 * k / 24, -.001) for k in range(25)] + [V((0, .872, .700)), V((0, .872, .800))]] for q in (.6270, .6285)], M_)
        lowe = lambda a, b, n: [(lerp(a, b, k / n), .30) for k in range(n + 1)]
        f1 = bent([(-.629, 0), (hr[0][0], 0)] + hr + [(hr[-1][0], .30), (co[0][0], .30)] + co + lowe(co[-1][0], -.629, 24), [hole(-1)], FS, .0045, -.00225, .0150, .0075, .0014, [q for q in ends if q < 0])
        f1 = neat(f1, hood)
        edge = lambda a, b: tube([FS(x, .003, -.0052) for x in lipx(a, b)], .0030, M_, 8)
        part('ca_dash_face', f1, dish(-1), cap_(-1), tube([FS(x, t, -.0015) for x, t in co if t < .298], .0036, M_, 10), edge(-.6285, hr[0][0] - .004), *[box(FS(x, .275, -.0072), (.016, .010, .005), B, .0008) for x in (-.24, -.34, -.44, -.53)])
        f2 = neat(bent([(.629, 0), (.629, .30), (hl[-1][0], .30)] + hl[::-1] + [(hl[0][0], 0)], [hole(1)], FS, .0045, -.00225, .0150, .0075, .0014, [q for q in ends if q > 0]), hood); part('ca_dash_face_l', f2, dish(1), cap_(1), edge(hl[0][0] + .006, .6285))
        # steel rail under the lower edge of the long face, screwed to the panel
        part('ca_dash_face_rail', bent([(-.555, .262), (-.555, .292), (-.200, .292), (-.200, .262)], [], FS, .0012, -.0165, .016, .015, .0003, material='zinc'), *[screw(FS(x, .277, -.0180), FS(x, .277, -1) - FS(x, .277), .0040, .010, 'zinc_yellow') for x in (-.225, -.375, -.530)])
    # --- glove box: straight lid with the pull in the shape of a scoop, the lock left of it
    def glove():
        M_ = 'vinyl_dash'; B = 'black_plastic'; od = OD_; hx, hb = -.3725, .0880; p = L(hx, hb); n = (L(hx, hb, 1) - p).normalized(); u = V((-1, 0, 0)); H = Frame(p, u=u, v=n.cross(u)); H.w = n
        ol = round_poly([(-.0315, -.0185), (.0235, -.0185), (.0315, -.0050), (.0315, .0185), (-.0315, .0185)], [.003, .006, .006, .002, .002], 4); LK = (-.0424, .0135); on = lambda P: onto(L, H, P, hx, hb)
        pan = cut(loft([[H.p(a * k, b * k, d) for a, b in ol] for d, k in ((-.0010, 1.0), (-.0175, .97))], M_), [loft([[H.p(a, b, d) for b, d in ((.0175, .003), (.0175, -.0012), (-.0168, -.0150), (-.0172, .003))] for a in (-.0298, .0298)], M_)]); pan = cut(pan, [loft([[H.p(a, b, d) for a, b in ((.0225, -.0190), (.0320, -.0190), (.0320, -.0040))] for d in (-.020, .003)], M_)])
        x0, x1 = -.245, -.505; BN = [dn(*q) for q in [(.846, .638), (.812, .556), (.784, .532), (.700, .534), (.684, .556), (.690, .620), (.700, .638)]]; k = len(BN)
        bin_ = new('bin', [V((x, a, b)) for x in (x0, x1) for a, b in BN], [(i, i + 1, k + i + 1, k + i) for i in range(1, k - 1)] + [tuple(range(k)), tuple(range(k, 2 * k))], B)
        part('ca_glove_box', bent(od, [on(ol), on(circ(.0072, *LK, 24))], L, .004, -.0010, .014, .010, .0014), pan, bin_, *[box((x, .783, .5165), (.030, .030, .004), 'steel_dark', .001) for x in (-.25, -.48)])
        F = H.sub(*LK); part('ca_glove_latch', loft([[H.p(a, b, d) for b, d in ((.0168, -.0022), (.0160, .0002), (-.0150, -.0108), (-.0160, -.0140))] for a in (-.0285, -.0280, .0222, .0225)], M_), F.lathe([(-.022, .0062), (-.0004, .0062), (.0006, .0054), (.0004, 0)], material='steel_dark', seg=28), F.quads([[(-.0006, -.0036), (.0006, -.0036), (.0006, .0036), (-.0006, .0036)]], .0007, 'rubber'), box(H.p(0, .026, -.020), (.050, .018, .012), B, .002), box(H.p(0, .038, -.018), (.012, .012, .010), 'steel', .001))
        part('ca_glove_striker', tube(fillet_path(dnv([(hx - .014, .818, .657), (hx - .014, .830, .641), (hx + .014, .830, .641), (hx + .014, .818, .657)]), .004), .0022, 'steel', 10), box((hx, *dn(.812, .658)), (.046, .018, .003), 'steel', .0008)); part('ca_glove_screws', *[screw((x, .782, .5135), (0, .15, -1), .0040, .012, 'zinc_yellow') for x in (-.243, -.257, -.473, -.487)])
        # panel right of the lid; its strip runs on above the lid as far as the side piece
        e = lambda x: SBL(x) - .45 + .0012; T_ = [(x, e(x)) for x in np.linspace(-.6295, -.2115, 20)]; R_ = [(-.5490, .0002), (-.5490, .060), (-.5410, .112), (-.5195, .246)]
        outl = T_ + [(-.2115, .0002)] + R_ + [(-.616, .247), (-.6295, .20)]; st_ = lambda P: wrap(flat([(x + .012, b) for x, b in P] + [(x - .012, b) for x, b in P[::-1]], .0012, -.0055, material=B, bevel=.0002, seg=1), L, .010, .010)
        part('ca_dash_lower_e', st_([(x, max(b, .003)) for x, b in R_]), bent([(-.2045, -.020), (-.2045, .0), (-.2180, .0), (-.2180, -.020)], [], SL, .0012, -.0062, .008, .008, .0003, material=B), *[bent([(a, -.004), (a, c), (b, c), (b, -.004)], [], SL, .0012, -.0062, .012, .008, .0003, material=B) for a, b, c in ((-.2060, -.3535, .010), (-.3530, -.3920, .0046), (-.3915, -.5530, .010))], bent(outl[::-1], [], SL, .003, -.0015, .012, .008, .001), screw(L(-.5480, .1900, .0003), L(-.548, .190, 1) - L(-.548, .190)))
    # --- radio with cassette below, CD player above it: faces from the US brochure of 7-1989, keys after Mazda's 1990 manual, page T-110
    def radio():
        B = 'black_plastic'; G = 'black_plastic_gloss'; F = N; d = -.0030; X = lambda p: (p - 739) * .1812 / 1378; Yc = lambda p: .1207 - (p - 25) * .0457 / 415; Yr = lambda p: .0742 - (p - 445) * .0702 / 570
        R4 = lambda Y, x0, y0, x1, y1, r=.0008, n=2: rr(X(x0), Y(y1), X(x1), Y(y0), r, n)
        def unit(b0, b1, holes, dep): return [F.plate(rr(-.0911, b0, .0911, b1, .0014, 3), .0030, d - .0015, B, holes, .0005), F.plate(rr(-.0880, b0 + .0030, .0880, b1 - .0010, .001, 1), dep, d - .0140 - dep / 2, 'steel', bevel=.0005, seg=1), F.plate(rr(-.0925, b0 + .0002, .0925, b1 - .0002, .001, 1), .0102, d - .0087, B, holes, .0003, 1)]
        def key(o, Y, q, t=(), h=.0016, bow=0): o.append(F.plate(R4(Y, *q), .0030, d + h - .0015, G, bevel=.0007)); o += [F.text(s, X(x), Y(y), z, d + h + .0001, wide=1.15) for s, x, y, z in t]
        tri = lambda Y, x, y, w, up: F.quads([[(X(x - w), Y(y + up * w)), (X(x + w), Y(y + up * w)), (X(x), Y(y - up * w))]], d + .0017)
        line = lambda Y, q, w=.0004: tube([F.p(a, b, d) for a, b in R4(Y, *q, .0014, 4)], w, B, 6, closed=True)
        # CD player
        SLT = R4(Yc, 270, 62, 1308, 152, .0006); WI = R4(Yc, 968, 236, 1345, 396, .0010, 3); o = unit(.0748, .1207, [SLT, WI], .120)
        ring = lambda x0, y0, x1, y1, q: [F.p(X(x), Yc(y), q) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        o += [line(Yc, (105, 45, 1372, 165)), loft([ring(266, 58, 1312, 156, d - .0040), ring(266, 58, 1312, 156, d - .0004), ring(272, 64, 1306, 150, d - .0004), ring(318, 97, 1260, 117, d - .0030), ring(318, 97, 1260, 117, d - .0125), ring(266, 58, 1312, 156, d - .0125)], G, closed=True), F.plate(R4(Yc, 300, 90, 1278, 124), .0010, d - .0130, 'rubber', bevel=.0002, seg=1), F.cyl(X(128), Yc(107), d - .0003, d + .0002, .0009, 'rubber', 12), F.text('disc', X(218), Yc(108), .0056, d + .0001, 'grey_plastic'), F.text('COMPACT', X(218), Yc(84), .0016, d + .0001, 'grey_plastic'), F.text('DIGITAL AUDIO', X(218), Yc(133), .0013, d + .0001, 'grey_plastic')]
        o += [F.plate(WI, .0008, d - .0024, G, bevel=.0002, seg=1), line(Yc, (942, 192, 1372, 406)), F.text('TRACK', X(1048), Yc(214), .0019, d + .0001), F.text('MINUTE', X(1174), Yc(214), .0019, d + .0001), F.text('SECOND', X(1277), Yc(214), .0019, d + .0001)]
        for q in ((105, 192, 242, 392), (266, 192, 400, 392), (440, 192, 576, 400), (598, 192, 735, 400), (770, 192, 906, 286), (770, 308, 906, 400)): o.append(line(Yc, q, .0003))
        for s, x, y in (('EJECT', 170, 240), ('RELOAD', 170, 267), ('PLAY', 330, 240), ('STOP', 330, 267), ('TRC', 506, 298)): o.append(F.text(s, X(x), Yc(y), .0027, d + .0001, wide=1.1))
        for q, t in (((112, 324, 232, 382), ''), ((274, 324, 390, 382), ''), ((450, 212, 566, 268), '∧'), ((450, 328, 566, 384), '∨'), ((608, 212, 724, 268), 'FF'), ((608, 328, 724, 384), 'REV'), ((782, 212, 895, 268), 'RPT'), ((782, 328, 895, 384), 'SCAN')): key(o, Yc, q, [(t, (q[0] + q[2]) / 2, (q[1] + q[3]) / 2, .0025)] if t else ())
        o.append(plug(F.p(-.03, .098, d - .1360), -F.w, F.v, .026, .014, .012, 8)); part('ca_cd_player', *o)
        # radio with cassette player
        WD = R4(Yr, 575, 498, 1052, 640, .0008); CS = R4(Yr, 556, 706, 1074, 848, .0010, 3); K1, K2 = (X(180), Yr(884)), (X(424), Yr(878)); o = unit(.0040, .0740, [WD, CS, (*K1, .0045), (*K2, .0045)], .140)
        o += [loft([[F.p(a, b, q) for a, b in R4(Yr, 548 + e, 472 + e * .9, 1074 - e, 676 - e * 1.2, .001, 2)] for q, e in ((d - .0004, 0), (d + .0010, 2), (d + .0010, 5), (d - .0022, 26), (d - .0030, 26))], B, cap=False), F.plate(CS, .0012, d - .0018, G, bevel=.0003, seg=1), F.plate(R4(Yr, 560, 832, 930, 846), .0016, d - .0006, B, bevel=.0004), F.plate(R4(Yr, 590, 762, 610, 792), .0010, d - .0010, 'lens_amber', bevel=.0002, seg=1), F.text('FULL LOGIC CONTROL', X(826), Yr(780), .0034, d - .0011, 'grey_plastic', wide=1.35), F.text('CASSETTE', X(826), Yr(806), .0018, d - .0011, 'grey_plastic')]
        o += [F.text(s, X(x), Yr(y), z, d + .0001, w) for s, x, y, z, w in (('ANTI-THEFT  SYSTEM', 312, 727, .0033, 'grey_plastic'), ('SW', 130, 772, .0026, 'gauge_mark'), ('VOL', 134, 799, .0026, 'gauge_mark'), ('BASS', 360, 772, .0026, 'gauge_mark'), ('TRE', 354, 799, .0026, 'gauge_mark'), ('BAL', 486, 772, .0026, 'gauge_mark'), ('LIGHT', 472, 799, .0024, 'gauge_mark'), ('mazda', 1238, 727, .0040, 'grey_plastic'), ('H', 1394, 525, .0026, 'gauge_mark'), ('M', 1394, 650, .0026, 'gauge_mark'))]
        o += [plug(F.p(.040, .038, d - .1560), -F.w, F.v, .040, .018, .012, 16), F.cyl(-.055, .036, d - .1530, d - .164, .005, 'steel', 16)] + [box(N.p(s * .0895, .062, d - .055), (.0015, .115, .040), 'steel', .0004, rot=Matrix.Rotation(math.radians(-21.9), 3, 'X')) for s in (-1, 1)]; part('ca_radio', *o)
        part('ca_radio_display', F.plate(WD, .0010, d - .0034, G, bevel=.0002, seg=1), F.text('12:00', X(860), Yr(568), .0078, d - .0028, 'grey_plastic', wide=1.2))
        o = []
        for (a, b), r in ((K1, .0083), (K2, .0070)): o += [F.lathe([(-.006, .0040), (-.0002, .0040), (.0004, r), (.0100, r * .96), (.0112, r * .88), (.0114, 0)], a, b, d, B, 44)] + [cyl(F.p(*polar((a, b), r * .99, t * 12), d + .0010), F.p(*polar((a, b), r * .96, t * 12), d + .0095), .00030, G, 6) for t in range(30)]
        part('ca_radio_knob', *o); o = []
        for k, (x0, x1) in enumerate(((104, 220), (252, 372), (404, 524))): key(o, Yr, (x0, 470, x1, 684), [(str(k + 1), (x0 + x1) / 2, 522, .0036), (str(k + 4), (x0 + x1) / 2, 646, .0036)])
        key(o, Yr, (1108, 474, 1226, 692), [('AM/FM', 1166, 524, .0027), ('AUTO.M', 1166, 648, .0026)]); key(o, Yr, (1258, 474, 1376, 692), [('TUNE', 1318, 584, .0030)]); o += [tri(Yr, 1316, 520, 11, 1), tri(Yr, 1316, 646, 11, -1)]
        for q, t in (((1108, 758, 1224, 860), ('CLOCK',)), ((1258, 758, 1376, 860), ('SCAN', '')), ((556, 886, 702, 986), ('REW',)), ((742, 886, 888, 986), ('STOP', 'EJECT')), ((928, 886, 1074, 986), ('FF',)), ((1108, 886, 1224, 986), ('PLAY', 'PRO')), ((1258, 886, 1376, 986), ('APC',))): m = (q[1] + q[3]) / 2; key(o, Yr, q, [(s, (q[0] + q[2]) / 2, m + (i - (len(t) - 1) / 2) * 28, .0027) for i, s in enumerate(t)])
        o += [box(F.p(X(1317 + q), Yr(824), d + .0018), (.0013, .0012, .0004), 'gauge_mark', 0, rot=Matrix.Rotation(math.radians(-21.9), 3, 'X')) for q in (-8, 8)]; part('ca_radio_buttons', *o)
    # --- insert in the console's well: ash tray in front, plain behind
    def ash_tray():
        B = 'black_plastic'; v3 = lambda P, z: [V((x, y, z)) for x, y in P]; hx, hy, zt = -.0126, 1.2590, .5120; ho = lambda e, r=.0085: rr(hx - .0430 + e, hy - .0868 + e, hx + .0430 - e, hy + .0868 - e, r, 5); q = .0050; ang = [math.radians(a) for a in (0, 18, 36, 54, 72, 90)]
        la, lb, l0, l1 = hx - .0352, hx + .0352, hy - .0790, hy + .0030
        bd = loft([v3(ho(0), TT + .0010)] + [v3(ho(q * (1 - math.cos(a))), zt - q + q * math.sin(a)) for a in ang], B); cut(bd, [loft([v3(ho(.0022, .0065), TT - .01), v3(ho(.0022, .0065), zt - .0090), v3(ho(.0050, .005), zt - .0060)], B)])
        cut(bd, [box(((la + lb) / 2, (l0 + l1) / 2, zt), (lb - la + .0010, l1 - l0 + .0010, .0092), B, 0)]); cut(bd, [box(((la + lb) / 2, (l0 + l1) / 2, zt), (lb - la - .0060, l1 - l0 - .0060, .04), B, 0)]); cut(bd, [cyl((-.0415, 1.1780, .44), (-.0415, 1.1780, .4715), .0128, B, 28)])
        cut(bd, [box((hx, l0 - .002, zt + .003), (.046, .010, .0095), B, .001)])                             # finger notch at the front edge
        part('ca_console_tray', bd, *[box((hx + s * .0360, hy + .050, TT + .0100), (.0014, .030, .0180), B, .0003) for s in (-1, 1)])
        lid = loft([v3(rr(la, l0, lb, l1, .0012, 2), z) for z in (zt - .0044, zt - .0026)], B); part('ca_ash_tray_lid', lid, loft([[V((x, y, z)) for y, z in ((l0 + .0002, zt - .0042), (l0 + .0060, zt - .0042), (l0 + .0054, zt + .0006), (l0 + .0024, zt + .0016), (l0 + .0004, zt + .0010))] for x in (hx - .0225, hx + .0225)], B), *[cyl((hx + s * .0300, l1 - .0030, zt - .0058), (hx + s * .0240, l1 - .0030, zt - .0058), .0014, 'steel', 10) for s in (-1, 1)])
        bw = lambda e, z: v3(rr(hx - .0300 + e, 1.1890 + e, hx + .0300 - e, 1.2560 - e, .006, 4), z); part('ca_ash_tray', cut(loft([bw(.0030, .4640), bw(.0016, .4655), bw(0, .4720), bw(0, .5030), bw(-.0018, .5036), bw(-.0018, .5046), bw(0, .5046)], 'steel'), [loft([bw(.0042, .4652), bw(.0012, .4722), bw(.0010, .52)], 'steel')]), sweep([(hx - .016, 1.2560, .5000), (hx - .016, 1.2470, .4980), (hx - .016, 1.2440, .4900)], (.012, .0010), 'steel', 8, (1, 0, 0), 6))
