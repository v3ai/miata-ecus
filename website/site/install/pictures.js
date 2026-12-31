/* Line drawings for the installation pages: inline SVG, 480 wide, text 17 and up so it reads on a phone.
   Schematic, not to scale. The pictures of the board itself are renders (README.md). */
const RED = '#e0261b', GREY = '#e9e9e6', MID = '#9a9a96';
const svg = (h, alt, body) => `<svg viewBox="0 0 480 ${h}" role="img" aria-label="${alt}" class="pic" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke="#111" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">${body}</g></svg>`;
const t = (x, y, s, o = {}) => `<text x="${x}" y="${y}" text-anchor="${o.a || 'middle'}" fill="${o.c || '#111'}" stroke="none" font-size="${o.s || 18}" font-weight="${o.w || 700}">${s}</text>`;
const no = (x, y, r = 13) => `<g stroke="${RED}" stroke-width="5"><path d="M${x - r} ${y - r}L${x + r} ${y + r}M${x + r} ${y - r}L${x - r} ${y + r}"/></g>`;
const yes = (x, y) => `<path d="M${x - 12} ${y}l9 10 17-21" stroke="#1b8a3a" stroke-width="6"/>`;

// the car from above, nose to the left, left-hand drive: the driver sits at the bottom of the picture
const car = (where) => {
  const spot = { footwell: [186, 122, 34, 46], seat: [300, 118, 22, 54], dash: [188, 208, 30, 26] }[where];
  const label = { footwell: 'Passenger footwell, under the carpet', seat: 'Behind the passenger seat, under the carpet', dash: 'Under the dash, by the steering column' }[where];
  const [x, y, w, h] = spot, cx = x + w / 2;
  return svg(330, `The car from above: the ECU is here. ${label}`, `
    <rect x="84" y="66" width="52" height="16" rx="6" fill="#111"/><rect x="84" y="268" width="52" height="16" rx="6" fill="#111"/>
    <rect x="352" y="66" width="52" height="16" rx="6" fill="#111"/><rect x="352" y="268" width="52" height="16" rx="6" fill="#111"/>
    <path d="M62 92Q36 110 34 175Q36 240 62 258Q120 276 240 274Q380 276 424 256Q446 230 446 175Q446 120 424 94Q380 74 240 76Q120 74 62 92Z" fill="#fff"/>
    <path d="M168 92Q148 175 168 258" /><path d="M182 98Q166 175 182 252"/>
    <path d="M182 98H318Q330 98 330 110V240Q330 252 318 252H182" fill="${GREY}"/>
    <rect x="232" y="112" width="58" height="54" rx="12" fill="#fff"/><path d="M278 116v46"/><rect x="232" y="184" width="58" height="54" rx="12" fill="#fff"/><path d="M278 188v46"/>
    <ellipse cx="222" cy="211" rx="6" ry="20" fill="#fff"/>
    <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="4" fill="${RED}" stroke="${RED}"/>
    <path d="M${cx} ${where === 'dash' ? y + h : y}V${where === 'dash' ? 300 : 44}" stroke="${RED}"/>
    ${t(240, where === 'dash' ? 322 : 34, label, { c: RED })}
    ${t(92, 182, 'FRONT', { c: MID, s: 17 })}${t(388, 182, 'REAR', { c: MID, s: 17 })}`);
};

// vacuum: throttle plate, manifold, tee, firewall, ECU
const hose = (tap, wall, tee) => svg(340, 'The MAP hose runs from the intake manifold, after the throttle plate, through the firewall to the ECU', `
    <path d="M12 188H118V158H262Q280 158 280 176V242Q280 260 262 260H118V230H12" fill="${GREY}"/>
    <path d="M150 260v22M184 260v22M218 260v22M252 260v22" stroke-width="10"/>
    <circle cx="92" cy="209" r="30" fill="#fff"/><path d="M78 188l28 42" stroke-width="5"/>
    <path d="M22 209h30m-9-8 9 8-9 8" stroke="${MID}"/>${t(34, 258, 'air', { c: MID, s: 17 })}
    <path d="M40 188v-26" stroke-width="7"/>${no(40, 146)}
    ${t(200, 208, 'intake', { s: 17 })}${t(200, 228, 'manifold', { s: 17 })}
    <path d="M92 242v56" stroke-width="2"/>${t(92, 318, 'throttle', { s: 17 })}
    <path d="M316 60V330M328 60V330"/>${t(322, 48, 'firewall', { s: 17 })}
    <path d="M160 158v-20" stroke-width="7"/>
    ${tee ? `<path d="M160 138v-22M150 104H100" stroke="${MID}" stroke-width="8"/>` : ''}
    <path d="${tee ? 'M172 104H350Q364 104 364 118V160' : 'M160 132V112Q160 88 184 88H350Q364 88 364 102V160'}" stroke="${RED}" stroke-width="8"/>
    ${tee ? `<path d="M140 104H182M160 104V124" stroke-width="13" stroke-linecap="butt"/>${t(94, 92, 'old hose', { s: 17, c: MID, a: 'start' })}${t(186, 92, 'tee', { s: 17, a: 'start' })}` : ''}
    <rect x="310" y="${tee ? 90 : 74}" width="24" height="28" rx="5" fill="#111"/>
    <rect x="348" y="160" width="122" height="84" rx="6" fill="#fff"/>${t(409, 209, 'ECU')}
    ${t(12, 26, tap, { c: RED, a: 'start' })}${tee ? '' : `<path d="M160 36v40" stroke="${RED}" stroke-width="2" stroke-dasharray="2 7"/>`}
    <path d="M338 ${tee ? 104 : 88}" />${t(340, 282, 'through the', { s: 17, a: 'start' })}${wall.map((l, k) => t(340, 303 + 21 * k, l, { s: 17, a: 'start' })).join('')}`);

const exhaust = (rear) => svg(300, 'The new oxygen sensor goes in the front oxygen sensor hole, between the engine and the catalytic converter', `
    <rect x="18" y="52" width="104" height="112" rx="8" fill="${GREY}"/>${t(70, 114, 'engine')}
    <path d="M122 92h34q34 0 34 34v60q0 26 26 26H250" stroke="#111" stroke-width="30"/><path d="M122 92h34q34 0 34 34v60q0 26 26 26H250" stroke="#fff" stroke-width="24"/>
    <path d="M250 212l18-24h112l18 24-18 24H268Z" fill="${GREY}"/>${t(324, 218, 'cat')}
    <path d="M398 212h74" stroke="#111" stroke-width="30"/><path d="M396 212h84" stroke="#fff" stroke-width="24"/>
    <g stroke="${RED}" fill="${RED}"><path d="M206 146l24-10" stroke-width="12"/><path d="M228 137l22-9" stroke-width="20" stroke-linecap="butt"/></g>
    <path d="M252 127q40-18 60-56t70-34" stroke="${RED}" stroke-width="5"/>${t(470, 30, 'to the ECU', { c: RED, a: 'end', s: 17 })}
    ${t(266, 152, 'new sensor', { c: RED, a: 'start' })}
    ${rear ? `<path d="M432 198v-24" stroke-width="12"/>${t(432, 160, 'rear', { s: 17, c: MID })}` : ''}
    <path d="M40 252h44" stroke-width="5"/><rect x="84" y="242" width="26" height="20" rx="3" fill="#fff"/><path d="M58 240l8 24" stroke-width="6" stroke="${MID}"/>${t(122, 259, 'old sensor plug: tie it back', { a: 'start', s: 17 })}`);

// four gauges as TunerStudio shows them
const gauge = (x, y, name, val, frac, c = '#111') => {
  const a = (f) => (Math.PI * (0.8 + 1.4 * f)), r = 50, p = (f, q) => `${(x + q * Math.cos(a(f))).toFixed(1)} ${(y + q * Math.sin(a(f))).toFixed(1)}`;
  return `<path d="M${p(0, r)}A${r} ${r} 0 1 1 ${p(1, r)}"/><path d="M${x} ${y}L${p(frac, 38)}" stroke="${RED}" stroke-width="5"/><circle cx="${x}" cy="${y}" r="5" fill="#111"/>${t(x, y + 54, val, { c, s: 18 })}${t(x, y + 76, name, { s: 17, w: 400 })}`;
};
const gauges = () => svg(330, 'Key on, engine off: MAP about 100 kPa, battery about 12 volts, coolant and air temperature like the weather', `
    ${gauge(130, 70, 'MAP', '100 kPa', .4, RED)}${gauge(350, 70, 'battery', '12 V', .6)}
    ${gauge(130, 232, 'coolant', 'like outside', .35)}${gauge(350, 232, 'air', 'like outside', .35)}`);
const idle = () => svg(170, 'Engine idling: MAP 30 to 45 kPa', `${gauge(130, 70, 'MAP', '30–45 kPa', .15, RED)}${gauge(350, 70, 'RPM', 'steady', .15)}`);

const timing = () => svg(300, 'Timing light on the crank pulley: the mark lines up with 10 degrees', `
    <circle cx="150" cy="176" r="96" fill="${GREY}"/><circle cx="150" cy="176" r="30" fill="#fff"/><path d="M112 88l8 18" stroke="${RED}" stroke-width="8"/>
    <path d="M150 42v24" stroke-width="4"/><path d="M107 50l8 22" stroke="${RED}" stroke-width="5"/>${t(150, 32, '0°', { s: 17 })}${t(96, 40, '10°', { c: RED, s: 20 })}<path d="M196 40q22 8 38 26m-2-13 2 13-13-3" stroke="${MID}"/>
    <path d="M330 196l70-40 26 12 10 60-30 10-8-34-56 20Z" fill="#fff"/><path d="M318 190L136 92M316 204L130 118" stroke="${MID}" stroke-dasharray="4 9"/>
    ${t(380, 270, 'timing light', { s: 17 })}${t(380, 290, 'on cylinder 1', { s: 17 })}`);

const meter = (pump) => svg(230, 'Leave the airflow meter plugged in', `
    <path d="M14 92H130V66H330V92H466M14 168H130V194H330V168H466" fill="none"/><rect x="130" y="66" width="200" height="128" fill="${GREY}"/>
    <path d="M30 130h64m-12-10 12 10-12 10" stroke="${MID}"/>${t(230, 126, 'airflow meter')}${t(230, 150, pump ? 'runs the fuel pump' : 'has the air sensor', { s: 17, w: 400 })}${pump ? t(230, 172, 'and has the air sensor', { s: 17, w: 400 }) : ''}
    <rect x="208" y="38" width="44" height="28" fill="#111"/><path d="M230 38V20H404" stroke-width="7"/>${yes(440, 24)}`);
const airbox = () => svg(230, 'Leave the air temperature sensor in the filter box plugged in', `
    <rect x="60" y="70" width="220" height="130" rx="10" fill="${GREY}"/><path d="M80 92h180M80 112h180M80 132h180" stroke="${MID}"/><path d="M280 110h150M280 170h150"/>
    ${t(170, 174, 'air filter box')}<rect x="150" y="46" width="40" height="34" fill="${RED}" stroke="${RED}"/><path d="M170 46V22H360" stroke-width="7"/>${t(210, 60, 'air sensor', { c: RED, a: 'start', s: 17 })}${yes(400, 26)}`);

// the add-on header J5 as the board shows it, the plugs toward you: pin 1 top right, even pins in the lower row
const charge = (pin) => {
  const px = (n) => 60 + (8 - Math.ceil(n / 2)) * 36, py = (n) => (n % 2 ? 190 : 222);
  let pins = ''; for (let n = 1; n <= 16; n++) pins += `<circle cx="${px(n)}" cy="${py(n)}" r="9" fill="${n === 14 || n === 4 ? RED : '#fff'}" stroke="${n === 14 || n === 4 ? RED : '#111'}" stroke-width="2"/>`;
  return svg(360, `Measure ${pin}: 5 or 12 volts, switch alternator control on. Near 0 volts, add a resistor and a diode from pin 14 to pin 4 of the add-on header first`, `
    <rect x="14" y="14" width="138" height="60" rx="8" fill="#111"/>${t(83, 52, pin + ' = ? V', { c: '#fff', s: 22 })}
    <path d="M162 44h26m-9-8 9 8-9 8"/>${t(200, 38, '5 or 12 V: turn it on', { a: 'start' })}${t(200, 64, 'about 0 V: add this first', { a: 'start', c: RED })}
    <path d="M300 78v26m-8-9 8 9 8-9" stroke="${RED}"/>
    ${t(240, 138, 'add-on header J5', { s: 17, w: 400 })}<rect x="38" y="166" width="296" height="80" rx="4" fill="${GREY}"/>${pins}
    ${t(px(1), 160, '1', { s: 17 })}
    <path d="M${px(14)} 232V300h20M${px(4)} 232V300h-10" stroke="${RED}"/>
    <path d="M${px(14)} 300h28" stroke="${RED}"/><rect x="${px(14) + 28}" y="288" width="56" height="24" fill="#fff" stroke="${RED}"/><path d="M${px(14) + 84} 300h22" stroke="${RED}"/>
    <path d="M${px(14) + 106} 286v28l28-14Z" fill="${RED}" stroke="${RED}"/><path d="M${px(14) + 134} 284v32" stroke="${RED}" stroke-width="6"/><path d="M${px(14) + 134} 300H${px(4)}" stroke="${RED}"/>
    ${t(px(14) - 14, 282, '14', { s: 17, c: RED, a: 'end' })}${t(px(4) + 14, 282, '4', { s: 17, c: RED, a: 'start' })}
    ${t(px(14) + 56, 338, '1 kΩ', { s: 17 })}${t(px(14) + 122, 338, '1N4148', { s: 17, a: 'start' })}`);
};

const washers = () => svg(170, 'Three M4 washers between the case and the board at the top left hole', `
    <path d="M60 140h150V122h60v18h150" fill="none" stroke-width="5"/>${t(60, 160, 'case', { a: 'start', s: 17 })}
    <g fill="${RED}" stroke="#fff" stroke-width="2"><rect x="206" y="108" width="68" height="13"/><rect x="206" y="95" width="68" height="13"/><rect x="206" y="82" width="68" height="13"/></g>
    <rect x="70" y="68" width="340" height="13" fill="#111"/><rect x="216" y="48" width="48" height="20" rx="5" fill="#fff"/><path d="M232 81v42M248 81v42" stroke-width="2"/>
    ${t(400, 58, 'board', { a: 'end', s: 17 })}${t(290, 108, '3 washers, top-left hole', { a: 'start', s: 17, c: RED }).replace('3 washers, top-left hole', '3 M4 washers')}${t(240, 34, 'top-left hole', { s: 17 })}`);

module.exports = { car, hose, exhaust, gauges, idle, timing, meter, airbox, charge, washers };
