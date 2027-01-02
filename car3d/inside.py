"""Which pieces nobody can see while the car is closed: seen from outside, from any side, through the windows and the gaps too. The page leaves them out then.
   The car is drawn from many directions without perspective, 2.5 mm a point; a piece that never shows a single point is inside. Glass and lenses hide nothing. Needs numpy and numba."""
import re
import numpy as np
from numba import get_num_threads, njit, prange
CLEAR = ('glass', 'lens', 'fluid', 'natural')
OPTION = re.compile(r'^(li_fog_|el_fog_|el_(loom|branch|p|r)_fog|el_ground_F$|el_w_fog_|el_w_\w+_fog(sw)?$|bd_fog_ring_|bd_bumper_cover_f_fog$|ca_switch_fog$)')                          # hidden until asked for, so they hide nothing
STEP, VIEWS = .0025, 800

# One picture. The biggest pieces are drawn first; a piece whose whole box lies behind what is there already is left out (that is exact: it could not show a point), and of a triangle only the points inside it are looked at.
@njit(cache=True,error_model='numpy')
def _draw(T, at, own, clear, B, R, eye, persp, lo, w, h, step, seen, Z, I):
    """at: where each piece begins in T; own: its number; B: its box. persp: seen from eye, 90 degrees; else without perspective"""
    Z[:h, :w] = -1e9; I[:h, :w] = -1; X = np.empty(3); Y = np.empty(3); D = np.empty(3); f = w/2          # D grows towards the eye in both cases
    for turn in range(2):
        for p in range(len(own)):
            x0 = y0 = 1e9; x1 = y1 = -1e9; near = -1e9; cut = False
            for c in range(8):
                a0 = B[p, c&1, 0]-eye[0]; a1 = B[p, c>>1&1, 1]-eye[1]; a2 = B[p, c>>2&1, 2]-eye[2]; x = R[0, 0]*a0+R[0, 1]*a1+R[0, 2]*a2; y = R[1, 0]*a0+R[1, 1]*a1+R[1, 2]*a2; z = R[2, 0]*a0+R[2, 1]*a1+R[2, 2]*a2
                if persp:
                    if z < .01: cut = True
                    else: x = f+f*x/z; y = f+f*y/z; near = max(near, 1/z)
                else: x = (x-lo[0])/step; y = (y-lo[1])/step; near = max(near, -z)
                x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
            if not cut:
                xa = max(0, int(np.ceil(x0-.51))); xb = min(w-1, int(np.floor(x1-.49))); ya = max(0, int(np.ceil(y0-.51))); yb = min(h-1, int(np.floor(y1-.49)))
                if xb < xa or yb < ya: continue
                hid = True; near += 1e-9+abs(near)*1e-7
                for y in range(ya, yb+1):
                    for x in range(xa, xb+1):
                        if Z[y, x] < near: hid = False; break
                    if not hid: break
                if hid: continue
            for t in range(at[p], at[p+1]):
                if clear[t]!=turn: continue
                ok = True
                for k in range(3):
                    a0 = T[t, k, 0]-eye[0]; a1 = T[t, k, 1]-eye[1]; a2 = T[t, k, 2]-eye[2]; x = R[0, 0]*a0+R[0, 1]*a1+R[0, 2]*a2; y = R[1, 0]*a0+R[1, 1]*a1+R[1, 2]*a2; z = R[2, 0]*a0+R[2, 1]*a1+R[2, 2]*a2
                    if persp:
                        if z < .01: ok = False; break
                        D[k] = 1/z; X[k] = f+f*x/z; Y[k] = f+f*y/z
                    else: X[k] = (x-lo[0])/step; Y[k] = (y-lo[1])/step; D[k] = -z
                if not ok: continue
                xa = max(0, int(np.ceil(min(X[0], X[1], X[2])-.5))); xb = min(w-1, int(np.floor(max(X[0], X[1], X[2])-.5)))
                if xb < xa: continue
                ya = max(0, int(np.ceil(min(Y[0], Y[1], Y[2])-.5))); yb = min(h-1, int(np.floor(max(Y[0], Y[1], Y[2])-.5)))
                if yb < ya: continue
                a = (X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0])
                if abs(a) < 1e-9: continue
                p1x = (Y[2]-Y[0])/a; p1y = -(X[2]-X[0])/a; p2x = -(Y[1]-Y[0])/a; p2y = (X[1]-X[0])/a; zx = p1x*(D[1]-D[0])+p2x*(D[2]-D[0]); q = own[p]
                for y in range(ya, yb+1):
                    v = y+.5-Y[0]; c1 = p1y*v; c2 = p2y*v; l = xa+.5-X[0]; r = xb+.5-X[0]          # where in this row: b1 = c1 + p1x u >= 0, b2 = c2 + p2x u >= 0, b1 + b2 <= 1
                    if p1x > 0: l = max(l, -c1/p1x)
                    elif p1x < 0: r = min(r, -c1/p1x)
                    elif c1 < 0: continue
                    if p2x > 0: l = max(l, -c2/p2x)
                    elif p2x < 0: r = min(r, -c2/p2x)
                    elif c2 < 0: continue
                    g = p1x+p2x; e = 1-c1-c2
                    if g > 0: r = min(r, e/g)
                    elif g < 0: l = max(l, e/g)
                    elif e < 0: continue
                    if r < l: continue
                    i0 = max(xa, int(np.ceil(l+X[0]-.5))); i1 = min(xb, int(np.floor(r+X[0]-.5))); z0 = D[0]+c1*(D[1]-D[0])+c2*(D[2]-D[0])
                    for x in range(i0, i1+1):
                        z = z0+zx*(x+.5-X[0])
                        if turn: seen[q] += z > Z[y, x]
                        elif z > Z[y, x]: Z[y, x] = z; I[y, x] = q
        if not turn:
            for y in range(h):
                for x in range(w):
                    if I[y, x] >= 0: seen[I[y, x]] += 1
@njit(parallel=True,cache=True)
def _many(T, at, own, clear, B, n, Rs, E, persp, los, ws, hs, step, W, Hh, threads):
    S = np.zeros((len(Rs), n), np.int32)
    for g in prange(threads):          # one picture per thread, used again
        Z = np.empty((Hh, W), np.float64); I = np.empty((Hh, W), np.int32)
        for k in range(g, len(Rs), threads): _draw(T, at, own, clear, B, Rs[k], E[k], persp, los[k], ws[k], hs[k], step, S[k], Z, I)
    return S

def _ready(pieces):
    """the triangles in one row, biggest pieces first -> triangles, where each piece begins, its number, see-through or not, its box"""
    box = np.array([[V[np.unique(F)].min(0), V[np.unique(F)].max(0)] if len(F) else np.zeros((2, 3)) for V, F, _ in pieces]); d = np.sort(box[:, 1] - box[:, 0], 1); own = np.argsort(-d[:, 1] * d[:, 2], kind='stable')
    return np.concatenate([pieces[k][0][pieces[k][1]] for k in own]).astype(np.float64), np.cumsum([0] + [len(pieces[k][1]) for k in own]), own, np.concatenate([np.asarray(pieces[k][2], np.uint8) for k in own]), box[own]

def seen(pieces, views=VIEWS, step=STEP):
    """pieces: [(vertices, triangles, see-through or not per triangle)] -> how many points of each show, per direction; the directions (from the eye into the picture)"""
    T, at, own, cl, B = _ready(pieces)
    k = np.arange(views) + .5; z = 1 - 2 * k / views; a = np.pi * (1 + 5 ** .5) * k; d = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
    u = np.cross(d, np.where(np.abs(d[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]])); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, d); R = np.stack([u, v, d], 1)
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); c = np.array([[(lo, hi)[i >> q & 1][q] for q in range(3)] for i in range(8)]); p = np.einsum('nij,kj->nki', R, c); m = p.min(1)[:, :2] - step; e = np.ceil((p.max(1)[:, :2] + step - m) / step).astype(int)
    return _many(T, at, own, cl, B, len(pieces), R, np.zeros((views, 3)), False, m, e[:, 0], e[:, 1], step, int(e[:, 0].max()), int(e[:, 1].max()), get_num_threads()), d

# the other place one looks from with the car closed: the air in the cabin, from the windscreen to behind the seats and above their cushions (x, y, z from, to; metres)
CABIN, GRID, FACE, NEAR = ((-.5, 1.2, .74), (.5, 1.9, 1.04)), .2, 700, .35          # NEAR: everything this close to that air counts as visible, so that a coarse grid of eyes is enough (tried against one of .1, 900)
def cabin(pieces, eyes=None, w=FACE):
    """How many points of each piece show from places in the cabin (default: a grid that fills CABIN), summed up; and which pieces are so close that they count as visible"""
    T, at, own, cl, B = _ready(pieces); lo, hi = map(np.array, CABIN)
    if eyes is None: eyes = np.stack(np.meshgrid(*[np.linspace(a, b, int(round((b - a) / GRID)) + 1) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3)
    Rs = np.array([[[0, 1, 0], [0, 0, 1], [1, 0, 0]], [[0, -1, 0], [0, 0, 1], [-1, 0, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[1, 0, 0], [0, 0, 1], [0, -1, 0]], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[1, 0, 0], [0, -1, 0], [0, 0, -1]]], float)
    n = len(eyes) * 6; s = _many(T, at, own, cl, B, len(pieces), np.tile(Rs, (len(eyes), 1, 1)), np.repeat(np.asarray(eyes, float), 6, 0), True, np.zeros((n, 2)), np.full(n, w), np.full(n, w), 1., w, w, get_num_threads()).sum(0, dtype=np.int64)          # a square of 90 degrees, w points wide, for each of six sides
    near = np.array([(V[np.unique(F)].min(0) < hi + NEAR).all() and (V[np.unique(F)].max(0) > lo - NEAR).all() for V, F, _ in pieces]); return s, near

CELLS, WIDE = 64, 25                                                          # the directions are sorted into 64 cells; a piece counts as visible from a cell when it shows from anywhere within 25 degrees of its middle
def cells(n=CELLS): k = np.arange(n) + .5; z = 1 - 2 * k / n; a = np.pi * (1 + 5 ** .5) * k; return np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
def table(ids, S, d):
    """What the page needs: {'d': the cells' directions (into the picture), 'm': {piece: hexadecimal, bit k = shows from cell k}}; a piece that shows from everywhere is left out"""
    c = cells(); near = c @ d.T > np.cos(np.radians(WIDE)); M = (near[:, :, None] & (S > 0)[None]).any(1); out = {}
    for k, i in enumerate(ids):
        b = sum(1 << q for q in range(len(c)) if M[q, k])
        if b != (1 << len(c)) - 1: out[i] = f'{b:x}'
    return {'d': np.round(c, 4).tolist(), 'm': out}
def build(files, keep, make=None, key=None):
    """files: {system: its light .glb.gz, or a built .glb that make(bytes, system) turns into a light one} -> table(), and with it 'box' and 'cabin': the pieces that nobody can see from within that box. key: what the result is remembered by, if not the light files. Pieces that were an option are left out: with one of them on, the page draws everything."""
    import gzip, hashlib, json, os, tempfile, mesh
    read = lambda f: open(f, 'rb').read(); raw = {s: make(read(f), s) if make else gzip.decompress(read(f)) for s, f in files.items() if s not in ('options', 'auto')}; h = hashlib.sha1(open(__file__, 'rb').read()); h.update(repr(key).encode()) if key else [h.update(s.encode() + b) for s, b in sorted(raw.items())]; f = f'{keep}/inside.{h.hexdigest()[:16]}.json'
    if os.path.exists(f): return json.load(open(f))
    ids, pieces = [], []
    for s, b in raw.items():
        with tempfile.NamedTemporaryFile(suffix='.glb') as t: t.write(b); t.flush(); got, names = mesh.load(t.name)
        clear = np.array([n.startswith(CLEAR) for n in names] + [False]); [(ids.append(i), pieces.append((V, F, clear[m]))) for i, (V, F, m) in got.items() if not OPTION.match(i)]
    h = hashlib.sha1(open(__file__, 'rb').read()); [h.update(x) for i, (V, F, c) in zip(ids, pieces) for x in (i.encode(), np.asarray(V[F], np.float32).tobytes(), np.asarray(c, np.uint8).tobytes())]; f2 = f'{keep}/inside.s{h.hexdigest()[:16]}.json'          # two years with the same visible shapes give the same answer
    if os.path.exists(f2): r = json.load(open(f2)); json.dump(r, open(f, 'w'), separators=(',', ':')); return r
    S, d = seen(pieces); r = table(ids, S, d); c, near = cabin(pieces); r['box'] = CABIN; r['cabin'] = [i for i, n, x in zip(ids, c, near) if not n and not x]; os.makedirs(keep, exist_ok=True); [json.dump(r, open(x, 'w'), separators=(',', ':')) for x in (f, f2)]; return r
