"""Cylinder block of the second generation (exports system `block`): the 1996-97 block of block.py with other pistons.
Compression 9.5 (1999-2000) and 10.0 (2001-05) instead of 9.0: a pad in the middle of the crown, between the valve pockets, takes the room away. Mazda prints the ratios but not the shape of the crowns:
the volume of the pad is worked out, its outline is an estimate (it has to clear the sloped roof of the chamber and the plug)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, 'block.py')).read()
SRC = '\n'.join(l for l in SRC.split('\n') if 'block_nb.py' not in l)
def swap(a, b, n=1):
    global SRC; assert SRC.count(a) == n, (a[:70], SRC.count(a)); SRC = SRC.replace(a, b)
NBY = int(os.environ['CAR_YEAR']); TURBO = os.environ.get('CAR_TURBO') == '1'; RATIO = 9.5 if NBY < 2001 or TURBO else 10.0
if TURBO:                                                                      # 2004-05: oil cooler with more plates (8 mm taller, an estimate) and the holes for the turbocharger, places settled with `intake` (estimates)
    swap("C = 0 if B6 else .0290 ", "C = .0370 ")
    swap("(.0215, .0412), (.0232, .0400), (.0240, .0372), (C - .0006, .0365), (C, .0355), (C, .0235), (C - .0010, .0225), (.0225, .0220), (.0215, .0130), (.0205, .0118),", "(.0295, .0412), (.0312, .0400), (.0320, .0372), (C - .0006, .0365), (C, .0355), (C, .0235), (C - .0010, .0225), (.0305, .0220), (.0295, .0130), (.0285, .0118),")
    swap("*[cyl(q(.0212, .0170, TAU * k / 6), q(.0240, .0170, TAU * k / 6)", "*[cyl(q(.0292, .0170, TAU * k / 6), q(.0320, .0170, TAU * k / 6)")
    swap("    AB = [] if B6 else", "    for x, y, z, r in ((.054, .2125, .5205, .0105), (.058, .360, .450, .0130), (.097, .285, .3895, .0115)): c.add(s_cyl((x - .020, y, z - ZC), (x, y, z - ZC), r, .001), .004)          # oil feed, coolant back, bracket\n    AB = [] if B6 else")
    swap("for y, z in AB]\n    T += [cyl(w(x, REAR_Y", "for y, z in AB] + [cyl(V((x - d, y, z)), V((x + .02, y, z)), r, 'steel', 16) for x, y, z, r, d in ((.054, .2125, .5205, .0035, .014), (.058, .360, .450, .0060, .012), (.097, .285, .3895, .0044, .014))]\n    T += [cyl(w(x, REAR_Y")
    swap("    o = c.mesh('pan', 'cast_alu', 23000); T = [", "    for x, y, z, r in ((.087, .180, .2965, .0150), (.086, .370, .285, .0125)): c.add(s_cyl((x - .012, y, z - ZC), (x, y, z - ZC), r, .001), .004)          # oil back from the turbo and from the separator\n    o = c.mesh('pan', 'cast_alu', 23000); T = [cyl(V((.055, .180, .2965)), V((.12, .180, .2965)), .0080, 'steel', 20), cyl(V((.055, .370, .285)), V((.12, .370, .285)), .0060, 'steel', 20), ")
swap("    T += [cyl(q(0, y, top - .0011), q(0, y, top + .01), .0125, 'mach_alu', 48)]", "    T += []")                       # no dish
swap("    bcut(o, T)\n    part('bk_piston_1', o, text('F', q(0, y - .0335 * K, top + .0001)", "    bcut(o, T); o, RISE = crown_pad(o, q, y, top)\n    part('bk_piston_1', o, text('F', q(0, y - .0335 * K, top + RISE + .0001)")
swap("RIGID = False                                                              # pieces", '''def crown_pad(o, q, y, top):
    """Raised middle of the crown: as much volume as the higher compression asks for, less the dish that is gone."""
    vh = math.pi / 4 * BORE ** 2 * STROKE; need = vh / 8 - vh / (RATIO - 1) - math.pi * .0125 ** 2 * .0011
    x0, r0 = .0262, .0350; a0 = math.acos(x0 / r0); ol = [(r0 * math.cos(a), r0 * math.sin(a)) for a in np.linspace(a0, math.pi - a0, 25)] + [(-r0 * math.cos(a), -r0 * math.sin(a)) for a in np.linspace(a0, math.pi - a0, 25)]
    def pad(h, foot=0):
        S = [[q(x * k, y + v * k, top + z) for x, v in ol] for z, k in ((-foot, 1), (h * .35, 1), (h * .8, .975), (h, .945))]; p = loft(S, 'cast_alu'); T = []
        for sx, rv in ((-1, .0172), (1, .0148)):
            for sy in (-1, 1): a = V((sx * math.sin(math.radians(25)), 0, math.cos(math.radians(25)))); c = q(sx * .0185, y + sy * (.0185 if sx < 0 else .0172), top - .0004); T.append(cyl(c - a * .0016, c + a * .03, rv + .0002, 'mach_alu', 48))
        bcut(p, T); return p
    lo, hi = .0005, .0090
    for _ in range(9):
        m = (lo + hi) / 2; p = pad(m); v = abs(volume(p)); bpy.data.objects.remove(p); lo, hi = (m, hi) if v < need else (lo, m)
    print(f'crown pad: {need * 1e6:.2f} cm3, {m * 1e3:.2f} mm high'); p = pad(m, .0006); bcut(o, [p], 'UNION'); return o, m
RIGID = False                                                              # pieces''')
if NBY >= 2001:                                                                # support plate under the main caps instead of the baffle
    swap("        part(f'bk_main_cap_{n}', o, ", "        if n < 5: o = join([o, *[tb for s in (-1, 1) for tb in [boss_tube(w(s * PX, y, -.0415), w(s * PX, y, PZ + .0007))]]], 'cap')\n        part(f'bk_main_cap_{n}', o, ")
    if not TURBO: swap("    c.add(s_cyl((-.060, .212, .116), (-.092, .212, .116), .0135, .001), .006)", "    c.add(s_cyl((-.056, .226, .140), (-.0775, .226, .140), .0120, .001), .006); c.add(s_cap((-.064, .226, .140), (-.066, .226, .072), .0095), .006); c.add(s_cyl((-.060, .212, .116), (-.092, .212, .116), .0135, .001), .006)")          # seat of the oil pipe to the variable cam, ridge with its passage
    if not TURBO: swap("    T += [cyl(w(-.10, .212, .116), w(-.076, .212, .116), .0048, 'steel', 14)", "    T += [cyl(w(-.10, .226, .140), w(-.064, .226, .140), .0059, 'steel', 16), cyl(w(-.067, .226, .140), w(-.076, .226, .068), .003, 'steel', 12)]\n    T += [cyl(w(-.10, .212, .116), w(-.076, .212, .116), .0048, 'steel', 14)")
    swap("@group\ndef mains():", """PX, PZ = .0155, -.0560                                                       # threads for the plate: way from the middle, height of the plate at the caps
def boss_tube(a, b): return ring((a + b) / 2, (0, 0, 1), .0072, .0034, abs(a.z - b.z), 'cast_iron', 24, .0004)
@group
def mains():""")
    i = SRC.index("    # baffle: pressed sheet, trough"); j = SRC.index("    # pick-up: flange at the pump")
    SRC = SRC[:i] + """    # support plate: pressed sheet, trough under the crank; at caps 2 and 4 a deep narrow pocket reaches up to the cap, where two bolts hold it
    R = .0838; y0, y1 = .0440, .3890; pock = (MAIN_Y[1], MAIN_Y[3]); ys = sorted({y0, y1} | {b + d for b in pock for d in (-.0104, -.0092, .0092, .0104)} | {y0 + (y1 - y0) * k / 14 for k in range(15) if min(abs(y0 + (y1 - y0) * k / 14 - b) for b in pock) > .013})
    a0 = math.degrees(math.asin(.0150 / R)); xs = (-.0445, -.0425, 0, .0425, .0445); an = sorted({math.radians(180 + a0 + (180 - 2 * a0) * k / 40) for k in range(41)} | {math.radians(270) + math.asin(x / R) for x in xs}); rows = []
    def z_(x, z, y):
        k = max(0, min(1, max((.0104 - abs(y - b)) / .0012 for b in pock))) * max(0, min(1, (.0445 - abs(x)) / .0020)); return z + (max(z, PZ) - z) * k
    for y in ys: rows.append([w(-.0975, y, RAIL - .0007), w(-.0835, y, RAIL - .0007)] + [w(math.cos(a) * R, y, z_(math.cos(a) * R, math.sin(a) * R - .0002, y)) for a in an[1:-1]] + [w(.0835, y, RAIL - .0007), w(.0975, y, RAIL - .0007)])
    o = sheet(rows, 0, 'zinc_yellow', subdiv=0); mod(o, 'SOLIDIFY', thickness=.0012, offset=0); apply(o); fix_normals(o); T = []
    for k, y in enumerate([(a + b) / 2 for a, b in zip(MAIN_Y[:4], MAIN_Y[1:])] + [MAIN_Y[3] + .030]):                                                     # large openings on the left, small ones on the right in front
        for s, big in ((1, 1), (-1, k > 1)):
            a = math.radians(270) + s * (.55 if big else .68); d = V((math.cos(a), 0, math.sin(a))); rr = .0100 if big else .0065
            T += [cyl(w(0, y + e, 0) + d * .06, w(0, y + e, 0) + d * .11, rr, 'zinc_yellow', 24) for e in ((-.0045, .0045) if big else (0,))]
    T += [cyl(w(s * PX, y, -.1), w(s * PX, y, -.04), .0042, 'zinc_yellow', 20) for s in (-1, 1) for y in MAIN_Y[1:4]] + [cyl(w(s * .0905, y, -.03), w(s * .0905, y, .0), .0035, 'zinc_yellow', 12) for s in (-1, 1) for y in PAN_BOLT_Y]
    T.append(box(w(.0560, .345, -.0640), (.018, .026, .030), 'zinc_yellow', .003))                                       # opening for the dipstick
    bcut(o, T); sx, sy = .010, .2570; part('bk_support_plate', o, *[cbox((min(s * .0835, s * .0975), .0205, RAIL - .0013), (max(s * .0835, s * .0975), .0445, RAIL - .0001), 'zinc_yellow', .0002) for s in (-1, 1)], cyl(w(sx, sy, -.0815), w(sx, sy, -.0945), .0030, 'zinc_yellow', 14))
    part('bk_support_bolts', *[bolt(w(s * PX, y, PZ - .0006), (0, 0, -1), .007, .013, 'zinc_yellow') for s in (-1, 1) for y in pock])
""" + SRC[j:]
exec(compile(SRC, 'block.py', 'exec'))
