"""Window cranks of the plain car, in place of the electric motors: 1990 to 1993 and 1999-2000 (1994 to 1997 left out: a pocket sits there in the card and no photo shows a car with cranks). Run by options.py in its own namespace.
Shape: the maker's 1999 drawing of the handle (section 09-12). Place 1990-93: read off a photo of a 1991 car's door between speaker and release handle, +-15 mm.
Place 1999: on the axis of the cable drum, an estimate. With the window shut the handle points forward and up at 45 degrees, as the book asks."""
def window_crank(s):
    P = Vector((s * .6750, .915, .528)) if YEAR < 1999 else Vector((s * .6520, .925, .575)); n = Vector((-s, 0, 0)); d = Vector((0, -sin(pi / 4), cos(pi / 4))); e = Vector((0, d.z, -d.y)); BP, L = 'black_plastic', .092
    at = lambda a, b, h: P + d * a + e * b + n * h
    hub = lathe([(.0010, 0), (.0010, .0190), (.0030, .0200), (.0050, .0200), (.0055, .0172), (.0170, .0165), (.0215, .0150), (.0235, .0110), (.0240, 0)], P, n, 48, BP)      # flange on the card and the boss that slides over the splined shaft
    sec = lambda a, w, h0, h1: [at(a, b, h) for b, h in ((-w, h0 + .002), (-w + .002, h0), (w - .002, h0), (w, h0 + .002), (w, h1 - .003), (w - .003, h1), (.45 * w, h1), (.38 * w, h1 - .0022 * (abs(a - L * .5) < L * .30)), (-.38 * w, h1 - .0022 * (abs(a - L * .5) < L * .30)), (-.45 * w, h1), (-w + .003, h1), (-w, h1 - .003))]
    arm = loft([sec(L * a, w, h0, h1) for a, w, h0, h1 in ((.02, .0150, .0125, .0225), (.12, .0142, .0128, .0226), (.199, .0136, .0132, .0228), (.201, .0136, .0132, .0228), (.50, .0118, .0145, .0235), (.799, .0106, .0158, .0242), (.801, .0106, .0158, .0242), (.92, .0102, .0162, .0244), (1.0, .0096, .0164, .0245))], BP)
    end = lathe([(.0160, 0), (.0160, .0092), (.0172, .0104), (.0236, .0104), (.0247, .0092), (.0247, .0050), (.0240, .0046), (.0240, 0)], at(L, 0, 0), n, 40, BP)
    k = 24; ribs = [[at(L, 0, h) + (d * cos(2 * pi * i / (2 * k)) + e * sin(2 * pi * i / (2 * k))) * (r - (.0007 if i % 2 and rib else 0)) for i in range(2 * k)] for h, r, rib in ((.0254, .0085, 0), (.0262, .0100, 0), (.0275, .0108, 1), (.0420, .0108, 1), (.0432, .0104, 0), (.0452, .0092, 0), (.0460, .0070, 0))]
    knob = loft(ribs, BP); pin = cyl(at(L, 0, .0205), at(L, 0, .0300), .0030, 'steel', 16)
    part('op_window_crank' + ('_l' if s > 0 else '_r'), hub, arm, end, knob, pin, smooth=40)
    T_ = 18; teeth = [[at(0, 0, h) + (d * cos(2 * pi * i / (2 * T_)) + e * sin(2 * pi * i / (2 * T_))) * (r - (.0006 if i % 2 and t else 0)) for i in range(2 * T_)] for h, r, t in ((-.0480, .0052, 0), (-.0060, .0052, 0), (-.0055, .0052, 1), (.0004, .0052, 1), (.0009, .0046, 0))]
    clip = tube([at(-.0150, .0062, .0036), at(-.0040, .0060, .0036), at(.0060, .0072, .0036), at(.0128, .0030, .0036), at(.0128, -.0030, .0036), at(.0060, -.0072, .0036), at(-.0040, -.0060, .0036), at(-.0150, -.0062, .0036)], .0007, 'steel', 8)
    part('op_window_crank_shaft' + ('_l' if s > 0 else '_r'), loft(teeth, 'steel'), smooth=30); part('op_window_crank_clip' + ('_l' if s > 0 else '_r'), clip, smooth=60)
if YEAR < 1994 or 1998 < YEAR < 2001:
    for s_ in (1, -1): window_crank(s_)

# ------------------------------------------------------------------------------------------------ 1995 M Edition: leather seats with a low back and a head restraint of its own on two bright posts
# (two photos of 1995 cars: pattern of the seams from the open window, height of back and head restraint against the door; sizes +-15 mm). Cushion, rails and recliner are the ordinary ones.
def low_seats():
    src = open(f'{HERE}/trim.py').read(); k = dict(__name__='helpers', __file__=f'{HERE}/trim.py'); exec(compile(src[:src.index('def seat():')].replace('\nreset()\n', '\n', 1), 'trim', 'exec'), k)
    LT = 'leather_tan'; T1 = .600; curve, ss, Bk, UP, FW, PIV, XS, BS, X, Y, Z = (k[i] for i in 'curve ss Bk UP FW PIV XS BS X Y Z'.split())
    k.update(B_T1=T1, RIB=LT, MID=LT, b_w=curve([(-.06, .196), (0, .206), (.06, .220), (.15, .236), (.25, .238), (.34, .230), (.43, .214), (.52, .200), (.62, .188)]), b_h=curve([(-.06, .064), (.02, .067), (.16, .069), (.337, .057), (.457, .050), (.62, .043)]))
    b_w, b_h, b_c, R_, lens, drape, stitches, tube_, inside = (k[i] for i in 'b_w b_h b_c resample lens_pts drape stitches tube inside'.split()); even = k['even']; n0 = set(PARTS)
    def inner(o, ratio, d):
        q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); mod(q, 'DECIMATE', ratio=ratio, use_collapse_triangulate=True); apply(q); N_ = [v.normal.copy() for v in q.data.vertices]
        for v, n_ in zip(q.data.vertices, N_): v.co -= n_ * d
        q.data.materials.clear(); q.data.materials.append(mat(LT))
        for f_ in q.data.polygons: f_.material_index = 0
        return q
    # back
    base = k['back_skin']('lb', 70, 108, 0, k['B_T0'], T1); T = k['bvh'](base); f = lambda a, b: Bk(a, b, 0); R = lambda P: drape(P, f, T, FW, .3); mir = lambda L: L + [(-x, t) for x, t in L[::-1]]
    ring = even(R_(R(mir(k['outline_back'](.013, -.03, T1))), 220), 40); arch = [(.146, -.045), (.150, .06), (.150, .17), (.146, .28), (.138, .36), (.122, .405), (.095, .425), (.05, .431), (0, .432)]; arch += [(-x, t) for x, t in arch[-2::-1]]; A = R(lens(arch))
    q1, q2 = (R(lens([(w, t), (0, t + .004), (-w, t)], 50)) for w, t in ((.147, .135), (.144, .285))); wing = [R(lens([(s * .134, .378), (s * .165, .392), (s * (b_w(.41) - .015), .412)])) for s in (1, -1)]; rear = drape(lens([(b_w(t) * 0 + s, t) for s, t in ((.150, .02), (.150, .30), (.135, .50))]), f, T, -FW, .3)
    seams = [(ring, .0045, .0030), (A, .0050, .0034), (q1, .0042, .0060), (q2, .0042, .0060)] + [(q, .0035, .0030) for q in wing]
    k['sew'](base, seams, lambda p: 0, [LT, LT, LT], wrinkle=.0024, seed=3); k['thin'](base, .30); T2 = k['bvh'](base); foam = inner(base, .90, .0065)
    tr = [stitches(P, T2, 'cloth_white' if 'cloth_white' in MATS else 'grey_plastic', off=o_) for P, o_ in ((ring, .0050), (ring, -.0050), (A, .0045), (q1, .0045), (q2, .0045), (wing[0], .004), (wing[1], .004))]
    part('op_seat_low_cover_back_l', base, *tr, smooth=70); part('op_seat_low_foam_back_l', foam, smooth=45)
    rows = []
    for i in range(35):
        t = -.035 + (T1 - .016 + .035) * i / 34; w_ = b_w(t) - .012 - .004 * ss(.30, .05, t) - .055 * ss(T1 - .075, T1 - .016, t); d = b_c(t) - b_h(t) + .010; fl = .040 if t < .45 else .026; dish = .007 * (.06 < t < .30 or .36 < t < .50)
        rows.append([Bk(x, t, d + dd) for x, dd in ((-w_, fl), (-w_, fl * .5), (-w_ + .010, .013), (-w_ + .038, .001), (-w_ * .72, 0), (-w_ * .62, dish), (0, dish), (w_ * .62, dish), (w_ * .72, 0), (w_ - .038, .001), (w_ - .010, .013), (w_, fl * .5), (w_, fl))])
    sh = k['grid_mesh']('fr', rows, False, False, 'steel_dark'); mod(sh, 'SOLIDIFY', thickness=.0011, offset=0); apply(sh); PX, dt = .0625, b_c(T1 - .02) + .002; H = lambda x, d, a=0: PIV + X * x + UP * d + FW * (dt + a)
    sock = [tube([H(s * PX, .350), H(s * PX, .486)], .0082, 'steel_dark', 20, wall=.0014) for s in (1, -1)]
    part('op_seat_low_frame_back_l', sh, *[cyl(Bk(s * .232, t / BS, -.004), Bk(s * .214, t / BS, -.004), .008, 'steel', 6) for s in (1, -1) for t in (.105, .185)], *sock, *[box(H(s * PX, d, -.012), (.026, .010, .020), 'steel_dark', .001, rot=Matrix((X, UP, FW)).transposed()) for s in (1, -1) for d in (.370, .465)])
    # head restraint: collars in the top of the back, bent posts, padded head
    TOP = T1 * BS; part('op_seat_low_head_collars_l', *[lathe([(-.018, .0058), (-.018, .0078), (.0005, .0078), (.0010, .0135), (.0040, .0140), (.0060, .0120), (.0066, .0058)], H(s * PX, TOP - .0015), UP, 32, 'black_plastic', closed=True) for s in (1, -1)], box(H(PX + .0165, TOP + .0030), (.010, .007, .010), 'black_plastic', .001, rot=Matrix((X, UP, FW)).transposed()))
    B0, B1 = TOP + .030, TOP + .212; part('op_seat_low_head_posts_l', tube(fillet_path([H(PX, TOP - .125), H(PX, B0 + .110), H(-PX, B0 + .110), H(-PX, TOP - .125)], .020, 8), .0056, 'chrome' if 'chrome' in MATS else 'steel', 20))
    rows = []
    for i in range(41):
        u = -cos(pi * i / 40); e = max(.004, 1 - abs(u) ** 2.8) ** (1 / 2.8); ew = max(.05, 1 - abs(u) ** 4.5) ** (1 / 4.5); w, h = .136 * (1 - .04 * u) * ew, .046 * e; c = .014 + .010 * (u + 1) / 2; r = []
        for j in range(88):
            a = 2 * pi * j / 88; x = w * math.copysign(abs(cos(a)) ** .52, cos(a)); d = h * math.copysign(abs(sin(a)) ** .72, sin(a)); r.append(H(x, (B0 + B1) / 2 + (B1 - B0) / 2 * u, c + d - .010 * (x / .136) ** 2 * -1))
        rows.append(r)
    hd = k['grid_mesh']('hr', rows, True, True, LT); Th = k['bvh'](hd); g = lambda a, b: H(a, b, .3); loop = []
    for a in [2 * pi * j / 120 for j in range(121)]:
        ex = lambda q, m: math.copysign(abs(q) ** m, q); x, d = .118 * ex(cos(a), .42), .074 * ex(sin(a), .42); h = Th.ray_cast(H(x, (B0 + B1) / 2 + d, .30), -FW)[0]
        if h: loop.append(h)
    k['sew'](hd, [(loop, .0040, .0030)], lambda p: 0, [LT, LT, LT], wrinkle=.0012, seed=5); k['thin'](hd, .40); T3 = k['bvh'](hd); core = inner(hd, .9, .0060)
    part('op_seat_low_head_cover_l', hd, stitches(loop, T3, 'grey_plastic', off=.0045), smooth=70); part('op_seat_low_head_foam_l', core, smooth=60)
    # cushion: the ordinary cover in leather
    i, j = src.index('    # cushion cover\n'), src.index('    # foam: seat-back bolster foam'); k['inner'] = lambda *a: None; Y0 = k['YEAR']; k['YEAR'] = 1990; exec(compile('def cushion():\n' + src[i:j], 'cushion', 'exec'), k); k['cushion'](); k['YEAR'] = Y0
    o = PARTS.pop('tr_seat_cover_cushion_l'); o.name = 'op_seat_low_cover_cushion_l'; PARTS[o.name] = o
    for sl in o.material_slots:
        if sl.material.name.startswith('vinyl_dash'): sl.material = mat(LT)
    ids = [q[:-2] for q in PARTS if q not in n0]
    for q in ids:                                          # to their place, pressed in beside the tunnel like the ordinary seats
        for v in PARTS[q + '_l'].data.vertices:
            v.co += V((0, k['DY'], k['DZ'])); lim, m = (.182 - .032 * ss(.405, .440, v.co.z), .020 / (.182 - .032 * ss(.405, .440, v.co.z) - .118)) if 'cushion' in q else (.166 - .046 * ss(.36, .50, v.co.z), .20)
            if v.co.x < lim and 'head' not in q: v.co.x = lim - (lim - v.co.x) * m
            v.co.y -= .022
    k['both'](ids)
if YEAR == 1995: low_seats()
