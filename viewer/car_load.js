/* Fetching. This file needs nothing else of the page, so it starts at once: the index of the pieces (car_year.js), and the outside of the car, while three.js is still on its way.
   The workers (car_mesh.js) fetch and unpack; what comes back is ready for the graphics card. */
import {loadYear} from './car_year.js?v=4';
export const Q = new URLSearchParams(location.search), OUTSIDE = ['body', 'glass', 'lights', 'brakes'], only = Q.get('load')?.split(',');
export const small = matchMedia('(max-width:899px)').matches || matchMedia('(pointer:coarse)').matches && screen.width < 1100;
const crew = [], jobs = new Map(), home = new Map(), early = new Map(), MOST = Math.max(1, Math.min(small ? 3 : 4, (navigator.hardwareConcurrency || 4) - 1)); let n = 0;
export const seen = {wanted: 0, came: 0, tell: null};          // bytes, for the line at the top
function hire() {
  const w = {load: 0, idle: 0, w: new Worker(new URL('car_mesh.js?v=1', import.meta.url))}, all = e => { for (const [k, j] of jobs) if (j.w === w) { jobs.delete(k); j.no(new Error(e)); } crew.splice(crew.indexOf(w), 1); for (const [u, x] of home) if (x === w) home.delete(u); w.w.terminate(); };
  w.all = all; w.w.onmessage = ({data: d}) => { w.idle = 0; const j = jobs.get(d.n); if (!j) return; if (d.got >= 0) { j.got += d.got; seen.came += d.got; seen.tell?.(); return; } jobs.delete(d.n); w.load -= j.cost; d.done ? j.yes(d.done) : j.no(new Error(d.error)); }; w.w.onerror = e => { e.preventDefault?.(); all(e.message || 'worker'); };
  crew.push(w); return w;
}
/* The clock, in steps of 5 s, so that a page that was asleep or busy does not count: after six steps without a byte a worker gives up a file (and it is asked for again); a worker that says nothing at all for a minute and a half is lost */
setInterval(() => { for (const w of [...crew]) if (![...jobs.values()].some(j => j.w === w)) w.idle = 0; else if (++w.idle > 18) w.all('no answer'); else w.w.postMessage({tick: 1}); }, 5000);
/** The meshes of a file: o = {at, belts, as, keep, high}, see car_mesh.js; cost: its bytes */
export function mesh(url, o = {}, cost = 1) {
  const first = early.get(url); if (first) { early.delete(url); return first; }
  let w = home.get(url); if (!w) { w = crew.length < MOST ? hire() : crew.reduce((a, b) => b.load < a.load ? b : a); if (o.keep) home.set(url, w); }
  w.load += cost; const k = ++n, j = {w, cost, got: 0}; jobs.set(k, j); const p = new Promise((yes, no) => { j.yes = yes; j.no = e => { seen.came -= j.got; if (home.get(url) === w) home.delete(url); no(e); }; }); w.w.postMessage({n: k, url: new URL(url, document.baseURI).href, ...o}, [o.wait, ...o.tell || []].filter(Boolean)); return p;
}
/** What a worker needs to know about the pieces `ids` (names) of a system */
export function about(yr, k, ids) { const at = {}, belts = {}; for (const i of ids) { const q = yr.at.get(i); if (q === undefined) continue; at[i] = q; if (yr.doc.parts[q].bt) belts[q] = 1; } return {at, belts, as: k === 'cabin' ? {glass_clear: 'glass_cover'} : undefined}; }
/** The first files of a system: light if there are any */
export const light = (yr, k) => yr.files(k).map(f => ({f, light: !!f.lh, bytes: f.lh ? f.lb : f.bytes, url: f.lh ? `${f.u}.light.glb.gz?v=${f.lh}` : `${f.u}.glb.gz?v=${f.h}`}));

export const year = loadYear(Q).then(yr => {
  yr.at = new Map(yr.doc.parts.map((p, i) => [p.i, i]));
  /* the body first, so that there is a car to see soon; the others are fetched when most of it is there. The workers tell each other, as the page is busy with its own scripts then */
  const mine = OUTSIDE.filter(k => yr.doc.systems.some(s => s.k === k) && (!only || only.includes(k))), all = mine.flatMap(k => light(yr, k).map(x => ({k, x}))), first = all.filter(j => j.k === 'body').sort((a, b) => b.x.bytes - a.x.bytes)[0], tell = [];
  for (let i = crew.length; i < MOST; i++) hire();
  for (const j of all) { j.o = {...about(yr, j.k, j.x.f.ids), high: j.k === 'body'}; if (first && j.k !== 'body') { const c = new MessageChannel(); tell.push(c.port1); j.o.wait = c.port2; } } if (first) Object.assign(first.o, {tell, most: first.x.bytes * .6});
  for (const {x, o} of all) { const p = mesh(x.url, o, x.bytes); p.catch(() => {}); early.set(x.url, p); } return yr;
});
year.catch(() => {});
