/* Moving explanations: headlight lids, wipers, window, horn. */
import {INK, Path, helix, loop, clamp, mix, soft, part, mod, press, lerp3, add3, V} from './car_explain_fx.js?v=2';

const motor = (K, id, ax, at, ratio) => { let t0 = 0, m = 0; return (S, on, dir = 1) => { const dt = clamp(S.t - t0, 0, .2); t0 = S.t; m += dt * 260 * on * dir; K.hold({motor: {[id]: m}}); return dt; }; };
/* ---- headlight lids */
const lids = {
  tints: {arm: [INK.current, ['li_hl_armature_l']], wheel: ['#e0a11a', ['li_hl_wheel_l']], crank: ['#1f6fe0', ['li_hl_crank_l', 'li_hl_link_l']], sw: ['#1c7c3c', ['li_hl_cam_switch_l']]}, glass: ['li_hl_gearcase_l', 'li_hl_motor_can_l'], plain: ['li_hl_bezel_l'], solid: ['li_hl_armature_l', 'li_hl_motor_magnets_l', 'li_hl_brushes_l', 'li_hl_wheel_l', 'li_hl_crank_l', 'li_hl_link_l', 'li_hl_link_pin_l', 'li_hl_frame_l', 'li_hl_lens_l', 'li_hl_reflector_l', 'li_hl_bucket_l', 'li_hl_ring_l', 'li_hl_capsule_l', 'li_hl_cam_switch_l', 'li_hl_bracket_l', 'li_hl_knob_l'],
  view: {dir: [-1, -.55, .45], fit: ['li_hl_frame_l', 'li_hl_lens_l', 'li_hl_motor_can_l', 'li_hl_gearcase_l', [.45, -.50, .80]], side: .25}, ctl: {kind: 'slider', label: 'Lamps: down to up'},
  make(K) {
    const {fx} = K, run = motor(K, 'li_hl_armature_l'), b = K.box('li_hl_armature_l'), w = K.box('li_hl_wheel_l'), cur = fx.run(new Path([[.4365, -.150, .690], [.4365, -.160, .640], [.4365, -.176, .621], [.4365, -.190, .640], [.4365, -.196, .655]], 24), {r: .0024, gap: .010, color: INK.current, top: true}), pull = fx.arrow(.004, '#1f6fe0', {top: true}), W = [w.lo[0] - .001, (w.lo[1] + w.hi[1]) / 2, (w.lo[2] + w.hi[2]) / 2], ring = fx.run(new Path(Array.from({length: 13}, (_, i) => { const a = -.6 + i / 12 * 2.4; return [W[0], W[1] - .030 * Math.sin(a), W[2] + .030 * Math.cos(a)]; })), {r: .0028, gap: .012, arrow: true, top: true});
    return S => { const x = S.x, on = x > .005 && x < .995 ? 1 : 0; S.on = on; run(S, on * (S.live ? .5 : 1)); K.hold({lids: S.k === 'stop' ? 2 - x : x}); K.tint('arm', on * .6); K.tint('wheel', .55); K.tint('crank', .6); K.tint('sw', S.k === 'stop' ? on ? .2 : .8 : 0); cur.set(S.t * .04, on); ring.set(S.t * .03, on); pull.set([0, 0, 0], [0, 0, .001], 0); };
  },
  steps: [
    {n: 'Motor and worm', k: 'gear', dur: 8, x: [0, .45], over: [.08, 1], still: .6, view: {dir: [-1, -.35, .35], fit: ['li_hl_gearcase_l', 'li_hl_motor_can_l', 'li_hl_knob_l'], side: .27}, hide: ['li_hl_link_l', 'li_hl_link_pin_l', 'li_hl_bracket_l', 'li_hl_frame_l', 'li_hl_lens_l', 'li_hl_reflector_l', 'li_hl_bucket_l', 'li_hl_ring_l', 'li_hl_capsule_l'], say: 'Switch the lamps on: current reaches a small motor beside each lamp. A screw on its shaft, the worm, turns the yellow wheel, very slowly but with great force.', labels: [['Motor', 'li_hl_armature_l'], ['Worm', S => [.4365, -.192, .598]], ['Worm wheel', S => [.405, -.238, .588]], ['Current', S => [.4365, -.155, .668]]]},
    {n: 'Up it goes', k: 'lift', dur: 8, x: [0, 1], over: [.1, .8], still: .6, say: 'The wheel makes exactly half a turn. A crank on it (blue) pushes a rod, and the rod swings the whole lamp up on its hinge.', labels: [['Crank', 'li_hl_crank_l'], ['Rod', 'li_hl_link_l'], ['Hinge', S => [.409, -.33, .717]], ['Lamp', 'li_hl_lens_l']]},
    {n: 'Stops by itself', k: 'stop', dur: 8, x: [1, 0], over: [.1, .8], still: .92, say: 'Lamps off: the motor runs on in the same direction for the second half turn, and the crank pulls the lamp down. A switch that turns with the wheel cuts the current exactly at the top and at the bottom.', labels: [['Switch on the wheel', 'li_hl_cam_switch_l'], ['Crank', 'li_hl_crank_l'], ['Lamp', 'li_hl_lens_l']]},
  ],
  values: [['Motor', S => S.on ? 'runs' : 'stops'], ['Lamp', S => S.x > .99 ? 'up' : S.x < .01 ? 'down' : Math.round(S.x * 100) + ' % up']], note: 'Left lamp, seen from the middle of the car. By hand it goes too: the knob on the motor turns the same shaft.',
};

/* ---- wipers */
const wipers = {
  tints: {arm: [INK.current, ['li_wm_armature']], wheel: ['#e0a11a', ['li_wm_wheel']], crank: ['#1f6fe0', ['li_wm_crank', 'li_wip_link_long', 'li_wip_link_short']], sw: ['#1c7c3c', ['li_wm_cam_switch']]}, glass: ['li_wm_can', 'li_wm_gearcase'], solid: ['li_wm_armature', 'li_wm_magnets', 'li_wm_wheel', 'li_wm_crank', 'li_wm_cam_switch', 'li_wip_link_long', 'li_wip_link_short', 'li_wip_lever_l', 'li_wip_lever_r', 'li_wip_spindle_l', 'li_wip_spindle_r', 'li_wip_pivot_l', 'li_wip_pivot_r', 'li_wip_arm_head_l', 'li_wip_arm_head_r', 'li_wip_arm_l', 'li_wip_arm_r', 'li_wip_blade_l', 'li_wip_blade_r', 'li_wip_rubber_l', 'li_wip_rubber_r'],
  view: {dir: [-.12, -1, .55], fit: ['li_wm_can', 'li_wip_blade_l', 'li_wip_blade_r', 'li_wip_link_long', [.35, .8, 1.10], [-.2, .8, 1.10]], side: .1}, ctl: {kind: 'slider', label: 'One turn of the wheel'},
  make(K) {
    const {fx} = K, run = motor(K, 'li_wm_armature'), w = K.box('li_wm_wheel'), C = [-.44, w.lo[1] - .002, .79], ring = fx.run(new Path(Array.from({length: 15}, (_, i) => { const a = -.8 + i / 14 * 3; return [C[0] - .034 * Math.sin(a), C[1], C[2] + .034 * Math.cos(a)]; })), {r: .003, gap: .013, arrow: true, top: true}), cur = fx.run(new Path([[-.440, .312, .700], [-.462, .330, .728], [-.480, .350, .744], [-.500, .352, .735]], 20), {r: .0024, gap: .010, top: true});
    return S => { const u = S.k === 'park' ? S.u : 0, off = S.k === 'park' && u > .86, x = S.x; S.off = off; run(S, off ? 0 : 1); K.hold({wiper: x * 2}); S.l1 = K.now('li_wip_link_long', [-.02, .4375, .777]); S.l2 = K.now('li_wip_link_short', [.299, .504, .772]); K.tint('arm', off ? 0 : .6); K.tint('wheel', .55); K.tint('crank', .6); K.tint('sw', S.k === 'park' ? off ? .85 : .35 : 0); ring.set(S.t * .035, off ? 0 : 1); cur.set(S.t * .04, off ? 0 : 1); };
  },
  steps: [
    {n: 'Motor and worm', k: 'gear', dur: 7, x: u => u, still: .4, view: {dir: [-.35, -1, .5], fit: ['li_wm_can', 'li_wm_gearcase', 'li_wm_crank'], side: .27}, hide: ['li_wip_*', 'li_wm_cam_switch'], say: 'The motor spins fast. A worm on its shaft turns the yellow wheel, slowly and with much force. A crank (blue) sits on the axle of the wheel.', labels: [['Motor', 'li_wm_armature'], ['Worm', S => [-.440, .352, .757]], ['Worm wheel', S => [-.440, .340, .803]], ['Crank', 'li_wm_crank']]},
    {n: 'To and fro', k: 'sweep', dur: 8, x: u => u * 2 % 1, still: .125, hide: ['li_wm_cam_switch'], say: 'The crank goes round and round, but the long rod turns that into to and fro. A second rod takes the other wiper along, so both move together.', labels: [['Motor', S => [-.51, .35, .735]], ['Crank', 'li_wm_crank'], ['Long rod', S => S.l1], ['Second rod', S => S.l2], ['Wiper', 'li_wip_arm_l']]},
    {n: 'Always down at the end', k: 'park', dur: 8, x: u => .3 + .7 * Math.min(1, u / .86), still: .95, say: 'You switch off in the middle of the glass, and still the wipers go down first. A switch on the wheel keeps feeding the motor until the blades are at the bottom, then it cuts the current and brakes the motor.', labels: [['Switch on the wheel', 'li_wm_cam_switch'], [S => S.off ? 'Parked' : 'Still running', 'li_wip_arm_l']]},
  ],
  values: [['Motor', S => S.off ? 'stopped' : 'runs'], ['Blades', S => S.x < .01 || S.x > .99 ? 'down' : S.x > .48 && S.x < .52 ? 'up' : 'moving']], note: 'Shown slower than it is.',
};

/* ---- window, left */
const RX = (window.carYear?.y || 1996) > 1998 ? .012 : 0;          // the rail sits a little further out from 1999 on
const windows = {
  knows: [1999, 2005],
  tints: {arm: [INK.current, ['gl_window_motor_armature_l']], wheel: ['#e0a11a', ['gl_window_motor_wheel_l', 'gl_regulator_drum_l']], wire: ['#d3221a', ['gl_regulator_wire_l', 'gl_regulator_cable_up_l', 'gl_regulator_cable_down_l']], car: ['#1f6fe0', ['gl_regulator_carrier_l']]}, glass: ['gl_window_motor_l', 'gl_door_glass_l', 'gl_regulator_drum_cover_l'], plain: ['gl_regulator_drum_cover_l'], solid: ['gl_window_motor_armature_l', 'gl_window_motor_wheel_l', 'gl_regulator_drum_l', 'gl_regulator_wire_l', 'gl_regulator_cable_up_l', 'gl_regulator_cable_down_l', 'gl_regulator_carrier_l', 'gl_regulator_rail_l', 'gl_regulator_pulley_top_l', 'gl_regulator_pulley_bottom_l'],
  view: {dir: [-1, .15, .18], fit: ['gl_window_motor_l', 'gl_door_glass_l', 'gl_regulator_rail_l'], side: .2}, ctl: {kind: 'slider', label: 'Window: shut to open'},
  make(K) {
    const {fx} = K, run = motor(K, 'gl_window_motor_armature_l'); const dn = fx.arrow(.006, INK.force, {top: true}); 
    return S => { const x = S.x, v = clamp((S.rate || 0) * 6, -1, 1); const on = Math.abs(v) > .04; S.on = on; S.dir = v; run(S, on ? 1 : 0, v < 0 ? -1 : 1); K.hold({window_l: x}); K.tint('arm', on ? .6 : 0); K.tint('wheel', .55); K.tint('wire', .8); K.tint('car', .6); const c = K.now('gl_regulator_carrier_l'), s = v < 0 ? 1 : -1; dn.set(add3(c, [-.02, .0, s * .03]), add3(c, [-.02, .0, s * .11]), on ? 1 : 0); };
  },
  steps: [
    {n: 'Motor, worm, drum', k: 'gear', dur: 7, x: u => .5 + .22 * Math.sin(u * 6.283), still: .9, view: {dir: [-1, .3, .2], fit: ['gl_window_motor_l'], side: .27}, hide: ['gl_regulator_cable_up_l', 'gl_regulator_cable_down_l', 'gl_door_glass_l', 'gl_regulator_rail_l', 'gl_regulator_carrier_l'], say: 'The motor in the door turns a worm, the worm turns a wheel, and with it a drum. A steel wire lies in the grooves of the drum. Current one way winds it up, current the other way winds it back.', labels: [['Motor', 'gl_window_motor_armature_l'], ['Worm wheel', 'gl_window_motor_wheel_l'], ['Drum', 'gl_regulator_drum_l'], ['Wire', S => [.72, .985, .50]]]},
    {n: 'Wire pulls the glass', k: 'pull', dur: 10, x: u => .5 - .5 * Math.cos(u * 6.283), still: .3, say: 'The wire (red) runs in a loop over two small wheels on a rail. The glass stands on a slider that is fixed to the wire. The drum pulls one end and lets out the other, so the glass goes down or up.', labels: [['Glass', S => [.68, 1.55, .95 - .38 * S.x]], ['Slider', 'gl_regulator_carrier_l'], ['Wire', S => [.719 + RX, 1.180, .464]], ['Rail', 'gl_regulator_rail_l'], ['Motor', 'gl_window_motor_l']]},
  ],
  values: [['Window', S => Math.round(S.x * 100) + ' % open'], ['Motor', S => !S.on ? 'stops' : S.dir > 0 ? 'turns: down' : 'turns: up']], note: 'Left door, seen from the seat. The worm holds the glass: pushing on the window cannot turn the motor.',
};

/* ---- horn */
const HX = -.1995, HZ = .495;
const horn = {
  tints: {coil: [INK.current, ['li_horn_coil']], dia: ['#1f6fe0', ['li_horn_diaphragm']], pts: ['#1c7c3c', ['li_horn_points']]}, solid: ['li_horn_shell', 'li_horn_grille', 'li_horn_coil', 'li_horn_diaphragm', 'li_horn_points'], cut: [-1, 0, 0, -HX + .0], view: {dir: [-1, -.06, .1], fit: [[HX, -.566, .450], [HX, -.50, .540]], side: .27}, ctl: {kind: 'hold', label: 'Hold: sound the horn', down: 0, up: 3},
  make(K) {
    const {fx} = K, co = K.box('li_horn_coil'), di = K.box('li_horn_diaphragm'), fl = fx.field([1, -1].map(s => loop([HX + .001, co.lo[1], HZ], [HX + .001, co.hi[1], HZ], [0, 0, s], .006, .024)), {r: .0005, head: .0019}), wire = fx.run(new Path([[HX, -.500, .505], [HX, -.520, .512], [HX, -.535, .4985], [HX, -.535, .515]], 20), {r: .0014, gap: .007, top: true}), wav = fx.dots(K.lite ? 60 : 110, .0022, INK.air, {glow: .5}), pull = fx.arrow(.0026, INK.field, {top: true});
    return S => { const k = S.k, u = S.u; let d, on; if (k === 'pull') { d = soft(part(u, .25, .9)); on = part(u, .05, .2); } else if (k === 'back') { d = 1 - soft(part(u, .25, .8)); on = u < .12 ? 1 : 0; } else if (k === 'tone') { const p = mod(S.t * 1.8, 1); d = .5 - .5 * Math.cos(p * 6.283); on = p < .5 ? 1 : 0; } else { d = 0; on = 0; } S.d = d; S.cur = on; S.op = k === 'back' ? u > .12 && u < .8 : k === 'tone' ? !on : k === 'pull' && d > .97; K.move('li_horn_diaphragm', {by: [0, .0034 * d, 0]}); K.move('li_horn_points', {by: [0, S.op ? .0016 : 0, 0]}); K.tint('coil', on * .8); K.tint('dia', .55); K.tint('pts', on ? .8 : .1); fl.set(S.t * .015, on); wire.set(S.t * .03, on); pull.set([HX - .001, di.c[1] - .010, HZ], [HX - .001, di.c[1] + .006, HZ], on && k === 'pull' ? 1 : 0);
      wav.set(i => { const r = mod(i * .61803, 1), a = (mod(i * .7549, 1) - .5) * 2.0, q = .012 + r * .09, w = Math.sin((q * 160 - S.t * 11.3)) * .003, R = q + w; return [HX - .002, di.lo[1] - R * Math.cos(a), HZ + R * Math.sin(a), 1 - r * .6]; }, k === 'tone'); };
  },
  steps: [
    {n: 'Coil pulls', k: 'pull', dur: 5, still: .8, say: 'The horn cut open. Press the button: current runs through the coil and makes it a magnet. It pulls the thin steel plate in.', labels: [['Magnet coil', 'li_horn_coil'], ['Thin steel plate', 'li_horn_diaphragm'], ['Contact closed', 'li_horn_points']]},
    {n: 'Contact opens', k: 'back', dur: 5, still: .5, say: 'At the end of its way the plate pushes a contact open. That cuts the current, the magnet lets go, and the plate springs back. Then the contact closes again.', labels: [[S => S.op ? 'Contact open: no current' : 'Contact closed', 'li_horn_points'], ['Plate springs back', 'li_horn_diaphragm']]},
    {n: 'Hundreds of times a second', k: 'tone', dur: 6, wait: true, still: .4, view: {dir: [-1, -.06, .1], fit: [[HX, -.66, .43], [HX, -.50, .56]], side: .22}, say: 'This repeats a few hundred times a second. The plate beats the air to and fro, and you hear that as a tone.', labels: [['Air swings: sound', S => [HX, -.615, .52]], ['Plate', 'li_horn_diaphragm'], ['Coil', 'li_horn_coil']]},
    {n: 'Quiet', k: 'off', dur: 3, still: .5, say: 'Let go of the button: no current, no sound.', labels: [['No current', 'li_horn_coil']]},
  ],
  values: [['Contact', S => S.op ? 'open' : 'closed'], ['Coil', S => S.cur ? 'pulls' : 'lets go']], note: 'The plate moves less than drawn, and much faster.',
};
export default {lids, wipers, windows, horn};
