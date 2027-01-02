/* The page around the 3D car: loading, views, taking it apart, the parts list, the panel of a piece, driving. car_gfx.js draws, electrical.js is the
   car's electrical system. The pieces, their texts and how they move come from car3d/ (car3d/SPEC.md); car3d/pack.py writes them to car/. */
import * as THREE from 'three';
import {year, mesh, about as facts, light, seen as line, small, only, OUTSIDE} from './car_load.js?v=2';
import {Gfx} from './car_gfx.js?v=4';
import {Nav} from './car_nav.js?v=1';
import {Apart} from './car_apart.js?v=1';
import {makeHooks} from './car_hooks.js?v=1';
import * as M from './electrical.js?v=3';
import * as Auto from './car_auto.js?v=1';

const $ = id => document.getElementById(id), esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const set = (el, t) => { if (el && el.textContent !== t) el.textContent = t; }, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), A = Math.abs, V3 = THREE.Vector3;
const Q = new URLSearchParams(location.search), {PARTS, BY, NETS} = M, phone = matchMedia('(max-width:899px)'), calm = matchMedia('(prefers-reduced-motion:reduce)');
const app = $('app'), canvas = $('c'), v3 = a => new V3(a[0], a[2], -a[1]);         // the model has z up and y to the rear; the drawing has y up and z to the front

/* ---------------------------------------------------------------- the index of the pieces */
if (!window.able) throw new Error('this browser is too old');          // car.html has said so
let yr; try { yr = await year; } catch (e) { moduleFailed(); throw e; }          // the model year: car_year.js
const doc = yr.doc, {crank: CRANK_Z, throw: THROW, rod: ROD, cyl: CYL_Y, bore: BORE, deck: DECK_Z} = yr.engine; let FINAL = yr.engine.final;
const SYS = doc.systems, P = doc.parts, N = P.length, ID = new Map(P.map((p, i) => [p.i, i])), sysOf = k => SYS.findIndex(s => s.k === k), kind = i => SYS[P[i].s].k;
SYS.forEach(s => { s.state = 0; s.list = []; }); P.forEach((p, i) => SYS[p.s].list.push(i));
const byWire = {}; P.forEach((p, i) => (p.w || []).forEach(w => (byWire[w] ??= []).push(i)));
const gl = canvas.getContext('webgl2', {antialias: false, alpha: false, powerPreference: 'high-performance'}); if (!gl) { moduleFailed(false); throw new Error('no WebGL 2'); }
const dbg = gl.getExtension('WEBGL_debug_renderer_info'), soft = !Q.has('full') && /swiftshader|llvmpipe|software|basic render/i.test(dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '');
const g = new Gfx(canvas, gl, N, {small, soft}), cam = g.cam; window.carReady = true; try { sessionStorage.removeItem('car-again'); } catch {} if (Q.has('refine')) g.max = +Q.get('refine');
P.forEach((p, i) => { const a = v3(p.b), b = v3(p.b.slice(3)); g.setBall(i, [a.x, a.y, b.z], [b.x, b.y, a.z]); });
let camMoved = true, dirty = true; const redraw = moved => { dirty = true; if (moved) { g.stale = true; seen = null; } };
const ctl = new Nav(cam, canvas, {pick: (x, y) => { g.depth(ctl.dist); return g.hit(x, y)?.d || 0; }, bounds: () => g.box || g.bounds(), quick: () => soft || calm.matches, onflat: () => { cutMarks(); camMoved = true; }});

/* ---------------------------------------------------------------- loading */
/* Every system comes twice: light (few triangles, all one sees from further away, and the shadows) and full. Of the full file only those pieces are unpacked that are so big on screen that the difference
   would show, and they go again when nobody has looked at them for a while. A system without a light file (no lh) comes full at once. A system with `ask` in the index comes only when it is asked for with need(). */
const breathe = ms => new Promise(r => setTimeout(r, ms)), loaded = new Uint8Array(N), due = new Uint8Array(N), thrifty = small || soft || navigator.connection?.saveData, SELF = SYS.filter(s => !s.ask), files = s => yr.files(s.k), BELTS = P.map(p => p.bt);
const ROOM = [OUTSIDE, SELF.map(s => s.k).filter(k => !OUTSIDE.includes(k))].map(l => l.reduce((n, k) => { const r = SYS.find(s => s.k === k)?.lr || [0, 0]; return [n[0] + r[0] * 1.06 | 0, n[1] + r[1] * 1.02 | 0]; }, [0, 0]));
/* a file; a broken connection: try again */
async function file(url, o, bytes) { line.wanted += bytes; bar(); for (let t = 0; ; t++) try { return await mesh(url, t ? {...o, again: true} : o, bytes || 1e5); } catch (e) { if (t > 2 || t && /another version/.test(e.message)) { line.wanted -= bytes; console.error(e); throw e; } console.warn('again', e); await breathe(800 * (t + 1)); } }
function getSystem(s) {
  if (s.state) return s.ready; s.state = 1; const out = OUTSIDE.includes(s.k);
  return s.ready = Promise.all(light(yr, s.k).map(async x => { const r = await file(x.url, facts(yr, s.k, x.f.ids), x.bytes), done = await g.take(r, breathe, {belts: BELTS, light: x.light, key: !x.light ? 'full' : small && !out ? null : 'light' + +!out, room: !x.light || small && !out ? null : ROOM[+!out]}); for (const i of done) loaded[i] = 1; show(); }))
    .then(() => { s.state = 2; if (missed.delete(s)) tell(); for (const i of s.list) loaded[i] = 1; lamps(); show(); bar(); }, e => { s.state = 0; missed.add(s); if (/another version/.test(e?.message)) renewed = true; bar(); tell(); });
}
/* what did not come in spite of trying: say so, and try again when it is asked for or the line is back */
let renewed = false; const missed = new Set(), tell = () => { const m = $('miss'); m.hidden = !missed.size; if (renewed) { m.firstChild.textContent = 'This page has been renewed.'; m.lastChild.textContent = 'Load it again'; } }, retry = () => { if (renewed) return location.reload(); const l = [...missed]; missed.clear(); tell(); return Promise.all(l.map(getSystem)); }; $('miss').querySelector('button').onclick = retry; addEventListener('online', () => missed.size && retry());
/* these pieces of a system in full */
const have = new Set(); function getFull(s, list) {
  const ask = new Set(list.map(i => P[i].i));
  for (const f of files(s)) { const ids = f.lh ? [...f.ids].filter(i => ask.has(i)) : []; if (!ids.length) continue; const l = ids.map(i => ID.get(i)), url = `${f.u}.glb.gz?v=${f.h}`, new_ = !have.has(url); have.add(url); for (const i of l) due[i] = 1; s.fstate = 1; s.due = (s.due || 0) + 1;
    file(url, {...facts(yr, s.k, ids), keep: true}, new_ ? f.bytes : 0).then(r => g.take(r, breathe, {belts: BELTS, key: small ? null : 'full', room: small ? null : [25e4, 9e5]})).then(done => { for (const i of l) if (!done.has(i)) g.off[i] = 0; force = true; redraw(true); }, () => { have.delete(url); return breathe(15000); })          // no line: once more in a while
      .finally(() => { for (const i of l) due[i] = 0; s.fstate = --s.due ? 1 : 2; bar(); }); }
}
/* after a picture: what has to be sharper? */
let asked = 0; function sharpen(now) {
  if (now - asked < 150 || fly || SYS.some(s => OUTSIDE.includes(s.k) && s.state === 1)) return; asked = now; for (let i = 0; i < N; i++) if (g.full[i] && g.vis[i]) g.used[i] = now;
  const by = new Map(); for (const i of g.want) if (!due[i]) { const s = SYS[P[i].s]; if (s.state === 2) by.has(s) ? by.get(s).push(i) : by.set(s, [i]); } for (const [s, l] of by) getFull(s, l);
  if (g.trim(small ? 6e5 : 9e6, small ? 6 : 14, now, small ? 3000 : 20000)) redraw(true);
}
const sharp = () => !g.want.size;
function bar() { const busy = SYS.some(s => s.state === 1 || s.fstate === 1); $('load').hidden = !busy; $('load').firstChild.style.width = Math.min(100, line.wanted ? line.came / line.wanted * 100 : 0) + '%'; }
line.tell = bar; const need = ks => Promise.all(ks.map(k => SYS[sysOf(k)]).filter(Boolean).map(getSystem));

/* ---------------------------------------------------------------- what is shown */
const SKIN = ['body', 'shell', 'glass', 'trim'], ENGINE = ['block', 'head', 'intake', 'exhaust', 'cooling'], GEARS = ['gearbox', 'driveline'];
const inEngine = i => { const k = kind(i), y = (P[i].b[1] + P[i].b[4]) / 2; if (k === 'auto') return /^at_(drive_plate|adapter|starter|cooler|hose|radiator|filler|dipstick|vacuum|cable|throttle)/.test(P[i].i) && y < .34 && y > -.42; return k === 'block' || k === 'head' || k === 'intake' || (k === 'exhaust' || k === 'cooling') && y < .34 && y > -.42; };
const inBox = i => { const b = P[i].b; return b[1] > .25 && b[4] < 2.6 && b[5] < .56 && !/^at_(p_|w_|loom|lever|push_rod|adjust_lever|knob|od_switch|gate|indicator|shift_lock|p_switch|interlock|key|console|brake|foot|clutch_hole|kickdown|lamp|computer)/.test(P[i].i); }, WORK = /^at_(od|front|rear|direct|forward|coast|second|low|centre|conv)_(steels|frictions|band|owc|servo|piston)/;          // the automatic: the box with converter and frame, and what grips in it
const VIEWS = {           // name, systems it needs, eye, what it looks at, angle
  car: ['Whole car', null, [3.45, 1.34, 3.05], [0, .5, -1.14], 32], engine: ['Engine', ENGINE, [1.75, 1.3, 1.35], [0, .5, -.07], 32], gearbox: ['Gearbox', GEARS, [2.7, 1.45, .5], [0, .34, -1.28], 32],
  under: ['Under', null, [3.1, -3.6, 2.4], [0, .3, -1.15], 36], inside: ['Inside', ['body', 'glass', 'cabin', 'trim', 'shell', 'brakes'], [.32, 1.0, -1.74], [.12, .74, -.86], 58],
};
let v = {view: 'car', skin: 'solid', hide: new Set(), only: null}, past = []; const mode = {strokes: false, flow: false};
function change(f, keep) { if (!keep) { past.push({...v, hide: new Set(v.hide), only: v.only && new Set(v.only)}); if (past.length > 60) past.shift(); } f(v); show(); }
/* pieces that were an option are hidden until asked for; a piece's `fr` lists what it stands in for, and that goes away then. out: which option hides a piece while it is off (0) or on (1) */
// every car from 2001 on has fog lamps; before that they are an option that starts off, in 1999-2000 with a front cover of its own
// the Mazdaspeed has the six-speed gearbox, its own half shafts and the Torsen unit as standard: that set is always on and has no switch
const FOGS = parseInt(window.carYear?.y) >= 2001, AUTO = P.some(p => p.i.startsWith('at_')) && Auto.boxOf(parseInt(window.carYear?.y) || 1996), OPTS = [['auto', '', /^at_/], ...String(window.carYear?.key).endsWith('t') ? [['ms', '', /^op_(six|ms|torsen2)_/, true]] : [], ...FOGS ? [] : [['fogs', 'Fog lights', /^(li_fog_|el_fog_|el_(loom|branch|p|r)_fog|el_ground_F$|el_w_fog_|el_w_\w+_fog(sw)?$|bd_fog_ring_|bd_bumper_cover_f_fog$|ca_switch_fog$)/]], ['steel', 'Steel wheels', /^op_\w+_steel/], ['w15', '15 inch wheels', /^op_\w+_w15_/], ['w16', '16 inch wheels', /^op_\w+_w16/], ['manual', 'Manual steering', /^op_rack_/], ['lsd', 'Limited slip differential', /^op_(vlsd|torsen|cone)/], ['six', 'Six-speed gearbox', /^op_six_/], ['hardtop', 'Hard top', /^op_ht_/], ['other', 'Other options', /^op_/]], OUT = new Map();
for (const o of OPTS) { P.forEach((p, i) => { if (o[2].test(p.i) && !OUT.has(i)) { OUT.set(i, [o[0], 0]); o.n = 1; for (const f of [p.fr || []].flat()) if (ID.has(f)) { const t = ID.get(f), q = OUT.get(t); if (!q?.[1]) OUT.set(t, [o[0], 1]); else if (!q.includes(o[0])) q.push(o[0]); } } }); mode[o[0]] = false; }
if (FOGS) mode.fogs = true; for (const o of OPTS) if (o[3]) mode[o[0]] = true;
const never = i => { if (P[i].i.startsWith('el_our_')) return true; const o = OUT.get(i); return !!o?.[1] && o.includes('ms'); };          // what the standard set of this car stands in for: not on this car at all
/* Two options that stand in for the same piece cannot both be on the car: switching one on switches the other off. What a car has as standard (its set has no switch) leaves no switch for an option that needs the same place. */
const CLASH = new Map(OPTS.map(o => [o[0], new Set()])); for (const k of ['lsd', 'six', 'ms']) if (CLASH.has(k)) { CLASH.get('auto').add(k); CLASH.get(k).add('auto'); }          /* Mazda: limited slip and six gears only with the manual gearbox */ for (const q of OUT.values()) if (q[1]) { const l = q.filter((k, n) => n !== 1); for (const a of l) for (const b of l) if (a !== b) CLASH.get(a).add(b); }
for (const o of OPTS) if (!o[3] && OPTS.some(f => f[3] && f.n && CLASH.get(o[0]).has(f[0]))) o.n = 0;
const setOpt = (k, on) => { mode[k] = on; if (on) for (const q of CLASH.get(k)) mode[q] = false; };
const roof = raised => { if (!mode.hardtop) return; if (raised && !want.top) { mode.hardtop = false; show(); drawCtl(); } else { want.top = C.top = 1; force = true; openText(); } };          // the soft top lies folded below the hard top; raising it takes the hard top off
const putOn = l => { const k = l.map(i => OUT.get(i)).find(o => o && !o[1] && !mode[o[0]])?.[0]; if (k) { setOpt(k, true); roof(); drawCtl(); } };          // pieces of an option that is off: switch it on before they are shown
const optHides = i => { const o = OUT.get(i); return !!o && (o[1] ? o.some(k => mode[k] === true) : !mode[o[0]]); };          // [option, 0]: belongs to it; [option, 1, more options ..]: makes room for any of them
function shown(i) {
  const k = kind(i), id = P[i].i; if (!loaded[i]) return 0; const h = hooks._.shown(i); if (h !== null) return h; if (v.hide.has(i) || optHides(i)) return 0; if (v.only) return v.only.has(i) ? 1 : 0;
  if (mode.strokes) return !inEngine(i) ? 0 : k !== 'block' && k !== 'head' ? 0 : SPIN.has(i) || /spark_plug_\d/.test(id) ? 1 : 2;
  if (mode.flow) return mode.auto ? k === 'auto' && inBox(i) ? SPIN.has(i) || WORK.test(id) ? 1 : 2 : 0 : k === 'gearbox' ? SPIN.has(i) ? 1 : 2 : 0;
  if (v.view === 'engine') return inEngine(i) ? 1 : 0; if (v.view === 'gearbox') return GEARS.includes(k) || k === 'auto' && inBox(i) ? 1 : 0;
  return SKIN.includes(k) ? v.skin === 'solid' ? 1 : v.skin === 'glass' ? 2 : 0 : 1;
}
function show() {
  for (let i = 0; i < N; i++) g.mode[i] = shown(i); shut(); onGround(); gas.visible = mode.strokes; g.res.u.uExp.value = v.view === 'inside' && !v.only ? 1.7 : 1.15; spread(); redraw(true); if (cut.on) { place(); cutBounds(true); cutMarks(); }
  $('pops').hidden = ![...LIDS].some(i => g.mode[i]); $('undo').disabled = !past.length; $('all').hidden = !v.only && !v.hide.size; press('views', v.view); press('skin', v.skin); treeMarks();
  if (small && !only && !v.only) { const miss = VIEWS[v.view][1] || (v.skin === 'solid' && v.view === 'car' && !cut.on ? [] : SYS.filter(s => !s.ask || mode.auto).map(s => s.k)); if (miss.length) need(miss); }
}
/* Is the car closed, as it stands there? Then nobody sees what doc.inside lists (car3d/inside.py), and it is not drawn. */
const CLOSED = !!doc.inside; if (CLOSED) g.setInside({d: doc.inside.d.map(a => [a[0], a[2], -a[1]]), m: doc.inside.m}, k => ID.get(k)); if (CLOSED) { const lo = new V3(9e9, 9e9, 9e9), hi = lo.clone().negate(); for (const {b, s} of P) if (SYS[s].k !== 'options') { lo.min(new V3(b[0], b[2], -b[4])); hi.max(new V3(b[3], b[5], -b[1])); } g.real = {lo, hi}; } if (doc.inside?.cabin) { const out = new Set(doc.inside.cabin), [a, b] = doc.inside.box; g.cabin = {out: Uint8Array.from(P, p => out.has(p.i)), lo: [a[0], a[2], -b[1]], hi: [b[0], b[2], -a[1]]}; }
if (small) g.deep = Uint8Array.from(P, p => !['body', 'glass', 'brakes', 'cabin'].includes(SYS[p.s].k));
function shut() { const x = CLOSED && ['car', 'under', 'inside'].includes(v.view) && v.skin === 'solid' && !v.only && !v.hide.size && !apart && !cut.on && !hooks._.hold && !hooks.active && !mode.strokes && !mode.flow && OPTS.every(o => !!o[3] === !!mode[o[0]]) && ['body', 'shell', 'glass', 'trim'].every(k => SYS[sysOf(k)]?.state === 2) && ['hood', 'trunk', 'door_l', 'door_r', 'lids', 'top', 'window_l', 'window_r'].every(k => !(C[k] > 1e-4)) && ['steer', 'susp_fl', 'susp_fr', 'susp_rl', 'susp_rr'].every(k => A(C[k]) < 1e-3); if (x !== g.closed) { g.closed = x; redraw(true); } }
function press(id, val) { for (const b of $(id).children) b.setAttribute('aria-pressed', b.dataset.v === String(val)); }
$('views').innerHTML = Object.entries(VIEWS).map(([k, x]) => `<button type="button" data-v="${k}">${x[0]}</button>`).join(''); $('skin').innerHTML = [['solid', 'Body'], ['glass', 'See-through'], ['off', 'Off']].map(([k, t]) => `<button type="button" data-v="${k}">${t}</button>`).join('');
$('views').onclick = e => { const k = e.target.dataset.v; if (k) setView(k); }; $('skin').onclick = e => { const k = e.target.dataset.v; if (!k) return; mode.strokes = mode.flow = false; tints(); change(v => { v.skin = k; v.only = null; if (v.view === 'engine' || v.view === 'gearbox') { v.view = 'car'; home('car'); } }); };
function setView(k, keep) { mode.strokes = mode.flow = false; tints(); change(v => { v.view = k; v.only = null; }, keep); home(k); saveUrl(); }
const showAll = () => change(v => { v.only = null; v.hide.clear(); }); $('undo').onclick = undo; $('all').onclick = showAll;
function undo() { if (!past.length) return; v = past.pop(); show(); saveUrl(); }

/* the camera */
let fly = null; const fit = () => Math.max(1, 1.3 / cam.aspect);
/** The camera goes to pos and looks at tar. after: what to do when it is there. */
function goTo(pos, tar, fov, quick, after, yaw) {
  if (cam.flat) ctl.leaveFlat(); const v = tar.clone().sub(pos), l = v.length(), h = Math.hypot(v.x, v.z), y = h > l * 1e-3 ? Math.atan2(-v.x, -v.z) : yaw ?? ctl.yaw, o = {y1: y, t1: Math.atan2(v.y, h), l1: l, p1: pos, c1: tar, f1: fov, after};
  if (quick || calm.matches) { fly = null; cam.fov = fov; ctl.put(tar, y, o.t1, l); camMoved = true; after?.(); } else fly = {...o, t: 0, y0: y + mod(ctl.yaw - y + Math.PI, 2 * Math.PI) - Math.PI, t0: ctl.tilt, l0: ctl.dist, c0: ctl.target.clone(), f0: cam.fov};
}
function home(k = v.view, quick) { const [, , p, t, f] = VIEWS[k], tar = new V3(...t), pos = new V3(...p); if (k !== 'inside' && (apart || v.only)) { const b = bounds(), d = pos.sub(tar).normalize(); if (b.r < 90) { const f = frame(b, d); goTo(f.c.clone().addScaledVector(d, f.l), f.c, 32, quick); return; } } if (k !== 'inside') pos.sub(tar).multiplyScalar(fit()).add(tar); goTo(pos, tar, f, quick); }
function focus(list) {
  if (list.length > 1) { place(); const b = bounds(), d = cam.position.clone().sub(ctl.target).normalize(), f = frame(b, d); goTo(f.c.clone().addScaledVector(d, f.l * 1.04), f.c, 32); return; }
  const lo = new V3(9, 9, 9), hi = new V3(-9, -9, -9); for (const i of list) { const c = new V3().fromArray(g.pos, i * 3), r = g.ball[i * 4 + 3]; lo.min(c.clone().subScalar(r)); hi.max(c.addScalar(r)); }
  const c = lo.clone().add(hi).multiplyScalar(.5), r = Math.max(.012, lo.distanceTo(hi) / 2 / 1.6), d = (fly ? fly.p1.clone().sub(fly.c1) : cam.position.clone().sub(ctl.target)).normalize(); goTo(c.clone().addScaledVector(d, r / Math.sin(16 * Math.PI / 180) * fit() * 1.15), c, 32);
}

/* taking the car apart: car_apart.js knows the way of every piece */
let apart = 0, ways = null; const NIL = new V3(), EXP = P.map(() => new V3()), HID = new Uint8Array(N), waysReady = yr.apart().then(d => { ways = new Apart(d, N); if (apart) setApart(apart); if (sel >= 0) panel(); }).catch(e => console.warn('apart.json', e)); P.forEach((p, i) => { if (p.op) g.caps.open[i] = 1; });
function spread() {
  let any = false; const put = (i, x, y, z, away) => { const e = EXP[i]; if (HID[i] !== +!!away) { HID[i] = +!!away; any = true; } if (e.x !== x || e.y !== y || e.z !== z) { e.set(x, y, z); any = true; } };
  if (ways && apart) ways.run(ways.scope(v.only, mode.strokes ? 'engine' : mode.flow ? 'gearbox' : v.view), apart, put); else for (let i = 0; i < N; i++) put(i, 0, 0, 0); if (any) force = true;
}
/* the smallest box around what is shown, where it is now; along: also how far it reaches along a direction; at: only the pieces that a plane there goes through */
function bounds(along, at) {
  const lo = new V3(9e9, 9e9, 9e9), hi = lo.clone().negate(), l = new V3(), h = new V3(), c = new V3(), boxes = []; let a = 9e9, b = -9e9;
  for (let i = 0; i < N; i++) { if (HID[i] || g.mode[i] !== 1 && (g.mode[i] !== 2 || !along)) continue; const B = P[i].b; let p = 9e9, q = -9e9; l.set(9e9, 9e9, 9e9); h.set(-9e9, -9e9, -9e9); for (let k = 0; k < 8; k++) { c.set(B[k & 1 ? 3 : 0], B[k & 4 ? 5 : 2], -B[k & 2 ? 4 : 1]); if (MAT[i]) c.applyMatrix4(MAT[i]); c.add(EXP[i]); l.min(c); h.max(c); if (along) { const d = c.dot(along); p = Math.min(p, d); q = Math.max(q, d); } } if (at !== undefined && (p > at || q < at)) continue; lo.min(l); hi.max(h); a = Math.min(a, p); b = Math.max(b, q); boxes.push(l.x, l.y, l.z, h.x, h.y, h.z); }
  if (at !== undefined && lo.x > hi.x) return bounds(along); return {lo, hi, c: lo.clone().add(hi).multiplyScalar(.5), r: Math.max(.005, lo.distanceTo(hi) / 2), a, b, boxes};
}
/* where to look and from how far so that all of these pieces just fill the free part of the picture; n: from there to the camera */
/* the part of the picture between the buttons above and below: its share, and how far its middle is above the middle, both of half the height */
const free = () => { const a = 54, b = $('stage').querySelector('.below').offsetHeight + 4, f = Math.max(.45, 1 - (a + b) / g.h); return [f, Math.min((b - a) / g.h, 1 - f)]; };
function frame(b, n) {
  const T = Math.tan(16 * Math.PI / 180), [part, up] = free(), W = T * cam.aspect * .95, H = T * part, x = A(n.y) > .999 ? new V3(1, 0, 0) : new V3(n.z, 0, -n.x).normalize(), y = n.clone().cross(x), B = b.boxes, m = [-9e9, -9e9, -9e9, -9e9], c = new V3();
  for (let i = 0; i < B.length; i += 6) for (let k = 0; k < 8; k++) { c.set(B[i + (k & 1 ? 3 : 0)], B[i + (k & 2 ? 4 : 1)], B[i + (k & 4 ? 5 : 2)]).sub(b.c); const z = c.dot(n), p = c.dot(x) / W, q = c.dot(y) / H; m[0] = Math.max(m[0], z + p); m[1] = Math.max(m[1], z - p); m[2] = Math.max(m[2], z + q); m[3] = Math.max(m[3], z - q); }
  const l = Math.max(.02, (m[0] + m[1]) / 2, (m[2] + m[3]) / 2); return {l, c: b.c.clone().addScaledVector(x, (m[0] - m[1]) / 2 * W).addScaledVector(y, (m[2] - m[3]) / 2 * H - up * T * l)};
}
function onGround() { g.ground = !apart && !v.only && (v.view === 'car' || v.view === 'under'); g.u.uGround.value = g.ground ? 1 : 0; }          // nothing stands on it while the car is in pieces
function setApart(x) {
  const n = ctl.dirs()[2].negate(), old = !cam.flat && !fly && ways && frame(bounds(), n), all = old && ctl.dist > old.l * .7 && ctl.target.distanceTo(old.c) < old.l * .5; apart = x; onGround(); $('apart').value = Math.round(x * 400); spread(); redraw(true); if (cut.on) cutBounds(true);
  if (all) { const f = frame(bounds(), n), q = (ctl.dist / old.l) ** (x ? .9 : 1); ctl.put(ctl.target.clone().sub(old.c).multiplyScalar(f.l / old.l * (x ? .9 : 1)).add(f.c), ctl.yaw, ctl.tilt, f.l * q); camMoved = true; }          // the picture grows with it when most of it was in view
} $('apart').oninput = e => setApart(e.target.value / 400);

/* ---------------------------------------------------------------- motion: `anim` and `ride` become matrices */
const C = {}, ONE = 'hood trunk door_l door_r lids top window_l window_r selector at_button throttle clutch_pedal brake_pedal park_brake wiper antenna key tach speedo temp fuel oil'.split(' '), TWO = 'steer shift_x shift_y susp_fl susp_fr susp_rl susp_rr'.split(' '), CTL = [...ONE, ...TWO]; for (const k of CTL) C[k] = 0;
const want = {hood: 0, trunk: 0, door_l: 0, door_r: 0, top: 0, steer: 0, ...Object.fromEntries(['fl', 'fr', 'rl', 'rr'].map(k => ['susp_' + k, 0]))}, {FIRE} = M, RATIO = {1: 3.1365079365079365, 2: 1.8881987577639752, 3: 1.330532212885154, 4: 1, 5: .8142857142857143, R: 3.758241758241758}, ang = {crank: 0, input: 0, output: 0, wheel: 0, six: 0, at_in: 0, at_mid: 0, at_s0: 0, at_sun: 0, at_hub: 0, at_rc: 0, at_p0: 0, at_p1: 0, at_p2: 0, motor: {}}, BACK = {wiper: false, lids: false};          // BACK: these motors turn one way only; in the second half of their turn the piece they drive goes back
const end = ([id, p]) => ({i: id === null ? -1 : ID.get(id) ?? -1, p: v3(p)});
const ONEWAY = P.some(p => p.a && [p.a].flat().some(a => a.on === 'lids' && a.round));          // the lever of the headlamps goes on round on the way down
const ANIM = P.map(p => p.a ? (Array.isArray(p.a) ? p.a : [p.a]).map(a => ({...a, ax: a.axis && v3(a.axis).normalize(), pt: a.at && v3(a.at), d: (a.dir || a.by) && v3(a.dir || a.by), ...(a.k === 'link' ? {f: end(a.from), to: end(a.to)} : {})})) : null);
const lead = {}; P.forEach((p, i) => { if (p.a && !p.r) for (const a of ANIM[i]) if (a.on && !(a.on in lead)) lead[a.on] = i; });
const RIDE = P.map((p, i) => { const j = p.r ? ID.get(p.r) ?? lead[p.r] ?? -1 : -1; return j === i ? -1 : j; });
const DYN = P.map((_, i) => i).filter(i => ANIM[i] || RIDE[i] >= 0), stamp = new Int32Array(N), MAT = P.map((_, i) => ANIM[i] || RIDE[i] >= 0 ? new THREE.Matrix4() : null), m1 = new THREE.Matrix4(), m2 = new THREE.Matrix4(), rad = Math.PI / 180; let turn = 0, force = true;
// pieces that move with the engine, gearbox or a motor, and what rides on them
const SPIN = new Set(DYN.filter(i => ANIM[i]?.some(a => ['spin', 'piston', 'rod', 'valve'].includes(a.k)))); for (let k = 0; k < 6; k++) for (const i of DYN) if (SPIN.has(RIDE[i])) SPIN.add(i);
// what goes up with the headlights: the button for them works on the retractor switch, so it follows the car's own wiring (electrical.js): no key needed, and lights that are on keep them up
const LIDS = new Set(P.map((_, i) => i).filter(i => P[i].g === 'Pop-up headlights' || P[i].r === 'lids' || ANIM[i]?.some(a => a.on === 'lids'))); for (let k = 0; k < 4; k++) for (const i of DYN) if (LIDS.has(RIDE[i])) LIDS.add(i);
const popsUp = () => s.lidsUp || s.lidUp, popsWord = () => s.lidUp ? 'Pop-ups: up with the lights' : popsUp() ? 'Pop-ups down' : 'Pop-ups up', pops = () => { if (!s.lidUp) s.lidsUp = !s.lidsUp; drawCtl(); }; $('pops').onclick = pops;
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
    case 'swing': case 'slide': { let x = C[a.on] ?? 0; if (a.round && BACK[a.on]) x = 2 - x; if (a.on === 'shift_x' && box === 'six' && !P[i].i.includes('_rod')) x *= 5 / 7;          /* four gates beside each other: the lever leans less for each, or its boot would leave its frame in reverse */ if (a.gear && !a.gear.some(q => { const p = GATE[q.toUpperCase()]; return p && A(C.shift_x - p[0]) <= .5 && p[1] * C.shift_y >= 0; })) x = 0; if (a.span) x = clamp((x - a.span[0]) / (a.span[1] - a.span[0])); if (a.ease === 'crank') { const c = Math.cos(Math.PI * x); x = (1 - c) / 2 - (a.on === 'lids' ? (1 - c * c) * (BACK.lids && ONEWAY ? .0222 - .0179 * c : .0543 - .0221 * c) : 0); /* the headlamps' lever and rod are a four-bar linkage: this keeps the rod's length within .11 mm, up and down */ } if (a.k === 'slide') return o.makeTranslation(a.d.x * x, a.d.y * x, a.d.z * x); const [f, t] = a.deg, T = P[i].nd?.table; return about(o, a.ax, a.pt, T?.length && NEEDLE[a.on] ? table(T, NEEDLE[a.on]()) : f + (t - f) * (TWO.includes(a.on) ? (x + 1) / 2 : x)); }
    case 'link': { const p = a.f.p.clone(), q = a.to.p.clone(), d0 = q.clone().sub(p), L = d0.length() || 1; d0.divideScalar(L); if (a.f.i >= 0 && MAT[a.f.i]) p.applyMatrix4(matrix(a.f.i, depth + 1)); if (a.to.i >= 0 && MAT[a.to.i]) q.applyMatrix4(matrix(a.to.i, depth + 1)); const d1 = q.sub(p), l = d1.length() || 1; d1.divideScalar(l);
      o.makeRotationFromQuaternion(qt.setFromUnitVectors(d0, d1)); const e = o.elements, c = a.f.p; e[12] = p.x - e[0] * c.x - e[4] * c.y - e[8] * c.z; e[13] = p.y - e[1] * c.x - e[5] * c.y - e[9] * c.z; e[14] = p.z - e[2] * c.x - e[6] * c.y - e[10] * c.z; if (a.squash) o.multiply(stretch(m3, d0, l / L - 1, c)); return o; }
  }
  return o.identity();
}
const FRONT = new V3(0, 0, -1);
function matrix(i, depth = 0) {
  const o = MAT[i]; if (stamp[i] === turn || depth > 14) return o; stamp[i] = turn; o.identity(); if (ANIM[i]) for (const a of ANIM[i]) { const q = own(a, i, a.k === 'link' ? new THREE.Matrix4() : m1, depth); o.premultiply(q); } const x = hooks._.moves.get(i); if (x) o.premultiply(x); const r = RIDE[i]; if (r >= 0 && MAT[r]) o.premultiply(matrix(r, depth + 1)); return o;
}
function place() {
  if (BELT >= 0 && g.mode[BELT]) g.runBelts(ang.crank / 360 * P[BELT].bt.advance);
  // the pieces that move; all of them when the car is being taken apart
  turn++; const l = force ? P.keys() : DYN; force = false; for (const i of l) { const e = EXP[i]; if (MAT[i]) m2.copy(matrix(i)); else { const x = hooks._.moves.get(i); x ? m2.copy(x) : m2.identity(); } const t = m2.elements; t[12] += e.x; t[13] += e.y; t[14] += e.z; if (HID[i]) m2.scale(NIL); g.setMatrix(i, m2); }
}

/* ---------------------------------------------------------------- the car runs */
var s = M.newCar('stock'); let held = '', latch = 0, slow = .02, hand = 0, was = '', seen = null, simT = 0;
const MOTOR = DYN.filter(i => ANIM[i]?.some(a => a.k === 'spin' && (a.of === 'motor' || a.of === 'fan'))).map(i => { const w = (P[i].w || []).filter(x => BY[x]); const a = ANIM[i].find(a => a.with), q = a && P[ID.get(a.with)]?.a; return [i, w.length ? w : ['fan1'], q ? ([q].flat()[0].ratio ?? 1) / (a.ratio ?? 1) : 0]; });          // the last: driven by the engine through this pulley while its clutch has current
const CLEAR = /^(h_|r_[lr]$|lp_|fog|dome|trunkl|ill|l_hi)/, AMBER = /^(t_|pk_|fm_|l_ret|l_mil|l_abs)/, DIM = /^(tl_|pk_|fm_|rm_)/;
const bright = id => id === 'at_hold' ? +!!(s.auto && s.odoff && (s.key === 'on' || s.key === 'start')) : A(s.i[id]) < .002 ? 0 : Math.min(1, Math.pow(A(s.v[BY[id].a] - s.v[BY[id].b]) / 12.8, 3) * (DIM.test(id) ? .42 : 1));
const LAMPS = P.map((p, i) => [i, (p.w || []).filter(w => BY[w]?.type === 'lamp')]).filter(x => x[1].length); if (AUTO && ID.has('ca_lamp_hold')) LAMPS.push([ID.get('ca_lamp_hold'), ['at_hold']]);
function lamps() {
  let c = false; for (const [i, l] of LAMPS) { let r = 0, a = 0, w = 0, all = 0; for (const id of l) { const b = bright(id); all = Math.max(all, b); if (CLEAR.test(id)) w = Math.max(w, b); else if (AMBER.test(id)) a = Math.max(a, b); else r = Math.max(r, b); } if (l.length === 1) r = a = w = all; else if (!l.some(id => CLEAR.test(id))) w = all; if (l.every(id => AMBER.test(id))) w = -w; if (g.setGlow(i, r, a, w)) c = true; } return c;
}
const SIX = q => { const p = P[ID.get('op_six_gear' + (q === 'R' ? '_r' : q))]; return p ? [p.a].flat()[0].ratio : 1; };          // main shaft of the six-speed gearbox by the gear that is in; its fifth is straight through
const GATE = {N: [0, 0], 1: [1, -1], 2: [1, 1], 3: [0, -1], 4: [0, 1], 5: [-1, -1], R: [-1, 1]}, SPEED = {hood: 1.6, trunk: 2, door_l: 2, door_r: 2, top: .8, steer: 4, throttle: 9};
// what a synchro ring does: while a gear goes in, the input side turns a few degrees until the dog teeth meet the gaps of the sleeve
const DOGS = {1: 45, 2: 45, 3: 42, 4: 42, 5: 36, 6: 36, R: 36}; let slip = 0;
function syncTeeth(R, dt) { slip = 0; if (!R) return 0; const p = 360 / DOGS[s.gear], e = mod(ang.output - ang.input / R + p / 2, p) - p / 2; if (A(e) < 1e-4) return 0; return slip = e * R * Math.min(1, dt * 9); }
/* Two gearboxes: five gears, or six where the six-speed is in. Its ratios come from its own pieces, also its final drive. Lever: 1 3 5 in front, 2 4 6 R behind, reverse at the far right */
const BOX = {five: {ratio: {...RATIO}, final: FINAL, gate: {R: [-1, 1]}}, six: ID.has('op_six_mainshaft') && {ratio: Object.fromEntries(['1', '2', '3', '4', '5', '6', 'R'].map(q => [q, 1 / A(SIX(q))])), final: A([P[ID.get('op_six_pinion')]?.a].flat()[0]?.ratio ?? FINAL), gate: {6: [-1, 1], R: [-2, 1]}}, auto: AUTO && {ratio: AUTO.ratio, final: AUTO.final, gate: {}}}; let box = '';
function gears() {
  const k = mode.auto ? 'auto' : BOX.six && (mode.six || mode.ms) ? 'six' : 'five'; if (k === box) return; box = k; const b = BOX[k]; FINAL = b.final; if (!b.ratio[6]) { delete RATIO[6]; delete GATE[6]; delete M.RATIO[6]; if (s.gear === '6') s.gear = 'N'; }
  Object.assign(RATIO, b.ratio); Object.assign(GATE, b.gate); for (const q in RATIO) M.RATIO[q] = RATIO[q] * FINAL / 4.1;          // the engine's side works with a final drive of 4.1
  if (k === 'auto') { Auto.fresh(s); s.auto = (s, dt, c) => Auto.drive(AUTO, s, dt, c); s.gear = 'N'; } else if (s.auto) { s.auto = null; s.gear = 'N'; s.clutch = false; s.park = s.park || s.sel === 'P'; s.sel = ''; }
}
gears();
let geared = '', notice = '', noticeT = 0; const say = t => { notice = t; noticeT = performance.now(); };
const KEYS = {lock: 0, acc: .4, on: .7, start: 1}; function turnKey(k) { s.key = k; s.keyIn = k !== 'lock'; }
function run(dt) {
  simT += dt; if (simT >= .025) {
    const d = Math.min(.1, simT); simT = 0; s.door = C.door_l > .03 || C.door_r > .03; s.trunk = C.trunk > .03; s.steer = s.running && A(C.steer - want.steer) > .02; M.step(s, Math.min(d, .05)); if (d > .05) M.step(s, d - .05);
    if (latch && (s.t > latch || s.running && s.runT > .4)) { latch = 0; turnKey('on'); s.clutch = false; } if (s.auto && s.gear !== geared) { geared = s.gear; if (mode.flow) tints(); } if (lamps()) dirty = true;
  }
  const met = s.v.MET > 6, [gx, gy] = s.auto ? [0, 0] : GATE[s.gear], to = {...want, throttle: s.throttle / 100, selector: s.auto ? Math.max(0, Auto.ranges(AUTO).indexOf(s.sel)) / 5 : 0, at_button: +!!s.odoff, clutch_pedal: +s.clutch, brake_pedal: +s.brake, park_brake: +s.park, key: KEYS[s.key], shift_x: gx, shift_y: gy, tach: met ? s.rpm / 8000 : 0, speedo: s.speed / 1.609 / 140, temp: met ? clamp((s.clt - 50) / 75) : 0, fuel: met ? .7 : 0, oil: met && s.rpm > 150 ? .6 : 0};
  if (A(C.shift_x - gx) > .02) { to.shift_y = 0; if (A(C.shift_y) > .05) to.shift_x = C.shift_x; }          // through neutral first
  for (const k in to) { const d = to[k] - C[k]; C[k] = A(d) < .003 ? to[k] : C[k] + d * Math.min(1, dt * (SPEED[k] || 7)); }
  { const up = clamp(s.lid * 2 - 1); if (g.setBeams(...['h_ll', 'h_lr', 'h_hl', 'h_hr'].map(x => bright(x) * up))) dirty = true; }
  C.lids = s.lid; C.window_l = s.winLPos; C.window_r = s.winRPos; C.antenna = s.ant; C.wiper = 1 - A(1 - 2 * s.wipePos); BACK.wiper = s.wipePos > .5; if (s.lid > .999) BACK.lids = true; else if (s.lid < .001) BACK.lids = false;
  // what turns: slowed down on screen, or turned by hand
  const R = s.gear === 'N' || !RATIO[s.gear] ? 0 : RATIO[s.gear] * (s.gear === 'R' ? -1 : 1), da = hand || (handOn ? 0 : s.rpm * 6 * dt * slow), road = hand || handOn ? 0 : s.speed / 3.6 / .288 / rad * dt * slow * Math.sign(R || 1), hand0 = !!hand || handOn; hand = 0; let spun = false;
  if (s.auto) {          // the turbine follows the engine as far as the oil takes it along; everything behind it follows from the teeth. By hand the gears turn along
    const free = s.gear === 'N', k = free ? 0 : 1 / (s.ratioNow || A(R) || 1) * (s.gear === 'R' ? -1 : 1), slowed = dt * slow * 6, out = s.sel === 'P' ? 0 : hand0 ? free ? 0 : da * k : free ? road : s.nt * slowed * (s.lag > 0 ? 0 : k), inn = hand0 ? da : s.nt * slowed;
    const m = Auto.members(AUTO, s.lag > 0 ? 'N' : s.gear, inn, out, s.gear === '4' || s.change < 1 && s.was === '4'); for (const q in m) ang[q] += m[q]; ang.crank += da; ang.input += inn; ang.output += out; ang.wheel += out / FINAL; spun = !!(da || inn || out);
  } else {
  const di = !s.clutch ? da : R ? road * FINAL * R : 0, dout = R && !s.clutch ? di / R : road * FINAL; ang.crank += da; ang.input += di + syncTeeth(R, dt); ang.output += dout; ang.wheel += dout / FINAL; ang.six += R && !s.clutch ? di * SIX(s.gear) : dout; spun = !!(da || di || dout || A(slip) > .001); }
  const H = hooks._.hold; if (H) { for (const k in H) if (k in C) { C[k] = H[k]; if (k in BACK && (BACK[k] = H[k] > 1)) C[k] = 2 - H[k]; } else if (k === 'motor') Object.keys(H.motor).forEach(id => { ang.motor[ID.get(id)] = H.motor[id]; }); else if (k in ang) ang[k] = H[k]; const h = JSON.stringify(H); if (h !== held) { held = h; force = true; } }
  let spin = spun; for (const [i, w, geared] of MOTOR) { const q = w.find(x => A(s.i[x]) > .3); if (q) { ang.motor[i] = (ang.motor[i] || 0) + (geared ? da * geared : Math.sign(s.i[q]) * 3600 * dt * Math.max(slow, .04)); spin = true; } }
  const now = CTL.map(k => C[k].toFixed(3)).join(), moved = now !== was; was = now; if (!moved && !force && !spin) return; const all = force; place(); if (mode.strokes) gases();
  if (moved || all) redraw(true); else { if (!seen && still > 5) seen = g.look(); if (!seen || mode.strokes || [...SPIN].some(i => seen.has(i))) redraw(); }     // only hidden pieces turn: the picture can stay; the shadows wait for the next stop
}

/* the four strokes: the gas in each cylinder, and the spark */
const gas = new THREE.Group(), STROKE = [['Power', '#ff5a1f', '#000'], ['Exhaust', '#9a9a9a', '#000'], ['Intake', '#2f7dff', '#fff'], ['Squeeze', '#9b45e0', '#fff']]; gas.visible = false; g.scene.add(gas);
const cycle = c => mod(ang.crank - FIRE[c], 720), gasM = CYL_Y.map(y => { const m = new THREE.Mesh(new THREE.CylinderGeometry(BORE / 2 - .0004, BORE / 2 - .0004, 1, 40), new THREE.MeshBasicMaterial({transparent: true, depthWrite: false})); m.position.z = -y; m.renderOrder = 2; const f = m.spark = new THREE.Mesh(new THREE.SphereGeometry(.006, 16, 10), new THREE.MeshBasicMaterial({color: new THREE.Color(8, 7, 5)})); f.position.set(0, DECK_Z + .008, -y); gas.add(m, f); return m; });
function gases() { gasM.forEach((m, k) => { const x = cycle(k + 1), t = x * rad, crown = DECK_Z - THROW - ROD + THROW * Math.cos(t) + Math.sqrt(ROD * ROD - (THROW * Math.sin(t)) ** 2), top = DECK_Z + .008; m.scale.y = top - crown; m.position.y = (top + crown) / 2; m.material.color.set(STROKE[Math.floor(x / 180)][1]); m.material.opacity = x < 180 ? .8 - x / 180 * .35 : x > 540 ? .25 + (x - 540) / 180 * .45 : .4; m.spark.visible = x > 700 || x < 20; }); }
/* the way of the power through the gearbox */
/* The automatic: blue turns with the turbine, orange are the gears that make the change, yellow goes out to the wheels, green is held or holds: brakes, bands and clutches that grip now */
const GRIP = AUTO && (AUTO.family === 'jatco' ? {direct: /^at_direct_(steels|frictions)/, odband: /^at_od_band/, rear: /^at_rear_(steels|frictions)/, front: /^at_front_(steels|frictions)/, band2: /^at_(second|band)/, low: /^at_low_(steels|frictions)/, owc: /^at_low_owc/}
  : {c0: /^at_od_clutch_(steels|frictions)/, b0: /^at_od_brake_(steels|frictions)/, c1: /^at_forward_(steels|frictions)/, c2: /^at_direct_(steels|frictions)/, b2: /^at_second_(steels|frictions)/, f1: /^at_second_owc/, b3: /^at_low_(steels|frictions)/, f2: /^at_low_owc/});
function autoTint(i) {
  const id = P[i].i, l = Auto.holds(AUTO, s.gear, AUTO.low.includes(s.sel)) || []; if (l.some(k => GRIP[k].test(id))) return 4; const a = ANIM[i]?.findLast(a => a.k === 'spin'); if (!a || !inBox(i)) return 0; const g = s.gear, n = g === 'N';
  if (/pinion/.test(id)) return n ? 0 : g === '4' ? /^at_od/.test(id) ? 1 : 0 : g === '3' ? 0 : /^at_od/.test(id) ? 0 : 1; if (a.of === 'crank') return 0; if (a.of === 'output') return n ? 0 : 3; if (a.of === 'at_in') return 2;
  if (a.of === 'at_mid') return g === '4' ? 3 : 2; if (a.of === 'at_s0') return g === '4' ? 4 : 2; if (a.of === 'at_sun') return n ? 0 : g === '2' ? 4 : g === '3' || g === '4' ? 3 : g === 'R' ? 2 : 1; if (a.of === 'at_rc') return g === '1' || g === 'R' ? 4 : 0; if (a.of === 'at_hub') return n || g === 'R' ? 0 : g === '4' ? 3 : 2; return 0;
}
function tints() {
  if (mode.auto) { for (let i = 0; i < N; i++) g.setTint(i, mode.flow && kind(i) === 'auto' ? autoTint(i) : 0); dirty = true; return; }
  const G = 'g' + (s.gear === 'R' ? 'r' : s.gear), G6 = 'op_six_gear' + (s.gear === 'R' ? '_r' : s.gear), geared = s.gear !== 'N' && s.gear !== '5';
  for (let i = 0; i < N; i++) { let t = 0; const id = P[i].i; if (mode.flow && ANIM[i]) for (const a of ANIM[i]) if (a.k === 'spin') t = id.startsWith('op_six_') ? a.of === 'six' || a.of === 'wheel' ? s.gear !== 'N' ? 3 : t : id === G6 ? 1 : id.includes('_gear') ? t : id.includes('counter') ? geared ? 4 : 0 : id.includes('idler') ? s.gear === 'R' ? 4 : 0 : (a.ratio ?? 1) === 1 ? 2 : t : a.of === 'input' ? (a.ratio ?? 1) === 1 ? 2 : (a.ratio < 0 ? s.gear !== '4' && s.gear !== 'N' : s.gear === 'R') ? 4 : 0 : a.of === G ? 1 : (a.of === 'output' || a.of === 'wheel') && s.gear !== 'N' ? 3 : t; g.setTint(i, t); } dirty = true;
}

/* ---------------------------------------------------------------- picking */
let sel = -1, down = null, dug = new Set(), lastAt = null, hover = null, wireSel = null; const tip = $('tip');
canvas.addEventListener('pointerdown', e => { down = {x: e.clientX, y: e.clientY, t: performance.now()}; fly = null; tip.hidden = true; });
canvas.addEventListener('wheel', () => { fly = null; }, {passive: true});
canvas.addEventListener('pointerup', e => {
  const d = down; down = null; if (!d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 6 || performance.now() - d.t > (soft ? 9e9 : 700) || e.button > 0) return; const r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
  if (lastAt && Math.hypot(x - lastAt[0], y - lastAt[1]) < 5 && sel >= 0) dug.add(sel); else dug.clear(); lastAt = [x, y];         // the same spot again: the piece behind it
  let i = g.pick(x, y, dug); if (i < 0 && dug.size) { dug.clear(); i = g.pick(x, y); } select(i);
});
canvas.addEventListener('pointermove', e => { hover = e.pointerType === 'mouse' && !e.buttons ? {x: e.offsetX, y: e.offsetY, t: performance.now()} : null; if (!hover) tip.hidden = true; }); canvas.addEventListener('pointerleave', () => { hover = null; tip.hidden = true; });
function hovering(now) { if (!hover || now - hover.t < 70) return; const i = g.pick(hover.x, hover.y); if (i >= 0) { tip.textContent = P[i].n; tip.style.transform = `translate(${Math.max(4, Math.min(hover.x + 14, g.w - 230))}px,${Math.max(4, hover.y - 34)}px)`; } tip.hidden = i < 0; canvas.style.cursor = i >= 0 ? 'pointer' : ''; hover = null; }

async function select(i, quiet) {
  if (i === sel || i >= 0 && never(i)) return; sel = i; const w = i < 0 || !yr.base ? [] : (P[i].w || []).filter(x => BY[x]); wireSel = w.find(x => M.present(s, BY[x]) && BY[x].type !== 'coil') || w[0] || null; marks(); panel(); treeMarks(true); cutMarks(); if (!quiet) saveUrl(true); if (i < 0) return;
  if (!loaded[i]) await getSystem(SYS[P[i].s]); if (sel !== i || g.mode[i]) return;                    // hidden: bring it to light
  if (optHides(i)) { const o = OUT.get(i); if (o[1]) o.forEach(k => { if (k in mode) mode[k] = false; }); else setOpt(o[0], true); roof(); drawCtl(); } if (v.only) change(v => v.only.add(i)); else { mode.strokes = mode.flow = false; tints(); change(v => { v.hide.delete(i); if (!shown(i)) { v.view = 'car'; if (!shown(i)) v.skin = 'solid'; } }); } marks();
}
function marks() { g.sel.fill(0); if (wireSel) { const c = new Set(circuit(wireSel).flat().map(e => e.id)); P.forEach((p, i) => { if (kind(i) === 'electric' && p.w?.some(w => c.has(w))) g.sel[i] = 2; }); } if (sel >= 0) g.sel[sel] |= 1; dirty = true; }
function saveUrl(push) { const u = new URL(location), put = (k, x) => x ? u.searchParams.set(k, x) : u.searchParams.delete(k); put('part', sel >= 0 && P[sel].i); put('view', v.view !== 'car' && v.view); if (u.href !== location.href) try { history[push ? 'pushState' : 'replaceState'](null, '', u); } catch {} }
addEventListener('popstate', () => { const q = new URLSearchParams(location.search), k = q.get('view') || 'car'; if (k in VIEWS && k !== v.view) { change(v => { v.view = k; v.only = null; }, true); home(k); } select(ID.get(q.get('part')) ?? -1, true); });

/* ---------------------------------------------------------------- the panel of a piece */
const text = yr.text;
const SURE = {measured: 'Shape: from published dimensions', photos: 'Shape: made after photos', estimate: 'Shape: an estimate'}, OPEN = {hood: 'hood', trunk: 'trunk', door_l: 'left door', door_r: 'right door', top: 'top'};
let PINS = {}, chainEls = [], chainKey = ''; fetch('pins.json?v=one-137').then(r => r.json()).then(j => { PINS = j.cars['9697']; }).catch(() => {});
async function panel() {
  const el = $('side'), i = sel; app.classList.toggle('pick', i >= 0); el.hidden = i < 0; chainEls = []; if (i < 0) { el.innerHTML = ''; if (app.dataset.tab === 'piece') tab('drive'); return; }
  const p = P[i], S = SYS[p.s], t = (await text(S.k))[p.i] || {}; if (sel !== i) return; const near = (t.with || []).map(x => ID.get(x)).filter(x => x !== undefined && x !== i && !never(x)), w = (p.w || []).filter(x => BY[x]), on = OPEN[p.r] ? p.r : ANIM[i]?.map(a => a.on).find(x => OPEN[x]);
  const act = (k, l, x = '') => `<button type="button" class="mini" data-do="${k}"${x}>${l}</button>`, h = (n, b) => b ? `<h3>${n}</h3><p>${esc(b)}</p>` : '';
  el.innerHTML = `<section class="head"><h2>${esc(p.n)}</h2><button type="button" class="x" data-do="close" aria-label="Close">×</button><p class="crumb">${esc(S.n)} › ${esc(p.g)}</p><div class="acts">${act('zoom', 'Zoom in') + act('alone', 'Alone') + act('group', 'With its group') + act('asm', 'Whole assembly') + act('cut', 'Cut') + act('hide', 'Hide') + (on ? act('open', '', ` data-on="${on}"`) : '') + (LIDS.has(i) ? act('pops', popsWord()) : '') + (hooks._.ask(p.i) ? act('explain', 'See how it works') : '')}</div></section>`
    + (t.what || t.how ? `<section>${t.what ? `<p>${esc(t.what)}</p>` : ''}${h('How it works', t.how)}${h('Wear', t.fails)}</section>` : '')
    + (w.length && !yr.base ? yr.wiring(p.i) : w.length ? `<section id="wiring"><h3>Wiring</h3>${w.length > 1 ? `<div class="links" id="wtabs">${w.map(x => `<button type="button" class="mini" data-w="${x}">${esc(BY[x].name)}</button>`).join('')}</div>` : ''}<div id="chain"></div></section>` : '')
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
    case 'asm': change(v => { v.only = new Set(asmOf(i)); }); need([...new Set(asmOf(i).map(kind))]).then(() => { place(); focus(asmOf(i)); }); break; case 'cut': cut.on = true; cutShow(v.only?.has(i) ? cutWhat() || 'group' : 'group'); break;
    case 'hide': change(v => { v.hide.add(i); v.only?.delete(i); if (v.only && !v.only.size) v.only = null; }); select(-1); break; case 'pops': pops(); break; case 'explain': hooks._.ask(P[i].i)(P[i].i); break; case 'open': want[d.on] = want[d.on] ? 0 : 1; openText(); roof(true); break;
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
    + (e0.info ? `<p style="margin-top:12px">${esc(e0.info)}</p>` : '') + (e0.est ? '<p class="muted" style="margin-top:6px">The current is an estimate.</p>' : '') + `<div class="acts"><a class="mini" href="electrical.html?part=${wireSel}">Whole wiring diagram</a>${e0.type === 'fuse' ? '<button type="button" class="mini" id="pull"></button>' : ''}</div>`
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
const groups = SYS.map(S => { const m = new Map(); for (const i of S.list) if (!never(i)) { const l = m.get(P[i].g); if (l) l.push(i); else m.set(P[i].g, [i]); } for (const l of m.values()) l.sort((a, b) => P[a].n.localeCompare(P[b].n, 'en', {numeric: true})); return m; }), open = new Set();
const HAY = P.map((p, i) => `${p.n} ${p.g} ${SYS[p.s].n} ${p.i} ${(p.w || []).map(x => BY[x]?.name || '').join(' ')}`.toLowerCase());
function tree() {
  const q = $('find').value.trim().toLowerCase(), eye = k => `<button type="button" class="eye" data-eye="${k}">Hide</button>`, row = (t, key, n) => `<div class="row"><button type="button" data-key="${key}" aria-expanded="${open.has(key)}">${esc(t)}<small>${n}</small></button>${eye(key)}</div>`, leaf = i => `<li data-i="${i}"><div class="row"><button type="button" data-go="${i}">${esc(P[i].n)}</button>${eye('i' + i)}</div></li>`;
  if (q) { const w = q.split(/\s+/), hit = P.map((p, i) => { const n = p.n.toLowerCase(); return !never(i) && w.every(x => HAY[i].includes(x)) ? [i, n.startsWith(q) ? 0 : n.includes(q) ? 1 : w.every(x => n.includes(x)) ? 2 : 3] : null; }).filter(Boolean).sort((a, b) => a[1] - b[1] || P[a[0]].n.length - P[b[0]].n.length).slice(0, 80); $('tree').innerHTML = hit.map(([i]) => `<li data-i="${i}"><div class="row"><button type="button" data-go="${i}">${esc(P[i].n)}<small>${esc(P[i].g)}</small></button></div></li>`).join('') || '<li class="muted">Nothing found</li>'; }
  else $('tree').innerHTML = SYS.map((S, k) => `<li class="s">${row(S.n, 's' + k, S.list.filter(i => !never(i)).length)}${open.has('s' + k) ? `<ul>${[...groups[k]].map(([n, l], j) => { const key = `g${k}.${j}`; return `<li>${row(n, key, l.length)}${open.has(key) ? `<ul>${l.map(leaf).join('')}</ul>` : ''}</li>`; }).join('')}</ul>` : ''}</li>`).join(''); treeMarks();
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
const AUTOS = AUTO && OPTS[0].n && !String(window.carYear?.key).endsWith('t');          // this car could be had with the automatic
const plan = {};
async function setBox(on) { if (!!mode.auto === on || on && !AUTOS) return; const b = $('boxes'); b.setAttribute('aria-busy', on); try { if (on) { await need(['auto']); if (SYS.find(x => x.k === 'auto')?.state !== 2) return; } await waysReady; plan.manual ??= ways; if (on) plan.auto ??= await yr.apart(true).then(d => new Apart(d, N)).catch(() => null); ways = on && plan.auto || plan.manual; setOpt('auto', on); Auto.words(BY, on); if (apart && ways) setApart(apart); drawCtl(); force = true; tints(); if (sel >= 0 && optHides(sel)) select(-1); roof(); show(); saveUrl(); } finally { b.removeAttribute('aria-busy'); } }
const WIN = [['open', 'Down'], ['', 'Stop'], ['close', 'Up']]; let handOn = false, handAt = 0;
$('p-drive').innerHTML = `<div><div class="nums"><div><b id="n-rpm"></b><span>rpm</span></div><div><b id="n-mph"></b><span>mph</span></div><div><b id="n-volt"></b><span>volts</span></div></div><h2>Key</h2>${seg('key', [['lock', 'Lock'], ['acc', 'Acc'], ['on', 'On'], ['start', 'Start']], 'key')}<h2>Pedals and gears</h2>${AUTOS ? `<div class="seg" role="group" id="boxes" aria-label="Gearbox"><button type="button" data-box="">Manual</button><button type="button" data-box="auto">Automatic</button></div>` : ''}${tg('t', [['clutch', 'Clutch'], ['brake', 'Brake']])}${range('throttle', 'Throttle', 0, 100)}${seg('gear', ['N', '1', '2', '3', '4', '5', '6', 'R'].map(x => [x, x]))}${AUTOS ? `<div id="selrow" hidden>${seg('sel', Auto.ranges(AUTO).map(x => [x, x]))}<div class="togs"><button type="button" class="tog" data-t="odoff">${AUTO.od === 'HOLD' ? 'Hold' : 'Overdrive off'}</button></div><p class="lab" id="atsay" role="status"></p></div>` : ''}${tg('t', [['park', 'Parking brake']])}${range('steer', 'Steering', -100, 100)}</div>
<div><h2>Motion</h2>${range('slow', 'Speed of moving parts', 0, 100)}${range('hand', 'Turn the crank by hand', -100, 100)}${range('susp', 'Wheels up and down', -100, 100)}${tg('m', [['strokes', 'Four strokes'], ['flow', 'Power flow']])}<div id="strokes" class="strokes" hidden></div><div id="flow" class="strokes" hidden></div></div>
<div><h2>Open</h2>${tg('o', [['door_l', 'Left door'], ['door_r', 'Right door'], ['hood', 'Hood'], ['trunk', 'Trunk'], ['top', 'Top down']]).replace('</div>', btns('t', [['lidsUp', 'Pop-up headlights']]).replace('<button', '<button class="tog"') + '</div>')}<p class="lab">Left window</p>${seg('winL', WIN)}<p class="lab">Right window</p>${seg('winR', WIN)}</div>
<div><h2>Lights</h2>${seg('lights', [[0, 'Off'], [1, 'Parking'], [2, 'Head']])}${tg('t', [['high', 'High beam']])}<div class="togs" id="fogsw"><button type="button" class="tog" data-t="fog">Fog lights</button></div>${seg('turn', [['left', 'Left'], ['', 'Off'], ['right', 'Right']])}${tg('t', [['hazard', 'Hazards'], ['horn', 'Horn']])}</div><div><h2>Wipers</h2>${seg('wiper', [['off', 'Off'], ['int', 'Int'], ['low', 'Low'], ['high', 'High']])}${tg('t', [['washer', 'Washer'], ['radio', 'Radio']])}</div><div><h2>Heater and A/C</h2>${seg('blower', [0, 1, 2, 3, 4].map(x => [x, x || 'Off']))}${tg('t', [['ac', 'A/C']])}${range('clt', 'Coolant', -20, 120)}</div>${OPTS.some(o => o.n && !o[3] && o[1]) ? `<div><h2>Options</h2>${tg('m', OPTS.filter(o => o.n && !o[3] && o[1]))}</div>` : ''}`;
const CT = $('p-drive'), marked = [['k', b => String(s[b.dataset.k]) === b.dataset.v], ['t', b => !!s[b.dataset.t]], ['o', b => !!want[b.dataset.o]], ['m', b => mode[b.dataset.m]]].flatMap(([k, f]) => [...CT.querySelectorAll(`[data-${k}]`)].map(b => [b, f]));
const html = (el, h) => { if (el._h !== h) el.innerHTML = el._h = h; };
function drawCtl() {
  gears(); if (box !== drawCtl.box) { drawCtl.box = box; for (const b of document.querySelectorAll('[data-k=gear][data-v="6"]')) b.style.display = box === 'six' ? '' : 'none'; const a = box === 'auto'; for (const q of CT.querySelectorAll('[data-k=gear][data-v="N"]')) q.parentNode.hidden = a; for (const q of CT.querySelectorAll('[data-t=clutch]')) q.hidden = a; if ($('selrow')) { $('selrow').hidden = !a; for (const q of $('boxes').children) q.setAttribute('aria-pressed', String((q.dataset.box === 'auto') === a)); } }
  if (s.auto) set($('atsay'), performance.now() - noticeT < 6000 && notice ? notice : s.gear === 'N' ? s.sel === 'P' ? 'Parked: a pawl locks the shaft to the wheels.' : 'Neutral' : `${s.gear === 'R' ? 'Reverse' : 'Gear ' + s.gear}${s.lag > 0 || s.change < 1 ? ', changing' : ''}. Converter ${s.lockup > .98 ? 'locked' : !s.running ? 'at rest' : `slips ${Math.round(Math.max(0, 1 - s.nt / Math.max(s.rpm, 1)) * 100)} %`}`);
  for (const [b, f] of marked) { const on = f(b); if (b._on !== on) b.setAttribute('aria-pressed', b._on = on); } const put = (k, x, t) => { const r = $('r-' + k); if (r !== document.activeElement && Math.round(r.value) !== Math.round(x)) r.value = x; set($('o-' + k), t); };
  put('throttle', s.throttle, Math.round(s.throttle) + ' %'); put('clt', s.clt, Math.round(s.clt) + ' °C'); put('steer', -want.steer * 100, ''); put('susp', want.susp_fl * 100, ''); put('slow', (Math.log10(slow) + 3) / 3 * 100, slow > .95 ? 'real' : `1 : ${Math.round(1 / slow)}`); set($('o-hand'), Math.round(mod(ang.crank, 720)) + '°'); set($('n-rpm'), String(Math.round(s.rpm / 10) * 10)); set($('n-mph'), String(Math.round(s.speed / 1.609))); set($('n-volt'), (s.v.BAT || 0).toFixed(1));
  for (const b of [$('pops'), $('side').querySelector('[data-do=pops]')]) if (b) { set(b, popsWord()); b.disabled = s.lidUp; } $('pops').setAttribute('aria-pressed', popsUp());
  $('fogsw').hidden = !mode.fogs; $('strokes').hidden = !mode.strokes; $('flow').hidden = !mode.flow; if (mode.strokes) html($('strokes'), [1, 2, 3, 4].map(c => { const [t, k, f] = STROKE[Math.floor(cycle(c) / 180)]; return `<span style="background:${k};color:${f}"><b>${c}</b>${t}</span>`; }).join(''));
  if (mode.flow) html($('flow'), (s.auto ? [['From the converter', '#1a73ff', '#fff'], ['Held, or grips', '#1f9d55', '#fff'], [s.gear === 'N' ? 'No gear' : 'Gears at work: ' + (s.gear === 'R' ? 'reverse' : s.gear), '#ff6b00', '#000'], ['To the wheels', '#ffbf00', '#000']] : [['Input', '#1a73ff', '#fff'], ['Counter', '#1f9d55', '#fff'], [s.gear === 'N' ? 'No gear' : 'Gear ' + s.gear, '#ff6b00', '#000'], ['Output', '#ffbf00', '#000']]).map(([t, k, f]) => `<span style="background:${k};color:${f}">${t}</span>`).join(''));
}
CT.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset; if ('box' in d) { setBox(d.box === 'auto'); return; }
  if (d.k === 'sel') { const t = Auto.mayShift(AUTO, s, d.v); if (t) say(t); else { s.sel = d.v; say(''); } drawCtl(); return; }
  if (s.auto && d.k === 'key' && d.v === 'start' && !s.running && !Auto.canStart(s)) say('The starter only turns with the lever in P or N.'); if (s.auto && d.k === 'key' && d.v === 'lock' && s.sel !== 'P') { say('The key only turns to LOCK with the lever in P.'); drawCtl(); return; } if (d.t) s[d.t] = !s[d.t]; if (d.o) { want[d.o] = want[d.o] ? 0 : 1; openText(); roof(true); }
  if (d.k === 'key') { if (d.v !== 'start') { latch = 0; turnKey(d.v); } else if (!s.running) { s.clutch = !s.auto; turnKey('start'); latch = s.t + 4; } } else if (d.k) { s[d.k] = d.k === 'lights' || d.k === 'blower' ? +d.v : d.v; if (d.k === 'gear') tints(); }
  if (OPTS.some(o => o[0] === d.m)) { setOpt(d.m, !mode[d.m]); if (!mode.fogs) s.fog = false; roof(); show(); } else if (d.m) { const on = !mode[d.m]; setView(d.m === 'strokes' ? 'engine' : 'gearbox'); mode[d.m] = on; if (on && d.m === 'flow' && s.gear === 'N' && !s.auto) s.gear = '1'; show(); tints(); gases(); if (on) { const t = d.m === 'strokes' ? new V3(0, .49, -.09) : new V3(0, .35, -.66); goTo(t.clone().add(new V3(1, .3, .35).multiplyScalar((d.m === 'strokes' ? 1 : 1.25) * fit())), t, 32); } } drawCtl();
});
CT.addEventListener('input', e => { const k = e.target.dataset.r, x = +e.target.value; if (k === 'throttle') s.throttle = x; if (k === 'clt') { s.clt = x; s.f1 = s.f2 = false; } if (k === 'steer') want.steer = -x / 100; if (k === 'susp') for (const q of ['fl', 'fr', 'rl', 'rr']) want['susp_' + q] = x / 100; if (k === 'slow') slow = 10 ** (x / 100 * 3 - 3); if (k === 'hand') { handOn = true; hand += (x - handAt) * 7.2; handAt = x; } });
CT.addEventListener('change', e => { if (e.target.dataset.r === 'hand') { e.target.value = 0; handAt = 0; handOn = false; } e.target.blur(); });

/* ---------------------------------------------------------------- the cut: a plane through whatever is shown; car_cut.js fills the faces */
const cut = {on: false, dir: 'x', flip: false, n: new V3(1, 0, 0), at: 0, a: 0, b: 1}, CUT = [['x', 'Side'], ['z', 'Front'], ['y', 'Top'], ['a', 'Along']], AXES = {x: new V3(1, 0, 0), y: new V3(0, 1, 0), z: new V3(0, 0, 1)};
const spinOf = i => { for (let k = 0; i >= 0 && k < 5; k++, i = RIDE[i]) { const a = ANIM[i]?.find(a => a.k === 'spin' || a.k === 'valve'); if (a) return a.ax || a.d.clone().normalize(); const l = ANIM[i]?.find(a => a.k === 'link'); if (l) return l.to.p.clone().sub(l.f.p).normalize(); } return null; };
/* a cut along the piece's own axis is worth a button only when neither side, front nor top cut contains that axis */
function ownAxis() { const a = sel >= 0 && (spinOf(sel) || (P[sel].o ? v3(P[sel].o).normalize() : null)); return a && Object.values(AXES).every(n => A(n.dot(a)) > .02) ? new V3(1, 0, 0).addScaledVector(a, -a.x).normalize() : null; }
/** Where a cut shows most: through the shafts, or through the middle of a cylinder, else through the middle. */
function bestAt() {
  if (sel >= 0 && v.only?.has(sel) && v.only.size > 1) { const m = g.mode.slice(); for (let i = 0; i < N; i++) g.mode[i] = i === sel ? 1 : 0; const q = bounds(cut.n); g.mode.set(m); const s = ANIM[sel]?.find(a => a.k === 'spin' && A(a.ax.dot(cut.n)) < .05); return s ? s.pt.dot(cut.n) + EXP[sel].dot(cut.n) : (q.a + q.b) / 2; }          // through the piece it was opened on
  const {n, a, b} = cut, m = (a + b) / 2, w = b - a, sums = new Map(); for (const i of DYN) { if (g.mode[i] !== 1) continue; for (const q of ANIM[i] || []) { let x = null, k = 0; const B = P[i].b, size = Math.hypot(B[3] - B[0], B[4] - B[1], B[5] - B[2]); if (q.k === 'spin' && A(q.ax.dot(n)) < .05) { x = q.pt.dot(n); k = size; } else if (q.k === 'piston' && A(n.z) > .9) { x = v3([0, CYL_Y[q.cyl - 1], 0]).dot(n); k = size * 2 - A(x + EXP[i].dot(n) - m); } if (x === null) continue; x += EXP[i].dot(n); if (A(x - m) > w * .3) continue; const key = Math.round(x * 500); const o = sums.get(key) || {x, k: 0}; o.k += k; sums.set(key, o); } }
  const l = [...sums.values()].sort((p, q) => q.k - p.k)[0]; return l ? l.x : m;
}
function cutBounds(keep) { const {a, b} = bounds(cut.n); cut.a = a; cut.b = b; if (!keep || cut.at <= a || cut.at >= b) cut.at = bestAt(); $('cutat').value = clamp((cut.at - a) / (b - a || 1)) * 1000; cutApply(); }
function cutApply() { const s = cut.flip ? -1 : 1; g.setCut(cut.on ? {x: cut.n.x * s, y: cut.n.y * s, z: cut.n.z * s, w: cut.at * s} : null); redraw(true); }
function cutDir(d) { const o = d === 'a' && ownAxis(); cut.dir = o ? 'a' : d === 'a' ? 'x' : d; cut.n.copy(o || AXES[cut.dir]); cutBounds(); cutMarks(); }
function cutMarks() {
  const own = ownAxis(); $('cut').setAttribute('aria-pressed', cut.on); $('cutbar').hidden = !cut.on; html($('cutdir'), CUT.filter(([k]) => k !== 'a' || own).map(([k, t]) => `<button type="button" data-v="${k}" aria-pressed="${k === cut.dir}">${t}</button>`).join('')); $('cutstraight').setAttribute('aria-pressed', cam.flat);
  $('cutwhat').hidden = sel < 0; if (sel >= 0) { const is = cutWhat(); html($('cutwhat'), [['all', 'All'], ['asm', 'Assembly'], ['group', 'Group'], ['piece', 'Piece']].map(([k, t]) => `<button type="button" data-v="${k}" aria-pressed="${k === is}">${t}</button>`).join('')); }
}
const groupOf = i => SYS[P[i].s].list.filter(j => P[j].g === P[i].g), asmOf = i => ways ? ways.assembly(i) : groupOf(i);
const sideOf = i => /_([fr]?[lr])(?:_\d+)?$/.exec(P[i].i)?.[1], sideGroup = i => { const s = sideOf(i); return s ? groupOf(i).filter(j => (sideOf(j) || s) === s) : groupOf(i); };          // the group of a piece that is there left and right: its own side
function cutWhat() { if (!v.only) return 'all'; const n = v.only.size; return n === 1 ? 'piece' : n === sideGroup(sel).length && v.only.has(sel) && sideGroup(sel).every(i => v.only.has(i)) ? 'group' : asmOf(sel).length === n ? 'asm' : ''; }
async function cutShow(k) { const i = sel, l = k === 'all' ? null : k === 'piece' ? [i] : k === 'group' ? sideGroup(i) : asmOf(i); change(v => { v.only = l && new Set(l); }); if (l) await need([...new Set(l.map(kind))]); place(); cutBounds(); l ? cam.flat ? straight() : focus(l) : cam.flat ? straight() : home(); cutMarks(); }
function setCut(on, d) { cut.on = on; if (on && small && !only && !v.only && !VIEWS[v.view][1]) need(SYS.filter(s => !s.ask || mode.auto).map(s => s.k)); if (!on && cam.flat) ctl.leaveFlat(); if (on) cutDir(d || cut.dir); else cutApply(); cutMarks(); }
/** Square to the cut, without perspective, filling the picture. Turning the view leaves it again (car_nav.js). */
function straight() {
  const s = cut.flip ? -1 : 1, n = cut.n.clone().multiplyScalar(s), b = bounds(cut.n, cut.at), c = b.c.addScaledVector(cut.n, cut.at - b.c.dot(cut.n)), yaw = Math.PI / 2, top = A(n.y) > .99, r = top ? new V3(0, 0, -1) : new V3(n.z, 0, -n.x).normalize(), u = r.clone().cross(n).multiplyScalar(-1); let w = 0, h = 0;
  for (const x of [b.lo.x, b.hi.x]) for (const y of [b.lo.y, b.hi.y]) for (const z of [b.lo.z, b.hi.z]) { const p = new V3(x, y, z).sub(c); w = Math.max(w, A(p.dot(r))); h = Math.max(h, A(p.dot(u))); }
  const T = Math.tan(16 * Math.PI / 180), [room, up] = free(), l = Math.max(h / room, w / cam.aspect) * 1.04 / T; c.addScaledVector(u, -up * T * l); goTo(c.clone().addScaledVector(n, l), c, 32, false, () => { cam.flat = true; camMoved = true; cutMarks(); }, yaw);
}
$('cut').onclick = () => setCut(!cut.on); $('cutdir').onclick = e => { const d = e.target.dataset.v; if (!d) return; const f = cam.flat; cutDir(d); if (f) straight(); }; $('cutflip').onclick = () => { cut.flip = !cut.flip; cutApply(); if (cam.flat) straight(); }; $('cutstraight').onclick = () => { if (cam.flat) { ctl.leaveFlat(); cutMarks(); } else straight(); };
$('cutat').oninput = e => { cut.at = cut.a + (cut.b - cut.a) * clamp(e.target.value / 1000, .0005, .9995); cutApply(); }; $('cutwhat').onclick = e => { const k = e.target.dataset.v; if (k) cutShow(k); }; $('whole').onclick = () => { fly = null; v.only || cut.on && cam.flat ? (cam.flat ? straight() : focus([...(v.only || [0, 1])])) : home(); };

/* ---- how it looks: paint, light */
const PAINTS_ = [['Classic Red', 'b00e15', 0, 0], ['White', 'e9eae6', 0, 0], ['Brilliant Black', '08080a', 0, 0], ['Montego Blue Mica', '14506e', .55, .1], ['Starlight Blue Mica', '141d3f', .5, .1], ['Marina Green Mica', '0d3b3a', .5, .1], ['Twilight Blue Mica', '1a2a5e', .5, .1]]; const PAINTS = yr.paints?.map(p => PAINTS_.find(q => q[0] === p[0]) || p) || PAINTS_; let paint = 0;
function drawLook() { const sg = (k, l, x) => `<div class="seg">${l.map(([a, t]) => `<button type="button" data-${k}="${a}" aria-pressed="${a === x}">${t}</button>`).join('')}</div>`; $('p-look').innerHTML = `<div><h2>Paint</h2><div class="paints">${PAINTS.map((p, k) => `<button type="button" data-p="${k}" title="${p[0]}" aria-label="${p[0]}" aria-pressed="${k === paint}" style="background:#${p[1]}"></button>`).join('')}</div><p class="muted" style="margin-top:8px">${PAINTS[paint][0]}</p></div><div><h2>Light</h2>${sg('l', [['', 'Studio'], ['1', 'Night']], g.dark ? '1' : '')}</div>`; }
$('p-look').addEventListener('click', e => { const d = e.target.closest('button')?.dataset; if (!d) return; if (d.p) { paint = +d.p; const [, hex, metal, flake] = PAINTS[paint]; g.setPaint({hex, metal, flake}); } if ('l' in d) { g.setDark(!!d.l); $('stage').style.background = d.l ? '#0d0d0d' : ''; } redraw(); drawLook(); });

/* ---------------------------------------------------------------- tabs, ECU, keys */
function tab(t) { app.dataset.tab = t; for (const b of $('tabs').children) b.setAttribute('aria-selected', b.dataset.tab === t); for (const k of ['year', 'drive', 'parts', 'look']) if ($('p-' + k)) $('p-' + k).hidden = k !== t; if (t === 'parts') { tree(); treeMarks(true); } }
$('tabs').onclick = e => { const t = e.target.dataset.tab; if (t) tab(t); };
addEventListener('keydown', e => {
  const t = e.target, typing = t.id === 'find', k = e.key.toLowerCase();
  if (k === 'c' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) { setCut(!cut.on); return; } if (k === 'escape' && hooks.active) { hooks.leave(); return; } if (k === 'escape') { if (typing && t.value) { t.value = ''; tree(); } else if (sel >= 0) select(-1); else if (v.only || v.hide.size) showAll(); else if (v.view !== 'car' || v.skin !== 'solid') { v.skin = 'solid'; setView('car'); } return; }
  if (typing || e.altKey) return; if ((e.ctrlKey || e.metaKey) && k === 'z') { e.preventDefault(); undo(); return; } if (e.ctrlKey || e.metaKey) return; const act = x => $('side').querySelector(`[data-do=${x}]`)?.click();
  if (k === '/') { e.preventDefault(); tab('parts'); $('find').focus(); } else if (k === 'f') sel >= 0 ? focus([sel]) : home(); else if (k === 'u') undo(); else if (k === 'h') act('hide'); else if (k === 'i') act('alone'); else if (k >= '1' && k <= '5' && k.length === 1) setView(Object.keys(VIEWS)[k - 1]);
  else if (t === canvas && /^arrow|^[-+=]$/.test(k)) { e.preventDefault(); fly = null; if (/arrow/.test(k)) ctl.turn({arrowleft: -.12, arrowright: .12}[k] || 0, {arrowup: -.1, arrowdown: .1}[k] || 0); else ctl.zoom(k === '-' ? .15 : -.15); }
});

/* ---------------------------------------------------------------- for other scripts: car_hooks.js says what they can do */
const INPUTS = ['key', 'keyIn', 'gear', 'sel', 'odoff', 'clutch', 'brake', 'park', 'throttle', 'lights', 'high', 'fog', 'lidsUp', 'turn', 'hazard', 'horn', 'wiper', 'washer', 'blower', 'ac', 'radio', 'winL', 'winR', 'speed', 'clt'];
let env; const hooks = makeHooks(env = {P, ID, app, cam, canvas, scene: g.scene, stage: $('stage'), mat: g.mat, goTo, focus, show: () => show(), redraw: () => redraw(true), panel: () => { if (sel >= 0) panel(); }, force: () => { force = true; }, need: l => { for (const k of new Set(l.map(i => P[i].s))) getSystem(SYS[k]); },
  tint(cols, map) { g.setTints(cols || []); if (cols) for (let i = 0; i < N; i++) g.setTint(i, map.has(i) && map.get(i) < 11 ? 5 + map.get(i) : 0); else tints(); redraw(); },
  save: () => { const o = {cut: cut.on && {dir: cut.dir, at: cut.at, flip: cut.flip}, v: {...v, hide: new Set(v.hide), only: v.only && new Set(v.only)}, mode: {...mode}, want: {...want}, apart, slow, sel, s: Object.fromEntries(INPUTS.map(k => [k, s[k]])), ang: {...ang, motor: {...ang.motor}}, eye: cam.position.clone(), to: ctl.target.clone(), fov: cam.fov}; if (cut.on) setCut(false); if (apart) setApart(0); return o; },
  restore(o) { v = o.v; Object.assign(mode, o.mode); Object.assign(want, o.want); Object.assign(s, o.s); Object.assign(ang, o.ang); slow = o.slow; setApart(o.apart); force = true; tints(); show(); if (o.cut) { cut.flip = o.cut.flip; setCut(true, o.cut.dir); cut.at = o.cut.at; cutBounds(true); } goTo(o.eye, o.to, o.fov); if (sel !== o.sel) select(o.sel); else panel(); }});

/* ---------------------------------------------------------------- the loop: draws only when something changed, then refines the picture and rests */
function resize() { const r = $('stage').getBoundingClientRect(), w = Math.max(40, Math.round(r.width)), h = Math.max(40, Math.round(r.height)); if (w === g.w && h === g.h) return; g.size(w, h, soft ? 1 : Math.min(devicePixelRatio || 1, small ? 1.75 : 2)); camMoved = true; }
let built = false; Promise.race([g.warm(), breathe(6000)]).catch(() => {}).then(() => { built = true; redraw(true); });
let last = performance.now(), uiT = 0, still = 0, more = true, chainT = 0;
function loop(now) {
  requestAnimationFrame(loop); if (!built) return; const ms = now - last, dt = Math.min(.1, ms / 1000); last = now;
  if (fly) { const f = fly; f.t = Math.min(1, f.t + dt / .7); const k = f.t * f.t * (3 - 2 * f.t), to = (a, b) => a + (b - a) * k; cam.fov = to(f.f0, f.f1); ctl.put(f.c0.clone().lerp(f.c1, k), to(f.y0, f.y1), to(f.t0, f.t1), f.l0 * Math.pow(f.l1 / f.l0, k)); camMoved = true; if (f.t === 1) { fly = null; f.after?.(); } }
  hooks._.tick(dt, now / 1000); run(dt); if (ctl.update(dt)) camMoved = true; if (camMoved) seen = null;
  shut(); if (camMoved || dirty) { camMoved = dirty = false; more = g.frame(true, ctl.target); if (!still) g.tune(ms); still = 0; } else { still++; if (more && still > (soft ? 1 : 5)) more = g.frame(false, ctl.target); hovering(now); }
  sharpen(now);
  if (now - uiT > 100) { uiT = now; drawCtl(); if (wireSel && chainEls.length) { if (now - chainT > 700) { chainT = now; if (circuit(wireSel).flat().map(e => e.id).join() !== chainKey) { drawChain(); marks(); } } liveChain(); } }
}

/* ---------------------------------------------------------------- go */
M.step(s, .05); drawLook(); { const k = Q.get('view'); if (k in VIEWS) v.view = k; } resize(); new ResizeObserver(resize).observe($('stage')); show(); home(v.view, true); drawCtl(); requestAnimationFrame(loop);
if (ID.has(Q.get('part'))) { const i = ID.get(Q.get('part')); select(i, true).then(() => focus([i])); }
/* Memory. A browser may keep a page that one has left (another model year loads the page anew), with everything the graphics card holds for it: give that back, and start afresh when somebody returns.
   And a telephone short of memory may take the picture away: start again then, but not over and over. */
let left = false; addEventListener('pagehide', e => { if (e.persisted) { left = true; g.r.forceContextLoss(); } }); addEventListener('pageshow', e => { if (e.persisted && left) location.reload(); });
canvas.addEventListener('webglcontextlost', () => { if (left) return; try { const t = +sessionStorage.getItem('car-lost') || 0; sessionStorage.setItem('car-lost', Date.now()); if (Date.now() - t > 6e4) location.reload(); } catch {} });
window.car = {hooks, setBox, AUTO: AUTOS ? AUTO : null, OPTS, mode, optHides, setOpt, cut, setCut, straight, setApart, bounds, waysReady, get ways() { return ways; }, EXP, g, P, ID, SYS, ang, C, want, select, setView, circuit, loaded, cam, ctl, get s() { return s; }, get sel() { return sel; }, get v() { return v; }, stats: () => g.stats(), idle: () => !more && sharp() && !dirty && !camMoved && !fly, moved: i => [...g.mat.slice(i * 16, i * 16 + 16)]};
yr.start({...env, car: window.car, open, groups, tab, need: l => need([...new Set(l.map(kind))]), alone: l => { putOn(l); change(v => { v.only = new Set(l); }); }, reveal: l => { putOn(l); change(v => { for (const i of l) v.hide.delete(i); if (v.only && !l.every(i => v.only.has(i))) v.only = null; }); }});
/* the outside first, then the rest, two or three files at a time; on a telephone what shows through the windows, an open door or the folded top comes before the engine bay, and the page is ready before that */
const lanes = (l, n) => Promise.all(Array.from({length: n}, async () => { for (let S; S = l.shift();) await getSystem(S); })), FIRST = ['trim', 'cabin', 'shell', 'intake', 'head', 'cooling'].map(k => SYS[sysOf(k)]).filter(Boolean);
await Promise.all(SELF.filter(S => only ? only.includes(S.k) : OUTSIDE.includes(S.k)).map(getSystem)); g.textures('car/tex/detail.webp?v=1').then(() => redraw(), () => {});
if (!only && !small) await lanes([...SELF], 3); window.car.ready = true; if (!only && small) lanes([...new Set([...FIRST, ...SELF])], 2).then(() => { window.car.whole = true; }); else window.car.whole = true;
if (!soft) setTimeout(() => g.warm(true).catch(() => {}), 2500);          // what a cut needs
if (!thrifty && !only) (async () => { for (const S of SELF) for (const f of files(S)) if (f.lh) { const u = `${f.u}.glb.gz?v=${f.h}`; if (!have.has(u)) { have.add(u); await mesh(u, {keep: true}, f.bytes).catch(() => have.delete(u)); } } })();          // the full files, packed as they are, for when one looks closer
import('./car_explain.js?v=4').then(m => m.default?.(hooks)).catch(e => console.warn('explanations', e));
