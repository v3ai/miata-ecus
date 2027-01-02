"""The wiring of 1997 as a thin layer: the pieces of 1996 as they are, and from a full build of 1997 only the wires that differ.
   python3 car3d/systems/electric_1997.py OUT_1996 OUT_1997_FULL OUT_1997
A full build packs every bundle anew when one wire comes or goes, so most wires would move by a wire's width. Here they stay; wires with other colours keep their place too."""
import json, struct, sys, os, shutil
A, B, O = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); Q = json.load(open(os.path.join(HERE, '../info/electric.1997.json'))) if len(sys.argv) < 5 else json.load(open(sys.argv[4])); BASE = json.load(open(os.path.join(HERE, '../info/electric.json') if len(sys.argv) < 6 else sys.argv[5]))['parts']
def rd(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
a, ab = rd(A + '/electric.glb'); b, bb = rd(B + '/electric.glb'); ja, jb = (json.load(open(d + '/electric.json')) for d in (A, B))
na, nb = ({n['name']: n for n in g['nodes']} for g in (a, b)); MA = {m['name']: i for i, m in enumerate(a['materials'])}
wires = [k for k in Q['parts'] if k.startswith('el_w_')]; new = [k for k in wires if k not in BASE]; col = [k for k in wires if k in BASE and BASE[k].get('color') != Q['parts'][k].get('color')]
shape = [k for k in wires if k in BASE and k not in col and BASE[k]['how'] != Q['parts'][k]['how']]          # a wire that now ends elsewhere
def mat(i):
    m = b['materials'][i]
    if m['name'] not in MA: assert 'Texture' not in json.dumps(m); MA[m['name']] = len(a['materials']); a['materials'].append(m)
    return MA[m['name']]
out = bytearray(ab); gone = set(Q['drop'])
for k in col:
    ma, mb = a['meshes'][na[k]['mesh']], b['meshes'][nb[k]['mesh']]; assert len(ma['primitives']) == len(mb['primitives']), k
    for p, q in zip(ma['primitives'], mb['primitives']): p['material'] = mat(q['material'])
def view(i):
    v = dict(b['bufferViews'][i]); d = bb[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    while len(out) % 4: out.append(0)
    v.update(byteOffset=len(out), buffer=0); out.extend(d); a['bufferViews'].append(v); return len(a['bufferViews']) - 1
def acc(i):
    c = dict(b['accessors'][i])
    if 'bufferView' in c: c['bufferView'] = view(c['bufferView'])
    a['accessors'].append(c); return len(a['accessors']) - 1
for k in new + shape:
    n = dict(nb[k]); m = json.loads(json.dumps(b['meshes'][n['mesh']]))
    for p in m['primitives']:
        p['attributes'] = {x: acc(i) for x, i in p['attributes'].items()}
        if 'indices' in p: p['indices'] = acc(p['indices'])
        if 'material' in p: p['material'] = mat(p['material'])
        d = p.get('extensions', {}).get('KHR_draco_mesh_compression')
        if d: d['bufferView'] = view(d['bufferView'])
    a['meshes'].append(m); n['mesh'] = len(a['meshes']) - 1
    if k in na: na[k].update(n)
    else: a['nodes'].append(n); a['scenes'][a.get('scene', 0)]['nodes'].append(len(a['nodes']) - 1)
    ja[k] = jb[k]
dead = {i for i, n in enumerate(a['nodes']) if n['name'] in gone}; assert len(dead) == len(gone) and not any(n.get('children') for n in a['nodes']); keep = [i for i in range(len(a['nodes'])) if i not in dead]; to = {o: i for i, o in enumerate(keep)}
a['nodes'] = [a['nodes'][i] for i in keep]; [s.update(nodes=[to[i] for i in s['nodes'] if i in to]) for s in a['scenes']]; [ja.pop(k) for k in gone]
while len(out) % 4: out.append(0)
a['buffers'][0]['byteLength'] = len(out); j = json.dumps(a, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); os.makedirs(O, exist_ok=True)
open(O + '/electric.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(out)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out)); shutil.copy(A + '/.electric_paths.json', O + '/.electric_paths.json'); json.dump(ja, open(O + '/electric.json', 'w'))
print('1997:', len(ja), 'pieces; new', new, 'other colour', col, 'other run', shape, 'gone', sorted(gone))
