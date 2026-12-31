"""The built systems as plain triangles, for the scripts that work out how the car comes apart (apart.py) and which pieces are not closed (solid.py).
   Needs numpy, numba and DracoPy. Car coordinates: x to the car's left, y to the rear, z up, metres."""
import json, math, os, struct
import numpy as np
import DracoPy
from numba import njit, prange

KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}

def load(path):
    """{part id: (vertices n×3, triangles m×3, material number per triangle)}, [material names]"""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); B = b[28 + n:]; view = lambda k: B[g['bufferViews'][k].get('byteOffset', 0):][:g['bufferViews'][k]['byteLength']]
    def acc(k):
        a = g['accessors'][k]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; v = g['bufferViews'][a['bufferView']]; t = np.dtype(KIND[a['componentType']]); s = v.get('byteStride') or t.itemsize * w
        return np.ndarray((a['count'], w), t, view(a['bufferView']), a.get('byteOffset', 0), (s, t.itemsize)).astype(np.float64 if t.kind == 'f' else np.int64)
    mesh = {}
    def prims(k):
        if k in mesh: return mesh[k]
        out = []
        for p in g['meshes'][k]['primitives']:
            d = p.get('extensions', {}).get('KHR_draco_mesh_compression')
            if d: m = DracoPy.decode(view(d['bufferView'])); V, F = np.asarray(m.points, np.float64).reshape(-1, 3), np.asarray(m.faces, np.int64).reshape(-1, 3)
            else: V = acc(p['attributes']['POSITION']); F = (acc(p['indices']).ravel() if 'indices' in p else np.arange(len(V))).reshape(-1, 3)
            out.append((V, F, p.get('material', 0)))
        mesh[k] = out; return out
    def local(nd):
        if 'matrix' in nd: return np.array(nd['matrix'], float).reshape(4, 4).T
        M = np.eye(4); x, y, z, w = nd.get('rotation', (0, 0, 0, 1)); s = nd.get('scale', (1, 1, 1))
        M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * s
        M[:3, 3] = nd.get('translation', (0, 0, 0)); return M
    got = {}
    def walk(k, M, name):
        nd = g['nodes'][k]; M = M @ local(nd); name = nd.get('name', name) if 'mesh' in nd or not name else name
        if 'mesh' in nd:
            flip = np.linalg.det(M[:3, :3]) < 0
            for V, F, m in prims(nd['mesh']):
                W = V @ M[:3, :3].T + M[:3, 3]; got.setdefault(name, []).append((np.stack([W[:, 0], -W[:, 2], W[:, 1]], 1), F[:, ::-1] if flip else F, m))
        for c in nd.get('children', []): walk(c, M, name)
    for k in g['scenes'][g.get('scene', 0)]['nodes']: walk(k, np.eye(4), None)
    out = {}
    for name, l in got.items():
        o = np.cumsum([0] + [len(v) for v, _, _ in l[:-1]]); out[name] = (np.concatenate([v for v, _, _ in l]), np.concatenate([f + q for (_, f, _), q in zip(l, o)]), np.concatenate([np.full(len(f), m) for _, f, m in l]))
    return out, [m.get('name', '') for m in g.get('materials', [])]

# ---------------------------------------------------------------- box trees, and what one piece meets when it moves
@njit(cache=True)
def _tree(T, first, n, lo, hi, a, c, at):
    """Box tree over triangles T[first:first+n] (sorted in place); nodes from `at` on. a = first child or first triangle, c = triangles (0: inner node)."""
    st = [(at, first, n)]; end = at + 1
    while st:
        k, f, m = st.pop(); L = np.full(3, 1e9); H = np.full(3, -1e9); cl = np.full(3, 1e9); ch = np.full(3, -1e9)
        for i in range(f, f + m):
            for q in range(3):
                x, y, z = T[i, 0, q], T[i, 1, q], T[i, 2, q]; s = min(x, y, z); b = max(x, y, z)
                if s < L[q]: L[q] = s
                if b > H[q]: H[q] = b
                s += b
                if s < cl[q]: cl[q] = s
                if s > ch[q]: ch[q] = s
        for q in range(3): lo[k, q] = L[q]; hi[k, q] = H[q]
        q = 0
        if ch[1] - cl[1] > ch[q] - cl[q]: q = 1
        if ch[2] - cl[2] > ch[q] - cl[q]: q = 2
        if m <= 4 or ch[q] - cl[q] < 1e-7: a[k] = f; c[k] = m; continue
        mid = (cl[q] + ch[q]) / 2; i, j = f, f + m - 1
        while i <= j:
            s = min(T[i, 0, q], T[i, 1, q], T[i, 2, q]) + max(T[i, 0, q], T[i, 1, q], T[i, 2, q])
            if s < mid: i += 1
            else:
                for u in range(3):
                    for w in range(3): t = T[i, u, w]; T[i, u, w] = T[j, u, w]; T[j, u, w] = t
                j -= 1
        if i == f or i == f + m: i = f + m // 2
        a[k] = end; c[k] = 0; st.append((end, f, i - f)); st.append((end + 1, i, f + m - i)); end += 2
    return end

@njit(cache=True)
def _axis(A, B, nx, ny, nz, wx, wy, wz, eps, s0, s1):
    """Narrows [s0, s1], the time in which triangle A, moving along w, overlaps B seen along this axis."""
    l = nx * nx + ny * ny + nz * nz
    if l < 1e-20: return s0, s1
    l = 1 / math.sqrt(l); nx *= l; ny *= l; nz *= l; a0 = b0 = 1e9; a1 = b1 = -1e9
    for i in range(3):
        x = A[i, 0] * nx + A[i, 1] * ny + A[i, 2] * nz; a0 = min(a0, x); a1 = max(a1, x); x = B[i, 0] * nx + B[i, 1] * ny + B[i, 2] * nz; b0 = min(b0, x); b1 = max(b1, x)
    v = wx * nx + wy * ny + wz * nz; p = b0 + eps - a1; q = b1 - eps - a0      # overlap while p < s v < q
    if p >= q: return 1., 0.
    if abs(v) < 1e-12: return (s0, s1) if p < 0 < q else (1., 0.)
    p /= v; q /= v
    if p > q: p, q = q, p
    return max(s0, p), min(s1, q)

@njit(cache=True)
def _tri(A, B, wx, wy, wz, eps):
    s0, s1 = 0., 1.; ea = np.empty((3, 3)); eb = np.empty((3, 3))
    for i in range(3):
        for q in range(3): ea[i, q] = A[(i + 1) % 3, q] - A[i, q]; eb[i, q] = B[(i + 1) % 3, q] - B[i, q]
    for E in (ea, eb):
        s0, s1 = _axis(A, B, E[0, 1] * E[1, 2] - E[0, 2] * E[1, 1], E[0, 2] * E[1, 0] - E[0, 0] * E[1, 2], E[0, 0] * E[1, 1] - E[0, 1] * E[1, 0], wx, wy, wz, eps, s0, s1)
        if s0 > s1: return s0, s1
    for i in range(3):
        for j in range(3):
            s0, s1 = _axis(A, B, ea[i, 1] * eb[j, 2] - ea[i, 2] * eb[j, 1], ea[i, 2] * eb[j, 0] - ea[i, 0] * eb[j, 2], ea[i, 0] * eb[j, 1] - ea[i, 1] * eb[j, 0], wx, wy, wz, eps, s0, s1)
            if s0 > s1: return s0, s1
    return s0, s1

@njit(cache=True)
def _box(lo, hi, i, j, v, w):
    """Do node i, going from v to v + w, and node j meet?"""
    s0, s1 = 0., 1.
    for q in range(3):
        p = lo[j, q] - hi[i, q] - v[q]; r = hi[j, q] - lo[i, q] - v[q]
        if abs(w[q]) < 1e-12:
            if p > 0 or r < 0: return False
        else:
            p /= w[q]; r /= w[q]
            if p > r: p, r = r, p
            s0 = max(s0, p); s1 = min(s1, r)
            if s0 > s1: return False
    return True

@njit(cache=True)
def sweep(M, i, j, v, w, eps, any_, after):
    """Piece i goes from offset v to v + w, piece j stands still. (first contact, last contact, number of triangle pairs) in shares of the way; none: (2, -1, 0).
       any_: stop at the first hit. after: only contacts that begin later than this."""
    T, lo, hi, a, c, root = M; st = [(root[i], root[j])]; f, l, n = 2., -1., 0; A = np.empty((3, 3)); B = np.empty((3, 3))
    while st:
        x, y = st.pop()
        if not _box(lo, hi, x, y, v, w): continue
        if c[x] and c[y]:
            for p in range(a[x], a[x] + c[x]):
                for q in range(3):
                    for r in range(3): A[q, r] = T[p, q, r] + v[r]
                for t in range(a[y], a[y] + c[y]):
                    for q in range(3):
                        for r in range(3): B[q, r] = T[t, q, r]
                    s0, s1 = _tri(A, B, w[0], w[1], w[2], eps)
                    if s0 <= s1 and s0 >= after:
                        n += 1; f = min(f, s0); l = max(l, s1)
                        if any_: return f, l, n
        elif c[y] or (not c[x] and hi[x, 0] - lo[x, 0] + hi[x, 1] - lo[x, 1] + hi[x, 2] - lo[x, 2] > hi[y, 0] - lo[y, 0] + hi[y, 1] - lo[y, 1] + hi[y, 2] - lo[y, 2]): st.append((a[x], y)); st.append((a[x] + 1, y))
        else: st.append((x, a[y])); st.append((x, a[y] + 1))
    return f, l, n

@njit(cache=True)
def _cut(A, B):
    """Length of the line in which two triangles cross."""
    n = 0; P = np.empty((6, 3))
    for X, Y in ((A, B), (B, A)):
        ux, uy, uz = Y[1, 0] - Y[0, 0], Y[1, 1] - Y[0, 1], Y[1, 2] - Y[0, 2]; vx, vy, vz = Y[2, 0] - Y[0, 0], Y[2, 1] - Y[0, 1], Y[2, 2] - Y[0, 2]
        for k in range(3):
            o = X[k]; e = X[(k + 1) % 3]; dx, dy, dz = e[0] - o[0], e[1] - o[1], e[2] - o[2]; px, py, pz = dy * vz - dz * vy, dz * vx - dx * vz, dx * vy - dy * vx; det = ux * px + uy * py + uz * pz
            if abs(det) < 1e-18: continue
            tx, ty, tz = o[0] - Y[0, 0], o[1] - Y[0, 1], o[2] - Y[0, 2]; u = (tx * px + ty * py + tz * pz) / det
            if u < 0 or u > 1: continue
            qx, qy, qz = ty * uz - tz * uy, tz * ux - tx * uz, tx * uy - ty * ux; w = (dx * qx + dy * qy + dz * qz) / det
            if w < 0 or u + w > 1: continue
            t = (vx * qx + vy * qy + vz * qz) / det
            if t < 0 or t > 1: continue
            P[n, 0] = o[0] + dx * t; P[n, 1] = o[1] + dy * t; P[n, 2] = o[2] + dz * t; n += 1
    m = 0.
    for i in range(n):
        for j in range(i): m = max(m, (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 + (P[i, 2] - P[j, 2]) ** 2)
    return math.sqrt(m)

@njit(cache=True)
def seam(M, i, j, v, most=1e9):
    """Length of all lines in which piece i, moved by v, and piece j cross. Stops when it is over `most`."""
    T, lo, hi, a, c, root = M; st = [(root[i], root[j])]; l = 0.; A = np.empty((3, 3)); B = np.empty((3, 3)); w = np.zeros(3)
    while st and l < most:
        x, y = st.pop()
        if not _box(lo, hi, x, y, v, w): continue
        if c[x] and c[y]:
            for p in range(a[x], a[x] + c[x]):
                for q in range(3):
                    for r in range(3): A[q, r] = T[p, q, r] + v[r]
                for t in range(a[y], a[y] + c[y]):
                    for q in range(3):
                        for r in range(3): B[q, r] = T[t, q, r]
                    l += _cut(A, B)
        elif c[y] or (not c[x] and hi[x, 0] - lo[x, 0] + hi[x, 1] - lo[x, 1] + hi[x, 2] - lo[x, 2] > hi[y, 0] - lo[y, 0] + hi[y, 1] - lo[y, 1] + hi[y, 2] - lo[y, 2]): st.append((a[x], y)); st.append((a[x] + 1, y))
        else: st.append((x, a[y])); st.append((x, a[y] + 1))
    return l

def forest(meshes):
    """meshes: [(V, F)] -> the arrays sweep() and seam() work on, one tree per piece."""
    n = sum(len(f) for _, f in meshes); T = np.empty((n, 3, 3), np.float32); lo, hi = np.empty((2 * n + len(meshes), 3), np.float32), np.empty((2 * n + len(meshes), 3), np.float32); a = np.zeros(len(lo), np.int64); c = np.zeros(len(lo), np.int64); root = np.zeros(len(meshes), np.int64); k = at = 0
    for i, (V, F) in enumerate(meshes): m = len(F); T[k:k + m] = V[F]; root[i] = at; at = _tree(T, k, m, lo, hi, a, c, at); k += m
    return T, lo[:at], hi[:at], a[:at], c[:at], root

@njit(cache=True)
def _near(L, H, order):
    """Pairs of boxes that touch. order: the boxes by their lower x."""
    out = [(0, 0)]; out.pop()
    for p in range(len(order)):
        i = order[p]
        for q in range(p + 1, len(order)):
            j = order[q]
            if L[j, 0] > H[i, 0]: break
            if L[j, 1] <= H[i, 1] and H[j, 1] >= L[i, 1] and L[j, 2] <= H[i, 2] and H[j, 2] >= L[i, 2]: out.append((min(i, j), max(i, j)))
    return out

@njit(cache=True, parallel=True)
def _hits(M, A, B, E, eps):
    r = np.zeros(len(A), np.bool_); w = np.zeros(3)
    for k in prange(len(A)): r[k] = sweep(M, A[k], B[k], E[A[k]] - E[B[k]], w, eps, True, -1.)[2] > 0
    return r

@njit(cache=True, parallel=True)
def seams(M, A, B, E, most):
    r = np.zeros(len(A))
    for k in prange(len(A)): r[k] = seam(M, A[k], B[k], E[A[k]] - E[B[k]], most[k])
    return r

def crossing(M, E, ids, eps=5e-5):
    """The pairs (i < j) of the pieces ids whose surfaces cross by more than eps when every piece i is moved by E[i]."""
    root = M[5][:len(E)]; L = M[1][root] + E; H = M[2][root] + E; ids = np.asarray(ids); o = ids[np.argsort(L[ids, 0], kind='stable')]; p = np.array(_near(L, H, o), np.int64).reshape(-1, 2)
    return p[_hits(M, p[:, 0], p[:, 1], E, eps)]

@njit(cache=True)
def _swept(L, H, X, Y, v, w):
    """Pairs (x of X going from v to v + w, y of Y) whose boxes meet on the way."""
    out = [(0, 0)]; out.pop()
    for x in X:
        for y in Y:
            s0, s1 = 0., 1.
            for q in range(3):
                p = L[y, q] - H[x, q] - v[q]; r = H[y, q] - L[x, q] - v[q]
                if abs(w[q]) < 1e-12:
                    if p > 0 or r < 0: s1 = -1.; break
                else:
                    p /= w[q]; r /= w[q]
                    if p > r: p, r = r, p
                    s0 = max(s0, p); s1 = min(s1, r)
                    if s0 > s1: break
            if s0 <= s1: out.append((x, y))
    return out

def swept(L, H, X, Y, v, w): return np.array(_swept(L, H, np.asarray(X), np.asarray(Y), np.asarray(v, float), np.asarray(w, float)), np.int64).reshape(-1, 2)

@njit(cache=True, parallel=True)
def paths(M, A, B, V, D, eps):
    """For each k: does piece A[k], going from V[k] by D[k], run into piece B[k]?"""
    r = np.zeros(len(A), np.bool_)
    for k in prange(len(A)): r[k] = sweep(M, A[k], B[k], V[k], D[k], eps, True, -1.)[2] > 0
    return r

@njit(cache=True)
def _grown(M, thin, a, b, v, l0, l1, least):
    m = 1.5 * l0 + least
    if seam(M, a, b, v, m) < m: return False
    m = 1.5 * l1 + least; return seam(M, a + thin, b, v, m) >= m

@njit(cache=True, parallel=True)
def grows(M, thin, A, B, V, l0, l1, least):
    """For pairs that touch when assembled: does the line in which they cross get clearly longer when A[k] is moved by V[k], also with a slightly shrunk A[k]? l0, l1: its length when assembled, plain and shrunk."""
    r = np.zeros(len(A), np.bool_)
    for k in prange(len(A)): r[k] = _grown(M, thin, A[k], B[k], V[k], l0[k], l1[k], least[k])
    return r

@njit(cache=True)
def _close(M, i, j, v, w, gap, fine):
    """The shares of the way v .. v + w on which piece i, as seen by boxes of size `fine`, is nearer than gap to piece j: list of (from, to)."""
    T, lo, hi, a, c, root = M; st = [(root[i], root[j])]; out = [(0., 0.)]; out.pop()
    while st:
        x, y = st.pop(); s0, s1 = 0., 1.
        for q in range(3):
            p = lo[y, q] - hi[x, q] - v[q] - gap; r = hi[y, q] - lo[x, q] - v[q] + gap
            if abs(w[q]) < 1e-12:
                if p > 0 or r < 0: s1 = -1.; break
            else:
                p /= w[q]; r /= w[q]
                if p > r: p, r = r, p
                s0 = max(s0, p); s1 = min(s1, r)
                if s0 > s1: break
        if s0 > s1: continue
        inside = False
        for p, r in out:
            if s0 >= p and s1 <= r: inside = True; break
        if inside: continue
        ex = max(hi[x, 0] - lo[x, 0], hi[x, 1] - lo[x, 1], hi[x, 2] - lo[x, 2]); ey = max(hi[y, 0] - lo[y, 0], hi[y, 1] - lo[y, 1], hi[y, 2] - lo[y, 2])
        dx = c[x] > 0 or ex <= fine; dy = c[y] > 0 or ey <= fine
        if dx and dy:
            k = 0          # merged with what is there
            while k < len(out):
                p, r = out[k]
                if s0 <= r + 1e-6 and s1 >= p - 1e-6: s0 = min(s0, p); s1 = max(s1, r); out[k] = out[-1]; out.pop()
                else: k += 1
            out.append((s0, s1))
        elif dy or (not dx and ex > ey): st.append((a[x], y)); st.append((a[x] + 1, y))
        else: st.append((x, a[y])); st.append((x, a[y] + 1))
    return out

@njit(cache=True)
def closes(M, X, Y, V, w, gap, fine, boxed, L, H):
    """Shares of the way w on which one of the pieces X (moved by V[k] first, one per Y) is nearer than gap to one of Y. boxed: every x counts as a full box."""
    out = [(0., 0.)]; out.pop(); T, lo, hi, a, c, root = M
    for u in range(len(X)):
        i = X[u]
        for k in range(len(Y)):
            if boxed: l = _close1(M, L[i], H[i], root[Y[k]], V[k], w, gap, fine)
            else: l = _close(M, i, Y[k], V[k], w, gap, fine)
            for s0, s1 in l:
                q = 0
                while q < len(out):
                    p, r = out[q]
                    if s0 <= r + 1e-6 and s1 >= p - 1e-6: s0 = min(s0, p); s1 = max(s1, r); out[q] = out[-1]; out.pop()
                    else: q += 1
                out.append((s0, s1))
    return out

@njit(cache=True)
def _close1(M, l, h, at, v, w, gap, fine):
    T, lo, hi, a, c, root = M; st = [at]; out = [(0., 0.)]; out.pop()
    while st:
        y = st.pop(); s0, s1 = 0., 1.
        for q in range(3):
            p = lo[y, q] - h[q] - v[q] - gap; r = hi[y, q] - l[q] - v[q] + gap
            if abs(w[q]) < 1e-12:
                if p > 0 or r < 0: s1 = -1.; break
            else:
                p /= w[q]; r /= w[q]
                if p > r: p, r = r, p
                s0 = max(s0, p); s1 = min(s1, r)
                if s0 > s1: break
        if s0 > s1: continue
        inside = False
        for p, r in out:
            if s0 >= p and s1 <= r: inside = True; break
        if inside: continue
        if c[y] or max(hi[y, 0] - lo[y, 0], hi[y, 1] - lo[y, 1], hi[y, 2] - lo[y, 2]) <= fine:
            k = 0
            while k < len(out):
                p, r = out[k]
                if s0 <= r + 1e-6 and s1 >= p - 1e-6: s0 = min(s0, p); s1 = max(s1, r); out[k] = out[-1]; out.pop()
                else: k += 1
            out.append((s0, s1))
        else: st.append(a[y]); st.append(a[y] + 1)
    return out

@njit(cache=True)
def boxgaps(A0, A1, B0, B1, w, gap):
    """The same for two lists of boxes."""
    out = [(0., 0.)]; out.pop()
    for i in range(len(A0)):
        for j in range(len(B0)):
            s0, s1 = 0., 1.
            for q in range(3):
                p = B0[j, q] - A1[i, q] - gap; r = B1[j, q] - A0[i, q] + gap
                if abs(w[q]) < 1e-12:
                    if p > 0 or r < 0: s1 = -1.; break
                else:
                    p /= w[q]; r /= w[q]
                    if p > r: p, r = r, p
                    s0 = max(s0, p); s1 = min(s1, r)
                    if s0 > s1: break
            if s0 > s1: continue
            k = 0
            while k < len(out):
                p, r = out[k]
                if s0 <= r + 1e-6 and s1 >= p - 1e-6: s0 = min(s0, p); s1 = max(s1, r); out[k] = out[-1]; out.pop()
                else: k += 1
            out.append((s0, s1))
    return out

@njit(cache=True)
def shift(i, t, par, leg, a, b, o):
    """Where item i stands at time t: its own leg and those of all it rides on."""
    o[0] = o[1] = o[2] = 0.
    while i >= 0:
        f = (t - a[i]) / (b[i] - a[i]); f = 0. if f < 0 else 1. if f > 1 else f
        for q in range(3): o[q] += leg[i, q] * f
        i = par[i]

@njit(cache=True)
def _run(M, x, y, z0, ix, iy, par, leg, a, b, t0, t1, l0, l1, least, eps):
    ts = [t0, t1]; n = 0
    for k in (ix, iy):
        while k >= 0:
            if leg[k, 0] or leg[k, 1] or leg[k, 2]:
                for t in (a[k], b[k]):
                    if t0 < t < t1: ts.append(t)
            k = par[k]
    ts.sort(); p = np.zeros(3); q = np.zeros(3); u = np.zeros(3); v = np.zeros(3); w = np.zeros(3)
    shift(ix, ts[0], par, leg, a, b, p); shift(iy, ts[0], par, leg, a, b, q); v[:] = p - q
    for k in range(1, len(ts)):
        if ts[k] - ts[k - 1] < 1e-9: continue
        shift(ix, ts[k], par, leg, a, b, p); shift(iy, ts[k], par, leg, a, b, q); w[:] = p - q - v
        if abs(w[0]) + abs(w[1]) + abs(w[2]) > 1e-9:
            if l0 < 0:
                if sweep(M, x, y, v, w, eps, True, -1.)[2]: return True
            elif _box(M[1], M[2], M[5][x], M[5][y], v, w):
                L = math.sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2); n = 3 + min(9, int(L / .03))
                for z in range(1, n + 1):
                    u[:] = v + w * (z / n)
                    if _grown(M, z0, x, y, u, l0, l1, least): return True
        v[:] = v + w
    return False

@njit(cache=True, parallel=True)
def clash(M, thin, X, Y, item, par, leg, a, b, t0, t1, l0, l1, least, eps):
    """Which pairs (X[k], Y[k]) run into each other between t0 and t1? l0, l1: length of the line in which they cross when assembled, plain and with X shrunk, -1 when they do not. thin: where the shrunk pieces begin."""
    r = np.zeros(len(X), np.bool_)
    for k in prange(len(X)): r[k] = _run(M, X[k], Y[k], thin, item[X[k]], item[Y[k]], par, leg, a, b, t0, t1, l0[k], l1[k], least[k], eps)
    return r

@njit(cache=True, parallel=True)
def snug(M, A, B, gap, fine):
    """Are the pieces A[k] and B[k] somewhere nearer than about gap when assembled?"""
    r = np.zeros(len(A), np.bool_); z = np.zeros(3)
    for k in prange(len(A)): r[k] = len(_close(M, A[k], B[k], z, z, gap, fine)) > 0
    return r
