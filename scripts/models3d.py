#!/usr/bin/env python3
"""models3d.py <board.kicad_pcb> ...: points a board's parts at 3D models that exist, for KiCad's 3D viewer.

  - KiCad 9 ships its 3D library as STEP only; the boards ask for the .wrl files older versions had, and those parts then show nothing.
    Every library model becomes the .step of the same name (KiCad 7 and 8 have those too).
  - Parts the library has no model of get this project's own, boards/3dmodels/*.step (made by models3d_make.py).
Changes only the (model ...) entries, no copper; running it twice changes nothing.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); OWN = os.path.join(HERE, '..', 'boards', '3dmodels')
LIB = os.environ.get('KICAD_3DMODELS', '/usr/share/kicad/3dmodels')
# footprint (without its library): our model, or one of KiCad's for the same package
MODELS = {
    'TE_178780-1_76P': 'TE_178780-1_76P', 'TE_178780-1_76P_NB1': 'TE_178780-1_76P', 'TE_174917-6_48P': 'TE_174917-6_48P', 'TE_353830-5_72P': 'TE_353830-5_72P',
    'MPX5700AP_867B_Flat': 'MPX5700AP_867B_Flat',
    'JST_PUD_S08B-PUDSS-1_2x04_P2.00mm_Horizontal': 'JST_PUD_S08B-PUDSS-1', 'JST_PUD_S20B-PUDSS-1_2x10_P2.00mm_Horizontal': 'JST_PUD_S20B-PUDSS-1',
    'JST_PUD_S16B-PUDSS-1_2x08_P2.00mm_Horizontal': 'JST_PUD_S16B-PUDSS-1',
    'microSD_HC_Molex_47219-2001': 'Molex_47219-2001', 'SW_Push_1P1T_XKB_TS-1187A': 'XKB_TS-1187A',
    'Fuse_1812_4532Metric': 'Fuse_1812', 'Fuse_2920_7451Metric': 'Fuse_2920',
    'Infineon_PG-DSO-8-27_3.9x4.9mm_EP2.65x3mm': '${KICAD7_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.81mm.step',
}
# nothing stands on these: holes, bare pads, a net tie
BARE = re.compile(r'MountingHole|Tag-Connect|NetTie|CorePorts|Castellated|Fiducial|TestPoint')


def on_disk(m, board):
    return re.sub(r'\$\{KICAD\d+_3DMODEL_DIR\}', LIB, m).replace('${KIPRJMOD}', os.path.dirname(os.path.abspath(board)))


def main(board):
    s = open(board).read(); missing, n = [], 0
    own = '${KIPRJMOD}/' + os.path.relpath(OWN, os.path.dirname(os.path.abspath(board)))

    def footprint(m):
        nonlocal n
        t = m[0]; name = m[1].split(':')[-1]; ours = MODELS.get(name)
        if ours:
            path = ours if ours.startswith('$') else f'{own}/{ours}.step'
            t = re.sub(r'\n    \(model "[^"]*"\n(?:      .*\n)*    \)', '', t)
            t = t[:-len('\n  )')] + f'\n    (model "{path}"\n      (offset (xyz 0 0 0))\n      (scale (xyz 1 1 1))\n      (rotate (xyz 0 0 0))\n    )\n  )'
        else:
            t = re.sub(r'(\(model "\$\{KICAD\d+_3DMODEL_DIR\}[^"]*)\.wrl"', r'\1.step"', t)
        found = re.findall(r'\(model "([^"]*)"', t); n += len(found)
        if not found and not BARE.search(name) or any(not os.path.exists(on_disk(f, board)) for f in found):
            missing.append(re.search(r'\(fp_text reference "([^"]+)"', t)[1] + ' ' + name)
        return t
    new = re.sub(r'^  \(footprint "([^"]*)".*?^  \)$', footprint, s, flags=re.S | re.M)
    if new != s:
        open(board, 'w').write(new)
    print(f'models3d: {os.path.basename(board)}: {n} models{", unchanged" if new == s else ""}; parts with none: {missing or "0"}')
    return bool(missing)


if __name__ == '__main__':
    sys.exit(max([main(b) for b in sys.argv[1:]] or [0]))
