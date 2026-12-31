/* Taking the car apart. car3d/ways.py has worked out beforehand which way each piece goes, how far, when, and on what it rides, so that nothing runs through anything; here the ways are only added up.
   car/apart.json: dirs [[x, y, z]…] in car coordinates; asm [[key, name]…], the assemblies (a door, the engine); unit [[key, assembly]…], what they open into; of: the unit of each piece;
   plans: for each unit how its pieces come off, rows of six: piece, the piece it rides on (-1 none), direction, millimetres, from and to in thousandths of the unit's time;
   scopes {car, engine, gearbox, an assembly's key, 'system/Group'}: how the units get away from each other: nodes, rows of five: the node it rides on, direction, millimetres, from, to; at: the node of each unit (-1 stays, -2 is not in it); hop: nodes that are out of sight between `from` and `to` (wiring: it is taken away first and laid down when the others are done);
   inside: [from, to] of the units' own plans; still: units that stay whole; ids: the pieces, where they are not simply all of these units. */
export class Apart {
  constructor(doc, n) {
    Object.assign(this, doc); this.n = n; this.dirs = doc.dirs.map(d => [d[0], d[2], -d[1]]); this.made = {}; this.units = this.unit.map(() => []); this.members = this.asm.map(() => []); this.of.forEach((u, i) => { this.units[u].push(i); this.members[this.unit[u][1]].push(i); }); this.names = new Map(this.unit.map(([k], u) => [k, u]));
    const sets = this.unit.map(([k], u) => [k, this.units[u]]); for (const [k, s] of Object.entries(this.scopes)) if (!['car', 'engine', 'gearbox'].includes(k)) sets.push([k, s.ids || this.of.map((u, i) => s.at[u] !== -2 ? i : -1).filter(i => i >= 0)]); this.sets = sets.map(([k, l]) => [k, new Set(l)]).sort((a, b) => a[1].size - b[1].size);
  }
  /** Which plan fits the pieces shown? The smallest unit, group or assembly that holds them all, else a view of the page. */
  scope(only, view) { if (!only) return this.scopes[view] ? view : 'car'; const l = [...only]; for (const [k, s] of this.sets) if (s.size >= l.length && l.every(i => s.has(i))) return k; return 'car'; }
  /** The assembly a piece belongs to: its pieces. */
  assembly(i) { return this.members[this.unit[this.of[i]][1]]; }
  /** One list of steps, each knows the one it rides on; `node`: the last step of each piece. */
  make(k) {
    if (this.made[k]) return this.made[k]; const N = [], node = new Int32Array(this.n).fill(-1), s = this.scopes[k], put = (p, d, l, f, t) => { const q = this.dirs[d]; return N.push([p, q[0] * l / 1000, q[1] * l / 1000, q[2] * l / 1000, f, t]) - 1; };
    const plan = (r, from, to, up) => { const by = new Map(), own = new Map(), go = i => { if (own.has(i)) return own.get(i); const q = by.get(i); own.set(i, up); const p = r[q + 1] < 0 ? up : go(r[q + 1]), n = r[q + 3] ? put(p, r[q + 2], r[q + 3], from + (to - from) * r[q + 4] / 1000, from + (to - from) * r[q + 5] / 1000) : p; own.set(i, n); return n; }; for (let q = 0; q < r.length; q += 6) by.set(r[q], q); for (const i of by.keys()) node[i] = go(i); };
    if (!s) plan(this.plans[this.names.get(k)], 0, 1, -1); else { const still = new Set(s.still); for (let q = 0; q < s.nodes.length; q += 5) put(s.nodes[q], s.nodes[q + 1], s.nodes[q + 2], s.nodes[q + 3] / 1000, s.nodes[q + 4] / 1000); s.at.forEach((a, u) => { if (a === -2) return; for (const i of this.units[u]) node[i] = a; if (!still.has(u)) plan(this.plans[u], s.inside[0], s.inside[1], a); }); }
    const m = N.length, o = {par: new Int32Array(m), leg: new Float32Array(m * 3), a: new Float32Array(m), b: new Float32Array(m), at: new Float32Array(m * 3), done: new Uint8Array(m), hop: new Uint8Array(m), node}; s?.hop.forEach(q => { o.hop[q] = 1; }); N.forEach(([p, x, y, z, a, b], q) => { o.par[q] = p; o.leg.set([x, y, z], q * 3); o.a[q] = a; o.b[q] = b; }); return this.made[k] = o;
  }
  /** Where every piece stands at t = 0..1, in the drawing's coordinates: calls put(piece, x, y, z, out of sight). */
  run(k, t, put) {
    const {par, leg, a, b, at, node, done, hop} = this.make(k), m = par.length, away = new Uint8Array(m); done.fill(0);
    const go = q => { if (done[q]) return; done[q] = 1; const p = par[q]; if (p >= 0) go(p); let f = (t - a[q]) / (b[q] - a[q] || 1); f = f < 0 ? 0 : f > 1 ? 1 : f; if (hop[q]) { away[q] = f > 0 && f < 1; f = f < 1 ? 0 : 1; } if (p >= 0 && away[p]) away[q] = 1; for (let c = 0; c < 3; c++) at[q * 3 + c] = leg[q * 3 + c] * f + (p >= 0 ? at[p * 3 + c] : 0); };
    for (let q = 0; q < m; q++) go(q); for (let i = 0; i < this.n; i++) { const q = node[i]; if (q < 0) put(i, 0, 0, 0); else put(i, at[q * 3], at[q * 3 + 1], at[q * 3 + 2], away[q]); }
  }
}
