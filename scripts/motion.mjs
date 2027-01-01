/* The motion of the 3D car without a page: takes the lines "motion" to "the four strokes" out of viewer/car.js and runs them on car/parts.json, so what is measured is what the page does.
   car(folder, year) -> {P, ID, C, ang, s, hold(values), at(id, [x, y, z]), mat(id), run(seconds), belt}. Places are car coordinates (x left, y rear, z up, metres).
   test_motion.mjs uses it; node scripts/motion.mjs FOLDER YEAR OUT.json writes the matrices of every moving piece for many states of the controls. */
import {readFileSync, writeFileSync, existsSync} from 'node:fs';
const V = new URL('../viewer/', import.meta.url), J = f => JSON.parse(readFileSync(f, 'utf8'));

/* the few things of three.js that the lines use */
class Vector3 {
  constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; } set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; } copy(v) { return this.set(v.x, v.y, v.z); } clone() { return new Vector3(this.x, this.y, this.z); }
  add(v) { return this.set(this.x + v.x, this.y + v.y, this.z + v.z); } sub(v) { return this.set(this.x - v.x, this.y - v.y, this.z - v.z); } multiplyScalar(k) { return this.set(this.x * k, this.y * k, this.z * k); } divideScalar(k) { return this.multiplyScalar(1 / k); }
  dot(v) { return this.x * v.x + this.y * v.y + this.z * v.z; } length() { return Math.hypot(this.x, this.y, this.z); } normalize() { return this.divideScalar(this.length() || 1); }
  applyMatrix4({elements: e}) { const {x, y, z} = this; return this.set(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]); }
}
class Quaternion {
  constructor() { this.v = [0, 0, 0, 1]; }
  setFromUnitVectors(a, b) { let r = a.dot(b) + 1, q; if (r < 1e-12) { r = 0; q = Math.abs(a.x) > Math.abs(a.z) ? [-a.y, a.x, 0, r] : [0, -a.z, a.y, r]; } else q = [a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x, r]; const l = Math.hypot(...q); this.v = q.map(x => x / l); return this; }
}
class Matrix4 {
  constructor() { this.identity(); } identity() { this.elements = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; return this; } copy(m) { this.elements = [...m.elements]; return this; }
  set(...r) { this.elements = Array.from({length: 16}, (_, i) => r[(i % 4) * 4 + (i >> 2)]); return this; }
  static mul(a, b) { return Array.from({length: 16}, (_, i) => { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + i % 4] * b[(i >> 2) * 4 + k]; return s; }); }
  multiply(m) { this.elements = Matrix4.mul(this.elements, m.elements); return this; } premultiply(m) { this.elements = Matrix4.mul(m.elements, this.elements); return this; }
  scale(v) { for (let i = 0; i < 12; i++) this.elements[i] *= [v.x, v.y, v.z][i >> 2]; return this; }
  makeTranslation(x, y, z) { return this.set(1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z, 0, 0, 0, 1); }
  makeRotationAxis({x, y, z}, a) { const c = Math.cos(a), s = Math.sin(a), t = 1 - c; return this.set(t * x * x + c, t * x * y - s * z, t * x * z + s * y, 0, t * x * y + s * z, t * y * y + c, t * y * z - s * x, 0, t * x * z - s * y, t * y * z + s * x, t * z * z + c, 0, 0, 0, 0, 1); }
  makeRotationFromQuaternion({v: [x, y, z, w]}) { return this.set(1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 0, 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 0, 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), 0, 0, 0, 0, 1); }
}

/** The pieces of a year, put together as viewer/car_year.js does it, and the sizes of its engine. */
export function pieces(folder, year) {
  const doc = J(`${folder}/parts.json`), f = `${folder}/years.json`, e = existsSync(f) ? J(f).years[year] : null; let P = doc.parts, engine = {}; if (!e && !(year >= 1996 && year <= 1997)) throw new Error(`no ${year} in ${folder}`);
  for (const y of e ? [...[...e.over].reverse(), year] : []) { const l = J(`${folder}/y${y}/index.json`), drop = new Set(l.drop), more = new Map(l.parts.map(p => [p.i, p])), out = []; for (const p of P) if (!drop.has(p.i)) { out.push(more.get(p.i) || p); more.delete(p.i); } P = [...out, ...more.values()]; if (+y === +year) engine = l.engine; }
  return {SYS: doc.systems, P, engine};
}
export async function car(folder, year = 1996, src = readFileSync(new URL('car.js', V), 'utf8')) {
  const {SYS, P, engine} = pieces(folder, year), M = await import(new URL('electrical.js', V)), E = {crank: .345, rod: .133, deck: .5665, throw: .0425, bore: .083, final: 4.1, cyl: [-.045, .046, .137, .228], ...engine};
  const a = src.indexOf("const C = {}, ONE = 'hood"), b = src.indexOf('/* the four strokes'); if (a < 0 || b < a) throw new Error('car.js: the lines of the motion are not where they were'); const spots = new Map(), ran = [];
  const env = {THREE: {Vector3, Quaternion, Matrix4}, V3: Vector3, v3: p => new Vector3(p[0], p[2], -p[1]), A: Math.abs, clamp: (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), M, BY: M.BY, P, N: P.length, SYS, ID: new Map(P.map((p, i) => [p.i, i])), kind: i => SYS[P[i].s].k, Q: new URLSearchParams(), $: k => spots.get(k) || spots.set(k, {}).get(k), drawCtl() {}, redraw() {}, gases() {}, still: 0, mode: {}, handOn: false, NIL: new Vector3(),
    CRANK_Z: E.crank, THROW: E.throw, ROD: E.rod, FINAL: E.final, EXP: P.map(() => new Vector3()), HID: new Uint8Array(P.length), hooks: {_: {moves: new Map(), hold: null}}, g: {mode: new Uint8Array(P.length).fill(1), mat: [], runBelts(...x) { ran.push(x); }, setMatrix(i, m) { this.mat[i] = [...m.elements]; }, setGlow() {}, setBeams() {}, look() {}}, yr: {y: +year, engine: E}, dirty: false};
  const o = new Function(...Object.keys(env), src.slice(a, b) + '\nreturn {C, ang, s, run, place, matrix, turnKey, RATIO, GATE, ANIM, RIDE, DYN, MOTOR, valveLift, CTL, mode, gears, get final() { return FINAL; }};')(...Object.values(env)), {ID, g, hooks} = env, zero = () => ({crank: 0, input: 0, output: 0, wheel: 0, motor: Object.fromEntries(o.MOTOR.map(([i]) => [P[i].i, 0])), ...Object.fromEntries(o.CTL.map(k => [k, 0]))});
  const mat = id => { const e = g.mat[ID.get(id)]; if (!e) throw new Error('no piece ' + id); return e; };
  return {...o, get final() { return o.final; }, P, ID, E, rec: id => P[ID.get(id)], ran, mat, hold(v) { const z = zero(); hooks._.hold = {...z, ...v, motor: {...z.motor, ...v.motor}}; o.run(0); }, free() { hooks._.hold = null; }, at(id, [x, y, z]) { const v = new Vector3(x, z, -y).applyMatrix4({elements: mat(id)}); return [v.x, -v.z, v.y]; }};
}

if (process.argv[1]?.endsWith('motion.mjs') && !process.argv[1].includes('test_')) {
  const [, , folder, year, out] = process.argv, c = await car(folder, year), st = {zero: {}}; for (let d = 0; d <= 720; d += 10) st['crank' + d] = {crank: d}; for (const k of ['input', 'output', 'wheel']) st[k] = {[k]: 10};
  for (const k of c.CTL) for (const v of /^(steer|shift|susp)/.test(k) ? [-1, -.5, .5, 1] : [.1, .25, .5, .75, 1]) st[`${k}:${v}`] = {[k]: v}; for (const [n, [x, y]] of Object.entries(c.GATE)) st['gear' + n] = {shift_x: x, shift_y: y}; st.motor = {motor: Object.fromEntries(c.MOTOR.map(([i]) => [c.P[i].i, 10]))};
  const res = {}; for (const [k, v] of Object.entries(st)) { c.hold(v); const o = res[k] = {}; c.P.forEach((p, i) => { const m = c.mat(p.i); if (m.some((x, j) => Math.abs(x - (j % 5 ? 0 : 1)) > 1e-7)) o[i] = m.map(x => +x.toFixed(7)); }); } writeFileSync(out, JSON.stringify({parts: c.P, out: res})); console.log(year, c.P.length, 'pieces', Object.keys(res).length, 'states');
}
