#!/usr/bin/env python3
"""verification_status.py [--write] [--list STATE]

Reads the verification checklist (verification/1_*.md ... 5_*.md), checks its format and counts the states.

  (no option)    print the table of states per track
  --list STATE   also list every item in that state (OPEN, PASS, FAIL, BENCH, CAR, ACCEPTED)
  --write        put the table into verification/README.md, between the state:begin / state:end marks

Exit status 1 if an item breaks the format: every item starts with "- **ID title", carries exactly one
"**State: WORD**", and every state but OPEN is followed by "(date, commit): evidence". IDs must be unique.
"""
import glob, os, re, sys

HERE = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'verification')
STATES = ('OPEN', 'PASS', 'FAIL', 'BENCH', 'CAR', 'ACCEPTED')
ITEM = re.compile(r'^- \*\*([A-Z]+-\d+)(?= |\*\*).*?(?=^- |^#|\Z)', re.M | re.S)
STATE = re.compile(r'\*\*State: ([A-Z]+)\*\*(.*)', re.S)
EVIDENCE = re.compile(r'^ \(\d{4}-\d\d-\d\d, [0-9a-f]{7,}\): \S')


def read():
    rows, errors, seen = [], [], {}
    for path in sorted(glob.glob(os.path.join(HERE, '[1-9]_*.md'))):
        name = os.path.basename(path)
        text = open(path, encoding='utf-8').read()
        title = text.split('\n', 1)[0].lstrip('# ').strip()
        count = dict.fromkeys(STATES, 0)
        items = []
        bullets = len(re.findall(r'^- ', text, re.M))
        found_items = ITEM.findall(text)
        if bullets != len(found_items):
            errors.append(f'{name}: {bullets} list entries but {len(found_items)} start with "- **ID "')
        for m in ITEM.finditer(text):
            iid, body = m.group(1), m.group(0)
            if iid in seen:
                errors.append(f'{name}: {iid} is also in {seen[iid]}')
            seen[iid] = name
            found = re.findall(r'\*\*State: ', body)
            s = STATE.search(body)
            if len(found) != 1 or not s:
                errors.append(f'{name}: {iid} has {len(found)} State entries (one is needed)')
                continue
            word, rest = s.group(1), s.group(2)
            if word not in STATES:
                errors.append(f'{name}: {iid} has the unknown state {word}')
                continue
            if word != 'OPEN' and not EVIDENCE.match(rest):
                errors.append(f'{name}: {iid} is {word} without "(date, commit): evidence"')
            count[word] += 1
            head = ' '.join(body.split('**')[1].split())
            items.append((iid, word, head))
        rows.append((name, title, count, items))
    return rows, errors


def table(rows):
    out = ['| Track | Points | ' + ' | '.join(STATES) + ' |', '|---|---|' + '---|' * len(STATES)]
    total = dict.fromkeys(STATES, 0)
    for name, title, count, items in rows:
        out.append(f'| [{title}]({name}) | {len(items)} | ' + ' | '.join(str(count[s]) for s in STATES) + ' |')
        for s in STATES:
            total[s] += count[s]
    out.append(f'| **All** | **{sum(total.values())}** | ' + ' | '.join(f'**{total[s]}**' for s in STATES) + ' |')
    return '\n'.join(out)


def main():
    rows, errors = read()
    t = table(rows)
    print(t)
    if '--list' in sys.argv:
        want = sys.argv[sys.argv.index('--list') + 1].upper()
        print()
        for name, title, count, items in rows:
            for iid, word, head in items:
                if word == want:
                    print(f'{head[:150]}')
    if '--write' in sys.argv and not errors:
        path = os.path.join(HERE, 'README.md')
        text = open(path, encoding='utf-8').read()
        a, b = '<!-- state:begin -->', '<!-- state:end -->'
        if a not in text or b not in text:
            errors.append('README.md has no state:begin / state:end marks')
        else:
            text = text[:text.index(a) + len(a)] + '\n' + t + '\n' + text[text.index(b):]
            open(path, 'w', encoding='utf-8').write(text)
            print('\nwrote the table into verification/README.md')
    for e in errors:
        print('FORMAT:', e)
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
