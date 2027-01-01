"""System `intake` (in_): the air path from the fresh-air duct behind the left headlight to the intake ports, throttle, idle valve, fuel rail and injectors,
coils and leads, exhaust gas recirculation, tank vapour system and the vacuum hoses. 1996-97 US car, 1.8 BP.

Where it meets the other systems (metres, car axes; head, exhaust and cooling points as in JOINTS.md):
  intake face of the head  plane x = -0.084; port centres (-0.084, CYL_Y[i], 0.6045), opening 50 (along y) x 30 (up) mm, oval; 1 mm gasket, then the flange
  flange screws M8         upper row z = 0.6325, five from CYL_Y[0] - 0.045 in steps of 0.0905 / 0.091, lower row z = 0.5765 at y = CYL_Y
  injectors sit in the head: axis through (-0.080, CYL_Y[i], 0.620) along (-0.53, 0, 0.85), i.e. up and outwards; the flange has a notch for each
  fuel feed / return pipes end at (-0.345, CYL_Y[0] + 0.031, 0.596) / (-0.345, CYL_Y[0] + 0.113, 0.596), pointing to -x
  gas pipe screws onto the nipple of the exhaust manifold: sealing end (0.122, 0.153, 0.572), axis +y
Places in the bay are taken from Mazda's photo of the 1995 car from above, scaled on the spring towers.
Everything on the engine is written in the engine's own y, with cylinder 1 at 0.075, and moved as a whole at the end (EY); body-mounted pieces are written in car axes.
"""
from lib import *
from engine_if import COMB, VALLEY_Z, DECK_Z
import os
reset()
_lathe = lathe
def lathe(profile, *a, closed=False, **k):
    """Turned piece; a profile that does not start or end on the axis gets a flat end there, so that every piece is a closed solid."""
    p = list(profile)
    if not closed: p = ([(p[0][0], 0)] if p[0][1] > 1e-7 else []) + p + ([(p[-1][0], 0)] if p[-1][1] > 1e-7 else [])
    return _lathe(p, *a, closed=closed, **k)
PX, PZ = -.084, .6045
EY = CYL_Y[0] - .075; CYL_Y = [y - EY for y in CYL_Y]                      # engine's own y
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

# ------------------------------------------------------------------------------------------------ helpers
def cast(objs, vox=.0022, it=5, tri=0, material='cast_alu'):
    """One casting out of overlapping bodies: united on a voxel grid, corners run together like cast fillets."""
    o = join(objs); mod(o, 'REMESH', mode='VOXEL', voxel_size=vox, adaptivity=0); mod(o, 'SMOOTH', factor=.5, iterations=it); apply(o)
    n = tris(o); tri *= .48
    if tri and n > tri: mod(o, 'DECIMATE', ratio=tri / n); apply(o)
    o.data.materials.clear(); o.data.materials.append(mat(material)); fix_normals(o); return o
def sweep(path, shape, side=Y, material='cast_alu', wall=0, seg=32, exp=2.0, cap=True, name='sweep'):
    """Sweep a superellipse along a path. shape(t) -> (half size along `side`, half size across[, exponent]); wall > 0 makes an open pipe."""
    P = [V(p) for p in path]; n = len(P); side = V(side); O, I = [], []
    for i in range(n):
        T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); a = (side - T * side.dot(T)).normalized(); b = T.cross(a); s = shape(i / (n - 1)); e = 2 / (s[2] if len(s) > 2 else exp)
        f = lambda A, B: [P[i] + a * (A * math.copysign(abs(math.cos(TAU * k / seg)) ** e, math.cos(TAU * k / seg))) + b * (B * math.copysign(abs(math.sin(TAU * k / seg)) ** e, math.sin(TAU * k / seg))) for k in range(seg)]
        O.append(f(s[0], s[1]))
        if wall: I.append(f(s[0] - wall, s[1] - wall))
    return loft(O + I[::-1], material, name, closed=True) if wall else loft(O, material, name, cap)
def xf(o, M): apply(o); o.data.transform(M); return o
def frame(at, z, x):
    """Matrix that puts a piece built along +z at the origin to `at`, z along `z`, its +x towards `x`."""
    z = V(z).normalized(); x = V(x); x = (x - z * x.dot(z)).normalized(); M = Matrix((x, z.cross(x), z)).transposed().to_4x4(); M.translation = V(at); return M
def rr(w, h, r, n=5): return round_poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, n)
def pri(w, h, r, c, length, axis=Y, u=X, material='black_plastic', bev=.001, holes=()):
    """Rounded bar: outline w (along u) x h, centred at c, `length` along axis."""
    a = V(axis).normalized(); u = V(u); v = a.cross(u); return plate(rr(w, h, r), length, c, u, v, holes, material, bev)
def rrs(z, x0, x1, y0, y1, r, n=5):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; return [(cx + a, cy + b, z) for a, b in rr(x1 - x0, y1 - y0, r, n)]
def barb(at, axis, r=.004, L=.018, material='brass'):
    return lathe([(-.004, 0), (-.004, r), (L * .3, r), (L * .55, r), (L * .68, r * 1.22), (L * .78, r * 1.22), (L, r * .92), (L, r * .55), (0, r * .55), (0, 0)], at, axis, 14, material)
def vh(pts, r=.0036, material='hose', n=6, wall=.0014, seg=8): return tube(smooth_path(pts, n), r, material, seg, wall=wall)
def big(pts, r, n=5, wall=.0035, seg=14): return tube(smooth_path(pts, n), r, 'hose', seg, wall=wall)
def clip(c, axis, r, ear, w=.008):
    """Spring clip with two finger tabs, as Mazda fits on water, vapour and fuel hoses."""
    a = V(axis).normalized(); e = V(ear); e = (e - a * e.dot(a)).normalized(); s = a.cross(e); c = V(c); o = [ring(c, a, r + .0010, r - .0002, w, 'zinc', 24, .0002)]
    for k in (-1, 1): o.append(plate(rr(w * .62, .0085, .0012, 2), .0010, c + e * (r + .0045) + s * k * .0028 + a * k * w * .16, a, e, (), 'zinc', .0002))
    return join(o)
def rbox(c, size, M, material, bev=.0005):
    """Box with its edges along the columns of M (three unit vectors)."""
    R = Matrix([V(m) for m in M]).transposed(); return box(c, size, material, bev, 1, rot=R)
def screwclamp(c, axis, r, ear, w=.012, q='zinc'):
    """Wide band clamp with a cross screw and its nut, on the big air hoses."""
    a = V(axis).normalized(); e = V(ear); e = (e - a * e.dot(a)).normalized(); s = a.cross(e); c = V(c)
    o = [ring(c, a, r + .0012, r - .0003, w, q, 48, .0003)] + [ring(c + a * w * k, a, r + .0018, r, .0014, q, 48, .0003) for k in (-.32, .32)]
    for k in (-1, 1): o.append(pri(w * .9, .013, .002, c + e * (r + .0055) + s * k * .0065, .0016, s, a, q, .0003))
    h = c + e * (r + .0065); return join(o + [cyl(h - s * .016, h + s * .013, .0021, q, 10), cyl(h + s * .013, h + s * .017, .0045, q, 14, bevel=.0008), rbox(h - s * .0095, (.004, .007, .007), (s, a, e), q)])
def sock(at, out, up, pins=2, w=None, h=.0125, d=.019, material='black_plastic', latch=True):
    """Fixed half of a sealed plug: shroud, floor, pins, catch."""
    out, up = V(out).normalized(), V(up); up = (up - out * up.dot(out)).normalized(); u = up.cross(out); at = V(at); w = w or .0085 + .0048 * pins
    o = [plate(rr(w, h, .0026), d, at + out * d / 2, u, up, [rr(w - .0028, h - .0028, .0016)], material, .0004), plate(rr(w - .001, h - .001, .002), .003, at + out * .0015, u, up, (), material, .0004), plate(rr(w + .0022, h + .0022, .003), .0025, at + out * .001, u, up, (), material, .0005)]
    for k in range(pins): o.append(plate(rr(.0022, .0008, .0002, 1), .012, at + u * (k - (pins - 1) / 2) * .0048 + out * .008, u, up, (), 'brass', .0001, seg=1))
    if latch: o += [plate([(0, 0), (.0022, .0015), (.0022, .006), (0, .006)], .005, at + up * h / 2 + out * (d - .008), up, out, (), material, .0002)] + [rbox(at + up * (h / 2 + .0006) + u * w * k + out * d * .45, (.0014, .0016, d * .8), (u, up, out), material, .0002) for k in (-.3, .3)]
    return join(o)
def cut(o, tools):
    """Boolean difference, tool by tool; if one solver eats the body, the next one takes over."""
    apply(o)
    for i, t in enumerate(tools if isinstance(tools, (list, tuple)) else [tools]):
        apply(t); keep = o.data.copy(); n = len(keep.vertices); bb = lambda: [f(v.co[k] for v in o.data.vertices) for f in (min, max) for k in range(3)]; b0 = bb()
        for sv in ('EXACT', 'MANIFOLD', 'FLOAT'):
            mod(o, 'BOOLEAN', operation='DIFFERENCE', object=t, solver=sv); apply(o)
            if len(o.data.vertices) > n * .45 and all(b >= a - 1e-4 for a, b in zip(b0[:3], bb()[:3])) and all(b <= a + 1e-4 for a, b in zip(b0[3:], bb()[3:])): break      # a cut body never grows
            print('cut', o.name, 'tool', i, sv, 'failed', n, len(o.data.vertices)); o.data = keep.copy()
        bpy.data.objects.remove(t)
    o.data.validate(); return o
def group(prefixes, d):
    """Move finished parts (each mesh once)."""
    M = Matrix.Translation(V(d)); done = set()
    for k, o in PARTS.items():
        if k.startswith(tuple(prefixes)) and o.data.name not in done: o.data.transform(M); done.add(o.data.name)
def _fr(a):
    r = Z if abs(a.z) < .9 else X; u = a.cross(r).normalized(); return a, u, a.cross(u).normalized()
def screw(at, axis, d=.005, L=.012, material='zinc_yellow'):
    """Cross-head screw; `at` = underside of the head."""
    a, u, w = _fr(V(axis).normalized()); at = V(at); o = [lathe([(0, 0), (0, d * .95), (d * .35, d * .9), (d * .6, d * .6), (d * .65, 0)], at, a, 16, material), cyl(at - a * L, at + a * .0004, d / 2, material, 10)]
    return join(o + [rbox(at + a * d * .60, (d * A, d * B, d * .14), (u, w, a), 'steel_dark', 0) for A, B in ((1, .16), (.16, 1))])

WR = .0035                                          # plug leads: the wire is 7 mm thick
def printed(P, s0, words, size, col='zinc_yellow', up=(0, 0, 1), r=WR):
    """Print along the top of a wire: the letters are bent round the wire and follow its path from the length s0 on."""
    o = text(words, (0, 0, 0), size, (1, 0, 0), (0, 1, 0), .00008, col, align='LEFT'); d = [0]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    for h in (-.0009, 0, .0009): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, h, 0), plane_no=(0, 1, 0))          # so that long strokes follow the round of the wire
    bm.to_mesh(o.data); bm.free(); P = P[::-1]
    for a, b in zip(P, P[1:]): d.append(d[-1] + (b - a).length)
    for v in o.data.vertices:
        q = max(0, min(d[-1] - 1e-6, s0 + v.co.x)); i = max(k for k in range(len(d)) if d[k] <= q); i = min(i, len(P) - 2); t = (P[i + 1] - P[i]).normalized(); c = P[i].lerp(P[i + 1], (q - d[i]) / (d[i + 1] - d[i])); w = V(up).cross(t).normalized(); n = t.cross(w)
        an = v.co.y / r; v.co = c + (n * math.cos(an) + w * math.sin(an)) * (r + .00006 + v.co.z)
    return o
def dome(r, z0, k=7): return [(z0 + r * math.sin(math.pi / 2 * i / k), r * math.cos(math.pi / 2 * i / k) if i < k else 0) for i in range(k + 1)]
def lead(n, y, F, d, T, e, mid, sleeve):
    """Plug lead n: boot on the plug at y with its neck along d, boot on the coil tower T (top) with its neck along e, wire over the points mid. F: height of the cover's valley."""
    c = V((0, y, F + .0098)); d, T, e = V(d).normalized(), V(T), V(e).normalized()
    # plug boot: one rubber moulding; its flat disc lies on the cover and shuts the well, the plug's neck of porcelain sits in its lower end
    b = lathe([(.6192, 0), (.6192, .0084), (.6205, .0094), (.6300, .0098), (.6700, .0092), (.7000, .0092), (.7035, .0100), (.7040, .0128), (.7060, .0130), (.7070, .0122), (.7090, .0122), (.7100, .0130), (.7120, .0130), (F - .0008, .0122), (F + .0001, .0124), (F + .0001, .0183), (F + .0006, .01875), (F + .0024, .01875), (F + .0030, .0182), (F + .0030, .0150), (F + .0046, .0147), (F + .0048, .0126), (F + .0062, .0123), (F + .0064, .0114)] + dome(.0114, F + .0070, 7), (0, y, 0), Z, 40, 'rubber')
    union(b, lathe([(0, 0), (0, .0088), (.0175, .0088), (.0185, .0084), (.0187, .0072), (.0275, .0068), (.0285, .0060), (.0285, 0)], c, d, 24, 'rubber'))
    cut(b, [lathe([(.6100, 0), (.6100, .0060), (.6200, .0058), (.6420, .0053), (.6440, .0042), (.6560, .0042), (.6570, .0021), (.7250, .0021), (.7265, 0)], (0, y, 0), Z, 20, 'rubber'), lathe([(-.0005, 0), (-.0005, .0016), (.0098, .0016), (.0100, WR + .00005), (.0300, WR + .00005), (.0300, 0)], c, d, 20, 'rubber')])
    rod_ = [lathe([(.6432, .0032), (.6432, .0040), (.6558, .0040), (.6558, 0), (.6528, 0), (.6528, .0032)], (0, y, 0), Z, 16, 'brass', closed=True), cyl((0, y, .6557), (0, y, F + .0090), .0019, 'steel', 12)]        # clip on the plug's terminal and the rod up to the wire
    mk = [text(str(n), (.0166 if n != 3 else .0163, y + .0010, F + .0030), .0036, (0, 1, 0), (-1, 0, 0), .0002, 'rubber'), box((0, y, F + .01835), (.0100, .0006, .0004), 'rubber', 0), cyl((0, y - .0108, F + .0075), (0, y - .0125, F + .0075), .0013, 'rubber', 10, bevel=.0003)]
    # coil boot: skirt over the tower, round cap, neck with a step
    k = lathe([(-.0285, 0), (-.0285, .0119), (-.0275, .0122), (-.0060, .0116), (0, .0114)] + dome(.0114, .0006, 7), T, Z, 32, 'rubber')
    union(k, lathe([(0, 0), (0, .0092), (.0190, .0088), (.0194, .0095), (.0208, .0095), (.0212, .0084), (.0372, .0070), (.0380, .0064), (.0380, 0)], T, e, 24, 'rubber'))
    cut(k, [lathe([(-.0300, 0), (-.0300, .0088), (-.0150, .0088), (-.0148, .0032), (-.0010, .0032), (-.0010, 0)], T, Z, 24, 'rubber'), lathe([(-.0020, 0), (-.0020, .0016), (.0148, .0016), (.0150, WR + .00005), (.0400, WR + .00005), (.0400, 0)], T, e, 20, 'rubber')])
    kc = [cyl(T + V((0, 0, -.0240)), T + V((0, 0, -.0012)), .0020, 'brass', 12)]; w_ = V((-e.y, e.x, 0)).normalized(); u_ = -w_ if w_.x < 0 else w_; up = u_.cross(-e) if u_.cross(-e).z > 0 else -u_.cross(-e); v_ = Z.cross(u_).normalized()
    kc.append(text(str(n), T + e * .0125 + up * .0091, .0085, u_, v_ - Z * v_.dot(up) / max(.2, up.z), .0002, 'rubber'))
    # the wire: thick jacket, thin resistance core
    P = smooth_path([c + d * .0102, c + d * .0200, c + d * .0290] + [V(q) for q in mid] + [T + e * .0400, T + e * .0260, T + e * .0152], 8); core = [c + d * .0004] + P + [T + e * .0004]
    o = [b, *rod_, *mk, k, *kc, tube(P, WR, 'rubber', 16, wall=WR - .0010), tube(core, .00095, 'steel_dark', 8)]
    if not sleeve:
        L = sum((q - p).length for p, q in zip(P, P[1:])); s_ = .034
        while s_ + .050 < L - .034: o.append(printed(P, s_, f'{n}   R-16-AIRP-8  -W-', .0036)); s_ += .088
    else:       # split corrugated sleeve where the wire lies on the end of the cover
        Q = P[P.index(next(p for p in P if (p - c).length > .0290)):]; Q = [p for p in Q if (p - T).length > .0385]; D = [0]
        for p, q in zip(Q, Q[1:]): D.append(D[-1] + (q - p).length)
        m = int(D[-1] / .00055); R = []
        for i in range(m + 1):
            g = D[-1] * i / m; j = max(0, min(len(Q) - 2, sum(1 for h in D if h <= g) - 1)); R.append(Q[j].lerp(Q[j + 1], (g - D[j]) / (D[j + 1] - D[j])))
        o.append(tube(R, [(.0058, .0058, .0048, .0048)[i % 4] for i in range(m + 1)], 'black_plastic', 14, wall=.0008))
    part(f'in_lead_{n}', *o)
def solenoid(name, at, up, out, nip, size=1.0, brk=None):
    """Small vacuum solenoid: steel yoke, moulded coil body, head with two pipes, two-pin plug. nip: directions of the two pipes."""
    up, out = V(up).normalized(), V(out).normalized(); s = up.cross(out); at = V(at); q = 'black_plastic'; k = size
    o = [cyl(at - up * .015 * k, at + up * .013 * k, .0098 * k, q, 24, bevel=.0008)] + [plate(rr(.024 * k, .021 * k, .002), .0016, at + up * z * k, s, out, (), 'zinc', .0003) for z in (-.0158, .0138)] + [plate(rr(.021 * k, .031 * k, .001), .0016, at - out * .0112 * k - up * .001 * k, s, up, (), 'zinc', .0003)]
    o += [cyl(at + up * .0145 * k, at + up * .0235 * k, .0080 * k, q, 22, bevel=.0010), cyl(at - up * .0165 * k, at - up * .0205 * k, .0060 * k, q, 18, bevel=.0010), box(at + out * .010 * k, [abs(out[i]) * .009 + abs(up[i]) * .016 + abs(s[i]) * .014 for i in range(3)], q, .0010), sock(at + out * .0130 * k - up * .002, out, up, 2, .0165, .0120, .0165)]
    tips = []
    for d, h in zip(nip, (.0200, .0240)):
        d = V(d).normalized(); p = at + up * h * k; o.append(barb(p + d * .0060 * k, d, .0029, .0165, q)); tips.append(p + d * .019)
    part(name, *o, *(brk or [])); return tips
def inj(i):
    M = frame(ip(CYL_Y[i], 0), AX, AP); L = lambda pr, m, seg=32, c=True: xf(lathe(pr, (0, 0, 0), Z, seg, m, closed=c), M)
    body = [L([(.0025, .0022), (.0025, .0050), (.0035, .0054), (.0110, .0054), (.0125, .0064), (.021, .0064), (.022, .0085), (.026, .0088), (.027, .0104), (.0275, .0107), (.0445, .0107), (.046, .0103), (.046, .0050), (.044, .0050), (.044, .0096), (.0285, .0096), (.0285, .0050), (.014, .0046), (.004, .0034)], 'steel', 40), L([(-.006, .0018), (-.006, .0040), (-.005, .0044), (.0035, .0044), (.0035, .0018)], 'steel_dark'), L([(-.0075, .0026), (-.0075, .0046), (-.0035, .0050), (-.0035, .0044), (-.006, .0044)], 'wire_Y', 24),
            L([(.046, .0050), (.046, .0098), (.0475, .0102), (.052, .0102), (.0535, .0080), (.0535, .0050)], 'leather_tan'), L([(.044, .0034), (.044, .0050), (.0585, .0050), (.0590, .0062), (.0605, .0062), (.0605, .0048), (.0640, .0048), (.0640, .0062), (.0655, .0062), (.0670, .0050), (.0670, .0034)], 'steel', 28), L([(.0355, .0010), (.0355, .0048), (.044, .0048), (.044, .0024), (.058, .0024), (.058, .0010)], 'steel')]
    body += [xf(sock((.0080, 0, .0495), (1, 0, .28), (-.28, 0, 1), 2, .0165, .0110, .0170, 'leather_tan'), M)] + [xf(box((0, k * .0080, .0245), (.004, .0025, .004), 'steel', .0005), M) for k in (-1, 1)]
    part(f'in_inj_{i + 1}', *body)
    part(f'in_inj_seal_{i + 1}', L([(.0036, .0052), (.0036, .0063), (.0050, .0069), (.0085, .0069), (.0100, .0063), (.0100, .0052)], 'rubber', 28), xf(ring((0, 0, .0622), Z, .0066, .0047, .0024, 'rubber', 28, .0008), M))
    part(f'in_inj_coil_{i + 1}', xf(ring((0, 0, .0365), Z, .0092, .0064, .0125, 'copper', 36, .0008), M), *[xf(ring((0, 0, z), Z, .0094, .0055, .0014, 'natural_plastic', 36, .0003), M) for z in (.0294, .0434)], xf(ring((0, 0, .0365), Z, .0064, .0055, .0140, 'natural_plastic', 28, .0002), M))
    part(f'in_inj_needle_{i + 1}', L([(-.0085, 0), (-.0085, .0009), (-.0064, .0009), (-.0054, .0016), (-.0038, .0017), (.0000, .0013), (.0180, .0013), (.0185, .0017), (.0220, .0017), (.0225, .0013), (.0290, .0013), (.0292, .0046), (.0350, .0046), (.0352, .0030), (.0352, 0)], 'steel_polished', 20, False))
    part(f'in_inj_spring_{i + 1}', xf(spring((0, 0, .0354), (0, 0, .0460), .0017, .0005, 7, 'steel', 6), M))

if YEAR < 1994:                                     # the 1.6 has another intake from the air box to the ports; it is built there out of the same helpers
    f90 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intake_1990.py'); exec(compile(open(f90).read(), f90, 'exec')); raise SystemExit

if YEAR >= 1999:                                    # second generation: another manifold, rail, air path and gas valve
    f99 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intake_nb.py'); exec(compile(open(f99).read(), f99, 'exec')); raise SystemExit

# ------------------------------------------------------------------------------------------------ intake manifold
YE = [.045, .120, .198, .272]                       # where the runners leave the plenum
RL = [(-.084, .6045, 0), (-.122, .6036, 0), (-.175, .584, .10), (-.228, .573, .28), (-.272, .590, .48), (-.295, .628, .68), (-.291, .667, .86), (-.264, .691, 1), (-.228, .695, 1)]
def rpath(i, ext=0):
    a, b = CYL_Y[i], YE[i]; p = [(x, a + (b - a) * f, z) for x, z, f in RL]
    if ext: p = [(PX + ext, a, PZ)] + p
    return smooth_path(p, 5)
def rshape(wall): return lambda t: (.0295 - .0055 * min(1, t / .45) + .0036 * min(1, max(0, (t - .5) / .35)) - wall, .0195 + .0045 * min(1, t / .45) + .0030 * min(1, max(0, (t - .5) / .35)) - wall, 2.6 - .6 * min(1, t / .4))
PLC = (-.238, .690)
def dsec(y, hw, hh, e=2.8, cx=PLC[0], cz=PLC[1], n=40):
    q = 2 / e; return [(cx + hw * math.copysign(abs(math.cos(TAU * k / n)) ** q, math.cos(TAU * k / n)), y, cz + hh * math.copysign(abs(math.sin(TAU * k / n)) ** q, math.sin(TAU * k / n))) for k in range(n)]
TX, TZ, TF = -.236, .685, .003                      # throttle: centre x, z, flange face y
UP_Y = [.030, .1205, .2115, .3025, .393]; UZ, LZ = PZ + .028, PZ - .028
def flange_outline(o=0):
    p = [(.018, UZ - .010), (.018, UZ + .0095 + o)]
    for y in CYL_Y: p += [(y - .025 + o, UZ + .0095 + o), (y - .020 + o, PZ + .0164 + o), (y + .020 - o, PZ + .0164 + o), (y + .025 - o, UZ + .0095 + o)]
    p += [(.405, UZ + .0095 + o), (.405, UZ - .010), (.388, PZ - .014)]
    for y in CYL_Y[::-1]: p += [(y + .012, LZ - .010 - o), (y - .012, LZ - .010 - o)] + ([(y - .0455, PZ - .0215)] if y > .1 else [])
    return round_poly(p + [(.035, PZ - .014)], .004, 4)
def port_oval(y, a, b, n=28): return [(y + max(a - b, 0) * (1 if math.cos(TAU * (k + .5) / n) > 0 else -1) + b * math.cos(TAU * (k + .5) / n), PZ + b * math.sin(TAU * (k + .5) / n)) for k in range(n)]
FB = [(y, UZ) for y in UP_Y] + [(y, LZ) for y in CYL_Y]
FEET = [(-.262, .206, .548), (-.262, .230, .548)]   # holes of the support's foot under runner 3
PSX, PSZ = -.1335, .6545; POST = [(PSX, y, PSZ) for y in UP_Y[1:4]]        # rail posts
EGRP = (-.212, .3010, .676); GASP = (-.140, .3990, .584)
CB = V((-.306, .099, .714))                         # cable end at its bracket
def tbo(dy=0): return round_poly([(TX - .047, TZ - .046), (TX + .047, TZ - .046), (TX + .047, TZ + .045), (TX + .020, TZ + .049), (TX - .020, TZ + .049), (TX - .047, TZ + .045)], .008)
TBO = tbo(); EGC = [(EGRP[0] + .016, .298, .670), (-.175, .312, .645), (-.150, .340, .612), (-.141, .370, .592), (GASP[0], .392, .584)]
def b_manifold():
    s = [sweep(rpath(i), rshape(0), Y) for i in range(4)]
    s.append(loft([dsec(TF + .008, .0445, .047, 5, TX, TZ), dsec(TF + .030, .042, .046, 3.6, -.237, .686), dsec(.066, .040, .050, 3), dsec(.100, .040, .0515), dsec(.250, .040, .0515), dsec(.286, .039, .0505, 3), dsec(.294, .035, .046, 3)], 'cast_alu'))
    s += [plate(TBO, .0135, (0, TF + .0075, 0), X, Z), plate(flange_outline(), .0135, (PX - .0082, 0, 0), Y, Z)]
    for a in (-.039, .039):
        s.append(cyl((TX + a, TF + .005, TZ + .037), (TX + a * .85, TF + .046, TZ + .036), .0085)); s.append(cyl((TX + a, TF + .005, TZ - .037), (TX + a * .85, TF + .048, TZ - .031), .0085))
    # webs between the runners (parting line of the two castings), long ribs along the plenum
    s.append(box((-.270, .165, .660), (.036, .225, .0055), bevel=.001)); s.append(box((-.200, .165, .655), (.012, .240, .010), bevel=.002)); s.append(cyl((-.201, .055, .646), (-.201, .288, .646), .0065))
    s.append(tube(smooth_path([(-.236, TF + .008, .641), (-.222, .034, .615), (-.190, .052, .592), (-.150, .068, .590)], 6), .0115, seg=14))      # arm from the throttle flange to runner 1
    for y in (CYL_Y[0], *[(a + b) / 2 for a, b in zip(CYL_Y, CYL_Y[1:])]): s.append(box((-.110, y, .592), (.034, .006, .018), bevel=.001))   # stiffening ribs behind the flange
    for i in (0, 1, 2): s.append(box((-.142, (CYL_Y[i] + CYL_Y[i + 1]) / 2, .588), (.012, .055, .020), bevel=.002))
    for x, y, z in POST: s.append(tube([(-.092, y, .630), (-.112, y, .634), (-.126, y, .640), (x, y, .648), (x, y, z)], .0082, seg=14))
    s.append(box((-.262, .218, .557), (.026, .050, .018), bevel=.004)); s.append(cyl((-.262, .218, .553), (-.262, .220, .585), .014))           # foot for the support
    # exhaust gas passage: pad behind the plenum, second flange at the rear, channel between them
    s.append(plate(rr(.054, .042, .012), .018, (EGRP[0], EGRP[1] - .009, EGRP[2]), X, Z)); s.append(tube(EGC, .0135, seg=16)); s.append(cyl((-.140, .395, .586), (-.095, .385, .600), .009)); s.append(cyl((EGRP[0], .284, .676), (EGRP[0] - .006, .270, .678), .024))
    s.append(plate(round_poly([(-.030, -.004), (-.010, -.018), (.010, -.018), (.030, -.004), (.030, .004), (.010, .018), (-.010, .018), (-.030, .004)], .005), .011, (GASP[0], GASP[1] - .006, GASP[2]), V((.5, 0, .866)), V((-.866, 0, .5))))
    # bosses for nipples, cable bracket, thread plugs
    s += [cyl((-.212, .235, .722), (-.196, .235, .738), .012), cyl((-.212, .276, .726), (-.200, .281, .734), .010), cyl((-.208, .186, .713), (-.193, .186, .717), .0075), cyl((-.210, .032, .708), (-.198, .032, .712), .0075), cyl((-.210, .050, .708), (-.198, .050, .712), .0075), cyl((-.255, .285, .705), (-.255, .297, .705), .0085),
          cyl((-.302, .097, .660), (-.302, .097, .6836), .0100), cyl((-.272, .098, .672), (-.302, .097, .671), .0100), cyl((-.205, .150, .655), (-.189, .150, .655), .0125), cyl((-.202, .212, .659), (-.192, .212, .659), .009)]
    m = cast(s, .0021, 5, 52000)
    # machined faces and hollows
    inner = [sweep(rpath(i, .01), lambda t: tuple(q - w for q, w in zip(rshape(0)(t), (.0045, .0045, 0))), Y) for i in range(4)] + [loft([dsec(TF + .020, .0365, .037, 3, TX, TZ), dsec(TF + .040, .036, .040, 2.8), dsec(.095, .0355, .0465), dsec(.250, .0355, .0465), dsec(.284, .034, .044)], 'cast_alu')]
    inn = cast(inner, .0025, 3, 16000)
    big_ = lambda c, z: box(c, z, bevel=0)
    tools = [inn, big_((PX + .099, .21, .64), (.2, .6, .4)), big_((TX, TF - .05, TZ), (.2, .1, .2)), cyl((TX, TF - .015, TZ), (TX, TF + .035, TZ), .0290, seg=48), big_((TX - .038, TF + .005, TZ), (.009, .05, .022)),
             big_((EGRP[0], EGRP[1] + .01, EGRP[2]), (.075, .02, .060)), cyl((EGRP[0] - .010, .31, EGRP[2]), (EGRP[0] - .014, .262, EGRP[2] + .004), .009, seg=24), tube(smooth_path([(EGRP[0] + .014, .315, .674)] + EGC + [(GASP[0], .41, .584)], 4), .0075, seg=14),
             big_((GASP[0], GASP[1] + .01, GASP[2]), (.08, .02, .08))]
    tools += [cyl((PX - .03, y, z), (PX + .01, y, z), .0044, seg=16) for y, z in FB] + [cyl((x, y, z - .015), (x, y, z + .013), .005, seg=16) for x, y, z in FEET] + [big_((-.262, .218, .533), (.05, .08, .030))] + [cyl((x, y, z - .010), (x, y, z + .010), .0033, seg=12) for x, y, z in POST] + [cyl((PX - .0147, y, z), (PX - (.026 if z > PZ else .0245), y, z), .0085 if z > PZ else .0081, seg=20) for y, z in FB] + [cyl(V((-.080, y, .620)) - V((-.60, 0, .80)) * .006, V((-.080, y, .620)) + V((-.60, 0, .80)) * .034, .0083, seg=24) for y in CYL_Y]
    cut(m, tools)
    part('in_manifold', m, barb((-.196, .235, .738), (.75, 0, .66), .0058, .026, 'zinc'), barb((-.200, .281, .734), (.35, 1, .12), .0062, .034, 'zinc'), barb((-.193, .186, .717), (.9, 0, .45), .0030, .016), barb((-.198, .032, .712), (.9, 0, .43), .0030, .016), barb((-.198, .050, .712), (.9, 0, .43), .0030, .016), barb((-.255, .297, .705), Y, .0030, .018),
         cyl((-.190, .150, .655), (-.1865, .150, .655), .0105, 'steel', 24, bevel=.0006))
b_manifold()
part('in_manifold_gasket', plate(flange_outline(-.0008), .0011, (PX - .00055, 0, 0), Y, Z, [port_oval(y, .0262, .0162) for y in CYL_Y] + [(y, z, .0045) for y, z in FB] + [round_poly([((a + b) / 2 - .009, PZ - .009), ((a + b) / 2 + .009, PZ - .009), ((a + b) / 2 + .009, PZ + .004), ((a + b) / 2 - .009, PZ + .004)], .003) for a, b in zip(CYL_Y, CYL_Y[1:])], 'gasket', .0001))
part('in_manifold_bolts', *[o for k, (y, z) in enumerate(FB) for o in (([nut((PX - .0148, y, z), -X, .008), cyl((PX + .016, y, z), (PX - .028, y, z), .004, 'zinc_yellow', 12), ring((PX - .0152, y, z), X, .0085, .0042, .001, 'zinc_yellow', 20, .0002)]) if k in (0, 4) else [bolt((PX - .0148, y, z), -X, .008, .034)])])
def b_brace():      # support under runner 3 down to the block: a U-shaped alloy casting
    P = smooth_path([(-.260, .218, .5395), (-.250, .219, .522), (-.216, .226, .499), (-.165, .236, .489), (-.112, .246, .510), (-.066, .2505, .533)], 5); n = len(P) - 1; sec = []
    for i, p in enumerate(P):
        t = i / n; T = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); N = Y.cross(T).normalized(); w = .024 - .006 * math.sin(math.pi * t); d = .005 + .012 * max(0, math.sin(math.pi * t)) ** .7; q = .0042
        sec.append([p + Y * a + N * b for a, b in ((-w, 0), (w, 0), (w, d), (w - q, d), (w - q, q), (-w + q, q), (-w + q, d), (-w, d))])
    b = cast([loft(sec, 'cast_alu'), plate(rr(.030, .054, .006), .008, (-.262, .218, .5440), X, Y), plate(rr(.044, .029, .008), .012, (-.063, .2505, .533), Y, Z)], .0018, 3, 9000)
    cut(b, [cyl((x, y, .52), (x, y, .56), .0052, seg=16) for x, y, z in FEET] + [cyl((-.09, y, .533), (-.04, y, .533), .0052, seg=16) for y in (.239, .262)] + [box((-.262, .218, .5578), (.06, .09, .020), bevel=0), box((-.0504, .2505, .533), (.020, .09, .08), bevel=0)])
    part('in_manifold_brace', b); part('in_manifold_brace_bolts', *[bolt((x, y, .5398), -Z, .010, .022) for x, y, z in FEET], *[bolt((-.0694, y, .533), -X, .010, .030) for y in (.239, .262)])
b_brace()

# ------------------------------------------------------------------------------------------------ throttle body. Bore along y, shaft along x, lever on the car's right, sensor on the left
TM, TF = TF, -.035; SY = -.070; BR = .0275; YF = -.107                                            # shaft y, bore radius (55 mm), front lip
TB_B = [(TX + a, TZ + b) for a, b in ((-.039, .037), (.039, .037), (-.039, -.037), (.039, -.037))]
def b_throttle():
    s = [cyl((TX, YF + .020, TZ), (TX, TF - .004, TZ), .0350, seg=48), plate(TBO, .013, (0, TF - .0065, 0), X, Z), cyl((TX - .054, SY, TZ), (TX + .050, SY, TZ), .0125, seg=24), cyl((TX + .038, SY, TZ), (TX + .050, SY, TZ), .021, seg=32), box((TX + .003, -.066, TZ - .041), (.092, .046, .012), bevel=.003)]
    s += [cyl((x, (-.0605 if z < TZ else -.0635), z), (x, -.04, z), .0098, seg=24) for x, z in TB_B]                                          # pads under the four nuts
    s += [box((TX + .017, -.0500, TZ + .0405), (.056, .026, .0145), bevel=.004), cyl((TX - .060, -.0500, TZ + .0475), (TX - .006, -.0500, TZ + .0475), .0100, seg=28), cyl((TX - .002, -.072, TZ + .0395), (TX - .002, -.038, TZ + .0445), .0080, seg=20),       # flat top, cross boss with its plugged hole, hump over the bore
          plate([(-.090, TZ + .031), (-.044, TZ + .046), (-.044, TZ + .028), (-.090, TZ + .024)], .0055, (TX - .018, 0, 0), Y, Z, bevel=.001), plate([(-.086, TZ + .030), (-.044, TZ + .040), (-.044, TZ + .026), (-.086, TZ + .024)], .0050, (TX + .022, 0, 0), Y, Z, bevel=.001),      # ribs to the front collar
          cyl((TX - .060, -.0800, TZ + .0235), (TX - .022, -.0800, TZ + .0235), .0056, seg=18), box((TX - .036, -.066, TZ + .016), (.010, .030, .018), bevel=.003), box((TX - .0375, -.0500, TZ - .004), (.021, .030, .040), bevel=.004),                                                              # boss that holds the end of the return spring
          plate([(TX - .026, -.052), (TX - .026, -.0985), (TX - .058, -.0985), (TX - .0615, -.0940), (TX - .0600, -.0830), (TX - .046, -.052)], .0070, (0, 0, TZ - .0130), X, Y, bevel=.0012), cyl((TX - .0530, -.0905, TZ - .018), (TX - .0530, -.0905, TZ - .0065), .0068, seg=20)]          # lug of the stop screw
    b = cast(s, .0017, 4, 24000)
    lip = lathe([(0, .0315), (0, .0325), (.0015, .0338), (.003, .0338), (.0045, .0325), (.024, .0325), (.024, .029), (0, .029)], (TX, YF, TZ), Y, 64, 'mach_alu', closed=True)
    t = [cyl((TX, YF - .01, TZ), (TX, TF + .01, TZ), BR, seg=96), box((TX, TF + .02, TZ), (.2, .04, .2), bevel=0), cyl((TX - .07, SY, TZ), (TX + .07, SY, TZ), .0048, seg=24), cyl((TX + .046, SY, TZ), (TX + .07, SY, TZ), .0145, seg=32),
         box((TX - .038, -.040, TZ), (.009, .03, .022), bevel=.002), box((TX - .038, -.048, TZ - .028), (.009, .012, .060), bevel=.002),     # idle air on its way back to the manifold
         tube([(TX + .012, -.092, TZ - .020), (TX + .012, -.088, TZ - .055)], .006, seg=16)]                                                    # idle air taken off in front of the plate
    cut(b, t + [cyl((x, -.12, z), (x, .0, z), .0044, seg=16) for x, z in TB_B] + [cyl((TX - .07, -.0500, TZ + .0475), (TX - .046, -.0500, TZ + .0475), .0062, seg=20), cyl((TX - .0530, -.0905, TZ - .03), (TX - .0530, -.0905, TZ), .0021, seg=12)])
    part('in_tb_body', b, lip, cyl((TX - .0555, -.0500, TZ + .0475), (TX - .0500, -.0500, TZ + .0475), .0063, 'steel_dark', 20, bevel=.0008), cyl((TX - .0640, -.0800, TZ + .0235), (TX - .0560, -.0800, TZ + .0235), .0022, 'steel', 12, bevel=.0003), text('R5', (TX - .0385, -.0890, TZ - .00955), .0060, X, Y, .0003, 'cast_alu'))
b_throttle()
shaft = cyl((TX - .076, SY, TZ), (TX + .058, SY, TZ), .0045, 'steel', 24, bevel=.0005); cut(shaft, [box((TX, SY - .0040, TZ), (.0545, .0075, .02), bevel=0)])
part('in_tb_shaft', shaft, box((TX + .057, SY, TZ), (.010, .0072, .0036), 'steel', .0004), box((TX - .075, SY, TZ), (.004, .0072, .0072), 'steel', .0004))
PA = math.radians(6); PN = V((0, -math.cos(PA), math.sin(PA))); PW = PN.cross(X)
part('in_tb_plate', loft([[V((TX, SY, TZ)) + PN * d + X * math.cos(TAU * k / 72) * (BR - .00025) + PW * math.sin(TAU * k / 72) * (BR / math.cos(PA) - .0003) for k in range(72)] for d in (.0001, .0019)], 'brass'))
part('in_tb_plate_screws', *[xf(screw((0, 0, 0), Z, .0036, .0065), frame(V((TX + k * .012, SY, TZ)) + PN * .0019, PN, X)) for k in (-1, 1)])
part('in_tb_bearings', *[ring((TX + x, SY, TZ), X, .0075, .0046, w, m, 24, .0003) for x, w, m in ((-.050, .007, 'steel'), (-.0555, .003, 'rubber'), (.041, .007, 'steel'), (.0455, .0025, 'rubber'))])
part('in_tb_spring', spring((TX - .0545, SY, TZ), (TX - .0672, SY, TZ), .0118, .0014, 8, 'steel', 8, ends=.5), tube([(TX - .0585, SY - .0060, TZ + .0102), (TX - .0600, -.0772, TZ + .0200), (TX - .0600, -.0772, TZ + .0300)], .00075, 'steel', 8), cyl((TX - .056, SY, TZ), (TX - .070, SY, TZ), .0075, 'black_plastic', 24))
def b_cam():
    c = (TX - .0745, SY, TZ); q = lambda r, d: (r * math.cos(math.radians(d)), r * math.sin(math.radians(d)))     # in the y-z plane, 0 = +y (rear)
    out = [q(.026, d) for d in range(-35, 126, 7)] + [q(.024, 134), q(.014, 160), q(.011, 200), q(.012, 245), q(.013, 290)]
    win = round_poly([q(.012, -10), q(.0205, 5), q(.0205, 55), q(.012, 60)], .003, 4)
    o = [plate(out, .0018, (c[0] + dx, c[1], c[2]), Y, Z, [win, (0, 0, .0036)], 'zinc_yellow', .0004) for dx in (-.0028, .0028)]
    o.append(plate([q(.0225, d) for d in range(-33, 124, 7)] + [q(.012, 160), q(.010, 245)], .0042, c, Y, Z, [win, (0, 0, .0036)], 'zinc_yellow', .0002))
    e = q(.0215, 128); o.append(cyl((c[0] - .005, c[1] + e[0], c[2] + e[1]), (c[0] + .005, c[1] + e[0], c[2] + e[1]), .0035, 'zinc', 16, bevel=.0004))
    return join(o + [nut((TX - .0785, SY, TZ), -X, .006), box((TX - .0688, -.0830, TZ + .0055), (.0020, .0270, .0085), 'zinc_yellow', .0004), box((TX - .0605, -.0905, TZ + .0086), (.0180, .0085, .0020), 'zinc_yellow', .0004)])
part('in_tb_cam', b_cam())
part('in_tb_stop', bolt((TX - .0530, -.0905, TZ + .0030), Z, .004, .030, 'zinc_yellow', False), nut((TX - .0530, -.0905, TZ - .0062), Z, .004, 'zinc_yellow'))
part('in_tb_gasket', plate(TBO, .0008, (0, TF + .0004, 0), X, Z, [(TX, TZ, .0288), [(TX - .0435, TZ - .011), (TX - .0335, TZ - .011), (TX - .0335, TZ + .011), (TX - .0435, TZ + .011)]] + [(x, z, .0047) for x, z in TB_B], 'gasket', .0001))
part('in_tb_bolts', *[o for x, z in TB_B for y in [-.0637 if z > TZ else -.0607] for o in (nut((x, y, z), -Y, .008), ring((x, y - .0008, z), Y, .0092, .0042, .0014, 'zinc_yellow', 24, .0002), cyl((x, y - .0125, z), (x, -.018, z), .004, 'zinc_yellow', 14, bevel=.0005))])
def b_tps():        # throttle sensor: housing with cap, wiper on the shaft, track
    x0 = TX + .0502
    h = join([cyl((x0, SY, TZ), (x0 + .016, SY, TZ), .0205, 'black_plastic', 48, bevel=.0012), plate(round_poly([(SY - .031, TZ - .007), (SY - .024, TZ - .010), (SY + .024, TZ - .004), (SY + .031, TZ + .001), (SY + .031, TZ + .007), (SY + .024, TZ + .010), (SY - .024, TZ + .004), (SY - .031, TZ + .001)], .004), .005, (x0 + .0025, 0, 0), Y, Z, (), 'black_plastic')])
    cut(h, [cyl((x0 - .002, SY, TZ), (x0 + .0125, SY, TZ), .0175, seg=48)])
    part('in_tps', h, box((x0 + .008, SY - .010, TZ - .020), (.015, .020, .018), 'black_plastic', .002), plate(rr(.022, .010, .001), .0004, (x0 + .0161, SY, TZ + .002), Y, Z, (), 'zinc', .0001), sock((x0 + .008, SY - .010, TZ - .027), (0, -.25, -1), X, 4, h=.013), *[screw((x0 + .005, SY + k * .026, TZ + k * .003), X, .0042, .012, 'zinc') for k in (-1, 1)])
    part('in_tps_track', cyl((x0 + .0105, SY, TZ), (x0 + .0124, SY, TZ), .0170, 'pcb', 40), *[tube([(x0 + .0104, SY + r * math.cos(math.radians(a)), TZ + r * math.sin(math.radians(a))) for a in range(-60, 201, 10)], .0008, m, 6) for r, m in ((.0140, 'black_paint'), (.0105, 'brass'))])
    part('in_tps_wiper', cut(cyl((x0 + .001, SY, TZ), (x0 + .009, SY, TZ), .0082, 'white_plastic', 32, bevel=.0005), box((x0 + .002, SY, TZ), (.012, .0075, .0039), bevel=0)), box((x0 + .0085, SY, TZ + .011), (.0010, .004, .009), 'brass', .0002), box((x0 + .0080, SY, TZ + .004), (.0016, .009, .010), 'white_plastic', .0004))
b_tps()

# ------------------------------------------------------------------------------------------------ idle valve (Mazda: BAC valve) under the throttle body
IX, IY, IZ = TX, -.070, TZ - .069                                            # its long axis runs along x
def b_bac():
    s = [box((TX + .004, -.066, TZ - .0515), (.098, .048, .009), bevel=.003), cyl((IX - .030, IY - .004, IZ), (IX + .020, IY - .004, IZ), .0175, seg=36), cyl((IX - .010, IY + .018, IZ + .002), (IX + .050, IY + .018, IZ + .002), .0145, seg=32), cyl((IX + .012, -.105, IZ + .002), (IX + .012, -.072, IZ + .002), .0130, seg=28),
         box((TX + .022, -.064, IZ + .010), (.050, .036, .018), bevel=.004), cyl((IX + .040, IY + .004, IZ), (IX + .056, IY + .004, IZ), .009), cyl((IX + .040, IY + .020, IZ - .006), (IX + .056, IY + .020, IZ - .006), .009)]
    bs = ((TX - .038, -.086), (TX + .046, -.086), (TX + .046, -.048)); s += [cyl((x, y, IZ + .004), (x, y, TZ - .050), .0062) for x, y in bs]
    b = cast(s, .0017, 4, 16000)
    cut(b, [cyl((IX - .040, IY - .004, IZ), (IX + .012, IY - .004, IZ), .0125, seg=32), cyl((IX + .000, IY + .018, IZ + .002), (IX + .046, IY + .018, IZ + .002), .0105, seg=28), cyl((IX + .012, -.12, IZ + .002), (IX + .012, -.070, IZ + .002), .0085, seg=24), tube([(IX + .012, IY - .004, IZ), (IX + .012, IY + .018, IZ + .002)], .006, seg=14),
            box((TX - .030, -.052, TZ - .053), (.024, .014, .018), bevel=.002), box((IX - .010, -.056, IZ + .008), (.014, .018, .014), bevel=.002), box((TX, -.066, TZ - .0270), (.2, .1, .040), bevel=0), cyl((IX + .030, IY + .004, IZ), (IX + .06, IY + .004, IZ), .0045, seg=14), cyl((IX + .030, IY + .020, IZ - .006), (IX + .06, IY + .020, IZ - .006), .0045, seg=14)])
    pipe = lathe([(0, .0072), (0, .0092), (.022, .0092), (.025, .0102), (.027, .0102), (.031, .0090), (.031, .0072)], (IX + .012, -.101, IZ + .002), -Y, 28, 'zinc_yellow', closed=True)
    w = [tube(fillet_path([(IX + .052, IY + .004, IZ), (IX + .066, IY + .004, IZ), (IX + .066, IY - .020, IZ)], .007), .0045, 'zinc_yellow', 14, wall=.001), tube(fillet_path([(IX + .052, IY + .020, IZ - .006), (IX + .066, IY + .020, IZ - .006), (IX + .066, IY + .040, IZ - .012)], .007), .0045, 'zinc_yellow', 14, wall=.001)]
    part('in_bac_body', b, pipe, *w)
    part('in_bac_gasket', plate(rr(.094, .044, .004), .0007, (TX + .004, -.066, TZ - .0469), X, Y, [[(-.044, .006), (-.024, .006), (-.024, .016), (-.044, .016)], (.008, -.021, .0065)], 'rubber', .0001))
    part('in_bac_screws', *[screw((x, y, IZ + .003), -Z, .0055, .020, 'zinc') for x, y in bs])
    c = V((IX - .030, IY - .004, IZ))
    can = lathe([(0, .0125), (0, .0192), (.002, .0200), (.036, .0200), (.040, .0185), (.041, .010), (.044, .0095), (.044, 0), (.042, 0), (.0395, .0085), (.0385, .017), (.036, .0187), (.003, .0187), (.003, .0125)], c, -X, 48, 'black_paint', closed=True)
    plugfoot = box(c + V((-.016, -.006, -.016)), (.018, .014, .012), 'black_plastic', .002); cut(plugfoot, cyl(c + X * .010, c - X * .050, .0192, seg=48))          # ends in the can's wall
    part('in_bac_case', can, sock(c + V((-.016, -.0085, -.0185)), (0, -.45, -.9), X, 2, .019, .015, .020), plate(rr(.012, .009, .001), .0004, c + V((-.030, 0, 0)) + V((0, -.96, .28)) * .0201, X, V((0, .28, .96)), (), 'label_white', .0001), plugfoot)
    part('in_bac_coil', ring(c - X * .018, X, .0165, .0082, .024, 'copper', 40, .001), ring(c - X * .0055, X, .0178, .0072, .0018, 'natural_plastic', 40, .0003), ring(c - X * .0305, X, .0178, .0072, .0018, 'natural_plastic', 40, .0003), ring(c - X * .018, X, .0082, .0070, .026, 'natural_plastic', 32, .0002))
    part('in_bac_plunger', lathe([(-.028, 0), (-.028, .0062), (-.004, .0062), (-.003, .0022), (.014, .0022), (.015, .0075), (.0225, .0075), (.026, .0045), (.026, 0)], c, X, 32, 'steel'), ring(c + X * .0205, X, .0082, .007, .0014, 'rubber', 28, .0004))
    part('in_bac_spring', spring(c + X * .0265, c + X * .040, .0055, .0009, 5, 'steel', 8))
    w0 = V((IX, IY + .018, IZ + .002)); part('in_bac_wax', cyl(w0 + X * .024, w0 + X * .044, .0088, 'brass', 28, bevel=.001), cyl(w0 + X * .010, w0 + X * .026, .0022, 'steel_polished', 14), lathe([(.004, 0), (.004, .0045), (.007, .0085), (.010, .0085), (.010, 0)], w0, X, 28, 'steel'), spring(w0 + X * .0105, w0 + X * .0235, .0068, .0009, 4, 'steel', 8))
b_bac()

group(['in_tb_', 'in_tps', 'in_bac_'], (0, TM - TF, 0)); SY += TM - TF; TF = TM; IY += .038

# throttle cable: bracket on runner 1, outer cable to the firewall, inner cable to the cam
part('in_cable_bracket', plate(round_poly([(-.013, -.030), (.013, -.030), (.013, .012), (.006, .018), (-.006, .018), (-.013, .012)], .003), .0028, CB + V((-.002, .012, 0)), X, Z, [[(-.0055, -.004), (.0055, -.004), (.0055, .0125), (-.0055, .0125)]], 'zinc', .0004), plate(rr(.026, .026, .004), .0028, CB + V((-.002, .000, -.0288)), X, Y, (), 'zinc', .0004), bolt(CB + V((.004, -.002, -.0274)), Z, .006, .020), box(CB + V((-.013, .003, -.019)), (.0025, .018, .020), 'zinc', .0005))
co = smooth_path([CB + V((-.002, .030, .004)), (-.306, .165, .722), (-.301, .240, .742), (-.280, .330, .768), (-.225, .420, .800), (-.140, .470, .802), (.000, .480, .802), (.110, .480, .800), (.205, .480, .790), (.242, .487, .762), (.264, .4995, .737), (.278, .511, .722), (.2875, .519, .7115)], 8)
part('in_cable_outer', tube(co, .0032, 'hose', 12), cyl(CB + V((-.002, -.010, .0035)), CB + V((-.002, .032, .0042)), .0044, 'zinc', 16, bevel=.0005), *[nut(CB + V((-.002, y, .0038)), s * Y, .0078, 'zinc') for y, s in ((.0105, -1), (.0135, 1))], ring((.278, .511, .722), (.024, .020, -.026), .0125, .0034, .003, 'rubber', 24, .0008), ring((.278, .511, .722), (.024, .020, -.026), .0092, .0034, .009, 'rubber', 24, .0008), cyl(CB + V((-.002, -.018, .0032)), CB + V((-.002, -.009, .0035)), .0048, 'rubber', 16, r2=.0036))
ca = V((TX - .0745, SY, TZ)); on = lambda d, r=.0229: ca + V((0, r * math.cos(math.radians(d)), r * math.sin(math.radians(d))))
part('in_cable_inner', tube([CB + V((-.002, -.016, .0032)), on(76)] + [on(d) for d in range(84, 129, 8)], .0009, 'steel', 8))
# ------------------------------------------------------------------------------------------------ fuel rail, injectors, regulator (engine's own y)
AX = V((-.53 if YEAR >= 1999 else -.60, 0, .85 if YEAR >= 1999 else .80)).normalized(); AP = Y.cross(AX).normalized(); ip = lambda y, d: V((-.080, y, .620)) + AX * d; RC = ip(0, .0765)
if AP.x > 0: AP = -AP                                                        # across the injector, pointing away from the engine
def b_rail():
    r = pri(.0140, .0150, .0022, RC + Y * .208, .320, Y, AP, 'steel_dark', .0008); cut(r, [cyl(RC + Y * .056, RC + Y * .360, .0062, seg=20)])
    o = [r]
    for y in CYL_Y: o.append(lathe([(.056, .0067), (.056, .0084), (.0575, .0092), (.060, .0084), (.0695, .0084), (.0695, .0067)], ip(y, 0), AX, 28, 'steel_dark', closed=True))
    for x, y, z in POST:
        o += [plate(rr(.026, .022, .004), .0028, (x + .002, y, z + .0058), X, Y, [(-.002, 0, .0036)], 'steel_dark', .0005)] + [box((x + .012, y + k * .0095, z + .0150), (.024, .0028, .0200), 'steel_dark', .0006) for k in (-1, 1)] + [ring((x, y, z + .0022), Z, .0085, .0034, .0042, 'black_plastic', 24, .0006)]
    f = smooth_path([RC + V((.000, .064, .002)), (-.132, .078, .686), (-.142, .094, .676), (-.151, .104, .655), (-.172, .107, .628), (-.225, .107, .615), (-.270, .106, .612), (-.310, .106, .602), (-.345, .106, .596)], 5)
    g = smooth_path([(-.153, .262, .706), (-.153, .235, .705), (-.153, .208, .694), (-.160, .200, .660), (-.180, .198, .628), (-.225, .197, .615), (-.270, .192, .612), (-.310, .188, .602), (-.345, .188, .596)], 5)
    for p in (f, g): o += [tube(p, .0042, 'steel_dark', 14, wall=.0008), ring(p[-4], p[-1] - p[-4], .0052, .0040, .003, 'steel_dark', 16, .0006)]
    o += [ring(g[1], g[0] - g[2], .0052, .0040, .003, 'steel_dark', 16, .0006), box((-.137, .226, .696), (.016, .008, .0022), 'steel_dark', .0005), box((-.130, .226, .690), (.0022, .008, .014), 'steel_dark', .0005), box((-.150, .352, .6938), (.046, .024, .0036), 'steel_dark', .0008), box((-.133, .352, .6880), (.014, .018, .012), 'steel_dark', .001)]
    part('in_rail', *o)
    part('in_rail_bolts', *[bolt((x, y, z + .0072), Z, .0065, .018, 'zinc') for x, y, z in POST])
b_rail()
inj(0)
for i in (1, 2, 3):
    for k in ('', 'seal_', 'coil_', 'needle_', 'spring_'): same(f'in_inj_{k}{i + 1}', f'in_inj_{k}1', Matrix.Translation((0, CYL_Y[i] - CYL_Y[0], 0)))
def b_fpr():
    c = V((-.151, 0, .7085)); q = 'steel_dark'
    part('in_fpr', lathe([(.318, .0028), (.318, .0038), (.321, .0045), (.324, .0045), (.326, .0038), (.338, .0038), (.339, .0110), (.341, .0125), (.372, .0125), (.374, .0195), (.3755, .0208), (.3805, .0208), (.382, .0195), (.3835, .0160), (.4000, .0155), (.4025, .0135), (.4030, 0), (.4015, 0), (.4010, .0130), (.3990, .0145), (.3835, .0148), (.3805, .0185), (.3745, .0185), (.3725, .0112), (.342, .0112), (.340, .0028)], c, Y, 44, q, closed=True),
         plate(round_poly([(-.024, -.0035), (-.012, -.012), (.012, -.012), (.024, -.0035), (.024, .0035), (.012, .012), (-.012, .012), (-.024, .0035)], .004), .0032, (c.x, .352, .6970), X, Y, (), q, .0006), ring(c + Y * .3565, Y, .01262, .0123, .013, 'wire_L', 44, .0001), barb(c + V((-.0135, .392, .004)), (-1, 0, .30), .0028, .020, q), *[bolt((c.x + k * .0180, .352, .6986), Z, .006, .012, 'zinc') for k in (-1, 1)])
    part('in_fpr_diaphragm', lathe([(.3765, .0040), (.3765, .0110), (.3750, .0140), (.3765, .0182), (.3773, .0182), (.3758, .0140), (.3773, .0110), (.3773, .0040)], c, Y, 40, 'rubber', closed=True), cyl(c + Y * .3773, c + Y * .3788, .0100, 'steel', 32, bevel=.0004), cyl(c + Y * .3750, c + Y * .3765, .0085, 'steel', 32, bevel=.0004))
    part('in_fpr_valve', cyl(c + Y * .3695, c + Y * .3752, .0034, 'steel_polished', 24, bevel=.0006), ring(c + Y * .3650, Y, .0045, .0024, .0085, 'brass', 24, .0004), ring(c + Y * .3520, Y, .0042, .0026, .0230, q, 20, .0003))
    part('in_fpr_spring', spring(c + Y * .3788, c + Y * .4012, .0072, .0017, 5, 'steel', 8))
b_fpr()
pr = V((-.160, .088, .724)); PRC = solenoid('in_prc', pr, Y, Z * .5 + X * -.87, [(0, .55, -1), (0, 1, .15)], 1.0, [plate(rr(.030, .022, .003), .0018, (-.1795, .086, .7100), X, Y, (), 'steel_dark', .0004), box((-.1700, .086, .7185), (.0018, .022, .017), 'steel_dark', .0004), bolt((-.1865, .086, .7108), Z, .005, .014, 'zinc'), cyl((-.1865, .086, .6990), (-.1865, .086, .7095), .0060, 'cast_alu', 18)])

# ------------------------------------------------------------------------------------------------ coils behind the head and the plug leads
CX, CP = -.052, .4620                                                        # middle of the bracket (x), its plane (y)
def b_coils():
    q = 'zinc'; ol = round_poly([(CX - .060, .655), (CX - .018, .655), (CX - .018, .632), (CX + .018, .632), (CX + .018, .655), (CX + .060, .655), (CX + .060, .750), (CX - .060, .750)], [.007, .003, .010, .010, .003, .007, .007, .007])
    win = [[(CX + k * .029 + a, b) for a, b in ((-.0165, .668), (.0165, .668), (.0165, .724), (-.0165, .724))] for k in (-1, 1)]
    o = [plate(ol, .0022, (0, CP, 0), X, Z, win + [(CX, .6430, .0052), (CX, .7000, .0032)], q, .0005)]
    o += [box((CX + k * .0605, CP - .004, .702), (.0022, .010, .090), q, .0006) for k in (-1, 1)] + [box((CX, CP - .0022, .7505), (.118, .0060, .0022), q, .0006), ring((CX, CP, .643), Y, .0098, .0050, .006, 'rubber', 24, .0008), cyl((CX, CP + .001, .700), (CX, CP + .024, .700), .0048, q, 16, bevel=.0008)]
    if 1994 <= YEAR < 1999:                                                      # one ear only: a strap from the plate's upper corner forwards over the coil, bent down behind the tab of the cam cover, one bolt from behind
        x0, x1, ye = -.1212, -.1075, .4060; o += [box(((x0 + x1) / 2, (ye + CP) / 2 + .0006, .7505), (x1 - x0, CP - ye + .0010, .0022), q, .0005),
            plate(round_poly([(x0, .7140), (-.1030, .7140), (-.1030, .7380), (x1, .7420), (x1, .7516), (x0, .7516)], [.004, .003, .003, .002, .0005, .0005]), .0024, (0, ye + .0012, 0), X, Z, [(-.1125, .7280, .0044)], q, .0004), bolt((-.1125, ye + .0024, .7280), Y, .008, .0200)]
    for k in () if 1994 <= YEAR < 1999 else (-1, 1):
        o += [box((CX + k * .0610, CP - .013, .737), (.0024, .028, .026), q, .0006), plate(rr(.020, .026, .004), .0024, (CX + k * .0705, CP - .026, .737), X, Z, [(k * .002, 0, .0044)], q, .0005), bolt((CX + k * .0725, CP - .0247, .737), Y, .008, .017)]
    part('in_coil_bracket', *o, bolt((CX, CP + .003, .643), Y, .008, .056))
    for name, k, num in (('in_coil_23', 1, '32'), ('in_coil_14', -1, '14')):
        x = CX + k * .029; b = 'black_plastic'; f = CP - .0025
        s = cast([box((x, f - .0150, .692), (.043, .028, .072), bevel=.006)] + [cyl((x + j * .0125, f - .0165, .720), (x + j * .0125, f - .0165, .7560), .0086, seg=28) for j in (-1, 1)] + [box((x, f - .0165, .715), (.030, .020, .040), bevel=.003)], .0016, 3, 8000, b)
        cut(s, [box((x, f - .0150, .688), (.036, .022, .056), bevel=.002)] + [cyl((x + j * .0125, f - .0165, .735), (x + j * .0125, f - .0165, .77), .0058, seg=20) for j in (-1, 1)])
        e = [cyl((x + j * .0125, f - .0165, .7348), (x + j * .0125, f - .0165, .7480), .0024, 'brass', 12, bevel=.0005) for j in (-1, 1)] + [bolt((x, CP + .0012, z), Y, .005, .012, 'zinc') for z in (.6600, .7340)] + [text(n, (x - j * .0125, CP + .0014, .7430), .007, (-1, 0, 0), Z, .0003, 'label_white') for n, j in zip(num, (-1, 1))]
        ig = cast([box((x, CP + .0060, .694), (.034, .020, .058), bevel=.004), box((x, CP + .0165, .680), (.030, .022, .034), bevel=.004)], .0016, 3, 5000, b); cut(ig, [box((x, CP + .0085, .688), (.027, .024, .030), bevel=.002)])
        part(name, s, *e, ig, sock((x, CP + .0170, .694), (0, .15, 1), Y, *((3, .0235) if YEAR > 1995 else (4, .0290)), .0135, .020), *[box((x + d, CP + .0268, .679), (.002, .003, .026), b, .0005) for d in (-.009, 0, .009)])
        yc = f - .0150; lam = [plate([(-.0165, -.0265), (.0165, -.0265), (.0165, .0265), (-.0165, .0265)], .0011, (x, yc - .0060 + n * .00135, .688), X, Z, [[(-.0115, -.0215), (-.0040, -.0215), (-.0040, .0215), (-.0115, .0215)], [(.0040, -.0215), (.0115, -.0215), (.0115, .0215), (.0040, .0215)]], 'steel', .0001, seg=1) for n in range(9)]
        part(name + '_core', *lam); wd = lambda w, d, h, z, m, inn: plate(rr(w, d, .002), h, (x, yc, z), X, Y, [rr(*inn, .001)], m, .0004)
        part(name + '_primary', wd(.0140, .0170, .040, .688, 'copper', (.0086, .0140))); part(name + '_secondary', *[wd(.0216, .0212, .0062, .6712 + n * .0084, 'copper', (.0148, .0178)) for n in range(5)], *[wd(.0222, .0216, .0012, .6670 + n * .0084, 'natural_plastic', (.0146, .0174)) for n in range(6)], *[tube([(x + j * .0085, f - .0165, .7080), (x + j * .0125, f - .0165, .7200), (x + j * .0125, f - .0165, .7355)], .0008, 'copper', 8) for j in (-1, 1)])
        part(name + '_igniter', box((x, CP + .0060, .688), (.022, .0020, .024), 'pcb', .0002, 1), box((x - .004, CP + .0085, .690), (.010, .0032, .012), b, .0004, 1), box((x - .004, CP + .0074, .6985), (.010, .0012, .006), 'zinc', .0002, 1), *[box((x + .006, CP + .0077, .680 + n * .006), (.005, .0016, .0026), m, .0002, 1) for n, m in enumerate(('natural_plastic', 'black_plastic', 'white_plastic'))], *[box((x - .0065 + n * .0025, CP + .0076, .6815), (.0009, .0012, .006), 'zinc', 0) for n in range(3)])
b_coils()
TW = {4: CX - .0415, 1: CX - .0165, 2: CX + .0165, 3: CX + .0415}; TY = CP - .019                         # towers from the engine's right to its left: 4, 1, 2, 3
def b_leads():
    F = VALLEY_Z; ya, yb = [q - EY for q in COMB['y']]; zc = COMB['z']; sl = [(k - 1.5) * COMB['pitch'] for k in range(4)]       # slots A B C D from the engine's right
    nz = {1: (-.05, .97, .19), 2: (-.08, .97, .19), 3: (.26, .94, .18), 4: (-.52, .80, .26)}                                     # where the neck of the plug boot points
    cn = {1: (.47, -.88, -.07), 2: (.35, -.93, -.07), 3: (.385, -.92, -.072), 4: (.44, -.89, -.10)}                                # where the neck of the coil boot points
    mid = {1: [(-.0062, .130, .7362), (-.0112, .166, .7382), (-.0135, .200, .7355), (sl[0], ya, zc), (-.0204, .257, .7368), (-.0150, .300, .7350), (sl[0], yb, zc), (-.0200, .345, .7460), (-.0285, .371, .7690)],
           2: [(sl[1], ya, zc), (-.0126, .257, .7352), (-.0060, .300, .7348), (sl[1], yb, zc), (-.0117, .346, .7430), (-.0160, .374, .7580)],
           3: [(sl[3], yb, zc), (.0132, .350, .7430), (.0085, .382, .7600)], 4: [(-.0245, .3765, .7455), (-.0400, .3835, .7600), (-.0600, .3950, .7680)]}
    for n in (1, 2, 3, 4): lead(n, CYL_Y[n - 1], F, nz[n], (TW[n], TY, .7715), cn[n], mid[n], n == 4)
b_leads()

# ------------------------------------------------------------------------------------------------ exhaust gas recirculation (engine's own y)
EB = V((EGRP[0], .3215, EGRP[2])); EA = V((-.42, .12, .90)).normalized()
def b_egr():
    F = V(EGRP); pt = lambda d: EB + EA * d; e1 = (Y - EA * EA.y).normalized(); e2 = EA.cross(e1)
    s = [plate(rr(.050, .038, .010), .010, F + Y * .0062, X, Z), cyl(EB - EA * .022, EB + EA * .018, .0150, seg=28), box(EB + V((0, -.006, 0)), (.036, .022, .028), bevel=.005), *[cyl(F + V((k * .0165, .001, k * -.010)), F + V((k * .0165, .036, k * -.010)), .0085, seg=20) for k in (-1, 1)], cyl(pt(.014), pt(.020), .0130, seg=28), cyl(EB, EB + e1 * .020 + EA * .004, .0070, seg=16)]
    for a in (45, 135, 225, 315): u = e1 * math.cos(math.radians(a)) + e2 * math.sin(math.radians(a)); s.append(tube([pt(.014) + u * .010, pt(.028) + u * .017, pt(.041) + u * .0270], .0044, seg=10))
    s.append(ring(pt(.0425), EA, .0320, .0225, .0050, 'cast_alu', 48, .0008)); b = cast(s, .0016, 3, 14000)
    cut(b, [box(F + V((0, -.010 + .0012 - .0005, 0)), (.09, .02, .09), bevel=0), cyl(F + V((-.010, -.01, 0)), F + V((-.010, .018, 0)), .0080, seg=20), cyl(F + V((.014, -.01, -.002)), F + V((.014, .018, -.002)), .0070, seg=20), cyl(EB - EA * .017, EB + EA * .011, .0098, seg=24), cyl(pt(.005), pt(.03), .0036, seg=12)] + [cyl(F + V((k * .0165, -.01, k * -.010)), F + V((k * .0165, .05, k * -.010)), .0043, seg=14) for k in (-1, 1)])
    cap = lathe([(.0450, .0325), (.0440, .0330), (.0440, .0342), (.0470, .0345), (.0485, .0325), (.0530, .0250), (.0545, .0140), (.0550, .0135), (.0550, .0045), (.0538, .0045), (.0532, .0130), (.0518, .0240), (.0475, .0310), (.0450, .0315)], EB, EA, 56, 'zinc_yellow', closed=True)
    nd = (-X * .6 + Y * .75 + EA * .1).normalized(); vt = pt(.0515) + nd * .020
    part('in_egr_valve', b, cap, barb(vt, nd, .0029, .018, 'zinc_yellow'), barb(EB + e1 * .018 + EA * .0036, e1 + EA * .2, .0029, .018, 'brass'), *[bolt(F + V((k * .0165, .0365, k * -.010)), Y, .008, .052) for k in (-1, 1)])
    part('in_egr_diaphragm', lathe([(.0452, .0060), (.0452, .0190), (.0430, .0240), (.0452, .0300), (.0462, .0300), (.0440, .0240), (.0462, .0190), (.0462, .0060)], EB, EA, 44, 'rubber', closed=True), cyl(pt(.0462), pt(.0476), .0180, 'steel', 36, bevel=.0004), cyl(pt(.0438), pt(.0452), .0165, 'steel', 36, bevel=.0004))
    part('in_egr_pintle', lathe([(-.0060, 0), (-.0060, .0062), (-.0040, .0086), (-.0025, .0086), (.0000, .0030), (.0600, .0030), (.0605, .0022), (.0605, 0)], EB, EA, 24, 'steel'), ring(pt(-.0070), EA, .0099, .0066, .0030, 'steel', 28, .0004))
    part('in_egr_spring', spring(pt(.0476), pt(.0530), .0110, .0016, 2.6, 'steel', 8, ends=.6))
    tx = V((0, 1, .0)); so = (tx - EA * tx.dot(EA)).normalized(); sd = EA.cross(so); c = pt(.0552); b_ = 'black_plastic'
    part('in_egr_sensor', plate(round_poly([(-.022, -.006), (-.011, -.012), (.011, -.012), (.022, -.006), (.022, .006), (.011, .012), (-.011, .012), (-.022, .006)], .004), .0080, c + EA * .004, sd, so, (), b_, .0010), cyl(c + EA * .007, c + EA * .0200, .0115, b_, 32, bevel=.0012), cyl(c + EA * .0200, c + EA * .0206, .0040, b_, 20), box(c + EA * .010 + so * .012, [.014, .014, .012], b_, .002), sock(c + EA * .0120 + so * .0150, so, EA, 3, .0205, .0125, .020), *[screw(c + EA * .0082 + sd * k * .0165, EA, .0045, .012, 'zinc') for k in (-1, 1)])
    part('in_egr_gasket', plate(rr(.050, .038, .010), .0011, F + Y * .00055, X, Z, [(-.010, 0, .0085), (.014, -.002, .0075), (-.0165, .010, .0044), (.0165, -.010, .0044)], 'gasket', .0001)); return vt + nd * .016, EB + e1 * .034 + EA * .0068
EVT, ESN = b_egr()
def b_egrpipe():
    P = smooth_path([(GASP[0], .3998, .584), (-.139, .418, .582), (-.130, .438, .569), (-.100, .451, .558), (-.020, .455, .553), (.060, .452, .553), (.105, .436, .556), (.120, .405, .564), (.122, .362, .5715), (.122, .335, .572), (.122, .318, .572)], 7)
    u, v = V((.5, 0, .866)), V((-.866, 0, .5)); ol = [(-.030, -.004), (-.010, -.018), (.010, -.018), (.030, -.004), (.030, .004), (.010, .018), (-.010, .018), (-.030, .004)]; g = V(GASP)
    part('in_egr_pipe_gasket', plate(round_poly(ol, .005), .0011, g + Y * .0006, u, v, [(0, 0, .0085), (-.0215, 0, .0036), (.0215, 0, .0036)], 'gasket', .0001))
    m = min(range(len(P)), key=lambda i: abs(P[i].x + .020)); c = P[m]
    part('in_egr_pipe', tube(P, .0070, 'exhaust', 18, wall=.0012), plate(round_poly(ol, .005), .0060, g + Y * .0042, u, v, [(0, 0, .0062), (-.0215, 0, .0037), (.0215, 0, .0037)], 'exhaust', .0008), xf(lathe([(0, .0072), (0, .0098), (.002, .0130), (.018, .0130), (.018, .0112), (.004, .0112)], (0, 0, 0), Z, 6, 'exhaust', closed=True), frame((.122, .334, .572), -Y, X)), ring((.122, .3225, .572), Y, .0108, .0066, .004, 'exhaust', 24, .001),
         *[nut(g + u * k * .0215 + Y * .0073, Y, .006) for k in (-1, 1)], *[cyl(g + u * k * .0215 - Y * .010, g + u * k * .0215 + Y * .0150, .0029, 'zinc_yellow', 10) for k in (-1, 1)], ring(c, X, .0085, .0068, .014, 'steel_dark', 24, .0003), plate(round_poly([(-.007, .000), (.007, .000), (.007, -.034), (-.007, -.034)], .003), .0022, c + V((0, .0072, 0)), X, Z, [(0, -.027, .0036)], 'steel_dark', .0004), bolt(c + V((0, .0084, -.027)), Y, .006, .030))
b_egrpipe()

# ------------------------------------------------------------------------------------------------ hoses on the engine
H = 'hose'
PV, PA = V((-.0946, .115 - EY, DECK_Z + .1742)), V((-.80, 0, .60)); hz = V((.75, 0, .66)).normalized()          # PCV valve on the cam cover's slope: its hose makes a tight bend there
part('in_hose_pcv', big([V((-.196, .235, .738)) + hz * .008, V((-.196, .235, .738)) + hz * .024, (-.166, .235, .7615), (-.148, .235, .7690), PV + PA * .0400 + V((-.004, 0, -.0005)), PV + PA * .0270, PV + PA * .0136], .0094, 6), clip(PV + PA * .0185, PA, .0094, (0, 1, .2)))
part('in_hose_fuel_return', big([(-.151, .342, .7085), (-.151, .325, .7085), (-.1515, .290, .7078), (-.153, .262, .706), (-.153, .250, .7055)], .0068, wall=.0028), clip((-.151, .330, .7085), Y, .0068, Z), clip((-.153, .256, .7058), Y, .0068, Z))
part('in_hose_prc_manifold', vh([V((-.193, .186, .717)) + V((.9, 0, .45)).normalized() * .004, (-.180, .184, .7225), (-.170, .168, .7230), (-.163, .140, .715), PRC[0] - V((0, .55, -1)).normalized() * .009], .0040))
part('in_hose_fpr', vh([V((-.1645, .392, .7125)) + V((-1, 0, .30)).normalized() * .004, (-.182, .390, .7170), (-.188, .370, .7220), (-.176, .320, .7300), (-.166, .250, .7360), (-.160, .190, .7340), (-.160, .150, .7300), PRC[1] - V((0, 1, .15)).normalized() * .009], .0040))
part('in_hose_water_out', big([(-.170, .013, .6155), (-.170, .0245, .602), (-.1705, .0320, .583), (-.1670, .0430, .5610), (-.1560, .0680, .5515), (-.136, .122, .5495), (-.114, .176, .5495), (-.1050, .1995, .5400), (-.1045, .2015, .5180), (-.1045, .1950, .4985)], .0088), clip((-.1702, .024, .607), (0, 1, -.8), .0088, (-1, 0, 0)), clip((-.1045, .1990, .5080), (0, .41, .91), .0088, (-1, 0, 0)))
part('in_hose_water_in', big([(-.170, -.038, .616), (-.169, -.055, .6155), (-.158, -.072, .604), (-.142, -.062, .590), (-.142, -.024, .574), (-.114, .060, .5560), (-.096, .150, .5495), (-.096, .300, .5495), (-.097, .385, .5590), (-.095, .428, .5740), (-.084, .4500, .5870), (-.070, .4500, .5900), (-.066, .4400, .5900), (-.066, .4320, .5900)], .0076), clip((-.1698, -.045, .6158), Y, .0076, (-1, 0, 0)), clip((-.066, .4365, .590), Y, .0076, Z), cyl((-.066, .4240, .590), (-.066, .4440, .590), .0046, 'cast_alu', 16, bevel=.0006), cyl((-.066, .4240, .590), (-.066, .4285, .590), .0085, 'cast_alu', 6, bevel=.0006))
ALLENG = list(PARTS); group(ALLENG, (0, EY, 0)); EVT, ESN = EVT + Y * EY, ESN + Y * EY; EN = lambda x, y, z: V((x, y + EY, z)); LIP = -.107 + .038 + EY      # from here on: car axes. LIP = front edge of the throttle body
BD = TOWER_F[1] - .010; ED = EY + .165                                       # the photo was scaled with the towers at y 0.010 and cylinder 1 at -0.090: body pieces move by BD, engine pieces by ED

# ------------------------------------------------------------------------------------------------ air cleaner behind the left headlight, airflow meter (written round x = .299, moved to its place below)
MX, MZ = .293, .680; Y0, Y1 = -.006, .247; YM = (Y0 + Y1) / 2; YL = Y1 - Y0
def b_box():
    q = 'black_plastic'
    o = loft([rrs(.5335, .236, .326, Y0 + .040, Y1 - .055, .018), rrs(.5370, .232, .330, Y0 + .035, Y1 - .049, .020), rrs(.5570, .224, .334, Y0 + .026, Y1 - .038, .020), rrs(.5660, .216, .352, Y0 + .012, Y1 - .014, .016), rrs(.622, .209, .389, Y0 + .003, Y1 - .003, .014)], q)
    i = loft([rrs(.5365, .236, .326, Y0 + .040, Y1 - .054, .016), rrs(.5600, .2275, .3305, Y0 + .030, Y1 - .041, .018), rrs(.5690, .219, .349, Y0 + .015, Y1 - .017, .014), rrs(.640, .212, .386, Y0 + .006, Y1 - .006, .012)], q)
    # the front corner on the engine side stays shallow: the water inlet and its hose pass below it
    cut(o, box((.209, -.034, .5135), (.200, .200, .200), bevel=0)); cut(i, box((.2115, -.0315, .5160), (.200, .200, .200), bevel=0))
    cut(o, [i, cyl((.297, Y1 - .07, .580), (.297, Y1 + .04, .580), .0305, seg=40)])
    e = [plate(rr(.191, YL + .014, .014), .0060, (.299, YM, .6225), X, Y, [rr(.172, YL - .010, .010)], q, .0008), tube([(.297, Y1 + d, .580) for d in (-.060, -.010, .006, .021, .034)], .0335, q, 40, wall=.0026), ring((.297, Y1 + .032, .580), Y, .0352, .0330, .004, q, 40)]
    for k in range(8): y = Y0 + .030 + k * .0270; e += [cyl((.3530, y, .5690), (.3845, y, .6160), .0045, q, 12, bevel=.001)] + ([box((.2120, y, .594), (.0060, .011, .046), q, .002, 2)] if y > .076 else [])
    for k in (3, 4): e.append(box((.238 + k * .025, Y0 + .008, .594), (.011, .0060, .046), q, .002, 2))
    e += [plate([(Y0 + .009, .606), (Y0 + .016, .568), (Y0 - .022, .5345), (Y0 - .056, .5345), (Y0 - .056, .5395), (Y0 - .024, .545), (Y0 - .004, .600)], .030, (.328, 0, 0), Y, Z, (), q, .001), plate(rr(.036, .034, .006), .005, (.328, Y0 - .040, .5370), X, Y, [(0, 0, .0085)], q, .0008)]      # front foot
    e += [plate([(0, .600), (0, .560), (.036, .590), (.036, .600)], .028, (.388, .045, 0), X, Z, (), q, .001), plate(rr(.032, .034, .006), .005, (.424, .045, .598), X, Y, [(0, 0, .0085)], q, .0008)]                         # foot on the wing side
    e += [plate(rr(.030, .034, .006), .005, (.236, Y1 + .014, .598), X, Y, [(0, 0, .0085)], q, .0008), box((.236, Y1 - .006, .590), (.030, .024, .012), q, .002)]
    part('in_box_lower', o, *e)
    rb = []
    for x, y, z in ((.328, Y0 - .040, .5370), (.424, .045, .598), (.236, Y1 + .014, .598)): rb += [lathe([(-.007, .004), (-.007, .012), (-.003, .012), (-.0028, .0083), (.0028, .0083), (.003, .012), (.007, .012), (.007, .004)], (x, y, z), Z, 24, 'rubber', closed=True), bolt((x, y, z + .0080), Z, .008, .030), ring((x, y, z + .0073), Z, .0125, .0042, .0014, 'zinc', 24, .0003)]
    part('in_box_mounts', *rb)
    n = 42; vs, fs = [], []                                                  # filter: pleated paper in a moulded frame
    for k in range(2 * n + 1): y = Y0 + .0165 + (YL - .033) * k / (2 * n); z = .6315 if k % 2 else .6158; vs += [(.220, y, z), (.378, y, z)]
    for k in range(2 * n): fs.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    pl = new('pleat', vs, fs, 'white_plastic'); mod(pl, 'SOLIDIFY', thickness=.0008)
    part('in_box_filter', pl, plate(rr(.1715, YL - .0105, .010), .0085, (.299, YM, .6265), X, Y, [rr(.156, YL - .035, .006)], 'gasket', .0015), plate(rr(.164, YL - .027, .006), .0160, (.299, YM, .6235), X, Y, [rr(.158, YL - .033, .005)], 'white_plastic', .0003), *[box((x, YM, .6312), (.0025, YL - .034, .0016), 'gasket', .0004) for x in (.262, .336)])
    # lid: flat front with a trough for the meter, high dome behind it
    dome = loft([rrs(.634, .207, .391, .0865, Y1 - .001, .016), rrs(.690, .211, .387, .0875, Y1 - .006, .018), rrs(.718, .217, .380, .089, Y1 - .014, .022), rrs(.731, .228, .369, .094, Y1 - .026, .024), rrs(.737, .244, .353, .105, Y1 - .042, .022)], q)
    s = cast([dome, loft([rrs(.628, .206, .392, Y0, Y1 - .001, .014), rrs(.648, .210, .388, Y0 + .004, Y1 - .005, .014), rrs(.652, .214, .384, Y0 + .008, Y1 - .009, .012)], q), cyl((MX, .079, MZ), (MX, .101, MZ), .0475, seg=48), box((.264, .050, .650), (.030, .056, .020), bevel=.003)], .0021, 3, 15000, q)
    cut(s, [loft([rrs(.60, .209, .389, .091, Y1 - .004, .012), rrs(.690, .2135, .3845, .0915, Y1 - .0085, .016), rrs(.717, .2200, .3770, .093, Y1 - .017, .020), rrs(.7285, .231, .366, .098, Y1 - .029, .020), rrs(.7343, .246, .351, .108, Y1 - .045, .018)], q), loft([rrs(.60, .210, .388, Y0 + .004, Y1 - .005, .012), rrs(.6465, .213, .385, Y0 + .007, Y1 - .008, .012)], q),
            cyl((MX, -.12, MZ), (MX, .077, MZ), .0465, seg=48), cyl((MX, .05, MZ), (MX, .11, MZ), .0440, seg=48)] + [cyl((.24, y, .650), (.262, y, .650), .0032, seg=12) for y in (.034, .066)])
    e = [plate(rr(.193, YL + .016, .014), .0050, (.299, YM, .6295), X, Y, [rr(.172, YL - .010, .010)], q, .0008)]
    tr = [V((MX + .0475 * math.sin(a), 0, MZ - .0475 * math.cos(a))) for a in [math.radians(k) for k in range(-52, 53, 8)]]; e.append(loft([[p + Y * y for p in tr] + [p + Y * y + (p - V((MX, 0, MZ))).normalized() * -.0022 for p in tr[::-1]] for y in (Y0 + .006, .083)], q))
    for k in range(12): y = Y0 + .016 + k * .0201; e += [box((.2045, y, .6345), (.0100, .0022, .0100), q, .0004, 1), box((.3935, y, .6345), (.0100, .0022, .0100), q, .0004, 1)]
    for k in range(7): e.append(box((.222 + k * .0257, Y0 - .0025, .6345), (.0022, .0100, .0100), q, .0004, 1))
    for x, y in ((.2095, Y0 + .012), (.3945, Y0 + .012), (.2095, Y1 - .014), (.3945, Y1 - .014), (.2095, .105), (.3945, .105)): e += [cyl((x, y, .6185), (x, y, .640), .0085, q, 20, bevel=.001), bolt((x, y, .640), Z, .006, .024, 'zinc')]
    e += [plate(rr(.044, .018, .001), .0003, (.3888, .165, .690), Y, Z, (), 'label_white', .0001), text('B', (.3892, .151, .690), .015, Y, Z, .0002, 'black_paint'), text('BPE8', (.3892, .172, .688), .007, Y, Z, .0002, 'black_paint'), text('BPE8', (.364, .020, .6522), .009, X, Y, .0004, q)]
    part('in_box_lid', s, *e)
b_box()
def b_maf():
    q = 'black_plastic'
    sh = lathe([(-.012, .0338), (-.012, .0378), (-.0095, .0386), (-.0065, .0386), (-.004, .0378), (.022, .0378), (.0225, .0430), (.0265, .0430), (.027, .0405), (.079, .0405), (.0795, .0430), (.0835, .0430), (.084, .0385), (.100, .0385), (.118, .0415), (.126, .0428), (.126, .0412), (.110, .0375), (.092, .0338)], (MX, 0, MZ), Y, 72, q, closed=True)
    e = [box((MX, .053, MZ + .0375), (.060, .048, .010), q, .002)] + [box((MX - .029, y, MZ - .021), (.026, .014, .016), q, .003) for y in (.034, .066)]
    for y in (.034, .066): e += [cyl((.2485, y, .650), (.2660, y, .650), .0072, q, 20, bevel=.0008), ring((.2492, y, .650), X, .0048, .0032, .003, 'brass', 20, .0002)]
    e.append(box((MX - .0405, .053, MZ), (.0022, .050, .003), q, .0005))
    part('in_maf_body', sh, *e); part('in_maf_seal', ring((MX, .0905, MZ), Y, .0445, .0383, .010, 'rubber', 56, .0015))
    part('in_maf_bolts', *[bolt((.2483, y, .650), -X, .006, .028, 'zinc') for y in (.034, .066)])
    z0 = MZ + .042; cv = box((MX, .053, z0 + .0095), (.064, .052, .019), q, .0016); cut(cv, [box((MX, .053, z0 + .0035), (.059, .047, .024), bevel=.001)])
    part('in_maf_cover', cv, text('B6BF', (MX, .064, z0 + .0190), .009, X, Y, .0004, q), text('197400-0030', (MX, .050, z0 + .0190), .0055, X, Y, .0004, q), cyl((MX + .026, .072, z0 + .0186), (MX + .026, .072, z0 + .0196), .0022, 'zinc', 14), sock((MX - .031, .053, z0 + .009), (-1, 0, 0), Z, 5, .034, .0135, .021))
    b = [box((MX, .053, z0 + .0045), (.054, .042, .0014), 'pcb', .0002, 1), box((MX + .008, .056, z0 + .0067), (.014, .012, .003), q, .0004, 1), box((MX - .010, .046, z0 + .0063), (.008, .006, .0022), q, .0003, 1), box((MX - .012, .064, z0 + .0061), (.010, .004, .0018), 'white_plastic', .0002, 1), box((MX + .019, .040, z0 + .0070), (.008, .006, .0040), 'steel', .0004, 1)]
    b += [box((MX - .022 + k * .0055, .0355, z0 + .0056), (.0026, .0014, .0010), 'natural_plastic' if k % 2 else q, .0001, 1) for k in range(7)] + [box((MX + .004 + k * .0022, .0635, z0 + .0058), (.0009, .003, .0006), 'zinc', 0) for k in range(5)] + [tube([(MX - .031, .053 + (k - 2) * .0048, z0 + .009), (MX - .027, .053 + (k - 2) * .0048, z0 + .009), (MX - .0255, .053 + (k - 2) * .0048, z0 + .0055)], .0005, 'brass', 6) for k in range(5)]
    part('in_maf_board', *b)
    pipe = lathe([(.026, .0068), (.026, .0085), (.090, .0088), (.108, .0118), (.110, .0112), (.092, .0070)], (MX, 0, MZ), Y, 40, q, closed=True)
    part('in_maf_bypass', pipe, *[box((MX, y, MZ + .0235), (.0065, .006, .032), q, .001) for y in (.040, .066)], box((MX, .053, MZ + .0365), (.022, .036, .004), q, .0008), box((MX, .053, MZ - .0210), (.004, .030, .0265), q, .001))
    h = lambda y, m, r, L: [cyl((MX - L / 2, y, MZ), (MX + L / 2, y, MZ), r, m, 12, bevel=r * .4), *[cyl((MX + k * (L / 2 + .0008), y, MZ - .003), (MX + k * (L / 2 + .0008), y, MZ + .032), .0004, 'steel', 8) for k in (-1, 1)], *[cyl((MX + k * L / 2.2, y, MZ), (MX + k * (L / 2 + .0008), y, MZ), .00018, 'steel_polished', 6) for k in (-1, 1)]]
    part('in_maf_hotwire', *h(.048, 'filament', .0006, .006)); part('in_maf_compensator', *h(.058, 'white_plastic', .0006, .006))
    part('in_maf_iat', lathe([(0, 0), (.0004, .0012), (.002, .0019), (.0045, .0019), (.0055, .0010), (.0060, 0)], (MX + .018, .072, MZ + .016), Z, 14, 'gasket'), *[cyl((MX + .018 + d, .072, MZ + .021), (MX + .018 + d, .072, MZ + .044), .0004, 'steel', 6) for d in (-.0010, .0010)])
b_maf()
group(['in_box', 'in_maf'], (.020, -.168 + BD, 0)); MX, MY = .313, -.180 + BD            # axis and mouth of the meter on the car
def b_duct():
    P = smooth_path([(.317, .086, .580), (.318, .110, .579), (.332, .136, .574), (.364, .151, .571), (.412, .152, .571), (.446, .146, .588), (.474, .132, .627), (.500, .108, .676), (.516, .066, .708), (.518, .018, .715)], 6)
    fl = lambda t: min(1, max(0, (t - .30) / .2)) - min(1, max(0, (t - .72) / .2))                    # pressed flat where it squeezes past the brake cylinder
    d = sweep(P, lambda t: (.0372 - .004 * min(1, max(0, t - .12) * 5) - .0095 * fl(t) + .018 * max(0, t - .75), .0372 - .003 * min(1, max(0, t - .12) * 5) + .005 * fl(t) + .024 * max(0, t - .72), 2.0 + .5 * min(1, t * 2)), Z, 'black_plastic', .0024, 28)
    e = P[-1]; T = (P[-1] - P[-2]).normalized(); tab = V((.553, .050, .7180))
    part('in_duct', d, screwclamp(P[2] + V((0, .004, 0)), Y, .0376, (-.6, 0, .8)), sweep([e - T * .004, e, e + T * .001], lambda t: (.0400, .0400, 2.5), Z, 'black_plastic', .004, 36), box(tab + V((-.012, 0, -.006)), (.034, .024, .012), 'black_plastic', .003), plate(rr(.026, .024, .005), .004, tab, X, Y, [(.003, 0, .0045)], 'black_plastic', .0006), bolt(tab + V((.003, 0, .002)), Z, .006, .020))
b_duct(); group(['in_duct'], (0, BD, 0))

# ------------------------------------------------------------------------------------------------ crossover tube in front of the engine
CZ, CY = .692, -.322 + BD; NY = -.283 + BD
def b_xover():
    q = 'black_plastic'
    A = smooth_path([(MX, MY + .033, .680), (MX, MY + .002, .680), (MX, CY + .110, .6805), (MX - .010, CY + .073, .682), (MX - .036, CY + .040, .685), (MX - .076, CY + .016, .687), (MX - .122, CY + .004, .689), (.150, CY, .690), (.112, CY, CZ)], 16)
    def sh(t):
        k = min(1, max(0, (t - .68) / .28)); k = k * k * (3 - 2 * k); r = .0415; c = .0034 * (1 - math.cos((t - .45) / .28 * TAU * 8)) * .5 if .45 < t < .73 else 0
        return (r - .0105 * k + c, r + .0035 * k + c, 2 + 1.0 * k)
    a = sweep(A, sh, Z, q, .0028, 32); LY = LIP
    BP_ = smooth_path([(.137, CY, CZ), (.050, CY, CZ), (-.050, CY, CZ), (-.120, CY + .0005, CZ), (-.168, CY + .006, CZ - .001), (-.206, CY + .024, TZ + .003), (-.2295, CY + .050, TZ + .001), (TX, CY + .078, TZ), (TX, LY + .0235, TZ)], 8)
    def bs(t, d):
        k = min(1, max(0, (t - .45) / .40)); k = k * k * (3 - 2 * k); return (.0322 + .0052 * k - d, .0445 - .0071 * k - d, 2.5 - .5 * k)
    body = lambda d: [sweep(BP_, lambda t: bs(t, d), Z, q, 0, 48)]
    el = smooth_path([(-.200, CY + .008, .690), (-.232, CY + .001, .690), (-.268, CY, .689), (-.292, CY, .681), (-.300, CY, .664), (-.300, CY, .640)], 6)
    m = cast(body(0) + [tube(el, .0118, seg=20), cyl((-.216, NY, .706), (-.160, NY, .706), .0088, seg=20), cyl((-.230, NY, .702), (-.180, NY, .706), .0135, r2=.0118, seg=20)], .0022, 7, 17000, q)
    inn = cast(body(.0028), .003, 5, 8000, q)
    cut(m, [inn, box((.147, CY, CZ), (.02, .2, .2), bevel=0), cyl((TX, CY + .076, TZ), (TX, LIP + .05, TZ), .0336, seg=48), box((TX, LY + .0335, TZ), (.1, .02, .1), bevel=0), tube(el + [V((-.300, CY, .60))], .0092, seg=16), box((-.300, CY, .632), (.04, .04, .02), bevel=0), cyl((-.236, NY, .706), (-.150, NY, .706), .0060, seg=16)])
    e = [plate(rr(.012, .018, .002), .0025, (x, CY + .046, CZ - .004), X, Z, (), q, .0004) for x in (.07, -.060)] + [ring((TX, LY + .0215, TZ), Y, .0390, .0370, .003, q, 48)]
    part('in_xover', a, m, *e)
    part('in_xover_clamp_maf', screwclamp((MX, MY + .021, .680), Y, .0418, (-.9, 0, -.25), .013)); part('in_xover_clamp_tb', screwclamp((TX, LY + .0125, TZ), Y, .0376, (.35, 0, .95), .011, 'steel_dark'))
    # resonator: behind the tube, its upper edge level with the tube's (photo of a 1997 engine from the front left); what lies below that edge is an estimate
    o = cast([box((.043, CY + .0725, .671), (.082, .042, .068), bevel=.011), box((.082, CY + .0725, .662), (.030, .038, .050), bevel=.012), box((.043, CY + .046, .688), (.050, .030, .032), bevel=.008)], .0022, 6, 7000, q); cut(o, [box((.043, CY + .0725, .671), (.076, .036, .062), bevel=.009), box((.043, CY + .046, .688), (.044, .036, .026), bevel=.006)])
    part('in_resonator', o)
b_xover()
part('in_hose_bac', big([(-.300, CY, .668), (-.300, CY, .640), (-.299, CY, .605), (-.286, CY + .004, .580), (-.254, CY + .022, .584), (-.231, -.274 + ED, .604), (-.224, -.260 + ED, .6165), (-.224, -.236 + ED, .618)], .0142), clip((-.300, CY, .654), Z, .0142, (-1, 0, .1), .010), clip((-.224, -.248 + ED, .618), Y, .0142, (-.5, 0, -1), .010))
# breather: hose, steel pipe round the front of the cam cover, hose
w = lambda x, y, z: V((x, y + ED, z))
bp = fillet_path([w(.151, -.108, .736), w(.151, -.206, .729), w(.140, -.2545, .724), w(-.020, -.2545, .718), w(-.060, -.2625, .714)], .018)
BARE = 1994 <= int(os.environ.get('CAR_YEAR', 1996)) < 1996          # bare metal on the photos of 1994 and 1995 engines, black on those of 1996 and 1997
part('in_breather_pipe', tube(bp, .0062, 'chrome' if BARE else 'black_paint', 16, wall=.001), *[o for x in (.005, .121) for o in (ring(w(x, -.2545, .7185 + x * .038), X, .0078, .0060, .012, 'zinc' if BARE else 'black_paint', 20, .0003), plate(rr(.014, .042, .003), .0018, w(x, -.2380, .7130 + x * .038 / 2), X, (0, 1, -.0022 / .013 if x > .1 else 0), [(0, .015, .0034)], 'zinc' if BARE else 'black_paint', .0004), bolt(w(x, -.2230, .7140), Z, .006, .012, 'zinc'))])          # its two brackets lie on lugs in front of the cam cover's box
part('in_hose_breather', big([w(.110, -.073, .738), w(.130, -.0735, .738), w(.146, -.081, .737), w(.151, -.100, .7365), w(.151, -.124, .735)], .0092), clip(w(.120, -.073, .738), X, .0092, Z), clip(w(.151, -.114, .7358), Y, .0092, Z), big([w(-.046, -.2590, .715), w(-.062, -.2630, .714), (-.105, -.270 + (BD + ED) / 2, .711), (-.138, NY + .005, .707), (-.158, NY, .706), (-.178, NY, .706)], .0100), clip(w(-.054, -.2610, .7145), (1, .3, 0), .0100, Z), clip((-.169, NY, .706), X, .0100, Z))

# ------------------------------------------------------------------------------------------------ solenoids, boost sensor and canister on the right inner wing
part('in_sol_bracket', plate(round_poly([(-.622, -.050), (-.545, -.050), (-.545, .070), (-.622, .070)], .008), .0020, (0, BD, .6500), X, Y, [(-.575, -.036, .0035)], 'zinc', .0004), box((-.621, .010 + BD, .6700), (.0020, .116, .038), 'zinc', .0006), box((-.5455, .052 + BD, .6285), (.0020, .026, .044), 'zinc', .0005), box((-.5555, .052 + BD, .6070), (.022, .026, .0020), 'zinc', .0005), bolt((-.5565, .052 + BD, .6080), Z, .006, .004), *[bolt((-.555, y + BD, .6510), Z, .005, .006, 'zinc') for y in (-.036, .058)], *[bolt((-.6200, y + BD, .682), X, .005, .010, 'zinc') for y in (-.044, -.012)])
S1 = solenoid('in_egr_sol_vac', (-.606, -.012 + BD, .672), Z, X, [(0, 1, .25), (1, .3, .5)]); S2 = solenoid('in_egr_sol_vent', (-.606, -.044 + BD, .672), Z, X, [(0, -1, .25), (1, -.1, .5)])
part('in_egr_filter', lathe([(0, .0029), (.004, .0029), (.004, .0115), (.0055, .0130), (.0200, .0130), (.0215, .0115), (.0215, 0)], (-.606, -.0800 + BD, .690), -Y, 28, 'black_plastic'), *[cyl((-.606 + .0128 * math.cos(a), -.0875 + BD, .690 + .0128 * math.sin(a)), (-.606 + .0128 * math.cos(a), -.0985 + BD, .690 + .0128 * math.sin(a)), .0009, 'black_plastic', 6) for a in [TAU * k / 14 for k in range(14)]], vh([S2[0] - V((0, -1, .25)).normalized() * .010, (-.606, -.074 + BD, .6945), (-.606, -.084 + BD, .690)], .0040))
def b_boost():
    c = V((-.604, .044 + BD, .700)); q = 'black_plastic'
    if YEAR > 1995: part('in_boost_sensor', box(c, (.022, .046, .022), q, .003), box(c - Z * .0100, (.026, .050, .005), q, .0015), box(c + Z * .0125 + X * .002, (.016, .018, .008), q, .002), plate(rr(.018, .010, .0008), .0003, c + X * .0112 + Z * .002, Y, Z, (), 'zinc', .0001), cyl(c + V((0, -.014, -.010)), c + V((0, -.014, -.022)), .0085, q, 20, bevel=.001), barb(c + V((0, -.014, -.021)), -Z, .0026, .0150, q), sock(c + V((0, .012, -.011)), -Z, X, 3, .0205, .0145, .022), plate(rr(.018, .040, .003), .0020, c + V((-.0125, 0, -.022)), Y, Z, [(0, .026, .003)], 'zinc', .0004), box(c + V((-.019, 0, -.040)), (.016, .018, .0022), 'zinc', .0005), bolt(c + V((-.0110, .000, .0065)), X, .004, .006, 'zinc'))
    return c + V((0, -.014, -.032))
BT = b_boost(); WD = V((.066, 0, .038)); group(['in_sol_', 'in_egr_sol_', 'in_egr_filter', 'in_boost'], WD); S1, S2, BT = [p + WD for p in S1], [p + WD for p in S2], BT + WD
# protector sleeve with the hoses between the manifold's rear and the wing
SL = smooth_path([(-.292, .196 + ED, .716), (-.345, .172 + ED, .722), (-.405, .150 + BD, .740), (-.460, .112 + BD, .752), (-.493, .070 + BD, .744)], 6)
if YEAR == 1994: SL = smooth_path([(-.290, .240, .715), (-.303, .200, .722), (-.306, .150, .722), (-.318, .108, .704), (-.360, .084, .702), (-.420, .076, .704), (-.465, .070, .712), (-.490, .064, .728)], 5)     # below the throttle cable, in front of the first ABS unit (photo of a 1994 car)
def in_sleeve(off, a, b):
    """A hose that comes from a, runs inside the sleeve at the given offset (across, up) and ends at b."""
    m = [P + V((off[0] * .4, off[0], off[1])) for P in SL[1:-1:5]]; return vh(a + m + b, .0034)
part('in_hose_sleeve', tube(SL, .0125, 'rubber', 18, wall=.0016), *[ring(SL[i], SL[i + 1] - SL[i - 1], .0134, .0120, .005, 'black_plastic', 24, .0004) for i in (2, -3)])
er = EN(-.255, .297, .705)
part('in_hose_egr_source', in_sleeve((.0045, -.004), [er + Y * .006, er + Y * .024, V((-.262, .190 + ED, .708))], [WD + V((-.565, .048 + BD, .704)), WD + V((-.578, .022 + BD, .698)), S1[1] - V((1, .3, .5)).normalized() * .010]))
part('in_hose_egr_signal', in_sleeve((-.0045, -.004), [EVT - (EVT - EB - Y * EY).normalized() * .012, EVT + V((-.010, .012, .004))], [WD + V((-.560, .040 + BD, .706)), WD + V((-.572, .018 + BD, .710)), WD + V((-.590, .020 + BD, .704)), S1[0] - V((0, 1, .25)).normalized() * .010]))
part('in_hose_egr_link', vh([S1[1] - V((1, .3, .5)).normalized() * .001 + V((.002, 0, .004)), S1[1] + V((.012, -.006, .012)), S2[1] + V((.014, .006, .012)), S2[1] - V((1, -.1, .5)).normalized() * .010], .0034), cyl(S1[1] - V((1, .3, .5)).normalized() * .003, S1[1] + V((1, .3, .5)).normalized() * .010, .0044, 'black_plastic', 12, bevel=.0008))
if YEAR > 1995: part('in_hose_boost', in_sleeve((.000, .005), [ESN - V((.0, .010, .002)), ESN + V((-.012, .008, .004)), V((-.268, .204 + ED, .716))], [WD + V((-.556, .058 + BD, .692)), WD + V((-.572, .048 + BD, .672)), WD + V((-.592, .034 + BD, .662)), BT + Z * .008]))
CN = V((-.388, -.141 + BD, .0520))
def b_can():
    prof = [(.492, .0036), (.492, .0420), (.4945, .0470), (.500, .0490), (.503, .0490), (.505, .0470), (.632, .0470), (.634, .0480), (.637, .0480), (.639, .0470), (.662, .0465), (.671, .0420), (.675, .0330), (.676, 0), (.6748, 0), (.6738, .0325), (.670, .0410), (.6615, .0454), (.505, .0458), (.4935, .0410), (.4932, .0036)]
    part('in_canister', lathe(prof, CN, Z, 64, 'black_plastic_gloss', closed=True), lathe([(.670, .0060), (.688, .0060), (.690, .0070), (.693, .0060), (.697, .0055), (.697, .0040), (.670, .0040)], CN + V((.006, .004, 0)), Z, 20, 'black_plastic', closed=True), lathe([(.670, .0030), (.695, .0030), (.695, .0018), (.670, .0018)], CN + V((-.014, -.026, 0)), Z, 14, 'black_plastic', closed=True), lathe([(.494, .0060), (.486, .0060), (.4845, .0050), (.4845, .0038), (.494, .0038)], CN, Z, 20, 'black_plastic', closed=True), *[box(CN + V((.018 * math.cos(a), .004 + .018 * math.sin(a), .6755)), (.005, .005, .0014), 'black_plastic', .0004) for a in [TAU * k / 8 for k in range(8)]], *[box(CN + V((-.0480, k * .012, .575)), (.006, .004, .070), 'black_plastic', .001) for k in (-1, 1)])
    part('in_canister_charcoal', cyl(CN + Z * .5130, CN + Z * .6520, .0450, 'black_paint', 48, bevel=.001)); part('in_canister_filters', *[cyl(CN + Z * a, CN + Z * b, .0448, m, 48, bevel=.0006) for a, b, m in ((.5085, .5130, 'cloth_seat'), (.6520, .6565, 'cloth_seat'), (.5070, .5083, 'black_plastic'))], spring(CN + Z * .4945, CN + Z * .5070, .030, .0018, 2.5, 'steel', 8))
    part('in_canister_bracket', plate(rr(.080, .044, .005), .0022, CN + V((-.0508, -.002, .575)), Y, Z, (), 'steel_dark', .0005), *[bolt(CN + V((-.0497, .0310, .575 + k * .012)), X, .006, .016) for k in (-1, 1)], ring(CN + Z * .575, Z, .0486, .0470, .014, 'steel_dark', 48, .0003))
b_can()
PGB = [box((-.560, -.0370 + BD, .667), (.020, .0022, .034), 'steel_dark', .0005)]
PG = solenoid('in_purge', (-.560, -.0520 + BD, .672), Z, -Y * .4 + X * .92, [(.5, -1, .1), (1, .3, .3)], 1.05, PGB); group(['in_purge'], WD); PG = [p + WD for p in PG]
part('in_hose_purge_canister', vh([PG[0] - V((.5, -1, .1)).normalized() * .010, PG[0] + V((.008, -.014, .002)), WD + V((-.520, -.095 + BD, .712)), CN + V((-.036, -.040, .698)), CN + V((-.020, -.030, .7015)), CN + V((-.014, -.026, .697)), CN + V((-.014, -.026, .682))], .0042))
pm = EN(-.198, .032, .712)
part('in_hose_purge_manifold', vh([PG[1] - V((1, .3, .3)).normalized() * .010, PG[1] + V((.016, .004, .000)), (-.462, -.028 + BD, .690), (-.425, -.045 + BD, .664), (-.372, -.050 + BD, .646), (-.334, -.082 + BD, .596), (-.310, -.112 + ED, .560), EN(-.270, .020, .558), EN(-.205, .022, .556), EN(-.160, .020, .570), EN(-.147, .018, .600), EN(-.148, .018, .650), EN(-.156, .016, .700), EN(-.166, .024, .722), pm + V((.016, 0, .008)), pm + V((.004, 0, .002))], .0040))
c2 = EN(-.198, .050, .712)
part('in_hose_cruise', vh([c2 + V((.004, 0, .002)), c2 + V((.016, 0, .008)), EN(-.166, .040, .729), EN(-.156, .010, .724), EN(-.152, -.045, .712), w(-.140, -.244, .700), w(-.090, -.2525, .690), w(.005, -.2475, .682), w(.110, -.2475, .677), w(.205, -.250, .655), (.270, -.262 + BD, .628), (.340, -.284 + BD, .604), (.420, -.288 + BD, .594), (.480, -.284 + BD, .5975), (.500, -.268 + BD, .600), (.500, -.250 + BD, .600)], .0038))
tv = V((-.394, .030, .690)); part('in_hose_tank_vapour', big([CN + V((.006, .004, .674)), CN + V((.006, .004, .688)), CN + V((.006, .015, .6995)), CN + V((.002, .050, .6985)), (-.390, -.026, .737), (-.3938, .004, .717), tv + V((.0002, -.010, .009))], .0085, 6), clip(CN + V((.006, .004, .684)), Z, .0085, (1, .3, 0)), cyl(tv + V((0, .008, -.007)), tv + V((.0002, -.016, .0145)), .0056, 'black_plastic', 16, bevel=.0006), ring(tv + V((0, -.004, .0036)), (0, -.74, .67), .0085, .0040, .004, 'black_plastic', 20, .0004))
part('in_hose_canister_drain', big([CN + Z * .490, CN + V((.004, .000, .4835)), CN + V((.018, .001, .4800)), CN + V((.044, .004, .4796))], .0085, 5))
def knit(o):
    """Close the hair-thin gaps that the cuts leave in a casting: split an open edge at a corner that lies on it, take off loose flaps, fill what is left."""
    bm = bmesh.new(); bm.from_mesh(o.data); opened = lambda: [e for e in bm.edges if len(e.link_faces) == 1]; n0 = len(opened())
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6)
    for _ in range(8):
        op = opened(); hit = 0; vs = {v for e in op for v in e.verts} | {v for e in bm.edges if len(e.link_faces) > 2 for v in e.verts}
        for e in op:
            if not e.is_valid: continue
            a, b = e.verts; d = b.co - a.co; best = None
            for v in vs:
                if not v.is_valid or v in (a, b): continue
                t = (v.co - a.co).dot(d) / max(d.length_squared, 1e-18)
                if .001 < t < .999 and (a.co + d * t - v.co).length < 5e-6 and (best is None or abs(t - .5) < abs(best[0] - .5)): best = (t, v)
            if best: n = bmesh.utils.edge_split(e, a, best[0])[1]; bmesh.ops.weld_verts(bm, targetmap={n: best[1]}); hit += 1
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        flaps = {f for e in opened() for f in e.link_faces if all(len(q.link_faces) != 2 for q in f.edges)}
        if flaps: bmesh.ops.delete(bm, geom=list(flaps), context='FACES'); hit += 1
        if not hit: break
    if opened(): bmesh.ops.holes_fill(bm, edges=opened(), sides=8)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for f in bm.faces: f.smooth = True
    print('knit', o.name, n0, '->', len(opened()), [tuple(round(c, 4) for c in e.verts[0].co) for e in opened()][:6], 'edges shared by three:', sum(len(e.link_faces) > 2 for e in bm.edges)); bm.to_mesh(o.data); bm.free()
knit(PARTS['in_bac_body'])
export('intake')
