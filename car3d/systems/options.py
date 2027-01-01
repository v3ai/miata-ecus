"""What the plain car had instead: steel wheels and the rack without power assistance. The page shows these pieces only when asked for, in place of the pieces named in info/options.json.
The wheel and rack helpers are those of brakes.py and suspension.py, run up to the places where their own pieces begin."""
from lib import *
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ['SU'] = 'none'
def helpers(name, mark, **k):
    s = open(f'{HERE}/{name}.py').read(); i = s.index(mark); k.update(__name__='helpers', __file__=f'{HERE}/{name}.py'); exec(compile(s[:i], name, 'exec'), k); return k
w = helpers('brakes', '# ================================================================= brakes at the four corners', NARROW=True); r = helpers('suspension', "if 'rack' in WANT:")
_b = open(f'{HERE}/brakes.py').read(); _i = _b.index('def rounded('); exec(_b[_i:_b.index('return', _i)] + _b[_b.index('return', _i):].split('\n', 1)[0], w)          # the smooth outline of the sign
NB = YEAR >= 1999
if NB: exec(compile(open(f'{HERE}/brakes_nb.py').read(), 'brakes_nb', 'exec'), w); C_FW = w['FW']          # 1999-2005: hub 2.5 mm further in, other wheels
mm = .001; sin, cos, pi = math.sin, math.cos, math.pi; interp, cut, part, xf, LUG, put, T, C = (w[k] for k in ('interp', 'cut', 'part', 'xf', 'LUG', 'put', 'T', 'C')); SILVER = 'wheel_silver'

# ================================================================= steel wheel 14 x 5 1/2: rolled rim, pressed disc with eight slots, traced from photos of 1990 and 1991 cars; local frame as in brakes.py
def offset(P, t):                   # the same line moved sideways by t
    o = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; q = math.hypot(dx, dy); o.append((p[0] - dy / q * t, p[1] + dx / q * t))
    return o
def steelrim():
    P = [(-79.4, 193.6), (-78.2, 195.0), (-76.6, 195.2), (-74.6, 193.4), (-71.8, 187), (-70.1, 182), (-69.0, 179), (-66.6, 177.6), (-55, 176.7), (-51.6, 177.5), (-48.4, 176.4), (-42, 173.4), (-36, 166.4), (-31, 160.4), (-27, 158.6), (26, 158.6), (30, 160.0), (36, 167), (43, 174.4), (48.4, 176.4), (51.6, 177.5), (55, 176.7), (66.6, 177.6), (69.0, 179), (70.1, 182), (71.8, 187), (74.6, 193.4), (76.6, 195.2), (78.2, 195.0), (79.4, 193.6)]
    Q = offset(P, -2.6); o = lathe([(a * mm, q * mm) for a, q in P + Q[::-1]], axis=(1, 0, 0), seg=72, material=SILVER, closed=True); return o
FACE = [(31.2, 53.0), (31.7, 50.6), (33.4, 48.7), (37, 48.2), (60, 48.2), (64, 48.8), (68, 50.6), (73, 55.6), (78, 61.0), (83, 65.0), (88, 67.2), (93, 67.6), (99, 66.0), (106, 62.0), (113, 58.2), (120, 56.4), (128, 55.6), (142, 55.4), (148, 54.8), (151.4, 53.0), (153.2, 50.0), (153.9, 46.0), (155.6, 40.0), (155.9, 34.0), (155.9, 10.0)]
def steeldisc():
    prof = smooth_path([(a, q, 0) for q, a in FACE], 2); prof = [(p.y, p.x) for p in prof]; n = 128; back = offset(prof, -3.2); vs, fs = [], []; m = len(prof)
    def bump(q, t): return max(1 - w['sstep'](10.8, 17.5, math.hypot(q * sin(t) - y, q * cos(t) - z)) for y, z in LUG) * 5.0 + max(1 - w['sstep'](4, 13, math.hypot(q * sin(t) - y * .82 - z * .82, q * cos(t) - z * .82 + y * .82)) for y, z in LUG) * 3.4          # seats pressed out round the nuts
    for side in (prof, back):
        for q, a in side:
            for k in range(n): t = TAU * k / n; vs.append(((a + (bump(q, t) if 34 < q < 76 else 0)) * mm, q * sin(t) * mm, q * cos(t) * mm))
    I = lambda s, i, k: s * m * n + i * n + k % n
    for i in range(m - 1):
        for k in range(n): fs += [(I(0, i, k), I(0, i, k + 1), I(0, i + 1, k + 1), I(0, i + 1, k)), (I(1, i, k), I(1, i + 1, k), I(1, i + 1, k + 1), I(1, i, k + 1))]
    for k in range(n): fs += [(I(0, 0, k), I(1, 0, k), I(1, 0, k + 1), I(0, 0, k + 1)), (I(0, m - 1, k), I(0, m - 1, k + 1), I(1, m - 1, k + 1), I(1, m - 1, k))]
    o = new('disc', vs, fs, SILVER); fix_normals(o)
    cut(o, [lathe([(40 * mm, 0), (40 * mm, 6.6 * mm), (48 * mm, 6.6 * mm), (54.9 * mm, 11.2 * mm), (62 * mm, 11.4 * mm), (62 * mm, 0)], (0, y * mm, z * mm), (1, 0, 0), 28, SILVER) for y, z in LUG])
    for k in range(8):              # slots 50 x 26 mm, middle at radius 137
        t = TAU * (k + .5) / 8; u, v = V((0, cos(t), -sin(t))), V((0, sin(t), cos(t))); cut(o, [plate([(a * mm, b * mm) for a, b in round_poly([(-25, -13), (25, -13), (25, 13), (-25, 13)], 12.9, 7)], .030, v * .1365 + V((.055, 0, 0)), u, v, (), SILVER, 0)])
    return o
def steelcap():
    """Bright cup over the end of the hub, dark in the middle; to 1992 with the maker's name, then with the round sign."""
    o = [lathe([(a * mm, q * mm) for a, q in [(75.4, 0), (75.4, 24.6), (74.4, 27.4), (55.0, 28.6), (53.7, 29.4), (53.5, 33.0), (54.8, 33.5), (56.6, 31.4), (59, 30.4), (74.8, 29.4), (76.6, 28.6), (77.4, 27.0), (77.2, 24.6), (76.4, 24.2), (76.4, 0)]], axis=(1, 0, 0), seg=56, material='chrome'), lathe([(a * mm, q * mm) for a, q in [(76.3, 0), (76.3, 24.1), (76.9, 23.9), (76.9, 0)]], axis=(1, 0, 0), seg=48, material='black_plastic')]
    if YEAR < 1993: return o + [text('mazda', (76.9 * mm, 0, 0), .0118, (0, 1, 0), (0, 0, 1), .0004, 'zinc')]
    s = w['capsign'](76.8, .92) if not NB else join(w['nbsign'](76.8, .95), 'sign'); s.data = s.data.copy(); s.data.materials.clear(); s.data.materials.append(mat('zinc')); return o + [s]
def wheels():
    a = w['AX0'] + pi; d = V((0, sin(a), cos(a))); rim = steelrim(); cut(rim, [cyl(V((38.2 * mm, 0, 0)) + d * 150 * mm, V((38.2 * mm, 0, 0)) + d * 190 * mm, 5.7 * mm, SILVER, 20)])
    part('op_wheel_steel_fl', *put([rim, steeldisc()]), smooth=38); part('op_cap_steel_fl', *put(steelcap()))
    p = V((38.2 * mm, 0, 0)) + d * 168 * mm; q = V((60 * mm, 0, 0)) + d * 142 * mm; ax = (q - p).normalized(); part('op_valve_steel_fl', *put([lathe([(-6 * mm, 0), (-6 * mm, 5.4 * mm), (0, 8 * mm), (3.4 * mm, 7.6 * mm), (8 * mm, 5.4 * mm), (17 * mm, 4.4 * mm), (18 * mm, 0)], p, ax, 24, 'rubber'), cyl(p + ax * 17 * mm, p + ax * 21 * mm, 3.9 * mm, 'brass', 16), cyl(p + ax * 19.5 * mm, p + ax * 29 * mm, 4.7 * mm, 'black_plastic', 18, bevel=.0012)]))
    N = ['wheel_steel', 'cap_steel', 'valve_steel']
    if YEAR > 1993: part('op_tyre_steel_fl', *put(w['tyre']()), smooth=32); N.append('tyre_steel')          # the later alloy wheel is 1/2 in wider, so its tyre sits differently
    R = Matrix.Rotation(pi, 4, 'Z'); D = T((C['rl'] - C['fl']))
    for k, M in (('fr', R), ('rl', D), ('rr', T(V((-(RW[0] - C['fl'].x), RW[1], 0))) @ R)):
        for n in N: same(f'op_{n}_{k}', f'op_{n}_fl', M)

# ================================================================= steering rack without assistance: same bar, clamps, boots and tie rods; plain tube, short pinion housing (drawing N-12 of the 1990 manual)
def rack():
    s = open(f'{HERE}/suspension.py').read(); i = s.index("if 'rack' in WANT:"); j = s.index("    # housing: aluminium casting round pinion and valve"); exec(compile("if 1:\n" + s[i:j].split('\n', 1)[1], 'rack', 'exec'), r)
    rx, ps, pa, yd, dp, P0, PT, xb = (r[k] for k in ('rx', 'ps', 'pa', 'yd', 'dp', 'P0', 'PT', 'xb')); X = r['X']; cast, rcut, spline = r['cast'], r['cut'], r['spline_shaft']
    h = cast([cyl(rx(.112), rx(xb), .0225, seg=40), cyl(ps(-.046), ps(.034), .0200, seg=40), cyl(ps(.030), ps(.052), .0170, seg=32), cyl(rx(.215), rx(.215) + yd * .036, .0170, seg=32)], .0022, 5, .24, 'cast_alu')
    h = rcut(h, [cyl(rx(.10), rx(.28), .0133, seg=32), cyl(ps(-.06), ps(.030), .0110, seg=28), cyl(ps(.0295), ps(.060), .0137, seg=36), cyl(rx(.215), rx(.215) + yd * .05, .0126, seg=28)])
    part('op_rack_housing', h, lathe([(-.262, .0183), (-.262, .0232), (-.250, .0232), (-.249, .0205), (.113, .0205), (.113, .0183)], rx(0), X, 48, 'steel', closed=True), lathe([(-.2450, .0203), (-.2450, .0216), (.1060, .0216), (.1060, .0203)], rx(0), X, 48, 'black_paint', closed=True), lathe([(.2575, .0140), (.2575, .0218), (.2620, .0232), (.2660, .0232), (.2660, .0140)], rx(0), X, 40, 'cast_alu', closed=True))
    part('op_rack_bush', lathe([(-.2600, .0122), (-.2600, .0181), (-.2300, .0181), (-.2300, .0122)], rx(0), X, 40, 'natural_plastic', closed=True))
    part('op_rack_pinion', gear(ps(.002), pa, 6, .00600, .036, .001, 0, 'steel_polished'), lathe([(-.0420, 0), (-.0420, .0045), (-.0405, .0050), (-.0375, .0050), (-.0365, .0060), (-.0160, .0060), (-.0160, 0)], P0, pa, 24, 'steel_polished'), lathe([(.0195, 0), (.0195, .0072), (.0300, .0072), (.0300, .0084), (.0480, .0084), (.0500, .0078), (.1070, .0078), (.1070, 0)], P0, pa, 32, 'steel_polished'), spline(ps(.1065), PT, .0084, 24, .0009))
    part('op_rack_bearing', ring(ps(.0370), pa, .0136, .0122, .0080, 'steel_polished', 40, .0004), ring(ps(.0370), pa, .0100, .0086, .0080, 'steel_polished', 32, .0004), r['balls'](ps(.0370), pa, .0111, .0014, 12), ring(ps(.0370), pa, .01165, .01055, .0048, 'brass', 32, .0002)); part('op_rack_seal', lathe([(.0425, .0092), (.0425, .0136), (.0500, .0136), (.0500, .0120), (.0445, .0116), (.0445, .0100), (.0490, .0086), (.0455, .0086)], P0, pa, 40, 'rubber', closed=True))
def sport():                        # yellow dampers of the sport suspension: outer tube with spring seat, and the cap on top; everything else is the same
    old = r['both']; r['both'] = lambda pid, *o, **k: old(pid.replace('su_', 'op_'), *o, **k) if 'damper_body' in pid or 'damper_cap' in pid else None
    s = open(f'{HERE}/suspension.py').read(); i = s.index("if 'damper' in WANT: "); exec(compile(s[i:].split('\n', 1)[0].split(': ', 1)[1], 'dampers', 'exec'), r); r['recolour_nb']('damper_yellow'); r['both'] = old
def abs_name(i):                    # id of a brake piece as part of the ABS option
    for x, y in (('br_pipe_abs_', 'op_abs_pipe_'), ('br_absring_', 'op_abs_ring_'), ('br_abssensor_', 'op_abs_sensor_'), ('br_abs_', 'op_abs_')):
        if i.startswith(x): return i.replace(x, y)
    return i.replace('br_', 'op_abs_') if i in ('br_pipe_fl', 'br_pipe_fr', 'br_pipe_rear', 'br_pipeclips', 'br_mc_body') else None
def abs_option():                   # 1991 to 1993 and 1999 to 2005 the car could be had with ABS: the brakes are drawn once more with it, and only what differs is kept
    os.environ['CAR_ABS'] = '1'; s = open(f'{HERE}/brakes.py').read(); s = s[:s.index('import time\n')].replace('reset(); mm = .001', 'mm = .001', 1); n0 = set(PARTS); k = dict(__name__='helpers', __file__=f'{HERE}/brakes.py'); exec(compile(s, 'brakes', 'exec'), k)
    f = 'brakes_nb' if NB else 'brakes_1990'; exec(compile(open(f'{HERE}/{f}.py').read(), f, 'exec'), k)
    k['front_brakes_nb' if NB else 'front_brakes'](); k['rear_brakes'](); k['booster'](); k['lines'](k['master'](), k['abs_unit']())
    for i in [i for i in PARTS if i not in n0]:
        o = PARTS.pop(i); j = abs_name(i)
        if j: o.name = j; PARTS[j] = o
        else: bpy.data.objects.remove(o)
def sets(which, tag): w['wheels'](which, 'wheel_silver', 'op', '_' + tag, False)
if YEAR < 2001: wheels()            # steel wheels and the rack without assistance: to 1997, and the plain car of 1999
if YEAR < 2001: rack()
if 1990 < YEAR < 1994 or NB and not w['ABS']: abs_option()
if NB:                              # wheels of the other equipment lines, brace between the spring towers
    if YEAR < 2003: sets('15', 'w15')
    if YEAR == 2003: sets('16e', 'w16e')
    if YEAR < 2004: r['tower_brace']('op')
    if YEAR < 2004: sport()
exec(compile(open(f'{HERE}/options_trim.py').read(), 'options_trim', 'exec'))          # window cranks to 1993 and 1999-2000, low seats 1995
exec(compile(open(f'{HERE}/options_hardtop.py').read(), 'options_hardtop', 'exec'))          # removable hardtop, all years
export('options')
