"""Which pieces nobody can see while the car is closed: seen from outside, from any side, through the windows and the gaps too. The page leaves them out then.
   The car is drawn from many directions without perspective, 2.5 mm a point; a piece that never shows a single point is inside. Glass and lenses hide nothing. Needs numpy and numba."""
import re
import numpy as np
from numba import njit, prange
CLEAR = ('glass', 'lens', 'fluid', 'natural')
OPTION = re.compile(r'^(li_fog_|el_fog_|el_(loom|branch|p|r)_fog|el_ground_F$|el_w_fog_|el_w_\w+_fog(sw)?$|bd_fog_ring_|bd_bumper_cover_f_fog$|ca_switch_fog$)')                          # hidden until asked for, so they hide nothing
STEP, VIEWS = .0025, 800

@njit(cache=True)
def _draw(T, ids, clear, R, lo, w, h, step, seen):
    Z = np.full((h, w), 1e9, np.float32); I = np.full((h, w), -1, np.int32)
    X = np.empty(3); Y = np.empty(3); D = np.empty(3)
    for turn in range(2):          # what is solid first; then what one looks through, which only has to be in front of it
        for t in range(len(T)):
            if clear[t] != turn: continue
            for k in range(3):
                p0, p1, p2 = T[t, k, 0], T[t, k, 1], T[t, k, 2]; X[k] = (R[0, 0] * p0 + R[0, 1] * p1 + R[0, 2] * p2 - lo[0]) / step; Y[k] = (R[1, 0] * p0 + R[1, 1] * p1 + R[1, 2] * p2 - lo[1]) / step; D[k] = R[2, 0] * p0 + R[2, 1] * p1 + R[2, 2] * p2
            a = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0])
            if abs(a) < 1e-9: continue
            for y in range(max(0, int(np.ceil(min(Y[0], Y[1], Y[2]) - .5))), min(h - 1, int(np.floor(max(Y[0], Y[1], Y[2]) - .5))) + 1):
                for x in range(max(0, int(np.ceil(min(X[0], X[1], X[2]) - .5))), min(w - 1, int(np.floor(max(X[0], X[1], X[2]) - .5))) + 1):
                    u, v = x + .5, y + .5; b1 = ((u - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (v - Y[0])) / a; b2 = ((X[1] - X[0]) * (v - Y[0]) - (u - X[0]) * (Y[1] - Y[0])) / a
                    if b1 < 0 or b2 < 0 or b1 + b2 > 1: continue
                    z = D[0] + b1 * (D[1] - D[0]) + b2 * (D[2] - D[0])
                    if turn: seen[ids[t]] += z < Z[y, x]
                    elif z < Z[y, x]: Z[y, x] = z; I[y, x] = ids[t]
        if not turn:
            for y in range(h):
                for x in range(w):
                    if I[y, x] >= 0: seen[I[y, x]] += 1

@njit(parallel=True, cache=True)
def _all(T, ids, clear, n, Rs, los, ws, hs, step):
    S = np.zeros((len(Rs), n), np.int32)
    for k in prange(len(Rs)): _draw(T, ids, clear, Rs[k], los[k], ws[k], hs[k], step, S[k])
    return S

def seen(pieces, views=VIEWS, step=STEP):
    """pieces: [(vertices, triangles, see-through or not per triangle)] -> how many points of each show, per direction; the directions (from the eye into the picture)"""
    T = np.concatenate([V[F] for V, F, _ in pieces]); ids = np.concatenate([np.full(len(F), k, np.int32) for k, (_, F, _) in enumerate(pieces)]); cl = np.concatenate([np.asarray(c, np.uint8) for _, _, c in pieces])
    k = np.arange(views) + .5; z = 1 - 2 * k / views; a = np.pi * (1 + 5 ** .5) * k; d = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
    u = np.cross(d, np.where(np.abs(d[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]])); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, d); R = np.stack([u, v, d], 1)
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); c = np.array([[(lo, hi)[i >> q & 1][q] for q in range(3)] for i in range(8)]); p = np.einsum('nij,kj->nki', R, c); m = p.min(1)[:, :2] - step; e = np.ceil((p.max(1)[:, :2] + step - m) / step).astype(int)
    return _all(T.astype(np.float64), ids, cl, len(pieces), R, m, e[:, 0], e[:, 1], step), d

# the other place one looks from with the car closed: the air in the cabin, from the windscreen to behind the seats and above their cushions (x, y, z from, to; metres)
CABIN, GRID, FACE, NEAR = ((-.5, 1.2, .74), (.5, 1.9, 1.04)), .2, 700, .35          # NEAR: everything this close to that air counts as visible, so that a coarse grid of eyes is enough (tried against one of .1, 900)
@njit(cache=True)
def _eye(T, ids, clear, R, e, w, seen):
    """like _draw, but with perspective: a square of 90 degrees, w points wide"""
    Z = np.full((w, w), 0., np.float32); I = np.full((w, w), -1, np.int32); X = np.empty(3); Y = np.empty(3); D = np.empty(3); f = w / 2
    for turn in range(2):
        for t in range(len(T)):
            if clear[t] != turn: continue
            ok = True
            for k in range(3):
                p0, p1, p2 = T[t, k, 0] - e[0], T[t, k, 1] - e[1], T[t, k, 2] - e[2]; z = R[2, 0] * p0 + R[2, 1] * p1 + R[2, 2] * p2
                if z < .01: ok = False; break
                D[k] = 1 / z; X[k] = f + f * (R[0, 0] * p0 + R[0, 1] * p1 + R[0, 2] * p2) / z; Y[k] = f + f * (R[1, 0] * p0 + R[1, 1] * p1 + R[1, 2] * p2) / z
            if not ok: continue                              # beside or behind the eye: what is that near counts as visible anyway, and hides nothing
            a = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0])
            if abs(a) < 1e-9: continue
            for y in range(max(0, int(np.ceil(min(Y[0], Y[1], Y[2]) - .5))), min(w - 1, int(np.floor(max(Y[0], Y[1], Y[2]) - .5))) + 1):
                for x in range(max(0, int(np.ceil(min(X[0], X[1], X[2]) - .5))), min(w - 1, int(np.floor(max(X[0], X[1], X[2]) - .5))) + 1):
                    u, v = x + .5, y + .5; b1 = ((u - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (v - Y[0])) / a; b2 = ((X[1] - X[0]) * (v - Y[0]) - (u - X[0]) * (Y[1] - Y[0])) / a
                    if b1 < 0 or b2 < 0 or b1 + b2 > 1: continue
                    z = D[0] + b1 * (D[1] - D[0]) + b2 * (D[2] - D[0])
                    if turn: seen[ids[t]] += z > Z[y, x]
                    elif z > Z[y, x]: Z[y, x] = z; I[y, x] = ids[t]
        if not turn:
            for y in range(w):
                for x in range(w):
                    if I[y, x] >= 0: seen[I[y, x]] += 1

@njit(parallel=True, cache=True)
def _eyes(T, ids, clear, n, Rs, E, w):
    S = np.zeros((len(E) * len(Rs), n), np.int32)
    for k in prange(len(S)): _eye(T, ids, clear, Rs[k % len(Rs)], E[k // len(Rs)], w, S[k])
    return S

def cabin(pieces, eyes=None, w=FACE):
    """How many points of each piece show from places in the cabin (default: a grid that fills CABIN), summed up; and which pieces are so close that they count as visible"""
    T = np.concatenate([V[F] for V, F, _ in pieces]).astype(np.float64); ids = np.concatenate([np.full(len(F), k, np.int32) for k, (_, F, _) in enumerate(pieces)]); cl = np.concatenate([np.asarray(c, np.uint8) for _, _, c in pieces]); lo, hi = map(np.array, CABIN)
    if eyes is None: eyes = np.stack(np.meshgrid(*[np.linspace(a, b, int(round((b - a) / GRID)) + 1) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3)
    Rs = np.array([[[0, 1, 0], [0, 0, 1], [1, 0, 0]], [[0, -1, 0], [0, 0, 1], [-1, 0, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[1, 0, 0], [0, 0, 1], [0, -1, 0]], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[1, 0, 0], [0, -1, 0], [0, 0, -1]]], float)
    s = np.zeros(len(pieces), np.int64)
    for k in range(0, len(eyes), 8): s += _eyes(T, ids, cl, len(pieces), Rs, np.asarray(eyes[k:k + 8], float), w).sum(0)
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
    read = lambda f: open(f, 'rb').read(); raw = {s: make(read(f), s) if make else gzip.decompress(read(f)) for s, f in files.items() if s != 'options'}; h = hashlib.sha1(open(__file__, 'rb').read()); h.update(repr(key).encode()) if key else [h.update(s.encode() + b) for s, b in sorted(raw.items())]; f = f'{keep}/inside.{h.hexdigest()[:16]}.json'
    if os.path.exists(f): return json.load(open(f))
    ids, pieces = [], []
    for s, b in raw.items():
        with tempfile.NamedTemporaryFile(suffix='.glb') as t: t.write(b); t.flush(); got, names = mesh.load(t.name)
        clear = np.array([n.startswith(CLEAR) for n in names] + [False]); [(ids.append(i), pieces.append((V, F, clear[m]))) for i, (V, F, m) in got.items() if not OPTION.match(i)]
    S, d = seen(pieces); r = table(ids, S, d); c, near = cabin(pieces); r['box'] = CABIN; r['cabin'] = [i for i, n, x in zip(ids, c, near) if not n and not x]; os.makedirs(keep, exist_ok=True); json.dump(r, open(f, 'w'), separators=(',', ':')); return r
