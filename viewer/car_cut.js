/* The cut faces of car.html. A cut opens the pieces, and where the plane goes through solid material the face is filled, piece by piece, like the hatched faces of a workshop drawing.
   How: a point on the plane is inside a closed piece when the line of sight, going on from there, leaves the piece once more than it enters it. So all pieces the plane goes through are drawn without depth,
   adding +number for a face that is left and -number for one that is entered: what remains is the number of the piece the point is in. The same is done for the half that was cut away, mirrored in the plane.
   Only what both halves agree on is filled, so a mesh with a hole in it stays unfilled there and never floods the picture. Pieces known to be open (car3d/solid.py) are only drawn as the line where the plane meets them. */
import * as THREE from 'three';
const V3 = THREE.Vector3, V4 = THREE.Vector4, W = 256, M4 = THREE.Matrix4;
const PALE = new THREE.Color(.92, .92, .92), QUAD = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const COUNT_V = `#include <common>
#include <batching_pars_vertex>
uniform sampler2D tSlot; uniform vec4 uCut; uniform float uSide; varying float vD, vS;
void main() {
#include <batching_vertex>
  vec4 wp = vec4(position, 1.);
#ifdef USE_BATCHING
  int pi = int(batchId); wp = batchingMatrix * wp; vS = texelFetch(tSlot, ivec2(pi % ${W}, pi / ${W}), 0).r;
#endif
  float d = dot(uCut.xyz, wp.xyz) - uCut.w; if (uSide > 0.) wp.xyz -= 2. * d * uCut.xyz; vD = d * uSide; gl_Position = projectionMatrix * viewMatrix * wp; }`;
const COUNT_F = 'uniform float uSide; varying float vD, vS; void main() { if (vD < 0.) discard; float s = gl_FrontFacing ? uSide : -uSide, n = floor(vS + .5); gl_FragColor = s * vec4(1., n, n * n, 0.); }';
/* The sums of both halves -> the piece: slot number (two bytes), 1 where an open sheet crosses the plane. The higher the slot the smaller the piece; where two pieces overlap (a bolt in its thread) the smaller one shows. */
const WHO_F = `varying vec2 vUv; uniform sampler2D t0, t1, o0, o1; uniform float uOpen, uSq;
vec2 who(vec3 a) {          // up to two pieces in the sum, with their sign
  a = floor(a + .5); if (a == vec3(0.)) return vec2(0.); if (a.x != 0. && a.z * a.x == a.y * a.y) return vec2(a.y / abs(a.x), 0.); if (uSq < .5) return vec2(9e5);
  if (abs(a.x) == 2.) { float s = sign(a.x), y = a.y * s, r = sqrt(max(0., 2. * a.z * s - y * y)); return floor(vec2(y + r, y - r) / 2. + .5) * s; }
  if (a.x == 0. && a.y != 0.) { float q = a.z / a.y; return floor(vec2(a.y + q, a.y - q) / 2. + .5); }
  return vec2(9e5); }
void main() { vec2 a = who(texture2D(t0, vUv).xyz), b = who(texture2D(t1, vUv).xyz); float s = 0., l = 0.;
  if (a.x == 9e5 && b.y == 0.) a = b; if (b.x == 9e5 && a.y == 0.) b = a;
  if (a.x != 9e5) { if (a.x == b.x || a.x == b.y) s = abs(a.x); if (a.y == b.x || a.y == b.y) s = max(s, abs(a.y)); }
  if (uOpen > .5) { ivec2 p = ivec2(gl_FragCoord.xy); vec3 x = texelFetch(o0, p, 0).xyz, y = texelFetch(o1, p, 0).xyz; for (int k = 0; k < 2; k++) { ivec2 q = p + (k == 0 ? ivec2(1, 0) : ivec2(0, 1)); vec3 d = x - texelFetch(o0, q, 0).xyz, e = y - texelFetch(o1, q, 0).xyz; if (abs(d.x) + abs(d.y) > .5 && distance(d, e) < .5) { l = 1.; if (s == 0. && d.x != 0.) s = floor(abs(d.y / d.x) + .5); } } }
  gl_FragColor = vec4(mod(s, 256.), floor(s / 256.), l * 255., 255.) / 255.; }`;
const FACE = `varying vec2 vUv; uniform sampler2D tWho, tFace; uniform vec4 uClip; uniform vec3 uU, uV, uQ, uZ; uniform vec2 uWpx; uniform float uFlat;
float slot(vec2 u) { vec4 t = floor(texture2D(tWho, u) * 255. + .5); return t.r + t.g * 256.; }
float deep(vec3 p) { return uFlat > .5 ? dot(uZ, p) : 1. / dot(uQ, p); }
float depth(vec3 p) { float z = -dot(uClip.xyw, p) / uClip.z; if (z < -1. || z > 1.) discard; return z * .5 + .5; }
`;
const FACE_F = FACE + `uniform sampler2D tState; uniform vec4 uTint[16]; uniform float uGap, uDim;
void main() { vec3 p = vec3(vUv * 2. - 1., 1.); float s = slot(vUv), line = texture2D(tWho, vUv).b; if (s == 0. && line == 0.) discard; gl_FragDepth = depth(p) - 2e-7;
  float e = line; for (int k = 0; k < 8; k++) { float a = float(k) * .7854; vec2 d = vec2(cos(a), sin(a)) * uWpx; if (slot(vUv + d) != s) e = max(e, k % 2 == 0 ? 1. : .8); }
  vec4 f = texelFetch(tFace, ivec2(int(s) % ${W}, int(s) / ${W}), 0); float id = floor(f.a / 16.), h = f.a - id * 16.; vec3 c = f.rgb;
  vec4 t = uTint[int(texelFetch(tState, ivec2(int(id) % ${W}, int(id) / ${W}), 0).a * 255. + .5)]; if (t.a > 0.) c = mix(c, t.rgb * 1.1 + .04, t.a);
  float w = uFlat > .5 ? 1. : dot(uQ, p), x = (dot(uU, p) + (mod(h, 2.) < .5 ? 1. : -1.) * dot(uV, p)) / w / uGap * (h < 7.5 ? 1. : 2.), g = fwidth(x), q = abs(fract(x) - .5), l = smoothstep(.5 - g * 1.6, .5 - g * .4, q) * clamp(1.5 - g * 3.2, 0., 1.);
  c *= 1. + (mod(floor(h / 2.), 4.) - 1.5) * .1; float y = dot(c, vec3(.3, .6, .1)); c = mix(c, y > .16 ? c * .42 : c * 1.5 + .12, l * .8); c = mix(c, vec3(.004), e); gl_FragColor = vec4(c * uDim, 1.); }`;
const MASK_F = FACE + 'uniform sampler2D tSel; uniform vec3 uC; uniform float uBit; void main() { float s = slot(vUv); if (s == 0.) discard; float b = floor(texelFetch(tSel, ivec2(int(s) % 256, int(s) / 256), 0).r * 255. + .5); if (mod(floor(b / uBit), 2.) < .5) discard; gl_FragColor = vec4(uC, 1.); }';
const PICK_F = FACE + `void main() { vec3 p = vec3(vUv * 2. - 1., 1.); float s = slot(vUv); if (s == 0.) discard; gl_FragDepth = depth(p); gl_FragColor = vec4(floor(texelFetch(tFace, ivec2(int(s) % ${W}, int(s) / ${W}), 0).a / 16.) + 1., deep(p), 0., 1.); }`;

export class Caps {
  constructor(g) {
    this.g = g; const {r, n} = g, gl = r.getContext(), h = Math.ceil((n + 1) / W), v = x => ({value: x}), tex = (a, t) => { const x = new THREE.DataTexture(a, W, h, THREE.RGBAFormat, t); x.needsUpdate = true; return x; };
    this.full = !!gl.getExtension('EXT_float_blend'); this.type = this.full ? THREE.FloatType : THREE.HalfFloatType; this.open = new Uint8Array(n); this.mark = new Uint8Array(n); this.scene = new THREE.Scene(); this.q = new THREE.Camera(); this.sets = {}; this.live = false; this.order = []; this.slot = new Int32Array(n);
    this.a = new Float32Array(W * h * 4); this.f = new Float32Array(W * h * 4); this.s = new Uint8Array(W * h * 4); this.tA = tex(this.a, THREE.FloatType); this.tF = tex(this.f, THREE.FloatType); this.tS = tex(this.s, THREE.UnsignedByteType);
    this.uSide = v(-1); this.mCount = new THREE.ShaderMaterial({vertexShader: COUNT_V, fragmentShader: COUNT_F, uniforms: {tSlot: v(this.tA), uCut: g.u.uCut, uSide: this.uSide}, side: THREE.DoubleSide, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor});
    const u = this.u = {tWho: v(null), tFace: v(this.tF), uClip: v(new V4()), uU: v(new V3()), uV: v(new V3()), uQ: v(new V3()), uZ: v(new V3()), uWpx: v(new THREE.Vector2()), uFlat: v(0), uGap: v(.01), uDim: v(1), tState: g.u.tState, uTint: g.u.uTint, tSel: v(this.tS), uC: v(new V3()), uBit: v(1)};
    const quad = (f, o = {}) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({vertexShader: QUAD, fragmentShader: f, uniforms: u, ...o})); m.frustumCulled = false; m.visible = false; return m; };
    this.face = quad(FACE_F); this.face.renderOrder = -.5; g.scene.add(this.face); this.pick = quad(PICK_F, {blending: THREE.NoBlending}); g.pickScene.add(this.pick); this.mask = quad(MASK_F, {depthTest: false, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending}); g.maskScene.add(this.mask);
    this.w = {t0: v(null), t1: v(null), o0: v(null), o1: v(null), uOpen: v(0), uSq: v(this.full ? 1 : 0)}; const m = quad(WHO_F, {uniforms: this.w, depthTest: false, depthWrite: false}); m.visible = true; this.whoScene = new THREE.Scene(); this.whoScene.add(m);
  }
  set(name, w, h) {
    let s = this.sets[name]; if (!s) { const t = (type, o = {}) => new THREE.WebGLRenderTarget(w, h, {type, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, ...o}); s = this.sets[name] = {w, h, t0: t(this.type), t1: t(this.type), o0: t(this.type), o1: t(this.type), who: t(THREE.UnsignedByteType)}; }
    if (s.w !== w || s.h !== h) { s.w = w; s.h = h; for (const k of ['t0', 't1', 'o0', 'o1', 'who']) s[k].setSize(w, h); } return s;
  }
  hide() { this.face.visible = this.pick.visible = this.mask.visible = false; this.live = false; }
  /** Which pieces does the plane go through? The biggest get the lowest numbers. */
  through(skip) {
    const {g, slot, mark, a, f, s} = this, {x, y, z, w} = g.u.uCut.value, {pos, ball, mode, n} = g, l = []; for (let i = 0; i < n; i++) { mark[i] = 0; if (mode[i] !== 1 || skip?.has(i)) continue; if (Math.abs(pos[i * 3] * x + pos[i * 3 + 1] * y + pos[i * 3 + 2] * z - w) < ball[i * 4 + 3]) l.push(i); }
    l.sort((p, q) => ball[q * 4 + 3] - ball[p * 4 + 3] || p - q); let any = 0; const c = new THREE.Color();
    l.forEach((i, k) => { k++; slot[i] = k; mark[i] = this.open[i] ? 2 : 1; any |= mark[i]; a[i * 4] = k; const m = g.tone[i]?.m; c.setRGB(.4, .4, .4); if (m) c.copy(m.color); c.lerp(PALE, .42); f[k * 4] = c.r; f[k * 4 + 1] = c.g; f[k * 4 + 2] = c.b; f[k * 4 + 3] = i * 16 + (g.hatch?.[i] ?? i * 7 % 13); s[k * 4] = g.sel[i]; });
    this.tA.needsUpdate = this.tF.needsUpdate = this.tS.needsUpdate = true; return any;
  }
  /** Works out for every point of a picture of w x h in which piece it is cut. */
  draw(name, w, h, skip) {
    const {g} = this, {cam, r} = g, P = g.u.uCut.value, n = new V3(P.x, P.y, P.z), eye = cam.position, e = cam.matrixWorld.elements, fwd = new V3(-e[8], -e[9], -e[10]);
    if (!g.cut || (cam.flat ? fwd.dot(n) > -1e-3 : n.dot(eye) - P.w < 1e-5)) { this.hide(); return false; } const any = this.through(skip); if (!any) { this.hide(); return false; }
    const s = this.set(name, w, h), near = cam.near, far = cam.far, cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(); if (!cam.flat) { cam.near = 2e-4; cam.far = 90; cam.updateProjectionMatrix(); } r.setClearColor(0, 0); this.calls = this.tris = 0;
    for (const [bit, x, y] of [[1, s.t0, s.t1], [2, s.o0, s.o1]]) { if (bit === 2 && !(any & 2)) continue; if (any & bit) for (const b of g.batches) { const k = b.mCap._multiDrawCount = g.fill(b.cap, b, i => this.mark[i] === bit); b.mCap.visible = k > 0; } for (const [t, side] of [[x, -1], [y, 1]]) { this.uSide.value = side; r.setRenderTarget(t); r.clear(); if (any & bit) { const c0 = r.info.render.calls, t0 = r.info.render.triangles; r.render(this.scene, cam); this.calls += r.info.render.calls - c0; this.tris += r.info.render.triangles - t0; } } }
    cam.near = near; cam.far = far; cam.updateProjectionMatrix(); const u = this.w; u.t0.value = s.t0.texture; u.t1.value = s.t1.texture; u.o0.value = s.o0.texture; u.o1.value = s.o1.texture; u.uOpen.value = any & 2 ? 1 : 0; r.setRenderTarget(s.who); r.render(this.whoScene, this.q); r.setClearColor(cc, ca);
    this.u.tWho.value = s.who.texture; this.u.uWpx.value.set(1, 1).multiplyScalar(Math.max(1, .9 * w / (g.w || w))).divide(new THREE.Vector2(w, h)); if (name === 'pick') this.u.uWpx.value.set(0, 0); this.plane(n, P.w, eye, h); this.live = true; this.face.visible = this.pick.visible = this.mask.visible = true; this.u.uDim.value = g.dark ? .4 : 1; return true;
  }
  /** What the shaders need to know about the plane, worked out here in double precision so that it holds at any zoom. */
  plane(n, w, eye, h) {
    const {g, u} = this, {cam} = g, flat = cam.flat, e = cam.matrixWorld.elements, R = new V3(e[0], e[1], e[2]), U = new V3(e[4], e[5], e[6]), F = new V3(-e[8], -e[9], -e[10]); const a = Math.abs(n.y) > .9 ? new V3(1, 0, 0) : new V3(0, 1, 0), e1 = a.cross(n).normalize(), e2 = n.clone().cross(e1);
    const half = Math.tan(cam.fov * Math.PI / 360) * cam.focus, gap = 2 ** Math.ceil(Math.log2(half * 2 / g.h * 8)), o = eye.clone().addScaledVector(F, cam.focus), snap = x => Math.round(x / gap / 4) * gap * 4, ou = snap(o.dot(e1)), ov = snap(o.dot(e2));
    const at = (X, Y) => { const v = new V3(X, Y, -1).applyMatrix4(cam.projectionMatrixInverse), d = eye.clone(), k = F.clone(); if (flat) d.addScaledVector(R, v.x).addScaledVector(U, v.y); else k.addScaledVector(R, v.x / -v.z).addScaledVector(U, v.y / -v.z); const z = (w - n.dot(d)) / n.dot(k), p = d.addScaledVector(k, z), q = flat ? 1 : 1 / z; return [(p.dot(e1) - ou) * q, (p.dot(e2) - ov) * q, q, z]; };
    const A = at(0, 0), B = at(1, 0), D = at(0, 1), row = (x, k) => x.value.set(B[k] - A[k], D[k] - A[k], A[k]); row(u.uU, 0); row(u.uV, 1); row(u.uQ, 2); row(u.uZ, 3); u.uFlat.value = flat ? 1 : 0; u.uGap.value = gap; this.n = n; this.dist = w; this.clip();
  }
  /** The plane seen through the camera as it is now (its near and far may change within one picture). */
  clip() { const {cam} = this.g; if (!this.live && !this.n) return; const m = new M4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).invert().transpose(); this.u.uClip.value.set(this.n.x, this.n.y, this.n.z, -this.dist).applyMatrix4(m); const c = this.u.uClip.value, k = Math.max(Math.abs(c.x), Math.abs(c.y), Math.abs(c.z), Math.abs(c.w)) || 1; c.divideScalar(k); }
}
