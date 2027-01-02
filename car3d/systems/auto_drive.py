"""Ring and pinion of the 1999-2005 cars with the automatic gearbox: 41 / 10 = 4.100, where the five-speed cars have 43 / 10. Prefix at_. Same shapes, same way of cutting the teeth as in driveline.py;
everything else in the differential is the same. 1990-97: both gearboxes have the same pair, nothing is built."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import *
from fusion import *
if YEAR >= 1999:
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'driveline.py'); s = open(f).read(); a, b = s.index('# ================= propeller shaft'), s.index('# ================= hypoid gear set'); e = s.index("part('dr_pinion_shim'")
    gears = s[b:e].replace('(43, 10) if SMALL or YEAR >= 1999 else (41, 10)', '(41, 10)').replace("part('dr_ring_gear'", "part('at_ring_gear'").replace("part('dr_pinion'", "part('at_pinion'"); assert '(43, 10)' not in gears
    i = s.index("part('dr_pinion_nut'"); j = s.index('\n', i); k = s.index("part('dr_ring_gear_bolts'"); l = s.index('\n', k); h = s.index('wo = round_poly'); nb = s.index('NB = ', h); geo_ = s[nb:s.index('\n', nb)]
    c = s.index('\nC = ') if '\nC = ' in s else -1; cen = s[c:s.index('\n', c + 1)] if c > 0 else ''; yz_ = '\n'.join(q for q in s.split('\n') if q.startswith(('yz = ', 'def yz')))
    exec(compile(s[:a] + gears + cen + '\n' + yz_ + '\n' + geo_ + '\n' + s[i:j] + '\n' + s[k:l] + '\n', 'driveline.py', 'exec'))
    carve('at_ring_gear', 'dr_ring_gear_bolts'); carve('at_pinion', 'dr_pinion_nut'); SLIM.update(at_pinion=.6); flush()
    for k in ('dr_ring_gear_bolts', 'dr_pinion_nut'): bpy.data.objects.remove(PARTS.pop(k))
if __name__ == '__main__': export('auto_drive')
