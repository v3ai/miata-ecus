# Alloy wheels and tyres of 1999-2005, run inside brakes.py and options.py (they bring lathe, cut, xf, tyre, LUG ...).
# Outlines read off straight photos (unrolled to angle and radius with the rim's size as the measure): 14 in (used wheel of 1999), 15 in (polished wheel of 2000), 16 in twisted (Mazda's side
# picture of 2001), 16 in with twin spokes (US brochure of 2004), 16 in of the 2003 edition and 17 in (used wheel, red car of 2004). How far the faces stand out is an estimate: far enough for the hub's own cap and level with the ends of the wheel nuts, as on a photo of a 1999 car.
import numpy as _np
MATS.update(wheel_polished=('dfe1e3', 1, .13, {'coat': .3}), wheel_hyper=('a7a6a3', .85, .34, {'coat': .4}))
OFF_NB = 40.; NBX = OFF_NB - 45.          # wheel faces further out than before: offset 40 mm; everything drawn for the hub moves by NBX in the wheel's frame
def rimout(J, R):                   # outside of the rim, where the tyre sits: that of the 14 x 6 wheel, wider and larger
    j = (J - 6) * 12.7; o = [(86.6, 195.3), (83.5, 194.6), (81, 192), (78, 187), (76.4, 182), (75.6, 179), (73.5, 177.8), (60, 176.7), (57.5, 177.4), (55, 176.4), (49, 174.5), (43.5, 170), (38.5, 160.5), (35, 157.6), (10, 157), (4, 159), (-14, 168), (-53, 172.5), (-56, 176.6), (-58, 177.3), (-60.5, 176.7), (-73.5, 177.8), (-75.6, 179), (-76.4, 182), (-78, 187), (-81, 192), (-84, 194.8), (-87, 195.3)]
    return [(x + (j if x > 30 else -j if x < -40 else 0), r + R - 177.8) for x, r in o]
def rimin(J, R, front):             # inside, from the inner lip outwards; `front` = the visible part, given for each design
    j = (J - 6) * 12.7; d = R - 177.8; return [(-88.3 - j, 194 + d), (-88 - j, 192.4 + d), (-85 - j, 190.5 + d), (-81.6 - j, 185 + d), (-80 - j, 179 + d), (-77 - j, 174 + d), (-72 - j, 172 + d), (-52 - j, 168 + d), (-14, 163 + d), (4, 154 + d), (10, 152 + d)] + front
def lip(J, R, up=()): j = (J - 6) * 12.7; d = R - 177.8; return list(up) + [(84.6 + j, 187.0 + d), (85.6 + j, 187.6 + d), (87.4 + j, 188.6 + d), (88.7 + j, 190.4 + d), (88.9 + j, 192.6 + d), (88.2 + j, 194.5 + d)]
def itab(t, x): return interp(t, x)
def star(S):
    """Hub and spokes in one closed skin. The outline (windows) is a smooth line through S['open'] = (radius, edge towards -, edge towards +) in degrees from the middle of a spoke; front and back are heights over the wheel's plane, laid on a net of triangles that follows
    the outline, its rounding, the rings of the hub, the edges round the nuts and any further line in S['lines']."""
    from mathutils.geometry import delaunay_2d_cdt as cdt
    op, r0, r1, rend = S['open'], S['r0'], S.get('r1'), S['rend']; l0, h0 = S['shut']; Rn = S['round']; P2 = lambda r, a: (r * sin(math.radians(a)), r * cos(math.radians(a))); ns = 5
    def dense(P, step, closed):     # smooth line through the points, evenly spaced
        n = len(P); P = [V((*p, 0)) for p in P]; o = []
        for i in range(n if closed else n - 1):
            a, b, c, e = (P[(i + k) % n] if closed else P[min(n - 1, max(0, i + k))] for k in (-1, 0, 1, 2)); L = (c - b).length; t0, t1 = (c - a).normalized() * L, (e - b).normalized() * L; m = max(1, int(L / step + .6))
            for k in range(m): t = k / m; q = b * (2 * t ** 3 - 3 * t * t + 1) + t0 * (t ** 3 - 2 * t * t + t) + c * (3 * t * t - 2 * t ** 3) + t1 * (t ** 3 - t * t); o.append((q.x, q.y))
        return o if closed else o + [(P[-1].x, P[-1].y)]
    W1 = [P2(r, b) for r, a, b in op[::-1] if b != h0] + [P2(r0, h0)] + [P2(r, 72 + a) for r, a, b in op if a != l0]          # one window, from the rim in along one spoke, out along the next
    if r1: win = dense(W1 + [P2(r1, h0)], 2.2, True)
    else:
        W1 = dense(W1, 2.2, False); k0 = next(i for i, p in enumerate(W1) if math.hypot(*p) < rend); k1 = next(i for i in range(len(W1) - 1, 0, -1) if math.hypot(*W1[i]) < rend)
        def onrim(p, q): a, b = math.hypot(*p), math.hypot(*q); t = (rend - a) / (b - a); return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        win = [onrim(W1[k0 - 1], W1[k0])] + W1[k0:k1 + 1] + [onrim(W1[k1], W1[k1 + 1])]
    rot = lambda P, k: [(p[0] * cos(k * TAU / ns) + p[1] * sin(k * TAU / ns), p[1] * cos(k * TAU / ns) - p[0] * sin(k * TAU / ns)) for p in P]
    circ = lambda r, n: [(r * sin(TAU * i / n), r * cos(TAU * i / n)) for i in range(n)]; bore = circ(S['hub'][0][1], 64)
    if r1: outer = circ(rend, 120); holes = [rot(win, k) for k in range(ns)]
    else:                           # one outline all round: windows, and arcs over the ends of the spokes
        outer = []; holes = []
        for k in range(ns):
            w_ = rot(win, k); nx_ = rot(win, k + 1)[0]; outer += w_; a, b = (math.atan2(*p) for p in (w_[-1], nx_)); b += TAU * (b < a); m = max(2, int((b - a) * rend / 4)); outer += [(rend * sin(a + (b - a) * i / m), rend * cos(a + (b - a) * i / m)) for i in range(1, m)]
    edge = _np.array(sum((rot(dense_, k) for dense_ in [win if not r1 else win + win[:1]] for k in range(ns)), [])); seg = _np.array([(p, q) for k in range(ns) for wk in [rot(win + (win[:1] if r1 else []), k)] for p, q in zip(wk, wk[1:])])
    def dist(P):
        P = _np.asarray(P, float); a, b = seg[:, 0], seg[:, 1]; ab = b - a; L = (ab ** 2).sum(1); o = _np.empty(len(P))
        for i in range(0, len(P), 2000): ap = P[i:i + 2000, None] - a[None]; t = _np.clip((ap * ab).sum(2) / L, 0, 1); o[i:i + 2000] = _np.sqrt(((ap - t[..., None] * ab) ** 2).sum(2)).min(1)
        return o
    def offs(d):                    # the windows' outline moved into the metal
        o = []
        for k in range(ns):
            w_ = rot(win, k); n = len(w_); Q = []; A = 0
            for i in range(n):
                a, b = (w_[i - 1], w_[(i + 1) % n]) if r1 else (w_[max(0, i - 1)], w_[min(n - 1, i + 1)]); tx, ty = b[0] - a[0], b[1] - a[1]; q = math.hypot(tx, ty); c = (w_[i][0] - ty / q * d, w_[i][1] + tx / q * d); Q.append(c)
            if k == 0:
                m_ = P2((r0 + (r1 or rend)) / 2, (h0 + 72 + l0) / 2); s = min(math.dist(p, m_) for p in Q) > min(math.dist(p, m_) for p in w_)
            if not s: Q = [(2 * w_[i][0] - Q[i][0], 2 * w_[i][1] - Q[i][1]) for i in range(n)]
            o.append(Q)
        return o
    amid = [(r, a, b) for r, a, b in op]; lo = lambda r: interp([(math.sqrt(p[0] - r0), p[1]) for p in amid], math.sqrt(max(0, r - r0))); hi = lambda r: interp([(math.sqrt(p[0] - r0), p[2]) for p in amid], math.sqrt(max(0, r - r0)))
    PR = S.get('pocket', 17.2); lug = lambda R: [[(y + R * sin(TAU * i / 40), z + R * cos(TAU * i / 40)) for i in range(40)] for y, z in [(y * ct_ + z * st_, z * ct_ - y * st_) for y, z in LUG]]; ct_, st_ = cos(math.radians(-S['turn'])), sin(math.radians(-S['turn']))          # nuts turned back: the star is turned at the end
    def skin(f, table, ds, step, extra, rings, rp):
        pts = []; E = []; F = []
        def add(L, closed=True, face=False):
            i = len(pts); n = len(L); pts.extend(L); E.extend((i + j, i + (j + 1) % n) for j in range(n if closed else n - 1))
        add(outer); add(bore); [add(h) for h in holes + lug(rp)]; nb = len(pts); mids = lug(0); clear = lambda c: all(math.dist(c, m[0]) > rp + .45 for m in mids)
        def runs(q):
            run = []
            for c in q + ([None] if None in q else []):
                if c is not None: run.append(c)
                else:
                    if len(run) > 1: add(run, False)
                    run = []
            if len(run) > 1: add(run, None not in q)
        for r in rings: runs([c if clear(c) else None for c in circ(r, 72)])
        for d in ds:
            for q in offs(d):
                g = dist(q); runs([c if g[i] > d - .02 and math.hypot(*c) < rend - .8 and clear(c) else None for i, c in enumerate(q)])          # only where it is really that far from every window
        for L, closed in extra or []:
            L = [p for p in L if math.hypot(*p) < rend - .8]; [add(rot(L, k), closed) for k in range(ns)]
        for L in (lug(rp + .8) + lug(rp + 3) if extra is not None else []): add(L)
        G = []; j = 0; y = -rend
        while y < rend: G += [(x, y) for x in _np.arange(-rend + (j % 2) * step / 2, rend, step)]; y += step * .866; j += 1
        G = _np.array(G); R_ = _np.hypot(G[:, 0], G[:, 1]); g = dist(G); A = _np.array(pts); dn = _np.array([((A - q) ** 2).sum(1).min() for q in G]) ** .5; ok = (R_ > rings[-1] + 1 if rings else R_ > 0) & (R_ < rend - step * .5) & (dn > step * .45) & _np.array([clear(q) for q in G]); pts.extend(map(tuple, G[ok]))
        v2, _, fc, ov, *_o = cdt([V(p) for p in pts], E, [], 0, 1e-5); v = _np.array([(p.x, p.y) for p in v2]); fc = _np.array([t for t in fc if len(t) == 3]); c = v[fc].mean(1)
        rc_ = _np.hypot(c[:, 0], c[:, 1]); ins = lambda poly: _inpoly(c, _np.array(poly)); m = ins(outer) & ~ins(bore)
        for h in holes + lug(rp): m &= ~ins(h)
        fc = fc[m]; r = _np.hypot(v[:, 0], v[:, 1]); d = dist(v); X = []; tl = table[-1][1]
        for (y, z), q, e in zip(v, r, d):
            if q <= tl + 1e-4: X.append(interp([(b, a) for a, b in table], q)); continue
            t = math.degrees(math.atan2(y, z)); m_ = (l0 + h0) / 2; t = (t - m_ + 36) % 72 - 36 + m_; a, b = (lo(q), hi(q)) if q > r0 and q < (r1 or 1e9) else (l0, h0); X.append(f(q, t, max(-1.05, min(1.05, 2 * (t - a) / max(.1, b - a) - 1)), e))
        at = {i: j for j, L in enumerate(ov) for i in L}; return v, X, fc, [at[i] for i in range(nb)]
    fr = lambda r, t, u, d: S['front'](r, r * math.radians(t), u, d) - (Rn - math.sqrt(max(0, Rn * Rn - (Rn - d) ** 2)) if d < Rn else 0); xout = S['xout']
    def back(r, t, u, d):
        x = S['back'](r) + S.get('hollow', 11) * sstep(r0 + 12, r0 + 30, r) * (1 - sstep(S['hol'] - 14, S['hol'], r)) * sstep(3.8, 7, d)
        if r > S['R'] - 8: x = max(x, interp(xout, r) + 1.6)
        return x + (2 - math.sqrt(max(0, 4 - (2 - d) ** 2)) if d < 2 and r < S['R'] - 12 else 0)
    A = skin(fr, S['hub'], [Rn * q for q in (.06, .24, .55, 1)] + [Rn + 3.6, Rn + 7.6], S.get('step', 5.4), S.get('lines', []), [q for x, q in S['hub'][1:]] + [S['hub'][-1][1] + 1.3], PR); B = skin(back, [(x, q) for q, x in ((q, x) for x, q in S['bhub'])], (.5, 2, 3.8, 7), 9., None, [q for x, q in S['bhub'][1:] if q < r0 - 1], 6.6)
    vs = []; fs = []; K = []; sizes = [len(L) for L in [outer, bore] + holes]; W_ = lug(1)
    for v, X, fc, at in (A, B):
        n0 = len(vs); vs += [(x * mm, p[0] * mm, p[1] * mm) for p, x in zip(v, X)]; fs += [tuple(int(n0 + i) for i in t) for t in fc]; K.append([n0 + i for i in at])
    i = sum(sizes)
    for k in range(4):              # seats of the nuts
        a, b = K[0][i:i + 40], K[1][i:i + 40]; i += 40; c0 = lug(0)[k][0]; mid = []
        for x, q in ((50.4, PR), (49.8, PR - .6), (49.6, 11), (43, 6.6)): mid.append(list(range(len(vs), len(vs) + 40))); vs += [(x * mm, (c0[0] + (p[0] - c0[0]) * q) * mm, (c0[1] + (p[1] - c0[1]) * q) * mm) for p in W_[k]]
        L = [a] + mid + [b]; fs += [(u[j], u[(j + 1) % 40], v[(j + 1) % 40], v[j]) for u, v in zip(L, L[1:]) for j in range(40)]
    i = 0
    for n in sizes: a, b = K[0][i:i + n], K[1][i:i + n]; i += n; fs += [(a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]) for k in range(n)]
    o = new('star', vs, fs, S['mat']); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    print('wheel', S['name'], 'open edges', sum(len(e.link_faces) != 2 for e in bm.edges), 'faces', len(bm.faces)); bm.to_mesh(o.data); bm.free(); return xf(o, Matrix.Rotation(-math.radians(S['turn']), 4, 'X'))
def _inpoly(c, P):
    x, y = c[:, 0], c[:, 1]; o = _np.zeros(len(c), bool); a = P; b = _np.roll(P, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: o ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return o
def slot(r_, w_, d, s0=0., rend=212):          # line round a radial slot with a round inner end, open to the rim: centre of that end, half width w_(r), moved in by d
    a = [(rend + 6 - i * 5, w_) for i in range(int((rend + 6 - r_) / 5) + 1)]; q = lambda r, s: (s0 * r + s, r); L = [q(r, w_(r) - d) for r, _ in a]; g = w_(r_) - d; n = max(4, int(g * 1.6)); return [p for p in L if p[1] > r_ + 1] + [q(r_ - g * sin(pi * i / n), g * cos(pi * i / n)) for i in range(n + 1)] + [(2 * s0 * p[1] - p[0], p[1]) for p in L[::-1] if p[1] > r_ + 1]
BH = [(47.1, 27.05), (46.2, 28.2), (46.2, 33), (45, 34), (45, 73), (46.4, 77)]; BH = [(x + NBX, r) for x, r in BH]          # hub side as on the 14 x 6 wheel
BHS = [(62, 24.05), (62.2, 26.55)] + BH          # 16 in wheels: the bore gets narrower in front, where the small cap sits; the hub's own cap stands in the wide part
def _soft(a, b, k): h = max(0, k - abs(a - b)) / k; return max(a, b) + h * h * k * .25
def designs(which, m='wheel_silver'):
    """The turn puts a nut (they stand at 0, 90, 180, 270 degrees) where the photos show it."""
    if which == '14':               # five leaf-shaped openings in a smooth disc
        J, R = 6, 177.8; h = [(80, 36), (80.5, 33.2), (82, 30.2), (85, 26.6), (90, 21), (100, 17), (110, 14.5), (120, 13.7), (130, 14.8), (138, 19), (143, 25.5), (145, 31)]
        face = [(50, 72.6), (60, 73.2), (75, 74), (90, 74.2), (110, 73.2), (130, 70), (146, 64.8), (154, 60.4), (160, 56.4), (166, 54.6), (174, 54)]
        S = dict(open=[(r, -a, a) for r, a in h], r0=80, r1=145.4, rend=158, hub=[(50.5, 27.05), (69.4, 27.3), (69.8, 51.8), (70.3, 52.3), (72.9, 52.6)], front=lambda r, s, u, d: itab(face, r) - 1.2 * (1 - sstep(0, 16, d)) * (r < 145), round=6.5, back=lambda r: interp([(77, 41.5), (90, 50), (110, 53), (135, 50), (150, 44), (158, 40)], r), hol=146, hollow=9)
        ins = [(35.5, 152), (38.5, 153.4), (47.5, 162), (52.5, 166), (54.4, 169.6), (56, 171.6), (62, 173.2), (71, 174.2), (76.6, 175.6), (79.8, 179), (82, 184)]; turn = 36.; cap = 50.6
    elif which == '15':             # five spokes that swell towards the rim
        J, R = 6, 190.5; h = [(79, 36), (79.6, 32.4), (81, 29.2), (84, 25.6), (90, 21.4), (100, 16.8), (110, 13.5), (120, 11.6), (135, 11.3), (147, 12.2), (153, 14.4), (156, 18.4), (156.8, 26)]
        crest = [(52, 72.8), (62, 73.4), (80, 74.8), (100, 76.4), (125, 78), (150, 77.8), (164, 75.8), (172, 70), (178, 62), (184, 54)]
        def fr(r, s, u, d):
            c = itab(crest, r); rib = c - 23 * sstep(5, 28, abs(s)) * sstep(76, 108, r); return _soft(rib, itab([(100, 40), (120, 54), (157, 50), (170, 50)], r) if r > 100 else 40, 2.5)
        S = dict(open=[(r, -a, a) for r, a in h], r0=79, r1=157, rend=172, hub=[(50.5, 27.05), (69.4, 27.3), (69.8, 51.8), (70.3, 52.3), (72.8, 52.6)], front=fr, round=5, step=4.0, back=lambda r: interp([(77, 41.5), (90, 46), (115, 48), (146, 47), (156, 42), (172, 38)], r), hol=150)
        ins = [(33, 164.7), (38, 165.5), (46.5, 168.5), (50, 172.4), (52, 178), (57, 184.0), (66, 186.4), (74.5, 187.6), (79.2, 191), (82, 197)]; turn = 0.; cap = 50.6
    elif which == '16t':            # five spokes that turn as they go out: crest along the edge that leads clockwise, the other side falls away
        J, R = 6.5, 203.2; ed = [(77, -45, 27), (77.6, -42.6, 23.6), (79, -40, 19.6), (82, -36.4, 14.4), (90, -28.5, 8.8), (100, -21, 4.8), (110, -16.4, 3.2), (130, -11.2, 2.6), (150, -8.6, 2.5), (170, -8.6, 2.4), (180, -10, 2.4), (190, -12.6, 2.4), (200, -7, 2.4), (208, -3.6, 2.3), (214, -3, 2.2)]
        crest = [(27, 73), (60, 73.8), (100, 77), (150, 83.5), (190, 89.4), (205, 92.5), (214, 92.6)]
        def fr(r, s, u, d): e = 1.0 - max(0, (u + 1) / 2); w_ = math.radians(interp([(p[0], p[2] - p[1]) for p in ed], r)) * r; t = max(0, e * w_ - 6) / 30; return itab(crest, r) - 17 * sstep(82, 125, r) * t ** 1.35
        S = dict(open=ed, r0=77, rend=212, hub=[(65, 24.05), (72.2, 24.1), (72.8, 24.7)], front=fr, round=4, back=lambda r: interp([(77, 41.5), (90, 45.5), (120, 48), (150, 52), (180, 58), (212, 66)], r), hol=172, shut=(-45, 27))
        ins = [(34, 176.5), (37, 177.2), (42, 180.5), (55, 185), (70, 191), (80, 197.5), (87, 206)]; turn = -23.5; cap = 23.8
    elif which == '16d':            # five twin spokes, a deep channel between the two halves
        J, R = 6.5, 203.2; h = [(81, 36), (81.6, 32.6), (83, 29.4), (86, 25.8), (92, 20.8), (100, 15.8), (110, 12.6), (120, 10.7), (135, 9.6), (150, 9.0), (175, 8.4), (200, 7.8), (217, 7.6)]; crest = [(27, 73), (60, 73.8), (100, 77.5), (150, 84), (190, 89.4), (206, 93.4), (217, 94)]
        gw = lambda r: math.radians(4.1) * max(r, 100)
        def fr(r, s, u, d): c = itab(crest, r); g = gw(r); q = g - (abs(s) if r > 100 else math.hypot(s, 100 - r)); return c - 15 * sstep(0, 2.4, q) - 2.4 * max(0, abs(s) - g) / 12 * sstep(94, 120, r)
        S = dict(open=[(r, -a, a) for r, a in h], r0=81, rend=212, hub=[(65, 24.05), (72.2, 24.1), (72.8, 24.7)], front=fr, round=3, back=lambda r: interp([(77, 41.5), (90, 45), (120, 47), (150, 52), (180, 58), (212, 66)], r), hol=172, hollow=5, lines=[(slot(100, gw, q), False) for q in (0, .5, 1.2, 1.9, 2.4)])
        ins = [(32, 176.5), (34, 176.8), (39, 179), (55, 184.5), (70, 191), (80, 197.5), (87, 206)]; turn = 0.; cap = 23.8
    elif which == '16e':            # 2003 edition: flat blades out to the rim's edge, two notches in each end
        J, R = 6.5, 203.2; h = [(78, 36), (78.6, 32.4), (80, 28.8), (83, 25), (90, 20), (100, 16.6), (110, 14.0), (125, 12.4), (150, 11.2), (175, 10.4), (190, 10.1), (217, 9.9)]; crest = [(27, 73), (55, 73.8), (75, 75), (100, 78), (150, 86), (190, 92), (210, 95), (217, 95.2)]
        S = dict(open=[(r, -a, a) for r, a in h], r0=78, rend=214, hub=[(65, 24.05), (72.2, 24.1), (72.8, 24.7)], front=lambda r, s, u, d: itab(crest, r) - 4.2 * max(0, 1 - (math.hypot(abs(s) - .0716 * r, min(0, r - 195)) / 5.2) ** 2) ** .8, round=2.2, lines=[(slot(195, lambda r: 5.2, q, g, 214), False) for q in (0, .7, 2, 3.6, 5) for g in (-.0716, .0716)], back=lambda r: interp([(77, 41.5), (90, 45.5), (120, 48), (150, 52), (180, 58), (212, 66)], r), hol=172)
        ins = [(33, 173.0), (35, 173.2), (40, 175.5), (55, 183), (70, 190.5), (80, 197.5), (87, 206)]; turn = 0.; cap = 23.8
    else:                           # 17 x 7: slim spokes with a hollow line, a plate over the hub
        J, R = 7, 215.9; h = [(76, 36), (76.6, 32.6), (78, 29.2), (81, 25), (88, 19.8), (100, 14.4), (110, 11.7), (130, 9.2), (150, 7.6), (170, 6.7), (200, 5.9), (220, 5.6), (230, 5.6)]; crest = [(27, 70), (63, 71.8), (70, 74.6), (90, 78.4), (120, 83), (160, 89.4), (200, 96), (215, 98.6), (223, 98.8), (230, 98.6)]
        S = dict(open=[(r, -a, a) for r, a in h], r0=76, rend=224, hub=[(50.5, 27.05), (68.8, 27.3), (69.2, 61.4), (69.7, 61.9), (71.6, 62.7)], front=lambda r, s, u, d: itab(crest, r) - 3.4 * math.exp(-(s / 5.0) ** 2) * sstep(82, 94, r) * (1 - sstep(165, 185, r)) - .0045 * s * s * sstep(80, 112, r), round=3.2, back=lambda r: interp([(74, 41), (90, 45.5), (120, 48), (150, 52), (180, 57), (224, 66)], r), hol=170, hollow=7, step=4.6, pocket=17.4, lines=[([(q, r) for r in range(88, 186, 5)], False) for q in (-9, -6, -3, 0, 3, 6, 9)])
        ins = [(35, 176), (38.5, 176.6), (41, 179.4), (52, 184), (55, 189), (66, 191.4), (69, 196), (82, 200), (86, 206), (93, 211)]; turn = 0.; cap = 60.8
    x = sorted([(r, a) for a, r in rimout(J, R) if a > 60]); S.setdefault('shut', (-36, 36)); S.update(name=which, R=R, J=J, bhub=BH if cap > 40 else BHS, mat=m, turn=turn, xout=x, cap=cap, ins=ins)
    return S
VAT = {'14': 180, '15': 180, '16t': 144 - 23.5 + 36, '16d': 180, '16e': 180, '17': 180}          # valve, degrees from the nut on top: opposite to a spoke
def nbwheel(which, m='wheel_silver'):
    S = designs(which, m); o = star(S); J, R = S['J'], S['R']; prof = rimout(J, R) + rimin(J, R, S['ins'] + lip(J, R)); r_ = lathe([(a * mm, r * mm) for a, r in prof], axis=(1, 0, 0), seg=63, material=m, closed=True)
    a = math.radians(VAT[which]); x0 = {'14': 40.5, '15': 38.5}.get(which, 33.); rv = R - 21; d_ = V((0, sin(a), cos(a))); hole = [cyl(V(((x0 - 3) * mm, 0, 0)) + d_ * (rv - 8) * mm, V(((x0 + 4.5) * mm, 0, 0)) + d_ * (R + 7) * mm, 6 * mm, m, 24)]; cut(r_, hole)
    o = [o, r_]
    if which in ('14', '15'): q = {'14': 154, '15': 163.4}[which]; xx = lambda r: {'14': interp([(150, 62.8), (154, 60.4), (160, 56.4)], r), '15': interp([(157, 49.8), (170, 49.8)], r)}[which]; o += [text_ring(s, q, 5.4, math.radians(VAT[which] + g), xx, 1.0, material=m) for s, g in ((f'{which}x6JJ', 72), ('JWL', -72))]
    return o
# the smooth outline of brakes.py, needed here before it is defined there
def rounded(P, n=3):               # closed smooth line through the points
    o = []; m = len(P)
    for i in range(m):
        a, b, c, e = (V((*P[(i + k) % m], 0)) for k in (-1, 0, 1, 2)); L = (c - b).length; t0 = (c - a).normalized() * min(L, (b - a).length); t1 = (e - b).normalized() * min(L, (e - c).length)
        for k in range(n): t = k / n; q = b * (2 * t ** 3 - 3 * t * t + 1) + t0 * (t ** 3 - 2 * t * t + t) + c * (3 * t * t - 2 * t ** 3) + t1 * (t ** 3 - t * t); o.append((q.x, q.y))
    return o
def nbsign(x, f=1.):                # the maker's sign since 1998: raised wing in an oval ring
    w_ = [(0, -7.6), (5.4, -1.4), (11.5, 1.6), (18.6, 3.0), (17.4, 6.4), (10.4, 5.4), (4.6, 2.2), (0, -2.6)]; w_ = w_ + [(-a, b) for a, b in w_[-2:0:-1]]; ov = [(21 * cos(t), 15.6 * sin(t)) for t in [TAU * k / 48 for k in range(48)]]; n = [(19.2 * cos(t), 13.8 * sin(t)) for t in [TAU * k / 48 for k in range(48)]]; Y_, Z_ = (0, 1, 0), (0, 0, 1)
    ring_ = loft([[V(((x + h) * mm, p[0] * f * mm, p[1] * f * mm)) for p, h in ((a, 0), (a, 1.0), (b, 1.0), (b, 0))] for a, b in zip(ov + ov[:1], n + n[:1])], 'wheel_silver', cap=False); bm = bmesh.new(); bm.from_mesh(ring_.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ring_.data); bm.free()
    return [ring_, plate([(a * f * mm, b * f * mm) for a, b in rounded(w_, 2)], 1.3 * mm, ((x + .55) * mm, 0, 0), Y_, Z_, (), 'wheel_silver', .00025)]
def nbcap(which, m='wheel_silver'):
    S = designs(which, m); R = S['cap']; h = 73.0          # inside it stands clear of the hub's own cap, 68.7
    if R < 40: return [lathe([(a * mm, r * mm) for a, r in [(h - .8, 0), (h - .8, R - 4), (h, R - 3.4), (h, R - 1), (h - .8, R), (h - 6, R - .2), (h - 6, R - 1.6), (h - 3, R - 1.8), (h - 3, 0)]], axis=(1, 0, 0), seg=56, material=m)] + nbsign(h - .8, .93)
    o = lathe([(a * mm, r * mm) for a, r in [(h - 1, 0), (h - 1, R - 12), (h, R - 6), (h - .2, R - 1), (h - 1.2, R), (h - 2.6, R), (h - 2.6, R - 1.8), (h - 2.6, R - 2.4), (h - 3, R - 8), (h - 3.2, 28), (h - 8.6, 27.6), (h - 12.6, 26.6), (h - 12.6, 25.2), (h - 3.4, 25.2), (h - 3.4, 0)]], axis=(1, 0, 0), seg=72, material=m); T_ = [cyl((.03, y * mm, z * mm), (.09, y * mm, z * mm), 18.2 * mm, m, 40) for y, z in LUG]
    if which == '17': T_ += [cyl((.03, 47 * cos(t) * mm, 47 * sin(t) * mm), (.09, 47 * cos(t) * mm, 47 * sin(t) * mm), 3.4 * mm, m, 18) for t in [pi / 4 + k * pi / 2 for k in range(4)]]
    cut(o, T_); fix_normals(o); return [o] + ([lathe([(a * mm, r * mm) for a, r in [(h - .9, 0), (h - .9, 26), (h + 1.6, 25.4), (h + 2.2, 24.4), (h + 2.2, 22.6), (h + 1.4, 22), (h + 1.4, 0)]], axis=(1, 0, 0), seg=56, material=m)] + nbsign(h + 1.4, .9) if which == '17' else nbsign(h - 1, 1.05))
def nbvalve(which):
    R = designs(which)['R']; a = math.radians(VAT[which]); d = V((0, sin(a), cos(a))); x0 = {'14': 40.5, '15': 38.5}.get(which, 33.) + 1.2; p = V((x0 * mm, 0, 0)) + d * (R - 12.5) * mm; ax = (V((1, 0, 0)) * ({'14': .30, '15': .36}.get(which, .42)) - d * .93).normalized()
    return [lathe([(-9 * mm, 0), (-9 * mm, 5.6 * mm), (-6.5 * mm, 8.6 * mm), (-4.6 * mm, 8.6 * mm), (-4.2 * mm, 5.9 * mm), (.6 * mm, 5.9 * mm), (1.4 * mm, 8.0 * mm), (3.4 * mm, 7.6 * mm), (8 * mm, 5.4 * mm), (17 * mm, 4.4 * mm), (18 * mm, 0)], p, ax, 24, 'rubber'), cyl(p + ax * 17 * mm, p + ax * 21 * mm, 3.9 * mm, 'brass', 16), cyl(p + ax * 19.5 * mm, p + ax * 29 * mm, 4.7 * mm, 'black_plastic', 18, bevel=.0012)]
TYRES = {'14': (185, 60, 177.8, 6, '185/60R14  82H'), '15': (195, 50, 190.5, 6, '195/50R15  82V'), '16': (205, 45, 203.2, 6.5, '205/45R16  83W'), '17': (205, 40, 215.9, 7, '205/40R17  80W')}
def nbtyre(which):
    """The 185/60R14 of 1996, warped to the other size: beads on the rim, height and width from the size printed on it."""
    w_, asp, R, J, name = TYRES[which[:2]]; o = tyre(name)
    if which == '14': return o
    H = w_ * asp / 100; top = R + H; dj = (J - 6) * 12.7; ds = (w_ - 185) / 2; dt = ds + 3; k = 25.8; lo = lambda r: R - 177.8 + r if r <= 177.8 else R + (r - 177.8) * (H - k) / (263 - 177.8) if r < 263 else top - (R0 - r); dw = lambda r: interp([(177.8, dj), (206, lerp(dj, ds, .8)), (225, ds), (263, dt)], r)
    for q in o:
        q.data = q.data.copy()
        for v in q.data.vertices:
            x, y, z = v.co; r = math.hypot(y, z) / mm; f = lo(r) / r; s = 1 if x > 0 else -1; xx = abs(x) / mm; g = (xx + dw(r)) / xx if r < 262 and xx > 30 else 1 + dt / 87; v.co = (x * g, y * f, z * f)
    return o
