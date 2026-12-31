/* The 3D picture of the "Our board" view: the board model, the lit copper and the markers. Loaded only when that view is opened.
   What to draw comes from board_flow.js; the files are the ones the 3D board viewer (index.html) uses. */
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {strength} from './board_currents.js?v=1';

const V = '?v=one-137', PRE = 'n9697_', GAP = 26;                     // mm between the copper sheets when the board is taken apart
const INK = {p: [1, .16, .08], g: [.2, .47, 1], s: [.1, .82, .3], x: [.95, .95, .95]};       // supply, ground, signal, inside a part

const LIT_VS = `
attribute vec4 a, b; attribute vec4 look; attribute float s, f;      // a, b: x, z, layer (-1: own height), height; look: width, colour, kind
uniform float layerY[4], hide[4], lift, dimIn, plane; uniform vec3 ink[4]; uniform vec2 px; uniform float below;
varying vec2 q; varying float len, rad, al; varying vec3 col;
float hy(vec4 p) { return p.z < -.5 ? p.w + lift : layerY[int(p.z + .5)] + p.w; }
void main() {
  vec3 A = vec3(a.x, hy(a), a.y), B = vec3(b.x, hy(b), b.y); int kind = int(look.z + .5); len = distance(A, B);
  vec3 d = len > 1e-4 ? (B - A) / len : vec3(1., 0., 0.), n;
  float w = look.x * (kind == 3 ? 1. : 1. + .9 * s);
  vec4 mid = projectionMatrix * modelViewMatrix * vec4((A + B) * .5, 1.); float mmpx = mid.w * px.y; rad = kind == 3 ? w : max(w, mmpx * (1.1 + 1.6 * s));
  if (kind == 4 || kind == 1) n = normalize(cross(d, normalize(cameraPosition - A))); else n = normalize(vec3(-d.z, 0., d.x));
  q = vec2(position.x < 0. ? -rad : len + rad, position.y * rad);
  vec3 P = A + d * q.x + n * q.y;
  col = ink[int(look.y + .5)]; int la = int(max(a.z, 0.) + .5);
  float show = s > 0. ? 1. : 0.; if (a.z > -.5) show *= 1. - hide[la];
  bool far = a.z > -.5 && kind != 4 && (below > .5 ? la < 3 : la > 0);
  al = (kind == 3 ? plane * (.12 + s * s) : .28 + .72 * s) * (far ? dimIn : 1.) * f; if (kind == 1 && len < .5) show = 0.;
  if (show > 0.) { gl_Position = projectionMatrix * modelViewMatrix * vec4(P, 1.); vec4 n2 = projectionMatrix * modelViewMatrix * vec4(P + normalize(cameraPosition - P) * .5, 1.); gl_Position.z = n2.z / n2.w * gl_Position.w; }      // half a millimetre in front of the board, so the board never hides it
  else gl_Position = vec4(2., 2., 2., 1.);
}`;
const LIT_FS = `
precision highp float; varying vec2 q; varying float len, rad, al; varying vec3 col;
void main() { float d = length(vec2(q.x - clamp(q.x, 0., len), q.y)) / rad; float e = fwidth(d) + .02; float m = 1. - smoothstep(1. - e, 1., d); if (m * al < .01) discard; gl_FragColor = vec4(mix(col, vec3(1.), .25 * (1. - d)), m * al); }`;
const DOT_VS = `
attribute vec3 p, d; attribute float al; uniform vec2 px; uniform float size; varying vec2 q; varying float v;
void main() {
  vec4 c = projectionMatrix * modelViewMatrix * vec4(p, 1.), e = projectionMatrix * modelViewMatrix * vec4(p + d * .5, 1.);
  vec2 t = (e.xy / e.w - c.xy / c.w) * vec2(projectionMatrix[1][1] / projectionMatrix[0][0], 1.); t = length(t) > 1e-6 ? normalize(t) : vec2(1., 0.);
  float r = max(size, c.w * px.y * 3.6); q = position.xy; vec2 o = t * q.x + vec2(-t.y, t.x) * q.y; v = al;
  vec4 n2 = projectionMatrix * modelViewMatrix * vec4(p + normalize(cameraPosition - p) * .7, 1.); c.z = n2.z / n2.w * c.w;
  c.xy += o * r * vec2(projectionMatrix[0][0], projectionMatrix[1][1]); gl_Position = al > .01 ? c : vec4(2., 2., 2., 1.);
}`;
const DOT_FS = `
precision highp float; varying vec2 q; varying float v; uniform float electron;
void main() {
  float m, k;                                                         // m: shape with its rim, k: its light inside
  if (electron > .5) { float r = length(q); m = 1. - smoothstep(.9, 1., r); k = 1. - smoothstep(.68, .78, r); if (abs(q.y) < .15 && abs(q.x) < .42) k = 0.; gl_FragColor = vec4(mix(vec3(.02, .1, .35), vec3(.72, .9, 1.), k), m * v); }
  else { float t = q.x * .9 + abs(q.y) * 1.25; float h = max(t - .78, -.75 - q.x + abs(q.y) * -.75); m = 1. - smoothstep(-.06, .02, h); k = 1. - smoothstep(-.3, -.22, h); gl_FragColor = vec4(mix(vec3(.05), vec3(1.), k), m * v); }
  if (gl_FragColor.a < .02) discard;
}`;

async function model(url) {
  const r = await fetch(url); if (!r.ok) throw new Error('model file ' + r.status); const bin = atob((await r.text()).trim()), gz = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) gz[i] = bin.charCodeAt(i);
  return new GLTFLoader().parseAsync(await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), '');
}

export class Scene3D {
  constructor(canvas, c, table, {max, reduced}) {
    Object.assign(this, {canvas, c, cu: c.cu, table, reduced, max, spread: 0, clear: true, dirty: true, solo: -1});
    const R = this.renderer = new THREE.WebGLRenderer({canvas, antialias: true, alpha: true}); R.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75)); R.outputColorSpace = THREE.SRGBColorSpace;
    const S = this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(30, 1, 2, 2500); this.ctl = new OrbitControls(this.camera, canvas); Object.assign(this.ctl, {enableDamping: !reduced, dampingFactor: .12, minDistance: 14, maxDistance: 900, zoomToCursor: true}); this.ctl.addEventListener('change', () => { this.dirty = true; }); this.ctl.addEventListener('start', () => { this.fly = null; });
    S.add(new THREE.HemisphereLight(0xffffff, 0x9a9a9a, 2.4)); const sun = new THREE.DirectionalLight(0xffffff, 1.7); sun.position.set(-40, 160, 60); S.add(sun); const low = new THREE.DirectionalLight(0xffffff, 1.2); low.position.set(30, -160, 40); S.add(low);
    this.g = new THREE.Group(); S.add(this.g); this.top = new Map(table.parts.map(p => [p.ref, p.box[4]])); this.meshes = []; this.build(); this.home('v-iso', true);
  }
  X(x) { return x / 100 - this.table.centre[0]; } Z(y) { return y / 100 - this.table.centre[1]; }
  layerY(l) { return this.spread > 0 ? (3 - l) * GAP * this.spread + 1.6 * (1 - this.spread) * (l < 2 ? 1 : 0) : this.below ? -.04 - .012 * l : 1.65 + .012 * (3 - l); }
  get lift() { return 3 * GAP * this.spread + (this.spread ? 9 * this.spread : 0); }

  async load(say) {
    const [w, h] = this.table.size, tl = new THREE.TextureLoader(), alb = await Promise.all(['top', 'bottom'].map(s => tl.loadAsync(`${PRE}${s}_albedo.webp${V}`))); this.faces = alb.map((map, i) => { map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({map, alphaTest: .5, side: i ? THREE.BackSide : THREE.FrontSide, roughness: .55, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4})); m.rotation.x = -Math.PI / 2; m.position.y = i ? -.012 : 1.612; this.g.add(m); return m; });
    this.slab = new THREE.Mesh(new THREE.BoxGeometry(w - .3, 1.56, h - .3), new THREE.MeshStandardMaterial({color: 0xb9b99a, roughness: .8})); this.slab.position.y = .8; this.g.add(this.slab); this.arrange(); say('');
    const gltf = await model(`${PRE}board.glb.gz.b64.txt${V}`); this.parts = gltf.scene; const metal = new Set(['165,163,146', '164,163,146', '198,196,160', '181,129,54']);
    gltf.scene.traverse(o => { if (!o.isMesh) return; const col = o.material.color, k = [col.r, col.g, col.b].map(v => Math.round(v * 255)); if (Math.abs(k[0] - 29) < 3 && Math.abs(k[1] - 79) < 3) { o.material = this.slab.material; this.g.remove(this.slab); this.slab = o; o.userData.board = 1; return; }
      const m = metal.has(k.join()); o.material = new THREE.MeshStandardMaterial({color: new THREE.Color().setRGB(...(m ? [.78, .78, .76] : Math.max(...k) < 40 ? [.14, .14, .15] : k.map(v => v / 255)), THREE.SRGBColorSpace), roughness: m ? .4 : .6, metalness: 0}); this.meshes.push(o); });
    this.g.add(gltf.scene); this.arrange();
  }
  async sheets() {
    if (this.cuts) return; const tl = new THREE.TextureLoader(), t = await Promise.all([1, 2, 3, 4].map(n => tl.loadAsync(`${PRE}cu${n}.webp${V}`)));
    this.cuts = t.map((map, i) => { map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(...this.table.size), new THREE.MeshBasicMaterial({map, color: 0x8f8f8f, alphaTest: .5, side: THREE.DoubleSide, transparent: true, opacity: .92})); m.rotation.x = -Math.PI / 2; m.renderOrder = 0; this.g.add(m); return m; });
  }
  arrange() {
    const off = this.spread > 0; for (const m of this.faces || []) m.visible = !off; if (this.slab) this.slab.visible = !off; (this.cuts || []).forEach((m, i) => { m.visible = off && (this.solo < 0 || this.solo === i); m.position.y = this.layerY(i) - .15; });
    if (this.parts) { this.parts.position.y = this.lift; if (this.slab?.userData.board && !off) this.slab.position.y = 0; }
    for (const m of this.meshes) { const M = m.material; m.visible = this.solo < 0 && this.partsOn !== false; if (M.transparent !== this.clear) { M.transparent = this.clear; M.needsUpdate = true; } M.opacity = this.clear ? .2 : 1; M.depthWrite = !this.clear; m.renderOrder = this.clear ? 1 : 0; }
    const u = this.u; for (let l = 0; l < 4; l++) { u.layerY.value[l] = this.layerY(l); u.hide.value[l] = off && this.solo >= 0 && this.solo !== l ? 1 : 0; } u.lift.value = this.lift; u.dimIn.value = off ? 1 : .5; u.plane.value = off ? .3 : .26; u.below.value = this.below && !off ? 1 : 0; this.dirty = true; this.moved = true; this.version = (this.version || 0) + 1;
  }

  /* one flat strip per piece of copper, all in one draw call; only its strength changes */
  build() {
    const {cu, c} = this, A = [], B = [], look = [], from = this.from = [], cls = this.cls = cu.nets.map(n => /^(GND|HTR_GND)$/.test(n.name) ? 1 : /^(\+.*|VBAT_IN|AUX_VBAT|HTR_PWR|USB_VBUS|V5_.*|WB_VDDA|BUCK_SW)$/.test(n.name) ? 0 : 2);
    const put = (a, b, w, col, kind, f) => { A.push(...a); B.push(...b); look.push(w, col, kind, 0); from.push(f); }, at = i => [this.X(cu.X[i]), this.Z(cu.Y[i]), cu.L[i], 0];
    this.net = [];
    for (let e = 0; e < cu.a.length; e++) { const k = cu.kind[e], a = cu.a[e], b = cu.b[e], n = cu.N[a]; if (k === 2) continue; if (k === 1) { put(at(a), at(b), .22, cls[n], 1, e); this.net.push(n); if (cu.L[a] === 0) { put(at(a), at(a), .28, cls[n], 0, e); this.net.push(n); } if (cu.L[b] === 3) { put(at(b), at(b), .28, cls[n], 0, e); this.net.push(n); } continue; }
      put(at(a), at(b), k === 3 ? cu.w[e] / 100 * .62 : Math.max(.13, cu.w[e] / 200), cls[n], k, e); this.net.push(n); }
    const terms = c.terms.map(t => [t.pads.reduce((s, p) => s + cu.X[p.node], 0) / t.pads.length, t.pads.reduce((s, p) => s + cu.Y[p.node], 0) / t.pads.length]); this.terms = terms; this.arc = [];
    for (const e of c.E) { if (!e.ref) continue; const h = Math.max(this.top.get(e.ref) ?? 1.7, 1.7) + .25, P = t => [this.X(terms[t][0]), this.Z(terms[t][1]), -1, h];
      if (!e.car && e.ta >= 0 && e.tb >= 0) { put(P(e.ta), P(e.tb), .12, 3, 4, -1 - e.n); this.net.push(cu.by[e.a].i); } else if (e.car) for (const t of [e.ta, e.tb]) if (t >= 0) for (const p of c.terms[t].pads) { const x = this.X(cu.X[p.node]), z = this.Z(cu.Y[p.node]); put([x, z, -1, 1.7], [x, z, -1, h + 5], .22, cls[c.terms[t].net], 4, -1 - e.n); this.net.push(c.terms[t].net); } }
    const quad = () => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; }, inst = (g, k, a, n, dyn) => { const q = new THREE.InstancedBufferAttribute(a, n); if (dyn) q.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, q); return q; };
    // drawn in this order: ground layers, ground tracks, signals, supplies, then vias and parts on top
    { const rank = k => look[4 * k + 2] === 3 ? 0 : look[4 * k + 2] === 4 ? 6 : look[4 * k + 2] === 1 ? 5 : [3, 1, 2, 4][look[4 * k + 1]], o = from.map((_, k) => k).sort((x, y) => rank(x) - rank(y) || x - y), by = (a, w) => o.flatMap(k => a.slice(w * k, w * k + w)), q = [by(A, 4), by(B, 4), by(look, 4), by(from, 1), by(this.net, 1)]; [A, B, look].forEach((a, i) => { for (let k = 0; k < a.length; k++) a[k] = q[i][k]; }); for (let k = 0; k < o.length; k++) { from[k] = q[3][k]; this.net[k] = q[4][k]; } }
    const n = from.length, g = quad(); inst(g, 'a', new Float32Array(A), 4); inst(g, 'b', new Float32Array(B), 4); inst(g, 'look', new Float32Array(look), 4); this.s = inst(g, 's', new Float32Array(n), 1, true); this.f = inst(g, 'f', new Float32Array(n).fill(1), 1, true); g.instanceCount = n;
    this.u = {layerY: {value: [0, 0, 0, 0]}, hide: {value: [0, 0, 0, 0]}, lift: {value: 0}, dimIn: {value: .5}, plane: {value: .2}, below: {value: 0}, px: {value: new THREE.Vector2(1, 1)}, ink: {value: ['p', 'g', 's', 'x'].map(k => new THREE.Vector3(...INK[k]))}};
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({vertexShader: LIT_VS, fragmentShader: LIT_FS, uniforms: this.u, transparent: true, depthWrite: false, side: THREE.DoubleSide})); m.frustumCulled = false; m.renderOrder = 3; this.g.add(m); this.lit = m;
    const d = quad(); this.dp = inst(d, 'p', new Float32Array(this.max * 3), 3, true); this.dd = inst(d, 'd', new Float32Array(this.max * 3), 3, true); this.da = inst(d, 'al', new Float32Array(this.max), 1, true); d.instanceCount = 0;
    this.du = {px: this.u.px, size: {value: .42}, electron: {value: 0}}; this.dots = new THREE.Mesh(d, new THREE.ShaderMaterial({vertexShader: DOT_VS, fragmentShader: DOT_FS, uniforms: this.du, transparent: true, depthWrite: false, side: THREE.DoubleSide})); this.dots.frustumCulled = false; this.dots.renderOrder = 5; this.g.add(this.dots);
    this.mark = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({color: 0xffffff, depthTest: false, transparent: true})); this.mark.renderOrder = 6; this.mark.frustumCulled = false; this.mark2 = new THREE.LineSegments(this.mark.geometry, new THREE.LineBasicMaterial({color: 0, depthTest: false, transparent: true, opacity: .6})); this.mark2.position.y = -.25; this.mark2.renderOrder = 6; this.mark2.frustumCulled = false; this.g.add(this.mark2, this.mark); for (const m of [this.lit, this.dots, this.mark, this.mark2]) m.layers.set(1); this.arrange();
  }
  /** I: element currents, flow: copper currents, shown(net), planes: draw the pours and layers */
  light(I, flow, shown, planes = true) {
    const s = this.s.array, {cu, from, net} = this; for (let k = 0; k < s.length; k++) { const f = from[k]; s[k] = !shown(net[k]) ? 0 : f < 0 ? strength(I[-1 - f]) : flow.done[net[k]] && (planes || cu.kind[f] !== 3) ? strength(flow.edge[f]) : 0; } this.s.needsUpdate = true; this.dirty = true;
  }
  /** nets that stay bright; null: all */
  focus(nets) { const f = this.f.array; for (let k = 0; k < f.length; k++) f[k] = !nets || nets.has(this.net[k]) ? 1 : .22; this.f.needsUpdate = true; this.bright = nets; this.dirty = true; }
  sense(x) { this.du.electron.value = x < 0 ? 1 : 0; this.dirty = true; }
  move(M) {
    const {cu, c} = this, P = this.dp.array, D = this.dd.array, A = this.da.array, pose = this.pose ||= new Float32Array(7), Y = [0, 1, 2, 3].map(l => this.layerY(l) + .12);
    for (let i = 0; i < M.n; i++) {
      const id = M.id[i], d = M.dir[i], u = M.u[i]; let x, y, z, dx, dy = 0, dz, net;
      if (M.kind[i]) { const e = c.E[id], a = d > 0 ? e.ta : e.tb, b = d > 0 ? e.tb : e.ta, h = Math.max(this.top.get(e.ref) ?? 1.7, 1.7) + .5; if (a >= 0 && b >= 0 && !e.car) { const p = this.terms[a], q = this.terms[b]; x = p[0] + (q[0] - p[0]) * u; z = p[1] + (q[1] - p[1]) * u; dx = q[0] - p[0]; dz = q[1] - p[1]; y = 1.7 + (h - 1.7) * Math.min(1, 6 * Math.min(u, 1 - u)) + this.lift; } else { const t = a >= 0 ? a : b, p = c.terms[t].pads[(i * 7) % c.terms[t].pads.length]; x = cu.X[p.node]; z = cu.Y[p.node]; dx = dz = 0; dy = a >= 0 ? 1 : -1; y = 1.7 + (h + 3) * (a >= 0 ? u : 1 - u) + this.lift; } net = a >= 0 ? c.terms[a].net : c.terms[b].net; }
      else { const p = d > 0 ? cu.a[id] : cu.b[id], q = d > 0 ? cu.b[id] : cu.a[id], w = cu.kind[id] === 3 ? cu.w[id] * .7 : 0, x0 = cu.X[p] + (cu.kind[id] === 3 ? M.jx[i] * w : 0), z0 = cu.Y[p] + (cu.kind[id] === 3 ? M.jy[i] * w : 0), x1 = cu.X[q] + (cu.kind[id] === 3 ? M.kx[i] * w : 0), z1 = cu.Y[q] + (cu.kind[id] === 3 ? M.ky[i] * w : 0), y0 = Y[cu.L[p]], y1 = Y[cu.L[q]]; x = x0 + (x1 - x0) * u; z = z0 + (z1 - z0) * u; y = y0 + (y1 - y0) * u; dx = x1 - x0; dz = z1 - z0; dy = y1 - y0; net = cu.N[p]; if (this.solo >= 0 && this.spread && cu.L[p] !== this.solo) net = -1; }
      const l = Math.hypot(dx, dy * 100, dz) || 1, t = Math.min(1, M.age[i] * 5, (M.life[i] - M.age[i]) * 5); P[3 * i] = this.X(x); P[3 * i + 1] = y; P[3 * i + 2] = this.Z(z); D[3 * i] = dx / l; D[3 * i + 1] = dy * 100 / l; D[3 * i + 2] = dz / l;
      A[i] = net < 0 ? 0 : Math.max(this.reduced ? 1 : 0, t) * (.45 + .55 * strength(M.flowOf(i))) * (this.bright && !this.bright.has(net) ? .12 : 1);
    }
    this.dots.geometry.instanceCount = M.n; for (const q of [this.dp, this.dd, this.da]) { q.clearUpdateRanges?.(); q.needsUpdate = true; } this.dirty = true;
  }
  /** Outlines: boxes given as [x0, y0, x1, y1] in 1/100 mm, with a layer or null for the top of the parts. */
  outline(list) {
    const v = []; for (const [x0, y0, x1, y1, l] of list) { const y = l === null || l === undefined ? 1.75 + this.lift : this.layerY(l) + .1, q = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([x, z]) => [this.X(x), y, this.Z(z)]); for (let i = 0; i < 4; i++) v.push(...q[i], ...q[(i + 1) % 4]); }
    this.mark.geometry.dispose(); this.mark.geometry = this.mark2.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); this.dirty = true;
  }
  /** Dashed lines in the ground layer under every track of a net: where the return of its fast edges runs. -1: none. */
  under(n) {
    const v = [], {cu} = this; this.un = n; if (n >= 0) for (let e = 0; e < cu.a.length; e++) if (cu.kind[e] === 0 && cu.N[cu.a[e]] === n) { const a = cu.a[e], b = cu.b[e], l = cu.L[a], y = this.layerY(l === 0 ? 1 : l === 3 ? 2 : l === 1 ? 2 : 1) + .05, x0 = this.X(cu.X[a]), z0 = this.Z(cu.Y[a]), dx = this.X(cu.X[b]) - x0, dz = this.Z(cu.Y[b]) - z0, L = Math.hypot(dx, dz), w = cu.w[e] / 200 + .22; if (L < .05) continue;
      for (let p = 0; p < L; p += .9) { const q = Math.min(L, p + .55) / L, r = p / L; for (const s of [-w, w]) v.push(x0 + dx * r - dz / L * s, y, z0 + dz * r + dx / L * s, x0 + dx * q - dz / L * s, y, z0 + dz * q + dx / L * s); } }
    if (!this.back2) { this.back2 = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({color: 0x9cc4ff, depthTest: false, transparent: true})); this.back2.renderOrder = 4; this.back2.frustumCulled = false; this.back2.layers.set(1); this.g.add(this.back2); } this.back2.geometry.dispose(); this.back2.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); this.dirty = true;
  }
  /* ---- camera ---- */
  size() { const r = this.canvas.parentElement.getBoundingClientRect(), w = Math.max(10, r.width), h = Math.max(10, r.height); if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.renderer.setSize(w, h, false); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); this.px(); if (this.last) this.home(this.last, true); this.dirty = true; }
  px() { const k = 2 * Math.tan(this.camera.fov * Math.PI / 360) / (this.h || 1); this.u.px.value.set(k, k); }
  look(target, dir, dist, now) { const to = {t: target.clone(), p: target.clone().addScaledVector(dir.clone().normalize(), dist)}; if (now || this.reduced) { this.ctl.target.copy(to.t); this.camera.position.copy(to.p); this.fly = null; this.ctl.update(); } else this.fly = {...to, t0: this.ctl.target.clone(), p0: this.camera.position.clone(), k: 0}; this.dirty = true; }
  home(id, now) {
    this.last = id; const off = this.spread > 0, D = {'v-top': [0, 1, .001], 'v-bot': [0, -1, .001], 'v-iso': off ? [.25, .5, 1] : [0, 1, .62]}[id] || [0, 1, .62], dir = new THREE.Vector3(...D).normalize(), t = new THREE.Vector3(0, off ? 1.5 * GAP : 0, off || id !== 'v-iso' ? 0 : 3), a = this.camera.aspect || 1, k = Math.tan(this.camera.fov * Math.PI / 360);
    const need = Math.max((off ? 205 : 172) / 2 / k * (id === 'v-iso' && !off ? .96 : 1), (off ? 185 : 160) / 2 / k / a) * 1.05; this.look(t, dir, need, now);
  }
  /** To a rectangle of the board, in 1/100 mm. */
  goto(x0, y0, x1, y1, now) { const t = new THREE.Vector3(this.X((x0 + x1) / 2), this.spread ? 1.5 * GAP : 1.6, this.Z((y0 + y1) / 2)), k = Math.tan(this.camera.fov * Math.PI / 360), w = (x1 - x0) / 100 + 14, h = (y1 - y0) / 100 + 14 + (this.spread ? 90 : 0); this.last = null; this.look(t, this.spread ? new THREE.Vector3(.25, .5, 1) : new THREE.Vector3(0, 1, .4), Math.max(h / 2 / k, w / 2 / k / this.camera.aspect), now); }
  turn(ax, ay) { const o = this.camera.position.clone().sub(this.ctl.target), s = new THREE.Spherical().setFromVector3(o); s.theta += ax; s.phi = Math.max(.02, Math.min(Math.PI - .02, s.phi + ay)); this.camera.position.copy(this.ctl.target).add(o.setFromSpherical(s)); this.fly = null; this.ctl.update(); this.dirty = true; }
  zoom(k) { this.camera.position.sub(this.ctl.target).multiplyScalar(k).add(this.ctl.target); this.fly = null; this.ctl.update(); this.dirty = true; }
  apart(on, now) { this.solo = -1; this.want = on ? 1 : 0; if (now || this.reduced) { this.spread = this.want; this.arrange(); } this.home('v-iso', now); this.dirty = true; }

  /* ---- what lies under the pointer ---- */
  ray(cx, cy) { const r = this.canvas.getBoundingClientRect(), c = new THREE.Raycaster(); c.setFromCamera(new THREE.Vector2((cx - r.left) / r.width * 2 - 1, 1 - (cy - r.top) / r.height * 2), this.camera); return c.ray; }
  hit(cx, cy, pads, live) {
    const ray = this.ray(cx, cy), off = this.spread > 0, cu = this.cu, box = new THREE.Box3(), p = new THREE.Vector3(); let part = null, far = 1e9;
    if (this.solo < 0 && this.partsOn !== false) for (const q of this.table.parts) { if (/^J[12]$/.test(q.ref)) continue; box.min.set(q.box[0], Math.min(q.box[1], 1.6) + this.lift, q.box[2]); box.max.set(q.box[3], q.box[4] + this.lift, q.box[5]); if (ray.intersectBox(box, p)) { const d = p.distanceTo(ray.origin); if (d < far) { far = d; part = q; } } }
    const at = y => { const t = (y - ray.origin.y) / ray.direction.y; return t > 0 ? [(ray.origin.x + ray.direction.x * t + this.table.centre[0]) * 100, (ray.origin.z + ray.direction.z * t + this.table.centre[1]) * 100] : null; }, down = ray.direction.y < 0;
    const mm = this.camera.position.distanceTo(this.ctl.target) * this.u.px.value.y * 100, near = Math.max(18, Math.min(120, 6 * mm)), order = down ? [0, 1, 2, 3] : [3, 2, 1, 0]; let plane = null;
    for (const l of order) { if (off && this.solo >= 0 && this.solo !== l) continue; const q = at(off ? this.layerY(l) : down ? 1.62 : 0); if (!q) continue;
      const pad = pads.find(o => (o.side === 2 || (o.side === 0 ? 0 : 3) === l) && Math.abs(o.x - q[0]) < o.hw + 8 && Math.abs(o.y - q[1]) < o.hh + 8); if (pad && (off || l === order[0])) return {pad, part};
      let best = -1, bd = near; if (!part) for (let e = 0; e < cu.a.length; e++) { const k = cu.kind[e]; if (k > 1) continue; const a = cu.a[e], b = cu.b[e]; if (k === 0 && cu.L[a] !== l || k === 1 && l !== order[0] && !off) continue; const ax = cu.X[a], ay = cu.Y[a], dx = cu.X[b] - ax, dy = cu.Y[b] - ay, L = dx * dx + dy * dy, u = L ? Math.max(0, Math.min(1, ((q[0] - ax) * dx + (q[1] - ay) * dy) / L)) : 0, w = cu.w[e] / 2; let d = Math.hypot(ax + dx * u - q[0], ay + dy * u - q[1]) - w; if (d >= near) continue; d = Math.max(0, d) + (live(e) ? 0 : 14); if (d < bd) { bd = d; best = e; } }
      if (best >= 0) return {edge: best, part: null}; if (!plane) { let bd = 1e9; for (let e = 0; e < cu.a.length; e++) if (cu.kind[e] === 3 && cu.L[cu.a[e]] === l) { const a = cu.a[e], d = Math.hypot(cu.X[a] - q[0], cu.Y[a] - q[1]); if (d < bd && d < cu.w[e]) { bd = d; plane = {edge: e}; } } }
    }
    return part ? {part} : plane;
  }
  /* The board and its parts are drawn once per camera position and kept as a picture with its depth; the currents are drawn over it.
     So a frame with moving markers and a still camera costs very little. */
  draw() {
    const R = this.renderer, cam = this.camera, s = R.getDrawingBufferSize(new THREE.Vector2()); cam.updateMatrixWorld(); const k = [...cam.matrixWorld.elements, ...cam.projectionMatrix.elements, s.x, s.y, this.version].join();
    if (!this.keep) { const mk = () => { const depth = new THREE.DepthTexture(1, 1, THREE.UnsignedIntType); return new THREE.WebGLRenderTarget(1, 1, {samples: 4, type: THREE.HalfFloatType, depthTexture: depth}); }; this.keep = mk();
      this.paste = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({uniforms: {t: {value: this.keep.texture}, z: {value: this.keep.depthTexture}}, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'varying vec2 u; uniform sampler2D t, z; void main() { gl_FragColor = texture2D(t, u); gl_FragDepth = texture2D(z, u).r;\n#include <colorspace_fragment>\n}', depthFunc: THREE.AlwaysDepth, blending: THREE.NoBlending})); this.paste.frustumCulled = false; this.paste.layers.enableAll(); this.back = new THREE.Scene(); this.back.add(this.paste); this.scene.background = new THREE.Color(0xe9e9e7); }
    if (k !== this.kept) { this.kept = k; this.keep.setSize(s.x, s.y); cam.layers.set(0); R.setRenderTarget(this.keep); R.render(this.scene, cam); R.setRenderTarget(null); this.redrawn = (this.redrawn || 0) + 1; }
    R.autoClear = false; R.clear(); R.render(this.back, cam); const bg = this.scene.background; this.scene.background = null; cam.layers.set(1); R.render(this.scene, cam); this.scene.background = bg;
  }
  frame(dt) {
    if (this.want !== undefined && this.spread !== this.want) { this.spread = Math.abs(this.want - this.spread) < .02 ? this.want : this.spread + (this.want - this.spread) * Math.min(1, dt * 7); this.arrange(); }
    if (this.fly) { const f = this.fly; f.k = Math.min(1, f.k + dt / .7); const e = 1 - Math.pow(1 - f.k, 3); this.ctl.target.lerpVectors(f.t0, f.t, e); this.camera.position.lerpVectors(f.p0, f.p, e); if (f.k >= 1) this.fly = null; this.dirty = true; }
    this.ctl.update(); const below = this.camera.position.y < 0; if (below !== !!this.below) { this.below = below; this.arrange(); }
    if (!this.dirty) { this.slow = 0; return false; } this.dirty = false;
    // a slow computer gets fewer pixels, not fewer pictures
    this.slow = (this.slow || 0) * .9 + (dt > .045 ? .1 : 0); if (this.slow > .7) { const r = this.renderer.getPixelRatio(); this.slow = 0; if (r > .8) { this.renderer.setPixelRatio(Math.max(.75, r * .75)); } }
    this.draw(); this.drawn = (this.drawn || 0) + 1; return true;
  }
}
