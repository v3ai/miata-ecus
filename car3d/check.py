#!/usr/bin/env python3
"""Checks a system (or all): every part has a complete record and the other way round, ids are unique, wires and neighbours exist, boxes lie inside the car.
   CAR_OUT=... python3 car3d/check.py [system ...]          CAR_YEAR=2004 CAR_TURBO=1: the Mazdaspeed, info/turbo/<system>.json on top of the texts of 2004"""
import json, os, re, sys, glob
D = os.path.dirname(os.path.abspath(__file__)); O = os.environ['CAR_OUT']; W = set(re.findall(r"^\s*(?:for .*)?(?:add|fuse|lamp|relay|valve|pull|win)\('([a-z0-9_]+)'", open(D + '/../viewer/electrical.js').read(), re.M))
idf = D + '/elec_ids.json'; W = set(json.load(open(idf))) if os.path.exists(idf) else W
names = sys.argv[1:] or sorted(os.path.basename(f)[:-3] for f in glob.glob(D + '/systems/[a-z]*.py')); every = {}; bad = 0
allids = {}
def info(s, year=int(os.environ.get('CAR_YEAR', 1996))):
    """The records of a system for a model year: the 1996 ones, changed by the file of that year (YEARS.md)."""
    r = dict(json.load(open(f'{D}/info/{s}.json'))['parts'])
    for f in [f for f in sorted(os.listdir(f'{D}/info')) if f.startswith(s + '.') and f != s + '.json'] + ([f'turbo/{s}.json'] if os.environ.get('CAR_TURBO') else []):
        if os.path.exists(f'{D}/info/{f}'):
            d = json.load(open(f'{D}/info/{f}')); a, b = d['years']
            if a <= year <= b: [r.pop(k, 0) for k in d.get('drop', [])]; r.update(d.get('parts', {}))
    return r
for f in glob.glob(O + '/[a-z]*.json'): allids.update({k: os.path.basename(f)[:-5] for k in json.load(open(f))})
KINDS = {'link', 'spin', 'piston', 'rod', 'valve', 'swing', 'slide'}; CTRL = set('hood trunk door_l door_r lids top window_l window_r steer throttle clutch_pedal brake_pedal shift_x shift_y wiper susp_fl susp_fr susp_rl susp_rr park_brake antenna selector at_button key tach speedo temp fuel oil'.split())
for s in names:
    E = []; w = E.append
    try: G = json.load(open(f'{O}/{s}.json')); I = info(s)
    except Exception as e: print(s, 'NOT READY:', e); bad += 1; continue
    for k in G.keys() - I.keys(): w(f'{k}: no record')
    for k in I.keys() - G.keys(): w(f'{k}: record without a part')
    for k, r in I.items():
        for q in ('name', 'group', 'what', 'how', 'off', 'step', 'sure', 'with'):
            if q not in r: w(f'{k}: {q} missing')
        if len(r.get('how', '')) < 60: w(f'{k}: how is too short')
        if r.get('sure') not in ('measured', 'photos', 'estimate'): w(f'{k}: sure = {r.get("sure")}')
        if r.get('off') and abs(sum(x * x for x in r['off']) - 1) > .05: w(f'{k}: off is no unit vector')
        for x in r.get('wire', []):
            if x not in W: w(f'{k}: wire {x} does not exist')
        for x in r.get('specs', []):
            if len(x) != 3 or not x[2]: w(f'{k}: spec without a source: {x}')
        an = r.get('anim') or []
        for a in an if isinstance(an, list) else [an]:
            if a.get('k') not in KINDS or (a['k'] in ('swing', 'slide') and a.get('on') not in CTRL): w(f'{k}: anim {a}')
        bp = (r.get('belt') or {}).get('path')           # seen from the front (x right, height up) the crank turns clockwise, so the belt's line must too
        if bp and sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(bp, bp[1:] + bp[:1])) * r['belt'].get('advance', 1) > 0: w(f'{k}: the belt runs against its pulleys')
        rd = r.get('ride')
        if rd and rd not in CTRL and rd not in allids: w(f'{k}: ride {rd} is no part or control')
        for t in ('what', 'how', 'fails'):
            if re.search(r'\bAI\b|/home/', r.get(t, ''), re.I): w(f'{k}: forbidden words or a local path')
    miss = {x for r in I.values() for x in r.get('with', []) if x not in allids}
    for k, b in G.items():
        if b['min'][0] < -.95 or b['max'][0] > .95 or b['min'][1] < -.82 or b['max'][1] > 3.2 or b['min'][2] < -.02 or b['max'][2] > (1.65 if k == 'li_ant_mast_fixed' else 1.5): w(f'{k}: outside the car {b["min"]} {b["max"]}')
        if allids.get(k) != s: w(f'{k}: also in system {allids.get(k)}')
    print(f'{s}: {len(G)} parts, {sum(b["tris"] for b in G.values())} triangles, {len(E)} faults' + (f', {len(miss)} neighbours not built (yet): {sorted(miss)[:6]}' if miss else ''))
    for e in E[:40]: print('   ', e)
    bad += len(E) > 0
sys.exit(bad > 0)
