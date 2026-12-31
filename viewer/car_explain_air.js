/* Moving explanations: idle valve, airflow meter, fuel pump with pressure regulator, EGR valve. */
import * as THREE from 'three';
import {INK, Path, helix, clamp, mix, soft, part, mod, press, lerp3, add3, V} from './car_explain_fx.js?v=1';

const hex = (a, b, k) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), clamp(k)).getHexString();
/** Dots that stream along a path in a tube of radius r. */
const stream = (fx, pts, n, r, size, color, o) => { const p = pts instanceof Path ? pts : new Path(pts, 60), d = fx.dots(n, size, color, {glow: .35, ...o}), q = new THREE.Vector3(), t = new THREE.Vector3(), u = new THREE.Vector3(), w = new THREE.Vector3(); return {d, set(way, on = 1, wide) { d.set(i => { if ((i * .618034) % 1 > on) return null; const s = mod(i / n * p.len + way, p.len); p.at(s, q, t); u.set(Math.abs(t.x) < .8 ? 1 : 0, Math.abs(t.x) < .8 ? 0 : 1, 0).cross(t).normalize(); w.copy(t).cross(u); const a = i * 3.58041, e = r * Math.sqrt((i * .754878) % 1) * (wide ? wide(s / p.len) : 1); return [q.x + e * (Math.cos(a) * u.x + Math.sin(a) * w.x), q.y + e * (Math.cos(a) * u.y + Math.sin(a) * w.y), q.z + e * (Math.cos(a) * u.z + Math.sin(a) * w.z), Math.min(1, 12 * Math.min(s, p.len - s) / p.len + .1)]; }, on > .01); }}; };

/* ---- idle valve */
const ZI = .617;
const idle = {
  tints: {coil: [INK.current, ['in_bac_coil']], pl: [INK.field, ['in_bac_plunger']], wax: ['#d3221a', ['in_bac_wax']]}, solid: ['in_bac_body', 'in_bac_case', 'in_bac_coil', 'in_bac_plunger', 'in_bac_spring', 'in_bac_wax'], cut: [0, 0, 1, ZI], view: {dir: [.05, -.5, 1], fit: [[-.310, -.21, ZI], [-.178, -.115, ZI]], side: .25}, ctl: {kind: 'slider', label: 'On time of the coil'},
  make(K) {
    const {fx} = K, y = -.156, a = stream(fx, [[-.224, -.222, .619], [-.224, -.172, .619], [-.228, -.158, .619], [-.244, -.152, .620], [-.250, -.142, .624], [-.260, -.134, .634], [-.272, -.132, .650]], K.lite ? 50 : 90, .0058, .0016, INK.air), b = stream(fx, [[-.224, -.222, .619], [-.224, -.172, .619], [-.226, -.148, .619], [-.240, -.136, .620], [-.252, -.136, .626], [-.262, -.134, .636], [-.272, -.130, .650]], K.lite ? 40 : 70, .0052, .0016, INK.air), cur = fx.run(new Path(helix([-.296, y, .616], [-.272, y, .616], .0168, 5).p), {r: .0010, gap: .005}), pull = fx.arrow(.0022, INK.field, {top: true}), pl = K.c('in_bac_plunger'); let t0 = 0, w1 = 0;
    return S => {
      const k = S.k, duty = k === 'cold' ? .3 : S.x, warm = k === 'cold' ? soft(part(S.u, .2, .85)) : 1, dt = clamp(S.t - t0, 0, .2); t0 = S.t; const op = k === 'shut' ? .3 : duty; S.op = op; S.warm = warm; const on = mod(S.t * 1.4, 1) < Math.max(.04, duty); w1 += dt * .035 * (.4 + op);
      K.move('in_bac_plunger', {by: [.0042 * op, 0, 0]}); K.move('in_bac_wax', {by: [-.0036 * warm, 0, 0]}); K.tint('coil', on ? .8 : .15); K.tint('pl', .5); K.tint('wax', warm * .6); cur.set(S.t * .02, on ? 1 : 0); a.set(w1, .15 + .85 * op); b.set(w1, 1 - warm); pull.set([-.262, y, ZI + .004], [-.262 + .006 + .012 * op, y, ZI + .004], k === 'cold' ? 0 : op);
    };
  },
  steps: [
    {n: 'A way round the plate', k: 'shut', dur: 7, x: [.3, .3], still: .5, say: 'With your foot off the pedal the throttle plate is shut. So that the engine does not die, a little air (blue) goes round the plate through this small housing. It is cut open here, seen from above.', labels: [['Air in, from before the plate', S => [-.224, -.205, ZI]], ['Valve', S => [-.246, -.156, ZI]], ['Air on to the engine', S => [-.262, -.134, ZI]], ['Magnet coil', 'in_bac_coil']]},
    {n: 'The computer sets the gap', k: 'coil', dur: 9, x: u => .15 + .8 * (.5 - .5 * Math.cos(u * 6.283)), still: .5, say: 'The engine computer switches the coil on and off very quickly. The longer it is on each time, the stronger it pulls the valve against its spring, and the more air gets through. With lamps or air conditioning on, the engine needs more.', labels: [['Magnet coil', 'in_bac_coil'], ['Pull', S => [-.256, -.156, ZI]], [S => S.op > .5 ? 'Wide open: more air' : 'Small gap: little air', S => [-.241 + .004 * S.op, -.156, ZI]], ['Spring', 'in_bac_spring']]},
    {n: 'Extra air when cold', k: 'cold', dur: 8, still: .15, view: {dir: [.05, -.5, 1], fit: [[-.262, -.195, ZI], [-.185, -.115, ZI]], side: .25}, say: 'A cold engine needs even more air. Beside it sits a capsule of wax in the cooling water. Cold wax is small and a second gap stands open. As the water warms, the wax swells and pushes that gap shut.', labels: [['Wax capsule', S => [-.202, -.134, ZI]], [S => S.warm < .5 ? 'Cold: open' : 'Warm: shut', S => [-.228, -.134, ZI]], ['Valve with the coil', S => [-.246, -.156, ZI]]]},
  ],
  values: [['Coil', S => S.k === 'cold' ? 'on in part' : Math.round((S.k === 'shut' ? .3 : S.x) * 100) + ' % on'], ['Coil resistance', S => '10.7 to 12.3 Ω']], note: 'The gaps are drawn larger than they are; the way of the air inside is taken from this model. Switching is shown very much slower.',
};

/* ---- airflow meter */
const XM = .313, flowV = f => .5 + 3.9 * Math.pow(clamp(f), .38);                // the same curve as pin 3B in electrical.js
const maf = {
  tints: {hot: ['#ff5a1f', ['in_maf_hotwire']], ref: [INK.air, ['in_maf_compensator']], board: ['#1c7c3c', ['in_maf_board']]}, solid: ['in_maf_body', 'in_maf_bypass', 'in_maf_hotwire', 'in_maf_compensator', 'in_maf_iat', 'in_maf_board', 'in_maf_cover'], cut: [-1, 0, 0, -XM - .0], view: {dir: [-1, -.12, .12], fit: [[XM, -.17, .633], [XM, -.02, .745]], side: .24}, ctl: {kind: 'slider', label: 'Air for the engine'},
  make(K) {
    const {fx} = K, n = K.lite ? 90 : 170, big = fx.dots(n, .0019, INK.air, {glow: .5}), sm = fx.dots(46, .0017, INK.air, {glow: .5}), mats = [sm.o.material], glow = fx.gas([0, 0, 1], .0042), cur = fx.run(new Path([[XM - .002, -.103, .727], [XM - .002, -.103, .680]]), {r: .0009, gap: .005, top: true}); const warm = fx.dots(26, .0017, INK.heat, {glow: 1}); let t0 = 0, w = 0;
    return S => {
      const f = .03 + .97 * S.x, dt = clamp(S.t - t0, 0, .2); t0 = S.t; w += dt * (.012 + .13 * f); S.v = flowV(f); K.tint('hot', .9); K.tint('ref', .5); K.tint('board', .3); cur.set(S.t * (.01 + .05 * Math.pow(f, .4)), .4 + .6 * f); glow.set([XM, -.103, .679], [XM, -.103, .711], INK.heat, .3);
      const y0 = .020, L = .23; big.set(i => { const s = mod(i * .61803 * L + w, L), h = mod(i * .7549, 1), z = .646 + .068 * h, y = y0 - s; if (y > -.128 && y < -.038 && z > .672) return null; return [XM - .001 + (mod(i * .5698, 1) - .5) * .02, y, z]; }); sm.set(i => { const s = mod(i * .61803 * .1 + w, .1), y = -.020 - s, z = .682 + .026 * mod(i * .7549, 1); return y < -.101 ? null : [XM - .002, y, z]; }); warm.set(i => { const s = mod(i * .61803 * .055 + w, .055), y = -.103 - s; return [XM - .002, y, .682 + .026 * mod(i * .7549, 1), 1 - s / .06]; });
    };
  },
  steps: [
    {n: 'A hot wire in the wind', dur: 7, x: [.1, .1], still: .5, say: 'All air for the engine flows through this meter, cut open here. A small part goes through a tube in the middle, past a tiny element that is heated electrically.', labels: [['Heated element', 'in_maf_hotwire'], ['Measuring tube', S => [XM, -.060, .676]], ['Air from the filter', S => [XM, -.034, .652]], ['On to the engine', S => [XM, -.152, .655]], ['Electronics', 'in_maf_board']]},
    {n: 'More air cools more', dur: 9, x: [.1, 1], over: [.1, .7], still: .8, say: 'Air carries the heat away (orange). The electronics always keep the element the same amount hotter than the air. The more air streams by, the more current that takes, and that is the signal to the engine computer.', labels: [['Heat is carried away', S => [XM, -.118, .690]], ['More current to stay hot', S => [XM, -.103, .718]], ['Signal to the computer', S => [XM, -.110, .735]]]},
    {n: 'How warm is the air?', dur: 7, x: [.5, .5], still: .5, say: 'A second element just before it feels the temperature of the air itself, so cold air is not mistaken for more air. A third, separate sensor tells the computer the air temperature.', labels: [['Heated element', 'in_maf_hotwire'], ['Feels the air', 'in_maf_compensator'], ['Air temperature sensor', 'in_maf_iat']]},
  ],
  values: [['Signal', S => S.v.toFixed(1) + ' V']], plot: {name: 'Signal against air', unit: ['air', 'V'], x: [0, 1], y: [0, 5], ticks: [0, 2.5, 5], whole: true, lines: [{f: flowV}], at: S => .03 + .97 * S.x}, note: 'The curve is an estimate with the right shape: steep at first, then flatter.',
};

/* ---- fuel pump and pressure regulator */
const PX = [0, .2669, .9637], PC = [.098, 1.9118, .3333], pa = s => [PC[0], PC[1] + PX[1] * s, PC[2] + PX[2] * s], ZR = .7085;
const fuelpump = {
  knows: [1990, 1993],
  tints: {rotor: [INK.current, ['ex_pump_rotor']], imp: ['#e0a11a', ['ex_pump_impeller']], dia: ['#1f6fe0', ['in_fpr_diaphragm']], val: ['#e0a11a', ['in_fpr_valve']]}, glass: ['ex_pump_case', 'ex_pump_cap', 'ex_pump_strainer'], plain: ['ex_pump_strainer'], solid: ['ex_pump_rotor', 'ex_pump_impeller', 'ex_pump_magnets', 'ex_pump_carrier', 'ex_pump_plate'], view: {dir: [-.95, -.55, .25], fit: ['ex_pump_case', 'ex_pump_cap', 'ex_pump_strainer'], side: .26}, ctl: {kind: 'slider', label: 'Fuel the engine uses'},
  make(K) {
    const {fx} = K, n = K.lite ? 60 : 110, up = stream(fx, [[.10, 1.868, .275], [.099, 1.895, .290], pa(-.024), pa(-.010), pa(.030), pa(.050), pa(.072), pa(.090)], n, .0125, .0017, INK.fuel), swirl = fx.dots(24, .0017, INK.press, {glow: .4}), inj = fx.arrow(.003, INK.fuel, {top: true}), axis = [-.140, 0, ZR]; const B = i => K.box(i), fp = B('in_fpr'), di = B('in_fpr_diaphragm'), va = B('in_fpr_valve'), press_ = stream(fx, [[-.140, .185, .700], [-.150, .205, .700], [-.152, .235, .700], [-.150, .246, .702]], 36, .004, .0013, INK.press), ret = stream(fx, [[-.148, .244, .706], [-.142, .232, .7085], [-.140, .222, .7085], [-.140, .206, .7085], [-.140, .190, .7085]], 30, .0022, .0013, INK.fuel); let t0 = 0, m = 0, w = 0, rw = 0;
    return S => {
      const reg = S.k === 'reg', dt = clamp(S.t - t0, 0, .2); t0 = S.t; m += dt * 300; w += dt * .035; const back = reg ? 1 - .85 * S.x : .7; S.back = back; rw += dt * .035 * back; K.hold({motor: {ex_pump_rotor: m, ex_pump_impeller: m}}); K.tint('rotor', .55); K.tint('imp', .7); K.tint('dia', .8); K.tint('val', .7); up.set(w, reg ? 0 : 1, s => s > .3 && s < .7 ? 1 : .75); up.d.o.visible = !reg; swirl.set(i => { const a = i / 24 * 6.283 + S.t * 2.6, u = [1, 0, 0], v = [0, PX[2], -PX[1]], q = pa(-.0225), r = .0135; return [q[0] + r * Math.cos(a), q[1] + v[1] * r * Math.sin(a), q[2] + v[2] * r * Math.sin(a)]; }, !reg);
      const d = .0006 + .0042 * back; K.move(['in_fpr_diaphragm', 'in_fpr_valve'], {by: [0, d, 0]}); press_.set(w * 1.2, reg ? 1 : 0); press_.d.o.visible = reg; ret.set(rw, reg ? back : 0); ret.d.o.visible = reg;
    };
  },
  steps: [
    {n: 'A motor in the tank', k: 'pump', dur: 8, x: [.2, .2], still: .5, say: 'The fuel pump stands in the tank, right in the fuel. An electric motor turns a small wheel with vanes at the bottom. It drags the fuel round and pushes it up through the motor itself: the fuel cools it.', labels: [['Fuel in, through a sieve', 'ex_pump_strainer'], ['Wheel with vanes', 'ex_pump_impeller'], ['Motor', 'ex_pump_rotor'], ['Fuel out, to the engine', S => pa(.074)]]},
    {n: 'The regulator', k: 'reg', frame: (window.carYear?.y || 1996) < 1994 ? {at: [-.140, .2569, .7085], to: [-.1649, .224, .7186], turn: [[1, 0, -1], 90]} : undefined,          // the 1.6 has it lying down
       dur: 9, x: [.1, 1], over: [.15, .85], still: .3, view: {dir: [-.12, -.18, 1], fit: [[-.170, .195, ZR], [-.112, .286, ZR]], side: .27}, glass: ['in_fpr'], solid: ['in_fpr_diaphragm', 'in_fpr_valve', 'in_fpr_spring'], hide: ['ex_pump_*'], say: 'The pump always sends more than the engine needs. At the engine the fuel (red) presses on a thin skin with a spring behind it. Too much pressure pushes the skin back, a valve opens, and the rest runs home to the tank (green).', labels: [['Fuel under pressure', S => [-.152, .236, ZR]], ['Thin skin', S => [-.128, .257 + .004 * S.back, ZR]], ['Spring', 'in_fpr_spring'], ['Back to the tank', S => [-.140, .208, ZR]]]},
  ],
  values: [['Pressure at the engine, idling', S => '216 to 264 kPa'], ['Back to the tank', S => S.back > .75 ? 'much' : S.back > .35 ? 'some' : 'little']], note: 'Dots stand for fuel. The way of the skin is drawn larger than it is.',
};

/* ---- EGR */
const EB = [-.2205, .2015, .667], ET = [-.2335, .2075, .7175];
const egr = {
  tints: {dia: ['#1f6fe0', ['in_egr_diaphragm']], pin: ['#e0a11a', ['in_egr_pintle']], hose: [INK.vacuum, ['in_hose_egr_signal']]}, glass: ['in_egr_valve', 'in_egr_sensor', 'in_manifold'], plain: ['in_egr_sensor', 'in_manifold'], solid: ['in_egr_diaphragm', 'in_egr_pintle', 'in_egr_spring', 'in_egr_pipe', 'in_hose_egr_signal'], view: {dir: [-.75, .65, .45], fit: ['in_egr_valve', 'in_egr_sensor'], side: .26}, ctl: {kind: 'slider', label: 'Vacuum on the valve'},
  make(K) {
    const {fx} = K, d = V(ET).sub(V(EB)).normalize(), p = K.path('in_egr_pipe'), A = [-.140, .282, .584], pipe = p && (p.p[0].distanceTo(V(A)) < p.p.at(-1).distanceTo(V(A)) ? p.rev() : p), hot = pipe && fx.run(pipe, {r: .0042, gap: .018, color: INK.exhaust, arrow: true, top: true}), join = fx.run(new Path([A, [-.158, .280, .598], [-.180, .245, .625], [-.196, .204, .652]], 30), {r: .0042, gap: .018, color: INK.exhaust, arrow: true, top: true}), thr = stream(fx, [[-.196, .200, .655], [-.206, .200, .664], [-.222, .202, .668], [-.232, .203, .662], [-.240, .206, .650]], 44, .004, .0018, INK.exhaust), h = K.path('in_hose_egr_signal'), sig = h && fx.run(h, {r: .0025, gap: .014, color: INK.vacuum, top: true}), pull = fx.arrow(.0032, INK.vacuum, {top: true}); let t0 = 0, w = 0;
    const near = h && h.p.at(-1).distanceTo(V(ET)) < h.p[0].distanceTo(V(ET)) ? -1 : 1;
    return S => { const x = S.x, dt = clamp(S.t - t0, 0, .2); t0 = S.t; w += dt * .04 * x; const l = d.clone().multiplyScalar(.0055 * x).toArray(); K.move(['in_egr_diaphragm', 'in_egr_pintle'], {by: l}); K.tint('dia', .7); K.tint('pin', .7); K.tint('hose', x * .7); hot?.set(w * 1.5, S.k === 'why' ? x : 0); join.set(w * 1.5, S.k === 'why' ? x : 0); thr.set(w, x); sig?.set(near * S.t * .03, x); const q = add3(ET, l); pull.set(add3(q, d.clone().multiplyScalar(.004).toArray()), add3(q, d.clone().multiplyScalar(.030).toArray()), x); };
  },
  steps: [
    {n: 'Shut', dur: 6, x: [0, 0], still: .5, hide: ['in_manifold', 'in_egr_pipe'], say: 'This valve can lead a little exhaust gas back into the intake. A spring keeps it shut: at idle, when the engine is cold and at full power.', labels: [['Spring', 'in_egr_spring'], ['Thin skin', 'in_egr_diaphragm'], ['Valve stem', 'in_egr_pintle'], ['Exhaust gas waits here', S => [-.200, .200, .660]]]},
    {n: 'Vacuum opens it', dur: 8, hide: ['in_manifold', 'in_egr_pipe'], x: [0, 1], over: [.1, .6], still: .85, say: 'At a steady drive the computer lets vacuum from the engine to the top of the skin. It lifts the skin and with it the valve. Exhaust gas flows through.', labels: [['Vacuum pulls up', S => [-.2385, .2105, .737]], ['Skin lifts', 'in_egr_diaphragm'], ['Exhaust gas passes', S => [-.222, .202, .664]], ['Vacuum hose', 'in_hose_egr_signal', {p: [-.256, .240, .735]}]]},
    {n: 'Why?', k: 'why', dur: 7, x: [1, 1], still: .5, view: {dir: [-.5, .95, .5], fit: ['in_egr_valve', 'in_egr_pipe'], side: .2}, say: 'Exhaust gas does not burn a second time, it only takes up heat. The flame in the cylinder stays cooler, and that makes less of the poisonous nitrogen oxides.', labels: [['From the exhaust side', S => [.122, .205, .572]], ['Pipe round the engine', S => [.045, .333, .540]], ['Valve', S => [-.22, .20, .69]], ['Into the intake again', S => [-.20, .10, .64]]]},
  ],
  values: [['Valve', S => S.x < .02 ? 'shut' : S.x > .95 ? 'open' : 'opening'], ['Shut above', S => '3125 rpm'], ['Shut below', S => '55 °C coolant']], note: 'The lift of the valve is an estimate.',
};
export default {idle, maf, fuelpump, egr};
