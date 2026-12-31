#!/usr/bin/env python3
"""Middle lines of pipes, hoses and leads for the moving explanations (viewer/car_explain_run.js): fluid, current and pressure run along them.
   CAR_OUT=... python3 car3d/explain.py [--to FOLDER]      writes viewer/car/explain.json {piece id: [[x, y, z], ...]}, car coordinates. Run it after pack.py whenever a pipe has changed; the other years' lines are written by pack_years.py.
   Needs numpy, scipy, numba and DracoPy."""
import json, os, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import mesh
# the pieces, by system; with "id#n" the n-th longest separate tube of the piece as well
WANT = json.load(open(D + '/explain_paths.json'))

def line(V, F, n=0):
    """The middle of a round tube: every point of its skin moved inwards by the radius falls on the middle line. The radius is the one for which that works best."""
    q, k = np.unique(np.round(V / 2e-5).astype(np.int64), axis=0, return_inverse=True); k = k.ravel(); P = np.zeros((len(q), 3)); np.add.at(P, k, V); P /= np.bincount(k)[:, None]; T = k[F]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]
    e = P[T]; fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-30; N = np.zeros_like(P)
    for c in range(3): u = e[:, (c + 1) % 3] - e[:, c]; w = e[:, (c + 2) % 3] - e[:, c]; g = np.arccos(np.clip((u * w).sum(1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1) + 1e-30), -1, 1)); np.add.at(N, T[:, c], fn * g[:, None])
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-30; best = (0,); tol = max(.00022, float(np.ptp(P, axis=0).max()) / 16384 * 3)          # the packed places are rounded
    for r in np.arange(.0010, .0125, .0001):
        c = P - N * r; t = cKDTree(c); m = np.array([len(x) for x in t.query_ball_point(c, tol)]); s = (m >= 7).sum()
        if s > best[0]: best = (s, r, c, m)
    s, r, c, m = best; good = np.flatnonzero(m >= 7); t = cKDTree(c[good]); G = t.sparse_distance_matrix(t, .0009); _, lab = connected_components(G, directed=False); K = lab.max() + 1
    C = np.zeros((K, 3)); np.add.at(C, lab, c[good]); C /= np.bincount(lab)[:, None]; of = np.full(len(P), -1); of[good] = lab
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); a, b = of[E[:, 0]], of[E[:, 1]]; z = (a >= 0) & (b >= 0) & (a != b); a, b = a[z], b[z]; w = np.linalg.norm(C[a] - C[b], axis=1) + 1e-9
    G = coo_matrix((w, (a, b)), (K, K)).tocsr(); G.data = G.data * 0 + 1; G = G.maximum(G.T); G = G.tocoo(); G = coo_matrix((np.linalg.norm(C[G.row] - C[G.col], axis=1) + 1e-9, (G.row, G.col)), (K, K)).tocsr(); _, lab = connected_components(G, directed=False); ends = []
    for x in range(lab.max() + 1):
        i = np.flatnonzero(lab == x); d = dijkstra(G, indices=i[0]); d[~np.isfinite(d)] = -1; f = int(np.argmax(d)); d, pr = dijkstra(G, indices=f, return_predecessors=True); d[~np.isfinite(d)] = -1; j = int(np.argmax(d)); L = d[j]; way = [j]
        while way[-1] != f: way.append(int(pr[way[-1]]))
        ends.append((L, way))
    # the outermost rings lean at a cap or a bend and were lost: walk on along the skin from the ends
    A = coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(P), len(P))).tocsr(); A = A.maximum(A.T); used = of >= 0; chains = []
    for L, way in ends:
        q = [C[x] for x in way]
        for side in (0, -1):
            ring = np.flatnonzero(of == way[side])
            for _ in range(4):
                nb = np.unique(A[ring].indices); nb = nb[~used[nb]]
                if len(nb) < 5: break
                m = P[nb].mean(0); d = np.linalg.norm(P[nb] - m, axis=1)
                if d.max() > r * 1.5 or d.min() < r * .5: break
                o = (q[0] - q[1] if side == 0 else q[-1] - q[-2]) if len(q) > 1 else None
                if len(q) > 1 and o @ (m - (q[0] if side == 0 else q[-1])) <= 0: break
                used[nb] = True; q.insert(0, m) if side == 0 else q.append(m); ring = nb
        chains.append(q)
    chains = [c for c in chains if len(c) > 1]
    while len(chains) > 1:                                                        # straight runs whose rings were lost: join ends that point at each other
        best = None
        for i in range(len(chains)):
            for j in range(i + 1, len(chains)):
                for a in (0, 1):
                    for b in (0, 1):
                        x, y = chains[i][::1 if a else -1], chains[j][::-1 if b else 1]; g = y[0] - x[-1]; d = np.linalg.norm(g) + 1e-9; u = x[-1] - x[-2]; w = y[1] - y[0]; k = min(u @ g / d / np.linalg.norm(u), w @ g / d / np.linalg.norm(w)) if d > .001 else 1
                        if k > .97 or d < r * 2.5 and k > .3:
                            if best is None or d < best[0]: best = (d, i, j, a, b)
        if not best: break
        _, i, j, a, b = best; x, y = chains[i][::1 if a else -1], chains[j][::-1 if b else 1]; chains[i] = x + y; del chains[j]
    ln = lambda c: np.linalg.norm(np.diff(np.array(c), axis=0), axis=1).sum(); chains.sort(key=lambda c: -ln(c))
    if n >= len(chains): return None
    return np.array(chains[n]), r
def lines(O, want, say=print):
    """{piece id: middle line} for the pieces of `want` {system: [ids]}, from the built systems in folder O."""
    out = {}
    for s, ids in want.items():
        if not ids: continue
        M, _ = mesh.load(f'{O}/{s}.glb')
        for i in ids:
            i, _, n = i.partition('#')
            if i not in M: print('no piece', i); continue
            V, F = M[i][0], M[i][1]; p = line(np.asarray(V), np.asarray(F), int(n or 0))
            if p is None: print('no tube', i, n); continue
            p, r = p
            out[i + ('#' + n if n else '')] = [[round(float(x), 4) for x in q] for q in p]; say(f'{i + ("#" + n if n else ""):24} {len(p):4} points, {np.linalg.norm(np.diff(p, axis=0), axis=1).sum():.3f} m, radius {r * 1000:.1f} mm')
    return out
if __name__ == '__main__':
    a = sys.argv[1:]; TO = a[a.index('--to') + 1] if '--to' in a else os.path.join(D, '../viewer/car')
    json.dump(lines(os.environ['CAR_OUT'], WANT), open(TO + '/explain.json', 'w'), separators=(',', ':'))
