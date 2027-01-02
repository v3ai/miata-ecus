/* Which model year is shown. car/years.json says which there are; the 1996-97 car is the base, every other year is a thin layer over it (car/y<year>/, written by
   car3d/pack_years.py, explained in car3d/YEARS.md). This file puts the layers together before the page starts, draws the year picker and the list of what is different, and
   carries the view over when the year is changed (the page loads again with ?year=). Nothing of a year is fetched before it is picked. */
/* An address with ?v= is made from what the file holds, so what the browser still has is right and need not be asked for; but it must be that file: while a new version of the site is put up it may be another one. */
const sha = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-1', b))].map(x => x.toString(16).padStart(2, '0')).join('');
const J = async (u, cache) => { const v = /[?]v=([0-9a-f]{8,})/.exec(u)?.[1], r = await fetch(u, {cache: cache || (v ? 'force-cache' : 'default')}); if (!r.ok) throw new Error(u + ' ' + r.status); if (!v || !globalThis.crypto?.subtle) return r.json(); const b = await r.arrayBuffer(), h = await sha(b);
  if (!h.startsWith(v)) { if (cache !== 'reload') return J(u, 'reload'); if (/index[.]json/.test(u)) { if (mixed()) await new Promise(() => {}); throw new Error('another version: ' + u); } } return JSON.parse(new TextDecoder().decode(b)); };
const fresh = u => window.early?.[u]?.catch(() => J(u, 'no-cache')) ?? J(u, 'no-cache'), KEEP = 'car-year';          // fresh: asks whether it is still the same, and only then fetches it; car.html has asked already
const esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
export const BASE = {crank: .345, rod: .133, deck: .5665, throw: .0425, bore: .083, final: 4.1, cyl: [-.045, .046, .137, .228]};          // the engine and final drive of 1996-97, from car3d/hard.py
/* controls that make no sense without these pieces */
const NEEDS = [['[data-t=lidsUp]', /^bd_lid_/], ['[data-m=fogs]', /^li_fog_/], ['[data-t=ac]', /^co_ac_/]];

/* The index and the year are of two versions: the site is just being renewed. Load the page again in a moment, twice at most. */
function mixed() { try { const k = +sessionStorage.getItem('car-mixed') || 0; sessionStorage.setItem('car-mixed', k + 1); if (k > 1) return false; } catch { return false; } setTimeout(() => location.reload(), 2500); return true; }

export async function loadYear(Q) {
  const [doc, list] = await Promise.all([fresh('car/parts.json'), fresh('car/years.json').catch(() => ({base: [1996, 1997], years: {}}))]);
  const key = Q.get('year') || '', y = parseInt(key), e = list.years[key], keys = doc.systems.map(s => s.k), L = !e ? [] : await Promise.all([...[...e.over].reverse(), key].map(q => J(`car/y${q}/index.json?v=${list.years[q].h}`)));          // the lowest layer first
  const own = L.at(-1) || null, was = new Map(doc.parts.map(p => [p.i, p.b])), ALL = doc.parts.map(p => p.s), from = new Map(), TEXT = {};
  for (const l of L) {                                                          // the same sum as merge() in pack_years.py: changed pieces keep their place, new ones follow at the end
    if (l.base !== doc.v && mixed()) await new Promise(() => {}); if (l.base !== doc.v) console.warn(`${l.year} was packed over another state of the 1996-97 car: run pack_years.py again`);
    const drop = new Set(l.drop), more = new Map(l.parts.map(p => [p.i, p])), out = []; for (const p of doc.parts) if (!drop.has(p.i)) { out.push(more.get(p.i) || p); more.delete(p.i); } doc.parts = [...out, ...more.values()];
    for (const s of Object.values(l.sys)) for (const i of s.ids || []) from.set(i, l);
  }
  const had = new Map(); for (const s of ALL) had.set(s, (had.get(s) || 0) + 1);
  const pick = ({h, bytes, lh, lb, lr}) => ({h, bytes, lh, lb, lr}); if (own) doc.inside = own.inside;          // what shows of the closed car is another matter in another year
  const files = new Map(doc.systems.map((s, k) => {                             // where the meshes of a system come from: a file that has nothing of this year is not fetched
    const by = new Map(); for (const p of doc.parts) if (p.s === k) { const l = from.get(p.i) || null; by.has(l) ? by.get(l).add(p.i) : by.set(l, new Set([p.i])); }
    return [s.k, [...by].map(([l, ids]) => l ? {u: `car/y${l.year}/${s.k}`, ...pick(l.sys[s.k]), ids, part: ids.size / l.sys[s.k].ids.length} : {u: `car/${s.k}`, ...pick(s), ids, part: ids.size / (had.get(k) || ids.size)})];
  }));
  for (const s of doc.systems) { const F = files.get(s.k), r = F.filter(f => f.lr).map(f => f.lr.map(x => x * f.part));          // a file may hold pieces that this year does not have
    s.bytes = F.reduce((n, f) => n + f.bytes, 0); s.lr = r.length ? r.reduce((a, b) => [a[0] + b[0], a[1] + b[1]]) : undefined; }
  const first = list.base.join('–').replace(/–19/, '–'), label = own ? own.label || key : first, Y = own ? y : list.base[0], like = !own || y === 1997;          // like: the electrics, the ECU and the explanations of the base hold (1997)
  const yr = {
    y: Y, key: own ? key : String(Y), base: like, first,          // y: the number of the year, for comparing; key: which car, `2004t` is the Mazdaspeed of 2004-05
    doc, label, was, engine: {...BASE, ...own?.engine}, paints: own?.paints?.length ? own.paints : null, files: k => files.get(k),
    text: k => TEXT[k] ??= Promise.all([J(`car/text_${k}.json?v=${doc.systems[keys.indexOf(k)].th}`).catch(() => ({})), ...L.filter(l => l.sys[k]?.th).map(l => J(`car/y${l.year}/text_${k}.json?v=${l.sys[k].th}`).catch(() => ({})))]).then(l => Object.assign({}, ...l)),
    /* how it comes apart; the middle lines of pipes for the explanations */
    apart: auto => { const l = [...L].reverse().find(l => l.apart); return l ? J(`car/y${l.year}/${auto ? 'apart_auto' : 'apart'}.json`, 'no-cache') : doc.apart ? J(`car/${auto ? 'apart_auto' : 'apart'}.json`, 'no-cache') : Promise.reject('no ways'); },
    lines: () => Promise.all([J('car/explain.json', 'no-cache').catch(() => ({})), ...L.filter(l => l.explain).map(l => J(`car/y${l.year}/explain.json?v=${l.explain}`).catch(() => ({})))]).then(l => Object.assign({}, ...l)),
    /* the circuits are those of 1996-97 */
    wiring: id => `<section><h3>Wiring</h3><p class="muted">Worked out for 1996 and 1997 only.</p><div class="acts"><a class="mini" href="car.html?part=${encodeURIComponent(id)}">See it on the ${first} car</a></div></section>`,
    start: c => start(yr, list, own, c),
  };
  document.title = document.title.replace('1996', label); window.carYear = yr; return yr;
}

/* ---- the picker, the list of differences, and the view that was kept. c: what car_hooks.js gets, and {car, open, groups, tab, tree} */
const CSS = `.yr{font:inherit;font-weight:700;border:1px solid #000;border-radius:0;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23000' stroke-width='1.5'/%3E%3C/svg%3E") no-repeat right 9px center;-webkit-appearance:none;appearance:none;min-height:36px;padding:0 27px 0 10px;margin-right:9px}
.yr:hover{background-color:var(--hover)} .top h1{white-space:nowrap} #p-year>p{margin-bottom:4px} .dif{border-top:1px solid #000;margin-top:4px} .dif>li{border-bottom:1px solid var(--rule);padding:9px 0 8px} .dif h3{font-size:1rem;margin:0;line-height:1.25} .dif h3 button{font-weight:700;text-align:left;text-decoration:underline;text-underline-offset:.2em;text-decoration-thickness:1px} .dif h3 button:hover{background:var(--hover)} .dif p{font-size:.9375rem;line-height:1.35;margin-top:2px}
.dif details{font-size:.8125rem;color:var(--muted);margin-top:4px} .dif summary{cursor:pointer;min-height:24px} .dif details .links{margin:4px 0 6px} .dif details .mini{color:#000} .dif details a{color:inherit;overflow-wrap:anywhere} .dif details li{margin-top:2px}
.was{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:1;pointer-events:none;transition:opacity .35s} .was.go{opacity:0}
@media (max-width:899px){.yr{font-size:16px;min-height:44px;margin-right:7px} .dif summary{min-height:44px;display:flex;align-items:center} .dif h3 button{min-height:40px}}`;
function start(yr, list, own, c) {
  const $ = id => document.getElementById(id), {car, ID, P} = c, years = Object.keys(list.years), base = String(list.base[0]); Object.assign(yr, {need: c.need, alone: c.alone}); if (!years.length) return; document.head.append(Object.assign(document.createElement('style'), {textContent: CSS}));
  // picker
  const h = document.querySelector('.top h1'), all = [...years, base].sort((a, b) => parseInt(a) - parseInt(b) || a.length - b.length); h.innerHTML = `<select class="yr" id="year" aria-label="Model year">${all.map(q => `<option value="${q}"${q === yr.key ? ' selected' : ''}>${q === base ? yr.first : list.years[q].label || q}</option>`).join('')}</select><span>Miata</span>`; $('year').onchange = e => go(e.target.value);
  function go(q) {
    let pic = null; try { car.g.frame(true, car.ctl.target); pic = c.canvas.toDataURL('image/jpeg', .7); } catch {} const flat = c.cam.flat, o = c.save(), id = i => P[i]?.i, ids = l => l && [...l].map(id), {motor, ...ang} = o.ang;
    const st = {to_: q, ...o, ang, sel: o.sel >= 0 ? id(o.sel) : null, v: {...o.v, hide: ids(o.v.hide), only: ids(o.v.only)}, eye: o.eye.toArray(), to: o.to.toArray(), flat, paint: document.querySelector('#p-look [data-p][aria-pressed=true]')?.title, tab: c.app.dataset.tab, find: $('find').value, scroll: document.querySelector('.pages').scrollTop,
      open: [...c.open].map(k => k[0] === 's' ? [yr.doc.systems[k.slice(1)].k] : (([s, j]) => [yr.doc.systems[s].k, [...c.groups[s].keys()][j]])(k.slice(1).split('.')))};
    for (const pic_ of [pic, null]) try { sessionStorage.setItem(KEEP, JSON.stringify({...st, pic: pic_})); break; } catch {}
    const u = new URL(location); u.searchParams.delete('part'); u.searchParams.delete('explain'); q === base ? u.searchParams.delete('year') : u.searchParams.set('year', q); location.assign(u);
  }
  yr.go = go;
  // what holds only for 1996 and 1997
  if (own && !yr.base) {
    for (const [q, re] of NEEDS) if (!P.some(p => re.test(p.i))) for (const x of document.querySelectorAll('#p-drive ' + q)) x.hidden = true;
    document.querySelector('#p-drive .nums')?.insertAdjacentHTML('afterend', '<p class="muted" style="margin:-4px 0 12px">Worked out with the electrics of 1996 and 1997.</p>');
  }
  if (own) {
    // what is different
    const t = document.createElement('button'), page = document.createElement('div'), item = (d, k) => { const n = d.parts.length; return `<li><h3>${n ? `<button type="button" data-show="${k}">${esc(d.t)}</button>` : esc(d.t)}</h3><p>${esc(d.w)}</p><details><summary>${n ? `${n} part${n > 1 ? 's' : ''}, sources` : 'Sources'}</summary>${n ? `<div class="links">${d.parts.slice(0, 40).map(i => `<button type="button" class="mini" data-part="${i}">${esc(P[ID.get(i)].n)}</button>`).join('')}</div>` : ''}<ul>${d.src.map(([a, b]) => `<li>${b ? `<a href="${esc(b)}" target="_blank" rel="noopener">${esc(a)}</a>` : esc(a)}</li>`).join('')}${d.sure === 'one' ? '<li>Only one source.</li>' : ''}</ul></details></li>`; };
    const D = own.changes.map(d => ({...d, parts: d.parts.filter(i => ID.has(i))})), part = o => D.map((d, k) => !!d.opt === o ? item(d, k) : '').join('');
    Object.assign(t, {type: 'button', id: 't-year', textContent: own.label ? 'Turbo' : yr.y}); t.dataset.tab = 'year'; t.setAttribute('role', 'tab'); t.setAttribute('aria-selected', false); $('tabs').prepend(t); page.className = 'page'; page.id = 'p-year'; page.hidden = true; document.querySelector('.pages').prepend(page);
    page.innerHTML = `<p>${esc(own.sum)}</p><h2>Different from ${yr.first}</h2><ul class="dif">${part(false)}</ul>${D.some(d => d.opt) ? `<h2>Options</h2><ul class="dif">${part(true)}</ul>` : ''}`;
    page.onclick = async e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.part) { const i = ID.get(b.dataset.part); c.reveal([i]); await car.select(i); c.focus([i]); return; } const l = D[b.dataset.show].parts.map(i => ID.get(i)); await c.need(l); c.alone(l); if (l.length === 1) await car.select(l[0]); c.focus(l); };
  }
  const paint = n => document.querySelector(`#p-look [data-p][title="${n}"]`)?.click(); if (yr.paints && yr.paints[0][0] !== 'Classic Red') paint(yr.paints[0][0]);
  // the view from before
  let o = null; try { o = JSON.parse(sessionStorage.getItem(KEEP)); sessionStorage.removeItem(KEEP); } catch {} if (!o || o.to_ !== yr.key) { if (own && !new URLSearchParams(location.search).has('part')) c.tab('year'); return; }
  const V = a => c.cam.position.clone().fromArray(a), idx = l => l && l.map(i => ID.get(i)).filter(i => i !== undefined), only = idx(o.v.only), sel = o.sel && ID.has(o.sel) ? ID.get(o.sel) : -1; let img = null;
  if (o.pic) { img = Object.assign(new Image(), {src: o.pic, className: 'was', alt: ''}); c.stage.append(img); const off = () => { img?.classList.add('go'); const x = img; img = null; setTimeout(() => x?.remove(), 400); }; for (const k of ['pointerdown', 'wheel']) c.stage.addEventListener(k, off, {once: true, passive: true}); const t0 = performance.now(), look = setInterval(() => { const out = ['body', 'glass', 'lights', 'brakes'], plain = o.v.view === 'car' && !only && !o.cut && !o.apart && o.v.skin === 'solid'; if (!img || car.ready || performance.now() - t0 > 30000 || plain && yr.doc.systems.every(s => !out.includes(s.k) || s.state === 2)) { clearInterval(look); setTimeout(off, 250); } }, 150); }
  c.restore({...o, mode: {...o.mode, auto: false}, cut: null, ang: {...car.ang, ...o.ang}, v: {...o.v, hide: new Set(idx(o.v.hide)), only: only?.length ? new Set(only) : null}, sel, eye: V(o.eye), to: V(o.to)});
  if (o.paint) paint(o.paint);
  for (const [s, n] of o.open) { const k = yr.doc.systems.findIndex(x => x.k === s); if (k < 0) continue; if (n === undefined) c.open.add('s' + k); else { const j = [...c.groups[k].keys()].indexOf(n); if (j >= 0) c.open.add(`g${k}.${j}`); } }
  $('find').value = o.find; c.tab(o.tab === 'year' && !own ? 'drive' : o.tab === 'piece' && sel < 0 ? (own ? 'year' : 'drive') : own && o.tab === 'drive' ? 'year' : o.tab); document.querySelector('.pages').scrollTop = o.tab === 'year' ? 0 : o.scroll;
  if (o.cut) { const k = setInterval(() => { if (!car.ready) return; clearInterval(k); if (car.cut.on) return; car.cut.flip = o.cut.flip; car.setCut(true, o.cut.dir); car.cut.at = o.cut.at; c.show(); if (o.flat) car.straight(); }, 100); }
}
