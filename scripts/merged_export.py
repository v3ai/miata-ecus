"""merged_export.py <year module> <board.kicad_pcb> <outdir>: JLCPCB BOM and placement, self-order BOM and parts list of a
merged board; the 1989-95 board gets a set for each of its two assembly versions (..._for-1989-93_...). Each half's parts follow their own board's rules in order_bom.py; the files carry the merged part numbers."""
import collections
import csv
import os
import sys

import pcbnew

import merged_common as MC
import order_bom


def main(module, board, out):
    b = pcbnew.LoadBoard(board)
    for version in MC.versions(module):
        write_set(module, b, out, version)


def write_set(module, b, out, version):
    pre = f'miata-ecu-{MC.PROJECTS[module][1]}-merged-rev{MC.REVS[module]}_' + (f'for-{version}_' if version else '')
    core, mb = MC.parts(module, version)
    own = [p for p in MC.mb_parts(module, version) if p['ref'] != 'NT1']              # under their own names: order_bom.py goes by them
    refs = [p['ref'] for p in own]
    fitted = [p for p in core if order_bom.is_jlc('daughter', p)] + [
        dict(p, ref=MC.renumber(p['ref'])) for p in own if order_bom.is_jlc('mb', p)]
    agg = collections.OrderedDict()
    for p in fitted:                                                         # one line an LCSC part and footprint
        v = p['value']
        if p['ref'].startswith('J') and order_bom.MPN.get(p['lcsc'], {}).get('mpn'):
            v = order_bom.MPN[p['lcsc']]['mpn']
        agg.setdefault((p['fp'].split(':')[1], p['lcsc']), (v, []))[1].append(p['ref'])
    with open(f'{out}/{pre}jlcpcb_bom.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
        for (fp, lcsc), (v, r) in agg.items():
            w.writerow([v, ','.join(r), fp, lcsc])
    names = {p['ref'] for p in fitted}
    placed = [order_bom.cpl_row(fp) for fp in b.GetFootprints() if fp.GetReference() in names]
    assert {r[0] for r in placed} == names and len(placed) == len(names)
    with open(f'{out}/{pre}jlcpcb_cpl.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        w.writerows(placed)
    path = f'{out}/{pre}self_order_bom.csv'
    order_bom.write_self_bom('mb', own, path, module)
    rows = list(csv.reader(open(path, newline='')))
    for r in rows[1:]:
        r[3], r[9] = ','.join(MC.renumber(x) for x in r[3].split(',') if x), MC.rename_text(r[9], refs)
    with open(path, 'w', newline='') as f:
        csv.writer(f).writerows(rows)
    with open(f'{out}/{pre}parts_list.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Ref', 'Value', 'Footprint', 'LCSC', 'Assembly', 'Half', 'Description'])
        for half, ps in (('daughterboard', core), ('motherboard', mb)):
            for p in ps:
                asm = ('JLC' if p['ref'] in names else 'copper only' if p['ref'] in ('J1', 'J2', 'J3', 'J102', MC.renumber('NT1'))
                       else 'case hole' if p['ref'].startswith('H') else 'hand-fit' if p['lcsc'] else 'hand-fit / not fitted')
                w.writerow([p['ref'], p['value'], p['fp'], p['lcsc'], asm, half, p.get('desc', '')])
    print(f'{len(agg)} BOM lines, {len(names)} parts for JLCPCB to place' + (f' ({version})' if version else ''))


if __name__ == '__main__':
    main(*sys.argv[1:4])
