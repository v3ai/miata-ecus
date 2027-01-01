/* Moving explanations: gear change, differential, damper, steering. */
import * as THREE from 'three';
import {INK, Path, clamp, mix, soft, part, mod, press, lerp3, add3, V} from './car_explain_fx.js?v=2';

/* ---- synchroniser: second to third gear */
const R2 = 1.8881987577639752, R3 = 1.330532212885154, AXS = [0, 0, .345];
const synchro = {
  knows: [1990, 2005], frame: {piece: 'gb_ring3', at: [0, .511, .345]},
  tints: {ring: ['#e0a11a', ['gb_ring3']], sleeve: ['#1f6fe0', ['gb_sleeve_34']], gear: ['#d3221a', ['gb_gear3']]}, solid: ['gb_mainshaft', 'gb_hub_34', 'gb_sleeve_34', 'gb_ring3', 'gb_gear3', 'gb_keys_34', 'gb_input_shaft', 'gb_ring4', 'gb_key_springs_34'], cut: [1, 0, 0, 0], view: {dir: [1, -.16, .22], fit: [[0, .480, .340], [0, .542, .398]], side: .26}, ctl: {kind: 'slider', label: 'Gear lever: neutral to third'},
  make(K) {
    const {fx} = K, push = [fx.arrow(.0016, INK.force, {top: true}), fx.arrow(.0016, INK.force, {top: true})], heat = fx.dots(40, .0011, INK.heat, {glow: 1.5}); let t0 = 0, out = 0, inn = 0;
    return S => {
      const x = S.x, dt = clamp(S.t - t0, 0, .2); t0 = S.t; const rub = soft(part(x, .18, .34)), same = soft(part(x, .34, .66)), lock = soft(part(x, .70, .98)); S.same = same; S.rub = rub; S.lock = lock; const w = 60, r = mix(R2, R3, same); S.ratio = r / R3; out += w * dt; inn += w * r * dt; if (out > 36000) out = inn = 0;
      if (x > .67) inn = Math.round((inn / R3 - out) / 10) * 0 + (inn); K.hold({output: out, input: inn}); const d = .0082 * (part(x, .06, .22) * .28 + lock * .72); K.move('gb_sleeve_34', {by: [0, d, 0]}); K.move('gb_ring3', {by: [0, .0014 * rub, 0], axis: [0, 1, 0], at: AXS, deg: 6 * rub * (1 - lock)});
      K.tint('ring', .35 + .5 * rub * (1 - lock)); K.tint('sleeve', .5); K.tint('gear', .5); const p = x > .05 && x < .99 ? 1 : 0; push.forEach((a, i) => { const z = .345 + (i ? -.056 : .056); a.set([0, .489 + d, .345 + (i ? -.0475 : .0475)], [0, .503 + d, .345 + (i ? -.0475 : .0475)], p); });
      heat.set(i => { const a = i * 3.58 + S.t * .6, j = mod(i * .618 + S.t * .8, 1), q = .037 + .012 * j; return Math.cos(a) < .86 ? null : [q * Math.sin(a), .5115 + .002 * Math.sin(i), .345 + q * Math.cos(a), 1 - j * .6]; }, rub * (1 - same) > .08);
    };
  },
  steps: [
    {n: 'Two speeds', dur: 7, x: [0, .10], still: .6, say: 'Changing from second to third. The red gear turns freely on the shaft and is too fast. The blue sleeve turns with the shaft and the wheels. If they met like this, the teeth would grind.', labels: [['Gear for third: too fast', S => [0, .527, .374]], ['Sleeve: turns with the wheels', S => [0, .4965 + .002 * S.x, .3845]], ['Brass ring', S => [0, .5105, .3775]], ['Shaft to the wheels', S => [0, .52, .350]]]},
    {n: 'Rubbing', dur: 8, x: [.10, .66], over: [.05, .9], still: .5, say: 'Your hand pushes the sleeve towards the gear. First it presses the brass ring onto a cone on the gear. The ring is a small brake: it rubs until both turn at the same speed. As long as they do not, its teeth bar the way.', labels: [['Brass ring rubs on the cone', S => [0, .5118, .3775]], ['Pushed by the fork', S => [0, .492 + .002 * S.x, .3925]], [S => S.same > .97 ? 'Same speed now' : 'Gear slows down', S => [0, .527, .374]]]},
    {n: 'Locked', dur: 7, x: [.66, 1], over: [.1, .7], still: .9, say: 'Now both turn alike. The ring lets the sleeve through, and its teeth slide over the small teeth of the gear. The gear is locked to the shaft: third gear is in.', labels: [['Sleeve joins shaft and gear', S => [0, .503 + .0082 * S.lock, .391]], ['Third gear drives', S => [0, .527, .374]]]},
  ],
  values: [['Gear, compared with the shaft', S => S.same > .98 ? 'same speed' : S.ratio.toFixed(2) + ' times as fast'], ['Third gear', S => S.lock > .8 ? 'in' : 'not in yet']],
  plot: {name: 'Speed of the gear while the ring rubs', unit: ['way of the lever', 'times the shaft'], x: [0, 1], y: [.8, 1.6], ticks: [1, 1.5], whole: true, lines: [{f: x => mix(R2, R3, soft(part(x, .34, .66))) / R3, color: '#d3221a'}], at: S => S.x}, note: 'With the clutch pedal down, so that the engine does not disturb. Shown much slower; how fast the ring works is drawn as an example. The brass ring moves 1.5 mm.',
};

/* ---- differential */
const DC = [0, 2.265, .300];
// what turns with each side gear: the shaft of the joint itself, or the short shaft with a flange that the early half shafts are bolted to
const FL = Object.fromEntries(['l', 'r'].map(s => [s, window.car?.ID.has('dr_output_flange_' + s) ? 'dr_output_flange_' + s : 'dr_inner_housing_' + s]));
const XF = FL.l.includes('flange') ? .165 : .215;          // where the arrows go round
const diff = {
  knows: [1990, 1995],
  tints: {l: ['#1f6fe0', ['dr_side_gear_l', FL.l]], r: ['#d3221a', ['dr_side_gear_r', FL.r]], sp: ['#e0a11a', ['dr_spider_gear_f', 'dr_spider_gear_b']]}, glass: ['dr_diff_case'], plain: ['dr_diff_case'], solid: ['dr_pinion', 'dr_ring_gear', 'dr_side_gear_l', 'dr_side_gear_r', 'dr_spider_gear_f', 'dr_spider_gear_b', 'dr_spider_shaft', FL.l, FL.r],
  view: {dir: [-.45, -1, .62], fit: ['dr_ring_gear', FL.l, FL.r], side: .22}, ctl: {kind: 'slider', label: 'Straight on to tight bend'},
  make(K) {
    const {fx} = K, ar = [1, -1].map(s => fx.run(new Path(Array.from({length: 19}, (_, i) => { const a = (-1.2 + i / 18 * 4.1); return [s * XF, 2.265 - .052 * Math.sin(a), .300 + .052 * Math.cos(a)]; })), {r: .0045, gap: .020, arrow: true, color: s > 0 ? '#1f6fe0' : '#d3221a'})), inp = fx.run(new Path(Array.from({length: 19}, (_, i) => { const a = -1.4 + i / 18 * 4.4; return [.047 * Math.sin(a), K.year < 1994 ? 2.045 : 1.997, .272 + .047 * Math.cos(a)]; })), {r: .004, gap: .018, arrow: true}); let t0 = 0, c = 0, d = 0;
    return S => {
      const k = S.k, x = S.x, dt = clamp(S.t - t0, 0, .2); t0 = S.t; const w = k === 'ice' ? 26 : 46, q = k === 'ice' ? 1 : .5 * x; S.q = q; c += w * dt; d += w * q * dt; K.hold({wheel: c, output: c * (K.engine.final || 4.1)}); const mv = (ids, s) => K.move(ids, {axis: [1, 0, 0], at: DC, deg: s * d}); mv(['dr_side_gear_l', FL.l], 1); mv(['dr_side_gear_r', FL.r], -1); K.move('dr_spider_gear_f', {axis: [0, 1, 0], at: DC, deg: 7.5 + d * 14 / 10}); K.move('dr_spider_gear_b', {axis: [0, 1, 0], at: DC, deg: 7.5 - d * 14 / 10});
      for (const n of ['l', 'r', 'sp']) K.tint(n, .55); ar[0].set(c * .00006 * 14 * (1 + q), clamp(.35 + .65 * (1 + q) / 1.5)); ar[1].set(c * .00006 * 14 * (1 - q), q > .97 ? 0 : clamp(.35 + .65 * (1 - q) / 1.5)); inp.set(c * .0025, .8);
    };
  },
  steps: [
    {n: 'Straight on', k: 'run', dur: 7, x: [0, 0], still: .5, say: 'The engine drives the small bevel gear, and that turns the big ring gear with its cage. Straight on, the cage and both wheels turn as one block. The two yellow gears only push; they do not turn on their pin.', labels: [['From the engine', 'dr_pinion'], ['Ring gear with cage', S => [.034, 2.330, .352]], ['Left wheel', S => [XF - .045, 2.265, .335]], ['Right wheel', S => [.045 - XF, 2.265, .335]]]},
    {n: 'In a bend', k: 'run', dur: 9, x: [0, 1], over: [.1, .5], still: .7, say: 'In a right-hand bend the left wheel has the longer way and must turn faster. Now the yellow gears roll between the two others: what the left wheel gains, the right wheel loses. Both are still pushed with the same force.', labels: [['Yellow gears roll', S => [0, 2.238, .322]], [S => S.q > .02 ? 'Left wheel: faster' : 'Left wheel', S => [XF - .045, 2.265, .335]], [S => S.q > .02 ? 'Right wheel: slower' : 'Right wheel', S => [.045 - XF, 2.265, .335]]]},
    {n: 'One wheel on ice', k: 'ice', dur: 8, still: .5, say: 'The weak side: if the left wheel stands on ice it spins twice as fast and the right one stands still. Both get the same small push, too little to move the car.', labels: [['On ice: spins', S => [XF - .045, 2.265, .335]], ['On dry road: stands still', S => [.045 - XF, 2.265, .335]]]},
  ],
  values: [['Left wheel', S => Math.round(100 * (1 + S.q)) + ' %'], ['Right wheel', S => Math.round(100 * (1 - S.q)) + ' %']], note: 'In per cent of the speed of the cage. The usual open differential is shown. Tight bends are drawn stronger than they are.',
};

/* ---- damper and spring, front left */
const DA = [.556, -.003, .208], DB = [.4905, .027, .641], DU = V(DB).sub(V(DA)).normalize(), DN = V([0, -1, 0]).addScaledVector(DU, DU.y).normalize(), DCUT = [DN.x, DN.y, DN.z, DN.dot(V(DA))];
const damper = {
  knows: [1999, 2005],
  tints: {oil: [INK.oil, ['su_damper_piston_fl']], spring: ['#1f6fe0', ['su_spring_fl']]}, solid: ['su_damper_body_fl', 'su_damper_tube_fl', 'su_damper_rod_fl', 'su_damper_piston_fl', 'su_damper_basevalve_fl', 'su_damper_guide_fl', 'su_damper_seal_fl', 'su_spring_fl', 'su_arm_lower_fl'], cut: DCUT, view: {dir: [.12, -1, .12], fit: ['su_damper_body_fl', [.483, .02, .657]], side: .27}, ctl: {kind: 'slider', label: 'Wheel: down to up'},
  make(K) {
    const {fx} = K, dots = fx.dots(K.lite ? 60 : 120, .0021, INK.oil, {glow: .2, top: false}), jet = [-1, 1].map(() => fx.arrow(.0016, INK.press, {top: true})), whe = fx.arrow(.006, INK.force, {top: true}), side = V([1, 0, 0]).addScaledVector(DU, -DU.x).normalize(), at = (id, along, out, front = -.0005) => { const c = K.now(id), v = V(c).addScaledVector(DU, along).addScaledVector(side, out).addScaledVector(DN, front); return v.toArray(); };
    return S => {
      const x = S.x; K.hold({susp_fl: 2 * x - 1}); const vel = S.vel = clamp((S.rate || 0) * 3.2, -1, 1); K.tint('oil', .5); K.tint('spring', .35);
      const v = clamp(Math.abs(vel) * 1.4), up = vel > 0; jet.forEach((a, i) => { const o = (i ? 1 : -1) * .0095; a.set(at('su_damper_piston_fl', up ? -.010 : .022, o), at('su_damper_piston_fl', up ? .022 : -.010, o), v > .08 ? v : 0); }); const h = K.now('su_arm_lower_fl', [.60, -.02, .19]); whe.set(add3(h, [.055, -.03, up ? -.05 : .05]), add3(h, [.055, -.03, up ? .02 : -.02]), v > .08 ? 1 : 0);
      const base = V(K.now('su_damper_basevalve_fl')), pis = V(K.now('su_damper_piston_fl')), top = V(K.now('su_damper_guide_fl')); dots.set(i => { const f = mod(i * .61803, 1), o = (mod(i * .7549, 1) - .5) * .024, p = base.clone().lerp(top, .04 + f * .93); if (p.distanceTo(pis) < .011) return null; if (f > 0 && p.clone().sub(pis).dot(DU) > 0 && Math.abs(o) < .0068) return null; p.addScaledVector(side, o).addScaledVector(DN, -.001); return p.toArray(); }, true);
    };
  },
  steps: [
    {n: 'The spring carries', dur: 7, x: u => .5 + .32 * Math.sin(u * 6.283), still: .25, say: 'The spring (blue) carries the car and lets the wheel move over bumps. Alone, it would go on bouncing for a long time. Inside it sits the damper, here cut open: a piston in a tube of oil.', labels: [['Spring', S => [.459, .02, .536]], ['Damper', S => [.515, .013, .47]], ['Arm to the wheel', S => [.60, -.02, .185]]]},
    {n: 'Wheel goes up', dur: 6, x: [.12, .9], over: [.05, .95], still: .5, view: {dir: [.12, -1, .12], fit: [[.575, -.01, .215], [.475, .02, .49]], side: .27}, say: 'A bump pushes the wheel up. The piston goes down into the oil, and the oil must squeeze through small holes with springy discs on them. That takes force: the movement is braked and turned into a little heat.', labels: [['Oil squeezes through', 'su_damper_piston_fl'], ['Oil', S => [.535, .006, .33]], ['Foot valve', 'su_damper_basevalve_fl', {side: 'l'}], ['Rod', S => K0(S)]]},
    {n: 'Wheel goes down', dur: 6, x: [.9, .12], over: [.05, .95], still: .5, view: {dir: [.12, -1, .12], fit: [[.575, -.01, .215], [.475, .02, .49]], side: .27}, say: 'The spring pushes the wheel down again. Now the oil goes the other way through a second set of holes. These are narrower, so the car does not jump up behind the bump but settles after one movement.', labels: [['Oil goes back', 'su_damper_piston_fl'], ['Spring pushes', S => [.473, .02, .448]]]},
  ],
  values: [['Wheel', S => Math.abs(S.vel || 0) < .05 ? 'still' : S.vel > 0 ? 'going up' : 'going down']], note: 'Front left, cut along the middle. Dots stand for the oil that fills the tube.',
};
function K0() { return [.514, .016, .45]; }

/* ---- power steering */
const steering = {
  knows: [1990, 2005],
  tints: {rack: ['#c9ced4', ['su_rack_bar']], pin: ['#e0a11a', ['su_pinion']], pis: [INK.press, ['su_rack_piston']]}, glass: ['su_rack_housing'], solid: ['su_rack_bar', 'su_rack_piston', 'su_pinion', 'su_tierod_inner_fl', 'su_tierod_inner_fr', 'su_tierod_end_fl', 'su_tierod_end_fr', 'su_upright_fl', 'su_upright_fr', 'su_rack_pipes', 'su_tierod_socket_fl', 'su_tierod_socket_fr', 'br_disc_fl', 'br_disc_fr'], view: {dir: [.10, -1, .8], fit: ['su_tierod_end_fl', 'su_tierod_end_fr', 'br_disc_fl', 'br_disc_fr'], side: .12}, ctl: {kind: 'slider', label: 'Steering wheel: right to left'},
  make(K) {
    const {fx} = K, A = [1, 0, 0], a = fx.gas(A, .0172), b = fx.gas(A, .0172), y = -.056, z = .200, s0 = K.box('su_rack_holder').hi[0], s1 = K.box('su_rack_seals').hi[0] - .006, push = fx.arrow(.005, INK.press, {top: true}), hand = fx.run(new Path(Array.from({length: 15}, (_, i) => { const ax = V([.3029, .5836, .7535]).normalize(), u = V([1, 0, 0]).addScaledVector(ax, -ax.x).normalize(), w = ax.clone().cross(u), q = -2 + i / 14 * 4; return V([.215, -.0445, .1912]).addScaledVector(ax, .062).addScaledVector(u, .024 * Math.cos(q)).addScaledVector(w, .024 * Math.sin(q)).toArray(); })), {r: .0034, gap: .014, arrow: true});
    return S => {
      const v = 2 * S.x - 1; K.hold({steer: v}); const vel = S.vel = clamp((S.rate || 0) * 3, -1, 1); const px = -.066 + .0605 * v, p = Math.abs(vel) > .06 ? clamp(Math.abs(vel) * 1.4) : 0, left = vel > 0; S.press = p; K.tint('pin', .6); K.tint('pis', .5); K.tint('rack', 0); const hi = '#d3221a', lo = '#efd9ae';
      a.set([s0, y, z], [px - .010, y, z], left && p ? hi : lo, .28 + .5 * (left ? p : 0)); b.set([px + .010, y, z], [s1, y, z], !left && p ? hi : lo, .28 + .5 * (left ? 0 : p)); const d = left ? 1 : -1; push.set([px - d * .055, y, z + .0], [px - d * .012, y, z], S.k === 'help' ? p : 0); hand.set(v * .12, p ? 1 : .4);
    };
  },
  steps: [
    {n: 'Round to sideways', k: 'gear', dur: 8, x: u => .5 + .5 * Math.sin(u * 6.283), still: .16, say: 'The steering shaft turns a small gear (yellow). Its teeth push a long toothed bar sideways, and the rods at its ends turn both front wheels.', labels: [['Small gear on the steering shaft', 'su_pinion'], ['Toothed bar', S => [.06 + .0605 * (2 * S.x - 1), -.066, .205]], ['Rod to the wheel', 'su_tierod_inner_fr'], ['Turns the wheel', 'br_disc_fl']]},
    {n: 'Oil helps', k: 'help', dur: 9, x: u => .5 + .5 * Math.sin(u * 6.283), still: .12, view: {dir: [.10, -1, .55], fit: ['su_rack_housing'], side: .2}, hide: ['br_disc_*', 'su_upright_*'], say: 'A piston sits on the bar inside a tube full of oil. As soon as you turn the wheel, a valve at the small gear sends high pressure from the pump (red) to one side of the piston. The oil pushes, you only steer.', labels: [['Piston on the bar', 'su_rack_piston'], [S => S.press > .1 ? 'High pressure pushes' : null, S => [-.066 + .0605 * (2 * S.x - 1) + (S.vel > 0 ? -.045 : .045), -.056, .212]], ['Pipes from the valve', S => [.02, -.050, .226]], ['Valve and small gear', 'su_pinion']]},
  ],
  values: [['Wheels', S => Math.abs(2 * S.x - 1) < .03 ? 'straight' : S.x > .5 ? 'to the left' : 'to the right'], ['Oil pressure', S => S.press > .1 ? 'high on one side' : 'low']], note: 'The pump can give 7.6 to 8.3 MPa (Mazda, 1990 manual). The colour shows which side is pressed, not a measured value.',
};
export default {synchro, diff, damper, steering};
