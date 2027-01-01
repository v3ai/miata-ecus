/* The installation pages at /install/: one per board, for the combined boards (boards/drafts/one-board), plus an index.
   The facts come from INSTALL.md, firmware/README.md and the combined boards' README: change them there too.
   Nothing here has been done with one of these boards: none has been built. The guide for the November 2026 prototypes is
   ordered-boards/2026-11/INSTALL.md. */
const P = require('./pictures.js');
const B = require('./boards.json');     // where the parts are in the pictures of the boards (scripts/render_site.py)
const HOLE = 'Through the firewall: drill the rubber plug behind the windshield-washer bottle, just big enough for the hose and the sensor lead.';
const GUIDE = 'https://github.com/v3ai/miata-ecus/blob/main/INSTALL.md';
const FIRMWARE = 'https://github.com/v3ai/miata-ecus/blob/main/firmware/README.md';
const VIDEO = 'https://www.youtube.com/shorts/U_OP8xnMZmY';
const GROMMET = 'Through the firewall: the big rubber grommet in the driver\'s-side corner. Slit it carefully, it is full of wires.';
const PLUG = ['plug behind', 'washer bottle'], CORNER = ['driver’s-side', 'grommet'];
const METER = ['Leave the airflow meter plugged in', P.meter(false), ['The ECU ignores its airflow signal but reads the air sensor inside it.']];
const AIRBOX = ['Leave the air sensor plugged in', P.airbox(), ['It sits in the stock air filter box.', 'If the car has an immobiliser, its light may flash. The ECU does not talk to it.']];
const CHARGE = (pin) => ['Switch on charging', P.charge(pin), ['<strong>The car may not charge until you do this.</strong> It is switched off at first, because the wire has not been checked on a car.',
  `ECU still unplugged: reconnect the battery, key on, and measure cavity ${pin} of the car's plug to ground. Key off, then disconnect the battery again.`,
  '5 or 12 V: turn on <em>Alternator control</em> in TunerStudio. Near 0 V: the board needs two more parts first, D206 and R243. Write to us.',
  'First run: watch the battery voltage. Above 15 V, switch it off and write to us.']];

// board: its key in boards.json. steps: what is special about the year, as [title, picture, lines]
const YEARS = [
  { id: '1989-93', years: '1989–93', car: 'NA, 1.6', board: '8993', holes: 6, washers: true, where: 'footwell', button: '1989-93', tps: false,
    nuts: 'Behind a metal cover at the front of the footwell. Four nuts and a bolt hold the ECU and the cover.',
    hose: ['small nipple behind the throttle', PLUG, false], wall: HOLE, port: 'Use the small nipple just behind the throttle body. With cruise control it already has a hose: cut that hose and fit the tee.',
    more: 'If the reading jumps around, tee into the fuel pressure regulator\'s hose at the back of the manifold instead.',
    steps: [['Leave the airflow meter plugged in', P.meter(true), ['<strong>Unplugged, the engine will not start:</strong> a contact inside it runs the fuel pump.', 'The ECU ignores its airflow signal but reads the air sensor inside it.']]],
    notes: ['<strong>Manual cars have no throttle position sensor</strong>, only a switch. The engine runs, but without closed-loop idle. The board is wired for a sensor if you add one: there is nothing to set on it.',
      '<strong>1993 California cars</strong> have one wire per injector (Mazda\'s wiring diagram). This board has all four injector wires connected.',
      '<strong>Not for an automatic as it is:</strong> on most of them cavity 2Z is a wire of the gearbox computer, and this board drives injector 4 on it. R239 has to come off first.'],
    wrong: [['Cranks, RPM shows, no start', 'The fuel pump: is the airflow meter plugged in?']] },
  { id: '1994-95', years: '1994–95', car: 'NA, 1.8', board: '9495', holes: 6, washers: true, where: 'seat', button: '1994-95', tps: true,
    nuts: 'On the rear bulkhead. Three 10 mm nuts hold it.',
    hose: ['small nipple behind the throttle', PLUG, false], wall: HOLE, port: 'Use the small nipple just behind the throttle body. With cruise control it already has a hose: cut that hose and fit the tee.',
    sill: true, steps: [METER], notes: [], wrong: [] },
  { id: '1996-97', years: '1996–97', car: 'NA, 1.8 OBD-II', board: '9697', holes: 5, where: 'seat', button: '1996-97', tps: true, rear: true,
    nuts: 'On the rear bulkhead. Three 10 mm nuts hold it.',
    hose: ['small hose on the manifold', PLUG, true], wall: HOLE, port: 'Cut a small hose on the manifold and fit the tee. Run your hose along the firewall, then between the manifold and the valve cover.',
    sill: true, steps: [METER], notes: [],
    wrong: [['Tachometer dead', 'The car may need a pull-up resistor. Its place on the board, R237, is empty. Write to us first']] },
  { id: '1999-2000', years: '1999–2000', car: 'NB, 1.8', board: '9900', holes: 5, widen: true, where: 'dash', button: '1999-2000', tps: true, rear: true,
    nuts: 'Next to the steering column. Two 10 mm nuts hold it; the upper one is out of sight.',
    hose: ['nipple on top of the manifold', CORNER, false], wall: GROMMET, port: 'Use the nipple on top of the intake manifold.', steps: [AIRBOX, CHARGE('1O')], notes: [], wrong: [['Tachometer dead', 'The car may need a pull-up resistor. Its place on the board, R237, is empty. Write to us first'], ['Battery voltage falls while driving', 'Alternator control is still off']] },
  { id: '2001-05', years: '2001–05', car: 'NB, 1.8 VVT', board: '0105', holes: 5, where: 'dash', button: '2001-02</strong> or <strong>2003-05', tps: true, rear: true,
    nuts: 'Next to the steering column. Two 10 mm nuts hold it; the upper one is out of sight.',
    hose: ['nipple on top of the manifold', CORNER, false], wall: GROMMET, port: 'Use the nipple on top of the intake manifold.', steps: [AIRBOX, CHARGE('3M')],
    notes: ['<strong>Use the button for your exact year.</strong> 2001–02 and 2003–05 are wired differently. A 2001–02 car on the 2003–05 setting gets no fuel or spark; a 2003–05 car on the 2001–02 setting never gets its main relay.',
      '<strong>2003–05 without an immobiliser: check the fuel pump wire first.</strong> Mazda\'s diagrams run the pump relay from cavity 2O on those cars, and this board only drives 2M. ECU unplugged: if cavity 2O of the car\'s plug has a wire and 2M has none, write to us before you fit it.',
      '<strong>Mazdaspeed (2004–05) is not supported.</strong> Do not plug this board into one.'],
    wrong: [['No fuel and no spark', 'The wrong year button: 2001-02 against 2003-05'], ['Cranks, RPM shows, no start', 'The fuel pump: on 2003–05 cars without an immobiliser its relay may be on cavity 2O'], ['Tachometer dead', 'The car may need a pull-up resistor. Its place on the board, R237, is empty. Write to us first'], ['Battery voltage falls while driving', 'Alternator control is still off']] },
];

const head = (title, lede) => `<div class="page-width shop-cart"><header class="collection-head"><h1 class="h1">${title}</h1><p class="muted" style="margin:0;max-width:60ch">${lede}</p></header>`;
const RED = '#e0261b';
const photo = (f, alt, b) => `<img class="pic" src="assets/install-${f}.jpg" width="${b.w}" height="${b.h}" loading="lazy" alt="${alt}">`;
const label = (x, y, s, size, a = 'middle') => `<text x="${x}" y="${y}" text-anchor="${a}" font-size="${size}" font-weight="700" fill="${RED}">${s}</text>`;

// the board from above with numbered dots, and what the numbers mean
const PARTS = [['J201', 'Harness plug', 'the car\'s own ECU plugs'], ['U202', 'MAP sensor', 'takes the vacuum hose'], ['J202', 'Oxygen sensor plug', ''], ['J205', 'Add-on plug', 'for extras, can stay empty'],
  ['J204', 'USB-C', 'for the laptop'], ['D3', 'Lights', 'green: running. Red: fault'], ['hole', 'Case screw holes', '']];
const board = (y) => {
  const b = B[y.board];
  const dots = PARTS.map(([ref], i) => (ref === 'hole' ? b.holes : [b.at[ref]]).map(([x, v]) => `<circle cx="${x}" cy="${v}" r="27" fill="${RED}" stroke="#fff" stroke-width="4"/><text x="${x}" y="${v + 12}" text-anchor="middle" font-size="34" font-weight="700" fill="#fff">${i + 1}</text>`).join('')).join('');
  return `<svg class="pic" viewBox="0 0 ${b.w} ${b.h}" role="img" aria-label="The ${y.years} board from above with its parts numbered" xmlns="http://www.w3.org/2000/svg"><image href="assets/install-${y.id}.jpg" width="${b.w}" height="${b.h}"/>${dots}</svg>`;
};
// the board's bottom edge and the case wall it faces: where the openings go, in mm from the board's left edge
const openings = () => {
  const b = B.edge, X = (mm) => b.x0 + mm * b.mm, wall = b.bottom + 26, H = wall + 230;
  const cut = (mm, w) => `<rect x="${X(mm) - w / 2}" y="${wall - 2}" width="${w}" height="34" fill="#fff"/><path d="M${X(mm)} ${wall + 120}V${wall + 44}m-12 14 12-14 12 14" fill="none" stroke="${RED}" stroke-width="5"/>`;
  return `<svg class="pic" viewBox="0 0 ${b.w} ${H}" role="img" aria-label="Openings in the case edge, from the board's left edge: oxygen sensor plug at 39 mm, add-on plug at 62 mm, USB-C at 80 mm, hose at 103 mm" xmlns="http://www.w3.org/2000/svg"><image href="assets/install-edge.jpg" width="${b.w}" height="${b.h}"/>
    <rect x="${X(-3)}" y="${wall}" width="${160 * b.mm}" height="30" fill="#777"/>${cut(39, 12.7 * b.mm)}${cut(61.7, 20.5 * b.mm)}${cut(80, 12.4 * b.mm)}${cut(102.7, 9 * b.mm)}
    <path d="M${X(0)} ${b.bottom - 150}V${wall + 60}" stroke="${RED}" stroke-width="3" stroke-dasharray="8 8"/><text x="${X(0)}" y="${wall + 96}" text-anchor="middle" font-size="34">0</text>
    ${[[39, '39 mm', 'sensor'], [61.7, '62 mm', 'add-on'], [80, '80 mm', 'USB-C'], [102.7, '103 mm', 'hose']].map(([mm, d, n]) => label(X(mm), wall + 164, d, 34) + `<text x="${X(mm)}" y="${wall + 204}" text-anchor="middle" font-size="32">${n}</text>`).join('')}</svg>`;
};

const index = (mail) => `${head('Installation', 'Pick your car. These are drafts for our new boards, which have not been built or tested yet and are not for sale.')}<div class="install-years">
${YEARS.map((y) => `<a href="install/${y.id}.html"><img src="assets/install-${y.id}.jpg" width="${B[y.board].w}" height="${B[y.board].h}" loading="lazy" alt=""><strong>${y.years}</strong><span>${y.car}</span></a>`).join('\n')}</div>
<p>Manual cars, and automatics swapped to manual. Automatics are untested. Stuck? Write to <a href="mailto:${mail}">${mail}</a>.</p></div>`;

const page = (y, mail) => {
  let n = 0;
  const step = (title, pic, lines, more) => `<section class="install-step"><div class="install-step__pic">${pic}</div><div class="install-step__text"><h2><span>${++n}</span>${title}</h2><ul>${lines.filter(Boolean).map((l) => `<li>${l}</li>`).join('')}</ul>${more || ''}</div></section>`;
  return `${head(`Install the ${y.years} board`, `For the ${y.years} Miata (${y.car}), manual or swapped to manual. Look through all the steps before you start.`)}
<p class="install-note"><strong>This is a draft.</strong> The board has not been built or tested yet and is not for sale, so nobody has done these steps with it. They will change. For off-road and competition use only.</p>
${y.notes.length ? `<div class="install-note"><strong>For your year:</strong><ul>${y.notes.map((l) => `<li>${l}</li>`).join('')}</ul></div>` : ''}
<p class="install-need"><strong>You need:</strong> your stock ECU's case · Bosch LSU 4.9 oxygen sensor · AEM sensor harness 30-3427 · 3 m of silicone vacuum hose, 3–4 mm inside · 4 mm tee · small zip ties · USB-C cable · laptop with <a href="https://www.tunerstudio.com/">TunerStudio</a> · multimeter · timing light · 10 mm socket · drill and file.</p>
${step('Know your board', board(y), [], `<ol class="install-parts">${PARTS.map(([, a, b]) => `<li><strong>${a}</strong>${b ? `: ${b}` : ''}</li>`).join('')}</ol>`)}
${step('Check it on the desk', photo('usb', 'A USB-C cable plugged into the board', B.usb), ['Plug in USB-C. A green light comes on.', 'Connect TunerStudio. It asks for this board\'s definition file (<code>.ini</code>). Missing it? Write to us.', `Open <em>Popular Vehicles</em> and press <strong>${y.button}</strong>. That loads your year and puts every setting back to the start.`])}
${step('Take the old ECU out', P.car(y.where), ['<strong>Disconnect the battery\'s negative terminal first.</strong>', y.nuts, 'Unplug it. Pull the plugs, not the wires.', 'Keep the old board: it is your way back to stock.'])}
${step('Cut openings in the case', openings(), ['<strong>Try the board in the case first.</strong> Nobody has done that yet.', y.widen && '<strong>Widen the opening for the car\'s plugs too:</strong> this board\'s plug is 130 mm wide, the stock one 109 mm. Mark the cuts from the board. Leave the posts of the corner screws standing.', 'Mark the openings from the board itself. The numbers are a cross-check, from its left edge.', 'Take the board out, then cut. File the edges and clean out every metal chip.', 'You can leave out the add-on opening if you use no extras.'])}
${step('Push on the MAP hose and zip-tie it', photo('map', 'The vacuum hose pushed onto the MAP sensor, held with a zip tie', B.map), ['Hold the sensor. Push the hose all the way on.', '<strong>Zip-tie the hose to the sensor.</strong> Snug, not hard: the barb is plastic.', 'If the hose slips off, the ECU reads full load and floods the engine with fuel.'])}
${step('Screw the board in and plug in', photo('plugs', 'The oxygen sensor lead, USB cable and hose leaving the board; the add-on plug is empty', B.plugs) + (y.washers ? P.washers() : ''), [`${y.holes === 6 ? 'Six' : 'Five'} M4 screws: the stock ones.${y.washers ? '' : ' The side screw also went through the foot of the stock heat sink: fill that gap with washers, or leave that screw out. Tightened over a gap, it bends the board.'}${y.washers ? ' At the top-left hole the case stops short of the board: fill that gap with three M4 washers, between the case and the side of the board the parts are on. Look at the gap before you tighten.' : ''}`, 'Left to right: oxygen sensor lead, add-on plug, USB-C cable, hose. Put a grommet where each one leaves the case.', 'Lead the USB-C cable somewhere you can reach.'])}
${step('Run the hose to the engine', P.hose(...y.hose), [y.port, `<strong>After the throttle, never before it.</strong> Not the brake booster or the crankcase breather.`, y.wall, y.sill && 'The ECU is behind the seat: run the hose along the passenger sill, under the trim.', '<strong>Zip-tie this end too</strong>, and every end of the tee. Keep the hose off the exhaust.'], y.more && `<details><summary>If the reading jumps around</summary><p>${y.more}</p></details>`)}
${step('Fit the oxygen sensor', P.exhaust(y.rear), ['Exhaust cold: take out the front sensor, nearest the engine. Screw the new one into the same hole.', '<strong>Before you plug its harness into the board, compare the wire colours</strong> with the table below. If yours differ, stop.', 'Run the harness to the ECU with the hose, clear of the exhaust.', 'Never run the engine with the new sensor fitted and the ECU unplugged: that ruins the sensor.'],
    `<details open><summary>Wire colours at the board's plug</summary><p>The plug of AEM's harness 30-3427, seen from the end the wires enter, its latch up. Nobody has plugged one into this board yet. A wrong order can destroy the sensor and the board.</p>
<table><tr><th></th><th>left</th><th></th><th></th><th>right</th></tr><tr><th>Top row</th><td>green</td><td>orange</td><td>red</td><td>empty</td></tr><tr><th>Bottom row</th><td>white</td><td>empty</td><td>black</td><td>brown</td></tr></table></details>`)}
${y.steps.map(([a, b, c]) => step(a, b, c)).join('\n')}
${step('Key on, engine off', P.gauges(), ['Plug in the harness, then reconnect the battery. Key on: green lights, no red.', 'Check the gauges in TunerStudio. <strong>MAP reads about 100 kPa</strong>, less at altitude.', 'Battery: within half a volt of a meter.', y.tps ? 'Calibrate the throttle, closed and wide open.' : 'Manual car without a throttle sensor: skip the throttle calibration.'])}
${step('Start it', P.idle(), ['First unplug the four injectors and crank for a few seconds. RPM reads about 200. Plug them back in.', 'Start it. At warm idle, MAP drops to about 30–45 kPa.', 'MAP stays near 100? The hose is off, pinched or on the wrong side of the throttle.'])}
${step('Set the timing before you drive', P.timing(), ['Fix the timing at 10° in TunerStudio.', 'Aim the light at the crank pulley. Change <em>Trigger Angle Advance</em> until the mark sits at 10°.', 'Set the timing back to dynamic.', 'Let it warm up and watch lambda. Far from 1.0 at idle? Stop and find out why.', 'Light throttle only until the car is tuned. No boost before that.'])}
<div class="rte"><h2>If something is wrong</h2>
<table><tr><th>You see</th><th>Look at</th></tr>
${[['No lights with the key on', 'The harness plugs. On the desk, USB alone should light the green light'], ['Red light', 'Connect TunerStudio and read the message'], ...y.wrong,
    ['RPM stays at zero while cranking', 'The harness plugs, then write to us'], ['Air temperature about −40 °C', 'The air sensor, or the airflow meter it sits in, is unplugged'], ['No lambda reading', 'The sensor still warming up, or its lead']].map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join('\n')}</table>
<p>Still stuck? Write to <a href="mailto:${mail}">${mail}</a> with your car's year.</p>
<p>More detail: <a href="${GUIDE}">the full guide</a> and <a href="${FIRMWARE}#first-start">the firmware guide</a>. <a href="install/">Other years</a> · <a href="products/plug-in-ecu-${y.id}.html">The ${y.years} board</a></p></div></div>`;
};

// the same guide under the product on its own page: headings one level down, no link to the page it is on
const section = (y, mail) => `<section id="install" class="install-section">${page(y, mail)
  .replace(/<(\/?)h2/g, '<$1h3').replace(/<h1 class="h1">([\s\S]*?)<\/h1>/, '<h2 class="h2">$1</h2>')
  .replace(/ · <a href="products\/[^>]*>[^<]*<\/a>/, ` · <a href="install/${y.id}.html">This guide on its own page</a>`)}</section>`;

module.exports = { YEARS, index, page, section };
