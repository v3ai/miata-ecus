"""2001-05: changes of the head for the variable intake cam. No system of its own: head_nb.py runs the first half before the base code (as text changes) and the second half after its pieces are built."""
# --- intake cam: longer machined nose that carries the actuator, wheel for the cam sensor at the rear end
swap("J = [(17, 0), (15.5, 5.06), (-8, 5.06), (-8, 15.8), (-7, 16.95),", "J = [*([(22, 0), (20, 6.1), (-24, 6.1), (-24, 15), (-23.2, 15.8), (-12.6, 15.8), (-11.8, 16.95)] if k == 'in' else [(17, 0), (15.5, 5.06), (-8, 5.06), (-8, 15.8)]), (-7, 16.95),")
swap("(9.4, 12.96), (20.9, 12.96)", "(9.4, 12.96), *([(13.8, 12.96), (13.8, 12), (16.2, 12), (16.2, 12.96)] if k == 'in' else []), (20.9, 12.96)")          # groove that takes the oil from the cap
swap("end = 414.8 if k == 'ex' else 383.6", "end = 414.8 if k == 'ex' else 397.5")
swap("(end - .6, 13.8), (end, 13.2), (end, 0)]", "(390.4, 13.8), (390.6, 17), (end - .4, 17), (end, 16.6), (end, 0)]")
swap("o.append(cyl(P(x, -8, CZ + 11), P(x, -14.5, CZ + 11), .0025, 'steel', 14, bevel=.0004))", "o.append(cyl(P(x, -24 if k == 'in' else -8, CZ + 11), P(x, -30 if k == 'in' else -14.5, CZ + 11), .0025, 'steel', 14, bevel=.0004)); o[0] = sub(o[0], rod((x, -26, CZ - 9.4), (x, 16, CZ - 9.4), 1.6, 12), rod((x, 15, CZ - 9), (x, 15, CZ - 14), 1.6, 12)) if k == 'in' else o[0]; o += [prism([(x + r * math.cos(math.radians(a)), CZ + r * math.sin(math.radians(a))) for r, a in ((16, c - 11), (21, c - 9), (21.3, c), (21, c + 9), (16, c + 11))], 390.7, 397.3, 'steel_dark', .3) for c in (20, 110, 155, 290)] if k == 'in' else []")
swap("    for (k, x), phase in zip(", "    global PHASE; PHASE = ph[0]\n    for (k, x), phase in zip(")
# --- cover
swap("* (45 - g), (abs(math.sin(t)) ** .86) * (43 - g))", "* ((48 if s < 0 else 45) - g), (abs(math.sin(t)) ** .86) * ((50 if s < 0 else 46) - g))")
swap("[mk(-30, 1.07), mk(-35.4, 1.07), mk(-36.6, 1.035), mk(-38.2, 1.01), mk(-42 + g, .985), mk(-44.6 + g, .955), mk(-46 + g, .915), mk(-46.5 + g, .87)], 'cast_alu'))",
     "[mk(y_ + (g if y_ < -40 else 0), k_) for y_, k_ in (((-30, 1), (-74, 1), (-80, .97), (-84.5, .92), (-88, .85), (-89.5, .78)) if s < 0 else ((-30, 1), (-58, 1), (-63.5, .97), (-68, .92), (-71.5, .85), (-73, .78)))], 'cast_alu'))\n        if s > 0: add(o, slab(rp([(-48, -65 + g), (48, -65 + g), (48, -20), (-48, -20)], 3, 3), z0_, TOP + 15 - g))")
swap("rod((0, -40.5, TOP + 8), (0, -26, TOP + 8), 7.5, 24), side([(-40, TOP + 1), (-28, TOP + 1), (-28, TOP + 14), (-40, TOP + 12)], -7, 7), rod((143, -14, TOP + 1), (143, -14, TOP + 9), 8.5, 24))", "rod((124, -58, TOP + 1), (124, -58, 153), 8.5, 24), slab([(112, -64), (124, -66), (132, -58), (132, -30), (112, -30)], TOP + 1, TOP + 12))")
swap("sub(i, rod((0, -45, TOP + 8), (0, -24, TOP + 8), 7, 20))", "pass")
swap("[rod((0, -45, TOP + 8), (0, -30, TOP + 8), 2.8, 12)]", "[rod((124, -58, TOP - 5), (124, -58, 170), 3.4, 14)]")
swap("for y in COMB_Y: add(o, rod((14, y - 14.5, TOP + 6)", "for y in (): add(o, rod((14, y - 14.5, TOP + 6)")
swap("    i = cover_solid(3.6)\n", """    # flat top for the oil valve's case, six seats for the coils beside the valley, box in its floor, seat of the cam sensor, two posts at the rear for the oil pipe
    add(o, slab(rp(OCV_PAD, 6, 4), 150, 191), slab(rp([(-18, 104), (18, 104), (18, 138), (-18, 138)], 4, 3), 146, 160), rod((-54, 244.6, 180), (-54, 244.6, 191.7), 7.5, 24))
    for y, z in COILS: add(o, rod((12, y, 145), (12, y, z), 5.4, 20), slab([(12, y - 5), (31, y - 5), (31, y + 5), (12, y + 5)], 146, z - .6))
    add(o, slab(rp([(-83, 380), (-58, 380), (-55, 394), (-58, 408), (-83, 408)], 5, 3), 150, 184), rod((-68.6, 394, 150), (-68.6, 394, 189.2), 14.5, 32), rod((-86, 394, 160), (-86, 394, 189.2), 7, 24), slab([(-86, 387), (-68, 382), (-68, 406), (-86, 401)], 170, 189.2), *[rod((x, 418, TOP + 1), (x, 418, 171), 7.5, 24) for x in POSTS])
    i = cover_solid(3.6)
    add(i, sub(slab(rp([(-97.5, 13), (-32, 13), (-32, 96), (-97, 96)], 4, 3), 140, 184), *[rod((x, y, 165), (x, y, 200), 7, 20) for x, y in OCV_B]), slab(rp([(-15, 107), (15, 107), (15, 135), (-15, 135)], 2, 2), 140, 157))
""")
swap("sub(o, rod((14, y - 14.5, TOP + 7), (14, y - 14.5, 160), 2.25, 12))\n", """sub(o, rod((14, y - 14.5, TOP + 7), (14, y - 14.5, 160), 2.25, 12))
    sub(o, rod((-73.5, 21, 150), (-73.5, 21, 200), 10.5, 28), rod((-58, 62, 170), (-58, 62, 200), 6, 20), *[rod((x, y, 172), (x, y, 200), 2.95, 12) for x, y in OCV_B], rod((-54, 244.6, 184.5), (-54, 244.6, 200), 2.95, 12), *[rod((12, y, z - 13), (12, y, z + 5), 2.1, 12) for y, z in COILS],
        rod((-68.6, 394, 140), (-68.6, 394, 200), 10.6, 32), rod((-86, 394, 172), (-86, 394, 200), 2.95, 12), *[rod((x, 418, 145), (x, 418, 180), 2.95, 12) for x in POSTS])
""")
swap("[(-92, 194), (-42, 194), (-42, 397), (-92, 397)][::-1], 164, [(-87, 200), (-48, 200), (-48, 286), (-86, 304), (-86, 390), (-48, 390)], [(-70, 286), (-80, 340), (-80, 380)]", "[(-92, 194), (-42, 194), (-42, 374), (-92, 374)][::-1], 164, [(-87, 200), (-48, 200), (-48, 286), (-86, 304), (-86, 367), (-48, 367)], [(-70, 286), (-80, 325), (-80, 345)]")
swap("*title('DOHC 16-VALVE', -63, 210, 187.2, 189), *logo(61, 215, 187.2)", "*title('DOHC 16-VALVE', 61, 264, 187.2, 189), *logo(-60, 318, 187.2)")
# --- timing cover: deeper bulges that carry on those of the cam cover, a shelf between them
swap("    def hump90(s, g=0):", """    def hump(s, g=0):
        w, zb, D = (48, 60, 57) if s < 0 else (45, 60, 41); c = s * CX; Q = []
        for z in (60, 63, 67, 72, 77, 82, 88, 100, 131):
            t = min(1, (z - zb) / 26); d = 2 + (D - 2) * t * t * (3 - 2 * t); h = 26 + (w - 26) * min(1, (z - zb) / 34) - g; k = min(12, d * .6)
            Q.append([P(x, y, z + g) for x, y in rp([(c - h, -27.5 + g), (c + h, -27.5 + g), (c + h, -30 - d + g), (c - h, -30 - d + g)], [0, 0, k, k], 4)])
        o = loft(Q, 'black_plastic')
        if s > 0: add(o, loft([[P(x, y + g, z) for y, z in ((-27.5, 131 + g), (-63 , 131 + g), (-63, 124 + g), (-34, 104 + g), (-27.5, 104 + g))] for x in (-50, 50)], 'black_plastic'))
        return o
    def hump90(s, g=0):""")
swap("    lip = tube([P(x, F - .3, 131) for x in (-141, 141)], .0016, 'black_plastic', 10)", "    lip = tube([P(x, y, 131) for x, y in ((-141, F - .3), (-122.5, F - .3), (-121.5, -66), (-115, -87), (-32, -87), (-27, -66), (-25, -63.4), (30, -63.4), (35, -70.6), (112, -70.6), (118, -56), (119, F - .3), (141, F - .3))], .0016, 'black_plastic', 10)")
OCV_PAD = [(-103, 10), (-28, 10), (-28, 101), (-97, 101)]; OCV_B = [(-95, 18), (-50, 18), (-36, 91.5), (-84, 92)]; POSTS = (-17.4, -58)
COILS = [(96, 179), (113, 169), (187, 169), (231, 179), (296, 169), (370, 169)]
# === after
build_rear_plug()
for i in ('hd_wire_comb_1', 'hd_wire_comb_2', 'hd_wire_comb_screw_1', 'hd_wire_comb_screw_2', 'hd_cam_pulley_in', 'hd_cam_pulley_bolt_in'): bpy.data.objects.remove(PARTS.pop(i))
X = -CX; lat = lambda pr, m, seg=48, closed=False: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(X, 0, CZ), (0, 1, 0), seg, m, closed=closed); pol = lambda r, a: (X + r * math.cos(math.radians(a)), CZ + r * math.sin(math.radians(a)))
sect = lambda r, a, b, n=14: [pol(r, a + (b - a) * i / n) for i in range(n + 1)]
def build_actuator():
    LAND = [90 * i + 45 for i in range(4)]                                       # four rooms, each 58 degrees wide; four vanes: number and size are estimates
    c = lat([(-7, 17.3), (-7, 47), (-44, 47), (-44, 17.3)], 'steel', 64, True); sub(c, rod((X, -12, CZ), (X, -60, CZ), 28, 48), *[prism(sect(20, 90 * i - 29, 90 * i + 29) + sect(42, 90 * i - 29, 90 * i + 29)[::-1], -50, -12) for i in range(4)], *[rod((*pol(38, a)[:1], -26, pol(38, a)[1]), (pol(38, a)[0], -60, pol(38, a)[1]), 2.95, 12) for a in LAND])
    part('hd_cam_pulley_in', c, gearwheel(X, CZ, 46, BY0 - .1, BY1 + .4, 46.2, PHASE, 'steel'), *[text('I', P(*(lambda q: (q[0], BY0 - .3, q[1]))(pol(49, 90))), .0062, (1, 0, 0), (0, 0, 1), .0004, 'label_white')], smooth=30)
    r = lat([(-12.15, 15.95), (-12.15, 27.8), (-43.85, 27.8), (-43.85, 17.5), (-32, 17.5), (-32, 6.4), (-24.1, 6.4), (-24.1, 15.95)], 'steel_polished', 64, True)
    add(r, *[prism(sect(24, 90 * i - 28, 90 * i + 8) + sect(41.8, 90 * i - 28, 90 * i + 8)[::-1], -43.85, -12.15, 'steel_polished') for i in range(4)]); sub(r, rod((X, -20, CZ + 11), (X, -36, CZ + 11), 2.6, 14), rod((X, -22, CZ - 9.4), (X, -28, CZ - 9.4), 1.6, 12), rod((X, -27, CZ - 9.4), (pol(31, 290)[0], -27, pol(31, 290)[1]), 1.6, 12))
    part('hd_vvt_rotor', r, *[prism(sect(41.7, 90 * i - 11.5, 90 * i - 8.5, 3) + sect(41.95, 90 * i - 11.5, 90 * i - 8.5, 3)[::-1], -43.6, -12.4, 'black_plastic') for i in range(4)])
    pl = lat([(-44.15, 18.9), (-44.15, 47), (-51, 47), (-52, 46), (-52, 28), (-62, 27.5), (-62, 18.9)], 'steel', 64, True); sub(pl, *[rod((pol(38, a)[0], -40, pol(38, a)[1]), (pol(38, a)[0], -60, pol(38, a)[1]), 3.2, 12) for a in LAND], *[rod((pol(23.2, a)[0], -52, pol(23.2, a)[1]), (pol(23.2, a)[0], -70, pol(23.2, a)[1]), 1.95, 10) for a in (90, 210, 330)]); part('hd_vvt_plate', pl)
    part('hd_vvt_plate_screws', *[fb((pol(38, a)[0], -52, pol(38, a)[1]), (0, -1, 0), 6, 22, 'steel_dark') for a in LAND])
    part('hd_cam_pulley_bolt_in', ring(P(X, -33.3, CZ), (0, 1, 0), .0165, .0064, .0026, 'zinc_yellow', 36, .0004), fb((X, -34.6, CZ), (0, -1, 0), 12, 50))
    part('hd_vvt_cap', lat([(-54, 0), (-54, 18.4), (-57, 18.6), (-57, 17.2), (-59.4, 17.2), (-59.4, 18.7), (-62.1, 18.7), (-62.1, 27.4), (-65, 27.4), (-65.6, 26.8), (-65.6, 0)], 'steel')); sub(PARTS['hd_vvt_cap'], *[rod((pol(23.2, a)[0], -50, pol(23.2, a)[1]), (pol(23.2, a)[0], -70, pol(23.2, a)[1]), 2.1, 10) for a in (90, 210, 330)])
    part('hd_vvt_cap_oring', ring(P(X, -58.2, CZ), (0, 1, 0), .01885, .0173, .0021, 'rubber', 40, .0009)); part('hd_vvt_cap_screws', *[fb((pol(23.2, a)[0], -65.6, pol(23.2, a)[1]), (0, -1, 0), 4, 11) for a in (90, 210, 330)])
def build_oil_valve():
    z0, z1 = 191.6, 198; seat = [(-101, 13), (-44, 13), (-43.5, 26), (-29.5, 84), (-29.5, 99), (-90, 99), (-92, 60), (-101.5, 27)]
    part('hd_ocv_case_gasket', slab(rp(offs(seat, .4), 6, 4), 191.05, 191.55, 'gasket', 0, [circ(-73.5, 21, 10.4, 28), circ(-58, 62, 5.8, 18)] + [circ(x, y, 3.4, 14) for x, y in OCV_B]))
    o = slab(rp(seat, 6, 4), z0, z1); add(o, rod((-73.5, 21, 196.4), (-73.5, 21, 221), 14.6, 40), rod((-88, 49, 209), (-24, 49, 209), 13.5, 40), slab(oval(-58.4, 75.8, 27, 13.5, 14), 211, 218.7), rod((-58.4, 75.8, z1 - 1), (-58.4, 75.8, 214), 13, 32), slab(rp([(-88, 26), (-36, 26), (-36, 88), (-84, 88)], 5, 3), z1 - 1, 205), rod((-60, 71, 199.5), (-99, 71, 199.5), 6.6, 24), *[rod((x, y, z1 - 2), (x, y, z1 + 1), 7.4, 24) for x, y in OCV_B])
    sub(o, rod((-73.5, 21, 185), (-73.5, 21, 213), 7.6, 28), rod((-120, 49, 209), (-89.8, 49, 209), 16.4, 36), rod((-95, 49, 209), (-35, 49, 209), 10.2, 32), rod((-58.4, 75.8, 202), (-58.4, 75.8, 225), 7.5, 24), rod((-58.4, 75.8, 206), (-58.4, 45, 206), 3.6, 16), rod((-73.5, 20, 208), (-73.5, 49, 208), 3.4, 16), rod((-58, 62, 185), (-52, 49, 206), 4.2, 16), rod((-104, 71, 199.5), (-86, 71, 199.5), 2.95, 12), *[rod((x, y, 185), (x, y, 210), 3.3, 14) for x, y in OCV_B], *[rod((-58.4 + e * 18.6, 75.8, 207), (-58.4 + e * 18.6, 75.8, 225), 2.95, 12) for e in (-1, 1)])
    for x, y in OCV_B: sub(o, rod((x, y, z1 + 1), (x, y, 212), 7.6, 24))
    part('hd_ocv_case', shine(tidy(o), lambda c, n: abs(n.z) > .99 and (c[2] < z0 + .3 or c[2] > 218.5)))
    for i, (x, y) in enumerate(OCV_B, 1):
        if i == 1: part('hd_ocv_case_bolt_1', fb((x, y, z1 + 1), (0, 0, 1), 6, 24))
        else: same(f'hd_ocv_case_bolt_{i}', 'hd_ocv_case_bolt_1', Matrix.Translation(P(x, y, 0) - P(*OCV_B[0], 0)))
    xl = lambda pr, m, seg=36: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(0, 49, 209), (-1, 0, 0), seg, m)
    v = xl([(37, 0), (37, 9.2), (38, 9.95), (47, 9.95), (47, 8.4), (52, 8.4), (52, 9.95), (59, 9.95), (59, 8.4), (64, 8.4), (64, 9.95), (71, 9.95), (71, 8.4), (76, 8.4), (76, 9.95), (81, 9.95), (81, 8.7), (84, 8.7), (84, 9.95), (90, 9.95), (90, 15.6), (92, 16), (131, 16), (133, 15), (133, 0)], 'steel')
    bk = sub(solid2([(None, 44, 200), (None, 60, 208), (None, 66, 206), (None, 77.5, 205.5), (None, 77.5, 193.5), (None, 60, 193.5), (None, 50, 196)], -101.2, -99.2, 'zinc'), rod((-95, 71, 199.5), (-105, 71, 199.5), 3.3, 14))
    con = sub(box(P(-122, 27, 209), (.020, .026, .017), 'black_plastic', .0016), box(P(-122, 17, 209), (.0165, .020, .0135), 'black_plastic', .0008)); part('hd_ocv', v, bk, con, box(P(-122, 27, 218.6), (.007, .012, .0022), 'black_plastic', .0006), *[box(P(-122 + e * 3.5, 21, 209), (.0022, .013, .0008), 'brass', .0002) for e in (-1, 1)])
    part('hd_ocv_oring', ring(P(-82.5, 49, 209), (1, 0, 0), .0102, .0087, .0026, 'rubber', 32, .001)); part('hd_ocv_bolt', fb((-101.2, 71, 199.5), (-1, 0, 0), 6, 14))
    # short pipe that stands on the first intake cap and carries the oil down into the cam
    c = PARTS['hd_cam_cap_in_1']; add(c, rod((X, 21.5, CZ + 20), (X, 21.5, CZ + 30.4), 8.2, 28)); sub(c, rod((X, 15, CZ + 10), (X, 21, CZ + 24.5), 3, 16), rod((X, 21, CZ + 23), (X, 21, CZ + 40), 6.05, 20))
    z_ = lambda pr, m, seg=28, closed=False: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(X, 21, 0), (0, 0, 1), seg, m, closed=closed)
    part('hd_vvt_stub', z_([(149, 3.5), (149, 6), (156, 6), (156, 7), (163.5, 7), (163.5, 7.2), (194, 7.2), (194, 5.9), (196.4, 5.9), (196.4, 7.2), (200, 7.2), (200, 5.9), (202.4, 5.9), (202.4, 7.2), (205, 7.2), (206, 6.2), (206, 3.5)][::-1], 'steel', closed=True), slab([(X + 9.5 * math.cos(TAU * k / 6), 21.4 + 9.5 * math.sin(TAU * k / 6)) for k in range(6)], 156.1, 163, 'steel', .25, [circ(X, 21, 6.9, 28)]))
    part('hd_vvt_stub_orings', *[ring(P(X, 21, z), (0, 0, 1), .0076, .0060, .0021, 'rubber', 28, .0006) for z in (195.2, 201.2)])
def build_oil_pipes():
    tb = lambda pts, r, m='zinc_yellow', wall=None: tube([P(*q) for q in smooth_path([V(q) for q in pts], 6)], r / 1e3, m, 18, **({'wall': wall / 1e3} if wall else {}))
    f = slab(oval(-58.4, 75.8, 26.5, 13, 14), 218.8, 226, 'steel'); add(f, rod((-58.4, 75.8, 222), (-58.4, 75.8, 234), 10, 28, material='steel'), rod((-58.4, 75.8, 227), (-57.6, 92, 227), 7, 20, material='steel')); sub(f, rod((-58.4, 75.8, 215), (-58.4, 75.8, 229), 5, 20), rod((-58.4, 75.8, 227), (-57.6, 86, 227), 3.4, 14), *[rod((-58.4 + e * 18.6, 75.8, 215), (-58.4 + e * 18.6, 75.8, 240), 3.3, 14) for e in (-1, 1)])
    e_ = slab(rp([(-68, 412.5), (-8, 412.5), (-8, 427), (-58, 427), (-64, 446), (-92, 446), (-92, 426)], 5, 3), 171.2, 180, 'steel'); add(e_, rod((-38, 412, 184), (-38, 426, 184), 8.5, 24, material='steel'), rod((-78, 434, 172), (-78, 434, 190), 11, 28, material='steel'), slab([(-78, 427), (-38, 415), (-38, 425), (-78, 440)], 176, 189, 'steel'))
    sub(e_, *[rod((x, 418, 165), (x, 418, 200), 3.4, 14) for x in POSTS], rod((-38, 411, 184), (-38, 421, 184), 3.4, 14), rod((-78, 434, 168), (-78, 434, 187), 7, 24), *[rod((x, 418, 180), (x, 418, 200), 7.4, 24) for x in POSTS])
    part('hd_vvt_pipe_upper', f, e_, tb([(-57.6, 91, 227), (-56, 108, 226), (-49, 128, 213), (-43, 150, 201), (-42, 170, 198), (-42, 300, 198), (-41, 350, 198), (-34, 386, 194), (-33, 401, 189), (-38, 412, 184)], 5, wall=1))
    part('hd_vvt_pipe_clamp', slab(rp([(-61, 238), (-48, 238), (-48, 251), (-61, 251)], 4, 3), 191.8, 193.4, 'zinc', .2, [circ(-54, 244.6, 3.3, 14)]), ring(P(-42, 244.6, 198), (0, 1, 0), .0082, .0070, .012, 'zinc', 28, .0003), ring(P(-42, 244.6, 198), (0, 1, 0), .0070, .0050, .016, 'rubber', 28, .0006))
    part('hd_vvt_pipe_bolts', *[fb((-58.4 + e * 18.6, 75.8, 226), (0, 0, 1), 6, 17) for e in (-1, 1)], fb((-54, 244.6, 193.4), (0, 0, 1), 6, 13), *[fb((x, 418, 180), (0, 0, 1), 6, 25) for x in POSTS])
    # second pipe: from the gallery in the block's right side up behind the head
    b = [None, None, None, (-100, 432, 100), (-104, 424, 60), (-100, 410, 14), (-97, 380, -14), (-95, 340, -40), (-94, 295, -68), (-93, 255, -81.5), (-90, 238, -81.5)]
    part('hd_vvt_pipe_side', ring(P(-78, 434, 166), (0, 0, 1), .0125, .0082, .010, 'zinc_yellow', 32, .0005), tb([(-90, 436, 166.6), (-96.5, 437, 161), (-99, 436, 150), *b[3:]], 4.5, wall=.9), ring(P(-84, 226, -81.5), (1, 0, 0), .0110, .0062, .010, 'zinc_yellow', 28, .0005))
    part('hd_vvt_pipe_washers', *[ring(P(-78, 434, z), (0, 0, 1), .0120, .0083, .0014, 'copper', 28, .0002) for z in (160.2,)], *[ring(P(x, 226, -81.5), (1, 0, 0), .0105, .0064, .0014, 'copper', 28, .0002) for x in (-78.2, -89.8)])
    part('hd_vvt_banjo_upper', fb((-78, 434, 159.4), (0, 0, -1), 14, 27)); part('hd_vvt_banjo_lower', fb((-90.6, 226, -81.5), (-1, 0, 0), 12, 26))
def build_sensor_rear():
    x, y = -68.6, 394; f = lambda pr, m: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(x, y, 0), (0, 0, 1), 32, m)
    part('hd_cam_sensor', f([(148, 0), (148, 7), (150, 8), (179, 8), (179, 10.3), (181.5, 10.3), (181.5, 8.7), (184.5, 8.7), (184.5, 10.3), (189.3, 10.3), (189.3, 11), (203, 10.8), (206, 10), (206, 0)], 'black_plastic'), slab(rp([(x - 24.5, y - 7), (x, y - 9), (x, y + 9), (x - 24.5, y + 7)], 3, 3), 189.3, 193, 'black_plastic', .4, [circ(-86, y, 3.2, 16)]),
         sub(box(P(x, y + 18, 199), (.018, .024, .015), 'black_plastic', .0015), box(P(x, y + 24, 199), (.0145, .016, .0115), 'black_plastic', .0008)), *[box(P(x + (n - 1) * 4, y + 22, 199), (.0018, .012, .0007), 'brass', .0002) for n in range(3)])
    part('hd_cam_sensor_oring', ring(P(x, y, 183), (0, 0, 1), .0108, .0088, .0026, 'rubber', 32, .001)); part('hd_cam_sensor_bolt', fb((-86, y, 193), (0, 0, 1), 6, 16))
build_actuator(); build_oil_valve(); build_oil_pipes(); build_sensor_rear()
