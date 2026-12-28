"""Compare a merged board's exported schematic netlist with its two design sources, pad by pad.
usage: check_merged_netlist.py <year module> net.net        also writes net.net.names.json: design net -> schematic net"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import merged_common as MC


def netlist(path):
    """{(ref, pad): the schematic's full net name}, {refs}"""
    txt, pads = open(path).read(), {}
    for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "([^"]*)"\)(.*?)\)\s*(?=\(net |\)\s*\)\s*$)', txt, re.S):
        for r, p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m[2]):
            pads[(r, p)] = m[1]
    return pads, set(re.findall(r'\(comp \(ref "([^"]+)"\)', txt))


def main(module, path):
    sch, refs = netlist(path)
    core, mb = MC.parts(module)
    exp = {(p['ref'], str(k)): v for p in core + mb for k, v in p['pads'].items() if v}
    want = {p['ref'] for p in core + mb}
    # a design net is one schematic net, and the other way round
    to, back = collections.defaultdict(set), collections.defaultdict(set)
    for k, v in exp.items():
        to[v].add(sch.get(k)); back[sch.get(k)].add(v)
    short = lambda n: (n or '').split('/')[-1]                                          # noqa: E731
    bad = [(k, v, sch.get(k)) for k, v in exp.items() if short(sch.get(k)) != v]
    extra = [(k, v) for k, v in sch.items() if k not in exp and not v.startswith('unconnected')]
    split, joined = {k: v for k, v in to.items() if len(v) > 1}, {k: v for k, v in back.items() if len(v) > 1}
    parts = refs ^ want
    for name, x in (('BAD', bad), ('EXTRA', extra), ('SPLIT', list(split.items())), ('JOINED', list(joined.items())), ('PARTS', sorted(parts))):
        for i in x[:12]:
            print(' ', name, i)
    json.dump({k: next(iter(v)) for k, v in to.items() if len(v) == 1}, open(path + '.names.json', 'w'), indent=0)
    print(f'{len(want)} parts, {len(exp)} pads checked: {len(bad)} mismatches, {len(extra)} extra, {len(split)} split nets, '
          f'{len(joined)} joined nets, {len(parts)} parts in one only')
    return 1 if bad or extra or split or joined or parts else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:3]))
