"""Shell of the second generation, 1999-2005. Run by shell.py in its own namespace after the first generation's pieces are drawn, when CAR_YEAR is 1999 or later: it takes away
what is gone and draws anew what has another shape. New are the front end in front of the spring towers, the tail with the floor of the boot, and the braces under the floor (2001);
the rest is the first generation's pressing, which follows the new outer skin by itself. Heights and stations here are the car's own (y3 takes YS off again).
Sources: engine bays from above (1999 cars and a 2004 turbo), boots with the mat lifted (1999, 2004), two 1999 cars and the 2004 turbo from below, a used pair of bumper brackets,
the maker's drawings of the front bumper (1999) and of the plate under the tunnel (2005). Places are read off the lamps, the skin and the radiator in these pictures: +-15 mm."""
y3 = lambda P: [(x, y - YS, z) for x, y, z in P]
def drop(*ids):
    for i in ids:
        o = PARTS.pop(i, None)
        if o: bpy.data.objects.remove(o)
def both_(pid, make, smooth=35): drop(pid + '_l', pid + '_r'); pair(pid, make, smooth)
def one_(pid, *o, **k): drop(pid); part(pid, *o, **k)
drop('sh_cockpit_brace')

def with_cuts(make, *tools):                           # draws a piece and cuts its sheet before the small parts are put on
    global panel; p0 = panel; n = [0]
    def p1(*a, **k):
        o = p0(*a, **k); n[0] += 1; return cut(o, [t() for t in tools]) if n[0] == 1 else o
    panel = p1
    try: return make()
    finally: panel = p0
def notched(make, c, size):                            # the same with one box; looks whether the cut really took the sheet away there, else tries again a little beside it
    global panel; p0 = panel; n = [0]
    def left(o): return sum(all(abs(q.center[i] - c[i]) < size[i] / 2 - .003 for i in range(3)) for q in o.data.polygons)
    def p1(*a, **k):
        o = p0(*a, **k); n[0] += 1
        if n[0] > 1: return o
        apply(o); m0 = o.data.copy(); had = left(o)
        for j in range(6):
            d = .0004 * j; o = cut(o, [box((c[0] + d, c[1] - d * .7, c[2] + d * .5), [v + 2 * d for v in size], PU, 0)])
            if left(o) == 0 and len(o.data.polygons) > .6 * len(m0.polygons): break
            o.data = m0.copy()
        else: print('CUT FAILED notch', c)
        print('notch', [round(v, 3) for v in c], 'faces there before', had, 'left', left(o), 'try', j); return o
    panel = p1
    try: return make()
    finally: panel = p0
# ------------------------------------------------------------------------------------------------ front end
# inner wing: behind the lamp as before with a higher upper edge, in front of it only the foot along the side member is left, the lamp stands there
WT = lambda x, y: ip(y, ((-.56, .5335), (-.352, .5335), (-.322, .700), (-.275, .713), (-.165, .745), (-.10, .761), (0, .775), (.12, .784), (.245, .788), (.40, .787), (.60, .790)))
_wo = ((-.275, .702), (-.10, .750), (0, .764), (.245, .781), (.40, .785), (.60, .787)); LOWA = [(y, .604, (.611, .5240), (.615, .5275), (.6175, .5305), .621) for y in (-.535, -.46, -.355)]
_up = lambda q: (q[0], q[1], q[2], (q[3][0], q[3][1]), q[4], q[5])
AP = LOWA + [_up((-.318, .570, (.585, .557), (.605, .620), (.6215, .676), .631))] + [_up(q) for q in AP if q[0] > -.30]; AU = AP[3:] + [(.50, 0, 0, 0, 0, .664), (.598, 0, 0, 0, 0, .665)]
APRON = Surf(apron_secs(), [q[0] for q in AP], rv=[0, .010, .030, .05, .014, .004, 0], ru=.05, up=(-1, 0, 1))
def apron_nb(s):
    S = APRON; at = S.at; T = TOWER_F; v0, v1 = S.vs[1] + .006, at(.560, T[1])[1]; ve = S.vs[-1]; K = lambda x, y, z, *a, **k: F(S.at(x, y, z), *a, **k)
    oa = round_poly([(S.us[0], 0), (T[1] - .086, 0), (T[1] - .086, v1), (T[1] + .086, v1), (T[1] + .086, 0), (S.us[-1], 0), (S.us[-1], ve), (S.us[0], ve)], [0, .004, .03, .03, .004, 0, 0, 0], 6)
    f = [K(.575, -.275, None, .036, h=.005, ramp=.012), *([] if s > 0 else [K(.535, -.175, None, .034, h=.006, ramp=.012)]), K(.565, .195, None, .036, h=-.006, ramp=.012), bead(at(.622, -.06), at(.626, .18), .018, .004), F(at(None, .303, .646), .084, .038, .020, -.024, .018) if s > 0 else F(at(None, .230, .694), .094, .046, .020, -.036, .018), bead(at(None, .335, .57), at(None, .335, .71), .018, .004)]
    H = [K(.575, -.275, None, .020), F(at(None, -.134 - YS, .647), .061, .053, .036) if s > 0 else K(.535, -.175, None, .006), K(.565, .195, None, .015 if s > 0 else .020), F(at(None, .238, .634), .027) if s < 0 else F(at(None, .285, .64), .011), F(at(None, .305, .575), .010), F(at(.612, .15), .005)] + ([K(None, .2215 - YS, .638, .0046)] if s < 0 else []); ys = (-.21, -.06, .06, .28); H += [F((y, ve - .010), .0042) for y in ys]
    TC = YEAR == 2004 and os.environ.get('CAR_TURBO')      # front brake pipes, with and without ABS (the Mazdaspeed has one way only), each through a rubber grommet; places measured on the pipes
    BP = [((.579, .260, .6249), (.25, .92, .30), .0062)] + ([] if TC else [((.5522, .2106, .6528), (-.42, .20, .89), .0075)]) if s > 0 else [((.5026, .1385, .6070), (-.33, .09, .94), .0075)] + ([] if TC else [((.4888, .1697, .5702), (-.54, .78, -.31), .0062)])
    o = [cut(panel(S, oa, H, f, .0010, PU, US), [hole(q, d, r, .018) for q, d, r in BP] + ([] if s > 0 else [hole((.545, .108, .663), (1, 0, 0), .021, .06)])), spots(S, (-.55, .012), (-.10, .012), .04), spots(S, (.12, .012), (.37, .012), .04), seal_uv(S, (-.30, S.vs[1] + .003), (-.09, S.vs[1] + .003)), seal_uv(S, (.11, S.vs[1] + .003), (.37, S.vs[1] + .003))]
    vm = (v0 + v1) / 2; o.append(seal([S.p((T[1] + a, v)) for a, v in ((-.092, v0), (-.094, vm), (-.080, v1), (0, v1 + .008), (.080, v1), (.094, vm), (.092, v0))]))
    return o + [grommet(tuple(V(q) - V((0, YS, 0))), V(d).normalized(), r, tube_r=.0028) for q, d, r in BP] + [plug_at(S, at(None, .305, .575), .010)] + [nut(S.p((y, ve - .010)) - V((0, 0, .0075)), (0, 0, 1), .006, 'zinc') for y in ys]
both_('sh_apron', apron_nb if YEAR < 2001 else lambda s: notched(lambda: apron_nb(s), (.632, -.322 - YS, .620), (.085, .036, .090)))      # 2001: room for the rubber boot of the deeper headlamp (both sides are drawn at x > 0, the right one is mirrored)
def upper_nb(s):                                       # box along the upper edge; it begins behind the lamp
    secs = []
    for y, *_, x in AU:
        z = WT(x, y); w = min(.034, max(.006, skin_x(y, z - .03) - .012 - x - .012)); secs.append([(x + .0205, y, z - .0014), (x + .014, y, z - .004), (x + .012 + w, y, z - .030), (x + .012 + w, y, z - .060), (x - .002, y, z - .068)])
    S = Surf(secs, [q[0] for q in AU], rv=.006, ru=.05, up=(1, 0, 0)); m = (S.vs[2] + S.vs[3]) / 2
    return [panel(S, None, [F((y, m), r) for y, r in ((-.20, .006), (-.05, .006), (.10, .009), (.25, .006), (.38, .011))], [bead((-.14, m), (-.08, m), .012, .002)], .0012, US, US), spots(S, (-.30, .004), (.59, .004), .05, .0026, US)]
both_('sh_apron_upper', upper_nb)
SI.F_TOP_HOLE_R = .0385; LIP_F = .002; both_('sh_tower_f', tower_f)     # the damper's top mount stands higher and goes through the tower's top
def tower_r_nb(s):
    x, y, z = TOWER_R; z += .0033; S = flat(z, x - .1, x + .1, y - .1, y + .1); q = lambda a, b: (x + a, b + .1); zb = z - .075; R_ = .0385
    o = [panel(S, [q(a, b) for a, b in rr(0, 0, .064, .080, .036)], [F(q(0, 0), R_)] + [F(q(0, p), .0053) for p in (.058, -.058)], [lipped(q(0, 0), R_, h=.002, w=.007)] + [F(q(0, p), .0095, h=.0018, ramp=.003) for p in (.058, -.058)], .0023, PU, US, .03)]
    old = tower_r(s); bpy.data.objects.remove(old[0]); return o + old[1:]      # the walls of the tower as before
both_('sh_tower_r', tower_r_nb)
def lean(pid, T, gx, gy):                              # the tops lean with the dampers: they lie flat on the slanting top mounts
    for e, s in (('_l', 1), ('_r', -1)):
        for v in apply(PARTS[pid + e]).data.vertices:
            zt = T[2] + .0033; w = min(1, max(0, (v.co.z - zt + .055) / .043)) * min(1, max(0, 1 - (v.co.z - zt - .014) / .050)); v.co.z += w * (gx * max(-.068, min(.068, s * v.co.x - T[0])) + gy * max(-.085, min(.085, v.co.y - T[1])))
lean('sh_tower_f', TOWER_F, .1451, -.0670); lean('sh_tower_r', TOWER_R, .1842, .0183)
# towards the wheel the tower is black with underseal (photo of a red 2004 from the side); towards the engine it stays painted
for i in ('sh_tower_f_l', 'sh_tower_f_r'):
    o_ = PARTS[i]; m_ = o_.data.materials; k_ = next((k for k, m in enumerate(m_) if m and m.name.split('.')[0] == US), -1)
    if k_ < 0: m_.append(lib.mat(US)); k_ = len(m_) - 1
    for q in o_.data.polygons:
        c = o_.matrix_world @ q.center; n = q.normal
        if n.z < .5 and (abs(c.x) > .485 or (abs(c.x) > .425 and n.x * c.x > .6 * abs(c.x))): q.material_index = k_

# upper cross panel in front of the radiator, closed downwards to the bar the bumper's brackets are screwed to: one flat face from lamp to lamp (maker's drawing 1999)
SUP = .6275
def support_nb():
    xs = [-.352, -.337, -.10, .10, .337, .352]; S = Surf([y3([(x, -.455, SUP - .022), (x, -.457, SUP), (x, -.512, SUP), (x, -.534, .5876), (x, -.5722, .5864), (x, -.5735, .5735)]) for x in xs], xs, rv=[0, .004, .008, .006, .003, 0], ru=.004); at = S.at; v = lambda a: (S.vs[2] + (S.vs[3] - S.vs[2]) * a); t = lambda x, y: at(x, y - YS)
    f = [F((0, v(.52)), .098, .017, .010, .006, .007)] + [F((s * .195, v(.52)), .036, .017, .010, -.005, .007) for s in (1, -1)] + [F(t(s * .300, -.487), .024, .017, .008, .0015) for s in (1, -1)]
    H = [F(t(s * x, y), r) for s in (1, -1) for x, y, r in ((.300, -.487, .0055), (.045, -.556, .0060), (.110, -.553, .0045), (.225, -.553, .0055), (.290, -.557, .0050), (.332, -.556, .0050), (.150, -.480, .0040), (.245, -.480, .0040))] + [F(t(-.200, -.493), .0046)]      # the last one: horn
    o = [panel(S, None, H, f, .0012, PU, PU)] + [weldnut((s * x, y - YS, z), (0, 0, 1), .006) for s in (1, -1) for x, y, z in ((.300, -.487, SUP - .006), (.332, -.556, .5795), (.290, -.557, .5795))]
    xs = [-.3355, -.30, 0, .30, .3355]; W = Surf([y3([(x, -.5720, .5800), (x, -.5722, .515), (x, -.5735, .5125), (x, -.6165, .5110), (x, -.6200, .5075), (x, -.6200, .4300), (x, -.6165, .4265), (x, -.5920, .4255)]) for x in xs], xs, rv=[0, .001, .003, .003, .001, .001, .003, 0], ru=.01, up=(0, -1, 0)); w = lambda x, z: W.at(x, -.620 - YS, z)
    H = [F(w(s * x, z), r) for s in (1, -1) for x, z, r in ((.075, .468, .0050), (.215, .440, .0045), (.215, .497, .0045), (.300, .440, .0045))]; o.append(panel(W, None, H, [F(w(0, .4685), .060, .013, .012, -.007, .007), bead(W.at(-.28, None, .548), W.at(.28, None, .548), .018, -.004)], .0014, PU, US, .06)); o.append(spots(S, (-.32, S.vs[-1] - .006), (.32, S.vs[-1] - .006), .05))
    for s in (1, -1):                                   # side walls down to the side members
        P = Surf([y3([(s * .3500, y, SUP - .002 if y > -.52 else .5855), (s * .3500, y, LZ + .004), (s * .3560, y, LZ + .0014), (s * .3680, y, LZ + .0012)]) for y in (-.5720, -.5355, -.5130, -.4600)], [0, .0365, .059, .112], rv=[0, .003, .003, 0], ru=.004, up=(-s, 0, 0)); o.append(panel(P, None, [F((.055, P.vs[1] * .55), .012)], [], .0012, PU, PU, .04)); o.append(spots(P, (.008, P.vs[-1] - .005), (.106, P.vs[-1] - .005), .03))
    return o
one_('sh_rad_support', *support_nb())

# curved strip behind each lamp, from the cross panel to the upper edge of the inner wing; the bonnet's rubber stop stands on its outer end
ST = [((.334, -.513), (.334, -.459), SUP + .0012), ((.402, -.532), (.378, -.450), .6300), ((.462, -.480), (.424, -.404), .6400), ((.510, -.412), (.466, -.344), .6570), ((.556, -.374), (.518, -.298), .6800), ((.600, -.350), (.558, -.258), .6965), ((.633, -.322), (.600, -.214), None), ((.652, -.300), (.652, -.200), None)]
def strip_nb(s=1):
    secs = []
    for i, (f, r, z) in enumerate(ST):
        zf, zr_ = (z, z) if z else (WT(0, f[1] - YS) + .0024, WT(0, r[1] - YS) + .0024); h = .012 if i < 6 else .006 if i == 6 else .0012; d = (V((*f, 0)) - V((*r, 0))).normalized() * (.0015 if i < 7 else 0)
        secs.append(y3([(f[0] + d.x, f[1] + d.y, zf - h), (*f, zf), (*r, zr_), (r[0] - d.x, r[1] - d.y, zr_ - h)]))
    return Surf(secs, rv=[0, .004, .004, 0], ru=.045)
STRIP = strip_nb(); STOP = STRIP.p(STRIP.at(.566, -.300 - YS))
def strip_part(s):
    S = STRIP; at = lambda x, y: S.at(x, y - YS); c = at(.474, -.393); H = [F(at(.566, -.300), .0072), F(c, .0085), F(at(.606, -.290), .0042), F(at(.525, -.330), .004), F(at(.415, -.480), .005), F(at(.360, -.487), .004)]
    o = panel(S, None, H, [F(at(.566, -.300), .022, h=.0020, ramp=.004), F(c, .021, h=.0025, ramp=.005), F(at(.6035, -.318), .036, .061, .006, h=0, ramp=.010)], .0014, PU, PU, .012); inn = lambda p: math.hypot(max(0, abs(p.x - .6035) - .0240), max(0, abs(p.y + .318 + YS) - .0490))
    for v in o.data.vertices:                              # flat pad for the arm of the headlamp, top at z .6755
        w = 1 - ss(0, .008, inn(v.co)); q = S.at(v.co.x, v.co.y); zs = S.p(q).z
        if w > 0: v.co.z += w * (.6755 - zs)
    if YEAR == 2004 and os.environ.get('CAR_TURBO'):       # round recess for the charge air pipe that goes down through the strip, 5 mm of room
        o = cut(o, [hole((x, y, z), d, .0305, .045) for x, y, z, d in (((.4894, -.3453, .6346, (-.21, 0, .977)), (.4819, -.3455, .6580, (-.47, 0, .885)), (.4700, -.3460, .6750, (-.75, 0, .66))) if s > 0 else ((.4852, -.3440, .6195, (-.41, .05, .91)), (.4767, -.3415, .6340, (-.63, .05, .77)), (.4620, -.3400, .6463, (-.93, .02, .37))))])
    return [o, weldnut(V((.606, -.290 - YS, .6755 - .0076)), (0, 0, 1), .006), spots(S, at(.345, -.470), at(.345, -.508), .02), spots(S, at(.646, -.292), at(.646, -.212), .025)]
both_('sh_lamp_bracket', strip_part)
k_ = (.7315 - STOP.z) / .022
for s, e in ((1, '_l'), (-1, '_r')): one_('sh_bonnet_stop' + e, lathe([(-.010, 0), (-.010, .006), (0, .006), (0, .0145), (.003, .016), (.012 * k_, .0155), (.013 * k_, .013), (.016 * k_, .013), (.018 * k_, .0135), (.0215 * k_, .011), (.022 * k_, .004), (.020 * k_, 0)], (s * STOP.x, STOP.y, STOP.z + .0021), (0, 0, 1), 32, RU))

BRZ = .4700                                             # height of the bumper's bar
def bumper_bracket_nb(s):                               # ribbed plate over the front end of the side member and beside it, with a hollow pyramid whose tip is screwed into the bumper's bar (a used pair, donor 1998)
    y0 = -.6236 - YS; z0, z1 = BRZ - .066, BRZ + .066; S = Surf([[(x, y0, z0), (x, y0, z1)] for x in (.115, .475)], [.115, .475], up=(0, -1, 0)); q = lambda x, z: (x, z - z0)
    o = round_poly([q(*p) for p in ((.128, .438), (.128, .500), (.205, .512), (.262, .528), (.330, .526), (.352, .5355), (.376, .5355), (.392, .527), (.448, .527), (.465, .512), (.4655, .478), (.4655, .460), (.465, .428), (.448, .413), (.392, .413), (.376, .4045), (.352, .4045), (.330, .414), (.262, .412), (.205, .428))], [.004, .004, .02, .012, .006, .010, .010, .006, .012, .02, .004, .004, .02, .012, .006, .010, .010, .006, .012, .02], 4)
    f = [F(q(.392, BRZ), .064, .044, .016, .012, .013), F(q(.255, BRZ), .110, .028, .014, .008, .012)]; H = [F(q(.364, z), .0052, .0036, .0035, rot=90) for z in (.5285, .4115)] + [F(q(.268, z), .0045) for z in (.5195, .4205)] + [F(q(.143, BRZ), .0050), F(q(.4585, BRZ), .0040)] + [F(q(.392 + a, BRZ + b), .0042) for a in (-.044, .044) for b in (-.022, .022)]
    r = [panel(S, o, H, f, .0018, ZN, ZN, .03)]; yb = y0 - .0125; B = plate(rr(.392, BRZ, .053, .036, .008), .0020, (0, yb - .0012, 0), (1, 0, 0), (0, 0, 1), [(.392 + a, BRZ + b, .0042) for a in (-.044, .044) for b in (-.022, .022)] + [(.392, BRZ, .012)], ZN); r.append(B)
    R = [[(a, yb - d, b) for a, b in rr(.392, BRZ, hx, hz, rd)] for d, hx, hz, rd in ((.0021, .0345, .0300, .006), (.0040, .0325, .0280, .007), (.020, .0275, .0225, .007), (.046, .0205, .0150, .006), (.0475, .0200, .0145, .006))]; r.append(cut(ringsheet(R, .0020, ZN, ZN), [cyl((.392, yb - y, BRZ - .05), (.392, yb - y, BRZ + .05), .0045, ZN, 16) for y in (.034,)]))
    return r + [bolt((x, y0 - .0018, z), (0, -1, 0), .008, .016) for x, z in ((.364, .5285), (.364, .4115), (.268, .5195), (.268, .4205), (.143, BRZ), (.4585, BRZ))] + [bolt((.392 + a, yb - .0022, BRZ + b), (0, -1, 0), .006, .010, 'steel_dark') for a in (-.044, .044) for b in (-.022, .022)]
both_('sh_bumper_bracket', bumper_bracket_nb)

SHORT = YEAR >= 2004 and 'CAR_TURBO' in os.environ   # Mazdaspeed: nothing stands before the charge air cooler (photos from the front), so the stay ends above it; where it ends is an estimate
S = Surf([y3([(x - .008, y + .008, z), (x, y, z), (-x, y, z), (-x + .008, y + .008, z)]) for x, y, z in (((-.047, -.6227, .6200), (-.047, -.6227, .5350), (-.034, -.6227, .5000), (-.034, -.6227, .4620)) if SHORT else ((-.047, -.6227, .6200), (-.047, -.6227, .5350), (-.034, -.6227, .5000), (-.034, -.6227, .3300), (-.035, -.6120, .2900), (-.036, -.6092, .2520)))], rv=.004, ru=.02, up=(0, -1, 0)); m = S.vs[-1] / 2; q_ = lambda x, z: S.at(x, None, z)
A_ = Surf([y3([(x, -.6200, .5700), (x, -.6200, .5805), (x, -.6165, .5835), (x, -.5450, .5843)]) for x in (-.062, .062)], [-.062, .062], rv=[0, .001, .001, 0], up=(0, 0, 1))
one_('sh_latch_stay', panel(S, None, [F(q_(x, z), .0045) for x in (-.022, .022) for z in (.553, .601)] + ([] if SHORT else [F(q_(0, .455), .010, .016), F(q_(0, .390), .010, .016)] + [F((S.us[-1] - .012, m + a), .0042) for a in (-.018, .018)]), [] if SHORT else [bead(q_(0, .500), q_(0, .345), .030, .003)], .0018, 'black_paint', 'black_paint', .03),
     panel(A_, round_poly([(-.062, .012), (-.040, .002), (.040, .002), (.062, .012), (.062, A_.vs[-1]), (.030, A_.vs[-1]), (.026, .035), (-.026, .035), (-.030, A_.vs[-1]), (-.062, A_.vs[-1])], .004, 3), [F(A_.at(s * .045, -.556 - YS), .0042) for s in (1, -1)], [], .0018, 'black_paint', 'black_paint', .03),
     *[bolt((s * .045, -.556 - YS, .5868), (0, 0, 1), .006, .014) for s in (1, -1)], *[bolt((x, -.6106 - YS, .264), (0, -1, 0), .006, .014) for x in (() if SHORT else (-.018, .018))])

def tray():                                             # one flat plastic tray from the bumper to the front frame: pressed ribs like a fan, a hatch at the left rear, a round hole in front (1999 car and 2004 turbo from below)
    xs = [-.392, -.374, -.20, 0, .20, .374, .392]; up_ = lambda x: .012 if abs(x) > .38 else 0; L_ = .0045 if YEAR > 2000 else 0; hb = -.0045 if L_ else .0045      # from 2001 the front edge lies on the lower flange of the new bumper cover
    S = Surf([y3([(x, -.640, .2230 + up_(x)), (x, -.628, .2125 + L_ + up_(x)), (x, -.555, .2123 + L_ * .4 + up_(x)), (x, -.400, .2120 + up_(x)), (x, -.212, .2060 + up_(x)), (x, -.200, (.2060 if SHORT else .2130) + up_(x))]) for x in xs], xs, rv=[0, .006, .03, .03, .006, 0], ru=.008, up=(0, 0, -1)); at = lambda x, y: S.at(x, y - YS); B = lambda a, b, w=.016, h=.0045: bead(at(*a), at(*b), w, h)
    f = [B((-.21, -.590), (-.075, -.590), h=hb), B((.075, -.590), (.21, -.590), h=hb), B((0, -.500), (0, -.235)), B((-.345, -.452), (-.170, -.452)), B((-.170, -.452), (-.035, -.262)), B((.170, -.452), (.035, -.262)), B((.170, -.452), (.215, -.452)), B((-.230, -.330), (-.060, -.245)), B((.205, -.330), (.060, -.245)), B((-.110, -.500), (-.060, -.500), .022), lipped(at(0, -.560), .024, h=-.004, w=.014), F(at(.295, -.375), .058, .090, .018, .0045, .008), F(at(.295, -.375), .038, .068, .012, -.0045, .008), bead(at(-.300, -.610), at(-.345, -.570), .016, hb * .9), bead(at(.300, -.610), at(.345, -.570), .016, hb * .9)]
    H = [F(at(0, -.560), .024), F(at(0, -.618), .0042)] + [F(at(s * .340, y), .0042) for s in (1, -1) for y in (-.600, -.225)] + [F(at(.295, -.272), .0042)] + [F(at(x, -.219), .0042) for x in ((-.215, 0, .215) if SHORT else ())]
    o = [panel(S, None, H, f, .0025, PL, PL, .05)] + [bolt(V(S.p(q)) - V((0, 0, d)), S.n(q), .006, .014 + d) for q, d in [(at(0, -.618), L_ * 2.2), (at(.295, -.272), 0)] + [(at(x, -.219), 0) for x in ((-.215, 0, .215) if SHORT else ())] + [(at(s * .340, y), L_ * 1.7 if y < -.5 else 0) for s in (1, -1) for y in (-.600, -.225)]]
    for s in (1, -1):
        for y in (-.55, -.40):                          # straps up to the side members
            zb = S.p(at(s * .388, y)).z + .001; o += [panel(Surf([[(s * x, y - YS - w, z), (s * x, y - YS + w, z)] for x, w, z in ((.389, .020, zb), (.415, .018, zb + .030), (.4565, .016, .440), (.4565, .014, .478))], up=(s, 0, 0), ru=.012), t=.0025, top=PL, bot=PL), bolt((s * .4570, y - YS, .464), (s, 0, 0), .006, .012)]
    return o
one_('sh_under_cover', *tray())
def tray_rear():                                        # Mazdaspeed: a second plate carries on from the tray to the front crossmember and covers the steering rack (msm04r_201, _203); its height follows our rack and crossmember
    R_ = [(-.236, .2099, .270), (-.196, .2099, .270), (-.180, .2010, .266), (-.118, .1345, .252), (-.105, .1322, .250), (-.030, .1322, .236), (-.016, .1405, .232), (.020, .1405, .214)]
    S = Surf([y3([(x * w, y, z) for y, z, w in R_]) for x in (-1, -.5, 0, .5, 1)], [-.25, -.125, 0, .125, .25], rv=[0, .008, .010, .012, .010, .008, .006, 0], up=(0, 0, -1)); at = lambda x, y: S.at(x, y - YS); H = [F(at(x, -.219), .0042) for x in (-.215, 0, .215)] + [F(at(s * .185, .006), .0052) for s in (1, -1)]
    f = [bead(at(s * .150, -.165), at(s * .140, -.050), .016, .0035) for s in (1, -1)] + [bead(at(s * .050, -.165), at(s * .046, -.050), .016, .0035) for s in (1, -1)]
    return [panel(S, None, H, f, .0025, PL, PL, .03)] + [bolt(S.p(at(s * .185, .006)), (0, 0, -1), .008, .012) for s in (1, -1)]
if SHORT: one_('sh_under_cover_rear', *tray_rear())

# ------------------------------------------------------------------------------------------------ boot
SPW = (.055, 2.640 - YS); WY = (2.352 - YS, 2.914 - YS); WZ = .4285          # the spare wheel lies flat (outside diameter 517 mm by its size): middle and well
wellring = lambda d: round_poly([(-WX + d, WY[0] + d * 1.2), (WX - d, WY[0] + d * 1.2), (WX - d, WY[1] - d * .7), (-WX + d, WY[1] - d * .7)], [.115, .115, .09, .09], 8)
_SP = (-.264, 2.370 - YS)                                 # the hump over the tank keeps its step on the right: tank, wall and well of the folded top are the old ones
def rear_floor_nb():
    S = Surf([[(x, y, z) for y, z in ((1.805, T0), (2.000, T0), (2.480, T0), (2.900, .5465), (2.922, .546), (2.9255, .560))] for x in RX], RX, rv=[0, .02, .02, .02, .003, 0]); q = lambda x, y: S.at(x, y); a, y0, y1 = DOME
    def lev(k):
        r_ = .272 + .022 * k; yE = y1 - .104 * k; yF = _SP[1] - r_; xE = _SP[0] + math.sqrt(r_ * r_ - (yE - _SP[1]) ** 2); P = round_poly([(-a + .033 * k, y0 + .060 * k), (a - .033 * k, y0 + .060 * k), (a - .033 * k, yE), (xE, yE), (_SP[0], yF), (-a + .033 * k, yF)], [.022, .022, .022, 0, 0, .022], 6)
        n = min(range(len(P)), key=lambda i: math.hypot(P[i][0] - xE, P[i][1] - yE)); a0 = math.atan2(yE - _SP[1], xE - _SP[0]); return P[:n + 1] + [(_SP[0] + r_ * math.cos(t), _SP[1] + r_ * math.sin(t)) for t in [a0 + (-math.pi / 2 - a0) * j / 18 for j in range(1, 18)]] + P[n + 1:]
    H = [[q(*p) for p in lev(0)], [q(*p) for p in wellring(0)]] + [F(q(s * TOWER_R[0], TOWER_R[1]), .058, .072, .034) for s in (1, -1)] + [F(q(x, y), r) for x, y, r in ((-.42, 1.90, .011), (.42, 1.90, .011), (-.41, 2.50, .009), (.41, 2.50, .009), (.41, 2.62, .011), (.41, 2.80, .006), (-.41, 2.82, .006))] + [F(q(-.300, 2.350 - YS), .015), F(q(-.300, 1.835 - YS), .0205, .0165, .008), F(q(.490, 2.405 - YS), .0034), F(q(-.400, 2.701 - YS), .0046)]
    f = [bead(q(s * .40, 1.95), q(s * .40, 2.12), .026, .005) for s in (1, -1)] + [F(q(s * .392, y), .026, .032, .010, -.003, .006) for s, y in ((-1, 2.560), (-1, 2.745), (1, 2.560), (1, 2.745))]
    o = [cut(panel(S, None, H, f, .0009, PU, US, .06), [box((-.4980, 2.697 - YS, .55), (.0800, .268, .05), PU, 0), box((.4980, 2.6695 - YS, .55), (.0800, .323, .05), PU, 0)])]      # open over the pockets of battery and bin
    R = [[(x, y, T0 + h * (HU(y) - T0)) for x, y in lev(k)] for h, k in ((0, -.04), (.02, .01), (.10, .10), (.35, .33), (.65, .62), (.88, .86), (.965, .95), (.995, 1.02), (1, 1.08))]; W = ringsheet(R, .0009, PU, US)
    o.append(cut(W, [cyl((.24, 2.150 - YS, .593), (.36, 2.150 - YS, .593), .033, PU, 28), cyl((.24, 2.121 - YS, .622), (.36, 2.121 - YS, .622), .010, PU, 16)]))
    B = Surf([[(x, 1.86, HU(1.86)), (x, 2.26, HU(2.26))] for x in (-.36, .36)], [-.36, .36]); b = lambda x, y: B.at(x, y); so = [b(*p) for p in round_poly([(-.120, 1.945 - YS), (.200, 1.945 - YS), (.200, 2.100 - YS), (.060, 2.100 - YS), (.040, 2.090 - YS), (-.072, 2.090 - YS), (-.120, 2.045 - YS)], [.02, .02, .03, .01, .01, .02, .02], 5)]
    f = [bead(b(x, 1.935), b(x, ye), .024, .005) for x, ye in ((-.245, 2.030), (-.190, 2.030), (.245, 2.17))] + [bead(b(-.045, 2.135), b(.18, 2.135), .024, .005), bead(b(-.010, 2.175), b(.18, 2.175), .024, .005)]
    o.append(panel(B, [b(*p) for p in lev(1.08)], [so] + [F(b(x, y), .003) for x, y in PCB], f, .0009, PU, US, .05))
    # flat well of the spare wheel, jack beside it: two round low places with the drains towards the tail (2004 car from below), a ring of beads under the tyre
    R = [[(x, y, z) for x, y in wellring(d)] for z, d in ((zat(S, 0, 2.7) - .0002, 0), (.5430, .0035), (.530, .006), (WZ + .030, .014), (WZ + .010, .021), (WZ + .001, .036))]; o.append(ringsheet(R, .0009, US, PU))
    y9 = 2.30; B = flat(WZ, -.36, .36, y9, 2.92); b = lambda x, y: (x, y - YS - y9); PG = [(-.115, 2.815), (.225, 2.815)]
    f = [F(b(*p), .056, h=-.0045, ramp=.010) for p in PG] + [F(b(SPW[0], SPW[1] + YS), .040, h=.008, ramp=.010)] + [bead(b(SPW[0] + .085 * c, SPW[1] + YS + .085 * d), b(SPW[0] + .195 * c, SPW[1] + YS + .195 * d), .022, .0045) for c, d in [(math.cos(math.radians(t)), math.sin(math.radians(t))) for t in (0, 180, 225, 270, 315)]] + [bead(b(-.255, 2.52), b(-.255, 2.74), .030, .005)]
    o.append(panel(B, [b(x, y + YS) for x, y in wellring(.036)], [F(b(*p), .047) for p in PG] + [F(b(SPW[0], SPW[1] + YS), .006)], f, .0009, PU, US))
    o += [lathe([(-.006, 0), (-.006, .034), (-.0035, .044), (-.002, .0465), (.001, .0475), (.001, .0520), (.003, .0520), (.004, .046), (-.001, .041), (-.001, .024), (.003, .020), (.003, 0)], (x, y - YS, WZ - .0045), (0, 0, 1), 40, RU) for x, y in PG]
    # seat of the jack's saddle: folded tab on the right wall of the well
    T = Surf([y3([(-.3300, y, .5475), (-.3170, y, .5478), (-.3140, y, .5430), (-.3140, y, .4900)]) for y in (2.605, 2.675)], [2.605, 2.675], rv=[0, .003, .002, 0], up=(1, 0, 0)); o += [panel(T, None, [F((2.640, T.vs[-1] - .022), .0045)], [], .0016, PU, PU, .03), weldnut((-.3215, 2.640 - YS, .512), (1, 0, 0), .008)]
    return o + [spots(S, q(s * .440, 1.86), q(s * .440, 2.20), .045) for s in (1, -1)] + [spots(S, q(s * .440, 2.39), q(s * .440, 2.88), .045) for s in (1, -1)] + [seal([(x, 2.911, .5475) for x in np.linspace(-.48, .48, 22)], .005)]
one_('sh_floor_rear', *rear_floor_nb())
one_('sh_spare_anchor', ringsheet([[(SPW[0] + r * math.cos(TAU * k / 28), SPW[1] + r * math.sin(TAU * k / 28), WZ + h) for k in range(28)] for r, h in ((.036, .0084), (.034, .0098), (.024, .0104), (.018, .0180), (.0085, .0186))], .0020, PU, US), ringsheet([[(-.221 + r * math.cos(TAU * k / 20), 2.655 - YS + r * math.sin(TAU * k / 20), WZ + h) for k in range(20)] for r, h in ((.014, .0014), (.0125, .0024), (.0090, .0036), (.0046, .0038))], .0014, PU, US), nut(V((SPW[0], SPW[1], WZ + .0100)), V((0, 0, 1)), .008, US))      # raised seat of the bolt that holds the wheel down
WELL_L = .3700                                               # floor of the left well
def battery_floor(s):                                        # both sides: a deep pocket between the land over the rail and the side wall, right behind the wheel house (from below on both sides: b99_066, se01_035). Right: the battery stands in it (electric/ae99_067, ae99d_061, msm04r_100); left: the storage bin hangs in it (msm04r_096)
    zb = .3700 if s < 0 else WELL_L; st = [(y - YS, z) for y, z in ([(2.530, .5400), (2.5640, .5385)] if s < 0 else [(2.478, .5400), (2.5090, .5385), (2.5125, .4560), (2.5400, .4480)]) + [(2.5675, zb), (2.8245, zb), (2.8285, .498)]] + [(2.842, .500), (2.910, .520)]; xo = lambda y: min(.655 if s < 0 else .629, skin_x(y, .55) - .040)      # depth from solved photographs, +-30 mm
    d0, d1 = (.046, .037) if s < 0 else (.0145, .0075); S = Surf([[(.440, y, .5505), (.4516, y, .5502), (.4540, y, z), (xo(y) - (d0 if z < .46 else .034), y, z), (xo(y) - (d1 if z < .46 else .020), y, z + .010), (xo(y), y, (.5830 if s < 0 else .5700) if y < 2.827 - YS else .5735 if s < 0 else .5650)] for y, z in st], [q[0] for q in st], rv=[0, .004, .006, .012, .012, 0], ru=.0016); at = S.at
    return [panel(S, None, [F(at(.56, 2.848), .0145), F(at(.52, 2.683), .006)] + ([F(at(.5565, 2.8165 - YS), .0050)] if s < 0 else []), [bead(at(.485, 2.59), at(.485, 2.78), .016, .003), bead(at(.560, 2.59), at(.560, 2.78), .016, .003)], .0010, PU, US, .04), plug_at(S, at(.56, 2.848), .0145), seal_uv(S, (st[0][0] + .010, .001), (2.90, .001), .0045, 12), spots(S, (st[0][0] + .020, .010), (2.90, .010), .045)]
both_('sh_floor_side', battery_floor)
for s_, zb_, P_ in ((-1, .3694, ((0, .6095), (.0126, .6180))), (1, WELL_L - .0006, ((0, .6150), (.0126, .6225)))):      # the wheel houses are open where the pockets stand in their rear slope
    xt_ = .6555 if s_ < 0 else .6295; fy = lambda z: 2.5668 if s_ < 0 else float(np.interp(z, (.3694, .4470, .4560, .583), (2.5668, 2.5393, 2.5118, 2.5083))); R_ = [[V((s_ * x, y - YS, z)) for x, y in ((.4530, fy(z)), (xa, fy(z)), (xa, 2.8255), (.4530, 2.8255))] for z, xa in [(zb_ + h, x) for h, x in P_] + [(z_, P_[1][1] + (xt_ - P_[1][1]) * (z_ - .382) / .201) for z_ in (.4470, .4560)] + [(.583, xt_), (.640, xt_)]]
    cut(PARTS['sh_wheelhouse_r' if s_ < 0 else 'sh_wheelhouse_l'], [fix_normals(loft(R_, PU))])
one_('sh_jack_pocket', *jack_pocket()[:1])                   # no bracket for the jack in it any more: the jack lies beside the spare wheel
def member4_nb():                                        # cross member between tank and well; the well is longer now, so it stands 0.17 m further forward
    xs = [-.342, -.31, 0, .31, .342]; z = T0 - .0030; g = lambda y: y - .1645; S = Surf([[(x, g(2.436), z), (x, g(2.446), z - .001), (x, g(2.450), .492), (x, g(2.484), .492), (x, g(2.488), z - .001), (x, g(2.4955), z)] for x in xs], xs, rv=[0, .004, .010, .010, .004, 0], up=(0, 0, -1)); m = (S.vs[2] + S.vs[3]) / 2
    return [panel(S, None, [F((x, m), .008) for x in (-.27, -.16, -.05, .05, .16, .27)], [], .0014, US, US, .06), spots(S, (-.33, .006), (.33, .006), .045, material=US)]
one_('sh_cross_member_4', *member4_nb())

def quarter_nb(s):                                       # inner side wall, longer: up to the lamp; its lower edge over the tyre is black
    ys = [1.862, 2.00, 2.20, 2.40, 2.60, 2.69, 2.75, 2.783]
    def sec(y): zt = skin(.62, y) - .024; zz = [zt - .245, zt - .15, zt - .085, zt - .050, zt - .046]; x = [min(.752, skin_x(y, a) - .022) for a in zz]; return [(x[0], y, zz[0]), (x[1] - .004, y, zz[1]), (x[2] - .006, y, zz[2]), (x[3] - .020, y, zz[3]), (x[3] - .045, y, zz[4])]
    S = Surf([sec(y) for y in ys], ys, rv=.02, ru=.06, up=(-1, 0, 0)); v = lambda k: S.vs[-1] * k; H = [F((1.98, v(.35)), .040, .026, .014), F((2.20, v(.40)), .011), F((2.42, v(.35)), .050, .028, .016), F((2.66, v(.35)), .036, .028, .014), F((2.55, v(.62)), .006)]
    f = [F((1.98, v(.35)), .052, .038, .02, .004), F((2.42, v(.35)), .062, .040, .02, .004), F((2.66, v(.35)), .048, .040, .02, .004), bead((2.27, v(.2)), (2.27, v(.62)), .02, .004), bead((1.90, v(.80)), (2.05, v(.80)), .014, .003), bead((2.22, v(.80)), (2.72, v(.80)), .014, .003)]
    return [panel(S, None, H, f, .0009, PU, US, .06, paint=lambda p, n: WELL if p[1] < (2.56 if p[2] > .66 else 2.62 if p[2] < .625 else 2.43) else None), spots(S, (1.88, S.vs[-1] - .008), (2.77, S.vs[-1] - .008), .05)]
both_('sh_quarter_inner', quarter_nb)

# tail panel: middle as before (the boot's catch is there), at the sides it follows the back of the lamps, 2.5 mm in front of their housings; bulbs reach through three round holes, three nuts hold each lamp
TPX = [(0, 2.9400), (.040, 2.9400), (.056, 2.9470), (.250, 2.9470), (.330, 2.9560), (.385, 2.9685), (.420, 2.9660), (.448, 2.9585), (.480, 2.9425), (.500, 2.9320), (.520, 2.9210), (.540, 2.9070), (.560, 2.8930), (.580, 2.8780), (.600, 2.8620), (.6145, 2.8505), (.645, 2.8325), (.660, 2.8185), (.680, 2.8080), (.697, 2.7990)]
TLX = [(0, 2.9470), (.30, 2.9470), (.453, 2.9390), (.50, 2.9150), (.59, 2.8690), (.66, 2.8080), (.697, 2.7850)]
LB = [(.448, .627), (.6145, .672), (.643, .610)]; LH = [(.444, .654, .0200), (.519, .640, .0230), (.597, .631, .0225)]
def tail_nb():
    xs = sorted({s * x for s in (1, -1) for x in (0, .040, .056, .25, .33, .385, .4105, .4285, .448, .480, .520, .560, .600, .645, .680, .697)}); P = lambda x: ip(abs(x), TPX); L = lambda x: ip(abs(x), TLX); lo = lambda x: ip(abs(x), [(.455, .425), (.465, .470), (.60, .470), (.697, .520)]); ZT = lambda x: ip(abs(x), [(.4105, .7515), (.4285, .7268)]); zm = lambda x: ip(abs(x), [(.33, .575), (.385, .590)])
    S = Surf([y3([(x, L(x) - .012, lo(x) - .002), (x, L(x), lo(x)), (x, L(x), .5555), (x, P(x), zm(x)), (x, P(x) + (.007 if abs(x) < .34 else 0), ZT(x) - .010), (x, P(x) + (.004 if abs(x) < .34 else -.003), ZT(x)), (x, P(x) - ip(abs(x), [(.040, .0045), (.056, .0135), (.340, .0135), (.385, .020), (.4285, .046)]), ZT(x) + .0015)]) for x in xs], xs, rv=[0, .003, .008, .008, .006, .004, 0], ru=.010, up=(0, 1, 0)); at = lambda x, z: S.at(x, None, z)
    H = [F(at(s * x, z), r) for s in (1, -1) for x, z, r in LH] + [F(at(s * x, z), .0036) for s in (1, -1) for x, z in LB] + [F(at(s * .19, .625), .020, .026, .014) for s in (1, -1)] + [F(at(0, .640), .020, .012, .008)] + [F(at(x, .660), .0036) for x in (-.022, .022)] + [F(at(s * x, z), r) for s in (1, -1) for x, z, r in ((.332, .519, .0065), (.42, .505, .011), (.25, .500, .007), (.10, .500, .007), (.300, .680, .005))] + [F(S.at(s * .452, 2.935 - YS, .7268), .0040) for s in (1, -1)]
    f = [F(at(s * .19, .625), .034, .040, .02, -.005) for s in (1, -1)] + [bead(at(-.29, .455), at(.29, .455), .016, .004), bead(at(-.13, .575), at(.13, .575), .018, .004)]
    o = [panel(S, None, H, f, .0011, PU, PU, .05), spots(S, (-.40, S.vs[-1] - .005), (.40, S.vs[-1] - .005), .05), spots(S, (-.55, at(0, .543)[1]), (.55, at(0, .543)[1]), .045)]
    for s in (1, -1): q = S.at(s * .452, 2.935 - YS, .7268); o += [plug_at(S, at(s * .42, .505), .011), weldnut(S.p(q) - V((0, 0, .0062)), (0, 0, 1), .005)]
    return o
one_('sh_tail_panel', *tail_nb())
def gusset_nb(s):                                        # stay from the boot's floor up to the tail panel, inboard of the lamp
    x = .365; P = Surf([y3([(x, 2.876, .5495), (x, 2.950, .5495)]), y3([(x, 2.930, .640), (x, 2.957, .640)])], up=(-1, 0, 0), ru=0); a = panel(P, None, [F((P.us[-1] * .38, P.vs[-1] * .45), .011)], [], .0014, PU, PU, .03)
    b = panel(Surf([y3([(x, 2.876, .5497), (x + .016, 2.876, .5497)]), y3([(x, 2.930, .640), (x + .016, 2.930, .640)])], up=(0, -1, 1), ru=0), None, [], [], .0014, PU, PU, .03); c = panel(Surf([y3([(x - .001, y, .5505), (x + .016, y, .5505)]) for y in (2.880, 2.945)], up=(0, 0, 1), ru=0), None, [], [], .0014, PU, PU, .03); return [a, b, c]
both_('sh_tail_gusset', gusset_nb)

# ------------------------------------------------------------------------------------------------ braces under the floor, from 2001 on (maker's drawing in the 2005 book, 2004 turbo from below)
if YEAR >= 2001:
    def truss():                                        # stamped plate under the tunnel: straight front edge under the exhaust pipe, wide right half, narrow left strip, open for the catalytic converter
        lim = lambda x: ip(abs(x), [(.300, 0), (.334, 1)]); xs = [-.372, -.334, -.300, -.10, .10, .300, .334, .372]; zf = lambda x: .1275 + .0290 * lim(x); zr = lambda x: .1660 - .0095 * lim(x)
        S = Surf([y3([(x, .690, zf(x) + .0050), (x, .695, zf(x)), (x, .768, zf(x)), (x, .835, zr(x)), (x, 1.310, .1660), (x, 1.316, .1740)]) for x in xs], xs, rv=[0, .004, .02, .02, .004, 0], ru=.016, up=(0, 0, -1)); q = lambda x, y: S.at(x, y - YS); PLT = 'black_paint'
        FB_, MB, RB = [(s * .352, .728) for s in (1, -1)], [(s * .268, 1.020) for s in (1, -1)], [(s * .268, 1.285) for s in (1, -1)]
        o = [q(*p) for p in round_poly([(-.366, .6885), (.366, .6885), (.366, .752), (.322, .800), (.306, .960), (.308, 1.040), (.290, 1.110), (.294, 1.250), (.300, 1.3165), (.196, 1.3165), (.196, .900), (.232, .776), (.135, .776), (.052, .860), (-.006, 1.040), (-.020, 1.180), (-.030, 1.3165), (-.300, 1.3165), (-.304, 1.250), (-.290, 1.110), (-.308, 1.040), (-.306, .960), (-.322, .800), (-.366, .752)], [.010, .010, .02, .03, .02, .02, .03, .02, .01, .01, .02, .02, .03, .04, .04, .04, .01, .01, .02, .03, .02, .02, .03, .02], 4)]
        tri = lambda P, r: [q(*p) for p in round_poly(P, r, 5)]; C1 = [(-.225, .812), (-.010, .812), (-.118, .905)]; C2 = [(-.262, .880), (-.226, .872), (-.165, .945), (-.180, .975), (-.250, .975)]; C3 = [(-.095, .935), (-.030, .900), (-.055, 1.075), (-.115, 1.075)]; C4 = [(-.215, 1.000), (-.150, 1.040), (-.165, 1.085), (-.215, 1.055)]; C5 = [(-.115, 1.110), (-.075, 1.110), (-.082, 1.185), (-.108, 1.185)]; C6 = [(-.245, 1.170), (-.185, 1.215), (-.235, 1.225)]
        L1 = [(.250, .800), (.292, .812), (.268, .880)]; L2 = [(.222, .930), (.262, .925), (.226, .985)]; L3 = [(.218, 1.110), (.252, 1.045), (.226, 1.190)]
        H = [tri(P, r) for P, r in ((C1, .014), (C2, .012), (C3, .016), (C4, .012), (C5, .015), (C6, .009), (L1, .009), (L2, .008), (L3, .006))] + [F(q(x, .748), .0085) for x in (-.21, -.16, -.10, -.05, 0, .05)] + [F(q(x, y), .0085) for x, y in ((-.150, 1.150), (-.190, 1.140), (-.055, 1.255), (-.090, 1.265), (-.200, 1.265), (.222, 1.270))]
        cup = lambda p: F(q(*p), .030, h=-.0355, ramp=.011); f = [bead(q(-.300, .716), q(.300, .716), .024, .006)] + [cup(p) for p in MB + RB]; H += [F(q(*p), .0068) for p in FB_] + [F(q(*p), .0055) for p in MB + RB]
        g = [panel(S, o, H, f, .0020, PLT, PLT, .05)] + [bolt((x, y - YS, zf(x) - .0022), (0, 0, -1), .012, .024) for x, y in FB_] + [bolt((x, y - YS, .1660 + .0355 - .0024), (0, 0, -1), .010, .018) for x, y in MB + RB]
        X = [(-.026, 1.302, .1700), (-.003, 1.306, .1850), (.024, 1.310, .2560), (.150, 1.310, .2560), (.186, 1.306, .1850), (.206, 1.302, .1700)]; return g + [member(y3(X), .012, .0085, .0025)]        # round bar over the exhaust pipe joins both halves at the rear
    part('sh_brace_tunnel_plate', *truss())
    part('sh_brace_mid', member(y3([(-.4145, 1.500, .1552), (-.370, 1.500, .1552), (-.250, 1.501, .1380), (-.060, 1.503, .1205), (.160, 1.503, .1195), (.250, 1.501, .1330), (.370, 1.500, .1552), (.4145, 1.500, .1552)]), .0190, .0110, .0025), *[bolt((s * .395, 1.500 - YS, .1526), (0, 0, -1), .010, .022) for s in (1, -1)])
    def end_bar():                                      # channel under the feet of the rear brace's arms; it dives under the exhaust and bows to the rear
        P = [(-.305, 1.637, .1555), (-.215, 1.637, .1555), (-.165, 1.650, .1240), (-.060, 1.657, .1160), (.020, 1.659, .1030), (.160, 1.651, .1030), (.215, 1.637, .1555), (.305, 1.637, .1555)]; S = Surf([y3([(x, y - .0235, z + .0065), (x, y - .0225, z), (x, y + .0225, z), (x, y + .0235, z + .0065)]) for x, y, z in P], [p[0] for p in P], rv=[0, .003, .003, 0], ru=.03, up=(0, 0, -1)); q = lambda x: S.at(x, 1.637 - YS)
        return [panel(S, None, [F(q(s * .250), .0135) for s in (1, -1)] + [F(q(s * .288), .0064) for s in (1, -1)], [], .0030, 'black_paint', 'black_paint', .04)] + [bolt((s * .288, 1.637 - YS, .1540), (0, 0, -1), .012, .022) for s in (1, -1)]
    part('sh_brace_floor_end', *end_bar())

# ------------------------------------------------------------------------------------------------ small changes to pieces that stay
LAND_E = [(.618, -.560), (.552, -.612), (.530, -.636)], [.02, .02, 0], -.54; both_('sh_rail_plate', land)      # corner free of the bumper cover
def cut_(o, t): return cut(o, t) if o else None
def bx9(x0, x1, y0, y1, z0, z1): return box(((x0 + x1) / 2, (y0 + y1) / 2 - YS, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), PU, 0)
for e, s in (('_l', 1), ('_r', -1)):
    m = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
    cut_(PARTS.get('sh_rail_f' + e), bx9(*m(.30, .50), -.66, -.596 if YEAR < 2001 else -.585, .5375 if YEAR < 2001 else .5290, .60))                 # the tip of the side member ends below the lamp
drop('sh_liner_f_l'); part('sh_liner_f_l', *with_cuts(lambda: liner(1), lambda: cyl((.55, -.123 - YS, .6255), (.640, -.123 - YS, .6255), .031, 'black_plastic', 28)))      # intake duct
cut_(PARTS.get('sh_tunnel'), [cyl((x, y - YS, .42), (x, y - YS, .52), .0032, PU, 16) for x, y in ([] if YEAR > 2000 else [(-.0155, 1.2230)]) + [(-.0350, 1.5590), (.0255, 1.5590)]])      # console screws
if YEAR >= 2004 and 'CAR_TURBO' in os.environ:          # Mazdaspeed: round hole for the charge air pipe on both sides (place from the pipes, JOINTS.md)
    land_ = land; both_('sh_rail_plate', lambda s: with_cuts(lambda: land_(s), lambda: cyl((.490, -.345 - YS, .490), (.490, -.345 - YS, .550), .032, PU, 36)))
