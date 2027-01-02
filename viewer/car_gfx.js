/* Drawing for car.html. Thousands of pieces are kept in few draw calls: every system's pieces of one material share one buffer, each vertex
   knows its piece, and a small texture holds where each piece is (matrix) and how it glows. three.js calls that a batched mesh; the buffers and
   the lists of pieces to draw are made here. A still picture is refined over some frames: smooth edges, soft shadows, light from the whole sky. */
import * as THREE from 'three';
import {Caps} from './car_cut.js?v=1';

/* A piece's number comes with the direction, as its fourth part: 8 bytes a point. (A list of its own with 2 bytes a point is something Metal, on every iPhone and Mac, cannot read: Safari would make a second copy.) */
THREE.ShaderChunk.batching_pars_vertex = THREE.ShaderChunk.batching_pars_vertex.replace('attribute float batchId;', 'attribute vec2 numbered;\n#define batchId floor(numbered.y * 32767. + .5)');

const W = 256;                                                   // width of the per-piece textures
const V3 = THREE.Vector3, tmpM = new THREE.Matrix4();
/* surface texture by material name: [name, tile in car/tex/detail.webp, its size in metres, relief, change of gloss, change of colour] (car3d/textures.py) */
const LAYERS = 10, DETAIL = [
  [/^(cast_|exhaust|friction)/, 0, .035, .38, .25, .2], [/^(mach_alu|steel|zinc|brass|copper|spring|black_paint)/, 1, .07, .1, .4, .05], [/plastic(?!_gloss)/, 2, .03, .24, .2, .06], [/^(vinyl|leather)/, 3, .045, .5, .3, .12],
  [/^cloth/, 4, .05, .6, .1, .3], [/^carpet/, 5, .06, 1, 0, .6], [/^(rubber|tyre|hose|gasket|underseal|primer)/, 6, .06, .3, .2, .12], [/^soft_top/, 7, .07, .5, .1, .25], [/^paint$/, 8, .016, 0, 0, 0],
];
const TINT = [[0, 0, 0, 0], [1, .15, 0, .82], [.01, .17, 1, .75], [1, .5, 0, .8], [0, .34, .07, .8]];     // marks on pieces: the way of the power through the gearbox

const PARS_V = `
uniform sampler2D tState; varying vec4 vSt; varying vec3 vOP, vON, vWP; varying mat3 vO2V;`;
const MAIN_V = `
#ifdef USE_BATCHING
  { int pi = int(batchId); vSt = texelFetch(tState, ivec2(pi % ${W}, pi / ${W}), 0); vOP = position; vON = normal; vO2V = mat3(viewMatrix) * mat3(batchingMatrix); vWP = (batchingMatrix * vec4(position, 1.)).xyz; }
#endif`;
/* the weight of the car on the tyres: what would be below the ground is pressed flat, the lowest 5 cm bulge outwards by up to 4 mm. After spin and springs, so that it stays below while the wheel turns. */
const TYRE_V = `
#if defined(USE_BATCHING) && defined(TYRE)
  if (uGround > .5) { vec4 w3 = batchingMatrix * vec4(transformed, 1.); if (w3.y < .05 && w3.y > -.03) { float h3 = max(w3.y, 0.) / .05, x3 = abs(w3.x) - uTyre; w3.x += sign(w3.x) * clamp(x3 / .07, -1., 1.) * .016 * h3 * (1. - h3); w3.y = max(w3.y, .0004); vWP = w3.xyz; mvPosition = viewMatrix * w3; gl_Position = projectionMatrix * mvPosition; } }
#endif`;
const CUT = `
#ifdef CUT
  if (dot(uCut.xyz, vWP) > uCut.w) discard;
#endif
`;
const PARS_F = `
uniform mediump sampler2DArray tDetail; uniform vec4 uDet, uCut; uniform float uFacet, uLayer, uRib, uFlake, uEnvD, uSmudge, uGlass; uniform vec3 uSel, uGlow; uniform vec4 uTint[16];
varying vec4 vSt; varying vec3 vOP, vON, vWP; varying mat3 vO2V;`;
const DETAIL_F = `
{ vec3 w3 = pow(abs(vON), vec3(5.)); w3 /= w3.x + w3.y + w3.z + 1e-5;
  if (uDet.y + uDet.z + uDet.w > 0.) { vec3 p3 = vOP / uDet.x;
    vec3 sx = texture(tDetail, vec3(p3.zy, uLayer)).xyz * 2. - 1., sy = texture(tDetail, vec3(p3.xz, uLayer)).xyz * 2. - 1., sz = texture(tDetail, vec3(p3.xy, uLayer)).xyz * 2. - 1.;
    float h3 = sx.z * w3.x + sy.z * w3.y + sz.z * w3.z; vec3 d3 = vec3(0., sx.y, sx.x) * w3.x + vec3(sy.x, 0., sy.y) * w3.y + vec3(sz.xy, 0.) * w3.z;
    normal = normalize(normal + vO2V * d3 * uDet.y); roughnessFactor = clamp(roughnessFactor * (1. - h3 * uDet.z), .03, 1.); diffuseColor.rgb *= max(0., 1. + h3 * uDet.w * 2.); }
  if (uRib > 0.) { bool z3 = w3.z > w3.y || w3.x > .6; float q3 = (z3 ? vOP.y : vOP.z) / uRib * 6.28318, k3 = clamp(1.4 - fwidth(q3) * .7, 0., 1.), c3 = cos(q3); normal = normalize(normal + vO2V * (z3 ? vec3(0., 1., 0.) : vec3(0., 0., 1.)) * sin(q3) * .45 * k3); diffuseColor.rgb *= 1. + (c3 * .5 - .1) * .7 * k3; }          // ribs across, left to right
  vec2 u3 = w3.x > .5 ? vOP.zy : w3.y > .5 ? vOP.xz : vOP.xy;
  if (uSmudge > 0.) { float s3 = texture(tDetail, vec3(u3 / .55, 9.)).z * 2. - 1.; roughnessFactor = clamp(roughnessFactor + s3 * uSmudge, .03, 1.); diffuseColor.rgb *= 1. + s3 * uSmudge * .5; }
  if (uFlake > 0.) { vec3 f3 = texture(tDetail, vec3(u3 / uDet.x, 8.)).xyz * 2. - 1.; normal = normalize(normal + f3 * uFlake); } }
{ float b3 = vSt.b * 255., f3 = uFacet > .5 ? .25 + 1.5 * pow(abs(dot(normalize(normal), normalize(vViewPosition))), 6.) : 1.; totalEmissiveRadiance += uGlow * dot(vSt.rg, uSel.xy) + f3 * uSel.z * (b3 > 127.5 ? vec3(5., 1.5, .05) * (b3 - 128.) / 127. : uGlow * b3 / 127.); }          // behind clear glass: a white bulb, or an amber one`;
const OUT_F = `
#ifdef CUT
  if (uGlass < .5) { if (!gl_FrontFacing) outgoingLight = mix(diffuse, vec3(.9), .28) * .62 + .02; float d3 = uCut.w - dot(uCut.xyz, vWP), g3 = fwidth(d3); outgoingLight = mix(vec3(.004), outgoingLight, clamp(d3 / max(g3, 1e-9) - .6, 0., 1.)); }
#endif
{ vec4 t3 = uTint[int(vSt.a * 255. + .5)]; if (t3.a > 0.) { float n3 = abs(dot(normal, normalize(vViewPosition))); outgoingLight = mix(outgoingLight, t3.rgb * (.35 + .75 * n3), t3.a); diffuseColor.a = max(diffuseColor.a, t3.a); } }
#include <opaque_fragment>
if (uGlass > .5) { float a3 = diffuseColor.a; vec3 spec = totalSpecular * (uGlass > 2.5 ? .12 : 1.) + totalEmissiveRadiance; gl_FragColor = vec4((uGlass > 1.5 ? vec3(0.) : totalDiffuse * a3) + spec, clamp(a3 + max(spec.r, max(spec.g, spec.b)) * .25, 0., 1.)); }`;

// the sky lamp (second light) stands in for the environment's soft light only: its mirror images are in the environment map already
const LIGHTS_F = THREE.ShaderChunk.lights_fragment_begin.replace(/(getDirectionalLightInfo\([\s\S]*?)(RE_Direct\([^;]*;)/, `$1
  { vec3 ds3 = reflectedLight.directSpecular;
    #ifdef USE_CLEARCOAT
      vec3 cs3 = clearcoatSpecularDirect;
    #endif
    $2
    #if UNROLLED_LOOP_INDEX == 1
      reflectedLight.directSpecular = ds3;
      #ifdef USE_CLEARCOAT
        clearcoatSpecularDirect = cs3;
      #endif
    #endif
  }`);
const QUAD_V = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const AO_F = `varying vec2 vUv; uniform sampler2D tDepth; uniform vec2 uP, uPx, uC; uniform float uSeed, uR, uFlat;
float Z(vec2 u) { float d = texture2D(tDepth, u).x; if (uFlat > .5) return uC.x + d * (uC.y - uC.x); return uC.x * uC.y / (uC.y - d * (uC.y - uC.x)); }
vec3 P(vec2 u) { float z = Z(u); return vec3((u * 2. - 1.) * (uFlat > .5 ? 1. : z) / uP, -z); }
void main() {
  float d0 = texture2D(tDepth, vUv).x; if (d0 >= .99999) { gl_FragColor = vec4(1.); return; }
  vec3 c = P(vUv), r = P(vUv + vec2(uPx.x, 0.)) - c, l = c - P(vUv - vec2(uPx.x, 0.)), t = P(vUv + vec2(0., uPx.y)) - c, b = c - P(vUv - vec2(0., uPx.y));
  vec3 n = normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(t.z) < abs(b.z) ? t : b)); if (uFlat > .5 ? n.z < 0. : dot(n, c) > 0.) n = -n;
  float rad = clamp(uR * uP.y * .5 / (uFlat > .5 ? 1. : -c.z), 3. * uPx.y, .25), a = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy + uSeed * 5.588, vec2(.06711056, .00583715)))), s = 0.;
  for (int i = 0; i < 12; i++) { float k = (float(i) + .5) / 12.; vec2 o = vec2(cos(a), sin(a)) * k * rad * vec2(uPx.x / uPx.y, 1.); a += 2.39996; vec3 v = P(vUv + o) - c; float q = dot(v, v), m = sqrt(q) + 1e-6; s += max(0., dot(v, n) / m - .06) * max(0., 1. - q / (uR * uR * 2.)); }
  gl_FragColor = vec4(vec3(clamp(1. - s / 12. * 1.9, 0., 1.)), 1.); }`;
const RESOLVE_F = `varying vec2 vUv; uniform sampler2D tCol, tAO; uniform vec2 uPx; uniform vec3 uBg; uniform float uAO, uAlpha, uExp;
vec3 neutral(vec3 c) { float x = min(c.r, min(c.g, c.b)), o = x < .08 ? x - 6.25 * x * x : .04; c -= o; float p = max(c.r, max(c.g, c.b)); if (p < .76) return c; float d = .24, n = 1. - d * d / (p + d - .76); c *= n / p; float g = 1. - 1. / (.15 * (p - n) + 1.); return mix(c, vec3(n), g); }
void main() { vec4 c = texture2D(tCol, vUv); float ao = 1.;
  if (uAO > 0.) { ao = 0.; for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) ao += texture2D(tAO, vUv + (vec2(x, y) - 1.5) * uPx).r; ao = mix(1., ao / 16., uAO); }
  vec3 k = max(vec3(0.), neutral(min(c.rgb, 60.) * ao * uExp)) + uBg * (1. - c.a); k = mix(k * 12.92, 1.055 * pow(max(k, 0.0031308), vec3(1. / 2.4)) - .055, step(.0031308, k)); gl_FragColor = vec4(clamp(k, 0., 1.), uAlpha); }`;
const FINAL_F = `varying vec2 vUv; uniform sampler2D tLive, tAcc, tMask; uniform float uMix, uHasMask; uniform vec2 uPx; uniform vec3 uLine, uHalo;
void main() { vec3 c = mix(texture2D(tLive, vUv).rgb, texture2D(tAcc, vUv).rgb, uMix);
  if (uHasMask > 0.) { vec2 m = texture2D(tMask, vUv).rg; float e = 0., o = 0.; for (int i = 0; i < 12; i++) { float a = float(i) * .5236; vec2 d = vec2(cos(a), sin(a)) * uPx; e = max(e, abs(texture2D(tMask, vUv + d * 1.6).r - m.r)); o = max(o, abs(texture2D(tMask, vUv + d * 3.2).r - m.r)); }
    c = mix(c, vec3(1., .42, 0.), m.g * .62); c = mix(c, uHalo, o * .9); c = mix(c, uLine, e); }
  gl_FragColor = vec4(c, 1.); }`;

/* a camera that can also look without perspective (flat): the picture is then as high as it would be at `focus`, the distance of the point looked at */
function camera() {
  const c = new THREE.PerspectiveCamera(30, 1, .02, 60), usual = c.updateProjectionMatrix; let flat = false; c.focus = 5;
  c.updateProjectionMatrix = function () { if (!flat) return usual.call(this); const h = Math.tan(this.fov * Math.PI / 360) * this.focus, w = h * this.aspect, v = this.view; let l = -w, t = h, W = 2 * w, H = 2 * h; if (v?.enabled) { l += v.offsetX * W / v.fullWidth; t -= v.offsetY * H / v.fullHeight; W *= v.width / v.fullWidth; H *= v.height / v.fullHeight; } this.projectionMatrix.makeOrthographic(l, l + W, t, t - H, this.near, this.far); this.projectionMatrixInverse.copy(this.projectionMatrix).invert(); };
  Object.defineProperty(c, 'flat', {get: () => flat, set(v) { flat = !!v; c.isOrthographicCamera = flat; c.near = flat ? -12 : .02; c.far = flat ? 24 : 60; c.updateProjectionMatrix(); }}); return c;
}

export class Gfx {
  constructor(canvas, gl, n, o = {}) {
    this.n = n; this.small = !!o.small; this.soft = !!o.soft;     // soft: no graphics card (tests), keep it cheap
    const r = this.r = new THREE.WebGLRenderer({canvas, context: gl, antialias: false, alpha: false});
    r.setPixelRatio(1); r.autoClear = false; r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = false; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.pickScene = new THREE.Scene(); this.maskScene = new THREE.Scene();
    this.cam = camera(); this.tone = new Array(n); this.batches = []; this.belts = []; this.mats = new Map();
    // every piece comes twice, light (few triangles) and full: off = how far the light one is off (m), has = 1 light there, 2 full there; full / fullS = which one is drawn, in the picture and in the shadows; want = pieces that should be full but are not there yet
    this.off = new Float32Array(n); this.has = new Uint8Array(n); this.full = new Uint8Array(n); this.fullS = new Uint8Array(n); this.want = new Set(); this.used = new Float64Array(n); this.sharp = this.small ? 1.1 : .6; this.closed = false; this.turn = 0; this.failed = 9; this.failT = 0; this.dirs = [];
    // per piece: matrix, glow and mark, what to draw (0 nothing, 1 solid, 2 see-through), its ball
    const H = Math.max(1, Math.ceil(n * 4 / W)), h2 = Math.max(1, Math.ceil(n / W)), data = (a, h, t) => { const x = new THREE.DataTexture(a, W, h, THREE.RGBAFormat, t); x.needsUpdate = true; return x; };
    this.mat = new Float32Array(W * H * 4); this.tMat = data(this.mat, H, THREE.FloatType); this.st = new Uint8Array(W * h2 * 4); this.tSt = data(this.st, h2, THREE.UnsignedByteType);
    this.mode = new Uint8Array(n); this.sel = new Uint8Array(n); this.ball = new Float32Array(n * 4); this.pos = new Float32Array(n * 3); this.vis = new Uint8Array(n);
    for (let i = 0; i < n; i++) this.setMatrix(i, tmpM.identity());
    const t = new THREE.DataArrayTexture(new Uint8Array(LAYERS * 4).fill(128), 1, 1, LAYERS); t.needsUpdate = true;
    this.u = {tState: {value: this.tSt}, tDetail: {value: t}, uCut: {value: new THREE.Vector4(0, 1, 0, 9)}, uEnvD: {value: 1}, uGround: {value: 0}, uTyre: {value: .71}, uTint: {value: Array.from({length: 16}, (_, k) => new THREE.Vector4(...(TINT[k] || TINT[0])))}};
    this.cut = false; this.dark = false; this.paint = {hex: 'b00e15', metal: 0, flake: 0}; this.scale = this.soft ? .6 : this.small ? .8 : 1; this.stale = true; this.ground = true; this.maskDirty = true;
    this.count = 0; this.max = this.soft ? 6 : this.small ? 16 : 28; this.lights(); this.passes(); this.special(); this.caps = new Caps(this);
  }
  async textures(url) {
    const im = await createImageBitmap(await (await fetch(url, {cache: 'force-cache'})).blob()), s = im.width, c = document.createElement('canvas'); c.width = s; c.height = im.height; const x = c.getContext('2d', {willReadFrequently: true}); x.drawImage(im, 0, 0);
    const t = new THREE.DataArrayTexture(new Uint8Array(x.getImageData(0, 0, s, im.height).data.buffer), s, s, im.height / s); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = this.soft ? 1 : this.small ? 2 : 4; t.needsUpdate = true;
    this.u.tDetail.value = t;
  }

  /* ---- light: a photo studio, made here and baked into an environment map */
  lights() {
    const env = new THREE.Scene(), plane = (w, h, c, k, p, look = [0, 0, 0]) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: new THREE.Color(...c).multiplyScalar(k), side: THREE.DoubleSide})); m.position.set(...p); m.lookAt(...look); env.add(m); };
    // walls that get lighter upwards from a dark line at the horizon: that line is what shapes a car's side
    const wall = new THREE.SphereGeometry(60, 48, 32), col = [], q = wall.attributes.position; for (let i = 0; i < q.count; i++) { const y = q.getY(i) / 60, k = y < -.02 ? .52 + .1 * y : .13 + .62 * Math.pow(Math.max(0, y), .75); col.push(k, k * 1.003, k * 1.012); } wall.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    const room = new THREE.Mesh(wall, new THREE.MeshBasicMaterial({vertexColors: true, side: THREE.BackSide})); env.add(room);
    plane(9, 44, [1, .99, .97], 6, [-9, 40, 0]); plane(9, 44, [1, .99, .97], 6, [9, 40, 0]); plane(5, 44, [.96, .98, 1], 5, [-38, 17, 0], [0, 4, 0]); plane(5, 44, [1, .99, .96], 3.6, [38, 19, 4], [0, 4, 0]); plane(24, 4, [1, 1, 1], 3.4, [0, 15, 46], [0, 3, 0]); plane(30, 3, [1, 1, 1], 2.6, [0, 17, -46], [0, 3, 0]);
    const pm = new THREE.PMREMGenerator(this.r); this.env = pm.fromScene(env, .008).texture; this.scene.environment = this.env;
    pm.dispose();
    this.night = () => { if (this.envDark) return this.envDark; const pm = new THREE.PMREMGenerator(this.r); room.material.color.setScalar(.1); env.children.slice(1).forEach((m, i) => m.material.color.multiplyScalar(i < 2 ? .14 : .07)); this.envDark = pm.fromScene(env, .008).texture; pm.dispose(); return this.envDark; };     // the same room at night, made when it is first needed
    const S = this.soft ? 512 : this.small ? 1024 : 2048, mk = k => { const l = new THREE.DirectionalLight(0xffffff, k); l.castShadow = true; l.shadow.mapSize.set(S, S); l.shadow.bias = -.0004; l.shadow.autoUpdate = false; this.scene.add(l, l.target); return l; };
    this.key = mk(1.7); this.key.color.set(0xfffaf2); this.sky = mk(0);
    this.head = new THREE.DirectionalLight(0xffffff, .35); this.scene.add(this.head, this.head.target);     // a weak lamp at the viewer's side, so that nothing is ever black
    this.floor = new THREE.Mesh(new THREE.CircleGeometry(9, 48), new THREE.ShadowMaterial({opacity: .55})); this.floor.rotation.x = -Math.PI / 2; this.floor.receiveShadow = true; this.floor.renderOrder = -1; this.scene.add(this.floor);
    this.pool = new THREE.Mesh(new THREE.PlaneGeometry(14, 16), new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: {uB: {value: new THREE.Vector4()}},
      vertexShader: 'varying vec2 vP; void main() { vec4 w = modelMatrix * vec4(position, 1.); vP = w.xz; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: `varying vec2 vP; uniform vec4 uB; float beam(float x, float far) { float d = vP.y - .5, w = .35 + d * .24, l = (vP.x - x) / w; return smoothstep(.15, 1.5, d) * (1. - smoothstep(far * .45, far, d)) * exp(-l * l * 1.4) / (1. + d * .12); }
        void main() { float k = (beam(.52, 7.5) * uB.x + beam(-.52, 7.5) * uB.y) + (beam(.4, 14.) * uB.z + beam(-.4, 14.) * uB.w) * .8; gl_FragColor = vec4(vec3(1., .9, .72) * k * .34, 0.); }`}));
    this.pool.rotation.x = -Math.PI / 2; this.pool.position.set(0, .002, 8.4); this.pool.renderOrder = -1; this.pool.visible = false; this.scene.add(this.pool);
    this.floor.material.onBeforeCompile = s => { s.vertexShader = 'varying vec2 vF;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvF = position.xy - vec2(0., 1.13);'); s.fragmentShader = 'varying vec2 vF;\n' + s.fragmentShader.replace('#include <tonemapping_fragment>', 'gl_FragColor.a *= 1. - smoothstep(1.4, 4.2, length(vF * vec2(1.35, .85)));\n#include <tonemapping_fragment>'); };
  }
  /** Headlights on the ground: how bright low and high beam are, left and right. A drawn pool of light, nothing is computed from the lamps. */
  setBeams(...b) { const v = this.pool.material.uniforms.uB.value; if (Math.abs(v.x - b[0]) + Math.abs(v.y - b[1]) + Math.abs(v.z - b[2]) + Math.abs(v.w - b[3]) < .004) return false; v.set(...b); return this.dark; }
  /* ---- the picture's stages */
  passes() {
    const v = x => ({value: x}), v2 = () => v(new THREE.Vector2()), col = x => v(new THREE.Color(x, x, x)), pass = (f, u, o = {}) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({vertexShader: QUAD_V, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false, ...o})); m.frustumCulled = false; const s = new THREE.Scene(); s.add(m); return {s, u}; };
    this.qc = new THREE.Camera(); this.ao = pass(AO_F, {tDepth: v(null), uP: v2(), uPx: v2(), uC: v2(), uSeed: v(0), uR: v(.1), uFlat: v(0)});
    this.res = pass(RESOLVE_F, {tCol: v(null), tAO: v(null), uPx: v2(), uBg: col(1), uAO: v(1), uAlpha: v(1), uExp: v(1.15)}, {transparent: true, blending: THREE.NormalBlending});
    this.fin = pass(FINAL_F, {tLive: v(null), tAcc: v(null), tMask: v(null), uMix: v(0), uHasMask: v(0), uPx: v2(), uLine: col(0), uHalo: col(1)});
    const B = THREE.UnsignedByteType, T = (o = {}) => new THREE.WebGLRenderTarget(4, 4, {type: THREE.HalfFloatType, depthBuffer: false, ...o}), near = {type: THREE.FloatType, depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter}; this.rt = {};
    for (const k of ['a0', 'a1']) { this.rt[k] = T({depthBuffer: true, samples: this.soft || this.small && k === 'a1' ? 0 : 4}); this.rt[k].depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); }
    Object.assign(this.rt, {ao0: T({type: B}), ao1: T({type: B}), live: T({type: B}), acc: T(), mask: T({type: B}), pick: T(near), see: T(near)}); this.rt.pick.setSize(9, 9);
  }
  special() {
    const base = {tState: this.u.tState, uCut: this.u.uCut}, vs = `#include <common>
#include <batching_pars_vertex>
varying vec3 vWP, vN, vV; varying float vId;
void main() {
#include <batching_vertex>
  mat4 bm4 = mat4(1.);
#ifdef USE_BATCHING
  bm4 = batchingMatrix; vId = batchId;
#endif
  vec4 wp = bm4 * vec4(position, 1.); vWP = wp.xyz; vN = mat3(viewMatrix) * mat3(bm4) * normal; vec4 mv = viewMatrix * wp; vV = -mv.xyz; gl_Position = projectionMatrix * mv; }`, cut = 'uniform vec4 uCut; varying vec3 vWP, vN, vV; varying float vId;\n', D = {vertexShader: vs, side: THREE.DoubleSide};
    this.mTint = Object.fromEntries([['red', [.62, .02, .025]], ['amber', [.95, .40, .03]]].map(([k, c]) => [k, new THREE.ShaderMaterial({...D, uniforms: {...base, uT: {value: new V3(...c)}}, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor,
      fragmentShader: cut + `uniform vec3 uT; void main() { ${CUT} gl_FragColor = vec4(uT * mix(.5, 1., smoothstep(.7, 1., abs(dot(normalize(vN), normalize(vV))))), 1.); }`})]));
    this.mPick = new THREE.ShaderMaterial({...D, uniforms: {...base}, blending: THREE.NoBlending, fragmentShader: cut + `void main() { ${CUT} gl_FragColor = vec4(floor(vId + 1.5), vV.z, 0., 1.); }`});
    this.mMask = new THREE.ShaderMaterial({...D, uniforms: {...base, uC: {value: new V3()}}, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, transparent: true, fragmentShader: cut + `uniform vec3 uC; void main() { ${CUT} gl_FragColor = vec4(uC, 1.); }`});
    this.mGhost = new THREE.ShaderMaterial({...D, uniforms: {...base, uG: {value: new THREE.Vector4(.2, .26, .32, 1)}}, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      fragmentShader: cut + `uniform vec4 uG; void main() { ${CUT} float f = 1. - abs(dot(normalize(vN), normalize(vV))); float a = (.035 + .4 * f * f * f) * uG.a; gl_FragColor = vec4(uG.rgb * a, a); }`});
    this.mDepth = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide}); this.mDepth.onBeforeCompile = s => { s.uniforms.uCut = this.u.uCut; s.vertexShader = 'varying vec3 vWP;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n#ifdef USE_BATCHING\nvWP = (batchingMatrix * vec4(position, 1.)).xyz;\n#endif'); s.fragmentShader = 'uniform vec4 uCut; varying vec3 vWP;\n' + s.fragmentShader.replace('void main() {', 'void main() {' + CUT); };
    this.mNone = new THREE.MeshBasicMaterial({side: THREE.DoubleSide, colorWrite: false, depthWrite: false, depthTest: false}); this.extra = [...Object.values(this.mTint), this.mPick, this.mMask, this.mGhost, this.mDepth];
  }

  /* ---- materials by the names of car3d/lib.py; colour, metal and gloss come with the model */
  material(name, src) { let m = this.mats.get(name); if (m) return m; m = this.make(name, src); this.mats.set(name, m); if (/^paint/.test(name)) this.setPaint(this.paint); return m; }
  make(name, src) {
    const glass = /^(glass|lens|fluid|natural)/.test(name), paint = name === 'paint', coat = paint || /gloss|^label/.test(name), cloth = /^(cloth|soft_top|carpet)/.test(name), d = DETAIL.find(x => x[0].test(name));
    const c = src?.color?.clone() ?? new THREE.Color(.5, .5, .5), P = {color: c, metalness: src?.metalness ?? 0, roughness: Math.max(.03, src?.roughness ?? .5), side: THREE.DoubleSide};
    if (glass) Object.assign(P, {transparent: true, opacity: src?.opacity ?? .3, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor}); if (/^glass/.test(name)) P.opacity = {glass: .1, glass_cover: .015, glass_smoke: .1}[name] ?? .05;
    if (/^glass/.test(name)) P.side = THREE.FrontSide;          // a pane has two faces: only the near one shines
    if (/^lens_(red|amber)/.test(name)) { P.opacity = /_reflex/.test(name) ? 1 : /_deep/.test(name) ? .5 : /_low/.test(name) ? .66 : /_mid/.test(name) ? .78 : .84; P.depthWrite = true; }
    if (coat) Object.assign(P, {clearcoat: paint ? 1 : .6, clearcoatRoughness: paint ? .025 : .12, specularIntensity: paint ? .25 : 1}); if (cloth) Object.assign(P, {sheen: .5, sheenRoughness: .6, sheenColor: c.clone().multiplyScalar(2.2).addScalar(.02)});
    const m = coat || cloth ? new THREE.MeshPhysicalMaterial(P) : new THREE.MeshStandardMaterial(P); m.name = name; m.envMapIntensity = {gauge_face: .3, glass: .6}[name] ?? (/^lens_(red|amber)/.test(name) ? .3 : 1);          // little light gets to the gauges inside the car: they and their cover (glass_cover, uGlass 3) hardly shine
    const sel = /amber/.test(name) ? [0, 1, 0] : /red/.test(name) ? [1, 0, 0] : /lens|glass_clear|reflector|filament|gauge_face|natural/.test(name) ? [0, 0, 1] : [0, 0, 0], glow = /amber/.test(name) ? [2.1, .62, .01] : /red/.test(name) ? [1.9, .02, .012] : name === 'filament' ? [30, 22, 12] : name === 'gauge_face' ? [.35, .3, .2] : [5, 4.4, 3.2];
    { const q = /_(?:reflex_|g)(\d)/.exec(name); if (q) { const k = .04 + .96 * ((7 - q[1]) / 7) ** 2.2; if (sel[2]) sel[2] = k; else for (let i = 0; i < 3; i++) glow[i] *= k; } if (/_reflex$/.test(name)) for (let i = 0; i < 3; i++) glow[i] *= .1; }          // prisms further from the bulb are darker; a reflector catches only a little
    // a white bulb: the filament is brightest, then its glass; the reflector shines where its facets face the viewer; a clear cover adds little, so that one sees through to them
    const facet = /^reflector/.test(name) ? 1 : 0; if (sel[2] && !/_(?:reflex_|g)\d/.test(name)) sel[2] = name === 'filament' || name === 'gauge_face' ? 1 : facet ? .3 : /^lens_/.test(name) ? .07 : /^glass/.test(name) ? .16 : 1;
    const u = {...this.u, uFacet: {value: facet}, uDet: {value: new THREE.Vector4(d ? d[2] : 1, d ? d[3] : 0, d ? d[4] : 0, d ? d[5] : 0)}, uLayer: {value: d ? d[1] : 0}, uRib: {value: name === 'cloth_rib' ? .004 : 0}, uFlake: {value: 0}, uSmudge: {value: glass ? 0 : paint ? .015 : P.metalness > .5 ? .1 : .06}, uGlass: {value: name === 'glass_cover' ? 3 : /^glass/.test(name) ? 2 : glass ? 1 : 0}, uSel: {value: new V3(...sel)}, uGlow: {value: new V3(...glow)}};
    m.userData.u = u; m.onBeforeCompile = s => {
      Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uGround, uTyre;' + PARS_V).replace('#include <project_vertex>', '#include <project_vertex>' + MAIN_V + TYRE_V);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + PARS_F).replace('#include <clipping_planes_fragment>', CUT).replace('#include <emissivemap_fragment>', DETAIL_F).replace('#include <lights_fragment_begin>', LIGHTS_F).replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\niblIrradiance *= uEnvD;').replace('#include <opaque_fragment>', OUT_F);
    }; m.customProgramCacheKey = () => 'car';
    if (name === 'tyre') m.defines = {...m.defines, TYRE: 1}; if (this.cut) m.defines = {...m.defines, CUT: 1};
    return m;
  }
  setPaint(p) {
    this.paint = p; const c = new THREE.Color('#' + p.hex), m = this.mats.get('paint'), u = this.mats.get('paint_under');
    if (m) { m.color.copy(c); m.metalness = p.metal; m.roughness = p.metal ? .42 : .5; m.userData.u.uFlake.value = p.flake; } if (u) u.color.copy(c).multiplyScalar(.72);
  }
  setCut(plane) {          // plane: Vector4 (direction, distance) or null
    const on = !!plane; if (on) this.u.uCut.value.copy(plane); if (on !== this.cut) { this.cut = on; for (const m of [...this.mats.values(), ...this.extra]) { m.defines = {...m.defines}; if (on) m.defines.CUT = 1; else delete m.defines.CUT; m.needsUpdate = true; } } this.stale = true;
  }
  setDark(on) { this.dark = on; this.scene.environment = on ? this.night() : this.env; this.key.intensity = on ? .16 : 1.7; this.head.intensity = on ? .06 : .35; this.res.u.uBg.value.setScalar(on ? .004 : 1); this.fin.u.uLine.value.setScalar(on ? 1 : 0); this.fin.u.uHalo.value.setScalar(on ? 0 : 1); this.mGhost.uniforms.uG.value.set(...(on ? [.5, .6, .7, .7] : [.2, .26, .32, 1])); this.floor.material.opacity = on ? .2 : .55; this.stale = true; }

  /* ---- the programs of the graphics card. Making one takes long (a tenth of a second and more) and everything waits for it if it is needed at once: so they are made while the meshes are still on their way,
     and those for cutting when the page has nothing else to do. One stand-in for every kind of material; what is the same for two materials is made once. */
  async warm(cut) {
    const {r} = this, side = r.extensions.has('KHR_parallel_shader_compile'), geo = new THREE.BufferGeometry(), s = new THREE.Scene(), put = (m, to = s) => { const o = new THREE.Mesh(geo, m); o.isBatchedMesh = true; o._matricesTexture = this.tMat; to.add(o); }, was = r.getRenderTarget(), all = [], go = (sc, cam, to, on) => { r.setRenderTarget(to); all.push(side ? r.compileAsync(sc, cam, on) : r.compile(sc, cam, on)); }, on = this.cut;
    this.cut = !!cut; const mk = (this.stand ??= {})[+!!cut] = ['steel', 'paint', 'cloth', 'tyre', 'glass', 'lens_red'].map(n => this.make(n, null)); this.cut = on; for (const m of mk) put(m);
    if (!cut) { put(this.mDepth); go(s, this.cam, this.rt.a0, this.scene); go(this.ao.s, this.qc, this.rt.ao0); go(this.res.s, this.qc, this.rt.live); go(this.fin.s, this.qc, null); const f = new THREE.Scene(); f.add(new THREE.Mesh(geo, this.floor.material)); go(f, this.cam, this.rt.a0, this.scene); }
    else { go(s, this.cam, this.rt.a0, this.scene); const f = new THREE.Scene(); for (const m of [this.mPick, this.mMask]) put(m, f); go(f, this.cam, this.rt.pick, f); }
    r.setRenderTarget(was); await Promise.all(all);
  }

  /* ---- pieces. r: meshes that a worker has laid out (car_mesh.js). All of them go into one pool: one buffer for the points, one for the triangles, sorted by material and piece. o.key: name of the pool,
     o.light: these are the light meshes, off: how far each is off; o.room: how many points and triangles more to make room for, so that later calls with the same key can go into the same pool */
  async take(r, breathe, o = {}) {
    for (const [n, l] of Object.entries(r.looks)) this.material(n, {color: new THREE.Color(...l.c), metalness: l.m, roughness: l.r, opacity: l.o}); if (o.light) for (const i in r.off) this.off[i] = Math.max(this.off[i], r.off[i]);
    const bit = o.light ? 1 : 2, done = new Set(); if (r.parts.length) await this.pour(r, breathe, o); for (const b of r.belts) await this.pour(b, breathe, {...o, key: null, room: null, belt: o.belts[b.parts[0]]}); for (const x of [r, ...r.belts]) for (const i of x.parts) done.add(i);
    for (const i of done) { this.has[i] |= bit; this.full[i] = this.fullS[i] = this.has[i] === 2 ? 1 : 0; this.want.delete(i); this.used[i] = performance.now(); } this.stale = true; return done;
  }
  async pour(r, breathe, o) {
    const gl = this.r.getContext(), {P, N, I} = r, nv = P.length / 3, ni = I.length; let b = o.key && this.batches.find(b => b.key === o.key && b.nv + nv <= b.maxV && b.ni + ni <= b.maxI); if (!b && o.light && o.room && this.batches.some(b => b.key === o.key)) o = {...o, room: null}; const whole = !b && !o.room;          // the room was not enough: what is left gets a pool of its own
    if (!b) b = this.store(o, Math.max(nv, o.room?.[0] || 0), Math.max(ni, o.room?.[1] || 0), (o.belt || whole) && r); const v0 = b.nv, i0 = b.ni; b.nv += nv; b.ni += ni;          // the place is taken now: another system may be pouring at the same time
    if (v0) for (let k = 0; k < ni; k++) I[k] += v0; r.parts.forEach((i, q) => { const n = r.main[q] ? 1e9 : r.count[q]; if (n > (this.tone[i]?.n || 0)) this.tone[i] = {n, m: this.mats.get(r.mat[q])}; });
    if (o.belt) { b.belt = this.belt(o.belt, b.geo); this.belts.push(b.belt); }
    else if (!whole) for (const [k, a, at] of [['position', P, v0 * 12], ['turn', N, v0 * 8], ['index', I, i0 * 4]]) for (let q = 0, n = 2 ** 21 / a.BYTES_PER_ELEMENT; q < a.length; q += n) { gl.bindBuffer(gl.COPY_WRITE_BUFFER, b.buf[k]); gl.bufferSubData(gl.COPY_WRITE_BUFFER, at + q * a.BYTES_PER_ELEMENT, a, q, Math.min(n, a.length - q)); if (q + n < a.length || a === I) await breathe(); }          // straight to the graphics card, nothing stays here
    b.tris += ni / 3; this.sort(b, {parts: r.parts, start: r.start.map(x => (x + i0) * 4), count: r.count, mat: r.mat}); return b;
  }
  /* An empty pool: its buffers, and the objects that draw from it: one for each material, and one each for see-through, picking, marking, cut faces and shadows, which take all materials at once. */
  store(o, nv, ni, full) {
    const gl = this.r.getContext(), geo = new THREE.BufferGeometry(), b = {key: o.key || null, light: !!o.light, geo, buf: {}, maxV: nv, maxI: ni, nv: 0, ni: 0, tris: 0, parts: [], start: [], count: [], mat: [], mats: new Map(), objs: []}; geo.boundingSphere = new THREE.Sphere(new V3(), 100);
    const two = d => { geo.attributes.normal = new THREE.InterleavedBufferAttribute(d, 4, 0, true); geo.attributes.numbered = new THREE.InterleavedBufferAttribute(d, 2, 2, true); };
    if (o.belt) { geo.setAttribute('position', new THREE.BufferAttribute(full.P, 3).setUsage(THREE.DynamicDrawUsage)); two(new THREE.InterleavedBuffer(full.N, 4).setUsage(THREE.DynamicDrawUsage)); geo.setIndex(new THREE.BufferAttribute(full.I, 1)); }
    else for (const [k, size, type, el, a] of [['position', 3, gl.FLOAT, 4, full.P], ['turn', 4, gl.SHORT, 2, full.N], ['index', 1, gl.UNSIGNED_INT, 4, full.I]]) {
      const x = b.buf[k] = gl.createBuffer(), n = k === 'index' ? ni : nv; if (k === 'index') { const old = gl.getParameter(gl.VERTEX_ARRAY_BINDING); gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, x); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, null); gl.bindVertexArray(old); }          // what a buffer is for is settled the first time it is bound
      gl.bindBuffer(gl.COPY_WRITE_BUFFER, x); gl.bufferData(gl.COPY_WRITE_BUFFER, a || n * size * el, gl.STATIC_DRAW); const at = new THREE.GLBufferAttribute(x, type, size, el, n); if (k === 'index') { at.array = new Uint32Array(1); geo.index = at; } else geo.attributes[k] = at; if (k === 'turn') { at.stride = 4; two(at); } }          // `turn` itself is not used by any program: it stands there so that three.js knows the buffer before the two that read from it
    const list = () => ({s: new Int32Array(1), c: new Int32Array(1), n: 0}); for (const [k, mt, scene] of [['Ghost', this.mGhost, this.scene], ['Pick', this.mPick, this.pickScene], ['Mask', this.mMask, this.maskScene], ['Cap', this.caps.mCount, this.caps.scene]]) { const li = k === 'Pick' ? 'mask' : k.toLowerCase(); b[li] ??= list(); b['m' + k] = this.obj(b, mt, b[li], scene); } b.mGhost.renderOrder = 3;
    b.shadow = [list(), list()]; const o2 = b.mShadow = this.obj(b, this.mNone, b.shadow[0], this.scene), use = (o, li) => { o._multiDrawStarts = li.s; o._multiDrawCounts = li.c; o._multiDrawCount = li.n; }; o2.castShadow = o2.visible = true; o2.customDepthMaterial = this.mDepth; o2.renderOrder = -9;
    o2.onBeforeShadow = (r, x, cam, sc) => use(o2, b.shadow[sc === this.sky.shadow.camera ? 1 : 0]); o2.onAfterShadow = () => { o2._multiDrawCount = 0; }; o2.onBeforeRender = () => { o2._multiDrawCount = 0; };          // it exists for the shadows only
    if (this.batches[0]) b.mGhost.material = this.batches[0].mGhost.material; this.batches.push(b); return b;
  }
  obj(b, mt, li, parent) { const o = new THREE.Mesh(b.geo, mt); o.isBatchedMesh = true; o._matricesTexture = this.tMat; o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; o.list = li; parent.add(o); b.objs.push(o); return o; }
  /* new pieces in a pool: the lists get longer */
  sort(b, more) {
    for (const k in more) b[k] = b[k].concat(more[k]); const L = b.parts.length, grow = li => { li.s = new Int32Array(L); li.c = new Int32Array(L); li.n = 0; };
    for (const li of [b.ghost, b.mask, b.cap, ...b.shadow]) grow(li); b.opaque = new Uint8Array(L); for (const x of b.mats.values()) x.n = 0; b.mat.forEach((name, q) => {
      let x = b.mats.get(name); if (!x) { const mat = this.mats.get(name), glass = !!mat.userData.u.uGlass.value, lens = /^lens_(red|amber)/.test(name); x = {name, glass, n: 0, s: null, c: null}; b.mats.set(name, x); const o = x.o = this.obj(b, mat, x, this.scene); if (glass) o.renderOrder = lens ? 1 : name === 'glass' ? 5 : 4; o.receiveShadow = true;
        if (lens && !/_reflex/.test(name)) { const t = x.t = this.obj(b, this.mTint[/amber/.test(name) ? 'amber' : 'red'], x, o); t.visible = true; t.renderOrder = .5; } }          // drawn with its parent
      x.n++; b.opaque[q] = x.glass ? 0 : 1; });
    for (const x of b.mats.values()) { x.s = new Int32Array(x.n); x.c = new Int32Array(x.n); x.n = 0; } b.of = b.mat.map(n => b.mats.get(n)); for (const o of b.objs) { o._multiDrawStarts = o.list.s; o._multiDrawCounts = o.list.c; o._multiDrawCount = 0; }
  }
  /** Takes a pool away again. */
  drop(b) {
    const gl = this.r.getContext(); this.batches = this.batches.filter(x => x !== b); for (const o of b.objs) o.removeFromParent(); b.geo.dispose(); for (const k in b.buf) gl.deleteBuffer(b.buf[k]); if (b.belt) this.belts = this.belts.filter(x => x !== b.belt);
    for (const i of b.parts) { this.has[i] &= b.light ? 2 : 1; this.full[i] = this.fullS[i] = 0; } this.stale = true;
  }
  /** Full meshes nobody has looked at for a while go again when there are more than `tris` triangles or `n` pools of them: the pool first of which least is in use. Pieces of it that are still wanted come back by themselves. */
  trim(tris, n, now, rest) {
    const l = this.batches.filter(b => !b.light && b.parts.every(i => this.has[i] === 3)); let t = l.reduce((n, b) => n + b.tris, 0), c = l.length; for (const b of l) { let k = 0; b.parts.forEach((i, q) => { if (now - this.used[i] < rest) k += b.count[q] / 3; }); b.use = k / b.tris; }
    for (const b of l.sort((a, b) => a.use - b.use)) { if (t <= tris && c <= n || b.use > .4) break; this.drop(b); t -= b.tris; c--; } return c < l.length;
  }
  /* A toothed belt runs along a closed line {path: [[x, height], ...]}: every point keeps its distance to the line and goes on along it. */
  belt(b, geo) {
    const L = b.path, n = L.length, P = geo.attributes.position.array, N = geo.attributes.normal.array, V = P.length / 3, seg = [], len = [0], dir = [];
    for (let i = 0; i < n; i++) { const [x, y] = L[i], [u, v] = L[(i + 1) % n], d = Math.hypot(u - x, v - y) || 1e-9; seg.push([(u - x) / d, (v - y) / d, d]); len.push(len[i] + d); }
    for (let i = 0; i < n; i++) { const a = seg[(i + n - 1) % n], c = seg[i], x = a[0] + c[0], y = a[1] + c[1], d = Math.hypot(x, y) || 1; dir.push([x / d, y / d]); }          // direction at each point, smooth
    const at = s => { s = ((s % len[n]) + len[n]) % len[n]; let a = 0, c = n; while (c - a > 1) { const m = (a + c) >> 1; if (len[m] <= s) a = m; else c = m; } const k = (s - len[a]) / seg[a][2], p = dir[a], q = dir[(a + 1) % n], x = p[0] + (q[0] - p[0]) * k, y = p[1] + (q[1] - p[1]) * k, d = Math.hypot(x, y) || 1; return [L[a][0] + seg[a][0] * (s - len[a]), L[a][1] + seg[a][1] * (s - len[a]), x / d, y / d]; };
    const S = new Float32Array(V), T = new Float32Array(V), H = new Float32Array(V), nt = new Float32Array(V), nh = new Float32Array(V);
    for (let k = 0; k < V; k++) { const x = P[k * 3], y = P[k * 3 + 1]; let best = 9, s = 0; for (let i = 0; i < n; i++) { const g = seg[i], w = Math.max(0, Math.min(g[2], (x - L[i][0]) * g[0] + (y - L[i][1]) * g[1])), d = Math.hypot(L[i][0] + g[0] * w - x, L[i][1] + g[1] * w - y); if (d < best) { best = d; s = len[i] + w; } }
      const [px, py, tx, ty] = at(s), a = x - px, c = y - py, u = N[k * 4], w = N[k * 4 + 1]; S[k] = s; T[k] = a * tx + c * ty; H[k] = c * tx - a * ty; nt[k] = u * tx + w * ty; nh[k] = w * tx - u * ty; }
    return {d: 0, len: len[n], run(d) { d %= this.len; if (Math.abs(d - this.d) < 1e-6) return; this.d = d; for (let k = 0; k < V; k++) { const [px, py, tx, ty] = at(S[k] + d), t = T[k], h = H[k]; P[k * 3] = px + tx * t - ty * h; P[k * 3 + 1] = py + ty * t + tx * h; N[k * 4] = tx * nt[k] - ty * nh[k]; N[k * 4 + 1] = ty * nt[k] + tx * nh[k]; } geo.attributes.position.needsUpdate = geo.attributes.normal.needsUpdate = true; }, geo};
  }
  runBelts(d) { for (const b of this.belts) b.run(d); }
  setBall(i, a, c) { const b = this.ball, o = i * 4; b[o] = (a[0] + c[0]) / 2; b[o + 1] = (a[1] + c[1]) / 2; b[o + 2] = (a[2] + c[2]) / 2; b[o + 3] = Math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2]) / 2 + .0005; this.place(i); }
  place(i) { const e = this.mat, m = i * 16, b = this.ball, o = i * 4, x = b[o], y = b[o + 1], z = b[o + 2], p = this.pos, q = i * 3; p[q] = e[m] * x + e[m + 4] * y + e[m + 8] * z + e[m + 12]; p[q + 1] = e[m + 1] * x + e[m + 5] * y + e[m + 9] * z + e[m + 13]; p[q + 2] = e[m + 2] * x + e[m + 6] * y + e[m + 10] * z + e[m + 14]; }
  setMatrix(i, m) { this.mat.set(m.elements, i * 16); this.place(i); this.tMat.needsUpdate = true; }
  /** Red, amber, clear: 0 to 1 each; clear below 0 = an amber bulb behind clear glass. */
  setGlow(i, r, a, c) { const s = this.st, o = i * 4, R = r * 255 | 0, A = a * 255 | 0, C = c < 0 ? 128 - c * 127 | 0 : c * 127 | 0; if (s[o] === R && s[o + 1] === A && s[o + 2] === C) return false; s[o] = R; s[o + 1] = A; s[o + 2] = C; this.tSt.needsUpdate = true; return true; }
  /** Colours 5 to 15 for setTint: [[r, g, b, share], …] */
  setTints(l) { this.u.uTint.value.forEach((c, k) => { if (k > 4) c.set(...(l[k - 5] || TINT[0])); }); }
  setTint(i, t) { if (this.st[i * 4 + 3] !== t) { this.st[i * 4 + 3] = t; this.tSt.needsUpdate = true; } }

  bounds() {
    const lo = new V3(9e9, 9e9, 9e9), hi = lo.clone().negate(), p = this.pos; let k = 0;
    for (let i = 0; i < this.n; i++) if (this.mode[i] === 1) { k++; const r = this.ball[i * 4 + 3], x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2]; lo.set(Math.min(lo.x, x - r), Math.min(lo.y, y - r), Math.min(lo.z, z - r)); hi.set(Math.max(hi.x, x + r), Math.max(hi.y, y + r), Math.max(hi.z, z + r)); }
    if (!k) { lo.set(-1, 0, -3.2); hi.set(1, 1.2, .8); } return {lo, hi, c: lo.clone().add(hi).multiplyScalar(.5), r: lo.distanceTo(hi) / 2};
  }
  /* the list of what to draw from a pool: pieces that pass the test and are drawn from this pool (light or full) */
  fill(li, b, test, full = this.full, solid) { let n = 0, end = -1; const {parts, start, count, opaque} = b, S = li.s, C = li.c, L = b.light ? 0 : 1; for (let q = 0; q < parts.length; q++) if (full[parts[q]] === L && (!solid || opaque[q]) && test(parts[q])) { if (start[q] === end) C[n - 1] += count[q]; else { S[n] = start[q]; C[n++] = count[q]; } end = start[q] + count[q] * 4; } li.n = n; return n; }
  /* which pieces are on screen and big enough to see, and which of them need their full mesh: where the light one is further off than a part of a point of the screen */
  cull(px) {
    const c = this.cam, F = (this.fr ??= new THREE.Frustum()).setFromProjectionMatrix(tmpM.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)).planes, e = c.position, t2 = Math.tan(c.fov * Math.PI / 360), k = this.h / t2, flat = c.flat ? this.h / (t2 * c.focus) : 0, {pos, ball, mode, vis, full, has, off, want} = this, K = this.pr / 2 / this.sharp;
    const b = this.real || this.box, away = b ? Math.max(b.lo.x - e.x, e.x - b.hi.x, b.lo.y - e.y, e.y - b.hi.y, b.lo.z - e.z, e.z - b.hi.z) : 0, shut = this.closed && away > .3, cab = this.closed && this.cabin, air = cab && [e.x, e.y, e.z].every((x, q) => x > cab.lo[q] && x < cab.hi[q]) ? cab.out : null; want.clear();
    for (let i = 0; i < this.n; i++) {
      vis[i] = 0; if (!mode[i]) continue; const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2], r = ball[i * 4 + 3], d = flat ? 0 : Math.max(1e-6, Math.hypot(x - e.x, y - e.y, z - e.z) - r), fine = off[i] * K * (flat || k / d) > 1; full[i] = has[i] === 2 || fine && has[i] > 1 ? 1 : 0;
      if (air && air[i] || shut && r < d * .6 && !this.shows(i, x - e.x, y - e.y, z - e.z)) continue; let q = 0; for (; q < 6; q++) { const p = F[q], n = p.normal; if (n.x * x + n.y * y + n.z * z + p.constant < -r) break; } if (q < 6) continue;
      if (r * (flat || k / d) < px) continue; vis[i] = mode[i]; if (fine && has[i] === 1) want.add(i);
    }
    for (const b of this.batches) {
      const {parts, start, count, of} = b, L = b.light ? 0 : 1; for (const x of b.mats.values()) { x.n = 0; x.end = -1; }
      for (let q = 0; q < parts.length; q++) { const i = parts[q]; if (vis[i] !== 1 || full[i] !== L) continue; const x = of[q]; if (start[q] === x.end) x.c[x.n - 1] += count[q]; else { x.s[x.n] = start[q]; x.c[x.n++] = count[q]; } x.end = start[q] + count[q] * 4; }
      for (const x of b.mats.values()) { x.o.visible = x.n > 0; x.o._multiDrawCount = x.n; if (x.t) x.t._multiDrawCount = x.n; } b.mGhost.visible = (b.mGhost._multiDrawCount = this.fill(b.ghost, b, i => vis[i] === 2)) > 0;
    }
  }
  /** What shows of the closed car, by direction (car3d/inside.py): t = {d: the directions into the picture, m: {piece: bits}}. at: name -> number of a piece */
  setInside(t, at) { this.dirs = t.d; const lo = this.maskLo = new Uint32Array(this.n).fill(-1), hi = this.maskHi = new Uint32Array(this.n).fill(-1); for (const k in t.m) { const i = at(k), h = t.m[k].padStart(16, '0'); if (i === undefined) continue; hi[i] = parseInt(h.slice(0, 8), 16); lo[i] = parseInt(h.slice(8), 16); } }
  /* does this piece of the closed car show when one looks along x, y, z? */
  shows(i, x, y, z) { const lo = this.maskLo[i], hi = this.maskHi[i]; if (!lo && !hi) return false; if ((lo & hi) >>> 0 === 0xffffffff) return true; const D = this.dirs; let k = 0, b = -9e9; for (let q = 0; q < D.length; q++) { const d = D[q], s = d[0] * x + d[1] * y + d[2] * z; if (s > b) { b = s; k = q; } } return !!(k < 32 ? lo >>> k & 1 : hi >>> (k - 32) & 1); }
  /* deep (on a telephone): pieces inside the closed car that need no shadow of their own; */
  /* which pieces throw a shadow into what this lamp (0 key, 1 sky) covers: within its beam and bigger than a point of its map, light ones where that is finer than the map */
  casters(n, c, r, d, px) {
    const {pos, ball, mode, has, off, closed, fullS} = this, least = px * (this.live && this.small ? 1.5 : .5), sharp = this.live && !this.small, v = this.casts ??= new Uint8Array(this.n), R = r * 1.4143;
    for (let i = 0; i < this.n; i++) { v[i] = 0; if (mode[i] !== 1) continue; if (sharp && has[i] === 1 && off[i] > px * .75 && Math.hypot(pos[i * 3] - c.x, pos[i * 3 + 1] - c.y, pos[i * 3 + 2] - c.z) < r + ball[i * 4 + 3]) this.want.add(i); if (closed && (this.deep?.[i] || !this.shows(i, -d.x, -d.y, -d.z))) continue; const b = ball[i * 4 + 3]; if (b < least) continue; const x = pos[i * 3] - c.x, y = pos[i * 3 + 1] - c.y, z = pos[i * 3 + 2] - c.z, t = x * d.x + y * d.y + z * d.z, q = R + b; if (x * x + y * y + z * z - t * t > q * q) continue; v[i] = 1; fullS[i] = has[i] === 2 || has[i] === 3 && off[i] > px * .75 ? 1 : 0; }
    for (const b of this.batches) this.fill(b.shadow[n], b, i => v[i], fullS, true);
  }
  /* what the shadow maps have to cover: everything, or close up only what is near the point looked at, so that shadows stay sharp */
  fit() { const b = this.box, B = Math.min(b.r, 9), r = Math.max(.02, this.dist * 5); return r < B * .8 ? {c: this.aim.clone(), r} : {c: b.c, r: B}; }
  shadows(n) {
    this.live = !n;          // while something moves a telephone leaves out the shadows of very small pieces
    const b = this.box, B = Math.min(b.r, 9), f = this.fit(), r = f.r, c = f.c, away = B * 2.2 + (r < B ? c.distanceTo(b.c) : 0), put = (l, d) => { l.target.position.copy(c); l.position.copy(c).addScaledVector(d, away); l.target.updateMatrixWorld(); l.updateMatrixWorld(); const k = l.shadow.camera, far = away + r + B * 1.8 + .5; k.left = k.bottom = -r; k.right = k.top = r; k.near = B * .01; k.far = far; k.updateProjectionMatrix(); const px = r * 2 / l.shadow.mapSize.x; this.casters(l === this.sky ? 1 : 0, c, r, d, px); l.shadow.normalBias = px * 1.6; l.shadow.bias = -1.5 * px / far; };
    const h = (i, b) => { let f = 1, x = 0; while (i) { f /= b; x += f * (i % b); i = Math.floor(i / b); } return x; };
    put(this.key, new V3(-.42 + (n ? (h(n, 5) - .5) * .5 : 0), 1, .5 + (n ? (h(n, 7) - .5) * .5 : 0)).normalize()); if (n) { const u = h(n, 2), a = 6.28318 * h(n, 3), s = Math.sqrt(u); put(this.sky, new V3(s * Math.cos(a), Math.sqrt(1 - u) + .06, s * Math.sin(a)).normalize()); }
    this.key.shadow.needsUpdate = this.r.shadowMap.needsUpdate = true; if (n || !this.skyOnce) this.sky.shadow.needsUpdate = this.skyOnce = true;
  }
  size(w, h, pr) { this.w = w; this.h = h; this.pr = pr; this.W = Math.round(w * pr); this.H = Math.round(h * pr); this.r.setSize(this.W, this.H, false); this.cam.aspect = w / h; for (const k of ['a1', 'ao1', 'acc', 'mask']) this.rt[k].setSize(this.W, this.H); this.sizeLive(); }
  sizeLive() { const a = Math.max(2, Math.round(this.W * this.scale)), b = Math.max(2, Math.round(this.H * this.scale)); for (const k of ['a0', 'ao0', 'live']) this.rt[k].setSize(a, b); }
  quad(p, to) { this.r.setRenderTarget(to); this.r.render(p.s, this.qc); }
  shoot(A, AO, out, n, aoK) {
    const {r, cam} = this, {near, far} = cam; if (this.cut) this.caps.draw(n ? 'acc' : 'live', A.width, A.height); else this.caps.hide(); r.setRenderTarget(A); r.setClearColor(0, 0); r.clear();
    if (!cam.flat && near < .0025) for (const [a, b] of [[near * 1500, far], [near, near * 1505]]) { cam.near = a; cam.far = b; cam.updateProjectionMatrix(); this.cull(n ? .7 : 2); if (this.cut) this.caps.clip(); r.clearDepth(); r.render(this.scene, cam); }          // very close up: far and near things one after the other, or the depth would be too coarse for one of them
    else r.render(this.scene, cam); this.last = {...r.info.render};
    if (aoK) { const u = this.ao.u, e = cam.projectionMatrix.elements; u.tDepth.value = A.depthTexture; u.uP.value.set(e[0], e[5]); u.uPx.value.set(1 / A.width, 1 / A.height); u.uC.value.set(cam.near, cam.far); u.uFlat.value = cam.flat ? 1 : 0; u.uSeed.value = n; u.uR.value = Math.max(4e-5, Math.min(.16, this.dist * .035)); this.quad(this.ao, AO); }
    const u = this.res.u; u.tCol.value = A.texture; u.tAO.value = AO.texture; u.uPx.value.set(1 / A.width, 1 / A.height); u.uAO.value = aoK; u.uAlpha.value = n ? 1 / n : 1; this.quad(this.res, out); if (cam.near !== near || cam.far !== far) { cam.near = near; cam.far = far; cam.updateProjectionMatrix(); }
  }
  /** Draws one frame: fresh = something changed; otherwise the still picture gets one step better. Returns true while it can still get better. */
  frame(fresh, target) {
    const {r, cam} = this; r.info.reset(); this.dist = cam.focus = cam.position.distanceTo(target); this.aim = target; if (fresh && !this.stale && this.box && this.lit) { const f = this.fit(), l = this.lit; if (f.r > l.r * 1.6 || f.r < l.r / 1.6 || f.c.distanceTo(l.c) > l.r * .25) this.stale = true; }
    if (fresh) {
      if (this.count) this.stale = true;                          // the shadows of the refined picture were cast from another direction
      this.depth(this.dist); cam.clearViewOffset(); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); if (this.stale || !this.box) this.box = this.bounds();
      this.floor.visible = this.ground && cam.position.y > .02 && this.box.lo.y < .12; this.pool.visible = this.dark && this.floor.visible && this.pool.material.uniforms.uB.value.length() > .01; this.head.position.copy(cam.position); this.head.target.position.copy(target); this.head.target.updateMatrixWorld(); this.head.updateMatrixWorld();
      this.cull(2); this.u.uEnvD.value = 1; this.sky.intensity = 0; const lag = this.small && this.lit && !this.count && !this.soft && ++this.turn % 3; if (this.stale && !lag) { this.shadows(0); this.lit = this.fit(); this.stale = false; } this.count = 0; this.maskDirty = true; this.shoot(this.rt.a0, this.rt.ao0, this.rt.live, 0, this.dark ? .5 : this.soft ? 0 : .9);
    } else if (this.count < this.max) {
      const n = ++this.count; if (n === 1) this.cull(.7);
      cam.setViewOffset(this.W, this.H, n * .7549 % 1 - .5, n * .5698 % 1 - .5, this.W, this.H); const f = this.dark ? 0 : cam.position.y < .1 ? .3 : .5; this.u.uEnvD.value = 1 - f; this.sky.intensity = f * 3.6; this.shadows(n + 3); this.lit = this.fit();
      this.shoot(this.rt.a1, this.rt.ao1, this.rt.acc, n, this.dark ? .5 : .7); cam.clearViewOffset();
    }
    if (this.maskDirty) this.mask();
    const u = this.fin.u; u.tLive.value = this.rt.live.texture; u.tAcc.value = this.rt.acc.texture; u.tMask.value = this.rt.mask.texture; u.uMix.value = Math.min(1, this.count / Math.max(1, Math.min(12, this.max))); u.uPx.value.set(this.pr / this.W, this.pr / this.H); u.uHasMask.value = this.hasMask ? 1 : 0; this.quad(this.fin, null); if (this.soft) r.readRenderTargetPixels(this.rt.pick, 0, 0, 1, 1, this.px ??= new Float32Array(4));     // wait for the picture, so that none pile up
    return this.count < this.max;
  }
  mask() {
    this.maskDirty = false; const {r, cam, sel, mode} = this; this.hasMask = sel.some((x, i) => x && mode[i]); if (!this.hasMask) return;
    r.setRenderTarget(this.rt.mask); r.setClearColor(0, 0); r.clear(); for (const [bit, c] of [[1, [1, 0, 0]], [2, [0, 1, 0]]]) { let any = 0; for (const b of this.batches) { const n = b.mMask._multiDrawCount = this.fill(b.mask, b, i => (sel[i] & bit) && mode[i]); b.mMask.visible = n > 0; any += n; } if (any) { this.mMask.uniforms.uC.value.set(...c); if (this.cut) { this.caps.u.uC.value.set(...c); this.caps.u.uBit.value = bit; } r.render(this.maskScene, cam); } }
  }
  ids(skip, to) {
    const {r, pos, ball} = this, w = to.width, h = to.height, F = (this.fr ??= new THREE.Frustum()).setFromProjectionMatrix(tmpM.multiplyMatrices(this.cam.projectionMatrix, this.cam.matrixWorldInverse)).planes, near = i => { for (let q = 0; q < 6; q++) { const p = F[q], n = p.normal; if (n.x * pos[i * 3] + n.y * pos[i * 3 + 1] + n.z * pos[i * 3 + 2] + p.constant < -ball[i * 4 + 3]) return false; } return true; };          // only what the ray may meet
    for (const b of this.batches) { const n = b.mPick._multiDrawCount = this.fill(b.mask, b, i => this.mode[i] === 1 && !(skip && skip.has(i)) && near(i)); b.mPick.visible = n > 0; } if (this.cut) this.caps.draw(to === this.rt.see ? 'see' : 'pick', w, h, skip); r.setRenderTarget(to); r.setClearColor(0, 0); r.clear(); r.render(this.pickScene, this.cam);
    const a = new Float32Array(w * h * 4); r.readRenderTargetPixels(to, 0, 0, w, h, a); r.setRenderTarget(null); return a;
  }
  /** What is at x, y (css pixels), or very near it: {i: the piece, d: its distance along the view}, or null. skip: pieces to look through. */
  /** The nearest and the furthest one sees, for a picture whose middle is so far away. */
  depth(d) { const c = this.cam; if (c.flat) { c.near = -12; c.far = 24; } else { c.near = Math.max(1.5e-5, Math.min(.12, d * .04)); c.far = Math.max(40, d * 3); } }
  hit(x, y, skip) { const S = 9, c = this.cam; c.setViewOffset(this.w, this.h, x - S / 2, y - S / 2, S, S); const a = this.ids(skip, this.rt.pick); c.clearViewOffset(); let best = null, bd = 99; for (let k = 0; k < S * S; k++) { const d = Math.hypot(k % S - 4, (k / S | 0) - 4); if (a[k * 4] > .5 && d < bd) { bd = d; best = {i: Math.round(a[k * 4]) - 1, d: a[k * 4 + 1]}; } } return best; }
  pick(x, y, skip) { return this.hit(x, y, skip)?.i ?? -1; }
  /** The pieces one can see now (coarse). While only hidden pieces move the picture can stay as it is. */
  look() { this.rt.see.setSize(200, Math.max(20, Math.round(200 * this.h / this.w))); this.cam.clearViewOffset(); const a = this.ids(null, this.rt.see), s = new Set(); for (let k = 0; k < a.length; k += 4) s.add(a[k] - 1); return s; }
  /** The live picture's sharpness follows the speed of the machine. dt: ms since the last frame while something moves. */
  tune(dt) {
    if (this.soft || dt > 400) return; const s = this.scale, now = performance.now(); this.ema = this.ema ? this.ema * .85 + dt * .15 : 18; if (now - this.failT > 8000) this.failed = 9;
    if (this.ema > 27 && s > .5) { this.failed = s; this.failT = now; this.scale = Math.max(.5, s - .15); this.ema = 20; } else if (this.ema < 18.5 && s < 1 && s + .1 < this.failed) { this.scale = Math.min(1, s + .1); this.ema = 20; }
    if (s !== this.scale) this.sizeLive(); if (this.ema > 60) this.max = Math.min(this.max, 10);
  }
  stats() { return {calls: this.last?.calls, triangles: this.last?.triangles, batches: this.batches.length, held: this.batches.reduce((n, b) => n + b.tris, 0), light: this.batches.reduce((n, b) => n + (b.light ? b.tris : 0), 0), bytes: this.batches.reduce((n, b) => n + b.maxV * 20 + b.maxI * 4, 0), shadow: this.batches.reduce((n, b) => n + [0, 1].reduce((n, k) => { for (let i = 0; i < b.shadow[k].n; i++) n += b.shadow[k].c[i] / 3; return n; }, 0), 0), wait: this.want.size}; }
}
