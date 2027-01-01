/* Moving explanations of what only the early cars have: the airflow meter with a flap, the throttle switch, the coils with a separate igniter (all 1.6 l, 1990-93)
   the cam angle sensor that works alone (1990-95) and the first ABS unit (1991-94, one valve for each way). `knows`: the model years these were made for. */
import {INK, Path, helix, loop, clamp, mix, soft, part, mod, press, add3, CYL_Y} from './car_explain_fx.js?v=1';
import spark from './car_explain_spark.js?v=1';
import sensors, {tooth, braking} from './car_explain_sensors.js?v=1';

/* ---- airflow meter with a flap. The flap's shaft stands upright at P, the big wing reaches 60 mm to the right wall, air flows to the front (-y) */
const P = [.340, -.050], WING = .060, ZC = .7035, RIGHT = .2845, open_ = a => 6 + 70 * Math.pow(clamp(a), .7), sig = a => 3.8 - 2.9 * Math.pow(clamp(a), .6);          // degrees; volts: 3.8 with the flap shut, about 3.3 at idle, then falling (viewer/pins.py)
const turn = (K, ids, deg) => K.move(ids, {axis: [0, 0, 1], at: [P[0], P[1], .70], deg}), MOVING = ['in_maf_flap', 'in_maf_wheel', 'in_maf_wiper'];
const flap = {
  knows: [1990, 1993], tints: {flap: ['#58a9e8', ['in_maf_flap']], spring: ['#e0a11a', ['in_maf_spring']], wiper: [INK.current, ['in_maf_wiper']], pump: ['#1c7c3c', ['in_maf_contact']], iat: ['#d3221a', ['in_maf_iat']]},
  solid: ['in_maf_body', 'in_maf_flap'], cut: [0, 0, 1, ZC + .0005], view: {dir: [-.05, -.42, 1], fit: [[.262, -.125, ZC], [.402, .012, ZC]], side: .25}, ctl: {kind: 'slider', label: 'Air for the engine'},
  make(K) {
    const {fx} = K, n = K.lite ? 80 : 150, air = fx.dots(n, .0020, INK.air, {glow: .5}), push = fx.arrow(.0024, INK.air, {top: true}), back = fx.arrow(.0020, '#e0a11a', {top: true}), wire = fx.run(new Path([[.3125, -.063, .7335], [.300, -.052, .7335], [.284, -.050, .7335], [.262, -.050, .7335]], 24), {r: .0009, gap: .005, color: INK.current, top: true}), pump = fx.run(new Path([[.344, -.0215, .7335], [.318, -.026, .7335], [.300, -.030, .7335], [.262, -.030, .7335]], 24), {r: .0011, gap: .006, color: '#1c7c3c', top: true}); let t0 = 0, w = 0;
    return S => {
      const a = S.x, th = a < .004 ? 0 : open_(a), dt = clamp(S.t - t0, 0, .2); t0 = S.t; S.th = th; S.v = sig(a); S.on = th > 3; w += dt * (.01 + .13 * a) * (a > .004 ? 1 : 0); turn(K, MOVING, th); K.tint('flap', .45); K.tint('spring', .7); K.tint('wiper', .75); K.tint('pump', S.on ? .8 : .12); K.tint('iat', S.k === 'iat' ? .85 : 0);
      // the big wing points this way; the air has to pass between its tip and the right wall
      const r = (174.3 + th) * Math.PI / 180, tx = P[0] + WING * Math.cos(r), ty = P[1] + WING * Math.sin(r), gap = Math.max(.0012, tx - RIGHT - .001), wide = y => { const up = y > P[1] ? 1 : 0, along = clamp((P[1] - y) / Math.max(.004, P[1] - ty)); let q = mix(.052, gap, along); if (y < ty) q = mix(gap, .050, soft((ty - y) / .030)); if (up) q = mix(gap < .01 ? .030 : .052, .052, soft((y - P[1]) / .02)); return q; };
      const flow = S.k === 'air' || S.k === 'iat'; air.set(i => { const L = .150, s = mod(i * .61803 * L + w, L), y = .018 - s, h = .06 + .88 * mod(i * .7549, 1); return [RIGHT + wide(y) * h, y, ZC - .0015 - .010 * mod(i * .5698, 1), Math.min(1, 8 * Math.min(s, L - s) / L + .1)]; }, flow && a > .004 ? 1 : 0);
      const m = (174.3 + th) * Math.PI / 180, c = [P[0] + .040 * Math.cos(m), P[1] + .040 * Math.sin(m)], d = [Math.cos(m + Math.PI / 2), Math.sin(m + Math.PI / 2)]; push.set([c[0] - d[0] * .030, c[1] - d[1] * .030, ZC], [c[0] - d[0] * .004, c[1] - d[1] * .004, ZC], S.k === 'air' ? .25 + .75 * a : 0); back.set([c[0] + d[0] * (.008 + .014), c[1] + d[1] * .022, ZC], [c[0] + d[0] * .004, c[1] + d[1] * .004, ZC], S.k === 'air' ? .3 + .5 * a : 0);
      wire.set(S.t * .012, S.k === 'track' ? .9 : 0); pump.set(S.t * .02, S.k === 'pump' && S.on ? 1 : 0);
    };
  },
  steps: [
    {n: 'The wind opens a door', k: 'air', dur: 9, x: press(.08, .55, .88, .995), still: .27, say: 'All air for the engine has to push this flap open, seen here from above with the lid cut off. A spring pushes it back. The more air flows, the further the flap stands open.', labels: [['Air from the filter', () => [.306, .006, ZC]], ['Flap', S => { const r = (174.3 + S.th) * Math.PI / 180; return [P[0] + .05 * Math.cos(r), P[1] + .05 * Math.sin(r), ZC]; }], ['On to the engine', () => [.314, -.116, ZC]], ['Second wing', S => { const r = (S.th - 34) * Math.PI / 180; return [P[0] + .042 * Math.cos(r), P[1] + .042 * Math.sin(r), ZC]; }]], note: 'The second wing sweeps through a closed pocket. That calms the flap, so it does not flutter with every stroke of the engine.'},
    {n: 'The angle becomes a voltage', k: 'track', dur: 9, x: press(.08, .55, .88, .995), still: .5, cut: null, solid: ['in_maf_flap', 'in_maf_wheel', 'in_maf_spring', 'in_maf_wiper', 'in_maf_board'], hide: ['in_maf_body'], view: {dir: [-.30, -.55, 1], fit: ['in_maf_wheel', 'in_maf_board'], side: .27}, say: 'On top of the flap\'s shaft, under a lid, a thin arm slides along a curved track. The voltage it picks up falls as the flap opens. From it the engine computer works out how much fuel to give.', labels: [['Arm on the shaft', 'in_maf_wiper'], ['Track', () => [.313, -.067, .7245]], ['Spring', () => [.352, -.036, .7300]], [S => S.v.toFixed(1) + ' V to the computer', () => [.274, -.050, .7335]]]},
    {n: 'It also starts the fuel pump', k: 'pump', dur: 7, x: u => .5 * soft(part(u, .35, .6)), still: .8, cut: null, solid: ['in_maf_flap', 'in_maf_wheel', 'in_maf_spring', 'in_maf_wiper', 'in_maf_board', 'in_maf_contact'], hide: ['in_maf_body'], view: {dir: [-.15, .75, 1], fit: ['in_maf_wheel', 'in_maf_contact'], side: .27}, say: 'As soon as the flap lifts, two thin contacts (green) meet and the fuel pump may run. If the engine stops, no air flows, the flap falls shut and the pump stops with it.', labels: [[S => S.on ? 'Contacts closed: pump runs' : 'Contacts open: pump off', 'in_maf_contact'], ['Wheel on the shaft', () => [.352, -.060, .7275]]]},
    {n: 'How warm is the air?', k: 'iat', dur: 7, x: [.35, .35], still: .5, solid: ['in_maf_iat'], say: 'Cold air is denser than warm air, but the flap cannot feel that. So a small bead (red) in the same air stream tells the computer the temperature.', labels: [['Air temperature sensor', 'in_maf_iat'], ['Flap', S => { const r = (174.3 + S.th) * Math.PI / 180; return [P[0] + .05 * Math.cos(r), P[1] + .05 * Math.sin(r), ZC]; }]]},
  ],
  values: [['Flap', S => Math.round(S.th) + '° open'], ['Signal', S => S.v.toFixed(1) + ' V'], ['Fuel pump switch', S => S.on ? 'closed' : 'open']], plot: {name: 'Signal against air', unit: ['air', 'V'], x: [0, 1], y: [0, 5], ticks: [0, 2.5, 5], whole: true, lines: [{f: sig}], at: S => S.x},
  note: 'About 3.8 V with the flap shut and 3.3 V at idle are typical values; the rest of the curve and the angles are an estimate.',
};
flap.steps[1].cut = flap.steps[2].cut = [0, 0, 1, .80];

/* ---- throttle switch: two contacts instead of a sensor (cars with the 5-speed gearbox) */
const FULL = .72, tswitch = {
  knows: [1990, 1993], tints: {finger: [INK.current, ['in_tps_wiper']]}, glass: ['in_tps', 'in_tb_body'], solid: ['in_tps_track', 'in_tps_wiper', 'in_tb_shaft', 'in_tb_plate', 'in_tb_cam'], view: {dir: [-.9, -1, .5], fit: ['in_tb_body', 'in_tps', 'in_tb_cam'], side: .26}, ctl: {kind: 'slider', label: 'Accelerator'},
  make(K) {
    const {fx} = K, b = K.box('in_tps_track'), c = b.c, X = b.lo[0] - .0008, idl = fx.ball([X, c[1] - .008, c[2] + .014], .0024, '#1c7c3c', {glow: .9}), pow = fx.ball([X, c[1] + .010, c[2] + .001], .0024, '#d3221a', {glow: .9}), leg = (dy, dz, col) => fx.run(new Path([[X, c[1] + dy, c[2] + dz], [X, c[1] + dy, c[2] - .008], [X, c[1] - .010, c[2] - .014], [X, c[1] - .022, c[2] - .010], [X, b.lo[1] - .020, c[2] - .002]], 24), {r: .0009, gap: .005, color: col, top: true}), w1 = leg(-.008, .014, '#1c7c3c'), w2 = leg(.010, .001, '#d3221a');
    const px = K.c('in_tb_plate'), air = [.014, -.014].map(h => fx.run(new Path([[px[0], px[1] - .09, px[2] + h], [px[0], px[1], px[2] + h * 1.4], [px[0], px[1] + .09, px[2] + h]], 24), {r: .0030, gap: .017, color: INK.air, arrow: true}));
    return S => { const x = S.x; S.idle = x < .02; S.full = x > FULL; K.hold({throttle: x}); const k = S.k !== 'body'; idl.visible = k && S.idle; pow.visible = k && S.full; w1.set(S.t * .02, k && S.idle ? 1 : 0); w2.set(S.t * .02, k && S.full ? 1 : 0); K.tint('finger', k ? .7 : 0); air.forEach(a => a.set(S.t * (.02 + .16 * x), !k && x > .02 ? .25 + .75 * x : 0)); };
  },
  steps: [
    {n: 'Pedal opens the plate', k: 'body', dur: 8, x: press(.1, .55, .85, .99), still: .68, say: 'Your foot pulls a wire. It turns a shaft with a round plate in the engine\'s air pipe: the further it opens, the more air flows in. A small switch sits on the end of the same shaft.', labels: [['Plate', 'in_tb_plate'], ['Wheel for the wire', 'in_tb_cam'], ['Switch', 'in_tps']]},
    {n: 'Foot off', k: 'idle', dur: 6, x: [.35, 0], over: [.1, .55], still: .85, view: {dir: [-1, -.12, .1], fit: ['in_tps'], side: .27}, hide: ['in_tb_*'], say: 'With the foot off the pedal the first contact closes (green). Now the computer holds the idle speed, or, if the car is rolling, cuts the fuel.', labels: [[S => S.idle ? 'Idle contact: closed' : 'Idle contact: open', S => S.at?.(-.008, .014)], ['Finger on the shaft', 'in_tps_wiper']]},
    {n: 'In between it knows little', k: 'mid', dur: 7, x: u => .06 + .56 * (.5 - .5 * Math.cos(u * 6.283)), still: .3, view: {dir: [-1, -.12, .1], fit: ['in_tps'], side: .27}, hide: ['in_tb_*'], say: 'In between both contacts are open. The computer does not know how far the plate is open: it goes by the airflow meter. The cars from 1994 on have a sensor here that shows every angle.', labels: [['Both contacts open', S => S.at?.(.002, .016)], ['Finger on the shaft', 'in_tps_wiper']]},
    {n: 'Foot down', k: 'full', dur: 6, x: [.4, 1], over: [.1, .55], still: .85, view: {dir: [-1, -.12, .1], fit: ['in_tps'], side: .27}, hide: ['in_tb_*'], say: 'Far down, the second contact closes (red). The computer adds extra fuel for full power.', labels: [[S => S.full ? 'Full throttle contact: closed' : 'Full throttle contact: open', S => S.at?.(.010, .001)], ['Finger on the shaft', 'in_tps_wiper']]},
  ],
  values: [['Plate', S => Math.round(82 * S.x) + '° open'], ['Idle wire', S => S.idle ? '0 V' : 'about 12 V'], ['Full throttle wire', S => S.full ? '0 V' : 'about 5 V']],
  note: 'For cars with the 5-speed gearbox; automatic cars have a real sensor. The angle at which the second contact closes is an estimate.',
};
{ const make = tswitch.make; tswitch.make = K => { const f = make(K), b = K.box('in_tps_track'); return S => { S.at ??= (dy, dz) => [b.lo[0] - .001, b.c[1] + dy, b.c[2] + dz]; f(S); }; }; }

/* ---- coils: as in the later cars (car_explain_spark.js), but the switch sits in a box of its own */
const later = spark.coils, IG = 'el_igniter', amps = later.steps[0].plot.lines[0].f, coils16 = {
  ...later, knows: [1990, 1993], maybe: [IG], tints: {primary: later.tints.primary, second: later.tints.second, core: later.tints.core, igniter: [INK.current, [IG]], second2: later.tints.second2}, solid: ['in_coil_14_core', 'in_coil_14_primary'], glass: ['in_coil_14'],
  make(K) { return later.make({...K, igniter: K.c('in_coil_14_primary'), far: true}); },
  steps: [
    {...later.steps[0], say: 'The engine computer tells the igniter to switch on. The igniter is a finned box by the right spring tower. Battery current flows through the thick primary winding of the coil and makes the iron core magnetic, in about four thousandths of a second.', labels: [['Primary winding', 'in_coil_14_primary'], ['Iron core', 'in_coil_14_core'], ['To the igniter', S => S.out]]},
    {...later.steps[1], say: 'The igniter switches off. The current stops and the magnetic field collapses at once. That jolt makes some ten thousand volts in the secondary winding: many thousand turns of hair-thin wire.', labels: [['Secondary winding', 'in_coil_14_secondary'], ['To the igniter', S => S.out]]},
    ...later.steps.slice(2),
  ],
};

/* ---- cam angle sensor: before OBD II the only sensor that knows where the engine stands */
const sgt = d => mod(d + 61, 180) < 70 ? 1 : 0, sgc = d => mod(d + 77, 720) < 72 || mod(d - 283, 720) < 143 ? 1 : 0;
const cas = {
  knows: [1990, 1995], tints: {cam: ['#e0a11a', ['hd_cas_drive']], bolt: [INK.current, ['hd_cas_bolt']]}, glass: ['hd_cas'], solid: ['hd_cas_drive', 'hd_cas_bolt'], view: {dir: [-.45, 1, .5], fit: ['hd_cas'], side: .26}, ctl: {kind: 'slider', label: 'Turn the crankshaft'},
  make(K) {
    const {fx} = K, b = K.box('hd_cas'), d = K.box('hd_cas_drive'), ax = d.c, cam = K.year < 1994 ? 'hd_cam_in' : 'hd_cam_ex', y = mix(b.lo[1], b.hi[1], .55), R = .021, disc = fx.lathe([[0, .003], [0, .024], [.0012, .024], [.0012, .003]], [ax[0], y, ax[2]], [0, 1, 0], '#e4e7ea'), slot = (from, to, r) => { const g = new K.THREE.TorusGeometry(r, .0016, 6, 24, (to - from) / 2 * Math.PI / 180); return {from, r, m: fx.mesh(g, fx.mat('#111111', {top: true}), 6)}; }, slots = [...[0, 1, 2, 3].map(i => slot(-61 + 180 * i, 9 + 180 * i, .0205)), slot(-77, -5, .0140), slot(283, 426, .0140)], eye = [.0205, .0140].map(r => fx.ball([ax[0], y + .0030, ax[2] + r], .0034, INK.current, {glow: 1.3, top: true})), e1 = [ax[0], y + .004, ax[2] + .0205], e2 = [ax[0], y + .004, ax[2] + .0140];
    return S => { const deg = S.x * 720; S.deg = deg; K.hold({crank: deg}); K.tint('cam', .7); K.tint('bolt', S.k === 'c' ? .8 : 0); for (const q of slots) { q.m.position.set(ax[0], y + .0014, ax[2]); q.m.rotation.set(Math.PI / 2, 0, 0); q.m.rotateZ(Math.PI / 2 + (q.from - deg) / 2 * Math.PI / 180); } S.e1 = e1; S.e2 = e2; S.e3 = [ax[0] - .018, y + .002, ax[2] - .010]; S.sgt = sgt(deg); S.g = sgc(deg); eye[0].visible = S.sgt; eye[1].visible = S.g; disc.visible = true; S.who = [1, 3, 4, 2][Math.floor(mod(deg, 720) / 180)]; };
  },
  steps: [
    {n: 'A disc on the camshaft', k: 'a', dur: 8, x: [0, .5], over: [0, 1], still: .4, say: 'This sensor sits at the rear end of a camshaft, which turns half as fast as the crankshaft. Inside, a thin disc with slots turns. Each slot that goes by makes a pulse.', labels: [['Cam angle sensor', 'hd_cas'], ['Disc with slots', S => S.e3]]},
    {n: 'Two signals', k: 'b', dur: 10, x: [0, 1], over: [0, 1], still: .3, say: 'The outer slots give four pulses in one turn of the disc, one for each half turn of the crankshaft. The inner slots give a long and a short pulse, so the computer knows which cylinder is next. These cars have no other sensor for this.', labels: [['Disc with slots', S => S.e3], [S => S.sgt ? 'Pulse: half a turn' : null, S => S.e1], [S => S.g ? 'Pulse: which cylinder' : null, S => S.e2]]},
    {n: 'Turned by hand', k: 'c', dur: 7, x: [.02, .02], still: .5, say: 'The whole sensor can be turned a little after its bolt is loosened. That shifts every spark earlier or later: this is how the ignition is set on these cars.', labels: [['Bolt', 'hd_cas_bolt'], ['Turn the sensor', S => S.e3]]},
  ],
  values: [['Crankshaft', S => Math.round(S.deg) + '°'], ['Next to fire', S => 'cylinder ' + S.who]],
  plot: {name: 'The two signals over two turns of the crankshaft', unit: ['degrees', ''], x: [0, 720], y: [0, 2.9], ticks: [], xt: [[0, '0'], [360, '360']], lines: [{f: d => 1.6 + sgt(d), color: '#000'}, {f: sgc, color: '#1f6fe0'}], at: S => S.deg}, note: 'The disc is drawn as an aid; its real slots are not modelled.',
};
/* ---- viscous limited slip differential, an option of the 1.6 cars with the manual gearbox */
const VC = [2.265, .300], NP = 5, OUT = '#2f7dff', IN = '#e0a11a', VR = [.0190, .0385];          // axis; pairs of plates drawn; inner and outer edge
const viscous = {
  knows: [1990, 1993], tints: {hub: [IN, ['op_vlsd_hub']], drum: [OUT, ['op_vlsd_case']]}, glass: ['op_vlsd_case'], solid: ['op_vlsd_hub', 'dr_ring_gear'], view: {dir: [-1, -.95, .5], fit: ['op_vlsd_case', 'dr_ring_gear', [-.105, ...VC]], side: .25}, ctl: {kind: 'slider', label: 'Right wheel: grips to slips'},
  make(K) {
    const {fx} = K, x0 = -.0126, plates = Array.from({length: NP * 2}, (_, i) => { const inn = i % 2, r0 = inn ? VR[0] : VR[0] + .005, r1 = inn ? VR[1] - .004 : VR[1]; return {inn, i, m: fx.lathe([[-.0004, r0], [-.0004, r1], [.0004, r1], [.0004, r0], [-.0004, r0]], [x0, ...VC], [1, 0, 0], inn ? IN : OUT, {metal: .4, rough: .45})}; });
    const mark = [OUT, IN].map(c => fx.dots(NP * 8, .0022, '#222', {glow: 0})), oil = fx.dots(K.lite ? 140 : 280, .0010, INK.oil, {glow: .4}), c = [INK.oil, INK.hot], at = (x, r, a) => [x, VC[0] + r * Math.sin(a), VC[1] + r * Math.cos(a)], arrows = [OUT, IN].map(q => [fx.arrow(.0036, q, {top: true}), fx.arrow(.0036, q, {top: true})]); let t0 = 0, a = 0, b = 0;
    return S => {
      const dt = clamp(S.t - t0, 0, .2), slip = S.x; t0 = S.t; const w = .7; a += dt * w; b += dt * (w + 2.6 * slip); S.slip = slip; const apart = .0075, px = i => x0 - .001 - i * apart; K.hold({wheel: a * 57.2958}); K.move('op_vlsd_hub', {axis: [1, 0, 0], at: [0, ...VC], deg: (b - a) * 57.2958}); K.tint('hub', .75); K.tint('drum', .3);
      for (const p of plates) p.m.position.set(px(p.i), ...VC); mark.forEach((d, n) => d.set(k => { const pl = Math.floor(k / 8) * 2 + n, r = n ? .0275 : .0318, q = (k % 8) / 8 * 6.2832 - (n ? b : a); return at(px(pl) - .0002, r, q); }));
      oil.o.material.color.set(c[0]).lerp(new K.THREE.Color(c[1]), slip); oil.o.material.emissive.copy(oil.o.material.color); oil.set(k => { const g = Math.floor(mod(k * .61803, 1) * (NP * 2 - 1)), r = mix(.0245, .0340, mod(k * .7549, 1)), q = k * 2.399 - (a + b) / 2, u = (mod(k * .4142, 1) - .5) * .6; return at(px(g + .5) + u * apart, r, q); });
      S.e = px(NP * 2 - 1); S.p1 = at(px(4), VR[1], -.5); S.p2 = at(px(9), .029, 1.0); S.p3 = at(px(4) - .004, .034, 3.4);
      const cur = (A, r, l, x, off) => A.forEach((ar, k) => { const q0 = off + k * 3.1416; ar.set(at(x, r, q0), at(x, r, q0 - l), l > .03 ? 1 : 0); }); cur(arrows[0], .046, .45, S.e - .010, .3); cur(arrows[1], .030, .45 + 1.1 * slip, S.e - .010, 1.6);
    };
  },
  steps: [
    {n: 'Plates in thick fluid', k: 'a', dur: 9, x: [0, 0], still: .5, say: 'This differential was an option. Beside its gears it holds a stack of thin steel plates in thick silicone fluid. The blue ones turn with the drum, the yellow ones with the right wheel. Straight on, all turn together and nothing rubs.', labels: [['Drum, turned by the engine', 'dr_ring_gear'], ['Plates of the drum', S => S.p1], ['Plates of the right wheel', S => S.p2], ['Silicone fluid', S => S.p3]]},
    {n: 'In a bend', k: 'b', dur: 7, x: [0, .15], over: [.1, .4], still: .8, say: 'In a bend one wheel runs a little faster than the other. The plates slide past each other slowly, and the fluid hardly holds them back.', labels: [['A little faster', S => S.p2], ['Fluid gives way', S => S.p3]]},
    {n: 'One wheel slips', k: 'c', dur: 9, x: [.15, 1], over: [.1, .5], still: .85, say: 'On ice the right wheel spins. Its plates now rush past the blue ones and drag the thick fluid along. The faster they go, the harder the fluid resists: it brakes the spinning wheel, and the other wheel gets more force.', labels: [['Spins', S => S.p2], ['Fluid drags, gets warm', S => S.p3], ['Held back by the fluid', S => S.p1]]},
  ],
  values: [['Right wheel against the drum', S => S.slip < .03 ? 'same speed' : S.slip < .3 ? 'a little faster' : 'much faster'], ['Drag of the fluid', S => S.slip < .03 ? 'none' : S.slip < .3 ? 'small' : 'strong']],
  note: 'An option on 1990 to 1993 cars with the manual gearbox. No source shows the inside of the unit: number, size and place of the plates are an estimate, and they are drawn pulled apart. The small gears are left out.',
};

/* ---- the first ABS unit: one valve for each way, with two strengths of current. The valves stand at x -.474 (rear), -.434 (front right), -.394 (front left), y .207, z .621 to .691 between the two blocks */
const VX = -.394, VY = .207, UNIT = ['br_abs_body', 'br_abs_unions'];
const abs3 = {
  knows: [1991, 1994], tints: {ring: ['#8fb3dd', ['br_absring_fl']], some: ['#e0a11a', ['br_abs_valve_3']], full: ['#d3221a', ['br_abs_valve_3']], pump: ['#e0a11a', ['br_abs_armature', 'br_abs_pumppistons']]},
  solid: ['br_absring_fl', 'br_abssensor_fl', 'br_disc_fl', 'su_hub_fl'], view: sensors.abs.view, ctl: sensors.abs.ctl,
  make(K) {
    const {fx} = K, wave = tooth(K), way = [[[-.478, .153, .610], [-.478, .185, .608], [-.470, VY - .006, .604], [VX - .012, VY - .006, .604], [VX, VY - .002, .608], [VX, VY, .621]], [[VX, VY, .691], [VX, VY, .706], [VX, .201, .716], [VX, .201, .733]], [[VX + .006, VY + .004, .621], [VX + .004, .220, .611], [-.434, .221, .610], [-.470, .221, .610]]].map(p => new Path(p, 28)), pipes = way.map(p => fx.fill(p, .0036, {a: '#efd9ae', b: '#d3221a'})), low = fx.run(way[2], {r: .0024, gap: .011, color: INK.press, top: true}), up = fx.run(new Path([[VX + .021, VY - .021, .625], [VX + .021, VY - .021, .688]], 8), {r: .0022, gap: .013, color: '#d3221a', arrow: true, top: true}); let t0 = 0, w = 0;
    return S => {
      const on = S.k === 'abs', dt = clamp(S.t - t0, 0, .2); t0 = S.t; let ph = 'open', v = S.x, p = 1; if (on) [ph, v, p] = braking(S.u); Object.assign(S, {v, ph, p}); w += dt * 60 * v; const drop = ph === 'drop', shut = ph === 'hold' || ph === 'hold2';
      K.hold({wheel: w, motor: {br_abs_armature: drop || ph === 'hold2' ? S.t * 200 : 0}}); K.tint('ring', .5); K.tint('some', shut ? .9 : 0); K.tint('full', drop ? .9 : 0); K.tint('pump', .6); wave(S, w, S.k === 'tooth' ? v : null);
      pipes.forEach((q, i) => { q.set(on && (i < 2 || drop) ? null : -1, [1, p, p * .6][i], 0, 0, 0); q.o.visible = on && (i < 2 || drop); }); low.set(S.t * .03, on && drop ? 1 : 0); up.set(S.t * .03, on && ph === 'press' ? 1 : 0);
    };
  },
  steps: [sensors.abs.steps[0],
    {n: 'Before a wheel locks', k: 'abs', dur: 12, still: .19, view: {dir: [-.18, -1, .34], fit: ['br_abs_body', 'br_abs_unions', 'br_abs_valve_1', 'br_abs_armature'], side: .27}, glass: [...UNIT, 'br_abs_motor'], plain: [...UNIT, 'br_abs_motor'], solid: ['br_abs_valve_1', 'br_abs_valve_2', 'br_abs_valve_3', 'br_abs_armature', 'br_abs_pumppistons'], hide: ['br_absring_fl', 'br_abssensor_fl', 'br_disc_fl', 'su_hub_fl', 'br_abs_plug', 'br_abs_bracket'],
      say: S => S.ph === 'press' ? 'You brake hard. The valve has no current, the way from the pedal to the wheel is open and the pressure at the wheel rises.' : S.ph === 'hold' ? 'The wheel turns much slower than the car: it is about to slide. The computer sends a small current. The valve shuts the way, and the pressure cannot rise further.' : S.ph === 'drop' ? 'Still too slow. With the full current the same valve also opens the way back and lets a little fluid out. A pump carries it off.' : 'The pressure is lower, the wheel turns up again. Then all starts anew, several times a second. You feel it in the pedal.',
      labels: [[S => S.ph === 'press' ? 'Valve for this wheel: open' : S.ph === 'drop' ? 'Lets fluid out' : 'Shut', 'br_abs_valve_3'], ['Front right', 'br_abs_valve_2'], ['Both rear wheels', 'br_abs_valve_1'], ['From the pedal', S => [-.478, .153, .610]], ['To the front left wheel', S => [VX, .201, .733]], ['Pump motor', 'br_abs_armature']],
      values: [['Current in the valve', S => S.ph === 'press' ? 'none' : S.ph === 'drop' ? 'full' : 'small'], ['Pressure at the wheel', S => S.ph === 'press' ? 'rises' : S.ph === 'drop' ? 'falls' : 'held']], plot: sensors.abs.steps[1].plot},
  ],
  note: 'Front left wheel. The unit of 1995 and later has two valves for this work. The channels inside the unit are drawn as an aid.',
};
export default {flap, tswitch, coils16, cas, viscous, abs3};
