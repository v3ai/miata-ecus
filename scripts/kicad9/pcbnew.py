"""KiCad 9's pcbnew with the two call forms of KiCad 7 that the scripts use.

KiCad 9 wants a copper layer in PAD.GetEffectivePolygon and PCB_VIA.GetWidth, because a pad or a via may have another
shape on each layer there. The scripts were written for KiCad 7 and leave the layer out: the pad call then fails, and
the via call prints an assertion. None of this project's pads or vias differs from layer to layer (the files are in
KiCad 7's format, which cannot hold that), so without a layer this uses the item's own first copper layer, and the
answer is KiCad 7's. A call that names a layer goes through unchanged.

Use: put this folder first on PYTHONPATH. `import pcbnew` then finds this file, which loads the real module from the
rest of the path under the same name; for KiCad 9 as the system's own:
    PYTHONPATH=scripts/kicad9 /usr/bin/python3 ...
and for one unpacked elsewhere, that folder after this one (PYTHONPATH=scripts/kicad9:/path/to/kicad9/python). Under
KiCad 7 or 8 it changes nothing.
"""
import importlib.util
import os
import sys

_here = os.path.dirname(os.path.realpath(__file__))
_file = next((f for f in (os.path.join(p or os.getcwd(), 'pcbnew.py') for p in sys.path)
              if os.path.isfile(f) and os.path.dirname(os.path.realpath(f)) != _here), None)
if _file is None:
    raise ImportError('scripts/kicad9/pcbnew.py found no KiCad pcbnew on the rest of the path')
_spec = importlib.util.spec_from_file_location('pcbnew', _file)
_real = importlib.util.module_from_spec(_spec)
sys.modules['pcbnew'] = _real               # what every importer gets, and what the real module's own code finds
_spec.loader.exec_module(_real)


def _copper_layer(item):
    stack = list(item.GetLayerSet().CuStack())
    return stack[0] if stack else _real.F_Cu        # a pad without copper (paste only) has one shape


if int(_real.GetMajorMinorVersion().split('.')[0]) >= 9:
    _pad_polygon, _via_width = _real.PAD.GetEffectivePolygon, _real.PCB_VIA.GetWidth

    def _GetEffectivePolygon(self, *args, **kw):
        if not args and 'aLayer' not in kw:
            args = (_copper_layer(self),)
        return _pad_polygon(self, *args, **kw)

    def _GetWidth(self, *args):
        return _via_width(self, *(args or (_copper_layer(self),)))

    _real.PAD.GetEffectivePolygon, _real.PCB_VIA.GetWidth = _GetEffectivePolygon, _GetWidth


# KiCad 10: BOARD.GetBoardPolygonOutlines also wants to be told whether to guess a missing outline; earlier versions did not guess
_outlines = _real.BOARD.GetBoardPolygonOutlines


def _get_outlines(self, shape, *args):
    try:
        return _outlines(self, shape, *args)
    except TypeError:
        if args:
            raise
        return _outlines(self, shape, False)


_real.BOARD.GetBoardPolygonOutlines = _get_outlines
