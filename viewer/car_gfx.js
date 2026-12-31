/* Drawing for car.html. Thousands of pieces are kept in few draw calls: every system's pieces of one material share one buffer, each vertex
   knows its piece, and a small texture holds where each piece is (matrix) and how it glows. three.js calls that a batched mesh; the buffers and
   the lists of pieces to draw are made here. A still picture is refined over some frames: smooth edges, soft shadows, light from the whole sky. */
import * as THREE from 'three';

const W = 256;                                                   // width of the per-piece textures
const V3 = THREE.Vector3, tmpM = new THREE.Matrix4();
/* surface texture by material name: [name, tile in car/tex/detail.webp, its size in metres, relief, change of gloss, change of colour] (car3d/textures.py) */
const LAYERS = 10, DETAIL = [
  [/^(cast_|exhaust|friction)/, 0, .035, .38, .25, .2], [/^(mach_alu|steel|zinc|brass|copper|spring|black_paint)/, 1, .07, .1, .4, .05], [/plastic(?!_gloss)/, 2, .03, .24, .2, .06], [/^(vinyl|leather)/, 3, .045, .5, .3, .12],
  [/^cloth/, 4, .05, .6, .1, .3], [/^carpet/, 5, .06, 1, 0, .6], [/^(rubber|tyre|hose|gasket|underseal|primer)/, 6, .06, .3, .2, .12], [/^soft_top/, 7, .07, .5, .1, .25], [/^lens_(red|amber)/, 4, .11, .22, 0, 0], [/^paint$/, 8, .016, 0, 0, 0],
];
const TINT = [[0, 0, 0, 0], [1, .15, 0, .82], [.01, .17, 1, .75], [1, .5, 0, .8], [0, .34, .07, .8]];     // marks on pieces: the way of the power through the gearbox

const PARS_V = `
uniform sampler2D tState; varying vec4 vSt; varying vec3 vOP, vON, vWP; varying mat3 vO2V;`;
const MAIN_V = `
#ifdef USE_BATCHING
  { int pi = int(batchId); vSt = texelFetch(tState, ivec2(pi % ${W}, pi / ${W}), 0); vOP = position; vON = normal; vO2V = mat3(viewMatrix) * mat3(batchingMatrix); vWP = (batchingMatrix * vec4(position, 1.)).xyz; }
#endif`;
const CUT = `
#ifdef CUT
  if (dot(uCut.xyz, vWP) > uCut.w) discard;
#endif
`;
const PARS_F = `
uniform mediump sampler2DArray tDetail; uniform vec4 uDet, uCut; uniform float uLayer, uFlake, uEnvD, uSmudge, uGlass; uniform vec3 uSel, uGlow; uniform vec4 uTint[5];
varying vec4 vSt; varying vec3 vOP, vON, vWP; varying mat3 vO2V;`;
const DETAIL_F = `
{ vec3 w3 = pow(abs(vON), vec3(5.)); w3 /= w3.x + w3.y + w3.z + 1e-5;
  if (uDet.y + uDet.z + uDet.w > 0.) { vec3 p3 = vOP / uDet.x;
    vec3 sx = texture(tDetail, vec3(p3.zy, uLayer)).xyz * 2. - 1., sy = texture(tDetail, vec3(p3.xz, uLayer)).xyz * 2. - 1., sz = texture(tDetail, vec3(p3.xy, uLayer)).xyz * 2. - 1.;
    float h3 = sx.z * w3.x + sy.z * w3.y + sz.z * w3.z; vec3 d3 = vec3(0., sx.y, sx.x) * w3.x + vec3(sy.x, 0., sy.y) * w3.y + vec3(sz.xy, 0.) * w3.z;
    normal = normalize(normal + vO2V * d3 * uDet.y); roughnessFactor = clamp(roughnessFactor * (1. - h3 * uDet.z), .03, 1.); diffuseColor.rgb *= max(0., 1. + h3 * uDet.w * 2.); }
  vec2 u3 = w3.x > .5 ? vOP.zy : w3.y > .5 ? vOP.xz : vOP.xy;
  if (uSmudge > 0.) { float s3 = texture(tDetail, vec3(u3 / .55, 9.)).z * 2. - 1.; roughnessFactor = clamp(roughnessFactor + s3 * uSmudge, .03, 1.); diffuseColor.rgb *= 1. + s3 * uSmudge * .5; }
  if (uFlake > 0.) { vec3 f3 = texture(tDetail, vec3(u3 / uDet.x, 8.)).xyz * 2. - 1.; normal = normalize(normal + f3 * uFlake); } }
{ float b3 = vSt.b * 255.; totalEmissiveRadiance += uGlow * dot(vSt.rg, uSel.xy) + uSel.z * (b3 > 127.5 ? vec3(5., 1.5, .05) * (b3 - 128.) / 127. : uGlow * b3 / 127.); }          // behind clear glass: a white bulb, or an amber one`;
const OUT_F = `
#ifdef CUT
  if (!gl_FrontFacing && uGlass < .5) outgoingLight = mix(diffuse, vec3(.9), .28) * .62 + .02;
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
const AO_F = `varying vec2 vUv; uniform sampler2D tDepth; uniform vec2 uP, uPx, uC; uniform float uSeed, uR;
float Z(vec2 u) { float d = texture2D(tDepth, u).x; return uC.x * uC.y / (uC.y - d * (uC.y - uC.x)); }
vec3 P(vec2 u) { float z = Z(u); return vec3((u * 2. - 1.) * z / uP, -z); }
void main() {
  float d0 = texture2D(tDepth, vUv).x; if (d0 >= .99999) { gl_FragColor = vec4(1.); return; }
  vec3 c = P(vUv), r = P(vUv + vec2(uPx.x, 0.)) - c, l = c - P(vUv - vec2(uPx.x, 0.)), t = P(vUv + vec2(0., uPx.y)) - c, b = c - P(vUv - vec2(0., uPx.y));
  vec3 n = normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(t.z) < abs(b.z) ? t : b)); if (dot(n, c) > 0.) n = -n;
  float rad = clamp(uR * uP.y * .5 / -c.z, 3. * uPx.y, .25), a = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy + uSeed * 5.588, vec2(.06711056, .00583715)))), s = 0.;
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

export class Gfx {
  constructor(canvas, gl, n, o = {}) {
    this.n = n; this.small = !!o.small; this.soft = !!o.soft;     // soft: no graphics card (tests), keep it cheap
    const r = this.r = new THREE.WebGLRenderer({canvas, context: gl, antialias: false, alpha: false});
    r.setPixelRatio(1); r.autoClear = false; r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = false; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.pickScene = new THREE.Scene(); this.maskScene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(30, 1, .02, 60); this.batches = []; this.belts = []; this.mats = new Map();
    // per piece: matrix, glow and mark, what to draw (0 nothing, 1 solid, 2 see-through), its ball
    const H = Math.max(1, Math.ceil(n * 4 / W)), h2 = Math.max(1, Math.ceil(n / W)), data = (a, h, t) => { const x = new THREE.DataTexture(a, W, h, THREE.RGBAFormat, t); x.needsUpdate = true; return x; };
    this.mat = new Float32Array(W * H * 4); this.tMat = data(this.mat, H, THREE.FloatType); this.st = new Uint8Array(W * h2 * 4); this.tSt = data(this.st, h2, THREE.UnsignedByteType);
    this.mode = new Uint8Array(n); this.sel = new Uint8Array(n); this.ball = new Float32Array(n * 4); this.pos = new Float32Array(n * 3); this.vis = new Uint8Array(n);
    for (let i = 0; i < n; i++) this.setMatrix(i, tmpM.identity());
    const t = new THREE.DataArrayTexture(new Uint8Array(LAYERS * 4).fill(128), 1, 1, LAYERS); t.needsUpdate = true;
    this.u = {tState: {value: this.tSt}, tDetail: {value: t}, uCut: {value: new THREE.Vector4(0, 1, 0, 9)}, uEnvD: {value: 1}, uTint: {value: TINT.map(c => new THREE.Vector4(...c))}};
    this.cut = false; this.dark = false; this.paint = {hex: 'b00e15', metal: 0, flake: 0}; this.scale = this.soft ? .6 : this.small ? .8 : 1; this.stale = true; this.ground = true; this.maskDirty = true;
    this.count = 0; this.max = this.soft ? 6 : this.small ? 16 : 28; this.lights(); this.passes(); this.special();
  }
  async textures(url) {
    const im = await createImageBitmap(await (await fetch(url)).blob()), s = im.width, c = document.createElement('canvas'); c.width = s; c.height = im.height; const x = c.getContext('2d', {willReadFrequently: true}); x.drawImage(im, 0, 0);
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
    room.material.color.setScalar(.1); env.children.slice(1).forEach((m, i) => m.material.color.multiplyScalar(i < 2 ? .14 : .07)); this.envDark = pm.fromScene(env, .008).texture; pm.dispose();     // the same room at night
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
    this.qc = new THREE.Camera(); this.ao = pass(AO_F, {tDepth: v(null), uP: v2(), uPx: v2(), uC: v2(), uSeed: v(0), uR: v(.1)});
    this.res = pass(RESOLVE_F, {tCol: v(null), tAO: v(null), uPx: v2(), uBg: col(1), uAO: v(1), uAlpha: v(1), uExp: v(1.15)}, {transparent: true, blending: THREE.NormalBlending});
    this.fin = pass(FINAL_F, {tLive: v(null), tAcc: v(null), tMask: v(null), uMix: v(0), uHasMask: v(0), uPx: v2(), uLine: col(0), uHalo: col(1)});
    const B = THREE.UnsignedByteType, T = (o = {}) => new THREE.WebGLRenderTarget(4, 4, {type: THREE.HalfFloatType, depthBuffer: false, ...o}), near = {type: B, depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter}; this.rt = {};
    for (const k of ['a0', 'a1']) { this.rt[k] = T({depthBuffer: true, samples: this.soft ? 0 : 4}); this.rt[k].depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); }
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
    this.mPick = new THREE.ShaderMaterial({...D, uniforms: {...base}, blending: THREE.NoBlending, fragmentShader: cut + `void main() { ${CUT} float i = floor(vId + 1.5); gl_FragColor = vec4(mod(i, 256.), mod(floor(i / 256.), 256.), floor(i / 65536.), 255.) / 255.; }`});
    this.mMask = new THREE.ShaderMaterial({...D, uniforms: {...base, uC: {value: new V3()}}, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, transparent: true, fragmentShader: cut + `uniform vec3 uC; void main() { ${CUT} gl_FragColor = vec4(uC, 1.); }`});
    this.mGhost = new THREE.ShaderMaterial({...D, uniforms: {...base, uG: {value: new THREE.Vector4(.2, .26, .32, 1)}}, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      fragmentShader: cut + `uniform vec4 uG; void main() { ${CUT} float f = 1. - abs(dot(normalize(vN), normalize(vV))); float a = (.035 + .4 * f * f * f) * uG.a; gl_FragColor = vec4(uG.rgb * a, a); }`});
    this.mDepth = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide}); this.mDepth.onBeforeCompile = s => { s.uniforms.uCut = this.u.uCut; s.vertexShader = 'varying vec3 vWP;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n#ifdef USE_BATCHING\nvWP = (batchingMatrix * vec4(position, 1.)).xyz;\n#endif'); s.fragmentShader = 'uniform vec4 uCut; varying vec3 vWP;\n' + s.fragmentShader.replace('void main() {', 'void main() {' + CUT); };
    this.extra = [this.mPick, this.mMask, this.mGhost, this.mDepth];
  }

  /* ---- materials by the names of car3d/lib.py; colour, metal and gloss come with the model */
  material(name, src) {
    let m = this.mats.get(name); if (m) return m;
    const glass = /^(glass|lens|fluid|natural)/.test(name), paint = name === 'paint', coat = paint || /gloss|^label/.test(name), cloth = /^(cloth|soft_top|carpet)/.test(name), d = DETAIL.find(x => x[0].test(name));
    const c = src?.color?.clone() ?? new THREE.Color(.5, .5, .5), P = {color: c, metalness: src?.metalness ?? 0, roughness: Math.max(.03, src?.roughness ?? .5), side: THREE.DoubleSide};
    if (glass) Object.assign(P, {transparent: true, opacity: src?.opacity ?? .3, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor}); if (/^glass/.test(name)) P.opacity = {glass: .1, glass_cover: .015}[name] ?? .05;
    if (/^glass/.test(name)) P.side = THREE.FrontSide;          // a pane has two faces: only the near one shines
    if (/^lens_(red|amber)/.test(name)) { P.opacity = .86; P.depthWrite = true; }
    if (coat) Object.assign(P, {clearcoat: paint ? 1 : .6, clearcoatRoughness: paint ? .025 : .12, specularIntensity: paint ? .25 : 1}); if (cloth) Object.assign(P, {sheen: .5, sheenRoughness: .6, sheenColor: c.clone().multiplyScalar(2.2).addScalar(.02)});
    m = coat || cloth ? new THREE.MeshPhysicalMaterial(P) : new THREE.MeshStandardMaterial(P); m.name = name; m.envMapIntensity = {gauge_face: .3, glass: .6}[name] ?? 1;          // little light gets to the gauges inside the car: they and their cover (glass_cover, uGlass 3) hardly shine
    const sel = /amber/.test(name) ? [0, 1, 0] : /red/.test(name) ? [1, 0, 0] : /lens|glass_clear|reflector|filament|gauge_face|natural/.test(name) ? [0, 0, 1] : [0, 0, 0], glow = /amber/.test(name) ? [5, 1.5, .05] : /red/.test(name) ? [4.5, .1, .06] : name === 'filament' ? [30, 22, 12] : name === 'gauge_face' ? [.35, .3, .2] : [5, 4.4, 3.2];
    const u = {...this.u, uDet: {value: new THREE.Vector4(d ? d[2] : 1, d ? d[3] : 0, d ? d[4] : 0, d ? d[5] : 0)}, uLayer: {value: d ? d[1] : 0}, uFlake: {value: 0}, uSmudge: {value: glass ? 0 : paint ? .015 : P.metalness > .5 ? .1 : .06}, uGlass: {value: name === 'glass_cover' ? 3 : /^glass/.test(name) ? 2 : glass ? 1 : 0}, uSel: {value: new V3(...sel)}, uGlow: {value: new V3(...glow)}};
    m.userData.u = u; m.onBeforeCompile = s => {
      Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + PARS_V).replace('#include <project_vertex>', '#include <project_vertex>' + MAIN_V);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + PARS_F).replace('#include <clipping_planes_fragment>', CUT).replace('#include <emissivemap_fragment>', DETAIL_F).replace('#include <lights_fragment_begin>', LIGHTS_F).replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\niblIrradiance *= uEnvD;').replace('#include <opaque_fragment>', OUT_F);
    }; m.customProgramCacheKey = () => 'car';
    if (this.cut) m.defines = {...m.defines, CUT: 1};
    this.mats.set(name, m); if (/^paint/.test(name)) this.setPaint(this.paint); return m;
  }
  setPaint(p) {
    this.paint = p; const c = new THREE.Color('#' + p.hex), m = this.mats.get('paint'), u = this.mats.get('paint_under');
    if (m) { m.color.copy(c); m.metalness = p.metal; m.roughness = p.metal ? .42 : .5; m.userData.u.uFlake.value = p.flake; } if (u) u.color.copy(c).multiplyScalar(.72);
  }
  setCut(plane) {          // plane: Vector4 (direction, distance) or null
    const on = !!plane; if (on) this.u.uCut.value.copy(plane); if (on !== this.cut) { this.cut = on; for (const m of [...this.mats.values(), ...this.extra]) { m.defines = {...m.defines}; if (on) m.defines.CUT = 1; else delete m.defines.CUT; m.needsUpdate = true; } } this.stale = true;
  }
  setDark(on) { this.dark = on; this.scene.environment = on ? this.envDark : this.env; this.key.intensity = on ? .16 : 1.7; this.head.intensity = on ? .06 : .35; this.res.u.uBg.value.setScalar(on ? .004 : 1); this.fin.u.uLine.value.setScalar(on ? 1 : 0); this.fin.u.uHalo.value.setScalar(on ? 0 : 1); this.mGhost.uniforms.uG.value.set(...(on ? [.5, .6, .7, .7] : [.2, .26, .32, 1])); this.floor.material.opacity = on ? .2 : .55; this.stale = true; }

  /* ---- pieces. prims: [{part, name, src, pos, nor, idx, m (Matrix4)}] of one system */
  async add(prims, breathe) {
    const by = new Map(); for (const p of prims) { const k = p.name + (p.belt ? '|' + p.part : ''), l = by.get(k); if (l) l.push(p); else by.set(k, [p]); }
    const n3 = new THREE.Matrix3(), made = []; let t0 = performance.now();
    for (const l of by.values()) { const name = l[0].name, belt = l[0].belt;
      l.sort((a, b) => a.part - b.part); let nv = 0, ni = 0; for (const p of l) { nv += p.pos.count; ni += p.idx ? p.idx.count : p.pos.count; }
      const P = new Float32Array(nv * 3), N = new Int8Array(nv * 4), B = this.n > 65535 ? new Uint32Array(nv) : new Uint16Array(nv), I = new Uint32Array(ni), L = l.length, parts = new Int32Array(L), start = new Int32Array(L), count = new Int32Array(L); let v = 0, i = 0;
      for (let q = 0; q < L; q++) {
        const p = l[q], a = p.pos.array, na = p.nor.array, c = p.pos.count, e = p.m.elements, flip = p.m.determinant() < 0, s = p.nor.itemSize, m = p.idx ? p.idx.count : c, g = n3.getNormalMatrix(p.m).elements, ix = p.idx?.array;
        for (let k = 0, o = v; k < c; k++, o++) {
          const x = a[k * 3], y = a[k * 3 + 1], z = a[k * 3 + 2]; P[o * 3] = e[0] * x + e[4] * y + e[8] * z + e[12]; P[o * 3 + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; P[o * 3 + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
          const X = na[k * s], Y = na[k * s + 1], Z = na[k * s + 2], U = g[0] * X + g[3] * Y + g[6] * Z, T = g[1] * X + g[4] * Y + g[7] * Z, R = g[2] * X + g[5] * Y + g[8] * Z, f = 127 / (Math.sqrt(U * U + T * T + R * R) || 1); N[o * 4] = U * f; N[o * 4 + 1] = T * f; N[o * 4 + 2] = R * f;
        }
        B.fill(p.part, v, v + c); parts[q] = p.part; start[q] = i * 4; count[q] = m;
        if (!ix) for (let k = 0; k < m; k++) I[i + k] = v + k; else if (flip) for (let k = 0; k < m; k += 3) { I[i + k] = ix[k] + v; I[i + k + 1] = ix[k + 2] + v; I[i + k + 2] = ix[k + 1] + v; } else for (let k = 0; k < m; k++) I[i + k] = ix[k] + v;
        v += c; i += m; if (performance.now() - t0 > 12) { await breathe(); t0 = performance.now(); }
      }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); geo.setAttribute('batchId', new THREE.BufferAttribute(B, 1)); geo.setIndex(new THREE.BufferAttribute(I, 1)); geo.boundingSphere = new THREE.Sphere(new V3(), 100);
      if (belt) { this.belts.push(this.belt(belt, geo)); geo.attributes.position.setUsage(THREE.DynamicDrawUsage); geo.attributes.normal.setUsage(THREE.DynamicDrawUsage); }
      for (const at of belt ? [geo.attributes.batchId, geo.index] : [geo.attributes.position, geo.attributes.normal, geo.attributes.batchId, geo.index]) at.onUpload(function () { this.array = new this.array.constructor(1); });      // the graphics card has it now
      const mat = this.material(name, l[0].src), glass = !!mat.userData.u.uGlass.value, list = () => ({s: new Int32Array(L), c: new Int32Array(L), n: 0}), b = {name, glass, parts, start, count, tris: ni / 3, solid: list(), ghost: list(), shadow: list(), mask: list()};
      const use = (o, li) => { o._multiDrawStarts = li.s; o._multiDrawCounts = li.c; o._multiDrawCount = li.n; }, mk = (mt, li, scene) => { const o = new THREE.Mesh(geo, mt); o.isBatchedMesh = true; o._matricesTexture = this.tMat; o.frustumCulled = false; o.matrixAutoUpdate = false; use(o, li); o.visible = false; scene.add(o); return o; };
      const o = b.mSolid = mk(mat, b.solid, this.scene); b.mGhost = mk(this.mGhost, b.ghost, this.scene); b.mPick = mk(this.mPick, b.mask, this.pickScene); b.mMask = mk(this.mMask, b.mask, this.maskScene); b.mGhost.renderOrder = 3; if (glass) o.renderOrder = /^lens_(red|amber)/.test(name) ? 1 : name === 'glass' ? 5 : 4;
      o.receiveShadow = true; o.castShadow = !glass; o.customDepthMaterial = this.mDepth; o.onBeforeShadow = () => use(o, b.shadow); o.onBeforeRender = () => use(o, b.solid); made.push(b);
      await breathe(); t0 = performance.now();
    }
    this.batches.push(...made); this.stale = true;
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
  setTint(i, t) { if (this.st[i * 4 + 3] !== t) { this.st[i * 4 + 3] = t; this.tSt.needsUpdate = true; } }

  bounds() {
    const lo = new V3(9e9, 9e9, 9e9), hi = lo.clone().negate(), p = this.pos; let k = 0;
    for (let i = 0; i < this.n; i++) if (this.mode[i] === 1) { k++; const r = this.ball[i * 4 + 3], x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2]; lo.set(Math.min(lo.x, x - r), Math.min(lo.y, y - r), Math.min(lo.z, z - r)); hi.set(Math.max(hi.x, x + r), Math.max(hi.y, y + r), Math.max(hi.z, z + r)); }
    if (!k) { lo.set(-1, 0, -3.2); hi.set(1, 1.2, .8); } return {lo, hi, c: lo.clone().add(hi).multiplyScalar(.5), r: lo.distanceTo(hi) / 2};
  }
  fill(li, b, test) { let n = 0, end = -1; const {parts, start, count} = b, S = li.s, C = li.c; for (let q = 0; q < parts.length; q++) if (test(parts[q])) { if (start[q] === end) C[n - 1] += count[q]; else { S[n] = start[q]; C[n++] = count[q]; } end = start[q] + count[q] * 4; } li.n = n; return n; }
  /* which pieces are on screen and big enough to see */
  cull(px) {
    const c = this.cam, F = (this.fr ??= new THREE.Frustum()).setFromProjectionMatrix(tmpM.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)).planes, e = c.position, k = this.h / Math.tan(c.fov * Math.PI / 360), {pos, ball, mode, vis} = this;
    for (let i = 0; i < this.n; i++) {
      vis[i] = 0; if (!mode[i]) continue; const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2], r = ball[i * 4 + 3]; let q = 0; for (; q < 6; q++) { const p = F[q], n = p.normal; if (n.x * x + n.y * y + n.z * z + p.constant < -r) break; } if (q < 6) continue;
      const d = Math.hypot(x - e.x, y - e.y, z - e.z) - r; if (d > 0 && r / d * k < px) continue; vis[i] = mode[i];
    }
    for (const b of this.batches) { b.mSolid.visible = this.fill(b.solid, b, i => vis[i] === 1) > 0; b.mGhost.visible = (b.mGhost._multiDrawCount = this.fill(b.ghost, b, i => vis[i] === 2)) > 0; if (this.stale && !b.glass && this.fill(b.shadow, b, i => mode[i] === 1)) b.mSolid.visible = true; }
  }
  shadows(n) {
    const b = this.box, r = Math.min(b.r, 4), c = b.c, put = (l, d) => { l.target.position.copy(c); l.position.copy(c).addScaledVector(d, r * 2.2); l.target.updateMatrixWorld(); l.updateMatrixWorld(); const k = l.shadow.camera; k.left = k.bottom = -r; k.right = k.top = r; k.near = r * .4; k.far = r * 4 + .5; k.updateProjectionMatrix(); l.shadow.normalBias = r / l.shadow.mapSize.x * 3.2; };
    const h = (i, b) => { let f = 1, x = 0; while (i) { f /= b; x += f * (i % b); i = Math.floor(i / b); } return x; };
    put(this.key, new V3(-.42 + (n ? (h(n, 5) - .5) * .5 : 0), 1, .5 + (n ? (h(n, 7) - .5) * .5 : 0)).normalize()); if (n) { const u = h(n, 2), a = 6.28318 * h(n, 3), s = Math.sqrt(u); put(this.sky, new V3(s * Math.cos(a), Math.sqrt(1 - u) + .06, s * Math.sin(a)).normalize()); }
    this.key.shadow.needsUpdate = this.r.shadowMap.needsUpdate = true; if (n || !this.skyOnce) this.sky.shadow.needsUpdate = this.skyOnce = true;
  }
  size(w, h, pr) { this.w = w; this.h = h; this.pr = pr; this.W = Math.round(w * pr); this.H = Math.round(h * pr); this.r.setSize(this.W, this.H, false); this.cam.aspect = w / h; for (const k of ['a1', 'ao1', 'acc', 'mask']) this.rt[k].setSize(this.W, this.H); this.sizeLive(); }
  sizeLive() { const a = Math.max(2, Math.round(this.W * this.scale)), b = Math.max(2, Math.round(this.H * this.scale)); for (const k of ['a0', 'ao0', 'live']) this.rt[k].setSize(a, b); }
  quad(p, to) { this.r.setRenderTarget(to); this.r.render(p.s, this.qc); }
  shoot(A, AO, out, n, aoK) {
    const {r, cam} = this; r.setRenderTarget(A); r.setClearColor(0, 0); r.clear(); r.render(this.scene, cam); this.last = {...r.info.render};
    if (aoK) { const u = this.ao.u, e = cam.projectionMatrix.elements; u.tDepth.value = A.depthTexture; u.uP.value.set(e[0], e[5]); u.uPx.value.set(1 / A.width, 1 / A.height); u.uC.value.set(cam.near, cam.far); u.uSeed.value = n; u.uR.value = Math.max(.004, Math.min(.16, this.dist * .035)); this.quad(this.ao, AO); }
    const u = this.res.u; u.tCol.value = A.texture; u.tAO.value = AO.texture; u.uPx.value.set(1 / A.width, 1 / A.height); u.uAO.value = aoK; u.uAlpha.value = n ? 1 / n : 1; this.quad(this.res, out);
  }
  /** Draws one frame: fresh = something changed; otherwise the still picture gets one step better. Returns true while it can still get better. */
  frame(fresh, target) {
    const {r, cam} = this; r.info.reset(); this.dist = cam.position.distanceTo(target);
    if (fresh) {
      if (this.count) this.stale = true;                          // the shadows of the refined picture were cast from another direction
      cam.near = Math.max(.008, Math.min(.12, this.dist * .04)); cam.far = 40; cam.clearViewOffset(); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); if (this.stale || !this.box) this.box = this.bounds();
      this.floor.visible = this.ground && cam.position.y > .02 && this.box.lo.y < .12; this.pool.visible = this.dark && this.floor.visible && this.pool.material.uniforms.uB.value.length() > .01; this.head.position.copy(cam.position); this.head.target.position.copy(target); this.head.target.updateMatrixWorld(); this.head.updateMatrixWorld();
      this.cull(2); this.u.uEnvD.value = 1; this.sky.intensity = 0; if (this.stale) this.shadows(0); this.stale = false; this.count = 0; this.maskDirty = true; this.shoot(this.rt.a0, this.rt.ao0, this.rt.live, 0, this.dark ? .5 : this.soft ? 0 : .9);
    } else if (this.count < this.max) {
      const n = ++this.count; if (n === 1) { this.stale = true; this.cull(.4); this.stale = false; }
      cam.setViewOffset(this.W, this.H, n * .7549 % 1 - .5, n * .5698 % 1 - .5, this.W, this.H); const f = this.dark ? 0 : cam.position.y < .1 ? .3 : .5; this.u.uEnvD.value = 1 - f; this.sky.intensity = f * 3.6; this.shadows(n + 3);
      this.shoot(this.rt.a1, this.rt.ao1, this.rt.acc, n, this.dark ? .5 : .7); cam.clearViewOffset();
    }
    if (this.maskDirty) this.mask();
    const u = this.fin.u; u.tLive.value = this.rt.live.texture; u.tAcc.value = this.rt.acc.texture; u.tMask.value = this.rt.mask.texture; u.uMix.value = Math.min(1, this.count / Math.max(1, Math.min(12, this.max))); u.uPx.value.set(this.pr / this.W, this.pr / this.H); u.uHasMask.value = this.hasMask ? 1 : 0; this.quad(this.fin, null); if (this.soft) r.readRenderTargetPixels(this.rt.pick, 0, 0, 1, 1, this.px ??= new Uint8Array(4));     // wait for the picture, so that none pile up
    return this.count < this.max;
  }
  mask() {
    this.maskDirty = false; const {r, cam, sel, mode} = this; this.hasMask = sel.some((x, i) => x && mode[i]); if (!this.hasMask) return;
    r.setRenderTarget(this.rt.mask); r.setClearColor(0, 0); r.clear(); for (const [bit, c] of [[1, [1, 0, 0]], [2, [0, 1, 0]]]) { let any = 0; for (const b of this.batches) { const n = b.mMask._multiDrawCount = this.fill(b.mask, b, i => (sel[i] & bit) && mode[i]); b.mMask.visible = n > 0; any += n; } if (any) { this.mMask.uniforms.uC.value.set(...c); r.render(this.maskScene, cam); } }
  }
  ids(skip, to) { const {r} = this; for (const b of this.batches) { const n = b.mPick._multiDrawCount = this.fill(b.mask, b, i => this.mode[i] === 1 && !(skip && skip.has(i))); b.mPick.visible = n > 0; } r.setRenderTarget(to); r.setClearColor(0, 0); r.clear(); r.render(this.pickScene, this.cam); const w = to.width, h = to.height, a = new Uint8Array(w * h * 4), o = new Int32Array(w * h); r.readRenderTargetPixels(to, 0, 0, w, h, a); for (let k = 0; k < o.length; k++) o[k] = a[k * 4] + a[k * 4 + 1] * 256 + a[k * 4 + 2] * 65536 - 1; r.setRenderTarget(null); return o; }
  /** Which piece is at x, y (css pixels), or very near it? skip: pieces to look through. */
  pick(x, y, skip) { const S = 9, c = this.cam; c.setViewOffset(this.w, this.h, x - S / 2, y - S / 2, S, S); const o = this.ids(skip, this.rt.pick); c.clearViewOffset(); let best = -1, bd = 99; for (let k = 0; k < S * S; k++) { const d = Math.hypot(k % S - 4, (k / S | 0) - 4); if (o[k] >= 0 && d < bd) { bd = d; best = o[k]; } } return best; }
  /** The pieces one can see now (coarse). While only hidden pieces move the picture can stay as it is. */
  look() { this.rt.see.setSize(200, Math.max(20, Math.round(200 * this.h / this.w))); this.cam.clearViewOffset(); return new Set(this.ids(null, this.rt.see)); }
  /** The live picture's sharpness follows the speed of the machine. dt: ms since the last frame while something moves. */
  tune(dt) { if (this.soft) return; const s = this.scale; this.ema = this.ema ? this.ema * .9 + dt * .1 : 16; if (this.ema > 42 && s > .5) { this.scale = Math.max(.5, s - .15); this.ema = 25; } else if (this.ema < 14 && s < 1) { this.scale = Math.min(1, s + .1); this.ema = 25; } if (s !== this.scale) this.sizeLive(); if (this.ema > 60) this.max = Math.min(this.max, 10); }
  stats() { return {calls: this.last?.calls, triangles: this.last?.triangles, batches: this.batches.length, held: this.batches.reduce((n, b) => n + b.tris, 0)}; }
}
