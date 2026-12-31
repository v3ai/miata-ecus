# Suspension pieces of 1999-2005, run inside suspension.py (it brings stamp, bush, freenut, both ...). Shapes: Mazda's section through the damper top (1999 and 2001 manuals), exploded drawings, photos of
# a strut bar off the car, of engine bays of 2001 and 2004 and of the underside of a 1999 car. Heights of the strut bar over the engine are an estimate.
TURBO = YEAR >= 2004 and 'CAR_TURBO' in os.environ
MATS.update(damper_silver=('b4b6b8', .7, .35, {}), brace_silver=('c9c7c2', .75, .30, {}), damper_yellow=('e0b01c', 0, .35, {'coat': .4}), spring_red=('a5201c', 0, .4, {}))
def topmount_nb(P, lat, at, T, hi, a, top, rm):
    """Upper end since 1999: the pressed spring seat rises to a cone in the tower's hole; two loose rubbers, one above and one under it, hold the rod; two nuts."""
    s1 = T - .0215; P('springrubber', lat([(s1, rm - .010), (s1, rm + .0060), (s1 + .0040, rm + .0085), (T - .0062, rm + .0085), (T - .0062, rm - .0115), (s1 + .0040, rm - .0115)], 'rubber', 64, True))
    v = (Y - a * Y.dot(a)).normalized(); c = .0028
    pr = [(T - .0115, .0590), (T - .0045, .0590), (T - .0012, .0575), (T, .0550), (T, .0288), (T + .0020, .0270), (T + .0105, .0200), (T + .0127, .0180), (T + .0127, .0080)]
    seat = lat(pr + [(T + .0127 - c, .0080), (T + .0127 - c, .0168), (T + .0092, .0176), (T - .0002, .0250), (T - c, .0268), (T - c, .0545), (T - .0052, .0562), (T - .0115, .0562)], 'black_paint', 64, True); st = []
    seat = cut(seat, [cyl(hi + v * .048 * s - a * .02, hi + v * .048 * s + a * .02, .0043, seg=16) for s in (-1, 1)])
    for s in (-1, 1): q = hi + v * .048 * s; st += [cyl(q - a * .0060, q - a * .0028, .0072, 'zinc', 24, bevel=.0008), cyl(q - a * .0029, q + a * .0060, .0044, 'zinc', 18), thread(q + a * .0060, q + a * .0260, .0040, .00125, 'zinc', 18)]
    P('topmount', seat, *st)
    P('topmount_rubber', lat([(T + .0127, .0078), (T + .0127, .0176), (T + .0140, .0200), (T + .0235, .0200), (T + .0257, .0180), (T + .0257, .0078)], 'rubber', 48, True), lat([(T - .0028, .0078), (T - .0028, .0160), (T - .0012, .0174), (T + .0082, .0166), (T + .0098, .0150), (T + .0098, .0078)], 'rubber', 48, True))
    P('topnut', lat([(T + .0257, .0052), (T + .0257, .0165), (T + .0215, .0208), (T + .0225, .0220), (T + .0283, .0176), (T + .0283, .0052)], 'zinc', 40, True), hexn(at(T + .0283), a, .0100, .0080, .0051, 'zinc'), ring(at(T + .0291), a, .0105, .0051, .0016, 'zinc', 32, .0004), hexn(at(T + .0363), a, .0100, .0064, .0051, 'zinc'))
    P('boot_cup', lat([(T - .0052, .0066), (T - .0052, .0302), (T - .0070, .0318), (T - .0145, .0318), (T - .0145, .0306), (T - .0076, .0304), (T - .0070, .0292), (T - .0070, .0066)], 'zinc', 48, True))
    b0 = T - .0072; bl = .066; w_ = [(0, .0068), (0, .0170)]          # bump stop: three waists, open below
    for k in range(4): w_ += [(bl * (.06 + .23 * k), .0176), (bl * (.13 + .23 * k), .0170), (bl * (.185 + .23 * k), .0132), (bl * (.24 + .23 * k), .0165)] if k < 3 else [(bl * .78, .0166), (bl * .92, .0142), (bl, .0118)]
    P('bumpstop', lat([(b0 - d, r) for d, r in w_ + [(bl, .0068)]], 'natural_plastic', 40, True))
    e0, e1 = T - .0074, top - .030; n = max(5, int((e0 - e1) / .0125)); pr = [(e0, .0300), (e0 - .0065, .0300)]
    for k in range(n): h = (e0 - .0065 - e1 - .006) / n; pr += [(e0 - .0065 - h * (k + .25), .0268), (e0 - .0065 - h * (k + .75), .0325)]
    P('damper_boot', boot_rubber(at(0), a, pr + [(e1 + .005, .0275), (e1, .0275)], 'rubber', .0015, 40))
def link_nb(e, lo, hi, dlo, dhi, plo, phi, d, r=.0110):
    """Stabilizer link: thin rod, a ball socket with a rubber boot at each end; the threaded pins point along dlo and dhi and go through the arm's tab and the bar's eye, whose near faces lie plo and phi from the ball centres."""
    lo, hi = V(lo), V(hi); u = (hi - lo).normalized(); o = [cyl(lo + u * r * .7, hi - u * r * .7, .0047, 'black_paint', 20)]
    for i, (p, a, f) in enumerate(((lo, dlo, plo), (hi, dhi, phi))):
        a = V(a).normalized(); s = u * (1 - 2 * i)
        o += [lathe([(-.0100, 0), (-.0100, r * .75), (-.0085, r), (.0050, r), (.0062, r * .92), (.0062, .0068), (-.0070, .0068), (-.0080, 0)], p, a, 32, 'black_paint'), cyl(p + s * r * .5, p + s * (r + .012), .0062, 'black_paint', 20, r2=.0050), ball_stud(p, a, .0062, .0050, f + .0002, f + .0250, d, 'zinc'), ring(p + a * (f - .0012), a, .0088, d / 2, .0022, 'zinc', 28, .0004),
              boot_rubber(p, a, [(.0052, r * .93), (.0068, r * 1.06), (.0052 + (f - .0076) * .55, r * 1.10), (f - .0034, r * .86), (f - .0024, r * .80)], wall=.0014)]
    both('su_arblink_' + e, *o)
def bars_links_nb():
    ll = V(F_LINK_LOW); f = .0135; he = V((.4860, -.0720, .3440)); eye_ = F_ARB_D / 2 * .92          # half thickness of the bar's eye
    link_nb('f', ll + Y * (.0135 - f), he + X * (eye_ + f), Y, -X, f, f, .010); both('su_arblink_nut_low_f', freenut(ll + Y * .0166, Y, .010)); both('su_arblink_nut_up_f', freenut(he - X * (eye_ + .0002), -X, .010))
def links_rear_nb():
    ll = V(R_LINK_LOW); f = .0130; e_ = V((R_LINK_LOW[0] + .0010 - .0170, 2.3920, .3080)); h = (R_ARB_D / 2 + .0015) * .92
    link_nb('r', ll - Y * (.0121 - f), e_ + X * (h + f), -Y, -X, f, f, .010, .0105); both('su_arblink_nut_low_r', freenut(ll - Y * .0151, -Y, .010)); both('su_arblink_nut_up_r', freenut(e_ - X * (h + .0002), -X, .010))
def recolour_nb(m):                 # outer tube, spring seat and cap of all four dampers in another colour
    for i in [k for k in PARTS if '_damper_body_' in k or '_damper_cap_' in k]:
        o = PARTS[i]; o.data = o.data.copy()
        for k, q in enumerate(o.data.materials):
            if q.name.split('.')[0] == 'black_paint': o.data.materials[k] = mat(m)
def labels_nb():
    """Paper sticker with the part number on every damper (the letters of 1999 and 2001 read in photos; what follows the first four is only a pattern here)."""
    num = {1999: 'NC10', 2000: 'NC10'}.get(YEAR, 'N066')
    for e, lo, hi, z_ in (('f', F_DAMPER_LOW, F_DAMPER_TOP, .120), ('r', R_DAMPER_LOW, R_DAMPER_TOP, .080)):
        for sx, w_ in ((1, 'l'), (-1, 'r')):
            l_, h_ = V(lo), V(hi); l_.x *= sx; h_.x *= sx; a = (h_ - l_).normalized(); f_ = (X * sx - a * a.dot(X * sx)).normalized(); g_ = a.cross(f_); R = .0215; wrap = lambda x, y, z: l_ + a * (z_ + y) + (f_ * math.cos(x / R) + g_ * math.sin(x / R)) * (R + z); o = []
            for s, hh, y in ((num, .0125, .0075), ('34 700' if e == 'f' else '28 700', .0090, -.0060)):
                q = text(s, (0, 0, 0), hh, (1, 0, 0), (0, 1, 0), .00006, 'black_plastic'); q.data = q.data.copy(); bm = bmesh.new(); bm.from_mesh(q.data)
                for k in range(-9, 10): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(k * .002, 0, 0), plane_no=(1, 0, 0), dist=1e-7)          # else a wide letter cuts through the round tube
                bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free()
                for v in q.data.vertices: x, y0, z = v.co; v.co = wrap(x, y + y0, .00022 + z)
                o.append(q)
            xs = [-.019 + .038 * k / 10 for k in range(11)]; o.append(loft([[wrap(x, y, .00018) for x in xs] + [wrap(x, y, -.0003) for x in xs[::-1]] for y in (-.0135, .0165)], 'label_paper')); _part(f'su_damper_label_{e}{w_}', outward(join(o, 'lab')))
MATS.setdefault('label_paper', ('cdbf9c', 0, .8, {}))
def tower_brace(pre='su', silver=False):
    """Bar between the two towers: tube, a pressed channel welded to each end, a bracket on the studs of each damper top, two bolts a side."""
    m = 'brace_silver' if silver else 'black_paint'; yt, zt = .072, .785; tx, ty = F_DAMPER_TOP[0], F_DAMPER_TOP[1]; D = V(F_DAMPER_LOW) - V(F_DAMPER_TOP); a = -D.normalized(); base = V(F_DAMPER_TOP) + a * .0030; v = (Y - a * Y.dot(a)).normalized(); u = v.cross(a)          # u inwards? checked below
    if u.x > 0: u = -u
    zb = .703; o = [cyl((-.222, yt, zt), (.222, yt, zt), .011, m, 28)]
    def chan(sx):                   # inverted channel: narrow round the tube, wide over the bracket
        S = [(.2130, zt, .0135, .0125, yt), (.2500, zt, .0140, .0125, yt), (.2900, zt - .0010, .0150, .0125, yt), (.3150, zt - .0100, .0165, .0120, yt - .004), (.3700, zt - .0430, .0250, .0110, yt - .012), (.4050, zb + .0200, .0370, .0090, yt - .018), (.4180, zb + .0080, .0440, .0060, yt - .020), (.4300, zb + .0032, .0460, .0028, yt - .021), (.4560, zb + .0032, .0440, .0026, yt - .021)]
        R = []
        for i, (x, z, w, h, y) in enumerate(S):
            p0, p1 = S[max(0, i - 1)], S[min(len(S) - 1, i + 1)]; n = V((-(p1[1] - p0[1]), 0, p1[0] - p0[0])).normalized(); c = V((x, y, z)); q = [(-w - .006, -h * .9), (-w, -h * .9), (-w, h * .55), (-w + min(.006, h * .8), h), (w - min(.006, h * .8), h), (w, h * .55), (w, -h * .9), (w + .006, -h * .9)]; q = q if h > .003 else [(b, -h + .0006 * k) for k, (b, _) in enumerate(q)]
            R.append([c + V((0, b, 0)) + n * k for b, k in q])
        s = sheet(R, .0023, m, subdiv=1); return s if sx > 0 else mirror(s, 'chan')
    ch = cut(chan(1), [cyl((.350, yt - .008, zt - .08), (.350, yt - .008, zt + .03), .006, seg=24)]); o += [ch, mirror(ch, 'chan')] + [weld(arc((s * .2120, yt, zt), X, .0115, 0, 360, 24)[:-1], .0020, m, closed=True) for s in (1, -1)]
    B = []; y0 = yt - .021
    for sx in (1, -1):
        t = .0028; pl = lambda b, c, k=0.: base + u * b + v * c + a * k
        out = [(.030, -.052), (.046, -.056), (.052, -.040), (.052, .040), (.046, .058), (.018, .060), (-.006, .061)] + [(-.046 * math.sin(math.radians(q)) , .046 * math.cos(math.radians(q)) * 1.0) for q in range(20, 161, 14)] + [(-.006, -.061), (.018, -.060)]
        eye_ = cut(loft([[pl(b, c, k) for b, c in out] for k in (.0002, .0002 + t)], m), [cyl(base - a * .02, base + a * .02, .0375, seg=48)] + [cyl(pl(0, s * .048, -.02), pl(0, s * .048, .02), .0045, seg=16) for s in (1, -1)])
        P_ = [[V((x, y, z)) for y in (y0 - .048, y0 - .024, y0, y0 + .024, y0 + .048)] for x, z in ((.4180, zb), (.4590, zb))]; e1 = [pl(.0510, c, t) for c in (-.046, -.023, 0, .023, .046)]
        riser = sheet([e1, [p.lerp(q, .5) + V((-.002, 0, 0)) for p, q in zip(e1, P_[0])], [p + V((-.0004, 0, -.004)) for p in P_[0]], [p + V((.0012, 0, -.0012)) for p in P_[0]], [p + V((.004, 0, 0)) for p in P_[0]], [p - V((.004, 0, 0)) for p in P_[1]], [p + V((-.0010, 0, -.0010)) for p in P_[1]], [p + V((.0004, 0, -.004)) for p in P_[1]], [p + V((.0012, 0, -.012)) for p in P_[1]]], .0026, m)
        g = [eye_, riser]
        for s in (1, -1):               # side walls from the shelf down to the ring, out past the studs
            c4 = [pl(.0515, s * .0465, .001), pl(.030, s * .0560, .001), pl(-.004, s * .0590, .001), pl(-.006, s * .0590, .008), V((.4600, y0 + s * .0478, zb - .010)), V((.4570, y0 + s * .0478, zb + .0008)), V((.4190, y0 + s * .0478, zb + .0008))]
            g.append(loft([[p + Y * (s * k) for p in c4] for k in (-.0013, .0013)], m))
        g = join(g, 'br'); B.append(g if sx > 0 else mirror(g, 'br2'))
    part(pre + '_tower_brace', *o); part(pre + '_tower_bracket_l', B[0]); part(pre + '_tower_bracket_r', B[1])
    part(pre + '_tower_brace_bolts', *[bolt((s * .4345, y0 + k * .0265, zb + .0044), Z, .008, .020, 'zinc_yellow') for s in (1, -1) for k in (1, -1)])
