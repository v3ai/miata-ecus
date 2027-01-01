"""Intake of the second generation, 1999-2005, built inside intake.py out of the same helpers (CAR_YEAR 1999 and later). 1999-2000: upper and lower manifold with
two runner lengths and a row of shutters between them, dead-end fuel rail with a damper, electric exhaust gas valve, air box with a square meter, smooth tube with bellows.
Sources: 1999 workshop manual (exploded views of intake, fuel rail, gas valve, vapour system; order, torques, resistances), photos of loose parts (throttle body, rail, gas valve,
air box, purge valve) and six photos of three 1999 cars from above, solved together on the bolts of the cam cover: places +-10 mm on the engine, +-20 mm at the wings.
Same frame as intake.py: engine pieces in the engine's own y (car y + .120), then moved by EY; body pieces in car axes."""
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intake.py')).read()
SRC = SRC.replace('(CX + k * .0725, CP - .0247, .737), Y, .008, .026)', '(CX + k * .0725, CP - .0247, .737), Y, .008, .017)')          # coil bracket: its ears are held by short bolts in tabs behind the cam cover
SRC = SRC.replace('bolt((CX, CP + .003, .643), Y, .008, .044)', 'bolt((CX, CP + .003, .643), Y, .008, .056)')          # its lower bolt reaches the boss on the rear of the head
SRC = SRC.replace('(-.0200, .345, .7460), (-.0285, .371, .7690)', '(-.0200, .345, .7450), (-.0285, .371, .7615)')          # lead 1 keeps its lower way here: only the bracket of 1994-97 asks for the higher one
def base(a, b, *swaps):
    """Run a stretch of intake.py, from the text a up to the text b, with changes."""
    i = SRC.index(a); s = SRC[i:SRC.index(b, i)]
    for p, q in swaps: assert p in s, p[:60]; s = s.replace(p, q)
    exec(compile(s, 'intake.py', 'exec'), globals())
N1 = YEAR < 2001; TC = os.environ.get('CAR_TURBO') == '1'                        # 1999-2000 with two runner lengths; 2004-05 with turbo
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def path(pts, n=5): return smooth_path([V(p) for p in pts], n)

# ------------------------------------------------------------------------------------------------ manifold in two castings
YE = [.098, .159, .220, .281]                       # runners where they pass from the upper to the lower casting
FN, FVv = V((-.41, 0, .912)).normalized(), V((-.912, 0, -.41)).normalized()          # joint between the castings: its normal (up and outwards) and the direction down the slope
FC = V((-.213, 0, .686)); fp = lambda y, v, n=0.: V((FC.x, y, FC.z)) + FVv * v + FN * n    # point on the joint: along the engine, down the slope, above it
VS, VL = -.034, .047                                # row of the short runners (with the shutters), row of the long ones
SHN = -.022                                         # shutter shaft below the joint
DP = .0090; VP = lambda x: DP * clamp((x + .222) / .090)              # the ports lie 9 mm higher between the studs than in the first generation (used heads of 1999-2000 and 2001-05); the runners take it up on the way
base("UP_Y = [", "PSX, PSZ", ("FEET = [(-.262, .206, .548), (-.262, .230, .548)]", "FEET = [(-.205, .206, .5685), (-.205, .230, .5685)]")); PZ += DP
TX, TZ, TF = -.204, .700, -.035                     # throttle: centre x, z, flange face y (own)
TB_B = [(TX + a, TZ + b) for a, b in ((-.027, .037), (.027, .037), (-.039, -.037), (.039, -.037))]
TBO = round_poly([(TX - .048, TZ - .047), (TX + .048, TZ - .047), (TX + .047, TZ + .004), (TX + .037, TZ + .046), (TX - .037, TZ + .046), (TX - .047, TZ + .004)], .009)
EGRP = (-.205, .3225, .650); GASP = (-.140, .3990, .584)
JB = [(.0670, .050), (.1895, .046), (.3150, .034), (.0700, -.058), (.2505, -.060)]                       # joint's bolts (y, v): three from above, two studs with nuts below
BH = (.050, .052, .040)                             # how high the three upper bolts' heads sit above the joint
def joint_outline(o=0.):
    p = [(.054, -.060), (.070, -.071), (.086, -.060), (.236, -.060), (.2505, -.073), (.266, -.060), (.306, -.058), (.312, .020), (.327, .025), (.327, .043), (.312, .062), (.300, .071), (.082, .071), (.074, .064), (.054, .064)]
    c = (.188, 0.); return round_poly([(y + math.copysign(o, y - c[0]), v + math.copysign(o, v)) for y, v in p], .005, 4)
def runner(i, long, ext=0.):
    a, b = CYL_Y[i], YE[i]
    if long: q = [(-.104, .6040, 0), (-.140, .5975, .05), (-.180, .5950, .28), (-.214, .6040, .55), (-.2385, .6290, .82), (-.2500, .6510, .97)]
    else: q = [(-.084, .6045, 0), (-.112, .6035, 0), (-.138, .6040, .10), (-.158, .6170, .40), (-.170, .6440, .75), (-.1735, .6680, .95)]
    if not long: h = (0, .016, .007, 0)[i]; q = [(x - h * k, z, f) for (x, z, f), k in zip(q, (0, 0, .15, .65, 1, .85))]          # the two middle runners pass further out: room for the plugs of injectors 2 and 3
    p = [V((x, a + (b - a) * f, z + VP(x))) for x, z, f in q]; v = VL if long else VS
    if long and not N1: p = [V((-.084, a, PZ))] + p
    if ext and (not long or not N1): p = [V((PX + ext, a, PZ))] + p
    return smooth_path(p + [fp(b, v)] + ([fp(b, v, ext)] if ext else []), 5)
def rshp(long, w):
    if long and N1: return lambda t: (.0212 - w, .0205 - w, 2.0)
    return lambda t: (.0295 - .0083 * clamp(t / .45) - w, .0195 + .0015 * clamp(t / .45) - w, 2.6 - .6 * clamp(t / .4))
EGC = [(EGRP[0], .3205, .637), (-.196, .322, .622), (-.178, .338, .603), (-.158, .362, .590), (-.144, .380, .585), (GASP[0], .392, .584)]
VX, VZ = -.1130, .6030 + DP                             # shaft of the tumble shutters, 2001-05
VCAN = V((-.250, .026, .7280)); VAX = V((-.62, 0, .785)).normalized()                                      # vacuum can: middle of its lower rim, direction of its dome
def b_lower():
    ks = (0, 1) if N1 else (1,); s = [sweep(runner(i, k), rshp(k, 0), Y) for i in range(4) for k in ks]
    s += [plate(flange_outline(), .0135, (PX - .0082, 0, 0), Y, Z), plate(joint_outline(), .0110, fp(0, 0, -.0055), Y, FVv)]
    s += [cyl(fp(y, v, -.001), fp(y, v, -.019), .0085, seg=20) for y, v in JB]
    s += [box((-.150, y, .598), (.090, .006, .020), bevel=.002) for y in [(a + b) / 2 + .002 for a, b in zip(CYL_Y, CYL_Y[1:])]] + [box((-.200, .190, .630), (.030, .200, .008), bevel=.002)]
    so = lambda d, n0, n1: loft([[fp(y, v, n) for y, v in round_poly([(.0795 - d, VS - .0175 - d), (.2995 + d, VS - .0175 - d), (.2995 + d, VS + .0175 + d), (.0795 - d, VS + .0175 + d)], .012, 4)] for n in (n0, n1)], 'cast_alu')
    if N1: s += [cyl(fp(.052, VS, SHN), fp(.075, VS, SHN), .0095, seg=24), cyl(fp(.300, VS, SHN), fp(.311, VS, SHN), .0085, seg=24)]                      # ends of the shaft's bore
    else: s += [so(.004, -.022, -.002)] + [box((-.186, y, .640), (.040, .007, .060), bevel=.002) for y in YE] + [cyl((VX, y, VZ), (VX, y + d, VZ), .0085, seg=20) for y, d in ((CYL_Y[0] - .044, .020), (CYL_Y[3] + .024, .018))]          # shut pocket under the plenum, webs that carry it, bosses of the shutters' shaft
    s += [box((-.205, .218, .5785), (.030, .050, .018), bevel=.004)]                                                                                       # foot for the support
    s += [plate(rr(.058, .054, .010), .016, (EGRP[0], EGRP[1] - .008, EGRP[2]), X, Z), cyl((EGRP[0] - .010, .304, .652), (-.226, .286, .648), .022), tube(EGC, .0130, seg=16)]     # seat of the gas valve, channel to the pipe's flange
    s.append(plate(round_poly([(-.030, -.004), (-.010, -.018), (.010, -.018), (.030, -.004), (.030, .004), (.010, .018), (-.010, .018), (-.030, .004)], .005), .011, (GASP[0], GASP[1] - .006, GASP[2]), V((.5, 0, .866)), V((-.866, 0, .5))))
    s += [cyl((-.140, .395, .586), (-.095, .385, .600), .009), *([tube([(-.236, .082, .640), (-.243, .062, .652), (-.246, .042, .664)], .0070, seg=14), cyl((-.246, .045, .664), (-.246, .031, .664), .0085, seg=20)] if N1 else [tube([(-.150, .075, .600), (-.158, .060, .598), (-.164, .047, .596)], .0075, seg=14), cyl((-.164, .050, .596), (-.164, .036, .596), .0085, seg=20)])]       # arm that carries the vacuum can
    s += [cyl((-.208, .060, .600), (-.208, .080, .606), .0075)]                                                                                             # boss of the vacuum nipple
    m = cast(s, .0021, 5, 56000)
    inn = cast([sweep(runner(i, k, .012), rshp(k, .0040), Y) for i in range(4) for k in ks], .0024, 3, 22000)
    B = lambda c, z: box(c, z, bevel=0)
    t = [inn, B((PX + .099, .21, .64), (.2, .6, .4)), plate(rr(.7, .4, .001), .080, fp(.19, 0, .040), Y, FVv), *([cyl(fp(.040, VS, SHN), fp(.306, VS, SHN), .0036, seg=16)] if N1 else [so(0, -.017, .010), cyl((VX, .010, VZ), (VX, CYL_Y[3] + .039, VZ), .0032, seg=14)]), B((EGRP[0], EGRP[1] + .015, EGRP[2]), (.09, .030, .062)), cyl((EGRP[0], .33, .6615), (-.232, .283, .654), .0090, seg=24),
         tube(smooth_path([V((EGRP[0], .330, .6375))] + [V(p) for p in EGC[:]] + [V((GASP[0], .41, .584))], 4), .0075, seg=14), B((GASP[0], GASP[1] + .01, GASP[2]), (.08, .02, .08)), B((-.205, .218, .5555), (.06, .08, .026))]
    t += [cyl((PX - .03, y, z), (PX + .01, y, z), .0044, seg=16) for y, z in FB] + [cyl((x, y, z - .005), (x, y, z + .016), .0045, seg=16) for x, y, z in FEET] + [cyl(fp(y, v, .01), fp(y, v, -.030), .0044, seg=14) for y, v in JB]
    t += [cyl((PX - .0147, y, z), (PX - (.026 if z > PZ else .0245), y, z), .0085 if z > PZ else .0081, seg=20) for y, z in FB] + [cyl(V((-.085, y, .620 + DP)) - V((-.66, 0, .75)) * .006, V((-.085, y, .620 + DP)) + V((-.66, 0, .75)) * .034, .0083, seg=24) for y in CYL_Y]
    t += [cyl((EGRP[0] + k * .020, .31, EGRP[2]), (EGRP[0] + k * .020, .33, EGRP[2]), .0034, seg=12) for k in (-1, 1)]
    cut(m, t)
    part('in_manifold', m, barb((-.208, .061, .600), (0, -1, -.05), .0030, .016), *[cyl(fp(y, v, -.028), fp(y, v, .001), .0039, 'zinc_yellow', 12) for y, v in JB[3:]])
# upper casting: flange, one long plenum on the engine side, four runners that rise out of it, arch over and come down on the outer row
def plen(y, w=0., k=1.):
    """Section of the plenum (x, z)."""
    a = clamp((y - .060) / .035); b = clamp((.318 - y) / .025); g = math.sqrt(max(.04, 1 - (1 - b) ** 2))
    c = V((-.1655, 0, .7300)); p = [(-.2040, .6905), (-.1560, .7115), (-.1300, .7150), (-.1225, .7270), (-.1275, .7440), (-.1430, .7545), (-.1680, .7580), (-.1950, .7540), (-.2060, .7300)]
    out = []
    for x, z in round_poly(p, .009, 3):
        d = V((x - c.x, 0, z - c.z)); l = d.length; d = d * ((l - w) / l); fx = (.90 + .10 * a) * (.72 + .28 * g); fz = g if d.z > 0 else 1; sl = -.016 * clamp((y - .110) / .19) * clamp((d.x + .01) / .03)          # the inner wall runs slightly outwards to the rear
        out.append((c.x + d.x * fx + sl - .006 * (1 - a), y, c.z + d.z * fz))
    return out
def hump(i, w=0.):
    y = YE[i]; p = [(-.160, y, .7300), (-.184, y, .7355), (-.210, y, .7360), (-.2360, y, .7270), (-.2515, y, .7060), (-.2560, y, .6880), fp(y, VL)]
    return smooth_path([V(q) for q in p] + ([fp(y, VL, -.012)] if w else []), 5)
def ncks(w):        # neck from the throttle's flange into the plenum
    q = [(TF + .004, TX, TZ, .0400, .0385), (TF + .020, -.2005, .7025, .0365, .0350), (.005, -.1950, .7090, .0385, .0325), (.030, -.1880, .7150, .0440, .0320), (.055, -.1810, .7195, .0490, .0325), (.085, -.1740, .7260, .0500, .0300)]
    if w: q = [(TF - .01, TX, TZ, .0275 + w, .0275 + w), (TF + .010, TX, TZ, .0275 + w, .0275 + w)] + [(y, x, z, a - .001 * (y > .02), b) for y, x, z, a, b in q[1:]]
    return loft([[(x + (a - w) * math.cos(TAU * k / 40), y, z + (b - w) * math.sin(TAU * k / 40)) for k in range(40)] for y, x, z, a, b in q], 'cast_alu')
NIP = {'pcv': (V((-.1380, .098, .7480)), V((.45, .35, .82))), 'boost': (V((-.1680, .298, .7450)), V((.10, .80, .59))), 'purge': (V((-.1760, .010, .7360)), V((.80, .10, .59)))}
def b_upper():
    s = [loft([plen(y) for y in (.060, .070, .082, .096, .130, .200, .270, .293, .303, .311, .316)], 'cast_alu'), ncks(0)] + [sweep(hump(i), lambda t: (.0265 - .0050 * clamp((t - .70) / .25), .0205), Y) for i in range(4)] + [sweep([(-.170, y, .7290), (-.200, y, .7320), (-.226, y, .7240), (-.240, y, .7060), (-.246, y, .6850), fp(y, VL - .006)], lambda t: (.010, .0165), Y) for y in [(a + b) / 2 for a, b in zip(YE, YE[1:])]]
    s += [plate(TBO, .0135, (0, TF + .0068, 0), X, Z), plate(joint_outline(), .0100, fp(0, 0, .0050), Y, FVv)] + [cyl(fp(y, v, .001), fp(y, v, BH[k]), .0100, seg=20) for k, (y, v) in enumerate(JB[:3])]
    s += [cyl((x, TF + .004, z), (x * .9 + TX * .1, TF + .026, z * .9 + TZ * .1), .0090, seg=20) for x, z in TB_B] + [box((-.196, .190, .708), (.016, .215, .012), bevel=.003)]
    for k, r in (('pcv', .0110), ('boost', .0115), ('purge', .0075)): p, d = NIP[k]; d = d.normalized(); s.append(cyl(p - d * .016, p + d * .001, r, seg=20))
    s += [cyl((-.158, .020, .700), (-.158, .020, .684), .0075, seg=16)][:N1]                                                                                  # boss of the stay
    m = cast(s, .0021, 5, 60000)
    n_ = [y for y in (.074, .082, .096, .130, .200, .270, .293, .303, .309)]
    inn = cast([loft([plen(y, .0045) for y in n_], 'cast_alu'), ncks(.0045)] + [sweep(hump(i, 1), lambda t: (.0172, .0165), Y) for i in range(4)], .0024, 3, 26000)
    so = loft([[fp(y, v, n) for y, v in round_poly([(.0795, VS - .0175), (.2995, VS - .0175), (.2995, VS + .0195), (.0795, VS + .0195)], .012, 4)] for n in (-.02, .030)], 'cast_alu')
    cut(m, [inn, so, plate(rr(.7, .4, .001), .080, fp(.19, 0, -.040), Y, FVv), box((TX, TF - .05, TZ), (.2, .1, .2), bevel=0)] + [cyl(fp(y, v, -.01), fp(y, v, .080), .0045, seg=14) for y, v in JB[:3]] + [cyl(fp(y, v, BH[k] - .0003), fp(y, v, BH[k] + .035), .0098, seg=20) for k, (y, v) in enumerate(JB[:3])] + [cyl(fp(y, v, -.01), fp(y, v, .0085), .0041, seg=14) for y, v in JB[3:]] + [cyl((x, TF - .01, z), (x, TF + .034, z), .0040, seg=14) for x, z in TB_B] + [cyl((-.158, .020, .698), (-.158, .020, .680), .0028, seg=12)]
        + [cyl(NIP[k][0] - NIP[k][1].normalized() * .030, NIP[k][0] + NIP[k][1].normalized() * .004, r, seg=14) for k, r in (('pcv', .0045), ('boost', .0048), ('purge', .0018))])
    part('in_chamber', m, barb(NIP['pcv'][0], NIP['pcv'][1], .0058, .026, 'zinc'), barb(NIP['boost'][0], NIP['boost'][1], .0062, .032, 'zinc'), barb(NIP['purge'][0], NIP['purge'][1], .0030, .017))
b_lower(); b_upper()
long_slot = round_poly([(.0795, VS - .0175), (.2995, VS - .0175), (.2995, VS + .0175), (.0795, VS + .0175)], .012, 4)
part('in_chamber_gasket', plate(joint_outline(-.0008), .0011, fp(0, 0, 0), Y, FVv, [long_slot] + [(y, VL, .0174) for y in YE] + [(y, v, .0045) for y, v in JB], 'gasket', .0001))
part('in_chamber_bolts', *[bolt(fp(y, v, BH[k]), FN, .008, BH[k] + .024) for k, (y, v) in enumerate(JB[:3])], *[nut(fp(y, v, -.0205), -FN, .008) for y, v in JB[3:]])
if N1:
    # shutters between plenum and short runners: shaft, four plates, arm at the front, vacuum can with its rod
    SW = lambda y: fp(y, VS, SHN)
    part('in_vics_shaft', cyl(SW(.036), SW(.3055), .0034, 'steel', 20, bevel=.0004), plate(round_poly([(-.006, -.006), (.006, -.006), (.0265, -.0045), (.0265, .0045), (.006, .006), (-.006, .006)], .0035), .0025, SW(.0385), V((-.75, 0, -.66)).normalized(), V((.66, 0, -.75)).normalized(), (), 'zinc_yellow', .0004), ring(SW(.0440), Y, .0062, .0035, .004, 'zinc', 20, .0004))
    part('in_vics_valve', *[o for y in YE for o in (plate([(.0171 * math.cos(TAU * k / 48), .0171 * math.sin(TAU * k / 48)) for k in range(48)], .0012, fp(y, VS, SHN + .0041), Y, FVv, (), 'brass', .0001), *[xf(screw((0, 0, 0), Z, .0030, .0050), frame(fp(y + k * .009, VS, SHN + .0047), FN, Y)) for k in (-1, 1)])])
    RE = SW(.0385) + V((-.75, 0, -.66)).normalized() * .0215                                                 # pin where the rod takes hold of the arm
    def b_vics():
        c, a = VCAN, VAX; L = lambda p, m, s=40, cl=True: lathe(p, c, a, s, m, closed=cl)
        e = (RE + Y * -.0040 - c); foot = plate(round_poly([(-.017, -.006), (.017, -.006), (.017, .006), (-.017, .006)], .003), .0020, V((-.246, .0300, .664)), X, Z, [(0, 0, .0033)], 'zinc_yellow', .0004)
        part('in_vics_can', L([(.0000, .0060), (.0000, .0195), (.0015, .0208), (.0060, .0208), (.0072, .0200), (.0205, .0185), (.0245, .0150), (.0255, .0030), (.0240, .0030), (.0232, .0140), (.0198, .0170), (.0060, .0186), (.0016, .0186), (.0014, .0060)], 'black_paint'), ring(c + a * .0036, a, .0222, .0206, .0060, 'zinc_yellow', 40, .0006), barb(c + a * .0225 + V((0, .010, 0)), a * .5 + Y, .0026, .0150, 'black_paint'),
             tube([V((-.246, .0290, .672)), V((-.252, .0250, .692)), V((-.2590, .0250, .7120)), V((-.2610, .0260, .7200))], .0045, 'zinc_yellow', 10), foot, bolt(V((-.246, .0288, .664)), -Y, .006, .014))
        part('in_vics_diaphragm', L([(.0050, .0050), (.0050, .0120), (.0030, .0150), (.0050, .0184), (.0060, .0184), (.0042, .0150), (.0062, .0120), (.0062, .0050)], 'rubber'), cyl(c + a * .0062, c + a * .0074, .0110, 'steel', 28, bevel=.0003)); part('in_vics_spring', spring(c + a * .0075, c + a * .0228, .0090, .0010, 5, 'steel', 8))
        part('in_vics_rod', tube(smooth_path([c + a * .0062, c - a * .0030, c - a * .0100, V((-.2392, .0270, .7060)), V((-.2270, .0290, .6845)), RE + Y * -.0040], 5), .0017, 'steel', 10), cyl(RE + Y * -.0062, RE + Y * .0030, .0024, 'steel', 14), ring(RE + Y * .0020, Y, .0040, .0023, .0008, 'steel', 16, .0002))
    b_vics()
else:
    # tumble shutters: a plate low in each port turns up while the engine is cold and squeezes the air through the upper half, so that it tumbles in the cylinder
    part('in_vtcs_shaft', cyl((VX, .0205, VZ), (VX, CYL_Y[3] + .0385, VZ), .0030, 'steel', 18, bevel=.0004), plate(round_poly([(-.006, -.006), (.006, -.006), (.0045, .0245), (-.0045, .0245)], .0035), .0025, (VX, .0225, VZ), X, Z, (), 'zinc_yellow', .0004), ring((VX, .0275, VZ), Y, .0058, .0031, .0035, 'zinc', 20, .0004))
    part('in_vtcs_valve', *[o for y in CYL_Y for o in (plate([(a, b) for a, b in round_poly([(-.0235, -.0140), (.0235, -.0140), (.0235, .0135), (.0140, .0135), (.0110, .0060), (-.0110, .0060), (-.0140, .0135), (-.0235, .0135)], .004, 4)], .0012, (0, 0, 0), X, Y, (), 'brass', .0001), *[screw((k * .0085, .0, .0006), Z, .0030, .0050) for k in (-1, 1)]) for o in [xf(o, frame((VX, y, VZ + .0036), Z, Y))]])
    RE = V((VX, .0225, VZ + .0200)); VCAN = V((-.1850, .0160, .6215))
    def b_vtcs():
        c, a = VCAN, V((-1, 0, 0)); L = lambda p, m, s=40: lathe(p, c, a, s, m, closed=True)
        part('in_vtcs_can', L([(.0000, .0060), (.0000, .0205), (.0015, .0220), (.0060, .0220), (.0072, .0210), (.0190, .0195), (.0235, .0150), (.0245, .0030), (.0230, .0030), (.0222, .0140), (.0182, .0180), (.0060, .0196), (.0016, .0196), (.0014, .0060)], 'zinc_yellow'), barb(c + a * .0235, a, .0026, .0150, 'zinc_yellow'),
             plate(round_poly([(0, -.018), (.0105, -.018), (.0105, .010), (0, .010)], .002), .0020, c + V((.0002, .0125, 0)), X, Z, (), 'zinc_yellow', .0004), plate(round_poly([(-.007, -.034), (.0285, -.034), (.0285, -.017), (-.007, -.017)], .003), .0020, V((c.x + .001, .0340, c.z)), X, Z, [(.0200, -.0255, .0033)], 'zinc_yellow', .0004), box((c.x + .004, .0240, c.z - .0170), (.012, .021, .0020), 'zinc_yellow', .0004), bolt((-.164, .0330, .596), -Y, .006, .014))
        part('in_vtcs_diaphragm', L([(.0050, .0050), (.0050, .0125), (.0030, .0155), (.0050, .0194), (.0060, .0194), (.0042, .0155), (.0062, .0125), (.0062, .0050)], 'rubber'), cyl(c + a * .0062, c + a * .0074, .0115, 'steel', 28, bevel=.0003)); part('in_vtcs_spring', spring(c + a * .0075, c + a * .0218, .0090, .0010, 5, 'steel', 8))
        q = RE + Y * -.0040; part('in_vtcs_rod', tube([c + a * .0062, c - a * .0120, c.lerp(q, .6), q], .0017, 'steel', 10), cyl(q + Y * -.0022, q + Y * .0070, .0024, 'steel', 14), ring(q + Y * .0060, Y, .0040, .0023, .0008, 'steel', 16, .0002))
    b_vtcs()
base("part('in_manifold_gasket'", "def b_brace()", ("flange_outline(-.0008)", "flange_outline(.0010)"))          # a strip of 1.2 mm stays above the higher ports
def b_brace():
    P = smooth_path([(-.205, .218, .5610), (-.198, .2185, .548), (-.176, .226, .522), (-.146, .237, .508), (-.106, .246, .515), (-.066, .2505, .533)], 5); n = len(P) - 1; sec = []
    for i, p in enumerate(P):
        t = i / n; T = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); N = Y.cross(T).normalized(); w = .023 - .006 * math.sin(math.pi * t); d = .005 + .012 * max(0, math.sin(math.pi * t)) ** .7; q = .0042
        sec.append([p + Y * a + N * b for a, b in ((-w, 0), (w, 0), (w, d), (w - q, d), (w - q, q), (-w + q, q), (-w + q, d), (-w, d))])
    b = cast([loft(sec, 'cast_alu'), plate(rr(.030, .050, .006), .010, (-.205, .218, .5635), X, Y), plate(rr(.044, .029, .008), .012, (-.063, .2505, .533), Y, Z)], .0018, 3, 9000)
    cut(b, [cyl((x, y, .54), (x, y, .58), .0052, seg=16) for x, y, z in FEET] + [cyl((-.09, y, .533), (-.04, y, .533), .0052, seg=16) for y in (.239, .262)] + [box((-.205, .218, .5785), (.06, .09, .020), bevel=0), box((-.0504, .2505, .533), (.020, .09, .08), bevel=0)])
    part('in_manifold_brace', b); part('in_manifold_brace_bolts', *[bolt((x, y, .5582), -Z, .010, .022) for x, y, z in FEET], *[bolt((-.0694, y, .533), -X, .010, .030) for y in (.239, .262)])
b_brace()
if N1: part('in_chamber_stay', tube([(-.158, .020, .6830), (-.158, .020, .6500), (-.156, .024, .6330)], .0030, 'zinc_yellow', 10), plate(rr(.018, .018, .004), .0020, (-.158, .020, .6830), X, Y, [(0, 0, .0031)], 'zinc_yellow', .0004), plate(rr(.024, .016, .004), .0020, (-.150, .030, .6275), Y, V((-.2, 0, .98)), [(.004, 0, .0032)], 'zinc_yellow', .0004), bolt((-.158, .020, .6820), -Z, .006, .012))

# ------------------------------------------------------------------------------------------------ throttle body
base("TM, TF = TF, -.035", "# ------------------------------------------------------------------------------------------------ idle valve",
     ("TM, TF = TF, -.035; ", ""), ("TB_B = [(TX + a, TZ + b) for a, b in ((-.039, .037), (.039, .037), (-.039, -.037), (.039, -.037))]\n", ""), ("text('R5', (TX - .0385, -.0890, TZ - .00955), .0060, X, Y, .0003, 'cast_alu')", "cyl((TX, -.045, TZ + .040), (TX, -.041, TZ + .042), .003, 'cast_alu', 10)"),
     ("part('in_tb_bolts'", "part('in_tb_bolts', *[o for x, z in TB_B for y in [-.0637 if z > TZ else -.0607] for o in ((bolt((x, y, z), -Y, .008, .052),) if (x, z) != TB_B[0] else (nut((x, y, z), -Y, .008), cyl((x, y - .0125, z), (x, -.010, z), .004, 'zinc_yellow', 14, bevel=.0005)))])\nif 0: part('in_tb_bolts'"),
     ("box((x0 + .008, SY - .010, TZ - .020), (.015, .020, .018), 'black_plastic', .002)", "box((x0 + .008, SY - .012, TZ + .019), (.015, .020, .018), 'black_plastic', .002)"), ("sock((x0 + .008, SY - .010, TZ - .027), (0, -.25, -1), X, 4, h=.013)", "sock((x0 + .008, SY - .016, TZ + .024), (0, -.80, .60), X, 3, h=.013)"))
# idle valve: solenoid that turns nothing but lifts a plunger, in a cast body on the lower front of the throttle, lying across; the coolant passes only through the throttle body
IY, IZ = -.086, TZ - .074
def b_iac():
    s = [plate(round_poly([(TX - .040, -.108), (TX - .010, -.108), (TX + .018, -.092), (TX + .018, -.058), (TX - .012, -.050), (TX - .040, -.062)], .006), .0085, (0, 0, TZ - .0515), X, Y), cyl((TX - .042, IY, IZ), (TX - .012, IY, IZ), .0160, seg=36), cyl((TX - .016, IY, IZ), (TX + .046, IY, IZ), .0205, seg=40), box((TX - .012, IY, TZ - .058), (.046, .030, .014), bevel=.003), cyl((TX - .010, IY, IZ), (TX - .004, IY, IZ), .0205, r2=.0215, seg=40)]
    b = cast(s, .0017, 4, 16000)
    cut(b, [cyl((TX - .038, IY, IZ), (TX - .010, IY, IZ), .0115, seg=32), cyl((TX - .011, IY, IZ), (TX + .060, IY, IZ), .0176, seg=40), box((TX - .026, -.066, TZ - .055), (.018, .014, .024), bevel=.002), box((TX + .002, -.096, TZ - .055), (.016, .014, .024), bevel=.002), box((TX, -.080, TZ - .0372), (.2, .12, .020), bevel=0)])
    part('in_bac_body', b, *[tube(fillet_path([(TX + d, y, TZ - .0420), (TX + d, y, TZ - .0540), (TX + d + e, y - g, TZ - .0660), (TX + d + e, y - g, TZ - .0800)], .006), .0045, 'zinc_yellow', 14, wall=.001) for d, y, e, g in ((.040, -.047, .006, .0105), (-.046, -.048, -.008, .012))])
    part('in_bac_gasket', plate(rr(.050, .044, .006), .0007, (TX - .012, -.079, TZ - .0469), X, Y, [[(-.0230, .0060), (-.0050, .0060), (-.0050, .0200), (-.0230, .0200)], [(.006, -.0240 + .001), (.022, -.0240 + .001), (.022, -.0100), (.006, -.0100)]], 'rubber', .0001))
    part('in_bac_screws', *[screw((x, y, TZ - .0560), -Z, .0055, .016, 'zinc') for x, y in ((TX - .034, -.101), (TX + .012, -.064))])
    c = V((TX - .010, IY, IZ))
    part('in_bac_case', lathe([(.0560, .0030), (.0560, .0170), (.0572, .0176), (.0572, .0202), (.0600, .0202), (.0610, .0190), (.0610, .0030)], c, X, 40, 'black_plastic', closed=True), box(c + V((.052, -.0140, .0140)), (.016, .014, .016), 'black_plastic', .002), sock(c + V((.052, -.019, .0170)), (0, -.80, .60), X, 2, .0185, .0140, .020))
    part('in_bac_coil', ring(c + X * .034, X, .0165, .0082, .034, 'copper', 40, .001), ring(c + X * .0155, X, .0172, .0072, .0018, 'natural_plastic', 40, .0003), ring(c + X * .0525, X, .0172, .0072, .0018, 'natural_plastic', 40, .0003), ring(c + X * .034, X, .0082, .0070, .037, 'natural_plastic', 32, .0002))
    part('in_bac_plunger', lathe([(-.022, 0), (-.022, .0045), (-.0185, .0085), (-.011, .0085), (-.010, .0022), (.012, .0022), (.013, .0062), (.044, .0062), (.045, .0050), (.045, 0)], c, X, 32, 'steel')); part('in_bac_spring', spring(c - X * .0274, c - X * .0206, .0064, .0008, 3, 'steel', 8))
    part('in_bac_seat', ring(c - X * .0105, X, .0114, .0070, .0035, 'brass', 32, .0004))
b_iac()
CB = V((-.297, .060, .728))
part('in_cable_bracket', plate(round_poly([(-.013, -.030), (.013, -.030), (.013, .012), (.006, .018), (-.006, .018), (-.013, .012)], .003), .0028, CB + V((-.002, .012, 0)), X, Z, [[(-.0055, -.004), (.0055, -.004), (.0055, .0125), (-.0055, .0125)]], 'zinc', .0004), box(CB + V((.0165, .012, -.0195)), (.030, .0028, .022), 'zinc', .0008), tube([CB + V((.020, .012, -.0210)), CB + V((.030, .010, -.0330)), fp(.0560, .062, .0040)], .0045, 'zinc', 10))
co = smooth_path([CB + V((-.002, .030, .004)), (-.300, .140, .742), (-.300, .220, .756), (-.285, .320, .772), (-.225, .420, .800), (-.140, .470, .802), (.000, .480, .802), (.110, .480, .800), (.205, .480, .790), (.242, .487, .762), (.264, .4995, .737), (.278, .511, .722), (.2875, .519, .7115)], 8)
base("part('in_cable_outer'", "# ------------------------------------------------------------------------------------------------ fuel rail")

# ------------------------------------------------------------------------------------------------ fuel rail on three bosses of the head, damper at its rear end, no return
base("AX = V((-.53", "def b_rail()")
AX = V((-.66, 0, .75)).normalized(); AP = AX.cross(Y).normalized(); ip = lambda y, d: V((-.085, y, .620 + DP)) + AX * d; RC = ip(0, .0765)
cut(PARTS['in_manifold_gasket'], [cyl(ip(y, -.006), ip(y, .034), .0083, seg=24) for y in CYL_Y])          # the injectors pass its upper edge
RB = [CYL_Y[0] + d for d in (.039, .1345, .230)]; RF, RD = V((-.1170, 0, DECK_Z + .1266)), V((-.67, 0, .74)).normalized(); RQ = Y.cross(RD).normalized()          # bosses: solved from two photos of a used 1999-2000 head, +-3 mm; they stand right under the joint of the cam cover, the rail lies outside of them
if RQ.z > 0: RQ = -RQ                                                       # from the bolt towards the rail
RY0, RY1 = (.049, .372) if N1 else (.048, .417)          # ends of the rail: used rails of 1999-2000 and of 2001-05, scaled on the injector cups, 91 mm apart
TIP = RC + V((-.0095, .445, -.0430)); A2 = V((.12, 0, -.99)).normalized(); U2 = V((-.99, 0, -.12)).normalized(); D2 = RC + Y * .393 + U2 * .0175 + A2 * .0060          # 2001-05: end of the feed pipe; seat of damper No. 2 beside the rail
def b_rail():
    q = 'steel_dark'; r = pri(.0140, .0150, .0022, RC + Y * ((RY0 + RY1) / 2), RY1 - RY0, Y, AP, q, .0008); cut(r, [cyl(RC + Y * (RY0 + .007), RC + Y * (RY1 - .007), .0062, seg=20)]); o = [r]
    for y in CYL_Y: o.append(lathe([(.056, .0067), (.056, .0084), (.0575, .0092), (.060, .0084), (.0695, .0084), (.0695, .0067)], ip(y, 0), AX, 28, q, closed=True))
    for y in RB:
        p = RF + Y * y
        o += [plate(round_poly([(-.015, -.0078), (.015, -.0078), (.015, .0100), (-.015, .0100)], .003), .0026, p + RD * .0058, Y, RQ, [(0, 0, .0052)], q, .0005)] + [plate(round_poly([(-.010, 0), (.0125, 0), (.0125, .0125), (.004, .0125), (-.010, .004)], .0015), .0024, p + Y * k * .0142 + RD * .0050, RQ, RD, (), q, .0004) for k in (-1, 1)]
    e = RC + RD * .0124
    if N1: f = [RC + Y * .0555 + RD * .006, e + Y * .0555, e + Y * .066, e + Y * .150, e + Y * .260, e + Y * .335, e + Y * .363 + RQ * .003, RC + V((-.0093, .379, .0055))]
    else:          # straight feed pipe beside the rail, held at the rail's rear end, then bent down; its bare tip takes the quick connector of the hose
        f = [RC + Y * .0555 + RD * .006, e + Y * .0555, e + Y * .066, e + Y * .150, e + Y * .260, e + Y * .400, e + Y * .425, e + V((-.0005, .441, -.0060)), TIP + Z * .034, TIP + Z * .016, TIP]
        o += [box(RC + Y * .4125 + RD * .0060, (.0215, .0110, .0170), q, .0012, rot=frame((0, 0, 0), RD, Y).to_3x3()), ring(TIP + Z * .0180, Z, .0060, .0040, .0016, q, 20, .0003)]
        o += [plate(rr(.056, .027, .007), .0030, D2 - A2 * .0016, Y, U2, [(k * .0205, .0040, .0034) for k in (-1, 1)] + [(0, .0000, .0052)], q, .0005), cyl(RC + Y * D2.y, D2 - A2 * .0060, .0052, q, 16), cyl(D2 - A2 * .0060, D2, .0050, q, 16)]
    f = smooth_path(f, 5); o.append(tube(f, .0042, q, 14, wall=.0008))
    o += [plate(rr(.016, .018, .002), .0016, RC + Y * y + AP * .0085 + AX * .012, Y, AX, [rr(.008, .008, .001)], q, .0003) for y in (.100, .292)]          # tabs for the loom's clips
    part('in_rail', *o); part('in_rail_bolts', *[bolt(RF + Y * y + RD * .0072, RD, .008, .026, 'zinc') for y in RB])
    part('in_rail_insulators', *[lathe([(0, .0044), (0, .0080), (.0044, .0080), (.0044, .0044)], RF + Y * y, RD, 28, 'black_plastic', closed=True) for y in RB])
b_rail(); inj(0)
for i in (1, 2, 3):
    for k in ('', 'seal_', 'coil_', 'needle_', 'spring_'): same(f'in_inj_{k}{i + 1}', f'in_inj_{k}1', Matrix.Translation((0, CYL_Y[i] - CYL_Y[0], 0)))
DC, DA = RC + V((-.0274, .392, .0055)), V((-.25, .20, -.95)).normalized()
def b_damper():
    q = 'steel_dark'
    if not N1:          # 2001-05: round can on the injectors' side, two bolts from above, blind (drawing of 2005, used rail)
        c, a = D2 + A2 * .0001, A2
        part('in_rail_damper', lathe([(.0002, .0035), (.0002, .0105), (.0100, .0108), (.0112, .0200), (.0165, .0200), (.0176, .0150), (.0350, .0146), (.0375, .0125), (.0375, .0030), (.0362, .0030), (.0362, .0118), (.0340, .0134), (.0165, .0138), (.0152, .0185), (.0127, .0185), (.0116, .0092), (.0014, .0090), (.0014, .0035)], c, a, 44, q, closed=True), plate(rr(.056, .020, .007), .0030, c + a * .0016, Y, U2, [(k * .0205, .0040, .0034) for k in (-1, 1)] + [(0, 0, .0104)], q, .0005), cyl(c + a * .0340, c + a * .0395, .0034, q, 12, bevel=.0005), *[bolt(D2 + Y * k * .0205 + U2 * .0040 - A2 * .0033, -A2, .006, .012, 'zinc') for k in (-1, 1)])
        part('in_rail_damper_diaphragm', lathe([(-.0005, .0060), (-.0005, .0184), (.0004, .0184), (.0004, .0060)], c + a * .0140, a, 36, 'rubber', closed=True), cyl(c + a * .0128, c + a * .0150, .0064, 'steel', 24, bevel=.0003)); part('in_rail_damper_spring', spring(c + a * .0156, c + a * .0358, .0085, .0011, 4, 'steel', 8))
        return
    part('in_rail_damper', lathe([(-.0170, .0020), (-.0170, .0110), (-.0158, .0128), (-.0040, .0128), (-.0030, .0180), (.0010, .0180), (.0020, .0130), (.0090, .0125), (.0105, .0105), (.0105, .0052), (.0240, .0050), (.0245, .0058), (.0260, .0058), (.0265, .0046), (.0360, .0046), (.0368, .0040), (.0368, .0030), (.0092, .0030), (.0080, .0110), (.0012, .0112), (.0004, .0160), (-.0022, .0160), (-.0032, .0112), (-.0148, .0112), (-.0156, .0100), (-.0156, .0020)], DC, DA, 40, q, closed=True), plate(round_poly([(-.021, -.006), (.035, -.006), (.035, .006), (-.021, .006)], .005), .0026, DC - Y * .0145, X, V((0, 0, 1)), (), q, .0004), *[bolt(DC + V((k * .0155, -.0130, 0)), Y, .006, .012, 'zinc') for k in (-1, 1)])
    part('in_rail_damper_diaphragm', lathe([(-.0016, .0060), (-.0016, .0158), (-.0008, .0158), (-.0008, .0060)], DC, DA, 36, 'rubber', closed=True), cyl(DC - DA * .0030, DC + DA * .0006, .0060, 'steel', 24, bevel=.0003)); part('in_rail_damper_spring', spring(DC - DA * .0150, DC - DA * .0032, .0078, .0011, 4, 'steel', 8))
b_damper()

# ------------------------------------------------------------------------------------------------ coils behind the head and the plug leads: as in 1996-97, but with four pins in each plug
if N1: base("CX, CP = -.052", "# ------------------------------------------------------------------------------------------------ exhaust gas recirculation", ("((3, .0235) if YEAR > 1995 else (4, .0290))", "(4, .0290)"))
else:
    # two coils stand on the plugs of cylinders 2 and 4; each feeds a second plug through a lead (engine's own y; screws and seats of the cam cover: JOINTS.md)
    CS = {2: (.113, .187), 4: (.296, .370)}; CZ0 = .7355; CXS = .012; TOW = lambda n: V((-.006, CYL_Y[n - 1] + .0460, CZ0 + .0215))
    def b_coil01(n, name):
        y = CYL_Y[n - 1]; q = 'black_plastic'; a, b = CS[n]; z = CZ0; ys = (y - .044, y + .012); L = ys[1] - ys[0]; ym = (ys[0] + ys[1]) / 2; T = TOW(n)
        s = cast([box((-.002, ym, z + .0165), (.034, L, .029), bevel=.003), plate(round_poly([(-.016, y - .044), (.004, y - .044), (.004, a - .008), (.020, a - .008), (.020, b + .008), (-.004, b + .008), (-.016, b)], .003), .0045, (0, 0, z + .0024), X, Y), cyl((0, y, z + .004), (0, y, z - .010), .0125, seg=28), cyl(V((T.x, y + .004, T.z)), T - Y * .001, .0092, r2=.0084, seg=28)], .0016, 3, 9000, q)
        cut(s, [box((-.002, ym, z + .0168), (.0285, L - .0055, .0225), bevel=.001), cyl((0, y, z + .008), (0, y, z - .02), .0055, seg=20), cyl(T - Y * .013, T + Y * .01, .0058, seg=20), cyl(T - Y * .040, T, .0016, seg=12)] + [cyl((CXS, v, z - .01), (CXS, v, z + .045), .0031, seg=14) for v in (a, b)] + [cyl((CXS, v, z + .0050), (CXS, v, z + .045), .0072, seg=20) for v in (a, b)])
        e = [bolt((CXS, v, z + .0050), Z, .005, .018, 'zinc') for v in (a, b)] + [cyl(T - Y * .0125, T - Y * .0010, .0024, 'brass', 12, bevel=.0004), cyl((0, y, z + .0080), (0, y, z - .0020), .0030, 'brass', 14), sock((-.0065, ys[0] + .002, z + .0165), -Y, Z, 3, .0210, .0140, .020)]
        part(name, s, *e); c = V((-.001, ym + .001, z + .0168)); w = lambda R, r, k, m: ring(c, Y, R, r, k, m, 32, .0003)
        part(name + '_core', *[box(c + V((0, 0, (k - 3) * .0011)), (.0085 if abs(k - 3) < 3 else .0060, L - .010, .0009), 'steel', .0001, 1) for k in range(7)]); part(name + '_secondary', *[ring(c + Y * ((k - 2.5) * .0068), Y, .0070, .0052, .0054, 'copper', 28, .0003) for k in range(6)], *[ring(c + Y * ((k - 3) * .0068), Y, .0074, .0051, .0010, 'natural_plastic', 28, .0002) for k in range(7)])
        part(name + '_primary', w(.0098, .0080, L - .016, 'copper')); part(name + '_igniter', box((.0010, ys[0] + .0045, z + .0230), (.018, .0016, .008), 'pcb', .0002, 1), box((.0040, ys[0] + .0060, z + .0235), (.008, .0014, .005), q, .0003, 1), *[box((-.0110 + k * .0045, ys[0] + .0040, z + .0170), (.0010, .003, .0060), 'brass', 0) for k in range(3)])
        # plug cap: rubber tube with a spring that carries the current down to the plug
        F = VALLEY_Z; d = lathe([(.6192, .0060), (.6192, .0084), (.6205, .0094), (.6300, .0098), (.6700, .0092), (.7000, .0092), (.7035, .0100), (.7040, .0128), (.7060, .0130), (.7070, .0122), (.7090, .0122), (.7100, .0130), (.7120, .0130), (z - .0105, .0122), (z - .0105, .0045), (.6600, .0045), (.6560, .0042), (.6440, .0042), (.6420, .0053), (.6200, .0058)], (0, y, 0), Z, 36, 'rubber', closed=True)
        part(f'in_plug_cap_{n}', d); part(f'in_plug_spring_{n}', spring((0, y, .6570), (0, y, z - .0025), .0034, .0006, 16, 'steel', 6), lathe([(.6432, .0032), (.6432, .0040), (.6558, .0040), (.6558, 0), (.6528, 0), (.6528, .0032)], (0, y, 0), Z, 16, 'brass', closed=True))
    b_coil01(2, 'in_coil_23'); b_coil01(4, 'in_coil_14')
    ls = SRC[SRC.index("def lead("):SRC.index("def solenoid(")]; i_, j_ = ls.index("    # coil boot"), ls.index("    # the wire")
    ls = ls[:i_] + """    k = lathe([(-.0170, 0), (-.0170, .0112), (-.0160, .0118), (.0040, .0116), (.0060, .0102), (.0110, .0098), (.0114, .0106), (.0130, .0106), (.0134, .0094), (.0372, .0070), (.0380, .0064), (.0380, 0)], T, e, 32, 'rubber')
    cut(k, [lathe([(-.0180, 0), (-.0180, .0086), (-.0004, .0086), (-.0004, 0)], T, e, 24, 'rubber'), lathe([(-.0020, 0), (-.0020, .0016), (.0148, .0016), (.0150, WR + .00005), (.0400, WR + .00005), (.0400, 0)], T, e, 20, 'rubber')])
    kc = [cyl(T - e * .0105, T + e * .0010, .0020, 'brass', 12)]
""" + ls[j_:].replace("if not sleeve:", "if sleeve is None: pass\n    elif not sleeve:"); exec(compile(ls, 'intake.py', 'exec'), globals())
    lead(1, CYL_Y[0], VALLEY_Z, (.50, .22, .82), TOW(4), (0, 1, .02), [(.0225, .0870, .7575), (.0315, .112, .7655), (.0340, .150, .7680), (.0300, .210, .7690), (.0300, .290, .7690), (.0300, .370, .7690), (.0290, .425, .7680), (.0180, .456, .7650), (.0030, .458, .7620)], None)
    lead(3, CYL_Y[2], VALLEY_Z, (-.62, .76, .18), TOW(2), (-.42, .90, .05), [(-.0280, .2940, .7495), (-.0345, .2945, .7540), (-.0365, .2780, .7580), (-.0320, .2590, .7590)], None)
# ------------------------------------------------------------------------------------------------ exhaust gas valve: a stepping motor on a cast body, upright on the rear end of the manifold
EB = V((EGRP[0], EGRP[1] + .0235, EGRP[2])); EW = V((-.80, .60, 0)).normalized()
def b_egr():
    F = V(EGRP); z0 = EGRP[2]; at = lambda z: V((EB.x, EB.y, z0 + z)); s = [cyl(at(-.0270), at(.0220), .0180, seg=36), cyl(at(.0200), at(.0300), .0160, seg=32), cyl(at(.0420), at(.0470), .0255, seg=40)]
    s += [plate([(.0125 * a, b) for a, b in ((-1.4, -.006), (-.9, -.020), (.9, -.020), (1.4, -.006), (1.4, .006), (.9, .020), (-.9, .020), (-1.4, .006))], .012, F + Y * .0065, X, Z)]
    s += [cyl(F + V((k * .020, .001, 0)), F + V((k * .020, .036, 0)), .0085, seg=20) for k in (-1, 1)] + [box(F + V((k * .013, .012, 0)), (.012, .020, .015), bevel=.002) for k in (-1, 1)]
    for a in (45, 135, 225, 315): u = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); s += [tube([at(.0230) + u * .013, at(.0340) + u * .0205, at(.0450) + u * .0250], .0042, seg=10), cyl(at(.0420) + u * .0265, at(.0470) + u * .0265, .0060, seg=16)]
    b = cast(s, .0016, 3, 16000)
    cut(b, [box(F + V((0, -.010 + .0007, 0)), (.09, .02, .09), bevel=0), cyl(at(-.0240), at(-.0040), .0110, seg=28), cyl(at(-.0010), at(.0180), .0110, seg=28), cyl(at(-.0050), at(.0000), .0085, seg=24), cyl(at(.0100), at(.0500), .0040, seg=14), cyl(F + V((0, -.01, -.0125)), F + V((0, .024, -.0125)), .0080, seg=20), cyl(F + V((0, -.01, .0115)), F + V((0, .024, .0115)), .0080, seg=20)] + [cyl(F + V((k * .020, -.01, 0)), F + V((k * .020, .05, 0)), .0043, seg=14) for k in (-1, 1)])
    part('in_egr_valve', b, *[bolt(F + V((k * .020, .0365, 0)), Y, .008, .050) for k in (-1, 1)], plate(rr(.050, .050, .008), .0016, at(.0480), X, Y, [(0, 0, .0100)], 'gasket', .0002))
    w = V((-EW.y, EW.x, 0)); q = 'black_plastic'
    part('in_egr_motor', lathe([(.0490, .0110), (.0490, .0240), (.0560, .0240), (.0565, .0225), (.0760, .0222), (.0785, .0200), (.0790, .0120), (.0830, .0110), (.0835, .0020), (.0815, .0020), (.0810, .0095), (.0770, .0105), (.0760, .0195), (.0510, .0200), (.0505, .0110)], at(0), Z, 48, q, closed=True), plate(rr(.056, .056, .009), .0070, at(.0525), X, Y, [(0, 0, .0215)], q, .0008), box(at(.0640) + EW * .0265, (.018, .018, .020), q, .002, rot=Matrix((EW, w, Z)).transposed()), sock(at(.0640) + EW * .0330, EW, Z, 3, .0230, .0170, .020), *[screw(at(.0562) + V((a * .0190, b * .0190, 0)), Z, .0045, .0120, 'zinc') for a in (-1, 1) for b in (-1, 1)])
    part('in_egr_coils', *[ring(at(z), Z, .0190, .0125, .0085, 'copper', 40, .0008) for z in (.0580, .0690)], *[ring(at(z), Z, .0193, .0122, .0012, 'natural_plastic', 40, .0002) for z in (.0525, .0635, .0745)]); part('in_egr_rotor', ring(at(.0635), Z, .0112, .0042, .0200, 'steel_dark', 32, .0006), ring(at(.0635), Z, .0040, .0025, .0230, 'brass', 24, .0002))
    part('in_egr_pintle', lathe([(-.0085, 0), (-.0085, .0050), (-.0060, .0098), (-.0044, .0098), (-.0020, .0060), (.0020, .0032), (.0760, .0024), (.0765, 0)], at(0), Z, 28, 'steel')); part('in_egr_spring', spring(at(.0320), at(.0470), .0070, .0011, 4, 'steel', 8))
    part('in_egr_gasket', plate(rr(.056, .044, .012), .0006, F + Y * .0003, X, Z, [(0, -.0125, .0085), (0, .0115, .0085), (-.020, 0, .0044), (.020, 0, .0044)], 'gasket', .0001))
b_egr(); base("def b_egrpipe():", "# ------------------------------------------------------------------------------------------------ hoses on the engine",
              ('(-.130, .438, .569), (-.100, .451, .558), (-.020, .455, .553), (.060, .452, .553), (.105, .436, .556), (.120, .405, .564), (.122, .362, .5715), (.122, .335, .572), (.122, .318, .572)', '(-.130, .438, .578), (-.100, .451, .5745), (-.060, .4545, .5665), (-.020, .455, .563), (.060, .452, .563), (.085, .4505, .568), (.1015, .441, .584), (.1085, .425, .600), (.110, .409, .6085), (.110, .396, .610), (.110, .379, .610)'),
              ('frame((.122, .334, .572)', 'frame((.110, .395, .610)'), ('ring((.122, .3225, .572)', 'ring((.110, .3835, .610)'), ('(.007, -.034), (-.007, -.034)', '(.007, -.024), (-.007, -.024)'), ('(0, -.027, .0036)', '(0, -.017, .0036)'), ('V((0, .0084, -.027))', 'V((0, .0084, -.017))'))      # higher than in 1996-97: room for the bell of the six-speed and the clutch hose; it ends in the rear of the exhaust manifold

# ------------------------------------------------------------------------------------------------ hoses on the engine (own y)
def nend(k, r=.0): p, d = NIP[k]; return p + d.normalized() * r
PV, PA = V((-.0946, .115 - EY, DECK_Z + .1742)), V((-.80, 0, .60))
part('in_hose_pcv', big([nend('pcv', .008), nend('pcv', .022), nend('pcv', .034) + V((0, .010, -.002)), (-.1195, .142, .7690), (-.1200, .168, .7600), (-.1205, .200, .7570), PV + PA * .0360 + V((0, -.012, .001)), PV + PA * .0270, PV + PA * .0136], .0094, 6), clip(PV + PA * .0185, PA, .0094, (0, 1, .2)), clip(nend('pcv', .015), NIP['pcv'][1], .0094, (-1, 0, .3)))
VS_, N1_ = V((-.268, .349, .690)), V((-.55, -.85, 0))                                         # solenoid valve of the shutters behind the last bolt of the chamber, its bracket on the seat of the gas valve
if N1:
    vs = solenoid('in_vics_solenoid', VS_, Z, V((-.8, .6, 0)), [N1_, (-1, -.1, 0)], 1.0, [plate(rr(.026, .046, .004), .0018, (-.2465, .3430, .6740), Y, Z, (), 'zinc_yellow', .0004), box((-.2380, .3400, .6560), (.018, .020, .0020), 'zinc_yellow', .0004)])
    part('in_hose_vics_can', vh([vs[0] - N1_.normalized() * .010, vs[0] + V((-.006, -.010, 0)), (-.289, .280, .714), (-.2915, .190, .719), (-.288, .110, .726), (-.276, .070, .741), VCAN + VAX * .0225 + V((-.006, .034, .010)), VCAN + VAX * .0225 + V((0, .010, 0)) + (VAX * .5 + Y).normalized() * .004], .0040))
    CV = V((-.232, .042, .590))                                                                       # one-way valve in the line that keeps the vacuum for the can
    part('in_vics_check', lathe([(-.0230, .0012), (-.0230, .0028), (-.0080, .0028), (-.0060, .0095), (-.0020, .0110), (.0030, .0110), (.0060, .0095), (.0080, .0028), (.0230, .0028), (.0230, .0012), (.0065, .0012), (.0048, .0082), (-.0048, .0082), (-.0065, .0012)], CV, Y, 28, 'white_plastic', closed=True))
    part('in_hose_vics_supply', vh([(-.208, .057, .5998), (-.208, .040, .5990), (-.212, .018, .5960), (-.222, .010, .5920), CV + V((0, -.030, 0)), CV + V((0, -.010, 0))], .0040), vh([CV + V((0, .010, 0)), CV + V((0, .034, 0)), (-.255, .110, .590), (-.274, .200, .602), (-.2920, .275, .635), (-.3010, .325, .680), vs[1] + V((-.0095, -.006, -.010)), vs[1] + V((-.003, 0, 0)), vs[1] - V((-1, -.1, 0)).normalized() * .010], .0040))
else:
    vs = solenoid('in_vtcs_solenoid', VS_, Z, V((-.8, .6, 0)), [N1_, (-.3, .9, .3)], 1.0, [plate(rr(.026, .046, .004), .0018, (-.2465, .3430, .6740), Y, Z, (), 'zinc_yellow', .0004), box((-.2380, .3400, .6560), (.018, .020, .0020), 'zinc_yellow', .0004)])
    DV = V((-.2385, .060, .590)); part('in_vtcs_delay', lathe([(-.0200, .0012), (-.0200, .0028), (-.0070, .0028), (-.0060, .0110), (.0010, .0120), (.0060, .0110), (.0070, .0028), (.0200, .0028), (.0200, .0012), (.0055, .0012), (.0046, .0098), (-.0046, .0098), (-.0055, .0012)], DV, Y, 28, 'white_plastic', closed=True))
    part('in_hose_vtcs_can', vh([VCAN - X * .0270, VCAN - X * .0400, (-.239, .010, .610), (-.2415, .025, .597), DV + V((0, -.029, .0005)), DV + V((0, -.0085, 0))], .0040), vh([DV + V((0, .0085, 0)), DV + V((0, .030, 0)), (-.256, .120, .590), (-.274, .200, .602), (-.2900, .270, .640), (-.2920, .310, .690), vs[0] + V((-.008, -.012, -.002)), vs[0] - N1_.normalized() * .010], .0040))
    CV = V((-.190, .358, .760)); part('in_vtcs_check', lathe([(-.0230, .0012), (-.0230, .0028), (-.0080, .0028), (-.0060, .0095), (-.0020, .0110), (.0030, .0110), (.0060, .0095), (.0080, .0028), (.0230, .0028), (.0230, .0012), (.0065, .0012), (.0048, .0082), (-.0048, .0082), (-.0065, .0012)], CV, (-.9, .1, -.1), 28, 'white_plastic', closed=True))
    cd = V((-.9, .1, -.1)).normalized(); part('in_hose_vtcs_supply', vh([nend('boost', .0) + V((.0130, .0060, .0050)), nend('boost', .0) + V((.0185, .0080, .0045)), (-.1455, .3170, .7490), (-.1490, .3380, .7560), CV - cd * .026, CV - cd * .0085], .0040), vh([CV + cd * .0085, CV + cd * .026, (-.240, .3665, .7540), (-.262, .3800, .7440), (-.272, .3860, .7340), vs[1] + V((-.004, .012, .006)), vs[1] - V((-.3, .9, .3)).normalized() * .010], .0040), barb(nend('boost', .0) + V((.0050, .0040, .0055)), (1, .2, 0), .0026, .013, 'zinc'))
TWA, TWB = V((TX + .046, -.0575, TZ - .080)), V((TX - .054, -.060, TZ - .080))              # coolant pipes of the throttle body: from the thermostat housing, to the oil cooler
part('in_hose_water_in', big([TWA + Z * .012, TWA + V((0, 0, -.012)), (-.151, -.060, .590), (-.142, -.030, .574), (-.114, .060, .5560), (-.096, .150, .5495), *([(-.096, .300, .5495), (-.097, .385, .5590), (-.095, .428, .5740), (-.084, .4500, .5870)] if N1 else [(-.106, .300, .5450), (-.1155, .370, .5480), (-.1165, .404, .5620), (-.1085, .4240, .5830), (-.0950, .4360, .5940), (-.0820, .4470, .5960)]), (-.070, .4500, .5900), (-.066, .4400, .5900), (-.066, .4320, .5900)], .0076), clip(TWA + Z * .004, Z, .0076, (-1, 0, 0)), clip((-.066, .4365, .590), Y, .0076, Z), cyl((-.066, .4240, .590), (-.066, .4440, .590), .0046, 'cast_alu', 16, bevel=.0006), cyl((-.066, .4240, .590), (-.066, .4285, .590), .0085, 'cast_alu', 6, bevel=.0006))
part('in_hose_water_out', big([TWB + Z * .012, TWB + V((0, 0, -.012)), (-.250, -.046, .590), (-.232, -.010, .568), (-.190, .040, .5530), (-.145, .110, .5460), (-.1265, .168, .5450), (-.1165, .1965, .5370), (-.1060, .2010, .5180), (-.1045, .1950, .4985)], .0088), clip(TWB + Z * .004, Z, .0088, (-1, 0, 0)), clip((-.1045, .1990, .5080), (0, .41, .91), .0088, (-1, 0, 0)))
ALLENG = list(PARTS); group(ALLENG, (0, EY, 0)); EN = lambda x, y, z: V((x, y + EY, z)); LIP = -.107 + EY; NC = lambda k, r=0.: nend(k, r) + Y * EY; BD = TOWER_F[1] - .010
FP = V((-.3255, .115, .5530))                                            # the body's supply pipe ends here, pointing to the front
def hose_(pid, pts, *caps):          # black plastic hose with a quick connector at each end
    part(pid, tube(path(pts, 6), .0062, 'black_plastic', 14, wall=.0012), *[ring(c, a, .0090, .0060, .021, 'black_plastic', 24, .0010) for c, a in caps])
if N1:
    fh = DC + Y * EY + DA * .0290
    hose_('in_hose_fuel_feed', [fh - DA * .006, fh + DA * .010, fh + DA * .022 + V((-.006, .003, .004)), (-.190, .296, .612), (-.240, .262, .598), (-.285, .190, .586), (-.288, .130, .566), (-.290, .085, .548), (-.3010, .064, .5380), (-.3160, .068, .5400), FP + V((.0005, -.023, -.0030)), FP - Y * .006, FP + Y * .010], (fh, DA), (FP, Y))
else:
    TE2, W1 = TIP + Y * EY, V((-.4180, .045, .6300))          # damper No. 1: on the wall of the right spring tower (place read off a drawing of 2005: estimate)
    a = X; c = W1 + X * .0035; q = 'steel_dark'; b1, b2 = c + X * .0110, c + V((.0060, .0250, .0))
    part('in_fuel_damper', plate(round_poly([(-.018, -.024), (.034, -.024), (.034, .018), (-.018, .024)], .005), .0030, W1 + X * .0017, Y, Z, [(-.0120, -.0170, .0034), (.0270, -.0170, .0034)], q, .0005), lathe([(0, .0030), (0, .0115), (.0185, .0115), (.0200, .0200), (.0250, .0200), (.0262, .0150), (.0430, .0146), (.0455, .0125), (.0455, .0030), (.0442, .0030), (.0442, .0118), (.0418, .0134), (.0252, .0138), (.0240, .0185), (.0212, .0185), (.0200, .0100), (.0015, .0100), (.0015, .0030)], c, X, 44, q, closed=True), cyl(c, c + X * .0014, .0032, q, 12), cyl(c + X * .0443, c + X * .0500, .0034, q, 12, bevel=.0005),
         tube(path([b1 + Z * .0100, b1 + Z * .0300, b1 + Z * .0600]), .0042, q, 14, wall=.0008), ring(b1 + Z * .0430, Z, .0060, .0040, .0016, q, 20, .0003), tube(path([b2 + V((0, -.0140, 0)), b2 + V((0, -.0040, .0015)), b2 + Z * .0100, b2 + Z * .0350, b2 + Z * .0680]), .0042, q, 14, wall=.0008), ring(b2 + Z * .0510, Z, .0060, .0040, .0016, q, 20, .0003), *[bolt(W1 + V((.0034, y, -.0170)), X, .006, .014, 'zinc') for y in (-.0120, .0270)])
    part('in_fuel_damper_inside', lathe([(-.0005, .0060), (-.0005, .0184), (.0004, .0184), (.0004, .0060)], c + X * .0228, X, 36, 'rubber', closed=True), cyl(c + X * .0214, c + X * .0238, .0064, 'steel', 24, bevel=.0003), spring(c + X * .0244, c + X * .0438, .0085, .0011, 4, 'steel', 8))
    B1, B2 = b1 + Z * .0560, b2 + Z * .0640
    hose_('in_hose_fuel_feed', [FP + Y * .010, FP - Y * .006, FP + V((.0005, -.023, -.0030)), (-.3160, .068, .5400), (-.3010, .064, .5380), (-.2910, .070, .5500), (-.2960, .073, .6000), (-.3140, .073, .6500), (-.3300, .070, .7020), (-.3560, .070, .7290), (-.3880, .070, .7300), B2 + Z * .024, B2 + Z * .006, B2 - Z * .008], (FP, Y), (B2, Z))
    hose_('in_hose_fuel_rail', [B1 - Z * .008, B1 + Z * .006, B1 + V((.0020, .0020, .0240)), (-.3820, .066, .7230), (-.3560, .092, .7150), (-.3360, .125, .6780), (-.3200, .170, .6320), (-.2850, .228, .6080), (-.2300, .282, .6020), (-.1800, .316, .6040), (-.1480, .3270, .6060), TE2 - Z * .018, TE2 - Z * .004, TE2 + Z * .010], (B1, Z), (TE2, Z))

# ------------------------------------------------------------------------------------------------ air box and meter (car axes)
BOX = .010                     # the box stands this much further out than it is written below. Three cars seen from above ask for 10 to 25 mm more; the spring tower under the rim leaves no room (estimate)
MX, MZ, MO = .302, .690, -.224                      # axis of the meter; MO: from the y in which b_maf is written to the car's
X0, X1, Y0, Y1 = .2360, .405, -.250, .018; XM, YM = (X0 + X1) / 2, (Y0 + Y1) / 2; YL = Y1 - Y0; XL = X1 - X0; ZF = .632            # rim of the box and height of its joint
def b_box():
    q = 'black_plastic'; r4 = lambda z, a, b, c, d, r: rrs(z, X0 + a, X1 - b, Y0 + c, Y1 - d, r)
    o = loft([r4(.5335, .022, .074, .110, .020, .018), r4(.5370, .018, .070, .100, .016, .020), r4(.5700, .012, .043, .050, .010, .020), r4(.5950, .008, .012, .014, .007, .016), r4(ZF - .004, .004, .004, .004, .004, .014)], q)
    i = loft([r4(.5365, .022, .074, .110, .020, .016), r4(.5410, .0205, .0715, .101, .0185, .018), r4(.5720, .0148, .0458, .052, .0128, .018), r4(.5960, .0108, .0148, .017, .0098, .014), r4(ZF + .02, .0066, .0066, .0066, .0066, .012)], q)
    IL = V((X1 - .010, -.120, .5930)); ov = lambda d, k: [(IL.x + d, IL.y + a, IL.z + b) for a, b in rr(.074 * k, .050 * k, .0245 * k, 6)]            # oval mouth on the wing side
    nk = lambda d: box((.2425 - BOX + d / 2, -.140, .5565 + d / 2), (.125 + d, .130 + 2 * d, .113 + d), q, .009 + d, 3)            # hollow in the lower inner edge: the lower radiator hose passes there
    cut(o, nk(0)); cut(i, nk(.0026)); cut(o, [i, loft([ov(-.06, .92), ov(.06, .92)], q)])
    e = [plate(rr(XL + .010, YL + .010, .014), .0060, (XM, YM, ZF - .003), X, Y, [rr(XL - .012, YL - .012, .010)], q, .0008), loft([ov(-.012, 1.), ov(.030, 1.), ov(.030, .93), ov(-.012, .93)], q, 'inlet', closed=True)]
    for k in range(9): y = Y0 + .034 + k * .0265; e += [box((X0 + .0035, y, ZF - (.0110 if -.212 < y < -.068 else .024)), (.0060, .0030, .011 if -.212 < y < -.068 else .036), q, .0006, 1)] + ([box((X1 - .0035, y, ZF - .022), (.0070, .0030, .032), q, .0006, 1)] if abs(y - IL.y) > .045 else [])
    for k in range(5): e.append(box((X0 + .034 + k * .029, Y0 + .0035, ZF - .020), (.0030, .0070, .028), q, .0006, 1))
    F1, F2 = V((X1 + .016, Y0 + .038, .5640)), V((X0 + .026, Y1 + .040, .5640))                 # two feet with rubbers: in front on the wing side, behind on the engine side
    e += [plate(rr(.034, .034, .008), .005, F1, X, Y, [(0, 0, .0085)], q, .0008), plate(round_poly([(0, 0), (.032, 0), (.032, -.004), (.010, -.052), (0, -.056)], .003), .026, (X1 - .010, F1.y, .6240), X, Z, (), q, .001), plate(rr(.034, .036, .008), .005, F2, X, Y, [(0, 0, .0085)], q, .0008), *[plate(round_poly([(-.050, .046), (-.044, .050), (.016, .0025), (.016, -.0025), (-.020, -.0025)], .001), .003, F2 + X * k * .015, Y, Z, (), q, .0004) for k in (-1, 1)]]
    part('in_box_lower', o, *e); rb = []
    for p in (F1, F2): rb += [lathe([(-.007, .004), (-.007, .012), (-.003, .012), (-.0028, .0083), (.0028, .0083), (.003, .012), (.007, .012), (.007, .004)], p, Z, 24, 'rubber', closed=True), bolt(p + Z * .0080, Z, .008, .030), ring(p + Z * .0073, Z, .0125, .0042, .0014, 'zinc', 24, .0003)]
    part('in_box_mounts', *rb)
    n = 44; vs, fs = [], []
    for k in range(2 * n + 1): y = Y0 + .0175 + (YL - .035) * k / (2 * n); z = ZF + (.0060 if k % 2 else -.0095); vs += [(X0 + .013, y, z), (X1 - .013, y, z)]
    for k in range(2 * n): fs.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    pl = new('pleat', vs, fs, 'white_plastic'); mod(pl, 'SOLIDIFY', thickness=.0008)
    part('in_box_filter', pl, plate(rr(XL - .0135, YL - .0135, .010), .0085, (XM, YM, ZF + .0010), X, Y, [rr(XL - .029, YL - .037, .006)], 'gasket', .0015), plate(rr(XL - .021, YL - .029, .006), .0160, (XM, YM, ZF - .0020), X, Y, [rr(XL - .027, YL - .035, .005)], 'white_plastic', .0003), *[box((x, YM, ZF + .0057), (.0025, YL - .036, .0016), 'gasket', .0004) for x in (X0 + .055, X0 + .129)])
    DF = -.1400                                                                                   # front of the dome
    dm = lambda w: [rrs(ZF + (.006 if not w else -.02), X0 + .003 + w, X1 - .003 - w, DF + w, Y1 - .003 - w, .018), rrs(.690, X0 + .009 + w, X1 - .010 - w, DF + .002 + w, Y1 - .009 - w, .020), rrs(.7205 - w * .4, X0 + .013 + w, X1 - .015 - w, DF + .004 + w, Y1 - .014 - w, .024), rrs(.7350 - w * .8, X0 + .021 + w, X1 - .024 - w, DF + .010 + w, Y1 - .023 - w, .026), rrs(.7420 - w, X0 + .036 + w, X1 - .040 - w, DF + .022 + w, Y1 - .038 - w, .024)]
    lo = lambda w: [rrs(ZF + (.002 if not w else -.02), X0 + .002 + w, X1 - .002 - w, Y0 + .002 + w, Y1 - .003 - w, .014), rrs(ZF + .020 - w * .2, X0 + .007 + w, X1 - .007 - w, Y0 + .007 + w, Y1 - .009 - w, .016), rrs(ZF + .0245 - w, X0 + .012 + w, X1 - .012 - w, Y0 + .012 + w, Y1 - .013 - w, .014)]
    sh = lambda w: [rrs(ZF + (.004 if not w else -.02), .352 + w, X1 - .003 - w, Y0 + .012 + w, -.090, .012), rrs(.6780, .354 + w, X1 - .009 - w, Y0 + .018 + w, -.090, .014), rrs(.6900 - w, .360 + w, X1 - .016 - w, Y0 + .026 + w, -.090, .012)]      # shoulder beside the meter
    s = cast([loft(dm(0), q), loft(lo(0), q), loft(sh(0), q), cyl((MX, DF - .008, MZ), (MX, DF + .014, MZ), .0480, seg=48), box((X0 + .040, -.171, ZF + .022), (.034, .052, .024), bevel=.003)], .0021, 3, 19000, q)
    cut(s, [loft(dm(.0028), q), loft(lo(.0028), q), loft(sh(.0028), q), cyl((MX, -.40, MZ), (MX, DF - .0095, MZ), .0465, seg=48), cyl((MX, DF - .03, MZ), (MX, DF + .03, MZ), .0440, seg=48)] + [cyl((X0 + .010, y + MO, .650), (X0 + .036, y + MO, .650), .0032, seg=12) for y in (.034, .066)] + [cyl((X1 - .035, -.052, .690), (X1 + .01, -.052, .690), .0072, seg=20), box((MX, MO + .053, .7420), (.0712, .0592, .0210), bevel=.001)])
    e = [plate(rr(XL + .012, YL + .012, .014), .0050, (XM, YM, ZF + .0045), X, Y, [rr(XL - .012, YL - .012, .010)], q, .0008)]
    for k in range(12): y = Y0 + .018 + k * .0208; e += [plate(round_poly([(0, 0), (.0095, 0), (0, .034)], .0008), .0022, (X0 + .0015 if k > 5 else X0 + .003, y, ZF + .006), -X, Z, (), q, .0003), plate(round_poly([(0, 0), (.0095, 0), (0, .034)], .0008), .0022, (X1 - .0050, y, ZF + .006), X, Z, (), q, .0003)]
    for x, y, dx, dy in ((X0 - .004, Y0 + .060, 1, 0), (X0 - .004, Y1 - .060, 1, 0), (X1 + .004, Y0 + .100, -1, 0), (X1 + .004, Y1 - .060, -1, 0), (XM, Y0 - .004, 0, 1)):     # spring clips over the joint
        a = V((dy, dx, 0)); a = V((abs(a.x), abs(a.y), 0)); i_ = V((dx, dy, 0)); e.append(plate(rr(.016, .024, .002), .0010, V((x, y, ZF)) - i_ * .0012, a, Z, (), 'steel', .0002)); e += [box(V((x, y, ZF + s_ * .0118)) + i_ * .0020, (.0070 if dx else .016, .0070 if dy else .016, .0010), 'steel', .0002, 1) for s_ in (-1, 1)]
    part('in_box_lid', s, *e, text('BP4W', (.383, -.215, .6903), .010, Y, -X, .0004, q))
    c = V((X1 - .014, -.052, .690)); part('in_iat', lathe([(-.034, 0), (-.034, .0030), (-.030, .0046), (-.006, .0050), (-.004, .0066), (.004, .0068), (.0045, .0110), (.007, .0110), (.0075, .0088), (.016, .0088), (.016, 0)], c + X * .002, X, 28, q), ring(c + X * .0050, X, .0105, .0069, .0024, 'rubber', 28, .0008), sock(c + X * .0170, X, Z, 2, .0185, .0140, .020))
ib = set(PARTS); b_box()
base("def b_maf():", "b_maf()\n", ("text('B6BF', (MX, .064, z0 + .0190), .009, X, Y, .0004, q), text('197400-0030', (MX, .050, z0 + .0190), .0055, X, Y, .0004, q), ", "plate(round_poly([(0, .011), (-.0115, -.008), (.0115, -.008)], .001), .0004, (MX, .058, z0 + .0191), X, Y, [round_poly([(0, .0075), (-.0082, -.006), (.0082, -.006)], .0006)], q, .0001), "), ("box((MX, .053, z0 + .0095), (.064, .052, .019)", "box((MX, .053, z0 + .0095), (.070, .058, .019)"), ("(.059, .047, .024)", "(.065, .053, .024)"),
     (".2485", "MX - .0445 - .0"), (".2660", "MX - .0270"), (".2492", "MX - .0438"), (".2483", "MX - .0447"), ("(MX - .031, .053, z0 + .009), (-1, 0, 0), Z, 5, .034", "(MX - .034, .053, z0 + .009), (-1, 0, 0), Z, 3, .028"), ("for k in range(5)]\n    part('in_maf_board'", "for k in (1, 2, 3)]\n    part('in_maf_board'"))
i0 = set(PARTS); b_maf(); PARTS.pop('in_maf_iat', None); group([k for k in PARTS if k not in i0], (0, MO, 0)); MY = MO - .012
group([k for k in PARTS if k not in ib], (BOX, 0, 0)); MX += BOX
def b_duct():
    P = smooth_path([(.409 + BOX, -.120, .593), (.427 + BOX, -.1195, .5945), (.453, -.118, .606), (.466, -.116, .634), (.479, -.115, .664), (.505, -.115, .682), (.534, -.116, .676), (.557, -.117, .653), (.570, -.118, .626), (.578, -.118, .602)], 6)
    f = lambda t: clamp(t / .45); d = sweep(P, lambda t: (.0400 - .0045 * f(t) + .0065 * clamp((t - .90) / .10) ** 2, .0278 + .0075 * f(t) + .0065 * clamp((t - .90) / .10) ** 2, 3.6 - 1.6 * f(t)), Y, 'black_plastic', .0026, 40)
    tb = V((.580, -.172, .655)); part('in_duct', d, plate(rr(.032, .032, .012), .006, tb, X, Y, [(0, 0, .0085)], 'black_plastic', .001), box(tb + V((-.010, .027, -.003)), (.024, .034, .007), 'black_plastic', .002), ring(tb, Z, .0083, .0045, .0110, 'zinc_yellow', 24, .0004), bolt(tb + Z * .0060, Z, .006, .022))
b_duct()

# ------------------------------------------------------------------------------------------------ air hose in front of the engine
CY, CZ = -.298, .694
def b_xover():
    q = 'black_plastic'; P = smooth_path([(MX, MY + .024, MZ), (MX, MY + .002, MZ), (MX, MY - .010, MZ), (.3045, -.2660, .6905), (.2850, -.2860, .6915), (.2540, -.2965, .6925), (.2150, -.2985, .693), (.1700, CY, CZ), (.1250, CY, CZ), (.0600, CY, CZ), (-.0600, CY, CZ), (-.1250, -.2965, .695), (-.1640, -.2885, .6965), (-.1900, -.2700, .698), (TX, -.2470, .7000), (TX, LIP + .004, TZ), (TX, LIP + .0185, TZ)], 8)
    S = [0.]
    for a, b in zip(P, P[1:]): S.append(S[-1] + (b - a).length)
    N = 420; pts = []; k = 0
    for i in range(N + 1):
        s = S[-1] * i / N
        while k < len(S) - 2 and S[k + 1] < s: k += 1
        pts.append(P[k].lerp(P[k + 1], (s - S[k]) / (S[k + 1] - S[k])))
    sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(clamp((v - a) / (b - a)))
    def rad(i):
        p = pts[i]; s = S[-1] * i / N; r = .0412 - .0048 * sm(.030, .075, s) - .0052 * sm(.215, .140, p.x) * (p.y < -.28) - .0006 * sm(S[-1] - .085, S[-1] - .030, s) * (p.x < -.1)
        if .138 < p.x < .212 and p.y < -.28: r += .0068 * (1 - math.cos((p.x - .138) / .074 * TAU * 5.0)) * .5
        return r
    R = [rad(i) for i in range(N + 1)]; R = [R[0], *[(a + b + c) / 3 for a, b, c in zip(R, R[1:], R[2:])], R[-1]]
    m = tube(pts, R, q, 48, wall=.0030); np_ = V((-.002, CY + .030, CZ + .010)); nd = V((0, .82, .57)).normalized()
    e = [cyl(np_ - nd * .004, np_ + nd * .006, .0125, q, 28, bevel=.0015), lathe([(0, .0062), (0, .0084), (.018, .0084), (.0195, .0095), (.0215, .0095), (.025, .0080), (.025, .0062)], np_ + nd * .004, nd, 28, q, closed=True), cyl(V((.044, CY + .0285, CZ + .006)), V((.044, CY + .0420, CZ + .012)), .0180, q, 36, bevel=.003)]
    part('in_xover', m, *e); part('in_xover_clamp_maf', screwclamp((MX, MY + .014, MZ), Y, .0416, (-.7, 0, .6), .013)); part('in_xover_clamp_tb', screwclamp((TX, LIP + .0115, TZ), Y, .0360, (-.6, 0, .8), .011, 'steel_dark')); return np_ + nd * .029, nd
if TC: ft = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intake_turbo.py'); exec(compile(open(ft).read(), ft, 'exec'))
else: BN, BND = b_xover()
if not N1 and not TC:          # ribbed box under the hose: takes the hum out of the intake noise
    RX, RY, RZ = .023, -.312, .6305; q_ = 'black_plastic'
    o = cast([box((RX, RY, RZ), (.150, .062, .060), bevel=.010), box((RX - .020, RY + .004, RZ + .034), (.044, .042, .020), bevel=.006)], .0022, 4, 7000, q_); cut(o, [box((RX, RY, RZ), (.144, .056, .054), bevel=.008), box((RX - .020, RY + .004, RZ + .035), (.036, .034, .030), bevel=.004)])
    part('in_resonator', o, *[box((RX - .060 + k * .0150, RY - .0305, RZ - .002), (.0030, .006, .052), q_, .0012, 1) for k in range(9)], *[box((RX - .060 + k * .0150, RY, RZ - .0295), (.0030, .052, .0045), q_, .0012, 1) for k in range(9)])
if not TC: part('in_hose_breather', big([(.114, -.024, .738), (.131, -.024, .738), (.1455, -.0290, .738), (.1555, -.050, .737), (.1590, -.090, .735), (.1580, -.140, .731), *([(.1560, -.178, .729), (.1400, -.2035, .727), (.110, -.2110, .724), (.070, -.2130, .722)] if N1 else [(.1560, -.178, .729), (.1400, -.2035, .727), (.110, -.2110, .724), (.070, -.2130, .722)]), (.025, -.214, .721), BN + BND * .012 + V((.004, .002, .002)), BN + BND * .002, BN - BND * .012], .0094, 6), clip((.126, -.024, .738), X, .0094, Z), clip(BN - BND * .006, BND, .0094, X))

# ------------------------------------------------------------------------------------------------ catch tank, purge valve, pressure sensor with its valve: right side of the bay
CN = V((-.392, -.110, 0))
def b_can():
    prof = [(.548, .0036), (.548, .0310), (.550, .0350), (.555, .0370), (.655, .0370), (.657, .0385), (.662, .0385), (.664, .0370), (.676, .0360), (.683, .0320), (.686, .0240), (.6865, .0036), (.6850, .0036), (.6845, .0232), (.6818, .0306), (.6752, .0344), (.6630, .0353), (.5560, .0353), (.5515, .0338), (.5496, .0300), (.5495, .0036)]
    A, B = CN + V((-.013, .004, .6860)), CN + V((.013, -.006, .6860))
    part('in_catch_tank', lathe(prof, CN, Z, 64, 'black_plastic_gloss', closed=True), cyl(CN + Z * .5485, CN + Z * .5497, .0045, 'black_plastic', 20), cyl(CN + Z * .6850, CN + Z * .6864, .0045, 'black_plastic', 20), *[lathe([(-.001, .0032), (-.001, .0046), (.014, .0046), (.015, .0054), (.017, .0054), (.020, .0044), (.020, .0032)], p, Z, 20, 'black_plastic', closed=True) for p in (A, B)])
    part('in_catch_tank_bracket', ring(CN + Z * .610, Z, .0388, .0371, .016, 'steel_dark', 48, .0003), plate(rr(.050, .092, .005), .0022, CN + V((-.0410, .010, .5890)), Y, Z, (), 'steel_dark', .0005), box(CN + V((-.0620, .020, .5450)), (.044, .030, .0022), 'steel_dark', .0004), bolt(CN + V((-.0640, .020, .5461)), Z, .006, .012)); return A, B
CA, CC = b_can()
BR = V((-.5575, .020, .7215))                                                                      # bracket on the inside of the wing beside the spring tower
part('in_sol_bracket', plate(round_poly([(-.060, -.0225), (.060, -.0225), (.060, .026), (-.060, .026)], .003), .0020, BR + X * -.022, Y, Z, (), 'zinc_yellow', .0004), plate(rr(.120, .024, .003), .0020, BR + V((-.0325, 0, -.0143)), Y, V((.838, 0, -.545)), [(.050, 0, .0034), (-.050, 0, .0034)], 'zinc_yellow', .0004), box(BR + V((-.010, .035, .0250)), (.024, .046, .0020), 'zinc_yellow', .0004), *[bolt(BR + V((-.0325, y, -.0143)) + V((.545, 0, .838)) * .0012, V((.545, 0, .838)), .006, .012) for y in (-.050, .050)])
PG = solenoid('in_purge', BR + V((-.004, -.036, .002)), Z, V((1, .1, 0)), [(.35, -1, 0), (-.55, -.85, .1)], 1.10); S1 = solenoid('in_boost_solenoid', BR + V((-.004, .000, .002)), Z, V((1, 0, 0)), [(.25, -.6, .75), (.85, -.1, .5)], .95)
if not N1: part('in_vtcs_switch', cyl(BR + V((-.004, .034, -.006)), BR + V((.012, .034, -.006)), .0135, 'black_plastic', 32, bevel=.002), barb(BR + V((.011, .034, -.006)), X, .0026, .014, 'black_plastic'), sock(BR + V((-.001, .0465, -.006)), Y, X, 2, .0165, .0120, .016), plate(rr(.030, .030, .003), .0018, BR + V((-.0135, .034, -.006)), Y, Z, (), 'zinc_yellow', .0004))
def b_boost():
    c = BR + V((-.008, .036, .038)); q = 'black_plastic'
    part('in_boost_sensor', box(c, (.022, .046, .022), q, .003), box(c + Z * .0125 + X * .002, (.016, .018, .008), q, .002), plate(rr(.018, .010, .0008), .0003, c + X * .0112 + Z * .002, Y, Z, (), 'zinc', .0001), barb(c + V((.010, -.014, -.004)), X, .0026, .0150, q), sock(c + V((.010, .010, .000)), X, Z, 3, .0205, .0145, .020)); return c + V((.022, -.014, -.004))
BT = b_boost()
dr = V((-.05, -1, .1)).normalized(); d0 = V((.35, -1, 0)).normalized()
part('in_hose_purge_tank', big([PG[0] - d0 * .010, PG[0] + d0 * .010, (-.528, -.070, .727), (-.490, -.092, .727), (-.440, -.104, .7200), CA + V((-.004, .000, .0275)), CA + Z * .018, CA + Z * .006], .0066, 6, .0022), clip(CA + Z * .011, Z, .0066, (-1, 0, 0)))
if not TC: part('in_hose_purge_manifold', vh([PG[1] - dr * .010, PG[1] + dr * .010, (-.540, -.085, .7320), (-.480, -.140, .7200), (-.400, -.175, .6950), (-.330, -.160, .7000), (-.292, -.128, .7230), (-.262, -.134, .7520), (-.215, -.142, .7580), (-.170, -.140, .7600), (-.146, -.126, .7640), NC('purge', .032) + V((.002, .000, -.001)), NC('purge', .018), NC('purge', .006)], .0042))
else:                          # a one-way valve in the hose keeps the pressure of the charge air out of the canister
    CV = V((-.365, -.1675, .6975)); cd = V((.070, .015, .005)).normalized()
    part('in_purge_check', lathe([(-.0230, .0012), (-.0230, .0028), (-.0080, .0028), (-.0060, .0095), (-.0020, .0110), (.0030, .0110), (.0060, .0095), (.0080, .0028), (.0230, .0028), (.0230, .0012), (.0065, .0012), (.0048, .0082), (-.0048, .0082), (-.0065, .0012)], CV, cd, 28, 'white_plastic', closed=True))
    part('in_hose_purge_manifold', vh([PG[1] - dr * .010, PG[1] + dr * .010, (-.540, -.085, .7320), (-.480, -.140, .7200), CV - cd * .036, CV - cd * .022, CV - cd * .0085], .0042), vh([CV + cd * .0085, CV + cd * .022, CV + cd * .036, (-.292, -.128, .7230), (-.262, -.134, .7520), (-.215, -.142, .7580), (-.170, -.140, .7600), (-.146, -.126, .7640), NC('purge', .032) + V((.002, .000, -.001)), NC('purge', .018), NC('purge', .006)], .0042))
part('in_hose_tank_vapour', big([CC + Z * .006, CC + Z * .018, CC + V((.012, .000, .030)), CC + V((.044, .010, .018)), CC + V((.060, .030, -.040)), CC + V((.060, .055, -.095)), (-.330, -.030, .5750), (-.337, .030, .5700)], .0066, 6, .0022), clip(CC + Z * .011, Z, .0066, (1, 0, 0)))
part('in_hose_boost', vh([S1[1] - V((.85, -.1, .5)).normalized() * .010, S1[1] + V((.012, .002, .006)), BT + V((.012, -.006, -.004)), BT + V((.010, 0, 0)), BT - X * .006], .0036), vh([S1[0] - V((.25, -.6, .75)).normalized() * .010, S1[0] + V((.008, -.010, .008)), (-.500, -.010, .7540), (-.420, -.015, .7500), (-.350, -.010, .7420), (-.318, .015, .7360), (-.297, .060, .7340), (-.283, .108, .7380), (-.2700, .135, .7350), (-.2625, .135, .7245), (-.2580, .135, .7185)], .0036), barb(V((-.2525, .135, .7110)), V((-.6, 0, .8)), .0026, .017))
# The photos solved again on the bolts of the wide cam cover (half distance 116 mm; towers then come out within 6 mm): the intake side stands further out than drawn above, 2 mm at the
# rear nipples, 9 mm at the middle, 20 mm at the throttle (x -.224; a photo of a turbo car from above gives -.233, +-8). Rail, injectors and head face stay; pieces on the body stay.
def outward():
    dy = lambda y: -max(0., .002 + .054 * (.183 - max(y, -.150))) * clamp((.222 - y) / .03); sm = lambda t: t * t * (3 - 2 * t)
    fx = lambda x, a=-.108, w=.038, e=-.340, v=.030: sm(clamp((a - x) / w)) if x > -.250 else clamp((x - e) / v)
    whole = ('in_tb_', 'in_bac_', 'in_tps', 'in_xover_clamp_tb'); near = ('in_cable_bracket', 'in_vics_can', 'in_vics_diaphragm', 'in_vics_spring', 'in_vtcs_can', 'in_vtcs_diaphragm', 'in_vtcs_spring', 'in_vtcs_delay', 'in_chamber_stay', 'in_iat')
    stay = ('in_inj', 'in_rail', 'in_fuel', 'in_hose_fuel', 'in_coil', 'in_lead', 'in_box', 'in_maf', 'in_duct', 'in_purge', 'in_catch', 'in_boost', 'in_sol_bracket', 'in_vtcs_switch', 'in_turbo', 'in_wastegate', 'in_oil', 'in_ic', 'in_air_pipe_1', 'in_air_pipe_2', 'in_air_pipe_3', 'in_air_pipe_4', 'in_air_pipe_5', 'in_air_hose_7', 'in_hose_wastegate', 'in_hose_breather', 'in_hose_oil', 'in_hose_tank_vapour')
    low = ('in_air_clamps', 'in_air_hose_8'); done = []
    for k, o in PARTS.items():
        if k.startswith(stay): continue
        if o.data.users > 1: o.data = o.data.copy()
        W = o.matrix_world.copy(); I = W.inverted(); P = [W @ v.co for v in o.data.vertices]; lo, hi = min(p.x for p in P), max(p.x for p in P)
        if lo > -.108: continue
        if k.startswith(whole) or k in ('in_air_pipe_6', 'in_iat2'): f = lambda p: dy(-.150)
        elif k.startswith(near): c = sum(P, V((0, 0, 0))) / len(P); d = dy(c.y); f = lambda p, d=d: d
        elif k in low: f = lambda p: dy(p.y) * fx(p.x, e=-.372, v=.057) * (p.z > .60)
        else: f = lambda p: dy(p.y) * fx(p.x)
        for v, p in zip(o.data.vertices, P): v.co = I @ (p + X * f(p))
        o.data.update(); done.append(k)
    print('outward', len(done), ' '.join(done))
outward()
export('intake')
