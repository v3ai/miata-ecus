/* Moving about in car.html. Turning goes round the spot last zoomed to, dragging takes along what is under the pointer, and zooming goes to what is under the pointer:
   each step is a share of the way to that surface, so there is no end to it; right in front of a surface the next step goes through it. */
import * as THREE from 'three';
const V3 = THREE.Vector3, UP = new V3(0, 1, 0), clamp = (x, a, b) => Math.max(a, Math.min(b, x)), THROUGH = .0011;          // metres: nearer than this one goes through

export class Nav {
  /** cam; el: the canvas; o.pick(x, y) -> distance along the view to what is there, or 0; o.bounds() -> {c, r}; o.quick() -> no gliding */
  constructor(cam, el, o) {
    Object.assign(this, {cam, el, o, target: new V3(), pivot: new V3(), yaw: 0, tilt: 0, vy: 0, vt: 0, pull: 0, at: null, moved: true, turned: 0}); this.p0 = new V3(9, 9, 9); this.t0 = new V3(); const F = this.fingers = new Map(); el.style.touchAction = 'none';
    el.addEventListener('contextmenu', e => e.preventDefault());
    el.addEventListener('wheel', e => { e.preventDefault(); const u = e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 300 : 1; this.zoom(clamp(e.deltaY * u, -240, 240) * (e.ctrlKey ? .008 : .0019), e.offsetX, e.offsetY); }, {passive: false});
    el.addEventListener('pointerdown', e => { try { el.setPointerCapture(e.pointerId); } catch {} F.set(e.pointerId, this.spot(e)); this.vy = this.vt = this.pull = 0; this.start(e); });
    el.addEventListener('pointermove', e => { const a = F.get(e.pointerId); if (!a) return; const b = this.spot(e), dx = b.x - a.x, dy = b.y - a.y; if (F.size === 1) { F.set(e.pointerId, b); if (this.how === 'pan') this.pan(dx, dy); else if (dx || dy) { const k = 5.03 / el.clientHeight; this.turn(-dx * k, -dy * k); const l = e.timeStamp - (this.tm || 0); this.vy = l > 90 ? 0 : -dx * k; this.vt = l > 90 ? 0 : -dy * k; this.tm = e.timeStamp; } return; }
      const [i, j] = [...F.values()], m = (i.x + j.x) / 2, n = (i.y + j.y) / 2, l = Math.hypot(i.x - j.x, i.y - j.y); F.set(e.pointerId, b); const [p, q] = [...F.values()], m2 = (p.x + q.x) / 2, n2 = (p.y + q.y) / 2, l2 = Math.hypot(p.x - q.x, p.y - q.y); this.pan(m2 - m, n2 - n); if (l > 10 && l2 > 10) { this.aim(m2, n2); this.step(Math.log(l / l2) * 1.15); } });
    const up = e => { if (!F.delete(e.pointerId)) return; if (F.size) this.start(e); else if (e.timeStamp - (this.tm || 0) > 60) this.vy = this.vt = 0; }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  }
  spot(e) { const r = this.el.getBoundingClientRect(); return {x: e.clientX - r.left, y: e.clientY - r.top}; }
  start(e) {
    const l = [...this.fingers.values()], a = l[0]; this.how = l.length > 1 || e.button > 0 || e.shiftKey || e.ctrlKey || e.metaKey ? 'pan' : 'turn'; this.at = null; if (this.how === 'pan') { this.reach = 0; this.grab = l.length > 1 ? [(a.x + l[1].x) / 2, (a.y + l[1].y) / 2] : [a.x, a.y]; }
    else { const v = this.pivot.clone().project(this.cam); if (Math.abs(v.x) > 1 || Math.abs(v.y) > 1 || !(Math.abs(v.z) < 1)) this.pivot.copy(this.target); }          // it went off the picture: turn about the middle
  }
  dirs() { const e = this.cam.matrixWorld.elements; return [new V3(e[0], e[1], e[2]), new V3(e[4], e[5], e[6]), new V3(-e[8], -e[9], -e[10])]; }
  get dist() { return this.cam.position.distanceTo(this.target); }
  /** Half the height of the picture at a distance. With parallel projection it is the same everywhere. */
  half(d) { return (this.cam.flat ? this.dist : d) * Math.tan(this.cam.fov * Math.PI / 360); }
  /** The point at x, y of the picture, so far along the view. */
  point(x, y, d) { const [r, u, f] = this.dirs(), h = this.half(d), w = this.el.clientWidth, v = this.el.clientHeight; return this.cam.position.clone().addScaledVector(f, d).addScaledVector(r, (x / w * 2 - 1) * h * w / v).addScaledVector(u, (1 - y / v * 2) * h); }
  turn(a, b) {
    const t = clamp(this.tilt + b, -Math.PI / 2, Math.PI / 2), q = this.cam.quaternion.clone(); b = t - this.tilt; if (!a && !b) return; if (this.cam.flat) this.leaveFlat(); this.yaw += a; this.tilt = t; this.orient(); q.invert().premultiply(this.cam.quaternion);
    for (const p of [this.cam.position, this.target]) p.sub(this.pivot).applyQuaternion(q).add(this.pivot); this.turned++; this.done();
  }
  /** From parallel to ordinary projection: the same size at the target, nothing jumps. */
  leaveFlat() { this.cam.flat = false; this.o.onflat?.(); }
  orient() { this.cam.quaternion.setFromEuler(new THREE.Euler(this.tilt, this.yaw, 0, 'YXZ')); this.cam.updateMatrixWorld(); }
  done() { this.p0.copy(this.cam.position); this.t0.copy(this.target); this.cam.updateMatrixWorld(); this.moved = true; }
  pan(dx, dy) {
    if (!dx && !dy) return; this.reach ||= this.cam.flat ? this.dist : this.o.pick(...this.grab) || this.dist; const [r, u] = this.dirs(), k = 2 * this.half(this.reach) / this.el.clientHeight, m = r.multiplyScalar(-dx * k).addScaledVector(u, dy * k); this.cam.position.add(m); this.target.add(m); this.at = null; this.done();
  }
  /** What is under x, y? From there on it is the point one zooms to and turns about. */
  aim(x, y, again) {
    const now = performance.now(), a = this.at; if (!again && a && Math.hypot(a.x - x, a.y - y) < 6 && now - a.t < 260) return; if (this.cam.flat) { this.at = {x, y, t: now, d: this.dist}; return; }
    const b = this.o.bounds(), far = this.cam.position.distanceTo(b.c), d = this.o.pick(x, y) || (a && !again && Math.hypot(a.x - x, a.y - y) < 60 && this.at.d > THROUGH * 2 ? a.d : Math.max(this.dist, far > b.r * 1.2 ? far * .9 : b.r * .12)); this.at = {x, y, t: now, d};
    this.target.copy(this.cam.position).addScaledVector(this.dirs()[2], d); this.pivot.copy(this.point(x, y, d)); this.t0.copy(this.target);
  }
  /** Zoom by e^k at x, y (k < 0: closer); glides there. */
  zoom(k, x = this.el.clientWidth / 2, y = this.el.clientHeight / 2) { if (Math.sign(k) !== Math.sign(this.pull)) this.pull = 0; this.pull += k; this.px = x; this.py = y; if (this.o.quick()) { this.aim(x, y); this.step(this.pull); this.pull = 0; } this.moved = true; }
  step(k) {
    const a = this.at, {cam, target} = this; if (!a || !k) return; const b = this.o.bounds();
    if (cam.flat) { const h = this.half(0), m = clamp(h * Math.exp(k), 4e-4, b.r * 2.5) / h, p = this.point(a.x, a.y, this.dist), q = target.clone(); target.sub(p).multiplyScalar(m).add(p); cam.position.sub(q).multiplyScalar(m).add(target); this.done(); return; }
    let m = Math.exp(k); const H = this.point(a.x, a.y, a.d);
    if (m < 1 && a.d * m < THROUGH) { cam.position.lerp(H, 1 + .0004 / a.d); this.done(); this.aim(a.x, a.y, true); this.done(); return; }          // through the surface, to what is behind it
    if (m > 1) { const most = b.r * 3.4 + .1, to = cam.position.clone().sub(H).multiplyScalar(m).add(H), l = to.distanceTo(b.c); if (l > most && l > cam.position.distanceTo(b.c)) return; }
    cam.position.sub(H).multiplyScalar(m).add(H); a.d *= m; target.copy(cam.position).addScaledVector(this.dirs()[2], a.d); this.pivot.copy(H); this.done();
  }
  /** Looks at target from so far, in this direction. */
  put(target, yaw, tilt, l) { this.target.copy(target); this.yaw = yaw; this.tilt = tilt; this.orient(); this.cam.position.copy(target).addScaledVector(this.dirs()[2], -l); this.pivot.copy(target); this.at = null; this.vy = this.vt = this.pull = 0; this.done(); }
  /** Once per picture. Whoever moved cam.position or target from outside gets the view from the one to the other. */
  update(dt) {
    if (!this.p0.equals(this.cam.position) || !this.t0.equals(this.target)) { const v = this.target.clone().sub(this.cam.position), h = Math.hypot(v.x, v.z), l = v.length(); if (l) { if (h > l * 1e-4) this.yaw = Math.atan2(-v.x, -v.z); this.tilt = Math.atan2(v.y, h); } this.orient(); this.pivot.copy(this.target); this.at = null; this.vy = this.vt = this.pull = 0; this.done(); }
    if (!this.fingers.size && (this.vy || this.vt)) { const k = Math.pow(.88, dt * 60); this.vy *= k; this.vt *= k; if (Math.abs(this.vy) + Math.abs(this.vt) < 2e-4) this.vy = this.vt = 0; else this.turn(this.vy * dt * 60, this.vt * dt * 60); }
    if (this.pull) { const k = Math.abs(this.pull) < .004 ? this.pull : this.pull * Math.min(1, dt * 14); this.pull -= k; if (Math.abs(this.pull) < 1e-6) this.pull = 0; this.aim(this.px, this.py); this.step(k); }
    const m = this.moved; this.moved = false; return m;
  }
}
