/* Checks the currents drawn on our 1996-97 board (viewer/board_*.js):  node scripts/test_board_flow.mjs
   For each state of the car: Kirchhoff's current law at every net, part and point of the copper, connected paths, the way of the
   electrons, and the on-times of injectors and coils against the simulator (viewer/electrical.js). */
import {readFileSync} from 'node:fs';
import {newCar, step, wave} from '../viewer/electrical.js?v=2';
import {readCopper} from '../viewer/board_copper.js?v=1';
import * as B from '../viewer/board_circuit.js?v=1';
import {CopperFlow, Markers, VIEWS, shareOf, SENSE, ends, follow, LEAST} from '../viewer/board_currents.js?v=1';

let bad = 0; const ok = (c, what) => { if (!c) bad++; console.log((c ? 'ok    ' : 'FAIL  ') + what); };
const near = (x, lo, hi, what) => ok(x >= lo && x <= hi, `${what}: ${+x.toPrecision(4)} (${lo} to ${hi})`);
const load = f => JSON.parse(readFileSync(new URL('../viewer/' + f, import.meta.url)));
const cu = readCopper(load('n9697_flow.json')), rows = load('n9697_parts.json').parts, c = B.buildCircuit(cu, rows), flow = new CopperFlow(c);
const run = (s, sec) => { for (let t = 0; t < sec; t += .05) step(s, .05); return s; };

/* ---- the copper is the board's: same nets, same pins as the viewer's own list, every net in one piece */
{
  const T = load('n9697_traces.json'), a = new Set(), b = new Set(); for (const r in T.parts) for (const n in T.parts[r]) { const q = T.parts[r][n]; for (let i = 0; i < q.length; i += 3) a.add(`${r}.${q[i]} ${T.nets[n].n}`); } for (const p of cu.pads) b.add(`${p.ref}.${p.no} ${cu.nets[p.net].name}`);
  ok(a.size === b.size && [...a].every(x => b.has(x)), `${a.size} pins on the same nets as in n9697_traces.json`);
  const up = Int32Array.from(cu.X, (_, i) => i), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }; for (let e = 0; e < cu.a.length; e++) up[root(cu.a[e])] = root(cu.b[e]);
  ok(cu.nets.every(n => new Set(n.pads.map(p => root(p.node))).size <= 1), 'every net is one piece of copper'); ok([...cu.a].every((x, e) => cu.N[x] === cu.N[cu.b[e]]), 'no copper joins two nets');
  ok([...cu.a].every((x, e) => cu.kind[e] === 1 || cu.L[x] === cu.L[cu.b[e]] || cu.kind[e] === 2), 'only vias change the layer');
}
for (const e of c.E) for (const [t, n] of [[e.ta, e.a], [e.tb, e.b]]) if (t >= 0 && c.terms[t].pads.some(p => cu.nets[p.net].name !== n || p.ref !== e.ref)) ok(false, `${e.id} is on the wrong pin`);
const pulls = rows.filter(r => /^(R|RN|FB|L|F)\d/.test(r.ref)); ok(pulls.every(r => c.E.some(e => e.ref === r.ref && e.r > 0)), `${pulls.length} resistors, coils and fuses are in the circuit with a value`);

/* ---- the states */
const warm = () => { const s = newCar('ours'); Object.assign(s, {clt: 85, key: 'on', clutch: true}); run(s, 1); s.key = 'start'; for (let k = 0; !s.running && k < 80; k++) step(s, .05); Object.assign(s, {key: 'on', clutch: false}); return run(s, 14); };
const STATES = {
  'key off': () => run(newCar('ours'), 1), 'key on, pump priming': () => run(Object.assign(newCar('ours'), {key: 'on'}), 1), 'key on, waiting': () => run(Object.assign(newCar('ours'), {key: 'on'}), 7),
  cranking: () => { const s = run(Object.assign(newCar('ours'), {key: 'on'}), 1); Object.assign(s, {key: 'start', clutch: true}); return run(s, .35); },
  idle: warm, 'idle, fans and A/C': () => run(Object.assign(warm(), {ac: true, blower: 2}), 2), '3000 rpm': () => run(Object.assign(warm(), {throttle: 29}), 4), 'full throttle': () => run(Object.assign(warm(), {throttle: 82}), 4),
  'driving in third': () => { const s = warm(); Object.assign(s, {gear: '1', park: false, throttle: 60}); run(s, 3); s.gear = '3'; s.throttle = 40; return run(s, 3); },
  'knock sensor, 3000 rpm': () => run(Object.assign(warm(), {throttle: 29}), 4), 'laptop on USB, key off': () => run(newCar('ours'), 1),
};
const worstNet = I => { const s = {}; for (const e of c.E) { s[e.a] = (s[e.a] || 0) - I[e.n]; s[e.b] = (s[e.b] || 0) + I[e.n]; } return Math.max(...Object.values(s).map(Math.abs)); };
function copper(I, what) {
  flow.set(I); const node = new Float64Array(cu.X.length), pad = {}; let w = 0, wp = 0;
  for (let e = 0; e < cu.a.length; e++) { node[cu.a[e]] -= flow.edge[e]; node[cu.b[e]] += flow.edge[e]; }
  const part = {}; for (const f of flow.f) if (f?.lead && flow.done[f.net.i]) f.leads.forEach(([, n], k) => { node[n + f.net.first] += f.lead[k]; const p = flow.of[f.net.i].flatMap(t => t.pads)[k]; part[p.ref] = (part[p.ref] || 0) + f.lead[k]; });
  for (const x of node) w = Math.max(w, Math.abs(x)); for (const r in part) wp = Math.max(wp, Math.abs(part[r]));
  // every lit piece hangs together with a pin that feeds it
  let loose = 0, lit = 0; const on = e => Math.abs(flow.edge[e]) >= LEAST; const up = new Map(), root = i => { while (up.has(i) && up.get(i) !== i) i = up.get(i); return i; };
  for (let e = 0; e < cu.a.length; e++) if (Math.abs(flow.edge[e]) >= LEAST / 100) { if (on(e)) lit++; const a = root(cu.a[e]), b = root(cu.b[e]); if (!up.has(a)) up.set(a, a); if (!up.has(b)) up.set(b, b); up.set(a, b); }
  const fed = new Set(); for (const f of flow.f) if (f?.lead && flow.done[f.net.i]) f.leads.forEach(([, n], k) => { if (Math.abs(f.lead[k]) > LEAST / 100) fed.add(root(n + f.net.first)); }); for (let e = 0; e < cu.a.length; e++) if (on(e) && !fed.has(root(cu.a[e]))) loose++;
  ok(w < 2e-7 && wp < 5e-7 && !loose, `${what}: balance at every point of the copper (worst ${(w * 1e9).toFixed(1)} nA) and in every part (${(wp * 1e9).toFixed(1)} nA), ${lit} lit pieces, ${loose} loose`);
}
const V = n => c.v[c.at[n]], I = id => c.i[c.byId[id].n];
for (const name in STATES) {
  console.log('\n' + name); const s = STATES[name](), op = B.operating(s, {usb: /USB/.test(name), knock: /knock/.test(name)}), ev = B.events(op), a = B.average(c, op, ev), copy = {i: a.i, v: a.v};
  ok(worstNet(a.i) < 2e-7, `average: currents balance at every net (worst ${(worstNet(a.i) * 1e9).toFixed(1)} nA)`); copper(a.i, 'average');
  let w = 0, r = 0; const T = op.rpm ? 120 / op.rpm : .02; for (let k = 0; k < 400; k++) { const t = k / 400 * T * .99999; B.at(c, op, ev, t * op.rpm * 6, t); w = Math.max(w, worstNet(c.i)); r = Math.max(r, c.rounds); } ok(w < 3e-7 && r < 60, `400 moments of a cycle: balance at every net (worst ${(w * 1e9).toFixed(1)} nA, at most ${r} rounds)`);
  B.at(c, op, ev, 312, .0021); copper(c.i, 'one moment');
  for (const [v] of VIEWS) if (v !== 'all' && v !== 'power') { const q = shareOf(c, v, a.i), x = {}; for (const e of c.E) { x[e.a] = (x[e.a] || 0) - q[e.n]; x[e.b] = (x[e.b] || 0) + q[e.n]; } const worst = Object.entries(x).filter(([n]) => !n.startsWith('X:')).reduce((m, y) => Math.abs(y[1]) > Math.abs(m[1]) ? y : m, ['', 0]); if (Math.abs(worst[1]) > 5e-7) ok(false, `the share of "${v}" does not balance at ${worst[0]}: ${worst[1]}`); }
  if (op.alive) { near(copy.v[c.at['+5V']], op.mr ? 4.95 : 4.4, 5.05, '5 V supply'); near(copy.v[c.at['+3V3']], 3.25, 3.32, '3.3 V supply'); }
  if (name === 'key off') ok(a.i.every(x => Math.abs(x) < 1e-7), 'no current anywhere');
  if (op.mr) { const own = a.i[c.byId.D7.n] + (op.heat ? a.i[c.byId.F201.n] : 0); near(own, .06, 1.4, 'the board itself takes, A'); if (!op.heat) near(own / s.i.ecu, .15, 1.2, 'against the simulator’s estimate for the ECU, ratio'); }
  if (!op.rpm) continue;
  /* on-times, read off the circuit's pin voltages, against the simulator */
  const time = (pin, on) => { let sum = 0, n = 0, was = on(wave(op.w, pin, 719.95, 0)); const N = 14400; for (let k = 0; k < N; k++) { const d = k / 20; const x = on(wave(op.w, pin, d, 0)); sum += x; if (x && !was) n++; was = x; } return [sum / N * 720 / (op.rpm * .006), n]; };
  const mine = (net, on) => { let sum = 0, n = 0; const list = ev[net]; for (const [x, y] of list) { const m = B.inputs(op, ev, {deg: ((x + y) / 2 + 720) % 720, iac: 1, htr: 1, can: 0, esr: 0, vss: 0, led: 0, kn: 0}); B.solveBoard(c, m); if (on()) { sum += y - x; n++; } B.solveBoard(c, B.inputs(op, ev, {deg: (y + .02) % 720, iac: 1, htr: 1, can: 0, esr: 0, vss: 0, led: 0, kn: 0})); if (on()) n += 100; } return [sum / (op.rpm * .006), n]; };
  const fine = Math.max(.02, 3 / 20 / (op.rpm * .006)); let far = 0, shots = 0; for (const n of [1, 2, 3, 4]) { const [t, k] = time(['4U', '4V', '4W', '4X'][n - 1], x => x < 1), [m, j] = mine('inj' + n, () => V('OUT_INJ' + n) < 1); far = Math.max(far, Math.abs(t - m)); if (j !== k) far = 99; shots = m / Math.max(1, j); }
  ok(far < fine, `injectors: pins low as long as in the simulator (within ${(far * 1000).toFixed(0)} µs), ${shots.toFixed(2)} ms a shot`); if (s.pw && ev.inj1[0][1] - ev.inj1[0][0] < 720) near(shots / s.pw, .99, 1.01, 'one shot against the simulator’s ' + s.pw.toFixed(2) + ' ms, ratio');
  far = 0; for (const n of [1, 2]) { const [t, k] = time(['4N', '4R'][n - 1], x => x > 2), [m, j] = mine('ign' + n, () => V('OUT_IGN' + n) > 2); far = Math.max(far, Math.abs(t - m)); if (j !== k) far = 99; near(m / j / s.dwell, .98, 1.02, `coil ${n} charges as long as the simulator says (${s.dwell.toFixed(2)} ms), ratio`); } ok(far < fine, `coils: within ${(far * 1000).toFixed(0)} µs`);
  /* the average currents of the loads against the simulator's */
  const inj = a.i[c.byId['car.inj1'].n]; near(inj / s.i.inj1, .5, 1.05, `injector 1 takes ${(inj * 1000).toFixed(0)} mA on average, against the simulator (which leaves out its coil's slowness), ratio`);
  if (s.i.cfanrc > .01) near(a.i[c.byId['car.fan'].n] / s.i.cfanrc, .97, 1.03, 'fan relay coil against the simulator, ratio'); near(a.i[c.byId['car.fp'].n] / s.i.pumprc, .97, 1.03, 'pump relay coil against the simulator, ratio');
  /* switch-off: the injector's current goes on through the diode and the clamp to the battery pin */
  const [x, y] = ev.inj1[0]; if (y - x < 700) { const after = y + .05 * op.rpm * .006; B.solveBoard(c, B.inputs(op, ev, {deg: (after + 720) % 720, iac: 0, htr: 1, can: 0, esr: 0, vss: 0, led: 0, kn: 0})); near(V('OUT_INJ1') - V('VBAT_IN'), 15.2, 17.9, 'just after switching off, pin 4U above the battery, V'); ok(Math.abs(I('D42') - I('car.inj1')) < 1e-6 && Math.abs(I('D46') - I('car.inj1')) < 1e-6 && Math.abs(I('Q1.OUT_INJ1')) < 1e-6, `the coil’s ${(I('car.inj1') * 1000).toFixed(0)} mA run through D42 and D46, none through Q1`); }
  if (name === 'idle') { const way = follow(c, a.i, cu.by['+3V3'].i, -1).map(e => e.ref).join(' '); ok(way.endsWith('D7 F1 L1 U2 L2 U4'), 'the 3.3 V comes by ' + way); ok(ends(c, a.i, cu.by.OUT_INJ1.i).length === 3, 'three parts carry injector 1’s current: plug, Q1 and D42'); }
}

/* ---- electrons run exactly the other way */
{
  console.log('\nmarkers'); const s = warm(), op = B.operating(s), a = B.average(c, op, B.events(op)); flow.set(a.i);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, m = new Markers(flow, 1500, rnd); let wrong = 0, moved = 0, crossed = 0;
  for (const mode of ['conventional', 'electron']) { m.setSense(SENSE[mode]); m.update(a.i, () => true, {density: .6}); const x = SENSE[mode];
    for (let k = 0; k < 300; k++) { const was = Array.from({length: m.n}, (_, i) => [m.kind[i], m.id[i], m.dir[i], m.life[i]]); m.step(1 / 60);
      for (let i = 0; i < m.n; i++) { moved++; if (Math.sign(m.flowOf(i)) !== m.dir[i] * x) wrong++; const q = was[i]; if (!q || q[3] !== m.life[i] || q[0] === m.kind[i] && q[1] === m.id[i]) continue; if (m.kind[i] !== q[0]) crossed++; if (!q[0] && !m.kind[i] && cu.N[cu.a[q[1]]] !== cu.N[cu.a[m.id[i]]]) crossed++; } } }
  ok(!wrong && moved > 1e5, `${moved} marker steps: with the current as conventional current, against it as electrons (${wrong} wrong)`); ok(crossed > 100, `${crossed} times a marker passed through a part`);
  const p = Array.from({length: 50}, (_, i) => [m.id[i], m.dir[i], m.u[i]]); m.setSense(1); ok(p.every(([id, d, u], i) => m.id[i] === id && m.dir[i] === -d && Math.abs(m.u[i] - 1 + u) < 1e-6), 'switching turns every marker round where it is'); 
}
/* ---- a probe on one track or pin gives what the copper solution gives */
{ const s = warm(), op = B.operating(s), a = B.average(c, op, B.events(op)); flow.set(a.i); let w = 0; for (const n of ['OUT_INJ1', '+5V', 'VBAT_IN', '+3V3']) { const net = cu.by[n], e = net.edges.reduce((x, y) => Math.abs(flow.edge[y]) > Math.abs(flow.edge[x]) ? y : x), want = flow.edge[e], got = flow.probe(net.i, {edge: e}).reduce((x, [t, k]) => x + k * flow.inj[t.i], 0); w = Math.max(w, Math.abs(got / want - 1)); } ok(w < 1e-4, `probe on a track agrees with the full solution (${w.toExponential(1)})`); }
console.log(bad ? `\n${bad} FAILED` : '\nall passed'); process.exit(bad ? 1 : 0);
