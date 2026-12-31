#!/usr/bin/env python3
"""Finds pieces that are not closed, or whose faces look the wrong way. A cut through the car fills only closed pieces; an open one shows as a line.
   CAR_OUT=... python3 car3d/solid.py [system ...] [all=1]        (all: also those with a tiny gap)      needs numpy, numba, scipy, DracoPy
   open  = share of the edges' length where a face ends in the air; hole = the length in mm, leaks = share of the lines of sight through it that do not add up; above 20 % it is drawn as a line and not filled. flipped = parts of the piece that are inside out (share of its volume)."""
import glob, os, sys
import numpy as np
from numba import njit, prange
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh

def look(V, F):
    """-> (open edges' length, its share, share of the volume that is inside out, volume)"""
    U, k = np.unique(np.round(V / 1e-6).astype(np.int64), axis=0, return_inverse=True); k = k.ravel(); U = U * 1e-6; near = cKDTree(U).query_pairs(max(2e-5, (V.max(0) - V.min(0)).max() / 9000), output_type='ndarray')          # the same point in two materials may differ by the packing's rounding
    if len(near): k = connected_components(coo_matrix((np.ones(len(near)), (near[:, 0], near[:, 1])), (len(U), len(U))), False)[1][k]
    G = k[F]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
    if not len(G): return 0., 0., 0., 0.
    X = np.zeros((k.max() + 1, 3)); X[k] = V; a = np.concatenate([G[:, 0], G[:, 1], G[:, 2]]); b = np.concatenate([G[:, 1], G[:, 2], G[:, 0]]); lo, hi = np.minimum(a, b), np.maximum(a, b); n = len(X); key = lo * n + hi; u, inv = np.unique(key, return_inverse=True)
    s = np.abs(np.bincount(inv, np.where(a < b, 1, -1))); l = np.linalg.norm(X[u // n] - X[u % n], axis=1); gap = float((l * (s > 0)).sum()); c, lab = connected_components(coo_matrix((np.ones(len(G) * 2), (np.r_[G[:, 0], G[:, 0]], np.r_[G[:, 1], G[:, 2]])), (n, n)), False)
    m = lab[G[:, 0]]; o = X.mean(0); p, q, r = X[G[:, 0]] - o, X[G[:, 1]] - o, X[G[:, 2]] - o; vol = np.bincount(m, np.einsum('ij,ij->i', p, np.cross(q, r)) / 6, c)
    L, H = np.full((c, 3), 9e9), np.full((c, 3), -9e9); T = X[G]; np.minimum.at(L, m, T.min(1)); np.maximum.at(H, m, T.max(1)); bad = 0.; pos = np.where(vol > 0)[0]
    for i in np.where(vol < -1e-12)[0]:          # an inside-out shell is right only as the wall of a hollow in a bigger one
        if not (np.all(L[pos] <= L[i] + 1e-5, 1) & np.all(H[pos] >= H[i] - 1e-5, 1) & (vol[pos] >= -vol[i])).any(): bad -= vol[i]
    return gap, gap / max(l.sum(), 1e-9), bad / max(np.abs(vol).sum(), 1e-15), float(np.abs(vol).sum())

@njit(cache=True, parallel=True)
def _lines(T, a, b, X, Y):
    r = np.zeros(len(X), np.int64)
    for k in prange(len(X)):
        n = 0; w = 0
        for t in range(len(T)):
            px, py = T[t, 0, a], T[t, 0, b]; ax, ay, bx, by = T[t, 1, a] - px, T[t, 1, b] - py, T[t, 2, a] - px, T[t, 2, b] - py; d = ax * by - ay * bx
            if abs(d) < 1e-14: continue
            x, y = X[k] - px, Y[k] - py; u = (x * by - y * bx) / d; v = (ax * y - ay * x) / d
            if u >= 0 and v >= 0 and u + v < 1: n += 1; w += 1 if d > 0 else -1
        r[k] = 0 if n == 0 else 1 if w == 0 else 2
    return r
def leaks(V, F, n=17):
    """Share of the straight lines through the piece on which one enters it more often than one leaves it (or the other way round)"""
    T = V[F].astype(float); L, H = V.min(0), V.max(0); r = []; g = (np.arange(n) + .5137) / n
    for c in range(3): a, b = (c + 1) % 3, (c + 2) % 3; X, Y = np.meshgrid(L[a] + (H[a] - L[a]) * g, L[b] + (H[b] - L[b]) * (g + .0071)); r.append(_lines(T, a, b, X.ravel(), Y.ravel()))
    r = np.concatenate(r); return float((r == 2).sum() / max((r > 0).sum(), 1))

def is_open(V, F, gap, share, flip, vol):
    """Is it too open to be filled when it is cut? The page checks each point from both sides, so a small gap only leaves a small spot empty."""
    return bool(gap > .004 and share > .002 and leaks(V, F) > .2)

if __name__ == '__main__':
    O = os.environ['CAR_OUT']; a = sys.argv[1:]; every = 'all=1' in a; a = [x for x in a if '=' not in x]
    for s in a or sorted(os.path.basename(f)[:-4] for f in glob.glob(O + '/[a-z]*.glb')):
        m, _ = mesh.load(f'{O}/{s}.glb'); R = [(k, *look(V, F)) for k, (V, F, _) in m.items()]; op = sorted((r for r in R if (r[1] > .004 and r[2] > .002) or every and r[1]), key=lambda r: -r[1]); le = {r[0]: leaks(*m[r[0]][:2]) for r in op}; op.sort(key=lambda r: -le[r[0]]); fl = [r for r in R if r[3] > .02]
        print(f'{s}: {len(R)} pieces, {len(op)} open ({sum(x > .2 for x in le.values())} of them cannot be filled), {len(fl)} with faces inside out')
        for r in op: print(f'   open     {r[0]:32} hole {r[1] * 1000:8.0f} mm  {r[2] * 100:5.1f} %  leaks {le[r[0]] * 100:3.0f} %')
        for r in sorted(fl, key=lambda r: -r[3]): print(f'   flipped  {r[0]:32} {r[3] * 100:5.0f} % of its volume')
