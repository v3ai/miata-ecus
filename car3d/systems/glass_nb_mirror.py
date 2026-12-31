# Door mirror of the second generation (1999-2005): one drop-shaped shell that runs down into its neck, on a black foot. Run from glass.py, whose names it uses.
# Measured in six photos with solved cameras: y 1.012 to 1.20, z 0.806 to 0.922, outermost x 0.912; opening turned 30 degrees outwards.
def soft_(q, k=7, m=64):
    q = A(q); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; u = np.linspace(0, s[-1], 512, endpoint=False); z = np.interp(u, s, np.r_[q[:, 0], q[0, 0]]) + 1j * np.interp(u, s, np.r_[q[:, 1], q[0, 1]]); f = np.fft.fft(z) / 512; w = np.fft.fftfreq(512, 1 / 512); f *= np.exp(-(w / k) ** 4); t = np.linspace(0, 1, m, endpoint=False); z = (f[None] * np.exp(2j * np.pi * t[:, None] * w[None])).sum(1); return np.stack([z.real, z.imag], 1)
mm = A((.838, 1.156, .864)); _th = math.radians(30); mu = A((math.cos(_th), math.sin(_th), 0.)); mv = A((0, 0, 1.)); mw = A((math.sin(_th), -math.cos(_th), 0.)); MB, MH = .085, .057
OPEN = soft_([(-.080, .030), (-.066, .053), (-.030, .0595), (.012, .0575), (.050, .044), (.076, .020), (.086, -.008), (.080, -.028), (.056, -.042), (.012, -.051), (-.036, -.057), (-.064, -.056), (-.077, -.036), (-.082, -.004)])
OC_ = OPEN.mean(0); FW = A((-.030, -.106, -.004))      # from the middle of the opening to the foremost point: it leans towards the car
def orow(k, d, sh=0.): return [tv(mm + mu * (OC_[0] + (x - OC_[0]) * k) + mv * (OC_[1] + (y - OC_[1]) * k) + mw * d + FW * sh) for x, y in OPEN]
arc = [(max(math.cos(t), 0) ** .88, math.sin(t) ** .94) for t in np.linspace(0, math.pi / 2 * .985, 18)]
out_ = [orow(k, 0, s) for k, s in arc]; in_ = [orow(k * .962, 0, s * .972) for k, s in arc[:-1]]
house = mloft(out_[::-1] + [orow(.997, -.0040), orow(.985, -.0068), orow(.968, -.0076), orow(.952, -.0060), orow(.945, -.0020)] + in_, ['paint'] * (len(out_) + 2) + ['black_plastic'] * (len(in_) + 2))
def nrow(cx, cy, z, a, b, sk=0., n=48): return [tv((cx + a * math.sin(TAU * k / n), cy + b * math.cos(TAU * k / n), z + sk * a * math.sin(TAU * k / n))) for k in range(n)]
FX, FY = .7400, 1.0640; zf_ = lambda x, y: door_z(x, y)
def foot_(k, dz=0.): return [tv((x, y, zf_(x, y) + dz)) for x, y in [(FX + .0270 * k * math.sin(TAU * i / 48), FY + .0530 * k * math.cos(TAU * i / 48)) for i in range(48)]]
z0_ = zf_(FX, FY) + .017; neck = [(.7430, 1.0635, z0_, .0245, .0500, -.25), (.7450, 1.0640, z0_ + .008, .0240, .0490, -.22), (.7500, 1.0660, z0_ + .020, .0235, .0470, -.15), (.7590, 1.0700, z0_ + .034, .0250, .0450, -.1), (.7710, 1.0760, z0_ + .049, .0280, .0430, 0), (.7830, 1.0830, z0_ + .064, .0300, .0400, 0)]
nk_ = loft([nrow(*q) for q in neck], 'paint'); nk_ = cut(nk_, [loft([orow(k * .972, 0, s * .980) for k, s in arc[:-1]], 'paint'), loft([nrow(x, y, z + dz, a - .0050, b - .0055, sk) for (x, y, z, a, b, sk), dz in zip(neck, (-.004, 0, 0, 0, 0, .004))], 'paint')])
both('gl_mirror_housing', house, nk_, smooth=45)
_ft = nrow(.7430, 1.0635, z0_ - .0008, .0250, .0505, -.25); _fb = foot_(1, .0012); mixr = lambda t, o: [a * (1 - t) + b * t + V(((a.x - FX), (a.y - FY) * .5, 0)) * o for a, b in zip(_fb, _ft)]
both('gl_mirror_base', loft([foot_(.93, .0012), _fb, mixr(.15, .02), mixr(.5, .01), mixr(.95, 0), [a.lerp(V((.7430, 1.0635, z0_ - .0008)), .05) for a in _ft], [a.lerp(V((.7430, 1.0635, z0_ - .0008)), .30) for a in _ft]], 'black_plastic'),
     loft([foot_(1.0, -.0014), foot_(1.02, -.0004), foot_(1.02, .0006), foot_(1.0, .0012)], 'rubber'), *[cyl(tv((FX, FY + k, zf_(FX, FY + k) + .001)), tv((FX - .006, FY + k, zf_(FX, FY + k) - .022)), .003, 'zinc_yellow', 10) for k in (-.030, .030)], *[nut(tv((FX - .0052, FY + k, zf_(FX, FY + k) - .0185)), (-.27, 0, -1), .006) for k in (-.030, .030)], smooth=40)
both('gl_mirror_glass', loft([orow(k, d) for k, d in ((.905, .0030), (.910, .0038), (.910, .0046), (.905, .0052))], 'reflector'), loft([orow(k, d) for k, d in ((.905, .0053), (.918, .0040), (.922, .0062), (.900, .0085), (.40, .0090))], 'black_plastic'))
MIR = A((FX, FY, zf_(FX, FY) - .002)); mm = mm + mu * (OC_[0] - .024) + mv * OC_[1] + mw * .0120; W1, W2 = A((.7600, 1.0700, z0_ + .040)), A((.7440, 1.0640, z0_))
def mrow(a, b, d, sh=0, up=0): return [tv(mm + mu * (x + sh) + mv * (y + up) + mw * d * .85) for x, y in mo2(a * .85, b * .85)]
