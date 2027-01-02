#!/usr/bin/env python3
"""Records of the automatic: joins info/auto_box*, auto_engine*, auto_cabin*, auto_drive* and auto_wires* into info/auto.json (the base, 1994-97) and one auto.<years>.json for every <years> that a share has.   python3 car3d/auto_info.py
A piece of the manual car may be named in the "for" of several pieces only within one share; two shares that claim the same one are reported."""
import glob, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'info'); SH = ('auto_box', 'auto_engine', 'auto_cabin', 'auto_drive', 'auto_wires'); rd = lambda n: json.load(open(f'{D}/{n}.json')) if os.path.exists(f'{D}/{n}.json') else None
base, notes, who = {}, [], {}
for s in SH:
    d = rd(s)
    if not d: continue
    notes.append(d.get('notes', '')); two = base.keys() & d['parts'].keys(); assert not two, (s, two); base.update(d['parts'])
    for k, r in d['parts'].items():
        for i in r.get('for', []):
            if who.setdefault(i, s) != s: print('claimed twice:', i, who[i], s)
def named(r): g = r['group']; return r if g.startswith('Automatic: ') else {**r, 'group': 'Automatic: ' + g[0].lower() + g[1:]}          # group names of the manual car (Pedals, Starter) must not be used twice
wr = lambda n, d: open(f'{D}/{n}.json', 'w').write(json.dumps({**d, 'parts': {k: named(r) for k, r in d['parts'].items()}}, indent=1, ensure_ascii=False) + '\n'); wr('auto', dict(notes=' '.join(n for n in notes if n), parts=base)); print('1994-97', len(base))
years = {}          # every share may have files of its own years, <share>.<years>.json; the same name goes on as auto.<years>.json, in the same order of reading as in check.py and pack_years.py
for s in SH:
    for f in sorted(glob.glob(f'{D}/{s}.*.json')): y = os.path.basename(f)[len(s) + 1:-5]; years.setdefault(y, []).append((s, json.load(open(f))))
for f in glob.glob(D + '/auto.*.json'):          # files of an earlier run whose years are no longer there
    if os.path.basename(f)[5:-5] not in years: os.remove(f)
have = {}
for y in sorted(years):
    parts, drop, yrs = {}, [], {tuple(d['years']) for _, d in years[y]}; assert len(yrs) == 1, (y, yrs); a, b = yrs.pop()
    for s, d in years[y]: two = parts.keys() & d['parts'].keys(); assert not two, (s, y, two); parts.update(d['parts']); drop += d.get('drop', [])
    wr('auto.' + y, dict(years=[a, b], parts=parts, drop=sorted(set(drop)))); have[y] = (a, b, set(drop), parts.keys())
for Y in range(1990, 2006):
    if Y == 1998: continue
    k = set(base)
    for y in sorted(have):
        a, b, drop, parts = have[y]
        if a <= Y <= b: k = (k - drop) | parts
    print(Y, len(k), end='  ')
print()
