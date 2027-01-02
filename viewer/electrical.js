/* The whole electrical system of a 1996-97 Miata (US car, manual gearbox) as a circuit that can be solved.
   No page code in here: electrical.html draws it, scripts/test_electrical.mjs checks it.

   Which wire goes where, the fuses, the wire colours and the bulb wattages: Mazda's 1996 wiring diagrams, and the 1997
   edition where the copy of a 1996 page is cut off. Every circuit was checked against them a second time on 2026-12-30.
   Coil resistances: Mazda's 1996 service data. What our ECU does: firmware/board and rusEFI's 1996 preset.
   Mazda does not publish the current of most motors: those are estimates and carry est:true. */

const G = 'G';

/* ---------------------------------------------------------------- nets: [name, wire colour] */
export const NETS = {
  G: ['Ground', 'B'], BAT: ['Battery +', 'B'], W: ['After the MAIN fuse', 'W'], BTN: ['After the BTN fuse', 'W/R'],
  DEFOG: ['Defroster supply', 'R'], ANT: ['Antenna supply', 'R/B'], INJF: ['Fuel injection supply', 'W/G'], HEAD: ['Headlight supply', 'R/L'],
  RETR: ['Headlight motor supply', 'BR'], CFAN: ['Radiator fan supply', 'B/R'], ADF: ['A/C and second fan supply', 'L/Y'], ABSF: ['ABS pump supply', 'B/L'],
  TAIL: ['Tail light supply', 'W/L'], ROOM: ['Always-on supply', 'L/R'], HAZ: ['Hazard supply', 'B/R'], STOP: ['Brake light and horn supply', 'W/G'],
  ACC: ['Key: ACC', 'B/W'], IG1: ['Key: IG1', 'L'], IG2: ['Key: IG2', 'B/R'], ST: ['Key: START', 'B/L'],
  CIG: ['Accessory supply', 'L/B'], ENG: ['Engine supply', 'B/W'], MET: ['Meter supply', 'B/Y'], HTR: ['Heater supply', 'L'], WIP: ['Wiper supply', 'L'], PW: ['Window supply', 'B/W'],
  STS: ['Starter signal', 'B/R'], STM: ['Starter motor', ''], P1C: ['Starter signal to the ECU', 'V'],
  MR: ['Main relay output', 'W/R'], FP: ['Fuel pump', 'L/R'],
  P1U: ['Pump relay, ECU side', 'LG'], P4U: ['Injector 1', 'Y'], P4V: ['Injector 2', 'Y/B'], P4W: ['Injector 3', 'G/W'], P4X: ['Injector 4', 'G'],
  P4Q: ['Idle valve', 'L/O'], P4T: ['Purge valve', 'Y/R'], P4J: ['Fuel pressure solenoid', 'Y/G'], P4O: ['EGR vent', 'Y'], P4P: ['EGR vacuum', 'Y/W'],
  P3M: ['Front oxygen sensor heater', 'R/W'], P1A: ['Radiator fan relay, ECU side', 'B/G'], P1B: ['Second fan relay, ECU side', 'L/W'], P1G: ['A/C relay, ECU side', 'L/B'],
  CF: ['Radiator fan', 'Y'], CF2: ['Second fan', 'B/Y'], ACC2: ['A/C clutch', 'B/R'],
  P1K: ['A/C request', 'LG/B'], ACT: ['A/C request, after the pressure switch', 'B/L'], ACS: ['A/C request, after the thermoswitch', 'G/R'], ACX: ['A/C button, inside the heater panel', ''], P1P: ['Blower on 2 or more', 'L/O'],
  BLW: ['Blower, high', 'L/W'], BLR: ['Blower, 3', 'L/R'], BLG: ['Blower, 2', 'L/G'], BLY: ['Blower, 1', 'L/Y'],
  P1L: ['Clutch and neutral', 'BR/W'], P3P: ['Power steering pressure', 'L/Y'],
  BRK: ['Brake lights', 'G'], BUP: ['Reversing lights', 'R/G'], HRC: ['Horn button', 'G/O'], HRN: ['Horn', 'G/R'],
  TSL: ['Left turn, switch to flasher', 'G/Y'], TSR: ['Right turn, switch to flasher', 'G/R'], HZC: ['Hazard switch', 'O'], TL: ['Left turn', 'G/B'], TR: ['Right turn', 'G/W'],
  TNSC: ['Light switch, first click', 'LG'], TNS: ['Parking, tail and dash lights', 'R/B'], DIM: ['Dash light dimmer', 'R'],
  HLC: ['Light switch, second click', 'L/Y'], HL: ['Headlight relay output', 'W/B'], HI: ['High beam', 'R/W'], LO: ['Low beam', 'R/B'], FOG: ['Fog lights', 'G/Y'],
  RDC: ['Lid relay to the lid button', 'W/R'], RUP: ['Lids up', 'R/Y'], RDN: ['Lids down', 'R/G'], RCL: ['Left lid relay', ''], RCR: ['Right lid relay', ''], RLI: ['Lid lamp', 'G/L'],
  RML: ['Left lid motor', ''], RMR: ['Right lid motor', ''],
  CHG: ['Charge lamp', 'W/B'], P1E: ['Check-engine lamp', 'Y/B'], BWL: ['Brake warning lamp', 'L/Y'], ABL: ['Air bag lamp', 'BR'], ASL: ['ABS lamp', 'L/Y'],
  WTG: ['Water temperature sender', 'B/L'], FLG: ['Fuel level sender', 'Y'], OIL: ['Oil pressure switch', 'Y/R'], SBL: ['Seat belt lamp', 'LG'], ALM: ['Chime, ground side', ''], BCK: ['Seat belt buckle', 'L/W'], WPK: ['Wiper park switch', 'L/Y'],
  DEFC: ['Defroster switch', 'L/R'], DEF: ['Rear window heater', 'R/W'],
  INT: ['Door switches', 'R/W'], TRK: ['Trunk light switch', 'R/W'], KEYR: ['Key-in reminder', 'L/Y'], WLO: ['Wiper, low', 'L/W'], WHI: ['Wiper, high', 'L/R'], WSH: ['Washer', 'L/O'],
  WLA: ['Left window, open', 'G/R'], WLB: ['Left window, close', 'G'], WRA: ['Right window, open', 'R/B'], WRB: ['Right window, close', 'R/G'], VALV: ['ABS valves', ''], PMP: ['ABS pump', ''], CRZ: ['Cruise switch', 'Y/B'], ANM: ['Antenna motor', ''],
};

export const SYSTEMS = [
  ['power', 'Battery and key'], ['start', 'Starting and charging'], ['engine', 'Engine and fuel'], ['cool', 'Cooling fans'], ['ac', 'Heater and A/C'],
  ['head', 'Headlights'], ['tail', 'Parking and tail lights'], ['turn', 'Turn signals and hazards'], ['brake', 'Brake lights, reverse, horn'],
  ['dash', 'Instrument cluster'], ['wipe', 'Wipers and washer'], ['win', 'Windows and mirrors'], ['cabin', 'Cabin, radio, defroster'], ['safe', 'ABS, air bag, cruise'],
];

/* ---------------------------------------------------------------- the parts, in the order the wiring page draws them */
const E = [];
const add = (id, name, type, a, b, sys, o = {}) => E.push({id, name, type, a, b, sys, ...o});
const fuse = (id, name, a, b, amp, sys = 'power') => add(id, name + ' fuse', 'fuse', a, b, sys, {amp, short: name});
const lamp = (id, name, a, b, w, sys, o = {}) => add(id, name, 'lamp', a, b, sys, {w, ...o});
const relay = (id, name, ca, cb, a, b, sys, ohm, info) => {
  add(id + 'c', name + ', coil', 'coil', ca, cb, sys, {ohm, est: true, info});
  add(id, name + ', contact', 'contact', a, b, sys, {coil: id + 'c', info});
};
const ours = s => s.ecu === 'ours', stock = s => s.ecu !== 'ours';
const key = (...k) => s => k.includes(s.key);

// starting and charging
add('starter_sw', 'Starter contact', 'contact', 'BAT', 'STM', 'start', {coil: 'solenoid', ohm: .004, info: 'The heavy contact inside the starter. The solenoid pulls it closed. It is the only big load without a fuse.'});
add('starter', 'Starter motor', 'motor', 'STM', G, 'start', {ohm: s => .07 + s.rpm * .00006, info: 'Mazda rates it at 0.95 kW. Its cable comes straight from the battery.', est: true});

fuse('f_defog', 'DEFOG', 'BAT', 'DEFOG', 10); fuse('f_ant', 'ANTENNA', 'BAT', 'ANT', 10); fuse('f_inj', 'FUEL INJ', 'BAT', 'INJF', 30);
fuse('f_head', 'HEAD', 'BAT', 'HEAD', 30); fuse('f_retr', 'RETRACTOR', 'BAT', 'RETR', 30); fuse('f_main', 'MAIN', 'BAT', 'W', 80);
add('alternator', 'Alternator', 'alt', 'W', G, 'start', {info: 'Rated 65 A. Its own regulator holds 14.3 to 14.9 V and also has a wire from the FUEL INJ fuse. No ECU is involved on this car.'});
fuse('f_cfan', 'COOLING FAN', 'W', 'CFAN', 30); fuse('f_adf', 'AD FAN', 'W', 'ADF', 20); fuse('f_abs', 'ABS', 'W', 'ABSF', 30); fuse('f_btn', 'BTN', 'W', 'BTN', 40);
fuse('f_tail', 'TAIL', 'BTN', 'TAIL', 15); fuse('f_room', 'ROOM', 'BTN', 'ROOM', 10); fuse('f_haz', 'HAZARD', 'BTN', 'HAZ', 15); fuse('f_stop', 'STOP', 'BTN', 'STOP', 15);
add('k_acc', 'Ignition switch: ACC', 'sw', 'W', 'ACC', 'power', {on: key('acc', 'on'), info: 'On in ACC and ON. It drops out while you crank.'});
add('k_ig1', 'Ignition switch: IG1', 'sw', 'W', 'IG1', 'power', {on: key('on', 'start'), info: 'On in ON and START, so the engine keeps its spark and fuel while cranking.'});
add('k_ig2', 'Ignition switch: IG2', 'sw', 'W', 'IG2', 'power', {on: key('on'), info: 'On in ON only. Heater, wipers and windows stop while you crank.'});
add('k_st', 'Ignition switch: START', 'sw', 'W', 'ST', 'start', {on: key('start'), info: 'Only while you hold the key against the spring.'});
fuse('f_cig', 'CIGAR', 'ACC', 'CIG', 15); fuse('f_eng', 'ENGINE', 'IG1', 'ENG', 15); fuse('f_met', 'METER', 'IG1', 'MET', 15);
fuse('f_htr', 'HEATER', 'IG2', 'HTR', 30); fuse('f_wip', 'WIPER', 'IG2', 'WIP', 20); fuse('f_pw', 'POWER WIND', 'IG2', 'PW', 30);
add('interlock', 'Starter interlock switch (clutch pedal)', 'sw', 'ST', 'STS', 'start', {on: s => s.auto ? s.sel === 'P' || s.sel === 'N' : s.clutch, info: 'The starter only turns with the clutch pressed to the floor. The first stretch of wire after it is plain brown.'});
add('solenoid', 'Starter solenoid', 'coil', 'STS', G, 'start', {ohm: 1.4, est: true, info: 'Pulls the starter gear into the flywheel and closes the heavy contact.'});
fuse('f_sts', 'ST SIGN', 'STS', 'P1C', 10, 'start'); E.at(-1).info = 'Feeds only ECU pin 1C. Not used on 1997 cars with a manual gearbox.';
add('in_1c', 'ECU 1C: starter signal', 'pinr', 'P1C', G, 'start', {ohm: 10000, pin: '1C', when: stock, info: 'Tells the stock ECU that the engine is being cranked. 1996 cars only. Our ECU works it out from the rpm.'});
lamp('l_chg', 'Charge lamp', 'MET', 'CHG', 1.4, 'start', {dash: 1, info: 'Its current also wakes the alternator up. Two resistors beside the bulb do the same job if the bulb burns out.'});
add('alt_l', 'Alternator, lamp terminal', 'sw', 'CHG', G, 'start', {on: s => !s.charging, ohm: 1, info: 'The alternator grounds the lamp until it is charging.'});

// engine and fuel
relay('mainr', 'Main relay', 'ENG', G, 'INJF', 'MR', 'engine', 95, 'The key closes it. It feeds the ECU, the injectors, the valves and the pump relay.');
add('ecu', 'ECU', 'res', 'MR', G, 'engine', {pin: '4B', ohm: s => ours(s) ? 40 : 28, est: true, info: 'The power for the computer itself, through pin 4B.'});
add('wbo', 'Wideband sensor heater', 'res', 'MR', G, 'engine', {ohm: s => s.running ? 18 : 1e6, est: true, when: ours, info: 'Bosch LSU 4.9, driven from our board. It heats once the engine runs.'});
add('maf', 'Airflow meter', 'res', 'MR', G, 'engine', {ohm: 40, est: true, info: 'The stock ECU measures the air with it. Our ECU can read it, but takes the fuel from its pressure sensor. It does use the air temperature sensor inside the meter.'});
add('cas', 'Cam angle sensor', 'res', 'MR', G, 'engine', {ohm: 400, est: true, info: 'Tells the ECU where the engine is in its cycle: signals 4F and 4G.'});
relay('pumpr', 'Fuel pump relay', 'MR', 'P1U', 'MR', 'FP', 'engine', 90, 'Fed by the main relay, switched by the ECU on 1U.');
add('d_1u', 'ECU 1U: fuel pump', 'drv', 'P1U', G, 'engine', {pin: '1U', duty: s => s.out.pump, load: 90});
add('pump', 'Fuel pump', 'motor', 'FP', G, 'engine', {ohm: 3.2, est: true, info: 'In the tank.'});
[['4U', 1], ['4V', 2], ['4W', 3], ['4X', 4]].forEach(([p, n]) => {
  add('inj' + n, 'Injector ' + n, 'res', 'MR', 'P' + p, 'engine', {ohm: 14, info: 'Mazda: 12 to 16 Ω. The current shown is the average; the scope on the ECU page shows each shot.'});
  add('d_' + p.toLowerCase(), `ECU ${p}: injector ${n}`, 'drv', 'P' + p, G, 'engine', {pin: p, duty: s => s.out.inj, load: 14});
});
const valve = (id, name, pin, ohm, out, info, est, when) => {
  add(id, name, 'res', 'MR', 'P' + pin, 'engine', {ohm, info, est});
  add('d_' + pin.toLowerCase(), `ECU ${pin}: ${name[0] === 'E' ? name : name.toLowerCase()}`, 'drv', 'P' + pin, G, 'engine', {pin, duty: s => s.out[out], load: ohm, when});
};
valve('iac', 'Idle valve', '4Q', 11.5, 'idle', 'Mazda: 10.7 to 12.3 Ω. The ECU switches it fast to let more or less air past the closed throttle.');
valve('purge', 'Purge valve', '4T', 25, 'purge', 'Mazda: 23 to 27 Ω. Lets fuel vapour from the canister into the engine. Our ECU does not drive it, so it stays shut.', false, stock);
valve('egrv', 'EGR vacuum valve', '4P', 28, 'egrOn', 'Opens the exhaust gas valve. Our ECU does not drive it.', true, stock);
valve('egrt', 'EGR vent valve', '4O', 28, 'egrVent', 'Closes the exhaust gas valve again. Our ECU does not drive it.', true, stock);
valve('prc', 'Fuel pressure solenoid', '4J', 28, 'prc', 'Raises the fuel pressure at idle for about 150 seconds after a hot start: coolant above 90 °C and intake air above 70 °C. Our ECU does not drive it.', true, stock);
add('coil14', 'Ignition coil, cylinders 1 and 4', 'res', 'IG1', G, 'engine', {pin: '4N', ohm: s => coilOhm(s), est: true, info: 'Fires both cylinders at once. The ECU only sends the trigger on 4N; the coil has its own igniter. Average current shown.'});
add('coil23', 'Ignition coil, cylinders 2 and 3', 'res', 'IG1', G, 'engine', {pin: '4R', ohm: s => coilOhm(s), est: true, info: 'As the other coil, triggered on 4R.'});
add('o2f', 'Front oxygen sensor heater', 'res', 'MET', 'P3M', 'engine', {ohm: 13, when: stock, info: 'Mazda: 13 Ω. With our ECU the stock sensor is unplugged and the wideband takes its place.'});
add('d_3m', 'ECU 3M: oxygen sensor heater', 'drv', 'P3M', G, 'engine', {pin: '3M', duty: s => s.out.o2h, load: 13, when: stock});
add('o2r', 'Rear oxygen sensor heater', 'res', 'MET', G, 'engine', {ohm: 13, info: 'Grounded in the harness on 1996 cars, so it heats whenever the key is on. On 1997 cars the ECU switches it on 4Z.'});
const pull = (id, pin, ohm, info, when) => add(id, `ECU ${pin}: pull-up`, 'pinr', 'MR', 'P' + pin, pin === '1K' || pin === '1P' ? 'ac' : 'engine', {pin, ohm, info, when, pullup: 1});
pull('pu_1l', '1L', 4700, 'Holds the wire at battery voltage until a switch grounds it.');
add('sw_clutch', 'Clutch switch', 'sw', 'P1L', G, 'engine', {on: s => s.clutch && !s.auto});
add('sw_neutral', 'Neutral switch', 'sw', 'P1L', G, 'engine', {on: s => s.auto ? s.sel === 'P' || s.sel === 'N' : s.gear === 'N'});
pull('pu_3p', '3P', 4700, 'Our ECU has no connection here.', stock);
add('sw_ps', 'Power steering pressure switch', 'sw', 'P3P', G, 'engine', {on: s => s.steer && s.running});

// cooling
relay('cfanr', 'Radiator fan relay', 'ENG', 'P1A', 'CFAN', 'CF', 'cool', 90, 'Switched by the ECU on 1A.');
add('d_1a', 'ECU 1A: radiator fan', 'drv', 'P1A', G, 'cool', {pin: '1A', duty: s => s.out.fan1, load: 90});
add('fan1', 'Radiator fan', 'motor', 'CF', G, 'cool', {ohm: 2.05, info: 'Mazda: 5.9 A at battery voltage, up to 10 % more. With the alternator charging it takes more.'});
relay('cfan2r', 'Second fan relay', 'ENG', 'P1B', 'ADF', 'CF2', 'cool', 90, 'Switched by the ECU on 1B. On cars with A/C.');
add('d_1b', 'ECU 1B: second fan', 'drv', 'P1B', G, 'cool', {pin: '1B', duty: s => s.out.fan2, load: 90});
add('fan2', 'Second fan (A/C condenser)', 'motor', 'CF2', G, 'cool', {ohm: 2.1, est: true});

// heater and A/C
add('blower', 'Blower motor', 'motor', 'HTR', 'BLW', 'ac', {ohm: .95, est: true});
add('bl4', 'Fan switch: 4', 'sw', 'BLW', G, 'ac', {on: s => s.blower === 4});
add('br1', 'Blower resistor', 'res', 'BLW', 'BLR', 'ac', {ohm: .5, est: true, info: 'A thermal fuse sits here. When it goes, speeds 1 to 3 are dead and 4 still works.'}); add('bl3', 'Fan switch: 3', 'sw', 'BLR', G, 'ac', {on: s => s.blower === 3});
add('br2', 'Blower resistor', 'res', 'BLR', 'BLG', 'ac', {ohm: .8, est: true}); add('bl2', 'Fan switch: 2', 'sw', 'BLG', G, 'ac', {on: s => s.blower === 2});
add('br3', 'Blower resistor', 'res', 'BLG', 'BLY', 'ac', {ohm: 1.5, est: true}); add('bl1', 'Fan switch: 1', 'sw', 'BLY', G, 'ac', {on: s => s.blower === 1});
pull('pu_1p', '1P', 4700, 'Tells the stock ECU the blower is on 2 or higher, so it can raise the idle. Our ECU has no connection here.', stock);
add('sw_1p', 'Fan switch: second contact', 'sw', 'P1P', G, 'ac', {on: s => s.blower >= 2});
pull('pu_1k', '1K', 4700, 'Holds the request wire high. The A/C switch pulls it low.');
add('acps', 'Refrigerant pressure switch', 'sw', 'P1K', 'ACT', 'ac', {on: () => true, info: 'Opens when the gas pressure is too low or too high.'});
add('acth', 'Thermoswitch', 'sw', 'ACT', 'ACS', 'ac', {on: () => true, info: 'Opens when the evaporator is about to freeze, at 0 to 2 °C.'});
add('ac_d', 'Diode in the heater panel', 'diode', 'ACS', 'ACX', 'ac', {info: 'Lets the request current out, and keeps the button lamp from feeding the request wire.'});
add('acsw', 'A/C button', 'sw', 'ACX', 'BLY', 'ac', {on: s => s.ac, info: 'Its ground comes through the fan switch, so the A/C cannot run with the blower off.'});
lamp('l_ac', 'A/C button lamp', 'WIP', 'ACX', 1.4, 'ac', {est: true, diode: 1, info: 'With a diode of its own, so the request wire cannot feed the wiper fuse backwards.'});
relay('acr', 'A/C relay', 'WIP', 'P1G', 'ADF', 'ACC2', 'ac', 90, 'Switched by the ECU on 1G.');
add('d_1g', 'ECU 1G: A/C relay', 'drv', 'P1G', G, 'ac', {pin: '1G', duty: s => s.out.ac, load: 90});
add('clutch', 'A/C compressor clutch', 'res', 'ACC2', G, 'ac', {ohm: 3.6, est: true, info: 'A magnet that locks the compressor to its belt pulley.'});

// headlights
relay('hlr', 'Headlight relay', 'HEAD', 'HLC', 'HEAD', 'HL', 'head', 95, 'Works without the key. That is how the lights can drain the battery.');
add('sw_hl', 'Light switch: headlights', 'sw', 'HLC', G, 'head', {on: s => s.lights === 2});
add('sw_lo', 'Dimmer switch: low', 'sw', 'HL', 'LO', 'head', {on: s => !s.high}); add('sw_hi', 'Dimmer switch: high', 'sw', 'HL', 'HI', 'head', {on: s => s.high});
add('sw_pass', 'Flash-to-pass', 'sw', 'HEAD', 'HI', 'head', {on: s => s.pass, info: 'Feeds the high beams straight from the HEAD fuse, with the lights off and the key out too.'});
lamp('h_ll', 'Left headlight, low', 'LO', G, 40, 'head'); lamp('h_lr', 'Right headlight, low', 'LO', G, 40, 'head');
lamp('h_hl', 'Left headlight, high', 'HI', G, 60, 'head'); lamp('h_hr', 'Right headlight, high', 'HI', G, 60, 'head');
lamp('l_hi', 'High beam lamp', 'HI', G, 3.4, 'head', {dash: 1});
add('sw_fog', 'Fog light switch', 'sw', 'LO', 'FOG', 'head', {on: s => s.fog, info: 'An option. Works with the low beams only.'});
lamp('fogl', 'Left fog light', 'FOG', G, 35, 'head', {est: true}); lamp('fogr', 'Right fog light', 'FOG', G, 35, 'head', {est: true});
add('rhr_c', 'Lid relay, coil', 'coil', 'HL', G, 'head', {ohm: 95, est: true, info: 'Pulls in while the low or high beams have power. A timer in it holds the lids up for a moment after a flash of the high beams; that hold is left out here.'});
add('rhr_dn', 'Lid relay, rest contact', 'sw', 'HEAD', 'RDC', 'head', {on: s => !s.lidUp, info: 'The order to the lids comes through the HEAD fuse. RETRACTOR feeds only the motors, so the lids need both fuses.'});
add('sw_rdn', 'Lid button: down', 'sw', 'RDC', 'RDN', 'head', {on: s => !s.lidsUp}); add('sw_rup', 'Lid button: up', 'sw', 'RDC', 'RUP', 'head', {on: s => s.lidsUp, info: 'Raises the lids with the lights off.'});
add('rhr_up', 'Lid relay, working contact', 'sw', 'HEAD', 'RUP', 'head', {on: s => s.lidUp});
for (const [k, c, m, n] of [['l', 'RCL', 'RML', 'Left'], ['r', 'RCR', 'RMR', 'Right']]) {
  const cam = 'Turned by the motor. It cuts the relay when the lid has arrived. A diode in this wire keeps the up and down orders apart.';
  add('cu_' + k, n + ' lid cam switch: not up yet', 'sw', 'RUP', c, 'head', {on: s => s.lid < .999, diode: 1, info: cam}); add('cd_' + k, n + ' lid cam switch: not down yet', 'sw', 'RDN', c, 'head', {on: s => s.lid > .001, diode: 1, info: cam});
  add('rc_' + k, n + ' lid motor relay, coil', 'coil', c, G, 'head', {ohm: 95, est: true}); add('ret_' + k, n + ' lid motor relay, contact', 'contact', 'RETR', m, 'head', {coil: 'rc_' + k, info: 'Inside the motor unit. At rest it grounds the motor, which stops it dead.'});
  add('lid_' + k, n + ' headlight lid motor', 'motor', m, G, 'head', {ohm: 2, est: true, info: 'It always turns the same way: half a turn lifts the lid, the next half lowers it. A thermal switch protects it.'});
  add('rd_' + k, n + ' lid lamp diode', 'diode', c, 'RLI', 'head');
}
lamp('l_ret', 'Lid lamp (RETRACT)', 'RLI', G, 1.4, 'head', {dash: 1, info: 'Lit while a lid is moving.'});

// parking and tail lights
relay('tnsr', 'Tail light relay (TNS)', 'TAIL', 'TNSC', 'TAIL', 'TNS', 'tail', 95, 'Both clicks of the light switch close it. Works without the key.');
add('sw_tns', 'Light switch: parking lights', 'sw', 'TNSC', G, 'tail', {on: s => s.lights >= 1});
lamp('pk_l', 'Left parking light', 'TNS', G, 8, 'tail'); lamp('pk_r', 'Right parking light', 'TNS', G, 8, 'tail');
lamp('fm_l', 'Left front marker', 'TNS', G, 3.8, 'tail'); lamp('fm_r', 'Right front marker', 'TNS', G, 3.8, 'tail');
lamp('tl_l', 'Left tail light', 'TNS', G, 8, 'tail'); lamp('tl_r', 'Right tail light', 'TNS', G, 8, 'tail');
lamp('rm_l', 'Left rear marker', 'TNS', G, 3.8, 'tail'); lamp('rm_r', 'Right rear marker', 'TNS', G, 3.8, 'tail');
lamp('lp_l', 'Licence plate light, left', 'TNS', G, 7.5, 'tail'); lamp('lp_r', 'Licence plate light, right', 'TNS', G, 7.5, 'tail');
lamp('ill', 'Dash, heater, radio and switch lights', 'TNS', 'DIM', 20, 'tail', {est: true}); add('dimmer', 'Dash light dimmer', 'res', 'DIM', G, 'tail', {ohm: .5, est: true});
add('in_1h', 'ECU 1H: lights are on', 'pinr', 'TNS', G, 'tail', {pin: '1H', ohm: 10000, when: stock, info: 'The stock ECU can raise the idle for the load. Our ECU has no connection here.'});

// turn signals: HAZARD feeds the lamps through the flasher unit, always. METER only feeds the stalk, which tells the flasher which side
add('sw_tl', 'Turn switch: left', 'sw', 'MET', 'TSL', 'turn', {on: s => s.turn === 'left', info: 'Carries only a small signal to the flasher unit, not the lamp current.'}); add('fls_il', 'Flasher unit, left input', 'res', 'TSL', G, 'turn', {ohm: 200, est: true});
add('sw_tr', 'Turn switch: right', 'sw', 'MET', 'TSR', 'turn', {on: s => s.turn === 'right', info: 'Carries only a small signal to the flasher unit, not the lamp current.'}); add('fls_ir', 'Flasher unit, right input', 'res', 'TSR', G, 'turn', {ohm: 200, est: true});
add('fls_h', 'Flasher unit, hazard input', 'res', 'HAZ', 'HZC', 'turn', {ohm: 2000, est: true}); add('sw_haz', 'Hazard switch', 'sw', 'HZC', G, 'turn', {on: s => s.hazard, info: 'Only grounds a wire of the flasher unit, which then flashes both sides. Works without the key.'});
add('fls_l', 'Flasher unit, left contact', 'sw', 'HAZ', 'TL', 'turn', {on: s => s.blink && (s.sigH || s.sigL), info: 'The lamps of the turn signals and the hazards both run on the HAZARD fuse.'}); add('fls_r', 'Flasher unit, right contact', 'sw', 'HAZ', 'TR', 'turn', {on: s => s.blink && (s.sigH || s.sigR), info: 'The lamps of the turn signals and the hazards both run on the HAZARD fuse.'});
lamp('t_fl', 'Left front turn signal', 'TL', G, 27, 'turn'); lamp('t_rl', 'Left rear turn signal', 'TL', G, 27, 'turn'); lamp('l_tl', 'Left turn lamp', 'TL', G, 3.4, 'turn', {dash: 1});
lamp('t_fr', 'Right front turn signal', 'TR', G, 27, 'turn'); lamp('t_rr', 'Right rear turn signal', 'TR', G, 27, 'turn'); lamp('l_tr', 'Right turn lamp', 'TR', G, 3.4, 'turn', {dash: 1});

// brake lights, reverse, horn
add('sw_brk', 'Brake light switch', 'sw', 'STOP', 'BRK', 'brake', {on: s => s.brake, info: 'On the pedal. Fed from the STOP fuse, so the brake lights work without the key.'});
lamp('b_l', 'Left brake light', 'BRK', G, 27, 'brake'); lamp('b_r', 'Right brake light', 'BRK', G, 27, 'brake'); lamp('b_h', 'High brake light', 'BRK', G, 18.4, 'brake');
add('in_1q', 'ECU 1Q: brake pedal', 'pinr', 'BRK', G, 'brake', {pin: '1Q', ohm: 10000, when: stock, info: 'Our ECU has no connection here.'});
add('sw_bup', 'Reverse switch', 'sw', 'MET', 'BUP', 'brake', {on: s => s.gear === 'R', info: 'On the gearbox.'});
lamp('r_l', 'Left reversing light', 'BUP', G, 27, 'brake'); lamp('r_r', 'Right reversing light', 'BUP', G, 27, 'brake');
relay('hornr', 'Horn relay', 'STOP', 'HRC', 'STOP', 'HRN', 'brake', 95, 'The horn works without the key.');
add('sw_horn', 'Horn button', 'sw', 'HRC', G, 'brake', {on: s => s.horn}); add('horn', 'Horn', 'motor', 'HRN', G, 'brake', {ohm: 3.2, est: true});

// cluster
add('gauges', 'Tachometer', 'res', 'MET', G, 'dash', {ohm: 120, est: true, info: 'The ECU sends the engine speed to the tachometer on 4L.'});
lamp('l_mil', 'Check-engine lamp', 'MET', 'P1E', 1.4, 'dash', {dash: 1}); add('d_1e', 'ECU 1E: check-engine lamp', 'drv', 'P1E', G, 'dash', {pin: '1E', duty: s => s.out.mil, load: 110});
lamp('l_brk', 'Brake warning lamp', 'MET', 'BWL', 1.4, 'dash', {dash: 1}); add('sw_bf', 'Brake fluid level sensor', 'sw', 'BWL', G, 'dash', {on: s => s.fluidLow, info: 'Lights the same lamp as the parking brake.'}); add('sw_pb', 'Parking brake switch', 'sw', 'BWL', G, 'dash', {on: s => s.park});
add('bulbchk', 'Bulb check while cranking', 'sw', 'BWL', G, 'dash', {on: s => s.key === 'start', info: 'A transistor in the cluster lights the brake lamp while the key is in START.'});
lamp('l_bag', 'Air bag lamp', 'MET', 'ABL', 2, 'dash', {dash: 1}); add('bagl', 'Air bag unit, lamp output', 'sw', 'ABL', G, 'dash', {on: s => s.tIg < 6, info: 'A self-test each time the key goes on. The six seconds are an estimate.'});
lamp('l_abs', 'ABS lamp', 'MET', 'ASL', 1.4, 'dash', {dash: 1}); add('absl', 'ABS unit, lamp output', 'sw', 'ASL', G, 'dash', {on: s => s.tIg < 3});
add('g_tmp', 'Water temperature gauge', 'res', 'MET', 'WTG', 'dash', {ohm: 90, est: true}); add('temps', 'Water temperature sender', 'res', 'WTG', G, 'dash', {ohm: s => 25 + 300 * Math.exp(-s.clt / 40), est: true, info: 'A sensor of its own, in series with the gauge. The ECU has another one.'});
add('g_fl', 'Fuel gauge', 'res', 'MET', 'FLG', 'dash', {ohm: 90, est: true}); add('fuels', 'Fuel level sender', 'res', 'FLG', G, 'dash', {ohm: 45, est: true, info: 'In the tank, in series with the gauge.'});
add('g_oil', 'Oil pressure gauge', 'res', 'MET', 'OIL', 'dash', {ohm: 120, est: true, info: 'Mazda draws a plain switch behind it on these cars: the needle shows pressure or no pressure, not how much.'}); add('sw_oil', 'Oil pressure switch', 'sw', 'OIL', G, 'dash', {on: s => s.rpm > 150});
lamp('l_belt', 'Seat belt lamp', 'MET', 'SBL', 1.4, 'dash', {dash: 1}); add('belt_t', 'Warning unit, belt lamp', 'sw', 'SBL', G, 'dash', {on: s => s.tIg < 6, info: 'A timer lights the lamp each time the key goes on. The six seconds are an estimate.'});

// wipers
add('wp_lo', 'Wiper switch: low and intermittent', 'sw', 'WIP', 'WLO', 'wipe', {on: s => s.wiper === 'low' || (s.wiper === 'int' && s.wipeNow)}); add('wm_lo', 'Wiper motor, low-speed brush', 'motor', 'WLO', G, 'wipe', {ohm: 4.2, est: true, info: 'One motor with two brushes, one for each speed.'});
add('wp_hi', 'Wiper switch: high', 'sw', 'WIP', 'WHI', 'wipe', {on: s => s.wiper === 'high'}); add('wm_hi', 'Wiper motor, high-speed brush', 'motor', 'WHI', G, 'wipe', {ohm: 2.8, est: true, info: 'The same motor as for the low speed.'});
add('wp_cam', 'Park switch in the wiper motor', 'sw', 'WIP', 'WPK', 'wipe', {on: s => s.wipePos > 0, info: 'Turned by the motor. It keeps the wipers running after you switch them off, until the blades are down.'}); add('wp_int', 'Intermittent relay, rest contact', 'sw', 'WPK', 'WLO', 'wipe', {on: s => s.wiper === 'off' || (s.wiper === 'int' && !s.wipeNow)});
add('sw_wsh', 'Washer switch', 'sw', 'WIP', 'WSH', 'wipe', {on: s => s.washer}); add('washer', 'Washer pump', 'motor', 'WSH', G, 'wipe', {ohm: 4, est: true});

// windows and mirrors
const win = (side, A, B, k, n) => {
  add(k + 'o', `${n} window switch: open`, 'sw', 'PW', A, 'win', {on: s => s[side] === 'open'}); add(k + 'og', `${n} window switch: rest`, 'sw', A, G, 'win', {on: s => s[side] !== 'open'});
  add(k + 'c', `${n} window switch: close`, 'sw', 'PW', B, 'win', {on: s => s[side] === 'close'}); add(k + 'cg', `${n} window switch: rest`, 'sw', B, G, 'win', {on: s => s[side] !== 'close'});
  add(k + 'm', `${n} window motor`, 'motor', A, B, 'win', {ohm: s => s[side + 'Pos'] <= 0 && s[side] === 'close' || s[side + 'Pos'] >= 1 && s[side] === 'open' ? 1.1 : 2.2, est: true, info: 'At rest both ends are grounded. The switch lifts one end to battery voltage, and which end decides the direction.'});
};
win('winL', 'WLA', 'WLB', 'wl', 'Left'); win('winR', 'WRA', 'WRB', 'wr', 'Right');
add('mirror', 'Power mirror motor', 'motor', 'CIG', G, 'win', {ohm: s => s.mirror ? 40 : 1e7, est: true});

// cabin
add('mem', 'Radio memory and clock', 'res', 'ROOM', G, 'cabin', {ohm: 1500, est: true, info: 'Always on.'});
add('ecumem', 'ECU 4I: memory supply', 'pinr', 'ROOM', G, 'cabin', {pin: '4I', ohm: 2500, est: true, when: stock, info: 'Keeps the stock ECU’s fault codes and learned fuel trims while the car is off. Our ECU stores its settings in flash and needs no supply here.'});
lamp('dome', 'Interior light', 'ROOM', 'INT', 10, 'cabin', {est: true, info: 'It has a switch of its own: off, door, on. Shown here in the door position.'}); add('sw_door', 'Door switches', 'sw', 'INT', G, 'cabin', {on: s => s.door});
add('sw_keyin', 'Key-in switch', 'sw', 'ROOM', 'KEYR', 'cabin', {on: s => s.keyIn}); add('chime', 'Warning chime', 'res', 'KEYR', 'ALM', 'cabin', {ohm: 400, est: true, info: 'Sounds with a door open and the key still in, and for a moment after key-on if the belt is open.'});
add('ch_d', 'Chime diode to the door switches', 'diode', 'ALM', 'INT', 'cabin'); add('ch_b', 'Warning unit, belt chime', 'sw', 'ALM', 'BCK', 'cabin', {on: s => s.tIg < 6}); add('sw_belt', 'Seat belt buckle switch', 'sw', 'BCK', G, 'cabin', {on: s => !s.belt, info: 'Closed while the belt is open.'});
lamp('trunkl', 'Trunk light', 'ROOM', 'TRK', 5, 'cabin', {est: true}); add('sw_trk', 'Trunk light switch', 'sw', 'TRK', G, 'cabin', {on: s => s.trunk});
add('radio', 'Radio', 'res', 'CIG', G, 'cabin', {ohm: s => s.radio ? 9 : 1e7, est: true});
add('lighter', 'Cigarette lighter', 'res', 'CIG', G, 'cabin', {ohm: s => s.lighter ? 1.6 : 1e7, est: true});
add('ant_r', 'Antenna relay', 'sw', 'ANT', 'ANM', 'cabin', {on: s => s.antMoving, info: 'The radio tells it to go up. It turns the motor the other way to come down. An option.'}); add('antm', 'Power antenna motor', 'motor', 'ANM', G, 'cabin', {ohm: 5, est: true});
relay('defr', 'Rear defroster relay', 'WIP', 'DEFC', 'DEFOG', 'DEF', 'cabin', 95, 'Hardtop cars. A 1.4 W lamp in the cluster shows it is on; it is left out here.');
add('sw_def', 'Defroster switch', 'sw', 'DEFC', G, 'cabin', {on: s => s.defrost});
add('defh', 'Rear window heater', 'res', 'DEF', G, 'cabin', {ohm: 1.7, est: true});
add('in_1j', 'ECU 1J: defroster is on', 'pinr', 'DEF', G, 'cabin', {pin: '1J', ohm: 10000, when: stock, info: '1996 cars only. Our ECU has no connection here.'});

// ABS, air bag, cruise
add('absu', 'ABS computer', 'res', 'ENG', G, 'safe', {ohm: 40, est: true, info: 'An option.'});
add('abs_v', 'ABS valve relay', 'sw', 'BTN', 'VALV', 'safe', {on: s => s.tIg > 1 && s.tIg < 1e8}); add('valves', 'ABS valves', 'res', 'VALV', G, 'safe', {ohm: s => s.absActive ? 3 : 400, est: true, info: 'Six valves. The ABS computer grounds each one by itself.'});
add('abs_p', 'ABS pump relay', 'sw', 'ABSF', 'PMP', 'safe', {on: s => s.absActive}); add('absp', 'ABS pump', 'motor', 'PMP', G, 'safe', {ohm: 1, est: true});
add('bag', 'Air bag computer, METER supply', 'res', 'MET', G, 'safe', {ohm: 120, est: true, info: 'It has two supplies, so one blown fuse does not switch it off.'}); add('bag2', 'Air bag computer, ENGINE supply', 'res', 'ENG', G, 'safe', {ohm: 120, est: true, info: 'It has two supplies, so one blown fuse does not switch it off.'});
add('sw_crz', 'Cruise main switch', 'sw', 'MET', 'CRZ', 'safe', {on: s => s.cruise}); add('cruise', 'Cruise control unit', 'res', 'CRZ', G, 'safe', {ohm: 40, est: true, info: 'The brake pedal cuts its valves through a second switch; the clutch and neutral switches cancel it too.'}); lamp('l_crz', 'Cruise switch lamp', 'CRZ', G, 1.4, 'safe', {est: true}); add('crz_b', 'Cruise control unit, constant supply', 'res', 'STOP', G, 'safe', {ohm: 2500, est: true, info: 'From the STOP fuse, also with the key off.'});

export const PARTS = E, BY = Object.fromEntries(E.map(e => [e.id, e]));
export const FUSES = E.filter(e => e.type === 'fuse');

function coilOhm(s) {                     // average current of one coil: a ramp to about 6.5 A once per turn of the crank
  if (!s.spark || s.rpm < 60) return 1e6;
  return 12.5 / (.5 * 6.5 * s.dwell / 1000 * s.rpm / 60);
}

/* ---------------------------------------------------------------- the car's state */
export function newCar(ecu = 'stock') {
  return {
    ecu, key: 'lock', keyIn: false, t: 0, tIg: 1e9, clutch: false, gear: 'N', throttle: 0, brake: false, park: true, steer: false, slip: false,
    lights: 0, high: false, pass: false, fog: false, lidsUp: false, turn: '', hazard: false, horn: false, wiper: 'off', washer: false, blower: 0, ac: false, defrost: false,
    radio: false, lighter: false, door: false, trunk: false, winL: '', winR: '', winLPos: 0, winRPos: 0, mirror: false, cruise: false, belt: true, fluidLow: false, lidUp: false, wipePos: 0,
    rpm: 0, running: false, crankT: 0, stoppedT: 1e9, runT: 0, speed: 0, clt: 20, iat: 22, map: 101, fuelP: .4, spark: false, dwell: 4, pw: 0,
    charging: false, blink: false, blinkT: 0, wipeNow: false, lid: 0, lidMoving: false, ant: 0, antMoving: false, absActive: false, hotStart: false, f1: false, f2: false,
    out: {pump: 0, inj: 0, idle: 0, purge: 0, egrOn: 0, egrVent: 0, prc: 0, o2h: 0, fan1: 0, fan2: 0, ac: 0, mil: 0}, ecuOn: false,
    pulled: {}, blown: {}, short: {}, heat: {}, on: {}, v: {}, i: {}, lampV: {}, back: {}, fwd: {}, altI: 0, batI: 0, log: [],
  };
}

/* ---------------------------------------------------------------- solving the circuit */
// nets with few parts first: the elimination then stays sparse and takes a fraction of the time
const NODE = {}, deg = n => E.filter(e => e.a === n || e.b === n).length; let N = 0;
for (const n of Object.keys(NETS).filter(n => n !== G && deg(n)).sort((a, b) => deg(a) - deg(b))) NODE[n] = N++;
for (const e of E) for (const n of [e.a, e.b]) if (n !== G && !(n in NODE)) throw new Error('no net ' + n);
// the battery gives current through 13 mΩ, but takes charge far less willingly
const EMF = 12.6, RBAT = .013, RCHG = .17, ALTV = 14.5, ALTR = .008, VD = .7;   // a diode drops 0.7 V
const A = new Float64Array(N * N), rhs = new Float64Array(N);

export const present = (s, e) => !e.when || e.when(s);
function ohms(s, e) {
  if (!present(s, e)) return Infinity;
  const r = typeof e.ohm === 'function' ? e.ohm(s) : e.ohm;
  switch (e.type) {
    case 'diode': return s.fwd[e.id] ? .5 : Infinity;
    case 'fuse': return s.pulled[e.id] || s.blown[e.id] ? Infinity : .06 / e.amp;
    case 'sw': return e.on(s) && !(e.diode && s.back[e.id]) ? (r || .008) : Infinity;
    case 'contact': return s.on[e.coil] ? (r || .006) : Infinity;
    case 'lamp': {                         // a filament's resistance rises with its brightness; rated at 12.8 V
      if (e.diode && s.back[e.id]) return Infinity;
      const x = Math.max(.12, Math.abs(s.lampV[e.id] ?? 12.8) / 12.8);
      return 12.8 * 12.8 / e.w * Math.pow(x, .45);
    }
    case 'drv': {                          // switched to ground part of the time: gives the right average current and pin voltage
      const d = s.ecuOn ? e.duty(s) : 0;
      return d <= .0005 ? Infinity : (e.load + .25) / d - e.load;
    }
    case 'alt': return Infinity;
    default: return r;
  }
}
function once(s) {
  A.fill(0); rhs.fill(0);
  for (let k = 0; k < N; k++) A[k * N + k] = 1e-7;
  const g = {};
  const stamp = (a, b, y) => {
    const i = NODE[a], j = NODE[b];
    if (i !== undefined) A[i * N + i] += y; if (j !== undefined) A[j * N + j] += y;
    if (i !== undefined && j !== undefined) { A[i * N + j] -= y; A[j * N + i] -= y; }
  };
  for (const e of E) { const r = ohms(s, e); g[e.id] = r === Infinity ? 0 : 1 / Math.max(r, 1e-4); if (g[e.id]) stamp(e.a, e.b, g[e.id]);
    if (e.type === 'diode' && g[e.id]) { if (e.a !== G) rhs[NODE[e.a]] += VD * g[e.id]; if (e.b !== G) rhs[NODE[e.b]] -= VD * g[e.id]; } }
  for (const f of FUSES) if (s.short[f.id]) stamp(f.b, G, 40);
  const ib = NODE.BAT, iw = NODE.W;
  const rb = s.batChg ? RCHG : RBAT; A[ib * N + ib] += 1 / rb; rhs[ib] += EMF / rb;
  if (s.altMode === 'volt') { A[iw * N + iw] += 1 / ALTR; rhs[iw] += ALTV / ALTR; } else if (s.altMode === 'limit') rhs[iw] += s.altMax;
  // the matrix is symmetric and positive definite: elimination without pivoting is safe
  for (let k = 0; k < N; k++) {
    const p = A[k * N + k], nz = [];
    for (let j = k + 1; j < N; j++) if (A[k * N + j]) nz.push(j);
    for (const i of nz) { const f = A[k * N + i] / p; for (const j of nz) A[i * N + j] -= f * A[k * N + j]; rhs[i] -= f * rhs[k]; }
  }
  const x = new Float64Array(N);
  for (let i = N - 1; i >= 0; i--) { let v = rhs[i]; for (let j = i + 1; j < N; j++) v -= A[i * N + j] * x[j]; x[i] = v / A[i * N + i]; }
  s.v = {G: 0}; for (const n in NODE) s.v[n] = Math.abs(x[NODE[n]]) < 1e-6 ? 0 : x[NODE[n]];
  s.i = {}; for (const e of E) s.i[e.id] = g[e.id] ? (s.v[e.a] - s.v[e.b] - (e.type === 'diode' ? VD : 0)) * g[e.id] : 0;
  s.batI = (EMF - s.v.BAT) / rb;
  s.altI = s.altMode === 'volt' ? (ALTV - s.v.W) / ALTR : s.altMode === 'limit' ? s.altMax : 0;
  s.i.alternator = -s.altI;
}
/** Solves until relays, filaments and the alternator agree with the voltages they get. */
export function solve(s) {
  s.altMax = s.charging ? 65 * Math.min(1, .35 + s.rpm / 3500) : 0;
  s.altMode = s.charging ? 'volt' : 'off';
  for (let n = 0; n < 40; n++) {
    once(s);
    let move = 0;
    if (!!s.batChg !== s.batI < 0) { s.batChg = s.batI < 0; move = 1; }
    if (s.altMode === 'volt' && s.altI > s.altMax) { s.altMode = 'limit'; move = 1; }
    else if (s.altMode === 'volt' && s.altI < 0) { s.altMode = 'off'; move = 1; }
    for (const e of E) {
      const v = Math.abs(s.v[e.a] - s.v[e.b]);
      if (e.type === 'diode') { const on = s.v[e.a] - s.v[e.b] > VD; if (on !== !!s.fwd[e.id]) { s.fwd[e.id] = on; move = 1; } }
      else if (e.type === 'coil') { const on = v > (s.on[e.id] ? 3 : 6.5); if (on !== !!s.on[e.id]) { s.on[e.id] = on; move = 1; } }
      else if (e.diode && s.v[e.a] < s.v[e.b] !== !!s.back[e.id]) { s.back[e.id] = s.v[e.a] < s.v[e.b]; move = 1; }
      else if (e.type === 'lamp') { const o = s.lampV[e.id] ?? 12.8; if (Math.abs(o - v) > .02) { s.lampV[e.id] = v; move = 1; } }
    }
    if (!move) return n + 1;
  }
  return 40;
}

/* ---------------------------------------------------------------- what the ECUs do. Both get the same inputs */
export const ECU_FACTS = {
  stock: {name: 'Stock ECU', fan1: [97, 90], fan2: [108, 101], prime: 0},
  ours: {name: 'Our ECU', fan1: [92, 88], fan2: [95, 91], prime: 4},
};
const hyst = (on, x, [hi, lo]) => x > hi ? true : x < lo ? false : on;
function runEcu(s, dt) {
  const o = s.out, F = ECU_FACTS[s.ecu], us = s.ecu === 'ours', v = s.v;
  s.ecuOn = (v.MR || 0) > 6;
  s.ecuT = s.ecuOn ? (s.ecuT || 0) + dt : 0;
  if (!s.ecuOn) { for (const k in o) o[k] = 0; s.spark = false; s.pw = 0; s.f1 = s.f2 = false; return; }
  const turning = s.rpm > 60, cranking = turning && !s.running;
  // our ECU opens each injector once, 0.6 s after the key goes on, to wet the ports
  s.prime = us && !turning && s.ecuT >= .6 && s.ecuT - dt < .6;
  o.pump = turning || s.ecuT < F.prime ? 1 : 0;
  s.dwell = Math.min(4, 60000 / Math.max(s.rpm, 1) * .7);
  s.spark = turning && !s.revCut;
  // the shot: air per cylinder at this manifold pressure, divided by the injector's flow (265 cc/min), plus opening time
  const ve = .55 + .4 * Math.min(1, s.rpm / 4500), air = .552 * s.map / 101 * ve;
  s.pw = turning && !s.revCut && !s.overrun ? (cranking ? us ? 3.2 : 9 : air / 14.4 / 3.27 * 1000 * (1 + Math.max(0, 60 - s.clt) * .006) + 1) : 0;
  s.together = us && cranking;             // our ECU: all four injectors at once, four times per two turns, until the engine runs
  o.inj = s.prime ? .8 : Math.min(.95, s.pw / 1000 * s.rpm / 120 * (s.together ? 4 : 1));
  const cold = Math.max(0, 70 - s.clt) / 50;
  o.idle = us ? s.running ? Math.min(.9, .75 - .25 * (s.clt + 40) / 180 + (o.ac ? .15 : 0)) : .36
    : s.running ? Math.min(.8, .34 + .2 * cold + (o.ac ? .1 : 0) + (s.steer || s.blower >= 2 || s.lights ? .03 : 0)) : .65;
  s.acT = v.P1K < 3 && s.ecuT > .3 ? (s.acT || 0) + dt : 0; const wantAc = s.acT > (us ? .5 : 0);
  o.ac = wantAc && s.running && s.rpm > 500 && (us ? s.rpm < 5000 && s.clt < 100 && s.throttle < 75 : s.throttle < 90) ? 1 : 0;
  s.f1 = hyst(s.f1, s.clt, F.fan1); s.f2 = hyst(s.f2, s.clt, F.fan2);
  o.fan1 = !cranking && (s.f1 || o.ac) ? 1 : 0;
  o.fan2 = !cranking && (s.f2 || o.ac) ? 1 : 0;
  o.mil = (us ? turning : s.running) ? 0 : 1;
  if (us) { o.o2h = o.purge = o.egrOn = o.egrVent = o.prc = 0; return; }
  o.o2h = 1;
  const pedal = s.running && s.throttle > 3;
  o.purge = pedal && s.clt > 70 && s.gear !== 'N' && !s.clutch ? .3 : 0;                         // Mazda: warm, in gear, pedal pressed
  o.egrOn = pedal && s.clt > 55 && s.throttle < 70 && s.rpm < 3125 ? s.clt < 60 ? .2 : .4 : 0; o.egrVent = o.egrOn ? .3 : 0;   // Mazda: not at idle, above 3125 rpm or under heavy load
  o.prc = s.running && s.hotStart && s.runT < 149 && s.throttle < 3 ? 1 : 0;
}

/* ---------------------------------------------------------------- the rest of the car, a step of dt seconds */
export const RATIO = {1: 3.136, 2: 1.888, 3: 1.33, 4: 1, 5: .814, R: 3.758};
// our firmware's idle speed by coolant temperature
const IDLE = [[-40, 1180], [0, 1110], [20, 1070], [40, 1020], [60, 990], [70, 970], [80, 950], [999, 950]];
const idleRpm = s => { if (s.ecu !== 'ours') return Math.max(850 + Math.max(0, 70 - s.clt) * 9, s.out.ac ? 1000 : 0); const k = Math.max(1, IDLE.findIndex(p => s.clt < p[0])), [x, y] = IDLE[k - 1], [X, Y] = IDLE[k]; return y + (Y - y) * Math.max(0, s.clt - x) / (X - x); };
const near = (x, to, k) => x + (to - x) * Math.min(1, k);
export function step(s, dt) {
  s.t += dt;
  const say = (text, kind = '') => { s.log.push({t: s.t, text, kind}); if (s.log.length > 200) s.log.shift(); };
  const v = s.v, ig = (v.IG1 || 0) > 6;
  s.tIg = ig ? (s.tIg > 1e8 ? 0 : s.tIg + dt) : 1e9;

  // timers: flasher, intermittent wiper, lids, antenna, windows
  s.sigL = (v.TSL || 0) > 6; s.sigR = (v.TSR || 0) > 6; s.sigH = s.hazard && (v.HAZ || 0) > 6; const flash = s.sigL || s.sigR || s.sigH; s.blinkT = flash ? s.blinkT + dt : 0; s.blink = !!flash && s.blinkT % .72 < .38;
  s.wipeNow = s.wiper === 'int' && s.t % 5 < .4;
  if (s.i.wm_lo > 1 || s.i.wm_hi > 1) {     // the sweep: once started it runs on to the parked position
    s.wipePos += dt / (s.i.wm_hi > 1 ? .9 : 1.3); if (s.wipePos >= 1) s.wipePos = s.wiper === 'low' || s.wiper === 'high' || s.wipeNow ? s.wipePos - .999 : 0;
  }
  s.lidUp = (v.HL || 0) > 6 || (v.HI || 0) > 6;
  const wantLid = (v.RUP || 0) > 6 ? 1 : 0;
  s.lidMoving = (s.i.lid_l || 0) > 1;
  if (s.lidMoving) s.lid = Math.max(0, Math.min(1, s.lid + Math.sign(wantLid - s.lid) * dt / .8));
  const wantAnt = s.radio && (v.CIG || 0) > 7 ? 1 : 0;
  s.antMoving = Math.abs(s.ant - wantAnt) > .01 && (v.ANT || 0) > 7;
  if (s.antMoving) s.ant = Math.max(0, Math.min(1, s.ant + Math.sign(wantAnt - s.ant) * dt / 2.5));
  for (const w of ['winL', 'winR']) if (s[w] && (v.PW || 0) > 7) s[w + 'Pos'] = Math.max(0, Math.min(1, s[w + 'Pos'] + (s[w] === 'open' ? 1 : -1) * dt / 3));
  s.absActive = s.slip && s.brake && s.speed > 8 && ig;

  // fuel pressure, engine speed
  s.fuelP = s.i.pump > 1 ? Math.min(1, s.fuelP + dt * 1.6) : Math.max(0, s.fuelP - dt * (s.running ? 1.5 : .004));
  const starter = s.i.starter > 50, coils = (v.IG1 || 0) > 7;
  const burn = s.ecuOn && s.spark && coils && s.pw > 0 && s.fuelP > .5;
  const ratio = !s.auto && s.gear !== 'N' && !s.clutch ? RATIO[s.gear] * 37.7 : 0, wheel = ratio * s.speed;
  const idle = idleRpm(s), cutWas = s.revCut || s.overrun; let drive = 0;          // drive: what an automatic gearbox gives the car, m/s² (car_auto.js)
  if (!s.running) {
    s.crankT = starter && burn ? s.crankT + dt : 0;
    s.rpm = starter ? near(s.rpm, 20 * (v.BAT || 10), dt * 7) : ratio && s.speed > 3 ? near(s.rpm, wheel, dt * 8) : near(s.rpm, 0, dt * 5);
    if (s.rpm < 8) s.rpm = 0;
    s.runT = 0; if (s.auto) drive = s.auto(s, dt, {idle, free: 0, limit: 7200});
    if (s.crankT > .7 || (!starter && burn && s.rpm > 500)) { s.running = true; s.hotStart = s.clt > 90 && s.iat > 70; s.rpm = Math.max(s.rpm, 500); say('The engine fires and runs.', 'eng'); }
  } else {
    s.runT += dt;
    const limit = s.ecu === 'ours' ? (s.clt < 0 ? 4500 : s.clt < 40 ? 4500 + s.clt * 25 : s.clt < 70 ? 5500 + (s.clt - 40) * 56.7 : 7200) : 7200;
    s.revCut = s.rpm > limit ? true : s.rpm < limit - (s.ecu === 'ours' ? 50 : 200) ? false : s.revCut;
    const free = idle + s.throttle / 100 * 6900 + (s.runT < 1.2 && s.throttle < 2 ? 500 : 0);
    if (s.auto) drive = s.auto(s, dt, {idle, free, limit}); else if (ratio) s.rpm = Math.max(Math.min(idle, 1000), wheel, near(s.rpm, Math.min(free, 2600), dt * 2) * (wheel < 1200 ? 1 : 0));
    else s.rpm = near(s.rpm, s.revCut ? limit - 250 : free, dt * (s.throttle > 2 ? 3 : 2));
    s.overrun = s.ecu !== 'ours' && s.throttle < 1 && s.rpm > 1900 && (s.auto ? s.gear !== 'N' : !!ratio);
    if (!burn && !cutWas && !s.overrun && !s.revCut) {   // a deliberate cut is no stall
      s.running = false;
      const why = !coils ? 'no spark: the coils have no power' : !s.ecuOn ? 'the ECU has no power' : s.fuelP <= .5 ? 'no fuel: the pump has stopped' : 'no fuel or spark';
      say(s.key === 'lock' || s.key === 'acc' ? 'The engine stops: the key has cut the spark and the main relay.' : `The engine stalls: ${why}.`, 'eng');
    }
  }
  s.map = s.rpm < 60 ? 101 : s.running ? near(s.map, 101 - 71 * Math.exp(-.125 * s.throttle / Math.max(.5, s.rpm / 1000)) + (s.out.ac ? 4 : 0), dt * 8) : 92;

  // road speed: 1.8 engine, 1100 kg with the driver
  let acc = drive;
  if (s.running && ratio && !s.revCut) acc = (s.throttle / 100 * 140 * Math.min(1, 1.25 - Math.abs(s.rpm - 5000) / 9000) - (s.throttle < 1 && wheel > idle ? 25 : 0) + (wheel < idle ? 12 : 0)) * RATIO[s.gear] * 4.1 / .288 * .88 / 1100;
  const ms = s.speed / 3.6;
  acc -= ms > 0 ? .14 + .0005 * ms * ms + (s.brake ? (s.slip ? 4 : 8) : 0) + (s.park ? 3 : 0) : 0;
  if (ms === 0 && (s.brake || s.park || s.auto && s.sel === 'P')) acc = Math.min(0, acc);
  s.speed = Math.max(0, Math.min(200, (ms + acc * dt) * 3.6)); if (acc <= 0 && s.speed < .3) s.speed = 0;

  // coolant, about ten times faster than a real car
  const fans = (s.i.fan1 > 2 ? 1 : 0) + (s.i.fan2 > 2 ? 1 : 0);
  s.clt += dt * (s.running ? .9 + s.throttle * .012 - Math.max(0, s.clt - 86) * (.018 + Math.min(1, s.speed / 60) * .2 + fans * .12) : -.004 * (s.clt - 20));
  s.clt = Math.min(130, s.clt);
  s.iat = near(s.iat, s.running ? s.clt > 60 ? 32 : 22 : Math.max(22, s.clt - 10), dt * (s.running ? .2 : .08));     // the engine bay heats the air of a stopped engine

  const wasCh = s.charging; s.charging = s.running && s.rpm > 600 && (wasCh || (s.i.l_chg || 0) > .02);
  const before = {on: {...s.on}, out: {...s.out}, ecu: s.ecuOn};
  runEcu(s, dt);
  s.loops = solve(s);
  s.ecuOn = s.v.MR > 6;

  // fuses heat up above their rating and blow
  let hot = null;
  for (const f of FUSES) {
    const x = Math.abs(s.i[f.id]) / f.amp;
    s.heat[f.id] = x > 1.3 ? (s.heat[f.id] || 0) + (x * x - 1) * dt * .6 : Math.max(0, (s.heat[f.id] || 0) - dt);
    if (s.heat[f.id] > 1 && !s.blown[f.id] && (!hot || s.heat[f.id] > s.heat[hot.id])) hot = f;
  }
  if (hot) {                               // the hottest one goes first, and that saves the others in the same wire
    say(`The ${hot.short} fuse blows: ${Math.abs(s.i[hot.id]).toFixed(0)} A through a ${hot.amp} A fuse.`, 'bad');
    s.blown[hot.id] = true; for (const f of FUSES) if (f !== hot) s.heat[f.id] = Math.min(s.heat[f.id], .5);
    s.loops = solve(s);
  }
  // what changed, in words
  const R = {mainrc: 'main relay', pumprc: 'fuel pump relay', cfanrc: 'radiator fan relay', cfan2rc: 'second fan relay', acrc: 'A/C relay', hlrc: 'headlight relay', tnsrc: 'tail light relay', hornrc: 'horn relay', defrc: 'defroster relay'};
  for (const k in R) if (!!s.on[k] !== !!before.on[k]) say(`The ${R[k]} ${s.on[k] ? 'closes' : 'opens'}.`);
  if (!!s.on.solenoid !== !!before.on.solenoid) say(s.on.solenoid ? 'The solenoid pulls in and the starter turns the engine.' : 'The starter lets go.', 'eng');
  if (s.prime) say('Our ECU gives one priming shot of fuel.', 'eng');
  if (s.charging !== wasCh) say(s.charging ? 'The alternator starts charging. The charge lamp goes out.' : 'The alternator stops charging.', 'eng');
  if (s.lidMoving !== s.lidWas) { if (s.lidMoving) say(wantLid ? 'The headlight lids go up.' : 'The headlight lids go down.'); s.lidWas = s.lidMoving; }
}

/* ---------------------------------------------------------------- ECU pins: voltages of the sensor wires, which the circuit above does not hold */
const ntc = c => 2450 * Math.exp(3480 * (1 / (c + 273.15) - 1 / 293.15));   // through Mazda's 2.45 kΩ at 20 °C and 0.32 kΩ at 80 °C
export function pinVolts(s, p) {
  const us = s.ecu === 'ours', on = s.ecuOn, v5 = on ? 5 : 0, V = s.v, run = s.running, cam = s.rpm > 60;
  // our board: 2.7 kΩ to 5 V, loaded by its own 15.6 kΩ input
  const ohmsToV = r => !on ? 0 : us ? 4.26 * r / (r + 2300) : 5 * r / (r + 2450);
  switch (p) {
    case '1C': case '1K': case '1L': case '1P': case '3P': case '1U': case '1A': case '1B': case '1G': case '1E': case '3M':
    case '4J': case '4O': case '4P': case '4Q': case '4T': case '4U': case '4V': case '4W': case '4X': return V['P' + p];
    case '1H': return V.TNS; case '1J': return V.DEF; case '1Q': return V.BRK; case '4B': return V.MR; case '4I': return V.ROOM;
    case '1M': return !(V.MET > 6) ? 0 : s.speed > 1 ? 3 : 7;
    case '1D': case '1I': return on && !us ? V.MR : 0;
    case '3B': return !on ? 0 : .5 + (s.rpm < 60 ? 0 : 3.9 * Math.pow(Math.min(1, s.rpm / 6500 * s.map / 101), .38));
    case '3C': return us || !run ? 0 : s.clt < 45 ? .6 : s.overrun ? .05 : s.throttle > 70 ? .85 : .45 + .35 * Math.sin(s.t * 7);
    case '3D': return !run || s.clt < 60 ? 0 : .6;
    case '3F': return v5 && .5 + s.throttle / 100 * 3.4;
    case '3G': return ohmsToV(ntc(s.clt)); case '3K': return ohmsToV(ntc(s.iat));
    case '3H': return v5 && 4; case '3I': return v5; case '3J': return v5 && (s.out.egrOn ? 1.6 : .8);
    case '3L': return on && !us ? (s.throttle < 1 ? 0 : V.MR) : 0;
    case '3N': return v5 && .04 * s.map;
    case '4F': return cam ? 2 : v5; case '4G': return cam ? 1.5 : v5;
    case '4N': case '4R': return s.spark && s.rpm > 60 ? 5 * s.dwell / 1000 * s.rpm / 60 : 0;
    case '4L': return !(V.MET > 6) ? 0 : tach(s) * (cam ? .5 : 1);
    default: return 0;
  }
}
const tach = s => Math.min(12, .88 * s.v.MET);     // Mazda: about 11 V key on, about 6 V at idle
/** How our board treats a pin: 'same' as stock, 'none' = no connection on our board, 'other' = connected but used differently. */
export const OURS = {
  '1C': ['none', 'Not needed: our ECU sees the engine turn on the cam sensor.'], '1D': ['none', 'No scan tool. You connect a laptop by USB-C instead.'], '1I': ['none', 'Factory test wire, not used.'],
  '1H': ['none', 'No idle step for the lights. The idle control catches the dip.'], '1J': ['none', 'Not used.'], '1P': ['none', 'Not used.'], '1Q': ['none', 'Not used. The brake lights do not depend on the ECU.'],
  '3P': ['none', 'No idle step for the steering. The idle control catches the dip.'], '3B': ['other', 'Read, but the fuel comes from the MAP sensor on the board.'], '3C': ['other', 'The stock sensor is unplugged; the wideband has its own plug.'], '3D': ['other', 'Can be read, not used.'],
  '3H': ['none', 'No EGR.'], '3J': ['none', 'No EGR.'], '3N': ['none', 'No EGR.'], '3L': ['none', 'The throttle sensor on 3F says the same.'], '3M': ['other', 'Heats the stock sensor while the engine runs, if you leave it plugged in.'],
  '4L': ['other', 'Our output only grounds this wire, twice per turn. Whether the car itself feeds the wire, as this needs, has not been measured yet.'], '4E': ['none', 'Misfire check only.'], '4H': ['none', 'Misfire check only.'], '4I': ['none', 'Settings are in flash memory, so no supply is needed with the key off.'],
  '4J': ['none', 'Stays off.'], '4O': ['none', 'Stays off: no EGR.'], '4P': ['none', 'Stays off: no EGR.'], '4T': ['none', 'Stays shut: fuel vapour is not burned.'], '4Z': ['none', 'Rear heater of 1997 cars, not driven.'],
};

/* ---------------------------------------------------------------- scope: the fast signals against crank angle (0 to 720°, 0 = cylinder 1 firing) */
export const FIRE = {1: 0, 3: 180, 4: 360, 2: 540};
const mod = (x, m) => ((x % m) + m) % m;
export const SCOPE = [['4F', 'Cam sensor SGT', 5], ['4G', 'Cam sensor SGC', 5], ['4N', 'Coil 1 and 4', 5], ['4R', 'Coil 2 and 3', 5], ['4U', 'Injector 1', 15], ['4V', 'Injector 2', 15], ['4W', 'Injector 3', 15], ['4X', 'Injector 4', 15], ['4Q', 'Idle valve', 15], ['4L', 'Tachometer', 15]];
export function wave(s, pin, deg, ms) {
  const on = s.ecuOn, turning = s.rpm > 5, B = s.v.MR || 0, dpm = s.rpm * .006;   // degrees per millisecond
  switch (pin) {
    case '4F': return !on ? 0 : !turning ? 5 : mod(deg + 61, 180) < 70 ? 5 : 0;
    case '4G': return !on ? 0 : !turning ? 5 : mod(deg + 77, 720) < 72 || mod(deg - 283, 720) < 143 ? 5 : 0;   // one short, one long: that tells cylinder 1 from 4
    case '4N': case '4R': { if (!on || !s.spark || !turning) return 0; const adv = s.running ? 10 + Math.min(24, s.rpm / 200) : s.ecu === 'ours' ? 6 : 7, d = mod(deg + adv - (pin === '4N' ? 0 : 180), 360); return d > 360 - Math.max(s.dwell * dpm, 1) ? 5 : 0; }
    case '4U': case '4V': case '4W': case '4X': { if (!on || !s.pw || !turning) return B; const c = {'4U': 1, '4V': 2, '4W': 3, '4X': 4}[pin]; const len = s.pw * dpm, d = s.together ? mod(deg, 180) : s.ecu === 'ours' ? mod(deg - FIRE[c] - 320 + len, 720) : mod(deg - FIRE[c] - 300, 720); return d < s.pw * dpm ? .2 : d < s.pw * dpm + Math.max(4, .5 * dpm) ? B * 2.4 : B; }
    case '4Q': return !on ? 0 : mod(ms, 1000 / 300) < s.out.idle * 1000 / 300 ? .2 : B;
    case '4L': return !(s.v.MET > 6) ? 0 : !turning ? tach(s) : mod(deg, 180) < 90 ? 0 : tach(s);
    default: return 0;
  }
}

/** Mazda's normal values from the 1996 table, where the pin list has those of 1997. */
export const MAZDA96 = {'4Q': 'Below 4.8 V key on, about 10 V at warm idle', '3G': 'About 2.5 V at 20 °C, below 1.0 V warm'};
