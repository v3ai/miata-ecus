#!/bin/bash
# render_strip.sh <board.kicad_pcb> <out.png> [y_top mm] [layers]
# A PNG of a motherboard's bottom strip (from y_top, default 158, to the bottom edge) through KiCad 7's PDF plot and
# Ghostscript, for machines without rsvg-convert (scripts/render.sh). The board is plotted from a copy on an A3 page:
# on A4 the motherboards' bottom edge (y 211.5) falls off the page.
set -e
SRC=$1; OUT=$2; Y0=${3:-158}; L=${4:-F.Cu,F.SilkS,F.Fab,Edge.Cuts}
T=$(mktemp -d)
sed 's/(paper "A4")/(paper "A3")/' "$SRC" > $T/b.kicad_pcb
kicad-cli pcb export pdf -l "$L" -o $T/b.pdf $T/b.kicad_pcb > /dev/null
gs -q -dNOPAUSE -dBATCH -sDEVICE=png16m -r300 -sOutputFile=$T/b.png $T/b.pdf
python3 - "$T/b.png" "$OUT" "$Y0" <<'EOF'
import sys
from PIL import Image
im = Image.open(sys.argv[1])
s = im.width / 420.0                       # A3 landscape, px per mm
c = im.crop((int(98 * s), int(float(sys.argv[3]) * s), int(256 * s), int(213 * s)))
c.resize((2000, c.height * 2000 // c.width), Image.LANCZOS).save(sys.argv[2])
EOF
rm -rf $T
