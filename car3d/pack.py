#!/usr/bin/env python3
"""Puts the built systems where the page finds them: viewer/car/<system>.glb.gz (packed: a fifth smaller), the index viewer/car/parts.json and the texts viewer/car/text_<system>.json.
   With it viewer/car/apart.json: how everything comes apart (ways.py; after a change this takes some minutes, what has not changed is remembered in CAR_OUT/.apart). Needs numpy, scipy, numba, DracoPy.
   CAR_OUT=... python3 car3d/pack.py [--to FOLDER] [system ...]      without names: every system that is built"""
import glob, gzip, hashlib, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); O = os.environ['CAR_OUT']; a = sys.argv[1:]; TO = os.path.join(D, '../viewer/car'); I = os.environ.get('CAR_INFO', D + '/info')
if '--to' in a: k = a.index('--to'); TO = a[k + 1]; del a[k:k + 2]
ORDER = ['body', 'glass', 'lights', 'brakes', 'cabin', 'trim', 'shell', 'suspension', 'block', 'head', 'intake', 'exhaust', 'cooling', 'gearbox', 'driveline', 'electric']     # loaded in this order: outside first
NAME = dict(body='Body panels', glass='Glass, top and seals', lights='Lights, wipers, horn', brakes='Brakes, wheels, pedals', cabin='Dashboard and controls', trim='Seats and trim', shell='Body shell', suspension='Suspension and steering',
            block='Engine block', head='Cylinder head', intake='Intake, fuel injection, spark', exhaust='Exhaust and fuel tank', cooling='Cooling, belts, heater, A/C', gearbox='Clutch and gearbox', driveline='Drive shafts and differential', options='Options', electric='Electrics and wiring')
os.makedirs(TO, exist_ok=True); got = sorted({os.path.basename(f)[:-4] for f in glob.glob(O + '/[a-z]*.glb') if os.path.exists(f[:-4] + '.json')}, key=lambda s: (ORDER.index(s) if s in ORDER else 99, s)); got = [s for s in got if not a or s in a]
r = lambda v, n=3: [round(x, n) for x in v]; systems, parts, seen, bare, total = [], [], {}, 0, 0; tidy = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')); sha = lambda b: hashlib.sha1(b).hexdigest()[:10]
for k, s in enumerate(got):
    g, box, doc = open(f'{O}/{s}.glb', 'rb').read(), json.load(open(f'{O}/{s}.json')), {}
    try: doc = json.load(open(f'{I}/{s}.json'))
    except FileNotFoundError: pass
    except ValueError as e: print(f'  {s}: texts cannot be read ({e})')
    info, text = doc.get('parts', {}), {}
    for i, b in box.items():
        if i in seen: print(f'  {i} is in {seen[i]} and in {s}'); continue
        seen[i] = s; q = info.get(i, {}); bare += not q; p = {'i': i, 's': k, 'n': q.get('name') or i.split('_', 1)[-1].replace('_', ' ').capitalize(), 'g': q.get('group') or 'Other', 'b': r(b['min'] + b['max'])}
        for x, y in (('off', 'o'), ('step', 't'), ('anim', 'a'), ('ride', 'r'), ('wire', 'w'), ('needle', 'nd'), ('lift', 'lf'), ('belt', 'bt'), ('for', 'fr')):
            if q.get(x): p[y] = q[x]
        parts.append(p); t = {x: q[x] for x in ('what', 'how', 'fails', 'specs', 'with', 'sure') if q.get(x)}
        if t: text[i] = t
    tj = tidy(text).encode(); z = gzip.compress(g, 9, mtime=0); open(f'{TO}/{s}.glb.gz', 'wb').write(z); open(f'{TO}/text_{s}.json', 'wb').write(tj)
    systems.append({'k': s, 'n': NAME.get(s, s.capitalize()), 'h': sha(g), 'th': sha(tj), 'bytes': len(z), 'tris': sum(b['tris'] for b in box.values())}); total += len(z) + len(tj)
    print(f'{s:11} {len(box):5} parts {systems[-1]["tris"]:9,} triangles {len(z) / 1e6:6.2f} MB')
way = ''
if not a: import ways; way = ways.build(parts, systems, O, TO, O + '/.apart'); total += os.path.getsize(TO + '/apart.json')
body = tidy({'systems': systems, 'parts': parts, 'apart': way}); out = ('{"v":"%s",' % sha(body.encode()) + body[1:]).encode(); open(f'{TO}/parts.json', 'wb').write(out); total += len(out)
if not a:
    for f in glob.glob(TO + '/*.glb*') + glob.glob(TO + '/text_*.json'):
        if os.path.basename(f).replace('text_', '').split('.')[0] not in got or f.endswith('.glb'): os.remove(f); print('  removed', os.path.basename(f))
tex = sum(os.path.getsize(f) for f in glob.glob(TO + '/tex/*')); total += tex
print(f'{len(systems)} systems, {len(parts)} parts, {sum(s["tris"] for s in systems):,} triangles; index {len(out) / 1e6:.2f} MB, textures {tex / 1e6:.2f} MB, everything {total / 1e6:.1f} MB' + (f'; {bare} parts have no text yet' if bare else ''))
if total > 42e6: print("TOO BIG: over 42 MB"); sys.exit(1)
