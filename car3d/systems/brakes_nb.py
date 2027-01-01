# Brakes and wheels of 1999-2005, run at the end of brakes.py. Sources: Mazda 1999, 2001 and 2005 workshop manuals (exploded drawings, disc sizes and limits), photos of booster and cylinder of a 1999 car,
# of an ABS unit of 2001, of calipers of the large brakes, of front uprights with shields of 1999 and 2004. The outsides of both ABS units are scaled from their pipe threads: +-5 mm.
TURBO = YEAR >= 2004 and 'CAR_TURBO' in os.environ; exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wheels_nb.py')).read(), 'wheels_nb.py', 'exec'))
MATS.update(caliper_silver=('c4c6c8', .6, .38, {'coat': .3}))
FW = (SI.F_WHEEL_FACE - OFF * mm, FW[1], FW[2]); C = {'fl': V(FW), 'fr': V((-FW[0], FW[1], FW[2])), 'rl': V(RW), 'rr': V((-RW[0], RW[1], RW[2]))}; W0 = T(C['fl']); WHEEL = '17' if TURBO else '14' if YEAR < 2001 else '16t' if YEAR < 2004 else '16d'
def wheels(which=WHEEL, m='wheel_hyper' if WHEEL == '17' else 'wheel_silver', pre='br', suf='', nuts=True):
    """One set of wheels; the frame of a wheel lies OFF_NB inside the hub's face."""
    F0 = T(V((SI.F_WHEEL_FACE - OFF_NB * mm, 0, WHEEL_Z))); at = lambda objs, M=F0: [xf(o, M) for o in objs]; S = designs(which); dx, dr = (S['J'] - 6) * 12.7, S['R'] - 177.8; N = [('wheel', nbwheel(which, m), 38), ('tyre', nbtyre(which), 32), ('cap', nbcap(which, 'wheel_silver'), 35), ('valve', nbvalve(which), 35)]
    for n, o, sm in N: part(f'{pre}_{n}{suf}_fl', *at(o), smooth=sm)
    names = [n for n, *_ in N]
    if nuts:
        part(f'{pre}_lugnuts_fl', *put([lugnut(*p) for p in LUG])); a = math.radians(VAT[which]) - 1.2; P3 = lambda x, r, t: V(((x + dx) * mm, (r + dr) * mm * sin(a + t), (r + dr) * mm * cos(a + t))); names += ['lugnuts', 'weight']
        pts = [[P3(x, r, t) for x, r in ((84.8, 187.2), (83.2, 184.6), (86, 183.4), (89.4, 184.6), (90.6, 188.4), (90.3, 192), (89.2, 192.5), (88.9, 189.6))] for t in [k * .02 - .09 for k in range(10)]]; cl = [[P3(x, r, t) for x, r in ((90.6, 188), (90.6, 193.5), (87.5, 196.6), (83.6, 195.6), (83.6, 195.0), (87.2, 195.9), (90.0, 193.2), (90.0, 188))] for t in (-.02, .02)]
        part(f'{pre}_weight_fl', *at([loft(pts, 'zinc'), loft(cl, 'steel')]))
    R = Matrix.Rotation(pi, 4, 'Z'); d = SI.R_WHEEL_FACE - SI.F_WHEEL_FACE; X0 = lambda x: T(V((x, 0, 0)))
    for k, M in (('fr', R), ('rl', T(V((d, RW[1], 0)))), ('rr', T(V((-d, RW[1], 0))) @ R)):
        for q in names: s_ = '' if q in ('lugnuts', 'weight') else suf; same(f'{pre}_{q}{s_}_{k}', f'{pre}_{q}{s_}_fl', M)
def shield_nb(c, s, hx):            # outline from two photos of uprights off the car: round at the bottom, cut off straight in front of the top, a notch in front
    e = 7.5 if BIG else 0; w = [(40, 143), (46, 141), (55, 136), (70, 131), (93, 130), (110, 128), (130, 119), (148, 108), (160, 106), (170, 112), (179, 120), (190, 125), (201, 126), (204, 118), (208, 97), (213, 97), (218, 110), (223, 121), (232, 129), (250, 131.5), (270, 132), (300, 137), (330, 146)]
    shield(c, s, [(670.6, 31.6), (670.6, 47), (672, 51), (684, 60), (688, 64), (689, 70), (690.5, 80), (691, 86), (691, 87)], 43, hx, [bolt(V(p) + X1 * .0013, (1, 0, 0), .006, .012) for p in SI.F_SHIELD_BOLTS], 63, [(a, r + e) for a, r in w])
def front_brakes_nb():              # everything at the front corner is drawn for the hub of 1996 and moved 2.5 mm inwards before it is mirrored
    global SI, HOSE_F, mir, CP
    d = .0025; old = SI, HOSE_F, mir, CP; q = lambda p: (p[0] + d, *p[1:])
    class S_: pass
    for k in dir(SI):
        if not k.startswith('__'): setattr(S_, k, getattr(SI, k))
    S_.F_SHIELD_BOLTS = [q(p) for p in SI.F_SHIELD_BOLTS]; S_.F_CALIPER_BOLTS = [q(p) for p in SI.F_CALIPER_BOLTS]; S_.F_ABS_SENSOR = q(SI.F_ABS_SENSOR); S_.F_ABS_RING = q(SI.F_ABS_RING); SI = S_; HOSE_F = HOSE_F + X1 * d
    def mir_(ids): [PARTS[i].data.transform(T(V((-d, 0, 0)))) for i in ids]; old[2](ids)
    mir = mir_; front_brakes(); SI, HOSE_F, mir, CP = old
    if BIG: cast16()
def cast16():                       # "16S" cast on the back of the front calipers that go with the 16-inch wheels, beside the window
    h = Moved(F, 7.5); n0 = h.P(700, 0, 100) - h.P(700, 0, 0); n0.normalize(); up = 1 if (h.P(700, 5, 100) - h.P(700, 0, 100)).z > 0 else -1
    for c, sx in (('fl', 1), ('fr', -1)):
        ls = []
        for k, ch in enumerate('16S' if sx > 0 else 'S61'):
            a = up * (3.4 + 3.1 * k); p = h.P(672, a, 146.7); n = (h.P(672, a, 146.7) - h.P(672, a, 100)).normalized(); p.x -= .0025; p.x *= sx; n.x *= sx; v = V((sx, 0, 0)); u = v.cross(n)
            ls.append(text(ch, p, .0098, u, v, .0006, 'cast_iron'))
        t = join(ls, 't16'); o = PARTS['br_caliper_' + c]; o.data = o.data.copy(); u_ = [f.material_index for f in o.data.polygons]; i = max(set(u_), key=u_.count); bm = bmesh.new(); bm.from_mesh(o.data); n1 = len(bm.faces); bm.from_mesh(t.data); bm.faces.ensure_lookup_table()
        for f in bm.faces[n1:]: f.material_index = i; f.smooth = False
        bm.to_mesh(o.data); bm.free(); bpy.data.objects.remove(t)
def recolour(ids, a, b):
    for i in ids:
        o = PARTS[i]; o.data = o.data.copy()
        for k, m in enumerate(o.data.materials):
            if m.name.split('.')[0] == a: o.data.materials[k] = mat(b)
def hold_nb(px, py, pz):            # black plate under the cylinder's nut, carries the valve
    pts = [(-.034, -.014), (.030, -.014), (.040, -.030), (.080, -.012), (.080, .012), (.040, .010), (.028, .018), (-.034, .018)]; sx = BX - .038; return join([plate(round_poly([(sx - .066 + 0 * a + a * .86, b) for a, b in pts], .005, 4), .0024, (0, .2517, pz), (1, 0, 0), (0, 0, 1), [], 'black_paint', .0004), *[cyl((px + g * .013, py + .008, pz), (px + g * .013, .2507, pz), .0062, 'cast_alu', 16) for g in (1, -1)]], 'hold')
P_ = [(.022, .017), (.022, -.017), (-.022, .017), (-.022, -.017)]          # the four unions on top of the unit: first circuit from the cylinder, right front wheel; second circuit, rear. The fifth, left front wheel, is on the motor's face (photos of a used unit and of a 2004 car)
def abs_core(z0, y0, y1, w, zt):    # what both units have inside: six valves, eccentric, pistons, motor
    my, mz = y1, AZ
    for k in range(6):
        x, z = AX + (k % 3 - 1) * .030, AZ + (.024 if k < 3 else -.004); pid = f'br_abs_valve_{k + 1}'
        if k == 0: part(pid, ly([(y0 - .036, .0058), (y0 - .036, .0128), (y0 - .002, .0128), (y0 - .002, .0058)], x, z, 'copper', 24, True), ly([(y0 - .038, 0), (y0 - .038, .0055), (y0 + .010, .0055), (y0 + .016, .0040), (y0 + .016, 0)], x, z, 'steel', 20))
        else: same(pid, 'br_abs_valve_1', T((x - AX + .030, 0, z - AZ - .024)))
    zm = AZ - .022
    part('br_abs_motor', ly([(my, .0275), (my, .0345), (my + .004, .0345), (my + .005, .0318), (my + .068, .0318), (my + .073, .0290), (my + .0745, .0120), (my + .079, .0110), (my + .079, 0), (my + .077, 0), (my + .077, .0095), (my + .072, .0105), (my + .0705, .0280), (my + .066, .0302), (my + .005, .0302)], AX, zm, 'abs_motor', 48, True), *[bolt((AX + g * .0205, my + .0738, zm + g * .010), (0, 1, 0), .005, .004) for g in (1, -1)], loft([[V((AX + .0320 * sin(a), y, zm + .0320 * cos(a))) for a in [-.75 + .15 * k for k in range(11)]] + [V((AX + .0317 * sin(a), y, zm + .0317 * cos(a))) for a in [.75 - .15 * k for k in range(11)]] for y in (my + .014, my + .052)], 'label_white'))
    part('br_abs_magnets', *[loft([[V((AX + q * cos(a), y, zm + q * sin(a))) for q, y in ((.0255, my + .014), (.0299, my + .014), (.0299, my + .058), (.0255, my + .058))] for a in [g * pi / 2 + lerp(-1.1, 1.1, k / 12) for k in range(13)]], 'steel_dark') for g in (1, -1)])
    sl = [V((AX + q * cos(t), 0, zm + q * sin(t))) for i in range(12) for q, t in ((.0245, TAU * (i - .33) / 12), (.0245, TAU * (i + .33) / 12), (.0150, TAU * (i + .42) / 12), (.0150, TAU * (i + .58) / 12))]
    part('br_abs_armature', loft([[p + V((0, y, 0)) for p in sl] for y in (my + .018, my + .054)], 'steel_dark'), cyl((AX, my - .026, zm), (AX, my + .076, zm), .0040, 'steel', 16), cyl((AX + .0022, my - .022, zm), (AX + .0022, my - .010, zm), .0085, 'steel_polished', 24), ly([(my + .058, .004), (my + .058, .0105), (my + .069, .0105), (my + .069, .004)], AX, zm, 'copper', 24, True), *[tube([V((AX + .0200 * cos(t + u), my + h, zm + .0200 * sin(t + u))) for u, h in H], .0026, 'copper', 6) for t in [TAU * i / 12 for i in range(12)] for H in (((0, .0175), (.5, .0135), (1.05, .0175)), ((0, .0545), (.5, .0575), (1.05, .0545)))])
    part('br_abs_pumppistons', *[m for g in (1, -1) for m in (lathe([(0, 0), (0, .0036), (.014, .0036), (.0145, .0050), (.018, .0050), (.018, 0)], (AX + g * .0095 + (.0011 if g > 0 else 0), my - .016, zm), (g, 0, 0), 18, 'steel_polished'), spring((AX + g * .028, my - .016, zm), (AX + g * .036, my - .016, zm), .0042, .0009, 4, seg=6), cyl((AX + g * .0362, my - .016, zm), (AX + g * (w / 2 - .001), my - .016, zm), .0070, 'steel', 20, bevel=.0005))])
    return zm
def abs_block(y0, y1, w, z0, z1, m):
    b = box((AX, (y0 + y1) / 2, (z0 + z1) / 2), (w, y1 - y0, z1 - z0), m, .0010, 2); ym = AY; zm = AZ - .022; t = [cyl((AX + x, ym + y, z1 - .012), (AX + x, ym + y, z1 + .01), .0051, m, 16) for x, y in P_] + [cyl((AX + .020, y1 - .012, z1 - .013), (AX + .020, y1 + .01, z1 - .013), .0051, m, 16)]
    t += [cyl((AX + (k % 3 - 1) * .030, y0 - .01, AZ + (.024 if k < 3 else -.004)), (AX + (k % 3 - 1) * .030, y0 + .0165, AZ + (.024 if k < 3 else -.004)), .0058, m, 20) for k in range(6)] + [cyl((AX, y1 - .0285, zm), (AX, y1 + .01, zm), .0112, m, 26)]
    cut(b, t); cut(b, [cyl((AX - w, y1 - .016, zm), (AX - .0112, y1 - .016, zm), .0072, m, 22), cyl((AX + .0112, y1 - .016, zm), (AX + w, y1 - .016, zm), .0072, m, 22)])
    return [b] + [ring((AX + x, ym + y, z1 + .0002), (0, 0, 1), .0074, .0052, .0005, 'steel', 24, 0) for x, y in P_]
def bobbin(p, d, m='zinc_yellow'): p, d = V(p), V(d); return [ring(p + d * .0045, d, .0105, .0042, .0085, 'rubber', 24), cyl(p, p + d * .010, .0042, m, 14), cyl(p + d * .0088, p + d * .024, .0038, m, 12), nut(p + d * .0118, d, .008, m)]
AX, AY, AZ = -.446, .210, .690
MATS.update(abs_motor=('5d666a', .3, .5, {}), abs_block=('bfc1c1', .9, .38, {}))
def abs_bracket(z0, y0, y1, w):
    """Black pressed carrier: two walls beside the block, a floor and three feet on the plate over the side member."""
    m = 'black_paint'; yc = (y0 + y1) / 2; h0 = .5232; o = [box((AX, yc, z0 - .010), (w + .026, y1 - y0 + .010, .0026), m, .0004, 1)]
    for g in (1, -1): o.append(plate(round_poly([(-.026, 0), (.026, 0), (.022, .046), (.010, .058), (-.010, .058), (-.022, .046)], .005, 4), .0026, (AX + g * (w / 2 + .0118), yc, z0 - .010), (0, 1, 0), (0, 0, 1), [], m, .0004)); o += bobbin((AX + g * (w / 2 + .0002), yc, z0 + .034), (g, 0, 0))
    o += [cyl((AX, yc, z0 - .0088), (AX, yc, z0 - .0002), .0105, 'rubber', 24, bevel=.001), bolt((AX, yc, z0 - .0114), (0, 0, -1), .008, .012)]
    lx, lw = (.052, .020) if YEAR < 2001 else (.050, .026)          # to 2000 the relay box needs the room beside the front foot
    for x, y in ((lx, .178), (lx, .250), (.018, .250)):
        yy = max(y0 - .003, min(y1 + .003, y)); zt = z0 - .010; o += [box((AX + x, yy, (h0 + zt) / 2), (lw, .0025, zt - h0), m, .0004, 1), box((AX + x, yy + .012, h0), (lw, .026, .0025), m, .0004, 1), bolt((AX + x, yy + .013, h0 + .0012), (0, 0, 1), .008, .002)]
    return o
def ports(y1, zt): return [V((AX + x, AY + y, zt)) for x, y in P_] + [V((AX + .020, y1, zt - .013))]
def abs_unit():
    if YEAR < 2001:                 # block with a tin-covered valve side; two relays in a box of their own; the computer sits in the footwell
        w, y0, y1, z0, z1 = .098, AY - .030, AY + .034, AZ - .060, AZ + .046; part('br_abs_body', *abs_block(y0, y1, w, z0, z1, 'abs_block')); abs_core(z0, y0, y1, w, z1)
        cv = box((AX, y0 - .0215, AZ + .006), (.092, .043, .070), 'abs_block', .010, 4); cut(cv, [box((AX, y0 - .0190, AZ + .006), (.0890, .0405, .067), 'abs_block', .0088, 3)]); part('br_abs_cover', cv, *[bolt((AX + g * .0425, y0 - .003, AZ + .006 + k * .037), (0, 0, k), .004, .001, 'zinc') for g in (0,) for k in (1, -1)], *[tube(smooth_path([(AX + .030, y0 - .006, AZ - .026), (AX + .030, y0 - .010, AZ - .044), (AX + .034 + i * .004, y0 - .030, AZ - .062), (AX + .046 + i * .004, y0 - .044, AZ - .064)], 5), .0024, 'wire_B', 8) for i in range(3)], box((AX + .052, y0 - .054, AZ - .064), (.022, .020, .015), 'black_plastic', .0015, 2))
        rb = V((AX + .001, y0 - .021, AZ - .110)); rc = box(rb + V((0, 0, .026)), (.074, .050, .042), 'black_plastic', .003, 2); cut(rc, [box(rb + V((0, 0, .023)), (.0705, .0465, .042), 'black_plastic', .002, 1)]); part('br_abs_relaycover', rc, *[box(rb + V((g * .038, 0, .011)), (.003, .010, .014), 'black_plastic', .0006, 1) for g in (1, -1)])
        part('br_abs_relaybase', box(rb + V((0, 0, .002)), (.068, .044, .006), 'black_plastic', .001, 1), box(rb - V((0, 0, .006)), (.040, .028, .012), 'steel_dark', .001, 1))
        for g, k in ((-1, 'motor'), (1, 'valve')): part('br_abs_relay_' + k, box(rb + V((g * .0170, 0, .0225)), (.029, .030, .030), 'black_plastic', .0015, 2), *[box(rb + V((g * .0170 + a, b_, .006)), (.0063, .0008, .006), 'brass', 0, 1) for a, b_ in ((-.007, .008), (.007, .008), (-.007, -.008), (.007, -.008))])
        part('br_abs_bracket', *abs_bracket(z0, y0, y1, w), box((AX, y0 - .003, AZ - .1235), (.050, .050, .0024), 'black_paint', .0004, 1), box((AX, y0 + .008, (z0 - .010 + AZ - .1235) / 2), (.040, .0024, z0 - .010 - AZ + .1235), 'black_paint', .0004, 1))
        YR = globals()['YEAR']; globals()['YEAR'] = 1995; abs_ecu(); globals()['YEAR'] = YR          # same place as to 1995: in the passenger's footwell
        return ports(y1, z1)
    w, y0, y1, z0, z1 = .092, AY - .026, AY + .032, AZ - .058, AZ + .048; part('br_abs_body', *abs_block(y0, y1, w, z0, z1, 'abs_block'), *[ring((AX + .046, AY + .004 + a, AZ + b), X1, r, r * .55, .0012, 'steel', 28, .0002) for a, b, r in ((.004, .000, .0098),)]); abs_core(z0, y0, y1, w, z1)
    # control unit: black box screwed to the block's face, with the row of cooling fins above and the socket below
    up = box((AX, y0 - .0245, AZ + .012), (.088, .049, .058), 'black_plastic', .009, 4); cut(up, [box((AX, y0 - .0205, AZ + .012), (.0840, .045, .054), 'black_plastic', .008, 3)]); lo = box((AX - .002, y0 - .0215, AZ - .036), (.094, .043, .038), 'black_plastic', .003, 2); cut(lo, [box((AX - .002, y0 - .0195, AZ - .036), (.0905, .0405, .0345), 'black_plastic', .002, 1)])
    so = box((AX + .004, y0 - .050, AZ - .034), (.078, .018, .026), 'black_plastic', .003, 2); cut(so, [box((AX + .004, y0 - .053, AZ - .034), (.0735, .018, .0215), 'black_plastic', .002, 1)])
    part('br_abs_ecu', up, lo, so, *[box((AX + .004 + (i - 9.5) * .0034, y0 - .0490, AZ - .034 + g * .0045), (.0011, .010, .0011), 'brass', 0, 1) for i in range(20) for g in (1, -1)], box((AX, y0 - .0025, AZ - .004), (.091, .005, .098), 'black_plastic', .001, 1), *[box((AX + (i - 2.5) * .014, y0 - .022, AZ + .0418), (.0022, .040, .003), 'black_plastic', .0004, 1) for i in range(6)], *[bolt((AX + g * .041, y0 - .0052, AZ + k), (0, -1, 0), .005, .014, 'zinc') for g in (1, -1) for k in (.0405, -.0145)], box((AX, y0 - .0350, AZ - .020), (.060, .0010, .001), 'pcb', 0, 1))
    part('br_abs_bracket', *abs_bracket(z0, y0, y1, w)); return ports(y1, z1)
def pipes_nb(p, q, ab, yl, za, zb, zc):
    """All five pipes of the unit: two come from the cylinder along the firewall, three go to the wheels."""
    if not ab:                      # without ABS (manual of 1999, 04-11-5): the valve feeds the right front wheel and the rear, the cylinder's front port the left front wheel
        a = V((BX, .132 + YF - .380, BZ + .0185))
        return dict(fl=[a, a + V((0, 0, .034)), a + V((.018, .018, .050)), (.470, .190, .702), (.510, .206, .690), (.545, .214, .668), (.562, .206, .632), (.519, .146, .592)],
                    fr=[p, p + V((0, 0, .040)), (p.x, yl, za), (.306, yl, .694), (.236, yl, .694), (.212, yl, za), (-.322, yl, za), (-.362, .354, .700), (-.362, .354, .670), (-.362, .3695, .645), (-.362, .3695, .585), (-.392, .330, .566), (-.462, .200, .560), (-.486, .175, .568), (-.507, .138, .584)],
                    rear=[q, q + V((0, 0, .034)), (q.x, yl, zb), (.322, yl, zb), (.303, yl, .7065), (.243, yl, .7065), (.223, yl, zb), (-.280, yl, zb), (-.306, .353, .742), (-.306, .353, .690), (-.306, .362, .655), (-.300, .362, .625), (-.262, .345, .580), (-.256, .343, .530), (-.254, .362, .495), (-.250, .376, .430)])
    i2, fr, i1, re, fl = ab; u = lambda P, h: P + V((0, 0, h)); yf = .290          # they leave the firewall before the wiper motor (x -.38) and pass in front of it
    part('br_pipe_abs_in1', *pipe([p, u(p, .040), (p.x, yl, za), (.306, yl, .694), (.236, yl, .694), (.212, yl, za), (-.344, yl, za), (-.352, yf, za), (i1.x, yf, za + .004), (i1.x, i1.y + .022, i1.z + .024), (i1.x, i1.y, i1.z + .030), i1], nuts=(0, -1), bend=.010))
    part('br_pipe_abs_in2', *pipe([q, u(q, .034), (q.x, yl, zb), (.322, yl, zb), (.303, yl, .7065), (.243, yl, .7065), (.223, yl, zb), (-.348, yl, zb), (-.352, yf, zb), (i2.x, yf, zb + .006), (i2.x, i2.y + .022, i2.z + .030), (i2.x, i2.y, i2.z + .034), i2], nuts=(0, -1), bend=.010))
    return dict(fl=[fl, fl + V((0, .026, 0)), (-.398, fl.y + .026, fl.z + .003), (-.372, fl.y + .030, zc), (-.366, yl - .007, zc), (-.100, yl - .007, .7493), (-.060, yl, .7488), (.185, yl, .7465), (.218, .359, .7465), (.335, .359, .7475), (.365, yl, .7470), (.612, yl, zc - .010), (.612, yl, .665), (.575, .245, .620), (.511, .138, .590)], fr=[fr, u(fr, .028), (-.382, .206, fr.z + .028), (-.382, .203, .708), *([(-.380, .166, .676), (-.379, .132, .617), (-.470, .132, .617)] if YEAR > 2000 else [(-.380, .164, .688), (-.379, .118, .645), (-.470, .118, .645)]), (-.503, .140, .614)],          # down between the unit and the engine, behind and below the injectors' loom, then across in front of the unit
                rear=[re, u(re, .025), (-.364, .126, .738), (-.360, .122, .625), (-.308, .122, .612), (-.308, .122, .571), (-.3055, .162, .570), (-.3055, .265, .572), (-.298, .325, .590), (-.285, .347, .600), (-.262, .345, .580), (-.256, .343, .530), (-.254, .362, .495), (-.250, .376, .430)])          # below the fuel hose; its end as in 1996: in front of the three fuel pipes
if TURBO and 'front_brakes' in globals():          # silver calipers
    _front, _rear = front_brakes, rear_brakes; _silver = lambda k: recolour([f'br_{n}_{k}{s}' for n in ('caliper', 'bracket') for s in 'lr'], 'cast_plated', 'caliper_silver')
    def rear_brakes(): _rear(); _silver('r')
    def front_brakes(): _front(); _silver('fl'[0])
