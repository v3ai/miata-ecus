/* The page around the 3D car: loading, views, taking it apart, the parts list, the panel of a piece, driving. car_gfx.js draws, electrical.js is the
   car's electrical system. The pieces, their texts and how they move come from car3d/ (car3d/SPEC.md); car3d/pack.py writes them to car/. */
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {DRACOLoader} from 'three/addons/loaders/DRACOLoader.js';
import {Gfx} from './car_gfx.js?v=1';
import * as M from './electrical.js?v=2';

const $ = id => document.getElementById(id), esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const set = (el, t) => { if (el && el.textContent !== t) el.textContent = t; }, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), A = Math.abs, V3 = THREE.Vector3;
const Q = new URLSearchParams(location.search), {PARTS, BY, NETS} = M, phone = matchMedia('(max-width:899px)'), small = phone.matches || matchMedia('(pointer:coarse)').matches && screen.width < 1100;
const app = $('app'), canvas = $('c'), v3 = a => new V3(a[0], a[2], -a[1]);         // the model has z up and y to the rear; the drawing has y up and z to the front
// the hard points of car3d/hard.py that the engine's motion needs
const CRANK_Z = .345, THROW = .0425, ROD = .133, CYL_Y = [-.045, .046, .137, .228], BORE = .083, DECK_Z = .5665, FINAL = 4.1;

/* ---------------------------------------------------------------- the index of the pieces */
let doc; try { doc = await (await fetch('car/parts.json?t=' + Math.floor(Date.now() / 6e4))).json(); } catch { moduleFailed(); throw new Error('no parts.json'); }
const SYS = doc.systems, P = doc.parts, N = P.length, ID = new Map(P.map((p, i) => [p.i, i])), sysOf = k => SYS.findIndex(s => s.k === k), kind = i => SYS[P[i].s].k;
SYS.forEach(s => { s.state = 0; s.list = []; }); P.forEach((p, i) => SYS[p.s].list.push(i));
const byWire = {}; P.forEach((p, i) => (p.w || []).forEach(w => (byWire[w] ??= []).push(i)));
const gl = canvas.getContext('webgl2', {antialias: false, alpha: false, powerPreference: 'high-performance'}); if (!gl) { moduleFailed(false); throw new Error('no WebGL 2'); }
const dbg = gl.getExtension('WEBGL_debug_renderer_info'), soft = !Q.has('full') && /swiftshader|llvmpipe|software|basic render/i.test(dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '');
const g = new Gfx(canvas, gl, N, {small, soft}), cam = g.cam; window.carReady = true; try { sessionStorage.removeItem('car-again'); } catch {} if (Q.has('refine')) g.max = +Q.get('refine');
P.forEach((p, i) => { const a = v3(p.b), b = v3(p.b.slice(3)); g.setBall(i, [a.x, a.y, b.z], [b.x, b.y, a.z]); });
let camMoved = true, dirty = true; const redraw = moved => { dirty = true; if (moved) { g.stale = true; seen = null; } };
const ctl = new OrbitControls(cam, canvas); Object.assign(ctl, {enableDamping: true, dampingFactor: .12, zoomToCursor: true, minDistance: .04, maxDistance: 11, rotateSpeed: .8, zoomSpeed: 1.1}); ctl.addEventListener('change', () => { camMoved = true; });

/* ---------------------------------------------------------------- loading */
let loader; const newLoader = () => { loader = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/draco/gltf/')); }; newLoader();
const breathe = ms => new Promise(r => setTimeout(r, ms)), loaded = new Uint8Array(N); let wanted = 0, came = 0;
const only = Q.get('load')?.split(','), OUTSIDE = ['body', 'glass', 'lights', 'brakes'];
function getSystem(s, tries = 0) {
  if (s.state) return s.ready; s.state = 1; wanted += s.bytes; bar();
  return s.ready = (async () => {
    const r = await fetch(`car/${s.k}.glb.gz?v=${s.h}`, {priority: s.k === 'body' ? 'high' : 'auto'}); if (!r.ok) throw new Error(s.k + ' ' + r.status); const rd = r.body.getReader(), chunks = [];
    for (;;) { const {done, value} = await rd.read(); if (done) break; chunks.push(value); came += value.length; bar(); }
    let b = new Blob(chunks); if (chunks[0][0] === 0x1f) b = await new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).blob();         // some servers unpack it themselves
    const f = await loader.parseAsync(await b.arrayBuffer(), ''), prims = []; f.scene.updateMatrixWorld(true);
    f.scene.traverse(o => { if (!o.isMesh) return; let q = o, i; while (q && i === undefined) { i = ID.get(q.userData.name); q = q.parent; } if (i === undefined) return; const m = o.material, G = o.geometry; if (!G.attributes.normal) G.computeVertexNormals(); prims.push({part: i, belt: P[i].bt, name: m.name === 'glass_clear' && s.k === 'cabin' ? 'glass_cover' : m.name || 'steel', src: m, pos: G.attributes.position, nor: G.attributes.normal, idx: G.index, m: o.matrixWorld}); });
    await g.add(prims, breathe); for (const i of s.list) loaded[i] = 1; s.state = 2; lamps(); show(); bar();
  })().catch(e => { s.state = 0; wanted -= s.bytes; bar(); if (tries > 2) { console.error(e); return; } console.warn(s.k + ': again', e); return breathe(800 * (tries + 1)).then(() => { newLoader(); return getSystem(s, tries + 1); }); });          // a broken connection: try again
}
function bar() { const busy = SYS.some(s => s.state === 1); $('load').hidden = !busy; $('load').firstChild.style.width = Math.min(100, wanted ? came / wanted * 100 : 0) + '%'; }
const need = ks => Promise.all(ks.map(k => SYS[sysOf(k)]).filter(Boolean).map(getSystem));

/* ---------------------------------------------------------------- what is shown */
const SKIN = ['body', 'shell', 'glass', 'trim'], ENGINE = ['block', 'head', 'intake', 'exhaust', 'cooling'], GEARS = ['gearbox', 'driveline'];
const inEngine = i => { const k = kind(i), y = (P[i].b[1] + P[i].b[4]) / 2; return k === 'block' || k === 'head' || k === 'intake' || (k === 'exhaust' || k === 'cooling') && y < .34 && y > -.42; };
const VIEWS = {           // name, systems it needs, eye, what it looks at, angle
  car: ['Whole car', null, [3.45, 1.34, 3.05], [0, .5, -1.14], 32], engine: ['Engine', ENGINE, [1.75, 1.3, 1.35], [0, .5, -.07], 32], gearbox: ['Gearbox', GEARS, [2.7, 1.45, .5], [0, .34, -1.28], 32],
  under: ['Under', null, [3.1, -3.6, 2.4], [0, .3, -1.15], 36], inside: ['Inside', ['body', 'glass', 'cabin', 'trim', 'shell', 'brakes'], [.32, 1.0, -1.74], [.12, .74, -.86], 58],
};
let v = {view: 'car', skin: 'solid', hide: new Set(), only: null}, past = []; const mode = {strokes: false, flow: false};
function change(f, keep) { if (!keep) { past.push({...v, hide: new Set(v.hide), only: v.only && new Set(v.only)}); if (past.length > 60) past.shift(); } f(v); show(); }
function shown(i) {
  const k = kind(i), id = P[i].i; if (!loaded[i] || v.hide.has(i)) return 0; if (v.only) return v.only.has(i) ? 1 : 0;
  if (mode.strokes) return !inEngine(i) ? 0 : k !== 'block' && k !== 'head' ? 0 : SPIN.has(i) || /spark_plug_\d/.test(id) ? 1 : 2;
  if (mode.flow) return k === 'gearbox' ? SPIN.has(i) ? 1 : 2 : 0;
  if (v.view === 'engine') return inEngine(i) ? 1 : 0; if (v.view === 'gearbox') return GEARS.includes(k) ? 1 : 0;
  return SKIN.includes(k) ? v.skin === 'solid' ? 1 : v.skin === 'glass' ? 2 : 0 : 1;
}
function show() {
  for (let i = 0; i < N; i++) g.mode[i] = shown(i); g.ground = !v.only && (v.view === 'car' || v.view === 'under'); gas.visible = mode.strokes; g.res.u.uExp.value = v.view === 'inside' && !v.only ? 1.7 : 1.15; spread(); redraw(true);
  $('undo').disabled = !past.length; $('all').hidden = !v.only && !v.hide.size; press('views', v.view); press('skin', v.skin); treeMarks();
  if (small && !only && !v.only) { const miss = VIEWS[v.view][1] || (v.skin === 'solid' && v.view === 'car' && !cut ? [] : SYS.map(s => s.k)); if (miss.length) need(miss); }
}
function press(id, val) { for (const b of $(id).children) b.setAttribute('aria-pressed', b.dataset.v === String(val)); }
$('views').innerHTML = Object.entries(VIEWS).map(([k, x]) => `<button type="button" data-v="${k}">${x[0]}</button>`).join(''); $('skin').innerHTML = [['solid', 'Body'], ['glass', 'See-through'], ['off', 'Off']].map(([k, t]) => `<button type="button" data-v="${k}">${t}</button>`).join('');
$('views').onclick = e => { const k = e.target.dataset.v; if (k) setView(k); }; $('skin').onclick = e => { const k = e.target.dataset.v; if (!k) return; mode.strokes = mode.flow = false; tints(); change(v => { v.skin = k; v.only = null; if (v.view === 'engine' || v.view === 'gearbox') { v.view = 'car'; home('car'); } }); };
function setView(k, keep) { mode.strokes = mode.flow = false; tints(); change(v => { v.view = k; v.only = null; }, keep); home(k); saveUrl(); }
const showAll = () => change(v => { v.only = null; v.hide.clear(); }); $('undo').onclick = undo; $('all').onclick = showAll;
function undo() { if (!past.length) return; v = past.pop(); show(); saveUrl(); }

/* the camera */
let fly = null; const fit = () => Math.max(1, 1.3 / cam.aspect), calm = matchMedia('(prefers-reduced-motion:reduce)');
function goTo(pos, tar, fov, quick) { if (quick || calm.matches) { cam.position.copy(pos); ctl.target.copy(tar); cam.fov = fov; fly = null; camMoved = true; } else fly = {t: 0, p0: cam.position.clone(), t0: ctl.target.clone(), f0: cam.fov, p1: pos, t1: tar, f1: fov}; }
function home(k = v.view, quick) { const [, , p, t, f] = VIEWS[k], tar = new V3(...t), pos = new V3(...p); if (k !== 'inside') pos.sub(tar).multiplyScalar(fit()).add(tar); goTo(pos, tar, f, quick); }
function focus(list) {
  const lo = new V3(9, 9, 9), hi = new V3(-9, -9, -9); for (const i of list) { const c = new V3().fromArray(g.pos, i * 3), r = g.ball[i * 4 + 3]; lo.min(c.clone().subScalar(r)); hi.max(c.addScalar(r)); }
  const c = lo.clone().add(hi).multiplyScalar(.5), r = Math.max(.012, lo.distanceTo(hi) / 2 / 1.6), d = (fly ? fly.p1.clone().sub(fly.t1) : cam.position.clone().sub(ctl.target)).normalize(); goTo(c.clone().addScaledVector(d, r / Math.sin(16 * Math.PI / 180) * fit() * 1.15), c, 32);
}

/* taking the car apart: outer pieces leave first and go farthest */
let apart = 0; const off = P.map(p => p.o ? v3(p.o) : null), EXP = P.map(() => new V3());
function spread() {
  const max = {}, lo = {}, hi = {}, tight = v.only || mode.strokes || mode.flow || v.view === 'engine' || v.view === 'gearbox', key = i => tight ? 0 : P[i].s; let any = false;
  for (let i = 0; i < N; i++) { if (!g.mode[i]) continue; const p = P[i], k = key(i); max[k] = Math.max(max[k] || 1, p.t || 1); lo[k] ??= [9, 9, 9]; hi[k] ??= [-9, -9, -9]; for (let q = 0; q < 3; q++) { lo[k][q] = Math.min(lo[k][q], p.b[q]); hi[k][q] = Math.max(hi[k][q], p.b[q + 3]); } }
  for (let i = 0; i < N; i++) {
    if (!off[i]) continue; let d = 0; if (apart && g.mode[i]) { const k = key(i), m = max[k], q = (P[i].t || 1) - 1, size = clamp(Math.hypot(...lo[k].map((x, n) => hi[k][n] - x)) * (tight ? .62 : SYS[P[i].s].k === 'electric' ? .1 : .36), .02, 1.25), x = clamp((apart - q / m * .6) / (1 - .6 * (m - 1) / m)); d = size * (1 - q / m * .72) * x * x * (3 - 2 * x); }
    const e = EXP[i], x = off[i].x * d, y = off[i].y * d, z = off[i].z * d; if (e.x !== x || e.y !== y || e.z !== z) { e.set(x, y, z); any = true; }
  }
  if (any) force = true;
}
$('apart').oninput = e => { apart = e.target.value / 100; spread(); redraw(true); };

/* ---------------------------------------------------------------- motion: `anim` and `ride` become matrices */
const C = {}, ONE = 'hood trunk door_l door_r lids top window_l window_r throttle clutch_pedal brake_pedal park_brake wiper antenna key tach speedo temp fuel oil'.split(' '), TWO = 'steer shift_x shift_y susp_fl susp_fr susp_rl susp_rr'.split(' '), CTL = [...ONE, ...TWO]; for (const k of CTL) C[k] = 0;
const want = {hood: 0, trunk: 0, door_l: 0, door_r: 0, top: 0, steer: 0, ...Object.fromEntries(['fl', 'fr', 'rl', 'rr'].map(k => ['susp_' + k, 0]))}, {FIRE} = M, RATIO = {1: 3.1365079365079365, 2: 1.8881987577639752, 3: 1.330532212885154, 4: 1, 5: .8142857142857143, R: 3.758241758241758}, ang = {crank: 0, input: 0, output: 0, wheel: 0, motor: {}};
const end = ([id, p]) => ({i: id === null ? -1 : ID.get(id) ?? -1, p: v3(p)});
const ANIM = P.map(p => p.a ? (Array.isArray(p.a) ? p.a : [p.a]).map(a => ({...a, ax: a.axis && v3(a.axis).normalize(), pt: a.at && v3(a.at), d: (a.dir || a.by) && v3(a.dir || a.by), ...(a.k === 'link' ? {f: end(a.from), to: end(a.to)} : {})})) : null);
const lead = {}; P.forEach((p, i) => { if (p.a && !p.r) for (const a of ANIM[i]) if (a.on && !(a.on in lead)) lead[a.on] = i; });
const RIDE = P.map((p, i) => { const j = p.r ? ID.get(p.r) ?? lead[p.r] ?? -1 : -1; return j === i ? -1 : j; });
const DYN = P.map((_, i) => i).filter(i => ANIM[i] || RIDE[i] >= 0), stamp = new Int32Array(N), MAT = P.map((_, i) => ANIM[i] || RIDE[i] >= 0 ? new THREE.Matrix4() : null), m1 = new THREE.Matrix4(), m2 = new THREE.Matrix4(), rad = Math.PI / 180; let turn = 0, force = true;
// pieces that move with the engine, gearbox or a motor, and what rides on them
const SPIN = new Set(DYN.filter(i => ANIM[i]?.some(a => ['spin', 'piston', 'rod', 'valve'].includes(a.k)))); for (let k = 0; k < 6; k++) for (const i of DYN) if (SPIN.has(RIDE[i])) SPIN.add(i);
const BELT = P.findIndex(p => p.bt); if (BELT >= 0) SPIN.add(BELT);
const mod = (x, m) => ((x % m) + m) % m, table = (T, x) => { if (x <= T[0][0]) return T[0][1]; for (let k = 1; k < T.length; k++) if (x <= T[k][0]) { const [a, b] = T[k - 1], [c, d] = T[k]; return b + (d - b) * (x - a) / (c - a || 1); } return T.at(-1)[1]; };
const about = (o, ax, pt, deg) => { o.makeRotationAxis(ax, deg * rad); if (pt) { const e = o.elements, {x, y, z} = pt; e[12] = x - e[0] * x - e[4] * y - e[8] * z; e[13] = y - e[1] * x - e[5] * y - e[9] * z; e[14] = z - e[2] * x - e[6] * y - e[10] * z; } return o; };
const stretch = (o, d, k, p) => { const {x, y, z} = d, h = p.dot(d); return o.set(1 + k * x * x, k * x * y, k * x * z, -k * x * h, k * x * y, 1 + k * y * y, k * y * z, -k * y * h, k * x * z, k * y * z, 1 + k * z * z, -k * z * h, 0, 0, 0, 1); };     // scaled by 1 + k along d, p stays
// opening and shutting in degrees after the cylinder's firing point: Mazda's 1996 manual, 5 before / 48 after, 56 before / 14 after the dead centres
// a cam's `lift` table is over the cam angle, 0 = fully open: 471.5 (intake) and 249 (exhaust) degrees after the firing point
const VALVE = {in: [355, 588], ex: [124, 374]}, PEAK = {in: 471.5, ex: 249}, LIFT = {}; P.forEach(p => { if (p.lf) LIFT[/_in|intake|inlet/i.test(p.i + ' ' + p.n) ? 'in' : 'ex'] = p.lf; });
function valveLift(cyl, side) { const x = mod(ang.crank - FIRE[cyl], 720), T = LIFT[side], [a, b] = VALVE[side]; if (T) return table(T, (mod(x - PEAK[side] + 360, 720) - 360) / 2) / 1000; return x > a && x < b ? .004 * (1 - Math.cos((x - a) / (b - a) * 2 * Math.PI)) : 0; }
const NEEDLE = {tach: () => s.v.MET > 6 ? s.rpm : 0, speedo: () => s.speed / 1.609, temp: () => s.v.MET > 6 ? clamp((s.clt - 50) / 75) : 0, fuel: () => s.v.MET > 6 ? .7 : 0, oil: () => s.v.MET > 6 && s.rpm > 150 ? .6 : 0};
const qa = new V3(), qb = new V3(), qt = new THREE.Quaternion(), m3 = new THREE.Matrix4();
function own(a, i, o, depth) {
  switch (a.k) {
    case 'spin': { const w = a.of === 'motor' || a.of === 'fan' ? ang.motor[i] || 0 : /^g[r1-5]$/.test(a.of) ? ang.input / RATIO[a.of === 'gr' ? 'R' : a.of[1]] : ang[a.of] || 0; return about(o, a.ax, a.pt, w * (a.ratio ?? 1) % 360); }
    case 'piston': case 'rod': { const t0 = a.cyl === 1 || a.cyl === 4 ? 0 : Math.PI, t = ang.crank * rad + t0, h = q => THROW * Math.cos(q) + Math.sqrt(ROD * ROD - (THROW * Math.sin(q)) ** 2), dz = h(t) - h(t0); if (a.k === 'piston') return o.makeTranslation(0, dz, 0);
      about(o, FRONT, qa.set(0, CRANK_Z + h(t0), 0), -Math.asin(THROW * Math.sin(t) / ROD) / rad); o.elements[13] += dz; return o; }        // the small end goes with the piston, the big end stays on the crank pin
    case 'valve': { const l = valveLift(a.cyl, a.side); if (!a.squash) return o.makeTranslation(a.d.x * l, a.d.y * l, a.d.z * l); const b = P[i].b; let lo = 9, hi = -9; for (let q = 0; q < 8; q++) { const h = v3([b[q & 1 ? 3 : 0], b[q & 2 ? 4 : 1], b[q & 4 ? 5 : 2]]).dot(a.d); lo = Math.min(lo, h); hi = Math.max(hi, h); } return stretch(o, a.d, -l / Math.max(.01, hi - lo), qa.copy(a.d).multiplyScalar(hi)); }
    case 'swing': case 'slide': { let x = C[a.on] ?? 0; if (a.gear && A(C.shift_x - GATE[a.gear[0]][0]) > .5) x = 0; if (a.span) x = clamp((x - a.span[0]) / (a.span[1] - a.span[0])); if (a.ease === 'crank') x = (1 - Math.cos(Math.PI * x)) / 2; if (a.k === 'slide') return o.makeTranslation(a.d.x * x, a.d.y * x, a.d.z * x); const [f, t] = a.deg, T = P[i].nd?.table; return about(o, a.ax, a.pt, T?.length && NEEDLE[a.on] ? table(T, NEEDLE[a.on]()) : f + (t - f) * (TWO.includes(a.on) ? (x + 1) / 2 : x)); }
    case 'link': { const p = a.f.p.clone(), q = a.to.p.clone(), d0 = q.clone().sub(p), L = d0.length() || 1; d0.divideScalar(L); if (a.f.i >= 0 && MAT[a.f.i]) p.applyMatrix4(matrix(a.f.i, depth + 1)); if (a.to.i >= 0 && MAT[a.to.i]) q.applyMatrix4(matrix(a.to.i, depth + 1)); const d1 = q.sub(p), l = d1.length() || 1; d1.divideScalar(l);
      o.makeRotationFromQuaternion(qt.setFromUnitVectors(d0, d1)); const e = o.elements, c = a.f.p; e[12] = p.x - e[0] * c.x - e[4] * c.y - e[8] * c.z; e[13] = p.y - e[1] * c.x - e[5] * c.y - e[9] * c.z; e[14] = p.z - e[2] * c.x - e[6] * c.y - e[10] * c.z; if (a.squash) o.multiply(stretch(m3, d0, l / L - 1, c)); return o; }
  }
  return o.identity();
}
const FRONT = new V3(0, 0, -1);
function matrix(i, depth = 0) {
  const o = MAT[i]; if (stamp[i] === turn || depth > 14) return o; stamp[i] = turn; o.identity(); if (ANIM[i]) for (const a of ANIM[i]) { const q = own(a, i, a.k === 'link' ? new THREE.Matrix4() : m1, depth); o.premultiply(q); } const r = RIDE[i]; if (r >= 0 && MAT[r]) o.premultiply(matrix(r, depth + 1)); return o;
}
function place() {
  if (BELT >= 0 && g.mode[BELT]) g.runBelts(ang.crank / 360 * P[BELT].bt.advance);
  // the pieces that move; all of them when the car is being taken apart
  turn++; const l = force ? P.keys() : DYN; force = false; for (const i of l) { const e = EXP[i]; if (MAT[i]) m2.copy(matrix(i)); else m2.identity(); const t = m2.elements; t[12] += e.x; t[13] += e.y; t[14] += e.z; g.setMatrix(i, m2); }
}

/* ---------------------------------------------------------------- the car runs */
var s = M.newCar(Q.get('ecu') === 'ours' ? 'ours' : 'stock'); let latch = 0, slow = .02, hand = 0, was = '', seen = null, simT = 0;
const MOTOR = DYN.filter(i => ANIM[i]?.some(a => a.k === 'spin' && (a.of === 'motor' || a.of === 'fan'))).map(i => { const w = (P[i].w || []).filter(x => BY[x]); return [i, w.length ? w : ['fan1']]; });
const CLEAR = /^(h_|r_[lr]$|lp_|fog|dome|trunkl|ill|l_hi)/, AMBER = /^(t_|pk_|fm_|l_ret|l_mil|l_abs)/, DIM = /^(tl_|pk_|fm_|rm_)/;
const bright = id => A(s.i[id]) < .002 ? 0 : Math.min(1, Math.pow(A(s.v[BY[id].a] - s.v[BY[id].b]) / 12.8, 3) * (DIM.test(id) ? .42 : 1));
const LAMPS = P.map((p, i) => [i, (p.w || []).filter(w => BY[w]?.type === 'lamp')]).filter(x => x[1].length);
function lamps() {
  let c = false; for (const [i, l] of LAMPS) { let r = 0, a = 0, w = 0, all = 0; for (const id of l) { const b = bright(id); all = Math.max(all, b); if (CLEAR.test(id)) w = Math.max(w, b); else if (AMBER.test(id)) a = Math.max(a, b); else r = Math.max(r, b); } if (l.length === 1) r = a = w = all; else if (!l.some(id => CLEAR.test(id))) w = all; if (l.every(id => AMBER.test(id))) w = -w; if (g.setGlow(i, r, a, w)) c = true; } return c;
}
const GATE = {N: [0, 0], 1: [1, -1], 2: [1, 1], 3: [0, -1], 4: [0, 1], 5: [-1, -1], R: [-1, 1]}, SPEED = {hood: 1.6, trunk: 2, door_l: 2, door_r: 2, top: .8, steer: 4, throttle: 9};
// what a synchro ring does: while a gear goes in, the input side turns a few degrees until the dog teeth meet the gaps of the sleeve
const DOGS = {1: 45, 2: 45, 3: 42, 4: 42, 5: 36, R: 36}; let slip = 0;
function syncTeeth(R, dt) { slip = 0; if (!R) return 0; const p = 360 / DOGS[s.gear], e = mod(ang.output - ang.input / R + p / 2, p) - p / 2; if (A(e) < 1e-4) return 0; return slip = e * R * Math.min(1, dt * 9); }
const KEYS = {lock: 0, acc: .4, on: .7, start: 1}; function turnKey(k) { s.key = k; s.keyIn = k !== 'lock'; }
function run(dt) {
  simT += dt; if (simT >= .025) {
    const d = Math.min(.1, simT); simT = 0; s.door = C.door_l > .03 || C.door_r > .03; s.trunk = C.trunk > .03; s.steer = s.running && A(C.steer - want.steer) > .02; M.step(s, Math.min(d, .05)); if (d > .05) M.step(s, d - .05);
    if (latch && (s.t > latch || s.running && s.runT > .4)) { latch = 0; turnKey('on'); s.clutch = false; } if (lamps()) dirty = true;
  }
  const met = s.v.MET > 6, [gx, gy] = GATE[s.gear], to = {...want, throttle: s.throttle / 100, clutch_pedal: +s.clutch, brake_pedal: +s.brake, park_brake: +s.park, key: KEYS[s.key], shift_x: gx, shift_y: gy, tach: met ? s.rpm / 8000 : 0, speedo: s.speed / 1.609 / 140, temp: met ? clamp((s.clt - 50) / 75) : 0, fuel: met ? .7 : 0, oil: met && s.rpm > 150 ? .6 : 0};
  if (A(C.shift_x - gx) > .02) { to.shift_y = 0; if (A(C.shift_y) > .05) to.shift_x = C.shift_x; }          // through neutral first
  for (const k in to) { const d = to[k] - C[k]; C[k] = A(d) < .003 ? to[k] : C[k] + d * Math.min(1, dt * (SPEED[k] || 7)); }
  { const up = clamp(s.lid * 2 - 1); if (g.setBeams(...['h_ll', 'h_lr', 'h_hl', 'h_hr'].map(x => bright(x) * up))) dirty = true; }
  C.lids = s.lid; C.window_l = s.winLPos; C.window_r = s.winRPos; C.antenna = s.ant; C.wiper = .5 - .5 * Math.cos(s.wipePos * 2 * Math.PI);
  // what turns: slowed down on screen, or turned by hand
  const R = s.gear === 'N' ? 0 : RATIO[s.gear] * (s.gear === 'R' ? -1 : 1), da = hand || (handOn ? 0 : s.rpm * 6 * dt * slow), road = hand || handOn ? 0 : s.speed / 3.6 / .288 / rad * dt * slow * Math.sign(R || 1); hand = 0;
  const di = !s.clutch ? da : R ? road * FINAL * R : 0, dout = R && !s.clutch ? di / R : road * FINAL; ang.crank += da; ang.input += di + syncTeeth(R, dt); ang.output += dout; ang.wheel += dout / FINAL;
  let spin = !!(da || di || dout || A(slip) > .001); for (const [i, w] of MOTOR) if (w.some(x => A(s.i[x]) > .3)) { ang.motor[i] = (ang.motor[i] || 0) + 3600 * dt * Math.max(slow, .04); spin = true; }
  const now = CTL.map(k => C[k].toFixed(3)).join(), moved = now !== was; was = now; if (!moved && !force && !spin) return; const all = force; place(); if (mode.strokes) gases();
  if (moved || all) redraw(true); else { if (!seen && still > 5) seen = g.look(); if (!seen || mode.strokes || [...SPIN].some(i => seen.has(i))) redraw(); }     // only hidden pieces turn: the picture can stay; the shadows wait for the next stop
}

/* the four strokes: the gas in each cylinder, and the spark */
const gas = new THREE.Group(), STROKE = [['Power', '#ff5a1f', '#000'], ['Exhaust', '#9a9a9a', '#000'], ['Intake', '#2f7dff', '#fff'], ['Squeeze', '#9b45e0', '#fff']]; gas.visible = false; g.scene.add(gas);
const cycle = c => mod(ang.crank - FIRE[c], 720), gasM = CYL_Y.map(y => { const m = new THREE.Mesh(new THREE.CylinderGeometry(BORE / 2 - .0004, BORE / 2 - .0004, 1, 40), new THREE.MeshBasicMaterial({transparent: true, depthWrite: false})); m.position.z = -y; m.renderOrder = 2; const f = m.spark = new THREE.Mesh(new THREE.SphereGeometry(.006, 16, 10), new THREE.MeshBasicMaterial({color: new THREE.Color(8, 7, 5)})); f.position.set(0, DECK_Z + .008, -y); gas.add(m, f); return m; });
function gases() { gasM.forEach((m, k) => { const x = cycle(k + 1), t = x * rad, crown = DECK_Z - THROW - ROD + THROW * Math.cos(t) + Math.sqrt(ROD * ROD - (THROW * Math.sin(t)) ** 2), top = DECK_Z + .008; m.scale.y = top - crown; m.position.y = (top + crown) / 2; m.material.color.set(STROKE[Math.floor(x / 180)][1]); m.material.opacity = x < 180 ? .8 - x / 180 * .35 : x > 540 ? .25 + (x - 540) / 180 * .45 : .4; m.spark.visible = x > 700 || x < 20; }); }
/* the way of the power through the gearbox */
function tints() {
  const G = 'g' + (s.gear === 'R' ? 'r' : s.gear); for (let i = 0; i < N; i++) { let t = 0; if (mode.flow && ANIM[i]) for (const a of ANIM[i]) if (a.k === 'spin') t = a.of === 'input' ? (a.ratio ?? 1) === 1 ? 2 : (a.ratio < 0 ? s.gear !== '4' && s.gear !== 'N' : s.gear === 'R') ? 4 : 0 : a.of === G ? 1 : (a.of === 'output' || a.of === 'wheel') && s.gear !== 'N' ? 3 : t; g.setTint(i, t); } dirty = true;
}

/* ---------------------------------------------------------------- picking */
let sel = -1, down = null, dug = new Set(), lastAt = null, hover = null, wireSel = null; const tip = $('tip');
canvas.addEventListener('pointerdown', e => { down = {x: e.clientX, y: e.clientY, t: performance.now()}; fly = null; tip.hidden = true; });
canvas.addEventListener('pointerup', e => {
  const d = down; down = null; if (!d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 6 || performance.now() - d.t > (soft ? 9e9 : 700) || e.button > 0) return; const r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
  if (lastAt && Math.hypot(x - lastAt[0], y - lastAt[1]) < 5 && sel >= 0) dug.add(sel); else dug.clear(); lastAt = [x, y];         // the same spot again: the piece behind it
  let i = g.pick(x, y, dug); if (i < 0 && dug.size) { dug.clear(); i = g.pick(x, y); } select(i);
});
canvas.addEventListener('pointermove', e => { hover = e.pointerType === 'mouse' && !e.buttons ? {x: e.offsetX, y: e.offsetY, t: performance.now()} : null; if (!hover) tip.hidden = true; }); canvas.addEventListener('pointerleave', () => { hover = null; tip.hidden = true; });
function hovering(now) { if (!hover || now - hover.t < 70) return; const i = g.pick(hover.x, hover.y); if (i >= 0) { tip.textContent = P[i].n; tip.style.transform = `translate(${Math.max(4, Math.min(hover.x + 14, g.w - 230))}px,${Math.max(4, hover.y - 34)}px)`; } tip.hidden = i < 0; canvas.style.cursor = i >= 0 ? 'pointer' : ''; hover = null; }

async function select(i, quiet) {
  if (i === sel) return; sel = i; const w = i < 0 ? [] : (P[i].w || []).filter(x => BY[x]); wireSel = w.find(x => M.present(s, BY[x]) && BY[x].type !== 'coil') || w[0] || null; marks(); panel(); treeMarks(true); if (!quiet) saveUrl(true); if (i < 0) return;
  if (!loaded[i]) await getSystem(SYS[P[i].s]); if (sel !== i || g.mode[i]) return;                    // hidden: bring it to light
  if (v.only) change(v => v.only.add(i)); else { mode.strokes = mode.flow = false; tints(); change(v => { v.hide.delete(i); if (!shown(i)) { v.view = 'car'; if (!shown(i)) v.skin = 'solid'; } }); } marks();
}
function marks() { g.sel.fill(0); if (wireSel) { const c = new Set(circuit(wireSel).flat().map(e => e.id)); P.forEach((p, i) => { if (kind(i) === 'electric' && p.w?.some(w => c.has(w))) g.sel[i] = 2; }); } if (sel >= 0) g.sel[sel] |= 1; dirty = true; }
function saveUrl(push) { const u = new URL(location), put = (k, x) => x ? u.searchParams.set(k, x) : u.searchParams.delete(k); put('part', sel >= 0 && P[sel].i); put('view', v.view !== 'car' && v.view); if (u.href !== location.href) try { history[push ? 'pushState' : 'replaceState'](null, '', u); } catch {} }
addEventListener('popstate', () => { const q = new URLSearchParams(location.search), k = q.get('view') || 'car'; if (k in VIEWS && k !== v.view) { change(v => { v.view = k; v.only = null; }, true); home(k); } select(ID.get(q.get('part')) ?? -1, true); });

/* ---------------------------------------------------------------- the panel of a piece */
const TEXT = {}, text = k => TEXT[k] ??= fetch(`car/text_${k}.json?v=${SYS[sysOf(k)].th}`).then(r => r.json()).catch(() => ({}));
const SURE = {measured: 'Shape: from published dimensions', photos: 'Shape: made after photos', estimate: 'Shape: an estimate'}, OPEN = {hood: 'hood', trunk: 'trunk', door_l: 'left door', door_r: 'right door', top: 'top'};
let PINS = {}, chainEls = [], chainKey = ''; fetch('pins.json?v=one-137').then(r => r.json()).then(j => { PINS = j.cars['9697']; }).catch(() => {});
async function panel() {
  const el = $('side'), i = sel; app.classList.toggle('pick', i >= 0); el.hidden = i < 0; chainEls = []; if (i < 0) { el.innerHTML = ''; if (app.dataset.tab === 'piece') tab('drive'); return; }
  const p = P[i], S = SYS[p.s], t = (await text(S.k))[p.i] || {}; if (sel !== i) return; const near = (t.with || []).map(x => ID.get(x)).filter(x => x !== undefined && x !== i), w = (p.w || []).filter(x => BY[x]), on = OPEN[p.r] ? p.r : ANIM[i]?.map(a => a.on).find(x => OPEN[x]);
  const act = (k, l, x = '') => `<button type="button" class="mini" data-do="${k}"${x}>${l}</button>`, h = (n, b) => b ? `<h3>${n}</h3><p>${esc(b)}</p>` : '';
  el.innerHTML = `<section class="head"><h2>${esc(p.n)}</h2><button type="button" class="x" data-do="close" aria-label="Close">×</button><p class="crumb">${esc(S.n)} › ${esc(p.g)}</p><div class="acts">${act('zoom', 'Zoom in') + act('alone', 'Alone') + act('group', 'With its group') + act('hide', 'Hide') + (on ? act('open', '', ` data-on="${on}"`) : '')}</div></section>`
    + (t.what || t.how ? `<section>${t.what ? `<p>${esc(t.what)}</p>` : ''}${h('How it works', t.how)}${h('Wear', t.fails)}</section>` : '')
    + (w.length ? `<section id="wiring"><h3>Wiring</h3>${w.length > 1 ? `<div class="links" id="wtabs">${w.map(x => `<button type="button" class="mini" data-w="${x}">${esc(BY[x].name)}</button>`).join('')}</div>` : ''}<div id="chain"></div></section>` : '')
    + (near.length ? `<section><h3>Works with</h3><div class="links">${near.map(x => `<button type="button" class="mini" data-go="${x}">${esc(P[x].n)}</button>`).join('')}</div></section>` : '')
    + (t.specs?.length ? `<section><h3>Data</h3><dl class="kv">${t.specs.map(([a, b, c]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}<small>${esc(c || '')}</small></dd></div>`).join('')}</dl></section>` : '') + (t.sure ? `<section><p class="muted">${SURE[t.sure] || ''}</p></section>` : '');
  el.scrollTop = 0; if (phone.matches) tab('piece'); openText(); drawChain();
}
function openText() { const b = $('side').querySelector('[data-do=open]'); if (b) set(b, `${want[b.dataset.on] ? 'Close' : 'Open'} the ${OPEN[b.dataset.on]}`); }
$('side').addEventListener('click', e => {
  const b = e.target.closest('button'), i = sel; if (!b || i < 0) return; const d = b.dataset;
  if (d.go) return void select(+d.go); if (d.w) { wireSel = d.w; marks(); drawChain(); return; } if (d.el) { const l = byWire[d.el], j = l?.find(x => kind(x) !== 'electric') ?? l?.[0]; if (j !== undefined) select(j); return; }
  switch (d.do) {
    case 'close': select(-1); break; case 'zoom': focus([i]); break; case 'alone': change(v => { v.only = new Set([i]); }); focus([i]); break;
    case 'group': { const l = SYS[P[i].s].list.filter(j => P[j].g === P[i].g); change(v => { v.only = new Set(l); }); focus(l); break; }
    case 'hide': change(v => { v.hide.add(i); v.only?.delete(i); if (v.only && !v.only.size) v.only = null; }); select(-1); break; case 'open': want[d.on] = want[d.on] ? 0 : 1; openText(); break;
  }
});

/* its circuit: from the battery through everything in the way to ground, live */
const INK = {B: '#262626', W: '#f1f1f1', R: '#d3221a', G: '#1c8a3c', L: '#1c5fd6', Y: '#f0c800', O: '#ee7a10', BR: '#7b4a22', LG: '#86d957', V: '#7a3fb0', P: '#ee9ab8'}, COLOUR = {B: 'black', W: 'white', R: 'red', G: 'green', L: 'blue', Y: 'yellow', O: 'orange', BR: 'brown', LG: 'light green', V: 'violet', P: 'pink'};
const amps = x => (x = A(x), x < .001 ? '0 A' : x < .1 ? (x * 1000).toFixed(0) + ' mA' : x < 10 ? x.toFixed(1) + ' A' : x.toFixed(0) + ' A'), volts = x => (A(x) < .05 ? '0' : x.toFixed(1)) + ' V', flow = id => A(s.i[id] || 0);
/** [the chain, the chain of the relay's coil]. Where wires branch it follows the way that carries current now. */
function circuit(id) {
  const e = BY[id], chain = [e], been = new Set([e.a, e.b, 'G']); let n = e.a; while (n !== 'BAT') { const f = PARTS.filter(x => x.b === n && x.id !== id && x.a !== 'G' && !been.has(x.a) && M.present(s, x) && x.type !== 'diode'); if (!f.length) break; const b = f.reduce((p, q) => flow(q.id) > flow(p.id) + .001 ? q : p); chain.unshift(b); n = b.a; been.add(n); }
  const q = e.b === 'G' ? [] : [[e.b, []]], seenN = new Set([e.b, e.a]); while (q.length) { const [m, path] = q.shift(), next = PARTS.filter(x => x.a === m && x.id !== id && x.type !== 'pinr' && M.present(s, x)).sort((a, b) => flow(b.id) - flow(a.id)), g0 = next.find(x => x.b === 'G' && (flow(x.id) > .001 || !next.some(y => flow(y.id) > .001))); if (g0) { chain.push(...path, g0); break; } for (const x of next) if (!seenN.has(x.b)) { seenN.add(x.b); q.push([x.b, [...path, x]]); } }
  const out = [chain]; if (e.type === 'contact') out.push(circuit(e.coil)[0]); return out;
}
const SYM = {fuse: '<rect x="4" y="7" width="34" height="14"/><path d="M4 14H38"/>', sw: '<circle cx="8" cy="14" r="2.4"/><circle cx="34" cy="14" r="2.4"/><path data-lever d="M8 14L31 5"/>', lamp: '<circle cx="21" cy="14" r="10"/><path d="M14 7L28 21M28 7L14 21"/>', motor: '<circle cx="21" cy="14" r="11"/><path d="M16 19V9L21 16L26 9V19"/>', coil: '<rect x="4" y="6" width="34" height="16"/><path d="M14 22L28 6"/>', diode: '<path d="M4 14H38M15 7V21L28 14ZM28 7V21"/>', res: '<path d="M4 14h5l3-7 6 14 6-14 6 14 3-7h5"/>', drv: '<rect x="4" y="4" width="34" height="20" fill="#000"/>'}; SYM.contact = SYM.sw; SYM.alt = SYM.motor; SYM.pinr = SYM.drv;
const svg = x => `<svg width="42" height="28" class="sym" viewBox="0 0 42 28" aria-hidden="true">${x}</svg>`, colourName = c => { const [a, b] = (c || '').split('/'); return COLOUR[a] ? COLOUR[a] + (COLOUR[b] ? ` with ${COLOUR[b]} stripe` : '') : ''; }, onPin = e => e.pin && (e.type === 'drv' || e.type === 'pinr');
function drawChain() {
  const el = $('chain'); chainEls = []; if (!el || !wireSel) return; for (const b of $('wtabs')?.children || []) b.setAttribute('aria-pressed', b.dataset.w === wireSel);
  const wire = n => { const [a, b] = NETS[n][1].split('/'), x = INK[a] || '#9b9b9b', y = INK[b], c = colourName(NETS[n][1]); return `<div class="wi"><i style="background:${y ? `linear-gradient(90deg,${x} 0 33%,${y} 33% 67%,${x} 67%)` : x}"></i><span>${n === 'G' ? '' : esc(NETS[n][0]) + (c ? '<br>' + c : '')}</span><b></b></div>`; };
  const box = e => `<button type="button" class="el${e.id === wireSel ? ' me' : ''}" data-el="${e.id}">${svg((SYM[e.type] || SYM.res) + (onPin(e) ? `<text x="21" y="19" text-anchor="middle" font-size="13" font-weight="700" fill="#fff" stroke="none">${e.pin}</text>` : ''))}<span>${esc(e.name)}${e.amp ? `, ${e.amp} A` : ''}</span><b></b></button>`;
  const e0 = BY[wireSel], parts = circuit(wireSel), ids = new Set(parts.flat().map(e => e.id)), wires = P.map((p, i) => i).filter(i => kind(i) === 'electric' && i !== sel && P[i].w?.some(w => ids.has(w))).slice(0, 24); chainKey = [...ids].join();
  el.innerHTML = parts.map((c, k) => (k ? '<h3>Its coil</h3>' : '') + `<div class="chain" data-c="${k}">` + (c[0].a === 'BAT' ? `<div class="el">${svg('<path d="M4 14H17M17 4V24M24 9V19M24 14H38"/>')}<span>Battery</span><b data-bat></b></div>` : '') + c.map(e => wire(e.a) + box(e)).join('') + (c.at(-1).b === 'G' ? wire('G') + `<div class="el">${svg('<path d="M21 2V10M9 10H33M14 16H28M18 22H24"/>')}<span>Ground</span><b></b></div>` : '') + '</div>').join('')
    + (e0.info ? `<p style="margin-top:12px">${esc(e0.info)}</p>` : '') + (e0.est ? '<p class="muted" style="margin-top:6px">The current is an estimate.</p>' : '') + `<div class="acts"><a class="mini" href="electrical.html?ecu=${s.ecu}&part=${wireSel}">Whole wiring diagram</a>${e0.type === 'fuse' ? '<button type="button" class="mini" id="pull"></button>' : ''}</div>`
    + (wires.length ? `<h3>Its wires and plugs</h3><div class="links">${wires.map(i => `<button type="button" class="mini" data-go="${i}">${esc(P[i].n)}</button>`).join('')}</div>` : '');
  parts.forEach((c, k) => { const root = el.querySelector(`[data-c="${k}"]`), wi = root.querySelectorAll('.wi'), bx = root.querySelectorAll('[data-el]'); c.forEach((e, q) => chainEls.push([e, wi[q], bx[q], e.a])); if (wi.length > c.length) chainEls.push([c.at(-1), wi[c.length], null, 'G']); });
  if ($('pull')) $('pull').onclick = () => { const f = wireSel; if (s.blown[f]) { delete s.blown[f]; delete s.short[f]; s.heat[f] = 0; } else if (s.pulled[f]) delete s.pulled[f]; else s.pulled[f] = true; M.solve(s); liveChain(); }; liveChain();
}
function liveChain() {
  for (const [e, w, b, n] of chainEls) {
    const i = s.i[e.id] || 0, on = A(i) > .004; w.classList.toggle('on', on); set(w.lastChild, n === 'G' ? '' : volts(s.v[n] || 0)); if (on) { const d = (1.9 / (1 + Math.log10(1 + A(i) * 6))).toFixed(1) + 's'; if (w._d !== d) w.style.setProperty('--d', w._d = d); } if (!b) continue;
    b.classList.toggle('on', on); const pin = onPin(e) && M.pinVolts(s, e.pin); set(b.lastChild, s.blown[e.id] ? 'blown' : s.pulled[e.id] ? 'pulled' : onPin(e) && pin !== undefined ? volts(pin) : amps(i)); const l = b.querySelector('[data-lever]'); if (l) l.setAttribute('d', (e.type === 'contact' ? s.on[e.coil] : e.on(s)) ? 'M8 14H34' : 'M8 14L31 5');
  }
  for (const b of $('side').querySelectorAll('[data-bat]')) set(b, volts(s.v.BAT || 0)); if ($('pull')) set($('pull'), s.blown[wireSel] ? 'New fuse' : s.pulled[wireSel] ? 'Put back' : 'Pull the fuse');
}

/* ---------------------------------------------------------------- the list of parts */
const groups = SYS.map(S => { const m = new Map(); for (const i of S.list) { const l = m.get(P[i].g); if (l) l.push(i); else m.set(P[i].g, [i]); } for (const l of m.values()) l.sort((a, b) => P[a].n.localeCompare(P[b].n, 'en', {numeric: true})); return m; }), open = new Set();
const HAY = P.map((p, i) => `${p.n} ${p.g} ${SYS[p.s].n} ${p.i} ${(p.w || []).map(x => BY[x]?.name || '').join(' ')}`.toLowerCase());
function tree() {
  const q = $('find').value.trim().toLowerCase(), eye = k => `<button type="button" class="eye" data-eye="${k}">Hide</button>`, row = (t, key, n) => `<div class="row"><button type="button" data-key="${key}" aria-expanded="${open.has(key)}">${esc(t)}<small>${n}</small></button>${eye(key)}</div>`, leaf = i => `<li data-i="${i}"><div class="row"><button type="button" data-go="${i}">${esc(P[i].n)}</button>${eye('i' + i)}</div></li>`;
  if (q) { const w = q.split(/\s+/), hit = P.map((p, i) => { const n = p.n.toLowerCase(); return w.every(x => HAY[i].includes(x)) ? [i, n.startsWith(q) ? 0 : n.includes(q) ? 1 : w.every(x => n.includes(x)) ? 2 : 3] : null; }).filter(Boolean).sort((a, b) => a[1] - b[1] || P[a[0]].n.length - P[b[0]].n.length).slice(0, 80); $('tree').innerHTML = hit.map(([i]) => `<li data-i="${i}"><div class="row"><button type="button" data-go="${i}">${esc(P[i].n)}<small>${esc(P[i].g)}</small></button></div></li>`).join('') || '<li class="muted">Nothing found</li>'; }
  else $('tree').innerHTML = SYS.map((S, k) => `<li class="s">${row(S.n, 's' + k, S.list.length)}${open.has('s' + k) ? `<ul>${[...groups[k]].map(([n, l], j) => { const key = `g${k}.${j}`; return `<li>${row(n, key, l.length)}${open.has(key) ? `<ul>${l.map(leaf).join('')}</ul>` : ''}</li>`; }).join('')}</ul>` : ''}</li>`).join(''); treeMarks();
}
const under = k => k[0] === 's' ? SYS[k.slice(1)].list : k[0] === 'i' ? [+k.slice(1)] : [...groups[k.slice(1).split('.')[0]].values()][k.split('.')[1]];
function treeMarks(reveal) {
  if ($('p-parts').hidden) return; if (reveal && sel >= 0 && !$('find').value) { const k = P[sel].s, j = [...groups[k].keys()].indexOf(P[sel].g); open.add('s' + k); open.add(`g${k}.${j}`); tree(); $('tree').querySelector(`[data-i="${sel}"]`)?.scrollIntoView({block: 'nearest'}); return; }
  for (const b of $('tree').querySelectorAll('[data-eye]')) { const gone = under(b.dataset.eye).every(i => v.hide.has(i)); set(b, gone ? 'Show' : 'Hide'); b.parentNode.classList.toggle('gone', gone); } for (const l of $('tree').querySelectorAll('[data-i]')) l.classList.toggle('cur', +l.dataset.i === sel);
}
$('find').oninput = tree; $('find').onkeydown = e => { if (e.key === 'Enter') $('tree').querySelector('[data-go]')?.click(); };
$('tree').onclick = e => { const d = e.target.closest('button')?.dataset; if (!d) return; if (d.go) { const i = +d.go; select(i).then(() => { if (sel === i) focus([i]); }); } else if (d.eye) { const l = under(d.eye), gone = l.every(i => v.hide.has(i)); change(v => { for (const i of l) gone ? v.hide.delete(i) : v.hide.add(i); }); } else { open.has(d.key) ? open.delete(d.key) : open.add(d.key); tree(); } };

/* ---------------------------------------------------------------- the controls */
const btns = (k, l) => l.map(([x, t]) => `<button type="button" data-${k}="${x}">${t}</button>`).join(''), seg = (k, l, cls = '') => `<div class="seg ${cls}" role="group">${l.map(([x, t]) => `<button type="button" data-k="${k}" data-v="${x}">${t}</button>`).join('')}</div>`, tg = (k, l) => `<div class="togs">${btns(k, l).replaceAll('<button', '<button class="tog"')}</div>`, range = (k, t, a, b) => `<div class="lab"><label for="r-${k}">${t}</label><span id="o-${k}"></span></div><input type="range" id="r-${k}" data-r="${k}" min="${a}" max="${b}">`;
const WIN = [['open', 'Down'], ['', 'Stop'], ['close', 'Up']]; let handOn = false, handAt = 0;
$('p-drive').innerHTML = `<div><div class="nums"><div><b id="n-rpm"></b><span>rpm</span></div><div><b id="n-mph"></b><span>mph</span></div><div><b id="n-volt"></b><span>volts</span></div></div><h2>Key</h2>${seg('key', [['lock', 'Lock'], ['acc', 'Acc'], ['on', 'On'], ['start', 'Start']], 'key')}<h2>Pedals and gears</h2>${tg('t', [['clutch', 'Clutch'], ['brake', 'Brake']])}${range('throttle', 'Throttle', 0, 100)}${seg('gear', ['N', '1', '2', '3', '4', '5', 'R'].map(x => [x, x]))}${tg('t', [['park', 'Parking brake']])}${range('steer', 'Steering', -100, 100)}</div>
<div><h2>Motion</h2>${range('slow', 'Speed of moving parts', 0, 100)}${range('hand', 'Turn the crank by hand', -100, 100)}${range('susp', 'Wheels up and down', -100, 100)}${tg('m', [['strokes', 'Four strokes'], ['flow', 'Power flow']])}<div id="strokes" class="strokes" hidden></div><div id="flow" class="strokes" hidden></div></div>
<div><h2>Open</h2>${tg('o', [['door_l', 'Left door'], ['door_r', 'Right door'], ['hood', 'Hood'], ['trunk', 'Trunk'], ['top', 'Top down']]).replace('</div>', btns('t', [['lidsUp', 'Headlight lids']]).replace('<button', '<button class="tog"') + '</div>')}<p class="lab">Left window</p>${seg('winL', WIN)}<p class="lab">Right window</p>${seg('winR', WIN)}</div>
<div><h2>Lights</h2>${seg('lights', [[0, 'Off'], [1, 'Parking'], [2, 'Head']])}${tg('t', [['high', 'High beam'], ['fog', 'Fog lights']])}${seg('turn', [['left', 'Left'], ['', 'Off'], ['right', 'Right']])}${tg('t', [['hazard', 'Hazards'], ['horn', 'Horn']])}</div><div><h2>Wipers</h2>${seg('wiper', [['off', 'Off'], ['int', 'Int'], ['low', 'Low'], ['high', 'High']])}${tg('t', [['washer', 'Washer'], ['radio', 'Radio']])}</div><div><h2>Heater and A/C</h2>${seg('blower', [0, 1, 2, 3, 4].map(x => [x, x || 'Off']))}${tg('t', [['ac', 'A/C']])}${range('clt', 'Coolant', -20, 120)}</div>`;
const CT = $('p-drive'), marked = [['k', b => String(s[b.dataset.k]) === b.dataset.v], ['t', b => !!s[b.dataset.t]], ['o', b => !!want[b.dataset.o]], ['m', b => mode[b.dataset.m]]].flatMap(([k, f]) => [...CT.querySelectorAll(`[data-${k}]`)].map(b => [b, f]));
const html = (el, h) => { if (el._h !== h) el.innerHTML = el._h = h; };
function drawCtl() {
  for (const [b, f] of marked) { const on = f(b); if (b._on !== on) b.setAttribute('aria-pressed', b._on = on); } const put = (k, x, t) => { const r = $('r-' + k); if (r !== document.activeElement && Math.round(r.value) !== Math.round(x)) r.value = x; set($('o-' + k), t); };
  put('throttle', s.throttle, Math.round(s.throttle) + ' %'); put('clt', s.clt, Math.round(s.clt) + ' °C'); put('steer', -want.steer * 100, ''); put('susp', want.susp_fl * 100, ''); put('slow', (Math.log10(slow) + 3) / 3 * 100, slow > .95 ? 'real' : `1 : ${Math.round(1 / slow)}`); set($('o-hand'), Math.round(mod(ang.crank, 720)) + '°'); set($('n-rpm'), String(Math.round(s.rpm / 10) * 10)); set($('n-mph'), String(Math.round(s.speed / 1.609))); set($('n-volt'), (s.v.BAT || 0).toFixed(1));
  $('strokes').hidden = !mode.strokes; $('flow').hidden = !mode.flow; if (mode.strokes) html($('strokes'), [1, 2, 3, 4].map(c => { const [t, k, f] = STROKE[Math.floor(cycle(c) / 180)]; return `<span style="background:${k};color:${f}"><b>${c}</b>${t}</span>`; }).join(''));
  if (mode.flow) html($('flow'), [['Input', '#1a73ff', '#fff'], ['Counter', '#1f9d55', '#fff'], [s.gear === 'N' ? 'No gear' : 'Gear ' + s.gear, '#ff6b00', '#000'], ['Output', '#ffbf00', '#000']].map(([t, k, f]) => `<span style="background:${k};color:${f}">${t}</span>`).join(''));
}
CT.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset; if (d.t) s[d.t] = !s[d.t]; if (d.o) { want[d.o] = want[d.o] ? 0 : 1; openText(); }
  if (d.k === 'key') { if (d.v !== 'start') { latch = 0; turnKey(d.v); } else if (!s.running) { s.clutch = true; turnKey('start'); latch = s.t + 4; } } else if (d.k) { s[d.k] = d.k === 'lights' || d.k === 'blower' ? +d.v : d.v; if (d.k === 'gear') tints(); }
  if (d.m) { const on = !mode[d.m]; setView(d.m === 'strokes' ? 'engine' : 'gearbox'); mode[d.m] = on; if (on && d.m === 'flow' && s.gear === 'N') s.gear = '1'; show(); tints(); gases(); if (on) { const t = d.m === 'strokes' ? new V3(0, .49, -.09) : new V3(0, .35, -.66); goTo(t.clone().add(new V3(1, .3, .35).multiplyScalar((d.m === 'strokes' ? 1 : 1.25) * fit())), t, 32); } } drawCtl();
});
CT.addEventListener('input', e => { const k = e.target.dataset.r, x = +e.target.value; if (k === 'throttle') s.throttle = x; if (k === 'clt') { s.clt = x; s.f1 = s.f2 = false; } if (k === 'steer') want.steer = -x / 100; if (k === 'susp') for (const q of ['fl', 'fr', 'rl', 'rr']) want['susp_' + q] = x / 100; if (k === 'slow') slow = 10 ** (x / 100 * 3 - 3); if (k === 'hand') { handOn = true; hand += (x - handAt) * 7.2; handAt = x; } });
CT.addEventListener('change', e => { if (e.target.dataset.r === 'hand') { e.target.value = 0; handAt = 0; handOn = false; } e.target.blur(); });

/* ---- how it looks: paint, light, a cut */
const PAINTS = [['Classic Red', 'b00e15', 0, 0], ['White', 'e9eae6', 0, 0], ['Brilliant Black', '08080a', 0, 0], ['Montego Blue Mica', '14506e', .55, .1], ['Starlight Blue Mica', '141d3f', .5, .1], ['Marina Green Mica', '0d3b3a', .5, .1], ['Twilight Blue Mica', '1a2a5e', .5, .1]], CUTS = {x: [.86, -.86], y: [1.25, .05], z: [.82, -3.2]}; let paint = 0, cut = '', cutAt = 50;
function drawLook() { const sg = (k, l, x) => `<div class="seg">${l.map(([a, t]) => `<button type="button" data-${k}="${a}" aria-pressed="${a === x}">${t}</button>`).join('')}</div>`; $('p-look').innerHTML = `<div><h2>Paint</h2><div class="paints">${PAINTS.map((p, k) => `<button type="button" data-p="${k}" title="${p[0]}" aria-label="${p[0]}" aria-pressed="${k === paint}" style="background:#${p[1]}"></button>`).join('')}</div><p class="muted" style="margin-top:8px">${PAINTS[paint][0]}</p></div><div><h2>Light</h2>${sg('l', [['', 'Studio'], ['1', 'Night']], g.dark ? '1' : '')}</div><div><h2>Cut</h2>${sg('cut', [['', 'Off'], ['x', 'Lengthwise'], ['z', 'Across'], ['y', 'Level']], cut)}<input type="range" id="cutat" min="0" max="100" value="${cutAt}" aria-label="Where to cut"${cut ? '' : ' hidden'}></div>`; }
function setCut() { if (cut) { const [a, b] = CUTS[cut]; g.setCut(new THREE.Vector4(+(cut === 'x'), +(cut === 'y'), +(cut === 'z'), a + (b - a) * cutAt / 100)); } else g.setCut(null); show(); }
$('p-look').addEventListener('click', e => { const d = e.target.closest('button')?.dataset; if (!d) return; if (d.p) { paint = +d.p; const [, hex, metal, flake] = PAINTS[paint]; g.setPaint({hex, metal, flake}); } if ('l' in d) { g.setDark(!!d.l); $('stage').style.background = d.l ? '#0d0d0d' : ''; } if ('cut' in d) { cut = d.cut; setCut(); } redraw(); drawLook(); });
$('p-look').addEventListener('input', e => { if (e.target.id === 'cutat') { cutAt = +e.target.value; setCut(); } });

/* ---------------------------------------------------------------- tabs, ECU, keys */
function tab(t) { app.dataset.tab = t; for (const b of $('tabs').children) b.setAttribute('aria-selected', b.dataset.tab === t); for (const k of ['drive', 'parts', 'look']) $('p-' + k).hidden = k !== t; if (t === 'parts') { tree(); treeMarks(true); } }
$('tabs').onclick = e => { const t = e.target.dataset.tab; if (t) tab(t); };
$('ecu').onclick = e => { const x = e.target.dataset.v; if (!x || x === s.ecu) return; s.ecu = x; s.ecuT = 0; s.f1 = s.f2 = false; M.solve(s); press('ecu', x); try { const u = new URL(location); u.searchParams.set('ecu', x); history.replaceState(null, '', u); } catch {} marks(); drawChain(); }; press('ecu', s.ecu);
addEventListener('keydown', e => {
  const t = e.target, typing = t.id === 'find', k = e.key.toLowerCase();
  if (k === 'escape') { if (typing && t.value) { t.value = ''; tree(); } else if (sel >= 0) select(-1); else if (v.only || v.hide.size) showAll(); else if (v.view !== 'car' || v.skin !== 'solid') { v.skin = 'solid'; setView('car'); } return; }
  if (typing || e.altKey) return; if ((e.ctrlKey || e.metaKey) && k === 'z') { e.preventDefault(); undo(); return; } if (e.ctrlKey || e.metaKey) return; const act = x => $('side').querySelector(`[data-do=${x}]`)?.click();
  if (k === '/') { e.preventDefault(); tab('parts'); $('find').focus(); } else if (k === 'f') sel >= 0 ? focus([sel]) : home(); else if (k === 'u') undo(); else if (k === 'h') act('hide'); else if (k === 'i') act('alone'); else if (k >= '1' && k <= '5' && k.length === 1) setView(Object.keys(VIEWS)[k - 1]);
  else if (t === canvas && /^arrow|^[-+=]$/.test(k)) { e.preventDefault(); const o = new THREE.Spherical().setFromVector3(cam.position.clone().sub(ctl.target)); o.theta += {arrowleft: -.12, arrowright: .12}[k] || 0; o.phi += {arrowup: -.1, arrowdown: .1}[k] || 0; o.radius *= {'-': 1.15, '+': .87, '=': .87}[k] || 1; cam.position.setFromSpherical(o.makeSafe()).add(ctl.target); camMoved = true; }
});
if (Q.has('framed') && parent !== window) $('back').addEventListener('click', e => { e.preventDefault(); parent.postMessage('electrical:close', location.origin); });

/* ---------------------------------------------------------------- the loop: draws only when something changed, then refines the picture and rests */
function resize() { const r = $('stage').getBoundingClientRect(), w = Math.max(40, Math.round(r.width)), h = Math.max(40, Math.round(r.height)); if (w === g.w && h === g.h) return; g.size(w, h, soft ? 1 : Math.min(devicePixelRatio || 1, small ? 1.75 : 2)); camMoved = true; }
let last = performance.now(), uiT = 0, still = 0, more = true, chainT = 0;
function loop(now) {
  requestAnimationFrame(loop); const ms = now - last, dt = Math.min(.1, ms / 1000); last = now;
  if (fly) { const f = fly; f.t = Math.min(1, f.t + dt / .7); const k = f.t * f.t * (3 - 2 * f.t), a = f.p0.clone().sub(f.t0), b = f.p1.clone().sub(f.t1), la = a.length(), lb = b.length(); ctl.target.lerpVectors(f.t0, f.t1, k); cam.position.copy(a.divideScalar(la).lerp(b.divideScalar(lb), k).normalize().multiplyScalar(la + (lb - la) * k)).add(ctl.target); cam.fov = f.f0 + (f.f1 - f.f0) * k; if (f.t === 1) fly = null; camMoved = true; }
  run(dt); ctl.update(); if (camMoved) seen = null;
  if (camMoved || dirty) { camMoved = dirty = false; more = g.frame(true, ctl.target); if (!still) g.tune(ms); still = 0; } else { still++; if (more && still > (soft ? 1 : 5)) more = g.frame(false, ctl.target); hovering(now); }
  if (now - uiT > 100) { uiT = now; drawCtl(); if (wireSel && chainEls.length) { if (now - chainT > 700) { chainT = now; if (circuit(wireSel).flat().map(e => e.id).join() !== chainKey) { drawChain(); marks(); } } liveChain(); } }
}

/* ---------------------------------------------------------------- go */
M.step(s, .05); drawLook(); { const k = Q.get('view'); if (k in VIEWS) v.view = k; } resize(); new ResizeObserver(resize).observe($('stage')); show(); home(v.view, true); drawCtl(); requestAnimationFrame(loop);
g.textures('car/tex/detail.webp?v=1').then(() => redraw(), () => {});
if (ID.has(Q.get('part'))) { const i = ID.get(Q.get('part')); select(i, true).then(() => focus([i])); }
window.car = {g, P, ID, SYS, ang, C, want, select, setView, circuit, loaded, cam, ctl, get s() { return s; }, get sel() { return sel; }, get v() { return v; }, stats: () => g.stats(), idle: () => !more && !dirty && !camMoved && !fly, moved: i => [...g.mat.slice(i * 16, i * 16 + 16)]};
await Promise.all(SYS.filter(S => only ? only.includes(S.k) : OUTSIDE.includes(S.k)).map(getSystem)); if (!only && !small) for (const S of SYS) await getSystem(S); window.car.ready = true;
