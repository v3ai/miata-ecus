#!/usr/bin/env python3
"""Does every plug of the car's wiring sit on the socket it belongs to?  Crossing tests do not see a plug that hangs in the air beside its socket.
   python3 scripts/check_car_plugs.py FOLDER [FOLDER ...] [--pairs FOLDER] [--with FOLDER] [--limit 2] [--list] [plug ...]
   FOLDER: a CAR_OUT with the built systems and .electric_paths.json (written by systems/electric.py: mouth, direction and socket part of every plug).
   --pairs: take the pairs plug -> socket of another folder of the same engine, for a wiring built before they were written down; --with: systems that FOLDER does not have are taken from there (e.g. a trial folder with one system)
   --list: every pair, not only the faults.  Exit code 1 when a plug is off.  Run with the environment of car3d/run.sh (numpy, numba, DracoPy).
   Two measurements:  gap = the smallest distance from the rim of the plug's mouth to the socket part, in mm, at most --limit;
   on = how much of the mouth has the socket straight ahead within 25 mm (lines along the way the plug is pushed on), at least a third, or the middle of the mouth within 4 mm of the part (thin blades and wires), so a plug that only touches its part's edge or looks past it is found too."""
import glob, json, os, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'car3d')); import mesh as Me
a = sys.argv[1:]; opt = lambda k, d=None: (a.pop(a.index(k) + 1), a.remove(k))[0] if k in a else d
LIMIT, PAIRS, WITH = float(opt('--limit', 2)), opt('--pairs'), opt('--with'); LIST = '--list' in a; a = [x for x in a if x != '--list']
DIRS = [x for x in a if os.path.isdir(x)]; ONLY = {x for x in a if not os.path.isdir(x)}
# plugs that cannot be seated: plug -> why. They are listed, not counted
KNOWN = {'keyin': 'the key switch stands within a millimetre of the column cover, no room for its plug: it stays 11 mm in front, hidden in the cover',
         'defh': 'hangs loose behind the seats, its other half belongs to the hardtop'}

# mouth and direction, more than one pair when the years differ
# sockets at the end of a lead or on a part with many faces, where touching the part proves nothing: mouth (mm) and the way the plug comes off, measured on the built parts; at most 6 mm and 30 degrees away
SEATS = {'op_abs_sensor_fl': ((577, 40, 541), (.03, .69, .72)), 'op_abs_sensor_fr': ((-577, 40, 541), (-.03, .69, .72)), 'op_abs_sensor_rl': ((469, 2116, 493), (-.72, -.47, .51)), 'op_abs_sensor_rr': ((-469, 2116, 493), (.72, -.47, .51)),
         'gb_switch_reverse': ((104, 883, 428), (0, 1, 0)), 'gb_switch_neutral': ((-85, 903, 431), (0, 1, 0)),
         'tr_door_speaker_l': ((720, 869, 401), (0, 0, -1), (721, 770, 408), (0, 0, -1)), 'tr_door_speaker_r': ((-720, 869, 401), (0, 0, -1), (-721, 770, 408), (0, 0, -1))}          # second car: 1999 on, then 1990-97
SEATS.update({k.replace('op_abs', 'br_abs'): v for k, v in SEATS.items() if 'abs' in k})

def near(p, A, B, C):
    """smallest distance of point p to the triangles"""
    ab, ac, ap = B - A, C - A, p - A; d1, d2, aa, bb, q = (ab * ap).sum(1), (ac * ap).sum(1), (ab * ab).sum(1), (ac * ac).sum(1), (ab * ac).sum(1); den = aa * bb - q * q + 1e-20
    v, w = (bb * d1 - q * d2) / den, (aa * d2 - q * d1) / den; best = np.where((v >= 0) & (w >= 0) & (v + w <= 1), ((A + ab * v[:, None] + ac * w[:, None] - p) ** 2).sum(1), 9.)
    for s, e in ((A, B), (B, C), (A, C)): se = e - s; t = np.clip(((p - s) * se).sum(1) / ((se * se).sum(1) + 1e-20), 0, 1); best = np.minimum(best, ((s + se * t[:, None] - p) ** 2).sum(1))
    return float(np.sqrt(best.min()))
def ray(o, d, A, B, C):
    """distance from o along d to the first triangle, 9 if none"""
    e1, e2 = B - A, C - A; h = np.cross(d, e2); det = (e1 * h).sum(1); k = np.abs(det) > 1e-14; f = 1 / np.where(k, det, 1); s = o - A; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ d); t = f * (e2 * q).sum(1)
    m = k & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0); return float(t[m].min()) if m.any() else 9.

def check(D):
    J = json.load(open(D + '/.electric_paths.json')); src = J.get('plugs') or {}; pairs = src or (json.load(open(PAIRS + '/.electric_paths.json'))['plugs'] if PAIRS else None)
    if not pairs: print(D, ': this wiring has no list plug -> socket; build electric again or give --pairs'); return 1
    files = {os.path.basename(f): f for d in (WITH, D) if d for f in glob.glob(d + '/*.glb')}; M = {}
    for f in files.values(): M.update({k: v for k, v in Me.load(f)[0].items()})
    print(f'== {D}'); bad = n = 0
    for u, pos in J['units'].items():
        part = next((x for x in ('op_abs_p_' + u, 'el_p_' + u) if x in M), None)
        if not part or u not in pairs or ONLY and u not in ONLY: continue
        p = np.array(pos, float); N = np.array(pairs[u]['n'], float)
        if not src:                          # older wiring: the direction from where the wires leave the plug
            w = J['ways'].get('u:' + u); d = np.array(w[0][-1], float) - p if w and len(w[0]) > 1 else np.zeros(3); l = np.linalg.norm(d); N = d / l if .004 < l < .1 else N
        v = np.asarray(M[part][0], float); s = (v - p) @ N; near_ = v[np.linalg.norm(v - p, axis=1) < .06]; s = (near_ - p) @ N; rim = near_[s < s.min() + .0015] if len(near_) else p[None]; rim = np.unique(rim.round(4), axis=0)
        face = np.vstack([p[None], p + (rim - p) * .35, p + (rim - p) * .75, p + (rim - p) * .98]); to = pairs[u]['to']
        if to == '' and u in KNOWN: print(f'  {u:10} known ({KNOWN[u]})'); continue
        if to == '': print(f'  {u:10} BAD  no socket part named, an estimated place'); bad += 1; continue
        names = [to] if to else [k for k in M if k.startswith(('el_', 'op_abs_')) and not k.startswith(('el_p_', 'op_abs_p_', 'el_w_', 'op_abs_w_', 'el_loom', 'el_branch', 'op_abs_branch', 'el_clips', 'el_label', 'el_gro'))]
        if to and to not in M: print(f'  {u:10} BAD  socket {to} is not in this car'); bad += 1; continue
        T = [(k, np.asarray(M[k][0], float), np.asarray(M[k][1])) for k in names]; T = [(k, v_, f_) for k, v_, f_ in T if to or ((v_.min(0) < p + .06) & (v_.max(0) > p - .06)).all()]; gap, on, where, mid = 99., 0., '-', 99.
        for k, v_, f_ in T:
            A, B, C = (v_[f_[:, i]] for i in range(3)); g = min(near(x, A, B, C) for x in np.vstack([p[None], rim[::max(1, len(rim) // 60)]])) * 1000; h = np.mean([ray(x + N * .008, -N, A, B, C) < .033 for x in face[::max(1, len(face) // 60)]])
            if (h < 1 / 3, g) < (on < 1 / 3, gap): gap, on, where, mid = g, h, k, near(p, A, B, C) * 1000
        n += 1; ok = gap <= LIMIT and (on >= 1 / 3 or mid <= 4); q = SEATS.get(to); q = min(zip(q[::2], q[1::2]), key=lambda e: np.linalg.norm(p * 1000 - e[0])) if q else None; far = np.linalg.norm(p * 1000 - q[0]) if q else 0; turn = np.degrees(np.arccos(np.clip(N @ np.array(q[1]) / np.linalg.norm(q[1]), -1, 1))) if q else 0; ok &= far <= 6 and turn <= 30; why = KNOWN.get(u) if not ok else None; bad += not ok and not why
        if not ok or LIST: print(f'  {u:10} {"ok   " if ok else "known" if why else "BAD  "} gap {min(gap, 99):5.1f} mm  on {on * 100:3.0f} %  -> {where if to is None else to}   at ({p[0] * 1000:.0f}, {p[1] * 1000:.0f}, {p[2] * 1000:.0f})' + (f'   {far:.0f} mm and {turn:.0f} degrees from the socket’s mouth' if far > 6 or turn > 30 else '') + (f'   ({why})' if why else ''), flush=True)
    print(f'{n} plugs, {bad} off'); return bad
if __name__ == '__main__': sys.exit(1 if sum(check(d.rstrip('/')) for d in DIRS) or not DIRS else 0)
