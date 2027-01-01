"""Removable hardtop (option): painted plastic shell with a glass window, its seals and its six locks. Run by options.py in its own namespace.
Shape: one cubic surface and the window's line in hardtop.json, solved from four photos of 1990s cars with this top. The pieces and their places follow the exploded drawing of the maker's 1999 book (section 09-16).
Thickness of the shell, the inner panel, sections of the seals and the exact place of the side locks are estimates. The top itself is the same for all years; its rear edge follows the deck of the year."""
def hardtop():
    import ast, json as js, numpy as np, panelkit as pk, skin as K
    from mathutils import Matrix, Vector as V
    A = np.array; D_ = js.load(open(f'{HERE}/../hardtop.json')); CP = A(D_['surface']); na, nb = CP.shape[:2]; SX, SY = .62, 1.32; ss = pk.ss; PAINT = 'paint'
    def raw(a, b): return np.einsum('pi,pj,ijk->pk', pk.bs(na, np.clip(a, 0, 1)), pk.bs(nb, np.clip(b, 0, 1)), CP)
    dk = K.CURVES['deck_e'][::-1]; l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(dk, axis=0), axis=1))]; l_ /= l_[-1]; ta = np.linspace(0, 1, 61); e0 = raw(ta, ta * 0 + 1); d_ = np.stack([np.interp(ta, l_, dk[:, k]) for k in range(3)], 1) + [0, 0, .010] - e0; d_[0, 0] = 0
    def S(p, q):                    # p, q: the surface's two directions in about metres
        p, q = np.atleast_1d(p) / SX, np.atleast_1d(q) / SY; sg = np.where(p < 0, -1., 1.); o = raw(abs(p), q) + np.stack([np.interp(abs(p), ta, d_[:, k]) for k in range(3)], 1) * ss((q - .70) / .30)[:, None]; o[:, 0] *= sg; return o
    def surf(p, q, dp=0, dq=0):
        p, q = np.atleast_1d(np.asarray(p, float)), np.atleast_1d(np.asarray(q, float)); h = 1e-4
        if not dp and not dq: o = S(p, q)
        else: u, v = (p * 0 + h, q * 0) if dp else (p * 0, q * 0 + h); p_, q_ = np.clip(p, -SX + 2 * h, SX - 2 * h), np.clip(q, 2 * h, SY - 2 * h); o = (S(p_ + u, q_ + v) - S(p_ - u, q_ - v)) / (2 * h)
        return o
    def normals(p, q):
        n = np.cross(surf(p, q, 1, 0), surf(p, q, 0, 1)); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; n *= np.where((n * (S(p, q) - [0, 1.62, .75])).sum(1) < 0, -1, 1)[:, None]; return n
    def place(P, d): n = normals(P[:, 0], P[:, 1]); return S(P[:, 0], P[:, 1]) + n * np.broadcast_to(np.asarray(d, float), (len(P),))[:, None], n
    SK = pk.Skin(surf, normals, place, [], [])
    win = A(D_['window']) * [SX, SY]; n = len(win); half = np.vstack([win[:n // 2 + 1]]); half[[0, -1], 0] = 0          # from the upper middle round to the lower middle
    if half[10, 0] < 0: half = half * [-1, 1]
    ln = lambda a, b, m=90: np.stack([np.linspace(a[0], b[0], m), np.linspace(a[1], b[1], m)], 1); E0 = 1e-4
    rim = pk.cat(ln((0, 0), (SX, 0)), ln((SX, 0), (SX, SY), 140), ln((SX, SY), (0, SY)), half[::-1]); near_w = lambda q: abs(pk.poly_dist(q, half)[0]) < 5e-4
    fl = lambda q: np.select([near_w(q), q[:, 1] < .001, q[:, 1] > SY - .001], [.0075, .0012, .0030], .0085)      # low at the front and rear edge, where the rubbers of header and deck lie below
    # the shell, its ledge under the glass, the inner panel
    W3, WN = surf(win[:, 0], win[:, 1]), normals(win[:, 0], win[:, 1]); t = np.roll(W3, -1, 0) - np.roll(W3, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; WB = np.cross(t, WN); WB *= np.sign(((W3.mean(0) - W3) * WB).sum(1).mean()); cl = lambda q: np.vstack([q, q[:1]]); at = lambda u, h: cl(W3 + WB * u + WN * h)          # u into the window, h outward
    ledge = pk.strip([at(-.0022, -.0090), at(.0160, -.0095), at(.0170, -.0110), at(.0170, -.0170)], PAINT, 'ledge', .0015); part('op_ht_shell', pk.panel('ht_shell', rim, mirror_a0=True, sk=SK, gap=0, step=.014, bstep=.010, fl_at=fl), ledge, smooth=50)
    part('op_ht_lining', pk.panel('ht_lining', rim, mirror_a0=True, sk=SK, gap=lambda q: np.where(near_w(q), -.0165, .027), lift=-.0155, step=.022, bstep=.014, flange=.004, material='black_plastic'), smooth=50)
    # the window: glass, heating lines, moulding
    hw = half.copy(); g = pk.panel('ht_glass', hw, mirror_a0=True, sk=SK, gap=.0035, roll=.0006, flange=0, lift=-.0022, step=.030, bstep=.012, material='glass_clear'); mod(g, 'SOLIDIFY', thickness=.0035, offset=-1 if sum(p.normal.z for p in g.data.polygons) > 0 else 1); apply(g); part('op_ht_glass', g, smooth=40)
    heat = []; ends = []; pc = np.linspace(-SX, SX, 181); qc = np.linspace(.50 * SY, SY, 160); Zc = np.stack([S(qc * 0 + p_, qc)[:, 2] for p_ in pc])
    for z in np.linspace(.935, 1.112, 13):          # level lines on the glass, 32 mm away from its edge
        q = A([np.interp(-z, -c, qc) for c in Zc]); Q = np.stack([pc, q], 1); ok = pk.inside(Q, win) & (abs(pk.poly_dist(Q, np.vstack([win, win[:1]]))[0]) > .032); m = len(pc) // 2; a = m
        if not ok[m]: continue
        while ok[a - 1]: a -= 1
        Q = Q[a:len(pc) - a]; X, N = place(Q, -.0060); t_ = np.gradient(X, axis=0); t_ /= np.linalg.norm(t_, axis=1)[:, None]; T = np.cross(t_, N); heat.append(pk.strip([X - T * .0005, X + T * .0005], 'grey_plastic', 'line')); ends.append((X[0], X[-1], N[0], N[-1]))
    for s in (0, 1): P = A([e[s] for e in ends]); N = A([e[2 + s] for e in ends]); o = A([-1. if s == 0 else 1., 0, 0]); heat.append(pk.strip([P, P + o * .006], 'grey_plastic', 'bar'))
    a, b = V(ends[0][1]) + V((.003, 0, 0)), V(W3[np.argmin(abs(W3[:, 0] - .52) + (W3[:, 1] < 2.1) * 9)]); heat += [tube(smooth_path([a, a + (b - a) * .5 + V((0, -.010, -.010)), b + V((0, -.030, -.012)), b + V((-.010, -.050, -.045))], 6), .0016, 'hose', 10), box(b + V((-.010, -.050, -.056)), (.016, .011, .024), 'white_plastic', .001)]; part('op_ht_heater', *heat, smooth=40)
    part('op_ht_moulding', pk.strip([at(.0030, -.0085), at(-.0006, -.0030), at(-.0016, .0006), at(.0000, .0018), at(.0045, .0016), at(.0090, .0000), at(.0098, -.0016), at(.0060, -.0021)], 'rubber', 'moulding', .0010), smooth=60)
    # seals along the edges
    def along(P, N, U, prof, m, close=True):          # profile [(u, h)]: u along U, h along N, in metres, dragged along the points P
        r = [P + U * u + N * h for u, h in prof]; r = [A(x) for x in r]; o = loft([[tuple(x[i]) for x in r] for i in range(len(P))], m); return o
    oval = lambda u, h, a, b, n=18: [(u + a * math.cos(TAU * i / n), h + b * math.sin(TAU * i / n)) for i in range(n)]
    def edge(p, q): X, N = S(p, q), normals(p, q); t = np.gradient(X, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; U = np.cross(t, N); c = A([0, 1.70, .95]); U *= np.sign(((c - X) * U).sum(1).mean()); return X, N, U
    x = np.linspace(-.955 * SX, .955 * SX, 81); X, N, U = edge(x, x * 0 + .004); part('op_ht_seal_front', along(X, N, U, oval(.0205, -.0165, .0080, .0055), 'rubber'), along(X, N, U, [(.0125, -.0100), (.0290, -.0100), (.0290, -.0125), (.0125, -.0125)], 'rubber'), smooth=60)
    y = np.linspace(.010, .985, 110) * SY; X, N, U = edge(y * 0 + SX - .001, y); k_ = lambda f, pid, *o, **k: (part(pid + '_l', *o, **k), part(pid + '_r', mirror(PARTS[pid + '_l'], 'tmp_m'), **k))
    k_(0, 'op_ht_retainer', along(X, N, U, [(.0040, -.0095), (.0240, -.0095), (.0240, -.0120), (.0230, -.0120), (.0230, -.0105), (.0050, -.0105), (.0050, -.0112), (.0040, -.0112)], 'steel'), smooth=40)
    k_(0, 'op_ht_seal_side', along(X, N, U, [(.0062, -.0110), (.0218, -.0110), (.0214, -.0150), (.0206, -.0195), (.0180, -.0222), (.0150, -.0205), (.0120, -.0150), (.0080, -.0128), (.0062, -.0122)], 'rubber'), smooth=60)
    x = np.linspace(-.985 * SX, .985 * SX, 161); X, N, U = edge(x, x * 0 + SY - .001); Z = X * 0 + [0, 0, 1.]; H = U.copy(); H[:, 2] = 0; H /= np.linalg.norm(H, axis=1)[:, None]
    part('op_ht_seal_rear', along(X, Z, H, [(-.0030, -.0006), (.0120, -.0012), (.0150, -.0040), (.0135, -.0090), (.0085, -.0098), (.0060, -.0075), (.0035, -.0095), (.0018, -.0085), (.0014, -.0034), (-.0060, -.0034), (-.0068, -.0020)], 'rubber'), smooth=60)
    part('op_ht_edge_protector', along(X, N, U, [(.0200, -.0110), (.0262, -.0110), (.0262, -.0195), (.0250, -.0195), (.0250, -.0122), (.0212, -.0122), (.0212, -.0195), (.0200, -.0195)], 'rubber'), smooth=60)
    # locks: the drawing of the soft top's latch, which the book shows for this top too; its text runs here with the few helpers it needs
    src = open(f'{HERE}/glass.py').read(); need = {'unit', 'smooth', 'lsq', 'tv', 'sweep', 'rp', '_fr', 'screw', 'obox', 'hy', 'hz'}; G_ = {k: v for k, v in globals().items()}; G_.update(np=np, A=A, skin=K, Matrix=Matrix, V=V, JX=A((1., 0, 0))); tree = ast.parse(src); hold = {}
    for nd in tree.body:
        tg = {y.id for t_ in nd.targets for y in ast.walk(t_) if isinstance(y, ast.Name)} if isinstance(nd, ast.Assign) else set()
        if isinstance(nd, ast.FunctionDef) and nd.name in need or tg & {'S_HDR', '_o', '_m', 'HDY', 'HDZ', 'HY0', 'HZ0'}: exec(compile(ast.Module([nd], []), 'glass', 'exec'), G_)
    G_['both'] = lambda pid, *o, **k: hold.__setitem__(pid, join(list(o))); exec(compile(open(f'{HERE}/glass_nb_latch.py').read(), 'glass_nb_latch', 'exec'), G_); bpy.data.objects.remove(hold.pop('gl_top_striker')); LX, LY, LZ = G_['LX'], G_['LY'], G_['LZ']
    nm = {'gl_top_latch_base': 'base', 'gl_top_latch_lever': 'lever', 'gl_top_latch_hook': 'hook'}; un = G_['M_T'].inverted()
    i = np.argmin([np.linalg.norm(c) for c in [S(a_ * SX, b_ * SY)[0] - [.650, 1.835, 1.000] for a_ in np.linspace(.6, .97, 30) for b_ in np.linspace(.8, .99, 30)]]); a_, b_ = np.linspace(.6, .97, 30)[i // 30], np.linspace(.8, .99, 30)[i % 30]; P0, N0 = S(a_ * SX, b_ * SY)[0], normals(a_ * SX, b_ * SY)[0]; dn = A([0, -.12, -1.]); dn = dn - N0 * (dn @ N0); dn /= np.linalg.norm(dn); R = Matrix(list(zip(np.cross(-dn, N0), -dn, N0))).to_4x4(); M2 = Matrix.Translation(V(P0 - N0 * .0300)) @ R @ Matrix.Translation(V((-LX, -LY, -LZ))) @ un; print('SIDE LOCK on the shell at', P0.round(3), 'normal', N0.round(3), 'down', dn.round(3))
    for k, v in nm.items():
        t2 = copy(hold[k], 'side_' + v); t2.data.transform(M2); k_(0, 'op_ht_toplock_' + v, hold[k], smooth=40); k_(0, 'op_ht_sidelock_' + v, t2, smooth=40)
    bar = M2 @ V(G_['tv'](G_['BAR'])); bar = M2 @ (G_['M_T'] @ V(tuple(G_['BAR']))); foot = V((float(bar.x) + .0045, float(bar.y), .8430)); n_ = V(N0); print('side striker: bar at', [round(c, 4) for c in bar])
    k_(0, 'op_ht_sidestriker', loft([[tuple(V((foot.x + a, foot.y + b, z))) for a, b in ((-.0012, -.016), (.0012, -.016), (.0012, .016), (-.0012, .016))] for z in (foot.z, bar.z - .010)], 'zinc'), tube(fillet_path([bar + V((.0045, -.013, -.014)), bar + V((.0, -.013, -.0035)), bar + V((0, .013, -.0035)), bar + V((.0045, .013, -.014))], .004), .0024, 'zinc', 12), box(foot + V((0, 0, .001)), (.026, .034, .0024), 'zinc', .0008), *[bolt(foot + V((.007, b, .0022)), (0, 0, 1), .006, .010, 'zinc') for b in (-.010, .010)], smooth=40)
    # rear deck locks over the seam at the boot lid's front corners
    te = K.CURVES['trunk_e']; c = te[np.argmax(te[:, 0])]; cx = float(c[0]) - .0165; ye = float(np.interp(-cx, -dk[:, 0][::-1] if dk[0, 0] > dk[-1, 0] else -dk[::-1, 0], dk[::-1, 1])); zt = lambda x, y: float(K.top_z(A([x]), A([y]))[0]); y0 = ye + .0006; print('DECK LOCK x', round(cx, 4), 'edge of the top at y', round(ye, 4)); L = .061
    sec = [(0, .0195, .0205, .0135), (.003, .0205, .0235, .0150), (.0185, .0205, .0235, .0150), (.0245, .0205, .0230, .0150), (.040, .0200, .0205, .0145), (.055, .0190, .0140, .0135), (L, .0178, .0098, .0125)]; rows = []; up = .0042 if YEAR < 1999 else 0
    if YEAR < 1999: sec = [(float(np.interp(r[0], [0, .0245, L], [0, .0245, .0455])), *r[1:]) for r in sec]      # shorter: clear of the boot lid's front corners at its stop
    for dy, w, h, w2 in sec: h += up; lo = .0082 if dy < .020 else .0032; y = y0 + dy; z = zt(cx, ye + .035) + (zt(cx, ye + .060) - zt(cx, ye + .010)) / .050 * (y - ye - .035); rows.append([(cx + a, y, z + b) for a, b in ((-w, lo), (-w, h * .55), (-w2, h - .0012), (-w2 + .0015, h), (w2 - .0015, h), (w2, h - .0012), (w, h * .55), (w, lo))])
    cov = loft(rows, 'chrome'); bevel(cov, .0008, 2); k_(0, 'op_ht_decklock_cover', cov, smooth=40)
    Pd, Nd = S(SX * .93, SY * .985)[0], None; z = zt(cx, ye + .02); knob = YEAR < 1999          # those cars have a round stud on the plate: the lock's foot is a fork round it
    plate_ = join([box((cx + a, ye + .0347, z + .0042), (.0075, .0245, .0026), 'zinc', .0006) for a in (-.0145, .0145)]) if knob else box((cx, ye + .0385, z + .0042), (.030, .032, .0026), 'zinc', .0006); arm = loft([[(cx + a, yy, zz + b) for a, b in ((-.018, 0), (.018, 0), (.018, .0016), (-.018, .0016))] for yy, zz in (*(() if knob else ((ye + .034, z + .0052),)), (ye + (.0180 if knob else .0225), z + .0068), (ye - .004, z + .0086), (ye - .014, z + .0112), (ye - .026, z + .0172))], 'zinc')
    k_(0, 'op_ht_decklock', plate_, arm, *[bolt(V((cx + a, ye + b, z + .0055)), (0, 0, 1), .006, .012, 'zinc') for a, b in (((-.0145, .0375), (.0145, .0375)) if knob else ((-.007, .0320), (.007, .0320), (0, .0460)))], smooth=40)
    for o in hold.values(): pass
hardtop()
