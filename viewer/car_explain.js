/* "See how it works": the list of moving explanations, and which pieces lead to which. car.js loads only this; the player and the rest come with the first click.
   [key, title, pieces, file, group, years it is about (all when left out)] */
export const LIST = [
  ['coils', 'Ignition coils', /^(in_coil_|in_lead|el_p_coil)|^hd_spark_plug_\d/, 'spark', 'Engine: spark and fuel', [1994, 2000]],
  ['onplug', 'Ignition coils', /^(in_coil_|in_lead|in_plug_|el_p_coil)|^hd_spark_plug_\d/, 'spark', 'Engine: spark and fuel', [2001, 2005]],
  ['coils16', 'Ignition coils', /^(in_coil_|in_lead|el_p_coil|el_igniter|el_p_igniter)|^hd_spark_plug_\d/, 'early', 'Engine: spark and fuel', [1990, 1993]],
  ['injector', 'Fuel injector', /^in_inj|^el_p_inj|^in_rail(?!_damper)/, 'spark', 'Engine: spark and fuel'],
  ['fuelpump', 'Fuel pump and pressure regulator', /^ex_pump_|^in_fpr/, 'air', 'Engine: spark and fuel', [1990, 1997]],
  ['fuel99', 'Fuel pump, regulator and damper', /^ex_(pump_|regulator|fuel_|hose_(pump|filter_out|regulator))|^in_rail_damper|^in_hose_fuel/, 'air', 'Engine: spark and fuel', [1999, 2005]],
  ['vapour', 'Fuel vapour and its leak test', /^ex_(canister|cdcv|leak_pump|tpcv|tank_pressure|evap_|hose_(evap|purge|canister|cdcv|filter_chamber)|line_evap)|^in_purge|^in_hose_purge/, 'nb', 'Engine: spark and fuel', [1999, 2005]],
  ['tps', 'Throttle position sensor', /^(in_tps|in_tb_|in_cable_inner|br_pedal_throttle)/, 'sensors', 'Sensors', [1994, 2005]],
  ['tswitch', 'Throttle switch', /^(in_tps|in_tb_)/, 'early', 'Sensors', [1990, 1993]],
  ['maf', 'Airflow meter', /^in_maf_/, 'air', 'Sensors', [1994, 2005]],
  ['flap', 'Airflow meter', /^in_maf_/, 'early', 'Sensors', [1990, 1993]],
  ['crank', 'Crank and cam sensors', /^(bk_trigger_wheel|bk_crank_sensor|hd_cas)/, 'sensors', 'Sensors', [1996, 1997]],
  ['crank99', 'Crank and cam sensors', /^(bk_trigger_wheel|bk_crank_sensor|hd_cam_sensor)/, 'sensors', 'Sensors', [1999, 2005]],
  ['cas', 'Cam angle sensor', /^hd_cas/, 'early', 'Sensors', [1990, 1995]],
  ['oxygen', 'Oxygen sensor', /^ex_o2[fr]_/, 'sensors', 'Sensors'],
  ['ect', 'Coolant sensor', /^hd_ect_|^hd_temp_sender/, 'more', 'Sensors'],
  ['idle', 'Idle valve', /^in_(bac_|hose_bac)/, 'air', 'Engine: air', [1994, 1997]],
  ['idle16', 'Idle valve', /^in_bac_/, 'nb', 'Engine: air', [1990, 1993]],
  ['idle99', 'Idle valve', /^in_bac_/, 'nb', 'Engine: air', [1999, 2005]],
  ['egr', 'Exhaust gas return (EGR)', /^in_(egr|hose_egr)/, 'air', 'Engine: air', [1994, 1997]],
  ['egr99', 'Exhaust gas return (EGR)', /^in_egr_/, 'nb', 'Engine: air', [1999, 2005]],
  ['catalyst', 'Catalyst', /^ex_cat_/, 'more', 'Engine: air'],
  ['valves', 'Valves and camshafts', /^hd_(cam_(in|ex)$|lifter|valve_|spring_|retainer|keepers|guide|seat_|stem_seal)/, 'engine', 'Engine: inside'],
  ['vvt', 'Variable valve timing', /^hd_(vvt_|ocv|cam_pulley_in$|cam_pulley_bolt_in$)/, 'new', 'Engine: inside', [2001, 2005]],
  ['turbo', 'Turbocharger and its cooler', /^in_(turbo_|wastegate_|bypass_|air_(hose|pipe|clamps)|ic_|iat2|hose_(wastegate|bypass))/, 'new', 'Engine: air', [2004, 2005]],
  ['oil', 'Oil pump', /^bk_(oil_(pump|rotor|pick)|relief)/, 'engine', 'Engine: inside'],
  ['water', 'Thermostat and water pump', /^hd_(thermostat|water_)/, 'engine', 'Engine: inside'],
  ['starter', 'Starter', /^(co_st_|bk_ring_gear|ca_key_barrel$|ca_ignition_switch|ca_key$)/, 'start', 'Electrics'],
  ['alternator', 'Alternator', /^co_alt_/, 'engine', 'Electrics'],
  ['relay', 'Relay', /^el_r_|^br_abs_relay|_relay_[lr]$|^el_lid_relay/, 'more', 'Electrics'],
  ['lids', 'Headlight lid motor', /^li_hl_(?!lens|capsule|fil)/, 'power', 'Electrics'],
  ['lamp', 'Headlamp', /^li_head_(?!bolts|turn)/, 'nb', 'Electrics', [1999, 2005]],
  ['wipers', 'Wipers', /^li_wi?[mp]_|^li_wip|^ca_stalk_wiper$/, 'power', 'Electrics'],
  ['windows', 'Power window', /^gl_(regulator|window_motor|door_glass)|^tr_window_(switch|rocker)/, 'power', 'Electrics'],
  ['horn', 'Horn', /^li_horn|^ca_horn/, 'power', 'Electrics'],
  ['clutch', 'Clutch pedal', /^(br_pedal_clutch|br_pedal_bracket_clutch|gb_clutch|gb_cm_|gb_slave|gb_line|gb_fork(_spring|_stud|_boot)?$|gb_release|gb_disc|gb_diaphragm|gb_fulcrum|gb_pressure|bk_flywheel)/, 'pedals', 'Driving', , 'manual'],
  ['synchro', 'Gear change', /^gb_(sleeve|hub|ring\d|ring_r|keys|key_springs|gear\d|gear_r|shift|lever)/, 'drive', 'Driving', , 'manual'],
  ['gearbox6', 'Six-speed gearbox', /^op_six_(?!pinion|ring_gear)/, 'nb', 'Driving', [1999, 2005], 'manual'],
  ['converter', 'Torque converter', /^at_(conv_(?!housing)|drive_|pump_|input_shaft)/, 'auto', 'Driving', , 'auto'],
  ['planets', 'Planetary gears', /^at_(od|front|rear)_(pinion|ring|carrier|sun)|^at_sun$/, 'auto', 'Driving', , 'auto'],
  ['change', 'Automatic gear change', /^at_(?!conv_|pump_|drive_|input_shaft)(.*_(drum|piston|springs|steels|frictions|retainer|band|servo|owc|hub|support|shaft)|sun_shell|valve_.*|sol_.*|governor.*|vacuum.*|throttle_cam|strainer|accumulator|main_case|od_case|pan|oil_tubes|low_.*)$/, 'auto', 'Driving', , 'auto'],
  ['lever', 'Gear lever and parking lock', /^at_(lever|knob|gate|shift_lock|select_|park_|detent_|manual_|range_switch|distributor)/, 'auto', 'Driving', , 'auto'],
  ['diff', 'Differential', /^dr_(ring_gear|pinion|diff_case|side_gear|spider|diff_housing|diff_carrier)/, 'drive', 'Driving'],
  ['torsen', 'Limited slip differential', /^op_torsen2_/, 'nb', 'Driving', [1999, 2005], 'manual'],
  ['cone', 'Limited slip differential', /^op_cone_/, 'nb', 'Driving', [2003, 2005], 'manual'],
  ['viscous', 'Limited slip differential', /^op_vlsd|^dr_(ring_gear|diff_housing|diff_carrier)$/, 'early', 'Driving', [1990, 1993], 'manual'],
  ['brake', 'Brake pedal', /^br_(pedal_brake|pedal_bracket$|booster|mc_|pbv|pipe|hose|vacuum|disc|caliper|piston|pad_|bracket_[fr]|dustseal|shim|slidepins|bleeder|shield)/, 'pedals', 'Driving'],
  ['abs', 'Anti-lock brakes (ABS)', /^br_abs/, 'sensors', 'Driving', [1995, 1997]],
  ['abs99', 'Anti-lock brakes (ABS)', /^(op_abs_(?!wash)|br_abs)/, 'nb', 'Driving', [1999, 2005]],
  ['abs3', 'Anti-lock brakes (ABS)', /^br_abs/, 'early', 'Driving', [1991, 1994]],
  ['joint', 'Half shaft and its joints', /^dr_(halfshaft|inner_|outer_)/, 'more', 'Driving'],
  ['steering', 'Steering', /^su_(rack|pinion|tierod)/, 'drive', 'Driving'],
  ['pspump', 'Power steering pump', /^co_ps_/, 'extra', 'Driving'],
  ['parking', 'Parking brake', /^br_(pb_|switch_parking)/, 'extra', 'Driving'],
  ['bearing', 'Wheel bearing', /^su_(wheelbearing|hub_|hubnut|circlip)/, 'extra', 'Driving'],
  ['damper', 'Spring and damper', /^su_(damper|spring)/, 'drive', 'Driving'],
  ['aircon', 'Air conditioning', /^co_(ac_|condenser|drier|evap)/, 'more', 'Cabin', [1990, 2003]],
  ['scroll', 'Air conditioning', /^co_(ac_|condenser|drier|evap)/, 'more', 'Cabin', [2004, 2005]],
  ['airbag', 'Air bag', /^ca_(airbag|clock_spring)|^el_bag_unit/, 'extra', 'Cabin'],
  ['belt', 'Seat belt reel', /^tr_belt_/, 'more', 'Cabin'],
];
export const FILES = {auto: () => import('./car_explain_auto.js?v=1'), nb: () => import('./car_explain_nb.js?v=3'), new: () => import('./car_explain_new.js?v=2'), early: () => import('./car_explain_early.js?v=2'), extra: () => import('./car_explain_extra.js?v=2'), more: () => import('./car_explain_more.js?v=2'), spark: () => import('./car_explain_spark.js?v=2'), pedals: () => import('./car_explain_pedals.js?v=2'), start: () => import('./car_explain_start.js?v=2'), sensors: () => import('./car_explain_sensors.js?v=2'), air: () => import('./car_explain_air.js?v=2'), engine: () => import('./car_explain_engine.js?v=2'), drive: () => import('./car_explain_drive.js?v=2'), power: () => import('./car_explain_power.js?v=2')};

/** Which explanations hold for the year that is shown. One is left out when a piece it shows is missing or changed (3 mm), unless it says that it knows this year (`knows: [first, last]`, with `frame` where the pieces
    lie differently: car_explain_run.js). When all its pieces have only been moved together, as with an engine that stands further back, the explanation moves along by itself. */
async function fitting(list, yr) {
  const car = window.car, now = i => car.ID.has(i) ? car.P[car.ID.get(i)].b : null, old = yr.was, all6 = [0, 1, 2, 3, 4, 5], ids = l => [l || []].flat().flatMap(x => /[*?]/.test(x) ? (r => [...old.keys()].filter(i => r.test(i)))(new RegExp('^' + x.replaceAll('*', '[a-z0-9_]*').replaceAll('?', '[0-9]') + '$')) : [x]);
  const files = Object.fromEntries(await Promise.all([...new Set(list.map(x => x[3]))].filter(f => f !== 'auto').map(async f => [f, (await FILES[f]()).default])));
  return list.filter(([k, , , f]) => { if (f === 'auto') return true;          // written for every box: car_explain_auto.js
    const d = files[f][k]; if (!d || d.off) return false; const all = [d.solid, d.glass, d.view, ...d.steps.flatMap(s => [s.solid, s.glass, s.view])].flatMap(x => ids(x?.fit ? x.fit.filter(y => typeof y === 'string') : x?.dir ? [] : x));
    if (d.knows && yr.y >= d.knows[0] && yr.y <= d.knows[1]) return all.every(i => d.maybe?.includes(i) || now(i)); if (all.some(i => !old.has(i) || !now(i))) return false;
    const by = i => { const a = old.get(i), b = now(i); return [0, 1, 2].map(q => (b[q] + b[q + 3] - a[q] - a[q + 3]) / 2); }, m = [0, 1, 2].map(q => all.map(i => by(i)[q]).sort((x, y) => x - y)[all.length >> 1]), far = Math.hypot(...m) > .0008;
    if (!all.every(i => all6.every(q => Math.abs(old.get(i)[q] + m[q % 3] - now(i)[q]) < .003))) return false; if (far && !d.frame?.piece) d.frame = {at: [0, 0, 0], to: m}; return true;
  });
}

export default async function (hooks) {
  const yr = window.carYear || {y: 1996, base: true}; const car = window.car, boxed = x => !x[6] || (x[6] === 'auto') === !!car.mode?.auto; let list = LIST.filter(x => x[6] !== 'auto' || car.AUTO).filter(x => !x[5] || yr.y >= x[5][0] && yr.y <= x[5][1]); if (!yr.base) list = await fitting(list, yr);
  let runner; const go = async k => { const w = LIST.find(x => x[0] === k)?.[6]; if (w && car.setBox) await car.setBox(w === 'auto'); return open(k); }, open = k => (runner ??= import('./car_explain_run.js?v=4')).then(m => m.start(hooks, k)).catch(e => { runner = null; console.error('explanation', e); });
  for (const x of list) hooks.explain(id => boxed(x) && x[2].test(id), () => go(x[0]));
  window.car.explain = go; Object.defineProperty(window.car, 'explains', {configurable: true, get: () => list.filter(boxed).map(x => x[0])}); const k = new URLSearchParams(location.search).get('explain'); if (k && list.some(x => x[0] === k)) go(k);
}
