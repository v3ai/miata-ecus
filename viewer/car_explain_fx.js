/* Building blocks of the moving explanations (car_explain_run.js): things one cannot see in a real car, drawn into the 3D picture. All places are in car coordinates,
   metres: [x to the car's left, y to the rear, z up]. Every block is made once and then only set: .set(…) takes how far and how strong, never a time of its own. */
import * as THREE from 'three';
const V3 = THREE.Vector3, UP = new V3(0, 1, 0), q0 = new THREE.Quaternion(), m0 = new THREE.Matrix4(), a0 = new V3(), b0 = new V3(), c0 = new V3(), one = new V3(1, 1, 1);
export const V = p => p instanceof V3 ? p.clone() : new V3(...p), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, soft = k => (k = clamp(k), k * k * (3 - 2 * k)), part = (x, a, b) => clamp((x - a) / (b - a)), mod = (x, m) => ((x % m) + m) % m;
export const lerp3 = (a, b, k) => [0, 1, 2].map(q => mix(a[q], b[q], k)), add3 = (a, b, k = 1) => [0, 1, 2].map(q => a[q] + b[q] * k);
/** the same colour means the same thing in every explanation */
export const INK = {current: '#ff8a00', field: '#1f6fe0', spark: '#7a3cff', fuel: '#12a05c', fluid: '#e6c58a', press: '#d3221a', air: '#58a9e8', vacuum: '#2f63d8', heat: '#ff5a1f', exhaust: '#8a8a8a', oil: '#b8860b', force: '#000000', cool: '#2f8fd0', hot: '#e0452a', signal: '#ff8a00', gas: '#2fb5a8'};
const cheap = {n: 14};

/** A line with a length: at(s) is the point after s metres. */
export class Path {
  constructor(pts, smooth = 0, closed = false) {
    let l = pts.map(V); if (smooth) { const c = new THREE.CatmullRomCurve3(l, closed, 'centripetal'); l = c.getPoints(smooth); } else if (closed) l.push(l[0].clone());
    this.p = l; this.s = [0]; for (let i = 1; i < l.length; i++) this.s.push(this.s[i - 1] + l[i].distanceTo(l[i - 1])); this.len = this.s.at(-1) || 1e-9; this.closed = closed;
  }
  at(s, out = new V3(), tan) {
    s = this.closed ? mod(s, this.len) : clamp(s, 0, this.len); let a = 0, c = this.s.length - 1; while (c - a > 1) { const m = (a + c) >> 1; if (this.s[m] <= s) a = m; else c = m; }
    const k = (s - this.s[a]) / (this.s[c] - this.s[a] || 1); if (tan) tan.copy(this.p[c]).sub(this.p[a]).normalize(); return out.copy(this.p[a]).lerp(this.p[c], k);
  }
  rev() { return new Path([...this.p].reverse()); }
}
/** A winding: n turns of radius r round the line from a to b; rx, rz given: a rounded box instead of a circle. */
export function helix(a, b, r, n, {rz = r, from = 0, sq = 0, side} = {}) {
  a = V(a); b = V(b); const d = b.clone().sub(a), L = d.length(); d.normalize(); const u = side ? V(side).normalize() : new V3(Math.abs(d.x) < .9 ? 1 : 0, Math.abs(d.x) < .9 ? 0 : 1, 0); u.addScaledVector(d, -u.dot(d)).normalize(); const w = d.clone().cross(u), out = [], N = Math.max(8, Math.round(n * 28));
  for (let i = 0; i <= N; i++) { const t = i / N, q = from + t * n * Math.PI * 2, c = Math.cos(q), s = Math.sin(q), e = sq ? 1 / Math.pow(Math.pow(Math.abs(c), sq) + Math.pow(Math.abs(s), sq), 1 / sq) : 1; out.push(a.clone().addScaledVector(d, L * t).addScaledVector(u, c * r * e).addScaledVector(w, s * rz * e)); }
  return new Path(out);
}
/** One closed field line of a straight coil: through the middle from a to b, back outside at distance w. dir: which way out. */
export function loop(a, b, dir, r, w) { a = V(a); b = V(b); const d = b.clone().sub(a), L = d.length(); d.normalize(); const u = V(dir); u.addScaledVector(d, -u.dot(d)).normalize(); const P = (x, y) => a.clone().addScaledVector(d, L * x).addScaledVector(u, y); return new Path([P(.1, r), P(.5, r * .9), P(.9, r), P(1.12 + w / L * .25, w * .32), P(1.06 + w / L * .2, w * .8), P(.5, w), P(-.06 - w / L * .2, w * .8), P(-.12 - w / L * .25, w * .32)], 72, true); }

export class Fx {
  constructor(root, lite) { this.root = root; this.lite = lite; this.mats = new Map(); this.geos = []; }
  mat(color, o = {}) {
    const k = color + JSON.stringify(o); let m = this.mats.get(k); if (m) return m; const {opacity = 1, glow = 0, rough = .42, metal = 0, side = THREE.FrontSide, top = false, cut = false} = o, c = new THREE.Color(color);
    m = new THREE.MeshStandardMaterial({color: c, roughness: rough, metalness: metal, side, emissive: c, emissiveIntensity: glow, envMapIntensity: .8}); if (opacity < 1) Object.assign(m, {transparent: true, opacity, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor}); if (top) m.depthTest = false; if (cut) m.onBeforeCompile = s => { s.uniforms.uCut = this.uCut; s.vertexShader = 'varying vec3 vExW;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvExW = (modelMatrix * vec4(transformed, 1.)).xyz;'); s.fragmentShader = 'uniform vec4 uCut; varying vec3 vExW;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', 'if (dot(uCut.xyz, vExW) > uCut.w) discard;\n#include <clipping_planes_fragment>'); }; this.mats.set(k, m); return m;
  }
  own(k, m) { let n = 0; const key = k + (this.uniq = (this.uniq || 0) + 1); n = m.clone(); this.mats.set(key, n); return n; }
  put(o, order = 0) { o.renderOrder = order; o.frustumCulled = false; this.root.add(o); return o; }
  mesh(geo, mat, order) { this.geos.push(geo); return this.put(new THREE.Mesh(geo, mat), order); }
  free() { for (const m of this.mats.values()) m.dispose(); for (const g of this.geos) g.dispose(); }

  /** Beads (or arrow heads) that run along a line. set(way in metres, strength 0..1, from, to): only between from and to (shares of the line). */
  run(path, {r = .0012, gap = r * 6, color = INK.current, arrow = false, glow = .55, order = 0, top = false} = {}) {
    if (!(path instanceof Path)) path = new Path(path); const n = Math.max(1, Math.min(420, Math.round(path.len / gap))), g = arrow ? new THREE.ConeGeometry(r, r * 2.6, 10) : new THREE.SphereGeometry(r, this.lite ? 8 : 12, this.lite ? 6 : 9), o = new THREE.InstancedMesh(g, this.mat(color, {glow, top}), n); this.geos.push(g); this.put(o, order || (top ? 9 : 0)); const step = path.len / n;
    const set = (way, on = 1, from = 0, to = 1) => { on = clamp(on); o.visible = on > .02; if (!o.visible) return; const s = Math.cbrt(on); for (let i = 0; i < n; i++) { const d = mod(i * step + way, path.len), x = d / path.len; path.at(d, a0, b0); q0.setFromUnitVectors(UP, b0); const e = x < from || x > to ? 0 : path.closed ? 1 : Math.min(1, Math.min(x - from, to - x) * path.len / (r * 2) + .15); o.setMatrixAt(i, m0.compose(a0, q0, c0.setScalar(Math.max(1e-5, s * e)))); } o.instanceMatrix.needsUpdate = true; };
    set(0, 0); return {set, path, o};
  }
  /** Field lines: closed lines with arrow heads. set(way, strength). */
  field(paths, {r = .0005, color = INK.field, gap, head = r * 3.4} = {}) {
    const m = this.own('field', this.mat(color, {opacity: .8, glow: .5})), lines = paths.map(p => this.mesh(new THREE.TubeGeometry(curve(p), Math.min(160, p.p.length * 2), r, 6, p.closed), m, 6)), heads = paths.map(p => this.run(p, {r: head, gap: gap || p.len / 4, color, arrow: true, order: 6}));
    return {set(way, on = 1) { on = clamp(on); m.opacity = .85 * on; for (const l of lines) l.visible = on > .02; heads.forEach(h => h.set(way, on)); }};
  }
  /** A pipe's content. set(front in metres or null = full, colour behind the front 0..1, colour ahead 0..1): 0 = colour a, 1 = colour b. */
  fill(path, r, {a = INK.fluid, b = INK.press, order = 2, sides = 12, opacity = 1} = {}) {
    if (!(path instanceof Path)) path = new Path(path); const N = Math.min(400, Math.max(4, path.p.length * 2)), g = new THREE.TubeGeometry(curve(path), N, r, sides, false), s = new Float32Array(g.attributes.position.count), w = sides + 1; for (let i = 0; i < s.length; i++) s[i] = Math.floor(i / w) / N * path.len; g.setAttribute('way', new THREE.BufferAttribute(s, 1));
    const u = {uA: {value: new THREE.Color(a)}, uB: {value: new THREE.Color(b)}, uF: {value: 1e3}, uP: {value: 0}, uQ: {value: 0}, uO: {value: opacity}, uW: {value: Math.min(path.len * .06, .03)}, uS: {value: 0}, uK: {value: 0}, uG: {value: Math.max(r * 7, .012)}};
    const m = new THREE.ShaderMaterial({uniforms: u, transparent: opacity < 1, depthWrite: opacity >= 1, side: opacity < 1 ? THREE.FrontSide : THREE.DoubleSide, vertexShader: 'attribute float way; varying float vW; varying vec3 vN, vV; void main() { vW = way; vN = normalMatrix * normal; vec4 p = modelViewMatrix * vec4(position, 1.); vV = -p.xyz; gl_Position = projectionMatrix * p; }',
      fragmentShader: 'uniform vec3 uA, uB; uniform float uF, uP, uQ, uO, uW, uS, uK, uG; varying float vW; varying vec3 vN, vV; void main() { float n = abs(dot(normalize(vN), normalize(vV))), k = mix(uQ, uP, 1. - smoothstep(uF - uW, uF + uW, vW)); float d = abs(fract((vW - uS) / uG) - .5) * 2.; vec3 c = mix(uA, uB, clamp(k, 0., 1.)) * (.42 + .66 * n) * (1. - uK * .45 * smoothstep(.72, .8, d)); gl_FragColor = vec4(c, uO); }'});
    this.mats.set('fill' + (this.uniq = (this.uniq || 0) + 1), m); const o = this.mesh(g, m, opacity < 1 ? 4 : order);
    return {o, path, set(front, p = 1, q = 0, flow = 0, marks = 0) { u.uF.value = front ?? 1e3; u.uP.value = p; u.uQ.value = q; u.uS.value = flow; u.uK.value = marks; }};
  }
  /** Many small balls. set(i => [x, y, z, size 0..1] or null). */
  dots(n, r, color, {order = 0, glow = .35, opacity = 1, fine = false} = {}) { const g = new THREE.SphereGeometry(r, fine ? 22 : this.lite ? 6 : 10, fine ? 14 : this.lite ? 5 : 8), o = new THREE.InstancedMesh(g, this.mat(color, {glow, opacity}), n); this.geos.push(g); this.put(o, order || (opacity < 1 ? 5 : 0)); return {o, n, set(f, on = true) { o.visible = !!on; if (!on) return; q0.identity(); for (let i = 0; i < n; i++) { const p = f(i); if (p) m0.compose(a0.set(p[0], p[1], p[2]), q0, c0.setScalar(Math.max(1e-5, p[3] ?? 1))); else m0.makeScale(0, 0, 0); o.setMatrixAt(i, m0); } o.instanceMatrix.needsUpdate = true; }}; }
  /** A spray cone from a point. set(time running, strength 0..1, from, to): droplets between from and to (shares of its length). */
  spray(at, dir, len, half, {color = INK.fuel, n = 130, r = len * .011} = {}) {
    const p = V(at), d = V(dir).normalize(), u = new V3(Math.abs(d.x) < .8 ? 1 : 0, Math.abs(d.x) < .8 ? 0 : 1, 0).cross(d).normalize(), w = d.clone().cross(u), k = this.dots(this.lite ? n * .5 | 0 : n, r, color), m = this.own('mist', this.mat(color, {opacity: .16, glow: .6, side: THREE.DoubleSide})), g = new THREE.ConeGeometry(Math.tan(half) * len, len, 32, 1, true); g.translate(0, -len / 2, 0); const cone = this.mesh(g, m, 5); cone.position.copy(p); cone.quaternion.setFromUnitVectors(new V3(0, -1, 0), d);
    return {set(t, on, from = 0, to = 1) { on = clamp(on); k.set(i => { const x = mod(i * .6180339 + t, 1); if (x < from || x > to) return null; const a = i * 3.58041, h = Math.sqrt(mod(i * .7548777, 1)) * Math.tan(half) * x * len, c = Math.cos(a) * h, s = Math.sin(a) * h; return [p.x + d.x * x * len + u.x * c + w.x * s, p.y + d.y * x * len + u.y * c + w.y * s, p.z + d.z * x * len + u.z * c + w.z * s, on * (.55 + .6 * x)]; }, on > .02); cone.visible = on > .02 && to > .9 && from < .1; m.opacity = .16 * on; }};
  }
  /** A spark between two points: a jagged bright line in a coloured glow. set(on 0..1, seed). */
  spark(a, b, r = .0004, {size = .95, top = false} = {}) {
    a = V(a); b = V(b); const N = 7, L = a.distanceTo(b), core = this.mat('#ffffff', {glow: 6, top}), halo = this.own('halo', this.mat(INK.spark, {opacity: .55, glow: 2.2, top})), g = new THREE.CylinderGeometry(1, 1, 1, 8), segs = []; this.geos.push(g); for (let i = 0; i < N; i++) segs.push([this.put(new THREE.Mesh(g, core), top ? 9 : 7), this.put(new THREE.Mesh(g, halo), top ? 8 : 6)]); const ball = this.mesh(new THREE.SphereGeometry(L * size, 20, 14), this.own('ball', this.mat(INK.spark, {opacity: .26, glow: 2, top})), top ? 7 : 5); ball.position.copy(a).lerp(b, .5);
    const rnd = k => mod(Math.sin(k * 127.1) * 43758.5453, 1) - .5;
    return {set(on, seed = 0) { on = clamp(on); ball.visible = on > .03; ball.scale.setScalar(.6 + .5 * on); let p = a.clone(); segs.forEach(([c, h], i) => { c.visible = h.visible = on > .03; if (!c.visible) return; const k = (i + 1) / N, n = b0.copy(a).lerp(b, k); if (i < N - 1) n.add(c0.set(rnd(seed * 7 + i), rnd(seed * 11 + i + 9), rnd(seed * 13 + i + 5)).multiplyScalar(L * .28)); const d = n.clone().sub(p), l = d.length() || 1e-6; for (const [o, w] of [[c, r], [h, r * 3.2]]) { o.position.copy(p).addScaledVector(d, .5); o.quaternion.setFromUnitVectors(UP, d.clone().divideScalar(l)); o.scale.set(w * on, l * 1.08, w * on); } p = n.clone(); }); }};
  }
  /** A thick arrow: a push or a movement. set(from, to, on). */
  arrow(r = .004, color = INK.force, {top = false, order = 8} = {}) { const m = this.mat(color, {rough: .8, top}), a = this.mesh(new THREE.CylinderGeometry(1, 1, 1, 16), m, order), b = this.mesh(new THREE.ConeGeometry(1, 1, 20), m, order); a.visible = b.visible = false; return {set(from, to, on = 1) { const p = V(from), d = V(to).sub(p), l = d.length(); a.visible = b.visible = on > .02 && l > 1e-5; if (!a.visible) return; d.divideScalar(l); const k = r * Math.cbrt(clamp(on)), h = Math.min(k * 3.4, l * .7); a.quaternion.setFromUnitVectors(UP, d); b.quaternion.copy(a.quaternion); a.scale.set(k, Math.max(1e-5, l - h), k); a.position.copy(p).addScaledVector(d, (l - h) / 2); b.scale.set(k * 2.1, h, k * 2.1); b.position.copy(p).addScaledVector(d, l - h / 2); }}; }
  /** A turned body: profile [[along, radius], …] round the line through at along dir. */
  lathe(profile, at, dir, color, o = {}) { const g = new THREE.LatheGeometry(profile.map(([z, r]) => new THREE.Vector2(Math.max(0, r), z)), o.sides || 48), m = this.mesh(g, this.mat(color, {side: THREE.DoubleSide, ...o}), o.order ?? (o.opacity < 1 ? 4 : 0)); m.position.copy(V(at)); m.quaternion.setFromUnitVectors(UP, V(dir).normalize()); return m; }
  tube(path, r, color, o = {}) { if (!(path instanceof Path)) path = new Path(path, o.smooth || 0); return this.mesh(new THREE.TubeGeometry(curve(path), Math.min(400, Math.max(2, path.p.length * 2)), r, o.sides || 12, path.closed), this.mat(color, o), o.order ?? (o.opacity < 1 ? 4 : 0)); }
  box(at, size, color, o = {}) { const m = this.mesh(new THREE.BoxGeometry(...size), this.mat(color, o), o.order ?? (o.opacity < 1 ? 4 : 0)); m.position.copy(V(at)); return m; }
  ball(at, r, color, o = {}) { const m = this.mesh(new THREE.SphereGeometry(r, 24, 16), this.mat(color, o), o.order ?? 0); m.position.copy(V(at)); return m; }
  /** Gas in a round room (a cylinder, a can): set(from, to, colour, opacity). */
  gas(axis, r) { const m = this.own('gas', this.mat('#ffffff', {opacity: .4, glow: .5})), o = this.mesh(new THREE.CylinderGeometry(r, r, 1, 40), m, 4), d = V(axis).normalize(); o.quaternion.setFromUnitVectors(UP, d); return {o, set(from, to, color, op = .4) { const p = V(from), l = p.distanceTo(V(to)); o.visible = op > .01 && l > 1e-5; if (!o.visible) return; o.position.copy(p.lerp(V(to), .5)); o.scale.set(1, l, 1); m.color.set(color); m.emissive.set(color); m.opacity = op; }}; }
}
function curve(p) { const c = new THREE.Curve(); c.getPoint = (t, o = new V3()) => p.at(t * p.len, o); c.getPointAt = c.getPoint; c.getTangent = (t, o = new V3()) => { const e = p.len * .002, a = p.closed ? t * p.len - e : Math.max(0, t * p.len - e), b = p.closed ? t * p.len + e : Math.min(p.len, t * p.len + e); return o.copy(p.at(b, new V3())).sub(p.at(a, new V3())).normalize(); }; c.getTangentAt = c.getTangent; return c; }

/** Clearer glass than the page's: nearly nothing where one looks through it, a dark line where it turns away. A tint set for the piece colours it. */
export function glass(old) {
  return new THREE.ShaderMaterial({side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: {...old.uniforms, uTint: old.tint, uFade: {value: 1}, uEdge: {value: 1}, uOn: {value: 0}},
    vertexShader: old.vertexShader.replace('#include <common>', '#include <common>\nuniform sampler2D tState; varying vec4 vSt;').replace('void main() {', 'void main() {\n#ifdef USE_BATCHING\n  { int pi = int(batchId); vSt = texelFetch(tState, ivec2(pi % 256, pi / 256), 0); }\n#endif'),
    fragmentShader: `uniform vec4 uTint[16]; uniform float uFade, uEdge, uOn; uniform vec4 uCut; varying vec3 vWP, vN, vV; varying float vId; varying vec4 vSt;
      void main() { if (uOn > .5 && dot(uCut.xyz, vWP) > uCut.w) discard; float n = abs(dot(normalize(vN), normalize(vV))), f = 1. - n; vec4 t = uTint[int(vSt.a * 255. + .5)]; float e = smoothstep(.74, .97, f) * uEdge, a = .022 + .10 * f * f + .62 * e; vec3 c = mix(vec3(.36, .50, .60), vec3(.05, .09, .13), e); if (t.a > 0.) { c = mix(c, t.rgb, t.a); a = max(a, t.a * (.18 + .5 * f)); } a *= uFade; gl_FragColor = vec4(c * a, a); }`});
}

/* ---- the engine's motion, as the page moves it (car3d/hard.py) */
const YE = globalThis.window?.carYear?.engine || {};          // of the year that is shown: car_year.js
export const CYL_Y = YE.cyl || [-.045, .046, .137, .228], FIRE = {1: 0, 3: 180, 4: 360, 2: 540}, STROKE = [['Power', '#ff5a1f'], ['Exhaust', '#8a8a8a'], ['Intake', '#2f7dff'], ['Compression', '#e0a11a']], phase = (c, deg) => mod(deg - FIRE[c], 720);
const THROW = YE.throw || .0425, ROD = YE.rod || .133, CRANK_Z = .345; export const DECK = YE.deck || .5665, BORE = YE.bore || .083;
/** Height of a piston's crown at this crank angle. */
export const crown = (c, deg) => { const t = phase(c, deg) * Math.PI / 180; return DECK - THROW - ROD + THROW * Math.cos(t) + Math.sqrt(ROD * ROD - (THROW * Math.sin(t)) ** 2); };
/** The gas in one cylinder in the colour of its stroke. */
export function cylinder(fx, c, y = CYL_Y[c - 1]) { const g = fx.gas([0, 0, 1], BORE / 2 - .0008), top = DECK + .008; return {set(deg, on = 1, burn = 1) { const p = phase(c, deg), k = Math.floor(p / 180); g.set([0, y, crown(c, deg)], [0, y, top], k === 0 && !burn ? STROKE[3][1] : STROKE[k][1], on * (k === 0 ? .85 - p / 180 * .4 : k === 3 ? .25 + (p - 540) / 180 * .4 : .34)); return STROKE[k][0]; }}; }

/** Several pipes one after the other, filled from the first on: list of [path, starts here]. set(front in metres, pressure 0..1, rest, flow). */
export function chain(fx, list, r, o) { let from = 0; const l = list.filter(x => x[0]).map(([p, at, back]) => { if (at) { const q = V(at); if (p.p[0].distanceTo(q) > p.p.at(-1).distanceTo(q)) p = p.rev(); } const f = fx.fill(p, r, o), s = back ?? from; from = s + p.len; return [f, s]; }); return {len: from, l, set(front, p = 1, q = 0, flow = 0, marks = 0) { for (const [f, s] of l) f.set(front === null ? null : front - s, p, q, flow - s, marks); }, show(on) { for (const [f] of l) f.o.visible = on; }}; }
/** The user's push: up, held, let go. */
export const press = (a = .12, b = .45, c = .85, d = .99) => u => soft(part(u, a, b)) * (1 - soft(part(u, c, d)));
