/* The circuit on our 1996-97 board, solved for one moment: every resistor, diode, transistor and chip output between its real nets,
   fed by the car simulator (electrical.js). No page code in here: board_flow.js draws it, scripts/test_board_flow.mjs checks it.

   Resistor values and nets: the board file. Switch resistances, clamp voltage, supply currents of the chips: their data sheets,
   typical values. est:true marks what neither gives: loads and sensors of the car that Mazda does not specify, how much the
   processors take, how often the CAN bus talks. Left out: the charging of small capacitors (a few microseconds after each edge)
   and the 2.3 MHz ripple of the 5 V converter, which is shown as its average. */
import {wave} from './electrical.js?v=3';

const num = v => { const m = /^([\d.]+)\s*([kM]?)/.exec(v.replace(/^4x/, '')); return m ? +m[1] * ({k: 1e3, M: 1e6}[m[2]] || 1) : NaN; };
export const INJ = {R: 14, L: .014}, IAC = {R: 11.5, L: .012, hz: 300}, HTR = {R: 8, hz: 400}, ESR_HZ = 3000;      // L, the heater's 8 ohm and its 400 Hz, 3 kHz: estimates
const VZ = 16.3, RZ = .3, SCHOTTKY = .33;               // 1.5SMC16A (15.2 to 16.8 V), SS36
const VCL = VZ + SCHOTTKY, FREE = .4;                  // what drives an injector's, an idle valve's current back down, V above the battery
const GMIN = 1e-10;
// every element has the same fields: the solver then runs several times faster
const BLANK = {id: '', ref: null, a: '', b: '', n: 0, na: 0, nb: 0, ta: -1, tb: -1, r: 0, sw: '', hi: '', lo: '', ron: 0, buck: 0, can: 0, diode: null, zener: 0, out: 0, gain: 0, set: null, rail: '', other: null, draw: undefined, alive: 0, ac: null, src: '', rs: 0, usb: 0, coil: '', flag: '', ohm: null, off: 0, pa: null, pb: null, body: 0, car: 0, est: 0, small: 0, note: '', name: ''};

/** parts: the rows of n9697_parts.json; cu: readCopper(). */
export function buildCircuit(cu, parts) {
  const value = Object.fromEntries(parts.map(p => [p.ref, p.value])), pinNet = {};
  for (const p of cu.pads) (pinNet[p.ref] ||= {})[p.no] = cu.nets[p.net].name;
  const E = [], byId = {}, nodes = [], at = {GND: -1};
  const node = n => { if (!(n in at)) { at[n] = nodes.length; nodes.push(n); } return at[n]; };
  cu.nets.forEach(n => node(n.name));
  /* one path for current through a part, from net a to net b. pa, pb: only these pins of the part, if it has several on that net */
  const el = (id, ref, a, b, o = {}) => { if (byId[id]) throw new Error('twice ' + id); const e = {...BLANK, id, ref, a, b, n: E.length, na: node(a), nb: node(b), ...o}; E.push(e); byId[id] = e; return e; };
  const res = (id, ref, a, b, r, o) => el(id, ref, a, b, {r, ...o});

  for (const p of parts) {
    const r = p.ref, N = pinNet[r]; if (!N) continue;
    if (/^R\d/.test(r)) res(r, r, N[1], N[2], num(p.value));
    else if (/^RN/.test(r)) { for (const [i, j] of [[1, 8], [2, 7], [3, 6], [4, 5]]) if (N[i] && N[j]) res(`${r}.${i}`, r, N[i], N[j], num(p.value), {pa: [String(i)], pb: [String(j)]}); }
    else if (/^FB/.test(r)) res(r, r, N[1], N[2], .09);
    else if (r === 'L1' || r === 'L2') res(r, r, N[1], N[2], r === 'L1' ? .029 : .067);
    else if (/^F\d/.test(r)) res(r, r, N[1], N[2], {F1: .12, F2: 1.6, F201: .015, F204: .12}[r]);
    else if (/^D\d/.test(r) && r !== 'D9') {              // pin 1 or 3 is the cathode; the current runs from the other end
      const v = p.value, D = v === 'BAT54C' ? [.3, 2] : v === 'SS36' || v === 'SS34' ? [SCHOTTKY, .06] : v === 'B5819W' ? [.28, .25] : v === 'GREEN' ? [2, 20] : v === 'BLUE' ? [2.8, 20] : v === 'YELLOW' ? [1.95, 15] : v === 'RED' ? [1.85, 15] : null;
      if (v === 'BAT54C') for (const i of [1, 2]) { if (N[i]) el(`${r}.${i}`, r, N[i], N[3], {diode: D, pa: [String(i)]}); }
      else if (D) el(r, r, N[2], N[1], {diode: D});
      else el(r, r, N[1], N[2], {diode: v === '1.5SMC16A' ? [VZ, RZ] : [36, .5], zener: 1});
    }
  }
  res('NT201', 'NT201', 'HTR_GND', 'GND', .0005);
  /* protected low-side switches: drain to source when on, and the little their input takes */
  const fet = (ref, gate, out, ron, ig, o = {}) => { el(`${ref}.${out}`, ref, out, 'GND', {sw: gate, ron, ...o}); res(`${ref}.${gate}`, ref, gate, 'GND', 5 / ig, {pa: o.pg, pb: o.pb, small: 1}); };
  const OUTS = ['INJ1', 'INJ2', 'INJ3', 'INJ4', 'IACV', 'VVT', 'BOOST', 'ALT']; OUTS.forEach((k, i) => fet('Q' + (i + 1), k + '_IN', 'OUT_' + k, .06, 1e-4));
  for (const [q, g1, o1, g2, o2] of [['Q10', 'MAINRLY_G', 'OUT_MAINRLY', 'AC_G', 'OUT_AC'], ['Q11', 'FAN_G', 'OUT_FAN', 'CEL_G', 'OUT_CEL'], ['Q12', 'TACH_G', 'OUT_TACH', 'LS7_G', 'OUT_LS7'], ['Q16', 'IGN1_SNK', 'OUT_IGN1', 'IGN2_SNK', 'OUT_IGN2'], ['Q17', 'IGN3_SNK', 'OUT_IGN3', 'IGN4_SNK', 'OUT_IGN4']]) { fet(q, g1, o1, .2, 5e-5, {pb: ['1']}); fet(q, g2, o2, .2, 5e-5, {pb: ['3']}); }
  fet('Q9', 'FP_G', 'OUT_FP', .2, 5e-5);
  el('Q101.LSU_HTR_N', 'Q101', 'LSU_HTR_N', 'HTR_GND', {sw: 'WB_HTR_G', ron: .035}); res('Q101.in', 'Q101', 'WB_HTR_G', 'HTR_GND', 33000, {small: 1});

  /* a chip's digital output: pulled up to its supply or down to ground */
  const logic = (ref, out, vdd, r, o) => { el(`${ref}.${out}+`, ref, vdd, out, {hi: out, ron: r, ...o}); el(`${ref}.${out}-`, ref, out, 'GND', {lo: out, ron: r, ...o}); };
  for (const k of [...OUTS, 'MAINRLY', 'AC', 'FAN', 'CEL', 'TACH', 'LS7', 'FP']) logic('U1', k + '_CTL', '+3V3', 40);
  for (const n of [1, 2, 3, 4]) { logic('U1', `IGN${n}_CTL`, '+3V3', 40); logic(n < 3 ? 'U6' : 'U7', `IGN${n}_DRV`, '+5V', 7); logic('U13', `IGN${n}_SNK`, '+5V', 35); }
  logic('U1', 'DRV_EN_N', '+3V3', 40); for (const k of ['RUN', 'COMM', 'WARN', 'ERR']) logic('U1', 'LED_' + k, '+3V3', 40);
  for (const k of OUTS) logic('U11', k + '_DRV', '+5V', 35); for (const k of ['MAINRLY', 'AC', 'FAN', 'TACH', 'LS7', 'FP']) logic('U12', k + '_G', '+5V', 35);
  for (const k of ['WB_HTR_PWM', 'WB_ESR_49', 'WB_LED_G', 'WB_LED_B']) logic('U102', k, '+3V3', 40);

  for (const [m, x, k] of [['U102', 'U106', 'WB_CAN_'], ['U1', 'U10', 'CAN_']]) { logic(m, k + 'TX', '+3V3', 40); logic(x, k + 'RX', '+3V3', 40); } res('U1.rst', 'U1', '+3V3', 'NRST', 40000); res('U102.rst', 'U102', '+3V3', 'WB_NRST', 40000);
  /* supplies. A regulator passes on what its output needs; the converter takes less current than it gives, at a higher voltage */
  el('U2.sw', 'U2', '+12V_F', 'BUCK_SW', {buck: 1, note: 'average of the switched current'}); el('D9', 'D9', 'GND', 'BUCK_SW', {buck: 2, note: 'average: it carries the coil current while U2 is off'});
  el('U2.body', 'U2', 'BUCK_SW', '+12V_F', {diode: [.6, .1], body: 1}); el('U2.rt', 'U2', '+12V_F', 'BUCK_RT', {out: 1, gain: .01, set: () => .5}); el('U2.q', 'U2', '+12V_F', 'GND', {draw: 4e-5, alive: 12});
  el('U4.out', 'U4', '+5V', '+3V3', {out: 1, gain: 100, set: V => Math.max(0, Math.min(3.3, V('+5V') - .1))}); el('U4.q', 'U4', '+5V', 'GND', {draw: .005});
  el('U14.out', 'U14', '+12V', 'V5_EXT', {out: 1, gain: 5, set: V => Math.max(0, Math.min(V('+5V'), V('+12V') - .15))}); el('U14.q', 'U14', '+12V', 'GND', {draw: 5e-5});
  el('U103.out', 'U103', '+5V', 'WB_VDDA', {out: 1, gain: 5, set: V => Math.max(0, Math.min(3.3, V('+5V')))}); el('U103.q', 'U103', '+5V', 'GND', {draw: 4.2e-5});
  /* what the chips take for themselves */
  const draw = (ref, vdd, i, o) => el(ref + '.q', ref, vdd, 'GND', {draw: i, ...o});
  draw('U1', '+3V3', .093, {est: 1, note: 'the processor at 168 MHz; ST gives 40 to 93 mA typical, by what is switched on'}); el('U1.a', 'U1', '+3V3A', 'GND', {draw: .002, est: 1}); draw('U102', '+3V3', .036, {est: 1}); el('U102.a', 'U102', 'WB_VDDA', 'GND', {draw: .0015, est: 1});
  draw('U10', '+5V', .005); draw('U106', '+5V', .005); draw('U6', '+5V', .001); draw('U7', '+5V', .0002); draw('U8', '+3V3', .00013); draw('U101', '+3V3', .0004); draw('U105', '+3V3', .0002); draw('U202', 'V5_SENS', .007);

  /* amplifiers: the output is held at what its inputs ask for, fed from the supply or drained to ground */
  const amp = (id, ref, vdd, out, gain, set, {pin, ...o} = {}) => { const p = el(id + '+', ref, vdd, out, {out: 1, gain, set, rail: vdd, ...o, pb: pin && [pin]}); p.other = el(id + '-', ref, out, 'GND', {out: -1, gain, set, rail: vdd, ...o, pa: pin && [pin]}); };
  amp('U202.out', 'U202', 'V5_SENS', 'IN_MAP', .1, (V, u) => V('V5_SENS') * (.0012858 * u.op.map + .04));
  amp('U8.out', 'U8', '+3V3', 'KN_OUT', .05, (V, u) => V('+3V3') / 2 + 3.2 * u.on.kn);
  amp('U101.vm', 'U101', '+3V3', 'WB_VM', .2, V => V('WB_VM_REF'), {pin: '14'});
  amp('U101.buf', 'U101', '+3V3', 'WB_UN_BUF', .05, V => V('WB_UN_IN'), {pin: '8'});
  amp('U101.un', 'U101', '+3V3', 'WB_UN_SENSE', .05, V => V('WB_UN_P') * 3.7 - 2.7 * V('WB_VMS'));
  amp('U101.pump', 'U101', '+3V3', 'WB_PUMP', .2, (V, u) => V('LSU_VM') + (u.op.lsu ? .45 + u.op.ip * (80 + 38.3 + 47) : 0), {est: 1});
  amp('U105.out', 'U105', '+3V3', 'WB_IS_OUT', .05, V => V('WB_VM') + 10 * (V('LSU_IP') - V('LSU_RT')));
  amp('U102.dac', 'U102', '+3V3', 'WB_IP_DAC', .02, (V, u) => V('WB_VM') - 6.8 * 47 * u.op.ip, {note: 'a fast on-off signal; shown as its average'});
  el('C102', 'C102', 'WB_ESR', 'LSU_UN', {ac: u => u.on.esr * 7.4e-5, note: 'alternating current through a capacitor'});
  el('C44', 'C44', 'KN_IN', 'KN_P', {ac: u => u.on.kn / 1e5, note: 'alternating current through a capacitor'}); el('C45', 'C45', 'KN_BIAS', 'GND', {ac: u => u.on.kn * (1e-5 + 1e-4), note: 'alternating current through a capacitor'});

  /* CAN: while a chip sends a 0 it pulls one wire up and the other down; else both rest at 2.5 V */
  for (const [r, k] of [['U106', 1], ['U10', 2]]) { el(r + '.H', r, '+5V', 'CAN_H', {can: k, diode: [.9, 25]}); el(r + '.L', r, 'CAN_L', 'GND', {can: k, diode: [.9, 25]});
    for (const w of ['H', 'L']) { res(`${r}.b${w}+`, r, '+5V', 'CAN_' + w, 1e6, {est: 1}); res(`${r}.b${w}-`, r, 'CAN_' + w, 'GND', 1e6, {est: 1}); } }

  /* the car, behind the plugs. X: nodes are not on the board. ref is the plug the wire goes through */
  const car = (id, ref, a, b, o) => el('car.' + id, ref, a, b, {car: 1, ...o});
  car('gnd', 'J201', 'GND', 'X:G', {r: .002, name: 'the car’s ground'});
  for (const k of ['MR', 'ENG', 'WIP', 'MET']) el('car.v' + k, null, 'X:G', 'X:' + k, {car: 1, src: k, rs: k === 'MR' ? .005 : .05});
  car('4B', 'J201', 'X:MR', 'VBAT_IN', {r: .02, est: 1, name: 'the main relay'});
  for (const n of [1, 2, 3, 4]) car('inj' + n, 'J201', 'X:MR', 'OUT_INJ' + n, {coil: 'inj' + n, r: INJ.R, name: 'injector ' + n});
  car('iac', 'J201', 'X:MR', 'OUT_IACV', {coil: 'iac', r: IAC.R, name: 'the idle valve'});
  car('fp', 'J201', 'X:MR', 'OUT_FP', {r: 90, est: 1, name: 'the fuel pump relay’s coil'}); car('fan', 'J201', 'X:ENG', 'OUT_FAN', {r: 90, est: 1, name: 'the radiator fan relay’s coil'});
  car('fan2', 'J201', 'X:ENG', 'OUT_LS7', {r: 90, est: 1, name: 'the second fan relay’s coil'}); car('ac', 'J201', 'X:WIP', 'OUT_AC', {r: 90, est: 1, name: 'the A/C relay’s coil'}); car('cel', 'J201', 'X:MET', 'OUT_CEL', {r: 110, name: 'the check-engine lamp'});
  car('tach', 'J201', 'X:MET', 'OUT_TACH', {r: 10000, est: 1, name: 'the tachometer'});
  for (const n of [1, 2]) car('ign' + n, 'J201', 'OUT_IGN' + n, 'X:G', {r: 1000, est: 1, name: n === 1 ? 'the igniter of coil 1 and 4' : 'the igniter of coil 2 and 3'});
  car('cam1', 'J201', 'IN_HALL1', 'X:G', {flag: 'hall1', r: 20, est: 1, name: 'the crank angle sensor'}); car('cam2', 'J201', 'IN_HALL2', 'X:G', {flag: 'hall2', r: 20, est: 1, name: 'the cylinder sensor'});
  car('tps1', 'J201', 'V5_EXT', 'IN_TPS', {ohm: u => 5000 * (1 - u.op.tps), est: 1, name: 'the throttle sensor'}); car('tps2', 'J201', 'IN_TPS', 'X:G', {ohm: u => 5000 * u.op.tps, est: 1, name: 'the throttle sensor'});
  car('clt', 'J201', 'IN_CLT', 'X:G', {ohm: u => u.op.rclt, name: 'the coolant sensor'}); car('iat', 'J201', 'IN_IAT', 'X:G', {ohm: u => u.op.riat, name: 'the air temperature sensor'});
  const emf = (id, a, r, f, name, ref = 'J201', g = 'X:G') => el('car.' + id, ref, g, a, {car: 1, out: 1, gain: 1 / r, set: f, est: 1, name});
  emf('maf', 'IN_AUX3', 1000, (V, u) => V('X:G') + u.op.maf, 'the airflow meter'); emf('o2r', 'IN_AUX1', 5000, (V, u) => V('X:G') + u.op.o2r, 'the rear oxygen sensor');
  car('vss', 'J201', 'IN_SW1', 'X:G', {flag: 'vss', r: 50, est: 1, name: 'the speed sensor'}); car('acsw', 'J201', 'IN_SW2', 'X:G', {flag: 'acsw', r: 300, est: 1, name: 'the A/C switch'}); car('cl', 'J201', 'IN_SW3', 'X:G', {flag: 'clsw', r: .5, name: 'the clutch or neutral switch'});
  car('htr', 'J202', 'HTR_PWR', 'LSU_HTR_N', {r: HTR.R, est: 1, name: 'the oxygen sensor’s heater'}); car('trim', 'J202', 'LSU_RT', 'LSU_IP', {r: 100, est: 1, name: 'the trim resistor in the sensor’s plug'});
  car('cell', 'J202', 'LSU_IP', 'LSU_VM', {ohm: u => u.op.lsu ? 80 : 1e6, off: .45, est: 1, name: 'the oxygen sensor’s pump cell'}); car('nernst', 'J202', 'LSU_UN', 'LSU_VM', {ohm: u => u.op.lsu ? 300 : 1e6, off: .45, est: 1, name: 'the oxygen sensor’s measuring cell'});
  emf('knock', 'IN_KNOCK', 1e5, (V, u) => u.on.kn, 'a knock sensor on the add-on plug', 'J205', 'GND');
  /* a laptop on the USB-C socket */
  el('car.usb', 'J204', 'GND', 'USB_VBUS', {car: 1, usb: 1, gain: 5, name: 'the laptop'}); el('car.cc', 'J204', 'GND', 'USB_CC1', {car: 1, usb: 1, gain: 1 / 56000, name: 'the laptop'});
  el('U1.dp', 'U1', '+3V3', 'USB_DP', {flag: 'usb', r: 1500}); car('dp', 'J204', 'USB_DP', 'GND', {flag: 'usb', r: 15000, name: 'the laptop'}); car('dm', 'J204', 'USB_DM', 'GND', {flag: 'usb', r: 15000, name: 'the laptop'});

  /* terminals: where a part joins a net. Several pins on one net share the current as the copper lets them */
  const terms = [], termOf = {}, padsOf = {}; for (const p of cu.pads) (padsOf[p.ref + '|' + cu.nets[p.net].name] ||= []).push(p);
  const term = (ref, net, pins) => { const k = `${ref}|${net}|${pins || ''}`; if (k in termOf) return termOf[k]; const all = padsOf[`${ref}|${net}`]; if (!all) throw new Error('no pad ' + k);
    const q = pins ? all.filter(p => pins.includes(p.no)) : all; if (!q.length) throw new Error('no pin ' + k); termOf[k] = terms.length; terms.push({ref, net: cu.by[net].i, pads: q, i: terms.length}); return termOf[k]; };
  for (const e of E) { const on = n => e.ref && !n.startsWith('X:'); e.ta = on(e.a) ? term(e.ref, e.a, e.pa) : -1; e.tb = on(e.b) ? term(e.ref, e.b, e.pb) : -1; }

  /* the matrix: which places it uses never changes, so the elimination is worked out once */
  const n = nodes.length, link = Array.from({length: n}, () => new Set()); const pair = (i, j) => { if (i >= 0 && j >= 0 && i !== j) { link[i].add(j); link[j].add(i); } };
  const v5 = at['+5V']; for (const e of E) { pair(e.na, e.nb); if (e.buck) { pair(e.na, v5); pair(e.nb, v5); } }
  const left = new Set(link.keys()), g2 = link.map(s => new Set(s)), order = [], pat = [];
  while (left.size) { let best = -1; for (const i of left) if (best < 0 || g2[i].size < g2[best].size) best = i; const q = [...g2[best]]; order.push(best); pat.push(q); left.delete(best); for (const i of q) { g2[i].delete(best); for (const j of q) if (i !== j) g2[i].add(j); } }
  const slot = new Int32Array(n * n).fill(-1); let ns = 0; const sl = (i, j) => { const k = i * n + j; if (slot[k] < 0) slot[k] = ns++; return slot[k]; };
  for (let i = 0; i < n; i++) sl(i, i); order.forEach((k, s) => { for (const i of pat[s]) { sl(i, k); sl(k, i); for (const j of pat[s]) sl(i, j); } });
  const plan = order.map((k, s) => { const q = pat[s], ops = []; for (const i of q) for (const j of q) ops.push(slot[i * n + j]); return {k, d: slot[k * n + k], q, lo: Int32Array.from(q, i => slot[i * n + k]), up: Int32Array.from(q, j => slot[k * n + j]), ops: Int32Array.from(ops)}; });
  return {cu, parts, value, E, byId, nodes, at, n, slot, ns, plan, terms, A: new Float64Array(ns), rhs: new Float64Array(n), v: new Float64Array(n), i: new Float64Array(E.length), diode: new Uint8Array(E.length), S: new Float64Array(E.length * 4)};
}

/** Solves the circuit for the inputs u (see inputs()). Voltages go to c.v (by node), currents from a to b to c.i (by element). */
export function solveBoard(c, u) {
  const {E, n, slot, plan, A, rhs, v, i: I, diode, S, at} = c, op = u.op, on = u.on, lv = u.level, V = k => k === 'GND' ? 0 : v[at[k]], v5 = at['+5V'];
  let rounds = 0;
  for (; rounds < 60; rounds++) {
    A.fill(0); rhs.fill(0); for (let k = 0; k < n; k++) A[slot[k * n + k]] = GMIN;
    for (let q = 0; q < E.length; q++) {
      const e = E[q], a = e.na, b = e.nb; let g = 0, s = 0, gc = 0;                 // i = g (Va - Vb) + s + gc V(+5V)
      if (e.draw !== undefined) s = (e.alive ? op.mr > 6 : op.alive) ? e.draw : 0;
      else if (e.sw) g = lv[e.sw] ? 1 / e.ron : 0;
      else if (e.hi) g = op.alive && lv[e.hi] ? 1 / e.ron : 0;
      else if (e.lo) g = op.alive && !lv[e.lo] ? 1 / e.ron : 0;
      else if (e.buck) { const f = Math.max(op.mr * .7, Math.min(op.mr + 20, V('+12V_F'))); if (op.mr > 6) { const d = Math.min(1, 5.4 / (f + .4)), k = 200 * (e.buck === 1 ? d : 1 - d); s = k * 5.017; gc = -k; } }
      else if (e.can) { if (on.can === e.can && op.alive) { g = 1 / e.diode[1]; s = -e.diode[0] * g; } }
      else if (e.diode) { if (diode[q]) { g = 1 / e.diode[1]; s = -e.diode[0] * g; } }
      else if (e.out) { const live = e.car ? op.mr > 1 || e.ref === 'J205' : op.alive || e.ref === 'U14' && op.mr > 6;
        if (live && diode[q] !== 1) { let t = e.set(V, u); if (e.rail) t = Math.max(0, Math.min(V(e.rail), t)); if (e.out > 0) { g = 0; s = e.gain * t; S[q] = e.gain; } else { S[q] = -e.gain; s = -e.gain * t; } } else S[q] = 0;
        if (S[q]) { const o = e.out > 0 ? b : a, y = -S[q]; if (a >= 0) A[slot[a * n + o]] += y; if (b >= 0) A[slot[b * n + o]] -= y; } }
      else if (e.ac) s = op.alive ? e.ac(u) : 0;
      else if (e.src) { const x = op[e.src]; if (x > 1) { g = 1 / e.rs; s = x * g; } }
      else if (e.usb) { if (op.usb) { g = e.gain; s = 5.05 * g; } }
      else if (e.coil) { const x = on[e.coil]; if (x > 1e-9) s = x; else g = 1 / e.r; }
      else if (e.flag) g = on[e.flag] ? 1 / e.r : 0;
      else { g = 1 / (e.ohm ? Math.max(1, e.ohm(u)) : e.r); if (e.off) s = -e.off * g * (op.alive ? op.lsu : 0); }
      S[E.length + q] = g; S[2 * E.length + q] = s; S[3 * E.length + q] = gc;
      if (g) { if (a >= 0) A[slot[a * n + a]] += g; if (b >= 0) A[slot[b * n + b]] += g; if (a >= 0 && b >= 0) { A[slot[a * n + b]] -= g; A[slot[b * n + a]] -= g; } }
      if (s) { if (a >= 0) rhs[a] -= s; if (b >= 0) rhs[b] += s; }
      if (gc) { if (a >= 0) A[slot[a * n + v5]] += gc; if (b >= 0) A[slot[b * n + v5]] -= gc; }
    }
    for (const {k, d, q, lo, up, ops} of plan) { const p = 1 / A[d], m = q.length, r = rhs[k]; for (let y = 0; y < m; y++) { const f = A[lo[y]] * p; if (!f) continue; rhs[q[y]] -= f * r; const base = y * m; for (let x = 0; x < m; x++) A[ops[base + x]] -= f * A[up[x]]; } }
    let move = 0, one = 0;
    for (let s = plan.length - 1; s >= 0; s--) { const {k, d, q, up} = plan[s]; let r = rhs[k]; for (let x = 0; x < q.length; x++) r -= A[up[x]] * v[q[x]]; r /= A[d]; if (Math.abs(r - v[k]) > 2e-6) move = 1; v[k] = r; }
    for (let q = 0; q < E.length; q++) {
      const e = E[q], va = e.na < 0 ? 0 : v[e.na], vb = e.nb < 0 ? 0 : v[e.nb];
      I[q] = S[E.length + q] * (va - vb) + S[2 * E.length + q] + S[3 * E.length + q] * v[v5] - (e.out ? S[q] * (e.out > 0 ? vb : va) : 0);
      if (e.diode && !e.can) { const w = e.body && op.mr > 6 ? false : diode[q] ? I[q] >= 0 : va - vb > e.diode[0]; if (w !== !!diode[q]) { if (rounds < 10 || !one) diode[q] = w; one = move = 1; } }      // slow to settle: one diode at a time, which always ends
    }
    // an amplifier's output is either fed or drained: the half that would run backwards rests, the other takes over
    for (let q = 0; q < E.length; q++) { const e = E[q]; const f = e.other;  if (!f || !op.alive) continue;
      const active = diode[q] === 1 ? f : e; if (I[active.n] < -1e-12) { diode[e.n] = active === e ? 1 : 0; diode[f.n] = active === e ? 0 : 1; move = 1; } else if (diode[e.n] === 0 && diode[f.n] !== 1) { diode[f.n] = 1; move = 1; } }
    if (!move) break; for (let k = 0; k < n; k++) v[k] = v[k] > 60 ? 60 : v[k] < -5 ? -5 : v[k];      // a first guess can be wild; keep it from throwing every diode over
  }
  c.rounds = rounds + 1; return c;
}

/* ---------------------------------------------------------------- the operating point, from the car simulator */
export function operating(s, opt = {}) {
  const v = s.v, mr = v.MR > 1 ? v.MR : 0, us = s.ecu === 'ours', alive = us && mr > 6 && s.ecuOn || !!opt.usb, turning = s.rpm > 5 && us, o = s.out, t = us && s.ecuOn;
  const ntc = c => 2450 * Math.exp(3480 * (1 / (c + 273.15) - 1 / 293.15));
  const tp = s.throttle > 70 ? .87 : 1, ip = !s.running || s.runT < 12 && !opt.warm ? 0 : tp < 1 ? -.00055 : .00004 * (1 + Math.sin(s.t * 5));
  return {alive, usb: !!opt.usb, knock: !!opt.knock, MR: mr, mr, ENG: v.ENG > 1 ? v.ENG : 0, WIP: v.WIP > 1 ? v.WIP : 0, MET: v.MET > 1 ? v.MET : 0, map: s.map, tps: Math.min(.98, .1 + s.throttle / 100 * .68), rclt: ntc(s.clt), riat: ntc(s.iat),
    maf: mr ? .5 + (s.rpm < 60 ? 0 : 3.9 * Math.pow(Math.min(1, s.rpm / 6500 * s.map / 101), .38)) : 0, o2r: s.running && s.clt >= 60 ? .6 : 0, ip, lsu: s.running ? 1 : 0, heat: s.running && s.i.wbo > .05 ? Math.min(1, s.i.wbo * HTR.R / Math.max(1, mr)) : 0,
    fp: t && o.pump, ac: t && o.ac, fan: t && o.fan1, fan2: t && o.fan2, cel: t && o.mil, idle: t ? o.idle : 0, o2h: t && s.running, clsw: s.clutch || s.gear === 'N', acsw: (s.i.pu_1k || 0) > .001, speed: s.speed, prime: !!s.prime && t,
    rpm: turning ? s.rpm : 0, w: {ecu: s.ecu, ecuOn: s.ecuOn && us, rpm: s.rpm, v: {MR: v.MR, MET: v.MET}, spark: s.spark, running: s.running, dwell: s.dwell, pw: s.pw, together: s.together, out: {idle: o.idle}}};
}
/** Two operating points with the same key look the same. */
export const keyOf = o => [o.alive, o.usb, o.knock, o.MR.toFixed(1), o.ENG.toFixed(1), o.WIP.toFixed(1), o.MET.toFixed(1), (o.map / 3) | 0, o.tps.toFixed(2), Math.log(o.rclt).toFixed(1), Math.log(o.riat).toFixed(1), o.maf.toFixed(1), o.o2r, Math.round(o.ip * 5e4), o.lsu, o.heat.toFixed(1), o.fp, o.ac, o.fan, o.fan2, o.cel, o.idle.toFixed(2), o.o2h, o.clsw, o.acsw, o.speed > 1, o.prime, Math.round(o.rpm / 25), o.w.spark, o.w.dwell.toFixed(1), o.w.pw.toFixed(1), !!o.w.together].join();

const WAVES = {inj1: '4U', inj2: '4V', inj3: '4W', inj4: '4X', ign1: '4N', ign2: '4R', hall1: '4F', hall2: '4G', tach: '4L'};
const ONHIGH = {ign1: 1, ign2: 1};
const FIXED = {};
/** When each fast signal is on, in crank degrees 0 to 720, read off the simulator's own waveforms: {signal: [[from, to], ...]}. */
export function events(op) {
  const out = {}; if (op.rpm < 5) { for (const k in WAVES) out[k] = []; return out; }
  for (const k in WAVES) {
    const still = k === 'hall1' || k === 'hall2' || k === 'tach'; if (still && FIXED[k]) { out[k] = FIXED[k]; continue; }      // these go by the crank angle alone
    const f = d => { const x = wave(op.w, WAVES[k], ((d % 720) + 720) % 720, 0); return ONHIGH[k] ? x > 2 : x < 1; }, edge = (a, b) => { const fa = f(a); for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (f(m) === fa) a = m; else b = m; } return b; };
    const list = []; let was = f(0), from = was ? null : undefined; const h = .5;
    for (let d = h; d <= 720; d += h) { const now = f(d); if (now === was) continue; const e = edge(d - h, d); if (now) from = e; else { list.push([from === null ? null : from, e]); from = undefined; } was = now; }
    if (from === null) list.push([0, 720]); else if (from !== undefined) { if (list.length && list[0][0] === null) list[0][0] = from - 720; else list.push([from, 720]); }
    out[k] = list.map(([a, b]) => [a === null ? 0 : a, b]); if (still && (k !== 'tach' || op.w.v.MET > 6)) FIXED[k] = out[k];
  }
  return out;
}
/** Current in an injector, t ms after it opened, with the driver on for len ms: it rises, then the clamp brings it down. */
export function coilRise(V, t, len) {
  const tau = INJ.L / INJ.R * 1000, I = V / INJ.R; if (t < 0) return 0; if (t <= len) return I * (1 - Math.exp(-t / tau));
  const top = I * (1 - Math.exp(-len / tau)), z = VCL / INJ.R; return Math.max(0, (top + z) * Math.exp(-(t - len) / tau) - z);
}
export const clampMs = (V, len) => { const tau = INJ.L / INJ.R * 1000, top = V / INJ.R * (1 - Math.exp(-len / tau)); return tau * Math.log(1 + top * INJ.R / VCL); };
function valveNow(V, duty, ph) {           // idle valve: the same exponentials, repeating at 300 Hz
  if (duty <= .001) return 0; const tau = IAC.L / IAC.R, T = 1 / IAC.hz, I = V / IAC.R, z = FREE / IAC.R; if (duty >= .999) return I;
  const a = Math.exp(-duty * T / tau), b = Math.exp(-(1 - duty) * T / tau); const lo = Math.max(0, (I * (1 - a) * b - z * (1 - b)) / (1 - a * b)), hi = I - (I - lo) * a;
  return ph < duty ? I - (I - lo) * Math.exp(-ph * T / tau) : Math.max(0, (hi + z) * Math.exp(-(ph - duty) * T / tau) - z);
}

/** Phases of the independent rhythms at crank angle deg and time t (s). */
export function phases(op, deg, t) {
  const f = x => x - Math.floor(x), bit = n => { n = Math.imul(n ^ 0x5bd1e995, 0x27d4eb2d); n ^= n >>> 15; return n & 1; };
  const wb = f(t / .01) * .01, us = f(t / .02) * .02 - .005, talk = op.alive ? wb < .00023 ? 1 : us > 0 && us < 9 * .00025 && f(us / .00025) < .92 ? 2 : 0 : 0;
  return {deg: ((deg % 720) + 720) % 720, iac: f(t * IAC.hz), htr: f(t * HTR.hz), can: talk && bit(Math.floor(t * 5e5) | 0) ? talk : 0, esr: f(t * ESR_HZ) < .5 ? 1 : -1, vss: f(t * op.speed * .71) < .5, led: f(t * 1.5) < .5, kn: Math.sin(2 * Math.PI * 6900 * t)};
}
const SHARE = {can: [[0, 1 - .0115 - .0517], [1, .0115], [2, .0517]]};
/** The circuit's inputs for these phases. deg null: between pulses. */
export function inputs(op, ev, ph) {
  const on = {can: ph.can, esr: op.lsu && op.alive ? ph.esr : 0, vss: op.speed > 1 && ph.vss, acsw: op.acsw, clsw: op.clsw, usb: op.usb, kn: 0}, L = {}, dpm = op.rpm * .006, d = ph.deg;
  for (const k of ['inj1', 'inj2', 'inj3', 'inj4']) { let i = 0, lit = false;
    if (op.prime) { lit = true; i = op.MR / INJ.R; } else if (d !== null && d !== undefined) for (const [a, b] of ev[k]) for (const w of [d, d - 720]) if (w >= a) { const t = (w - a) / dpm, len = (b - a) / dpm; if (t < len) lit = true; if (b - a >= 720) { i = op.MR / INJ.R; lit = true; } else i = Math.max(i, coilRise(op.MR, t, len)); }
    on[k] = i; const K = k.toUpperCase(); L[K + '_CTL'] = L[K + '_DRV'] = L[K + '_IN'] = lit; }
  const inside = k => d !== null && d !== undefined && ev[k].some(([a, b]) => d >= a && d < b || d - 720 >= a && d - 720 < b);
  const low = (k, x) => { L[k + '_CTL'] = L[k + '_DRV'] = L[k + '_IN'] = L[k + '_G'] = !!x; };
  on.iac = valveNow(op.MR, op.idle, ph.iac); low('IACV', op.idle > .001 && ph.iac < op.idle); low('VVT', op.o2h); low('BOOST', 0); low('ALT', 0);
  low('FP', op.fp); low('MAINRLY', 0); low('AC', op.ac); low('FAN', op.fan); low('LS7', op.fan2); low('CEL', op.cel); low('TACH', inside('tach'));
  for (const n of [1, 2, 3, 4]) { const x = n < 3 && inside('ign' + n); L[`IGN${n}_CTL`] = L[`IGN${n}_DRV`] = x; L[`IGN${n}_SNK`] = !x && op.alive; }
  on.hall1 = inside('hall1'); on.hall2 = inside('hall2');
  L.WB_CAN_TX = ph.can !== 1; L.CAN_TX = ph.can !== 2; L.WB_CAN_RX = L.CAN_RX = !ph.can;
  L.DRV_EN_N = false; L.LED_RUN = op.rpm > 0; L.LED_COMM = ph.led; L.WB_LED_G = ph.led; L.WB_LED_B = op.lsu; L.WB_HTR_PWM = L.WB_HTR_G = ph.htr < op.heat; L.WB_ESR_49 = on.esr > 0;
  if (op.knock && d !== null && d !== undefined) { const q = d % 180; on.kn = q > 10 && q < 60 ? .1 * Math.sin((q - 10) / 50 * Math.PI) * ph.kn : 0; }
  if (!op.alive) for (const k in L) L[k] = false;
  return {op, on, level: L};
}
export const at = (c, op, ev, deg, t) => solveBoard(c, inputs(op, ev, phases(op, deg, t)));

const GAUSS = [[.1127, .2778], [.5, .4444], [.8873, .2778]];
/** Averages over the whole cycle. Each rhythm is averaged over its own period, exactly between its switching moments, with the others at rest;
    the differences add up. Every sample obeys Kirchhoff's laws and the weights add up to one, so the average does too.
    plan(): the samples, [phases, weight]; average() runs them all, a page can also run them a few at a time. */
export function plan(op, ev) {
  const rest = {deg: null, iac: 1, htr: 1, can: 0, esr: 0, vss: false, led: false, kn: 0}, out = []; let spare = 1;
  const group = list => { const sum = list.reduce((q, y) => q + y[1], 0); for (const [ph, w] of list) out.push([{...rest, ...ph}, w / sum]); spare -= 1; };
  if (op.rpm >= 5) { const cut = new Set([0, 720]), dpm = op.rpm * .006, m = x => ((x % 720) + 720) % 720;
    for (const k in ev) for (const [a, b] of ev[k]) { cut.add(m(a)); cut.add(m(b)); if (k.startsWith('inj') && b - a < 720) { const len = (b - a) / dpm; cut.add(m(b + clampMs(op.MR, len) * dpm)); cut.add(m(a + Math.min(len, 1) * dpm * .999)); } }
    if (op.knock) for (let q = 0; q < 720; q += 180) { cut.add(q + 10); cut.add(q + 60); }
    const x = [...cut].sort((a, b) => a - b).filter((q, i, l) => !i || q - l[i - 1] > 1e-7), l = []; for (let i = 1; i < x.length; i++) for (const [p, w] of GAUSS) l.push([{deg: x[i - 1] + (x[i] - x[i - 1]) * p}, w * (x[i] - x[i - 1])]); group(l); }
  const pwm = (key, d) => { const l = []; for (const [a, b] of [[0, d], [d, 1]]) if (b - a > 1e-6) for (const [p, w] of GAUSS) l.push([{[key]: a + (b - a) * p}, w * (b - a)]); group(l); };
  if (op.idle > .001) pwm('iac', op.idle); if (op.heat > .001) pwm('htr', op.heat);
  if (op.alive) { group(SHARE.can.map(([k, w]) => [{can: k}, w])); group([[{led: true}, .5], [{led: false}, .5]]); } if (op.speed > 1) group([[{vss: true}, .5], [{vss: false}, .5]]);
  out.push([rest, spare]); return out;
}
export function average(c, op, ev) {
  const I = new Float64Array(c.E.length), V = new Float64Array(c.n);
  for (const [ph, w] of plan(op, ev)) { solveBoard(c, inputs(op, ev, ph)); for (let k = 0; k < I.length; k++) I[k] += w * c.i[k]; for (let k = 0; k < V.length; k++) V[k] += w * c.v[k]; }
  return {i: I, v: V};
}
/** Currents into the copper at every terminal: positive where a part pushes current into the net. */
export function injections(c, I, out = new Float64Array(c.terms.length)) { out.fill(0); for (const e of c.E) { if (e.ta >= 0) out[e.ta] -= I[e.n]; if (e.tb >= 0) out[e.tb] += I[e.n]; } return out; }
