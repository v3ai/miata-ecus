#!/bin/bash
# daughter_rev17.sh <daughterboard rev 0.16 .kicad_pcb (KiCad 7)> <out.kicad_pcb> [work dir]
#
# The change order to daughterboard rev 0.17, four layers instead of six (daughter_rev17.py). Same parts, places and pinout.
# ROUTER = v3ai/router's bin/router (made with commit 2103bd8), JOBS. Needs KiCad 9. The router gives the same board every time.
# Afterwards: bump design.REV, reexport.sh daughter.
set -eo pipefail
SRC=$(realpath "$1"); OUT=$2; T=${3:-$(mktemp -d)}; S=$(dirname "$(realpath "$0")"); ROUTER=${ROUTER:?path of v3ai/router bin/router}
export PYTHONPATH=$S/kicad9${PYTHONPATH:+:$PYTHONPATH} SIX=$SRC
q() { /usr/bin/python3 "$@" 2>&1 | grep --line-buffered -v "Debug: \|swig\|memory leak" || [ "${PIPESTATUS[0]}" = 0 ]; }
q $S/daughter_rev17.py four "$SRC" $T/four.kicad_pcb
for f in four strip routed filled; do cp "${SRC%.kicad_pcb}.kicad_pro" $T/$f.kicad_pro; done
q $S/daughter_rev17.py strip $T/four.kicad_pcb $T/strip.kicad_pcb $T/nets.txt
$ROUTER route $T/strip.kicad_pcb -o $T/routed.kicad_pcb --strict --no-retry --via-pad-gap 100 --hole-gap 450 \
  --net-opts $T/nets.txt --stitch GND:3000 --layer-dir F.Cu=any,B.Cu=v --budget 600 -j ${JOBS:-4} | grep "^connections\|^result\|^unrouted"
q $S/daughter_rev17.py fill $T/routed.kicad_pcb $T/filled.kicad_pcb
q $S/backport_copper.py $T/four.kicad_pcb $T/filled.kicad_pcb "$OUT"
