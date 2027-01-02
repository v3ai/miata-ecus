#!/usr/bin/env python3
"""Packs the other model years for the page: viewer/car/years.json (which years there are) and viewer/car/y<year>/ with only what that year has different.
   CAR_YEARS=... python3 car3d/pack_years.py [--to FOLDER] [--same system,system] [--no-ways] [--see] [year ...]
   CAR_YEARS: the folder that holds the built years, out_<year>/<system>.glb and .json (the CAR_OUT of that year); without year numbers: every year that is there or that has texts of its own.
   2004t is the Mazdaspeed of 2004-05: out_2004t over 2004, its texts in info/turbo/<system>.json on top of those of 2004.
   Run pack.py first: the packed 1996-97 car in viewer/car is what every year is compared with; its files are only read. How the layers work: car3d/YEARS.md. Needs numpy, scipy, numba, DracoPy.
   --same: these systems have not been built for the year yet, take them from the year before in the chain. --no-ways: leave out how it comes apart (takes minutes); for quick looks. --see: also work out what one sees of the closed car (inside.py, a quarter of an hour a year);
   without it the page draws everything there is in that year's closed car, which is slower but right. Needs meshoptimizer too."""
import glob, gzip, hashlib, json, os, re, shutil, struct, sys, tempfile, time
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
try: import DracoPy, meshoptimizer
except ImportError as e: sys.exit(f'{e.name} is missing, nothing has been packed. car3d/README.md says how to install it.')
import light
US = [1990, 1991, 1992, 1993, 1994, 1995, 1996, 1997, 1999, 2000, 2001, 2002, 2003, 2004, '2004t', 2005]
num = lambda y: int(str(y)[:4]); turbo = lambda y: str(y).endswith('t'); LABEL = {'2004t': '2004–05 Mazdaspeed'}          # a car beside the normal one of its year
OVER = {1990: None, 1991: 1990, 1992: 1991, 1993: 1992, 1994: None, 1995: 1994, 1997: None, 1999: None, 2000: 1999, 2001: None, 2002: 2001, 2003: 2002, 2004: 2003, 2005: 2004, '2004t': 2004}        # what a year is laid over; None: the 1996-97 car
BASE = [1996, 1997]
# what the page's engine and wheels turn by: bore, crank throw, rod length (m), final drive. 1.6: 78 x 83.6 mm, 1.8: 83 x 85 mm (Mazda)
ENGINE = {'16': dict(bore=.078, throw=.0418, final=4.3), '18': dict(bore=.083, throw=.0425, final=4.1), 'nb': dict(bore=.083, throw=.0425, final=4.3), 't': dict(bore=.083, throw=.0425, final=4.1)}
engine = lambda y: ENGINE['t' if turbo(y) else '16' if y < 1994 else '18' if y < 1998 else 'nb']
TOL = .00025                                                                  # nearer than this everywhere: the same piece, only rounded another way
SOLO = .75                                                                    # a year that changes more than this share of a system brings the whole system, and the page does not load the one below
tidy = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')); sha = lambda b: hashlib.sha1(b).hexdigest()[:10]; r3 = lambda v: [round(x, 3) for x in v]

class Glb:
    """A built system: its pieces with their packed meshes, and a new file with only some of them."""
    def __init__(s, b):
        if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
        n = struct.unpack('<I', b[12:16])[0]; s.g = json.loads(b[20:20 + n]); s.B = b[28 + n:]; s.raw = b; s.at = {}; s._m = None
        for k in s.g['scenes'][s.g.get('scene', 0)]['nodes']: s.at.setdefault(s.g['nodes'][k]['name'], []).append(k)
    def view(s, k): v = s.g['bufferViews'][k]; o = v.get('byteOffset', 0); return s.B[o:o + v['byteLength']]
    def views(s, p):
        d = p.get('extensions', {}).get('KHR_draco_mesh_compression')
        return [d['bufferView']] if d else [s.g['accessors'][a]['bufferView'] for a in [*p['attributes'].values(), *([p['indices']] if 'indices' in p else [])]]
    def mark(s, i):
        """The same mark: byte for byte the same piece."""
        h = hashlib.sha1()
        for k in s.at[i]:
            nd = s.g['nodes'][k]; h.update(json.dumps([nd.get(x) for x in ('matrix', 'translation', 'rotation', 'scale')]).encode())
            for p in s.g['meshes'][nd['mesh']]['primitives']: h.update(s.g['materials'][p['material']]['name'].encode() if 'material' in p else b'-'); [h.update(s.view(v)) for v in s.views(p)]
        return h.hexdigest()
    def size(s, ids): return sum(s.g['bufferViews'][v]['byteLength'] for v in {v for i in ids for k in s.at[i] for p in s.g['meshes'][s.g['nodes'][k]['mesh']]['primitives'] for v in s.views(p)})
    def mesh(s):
        if s._m is None:
            import mesh
            with tempfile.NamedTemporaryFile(suffix='.glb') as f: f.write(s.raw); f.flush(); s._m = mesh.load(f.name)
        return s._m
    def only(s, ids):
        """A file with only these pieces; the packed meshes go over as they are."""
        g, new = s.g, {k: v for k, v in s.g.items() if k not in ('nodes', 'meshes', 'accessors', 'bufferViews', 'materials', 'scenes', 'buffers')}; M, A, V, T, out = {}, {}, {}, {}, bytearray()
        def put(d, k, l, x):
            if k not in d: d[k] = len(l); l.append(x(k))
            return d[k]
        nodes, meshes, acc, views, mats = [], [], [], [], []
        def view(k):
            while len(out) % 4: out.append(0)
            v = {**g['bufferViews'][k], 'byteOffset': len(out)}; out.extend(s.view(k)); return v
        def accessor(k): a = dict(g['accessors'][k]); 'bufferView' in a and a.update(bufferView=put(V, a['bufferView'], views, view)); return a
        def mesh_(k):
            pr = []
            for p in g['meshes'][k]['primitives']:
                q = json.loads(json.dumps(p)); q['attributes'] = {n: put(A, a, acc, accessor) for n, a in p['attributes'].items()}
                if 'indices' in p: q['indices'] = put(A, p['indices'], acc, accessor)
                if 'material' in p: q['material'] = put(T, p['material'], mats, lambda k: g['materials'][k])
                d = q.get('extensions', {}).get('KHR_draco_mesh_compression')
                if d: d['bufferView'] = put(V, d['bufferView'], views, view)
                pr.append(q)
            return {**g['meshes'][k], 'primitives': pr}
        for i in ids:
            for k in s.at[i]: nodes.append({**g['nodes'][k], 'mesh': put(M, g['nodes'][k]['mesh'], meshes, mesh_)})
        while len(out) % 4: out.append(0)
        new.update(scene=0, scenes=[{'name': 'Scene', 'nodes': list(range(len(nodes)))}], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, materials=mats, buffers=[{'byteLength': len(out)}])
        j = tidy(new).encode(); j += b' ' * (-len(j) % 4); return b'glTF' + struct.pack('<II', 2, 28 + len(j) + len(out)) + struct.pack('<I', len(j)) + b'JSON' + j + struct.pack('<I', len(out)) + b'BIN\0' + bytes(out)

def alike(a, b, i):
    """Is piece i the same in both files, but for rounding?"""
    from scipy.spatial import cKDTree
    (A, na), (B, nb) = a.mesh(), b.mesh(); (V, F, m), (W, G, n) = A[i], B[i]
    if len(F) != len(G) or np.abs(V.min(0) - W.min(0)).max() > TOL or np.abs(V.max(0) - W.max(0)).max() > TOL: return False
    count = lambda m, names: sorted((names[k] if k < len(names) else '', int(c)) for k, c in zip(*np.unique(m, return_counts=True)))
    return count(m, na) == count(n, nb) and cKDTree(V).query(W)[0].max() < TOL and cKDTree(W).query(V)[0].max() < TOL

def files(s, year):
    """The year files of a system in the order in which they count, for the turbo car its own file last."""
    l = [f'{D}/info/{f}' for f in sorted(os.listdir(f'{D}/info')) if f.startswith(s + '.') and f != s + '.json'] + ([f'{D}/info/turbo/{s}.json'] if turbo(year) else []); return [f for f in l if os.path.exists(f)]

def info(s, year):
    """The records of a system for a model year and what that year does not have (the same rule as in check.py)."""
    r = dict(json.load(open(f'{D}/info/{s}.json'))['parts']); gone = set()
    for f in files(s, year):
            d = json.load(open(f)); a, b = d['years']
            if a <= num(year) <= b: gone |= set(d.get('drop', [])); [r.pop(k, 0) for k in d.get('drop', [])]; r.update(d.get('parts', {})); gone -= d.get('parts', {}).keys()
    return r, gone

def own(s, year):
    """The ids that this year's files, not the base file, say something about."""
    L = [json.load(open(f)) for f in files(s, year)]; return {i for d in L if d['years'][0] <= num(year) <= d['years'][1] for i in [*d.get('parts', {}), *d.get('drop', [])]}

KEYS = (('for', 'fr'), ('off', 'o'), ('step', 't'), ('anim', 'a'), ('ride', 'r'), ('wire', 'w'), ('needle', 'nd'), ('lift', 'lf'), ('belt', 'bt'))           # as in pack.py
def record(i, k, b, q):
    p = {'i': i, 's': k, 'n': q.get('name') or i.split('_', 1)[-1].replace('_', ' ').capitalize(), 'g': q.get('group') or 'Other', 'b': r3(b)}
    for x, y in KEYS:
        if q.get(x): p[y] = q[x]
    return p, {x: q[x] for x in ('what', 'how', 'fails', 'specs', 'with', 'sure') if q.get(x)}
def same(p, q): return {k: v for k, v in p.items() if k not in ('b', 'op')} == {k: v for k, v in q.items() if k not in ('b', 'op')} and max(abs(x - y) for x, y in zip(p['b'], q['b'])) < .0021

def merge(systems, parts, layer):
    """A layer over a car: the same sum as in viewer/car_year.js. Changed pieces keep their place in the list, new ones follow at the end."""
    drop = set(layer['drop']); new = {p['i']: p for p in layer['parts']}; out = [new.pop(p['i'], p) for p in parts if p['i'] not in drop]; return out + list(new.values())

def pack(y, ROOT, TO, skip, ways_on, see=False):
    """One year -> the report's numbers."""
    base = json.load(open(TO + '/parts.json')); SYS = [s['k'] for s in base['systems']]; chain = [y]
    while OVER[chain[-1]]: chain.append(OVER[chain[-1]])
    under = chain[:0:-1]; parts = base['parts']; src = {p['i']: 'base' for p in parts}; text, L = {s: json.load(open(f'{TO}/text_{s}.json')) for s in SYS}, []
    for q in under:                                                           # the years this one is laid over
        f = f'{TO}/y{q}/index.json'
        if not os.path.exists(f): sys.exit(f'{y} is laid over {q}: pack {q} first')
        d = json.load(open(f)); L.append(d); parts = merge(SYS, parts, d); src.update({i: q for s in d['sys'].values() for i in s.get('ids', [])})
        for s in d['sys']:
            if 'th' in d['sys'][s]: text[s] = {**text[s], **json.load(open(f'{TO}/y{q}/text_{s}.json'))}
    old = {p['i']: dict(p) for p in parts}; files = {}
    def packed(q, s):
        k = (q, s)
        if k not in files: files[k] = Glb(open(f'{TO}/{s}.glb.gz' if q == 'base' else f'{TO}/y{q}/{s}.glb.gz', 'rb').read())
        return files[k]
    to = f'{TO}/y{y}'; shutil.rmtree(to + '.new', ignore_errors=True); os.makedirs(to + '.new'); new = {'year': y, 'over': under[::-1], 'base': base['v'], 'drop': [], 'parts': [], 'sys': {}, 'engine': dict(engine(y))}; tell, bytes_, whole, warn = [], 0, {}, []
    for k, s in enumerate(SYS):
        f = f'{ROOT}/out_{y}/{s}'; f = f if s not in skip and os.path.exists(f + '.glb') and os.path.exists(f + '.json') else None; recs, gone = info(s, y); here = [p['i'] for p in old.values() if p['s'] == k]; S = {}
        keep = own(s, under[-1]) - own(s, y) if under and not f else set()          # not built for this year, and its texts end with the year below: they still hold
        if f: G = Glb(light.ready(open(f + '.glb', 'rb').read(), s, f'{ROOT}/.light')[0][0]); box = {i: b['min'] + b['max'] for i, b in json.load(open(f + '.json')).items()}
        else: G = None; box = {i: old[i]['b'] for i in here}
        if s == 'auto' and (turbo(y) or os.path.exists(f'{ROOT}/out_{y}/auto.none')): box = {}          # the Mazdaspeed came with the six-speed gearbox only; auto.none: the automatic of this year is not built yet, and that of the car below is another one
        have = [i for i in box if i not in gone and (G is None or i in G.at)]; have = [i for i in have if not (i.startswith('el_our_') and y != 1997 and (G is None and src.get(i) == 'base' or G is not None and i in packed('base', s).at and packed('base', s).mark(i) == G.mark(i)))]           # our board is another one in other years, only 1997 has that of the base
        lost = [i for i in here if i not in set(have)]; changed, fresh, T, bare = [], [], {}, []
        for i in have:
            if i in keep and i in old: continue
            if G is not None:
                if i not in old: fresh.append(i)
                else:
                    P = packed(src[i], s)
                    if P.mark(i) != G.mark(i) and not alike(P, G, i): changed.append(i)
            q = recs.get(i)
            if q is None: bare.append(i); q = {}
            b = old[i]['b'] if i in old and i not in changed else box[i]; p, t = record(i, k, b, q)
            if i not in old or not same(p, old[i]): new['parts'].append(p)
            if i not in old or text[s].get(i, {}) != t: T[i] = t
        new['drop'] += lost; miss = [i for i in recs if i not in box]; ids = changed + fresh
        if miss: warn.append(f'{s}: texts without a piece: {" ".join(miss[:6])}{" ..." if len(miss) > 6 else ""} ({len(miss)})')
        if bare: warn.append(f'{s}: pieces without a text: {" ".join(bare[:6])}{" ..." if len(bare) > 6 else ""} ({len(bare)})')
        if ids and (len(ids) == len(have) or G.size(ids) > SOLO * G.size(have)): ids = have; S['solo'] = 1
        if ids:
            raw = G.only(ids); raw = [raw, light.light(raw, s)]; z = [gzip.compress(x, 9, mtime=0) for x in raw]; [open(f'{to}.new/{s}{x}.glb.gz', 'wb').write(b) for x, b in zip(('', '.light'), z)]; S.update(light.index(raw, z), h=sha(z[0]), ids=ids); bytes_ += len(z[0]) + len(z[1])
        if T: tj = tidy(T).encode(); open(f'{to}.new/text_{s}.json', 'wb').write(tj); S['th'] = sha(tj); bytes_ += len(tj)
        if S: new['sys'][s] = S
        whole[s] = (f + '.glb' if f else None, len(have)); tell.append((s, len(have) - len(changed) - len(fresh), len(changed), len(fresh), len(lost), len(T), S.get('bytes', 0), bool(S.get('solo')), f))
    now = merge(SYS, parts, new); at = {p['i']: p for p in now}; cy = [(at[f'bk_piston_{c}']['b'][1] + at[f'bk_piston_{c}']['b'][4]) / 2 for c in range(1, 5) if f'bk_piston_{c}' in at]; new['engine']['cyl'] = r3(cy)
    # how it comes apart: worked out for the whole car of that year
    work = f'{ROOT}/pack_{y}'; os.makedirs(work, exist_ok=True); full = [dict(s, h=new['sys'].get(s['k'], {}).get('h') or next((d['sys'][s['k']]['h'] for d in L[::-1] if d['sys'].get(s['k'], {}).get('h')), s['h'])) for s in base['systems']]
    for s in SYS:
        t = f'{work}/{s}.glb'; os.path.lexists(t) and os.remove(t); g = whole[s][0]
        if g: os.symlink(g, t); continue
        q = L[-1]['year'] if L else 0; g = f'{ROOT}/pack_{q}/{s}.glb'
        if L and os.path.exists(g): os.symlink(os.path.realpath(g), t)
        else: open(t, 'wb').write(open(f'{ROOT}/out/{s}.glb', 'rb').read() if os.path.exists(f'{ROOT}/out/{s}.glb') else packed('base', s).raw)
    if ways_on and (new['drop'] or new['parts'] or any('ids' in s for s in new['sys'].values())):
        import ways_year
        if os.path.exists(f'{to}/apart.json'): shutil.copy(f'{to}/apart.json', to + '.new/apart.json')
        new['apart'] = ways_year.build(now, full, work, to + '.new', work + '/.apart', [f'{ROOT}/out/.apart', *sorted(glob.glob(f'{ROOT}/pack_*/.apart'))], ROOT + '/pairs'); bytes_ += os.path.getsize(to + '.new/apart.json')
        import ways_auto; ways_auto.build(now, full, work, to + '.new', work + '/.apart_auto', [work + '/.apart', f'{ROOT}/out/.apart_auto', *sorted(glob.glob(f'{ROOT}/pack_*/.apart_auto'))], ROOT + '/pairs'); bytes_ += os.path.getsize(to + '.new/apart_auto.json') if os.path.exists(to + '.new/apart_auto.json') else 0
        for p in now:                                                         # `op` (not closed) belongs to the record: write it where it changed
            if p.get('op') != old.get(p['i'], {}).get('op') and not any(p['i'] == q['i'] for q in new['parts']): new['parts'].append(p)
    if see:
        import inside; keep = f'{ROOT}/.light'
        if turbo(y):          # its six-speed and differential are standard: the pieces they stand in for are not on the car, so they hide nothing (kept apart, since the files alone do not tell)
            gone = {i for p in now if re.match(r'op_(six|ms|torsen2)_', p['i']) for i in ([p['fr']] if isinstance(p.get('fr'), str) else p.get('fr') or [])}; keep += '/turbo'; inside.OPTION = re.compile(inside.OPTION.pattern + '|^(' + '|'.join(map(re.escape, sorted(gone))) + ')$')
        new['inside'] = inside.build({s: f'{work}/{s}.glb' for s in SYS}, keep, lambda b, s: light.ready(b, s, f'{ROOT}/.light')[0][1])
    import explain
    want = {s: [i for i in l if i.split('#')[0] in at] for s, l in explain.WANT.items()}; moved = {i for s in new['sys'].values() for i in s.get('ids', [])}; lines = explain.lines(work, {s: [i for i in l if i.split('#')[0] in moved] for s, l in want.items()}, lambda *a: None)
    if lines: b = tidy(lines).encode(); open(to + '.new/explain.json', 'wb').write(b); new['explain'] = sha(b); bytes_ += len(b)
    ch = json.load(open(D + '/changes.json')); new['sum'] = ch['years'].get(str(y), ''); y in LABEL and new.update(label=LABEL[y]); fits = lambda c: c['years'][0] <= num(y) <= c['years'][1] and c.get('turbo', turbo(y)) == turbo(y)          # "turbo": true only the Mazdaspeed, false not the Mazdaspeed, nothing: both
    new['changes'] = [{**{k: v for k, v in c.items() if k != 'id'}, 'parts': [i for i in c['parts'] if i in at]} for c in ch['list'] if fits(c)]
    new['paints'] = [[p['n'] + (f" ({p['only']})" if 'only' in p else ''), p['hex'], p['metal'], p['flake']] for p in json.load(open(D + '/paints.json')) if (num(y) in p['years'] or turbo(y) and 2005 in p['years']) and p.get('turbo', turbo(y)) == turbo(y)]
    b = tidy(new).encode(); open(to + '.new/index.json', 'wb').write(b); bytes_ += len(b); shutil.rmtree(to, ignore_errors=True); os.rename(to + '.new', to)
    print(f'\n{y}' + (f' over {", ".join(map(str, new["over"]))}' if L else ' over 1996-97') + f'\n  {"system":11} shared changed   new  gone texts     MB'); tot = np.zeros(6)
    for s, a, c, n, g, t, z, solo, f in tell:
        tot += (a, c, n, g, t, z)
        if c or n or g or t: print(f'  {s:11} {a:6} {c:7} {n:5} {g:5} {t:5} {z / 1e6:6.2f}' + (' whole' if solo else ''))
    print(f'  {"all":11} {tot[0]:6.0f} {tot[1]:7.0f} {tot[2]:5.0f} {tot[3]:5.0f} {tot[4]:5.0f} {bytes_ / 1e6:6.2f} with texts and index'); [print('  !', w) for w in warn]
    if bytes_ > 27e6: print('  TOO BIG: over 27 MB'); sys.exit(1)
    return {'h': sha(b), 'bytes': bytes_, 'parts': len(now), 'over': new['over'], **({'label': LABEL[y]} if y in LABEL else {})}

if __name__ == '__main__':
    a = sys.argv[1:]; take = lambda k, d: (a.pop(a.index(k) + 1), a.remove(k))[0] if k in a else d; TO = os.path.abspath(take('--to', D + '/../viewer/car')); skip = set(take('--same', '').split(',')); ways_on = '--no-ways' not in a; see = '--see' in a; a = [int(x) if x.isdigit() else x for x in a if x.isdigit() or x in LABEL]
    ROOT = os.path.abspath(os.environ['CAR_YEARS']); f = TO + '/years.json'; Y = json.load(open(f)) if os.path.exists(f) else {'base': BASE, 'years': {}}; there = [int(x) if x.isdigit() else x for x in sorted(os.path.basename(x)[4:] for x in glob.glob(ROOT + '/out_[12][0-9][0-9][0-9]') + [f'{ROOT}/out_{k}' for k in LABEL if os.path.isdir(f'{ROOT}/out_{k}')])]
    before = {x: open(x, 'rb').read() for x in glob.glob(TO + '/*.*') if os.path.isfile(x) and not x.endswith('years.json')}
    for s in json.load(open(TO + '/parts.json'))['systems']:
        if sha(gzip.decompress(open(f"{TO}/{s['k']}.glb.gz", 'rb').read())) != s['h']: sys.exit(f"{s['k']}: the packed 1996-97 car does not fit its index; run pack.py to the end first")
    for y in a or [y for y in US if y not in BASE and y in there]: Y['years'][str(y)] = pack(y, ROOT, TO, skip, ways_on, see)
    Y['base'] = [b for b in BASE if str(b) not in Y['years']]          # 1997 packed as a year of its own: the base is then only 1996
    Y['years'] = dict(sorted(Y['years'].items())); open(f, 'w').write(tidy(Y))
    if any(open(x, 'rb').read() != b for x, b in before.items()): sys.exit('A file of the 1996-97 car has changed; that must not happen')
    print(f'\nyears.json: {" ".join(Y["years"])}; the 1996-97 car is untouched')
