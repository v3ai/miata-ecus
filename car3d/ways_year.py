#!/usr/bin/env python3
"""ways.py for the other model years: the same answers with much less work. pack_years.py calls build().

   What a year has in common with another car is not worked out again:
   - a group, assembly or arrangement with the same pieces is taken from that car's store of ready plans (`near`: folders, only read);
   - inside a plan that has to be made anew, whatever was found out about two pieces (do they touch, does one bar the other's way along this direction) holds as long as both have the same shape.
     These answers are kept in the folder `pairs`, by the shape of the two pieces, for all years together. So only parts that changed are looked at again, against their neighbours.
   The plans themselves are made by apart.py as always; nothing is guessed or carried over by likeness.
   CAR_CORES (3): how many processes or threads work at the same time.
   CAR_OUT=... python3 car3d/ways_year.py same STORE [number]      makes some of the ready plans in STORE again and compares them with what is there; needs the meshes they were made from in CAR_OUT and a parts.json (CAR_PARTS)"""
import concurrent.futures, glob, hashlib, json, os, pickle, subprocess, sys, time
CORES = int(os.environ.get('CAR_CORES', 3)); os.environ.setdefault('NUMBA_NUM_THREADS', str(CORES))
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import apart, mesh as Me, ways
from apart import EPS, SOFT, World

def mix(x):
    """uint64 -> uint64, well stirred"""
    with np.errstate(over='ignore'):
        x = (np.asarray(x, np.uint64) + np.uint64(0x9E3779B97F4A7C15)); x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9); x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB); return x ^ (x >> np.uint64(31))
def number(*x): return np.uint64(int.from_bytes(hashlib.sha1(b'|'.join(x)).digest()[:8], 'little'))

class Pairs:
    """What is known about pieces and pairs of pieces, by their shape. Each kind: sorted keys and a value for each."""
    def __init__(self, folder):
        self.f = folder; self.old = {}; self.new = {}
        if folder: os.makedirs(folder, exist_ok=True); [self.old.__setitem__(os.path.basename(f)[:-4], None) for f in glob.glob(folder + '/*.npz') if '.' not in os.path.basename(f)[:-4]]
    def table(self, kind):
        if kind not in self.old: return None
        if self.old[kind] is None: z = np.load(f'{self.f}/{kind}.npz'); self.old[kind] = z['k'], z['v']
        return self.old[kind]
    def ask(self, kind, key, work, shape=(), dtype=float):
        """key: one number for each question; work(q) answers the questions q (indices) that are new"""
        r = np.zeros((len(key), *shape), dtype); todo = np.ones(len(key), bool)
        for t in (self.table(kind), *self.new.get(kind, [])):
            if t is None or not len(t[0]) or not todo.any(): continue
            q = np.minimum(np.searchsorted(t[0], key), len(t[0]) - 1); hit = todo & (t[0][q] == key); r[hit] = t[1][q[hit]]; todo &= ~hit
        q = np.where(todo)[0]
        if len(q):
            r[q] = work(q); o = np.argsort(key[q]); l = self.new.setdefault(kind, []); l.append((key[q][o], r[q][o]))
            if len(l) > 40: self.new[kind] = [self.join(l)]
        return r
    @staticmethod
    def join(l): k = np.concatenate([a for a, _ in l]); v = np.concatenate([b for _, b in l]); k, i = np.unique(k, return_index=True); return k, v[i]
    def save(self, part=None):
        """part: a helper leaves its finds beside the table; without it everything is put together"""
        if not self.f: return
        for kind, l in self.new.items(): k, v = self.join(l); np.savez(f'{self.f}/{kind}.{part or os.getpid()}.tmp.npz', k=k, v=v); os.replace(f'{self.f}/{kind}.{part or os.getpid()}.tmp.npz', f'{self.f}/{kind}.{part or os.getpid()}.npz')
        self.new = {}
        if part: return
        for kind in {os.path.basename(f).split('.')[0] for f in glob.glob(self.f + '/*.*.npz')}:
            P = [f for f in glob.glob(f'{self.f}/{kind}.*.npz') if '.tmp.' not in f]; l = [(z['k'], z['v']) for z in map(np.load, [f for f in [f'{self.f}/{kind}.npz'] if os.path.exists(f)] + P)]; k, v = self.join(l); t = f'{self.f}/{kind}.{os.getpid()}.tmp.npz'; np.savez(t, k=k, v=v); os.replace(t, f'{self.f}/{kind}.npz'); [os.remove(f) for f in P]; self.old[kind] = k, v

class Known(World):
    """apart.World that asks Pairs first. The sums are the same ones."""
    pairs = Pairs(None)
    def __init__(self, parts, systems, meshes):
        self.shape = np.array([number(np.asarray(V).tobytes(), np.asarray(F).tobytes(), str(np.asarray(V).dtype).encode()) for V, F in meshes], np.uint64)
        P = self.pairs; ask = self.pair; n = len(parts); real = Me.crossing, Me.seams, Me.snug
        def crossing(M, E, ids, eps):
            root = M[5][:len(E)]; L, H = M[1][root] + E, M[2][root] + E; o = ids[np.argsort(L[ids, 0], kind='stable')]; p = np.array(Me._near(L, H, o), np.int64).reshape(-1, 2)
            return p[P.ask('cross', ask(p[:, 0], p[:, 1]), lambda q: Me._hits(M, p[q, 0], p[q, 1], E, eps), (), bool)]
        def seams(M, A, B, E, most):          # a number from n on is the thinner twin of piece number - n
            thin = 'thin' if len(A) and A.max() >= n else 'full'; return P.ask('seam', ask(A % n, B % n, thin), lambda q: real[1](M, A[q], B[q], E, most[q]))
        def snug(M, A, B, gap, fine): return P.ask('snug', ask(A, B, repr((gap, fine))), lambda q: real[2](M, A[q], B[q], gap, fine), (), bool)
        Me.crossing, Me.seams, Me.snug = crossing, seams, snug
        try: super().__init__(parts, systems, meshes)
        finally: Me.crossing, Me.seams, Me.snug = real
    def pair(self, A, B, what=''): s = self.shape; return mix(mix(s[A] ^ number(what.encode())) ^ s[B])
    def bars(self, t, A, B):
        A, B = np.asarray(A), np.asarray(B); key = A * self.n + B; K, V = self.seen.get(t, (np.zeros(0, np.int64), np.zeros(0, bool))); todo = np.unique(key[~np.isin(key, K)])
        if len(todo):
            a, b = todo // self.n, todo % self.n
            def work(q): self.shy = True; W = self.seen.pop(t, None); r = World.bars(self, t, a[q], b[q]); self.seen.pop(t); self.shy = False; W is not None and self.seen.__setitem__(t, W); return r
            r = self.pairs.ask('bars', self.pair(a, b, repr(tuple(float(x) + 0. for x in t))), work, (), bool)
            K = np.concatenate([K, todo]); V = np.concatenate([V, r & ~self.slips(a, b)]); o = np.argsort(K); K, V = K[o], V[o]; self.seen[t] = (K, V)
        return V[np.searchsorted(K, key)]
    shy = False
    def slips(self, A, B): return np.zeros(len(np.atleast_1d(A)), bool) if self.shy else World.slips(self, A, B)          # what may slip off goes by the names, not by the shape: not remembered

class Store(ways.Store):
    """Ready plans of this car, and to read only: those of the others"""
    near = ()
    def find(self, what, ids):
        f = self.file(what, ids); return next((x for x in (f, *(f'{d}/{os.path.basename(f)}' for d in self.near)) if os.path.exists(x)), None)
    def get(self, what, ids, make):
        f = self.find(what, ids)
        if f and os.path.dirname(f) != self.f: self.used.add(os.path.basename(f)); return pickle.load(open(f, 'rb'))
        return super().get(what, ids, make)

def crew(w, sets, store, n, say):
    """ways.crew with CORES helpers that also hand back what they found out about pairs"""
    f = store.f; T = [t for t in ways.Sides(w, store).tasks(sets) if len(t) > 1 and not all(w.P[i]['g'].startswith('Wiring:') for i in t) and not store.find('flat', t)]; w.pairs.save()
    if len(T) < 2: return
    say(f'  {len(T)} plans to work out ({sum(map(len, T))} pieces)'); M = w.M
    for k, a in enumerate(M): np.save(f'{f}/M{k}.npy', a)
    w.M = None; seen, w.seen = w.seen, {}; pickle.dump((w, store.marks, T), open(f + '/crew.pkl', 'wb')); w.M = M; w.seen = seen
    for x in glob.glob(f + '/*.job'): os.remove(x)
    P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'work', f, w.pairs.f or ''], env={**os.environ, 'NUMBA_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'}) for _ in range(min(CORES, len(T)))]; bad = [p.wait() for p in P]
    for x in [*glob.glob(f + '/*.job'), *glob.glob(f + '/M?.npy'), f + '/crew.pkl']: os.remove(x)
    if any(bad): say('  a helper stopped; the rest is done here')
    w.pairs.save()

def helper(f, pairs):
    import ways_year as Y          # the same classes as in the file of the others
    w, marks, T = pickle.load(open(f + '/crew.pkl', 'rb')); w.M = tuple(np.load(f'{f}/M{k}.npy', mmap_mode='c') for k in range(6)); w.M = tuple(np.ndarray(a.shape, a.dtype, a) for a in w.M); store = ways.Store(f, marks); Y.Known.pairs = Y.Pairs(pairs)
    for k, t in enumerate(T):
        try: os.close(os.open(f'{f}/{k}.job', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        z = time.time(); _, n = ways.inner(w, t, store, ''); print(f'    {w.P[t[0]]["i"]} and {len(t) - 1} others: {time.time() - z:.0f} s, {len(n["weld"])} stay with a neighbour' + (f', {n["bad"]} BAD' if n['bad'] else ''), flush=True)
    Y.Known.pairs.save(f'h{os.getpid()}')

def is_open(x): import solid; f, V, F = x; r = solid.is_open(V, F, *solid.look(V, F)); t = f'{f}.{os.getpid()}'; pickle.dump(r, open(t, 'wb')); os.replace(t, f)
def meshes(parts, systems, O):
    M = {}
    for s in systems: m, _ = Me.load(f"{O}/{s['k']}.glb"); M.update({k: v[:2] for k, v in m.items()})
    A = [M.get(p['i'], (np.zeros((3, 3)), np.array([[0, 1, 2]]))) for p in parts]; return A, [[p['i'], p.get('o'), p.get('t'), p.get('r'), p['g'], hashlib.sha1(V.tobytes() + F.tobytes()).hexdigest()] for p, (V, F) in zip(parts, A)]

def build(parts, systems, O, to, work, near=(), pairs=None, say=print):
    """As ways.build. near: stores of ready plans of other cars; pairs: the folder for what is known about pairs"""
    t = time.time(); os.makedirs(work, exist_ok=True); code = hashlib.sha1(b''.join(open(f'{D}/{f}', 'rb').read() for f in ('apart.py', 'mesh.py'))).hexdigest()[:8]
    Store.near = tuple(d for d in near if os.path.isdir(d) and os.path.realpath(d) != os.path.realpath(work)); import ways_year as Y; K = Y.Known; K.pairs = Y.Pairs(pairs and f'{pairs}/{code}')
    A, marks = meshes(parts, systems, O); s = Store(work, marks); todo = [(s.file('open', [k]), *A[k]) for k in range(len(A)) if not s.find('open', [k])]
    if len(todo) > 20:
        with concurrent.futures.ProcessPoolExecutor(CORES) as E: list(E.map(is_open, todo, chunksize=4))
    say(f'  {len(todo)} pieces looked at for being closed; {time.time() - t:.0f} s'); real = ways.World, ways.Store, ways.crew; ways.World, ways.Store, ways.crew = K, Store, crew
    try: return ways.build(parts, systems, O, to, work, say)
    finally: ways.World, ways.Store, ways.crew = real; K.pairs.save()

if __name__ == '__main__':
    if sys.argv[1] == 'work': helper(*sys.argv[2:4]); sys.exit()
    P = json.load(open(os.environ.get('CAR_PARTS') or D + '/../viewer/car/parts.json')); A, marks = meshes(P['parts'], P['systems'], os.environ['CAR_OUT']); keep = [k for k, p in enumerate(P['parts']) if not p['i'].startswith(('op_', 'at_'))]
    import ways_year as Y; Y.Known.pairs = Y.Pairs(os.environ.get('CAR_PAIRS')); w = Y.Known([P['parts'][k] for k in keep], P['systems'], [A[k] for k in keep]); w.pairs.save(); s = ways.Store(sys.argv[2], [marks[k] for k in keep]); S = ways.Sort(w); T = [t for t in ways.Sides(w, s).tasks([np.where(S.to == k)[0].tolist() for k in range(len(S.unit))]) if os.path.exists(s.file('flat', t)) and not all(w.P[i]['g'].startswith('Wiring:') for i in t)]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 12; good = 0; T = T[::max(1, len(T) // n)][:n]
    for t in T:
        z = time.time(); old, a = s.get('flat', t, None); new, b = ways.inner(w, t, ways.Store(None, s.marks), ''); same = json.dumps([old, a], default=lambda x: np.asarray(x).tolist()) == json.dumps([new, b], default=lambda x: np.asarray(x).tolist()); good += same; print(f"{w.P[t[0]]['i']} and {len(t) - 1} others: {'same' if same else 'DIFFERENT'}, {time.time() - z:.0f} s", flush=True)
    Y.Known.pairs.save(); print(f'{good} of {len(T)} the same')
