"""drc.py <board.kicad_pcb> <report.txt>: KiCad's DRC through the python API, zones filled again first.

Exits 1 on an unconnected item or a violation of error severity, 2 if no report was written. Not counted, but always
printed with their number, are the two kinds the released boards carry and the reviews accepted: courtyard overlaps (the
bodies clear, and the pads meet JLCPCB's spacing table: jlc_spacing.py) and, on the motherboards, starved thermals."""
import sys, re, collections
import pcbnew

ACCEPTED = ('courtyards_overlap', 'starved_thermal')

board = pcbnew.LoadBoard(sys.argv[1])
out = sys.argv[2]
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
MM = pcbnew.EDA_UNITS_MM if hasattr(pcbnew, 'EDA_UNITS_MM') else pcbnew.EDA_UNITS_MILLIMETRES      # KiCad 9's name, 7's
ok = pcbnew.WriteDRCReport(board, out, MM, True)
if not ok:
    sys.exit(2)
txt = open(out).read()
types = collections.Counter(re.findall(r'^\[(\w+)\]', txt, re.M))
print('report written:', ok)
for m in re.findall(r'^\*\* (.*)$', txt, re.M):
    print(m)
print(dict(types))
# one block per violation: "[type]: text", a line that ends in "; error" or "; warning", then the items' positions
bad = [b for b in re.split(r'\n(?=\[|\*\*)', txt)
       if re.match(r'\[(\w+)\]', b) and re.match(r'\[(\w+)\]', b)[1] not in ACCEPTED
       and (b.startswith('[unconnected_items]') or re.search(r'; error\b', b))]
for b in bad[:40]:
    print(b)
print(f'DRC: {len(bad)} errors or unconnected items; not counted: '
      + ', '.join(f'{types[t]} {t}' for t in ACCEPTED) + f'; {len(re.findall("; warning", txt))} warnings')
sys.exit(1 if bad else 0)
