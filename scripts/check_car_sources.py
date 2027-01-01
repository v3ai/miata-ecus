#!/usr/bin/env python3
"""Checks that every year in a packed car (viewer/car) is made of that year's own files: a file that was left out when packing does not show otherwise, the year below it simply shines through.
   python3 scripts/check_car_sources.py [--car FOLDER] [--built FOLDER] [year ...]
   Always: the sample plate of every year shows that year. --built: the folder with the built years (out for 1996-97, out_<year>/<system>.glb), as for car3d/pack_years.py; then every piece of every year is also compared with the newest file
   that holds for it: its own, else that of the year it is laid over. Prints only faults. Needs numpy, scipy, DracoPy, meshoptimizer (car3d/README.md)."""
import json, os, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/car3d')
import light, pack_years as PY
a = sys.argv[1:]; take = lambda k, d: (a.pop(a.index(k) + 1), a.remove(k))[0] if k in a else d
D, B = os.path.abspath(take('--car', R + '/viewer/car')), take('--built', None); J = lambda f: json.load(open(f)); bad = []
def fault(*x): print('BAD', *x, flush=True); bad.append(1)
base, Y = J(D + '/parts.json'), J(D + '/years.json'); KEYS = [s['k'] for s in base['systems']]; years = [y for y in Y['years'] if not a or y in a]; FILES = {}
def packed(y, s):
    k = (y, s)
    if k not in FILES: FILES[k] = PY.Glb(open(f'{D}/{s}.glb.gz' if y == 'base' else f'{D}/y{y}/{s}.glb.gz', 'rb').read())
    return FILES[k]
def car(y):
    """The pieces of a year -> {id: (system, packed file it comes from)}: the same sum as on the page."""
    if y == 'base': return {p['i']: (KEYS[p['s']], 'base') for p in base['parts']}
    out = car('base')
    for q in [*Y['years'][y]['over'][::-1], y]:
        d = J(f'{D}/y{q}/index.json'); [out.pop(i, 0) for i in d['drop']]
        for p in d['parts']: out[p['i']] = (KEYS[p['s']], out.get(p['i'], (0, 'base'))[1])
        for s, x in d['sys'].items():
            for i in x.get('ids', []): out[i] = (s, q)
    return out
CARS = {y: car(y) for y in ['base', *years]}

def digits(g):
    """The last four characters of the plate, each as (triangles, width, how far its middle lies above half height)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    P, names = g.mesh(); V, F, m = P['gl_licence_plate']; F = F[m == names.index('gauge_face')]; u, n = np.unique(np.round(V, 5), axis=0, return_inverse=True); F = n.reshape(-1)[F]; c = connected_components(coo_matrix((np.ones(2 * len(F)), (F[:, :2].T.ravel(), F[:, 1:].T.ravel())), (len(u),) * 2))[1]; L = []
    for k in np.unique(c[F[:, 0]]):
        T = u[F[c[F[:, 0]] == k]]; lo, hi = u[c == k].min(0), u[c == k].max(0); A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); z = (T.mean(1)[:, 2] @ A / A.sum() - lo[2]) / (hi[2] - lo[2]); L.append((-(lo[0] + hi[0]) / 2, (len(T), round(float(hi[0] - lo[0]), 3), round(float(z), 2))))          # read from behind the car: its left side first
    return [x for _, x in sorted(L)[-4:]]
near = lambda p, q: p[0] == q[0] and abs(p[1] - q[1]) < .0015 and abs(p[2] - q[2]) < .025
seen = {y: digits(packed(c['gl_licence_plate'][1], 'glass')) for y, c in CARS.items() if 'gl_licence_plate' in c}; real = {y: (str(Y['base'][0]) if y == 'base' else y[:4]) for y in seen}
votes = {}
for y, d in seen.items():
    for ch, x in zip(real[y], d): votes.setdefault(ch, []).append(x)
shape = {}
for ch, l in sorted(votes.items(), key=lambda v: -len({y for y in real if v[0] in real[y]})):           # the digits that most years have first; two digits never look the same, so one wrong plate cannot pass for the rule
    l = [x for x in l if not any(near(x, z) for z in shape.values())]
    if l: shape[ch] = max(l, key=lambda x: sum(near(x, z) for z in l))
read = lambda x: ''.join(sorted(ch for ch, z in shape.items() if near(x, z))) or '?'
for y, d in seen.items():
    t = [read(x) for x in d]
    if any(ch != r for ch, r in zip(real[y], t)): fault(f"{real[y] if y == 'base' else y}: the plate does not show the year, but", ' '.join(t))
for y in CARS:
    if 'gl_licence_plate' not in CARS[y]: fault(f'{y}: no plate')
print('plates:', len(seen), 'years looked at, digits', ' '.join(sorted(shape)))

if B:
    SRC, SAME = {}, {}
    def built(y, s):
        for q in ([] if y == 'base' else [y, *map(str, Y['years'][y]['over'])]) + ['base']:
            f = f"{B}/{'out' if q == 'base' else 'out_' + q}/{s}.glb"
            if os.path.exists(f): return f
    def source(f, s):
        if f not in SRC: SRC[f] = PY.Glb(light.ready(open(f, 'rb').read(), s, B + '/.light')[0][0])
        return SRC[f]
    for y, c in CARS.items():
        for s in KEYS:
            f = built(y, s); own = f and f"/out{'' if y == 'base' else '_' + y}/" in f; here = {i: q for i, (k, q) in c.items() if k == s and not i.startswith('el_our_')}
            if not f: fault(f'{y}: {s}: no built file'); continue
            G = source(f, s); gone = PY.info(s, Y['base'][0] if y == 'base' else int(y) if y.isdigit() else y)[1]; name = f[len(B) + 1:]
            for i, q in here.items():
                if i in G.at and (q, f, i) not in SAME: P = packed(q, s); SAME[q, f, i] = P.mark(i) == G.mark(i) or PY.alike(P, G, i)
            for what, l in ('differ from', [i for i, q in here.items() if i in G.at and not SAME[q, f, i]]), ('are not in', [i for i in here if i not in G.at]), ('are left out, though in', [i for i in G.at if i not in here and i not in gone and not i.startswith('el_our_')]):
                if l: fault(f"{y}: {s}: {len(l)} pieces {what} {name}{'' if own else ' (no file of its own)'}:", ' '.join(l[:6]) + (' ...' if len(l) > 6 else ''))
        print(f'{y}: compared with its files', flush=True)
print('\n' + (f'{len(bad)} faults' if bad else 'all right')); sys.exit(bool(bad))
