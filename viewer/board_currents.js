/* Joins the circuit (board_circuit.js: how much current goes from pin to pin) and the copper (board_copper.js: which way it takes),
   and moves the markers along it. No page code in here, so scripts/test_board_flow.mjs can check all of it. */
import {factorNet, currents, solveNet} from './board_copper.js?v=1';
import {injections} from './board_circuit.js?v=2';

/** +1: markers move with the conventional current, -1: with the electrons, exactly the other way. */
export const SENSE = {conventional: 1, electron: -1};

/* ---------------------------------------------------------------- copper currents for a set of part currents */
export class CopperFlow {
  constructor(c) {
    this.c = c; this.cu = c.cu; this.edge = new Float64Array(c.cu.a.length); this.inj = new Float64Array(c.terms.length); this.f = []; this.done = [];
    this.of = c.cu.nets.map(() => []); for (const t of c.terms) this.of[t.net].push(t);
  }
  factor(n) {
    if (this.f[n]) return this.f[n]; const terms = this.of[n]; if (terms.length < 2) return null;
    // a pin's solder joint: 1 milliohm; a wire of the car's ground: 10 milliohm (estimate), so the ground pins share evenly
    return this.f[n] = factorNet(this.cu, this.cu.nets[n], terms.map(t => t.pads.map(p => [p.node, t.ref === 'J201' && t.pads.length > 1 ? .01 : .001])));
  }
  /** I: current of every element. nets: which to solve (all). */
  set(I, nets = null) {
    injections(this.c, I, this.inj);
    for (let n = 0; n < this.of.length; n++) {
      if (nets && !nets(n)) continue; const list = this.of[n]; if (list.length < 2) continue; let big = 0; const cur = list.map(t => { const x = this.inj[t.i]; big = Math.max(big, Math.abs(x)); return x; });
      if (big < 2e-8) { if (this.done[n]) for (const e of this.cu.nets[n].edges) this.edge[e] = 0; if (this.f[n]) this.f[n].lead = null; this.done[n] = 0; continue; }
      currents(this.cu, this.factor(n), cur, this.edge); this.done[n] = 1;
    }
    return this;
  }
  /** Which share of each terminal's current runs through one edge (a to b), or one pad lead (into the copper): [[terminal, factor], ...] */
  probe(n, {edge = -1, pad = null}) {
    const f = this.factor(n); if (!f) return []; const b = new Float64Array(f.terms.length), o = f.net.first, e = edge; let i, j, g;
    if (pad) { const k = f.leads.findIndex(([, node]) => node === pad.node - o); if (k < 0) return []; [i, j, g] = f.leads[k]; } else { i = this.cu.a[e] - o; j = this.cu.b[e] - o; g = this.cu.g[e]; }
    // the matrix is symmetric: one solve with the current pushed in at i and out at j gives every terminal's factor
    const v = solveNode(f, i, j, g); return this.of[n].map((t, k) => [t, v[f.n0 + k]]).filter(x => Math.abs(x[1]) > 1e-9);
  }
}
function solveNode(f, i, j, g) { const {n, order, x} = f, keep = f.n0, rhs = new Float64Array(n); rhs[i] = g; rhs[j] = -g; const terms = f.n0; f.n0 = 0; const v = Float64Array.from(solveNet(f, rhs)); f.n0 = keep; f.v = null; return v; }

/* ---------------------------------------------------------------- views by function: the parts that do the job, and the share of the supply they take */
const has = (...r) => { const q = new RegExp('^(' + r.join('|') + ')$'); return e => q.test(e.id); };
export const VIEWS = [
  ['all', 'Everything', null],
  ['power', 'Power supply', null],
  ['inj', 'Injection', has('car\\.inj\\d', 'Q[1-4]\\..*', 'D4[2-9]', 'RN5\\..*', 'RN7\\..*', 'U11\\.INJ.*', 'U1\\.INJ.*')],
  ['ign', 'Ignition', has('car\\.ign\\d', '.*IGN\\d.*', 'R1[5-8]', 'D3[1-4]', 'R14[4-7]', 'RN1\\..*', 'U[67]\\.q')],
  ['out', 'Idle valve, relays, lamps', has('car\\.(iac|fp|fan|fan2|ac|cel|tach)', 'Q(5|6|7|8|9|1[0-2])\\..*', 'D201', 'RN[2368]\\..*', 'U11\\.(IACV|VVT|BOOST|ALT).*', 'U12\\..*', 'U1\\.(IACV|VVT|MAINRLY|AC|FAN|CEL|TACH|LS7|FP|DRV_EN_N).*', 'R160', 'R237', 'R71')],
  ['sens', 'Sensors', has('car\\.(cam\\d|tps\\d|clt|iat|maf|o2r|vss|acsw|cl|knock)', 'R(1[1-4]|2[789]|3\\d|4\\d|50|6[1-9]|70|13[89]|140|220|221|222|235|236)', 'D(13|19|22|24|26|27|35|36|37|38)(\\..)?', 'C4[45]', 'U14\\.q', 'U202\\..*', 'U8\\..*')],
  ['wbo', 'Wideband', has('car\\.(htr|trim|cell|nernst)', 'U10[1235]\\..*', 'Q101\\..*', 'R1[0-3]\\d', 'C102', 'F2', 'D40', 'D41', 'D30.*', 'D10[23]', 'RN10\\.[23]')],
  ['bus', 'USB and CAN', has('car\\.(usb|cc|dp|dm)', 'U106\\..*', 'U10\\..*', 'R201', 'R20[23]', 'D10', 'U1\\.dp', 'U1\\.CAN.*', 'U102\\.WB_CAN.*')],
  ['cpu', 'Processor', has('U1\\.(q|a|LED.*|rst)', 'RN9\\..*', 'D[1-5]', 'RN10\\.1', 'FB1', 'R14[123]')],
];
VIEWS.forEach(v => { if (v[0] === 'wbo') { const f = v[2]; v[2] = e => f(e) && !['D13', 'R138', 'R139'].includes(e.ref); } });
const RAILS = /^(VBAT_IN|\+12V.*|BUCK_SW|\+5V|\+3V3A?|V5_EXT|V5_SENS|WB_VDDA|GND|HTR_GND|HTR_PWR|USB_VBUS)$/;
/* who feeds a supply net, nearest the loads first: [net, element, +1 if the element's b end is the net] */
const FEED = [['HTR_GND', 'NT201', -1], ['HTR_PWR', 'F201', 1], ['WB_VDDA', 'U103.out', 1], ['+3V3A', 'FB1', 1], ['V5_SENS', 'FB2', 1], ['V5_EXT', 'U14.out', 1], ['+3V3', 'U4.out', 1], ['+5V', 'L2', 1], ['+12V_F', 'L1', 1], ['+12V', 'F1', 1], ['+12V_IN', 'D7', 1], ['VBAT_IN', 'car.4B', 1]];
/** The currents of one function: its own parts, plus the part of every supply's current that they take. Kirchhoff's law still holds everywhere on the board. */
export function shareOf(c, view, I, out = new Float64Array(I.length)) {
  const mine = VIEWS.find(v => v[0] === view)?.[2]; if (!mine || Math.abs(I[c.byId['U2.sw'].n]) < 1e-6 && I[c.byId.D10.n] > 1e-6) { out.set(I); return out; }      // on USB power alone: everything, the supply runs another way
  out.fill(0); const m = (c.mine ||= {})[view] ||= c.E.filter(mine).map(e => e.n); for (const k of m) out[k] = I[k];
  const bal = net => { let s = 0; for (const e of c.E) { if (e.a === net) s += out[e.n]; if (e.b === net) s -= out[e.n]; } return s; };      // what the net's other parts draw
  for (const [net, id, dir] of FEED) { const e = c.byId[id]; if (!m.includes(e.n)) out[e.n] = 0; const x = bal(net); if (Math.abs(x) < 1e-12) continue; if (!m.includes(e.n)) out[e.n] = x * dir;
    if (id === 'L2') { const a = c.byId['U2.sw'], b = c.byId.D9, sum = I[a.n] + I[b.n], k = sum > 1e-9 ? x / sum : 0; out[a.n] = I[a.n] * k; out[b.n] = I[b.n] * k; } }
  const g = c.byId['car.gnd']; out[g.n] = 0; let s = 0; for (const e of c.E) if (e.car && e.n !== g.n) { if (e.b === 'X:G' || e.b.startsWith('X:')) s += out[e.n]; if (e.a.startsWith('X:')) s -= out[e.n]; }
  out[g.n] = -s; return out;
}
export const netShown = (c, view, n) => view !== 'power' || RAILS.test(c.cu.nets[n].name);

/* ---------------------------------------------------------------- how strongly a current is drawn */
/** 0 at 1 µA or less, 1 at 10 A: one seventh for every tenfold. */
export const strength = i => { i = Math.abs(i); return i <= 1e-6 ? 0 : Math.min(1, (Math.log10(i) + 6) / 7); };
export const LEAST = 1e-6;
/** Marker speed on the drawing, mm/s. */
export const speed = i => 5 + 35 * strength(i);

/* ---------------------------------------------------------------- markers: each one walks along the copper, chooses its way at every fork by the current, and crosses parts */
export class Markers {
  constructor(flow, max = 2600, random = Math.random) {
    const c = flow.c, cu = flow.cu; Object.assign(this, {flow, c, cu, max, random, n: 0, sense: 1});
    const deg = new Int32Array(cu.X.length + 1); for (let e = 0; e < cu.a.length; e++) { deg[cu.a[e] + 1]++; deg[cu.b[e] + 1]++; } for (let i = 0; i < cu.X.length; i++) deg[i + 1] += deg[i];
    this.start = deg; const fill = deg.slice(), adj = this.adj = new Int32Array(cu.a.length * 2); for (let e = 0; e < cu.a.length; e++) { adj[fill[cu.a[e]]++] = e; adj[fill[cu.b[e]]++] = e; }
    this.padTerm = new Map(); c.terms.forEach(t => t.pads.forEach((p, k) => { const l = this.padTerm.get(p.node) || []; l.push([t, k]); this.padTerm.set(p.node, l); }));
    this.elems = c.terms.map(() => []); for (const e of c.E) { if (e.ta >= 0) this.elems[e.ta].push([e, 1]); if (e.tb >= 0) this.elems[e.tb].push([e, -1]); }
    this.mid = c.terms.map(t => [t.pads.reduce((s, p) => s + cu.X[p.node], 0) / t.pads.length, t.pads.reduce((s, p) => s + cu.Y[p.node], 0) / t.pads.length]);
    // kind 0: on edge id; 1: inside a part, element id. from and to are nodes, or terminals inside a part. u: 0 to 1 along the way
    this.kind = new Uint8Array(max); this.id = new Int32Array(max); this.dir = new Int8Array(max); this.u = new Float32Array(max); this.age = new Float32Array(max); this.life = new Float32Array(max); this.jx = new Float32Array(max); this.jy = new Float32Array(max); this.kx = new Float32Array(max); this.ky = new Float32Array(max);
    this.cum = new Float64Array(cu.a.length + c.E.length); this.pick = new Int32Array(cu.a.length + c.E.length); this.np = 0; this.total = 0; this.I = new Float64Array(c.E.length); this.len = new Float32Array(cu.a.length);
    for (let e = 0; e < cu.a.length; e++) this.len[e] = Math.hypot(cu.X[cu.a[e]] - cu.X[cu.b[e]], cu.Y[cu.a[e]] - cu.Y[cu.b[e]]) / 100;
  }
  /** After new currents: where markers may be, and how many. shown: which nets are drawn; density: markers per mm at full strength. */
  update(I, shown = () => true, {density = .5, viaMm = 0, plane = .25} = {}) {
    const {cu, c, cum, pick, flow} = this; this.I.set(I); let s = 0, k = 0; this.viaMm = viaMm;
    for (const n of cu.nets) { if (!shown(n.i) || !flow.done[n.i]) continue;
      for (const e of n.edges) { const i = Math.abs(flow.edge[e]); if (i < LEAST || cu.kind[e] === 2) continue; const cell = cu.kind[e] === 3, L = cu.kind[e] === 1 ? viaMm : this.len[e]; if (!L) continue; s += L * strength(i) * (cell ? plane * strength(i) : 1); cum[k] = s; pick[k++] = e; } }
    for (const e of c.E) { if (!e.ref || e.car || Math.abs(I[e.n]) < LEAST) continue; const net = cu.by[e.a].i; if (!shown(net) && !shown(cu.by[e.b].i)) continue; s += this.span(e) * strength(I[e.n]); cum[k] = s; pick[k++] = -1 - e.n; }
    this.np = k; this.total = s; this.want = Math.min(this.max, Math.round(s * density)); this.shown = shown;
  }
  span(e) { if (e.ta < 0 || e.tb < 0) return 4; const p = this.mid[e.ta], q = this.mid[e.tb]; return Math.max(1, Math.hypot(p[0] - q[0], p[1] - q[1]) / 100); }
  flowOf(i) { return (this.kind[i] ? this.I[this.id[i]] : this.flow.edge[this.id[i]]); }
  place(i, age) {
    if (!this.np) return false; const r = this.random() * this.total; let lo = 0, hi = this.np - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (this.cum[m] < r) lo = m + 1; else hi = m; }
    const p = this.pick[lo]; this.kind[i] = p < 0 ? 1 : 0; this.id[i] = p < 0 ? -1 - p : p; const f = this.flowOf(i) * this.sense; this.dir[i] = f >= 0 ? 1 : -1; this.u[i] = this.random(); this.life[i] = 1.6 + 2.4 * this.random(); this.age[i] = age ?? 0; this.jitter(i); this.jx[i] = this.kx[i]; this.jy[i] = this.ky[i]; this.jitter(i); return true;
  }
  jitter(i) { this.kx[i] = this.random() - .5; this.ky[i] = this.random() - .5; }
  /** Turns every marker round: conventional current and electrons are the same picture run in opposite directions. */
  setSense(x) { if (x === this.sense) return; this.sense = x; for (let i = 0; i < this.n; i++) { this.dir[i] = -this.dir[i]; this.u[i] = 1 - this.u[i]; [this.jx[i], this.kx[i]] = [this.kx[i], this.jx[i]]; [this.jy[i], this.ky[i]] = [this.ky[i], this.jy[i]]; } }
  drop(i) { const l = --this.n; if (i !== l) for (const a of ['kind', 'id', 'dir', 'u', 'age', 'life', 'jx', 'jy', 'kx', 'ky']) this[a][i] = this[a][l]; }
  /** Moves all markers by dt seconds of drawing time. */
  step(dt) {
    while (this.n < this.want) { if (!this.place(this.n, this.n < this.want * .5 ? this.random() * 1.5 : 0)) break; this.n++; }
    if (this.n > this.want * 1.15 + 5) for (let k = Math.ceil((this.n - this.want) * .2); k-- > 0;) this.drop(Math.floor(this.random() * this.n));
    for (let i = 0; i < this.n; i++) {
      this.age[i] += dt; let f = this.flowOf(i), left = dt;
      if (Math.abs(f) < LEAST || this.age[i] > this.life[i]) { if (!this.place(i)) this.drop(i--); continue; }
      if (f * this.sense * this.dir[i] < 0) { this.dir[i] = -this.dir[i]; this.u[i] = 1 - this.u[i]; }           // the current has turned round
      let gone = false;
      for (let hop = 0; hop < 12 && left > 0; hop++) {
        const e = this.id[i], v = speed(this.flowOf(i)), L = this.kind[i] ? this.span(this.c.E[e]) : this.cu.kind[e] === 1 ? this.viaMm : this.cu.kind[e] === 2 ? 0 : this.len[e], need = (1 - this.u[i]) * L / v;
        if (need > left) { this.u[i] += left * v / L; left = 0; break; } left -= need; if (!this.next(i)) { gone = true; break; }
      }
      if (gone && !this.place(i)) this.drop(i--);
    }
  }
  /** At the end of a piece: the next one, drawn by lot in proportion to the currents that leave this point. */
  next(i) {
    const {cu, c, flow} = this, x = this.sense, id = this.id[i], d = this.dir[i]; let node = -1;
    if (this.kind[i]) { const e = c.E[id], t = d > 0 ? e.tb : e.ta; if (t < 0) return false; node = this.byLead(c.terms[t], -1); if (node < 0) return false; }
    else node = d > 0 ? cu.b[id] : cu.a[id];
    let sum = 0, pe = -1, pd = 0, pk = 0; const take = (w, e, dir, kind) => { if (w <= LEAST * .01) return; sum += w; if (this.random() * sum < w) { pe = e; pd = dir; pk = kind; } };
    for (let q = this.start[node]; q < this.start[node + 1]; q++) { const e = this.adj[q], s = cu.a[e] === node ? 1 : -1; take(flow.edge[e] * s * x, e, s, 0); }
    const at = this.padTerm.get(node); if (at) for (const [t, k] of at) { const l = this.lead(t, k) * -x; if (l <= LEAST * .01) continue; let all = 0; for (const [e, s] of this.elems[t.i]) all += Math.max(0, this.I[e.n] * s * x); if (!all) continue; for (const [e, s] of this.elems[t.i]) if (this.I[e.n] * s * x > 0) take(l * this.I[e.n] * s * x / all, e.n, s, 1); }
    if (pe < 0) return false; this.kind[i] = pk; this.id[i] = pe; this.dir[i] = pd; this.u[i] = 0; this.jx[i] = this.kx[i]; this.jy[i] = this.ky[i]; this.jitter(i); return true;
  }
  lead(t, k) { const f = this.flow.f[t.net]; if (!f?.lead) return 0; let q = t.lead0; if (q === undefined) { q = 0; for (const o of this.flow.of[t.net]) { o.lead0 = q; q += o.pads.length; } q = t.lead0; } return f.lead[q + k]; }
  byLead(t) { let sum = 0, node = -1; t.pads.forEach((p, k) => { const w = this.lead(t, k) * this.sense; if (w > 0) { sum += w; if (this.random() * sum < w) node = p.node; } }); return node; }
}

/* ---------------------------------------------------------------- where a net's current comes from and goes to */
/** The terminals of net n, strongest first: {t, i} with i positive where current enters the net (conventional). */
export function ends(c, I, n) { const inj = injections(c, I); return c.terms.filter(t => t.net === n && Math.abs(inj[t.i]) > 5e-8).map(t => ({t, i: inj[t.i]})).sort((a, b) => Math.abs(b.i) - Math.abs(a.i)); }
/** Follows the strongest current from net n back to where it enters the board (way -1) or on to where it leaves it (way 1): elements in order. */
export function follow(c, I, n, way) {
  const out = [], seen = new Set([n]); let net = c.cu.nets[n].name;
  for (let k = 0; k < 14; k++) { let best = null, w = 1e-7, to = '';
    for (const e of c.E) { const i = I[e.n], from = i >= 0 ? e.a : e.b, dest = i >= 0 ? e.b : e.a; if ((way > 0 ? from : dest) !== net || Math.abs(i) < w) continue; const x = way > 0 ? dest : from; if (way < 0 && x === 'GND') continue; if (!x.startsWith('X:') && seen.has(c.cu.by[x].i)) continue; w = Math.abs(i); best = e; to = x; }
    if (!best) break; out.push(best); if (to === 'GND' || to.startsWith('X:') || best.car) break; seen.add(c.cu.by[to].i); net = to; }
  return way < 0 ? out.reverse() : out;
}
