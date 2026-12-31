/* What other scripts may do with the car in car.html, as window.car.hooks (moving explanations of single components use it). Everything it changes is put back by leave().
   Places are in car coordinates, metres: [x to the car's left, y to the rear, z up], as in car3d/. Ids are the pieces' ids of car3d/info/.

   hooks.explain(ids, open)      puts a "See how it works" button into the panel of these pieces; a click calls open(id). ids: list, or function id => true/false
   hooks.enter({leave})          starts an explanation: remembers view, camera, controls, taking apart and cut; own controls of the page hide. leave: called when it ends, also by Esc or the page
   hooks.leave()                 ends it: looks, holds, moves, own objects, callbacks and the container go, everything is as before
   hooks.active                  true in between
   hooks.look(map, rest)         how pieces look: {id: 'solid' | 'glass' | 'hidden' | {look, tint: '#rrggbb', mix: 0..1}}; rest: the look of all others (default 'hidden'). look(null): as usual. Up to 11 tints at a time
   hooks.hold(values)            holds controls at a value, now, until hold(null): any control of car3d/SPEC.md (throttle, clutch_pedal, lids, shift_y … 0..1 or -1..1) and the angles crank, input, output, wheel in degrees, and motor: {id: degrees}
   hooks.move(id, m)             an extra movement of one piece on top of its own: {by: [x, y, z]} and / or {axis, at, deg}, or null. Pieces that ride on it follow
   hooks.every(fn)               fn(dt, time) before every picture, seconds; return true if something changed (it is drawn again). Returns a function that stops it
   hooks.add(object) / remove    own three.js objects (hooks.THREE); their coordinates are the drawing's: use hooks.at([x, y, z]) -> Vector3, hooks.dir([x, y, z]) for directions
   hooks.box(id)                 {lo, hi, c} of a piece as modelled, car coordinates
   hooks.now(id, [x, y, z])      where a point of a piece is at this moment (car coordinates), with all its movement
   hooks.fly(eye, target, fov = 32, quick)     camera flight, car coordinates.   hooks.frame(ids): flies so that these pieces fill the picture
   hooks.screen([x, y, z])       {x, y, front} in pixels of the picture; front: false when it is behind the viewer
   hooks.panel()                 an empty element over the lower part of the picture for steps and labels (class "explain"), and hooks.layer(): one over the whole picture that lets clicks through, for labels
   hooks.redraw()                something changed outside every() */
import * as THREE from 'three';
const car = v => [v.x, -v.z, v.y];

export function makeHooks(c) {
  const at = p => new THREE.Vector3(p[0], p[2], -p[1]), own = new Set(), calls = new Set(), moves = new Map(), asks = []; let state = null, onLeave = null, panel = null, layer = null, looks = null, rest = 'hidden', hold = null; const L = {hidden: 0, solid: 1, glass: 2}, need = () => { if (!state) throw new Error('hooks.enter() first'); };
  const H = {
    THREE, at, dir: at, get active() { return !!state; },
    explain(ids, open) { asks.push([typeof ids === 'function' ? ids : (S => id => S.has(id))(new Set(ids)), open]); c.panel(); },
    enter(o = {}) { if (state) H.leave(); state = c.save(); onLeave = o.leave || null; c.app.classList.add('explaining'); return H; },
    leave() { if (!state) return; const f = onLeave, old = state; state = onLeave = looks = hold = null; moves.clear(); calls.clear(); for (const o of own) c.scene.remove(o); own.clear(); panel?.remove(); layer?.remove(); panel = layer = null; c.app.classList.remove('explaining'); c.tint(null); c.restore(old); f?.(); },
    look(map, other = 'hidden') {
      need(); if (!map) { looks = null; c.tint(null); c.show(); return; } looks = new Map(); rest = other; const cols = [], tints = new Map();
      for (const [id, x] of Object.entries(map)) { const i = c.ID.get(id); if (i === undefined) { console.warn('no piece', id); continue; } const o = typeof x === 'string' ? {look: x} : x; looks.set(i, L[o.look || 'solid'] ?? 1); if (o.tint) { const k = o.tint + '|' + (o.mix ?? .75); let n = cols.indexOf(k); if (n < 0) n = cols.push(k) - 1; tints.set(i, n); } }
      c.tint(cols.slice(0, 11).map(k => { const [h, m] = k.split('|'), q = new THREE.Color(h); return [q.r, q.g, q.b, +m]; }), tints); c.need([...looks.keys()]); c.show();
    },
    hold(v) { need(); hold = v; c.force(); }, move(id, m) { need(); const i = c.ID.get(id); if (i === undefined) return; if (!m) moves.delete(i); else { const o = new THREE.Matrix4(); if (m.axis) { const p = at(m.at || [0, 0, 0]); o.makeTranslation(p.x, p.y, p.z).multiply(new THREE.Matrix4().makeRotationAxis(at(m.axis).normalize(), (m.deg || 0) * Math.PI / 180)).multiply(new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z)); } if (m.by) o.premultiply(new THREE.Matrix4().makeTranslation(...at(m.by).toArray())); moves.set(i, o); } c.force(); },
    every(f) { need(); calls.add(f); return () => calls.delete(f); }, add(o) { need(); own.add(o); c.scene.add(o); c.redraw(); return o; }, remove(o) { own.delete(o); c.scene.remove(o); c.redraw(); },
    box(id) { const p = c.P[c.ID.get(id)]; return p && {lo: p.b.slice(0, 3), hi: p.b.slice(3), c: [0, 1, 2].map(q => (p.b[q] + p.b[q + 3]) / 2)}; }, now(id, p) { const i = c.ID.get(id); return i === undefined ? p : car(at(p).applyMatrix4(new THREE.Matrix4().fromArray(c.mat, i * 16))); },
    fly(eye, target, fov = 32, quick) { c.goTo(at(eye), at(target), fov, quick); }, frame(ids) { c.focus(ids.map(i => c.ID.get(i)).filter(i => i !== undefined)); },
    screen(p) { const v = at(p), d = v.clone().applyMatrix4(c.cam.matrixWorldInverse).z; v.project(c.cam); const r = c.canvas.getBoundingClientRect(); return {x: (v.x + 1) / 2 * r.width, y: (1 - v.y) / 2 * r.height, front: d < 0}; },
    panel() { need(); if (!panel) { panel = document.createElement('div'); panel.className = 'explain'; c.stage.append(panel); } return panel; }, layer() { need(); if (!layer) { layer = document.createElement('div'); layer.className = 'explain-layer'; c.stage.append(layer); } return layer; }, redraw: () => c.redraw(),
    // for car.js only
    _: {ask: id => asks.find(a => a[0](id))?.[1], shown: i => looks ? looks.get(i) ?? L[rest] ?? 0 : null, get hold() { return hold; }, moves, tick(dt, t) { for (const f of [...calls]) if (f(dt, t)) c.redraw(); }},
  };
  return H;
}
