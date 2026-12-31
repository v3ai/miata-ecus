#!/usr/bin/env python3
"""Works out how the car comes apart: for every piece in which direction, how far, when, and what it takes along, so that nothing runs through anything on the way and the pieces end clear of each other.
   Used by ways.py; the page only adds up the ready-made ways (viewer/car_apart.js).

   What it does with a set of pieces (a group, an assembly; or whole assemblies on their way out of the car):
   1. Order: the direction a piece comes off is `off` in its record, `step` says which comes first. A piece leaves only when its way out is free of everything that is still there, checked with the real triangles;
      equal pieces (bolts, left and right) leave together. Where the record's direction is blocked another one is tried, and where nothing is free the piece stays with the one that holds it. Both are reported (report()).
   2. Place: from the innermost piece outwards each one goes just so far that it is out of what it sat in and clear of all others with the same gap. It rides on the piece it is mounted on.
   3. Time: each starts as early as possible after the ones before it without running into anything, again checked with the triangles along the whole way."""
import os, re, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh as Me
EPS = 5e-5; AX = [np.array(v, float) for v in ((0, 0, 1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, -1))]

def shrunk(V, F):
    """The same piece a little thinner on all sides (0.2 to 1 mm): so that a tight fit does not count as being held."""
    U, k = np.unique(np.round(V / 2e-6).astype(np.int64), axis=0, return_inverse=True); k = k.ravel(); G = k[F]; X = np.zeros((len(U), 3)); X[k] = V; n = np.cross(X[G[:, 1]] - X[G[:, 0]], X[G[:, 2]] - X[G[:, 0]]); N = np.zeros_like(X)
    for q in range(3): np.add.at(N, G[:, q], n)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-15; return X - N * np.clip(.012 * (V.max(0) - V.min(0)).max(), .0002, .001), G

# what gives way: it is pushed, snapped or stretched off, so the piece it holds on to does not bar its way
SOFT = re.compile(r'(^|_)(o?rings?|rails|spacer|clips?|seals?|orings?|snap|boots?|bands?|grommets?|rubbers?|keepers?|balls|needles|cage|gaskets?|hoses?|belts?|foam|zip|webbing|ballseats?|ballstuds?|ballboots?|cups?|bush(es)?)(_|\d|$)|^ex_hanger_(front|mid|silencer_[lr]|tail)$')

class World:
    """All pieces with their meshes, records and the pairs that touch when assembled. meshes: [(V, F)] in the order of parts."""
    def __init__(self, parts, systems, meshes):
        self.P = parts; self.sys = [systems[p['s']]['k'] for p in parts]; self.n = len(parts); self.ID = {p['i']: k for k, p in enumerate(parts)}; self.M = Me.forest([*meshes, *(shrunk(V, F) for V, F in meshes)]); root = self.M[5]; n = self.n; self.L = self.M[1][root[:n]].astype(float); self.H = self.M[2][root[:n]].astype(float); Z = np.zeros((2 * n, 3))
        t = Me.crossing(self.M, Z, np.arange(self.n), 0); k = t[:, 0] * n + t[:, 1]; t = t[np.argsort(k)]; self.tk = np.sort(k); self.tp = t; self.tl = np.stack([Me.seams(self.M, t[:, 0] + n, t[:, 1], Z, np.full(len(t), 1e9)), Me.seams(self.M, t[:, 1] + n, t[:, 0], Z, np.full(len(t), 1e9)), Me.seams(self.M, t[:, 0], t[:, 1], Z, np.full(len(t), 1e9))]); self.log = []; self.dim = (self.H - self.L); d = self.dim
        self.soft = np.array([bool(SOFT.search(p['i'])) for p in parts]); self.around = 2 * (d.sum(1) - d.min(1)); off = np.array([p.get('o') or (0, 0, 1) for p in parts], float); self.off = off / np.linalg.norm(off, axis=1)[:, None]
        for i, p in enumerate(parts):          # right is the mirror image of left
            for a, b in (('_l', '_r'), ('_fl', '_fr'), ('_rl', '_rr')):
                m = self.ID.get(re.sub(a + r'(?=_|\d|$)', b, p['i'])) if re.search(a + r'(?=_|\d|$)', p['i']) else None
                if m is not None and m != i and abs(self.L[i][0] + self.H[m][0]) + abs(self.H[i][0] + self.L[m][0]) < .02: self.off[m] = self.off[i] * (-1, 1, 1)
        self.seen = {}; self.pk = {}; self.snap()
        fine = 32; T, lo, hi, a, c, root = self.M; self.fill = np.zeros(self.n)          # how much of its box a piece takes up: a hose hardly anything
        for i in range(self.n):
            s = d[i].max() / fine; st = [root[i]]; v = 0.; pad = d[i].max() * .02
            while st:
                k = st.pop(); e = hi[k] - lo[k]
                if c[k] or e.max() <= s: v += np.prod(e + pad * .2)
                else: st += [a[k], a[k] + 1]
            self.fill[i] = v / np.prod(d[i] + pad)
    def snap(self):
        """Pairs with a ring, clip, seal, keeper… that sits in or on the other with next to no gap: such a piece may slip off, as in life"""
        L, H = self.L - .0007, self.H + .0007; p = np.array(Me._near(L, H, np.argsort(L[:, 0], kind='stable')), np.int64).reshape(-1, 2); p = p[self.soft[p[:, 0]] | self.soft[p[:, 1]]]; q = p[Me.snug(self.M, p[:, 0], p[:, 1], .0007, .0012)]; self.sk = np.unique(np.concatenate([q[:, 0] * self.n + q[:, 1], self.tk[self.soft[self.tp[:, 0]] | self.soft[self.tp[:, 1]]]]))
    def slips(self, A, B):
        A, B = np.asarray(A), np.asarray(B); k = np.minimum(A, B) * self.n + np.maximum(A, B); return self.sk[np.minimum(np.searchsorted(self.sk, k), len(self.sk) - 1)] == k
    def bars(self, t, A, B):
        """Does piece B bar the way of piece A along the direction t, until A is past it? Remembered for all plans."""
        A, B = np.asarray(A), np.asarray(B); key = A * self.n + B; K, V = self.seen.get(t, (np.zeros(0, np.int64), np.zeros(0, bool))); todo = np.unique(key[~np.isin(key, K, assume_unique=False)])
        if len(todo):
            a, b = todo // self.n, todo % self.n; u = np.array(t, float); u /= np.linalg.norm(u); s = np.full(len(a), 1e9)
            for q in range(3):
                if abs(u[q]) > 1e-3: s = np.minimum(s, (self.H[b, q] - self.L[a, q] if u[q] > 0 else self.H[a, q] - self.L[b, q]) / abs(u[q]))
            D = u * np.clip(s, .001, None)[:, None] * 1.01; l0, l1, least = self.touch(a, b); r = np.zeros(len(a), bool); q = np.where(l0 < 0)[0]; r[q] = Me.paths(self.M, a[q], b[q], np.zeros((len(q), 3)), D[q], EPS); q = np.where(l0 >= 0)[0]
            if len(q):
                sep = np.clip(s[q], .002, None)
                for x in np.linspace(0, 1, 11)[1:]: z = np.where(~r[q])[0]; r[q[z]] = Me.grows(self.M, self.n, a[q[z]], b[q[z]], u * (.0015 * (sep[z] / .0015) ** x)[:, None], l0[q[z]], l1[q[z]], least[q[z]])
            K = np.concatenate([K, todo]); V = np.concatenate([V, r & ~self.slips(a, b)]); o = np.argsort(K); K, V = K[o], V[o]; self.seen[t] = (K, V)
        return V[np.searchsorted(K, key)]
    def poke(self, a, b, d):
        """the longest line in which a crosses b on its way along d"""
        k = (a, b, *np.round(d, 4)); d = np.array(d, float)
        if k in self.pk: return self.pk[k]
        s = min((self.H[b, q] - self.L[a, q] if d[q] > 0 else self.H[a, q] - self.L[b, q]) / abs(d[q]) for q in range(3) if abs(d[q]) > 1e-3); m = 0.
        for x in np.linspace(0, max(s, .001), 41):
            m = max(m, Me.seam(self.M, a, b, d * x, .1))
            if m > .015: break
        self.pk[k] = m; return m
    def touch(self, A, B):
        """length of the line in which A and B cross when assembled (-1: they do not touch at all), the same with A slightly shrunk, and by how much it may grow"""
        A, B = np.asarray(A), np.asarray(B); k = np.minimum(A, B) * self.n + np.maximum(A, B); q = np.minimum(np.searchsorted(self.tk, k), len(self.tk) - 1); l = self.tk[q] == k; return np.where(l, self.tl[2, q], -1.), np.where(l, self.tl[(A > B).astype(int), q], -1.), np.clip(.15 * np.minimum(self.around[A], self.around[B]), .004, .04)

def tilts(d):
    """Directions a little off d: a way out of a rim or past a hook"""
    a = np.cross(d, np.eye(3)[int(np.argmin(np.abs(d)))]); a /= np.linalg.norm(a); b = np.cross(d, a); r = [d + k * (x * a + y * b) for k in (.17,) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]; return [v / np.linalg.norm(v) for v in r]

class Plan:
    """items: lists of piece numbers that stay together. d: direction per item, hint: order (small first), ride: item it is mounted on or -1, fam: equal ones have the same key.
       regions: per item boxes (lo, hi) it needs in the end, when it comes apart itself later; else its own shape counts.
       loose: for whole assemblies. What touches when assembled does not bar the way (their shapes are too interlocked for that), and what cannot get out leaves by the way on which it brushes the fewest others.
       hop: wiring. It is soft and threaded through everything, no straight way gets it out: it is taken away before the others move and laid down at its place when they are done."""
    def __init__(self, w, items, d, hint, ride, fam, names, gap, regions=None, base=None, stay=(), loose=False, hop=()):
        self.w = w; self.items = [np.array(sorted(x)) for x in items]; self.d = [np.array(x, float) for x in d]; self.d0 = list(self.d); self.hint = list(hint); self.ride = list(ride); self.fam = list(fam); self.kin = list(fam); self.names = names; self.gap = gap; self.reg = regions; self.base = base; self.stay = set(stay); self.n = len(items); self.loose = loose; self.hop = set(hop); self.brush = []; self.alt = {}; self.weld = {}; self.why = {}; self.free = set(); self.held = {}; self.over = {}; self.known = {}; self.alive = set(range(self.n))
        self.out(); self.run()
    def ext(self, X): return self.w.L[X].min(0), self.w.H[X].max(0)
    def way(self, i, d, J):
        """i's way along d until it is past all of J"""
        l, h = self.ext(self.items[i]); a, b = self.ext(np.concatenate([self.items[j] for j in J])); return d * max(.001, sum((max(b[q] - l[q], 0) if d[q] > 0 else max(h[q] - a[q], 0)) * abs(d[q]) for q in range(3)) * 1.02 + .002) if np.abs(d).max() > .999 else d * min(((max(b[q] - l[q], 0) if d[q] > 0 else max(h[q] - a[q], 0)) / abs(d[q]) for q in range(3) if abs(d[q]) > .05)) * 1.02
    def block(self, Q):
        """Q: [(item, direction, [items])] -> remembers for each pair whether the second bars the first's way"""
        w = self.w; got = {}
        for i, d, J in Q:
            t = tuple(np.round(d, 4)); J = [j for j in J if j != i and (i, t, j) not in self.known]
            if not J: continue
            for j in J: self.known[i, t, j] = False; self.held.pop((i, t, j), None)
            Y = np.concatenate([self.items[j] for j in J]); p = Me.swept(w.L, w.H, self.items[i], Y, np.zeros(3), self.way(i, d, J))
            if len(p) and self.loose: p = p[w.touch(p[:, 0], p[:, 1])[0] < 0]
            if len(p): own = np.zeros(w.n, int); own[Y] = np.repeat(J, [len(self.items[j]) for j in J]); got.setdefault(t, []).append((i, own[p[:, 1]], p))
        for t, l in got.items():
            I = np.concatenate([np.full(len(p), i) for i, _, p in l]); J = np.concatenate([o for _, o, _ in l]); p = np.concatenate([p for _, _, p in l]); r = w.bars(t, p[:, 0], p[:, 1])
            for i, j, a, b in zip(I[r].tolist(), J[r].tolist(), *p[r].T.tolist()): self.known[i, t, j] = True; self.held.setdefault((i, t, j), []).append((a, b))
    def barred(self, i, d, R): t = tuple(np.round(d, 4)); return [j for j in R if j != i and self.known.get((i, t, j))]
    def out(self):
        """1. the order"""
        R = set(self.alive) - self.hop; self.order = [[i] for i in sorted(self.hop)]; F = {}; self.d = list(self.d0); self.alt = {}; self.fam = list(self.kin)
        for i in R: F.setdefault(self.fam[i], []).append(i)
        self.block([(i, self.d[i], sorted(R)) for i in R if i not in self.stay]); hint = lambda i: (self.hint[i], i)
        while len(R) > 1:
            best = None
            for k, l in F.items():
                l = [i for i in l if i in R]
                if not l or l[0] in self.stay or self.base in l: continue
                rest = [j for j in R if j not in l] or []
                if rest and not any(self.barred(i, self.d[i], rest) for i in l):
                    h = min(map(hint, l))
                    if best is None or h < best[0]: best = (h, l)
            if best: self.order.append(best[1]); R -= set(best[1]); continue
            go = sorted((i for i in R if i not in self.stay and i != self.base), key=hint)
            if not go: break
            one = next((i for i in go if not self.barred(i, self.d[i], R)), None)          # one of a set may be free when the others are not
            if one is None and self.loose:
                best = None; look = lambda i, c: [x for j in self.barred(i, c, R) for x in self.held[i, tuple(np.round(c, 4)), j]]; few = sorted(go, key=lambda i: (len(look(i, self.d[i])), hint(i)))
                for q in (0, 1):          # along its own way first; other ways only when all of these run into many
                    if q and best[0][0] <= 4: break
                    for i in few[:8] if q else few[:1]:
                        for c in [c for c in AX if c @ self.d[i] < .9] if q else [self.d[i]]:
                            self.block([(i, c, sorted(R))]); H = look(i, c); k = (len(H) + 2 * q, hint(i))
                            if best is None or k < best[0]: best = (k, i, c, H)
                _, one, c, H = best; os.environ.get('TELL') and print('   ', self.names[one], np.round(c, 1).tolist(), len(H), '' if c is self.d[one] else [len(look(one, self.d[one])), *((self.w.P[a]['i'], self.w.P[b]['i']) for a, b in look(one, self.d[one])[:4])], round(time.time() % 10000), [(self.w.P[a]['i'], self.w.P[b]['i']) for a, b in H[::max(1, len(H) // 6)]], flush=True); self.brush += H; self.free |= {x for a, b in H for x in ((a, b), (b, a))}
                if c is not self.d[one]: self.alt.setdefault(one, (self.d[one].copy(), [self.names[j] for j in self.barred(one, self.d[one], R)][:4])); self.d[one] = c
            if one is None:
                for i in go[:max(6, len(go) // 5)]:
                    C = ([] if len(self.items[i]) > 3 else tilts(self.d[i])) + ([-self.d[i]] if self.w.soft[self.items[i][0]] or len(self.items[i]) > 3 else sorted(AX + [-self.d[i]], key=lambda c: -c @ self.d[i])); self.block([(i, c, sorted(R)) for c in C]); f = next((c for c in C if not self.barred(i, c, R)), None)
                    if f is not None:
                        self.alt.setdefault(i, (self.d[i].copy(), [self.names[j] for j in self.barred(i, self.d[i], R)][:4])); self.d[i] = f; one = i; break
            if one is not None: self.order.append([one]); R.remove(one); self.fam[one] = (self.fam[one], one); F.setdefault(self.fam[one], []).append(one); continue
            one = self.squeeze(go, R)
            if one is not None: self.order.append([one]); R.remove(one); self.fam[one] = (self.fam[one], one); F.setdefault(self.fam[one], []).append(one); continue
            one = self.slide(go, R, hint)
            if one is not None: self.order.append([one]); R.remove(one); self.fam[one] = (self.fam[one], one); F.setdefault(self.fam[one], []).append(one); continue
            i = min(go, key=lambda i: (len(self.barred(i, self.d[i], R)), hint(i))); B = self.barred(i, self.d[i], R); near = {j for j in R if j != i and (self.contact(i, j) >= 0 or self.w.slips(self.items[i][:1], self.items[j][:1])[0])}; num = lambda j: re.findall(r'_\d+[ab]?$', self.names[j]); mine = [j for j in B if num(j) == num(i)]; j = max([j for j in mine if j in near] or mine or [j for j in near if num(j) == num(i)] or near or B, key=lambda j: (self.contact(i, j), j in B, -len(self.items[j]))); self.why[i] = [self.names[k] for k in B]; self.join(i, j); R.discard(i)
        self.order.append(sorted(R))
    def squeeze(self, go, R):
        """Nothing is free: a small piece may leave although it is held by one it touches when assembled (a head wider than its hole, a pin in a bore drawn too tight),
        or only brushes another on its way (the line in which they cross stays under 15 mm: a corner of a few mm);
        and, as the last choice before it has to stay, a big one along its recorded way when only its direct neighbours hold it (a skin folded round its frame)."""
        size = lambda i: self.w.dim[self.items[i]].max(); best = None
        for i in go:
            for c in [self.d[i], -self.d[i]] if len(self.items[i]) < 3 else [self.d[i]]:
                self.block([(i, c, sorted(R))]); B = self.barred(i, c, R); t = tuple(np.round(c, 4)); H = [q for j in B for q in self.held.get((i, t, j), [])]; s = [(min(size(i), size(j)), max(size(i), size(j))) for j in B]
                easy = all(a < .045 or a < .12 and a < .35 * b for a, b in s)
                if H and (easy or c is self.d[i]) and len(H) < 60:
                    new = [q for q, x in zip(H, self.w.touch(*zip(*H))[0]) if x < 0]
                    if len(new) > 4 or any(self.w.poke(a, b, c) > .015 for a, b in new): continue
                    k = (len(new) > 0, not easy, sum(a for a, b in s), size(i))
                    if best is None or k < best[0]: best = (k, i, c, H)
        if best is None: return None
        k, i, c, H = best; self.d[i] = c; self.free |= {x for a, b in H for x in ((a, b), (b, a))}; return i
    def slide(self, go, R, hint):
        """Before anything has to stay: what only its direct neighbours hold (drawn a hair too tight on a shaft, in a bore) slides off them; it may brush three others at most."""
        best = None
        for i in go:
            for q, c in enumerate([self.d[i], -self.d[i]]):
                t = tuple(np.round(c, 4)); self.block([(i, c, sorted(R))]); H = [x for j in self.barred(i, c, R) for x in self.held.get((i, t, j), [])]
                if not H: continue
                l = self.w.touch(*zip(*H))[0]; new = [x for x, a in zip(H, l) if a < 0]; k = (len(new) + 2 * q, float(np.maximum(l, 0).sum()) > .5, hint(i))
                if len(new) <= 3 and (best is None or k < best[0]): best = (k, i, c, H, new)
        if best is None: return None
        _, i, c, H, new = best; self.d[i] = c; self.brush += new; self.free |= {x for a, b in H for x in ((a, b), (b, a))}; return i
    def contact(self, i, j):
        """how much they touch when assembled, -1: not at all"""
        a, b = np.meshgrid(self.items[i], self.items[j]); l = self.w.touch(a.ravel(), b.ravel())[0]; return float(np.maximum(l, 0).sum()) if (l >= 0).any() else -1.
    def join(self, i, j):
        """i cannot leave: from now on it is part of j"""
        self.weld[i] = j; self.items[j] = np.array(sorted([*self.items[j], *self.items[i]])); self.alive.discard(i); again = []
        for k in [k for k in self.known if i in (k[0], k[2]) or j in (k[0], k[2])]: del self.known[k]
        self.block([(k, self.d[k], [j]) for k in self.alive if k != j and k not in self.stay]); self.block([(j, self.d[j], sorted(self.alive))])
        if self.reg is not None: self.reg[j] = tuple(np.concatenate([self.reg[j][q], self.reg[i][q]]) for q in (0, 1))
    def parents(self):
        rank = {i: k for k, l in enumerate(self.order) for i in l}; last = len(self.order) - 1; w = self.w; self.par = np.full(self.n, -1); own = {p: i for i in self.alive for p in self.items[i].tolist()}; con = {}
        ids = np.array(sorted(own)); m = np.isin(w.tp[:, 0], ids) & np.isin(w.tp[:, 1], ids)
        for (x, y), l in zip(w.tp[m].tolist(), (w.tl[2, m] + 1e-6).tolist()): i, j = own[x], own[y]; i != j and (con.setdefault(i, {}).__setitem__(j, con.get(i, {}).get(j, 0) + l), con.setdefault(j, {}).__setitem__(i, con.get(j, {}).get(i, 0) + l))
        for i in self.alive:
            if rank[i] == last or i in self.hop: continue
            r = self.ride[i]
            while r in self.weld: r = self.weld[r]
            c = [j for j in con.get(i, {}) if rank[j] > rank[i] and (i, j) not in self.over]
            to = self.over.get((i, 'to'), -1)
            while to in self.weld: to = self.weld[to]
            if to >= 0 and to != i and rank[to] > rank[i]: self.par[i] = to
            elif r >= 0 and r != i and rank[r] > rank[i] and (i, r) not in self.over: self.par[i] = r
            elif c: near = [j for j in c if self.w.P[self.items[j][0]]['g'] == self.w.P[self.items[i][0]]['g']] or c; self.par[i] = min(near, key=lambda j: (rank[j], -con[i][j]))
        self.rank = rank
    def place(self, again=False):
        """2. how far. The second time equal pieces go as far as the farthest of them."""
        w = self.w; g = self.gap; self.len = np.zeros(self.n); self.at = np.zeros((self.n, 3)); done = list(self.order[-1]); L, H = w.L, w.H
        self.most = getattr(self, 'most', {}) if again else {}
        for l in self.order[-2::-1]:
            peer = (self.kin[l[0]], self.par[l[0]] if len(self.items[l[0]]) > 1 else 0)
            lo = 0.; bad = []; R = [j for k in self.order[self.rank[l[0]] + 1:] for j in k]; Y = np.concatenate([self.items[j] for j in R]); far = 0.; todo = []
            for i in l:
                if i in self.hop: continue
                X = self.items[i]; v = self.way(i, self.d[i], R); full = np.linalg.norm(v); box = len(X) == 1 and w.fill[X[0]] > .1
                e = Me.closes(w.M, X, Y, np.zeros((len(Y), 3)), v, .0015, max(.004, g * .4), box, L, H) if self.reg is None else []; lo = max(lo, max((b for a, b in e), default=0) * full)
            D = np.concatenate([np.repeat(self.at[j][None], len(self.items[j]), 0) for j in done]); Yd = np.concatenate([self.items[j] for j in done]); size = np.linalg.norm(H[Yd].max(0) - L[Yd].min(0)) + max(self.span(i) for i in l) * 2 + 1.
            if l[0] in self.hop and self.reg is not None:          # anywhere it fits: where the drawing grows least
                i = l[0]; a, b = self.reg[i][0].min(0), self.reg[i][1].max(0); B0 = np.concatenate([self.reg[j][0] + self.at[j] for j in done]); B1 = np.concatenate([self.reg[j][1] + self.at[j] for j in done]); best = None
                for c in (self.d[i], *AX):
                    x = g
                    for e, f in sorted((p * size * 3, q * size * 3) for p, q in Me.boxgaps(self.reg[i][0], self.reg[i][1], B0, B1, c * size * 3, g)):
                        if e < x + 1e-6 and f > x: x = f + 1e-3
                    k = float(np.linalg.norm(np.maximum(B1.max(0), b + c * x) - np.minimum(B0.min(0), a + c * x)))
                    if best is None or k < best[0] - 1e-3: best = (k, c, x)
                self.d[i] = np.array(best[1], float); self.len[i] = best[2]; self.at[i] = self.d[i] * best[2]; done += l; continue
            for i in l:
                o = self.at[self.par[i]] if self.par[i] >= 0 else np.zeros(3); W = self.d[i] * size * 3; X = self.items[i]
                if self.reg is None: e = Me.closes(w.M, X, Yd, o - D, W, g * .85, max(.004, g * .4), False, L, H)
                else: B = [self.reg[j] for j in done]; e = Me.boxgaps(self.reg[i][0] + o, self.reg[i][1] + o, np.concatenate([b[0] + self.at[j] for b, j in zip(B, done)]), np.concatenate([b[1] + self.at[j] for b, j in zip(B, done)]), W, g)
                bad += [(a * size * 3, b * size * 3) for a, b in e]
            x = max(lo + g, self.most.get(peer, 0) if again else 0)
            for a, b in sorted(bad):
                if a < x + 1e-6 and b > x: x = b + 1e-3
            for i in l: self.len[i] = x; self.at[i] = (self.at[self.par[i]] if self.par[i] >= 0 else 0) + self.d[i] * x
            done += l; self.most[peer] = max(self.most.get(peer, 0), x)
        if not again: self.place(True)
    def span(self, i): X = self.items[i]; return float(np.linalg.norm(self.w.H[X].max(0) - self.w.L[X].min(0)))
    def times(self):
        """3. when. Returns pairs that still collide, for another try."""
        w = self.w; n = self.n; self.hits = {}; item = np.full(w.n, -1); self.a = np.full(n, 1e6); self.b = np.full(n, 1e6 + 1); leg = np.zeros((n, 3)); kids = {}; trouble = []
        for i in self.alive: item[self.items[i]] = i; leg[i] = self.d[i] * self.len[i]; kids.setdefault(self.par[i], []).append(i)
        lo, hi = np.zeros((n + 1, 3)), np.zeros((n + 1, 3)); RL, RH = w.L.copy(), w.H.copy()          # all the room each piece passes through
        for l in self.order[::-1]:
            for i in l:
                if i in self.alive: p = self.par[i]; lo[i] = lo[p] + np.minimum(leg[i], 0); hi[i] = hi[p] + np.maximum(leg[i], 0); RL[self.items[i]] += lo[i]; RH[self.items[i]] += hi[i]
        def sub(i): return [i] + [x for k in kids.get(i, []) for x in sub(k)]
        ref = np.median([self.len[i] for l in self.order[:-1] for i in l] or [1]) or 1; step = min(.12, 3 / len(self.order)); t = 0.; end = 0.; allp = np.concatenate([self.items[i] for i in sorted(self.alive - self.hop)])
        for l in self.order[:-1]:
            if l[0] in self.hop: continue
            mine = np.concatenate([self.items[x] for i in l for x in sub(i)]); rest = np.setdiff1d(allp, mine); dur = np.clip((self.len[l[0]] / ref) ** .5, .7, 1.6); X, Y = np.repeat(mine, len(rest)), np.tile(rest, len(mine)); q = np.all((RL[X] <= RH[Y]) & (RH[X] >= RL[Y]), 1); X, Y = X[q], Y[q]; z = ~w.slips(X, Y); z &= ~np.isin(X * w.n + Y, np.array([a * w.n + b for a, b in self.free], np.int64)); X, Y = X[z], Y[z]; l0, l1, least = w.touch(X, Y)
            if self.loose: X, Y, l0, l1, least = (q[l0 < 0] for q in (X, Y, l0, l1, least))
            r = np.zeros(0, bool); a = t; ok = False; tries = [t + k * .25 for k in range(int(max(0, end - t) / .25) + 1)] + [max(t, end)]; tries = tries if len(tries) < 12 else tries[:6] + tries[6::3] + tries[-1:]
            for a in tries:
                for i in l: self.a[i] = a; self.b[i] = a + dur
                r = Me.clash(w.M, w.n, X, Y, item, self.par, leg, self.a, self.b, a, max(end, a + dur), l0, l1, least, EPS)
                if not r.any(): ok = True; break
                X, Y, l0, l1, least = (np.concatenate([z[r], z[~r]]) for z in (X, Y, l0, l1, least))
            if not ok: self.hits[l[0]] = list(zip(X[:r.sum()].tolist(), Y[:r.sum()].tolist()))
            if not ok: trouble.append((l, [(int(item[x]), int(item[y])) for x, y in {(x, y) for x, y in zip(X[:r.sum()].tolist(), Y[:r.sum()].tolist())}]))
            t = a + step; end = max(end, a + dur)
        for i in self.hop: self.a[i] = 0.; self.b[i] = end or 1.
        self.end = end or 1.; return trouble
    def run(self):
        last = 4 if self.loose else 12
        for k in range(60):
            self.parents(); self.place(); bad = self.times(); self.bad = bad; os.environ.get('TELL') and print(k, len(self.order), round(time.time() % 1000, 1), [(self.names[l[0]], [(self.names[a], self.names[b]) for a, b in p[:2]]) for l, p in bad[:4]], flush=True)
            if not bad: break
            seen = False
            for l, pairs in bad:          # one cure for each step that ran into something
                for x, y in pairs:          # x is carried along or moves itself, y is in the way
                    top = x
                    while top not in l: top = self.par[top]
                    if self.rank[y] < self.rank[l[0]]:          # y left earlier and is parked in the way: let it ride along
                        z = y
                        while self.par[z] >= 0 and self.rank[self.par[z]] < self.rank[l[0]]: z = self.par[z]
                        if (z, 'to') not in self.over and k < last: self.over[z, 'to'] = top; seen = True; break
                    elif x != top and (x, self.par[x]) not in self.over and k < last: self.over.pop((x, 'to'), None); self.over[x, self.par[x]] = 1; seen = True; break
            if not seen and self.loose: H = [(a, b) for l, _ in bad for a, b in self.hits.get(l[0], [])]; self.brush += H; self.free |= {x for a, b in H for x in ((a, b), (b, a))}; continue
            if not seen:          # last way out: it brushes one or two others for a moment, or it stays where it is held
                easy = [h for h in (self.hits.get(l[0], []) for l, _ in bad) if h and (self.w.touch(*zip(*h))[0] < 0).sum() <= 2]
                if easy: H = [x for h in easy for x in h]; self.brush += [x for x, a in zip(H, self.w.touch(*zip(*H))[0]) if a < 0]; self.free |= {x for a, b in H for x in ((a, b), (b, a))}; continue
                for l, pairs in bad[:max(1 + k // 5, len(bad) // 2)]:
                    i = next((x for x in l if x != self.base and x in self.alive), None)
                    if i is None: continue
                    r = self.rank[i]; j = next((y for x, y in pairs if self.rank[y] > r and y in self.alive and y != i), None); j = j if j is not None else self.par[i] if self.par[i] >= 0 and self.par[i] in self.alive else self.order[-1][0]
                    if j == i or j not in self.alive: continue
                    self.over = {k: v for k, v in self.over.items() if i not in k and v != i}; self.why[i] = ['on its way: ' + ', '.join(self.names[y] for x, y in pairs[:2])]; self.join(i, j)
                self.out()
        self.tries = k + 1
    def ways(self):
        """{item: (item it rides on or -1, direction, length, from, to)}; times 0..1. Welded ones: rides on the other, no way of its own."""
        r = {}
        for i in range(self.n):
            j = i
            while j in self.weld: j = self.weld[j]
            if j != i: r[i] = (j, self.d[i], 0., 0., 1.)
            elif self.rank[i] == len(self.order) - 1: r[i] = (-1, self.d[i], 0., 0., 1.)
            else: r[i] = (int(self.par[i]), self.d[i], float(self.len[i]), float(self.a[i] / self.end), float(self.b[i] / self.end))
        return r

SIDE = re.compile(r'(^|_)([fr]?)[lr](?=_|\d|$)'); fam = lambda s: re.sub(r'\d+[ab]?(?=_|$)', '#', SIDE.sub(r'\1\2*', s))
def flat(w, ids, gap=None):
    """A plan for single pieces. Wires are not pulled apart: a bundle that belongs to other pieces moves as one, a loom by itself stays and its plugs and covers come off."""
    P = w.P; wire = [k for k, i in enumerate(ids) if P[i]['g'].startswith('Wiring:')]; loom = len(wire) > .4 * len(ids); lump = [] if loom or len(wire) < 2 else wire; items = ([lump] if lump else []) + [[k] for k in range(len(ids)) if k not in set(lump)]
    lead = [ids[max(l, key=lambda k: w.around[ids[k]])] for l in items]; own = {ids[k]: q for q, l in enumerate(items) for k in l}; top = {}
    for p in P: top[p['s']] = max(top.get(p['s'], 1), p.get('t') or 1)
    mix = len({P[i]['s'] for i in ids}) > 1; hint = [(P[i].get('t') or 99) / (top[P[i]['s']] if mix else 1) for i in lead]; ride = [own.get(w.ID.get(P[i].get('r'), -1), -1) for i in lead]; ride = [-1 if q == k else q for k, q in enumerate(ride)]; l, h = w.L[ids].min(0), w.H[ids].max(0)
    pl = Plan(w, [[ids[k] for k in l] for l in items], [w.off[i] for i in lead], hint, ride, [(fam(P[i]['i']), P[i]['g'], P[i].get('t'), *np.round(np.abs(w.off[i]), 2)) for i in lead], [P[i]['i'] for i in lead], gap or float(np.clip(.05 * np.linalg.norm(h - l), .006, .05)), stay=wire if loom else ()); pl.of = items; return pl
def each(pl):
    """The ways of a flat plan for every piece"""
    W = pl.ways(); first = [l[0] for l in pl.of]; return {k: (first[W[q][0]] if W[q][0] >= 0 else -1, *W[q][1:]) if k == l[0] else (l[0], W[q][1], 0., 0., 1.) for q, l in enumerate(pl.of) for k in l}
