"""sch_values.py: does every part in a schematic's netlist carry the value and the LCSC number the design source gives it?
Used by check_sch_netlist.py and check_mb_netlist.py, which compare the connections. A wrong value or order code in the schematic
changes no connection, so nothing else would notice it. Returns a list of texts, empty if all is well."""
import re


def differences(netlist_text, parts):
    sch = {}
    for block in re.split(r'\n\s*\(comp ', netlist_text)[1:]:
        ref = re.match(r'\(ref "([^"]+)"\)', block)
        value = re.search(r'\(value "([^"]*)"\)', block)
        lcsc = re.search(r'\(field \(name "LCSC"\) "([^"]*)"\)', block)
        if ref:
            sch[ref.group(1)] = (value.group(1) if value else '', lcsc.group(1) if lcsc else '')
    out = []
    for p in parts:
        ref, want = p['ref'], (str(p.get('value') or ''), str(p.get('lcsc') or ''))
        got = sch.get(ref)
        if got is None:
            out.append(f'{ref}: not in the schematic')
            continue
        for what, w, g in zip(('value', 'LCSC'), want, got):
            if w != g:
                out.append(f'{ref}: {what} {g!r} in the schematic, {w!r} in the design source')
    return out
