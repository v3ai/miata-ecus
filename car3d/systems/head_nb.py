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
V01 = int(os.environ['CAR_YEAR']) >= 2001
CLEAR = {'in': .21, 'ex': .31}                                                 # valve clearance, middle of 0.18-0.24 and 0.28-0.34 mm
SHIM = 20.9; RAILB = (114, 209.5, 305); RAILP, RAILA = (-128, 102), (-.72, .69)          # tappet's recess below the cam; bosses of the fuel rail: y, face (x, z), direction of the thread
CMPS = (-100., 11.)                                                            # cam sensor: x, height above the joint of cover and head
# --- casting: one oval flange round each intake port, plug of the water jacket below, bosses of the fuel rail
swap("side(rp([(y - 34, 14), (y + 34, 14), (y + 34, 62), (y - 34, 62)], 20, 6), -84, -50)", "side(oval(y, 38, 34.5, 26, 16), -84, -50)")
swap("    # cam box\n", "    add(h, *[rod((-93, y, 68.5), (RAILP[0], y, RAILP[1]), 8, 24, 9) for y in RAILB], rod((-76, 211.5, 25), (-56, 211.5, 25), 13.5, 32))\n    # cam box\n")
swap("    for y in EX_UP: sub(h,", "    sub(h, *[rod((RAILP[0] - RAILA[0] * 18, y, RAILP[1] - RAILA[1] * 18), (RAILP[0] + RAILA[0] * 5, y, RAILP[1] + RAILA[1] * 5), 3.4, 14) for y in RAILB], rod((-80, 211.5, 25), (-66, 211.5, 25), 10, 32))\n    for y in EX_UP: sub(h,")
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
    swap("    i = cover_solid(3.6)\n", "    add(o, rod((CMPS[0], -52, TOP + CMPS[1]), (CMPS[0], -28, TOP + CMPS[1]), 12.5, 36), rod((CMPS[0] - 19, -50, TOP + CMPS[1]), (CMPS[0] - 19, -30, TOP + CMPS[1]), 7, 24), side([(-50, TOP + CMPS[1] - 6), (-32, TOP + CMPS[1] - 6), (-32, TOP + CMPS[1] + 6), (-50, TOP + CMPS[1] + 6)], CMPS[0] - 19, CMPS[0]), rod((-104, 175, TOP + 1), (-104, 175, 150), 7, 24))\n    i = cover_solid(3.6)\n")
    swap("    for y in COMB_Y: add(o,", "    sub(o, rod((CMPS[0], -60, TOP + CMPS[1]), (CMPS[0], -26, TOP + CMPS[1]), 8.6, 32), rod((CMPS[0] - 19, -60, TOP + CMPS[1]), (CMPS[0] - 19, -36, TOP + CMPS[1]), 2.6, 12), rod((-104, 175, 138), (-104, 175, 160), 2.6, 12))\n    for y in COMB_Y: add(o,")
exec(compile(SRC, 'head.py', 'exec'))
LIFT = {'in': 8.30, 'ex': 8.90}                                                # lobes 44.30 and 44.90 mm high over the 36 mm base circle, which is an estimate
assert YEAR >= 1999
def build_cam_sensor():
    build_rear_plug()
    x, z = CMPS[0], TOP + CMPS[1]; f = lambda pr, m: lathe([(a / 1e3, r / 1e3) for a, r in pr], P(x, 0, z), (0, -1, 0), 32, m)
    part('hd_cam_sensor', f([(20.2, 0), (20.2, 4), (22, 4), (22, 8.2), (45, 8.4), (45, 7), (48, 7), (48, 8.4), (52.1, 8.4), (52.1, 12), (56, 12), (57, 11), (57, 0)], 'black_plastic'),
         prism(rp([(x - 26, z - 7), (x - 10, z - 8), (x - 10, z + 8), (x - 26, z + 7)], 3, 3), -52.1, -55.5, 'black_plastic', .4, [circ(x - 19, z, 3.2, 16)]),
         sub(box(P(x + 4, -66, z + 6), (.018, .024, .015), 'black_plastic', .0015), box(P(x + 4, -72, z + 6), (.0145, .016, .0115), 'black_plastic', .0008)), box(P(x + 4, -66, z + 14.2), (.006, .010, .0022), 'black_plastic', .0006),
         *[box(P(x + 4 + (n - 1) * 4, -70, z + 6), (.0018, .012, .0007), 'brass', .0002) for n in range(3)])
    part('hd_cam_sensor_oring', ring(P(x, -46.5, z), (0, 1, 0), .0086, .0070, .0024, 'rubber', 32, .001))
    part('hd_cam_sensor_bolt', fb((x - 19, -55.5, z), (0, -1, 0), 5, 18))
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
export('head')
