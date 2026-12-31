/* The copper of our board as a network of resistors: which share of a net's current takes which track, via and pour.
   No page code in here: board_flow.js draws it, scripts/test_board_flow.mjs checks it. The network itself comes from the
   board file (scripts/board_flow_net.py). Every net is solved exactly: Kirchhoff's current law at every node, Ohm's law
   in every piece of copper, by factoring the net's conductance matrix once and reusing it for every new set of currents. */

const RHO = 1.72e-5;                       // copper, ohm mm at 20 °C
const PLATE = .02;                         // copper in a via's wall, mm (JLCPCB: 18 to 20 µm average)
export const KIND = {track: 0, via: 1, tap: 2, cell: 3, lead: 4};

/** Reads <prefix>flow.json. Nodes: x, y (1/100 mm), layer. Edges: a, b, kind, width (1/100 mm), conductance (siemens). */
export function readCopper(d) {
  const total = d.nets.at(-1)[1] + d.nets.at(-1)[2], pads = [];
  for (const ref in d.pads) { const q = d.pads[ref]; for (let i = 0; i < q.length; i += 3) pads.push({ref, no: String(q[i]), net: q[i + 1], node: q[i + 2]}); }
  const nx = [], ny = [], nl = [], net = []; const X = new Float32Array(total), Y = new Float32Array(total), L = new Uint8Array(total), N = new Int16Array(total);
  let k = 0; const ea = [], eb = [], ek = [], ew = [], eg = [];
  const edge = (a, b, kind, w, r) => { ea.push(a); eb.push(b); ek.push(kind); ew.push(w); eg.push(1 / Math.max(r, 2e-6)); };
  d.nets.forEach(([, first, count, named], n) => { for (let i = 0; i < named; i++, k += 3) { X[first + i] = d.node[k]; Y[first + i] = d.node[k + 1]; L[first + i] = d.node[k + 2]; } N.fill(n, first, first + count); });
  const next = d.nets.map(([, first, , named]) => first + named);
  for (const [n, l, x, y, p, w, mask, right, down] of d.grid) {
    const id = new Int32Array(mask.length).fill(-1), sheet = RHO / (d.t[l] / 1000);
    for (let i = 0; i < mask.length; i++) if (mask[i] === '#') { const q = next[n]++; id[i] = q; X[q] = x + i % w * p; Y[q] = y + Math.floor(i / w) * p; L[q] = l; }
    for (let i = 0; i < mask.length; i++) { if (id[i] < 0) continue;
      if (right[i] !== '0') edge(id[i], id[i + 1], KIND.cell, p, sheet * 35 / parseInt(right[i], 36)); if (down[i] !== '0') edge(id[i], id[i + w], KIND.cell, p, sheet * 35 / parseInt(down[i], 36)); }
  }
  for (let i = 0; i < d.track.length; i += 3) { const [a, b, w] = [d.track[i], d.track[i + 1], d.track[i + 2]]; edge(a, b, KIND.track, w, RHO * Math.max(1, Math.hypot(X[a] - X[b], Y[a] - Y[b])) / w / (d.t[L[a]] / 1000)); }
  for (let i = 0; i < d.via.length; i += 3) { const [a, b, w] = [d.via[i], d.via[i + 1], d.via[i + 2]]; edge(a, b, KIND.via, w, RHO * (d.h[L[b]] - d.h[L[a]]) / 100 / (Math.PI * w / 100 * PLATE)); }
  for (let i = 0; i < d.tap.length; i += 3) edge(d.tap[i], d.tap[i + 1], KIND.tap, 25, d.tap[i + 2] / 1e5);
  const nets = d.nets.map(([name, first, count, , big], i) => ({i, name, first, count, big: !!big, edges: [], pads: pads.filter(p => p.net === i)}));
  for (let i = 0; i < ea.length; i++) nets[N[ea[i]]].edges.push(i);
  return {X, Y, L, N, a: Int32Array.from(ea), b: Int32Array.from(eb), kind: Uint8Array.from(ek), w: Float32Array.from(ew), g: Float64Array.from(eg), nets, pads, by: Object.fromEntries(nets.map(n => [n.name, n])), depth: d.h};
}

/* Elimination order: cut the net in two along its longer side, number the cut last, and so on. Keeps the factor of a large pour small. */
function dissect(cu, ids, adj) {
  const order = [], side = new Int8Array(ids.length).fill(-1);
  const go = list => {
    if (list.length <= 24) { list.sort((p, q) => adj[p].length - adj[q].length); order.push(...list); return; }
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const i of list) { const x = cu.X[ids[i]], y = cu.Y[ids[i]]; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const C = x1 - x0 > y1 - y0 ? cu.X : cu.Y; list.sort((p, q) => C[ids[p]] - C[ids[q]] || p - q); const m = list.length >> 1, cut = C[ids[list[m]]];
    let lo = list.filter(i => C[ids[i]] < cut), hi = list.filter(i => C[ids[i]] >= cut); if (!lo.length) { lo = list.slice(0, m); hi = list.slice(m); }
    for (const i of lo) side[i] = 0; for (const i of hi) side[i] = 1;
    const rest = [], sep = []; for (const i of lo) (adj[i].some(j => side[j] === 1) ? sep : rest).push(i);
    for (const i of list) side[i] = -1;
    if (sep.length > list.length * .6) { order.push(...list); return; }
    go(rest); go(hi); order.push(...sep);
  };
  go(ids.map((_, i) => i)); return order;
}

/** Factors one net (LDL'). terms: the terminals current enters or leaves by, each [[pad node, ohm], ...]; they become nodes of their own. */
export function factorNet(cu, net, terms) {
  const n0 = net.count, n = n0 + terms.length, ids = Array.from({length: n0}, (_, i) => net.first + i), adj = Array.from({length: n}, () => []), G = Array.from({length: n}, () => []);
  const join = (i, j, g) => { adj[i].push(j); adj[j].push(i); G[i].push(g); G[j].push(g); };
  for (const e of net.edges) if (cu.a[e] !== cu.b[e]) join(cu.a[e] - net.first, cu.b[e] - net.first, cu.g[e]);
  const leads = []; terms.forEach((t, k) => { ids.push(t[0][0]); for (const [node, r] of t) { join(n0 + k, node - net.first, 1 / r); leads.push([n0 + k, node - net.first, 1 / r]); } });
  const order = dissect(cu, ids, adj), pos = new Int32Array(n); order.forEach((i, k) => { pos[i] = k; });
  // up-looking LDL', after Davis; the last node is the zero of the net's voltages
  const par = new Int32Array(n).fill(-1), flag = new Int32Array(n).fill(-1), cnt = new Int32Array(n);
  for (let k = 0; k < n; k++) { flag[k] = k; for (const j of adj[order[k]]) { let i = pos[j]; if (i < k) for (; flag[i] !== k; i = par[i]) { if (par[i] < 0) par[i] = k; cnt[i]++; flag[i] = k; } } }
  const Lp = new Int32Array(n + 1); for (let k = 0; k < n; k++) Lp[k + 1] = Lp[k] + cnt[k];
  const Li = new Int32Array(Lp[n]), Lx = new Float64Array(Lp[n]), D = new Float64Array(n), y = new Float64Array(n), pat = new Int32Array(n); flag.fill(-1); cnt.fill(0);
  for (let k = 0; k < n; k++) {
    const o = order[k]; let top = n, d = k === n - 1 ? 1 : 0; flag[k] = k; y[k] = 0;
    for (let q = 0; q < adj[o].length; q++) { const g = G[o][q]; d += g; let i = pos[adj[o][q]]; if (i > k) continue; y[i] -= g; let len = 0; const path = []; for (; flag[i] !== k; i = par[i]) { path[len++] = i; flag[i] = k; } while (len > 0) pat[--top] = path[--len]; }
    for (; top < n; top++) { const i = pat[top], yi = y[i]; y[i] = 0; const end = Lp[i] + cnt[i]; for (let p = Lp[i]; p < end; p++) y[Li[p]] -= Lx[p] * yi; const l = yi / D[i]; d -= l * yi; Li[end] = k; Lx[end] = l; cnt[i]++; }
    D[k] = d;
  }
  return {net, n0, n, terms, leads, order, Lp, Li, Lx, D, x: new Float64Array(n)};
}
/** Voltages (relative) for currents pushed into the terminals. The currents have to add up to zero. */
export function solveNet(f, cur) {
  const {n, n0, order, Lp, Li, Lx, D, x} = f; for (let k = 0; k < n; k++) x[k] = order[k] >= n0 ? cur[order[k] - n0] : 0;
  for (let k = 0; k < n; k++) { const v = x[k]; if (v) for (let p = Lp[k]; p < Lp[k + 1]; p++) x[Li[p]] -= Lx[p] * v; }
  for (let k = 0; k < n; k++) x[k] /= D[k];
  for (let k = n - 1; k >= 0; k--) { let v = x[k]; for (let p = Lp[k]; p < Lp[k + 1]; p++) v -= Lx[p] * x[Li[p]]; x[k] = v; }
  const v = f.v ||= new Float64Array(n); for (let k = 0; k < n; k++) v[order[k]] = x[k]; return v;
}
/** Current in every edge of the net, from its a to its b, written into out (indexed by edge). Pad leads go to f.lead. */
export function currents(cu, f, cur, out) {
  const v = solveNet(f, cur), o = f.net.first; for (const e of f.net.edges) out[e] = (v[cu.a[e] - o] - v[cu.b[e] - o]) * cu.g[e];
  f.lead = f.leads.map(([t, node, g]) => (v[t] - v[node]) * g); return v;
}
