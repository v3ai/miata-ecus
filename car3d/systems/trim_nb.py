"""Trim of the second generation, 1999-2005; runs inside trim.py (same names) when YEAR >= 1999.
Shapes from photos of used parts and cars of exactly these years; the picture's name stands at each piece.
Everything under the covers of the seats (frames, recliner, runners) is the piece of 1996-97."""
LATE = YEAR > 2000                                             # 2001-05: other seat covers, other door cards, belts with pretensioners
TURBO = YEAR >= 2004 and 'CAR_TURBO' in os.environ            # Mazdaspeed: black leather with red stitching, metal sill plates (red 2004 car, msm04r_074 to _087)
LEA = 'leather_black' if 'leather_black' in MATS else 'vinyl_dash'
SIDE_, MID_, RED_ = (LEA, LEA, 'mark_red') if TURBO else (RIB, 'cloth_seat', 'grey_plastic')
def drop(*ids):
    for i in ids:
        for k in (i, i + '_l', i + '_r'):
            if k in PARTS: bpy.data.objects.remove(PARTS.pop(k), do_unlink=True)
# ---------------------------------------------------------------- seats: high back with the head part in one piece (cabin/seats_cloth_2 and _6, seats_parchment_leather_2, _6, _8; trim/b99_045)
B_T1 = .853; TOP = .150
b_w = curve([(-.06, .190), (-.02, .212), (.03, .237), (.10, .246), (.175, .244), (.28, .235), (.37, .226), (.46, .206), (.52, .184), (.575, .163), (.63, .156), (.72, .155), (.90, .155)])
b_h = curve([(-.06, .064), (.02, .067), (.16, .069), (.337, .060), (.457, .055), (.552, .053), (.674, .055), (.76, .054), (.87, .050)])
b_c = curve([(-.06, .010), (.02, .013), (.16, .0155), (.337, .005), (.457, .000), (.552, -.001), (.674, .006), (.76, .011), (.87, .013)])
b_b = curve([(-.06, .018), (.03, .048), (.16, .060), (.25, .056), (.337, .042), (.44, .020), (.54, .006), (.62, 0), (.90, 0)])
top_e = lambda t: max(.02, 1 - (max(0, t - (B_T1 - TOP)) / TOP) ** 2.05) ** (1 / 2.05)                       # how the round head narrows
def back_ring(t, n, grow=0):
    e = top_e(t) if t > B_T1 - TOP else 1
    if t < B_T0 + .035: q = (B_T0 + .035 - t) / .035; e = max(.05, (1 - q ** 2.6)) ** (1 / 2.6)
    up = t > .4; w = (b_w(t) * e if up else b_w(t) - .035 * (1 - e)) + grow; h = max(.004, b_h(t) * (e ** (.42 if up else .75)) + grow); c = b_c(t); bo = b_b(t); P = []
    for k in range(480):
        a = TAU * k / 480; ca, sa = cos(a), sin(a); f = 2 / 3.1 if sa > 0 else 2 / 4.2; x = w * math.copysign(abs(ca) ** f, ca); d = h * math.copysign(abs(sa) ** f, sa); u = abs(x) / w
        if sa > 0: d += (bo * ss(.50, .84, u) * (1 - .55 * ss(.88, 1.0, u)) + .010 * (1 - u * u) * (1 - .4 * ss(.46, .66, t))) * min(1, sa * 2.2)
        else: d += -.008 * (1 - u ** 2) * min(1, e) + .006 * ss(.3, .9, u) * sa
        P.append(Bk(x, t, c + d))
    return resample(P, n, True)
def back_skin(name, nt, n, grow=0, t0=B_T0, t1=B_T1):
    ts = [t0 + (t1 - t0) * (.5 - .5 * cos(pi * k / nt)) * .5 + (t1 - t0) * (k / nt) * .5 for k in range(nt + 1)]; return grid_mesh(name, [back_ring(t, n, grow) for t in ts])
def outline_back(inset, t0, t1=B_T1, n=90):                  # front-view outline, `inset` inside the edge, over the top
    L = []
    for k in range(n + 1): t = t0 + (t1 - inset - t0) * (1 - (1 - k / n) ** 1.9); q = max(0, t - (t1 - TOP)) / (TOP - inset); L.append(((b_w(t) - inset) * max(0, 1 - q ** 2.05) ** (1 / 2.05), t))
    return L
c_w = curve([(0, .173), (.057, .182), (.13, .200), (.22, .215), (.29, .231), (.36, .241), (.45, .239), (.52, .226)])
def seat():
    base = back_skin('cb', 92, 108); T = bvh(base); f = lambda a, b: Bk(a, b, 0); R = lambda P2: drape(P2, f, T, FW, .3); loop = lambda P: P + [(-x, t) for x, t in P[-2::-1]]
    HS = .608; ring1 = even(resample(R(loop(outline_back(.012, -.03))), 260), 40)          # seam along the front edge, all round
    D0 = lambda t: b_c(t) - .45 * b_h(t); rear = []                                          # seam between side strip and rear cover, all round
    for x, t in loop(outline_back(-.006, -.03, B_T1 + .006)): rear.append(T.find_nearest(Bk(x, t, D0(min(t, B_T1))))[0])
    rear = even(rear, 6); AT = .470
    arch = [(.128, -.045), (.128, .05), (.1275, .17), (.124, .26), (.118, .345), (.106, .405), (.088, AT - .032), (.060, AT - .010), (.030, AT - .001), (0, AT)]; arch = loop(arch); A = R(lens_pts(arch))
    head = []
    for s in (1, -1):                                        # seam of the head part: from the shoulder of the panel to the edge and round the side to the rear seam
        rg = [p for p in back_ring(HS, 480) if (p.x - XS) * s > .10 and D0(HS) - .002 < (p - PIV).dot(FW) < b_c(HS) + b_h(HS) * .72]; rg.sort(key=lambda p: -(p - PIV).dot(FW))
        head.append(even(R(lens_pts([(s * .088, AT - .032), (s * .108, .500), (s * .128, .545), (s * (b_w(HS) - .016), HS - .002)])) + rg[::4], 3))
    if LATE: rows_ = [[(.127, .176), (0, .168), (-.127, .176)]]; diag = [R(lens_pts([(s * .1250, .212), (s * .160, .268), (s * .190, .318), (s * (b_w(.357) - .013), .357)])) for s in (1, -1)]
    else: rows_ = [[(.1275, .118), (0, .113), (-.1275, .118)], [(.120, .322), (0, .318), (-.120, .322)]]; diag = []
    bars = [R(lens_pts(q)) for q in rows_]; bar_z = [q[1][1] for q in rows_]
    def cls(p):                                              # 0 plain cloth, 1 vinyl at the rear, 2 cloth with the light pattern
        r = p - PIV; t = r.dot(UP) / BS; d = r.dot(FW); x = p.x - XS
        if d < D0(t) and t < B_T1 - .004: return 1
        if inside(arch, x, t): return 2
        if LATE and abs(x) > .085 and t > .20 and d > b_c(t):      # 2001-05: the shoulders beside the panel have the pattern as well
            lo = float(np.interp(abs(x), (.125, .160, .190, .213), (.212, .268, .318, .357))); hi = float(np.interp(abs(x), (.088, .108, .128, .145), (AT - .032, .500, .545, HS)))
            if lo < t < hi and abs(x) < b_w(t) - .013: return 2
        return 0
    sew(base, [(ring1, .0042, .0030), (rear, .0030, .0028), (A, .0048, .0032)] + [(h, .0040, .0030) for h in head] + [(b, .0036, .0040) for b in bars] + [(g, .0032, .0028) for g in diag], cls, [SIDE_, 'vinyl_dash', MID_], wrinkle=.0020, seed=3); thin(base, .30); T2 = bvh(base)
    def inner(o, ratio, d):                                  # the foam has the shape of its cover, a little smaller all round
        q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); mod(q, 'DECIMATE', ratio=ratio, use_collapse_triangulate=True); apply(q); N_ = [v.normal.copy() for v in q.data.vertices]
        for v, n_ in zip(q.data.vertices, N_): v.co -= n_ * d
        q.data.materials.clear(); q.data.materials.append(mat('leather_tan'))
        for f_ in q.data.polygons: f_.material_index = 0
        return q
    foam_b = inner(base, .55, .0065); tr = [tube(even(resample([T.find_nearest(p)[0] - T.find_nearest(p)[1] * .0012 for p in ring1], 220), 10), .0018, MID_, 6)]
    for P, o_, m in [(ring1, .0055, RED_)] + ([(ring1, -.0055, RED_)] if TURBO else []) + [(rear, .0045, 'grey_plastic'), (rear, -.0045, 'grey_plastic'), (A, .0045, MID_)] + [(h, .0045, MID_) for h in head] + [(g, .0040, MID_) for g in diag]: tr.append(stitches(P, T2, m, off=o_, **(dict(r=.0007, lift=.0011) if m == 'mark_red' else {})))
    pu, pv_, wd = (.0076, .0052, .0012) if TURBO else (.0084, .0066, .0036) if LATE else (.0110, .0085, .0046); ff = lambda a, t: cls(Bk(a, t, b_c(t) + .03)) == 2
    tr.append(dashes(T2, f, FW, lambda a, t: abs(a) < b_w(t) - .018 and ff(a, t) and ff(a + .006, t) and ff(a - .006, t) and min(abs(t - z) for z in bar_z) * BS > .006, [-.21 + pu * k for k in range(int(.42 / pu) + 1)], [-.028 + pv_ / BS * k for k in range(int(.64 * BS / pv_))], wd, UP))
    part('tr_seat_cover_back_l', base, *tr, smooth=70); part('tr_seat_foam_back_l', foam_b, smooth=45)
    # cushion: middle panel that widens to the front, plain sides, below them a band of vinyl all round
    c = cush_skin('cc', 66, 104); T = bvh(c); f = lambda a, b: V((XS + a, C_Y0 - b, .3)); R = lambda P2: drape(P2, f, T, Z, .3); QC = .40
    zs = lambda q: min(.302, c_t(q) - .010); band = []
    hit = lambda o, d: T.ray_cast(o, d)[0]
    for s in (1, -1):
        L = [hit(V((XS, C_Y0 - q, zs(q))), X * s) for q in [.035 + (QC - .035) * k / 40 for k in range(41)]] + [hit(V((XS, C_Y0 - QC, zs(QC))), V((s * cos(a), -sin(a), 0))) for a in [pi / 2 * k / 24 for k in range(1, 25)]]; band.append([p for p in L if p])
    band = even(resample(band[0] + band[1][-2::-1], 260), 8); xi = lambda q: float(np.interp(q, (.03, .14, .33, .47), (.117, .131, .156, .177))); ins = []
    for s in (1, -1):
        L = R([(s * xi(.03 + .43 * k / 50), .03 + .43 * k / 50) for k in range(51)]); L += [p for p in (hit(V((XS + s * .177, C_Y0 - .42, z)), -Y) for z in (.372, .365, .355, .345, .335, .325, .315, .305)) if p]; ins.append(even(L, 3))
    bq = [.140] if LATE else [.135, .325]; cr = [R(lens_pts([(xi(q) - .001, q), (0, q - (.010 if LATE else .003)), (-xi(q) + .001, q)])) for q in bq]
    def ccls(p):
        q = C_Y0 - p.y; x = abs(p.x - XS)
        if p.z < zs(min(QC, q)): return 1
        return 2 if x < xi(q) else 0
    sew(c, [(band, .0045, .003)] + [(s, .0042, .0032) for s in ins] + [(s, .0036, .0042) for s in cr], ccls, [SIDE_, 'vinyl_dash', MID_], wrinkle=.0024, seed=7); thin(c, .34); T3 = bvh(c); foam_c = inner(c, .55, .0060)
    tr = [stitches(band, T3, RED_, off=o_, **(dict(r=.0007, lift=.0011) if TURBO else {})) for o_ in ((.0045, -.0045) if TURBO else (.0045,))] + [tube(even([T.find_nearest(p)[0] - T.find_nearest(p)[1] * .0018 for p in resample(band, 200)], 6), .0016, 'vinyl_dash', 6)] + [stitches(s, T3, MID_, off=.0045 * k) for s, k in zip(ins, (1, -1))]
    tr.append(dashes(T3, f, Z, lambda a, q: abs(a) < xi(q) - .009 and min(abs(q - z) for z in bq) > .008, [-.18 + pu * k for k in range(int(.36 / pu) + 1)], [.035 + pv_ * k for k in range(int(.44 / pv_))], wd, Y))
    tr.append(dashes(T3, lambda a, z: V((XS + a, C_Y0 - .5, z)), -Y, lambda a, z: abs(a) < .168, [-.18 + pu * k for k in range(int(.36 / pu) + 1)], [.314 + pv_ * k for k in range(int(.050 / pv_))], wd, Z))
    part('tr_seat_cover_cushion_l', c, *tr, smooth=70); part('tr_seat_foam_cushion_l', foam_c, smooth=60); seat_hard()
    for k in ('tr_seat_frame_cushion_l', 'tr_seat_frame_cushion_r'):                                # the pan's rim stays under the lower rear of the cushion
        for v in PARTS[k].data.vertices: v.co.z = min(v.co.z, c_t(C_Y0 + DY - .022 - v.co.y) + DZ - .014)
def recliner_cover_nb(bt, pv, O):
    """Plastic covers of the recliner (cabin/seats_parchment_leather_9, seats_cloth_6): round knuckle with a cap, a shroud that runs out to the front round the lever, and a long cap over the arm on the back."""
    M_ = 'black_plastic'; R_ = .0505; x0 = O.x + .012; arc = [(pv[0] + R_ * cos(rad(a)), pv[1] + R_ * sin(rad(a))) for a in range(118, -76, -8)]
    ol = arc + round_poly([(1.500, .222), (1.470, .2115), (1.292, .2100), (1.279, .2190), (1.286, .2330)], .008, 4); OL = [(p.x, p.y) for p in resample([(a, b, 0) for a, b in ol], 150, True)]
    def shell_(OL, prof, xa):                                 # hollow cap: the wall's section swept round the outline, d inwards from it
        ar = sum(OL[k - 1][0] * OL[k][1] - OL[k][0] * OL[k - 1][1] for k in range(len(OL))); s = 1 if ar > 0 else -1; rows = []
        for i in range(len(OL)):
            a, b, c_ = OL[i - 1], OL[i], OL[(i + 1) % len(OL)]; t = V((c_[0] - a[0], c_[1] - a[1], 0)).normalized(); n_ = V((-t.y, t.x, 0)) * s; rows.append([V((xa + x, b[0] + n_.x * d, b[1] + n_.y * d)) for d, x in prof])
        o = grid_mesh('sh', rows + [rows[0]], True, False, M_); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free(); fix_normals(o); return o
    def in_(OL, d):
        ar = sum(OL[k - 1][0] * OL[k][1] - OL[k][0] * OL[k - 1][1] for k in range(len(OL))); s = 1 if ar > 0 else -1; r = []
        for i in range(len(OL)): a, b, c_ = OL[i - 1], OL[i], OL[(i + 1) % len(OL)]; t = V((c_[0] - a[0], c_[1] - a[1], 0)).normalized(); r.append((b[0] - t.y * s * d, b[1] + t.x * s * d))
        return r
    H = .0215; wall = [(0, 0), (0, H - .005), (.0012, H - .002), (.0036, H), (.0052, H), (.0052, H - .0018), (.0032, H - .0024), (.0018, H - .0055), (.0018, 0)]
    slot = round_poly([(1.442, .232), (1.340, .228), (1.340, .250), (1.442, .259)], .006, 5); face = plate(in_(OL, .0051), .0018, (x0 + H - .0009, 0, 0), Y, Z, [slot, (*pv, .0395)], M_, .0002)
    lip = tube([V((x0 + H, p.x, p.y)) for p in resample([(a, b, 0) for a, b in slot], 48, True)], .0014, M_, 8, closed=True)
    dome = lathe([(H - .0018, .0397), (H + .0006, .0397), (H + .0010, .0385), (H + .0004, .0368), (H - .0004, .0362), (H + .0030, .0350), (H + .0040, .0335), (H + .0044, .0060), (H + .0030, .0052), (H + .0030, .0), (H + .0012, .0), (H + .0012, .0335), (H - .0018, .0350)], (x0, *pv), X, 72, M_)
    part('tr_seat_recliner_cover_l', shell_(OL, wall, x0), face, lip, dome, screw((x0 + H + .0030, *pv), X, .0045, 'steel_dark', .012), smooth=40)
    a2 = round_poly([bt(.0655, .036), bt(.215, .031), bt(.243, .012), bt(.243, -.020), bt(.215, -.040), bt(.0655, -.046)], .020, 6); A2 = [(p.x, p.y) for p in resample([(a, b, 0) for a, b in a2], 120, True)]; H2 = .0150; xa = O.x + .0115
    w2 = [(0, 0), (0, H2 - .006), (.0016, H2 - .0025), (.0050, H2 - .0004), (.0078, H2), (.0078, H2 - .0018), (.0052, H2 - .0024), (.0030, H2 - .0045), (.0018, H2 - .0072), (.0018, 0)]
    part('tr_seat_recliner_arm_cover_l', shell_(A2, w2, xa), plate(in_(A2, .0077), .0018, (xa + H2 - .0009, 0, 0), Y, Z, (), M_, .0002), smooth=50)
if 'seat' in DO:
    seat()
    for i in ('tr_seat_cover_back_l', 'tr_seat_foam_back_l', 'tr_seat_frame_back_l'):      # the inner bolster is pressed flat beside the tunnel
        for v in PARTS[i].data.vertices:
            z = v.co.z; w = ss(.385, .410, z) * ss(.530, .480, z); d = v.co.x - float(np.interp(z, (.35, .40, .44, .475, .52), (.150, .1445, .1390, .1350, .1240)))
            if w > 0 and d < .05: v.co.x += w * (.004 + .046 * (d + .014) / .064 - d)

# ---------------------------------------------------------------- door cards (straight pictures of loose cards: cabin/door_panel_1 of 1999-2000 and of 2001-05; trim/b99_045)
_SD = {}
def sd_(P, a, b):                                            # signed distance to an outline, + inside: looked up in a table with 1.5 mm steps, within 60 mm of the outline
    k = id(P)
    if k not in _SD or _SD[k][0] is not P:
        g = .0015; Q = np.array(P, float); y0, z0 = Q.min(0) - .060; y1, z1 = Q.max(0) + .060; ys, zs = np.arange(y0, y1 + g, g), np.arange(z0, z1 + g, g); A, B = np.meshgrid(ys, zs, indexing='ij'); D = np.full(A.shape, 9.); In = np.zeros(A.shape, bool)
        for (p1, q1), (p2, q2) in zip(np.roll(Q, 1, 0), Q):
            dx, dy = p2 - p1, q2 - q1; t = np.clip(((A - p1) * dx + (B - q1) * dy) / max(1e-12, dx * dx + dy * dy), 0, 1); D = np.minimum(D, np.hypot(A - p1 - t * dx, B - q1 - t * dy))
            if q1 != q2: In ^= ((q1 > B) != (q2 > B)) & (A < p1 + (B - q1) * dx / (q2 - q1))
        _SD[k] = (P, y0, z0, g, np.where(In, D, -D).tolist())
    _, y0, z0, g, D = _SD[k]; u, v = (a - y0) / g, (b - z0) / g
    if u < 0 or v < 0 or u >= len(D) - 1 or v >= len(D[0]) - 1: return -.060
    i, j = int(u), int(v); u -= i; v -= j; r0, r1 = D[i], D[i + 1]; return (r0[j] * (1 - v) + r0[j + 1] * v) * (1 - u) + (r1[j] * (1 - v) + r1[j + 1] * v) * u
CZ0, CZ1 = .345, .802
if LATE: NP = lambda px, py: (.679 + (px - 78) * .000975, CZ0 + (1090 - py) * .000989)                       # place on the picture (front edge left) -> y, z
else: NP = lambda px, py: (.679 + (px - 48) * .000935, CZ0 + (522 - py) * .000935)
nps = lambda P: [NP(*p) for p in P]; soft_ = lambda P, n=5: [(p.x, p.y) for p in smooth_path([(a, b, 0) for a, b in nps(P + P[:1])], n)][:-1]
if LATE:
    OUT = round_poly(nps([(222, 625), (560, 618), (1122, 612), (1125, 700), (1110, 800), (1078, 915), (1022, 1040), (985, 1092), (600, 1092), (112, 1090), (80, 960), (78, 890), (90, 830), (130, 745)]), [.012, 0, .008, .06, .06, .06, .04, .040, 0, .045, .04, .04, .04, .03], 6)
    BOWL = soft_([(320, 800), (420, 764), (520, 740), (640, 713), (800, 693), (960, 684), (1060, 686), (1086, 715), (1084, 790), (1066, 850), (1030, 888), (900, 900), (790, 903), (740, 915), (700, 960), (640, 993), (560, 1005), (440, 1005), (405, 960), (385, 900), (350, 862), (322, 832)])
    CORN = nps([(130, 755), (222, 626), (560, 620), (555, 645), (522, 682), (470, 708), (400, 725), (320, 738), (215, 747)]); EYE = nps([(330, 690), (328, 665), (345, 655), (375, 655), (394, 668), (392, 690), (378, 712), (350, 714)]); ALM = soft_([(322, 690), (330, 652), (400, 652), (464, 660), (440, 690), (390, 714), (340, 716)]); CSC = NP(233, 689)
    HOV_ = round_poly(nps([(566, 764), (662, 760), (666, 822), (572, 825)]), .021, 6); SPN = NP(273, 973); SPR = .0885
    LOWP = nps([(100, 1042), (150, 1040), (140, 965), (160, 895), (205, 860), (262, 847), (318, 856), (362, 892), (392, 950), (412, 1000), (450, 1005), (560, 1004), (640, 988), (728, 1086), (600, 1088), (170, 1086), (125, 1070)]); LR = [.004, .006, .03, .03, .03, .03, .03, .03, .03, .012, .02, 0, .004, .006, 0, .02, .02]
    HK = [((436, 757), .012, .014, .012), ((450, 765), .026, .024, .018), ((480, 783), .037, .023, .018), ((525, 828), .043, .021, .016), ((572, 873), .046, .025, .016), ((622, 915), .046, .036, .019), ((665, 938), .046, .036, .020), ((705, 933), .040, .026, .018), ((738, 922), .031, .013, .012), ((755, 917), .024, .004, .006)]; HSC = (462, 796)
else:
    OUT = round_poly(nps([(215, 28), (600, 38), (1137, 38), (1136, 135), (1120, 230), (1083, 338), (1032, 445), (985, 524), (700, 524), (350, 514), (92, 508), (58, 450), (48, 400), (50, 340), (62, 290), (105, 158)]), [.012, 0, .008, .06, .06, .06, .06, .040, 0, 0, .040, .03, .03, .04, .04, .03], 6)
    BOWL = soft_([(306, 205), (345, 166), (430, 148), (520, 130), (620, 112), (760, 100), (900, 95), (985, 98), (1036, 116), (1058, 160), (1058, 230), (1045, 285), (1010, 328), (930, 336), (840, 330), (770, 320), (745, 334), (690, 400), (640, 424), (560, 438), (470, 445), (410, 441), (385, 400), (368, 350), (340, 300), (312, 258)])
    CORN = nps([(105, 159), (215, 29), (560, 40), (552, 62), (520, 88), (470, 110), (400, 126), (305, 141), (200, 152)]); EYE = nps([(318, 88), (320, 66), (338, 57), (368, 58), (390, 72), (386, 95), (370, 112), (340, 116), (322, 106)]); ALM = soft_([(312, 90), (320, 54), (390, 54), (455, 72), (430, 100), (380, 116), (330, 120)]); CSC = NP(222, 92)
    HOV_ = round_poly(nps([(584, 178), (688, 178), (688, 239), (590, 239)]), .021, 6); SPN = NP(255, 402); SPR = .0800
    LOWP = nps([(338, 442), (350, 426), (385, 426), (412, 442), (470, 446), (560, 438), (640, 426), (697, 520), (600, 521), (352, 511)]); LR = [.004, .012, .012, .012, 0, 0, .004, .006, 0, .004]
    GRL = nps([(52, 348), (100, 315), (160, 285), (225, 272), (280, 285), (325, 325), (360, 380), (380, 422), (346, 430), (350, 511), (110, 506), (66, 462), (52, 410)]); GR_ = [.01, .03, .03, .03, .03, .03, .03, .008, .008, .012, .03, .03, .02]
    HK = [((507, 140), .012, .014, .012), ((511, 150), .026, .025, .019), ((523, 180), .038, .0235, .018), ((548, 235), .044, .020, .016), ((582, 298), .046, .023, .016), ((622, 350), .046, .038, .019), ((665, 370), .045, .041, .020), ((712, 366), .042, .034, .019), ((757, 354), .036, .022, .016), ((790, 344), .029, .011, .011), ((803, 341), .023, .004, .006)]; HSC = (496, 170)
LOWS = round_poly(LOWP, LR, 5); CORS = round_poly(CORN, [.006, .012, .004, .02, .04, .04, .04, .03, .03], 5); HC = (sum(p[0] for p in HOV_) / len(HOV_), sum(p[1] for p in HOV_) / len(HOV_))
def swell(y, z): return .0125 + .021 * (1 - ss(-.004, .024, sd_(BOWL, y, z))) * (1 - .30 * ss(.72, .80, z))                # the bowl round the handle lies back, everything round it swells
def rim_(y, z): return 1 - max(0, 1 - max(0, sd_(OUT, y, z)) / .016) ** 2.4                                                  # rounded outer edge
XD = curve([(.35, .6925), (.42, .6905), (.55, .6875), (.62, .6830), (.68, .6670), (.76, .6635), (.79, .6603), (.83, .6603)])      # the new door frame stands further in at the top
frt = lambda y, z: XD(z) - float(np.interp(y, (.764, .785, .800, .935, .985), (.6465, .6435, .6385, .6370, .590)))      # the front edge stands beside the cowl's side wall and the end of the dash
def card_nb(y, z):                     # how far the card stands in from the door frame
    if sd_(OUT, y, z) <= 0: return .0010
    b = h = swell(y, z)
    for P in (CORS, LOWS) + (() if LATE else (GRS,)): h = min(h, b - (b - .0125) * ss(.005, .016, sd_(P, y, z)))      # hollow behind the loose pieces
    h -= .0030 * ss(-.012, -.001, sd_(HOV_, y, z)); return max(.0012, min(h * rim_(y, z), frt(y, z) - .0030))
over = lambda y, z: swell(y, z) * rim_(y, z) + .0028          # face of a loose piece that lies on the card
GRS = None if LATE else round_poly(GRL, GR_, 5)
def field(outline, thick, f, holes=(), material='vinyl_dash', step=.0105, ratio=1, name='fd'):
    """A sheet of even thickness whose inner face stands f(y, z) in front of the door frame."""
    o = plate(outline, thick, (0, 0, 0), Y, Z, holes, material, 0); apply(o); bm = bmesh.new(); bm.from_mesh(o.data)
    for ax, k in ((Y, 0), (Z, 1)):
        a, b = min(p[k] for p in outline), max(p[k] for p in outline)
        for i in range(1, int((b - a) / step) + 1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=ax * (a + step * i), plane_no=ax, dist=2e-6)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); near = lambda q: sd_(outline, q.y, q.z) < .011 or any(len(H_) != 3 and abs(sd_(H_, q.y, q.z)) < .006 for H_ in holes)
    for lim in (.0070, .0045): bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) < 1e-6 and e.calc_length() > lim and near((e.verts[0].co + e.verts[1].co) / 2)], cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    F_ = {}
    def h_(y, z):
        k = (round(y, 5), round(z, 5))
        if k not in F_: F_[k] = XD(z) - f(y, z)
        return F_[k]
    for lim in (.0060, .0045, .0032):                        # finer wherever a straight edge would miss the shape by more than 0.4 mm
        es = []
        for e in bm.edges:
            p, q = e.verts[0].co, e.verts[1].co; L_ = e.calc_length()
            if abs(p.x - q.x) > 1e-6 or L_ < lim: continue
            a_, b_ = h_(p.y, p.z), h_(q.y, q.z)
            if any(abs(h_(p.y + (q.y - p.y) * t, p.z + (q.z - p.z) * t) - a_ - (b_ - a_) * t) > .0004 for t in (.5, .25, .75)): es.append(e)
        if not es: break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1); bmesh.ops.triangulate(bm, faces=[g_ for g_ in bm.faces if len(g_.verts) > 3])
    m = sum(v.co.x for v in bm.verts) / len(bm.verts); C_ = {}
    for v in bm.verts:
        k = (round(v.co.y, 5), round(v.co.z, 5))
        if k not in C_: C_[k] = XD(v.co.z) - f(v.co.y, v.co.z)
        v.co.x = C_[k] + (thick if v.co.x > m else 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    if len(o.data.polygons) > 12000: thin(o, .5)
    o.name = name; return o
def mesh_grille(inside_, at, pit, box_, material='black_plastic', wd=.40):
    """Open hexagon mesh; at(y, z) -> point on its face."""
    vs, fs, idx = [], [], {}; (y0, y1), (z0, z1) = box_
    def vid(y, z):
        k = (round(y * 1e5), round(z * 1e5))
        if k not in idx: idx[k] = len(vs); vs.append(at(y, z))
        return idx[k]
    for j in range(int((z1 - z0) / (pit * .866)) + 2):
        for i in range(int((y1 - y0) / pit) + 2):
            cy, cz, s3 = y0 + pit * (i + (j % 2) * .5), z0 + pit * j * .866, pit / math.sqrt(3)
            if not inside_(cy, cz): continue
            O_ = [vid(cy + s3 * sin(TAU * k / 6), cz + s3 * cos(TAU * k / 6)) for k in range(6)]; b = len(vs)
            for k in range(6): vs.append(at(cy + pit * wd * sin(TAU * k / 6), cz + pit * wd * cos(TAU * k / 6)) + X * .0006)
            fs += [(O_[k], O_[(k + 1) % 6], b + (k + 1) % 6, b + k) for k in range(6)]
    o = new('gm', vs, fs, material); mod(o, 'SOLIDIFY', thickness=.0008, offset=0); apply(o); n = len(vs)
    for i, v in enumerate(o.data.vertices):                  # a corner thrown far out by the thickness goes back
        if (v.co - V(vs[i % n])).length > .0015: v.co = V(vs[i % n]) + X * (.0004 if i < n else -.0004)
    return o
def edge_vinyl(o):                                      # the skin of the card is folded over the board's upper edge
    zt = max(v.co.z for v in o.data.vertices) - .012; o.data.materials.append(mat('vinyl_dash')); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zt), plane_no=(0, 0, 1))
    for f in bm.faces:
        if f.calc_center_median().z > zt: f.material_index = len(o.data.materials) - 1
    bm.to_mesh(o.data); bm.free(); return o
bx = lambda P: ((min(p[0] for p in P), max(p[0] for p in P)), (min(p[1] for p in P), max(p[1] for p in P)))
def door_lip(T):                                        # the card's upper edge reaches over the door's inner flange to the seal, so that no paint shows (cabin/ae99_046, trim/b99_034)
    D_ = metal('bd_door_shell_l'); F_ = metal('gl_quarter_frame_l', 'gl_quarter_seal_l'); S_ = metal('gl_belt_inner_l', 'gl_quarter_frame_l', 'gl_quarter_seal_l'); rw = []
    if not D_ or not S_: print('no lip on the door card: body or glass not built'); return []
    for k in range(108):
        y = .848 + .008 * k; tp = [(x, D_.ray_cast(V((x, y, .86)), -Z, .09)[0]) for x in [.662 + .0005 * i for i in range(50)]]; tp = [(x, h.z) for x, h in tp if h]
        if not tp: continue
        zf = max(z for _, z in tp); xe = max(x for x, z in tp if z > zf - .003); xi = [h.x for h in (D_.ray_cast(V((.62, y, zf - d)), X, .06)[0] for d in (.004, .006, .008, .010)) if h]; xs = [h.x for h in (S_.ray_cast(V((.645, y, zf + d)), X, .06)[0] for d in (-.001, .0005, .002, .0035, .005)) if h]; c = T.ray_cast(V((.6585, y, .86)), -Z, .12)[0]
        fb = [h.z for h in (F_.ray_cast(V((x, y, zf - .012)), Z, .05)[0] for x in (min(xs, default=.70) + d for d in (.0015, .004, .007, .010))) if h] if F_ and y < 1.122 else []      # underside of the quarter window's frame
        if xi and c: rw.append([y, zf, min(xi), xe, min(xs, default=.70), c.z, BELT(y) - CZ1, min(fb, default=zf + .0045)])
    if len(rw) < 20: print('no lip on the door card: flange not found'); return []
    r0 = [r[4] for r in rw]
    for _ in range(2): rw = [[r[0]] + [sum(q[j] for q in rw[max(0, i - 2):i + 3]) / len(rw[max(0, i - 2):i + 3]) for j in range(1, 8)] for i, r in enumerate(rw)]
    near = lambda i: min(r0[max(0, i - 3):i + 4]); g = []
    for i, (y, zf, xi, xe, xs, zc, up, fb) in enumerate(rw):
        xs = near(i); zf -= up; xd = max(xi + .0055, min(xe + .0030, xs - .0026)); g.append([V((x, y, z)) for x, z in ((.6583, zc), (min(.6586, xi - .0016), max(zf - .0055, zc + .0016)), (xi + .0002, zf - .0008), (xi + .0036, zf + .0012), (xd - .0006, zf + .0012), (xd, zf + .0002))])
        w = ss(1.142, 1.133, y); dn = min(zf + .0002, fb - up - .0034); g[-1] += [V((xd + .0005 + ((xs + d if y < 1.100 else xs - .0005 + .05 * d) - xd) * w, y, zf + .0002 + (dn - zf - .0002) * w - .0003)) for d in (.0020, .0100)]      # beside the quarter window it runs on under the frame, so that nobody looks down into the door
    o = grid_mesh('dl', g, False, False, 'vinyl_dash'); q = min(o.data.polygons, key=lambda q: -abs(q.normal.z))
    if q.normal.z < 0: o.data.flip_normals()
    mod(o, 'SOLIDIFY', thickness=.0011, offset=1); apply(o); print('lip of the door card: y', round(rw[0][0], 3), 'to', round(rw[-1][0], 3)); g = []
    for k in range(9):                                        # in front of the lip, where the frame stands on the flange: a strip before the painted face
        y = (.7975, .8012, .8050)[k] if k < 3 else .8050 + .0075 * (k - 2); yq = max(y, .8004); tp = [h.z for h in (D_.ray_cast(V((x, yq, .86)), -Z, .09)[0] for x in [.660 + .001 * i for i in range(20)]) if h]; c = T.ray_cast(V((.6585, yq, .86)), -Z, .12)[0]
        if not tp or not c: continue
        up = BELT(y) - CZ1; zf = max(tp); xi = [h.x for h in (D_.ray_cast(V((.62, yq, zf - d)), X, .06)[0] for d in (.0022, .004, .006, .008)) if h]; xq = [h.x for h in (F_.ray_cast(V((.645, yq, zf + d)), X, .03)[0] for d in (.0006, .0018, .0030)) if h] if F_ else []
        if xi: x0 = min(xi) - .0022; zt = max(c.z + .0030, zf - up - .0030); xq = max(x0 + .0016, min(xq, default=.668) - .0006); g.append([V((x, y, z)) for x, z in ((min(.6583, x0 + .0004), c.z - .0006), (x0, c.z + .0014), (x0, .5 * (c.z + zt)), (x0 + .0002, zt), (x0 + .0012, zf - up + .0002), (.5 * (x0 + .0012 + xq), zf - up + .0006), (xq, zf - up + .0006))])
    if len(g) < 3: print('no strip in front of the lip'); return [o]
    f_ = grid_mesh('dl2', g, False, False, 'vinyl_dash'); q = max(f_.data.polygons, key=lambda q: abs(q.normal.x))
    if q.normal.x > 0: f_.data.flip_normals()
    mod(f_, 'SOLIDIFY', thickness=.0010, offset=1); apply(f_); print('strip in front of the lip:', len(g), 'sections'); return [o, f_]
def door():
    N_ = lambda y, z, up=0: V((XD(z) - card_nb(y, z) - up, y, z)); ring_ = lambda P, d: round_poly([(p[0], p[1]) for p in P], 0) if not d else [(a, b) for a, b in inset_(P, d)]
    def inset_(P, d):                                        # outline moved inwards
        ar = sum(P[k - 1][0] * P[k][1] - P[k][0] * P[k - 1][1] for k in range(len(P))); s = 1 if ar > 0 else -1; r = []
        for i in range(len(P)): a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; t = V((c[0] - a[0], c[1] - a[1], 0)).normalized(); r.append((b[0] - t.y * s * d, b[1] + t.x * s * d))
        return r
    spk = (SPN[0], SPN[1], SPR - .010)
    card = field(OUT, .0022, card_nb, [HOV_, spk]  , 'vinyl_dash'); T = bvh(card); lines = [([N_(*p) for p in resample([(a, b, 0) for a, b in (nps([(640, 988), (728, 1088)]) if LATE else nps([(640, 426), (697, 522)]))], 20) for p in ((p.x, p.y),)], .0016, .0018)]
    sew(card, lines, None, ['vinyl_dash'], fine=.004, reach=.005); T = bvh(card); hl = [N_(*p) for p in inset_(HOV_, -.0022)]
    ex = [stitches(hl + hl[:1], T, 'grey_plastic', pitch=.0045)]
    if LATE:                                                 # half-oval insert behind the handle, embossed, in the material of the seats
        INS = soft_([(690, 868), (703, 846), (742, 803), (800, 766), (870, 743), (945, 733), (1010, 736), (1046, 752), (1058, 787), (1054, 824), (1036, 852), (1005, 864), (900, 869), (780, 874), (706, 877)]); up_ = lambda y, z: card_nb(y, z) + .0012 + .0022 * ss(0, .010, sd_(INS, y, z))
        part('tr_door_insert_l', field(INS, .0016, up_, (), MID_), tube([V((XD(z) - card_nb(y, z) - .0016, y, z)) for y, z in inset_(INS, -.0008)], .0011, 'vinyl_dash', 6, closed=True), smooth=70)
    part('tr_door_card_l', card, *ex, *door_lip(T), smooth=60)
    cy, cz = (.679 + 1.700) / 2, (CZ0 + CZ1) / 2; bo = [(cy + (y - cy) * .985, cz + (z - cz) * .972) for y, z in OUT]; q_ = [(1070, 330), (985, 480), (800, 508), (600, 508), (350, 498), (125, 490), (75, 380), (100, 230)] if not LATE else [(1065, 900), (985, 1050), (800, 1075), (600, 1075), (350, 1072), (130, 1050), (100, 900), (125, 790)]; clips = [(cy + (y - cy) * .965, cz + (z - cz) * .95) for y, z in nps(q_)]
    bd = plate(bo, .0025, (.7005, 0, 0), Y, Z, [spk, inset_(HOV_, .0015), (*NP(440, 250 if not LATE else 850), .012)], 'gasket', .0004)
    part('tr_door_board_l', edge_vinyl(hang(bd, .7032)), *[lathe([(-.001, .009), (.0015, .009), (.002, .004), (.005, .004), (.0075, .0062), (.0135, .0025), (.0140, 0)], (XD(z) - .0014, y, z), X, 16, 'white_plastic') for y, z in clips])
    # corner piece under the mirror with the tweeter's oval grille in an almond-shaped hollow
    al = lambda y, z: sd_(ALM, y, z); ch_ = lambda y, z: over(y, z) - .0085 * ss(0, .014, al(y, z)) * (.35 + .65 * ss(ALM_X[1], ALM_X[0], y)) + .0040 * ss(.004, -.020, y - NP(290 if not LATE else 310, 0)[0]) * ss(.002, .014, sd_(CORS, y, z))
    ch = lambda y, z: min(ch_(y, z), max(.0040, frt(y, z)))
    ALM_X = (min(p[0] for p in ALM), max(p[0] for p in ALM)); eye = round_poly(EYE, .010, 5)
    co = field(CORS, .0020, ch, [eye, (*CSC, .0045)], 'vinyl_dash'); part('tr_door_corner_trim_l', co, mesh_grille(lambda y, z: sd_(eye, y, z) > -.0008, lambda y, z: V((XD(z) - ch(y, z) + .0024, y, z)), .0040, bx(eye)), smooth=50)
    cx = V((XD(CSC[1]) - ch(*CSC), *CSC)); part('tr_door_corner_screw_l', lathe([(0, 0), (0, .0059), (.0010, .0059), (.0023, .0037), (.0026, 0)], cx, -X, 20, 'black_paint'), cyl(cx + X * .026, cx - X * .0005, .0031, 'black_paint', 10), *[box(cx - X * .0025, (.0006, a, b), 'black_plastic', 0) for a, b in ((.0056, .0010), (.0010, .0056))])
    ey = (sum(p[0] for p in eye) / len(eye), sum(p[1] for p in eye) / len(eye)); o = V((XD(ey[1]) - ch(*ey) + .0070, *ey))      # tweeter: small dome on a round magnet, held behind the grille
    part('tr_tweeter_l', lathe([(0, 0), (0, .0100), (.0022, .0125), (.0010, .0150), (-.0008, .0170), (-.0008, .0215), (.0065, .0215), (.0065, .0160), (.0155, .0160), (.0160, .0150), (.0160, 0)], o, X, 40, 'black_plastic'), lathe([(.0002, 0), (-.0052, .0018), (-.0040, .0060), (.0003, .0098)], o, X, 32, 'rubber'), box(o + V((.0105, 0, -.0185)), (.0070, .0110, .0080), 'white_plastic', .0006))
    # lower piece: lip of the map pocket (from 2001 with the ring round the loudspeaker in one piece)
    ZL = lambda y: NP(0, 1004 if LATE else 443)[1]; zb = NP(0, 1086 if LATE else 520)[1]
    def lh(y, z):
        v = min(1, max(0, (z - zb) / (ZL(y) - zb))); h = max(over(y, z), (.0330 + .0110 * ss(0, 1, v) * ss(NP(330, 0)[0], NP(420, 0)[0], y)) * rim_(y, z) + .0010)
        if LATE: r = math.hypot(y - SPN[0], z - SPN[1]); h += .0050 * ss(SPR + .018, SPR + .004, r)
        return h
    lo = field(LOWS, .0022, lh, [(SPN[0], SPN[1], SPR)] if LATE else [], 'vinyl_dash'); rb = [cyl((XD(z) - lh(y, z) + .0015, y, z), (XD(z) - card_nb(y, z) + .001, y, z), .0055, 'black_plastic', 14) for y, z in nps([(200, 1075), (420, 1070), (640, 1070)] if LATE else [(375, 500), (520, 505), (650, 508)])]
    part('tr_door_pocket_l', lo, *rb, smooth=50)
    # grille of the loudspeaker: 1999-2000 a flat panel that fills the lower front corner, from 2001 round
    if LATE:
        dm = lambda y, z: .0345 + .0050 - .0010 - .0040 * min(1, (math.hypot(y - SPN[0], z - SPN[1]) / SPR)) ** 2; pt = lambda y, z: V((XD(SPN[1]) - dm(y, z), y, z)); R1 = SPR - .0010; xo = XD(SPN[1]) - .0350
        part('tr_door_speaker_grille_l', lathe([(.0060, R1), (0, R1), (-.0012, R1 - .0010), (-.0012, R1 - .0040), (0, R1 - .0050), (.0060, R1 - .0050)], (xo, *SPN), X, 72, 'black_plastic', closed=True), mesh_grille(lambda y, z: math.hypot(y - SPN[0], z - SPN[1]) < R1 - .0050, pt, .0062, ((SPN[0] - SPR, SPN[0] + SPR), (SPN[1] - SPR, SPN[1] + SPR))), smooth=40)
    else:
        gh = over; inn = inset_(GRS, .0075)
        part('tr_door_speaker_grille_l', field(GRS, .0020, gh, [inn], 'vinyl_dash'), mesh_grille(lambda y, z: sd_(GRS, y, z) > .0072, lambda y, z: V((XD(z) - gh(y, z) + .0012, y, z)), .0068, bx(GRS)), *[cyl((XD(z) - gh(y, z) + .0015, y, z), (XD(z) - card_nb(y, z) + .001, y, z), .0045, 'black_plastic', 12) for y, z in (resample([(a, b, 0) for a, b in inset_(GRS, .0045)], 6, True)[k].xy for k in range(6))], smooth=50)
    sz = SPN[1]; b = V((XD(sz) + .0005, *SPN)); fr = lathe([(-.0005, .0735), (.0020, .0735), (.0024, .0640), (.010, .0600), (.030, .0400), (.032, .0300), (.030, .0290), (.0285, .0390), (.0085, .0585), (.0010, .0625), (-.0005, .0630)], b, X, 48, 'steel_dark', closed=True); cut(fr, [cyl(b + V((.014, .052 * cos(a), .052 * sin(a))), b + V((.030, .046 * cos(a), .046 * sin(a))), .012, seg=14) for a in [TAU * k / 6 for k in range(6)]])
    sp = [fr, lathe([(-.0008, .0625), (.0010, .0615), (-.0018, .0585), (.0012, .0550), (.0030, .0540)], b, X, 56, 'rubber'), lathe([(.0025, .0545), (.012, .035), (.021, .0170), (.023, .0135)], b, X, 56, 'black_plastic'), lathe([(.023, .0138), (.0165, .0125), (.0125, .0080), (.0110, 0)], b, X, 32, 'black_plastic_gloss'), lathe([(.031, .0355), (.0315, .0365), (.036, .0365), (.0365, .0355)], b, X, 40, 'zinc'), lathe([(.0365, .0345), (.0500, .0345), (.0505, .0335), (.0505, 0)], b, X, 40, 'steel_dark'), cyl(b + X * .0505, b + X * .0535, .0300, 'zinc', 40, bevel=.001)]
    sp += [bolt(b + V((.0, .0690 * cos(a), .0690 * sin(a))) - X * .0005, -X, .004, .014, 'zinc') for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)] + [box(b + V((.030, 0, -.050)), (.012, .018, .012), 'white_plastic', .001), box(b + V((.030, 0, -.0575)), (.007, .012, .005), 'black_plastic', .0005)]
    part('tr_door_speaker_l', *sp)
    # pull handle: from its foot at the top it bows down and runs out as an arm rest
    def sect(p, tdir, a, b_, n=30):
        u = X.cross(tdir).normalized(); return [p + X * (a * math.copysign(abs(cos(t)) ** (2 / 2.8), cos(t))) + u * (b_ * math.copysign(abs(sin(t)) ** (2 / 2.8), sin(t)) ) for t in [TAU * k / n for k in range(n)]]
    P, A = [], []
    for q, off, hb, a in HK: y, z = NP(*q); P.append(V((XD(z) - .0125 - off, y, z))); A.append((a, hb))
    Q = smooth_path(P, 6); R = []
    for i, p in enumerate(Q):
        t = (Q[min(len(Q) - 1, i + 1)] - Q[max(0, i - 1)]).normalized(); k = min(len(A) - 2, i // 6); f = i / 6 - k; m_ = [A[k][j] + (A[k + 1][j] - A[k][j]) * f for j in (0, 1)]; R.append(sect(p, t, *m_))
    arm = grid_mesh('arm', R, True, True, 'vinyl_dash'); TA = bvh(arm); ft = []
    for q in ((512, 152), (640, 372), (715, 372)) if not LATE else ((452, 766), (640, 932), (700, 934)): y, z = NP(*q); h = TA.ray_cast(V((XD(z), y, z)), -X)[0]; ft += [cyl((h.x - .004, y, z), (XD(z) + .004, y, z), .011, 'black_plastic', 20, bevel=.001)] if h else []
    y, z = NP(*HSC); h, n_, _, _ = TA.ray_cast(V((.5, y, z)), X); sc = []
    part('tr_door_armrest_l', arm, *ft, smooth=50)
    if h: part('tr_door_armrest_screws_l', lathe([(-.0010, .0060), (.0006, .0072), (.0010, .0082), (-.0002, .0090)], h, n_, 24, 'black_plastic'), cyl(h - n_ * .0010, h + n_ * .0002, .0062, 'black_paint', 20), screw(h - n_ * .0002, n_, .0040, 'zinc_yellow', .030))
    else: raise SystemExit('handle screw missed')
    # inner release handle (cabin/inner_handles_2 to _4): dished bezel in the card, zinc bracket, long finger lever, below its root the lock tab with a red mark
    x0 = XD(HC[1]) - .0125; L = lambda d, x: [V((x, a, b)) for a, b in inset_(HOV_, d)]
    cu = grid_mesh('cup', [L(-.0050, x0 + .0015), L(-.0050, x0 - .0020), L(-.0040, x0 - .0036), L(-.0020, x0 - .0042), L(0, x0 - .0034), L(.0012, x0 - .0010), L(.0030, x0 + .0100), L(.0050, x0 + .0165), L(.0075, x0 + .0175), L(.0075, x0 + .0190), L(.0040, x0 + .0182), L(.0014, x0 + .0110), L(-.0004, x0 + .0010), L(-.0022, x0 + .0015), L(-.0050, x0 + .0015)], True, False, 'black_plastic'); bm = bmesh.new(); bm.from_mesh(cu.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(cu.data); bm.free(); fix_normals(cu)
    hy, hz = HC; fl = [(min(a, hy + .010), b) for a, b in inset_(HOV_, .0070)]; part('tr_door_handle_cup_l', cu, plate(fl, .0014, (x0 + .0178, 0, 0), Y, Z, (), 'black_plastic', .0002), smooth=45)
    xb = x0 + .0215; br = [plate(round_poly([(hy - .066, hz - .022), (hy + .040, hz - .022), (hy + .040, hz - .032), (hy + .058, hz - .032), (hy + .058, hz + .030), (hy - .066, hz + .020)], .004), .0015, (xb, 0, 0), Y, Z, [(hy - .056, hz, .0035), (hy - .036, hz - .004, .0035), (hy - .058, hz + .012, .0025)], 'zinc', .0004), box((xb - .0070, hy + .0575, hz - .001), (.0140, .0014, .046), 'zinc', .0004), *[box((xb - .0060, hy + .030, hz + s * .0285), (.0120, .028, .0014), 'zinc', .0004) for s in (1, -1)], cyl((xb - .0090, hy + .030, hz - .0300), (xb - .0090, hy + .030, hz + .0300), .0022, 'steel', 14)]
    part('tr_door_handle_bracket_l', *br)
    xs_ = x0 - .0010; pad = lambda P, r, x, dp, m, k=1: loft([[V((x + d, a, b)) for a, b in inset_(round_poly(P, r, 5), e * k)] for d, e in ((dp, .0022), (.0016, .0002), (0, .0010), (-.0010, .0030))], m)      # rounded slab
    lev = [(hy + .044, hz + .0265), (hy + .012, hz + .0265), (hy - .044, hz + .0215), (hy - .047, hz + .0125), (hy - .040, hz + .0060), (hy + .006, hz + .0060), (hy + .013, hz + .0005), (hy + .044, hz + .0005)]
    lv = pad(lev, [.005, .010, .006, .005, .006, .008, .004, .004], xs_, .0075, 'steel_dark' if YEAR > 2003 else 'black_plastic')
    for v in lv.data.vertices: v.co.x -= .0035 * ss(hy + .02, hy - .05, v.co.y) + .0030 * (1 - ((v.co.z - hz - .013) / .016) ** 2)
    part('tr_door_handle_l', lv, box((xs_ + .0110, hy + .030, hz + .013), (.0130, .012, .018), 'black_plastic', .001), smooth=45)
    lk = pad([(hy + .043, hz - .0010), (hy + .014, hz - .0010), (hy + .014, hz - .0225), (hy + .043, hz - .0240)], .005, xs_ + .0008, .0070, 'black_plastic'); red = box((xs_ + .0060, hy + .0136, hz - .0160), (.0060, .0012, .0065), RED, .0002)
    part('tr_door_lock_knob_l', lk, red, box((xs_ + .0115, hy + .030, hz - .012), (.0120, .012, .012), 'black_plastic', .001), smooth=45)
    ks = [k for k in list(PARTS) if k.startswith(('tr_door', 'tr_tweeter')) and k.endswith('_l')]
    for k in ks:
        for v in PARTS[k].data.vertices: p = v.co; p.z += (BELT(p.y) - CZ1) * ss(.60, .79, p.z)
    fr_ = [k for k in ('tr_door_card_l', 'tr_door_corner_trim_l', 'tr_door_speaker_grille_l', 'tr_door_pocket_l') if PARTS.get(k)]; Ts = [bvh(PARTS[k]) for k in fr_]; dent = {}      # the front edge gives way to the welt on the door post's edge (x .640 to .6535, y .748 to .766)
    def give(y, z):
        q = (round(y, 3), round(z, 3))
        if q not in dent: hs = [h.x for h in (T_.ray_cast(V((.55, q[0], q[1])), X, .125)[0] for T_ in Ts) if h]; dent[q] = max(0, .6555 - min(hs)) if hs else 0
        return dent[q]
    mv = [(v, max([give(v.co.y + a, v.co.z + c) for a in (0, .006) for c in (-.004, .004)]) * ss(.815, .780, v.co.y) * ss(.355, .385, v.co.z)) for k in fr_ for v in PARTS[k].data.vertices if v.co.y < .815 and v.co.z > .355]
    for v, d in mv: v.co.x += d
    print('door card gives way to the welt: most', round(max(d for _, d in mv) * 1000, 1), 'mm')
    both([k[:-2] for k in ks])
def switches():
    """Window switches on the console (cabin/window_switch_1 to _3 of both years): a frame with a hollow, two rockers side by side."""
    c = V((-.0180, 1.2275, .5322)) if LATE else V((-.0218, 1.2925, .5365)); v = V((0, -1, -.030 if LATE else -.050)).normalized(); u = -X; w = u.cross(v).normalized(); F_ = lambda a, b, d: c + u * a + v * b + w * d; M_ = Matrix((u, v, w)).transposed(); rr_ = lambda a, b, r, d, cb=0: [F_(p, q + cb, d) for p, q in round_poly([(-a, -b), (a, -b), (a, b), (-a, b)], r, 6)]
    fr = grid_mesh('sf', [rr_(.0245, .0225, .004, -.022), rr_(.0245, .0225, .004, .0002), rr_(.0335, .0315, .0105, .0002), rr_(.0340, .0320, .0110, .0012), rr_(.0325, .0305, .0100, .0030), rr_(.0240, .0222, .0040, .0026), rr_(.0212, .0195, .0030, -.0050), rr_(.0212, .0195, .0030, -.022), rr_(.0245, .0225, .004, -.022)], True, False, 'black_plastic'); bm = bmesh.new(); bm.from_mesh(fr.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(fr.data); bm.free(); fix_normals(fr)
    part('tr_window_switch', fr, box(F_(0, 0, -.032), (.044, .038, .0195), 'black_plastic', .0015, rot=M_), box(F_(.006, 0, -.048), (.026, .022, .0125), 'black_plastic', .001, rot=M_), box(F_(0, -.004, -.0090), (.0016, .0290, .0080), 'black_plastic', .0004, rot=M_), smooth=40)
    for nm, s in (('l', -1), ('r', 1)):
        rows = []
        for k in range(13):
            t = -1 + 2 * k / 12; h = .0012 + .0030 * t * t - .0040 * max(0, abs(t) - .84) / .16; a = .0088; rows.append([F_(s * .0104 + p, -.0040 + t * .0145, d) for p, d in ((-a, -.0120), (-a, h - .0014), (-a + .0012, h), (a - .0012, h), (a, h - .0014), (a, -.0120))])
        dots = [box(F_(s * .0104 - .0055 + .0022 * i, .0045 + .0016 * j, .0012 + .0030 * ((.0085 + .0016 * j) / .0145) ** 2), (.0012, .0007, .0006), 'black_plastic', 0, rot=M_) for i in range(6) for j in range(3)]
        part('tr_window_rocker_' + nm, grid_mesh('rk', rows, True, True, 'black_plastic_gloss'), *dots, *([text('AUTO', F_(s * .0104, -.0030, .0014), .0030, u, v, .0002)] if LATE and s < 0 else []), smooth=50)
if 'door' in DO: door(); switches()

# ---------------------------------------------------------------- belts: layout as before; reels with coloured covers (cabin/belts_2, _4, _5 of both years)
def recol(i, a, b):
    for sl in PARTS[i].material_slots:
        if sl.material and sl.material.name.split('.')[0] == a: sl.material = mat(b)
def belts():
    belt()
    for e in '_l', '_r':
        for i in ('tr_belt_retractor_frame', 'tr_belt_retractor_bolt'): recol(i + e, 'zinc_yellow', 'black_paint')
        if LATE: recol('tr_belt_spring_cover' + e, 'black_plastic', 'wire_P' if e == '_l' else 'wire_Y'); recol('tr_belt_sensor_cover' + e, 'black_plastic', 'natural_plastic')
        else: recol('tr_belt_spring_cover' + e, 'black_plastic', 'wire_O'); recol('tr_belt_sensor_cover' + e, 'black_plastic', 'wire_G')
    if LATE:                                                 # gas generator below the spool: cast housing on the spring side, tube, white socket with its shorting cap, yellow warning label
        a = lambda x, y, z: RC + V((x, y, z)); h = [(-.027, -.0545), (.024, -.0545), (.026, -.0400), (.012, -.0335), (-.016, -.0335), (-.027, -.0420)]
        part('tr_belt_pretensioner_l', plate(round_poly(h, .004), .0085, a(.0265, 0, 0), Y, Z, (), 'cast_alu', .0010), cyl(a(-.026, -.002, -.0455), a(.0275, -.002, -.0455), .0088, 'steel', 28, bevel=.0008), box(a(-.0295, -.002, -.0455), (.0105, .0175, .0165), 'white_plastic', .0015), box(a(-.0350, -.002, -.0455), (.0030, .0100, .0085), 'wire_Y', .0006), box(a(.0312, -.002, -.0465), (.0004, .036, .010), 'wire_Y', .0001), *[box(a(.0315, -.002, -.0440 - .0028 * k), (.0003, .030 - .006 * k, .0008), 'black_plastic', 0) for k in range(3)])
        both(['tr_belt_pretensioner'])
if 'belt' in DO: belts()

# ---------------------------------------------------------------- cabin floor and side trims (cabin/carpet_set_1 to _3, rear_vertical_carpet_1, parcel_shelf_carpet_1, scuff_plates_1 to _5; 2005 book, interior trim, figures 14 to 23)
def scuff_nb():
    """Sill plate: rolled inner edge that runs on past both ends, tread with two long raised ribs."""
    y0, y1, t0, t1 = .8402, 1.700, .872, 1.664; tz = lambda x: .3105 - (x - .662) * .1957
    roll = [(.6478, .3140), (.6476, .3270), (.6486, .3350), (.6520, .3388), (.6560, .3398), (.6595, .3386), (.6618, .3350), (.6628, .3270), (.6645, .3185), (.6680, .3142)]; trd = [(.6682, .3142)] + [(x, tz(x) + .0032) for x in (.676, .690, .704, .718, .728)] + [(.7345, .3000), (.7378, .2965), (.7390, .2905)]
    def sheet(P, a, b, lift):
        ys = [a, a + .003] + [a + .003 + (b - a - .006) * k / 16 for k in range(1, 17)] + [b]; o = grid_mesh('sc', [[V((x, y, z - (.0022 if y in (a, b) and not lift else 0) + lift * .008 * max(ss(y0 + .043, y0, y), ss(1.655, y1, y)))) for x, z in P] for y in ys], False, False, 'black_plastic'); mod(o, 'SOLIDIFY', thickness=.0024, offset=0); apply(o); return o
    vd = V((1, 0, -.1957)).normalized(); up = Y.cross(vd); up = up if up.z > 0 else -up; mid = (t0 + t1) / 2; on = lambda x, y, h=0: V((x, y, tz(x) + .0044)) + up * h
    rib = lambda x, hw, a, b: loft([[on(x, (a + b) / 2, d) + Y * p + vd * q for p, q in stad_(b - a, hw, e)] for d, e in ((-.0008, 0), (.0008, .0002), (.0018, .0014), (.0022, .0030))], 'black_plastic')
    def stad_(L, hw, e, n=10): L2, r = L / 2 - hw, hw - e; return [(s * L2 + r * cos(t), r * sin(t)) for s, a0 in ((1, -pi / 2), (-1, pi / 2)) for t in [a0 + pi * k / n for k in range(n + 1)]]
    o = [sheet(roll, y0, y1, 1), sheet(trd, t0, t1, 0)] if TURBO else [sheet(roll, y0, y1, 1), sheet(trd, t0, t1, 0), rib(.6875, .0062, t0 + .042, t1 - .042), rib(.7065, .0066, t0 + .036, t1 - .036)]
    o.append(tube([on(x, y, -.0003) for x, y in round_poly([(.6770, t0 + .026), (.7200, t0 + .026), (.7200, t1 - .026), (.6770, t1 - .026)], .012)], .0007, 'black_plastic', 6, closed=True))
    if TURBO:                                                # bright steel sheet over the crown and the tread, two pairs of pressed ribs, oval badge in the middle (msm04r_078)
        Pf = [V((x, 0, z)) for x, z in roll[2:] + trd[:-2]]; n_ = len(Pf); Pf = [p + (lambda t: V((-t.z, 0, t.x)))((Pf[min(k + 1, n_ - 1)] - Pf[max(k - 1, 0)]).normalized()) * .0018 for k, p in enumerate(Pf)]; a, b = t0 + .022, t1 - .022
        st = grid_mesh('ss', [[V((p.x, y, p.z)) for p in Pf] for y in [a + (b - a) * k / 20 for k in range(21)]], False, False, 'steel'); mod(st, 'SOLIDIFY', thickness=.0008, offset=0); apply(st); L_ = b - a
        st_ = lambda x, hw, ya, yb, lv, m: loft([[on(x, (ya + yb) / 2, d) + Y * p + vd * q for p, q in stad_(yb - ya, hw, e, 14)] for d, e in lv], m); rb = ((.0002, 0), (.0016, .0004), (.0022, .0016), (.0024, .0032))
        o += [st] + [st_(x, .0046, a + L_ * f0, a + L_ * f1, rb, 'steel') for x in (.6830, .7030) for f0, f1 in ((.045, .395), (.605, .955))] + [st_(.6950, .0122, mid - .0785, mid + .0785, ((.0002, 0), (.0020, .0002), (.0024, .0008)), 'cast_alu')]
        t_ = text('MAZDASPEED', (0, 0, 0), .02, (1, 0, 0), (0, 1, 0), .0004, 'black_paint'); bm = bmesh.new(); bm.from_mesh(t_.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); bm.to_mesh(t_.data); bm.free(); q = np.array([v.co[:] for v in t_.data.vertices]); lo_, hi_ = q.min(0), q.max(0)
        for v, c in zip(t_.data.vertices, q): h_ = (c[1] - (lo_[1] + hi_[1]) / 2) * .0130 / (hi_[1] - lo_[1]); w_ = (c[0] - (lo_[0] + hi_[0]) / 2) * .134 / (hi_[0] - lo_[0]) + h_ * .25; v.co = on(.6950, mid - w_, .0026 + c[2]) - vd * h_
        fix_normals(t_); o.append(t_)                        # laid for the right side like the script of 1990-97; both() turns it round on the left
    part('tr_scuff_plate_l', *o, *[box((.700, y, tz(.700) - .0045), (.0035, .009, .012), 'white_plastic', .001) for y in (.905, 1.097, 1.377, 1.600)], smooth=32)
def windblocker():
    """Draught board behind the seats (trim/ae99_049, ae99d_024; 2005 book, figures 24 and 28): lower board between the belt towers, upper board that turns on two pivots, net down to the shelf, knob in the middle."""
    U = V((0, .165, .986)).normalized(); Fw = X.cross(U).normalized(); Fw = Fw if Fw.y < 0 else -Fw; O = V((0, 1.897, .772)); f = lambda x, s, d=0: O + X * x + U * s + Fw * d; B_ = 'black_plastic'
    half = [(.546, .004), (.546, .058), (.536, .074), (.522, .148), (.506, .164), (.440, .164), (.408, .146), (.392, .096)]; lo = round_poly(half + [(-x, s) for x, s in half[::-1]], [.004, .008, .010, .016, .014, .018, .020, .012] + [.012, .020, .018, .014, .016, .010, .008, .004], 6)
    def board(P, th, dents=(), m=B_):                         # blow-moulded board: rounded edge, shallow panels
        n = len(P); ar = sum(P[k - 1][0] * P[k][1] - P[k][0] * P[k - 1][1] for k in range(n)); s_ = 1 if ar > 0 else -1; inn = lambda d: [(lambda t: (P[i][0] - t.y * s_ * d, P[i][1] + t.x * s_ * d))(V((P[(i + 1) % n][0] - P[i - 1][0], P[(i + 1) % n][1] - P[i - 1][1], 0)).normalized()) for i in range(n)]
        return [plate(inn(.0022), th, f(0, 0), X, U, (), m, .0030)] + [tube([f(x, s, th / 2 - .0004) for x, s in q], .0012, m, 6, closed=True) for q in dents]
    rr_ = lambda x0, s0, x1, s1, r=.010: round_poly([(x0, s0), (x1, s0), (x1, s1), (x0, s1)], r, 5)
    lb = board(lo, .015, [rr_(-.375, .012, -.075, .084), rr_(.075, .012, .375, .084)] + [round_poly([(s * .425, .070), (s * .520, .070), (s * .508, .140), (s * .440, .146)], .016, 5) for s in (1, -1)])
    part('tr_windblocker', *lb, lathe([(0, .0150), (.0060, .0150), (.0080, .0135), (.0085, 0)], f(0, .046, .0070), Fw, 36, B_), box(f(0, .046, .0175), (.0060, .0080, .0220), B_, .0015, rot=Matrix((X, Fw, U)).transposed()), smooth=35)
    uh = [(.386, .100), (.386, .124), (.372, .160), (.300, .186), (.150, .200), (0, .204)]; up_ = round_poly(uh + [(-x, s) for x, s in uh[-2::-1]], [.006, .010, .030, .08, .12, .20] + [.12, .08, .030, .010, .006], 6)
    part('tr_windblocker_upper', *board(up_, .0110, [rr_(-.350, .112, .350, .146, .012)]), *[cyl(f(s * .380, .110), f(s * .4040, .110), .0032, 'steel', 16, bevel=.0004) for s in (1, -1)], smooth=35)
    nt = lambda y, z: V((y, *(lambda t: (1.876 + (1.896 - 1.876) * t, .6955 + (.7740 - .6955) * t))((z - .0) / .080)))      # net: across y = x of the car, z = way up
    part('tr_windblocker_mesh', mesh_grille(lambda y, z: abs(y) < .536 and .003 < z < .077, nt, .0125, ((-.540, .540), (0, .080)), 'cloth_rib', .30), *[strap([nt(-.541 + 1.082 * k / 12, z) for k in range(13)], .010, lambda t, tan: V((0, .25, .97)), .0022, 'cloth_seat') for z in (.0005, .0790)], *[strap([nt(s * .540, .080 * k / 4) for k in range(5)], .010, X, .0022, 'cloth_seat') for s in (1, -1)])
    part('tr_windblocker_mount_l', box(f(.5500, .031, .0015), (.0050, .030, .046), B_, .0012, rot=Matrix((X, Fw, U)).transposed()), cyl(f(.5440, .031), f(.5575, .031), .0045, 'zinc_yellow', 18, bevel=.0006), box(f(.5470, .031, .0140), (.0140, .0060, .058), B_, .0020, rot=Matrix((X, Fw, U)).transposed())); both(['tr_windblocker_mount'])
    if YEAR > 2003:                                          # small loudspeakers in both raised ends
        c = f(.478, .108, .0074); part('tr_windblocker_speaker_l', lathe([(0, .0300), (.0030, .0300), (.0042, .0288), (.0042, .0262), (.0016, .0255), (0, .0255)], c, Fw, 48, B_, closed=True), lathe([(.0008, .0256), (.0030, .0150), (.0036, 0), (.0022, 0), (.0016, .0150), (-.0004, .0256), (.0008, .0256)], c, Fw, 40, 'gasket')); both(['tr_windblocker_speaker'])
def carpets():
    carpet()
    for e in '_l', '_r':                                      # side trim: post, tower and the large side panel beside the shelf are one moulding now
        q = PARTS.pop('tr_quarter_trim' + e); s = PARTS.pop('tr_shelf_side' + e); q.name = s.name = 'old'; sx = 1 if e == '_l' else -1; cv = bevel(box((sx * .5505, 1.835, .762), (.0046, .034, .026), 'black_plastic', .0012), .0004, 1); part('tr_quarter_trim' + e, q, s, cv, smooth=45)
    PT = metal('sh_boot_partition')
    for i in ('tr_quarter_trim_l', 'tr_quarter_trim_r'):
        for v in PARTS[i].data.vertices if PT else ():      # the rear end lies on the wall of the well
            h = PT.ray_cast(V((v.co.x, v.co.y, .738)), -Z)[0] if v.co.y > 2.02 and v.co.z < .735 else None
            if h and v.co.z < h.z + .0030: v.co.z = h.z + .0030 + .1 * (v.co.z - h.z)
    windblocker()
if 'carpet' in DO: carpets()

# ---------------------------------------------------------------- trunk (trim/ae99d_020, _068, ae99_066, b99_023; msm04r_094 to _103; drawings of 1999 page 683 and 2005 figures 18 and 20)
MZ = .5750                                                    # top of the mat: it lies just over floor pan, spare wheel and battery (four solved photographs, +-30 mm)
def inset(P, d):
    n = len(P); ar = sum(P[k - 1][0] * P[k][1] - P[k][0] * P[k - 1][1] for k in range(n)); s_ = 1 if ar > 0 else -1; o = []
    for i in range(n):
        a, b = V((P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], 0)).normalized(), V((P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1], 0)).normalized(); t = (a + b).normalized(); c = max(.5, t.dot(a)); o.append((P[i][0] - t.y * s_ * d / c, P[i][1] + t.x * s_ * d / c))
    return o
FELT = 'boot_felt' if 'boot_felt' in MATS else 'carpet'         # grey speckled felt of the boot, lighter than the cabin's carpet (msm04r_094, _096)
def lying(outline, z0, thick, h=lambda x, y: 0, material=FELT, step=.022):
    """Soft sheet lying flat: outline in (x, y), underside z0 + h."""
    o = plate(outline, thick, (0, 0, 0), X, Y, (), material, 0); apply(o); bm = bmesh.new(); bm.from_mesh(o.data)
    for ax, k in ((X, 0), (Y, 1)):
        a, b = min(p[k] for p in outline), max(p[k] for p in outline)
        for i in range(1, int((b - a) / step) + 1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=ax * (a + step * i), plane_no=ax, dist=2e-6)
    m = sum(v.co.z for v in bm.verts) / len(bm.verts)
    for v in bm.verts: v.co.z = z0 + h(v.co.x, v.co.y) + (thick if v.co.z > m else 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); return o
def pin(p, n, r=.0100, m='black_plastic'): return lathe([(-.0022, r), (.0012, r * .96), (.0026, r * .62), (.0028, 0)], p, n, 22, m)
# side linings, (upper line, foot) in plan: the front wall slopes forward under the shelf down to the mat; the right side stands almost upright, the left one slopes down to the bin
SIDE = {1: [((-.140, 2.453), (-.140, 2.3000)), ((.300, 2.453), (.290, 2.3000)), ((.400, 2.454), (.360, 2.3080)), ((.440, 2.455), (.405, 2.335)), ((.474, 2.462), (.445, 2.385)), ((.491, 2.477), (.475, 2.430)), ((.498, 2.505), (.500, 2.470)), ((.524, 2.536), (.524, 2.505)), ((.585, 2.560), (.533, 2.545)),
            ((.625, 2.584), (.545, 2.585)), ((.646, 2.610), (.566, 2.612)), ((.654, 2.645), (.590, 2.632)), ((.652, 2.690), (.594, 2.655)), ((.634, 2.720), (.594, 2.700)), ((.629, 2.745), (.606, 2.738)), ((.624, 2.788), (.6195, 2.790))],
        -1: [((-.1412, 2.453), (-.1412, 2.3000)), ((-.300, 2.453), (-.290, 2.3000)), ((-.400, 2.454), (-.360, 2.3080)), ((-.440, 2.455), (-.405, 2.335)), ((-.474, 2.462), (-.445, 2.385)), ((-.492, 2.477), (-.475, 2.430)), ((-.512, 2.502), (-.505, 2.475)), ((-.552, 2.536), (-.550, 2.515)), ((-.606, 2.568), (-.600, 2.550)),
             ((-.634, 2.604), (-.632, 2.595)), ((-.644, 2.650), (-.642, 2.650)), ((-.643, 2.730), (-.641, 2.730)), ((-.636, 2.765), (-.634, 2.765)), ((-.622, 2.790), (-.620, 2.790))]}
def side_way(s, n=150):                                      # both lines with the same count, corners rounded
    P = SIDE[s]; L = [0]
    for (a, c), (b, d) in zip(P, P[1:]): L.append(L[-1] + .5 * (math.dist(a, b) + math.dist(c, d)))
    Q = [[[float(np.interp(L[-1] * i / (n - 1), L, [q[w][k] for q in P])) for k in (0, 1)] for i in range(n)] for w in (0, 1)]
    for q in Q:
        for _ in range(14): q[1:-1] = [[(q[i - 1][k] + 2 * q[i][k] + q[i + 1][k]) / 4 for k in (0, 1)] for i in range(1, n - 1)]
    return Q
BOOT_METAL = ('sh_boot_partition', 'sh_floor_rear', 'sh_floor_side', 'sh_wheelhouse', 'sh_tower_r', 'sh_quarter_inner', 'sh_tail_panel', 'sh_tail_gusset', 'sh_jack_pocket', 'ex_filler_neck', 'ex_filler_hose', 'ex_breather_hose', 'ex_filler_guard', 'ex_tank_upper')
def boot_nb():
    # side linings: each one starts at the seam in the front wall and runs round the wheel house to the lamp
    ZT_ = lambda x: float(np.interp(x, (0, .10, .20, .30, .36, .40, .44, .48), (.833, .832, .827, .819, .814, .810, .805, .796)))      # up to the gutter of the lid's opening
    NI = [(2.535, .545), (2.552, .600), (2.600, .660), (2.652, .728), (2.690, .742), (2.735, .738), (2.772, .700), (2.806, .640), (2.822, .590), (2.826, .545)]; niche = round_poly(NI, .020, 5); pr_ = lambda P, f: loft([[f(a, b, d) for a, b in P] for d in (0, 1)], FELT)      # arch over the battery (msm04r_100)
    LT = {}
    for s, name in ((1, 'tr_boot_side_l'), (-1, 'tr_boot_side_r')):
        W0, W1 = side_way(s); W_ = [V((x, y, 0)) for x, y in W0]; n_ = len(W_); g = []
        for i, p in enumerate(W_):
            t = (W_[min(i + 1, n_ - 1)] - W_[max(i - 1, 0)]).normalized(); out = V((t.y, -t.x, 0)) * s; fr = ss(2.482, 2.458, p.y); zt = ZT_(abs(p.x)) * fr + (.776 + .014 * ss(.545, .505, abs(p.x))) * (1 - fr); zb = .5620; r = []
            for j in range(37):
                u = j / 36; z = zb + (zt - zb) * u; b = float(np.interp(z, (.565, .590, .620, .650, .680, .712, .742), (0, .06, .20, .385, .60, .84, 1))); sw = .008 * sin(pi * min(1, u * 1.2)) * (1 - fr) * (1 + .7 * sin(p.y * 38))      # soft pressed swellings
                back = fr * (.022 * ss(.735, .800, z)) - (1 - fr) * .030 * ss(.745, .776, z) ** 2; r.append(V((W1[i][0] * (1 - b) + p.x * b, W1[i][1] * (1 - b) + p.y * b, z)) + out * (-sw + (-back if fr > .5 else back)))
            g.append(r)
        slot = plate([(2.385, .668), (2.440, .669), (2.460, .673), (2.480, .681), (2.500, .694), (2.520, .721), (2.538, .780), (2.538, .900), (2.385, .900)], .0600, (s * .4590, 0, 0), Y, Z, [], FELT, 0)      # for the arm of the lid's hinge (x .435 to .483 on its whole way, measured), which swings up from here (photos ae99_066, b99_023)
        kn = [pr_(niche, lambda a, b, d: V((-.59 - .11 * d, a, b)))] if s < 0 else []; kn.append(slot); eye = lambda p, n: V((max(-.30, min(.30, p.x)), 2.60, max(.600, min(.740, p.z))))
        pn = []; o = rug(g, .0048, seed=9 + s, bump=.0016, material=FELT, on=(BOOT_METAL, eye, .0066, .0067))
        if s < 0:                                             # flap over the arch: the same sheet laid in front of the lining, 6 mm larger than the opening all round
            FLAP = copy(o, 'flap'); pth = [V((x, y, 0)) for x, y in W1]
            for v_ in FLAP.data.vertices:
                i_ = min(range(1, n_ - 1), key=lambda i: (pth[i].x - v_.co.x) ** 2 + (pth[i].y - v_.co.y) ** 2); t = (pth[i_ + 1] - pth[i_ - 1]).normalized(); d_ = V((t.y, -t.x, 0)); v_.co += d_ * (.0068 if d_.dot(V((-.30, 2.60, 0)) - pth[i_]) > 0 else -.0068)
            bm = bmesh.new(); bm.from_mesh(FLAP.data)
            for co_, no_ in (((0, 2.515, 0), (0, -1, 0)), ((0, 2.775, 0), (0, 1, 0)), ((0, 0, MZ - .0035), (0, 0, -1))):      # trimmed by planes in front, behind and at the mat, each cut face closed again
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co_, plane_no=no_, clear_outer=True, dist=1e-6); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(FLAP.data); bm.free()
            big = inset(niche, -.0060); k_ = max(range(len(big)), key=lambda i: big[i][1]); up_, dn_ = [q for q in big if q[0] <= big[k_][0] and q[1] > .570], [q for q in big if q[0] > big[k_][0] and q[1] > .570]; up_.sort(key=lambda q: q[1]); dn_.sort(key=lambda q: -q[1])
            frame = [(2.400, .500), (up_[0][0], .500)] + up_ + dn_ + [(dn_[-1][0], .500), (2.950, .500), (2.950, .950), (2.400, .950)]; cut(FLAP, [loft([[V((-.40 - .40 * d, a, b)) for a, b in frame] for d in (0, 1)], FELT)])
            vf = FLAP.data; vf.calc_loop_triangles(); print('flap: volume cm3 %.1f' % (1e6 * abs(sum(vf.vertices[t.vertices[0]].co.dot(vf.vertices[t.vertices[1]].co.cross(vf.vertices[t.vertices[2]].co)) for t in vf.loop_triangles)) / 6), 'box', [[round(f(v.co[k] for v in vf.vertices), 3) for k in range(3)] for f in (min, max)])
        LT[s] = bvh(o); o = cut(o, kn); T = bvh(o)
        for a, d in ([(V((.36, 2.60, .752)), -Y), (V((.30, 2.700, .735)), X), (V((.40, 2.56, .742)), V((.6, -.8, 0)))] if s > 0 else [(V((-.36, 2.60, .752)), -Y), (V((-.40, 2.56, .742)), V((-.6, -.8, 0))), (V((-.30, 2.822, .748)), -X)]):
            h = T.ray_cast(a, d.normalized())
            if h[0]: pn.append(pin(h[0], -d.normalized()))
        part(name, o, *pn, smooth=60)
    # end lining: over the panel's upper edge in the middle, in front of the lamps at the corners; open for the lock's loop
    ey = lambda x: float(np.interp(abs(x), (0, .300, .400, .450, .520, .575, .612), (2.899, 2.897, 2.876, 2.858, 2.838, 2.802, 2.764))); xs = [-.612 + 1.218 * k / 150 for k in range(151)]; eys = [ey(x) for x in xs]
    for _ in range(10): eys = [eys[0]] + [(eys[i - 1] + 2 * eys[i] + eys[i + 1]) / 4 for i in range(1, 150)] + [eys[-1]]
    EY = lambda x: float(np.interp(x, xs, eys)); g = []
    for u in [k / 18 for k in range(19)] + [1.05, 1.15, 1.30, 1.45]:
        r = []
        for x, y in zip(xs, eys):
            m = ss(.435, .405, abs(x)); zt = .7480 * m + .7460 * (1 - m); z = .5680 + (zt - .5680) * min(1, u); bk = max(0, u - 1) / .45 * (.009 * m + .012 * (1 - m)); r.append(V((x, y - .006 * sin(pi * min(1, u)) * (1 + .5 * sin(x * 30)) + bk + .006 * ss(.9, 1, u), z + .0016 * min(1, max(0, u - 1) * 6))))
        g.append(r)
    REL = (-.446, .7225); esc = YEAR > 2001; lochs = round_poly([(REL[0] - .026, REL[1] - .021), (REL[0] + .026, REL[1] - .021), (REL[0] + .026, REL[1] + .004), (REL[0] + .010, REL[1] + .021), (REL[0] - .026, REL[1] + .021)], .008, 4)
    o = cut(rug(g, .0046, seed=6, bump=.0010, material=FELT), [box((0, 2.93, .726), (.050, .16, .100), FELT, 0)] + ([pr_(lochs, lambda a, b, d: V((a, 2.80 + .10 * d, b)))] if esc else [])); T = bvh(o); pn = []
    for x in (-.545, -.270, -.120, .270, .545):
        h = T.ray_cast(V((x, 2.60, .728)), Y)
        if h[0]: pn.append(pin(h[0], -Y))
    edge = [(.333, EY(.333) - .0025), (.3475, 2.8635), (.3645, 2.8405), (.3935, 2.8185), (.431, 2.8078), (.4725, 2.8048), (.4725, 2.7985), (.5600, 2.7965), (.5780, 2.7840)]; pn.append(lying(round_poly(edge + [(x, EY(x) - .0025) for x in (.578, .558, .53, .50, .47, .44, .41, .38, .355)], .004, 3), MZ - .0050, .0050))      # left rear corner: it runs on over the floor to the bin, against the mat in a curve (msm04r_096, ae99d_068)
    part('tr_boot_end_trim', o, *pn, smooth=45)
    if esc:                                                   # 2002-05: black dish with the holder for the release handle (2005 book, figures 18 and 25)
        t = V((.03, EY(REL[0] + .015) - EY(REL[0] - .015), 0)).normalized(); fr = t.cross(Z).normalized(); fr = fr if fr.y < 0 else -fr; O = V((REL[0], EY(REL[0]) - .0075, REL[1])); at = lambda a, b, d: O + t * a + Z * b + fr * d; P0 = [(x - REL[0], z - REL[1]) for x, z in lochs]
        dish = grid_mesh('rc', [[at(a, b, d) for a, b in inset(P0, i_)] for i_, d in ((-.0070, .0004), (-.0060, .0026), (-.0010, .0030), (.0012, .0010), (.0026, -.0150), (.0060, -.0175), (.0130, -.0178))], True, False, 'black_plastic'); mod(dish, 'SOLIDIFY', thickness=.0016, offset=-1); apply(dish)
        fl = plate(inset(P0, .0120), .0016, at(0, 0, -.0186), t, Z, [(.008, -.002, .0045)], 'black_plastic', 0); part('tr_boot_release_cover', dish, fl, box(at(-.012, -.010, -.0130), (.010, .008, .008), 'black_plastic', .001), box(at(-.012, .010, -.0130), (.010, .008, .003), 'black_plastic', .0008), smooth=35)
    # flat mat, stiffened by a brown board; a tongue closes the opening behind the battery
    y_ = lambda x: EY(x) - .0125; half = [(0, 2.852), (.030, 2.852), (.046, y_(.05)), (.20, y_(.20)), (.33, y_(.33))]
    def along(s, d=.0016):                                   # edge of the mat along a side lining: where a ray in the mat's plane meets the finished lining
        r = []
        for x, y in side_way(s)[1][::3]:
            a = V((max(-.30, min(.30, x)), 2.60, 0)); e = (V((x, y, 0)) - a).normalized(); h = [q[3] for q in (LT[s].ray_cast(a + Z * z, e, .60) for z in (MZ - .0060, MZ - .0025, MZ + .0010)) if q[0]]
            k = min(h + [(V((x, y, 0)) - a).length - .0030]) - d; r.append((a.x + e.x * k, a.y + e.y * k))
        mid_ = lambda p: math.hypot(p[0], p[1] - 2.60)
        for _ in range(2): r[1:-1] = [min(r[i], tuple((r[i - 1][k] + 2 * r[i][k] + r[i + 1][k]) / 4 for k in (0, 1)), key=mid_) for i in range(1, len(r) - 1)]
        return r
    MO = [(-x, y) for x, y in half[:0:-1]] + half + [(.345, 2.862), (.362, 2.838), (.392, 2.816), (.430, 2.805), (.4700, 2.802), (.4700, 2.5150), (.5140, 2.5150)] + [q for q in along(1)[::-1] if q[1] < 2.506] + [q for q in along(-1)[1:] if q[1] < 2.735] + [(-.620, 2.752), (-.574, y_(.574)), (-.520, y_(.52)), (-.450, y_(.45)), (-.40, y_(.40))]
    wob = lambda x, y: .0014 * noise.noise(V((x * 7, y * 7, 2))) + .0006 * noise.noise(V((x * 40, y * 40, 5)))
    bo = inset(round_poly([(x, min(y, 2.846)) for x, y in MO if not (abs(x) < .04 and y > 2.84) and x < .4701], .006, 3), .010)
    part('tr_boot_mat', lying(round_poly(MO, .006, 3), MZ - .0050, .0050, wob), FLAP, smooth=60)
    hk = [loft([[V((.345 + a, 2.5085 + sy * .011 + b, z)) for a, b in ((-w, -t_), (w, -t_), (w, t_), (-w, t_))] for z, w, t_ in ((MZ - .0082, .009, .0026), (.5590, .0075, .0020), (.5530, .0055, .0014))], 'natural_plastic') for sy in (1, -1)]
    part('tr_boot_mat_board', lying(bo, MZ - .0082, .0026, wob, 'leather_tan', .05), *hk, smooth=50)
    # bin in the left corner
    TR = round_poly([(.4740, 2.520), (.5190, 2.522), (.5265, 2.546), (.5370, 2.578), (.5540, 2.604), (.5760, 2.624), (.5875, 2.646), (.5900, 2.700), (.5880, 2.752), (.5750, 2.780), (.5590, 2.794), (.4740, 2.796)], [.008, .008, .014, .014, .014, .014, .014, .014, .010, .008, .008, .008], 5); ZB = .4600      # narrow in front, wide behind a curved step; outline and floor from solved photographs (msm04r_096, ae99d_068)
    bi = lambda d, l=0: [(x - l * max(0, x - .4740) / .116, y) for x, y in inset(TR, d)]      # the outer wall leans in towards the floor
    b_ = grid_mesh('bin', [[V((x, y, z)) for x, y in bi(i_, l_)] for i_, z, l_ in ((.0004, MZ - .0040, 0), (.0010, MZ + .0012, 0), (.0030, MZ + .0024, 0), (.0115, MZ + .0024, 0), (.0135, MZ + .0006, 0), (.0160, .5400, .006), (.0195, ZB + .0110, .021), (.0210, ZB + .0035, .022), (.0250, ZB, .022))], True, False, 'black_plastic'); fl = plate(bi(.0243, .022), .0020, (0, 0, ZB), X, Y, (), 'black_plastic', 0); mod(b_, 'SOLIDIFY', thickness=.0020, offset=-1); apply(b_)
    part('tr_boot_bin', b_, fl, smooth=40)
    # spare wheel, flat in its well: bright round clamp with a hexagon bolt, yellow warning labels
    global SPC, SPZ
    SPC = (.055, 2.640); SPZ = .4900; ax, CT, tp = spare_wheel(); lb = []; dz = lambda r: float(np.interp(r, (.1180, .1380, .1520), (.0060, .0085, .0060))) - .024
    for a0, a1 in ((.95, 1.75), (-.45, .30)) if not LATE else ((.35, 1.10),):
        k_ = lambda i, j, h, r0, r1: tp(a0 + (a1 - a0) * i / 24, r0 + (r1 - r0) * j / 6, dz(r0 + (r1 - r0) * j / 6) + h); q = grid_mesh('lb', [[k_(i, j, .0007, .1200, .1500) for i in range(25)] for j in range(7)], False, False, 'wire_Y'); mod(q, 'SOLIDIFY', thickness=.0004, offset=0); apply(q); lb.append(q)
        for j in range(5): r = .1245 + .0050 * j; lb.append(tube([tp(a0 + .05 + (a1 - a0 - .10 - .12 * (j % 2)) * i / 24, r, dz(r) + .0009) for i in range(25)], .0007 if j else .0013, 'black_plastic', 4))
    part('tr_spare_label', *lb)
    part('tr_spare_clamp', lathe([(-.0150, .0640), (-.0135, .0655), (-.0118, .0645), (-.0058, .0520), (-.0040, .0400), (-.0052, .0300), (-.0120, .0190), (-.0124, .0045), (-.0142, .0045), (-.0140, .0205), (-.0070, .0315), (-.0060, .0400), (-.0078, .0510), (-.0136, .0632)], CT, ax, 72, 'zinc', closed=True), cyl(CT - ax * .0570, CT - ax * .0115, .0039, 'zinc', 18), lathe([(-.0122, .0045), (-.0122, .0105), (-.0106, .0108), (-.0106, .0045)], CT, ax, 28, 'zinc', closed=True), cyl(CT - ax * .0107, CT - ax * .0050, .0069, 'steel', 6, bevel=.0008), smooth=40)
    # jack, on its side at the right of the well, foot against the wall; bolt with a cross bar (msm04r_100 to _103)
    jx, jy, jz = Y, Z, X; J = V((-.2580, 2.655, .4622)); q = lambda a, b, d: J + jx * a + jy * b + jz * d; M = Matrix((jx, jy, jz)).transposed(); e = .150; lo, hi = -.015, .013; B_ = 'black_paint'
    def arm(p0, p1, half):
        (a0, d0), (a1, d1) = p0, p1; L = math.hypot(a1 - a0, d1 - d0); ux = (jx * (a1 - a0) + jz * (d1 - d0)) / L; uz = jy.cross(ux); o = [plate(round_poly([(-.013, -.010), (L + .013, -.010), (L + .013, .010), (-.013, .010)], .0095), .0026, q(a0, s * half, d0), ux, uz, [(0, 0, .0052), (L, 0, .0052)], B_, .0006) for s in (1, -1)]
        return o + [box(q((a0 + a1) / 2, 0, (d0 + d1) / 2) + uz * .0088, (L * .62, half * 2, .0024), B_, .0008, rot=Matrix((ux, jy, uz)).transposed())]
    ft = [loft([[q(a * k, b * k, lo - .0125 - d) for a, b in round_poly([(-.050, -.029), (.050, -.029), (.050, .029), (-.050, .029)], .006, 3)] for k, d in ((.62, -.004), (.80, .001), (1, .0065), (1, .0088), (.78, .0034), (.60, -.0012))], B_)]
    part('tr_jack', *arm((-.026, lo), (-e, 0), .0185), *arm((.026, lo), (e, 0), .0185), *arm((-.026, hi), (-e, 0), .0145), *arm((.026, hi), (e, 0), .0145), *ft, *[box(q(0, s * .0215, lo - .002), (.082, .003, .022), B_, .0008, rot=M) for s in (1, -1)], box(q(0, 0, hi + .0125), (.064, .040, .003), B_, .001, rot=M), box(q(0, .0185, hi + .0230), (.042, .0030, .0200), B_, .0008, rot=M), *[cyl(q(a, -.024, d), q(a, .024, d), .005, 'steel', 16, bevel=.0008) for a, d in ((-.026, lo), (.026, lo), (-.026, hi), (.026, hi))], *[cyl(q(s * e, -.022, 0), q(s * e, .022, 0), .0095, 'steel_dark', 20, bevel=.001) for s in (1, -1)], smooth=40)
    th = [(-e - .015 + (2 * e + .030) * k / 110, .0052 if k % 2 else .0040) for k in range(111)]; part('tr_jack_screw', lathe([(th[0][0], 0)] + th + [(th[-1][0], 0)], J, jx, 16, 'steel'), cyl(q(e + .002, 0, 0), q(e + .012, 0, 0), .0085, 'steel', 6, bevel=.0008), tube([q(e + .017 + .007 * cos(a), .007 * sin(a), 0) for a in [TAU * k / 24 for k in range(24)]], .0026, 'steel', 10, closed=True), cyl(q(-e - .013, 0, 0), q(-e - .021, 0, 0), .0075, 'steel', 16, bevel=.001))
    bx_ = J + X * (hi + .0240); part('tr_jack_bolt', cyl(V((bx_.x, bx_.y, .4310)), V((bx_.x, bx_.y, .4980)), .0039, 'zinc_yellow', 16), lathe([(0, .0105), (.0018, .0105), (.0022, .0095), (.0022, .0042), (0, .0042)], V((bx_.x, bx_.y, .4824)), Z, 26, 'zinc_yellow', closed=True), cyl(V((bx_.x, bx_.y, .4846)), V((bx_.x, bx_.y, .4990)), .0065, 'zinc_yellow', 18, bevel=.0006), cyl(V((bx_.x - .013, bx_.y - .019, .4942)), V((bx_.x + .013, bx_.y + .019, .4942)), .0034, 'zinc_yellow', 14, bevel=.0006))
    zr = .5030; part('tr_jack_handle', tube(fillet_path([V((-.214, 2.452, zr + .006)), V((-.226, 2.450, zr)), V((-.230, 2.476, zr)), V((-.297, 2.680, zr)), V((-.217, 2.768, zr)), V((-.228, 2.850, zr))], .010, 6), .0048, 'zinc', 16))
    # wheel wrench in its sleeve, on the edge of the tyre
    WC = V((-.2025, 2.5608, .5485)); wd = V((-.30, .954, 0)).normalized(); ws = Z.cross(wd); wp = lambda a, b=0, d=0: WC + wd * a + ws * b + Z * d; so_ = wp(.098, .040, 0); wr = tube(fillet_path([wp(-.128), wp(.098), so_], .016, 8), .0078, 'zinc', 20)
    so = lathe([(-.016, .0085), (-.008, .0142), (.012, .0150), (.0145, .0142), (.0145, .0118)], so_, ws, 28, 'zinc'); hx = [[so_ + ws * d + (wd * cos(TAU * k / 6) + Z * sin(TAU * k / 6)) * .0121 for k in range(6)] for d in (.0146, .001)]; part('tr_wheel_wrench', wr, so, loft(hx, 'steel_dark'), smooth=30)
    rows = [[wp(-.136 + .206 * i / 30, .0235 * w_ * math.copysign(abs(cos(TAU * k / 36)) ** .8, cos(TAU * k / 36)) + .002 * sin(i * .35), (.0112 + .0012 * noise.noise(V((i * .2, k * .3, 3)))) * sin(TAU * k / 36) * (1 - .45 * abs(cos(TAU * k / 36)) ** 3)) for k in range(36)] for i in range(31) for w_ in (1 - .08 * ss(.5, 0, i / 30),)]
    tb = grid_mesh('tb', rows, True, False, FELT); mod(tb, 'SOLIDIFY', thickness=.0018, offset=1); apply(tb); part('tr_tool_bag', tb, smooth=60)
if 'boot' in DO: boot_nb()
def latch_anchors():                                     # 2003-05, passenger seat: two loops of 6 mm wire, 280 mm apart (both from the American rule for child seats); their place behind the seat is an estimate
    for i, a in ((1, -.140), (2, .140)):
        x = -XS + a; foot = plate(round_poly([(-.030, -.016), (.030, -.016), (.030, .016), (-.030, .016)], .006, 4), .0030, (x, 1.6260, .2075), X, Y, [], 'zinc_yellow', .0004)
        w = fillet_path([V((x - .0175, 1.6320, .2090)), V((x - .0175, 1.6180, .2420)), V((x - .0175, 1.6010, .2860)), V((x + .0175, 1.6010, .2860)), V((x + .0175, 1.6180, .2420)), V((x + .0175, 1.6320, .2090))], .007, 6)
        part(f'tr_latch_anchor_{i}', foot, tube(w, .0030, 'zinc_yellow', 14), smooth=40)
        if PARTS.get('tr_carpet_main'): cut_box(PARTS['tr_carpet_main'], (x - .0335, x + .0335), (1.6060, 1.6460), (.19, .32))      # slot in the carpet
if YEAR >= 2003 and 'carpet' in DO: latch_anchors()
def ws_trim():
    """Linings on the inner side of the windscreen frame: one over the header, one on each pillar (workshop manual 2005, figures 12 and 13; black up to the glass on a 2004 car).
    They follow the frame's own tube, from the rubber of the glass round the inner side to the weatherstrip, 1 mm off the sheet and 2.2 mm thick."""
    def mesh_of(sysn, names):
        f = os.path.join(os.environ.get('CAR_OUT', '.'), sysn + '.glb')
        if not os.path.exists(f): return None
        keep = set(bpy.data.objects); mats = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f); new_ = [o for o in bpy.data.objects if o not in keep]; bpy.context.view_layer.update(); vs, fs = [], []
        for o in new_:
            n = o.name if o.name[:3] in ('bd_', 'gl_', 'sh_') else (o.parent.name if o.parent else o.name)
            if o.type == 'MESH' and n in names: b = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[b + i for i in q.vertices] for q in o.data.polygons]
        for o in new_: bpy.data.objects.remove(o, do_unlink=True)
        for m in [m for m in bpy.data.materials if m not in mats]: bpy.data.materials.remove(m)
        return (vs, BVHTree.FromPolygons(vs, fs), fs) if fs else None
    fr = mesh_of('body', ('bd_ws_frame',)); gl = mesh_of('glass', ('gl_windscreen', 'gl_windscreen_seal', 'gl_ws_moulding_top', 'gl_ws_moulding_l', 'gl_ws_moulding_bottom', 'gl_seal_apost_l', 'gl_seal_header', 'gl_quarter_seal_l', 'gl_quarter_frame_l'))
    if not fr or not gl: print('no lining of the windscreen frame: body or glass not built'); return
    P, T = fr[:2]; G = gl[1]; GS = mesh_of('glass', ('gl_windscreen_seal',))[1]; Q_ = mesh_of('glass', ('gl_seal_apost_l', 'gl_seal_header', 'gl_quarter_seal_l', 'gl_quarter_frame_l'))[1]
    cw = mesh_of('shell', ('sh_cowl_box', 'sh_cowl_side_l')); CW = cw[1] if cw else Q_      # the foot of the cover goes down to the dash and stays clear of the cowl
    free_ = lambda p: (CW.find_nearest(p)[3] or 1) > .0060 and (G.find_nearest(p)[3] or 1) > .0027 and (Q_.find_nearest(p)[3] or 1) > (.0055 if p.z < .87 else .0027)
    def mid(sel):                                          # middle of the tube where the test holds
        q = [p for p in P if sel(p)]; return sum((V([f(p[i] for p in q) for i in range(3)]) for f in (min, max)), V((0, 0, 0))) / 2 if len(q) > 5 else None
    way = [m for m in [mid(lambda p, z=z: p.x > (.45 if z > .84 else .56) and abs(p.z - z) < .006) for z in (.782, .796, .812, .830, .850, .880, .910, .940, .970, 1.000, 1.030)] + [mid(lambda p, x=x: abs(p.x - x) < .012 and p.z > 1.08) for x in (.48, .42, .34, .26, .17, .085, 0)] if m]
    way[-1].x = 0; way = resample(smooth_path(way, 5), 92); ref = V((0, 1.36, .86))
    for _ in range(4):                                    # the chords cut the corner: move every section to the middle of the tube there
        new = []
        for i, c in enumerate(way):
            t = (way[min(i + 2, len(way) - 1)] - way[max(i - 2, 0)]).normalized(); e = ref - c; e = (e - t * e.dot(t)).normalized(); f_ = t.cross(e)
            q = [p - c for p in P if abs((p - c).dot(t)) < .009 and (p - c).length < .085]
            new.append(c + sum((u * (min(p.dot(u) for p in q) + max(p.dot(u) for p in q)) / 2 for u in (e, f_)), V((0, 0, 0))) if len(q) > 7 else c)
        new = [(new[max(i - 1, 0)] + new[i] * 2 + new[min(i + 1, len(new) - 1)]) / 4 for i in range(len(new))]; new[-1].x = 0; way = resample(new, 92)
    ref = V((0, 1.36, .86)); rows = []
    for i, c in enumerate(way):
        t = (way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]).normalized()
        if i == len(way) - 1: t = V((-1, 0, 0))
        e = ref - c; e = (e - t * e.dot(t)).normalized(); f_ = t.cross(e); hit = {}
        for k in range(-75, 76):
            a = k * 2 * pi / 180; d = e * cos(a) + f_ * sin(a); h = T.ray_cast(c + d * .11, -d, .11)
            hit[k] = (h[0], h[1] if h[1].dot(d) > 0 else -h[1]) if h[0] else None
        lim = []
        for s_ in (-1, 1):                                # to both sides as far as the glass's rubber or the weatherstrip leaves room
            k = 0
            while abs(k + s_) < 75 and hit[k + s_] and free_(hit[k + s_][0]) and abs(k + s_) < 62: k += s_
            lim.append(k)
        rows.append((c, hit, lim))
    L = [[sum(rows[min(max(j, 0), len(rows) - 1)][2][q] for j in range(i - 1, i + 2)) / 3 for q in (0, 1)] for i in range(len(rows))]; L = [(max(a, rows[i][2][0]), min(b, rows[i][2][1])) for i, (a, b) in enumerate(L)]; grid = []
    for (c, hit, _), (k0, k1) in zip(rows, L):
        r = []
        for j in range(31):
            k = k0 + (k1 - k0) * j / 30; a, b = int(math.floor(k)), int(math.ceil(k)); ha, hb = hit.get(a) or hit.get(b), hit.get(b) or hit.get(a)
            if not ha: break
            w = k - a; p, n = ha[0].lerp(hb[0], w), ha[1].lerp(hb[1], w).normalized(); r.append(p + n * .0013)
        grid.append(r)
    cs = [c for (c, _, _), r in zip(rows, grid) if len(r) == 31]; grid = [r for r in grid if len(r) == 31]
    def fold(i): t = cs[i + 1] - cs[i]; return min((q - p).dot(t) for p, q in zip(grid[i], grid[i + 1])) < .25 * t.length_squared
    bad = [i for i in range(len(grid) - 1) if fold(i)]
    print('lining of the windscreen frame: folds at', bad); ft = [i for i in bad if i < 15]
    if ft: n_ = ft[-1] + 1; cs, grid = cs[n_:], grid[n_:]; bad = [i - n_ for i in bad if i >= 15]      # at the foot they are left out, behind the dash
    if bad:                                                  # in the corner the sections would fold over each other on the inside of the bend: stretch the skin from before to behind it and lay it on the tube again
        a_, b_ = max(0, bad[0] - 2), min(len(grid) - 1, bad[-1] + 3); g0, g1 = grid[a_], grid[b_]; G1 = grid[min(b_ + 3, len(grid) - 1)]
        for i in range(a_ + 1, b_):
            w = (i - a_) / (b_ - a_); r = []
            for k_, (p, q) in enumerate(zip(g0, g1)):      # round the bend, not straight across it
                L_ = (q - p).length; u0 = (p - grid[max(a_ - 3, 0)][k_]).normalized() * L_; u1 = (G1[k_] - q).normalized() * L_; m = p * (2 * w ** 3 - 3 * w * w + 1) + u0 * (w ** 3 - 2 * w * w + w) + q * (3 * w * w - 2 * w ** 3) + u1 * (w ** 3 - w * w); h, n, _, _ = T.find_nearest(m); cn = min(cs, key=lambda c: (c - h).length); n = n if n.dot(h - cn) > 0 else -n; r.append(h + n * .0013)
            r_all = r; ok = [free_(p) for p in r]; j0 = j1 = 15
            while j0 > 0 and ok[j0 - 1]: j0 -= 1
            while j1 < 30 and ok[j1 + 1]: j1 += 1
            r = r[j0:j1 + 1]
            if len(r) < 3: print('windscreen cover: no room at row', i, tuple(round(c, 4) for c in r[0])); r = r_all[14:17]
            if GS.find_nearest(r[0])[3] > GS.find_nearest(r[-1])[3]: r = r[::-1]; back = True
            else: back = False
            for _ in range(60):                              # backwards round the tube as far as the weatherstrip leaves room
                s_ = (r[-1] - r[-2]).normalized(); h, n, _, _ = T.find_nearest(r[-1] + s_ * .0015); cn = min(cs, key=lambda c: (c - h).length); n = n if n.dot(h - cn) > 0 else -n
                if not free_(h) or n.dot((ref - cn).normalized()) < 0 or (h + n * .0013 - r[-1]).length < .0005: break
                r.append(h + n * .0013)
            grid[i] = resample(r[::-1] if back else r, 31)
        print('lining of the windscreen frame: corner laid anew from section', a_, 'to', b_, 'still folded', sum(fold(i) for i in range(len(grid) - 1)))
    cut_ = min(range(len(grid)), key=lambda i: abs(sum(p.x for p in grid[i]) / 31 - .505))
    def off(p):                                              # distance in front of the frame's sheet, negative behind it
        h, n, _, d = T.find_nearest(p); cn = min((c for c, _, _ in rows), key=lambda c: (c - p).length); n = n if n.dot(h - cn) > 0 else -n; return (p - h).dot(n), n
    for _ in range(6):                                       # between its points the flat facet must stay clear of the round tube, too
        mv = {}
        for a in range(len(grid) - 1):
            for k in range(30):
                q = [(a, k), (a, k + 1), (a + 1, k + 1), (a + 1, k)]; P4 = [grid[x][y] for x, y in q]
                for m in (sum(P4, V((0, 0, 0))) / 4, (P4[0] + P4[1]) / 2, (P4[0] + P4[3]) / 2, (P4[0] + P4[2]) / 2, (P4[1] + P4[3]) / 2, (P4[1] + P4[2]) / 2, (P4[2] + P4[3]) / 2, P4[0]):
                    d, n = off(m)
                    if d < .0008:
                        for c in q:
                            if (.0010 - d) > mv.get(c, (0,))[0]: mv[c] = (.0010 - d, n)
        if not mv: break
        for (x, y), (d, n) in mv.items(): grid[x][y] = grid[x][y] + n * min(d, .003)
    print('lining of the windscreen frame: points still too near', len(mv))
    fr_ = 0 if GS.find_nearest(grid[20][0])[3] < GS.find_nearest(grid[20][30])[3] else 30; lips = []; tiny = []
    for i, r in enumerate(grid):                             # a lip over the groove between the sheet's flange and the rubber of the glass
        p = r[fr_]; s_ = (p - r[1 if fr_ == 0 else 29]).normalized(); h, n, _, _ = T.find_nearest(p); cn = min(cs, key=lambda c: (c - h).length); n = n if n.dot(h - cn) > 0 else -n; n = (n - s_ * n.dot(s_)).normalized(); best = None
        for a in range(0, 100, 4):
            d = s_ * cos(a * pi / 180) + n * sin(a * pi / 180); g = GS.ray_cast(p, d, .018); b = T.ray_cast(p, d, .018)
            if g[0] and (not b[0] or b[3] > g[3] + .001) and not CW.ray_cast(p, d, g[3] + .004)[0]: best = (d, g[3]) if best is None else best; hi_ = a
            elif best: break
        if best: m_ = (best[0].angle(s_) + hi_ * pi / 180) / 2; d = s_ * cos(m_) + n * sin(m_); g = GS.ray_cast(p, d, .018); best = d * max((g[3] or best[1]) - (.0010 if p.z > .90 else .0048), .0004)
        lips.append(best); tiny.append(s_ * .0004)
    ok_ = [i for i, l in enumerate(lips) if l]; print('lip to the rubber at', len(ok_), 'of', len(lips), 'sections')
    if ok_:
        lips = [l or t_ for l, t_ in zip(lips, tiny)]      # no lip where there is no rubber beside it
        for r, l in zip(grid, lips): e_ = [r[fr_] + l * .5, r[fr_] + l]; r[:] = e_[::-1] + r if fr_ == 0 else r + e_
    NC = len(grid[0])
    def plate_holes(o):                                       # openings for the latch plates of the top: the plate's own shape with 1.2 mm of room
        q = (mesh_of('glass', ('gl_top_striker_l',)) or [[]])[0]; r_ = []
        if len(q) < 8: print('no latch plates found'); return r_
        lo, hi = ([f(p[i] for p in q) for i in range(3)] for f in (min, max)); m = [(a + b) / 2 for a, b in zip(lo, hi)]; k = [1 + .0024 / (b - a) for a, b in zip(lo, hi)]
        for s_ in (1, -1):
            bm = bmesh.new()
            for p in q: v = [m[i] + (p[i] - m[i]) * k[i] for i in range(3)]; bm.verts.new((s_ * v[0], v[1], v[2])); bm.verts.new((s_ * v[0], v[1], v[2] + .004))
            bmesh.ops.convex_hull(bm, input=list(bm.verts)); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('lp'); bm.to_mesh(me); bm.free(); c = bpy.data.objects.new('lp', me); bpy.context.scene.collection.objects.link(c); c.data.materials.append(o.data.materials[0]); fix_normals(c); r_.append(c)
        return r_
    def foot_cut(o):                                          # the mirror's foot stands through the lining: cut along plate and stem, each by itself, half a millimetre of room
        ft = mesh_of('glass', ('gl_inside_mirror_foot',)); P_ = ft[0] if ft else []
        if len(P_) < 8: print('no mirror foot found'); return
        key = lambda p: tuple(round(a, 5) for a in p); up = {}
        def root(a):
            while up.setdefault(a, a) != a: a = up[a]
            return a
        for t in ft[2]:
            for a, b in zip(t, t[1:]): up[root(key(P_[a]))] = root(key(P_[b]))
        isl = {}
        for p in P_: isl.setdefault(root(key(p)), []).append(p)
        for q in isl.values():
            q = [p for p in q if p.z > 1.140]
            if len(q) < 4 or max(p.z for p in q) < 1.158: continue
            m = V([(min(p[i] for p in q) + max(p[i] for p in q)) / 2 for i in range(3)]); bm = bmesh.new()
            for p in q: d = p - m; bm.verts.new(p + V([.0005 * (1 if a > 1e-5 else -1 if a < -1e-5 else 0) for a in d]))
            bmesh.ops.convex_hull(bm, input=list(bm.verts)); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('fc'); bm.to_mesh(me); bm.free(); c = bpy.data.objects.new('fc', me); bpy.context.scene.collection.objects.link(c); c.data.materials.append(o.data.materials[0]); fix_normals(c); cut(o, [c]); print('mirror foot', [round(a, 4) for a in m], len(q))
    def skin(name, g, closed_mirror=False):
        if closed_mirror: g = g + [[V((-p.x, p.y, p.z)) for p in r] for r in g[-2::-1]]
        o = grid_mesh(name, g, False, False, 'vinyl_dash'); fix_normals(o); q = o.data.polygons[len(o.data.polygons) // 2]; c_ = ref
        if q.normal.dot(c_ - q.center) < 0: o.data.flip_normals()
        v_ = o.vertex_groups.new(name='t'); v_.add([k for k in range(len(o.data.vertices)) if k % NC not in (0, NC - 1)], 1.0, 'REPLACE'); mod(o, 'SOLIDIFY', thickness=.0022, offset=1, vertex_group='t', thickness_vertex_group=.3); apply(o); return o      # the long edges run out thin under the rubber
    print('lining of the windscreen frame:', len(grid), 'sections, cut at', cut_, 'pillar z', round(grid[0][15].z, 3), 'to', round(grid[cut_ - 1][15].z, 3))
    hd = skin('hd', grid[cut_:], True); holes = plate_holes(hd); cut(hd, holes); foot_cut(hd); part('tr_header_trim', hd, smooth=45)
    dz_ = lambda z: .0035 * ss(.800, .828, z); ft_ = [[V((x - (dz_(z) if x > .640 else 0), y, z)) for x, y in ((.6090, .7190), (.6165, .7245), (.6250, .7315), (.6340, .7395), (.6405, .7465), (.6435, .7525), (.6445, .7580))] for z in (.7780, .7900, .8030, .8160, .8280)]      # foot: closes the way between the end of the dash, the cowl's edge and the frame, down to the door's welt
    fb_ = [[V((x, y, z)) for x, y in q] for z, q in ((.7450, ((.6528, .7560), (.6530, .7590), (.6560, .7622), (.6630, .7645), (.6720, .7655))), (.7640, ((.6548, .7545), (.6556, .7590), (.6575, .7622), (.6630, .7645), (.6720, .7655))), (.7780, ((.6440, .7520), (.6455, .7580), (.6520, .7625), (.6620, .7645), (.6720, .7655))), (.7900, ((.6440, .7520), (.6455, .7580), (.6515, .7645), (.6620, .7705), (.6730, .7740))), (.8030, ((.6435, .7520), (.6440, .7600), (.6480, .7720), (.6570, .7835), (.6690, .7900))), (.8130, ((.6446, .7520), (.6452, .7640), (.6488, .7795), (.6560, .7900), (.6650, .7945))))]; foot_ = []
    for g_ in (ft_, fb_):
        o_ = grid_mesh('pf', g_, False, False, 'vinyl_dash'); q_ = o_.data.polygons[len(o_.data.polygons) // 2]
        if q_.normal.y < 0: o_.data.flip_normals()
        mod(o_, 'SOLIDIFY', thickness=.0014, offset=0); apply(o_); foot_.append(o_)
    DG = metal('gl_quarter_frame_l', 'gl_quarter_seal_l', 'gl_seal_apost_l'); tk_ = []      # the edge at the door tucks in between frame and weatherstrip, so that no line of paint stays
    for i in range(cut_ if DG else 0):
        q = grid[i]; a_, b_ = (q[30], q[29]) if fr_ == 0 else (q[0], q[1]); r_ = [a_ + (b_ - a_).normalized() * .0012, a_]
        for _ in range(9):
            s_ = (r_[-1] - r_[-2]).normalized(); h, n, _, _ = T.find_nearest(r_[-1] + s_ * .0012); cn = min(cs, key=lambda c: (c - h).length); n = n if n.dot(h - cn) > 0 else -n; w_ = h + n * .0010
            if DG.find_nearest(w_)[3] < .0014 or (w_ - r_[-1]).length < .0004: break
            r_.append(w_)
        tk_.append(resample(r_, 7))
    print('edge at the door runs on by', [round(1000 * sum((b - a).length for a, b in zip(r_, r_[1:])), 1) for r_ in tk_[::6]], 'mm')
    if len(tk_) > 3:
        o_ = grid_mesh('pt', tk_, False, False, 'vinyl_dash'); q_ = o_.data.polygons[len(o_.data.polygons) // 2]; h_, n_, _, _ = T.find_nearest(q_.center); cn = min(cs, key=lambda c: (c - h_).length)
        if q_.normal.dot(h_ - cn) < 0: o_.data.flip_normals()
        mod(o_, 'SOLIDIFY', thickness=.0009, offset=0); apply(o_); foot_.append(o_)
    pl = skin('pl', grid[:cut_] + [[p.lerp(q, 1 - .0005 / max((q - p).length, .002)) for p, q in zip(grid[cut_ - 1], grid[cut_])]]); cut(pl, [box((.660, .690, .7765), (.080, .0890, .0340), 'vinyl_dash', 0)]); part('tr_pillar_trim_l', pl, *foot_, smooth=45); both(['tr_pillar_trim'])      # its foot leaves room for the edge of the cowl box
if 'belt' in DO: ws_trim()
if PARTS.get('tr_boot_side_l'): cut(PARTS['tr_boot_side_l'], box((-.100, 2.470, .7995), (.0660, .060, .0370), FELT, 0))      # round the boot lamp
if PARTS.get('tr_boot_end_trim'): cut(PARTS['tr_boot_end_trim'], cyl((.0605, 2.890, .7470), (.0605, 2.925, .7470), .0095, FELT, 20))      # switch of the boot lamp
for i in ('tr_boot_mat_board', 'tr_windblocker_mount_l', 'tr_windblocker_mount_r'):
    if PARTS.get(i):
        q_ = fix_normals(PARTS[i]).data; vol = sum(q_.vertices[t.vertices[0]].co.dot(q_.vertices[t.vertices[1]].co.cross(q_.vertices[t.vertices[2]].co)) for t in (q_.calc_loop_triangles() or q_.loop_triangles))
        if vol < 0: q_.flip_normals()
