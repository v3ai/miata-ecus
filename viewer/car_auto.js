/* The automatic gearbox as a model that can be driven: converter, lock-up, shift points, planetary sets, selector lever. No page code in here; car.js and electrical.js call it, test_auto.mjs checks it.

   Shift points, stall speed and time lag are Mazda's: the 1999 workshop manual, and repair manual charts for 1993 and 1994 (the same units were fitted in 1990-92 and 1995-97). Ratios: brochures; reverse of 1990-97 follows from the
   gear train. Estimated: torque multiplication at stall (2.0), coupling point, the shift itself (0.4 s), shift points with closed throttle on the way up from 1994 on. */
const K = (a, b, c) => [a, b, c];          // km/h with the throttle closed, half open, fully open; null: not printed
export const BOXES = {
  n4a: {name: 'N4A-HL', family: 'jatco', ratio: {1: 2.841, 2: 1.541, 3: 1, 4: .72, R: 2.4}, final: 4.3, stall: 2000, lag: {D: .75, R: .75}, low: ['2', '1'], od: 'O/D OFF', cam: 75, lock: {4: {on: 69, off: 63}},
    up: {1: K(15, 20, 53), 2: K(25, 28, 96), 3: K(44, 47, 47)}, down: {4: K(30, 30, 93), 3: K(12, 12, 90), 2: K(12, 12, 40)}, to1: 41},
  nc4a: {name: 'NC4A-EL', family: 'jatco', ratio: {1: 2.841, 2: 1.541, 3: 1, 4: .72, R: 2.4}, final: 4.1, stall: 2950, lag: {D: .55, R: .8}, low: ['S', 'L'], od: 'HOLD', lock: {3: {on: 102, off: 94, full: true}, 4: {on: 87, off: 79}},
    up: {1: K(null, 39.5, 61), 2: K(null, 67, 104), 3: K(null, 96, 157)}, power: {1: 49.5, 2: 99, 3: 152}, down: {4: K(31, null, 145), 3: K(14, null, 96), 2: K(14, null, 45)}, skip: true, hold: {up: {1: 30, 2: 40}, down: {4: 155, 3: 15, 2: 15}}, s32: 102, l32: 100, to1: 38},
  sb4a: {name: 'SB4A-EL', family: 'aisin', ratio: {1: 2.45, 2: 1.45, 3: 1, 4: .73, R: 2.222}, final: 4.1, stall: 2555, lag: {D: .7, R: 1.2}, low: ['2', '1'], od: 'O/D OFF', lock: {3: {on: 100, off: 92}, 4: {on: 95, off: 87}},
    up: {1: K(null, 37.5, 61), 2: K(null, 67.5, 106), 3: K(null, 98.5, 162)}, down: {4: K(20, null, 150), 3: K(8, null, 99), 2: K(8, null, 45)}, skip: true, s32: 104, to1: 38},
};
export const boxOf = year => year < 1994 ? BOXES.n4a : year < 1998 ? BOXES.nc4a : BOXES.sb4a;
export const ranges = b => ['P', 'R', 'N', 'D', ...b.low];
const at = ([a, b, c], x) => { if (b === null) return a + (c - a) * x / 100; if (a === null) a = b / 2; return x < 50 ? a + (b - a) * x / 50 : b + (c - b) * (x - 50) / 50; }, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

/** the gear the box wants: lever, gear that is in, speed in km/h, throttle 0-100, button (overdrive off or HOLD), power programme */
export function pick(b, sel, g, v, x, button, power) {
  if (sel === 'P' || sel === 'N') return 'N'; if (sel === 'R') return 'R'; g = +g || 1; const [s2, s1] = b.low, nc = b === BOXES.nc4a, hold = nc && button;
  if (sel === s1 && (!nc || hold)) return g === 1 || v < b.to1 ? 1 : g > 2 && v > (b.s32 ?? 100) ? g : 2;          // first only; the box waits until the car is slow enough
  if (sel === s2 && (!nc && b.cam || hold)) return g > 2 && v > (b.s32 ?? 100) ? g : 2;          // second only, also to move off
  const top = sel === 'D' ? button && !nc || b.cam && x >= b.cam || hold ? 3 : 4 : sel === s2 ? nc ? 3 : 2 : 2, lim = sel === s1 ? b.l32 : b.s32;
  if (g > top) { if (g === 4) return b.cam || v < (hold ? b.hold.down[4] : 150) ? 3 : 4; return v < lim ? top : g; }
  const up = () => hold ? b.hold.up[g] : at(power && b.power || sel !== 'D' && b.power ? [b.power[g] * .5, b.power[g], b.up[g][2]] : b.up[g], x), down = () => hold ? b.hold.down[g] : at(b.down[g], x);
  if (g < top && v > up()) return g + 1; if (g > 1 && v < down()) return b.skip && g === 3 && (x < 20 || hold) ? 1 : g - 1; return g;
}

/** what the clutches, brakes and one-way clutches do in a gear. low: a low position of the lever, where the engine also brakes */
export function holds(b, g, low) {
  return b.family === 'jatco' ? {N: ['direct'], 1: ['direct', 'rear', low ? 'low' : 'owc'], 2: ['direct', 'rear', 'band2'], 3: ['direct', 'rear', 'front'], 4: ['odband', 'rear', 'front'], R: ['direct', 'front', 'low']}[g]
    : {N: ['c0'], 1: ['c0', 'c1', low ? 'b3' : 'f2'], 2: ['c0', 'c1', 'b2', 'f1'], 3: ['c0', 'c1', 'c2', 'b2'], 4: ['b0', 'c1', 'c2', 'b2'], R: ['c0', 'c2', 'b3']}[g];
}
/** how fast every member turns, from the turbine and the output. od: the overdrive set is at work, or changing. Teeth: overdrive ring and sun, then the two sets behind it */
export const TEETH = {jatco: {od: [72, 28, 22], fr: [72, 39, 16], rr: [72, 30, 21]}, aisin: {od: [73, 27, 23], fr: [60, 27, 16], rr: [60, 27, 16]}};
export function members(b, g, inn, out, od) {
  const T = TEETH[b.family], [R0, S0] = T.od, [RF, SF] = T.fr, [RR, SR] = T.rr, mid = od ? out : inn, s0 = ((R0 + S0) * inn - R0 * mid) / S0, J = b.family === 'jatco'; let sun, hub, rc;
  if (g === 'N') sun = hub = rc = out; else if (g === 'R') { rc = 0; sun = J ? -out * RR / SR : -out * RF / SF; hub = J ? ((RF + SF) * out - SF * sun) / RF : ((RR + SR) * out - SR * sun) / RR; }
  else { hub = mid; sun = J ? ((RF + SF) * out - RF * hub) / SF : ((RR + SR) * out - RR * hub) / SR; rc = J ? (SR * sun + RR * out) / (RR + SR) : (SF * sun + RF * out) / (RF + SF); }
  const own = (z, s, c) => -(s - c) * z[1] / z[2];          // a pinion on its own pin, against its carrier
  return {at_in: inn, at_mid: mid, at_s0: s0, at_sun: sun, at_hub: hub, at_rc: rc, at_p0: own(T.od, s0, inn), at_p1: J ? own(T.fr, sun, out) : own(T.fr, sun, rc), at_p2: J ? own(T.rr, sun, rc) : own(T.rr, sun, out)};
}

/* ---- driving. s: the state of the car from electrical.js; here belong s.sel (lever), s.odoff (button), s.nt (turbine), s.lockup 0..1, s.change 0..1 (1: no change under way) */
export const fresh = s => Object.assign(s, {sel: 'P', gear: 'N', odoff: false, nt: 0, lockup: 0, change: 1, was: 'N', lag: 0, pwr: false, lastX: 0, clutch: false, locked: false});
/** may the lever go there? An empty text: yes */
export function mayShift(b, s, to) {
  const order = ranges(b), a = order.indexOf(s.sel), z = order.indexOf(to); if (a === z) return '';
  if (s.sel === 'P') { if (s.key === 'lock') return 'The key must be turned on before the lever leaves P.'; if (!s.brake) return 'Press the brake first: the shift lock holds the lever in P.'; }
  if (to === 'P' && s.speed > 2) return 'P only when the car stands: a pawl locks the output shaft.'; if (to === 'R' && s.speed > 2) return 'R only when the car stands.'; if (s.gear === 'R' && z > 2 && s.speed > 2) return 'Stop first.'; return '';
}
export const canStart = s => s.sel === 'P' || s.sel === 'N';
const near = (x, to, k) => x + (to - x) * Math.min(1, k), ROLL = .288, KG = 1100, RPM = 30 / Math.PI;
const torque = (x, n) => { const shape = Math.min(1, 1.25 - Math.abs(n - 5000) / 9000), fr = 12 + .003 * n, k = Math.max(.5, n / 1000); return (140 * shape + fr) * (1 - Math.exp(-.125 * x / k)) / (1 - Math.exp(-12.5 / k)) - fr; };
/** one step while the engine runs or stands. c: {idle, free, limit}; gives the acceleration of the car by the drive, m/s² */
export function drive(b, s, dt, {idle, free, limit}) {
  const x = s.throttle, rate = (x - s.lastX) / Math.max(dt, .001); s.lastX = x; if (rate > 120 && x > 30) s.pwr = true; else if (x < 25) s.pwr = false;
  const low = b.low.includes(s.sel), want = String(pick(b, s.sel, s.gear === 'N' || s.gear === 'R' ? 1 : s.gear, s.speed, x, s.odoff, s.pwr));
  if (want !== s.gear && s.change >= 1) { s.was = s.gear; s.change = 0; s.lag = want === 'N' ? 0 : s.gear === 'N' || s.gear === 'R' || want === 'R' ? b.lag[want === 'R' ? 'R' : 'D'] : 0; s.gear = want; }
  if (s.lag > 0) s.lag = Math.max(0, s.lag - dt); else s.change = Math.min(1, s.change + dt / .4);
  const e = s.change * s.change * (3 - 2 * s.change), R0 = b.ratio[s.was], R1 = b.ratio[s.gear], on = s.gear === 'N' || s.lag > 0 ? 0 : R0 && s.was !== 'R' && s.gear !== 'R' ? 1 : e, R = !R1 ? 0 : R0 && s.was !== 'R' && s.gear !== 'R' ? R0 + (R1 - R0) * e : R1;
  const wheel = s.speed / 3.6 / ROLL * RPM * b.final, turb = R * wheel; s.ratioNow = R;
  const L = b.lock[s.gear], may = L && s.change >= 1 && !s.brake && s.clt > 60 && s.sel === 'D' && s.running; s.locked = !!may && (L.full ? x > 85 || s.odoff || s.pwr : true) && s.speed > (s.locked ? L.off : L.on); s.lockup = near(s.lockup, s.locked ? 1 : 0, dt * 3); if (s.lockup < .01 && !s.locked) s.lockup = 0; if (s.lockup > .99 && s.locked) s.lockup = 1;
  s.nt = on >= 1 ? near(s.nt, turb, dt * 30) : on > 0 ? s.nt + (turb - s.nt) * Math.min(1, on * dt * 14) : near(s.nt, s.rpm * .97, dt * 3); if (s.nt < 1) s.nt = 0;
  if (!s.running) return s.speed > 0 && on ? -.25 : 0;          // no pump turns with the wheels: the box lets go
  if (on === 0) { s.rpm = near(s.rpm, s.revCut ? limit - 250 : free, dt * (x > 2 ? 3 : 2)); return 0; }
  const K0 = torque(100, b.stall) / b.stall ** 2, one = s.gear === '1' && !low; let Tt = 0; const n = 5;
  for (let k = 0; k < n; k++) {
    const h = dt / n, sr = s.nt / Math.max(s.rpm, 1), Te = s.revCut ? -12 - .003 * s.rpm : torque(x, s.rpm) + clamp((idle + 55 - s.rpm) * .25, 0, 60);
    const cap = sr <= 1 ? K0 * Math.min(1, (1 - sr) / .15) : one ? 0 : -K0 * Math.min(1, (sr - 1) / .15), Tp = cap * s.rpm ** 2, tr = sr < .87 ? 2 - sr / .87 : 1, c = s.lockup;
    s.rpm = Math.max(300, s.rpm + (Te - Tp * (1 - c)) * (1 - c) / .25 * h * RPM); if (c > 0) s.rpm = near(s.rpm, s.nt, c * h * 20 + (c === 1 ? 1 : 0)); Tt += (Tp * tr * (1 - c) + Te * c) / n;
  }
  return Tt * R * on * b.final * .88 / ROLL / KG;
}
/** the same three switches in the circuits: with the automatic the range switch on the gearbox does their work */
const WORDS = {interlock: ['Range switch on the gearbox (P or N)', 'The starter only turns with the lever in P or N: there the range switch on the gearbox closes its circuit.'], sw_neutral: ['Range switch on the gearbox (P or N)', 'Tells the computer that no gear is in.'], sw_clutch: ['Clutch switch (manual gearbox only)', 'A car with the automatic has no clutch pedal, so this switch is not there.']}, was = {};
export function words(BY, on) { for (const k in WORDS) { const e = BY[k]; if (!e) continue; was[k] ??= [e.name, e.info]; [e.name, e.info] = on ? WORDS[k] : was[k]; } }
