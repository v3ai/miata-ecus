/* A worker that gets the meshes ready, so that the page itself stays free: it fetches a system's file (glTF with Draco meshes, gzip), unpacks the pieces that are asked for and lays them out the way
   the graphics card takes them: one list of points, one of directions, one of triangles, sorted by material and piece (car_gfx.js, take()). A file that may be asked again stays here, packed.
   in:  {n, url, at: {name of a piece: its number}, belts: {number: 1}, as: {material: another name}, keep, high, again, wait: a port on which the worker with the body says go; that one gets tell: [ports] and most: bytes}      without `at` the file is only fetched
   out: {n, got: bytes} while it comes, then {n, done: {...}} or {n, error} */
const LIB = new URL('lib/draco/', self.location.href).href, files = new Map(), open = new Map(); let draco;          // open: what is on its way, and for how many steps of the page's clock (5 s, {tick: 1}) nothing of it has come
function decoder() {
  return draco ??= (async () => {
    importScripts(LIB + 'draco_wasm_wrapper.js'); const r = await fetch(LIB + 'draco_decoder.wasm'); if (!r.ok) throw new Error('draco ' + r.status); const wasmBinary = await r.arrayBuffer();
    return new Promise((yes, no) => { const c = {wasmBinary, onModuleLoaded: m => yes({m})}; try { self.DracoDecoderModule(c); } catch (e) { no(e); } });
  })().catch(e => { draco = null; throw e; });
}
/* the name of a file says which version it is (?v=), so what the browser still has is right: it need not ask; after a failure it fetches it anew */
async function get(url, high, n, again, most) {
  const stop = new AbortController(); open.set(stop, 0); try {
  const r = await fetch(url, {priority: high ? 'high' : 'low', cache: again ? 'reload' : 'force-cache', signal: stop.signal}); if (!r.ok) throw new Error(url + ' ' + r.status); let got = 0, told = 0; const list = [], rd = r.body.getReader();
  for (;;) { const {done, value} = await rd.read(); if (done) break; open.set(stop, 0); list.push(value); got += value.length; if (got > most) tell(); if (got - told > 5e4) { postMessage({n, got: got - told}); told = got; } } postMessage({n, got: got - told});
  open.delete(stop); const raw = new Blob(list), zip = list[0]?.[0] === 0x1f, b = await (zip ? new Response(raw.stream().pipeThrough(new DecompressionStream('gzip'))) : raw).arrayBuffer();          // some servers unpack it themselves
  /* the ?v= is made from what the file holds: is it that file? While a new version of the site is put up an address may for a moment give the old one, and the browser would keep that */
  const v = new URL(url).searchParams.get('v'); if (v && self.crypto?.subtle) { const sha = async x => [...new Uint8Array(await crypto.subtle.digest('SHA-1', x))].map(n => n.toString(16).padStart(2, '0')).join('').slice(0, v.length); if (await sha(b) !== v && zip && await sha(await raw.arrayBuffer()) !== v) throw new Error('another version: ' + url); }
  const d = new DataView(b); if (d.getUint32(0, true) !== 0x46546c67) throw new Error(url + ' is not a model'); const k = d.getUint32(12, true); return {g: JSON.parse(new TextDecoder().decode(new Uint8Array(b, 20, k))), b, o: 28 + k};
  } finally { open.delete(stop); }
}
function file(url, keep, high, n, again, most) { let f = files.get(url); if (!f) { f = get(url, high, n, again, most); files.set(url, f); f.catch(() => files.delete(url)); } if (!keep) files.delete(url); return f; }

/* where a node is: its own place and those it hangs on, column by column */
function matrix(nodes, up, k) {
  const q = nodes[k], m = q.matrix || (() => { const [x, y, z, w] = q.rotation || [0, 0, 0, 1], [a, b, c] = q.scale || [1, 1, 1], t = q.translation || [0, 0, 0]; return [(1 - 2 * (y * y + z * z)) * a, 2 * (x * y + z * w) * a, 2 * (x * z - y * w) * a, 0, 2 * (x * y - z * w) * b, (1 - 2 * (x * x + z * z)) * b, 2 * (y * z + x * w) * b, 0, 2 * (x * z + y * w) * c, 2 * (y * z - x * w) * c, (1 - 2 * (x * x + y * y)) * c, 0, ...t, 1]; })();
  if (up[k] === undefined) return m; const p = matrix(nodes, up, up[k]), r = []; for (let c = 0; c < 4; c++) for (let i = 0; i < 4; i++) { let s = 0; for (let j = 0; j < 4; j++) s += p[j * 4 + i] * m[c * 4 + j]; r.push(s); } return r;
}
function unpack({m}, f, p) {
  const e = p.extensions?.KHR_draco_mesh_compression, v = f.g.bufferViews[e.bufferView], a = new Int8Array(f.b, f.o + (v.byteOffset || 0), v.byteLength), d = new m.Decoder(), q = new m.Mesh(); let x = 0;
  try {
    const s = d.DecodeArrayToMesh(a, a.length, q); if (!s.ok() || !q.ptr) throw new Error('Draco: ' + s.error_msg()); const n = q.num_points(), t = q.num_faces() * 3, size = Math.max(n * 12, t * 4); x = m._malloc(size);
    d.GetTrianglesUInt32Array(q, t * 4, x); const I = new Uint32Array(m.HEAPF32.buffer, x, t).slice(), A = k => { d.GetAttributeDataArrayForAllPoints(q, d.GetAttributeByUniqueId(q, e.attributes[k]), m.DT_FLOAT32, n * 12, x); return new Float32Array(m.HEAPF32.buffer, x, n * 3).slice(); };
    return {P: A('POSITION'), N: A('NORMAL'), I, n};
  } finally { if (x) m._free(x); m.destroy(q); m.destroy(d); }
}
/* l: [{part, name, m, x: the unpacked mesh}] -> one pool */
function pour(l) {
  let nv = 0, ni = 0; for (const p of l) { nv += p.x.n; ni += p.x.I.length; } const P = new Float32Array(nv * 3), N = new Int16Array(nv * 4), I = new Uint32Array(ni), o = {P, N, I, parts: [], start: [], count: [], mat: [], main: []}; let v = 0, i = 0;
  for (const {part, name, main, m: e, x} of l) {
    const a = x.P, b = x.N, c = x.n, t = x.I, g = [e[5] * e[10] - e[6] * e[9], e[6] * e[8] - e[4] * e[10], e[4] * e[9] - e[5] * e[8], e[9] * e[2] - e[10] * e[1], e[10] * e[0] - e[8] * e[2], e[8] * e[1] - e[9] * e[0], e[1] * e[6] - e[2] * e[5], e[2] * e[4] - e[0] * e[6], e[0] * e[5] - e[1] * e[4]], det = e[0] * g[0] + e[1] * g[1] + e[2] * g[2], s = det < 0 ? -1 : 1;
    for (let k = 0, q = v; k < c; k++, q++) {
      const X = a[k * 3], Y = a[k * 3 + 1], Z = a[k * 3 + 2]; P[q * 3] = e[0] * X + e[4] * Y + e[8] * Z + e[12]; P[q * 3 + 1] = e[1] * X + e[5] * Y + e[9] * Z + e[13]; P[q * 3 + 2] = e[2] * X + e[6] * Y + e[10] * Z + e[14];
      const U = b[k * 3], V = b[k * 3 + 1], W = b[k * 3 + 2], R = g[0] * U + g[3] * V + g[6] * W, S = g[1] * U + g[4] * V + g[7] * W, T = g[2] * U + g[5] * V + g[8] * W, h = s * 32767 / (Math.sqrt(R * R + S * S + T * T) || 1); N[q * 4] = R * h; N[q * 4 + 1] = S * h; N[q * 4 + 2] = T * h; N[q * 4 + 3] = part;
    }
    if (s < 0) for (let k = 0; k < t.length; k += 3) { I[i + k] = t[k] + v; I[i + k + 1] = t[k + 2] + v; I[i + k + 2] = t[k + 1] + v; } else for (let k = 0; k < t.length; k++) I[i + k] = t[k] + v;
    o.parts.push(part); o.start.push(i); o.count.push(t.length); o.mat.push(name); o.main.push(main); v += c; i += t.length;
  }
  return o;
}
let urgent = [];          // the body: as long as one of its files is on the way or waits, the others are fetched but not unpacked
let others = []; const tell = () => { for (const p of others) p.postMessage(1); others = []; };          // the workers that wait until most of the body is there
async function work({n, url, at, belts, as, keep, high, again, most, wait}) {
  const D = decoder(); D.catch(() => {}); if (wait) await new Promise(r => { wait.onmessage = r; setTimeout(r, 5000); }); const f = await file(url, keep, high, n, again, most); if (!at) return {n, done: {}}; const {nodes, meshes, materials} = f.g, d = await D; if (!high) while (urgent.length) await urgent[0]; const up = [], kept = new Map(), by = new Map(), ring = new Map(), looks = {}, off = {};
  nodes.forEach((q, k) => { for (const c of q.children || []) up[c] = k; });
  nodes.forEach((q, k) => {
    if (q.mesh === undefined) return; let i, e = 0, main; for (let j = k; j !== undefined && i === undefined; j = up[j]) { const z = nodes[j]; i = at[z.name]; e = z.extras?.e || e; main ??= z.extras?.m; } if (i === undefined) return; off[i] = Math.max(off[i] || 0, e); const m = matrix(nodes, up, k);
    if (!kept.has(q.mesh)) kept.set(q.mesh, meshes[q.mesh].primitives.map(p => unpack(d, f, p)));
    meshes[q.mesh].primitives.forEach((p, j) => { const s = materials?.[p.material], own = s?.name || 'steel', name = as?.[own] || own; if (!looks[name]) { const b = s?.pbrMetallicRoughness || {}, c = b.baseColorFactor || [1, 1, 1, 1]; looks[name] = {c: c.slice(0, 3), o: c[3], m: b.metallicFactor ?? 1, r: b.roughnessFactor ?? 1}; }
      const to = belts?.[i] ? ring : by, key = belts?.[i] ? name + '|' + i : name, x = {part: i, name, main: !!main && main === own, m, x: kept.get(q.mesh)[j]}; to.has(key) ? to.get(key).push(x) : to.set(key, [x]); });
  });
  const all = [...by.values()].flatMap(l => l.sort((a, b) => a.part - b.part)), done = {...pour(all), off, looks, belts: [...ring.values()].map(pour)}; return {n, done};
}
onmessage = async ({data}) => {
  if (data.tick) { for (const [stop, k] of open) k >= 6 ? stop.abort() : open.set(stop, k + 1); return; }
  if (data.tell) others.push(...data.tell); let free; if (data.high) { const p = new Promise(r => { free = () => { urgent = urgent.filter(x => x !== p); r(); }; }); urgent.push(p); }
  try { const r = await work(data), d = r.done; postMessage(r, [d, ...(d.belts || [])].flatMap(x => x.P ? [x.P.buffer, x.N.buffer, x.I.buffer] : [])); }
  catch (e) { postMessage({n: data.n, error: String(e?.message || e)}); }
  free?.(); if (data.tell) tell();
};
