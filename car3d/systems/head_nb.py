"""Cylinder head of the second generation, 1999-2000 (exports system `head`): the 1996-97 head of head.py with what changed.
Solid tappets with a shim on top instead of hydraulic lifters, other cams, oval intake flanges with three threaded bosses for the fuel rail above them,
a cam sensor at the front of the cover instead of the one driven by the exhaust cam, whose seat at the rear is shut by a plug.
2001-05: the intake cam gets a wheel that oil pressure turns against the cam, with its valve on the cam cover, oil pipes, another cover, cam sensor at the rear.
Sources: Mazda's 1999-2000 engine data (lobe heights, tappets, clearances), 1999 workshop manual (drawings), photos of a used head, cover and pair of cams;
2001-05: 2005 workshop manual and photos of a used head, cover, oil valve and pipes. The cover's places were measured by solving four photos together (0.9 pixel)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, 'head.py')).read()
SRC = '\n'.join(l for l in SRC.split('\n') if 'head_nb.py' not in l and not l.startswith(('build_head()', "export('head')")))
def swap(a, b, n=1):
    global SRC; assert SRC.count(a) == n, (a[:70], SRC.count(a)); SRC = SRC.replace(a, b)
TURBO = os.environ.get('CAR_TURBO') == '1'; V01 = int(os.environ['CAR_YEAR']) >= 2001 and not TURBO          # the turbo engine of 2004-05 has the head of 1999-2000
CLEAR = {'in': .21, 'ex': .31}                                                 # valve clearance, middle of 0.18-0.24 and 0.28-0.34 mm
SHIM = 20.9; RAILB = (114, 209.5, 305); RAILP, RAILA = (-117, 126.6), (-.6712, .7413)          # tappet's recess below the cam; bosses of the fuel rail: y, face (x, z), direction of the thread
CMPS = (-100., 11.)                                                            # cam sensor: x, height above the joint of cover and head
# --- casting: one oval flange round each intake port, plug of the water jacket below, bosses of the fuel rail
swap("side(rp([(y - 34, 14), (y + 34, 14), (y + 34, 62), (y - 34, 62)], 20, 6), -84, -50)", "side(oval(y, 47, 34.5, 26, 16), -84, -50)")
swap("(84, 38, 25, 15) if kind == 'in'", "(84, 47, 25, 15) if kind == 'in'")                         # port centre in the flange
swap("zf - 1.2 if kind == 'in' else 41", "43.4 if kind == 'in' else 41"); swap("y, 35.6, a + 2 + g", "y, 38.4 if kind == 'in' else 35.6, a + 2 + g"); swap("y, 33.6, a + 1 + g", "y, 35.2 if kind == 'in' else 33.6, a + 1 + g")
swap("for x, z in ((66, 48), (72, 48), (103, 90), (103, 100), (66, 100))]", "for x, z in (((66, 48), (72, 48), (103, 90), (103, 100), (66, 100)) if e > 0 else ((66, 48), (72, 48), (83, 64), (83, 80), (103, 98), (103, 100), (66, 100)))]")          # webs over the studs stay behind the flange's face
swap("[(s * CX - 30, 66), (s * CX + 28 * s + (0 if s > 0 else -0) if s > 0 else s * CX + 30, 66), (s * CX + 30, CZ), (s * CX - 30, CZ)] if s < 0", "[(-83, 66), (s * CX + 30, 66), (s * CX + 30, CZ), (s * CX - 30, CZ), (s * CX - 30, 90), (-83, 78)] if s < 0")
swap("dA = xz(-25, -6).normalized()", "dA = xz(-25, -10 if s < 0 else -6).normalized()")
swap("V((-.60, 0, .80) if INJ_LEAN else (-.53, 0, .85)); a.normalize(); c = V((-80, y, 53.5))", "V((-.66, 0, .75)); a.normalize(); c = V((-85, y, 62.5))")
swap("    # cam box\n", "    add(h, *[rod((-97, y, 88), (-110, y, 116), 6, 24, 8.5) for y in RAILB], *[rod((RAILP[0] - RAILA[0] * 16, y, RAILP[1] - RAILA[1] * 16), (RAILP[0] + RAILA[0] * 3, y, RAILP[1] + RAILA[1] * 3), 10.6, 32) for y in RAILB], rod((-76, 211.5, 25), (-56, 211.5, 25), 13.5, 32))\n    # cam box\n")
swap("    for y in EX_UP: sub(h,", "    sub(h, *[rod((RAILP[0], y, RAILP[1]), (RAILP[0] + RAILA[0] * 14, y, RAILP[1] + RAILA[1] * 14), 10.8, 32) for y in RAILB], *[rod((RAILP[0] - RAILA[0] * 2.5, y, RAILP[1] - RAILA[1] * 2.5), (RAILP[0] + RAILA[0] * 5, y, RAILP[1] + RAILA[1] * 5), 5.8, 24) for y in RAILB], *[rod((RAILP[0] - RAILA[0] * 18, y, RAILP[1] - RAILA[1] * 18), (RAILP[0] + RAILA[0] * 5, y, RAILP[1] + RAILA[1] * 5), 3.4, 14) for y in RAILB], rod((-80, 211.5, 25), (-66, 211.5, 25), 10, 32))\n    for y in EX_UP: sub(h,")
swap("part('hd_head', h, smooth=32)", "part('hd_head', h, lathe([(a / 1e3, r / 1e3) for a, r in ((0, 0), (0, 8.8), (1, 9.9), (8, 9.95), (8, 9), (1.6, 8.6), (1.6, 0))], P(-68, 211.5, 25), (-1, 0, 0), 32, 'steel'), smooth=32)")
# --- tappets and shims
i = SRC.index("        P_['lifter'] ="); j = SRC.index("        names = {'valve'"); SRC = SRC[:i] + """        P_['lifter'] = vlathe(k, y0, [(SHIM + .02, 0), (SHIM + .02, 13.6), (19.3, 13.6), (19.3, 14.4), (19.8, 14.97), (43.4, 14.97), (44, 14.5), (44, 13.4), (24.6, 13.4), (24.0, 12.8), (24.0, 6.4), (24.6, 6.0), (TIP, 5.8), (TIP, 0)], 'steel_polished', 32)
        nt = box(va(k, y0, 19.6) + YV * .0140, (.0035, .0035, .0030), 'steel', 0, rot=Matrix.Rotation(math.radians(q['s'] * VALVE_TILT), 3, 'Y')); P_['lifter'] = sub(P_['lifter'], nt)          # notch in the rim: a small screwdriver lifts the shim out there
        s0 = 18 + CLEAR[k]; P_['shim'] = vlathe(k, y0, [(s0, 0), (s0, 12.9), (s0 + .4, 13.45), (SHIM - .4, 13.45), (SHIM, 12.9), (SHIM, 0)], 'steel_dark', 32)
""" + SRC[j:]
swap("'lifter': 'lifter'}", "'lifter': 'lifter', 'shim': 'shim'}")
# --- cams: higher lobes, oil groove in the exhaust journals, short stub behind the intake cam, long plain tail with a collar behind the exhaust cam
swap("end = 404 if k == CSIDE else 398", "end = 414.8 if k == 'ex' else 383.6")
swap("for y in CY: J += [(y - 9, 12.2), (y - 8.6, 12.96), (y + 8.6, 12.96), (y + 9, 12.2)]", "for y in CY: J += [(y - 9, 12.2), (y - 8.6, 12.96), *([(y - 1, 12.96), (y - 1, 12.2), (y + 1, 12.2), (y + 1, 12.96)] if k == 'ex' else []), (y + 8.6, 12.96), (y + 9, 12.2)]")
swap("J += [(end - 1, 12.2), (end, 11.4), (end, 0)]", "J += [(382.4, 11.6), (383, 13.4), (402.5, 13.5), (404, 16), (end - .6, 16), (end, 15.4), (end, 0)] if k == 'ex' else [(377.4, 12.2), (377.8, 13.8), (end - .6, 13.8), (end, 13.2), (end, 0)]")
if V01: exec(compile(open(os.path.join(HERE, 'head_vvt.py')).read().split('# === after')[0], 'head_vvt.py', 'exec'))
swap("        if k == CSIDE: o[0] = sub(", "        if False: o[0] = sub(")
if not V01:
    # --- cover: seat of the cam sensor in the front wall, a second threaded boss beside the bolt on the right
    swap("    i = cover_solid(3.6)\n", "    add(o, rod((CMPS[0], -77.5, TOP + CMPS[1]), (CMPS[0], -48, TOP + CMPS[1]), 12.5, 36), rod((CMPS[0] - 19, -75.5, TOP + CMPS[1]), (CMPS[0] - 19, -48, TOP + CMPS[1]), 7, 24), side([(-75.5, TOP + CMPS[1] - 6), (-50, TOP + CMPS[1] - 6), (-50, TOP + CMPS[1] + 6), (-75.5, TOP + CMPS[1] + 6)], CMPS[0] - 19, CMPS[0]), rod((-106.5, 175, TOP + 1), (-106.5, 175, 150), 7, 24))\n    i = cover_solid(3.6)\n")
    swap("    for y in COMB_Y: add(o,", "    sub(o, rod((CMPS[0], -86, TOP + CMPS[1]), (CMPS[0], -46, TOP + CMPS[1]), 8.6, 32), rod((CMPS[0] - 19, -86, TOP + CMPS[1]), (CMPS[0] - 19, -62, TOP + CMPS[1]), 2.6, 12), rod((-106.5, 175, 141), (-106.5, 175, 160), 2.6, 12))\n    for y in COMB_Y: add(o,")
if TURBO:                                                                       # cover from two photos of a 2004 car: red crinkle paint, raised letters left bright, seats for the coils on the plugs, one lug in front, no combs for the leads
    SEATS = [(96, 179), (113, 169), (187, 169), (231, 179), (296, 169), (370, 169)]          # as on the cover of 2001-05: y, height
    swap("    for y in COMB_Y: add(o,", "    for y, z in SEATS: add(o, rod((12, y, 145), (12, y, z), 5.4, 20), slab([(12, y - 5), (31, y - 5), (31, y + 5), (12, y + 5)], 146, z - .6)); sub(o, rod((12, y, z - 13), (12, y, z + 5), 2.15, 12))\n    for y in (): add(o,")
    swap("PIPE_X, PIPE_Y = (5, 121), -58", "PIPE_X, PIPE_Y = (5,), -58")
    swap("*title('DOHC 16-VALVE', -63, 210, 187.2, 189)", "*title('DOHC 16-VALVE TURBO', -63, 192, 187.2, 301)")
    swap("    part('hd_cam_cover', o,", "    [o.data.materials.__setitem__(i, mat('cover_red')) for i, m in enumerate(o.data.materials) if m.name == 'cast_alu']\n    part('hd_cam_cover', o,")
    swap("V(v) * .008, u, v, hs, 'cast_alu', .0005)", "V(v) * .008, u, v, hs, 'mach_alu', .0005)"); swap("for h in hs], 'cast_alu', .0005)", "for h in hs], 'mach_alu', .0005)")
    swap("def _rl(pts, r=.7)", "MATS['cover_red'] = ('b01712', 0, .62, {})\ndef _rl(pts, r=.7)")
    swap("def title(word", '''GLYPH.update({'T': (15, [[(5.5, 0), (9.5, 0), (9.5, 12.4), (15, 12.4), (15, 16), (0, 16), (0, 12.4), (5.5, 12.4)]]), 'U': (15, [[(3.6, 0), (11.4, 0), (15, 3.6), (15, 16), (11, 16), (11, 4.8), (10, 3.6), (5, 3.6), (4, 4.8), (4, 16), (0, 16), (0, 3.6)]]),
    'R': (15, [[(0, 0), (4, 0), (4, 5.4), (8, 5.4), (10.6, 0), (15, 0), (12, 5.9), (15, 8.4), (15, 13), (12, 16), (0, 16)], [(4, 9), (10, 9), (11, 9.8), (11, 11.6), (10, 12.4), (4, 12.4)]]), 'B': (15, [[(0, 0), (12, 0), (15, 3), (15, 6.6), (13.4, 8.2), (15, 9.8), (15, 13), (12, 16), (0, 16)], [(4, 3.6), (10, 3.6), (11, 4.4), (11, 5.6), (10, 6.4), (4, 6.4)], [(4, 9.8), (10, 9.8), (11, 10.4), (11, 11.8), (10, 12.4), (4, 12.4)]])})
def title(word''')
    swap("part('hd_oil_cap', slab(lob, zc, zc + 15, 'black_plastic', 1.8), ring(P(OILCAP[0], OILCAP[1], zc + 15), (0, 0, 1), .0235, .0220, .0010, 'black_plastic', 48, .0003), rod((*OILCAP, zc - 14), (*OILCAP, zc + 1), 15.6, 32, material='black_plastic')", "part('hd_oil_cap', slab(lob, zc, zc + 15, 'mach_alu', 2.4), text('MAZDASPEED', P(OILCAP[0], OILCAP[1], zc + 15.05), .0082, (-.57, .82, 0), (-.82, -.57, 0), .00006, 'black_paint'), rod((*OILCAP, zc - 14), (*OILCAP, zc + 1), 15.6, 32, material='mach_alu')")
    swap("(0, 0, 1), .0167, .0150, .003, 'black_plastic', 32, .0007), *can)", "(0, 0, 1), .0167, .0150, .003, 'rubber', 32, .0007)); [bpy.data.objects.remove(c_) for c_ in can]")
    swap("text('NGK', P(0, y - 5.65, z + 30), .0040,", "text('DENSO', P(0, y - 5.65, z + 30), .0030,")
H01 = True                                                                     # rear lifting eye: bolted to the rear face (photos of heads of 2000 and 2001)
if H01:
    swap("((-84, 112), (-20, 118))", "((-20, 118),)")
    swap(", rod((-101, 399, 112), (2.4 - HX, 399, 112), 10, 24))", ", rod((-99, 402, 118), (-99, 416, 118), 9.5, 24))")
    swap("    for x, z in COIL_BOSS: sub(h,", "    sub(h, rod((-99, 405.4, 118), (-99, 422, 118), 4.2, 14))\n    for x, z in COIL_BOSS: sub(h,")
    swap(", ('rear', -114, 399, 112, 1))", ",)")
if int(os.environ['CAR_YEAR']) < 2001:          # upright tab behind the cover's rear right bolt: the left ear of the coils' bracket is bolted to it (drawing in the 1999 manual)
    swap("    print('cam cover: open edges',", "    add(o, slab([(-120, 434.5), (-108, 434.5), (-102.5, 408), (-102.5, 396), (-110, 396)], 146, 152), prism([(-120, 146.5), (-108, 146.5), (-115, 178), (-120, 181), (-129, 181), (-133.5, 176), (-133.5, 165), (-125, 160)], 430.5, 434.5)); sub(o, rod((-124.5, 424, 170.5), (-124.5, 440, 170.5), 3.4, 16))\n    add(o, slab([(11.5, 434.5), (29, 434.5), (23, 408), (23, 396), (11.5, 396)], 146, 152), prism([(12, 146.5), (28, 146.5), (29.5, 165), (29.5, 176), (25, 181), (16, 181), (11.5, 176), (11.5, 165)], 430.5, 434.5)); sub(o, rod((20.5, 424, 170.5), (20.5, 440, 170.5), 3.4, 16))\n    print('cam cover: open edges',")          # the second tab stands for the bracket's other ear
    swap(", rod((-99, 402, 118), (-99, 416, 118), 9.5, 24))", ", rod((-99, 402, 118), (-99, 416, 118), 9.5, 24), rod((-52, 405, 76.5), (-52, 420.6, 76.5), 8.5, 24))")          # boss for the bracket's lower bolt; it begins behind the pocket of head bolt 9
    swap("    for x, z in COIL_BOSS: sub(h,", "    sub(h, rod((-52, 408, 76.5), (-52, 430, 76.5), 3.4, 12))\n    for x, z in COIL_BOSS: sub(h,")
exec(compile(SRC, 'head.py', 'exec'))
LIFT = {'in': 8.80 if TURBO else 8.30, 'ex': 8.90}                                                # lobes 44.30 and 44.90 mm high over the 36 mm base circle, which is an estimate
assert YEAR >= 1999
def build_cam_sensor():
    build_rear_plug()
    x, z = CMPS[0], TOP + CMPS[1]; f = lambda pr, m: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(x, 0, z), (0, -1, 0), 32, m)
    part('hd_cam_sensor', f([(30.7, 0), (30.7, 4), (32.5, 4), (32.5, 8.2), (70.5, 8.4), (70.5, 7), (73.5, 7), (73.5, 8.4), (77.6, 8.4), (77.6, 12), (81.5, 12), (82.5, 11), (82.5, 0)], 'black_plastic'),
         prism(rp([(x - 26, z - 7), (x - 10, z - 8), (x - 10, z + 8), (x - 26, z + 7)], 3, 3), -77.6, -81, 'black_plastic', .4, [circ(x - 19, z, 3.2, 16)]),
         sub(box(P(x + 4, -91.5, z + 6), (.018, .024, .015), 'black_plastic', .0015), box(P(x + 4, -97.5, z + 6), (.0145, .016, .0115), 'black_plastic', .0008)), box(P(x + 4, -91.5, z + 14.2), (.006, .010, .0022), 'black_plastic', .0006),
         *[box(P(x + 4 + (n - 1) * 4, -95.5, z + 6), (.0018, .012, .0007), 'brass', .0002) for n in range(3)])
    part('hd_cam_sensor_oring', ring(P(x, -72, z), (0, 1, 0), .0086, .0070, .0024, 'rubber', 32, .001))
    part('hd_cam_sensor_bolt', fb((x - 19, -81, z), (0, -1, 0), 5, 18))
def build_rear_plug():
    # plug in the old sensor's seat, held by a small plate and the old sensor's bolt
    a = math.radians(234); bx, bz = CX + 41.4 * math.cos(a), CZ + 41.4 * math.sin(a); u = V((math.cos(a), 0, math.sin(a))); n = V((-u.z, 0, u.x)); at = lambda r, w: (CX + u.x * r + n.x * w, CZ + u.z * r + n.z * w)
    part('hd_cam_plug_rear', lathe([(p / 1e3, r / 1e3) for p, r in ((417, 0), (417, 21), (418, 23.2), (424.3, 23.45), (424.3, 0))], P(CX, 0, CZ), (0, 1, 0), 48, 'cast_alu'), prism(rp([at(8, -9), at(8, 9), at(46, 9.5), at(50, 5), at(50, -5), at(46, -9.5)], 3, 4), 424.4, 427.4, 'zinc_yellow', .4, [circ(bx, bz, 4.4, 16)]))
    part('hd_cas_bolt', fb((bx, 427.4, bz), (0, 1, 0), 8, 22))
if V01: PCV_Y = 184; PCV_C = (-94.6, PCV_Y, 174.2)                               # valve sits further in front
build_head(); build_valves(); build_cams(); build_belt(); build_covers(); build_cover(); build_plugs(); build_water(); build_sensors()
for i in ('hd_cas', 'hd_cas_drive', 'hd_cas_oring', 'hd_cas_bolt'): bpy.data.objects.remove(PARTS.pop(i))
if V01: exec(compile(open(os.path.join(HERE, 'head_vvt.py')).read().split('# === after')[1], 'head_vvt.py', 'exec'))
else: build_cam_sensor()
if H01:
    # leg beside the cover's rear bolt boss, flap behind the head, loop leaning 25 degrees outward; the leg ends 3 mm above the fuel rail
    m = lambda q: [(u / 1e3, v / 1e3) for u, v in q]; X0, T0 = -126.1, .0032; a = math.radians(25)
    leg = plate(m(rp([(365, 156), (402, 156), (402, 147), (406, 143), (419.2, 143), (419.2, 133.5), (383, 133.5), (365, 148)], [.5, .5, 2, 2, 1, 1, 5, 5], 4)), T0, P(X0, 0, 0), (0, 1, 0), (0, 0, 1), (), 'zinc', .0005)
    flap = plate(m(rp([(-127.7, 133.5), (-113, 133.5), (-113, 101), (-106, 95), (-80, 96), (-65, 101), (-65, 104), (-84, 112), (-87, 131), (-107, 136), (-127.7, 142)], [1, 1.5, 5, 5, 5, 1.5, 1.5, 6, 3, 3, 1], 4)), T0, P(0, 417.6, 0), (1, 0, 0), (0, 0, 1), [(-.099, .118, .0054)], 'zinc', .0005)
    loop = plate(m(rp([(-18.5, 0), (18.5, 0), (18.5, 58), (-18.5, 58)], [.5, .5, 16, 16], 8)), T0, P(X0, 383.5, 156), (0, 1, 0), (-math.sin(a), 0, math.cos(a)), [m(oval(0, 27.5, 9.7, 18.5))], 'zinc', .0005)
    part('hd_hanger_rear', leg, flap, loop, rod((X0, 365.6, 156), (X0, 401.4, 156), 1.6, 16, material='zinc')); part('hd_hanger_bolt_rear', fb((-99, 419.2, 118), (0, 1, 0), 10, 13))
if TURBO:
    for i in ('hd_wire_comb_1', 'hd_wire_comb_2', 'hd_wire_comb_screw_1', 'hd_wire_comb_screw_2'): bpy.data.objects.remove(PARTS.pop(i))
close_('hd_head', 'hd_timing_cover_upper')
export('head')
