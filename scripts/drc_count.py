"""drc_count.py drc.json: counts a KiCad DRC report (kicad-cli pcb drc --format json --severity-all). Exits 1 on any error or
unconnected item; courtyard overlaps and starved thermals are listed but not counted."""
import json, sys, collections
d = json.load(open(sys.argv[1]))
c = collections.Counter((v['severity'], v['type']) for v in d['violations'])
for (sev, typ), n in sorted(c.items()):
    print(f'{sev:8} {typ:32} {n}')
e = sum(n for (sev, typ), n in c.items() if sev == 'error' and typ not in ('courtyards_overlap', 'starved_thermal'))
u = len(d['unconnected_items'])
w = sum(n for (sev, typ), n in c.items() if sev == 'warning')
print(f'errors {e} (courtyard overlaps and starved thermals listed above, not counted), unconnected {u}, warnings {w}')
sys.exit(1 if e or u else 0)
