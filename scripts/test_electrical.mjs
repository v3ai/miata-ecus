/* Checks viewer/electrical.js, the circuit behind the 1996-97 electrical simulator:  node scripts/test_electrical.mjs */
import {readFileSync} from 'node:fs';
import {newCar, step, solve, pinVolts, wave, PARTS, NETS, FUSES, BY} from '../viewer/electrical.js';

let bad = 0;
const ok = (c, what) => { if (!c) bad++; console.log((c ? 'ok    ' : 'FAIL  ') + what); };
const run = (s, sec, dt = .05) => { for (let t = 0; t < sec; t += dt) step(s, dt); return s; };
const set = (s, o, sec = .5) => run(Object.assign(s, o), sec);
const near = (x, lo, hi, what) => ok(x >= lo && x <= hi, `${what}: ${x.toFixed(2)} (${lo} to ${hi})`);
/** At every net the currents add up to zero, and the battery and alternator supply what the loads take. */
function kirchhoff(s, what) {
  let worst = 0;
  for (const n in NETS) {
    if (n === 'G') continue;
    let sum = n === 'BAT' ? s.batI : 0;
    for (const e of PARTS) { if (e.a === n) sum -= s.i[e.id]; if (e.b === n) sum += s.i[e.id]; }
    worst = Math.max(worst, Math.abs(sum));
  }
  ok(worst < .02, `${what}: currents balance at every net (worst ${worst.toFixed(4)} A), ${s.loops} rounds`);
}

ok(new Set(PARTS.map(e => e.id)).size === PARTS.length, `${PARTS.length} parts, no id used twice, ${FUSES.length} fuses, ${Object.keys(NETS).length} nets`);
const used = new Set(PARTS.flatMap(e => [e.a, e.b])); const idle = Object.keys(NETS).filter(n => !used.has(n));
ok(PARTS.every(e => NETS[e.a] && NETS[e.b]), 'every part sits between known nets'); ok(!idle.length, 'every net has a part ' + idle.join(' '));
// colours of the ECU wires against the pin list the 3D viewer uses
const pins = JSON.parse(readFileSync(new URL('../viewer/pins.json', import.meta.url))).cars['9697'];
const C = {B: 'black', W: 'white', R: 'red', G: 'green', L: 'blue', Y: 'yellow', O: 'orange', BR: 'brown', LG: 'light green', V: 'violet', P: 'pink'};
for (const n in NETS) if (/^P\d[A-Z]$/.test(n)) {
  const [a, b] = NETS[n][1].split('/').map(x => C[x]), t = pins[n.slice(1)][2].toLowerCase();
  if (!(t.startsWith(a) && (b ? t.includes(`with ${b} stripe`) : !t.includes('stripe')))) ok(false, `${n} is ${NETS[n][1]} here, "${t}" in pins.json`);
}
ok(true, 'ECU wire colours compared with pins.json');

for (const ecu of process.argv[2] ? [process.argv[2]] : ['stock', 'ours']) {   // one ECU: add stock or ours to the command
  console.log('\n' + ecu);
  const s = run(newCar(ecu), 1);
  near(s.batI, 0, .06, 'LOCK: battery current, A'); kirchhoff(s, 'LOCK');
  set(s, {brake: true}); near(s.i.b_l, 1.9, 2.2, 'brake light without the key, A'); ok(s.v.IG1 < .01, 'no ignition power'); set(s, {brake: false});
  set(s, {lights: 2}, 1.5); near(s.i.f_head, 6, 7, 'low beams without the key, HEAD fuse, A'); ok(s.lid > .99, 'lids up'); kirchhoff(s, 'headlights'); set(s, {lights: 0}, 1.5); ok(s.lid < .01, 'lids down');
  set(s, {hazard: true}, 3); let hi = 0, lo = 9; for (let n = 0; n < 40; n++) { step(s, .05); hi = Math.max(hi, s.i.f_haz); lo = Math.min(lo, s.i.f_haz); } near(hi, 8, 9.6, 'hazards, HAZARD fuse, A'); ok(lo < .01, 'hazards go dark between flashes'); set(s, {hazard: false});
  s.pulled.f_haz = true; set(s, {key: 'on', turn: 'left'}, 2); hi = 0; for (let n = 0; n < 40; n++) { step(s, .05); hi = Math.max(hi, s.i.t_fl); } ok(hi === 0, 'turn signals are dead without the HAZARD fuse'); delete s.pulled.f_haz;
  hi = 0; let m = 0, right = 0; for (let n = 0; n < 40; n++) { step(s, .05); hi = Math.max(hi, s.i.f_haz); m = Math.max(m, s.i.fls_il); right = Math.max(right, s.i.t_fr); } near(hi, 4, 5.2, 'left turn signal, HAZARD fuse, A'); ok(m < .1 && right === 0, 'the stalk carries only a signal, the right side stays dark');
  s.pulled.f_met = true; run(s, 1); ok(s.i.t_fl === 0 && s.i.o2r === 0 && s.i.bag2 > .05 && s.i.bag === 0, 'METER pulled: no turn signals, no oxygen sensor heaters, air bag unit still fed by ENGINE'); delete s.pulled.f_met; set(s, {turn: '', key: 'lock'}, 1);
  for (const f of ['f_head', 'f_retr']) { s.pulled[f] = true; set(s, {lidsUp: true}, 1.5); ok(s.lid === 0, `lids stay down without the ${BY[f].short} fuse`); delete s.pulled[f]; set(s, {lidsUp: false}, 1.5); }
  set(s, {lidsUp: true}, .4); ok(s.i.l_ret > .05 && s.i.lid_l > 3, 'lid lamp lit while the lids move'); run(s, 1.2); ok(s.lid === 1 && s.i.l_ret === 0 && s.i.lid_l === 0, 'lids up, motors stopped'); set(s, {lidsUp: false}, 1.6); ok(s.lid === 0, 'lids down again');
  set(s, {trunk: true}); near(s.i.trunkl, .3, .5, 'trunk light, A'); set(s, {trunk: false}); near(s.v.TRK, 12, 13, 'its switch is on the ground side, V');
  set(s, {key: 'on', wiper: 'low'}, 1); set(s, {wiper: 'off'}, .1); ok(s.i.wm_lo > 1, 'wipers run on after switching off'); run(s, 2); ok(s.i.wm_lo === 0 && s.wipePos === 0, 'and stop when parked'); set(s, {key: 'lock'}, 1);
  set(s, {horn: true}); near(s.i.horn, 3, 4.5, 'horn, A'); set(s, {horn: false});
  set(s, {key: 'acc', keyIn: true, radio: true}, 3); ok(s.v.CIG > 12 && s.v.ENG < .01 && s.v.HTR < .01, 'ACC: accessories only'); ok(s.i.radio > .8, 'radio plays'); set(s, {radio: false}, 3);
  set(s, {key: 'on'}, 1);
  ok(s.on.mainrc && s.v.MR > 11.8, 'ON: main relay closed, ECU has power'); ok(!s.on.pumprc === (ecu === 'stock'), ecu === 'stock' ? 'no pump prime' : 'pump primes'); ok(s.i.l_mil > .08 && s.i.l_chg > .08, 'check-engine and charge lamps on');
  near(pinVolts(s, '3G'), ecu === 'ours' ? 2.1 : 2.4, ecu === 'ours' ? 2.3 : 2.6, 'coolant sensor at 20 °C, V'); near(pinVolts(s, '3F'), .1, 1.1, 'throttle closed, V'); ok(pinVolts(s, '1L') < 1, '1L low in neutral');
  if (ecu === 'stock') { near(s.v.P1U, 11, 13, '1U key on, V'); near(s.v.P3M, 0, 2, '3M key on, V'); near(s.v.P4T, 11, 13, '4T key on, V'); }
  run(s, 4.5); ok(!s.on.pumprc, 'pump off before cranking'); set(s, {gear: '1'}); ok(pinVolts(s, '1L') > 11, '1L high in gear'); set(s, {gear: 'N'});
  set(s, {key: 'start'}, 1); ok(!s.on.solenoid && s.rpm === 0, 'START without the clutch: nothing');
  s.key = 'on'; run(s, .3); Object.assign(s, {clutch: true, key: 'start'}); run(s, .35);
  near(s.i.starter, 90, 170, 'starter, A'); near(s.v.BAT, 9.6, 11.4, 'battery while cranking, V'); ok(s.v.IG2 < .01 && s.v.ACC < .01, 'IG2 and ACC off while cranking'); ok(s.on.pumprc, 'pump runs while cranking'); ok(!!s.together === (ecu === 'ours'), 'cranking, injectors ' + (s.together ? 'all together' : 'one by one')); ok(s.log.some(l => /priming shot/.test(l.text)) === (ecu === 'ours'), 'priming shot: ' + (ecu === 'ours')); kirchhoff(s, 'cranking');
  let t = 0; while (!s.running && t < 4) { step(s, .05); t += .05; } ok(s.running, `starts after ${(t + .35).toFixed(2)} s`);
  set(s, {key: 'on', clutch: false}, 5); near(s.rpm, ecu === 'ours' ? 1000 : 1100, ecu === 'ours' ? 1150 : 1500, 'cold idle, rpm'); near(s.v.BAT, 13.8, 14.6, 'charging, V'); ok(s.batI < 0, `battery takes ${(-s.batI).toFixed(1)} A`); ok(s.i.l_chg < .02 && s.i.l_mil < .01, 'lamps out'); kirchhoff(s, 'idle');
  let peak = 0; for (let n = 0; n < 6000; n++) { step(s, .05); peak = Math.max(peak, s.clt); } near(peak, ecu === 'stock' ? 96 : 91, ecu === 'stock' ? 99 : 94, 'fan comes on, hottest coolant °C'); near(s.rpm, ecu === 'ours' ? 940 : 840, ecu === 'ours' ? 960 : 860, 'warm idle, rpm');
  near(s.pw, 2, 4, 'injector shot at idle, ms');
  const n0 = s.log.length; Object.assign(s, {clt: 85}); set(s, {throttle: 100}, 6); near(s.rpm, 6800, 7300, 'at the rev limit, rpm'); set(s, {throttle: 0}, 4); ok(!s.log.slice(n0).some(l => /stalls|fires|charging/.test(l.text)), 'the rev limiter is no stall');
  // what the scope draws: average voltages of Mazda's table, and one shot per injector in two turns
  const avg = p => { let a = 0; for (let d = 0; d < 720; d++) a += wave(s, p, d + .5, 0); return a / 720; }; near(avg('4F'), 1.8, 2.1, 'cam sensor 4F, average V'); near(avg('4G'), 1.3, 1.6, 'cam sensor 4G, average V');
  const shots = p => { let n = 0; for (let d = 0; d < 720; d++) n += wave(s, p, d, 0) < 1 && wave(s, p, (d + 719) % 720, 0) >= 1; return n; }; ok(['4U', '4V', '4W', '4X'].every(p => shots(p) === 1), 'each injector opens once in two turns');
  Object.assign(s, {clt: 85, f1: false, f2: false}); set(s, {ac: true, blower: 0}, 1); ok(!s.out.ac, 'A/C button with the blower off: nothing');
  set(s, {blower: 1}, 1); ok(s.on.acrc && s.i.clutch > 3 && s.i.fan2 > 4, 'A/C clutch and second fan run'); ok(s.i.fan1 > 4, 'and the radiator fan too'); near(s.v.P1K, .5, 2.2, 'A/C request wire, V');
  const b = []; for (const n of [1, 2, 3, 4]) { set(s, {blower: n}, .3); b.push(s.i.blower); } ok(b.every((x, n) => !n || x > b[n - 1] + 1), 'blower speeds, A: ' + b.map(x => x.toFixed(1)).join(', '));
  Object.assign(s, {lights: 2, high: true, wiper: 'high', brake: true, defrost: true, radio: true}); run(s, 2); kirchhoff(s, 'everything on'); console.log(`      everything on: ${s.v.BAT.toFixed(2)} V, alternator ${s.altI.toFixed(0)} A, battery ${s.batI.toFixed(1)} A`);
  ok(!Object.keys(s.blown).length, 'no fuse blows in normal use');
  Object.assign(s, {lights: 0, high: false, wiper: 'off', brake: false, defrost: false, radio: false, blower: 0, ac: false, park: false}); run(s, 1);
  for (const g of ['1', '2', '3']) { set(s, {clutch: true, throttle: 0, gear: g}, .3); set(s, {clutch: false, throttle: 70}, 3); } near(s.speed, 50, 130, 'speed after 9 s of driving, km/h'); near(s.rpm, 1500, 7300, 'rpm in third');
  set(s, {throttle: 0, brake: true}, 6); near(s.speed, 0, 1, 'stopped, km/h'); set(s, {gear: 'R'}, .3); near(s.i.r_l, 1.9, 2.4, 'reversing light, A'); set(s, {gear: 'N', brake: false});
  set(s, {winL: 'open'}, 1); near(s.i.wlm, 4, 8, 'left window opens, A'); set(s, {winL: 'close'}, 1); near(s.i.wlm, -8, -4, 'left window closes, A'); set(s, {winL: ''});
  s.pulled.f_inj = true; run(s, 1); ok(!s.running, 'FUEL INJ fuse pulled: engine stops'); delete s.pulled.f_inj;
  s.short.f_stop = true; run(s, .3); ok(s.blown.f_stop, 'short on the brake light wire blows the STOP fuse'); set(s, {brake: true}); ok(s.i.b_l === 0, 'and the brake lights are dead'); ok(!s.blown.f_btn && !s.blown.f_main, 'the bigger fuses before it hold');
  set(s, {key: 'lock', brake: false}, 2); ok(!s.ecuOn && s.rpm === 0, 'key off: all off');
}
console.log(bad ? `\n${bad} FAILED` : '\nall passed'); process.exit(bad ? 1 : 0);
