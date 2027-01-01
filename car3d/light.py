"""The meshes as the page gets them. slim(): a built system (.glb) without what the page does not use (texture coordinates), packed tighter; nothing moves. light(): the same pieces with far fewer
   triangles, for when they are small on screen, for shadows and for telephones; every node says how far its surface may be off (extras.e, metres).
   Needs numpy, scipy, DracoPy and meshoptimizer (pip install meshoptimizer)."""
import ctypes as ct, json, struct
import numpy as np
import DracoPy
from scipy.spatial import cKDTree

OFF, SHINE = .0015, .02                                  # the light surface may be this far off (m); how much a wrong direction of the surface counts (m)
MIRROR = ('paint', 'glass', 'mirror'), .0005, .5          # pieces with these materials show every dent in what they mirror
LENS = 'lens', .0012, .05
CLOTH = ('soft_top',), .0008, .2                         # wide smooth cloth: a coarse mesh shows as streaks

def _open(b):
    n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def _prim(g, B, p):
    """points, normals, triangles of one packed mesh, equal points only once"""
    v = g['bufferViews'][p['extensions']['KHR_draco_mesh_compression']['bufferView']]; raw = B[v.get('byteOffset', 0):][:v['byteLength']]; d = DracoPy.decode(raw)
    P, N, F = (np.asarray(x, t).reshape(-1, 3) for x, t in ((d.points, np.float32), (d.normals, np.float32), (d.faces, np.int64))); return _once(P, N, F)
def _once(P, N, F):
    F = F[np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) > 1e-13]; U, k = np.unique(np.concatenate([P, N], 1), axis=0, return_inverse=True); F = k.ravel()[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    k = np.unique(F); r = np.zeros(len(U), np.int64); r[k] = np.arange(len(k)); return U[k, :3], U[k, 3:], r[F]
_n = None
def _names():
    """the numbers DracoPy gives to points and directions"""
    global _n
    if not _n: T = np.eye(3, dtype=np.float32); d = DracoPy.decode(DracoPy.encode(T, np.array([[0, 1, 2]], np.uint32), normals=T.astype(np.float64))); _n = {('POSITION', 'NORMAL')[a['attribute_type']]: a['unique_id'] for a in d.attributes}
    return _n
def _write(g, prims, bits, level):
    """The file again with these meshes: prims[mesh][n] = (points, normals, triangles) or None (left out)."""
    out, acc, views, blob = {k: v for k, v in g.items() if k not in ('accessors', 'bufferViews', 'buffers', 'meshes')}, [], [], bytearray(); out['meshes'] = []
    for m, l in zip(g['meshes'], prims):
        q = []
        for p, x in zip(m['primitives'], l):
            if x is None or not len(x[2]): continue
            P, N, F = x
            try: raw = DracoPy.encode(P, F.astype(np.uint32), quantization_bits=bits[0], compression_level=level, normals=N.astype(np.float64), normal_quantization_bits=bits[1])
            except DracoPy.EncodingFailedException: continue          # slivers only: nothing is left of it on the grid
            while len(blob) % 4: blob.append(0)
            views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(raw)}); blob += raw; k = len(acc); f = lambda v: [float(t) for t in v]
            acc += [{'componentType': 5126, 'count': len(P), 'type': 'VEC3', 'min': f(P.min(0)), 'max': f(P.max(0))}, {'componentType': 5126, 'count': len(P), 'type': 'VEC3'}, {'componentType': 5125 if len(P) > 65535 else 5123, 'count': int(F.size), 'type': 'SCALAR'}]
            q.append({'attributes': {'POSITION': k, 'NORMAL': k + 1}, 'indices': k + 2, **({'material': p['material']} if 'material' in p else {}), 'extensions': {'KHR_draco_mesh_compression': {'bufferView': len(views) - 1, 'attributes': _names()}}})
        out['meshes'].append({'name': m.get('name', ''), 'primitives': q} if q else None)
    # meshes that are empty now: their nodes stay (children, names) without a mesh
    keep = [k for k, m in enumerate(out['meshes']) if m]; new = {k: n for n, k in enumerate(keep)}; out['meshes'] = [out['meshes'][k] for k in keep]
    out['nodes'] = [{k: (new[v] if k == 'mesh' else v) for k, v in nd.items() if k != 'mesh' or v in new} for nd in g['nodes']]
    out.update(accessors=acc, bufferViews=views, buffers=[{'byteLength': len(blob)}]); j = json.dumps(out, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
    while len(blob) % 4: blob.append(0)
    return struct.pack('<III', 0x46546c67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(blob), 0x4e4942) + bytes(blob)

def bits(system): return (15 if system in ('body', 'glass', 'lights') else 13, 14 if system == 'body' else 10 if system in ('glass', 'lights') else 8)          # as in lib.py
def slim(b, system):
    g, B = _open(b); return _write(g, [[_prim(g, B, p) for p in m['primitives']] for m in g['meshes']], bits(system), 10)

_f = None
def _simplify(V, N, F, off, w):
    global _f
    if _f is None:
        from meshoptimizer._loader import lib
        _f = lib.meshopt_simplifyWithAttributes; f, u = ct.POINTER(ct.c_float), ct.POINTER(ct.c_uint); _f.restype = ct.c_size_t; _f.argtypes = [u, u, ct.c_size_t, f, ct.c_size_t, ct.c_size_t, f, ct.c_size_t, f, ct.c_size_t, ct.c_void_p, ct.c_size_t, ct.c_float, ct.c_uint, f]
    V, N = (np.ascontiguousarray(x, np.float32) for x in (V, N)); F = np.ascontiguousarray(F, np.uint32); O = np.empty(F.size, np.uint32); e = ct.c_float(); p = lambda a: a.ctypes.data_as(ct.POINTER(ct.c_uint if a.dtype == np.uint32 else ct.c_float))
    size = float((V.max(0) - V.min(0)).max()) + 1e-9; n = _f(p(O), p(F), F.size, p(V), len(V), 12, p(N), 12, p(np.full(3, w / size, np.float32)), 3, None, 0, off, 4 | 8, ct.byref(e)); return O[:n].reshape(-1, 3).astype(np.int64), e.value

def thin(l, names, off=None):
    """One piece, its meshes by material -> the same with fewer triangles, and how far off it is."""
    o = np.cumsum([0] + [len(x[0]) for x in l]); V, N, F = np.concatenate([x[0] for x in l]), np.concatenate([x[1] for x in l]), np.concatenate([x[2] + k for x, k in zip(l, o)])
    w = SHINE; o_ = OFF
    if any(n in MIRROR[0] for n in names): _, o_, w = MIRROR
    elif any(n.startswith(LENS[0]) for n in names): _, o_, w = LENS
    elif any(n in CLOTH[0] for n in names): _, o_, w = CLOTH
    W = V
    if len(l) > 1:                                      # where two materials meet the points must be the very same ones, or a gap opens
        A, inv = np.unique(V, axis=0, return_inverse=True); r = np.arange(len(A))
        for i, j in cKDTree(A).query_pairs(1.2e-4, output_type='ndarray'): r[max(i, j)] = min(r[max(i, j)], min(i, j))
        W = A[r[inv.ravel()]]
    G, e = _simplify(W, N, F, off or o_, w)
    if len(G) > .8 * len(F): return l, 0.               # not worth it
    if not len(G): G, e = F, 0.
    out = []
    for k, x in enumerate(l):
        q = G[(G[:, 0] >= o[k]) & (G[:, 0] < o[k + 1])]; x = _once(W, N, q) if len(q) else None; out.append(x if x and len(x[2]) else None)
    if not any(out): return l, 0.
    return out, max(e, 1e-5)
def light(b, system, off=None):
    g, B = _open(b); prims, E = [], []
    for m in g['meshes']: l, e = thin([_prim(g, B, p) for p in m['primitives']], [g['materials'][p['material']]['name'] if 'material' in p else '' for p in m['primitives']], off); prims.append(l); E.append(e)
    for nd in g['nodes']:
        if 'mesh' in nd:
            l = [(g['accessors'][p['indices']]['count'], g['materials'][p['material']]['name']) for p in g['meshes'][nd['mesh']]['primitives'] if 'material' in p]
            if len(l) > 1: nd['extras'] = {**nd.get('extras', {}), 'm': max(l, key=lambda x: x[0])[1]}          # what it is mostly made of: the colour of its cut face
            nd['extras'] = {**nd.get('extras', {}), 'e': round(E[nd['mesh']] * max(map(abs, nd.get('scale', (1,)))), 5)}
    pb, nb = bits(system); return _write(g, prims, (min(pb, 13), min(nb, 10)), 10)
def triangles(b): g, _ = _open(b); n = [sum(g['accessors'][p['indices']]['count'] // 3 for p in m['primitives']) for m in g['meshes']]; return sum(n[d['mesh']] for d in g['nodes'] if 'mesh' in d)

def ready(b, system, keep):
    """slim and light of a built system, both also as they are written (gzip); keep: folder that remembers them, None: do not"""
    import gzip, hashlib, os
    k = hashlib.sha1(open(__file__, 'rb').read() + system.encode() + b).hexdigest()[:16]; f = keep and [f'{keep}/{system}.{k}.{x}.gz' for x in ('full', 'light')]
    if keep and all(map(os.path.exists, f)): z = [open(x, 'rb').read() for x in f]
    else:
        a = slim(b, system); z = [gzip.compress(x, 9, mtime=0) for x in (a, light(a, system))]
        if keep:
            os.makedirs(keep, exist_ok=True)
            for x, y in zip(f, z): open(x + '.new', 'wb').write(y); os.replace(x + '.new', x)
    return [gzip.decompress(x) for x in z], z
def index(raw, z):
    """What parts.json says about a system's two files: hashes, bytes, room for the light one (points, indices)."""
    import hashlib
    h = lambda b: hashlib.sha1(b).hexdigest()[:10]; g, _ = _open(raw[1]); n = [[sum(g['accessors'][k]['count'] for k in l) for l in ([p['attributes']['POSITION'] for p in m['primitives']], [p['indices'] for p in m['primitives']])] for m in g['meshes']]; u = [n[d['mesh']] for d in g['nodes'] if 'mesh' in d]
    return {'h': h(raw[0]), 'bytes': len(z[0]), 'lh': h(raw[1]), 'lb': len(z[1]), 'lr': [sum(x[0] for x in u), sum(x[1] for x in u)]}
