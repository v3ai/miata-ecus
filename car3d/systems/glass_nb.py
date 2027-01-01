# Rear window of the second generation (1999-2005): one pane of tinted glass, bonded into the cloth, with heater wires; no zip. Run from glass.py, whose names it uses.
# Outline from a photo from behind whose camera was worked out from the lamps and the boot lid: 0.82 m wide below, 0.73 above, 0.32 high, round corners; ten wires and the rubber frame from photos of a loose pane.
def pane(P, o): return [rf(t, q) + nrm(rf, t, q, ref=CR) * o for t, q in P]
gk = lambda k: grow(rw, k)
part('gl_top_window', shell([[rf(W0[0] + (t - W0[0]) * r, W0[1] + (q - W0[1]) * r) - A((0, .0008, .0010)) for t, q in rw] for r in (.02, .2, .4, .6, .78, .9, 1.0, 1.035)], .0032, 'glass', CR, True, True))
wl = gk(.012); wn = [nrm(rf, *q, ref=CR) for q in wl]
rb_ = [(-.0110, -.0050), (.0090, -.0050), (.0100, -.0010), (.0085, .0016), (.0040, .0030), (-.0050, .0028), (-.0095, .0010)]
_s = 1 if np.dot(np.cross(unit(rf(*wl[1]) - rf(*wl[0])), wn[0]), rf(*W0) - rf(*wl[0])) < 0 else -1      # 'side' of the profile: + = away from the pane
part('gl_top_window_border', sweep([rf(*q) for q in wl], [(_s * a, b) for a, b in rb_][::_s], wn, 'rubber', True), ann(rw, rz, 5), stitches([p + n * .0012 for p, n in zip(*on(rf, gk(.050)))], on(rf, gk(.050))[1]))      # rubber frame and the cloth around it, which moves with the pane
def on_pane(x, q, d=.0046): t = rear_x(x, q); return rf(t, q) - nrm(rf, t, q, ref=CR) * d      # inner face of the pane
hw = lambda q: float(np.interp(q, [.235, .875], [.367, .412])) - .034 - .10 * max(0, .36 - q, q - .74)
qs = np.linspace(.285, .825, 10); wires = []
for q in qs: P = [on_pane(x, q) for x in np.linspace(-hw(q), hw(q), 60)]; wires.append(sweep(P, [(-.0005, -.00012), (.0005, -.00012), (.0005, .00012), (-.0005, .00012)], [nrm(rf, rear_x(x, q), q, ref=CR) for x in np.linspace(-hw(q), hw(q), 60)], 'copper'))
for s in (-1, 1):
    qq = np.linspace(.300, .810, 30); wires.append(sweep([on_pane(s * (hw(q) + .002), q) for q in qq], [(-.0035, -.00016), (.0035, -.00016), (.0035, .00016), (-.0035, .00016)], [nrm(rf, rear_x(s * hw(q), q), q, ref=CR) for q in qq], 'copper'))
    c_ = on_pane(s * (hw(.745) - .010), .745, .0062); u_ = unit(on_pane(s * hw(.745), .745) - on_pane(s * (hw(.745) - .02), .745)); v_ = unit(on_pane(s * hw(.745), .785) - on_pane(s * hw(.745), .725)); wires.append(obox(c_, (.026, .012, .0026), u_, v_, 'white_plastic' if s < 0 else 'zinc', .0008))
    wires.append(tube(smooth_path([tv(c_), tv(on_pane(s * (hw(.80) + .012), .80, .010)), tv(on_pane(s * (hw(.93) + .020), .945, .012)), tv(on_pane(s * (hw(.96) + .030), .985, .016))], 6), .0013, 'black_plastic', 8))
part('gl_top_window_wires', *wires)
rear_cloth = []
