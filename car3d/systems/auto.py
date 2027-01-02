"""System `auto`: what a car with the automatic gearbox has instead of, or on top of, the manual one. All pieces at_. The page fetches it only when somebody asks for the automatic, so it is never part of another system.
Shares, each can be built alone: the gearbox with converter, rear housing and power plant frame (auto_box.py for 1990-97, auto_box_1999.py for 1999-2005), what belongs to it at the engine (auto_engine.py), in the cabin
(auto_cabin.py), the axle ratio of 1999-2005 (auto_drive.py) and the wiring (auto_wires.py). Records: info/auto.json with its year files, put together by auto_info.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import lib
export, n = lib.export, 0; lib.reset(); lib.reset = lambda: None; lib.export = lambda *a: None          # one scene for all shares, written once
for f in ('auto_box_1999.py' if lib.YEAR >= 1999 else 'auto_box.py', 'auto_engine.py', 'auto_cabin.py', 'auto_drive.py', 'auto_wires.py'):
    p = os.path.join(HERE, f)
    if not os.path.exists(p): print('share missing:', f); continue
    exec(compile(open(p).read(), p, 'exec'), {'__name__': '__main__', '__file__': p}); print(f, len(lib.PARTS) - n, 'pieces'); n = len(lib.PARTS)
bad = [k for k in lib.PARTS if not k.startswith('at_')]; assert not bad, bad
export('auto')
