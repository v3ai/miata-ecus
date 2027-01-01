"""Brakes of the US cars before 1995, run inside brakes.py with its helpers. 1990-93: first alloy wheel (14 x 5 1/2, seven broad petals), smaller discs. 1991-94 with ABS: the first hydraulic unit with three valves."""
if YEAR < 1994:
    # ------------------------------------------------- first alloy wheel, traced from straight and slanting photos of 1990, 1991 and 1993 cars (scale: rim edge 390.6 mm)
    def rim():
        out = [(80.25, 195.3), (77.15, 194.6), (74.65, 192), (71.65, 187), (70.05, 182), (69.25, 179), (67.15, 177.8), (53.65, 176.7), (51.15, 177.4), (48.65, 176.4), (42.65, 174.5), (37.15, 170), (32.15, 160.5), (28.65, 157.6), (6, 157), (0, 159), (-14, 168), (-46.7, 172.5), (-49.7, 176.6), (-51.7, 177.3), (-54.2, 176.7), (-67.15, 177.8), (-69.25, 179), (-70.05, 182), (-71.65, 187), (-74.65, 192), (-77.65, 194.8), (-80.65, 195.3)]
        inn = [(-81.95, 194), (-81.65, 192.4), (-78.65, 190.5), (-75.25, 185), (-73.65, 179), (-70.65, 174), (-65.65, 172), (-46, 168), (-14, 163), (0, 154), (6, 152), (39, 152), (44.2, 150.6), (46, 148.6), (46.2, 137.4), (47.2, 136.2), (50.6, 136.2), (51.8, 137.2), (52.2, 150.6), (52.9, 152.8), (57.6, 161.4), (60.4, 164.6), (61.6, 165.2), (62.0, 166.0), (65.5, 169.4), (69.6, 173.4), (73.4, 178.2), (76.4, 183.4), (77.85, 185.9), (78.25, 187), (79.25, 187.6), (81.05, 188.6), (82.35, 190.4), (82.55, 192.6), (81.85, 194.5)]
        return lathe([(a * mm, r * mm) for a, r in out + inn], axis=(1, 0, 0), seg=63, material=WMAT, closed=True)
    W0R, W1R = 95.0, 106.0
    def halfw(r):                   # petals with nearly parallel sides, 55 mm broad, drawn in at the outer end; the windows end at the hub with rounded corners
        if r <= W0R: return HA * r
        w = interp([(100, 27.0), (120, 27.3), (134, 27.8), (142, 27.4), (149, 25.6), (154, 22.4), (158, 18.8), (162, 14.6), (168, 11)], r)
        return w + (HA * W0R - 27.0) * (1 - max(0, 1 - ((W1R - r) / (W1R - W0R)) ** 2.4) ** (1 / 2.4)) if r < W1R else w
    EDGE = [(r * sin(halfw(r) / r), r * cos(halfw(r) / r)) for r in [W0R + (W1R - W0R) * (1 - cos(k * pi / 36)) for k in range(19)] + list(range(108, 169, 2))]
    FHUB = [(27.05, 47.4), (27.05, 61.6), (27.9, 62.6), (31.8, 62.6), (32.8, 61.8), (33.3, 57.6), (34.6, 56.5), (42, 56.3), (50, 56.3), (57, 56.4), (58.6, 57.0), (62.2, 59.6), (64.2, 62.4), (64.5, 72.4), (65.2, 73.4), (68.8, 73.5), (69.2, 74.0), (69.4, 77.2), (70.1, 78.0), (71.0, 78.0), (71.6, 77.7)]
    BHUB = [(27.05, 47.1), (28.2, 46.2), (33, 46.2), (34, OFF), (73, OFF), (77, 46.4), (82, 48)]
    ROWS = [74.5, 80, 88, W0R] + [W0R + (W1R - W0R) * q for q in (.006, .03, .08, .16, .27, .4, .56, .76, 1)] + [113, 120, 127, 134, 140, 145, 149.5, 153, 156, 158.5, 161, 163, 165.5]
    fw = lambda r: interp([(69, 5.8), (100, 6.6), (130, 8.4), (161, 10.6)], r)          # half width of the flat strip along a petal
    def front(r, s):
        """Petal: flat strip along its back, round flanks; between the petals the hub falls away like a cone."""
        s = abs(s); crest = interp([(70, 78), (84, 77.9), (96, 77.2), (108, 75.6), (120, 73.0), (132, 69.4), (142, 65.4), (150, 61.4), (157, 57.2), (163, 53), (166, 51)], r); w = fw(r); q = max(0, s - w); t = q / 21.0
        rib = crest - min(1, q / .5) * lerp(1.1, .5, sstep(110, 160, r)) - 15.0 * (.45 * t + .55 * t * t); cone = interp([(70, 78), (71.6, 77.7), (75, 75.6), (80, 71.0), (86, 65.0), (92, 59.2), (100, 54)], r); k = 1.6; h = max(0, k - abs(rib - cone)) / k
        x = max(rib, cone) + h * h * k * .25 if q > .8 else max(rib, cone); d = edge_dist(r, s) if r > 82 else 99; R = 3.4; return x - (R - math.sqrt(max(0, R * R - (R - d) ** 2)) if d < R else 0)
    def back(r, s):
        x = interp([(82, 47.2), (90, 48.2), (100, 48.6), (138, 48.6), (150, 48), (170, 47)], r); d = edge_dist(r, abs(s)) if r > 84 else 9
        if 100 < r: x += 9 * sstep(102, 114, r) * (1 - sstep(136, 146, r)) * sstep(5, 9, d)
        return x + (1.4 - math.sqrt(max(0, 1.96 - (1.4 - d) ** 2)) if d < 1.4 else 0)
    def spcols(r): e = halfw(r); q = min(3.6, e * .3); w = min(fw(r), (e - q) * .5); a = e - q; return [0, w, w + .5, lerp(w, a, .32), lerp(w, a, .66), a, e - q * .58, e - q * .28, e - q * .08, e]
    VALVE_AT = AX0 - TAU * 2.5 / 7  # seen on the wheel without cap: one window on from the one opposite the spoke between two nuts
    def wheel():
        o = spokes(); rad = lambda a, r: V((0, r * sin(a), r * cos(a)))
        cut(o, [lathe([(40 * mm, 0), (40 * mm, 6.6 * mm), (48 * mm, 6.6 * mm), (54.6 * mm, 11 * mm), (54.8 * mm, 13.2 * mm), (55.6 * mm, 13.8 * mm), (75 * mm, 13.8 * mm), (75 * mm, 0)], (0, y * mm, z * mm), (1, 0, 0), 36, WMAT) for y, z in LUG])
        r_ = rim(); a = VALVE_AT; cut(r_, [cyl(V((40 * mm, 0, 0)) + rad(a, 144.5 * mm), V((60 * mm, 0, 0)) + rad(a, 144.5 * mm), 5.7 * mm, WMAT, 24)])
        union(o, [r_]); d = math.radians; return [o] + [text_ring(s, 44.5, 5.0, AX0 + d(q), lambda r: 56.3, 1.0, material=WMAT) for s, q in (('14 x 5 1/2JJ', 135), ('45', -45))]
    def wheelcap():
        """Flat cap over the nuts, pressed into the step of the hub: raised maker's name to 1992, round sign in 1993."""
        c = [lathe([(a * mm, r * mm) for a, r in [(78.7, 0), (78.5, 30), (77.6, 60), (75.6, 66.6), (74.2, 67.0), (74.0, 68.2), (74.3, 68.9), (77.2, 68.9), (78.2, 68.3), (79.5, 60), (80.4, 45), (80.9, 30), (81.2, 12), (81.3, 0)]], axis=(1, 0, 0), seg=72, material=WMAT)]
        c += [xf(box((69.2 * mm, 0, 65.0 * mm), (11 * mm, 9 * mm, 1.6 * mm), WMAT, .0004, 1), Matrix.Rotation(TAU * (k + .5) / 6, 4, 'X')) for k in range(6)]          # snap tongues
        if YEAR < 1993: c.append(text('mazda', (80.9 * mm, 0, 0), .0200, (0, 1, 0), (0, 0, 1), .0006, 'black_plastic'))
        else: c.append(capsign(80.75, 1.12))
        return c
if YEAR < 1995:
    MATS.update(zinc_olive=('a59d7c', .55, .5, {}), plug_grey=('a7a59c', 0, .55, {}))          # dull pale coating and light grey plug on the photo of a 1994 car
    AX, AY, AZ = -.446, .204, .702
    def abs_unit():
        """First hydraulic unit: stepped block with three pipe unions on top, three valve bodies under it, pump block with the motor behind, relays in a box over the motor. After photos of a 1993 and a 1994 engine bay and the 1994 manual; sizes estimated from the fuse box beside it."""
        Y0 = 'zinc_olive'; U3 = [AX - .055, AX - .008, AX + .053]; yb = AY + .003; zl = AZ - .092; AL = AX + .012          # the lower block is shorter and sits further inboard, clear of the wing
        rail = loft([[V((x, y, z)) for y, z in ((AY - .022, AZ - .020), (AY + .024, AZ - .020), (AY + .024, AZ + .0195), (AY + .0235, AZ + .020), (AY - .0095, AZ + .020), (AY - .010, AZ + .0195), (AY - .010, AZ + .001), (AY - .0215, AZ + .001), (AY - .022, AZ + .0005))] for x in (AX - .070, AX - .0695, AX + .0695, AX + .070)], 'zinc_olive')
        cut(rail, [cyl((x, AY + .003, AZ - .012), (x, AY + .003, AZ + .024), .0051, Y0, 16) for x in U3] + [cyl((AL + k * .040, yb, AZ - .024), (AL + k * .040, yb, AZ - .008), .0068, Y0, 18) for k in (-1, 0, 1)])
        low = box((AL, yb, zl), (.116, .050, .038), 'zinc_olive', .0015, 2); inl = [V((AL - .044, yb - .025, zl)), V((AL + .044, yb - .025, zl))]
        union(low, [cyl(p + V((0, .004, 0)), p + V((0, -.006, 0)), .0085, Y0, 20, bevel=.0006) for p in inl]); cut(low, [cyl(p + V((0, .016, 0)), p + V((0, -.008, 0)), .0051, Y0, 16) for p in inl] + [cyl((AL, yb + .008, zl), (AL, yb + .030, zl), .0310 / 2, Y0, 24)] + [cyl((AL + k * .040, yb, zl + .010), (AL + k * .040, yb, zl + .024), .0068, Y0, 18) for k in (-1, 0, 1)] + [cyl((AL - .050, yb + .014, zl), (AL + .050, yb + .014, zl), .0050, Y0, 18)])
        inl = [p + V((0, -.006, 0)) for p in inl]
        xl, xu, z1, z2 = AL - .0580, AX - .0702, AZ - .024, zl + .024
        ends = [plate([(-.020, -.058), (.020, -.058), (.020, .052), (-.020, .052)], .0025, (AX + .0714, yb + .002, AZ - .054), (0, 1, 0), (0, 0, 1), (), Y0, .0004), loft([[V((x, y, z)) for x, z in ((xl, zl - .012), (xl, z2), (xu, z1), (xu, AZ - .002), (xu - .0025, AZ - .002), (xu - .0025, z1 - .0008), (xl - .0025, z2 - .0008), (xl - .0025, zl - .012))] for y in (yb - .018, yb + .022)], Y0),
            *[bolt(p, d, .006, .010, Y0) for p, d in (((AX + .0727, yb, AZ - .012), X1), ((AX + .0727, yb, zl), X1), ((xu - .0025, yb, AZ - .012), (-1, 0, 0)), ((xl - .0025, yb, zl), (-1, 0, 0)))]]          # side plates hold the two blocks together, the outer one is cranked
        part('br_abs_body', rail, low, *ends, text('ABS', (AX + .010, AY - .0102, AZ + .010), .009, X1, (0, 0, 1), .0002, 'mark_red'))
        for k in range(3):
            x = AL + (k - 1) * .040; pid = f'br_abs_valve_{k + 1}'; z0, z1 = zl + .0195, AZ - .0205
            if k == 0: part(pid, lathe([(z0, .0075), (z0, .0175), (z0 + .002, .0182), (z1 - .002, .0182), (z1, .0175), (z1, .0075), (z1 - .003, .0075), (z1 - .003, .0165), (z0 + .003, .0165), (z0 + .003, .0075)], (x, yb, 0), (0, 0, 1), 32, Y0, closed=True), ring((x, yb, (z0 + z1) / 2), (0, 0, 1), .0160, .0080, z1 - z0 - .010, 'copper', 32, .0008), lathe([(z0 - .009, 0), (z0 - .009, .0062), (z1 - .016, .0062), (z1 - .013, .0030), (z1 - .013, 0)], (x, yb, 0), (0, 0, 1), 18, 'steel'), lathe([(z1 - .0125, .0016), (z1 - .0125, .0062), (z1 + .009, .0062), (z1 + .009, .0016)], (x, yb, 0), (0, 0, 1), 18, 'steel_dark', closed=True))
            else: same(pid, 'br_abs_valve_1', T((k * .040, 0, 0)))
        my = yb + .0262; mz = zl; mx = AL
        part('br_abs_motor', ly([(my, .0290), (my, .0350), (my + .004, .0350), (my + .005, .0330), (my + .076, .0330), (my + .081, .0300), (my + .0825, .0120), (my + .088, .0110), (my + .088, 0), (my + .0845, 0), (my + .0845, .0085), (my + .0795, .0095), (my + .0780, .0285), (my + .0750, .0310), (my + .005, .0310)], mx, mz, 'black_paint', 48, True), *[bolt((mx + g * .027, my + .0818, mz + h * .012), (0, 1, 0), .005, 0, Y0) for g, h in ((1, 1), (-1, -1))])
        part('br_abs_magnets', *[loft([[V((mx + q * cos(a), y, mz + q * sin(a))) for q, y in ((.0265, my + .012), (.0309, my + .012), (.0309, my + .062), (.0265, my + .062))] for a in [g * pi / 2 + lerp(-1.1, 1.1, k / 10) for k in range(11)]], 'steel_dark') for g in (1, -1)])
        sl = [V((mx + q * cos(t), 0, mz + q * sin(t))) for i in range(12) for q, t in ((.0255, TAU * (i - .33) / 12), (.0255, TAU * (i + .33) / 12), (.0160, TAU * (i + .42) / 12), (.0160, TAU * (i + .58) / 12))]
        part('br_abs_armature', loft([[p + V((0, y, 0)) for p in sl] for y in (my + .016, my + .058)], 'steel_dark'), cyl((mx, my - .018, mz), (mx, my + .084, mz), .0040, 'steel', 16), cyl((mx, my - .014, mz), (mx, my - .006, mz), .0080, 'steel', 24), cyl((mx, my + .062, mz), (mx, my + .070, mz), .0105, 'copper', 24))
        part('br_abs_pumppistons', *[m for g in (1, -1) for m in (lathe([(g * .0084, 0), (g * .0084, .0036), (g * .034, .0036), (g * .0345, .0048), (g * .038, .0048), (g * .038, 0)], (mx, yb + .014, mz), X1, 16, 'steel_polished'), spring((mx + g * .0385, yb + .014, mz), (mx + g * .0495, yb + .014, mz), .0036, .0007, 4, seg=6))])
        # relays over the motor: open box, relay for the motor (large, to the middle of the car) and for the valves, common cover in two steps
        bx, by = AX + .006, yb + .066; z0, z1 = mz + .0352, AZ + .004
        base = box((bx, by, (z0 + z1) / 2), (.104, .062, z1 - z0), 'black_plastic', .002, 2); cut(base, [box((bx, by, (z0 + z1) / 2 + .008), (.0995, .0575, z1 - z0), 'black_plastic', .0015, 1)])
        part('br_abs_relaybase', base, box((bx, by, z0 + .024), (.099, .057, .004), 'black_plastic', .0004, 1), *[bolt((bx + g * .044, yb + .0342, z1 - .010), (0, -1, 0), .005, .0) for g in (1, -1)])
        part('br_abs_relay_motor', box((bx + .024, by, z0 + .054), (.040, .046, .055), 'black_plastic', .002, 2), text('MOTOR', (bx + .024, by - .0232, z0 + .060), .007, X1, (0, 0, 1), .0002, 'label_white'), *[box((bx + .024 + a, by + b, z0 + .0225), (.0065 if b else .0008, .0008 if b else .0065, .009), 'brass', 0, 1) for a, b in ((0, .014), (0, -.014), (.012, 0), (-.012, 0))])
        part('br_abs_relay_valve', box((bx - .028, by + .006, z0 + .0405), (.026, .030, .028), 'black_plastic', .0015, 2), text('VALVE', (bx - .028, by - .0092, z0 + .044), .006, X1, (0, 0, 1), .0002, 'label_white'), *[box((bx - .028 + a, by + .006 + b, z0 + .0225), (.005 if b or not a else .0008, .0008 if b or not a else .005, .009), 'brass', 0, 1) for a, b in ((0, .010), (0, -.010), (.009, 0), (-.009, 0), (0, 0))])
        zc = AZ + .044; g_ = .0024
        def step(e, zt0, zt1, zb): return loft([[V((x, y, z)) for x, z in ((bx - .0535 + e, zb), (bx + .0535 - e, zb), (bx + .0535 - e, zt1 - .003), (bx + .0505 - e, zt1), (bx - .001 + e, zt1), (bx - .004 + e, zt1 - .003), (bx - .004 + e, zt0), (bx - .0505 + e, zt0), (bx - .0535 + e, zt0 - .003))] for y in (by - .0325 + e, by + .0325 - e)], 'black_plastic')
        cov = step(0, zc - .016, zc, AZ - .003); cut(cov, [step(g_, zc - .016 - g_, zc - g_, AZ - .006)])
        part('br_abs_relaycover', cov, *[box((bx + g * .0546, by, AZ + .002), (.0022, .012, .016), 'black_plastic', .0005, 1) for g in (1, -1)])
        # holder: angled plate on three rubber mounts, legs to the plate over the side member as on the later unit
        zp = zl - .0290; ob = [plate(round_poly([(-.054, -.034), (.060, -.034), (.060, .078), (.0375, .078), (.0375, .0215), (-.0375, .0215), (-.0375, .078), (-.054, .078)], .004, 3), .0025, (AL, yb, zp), X1, (0, 1, 0), (), 'black_paint', .0004)]
        for x, y in ((-.042, -.004), (.044, -.004)): ob += [cyl((AL + x, yb + y, zp + .0013), (AL + x, yb + y, zp + .0098), .0100, 'rubber', 20, bevel=.0012), bolt((AL + x, yb + y, zp - .0013), (0, 0, -1), .006, .014)]
        ob += [plate(round_poly([(-.024, -.004), (.024, -.004), (.024, .030), (-.024, .030)], .006, 4), .0025, (AX - .004, yb - .0355, zp + .0010), X1, (0, 0, 1), (), 'black_paint', .0004), cyl((AX - .004, yb - .0368, zp + .017), (AX - .004, yb - .0460, zp + .017), .0110, 'rubber', 22, bevel=.0012), ring((AX - .004, yb - .0468, zp + .017), (0, 1, 0), .0115, .0045, .0014, Y0, 22, .0002), bolt((AX - .004, yb - .0475, zp + .017), (0, -1, 0), .008, .006, Y0)]
        for x, y in ((.062, .190), (.062, .262), (-.036, .262)):
            h0 = .5232; o_ = [box((AX + x, y, (h0 + zp) / 2), (.026, .0025, zp - h0), 'black_paint', .0004, 1), box((AX + x, y + .012, h0), (.026, .026, .0025), 'black_paint', .0004, 1), bolt((AX + x, y + .014, h0 + .0013), (0, 0, 1), .008, .010)]; ob += o_
        part('br_abs_bracket', *ob)
        part('br_abs_unions', *[m for q in U3 for m in banjo((q, AY + .003, AZ + .020), (0, 0, 1), (0, -1, 0))])
        # wiring tail with the unit's half of the grey plug: ten wires in fifteen places
        c = V((AX - .024, .1625, .690)); tail = box(c, (.036, .021, .026), 'plug_grey', .002, 2); cut(tail, [box(c - V((0, .004, 0)), (.0325, .021, .0225), 'plug_grey', .0012, 1)])
        w = smooth_path([c + V((0, .0100, -.004)), c + V((.002, .0150, -.014)), c + V((.004, .0165, -.030)), V((AL - .020, yb - .0205, AZ - .049)), V((AL - .020, yb - .010, AZ - .054))], 6); part('br_abs_plug', tail, box(c + V((0, .0060, 0)), (.030, .010, .021), 'plug_grey', .0008, 1), tube(w, .0060, 'black_plastic', 14), *[box(c + V(((i - 2) * .0062, -.004, (j - 1) * .0066)), (.0016, .012, .0008), 'brass', 0, 1) for i, j in ((0, 2), (1, 2), (3, 2), (4, 2), (0, 1), (2, 1), (4, 1), (0, 0), (2, 0), (4, 0))])
        abs_ecu(); d = V((0, -1, 0))
        return [V((q, AY + .003, AZ + .0262)) + d * .0205 for q in U3], inl
    def pipes_old(p, q, ab, yl, za, zb, zc):
        """Pipe runs to 1994. With ABS both circuits go to the unit; without it the valve block feeds the right front wheel and the rear, and the cylinder's own front port the left front wheel (Mazda 1990 manual, P-15)."""
        down = [(-.262, .345, .580), (-.256, .343, .530), (-.254, .362, .495), (-.250, .376, .430)]          # in front of the three fuel pipes, then back to the sheet
        if ab:
            out, inn = ab; f = V((0, -.020, 0))
            part('br_pipe_abs_in1', *pipe([p, p + V((0, 0, .040)), (p.x, yl, za), (.306, yl, .694), (.236, yl, .694), (.212, yl, za), (-.302, yl, za), (-.338, .345, .738), (-.338, .200, .726), (-.338, .160, .690), (-.345, .140, .588), (-.440, .128, .582), (inn[0].x, .130, .594), (inn[0].x, .148, inn[0].z), inn[0]], nuts=(0, -1), bend=.012))
            part('br_pipe_abs_in2', *pipe([q, q + V((0, 0, .034)), (q.x, yl, zb), (.322, yl, zb), (.303, yl, .7065), (.243, yl, .7065), (.223, yl, zb), (-.320, yl, zb), (-.352, .345, .728), (-.352, .205, .714), (-.354, .178, .680), (-.374, .160, .650), (inn[1].x, .138, .628), (inn[1].x, .136, inn[1].z + .003), (inn[1].x, .146, inn[1].z), inn[1]], nuts=(0, -1), bend=.010))
            return dict(fl=[out[2], out[2] + f, (out[2].x + .002, .136, .690), (-.384, .102, .655), (-.350, .100, .630), (-.326, .140, .622), (-.324, .200, .700), (-.324, .335, .752), (-.322, yl, zc), (.612, yl, zc - .010), (.612, yl, .665), (.575, .245, .620), (.511, .138, .590)],
                        fr=[out[1], out[1] + f, (-.444, .122, .706), (-.450, .124, .645), (-.470, .130, .606), (-.488, .138, .598), (-.506, .134, .580)],
                        rear=[out[0], out[0] + f, (out[0].x, .132, .668), (-.478, .111, .636), (-.400, .108, .626), (-.332, .110, .602), (-.312, .128, .600), (-.3055, .162, .586), (-.3055, .265, .588), (-.298, .325, .596), (-.285, .347, .600)] + down)
        a = V((BX, .132 + YF - .380, BZ + .0185))          # each front pipe goes through the inner wing at one place
        return dict(fl=[a, a + V((0, 0, .034)), a + V((.018, .018, .050)), (.470, .190, .702), (.510, .206, .690), (.545, .214, .668), (.562, .206, .632), (.519, .146, .592)],
                    fr=[p, p + V((0, 0, .040)), (p.x, yl, za), (.306, yl, .694), (.236, yl, .694), (.212, yl, za), (-.322, yl, za), (-.362, .354, .716), (-.362, .354, .680), (-.362, .3695, .645), (-.362, .3695, .585), (-.392, .330, .566), (-.462, .200, .560), (-.486, .175, .568), (-.507, .138, .584)],
                    rear=[q, q + V((0, 0, .034)), (q.x, yl, zb), (.322, yl, zb), (.303, yl, .7065), (.243, yl, .7065), (.223, yl, zb), (-.280, yl, zb), (-.306, .353, .742), (-.306, .353, .690), (-.306, .362, .655), (-.300, .362, .625)] + down)
