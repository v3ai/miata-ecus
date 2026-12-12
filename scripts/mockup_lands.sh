#!/bin/bash
# mockup_lands.sh <motherboard.kicad_pcb (KiCad 7)> <out.kicad_pcb> [work dir]
# mockup_lands.py's placement, then routed, finished and its silkscreen checked the way mb_rev21.sh does it.
# ROUTER = v3ai/router's bin/router, K9 = a python with pcbnew 9, python3 = KiCad 7's.
set -e
SRC=$(realpath "$1"); OUT=$2; T=${3:-$(mktemp -d)}
S=$(cd "$(dirname "$0")" && pwd)
K9=${K9:-python3}; ROUTER=${ROUTER:?path of v3ai/router bin/router}
MODULE="--keepout 114.5,94.75,236.2,165.25 --keepout 236.2,94.75,239.5,126.7 --keepout 236.2,133.3,239.5,165.25"
q() { "$@" 2>&1 | grep --line-buffered -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]; }
for f in a r f s; do cp "${SRC%.kicad_pcb}.kicad_pro" $T/$f.kicad_pro; done
q python3 $S/mockup_lands.py "$SRC" $T/a.kicad_pcb
$ROUTER route $T/a.kicad_pcb -o $T/r.kicad_pcb --strip --strict --via-pad-gap 100 --hole-gap 450 --via-pitch 850 \
  --net-opts $S/mb_rev21_nets.txt --stitch GND:4000 -j 4 2>&1 | grep "^connections\|^result\|^unrouted"
[ "${PIPESTATUS[0]}" = 0 ]
q python3 $S/mb_rev21_finish.py $T/r.kicad_pcb $T/f.kicad_pcb
q $K9 $S/silk_clean.py $T/f.kicad_pcb $T/s.kicad_pcb $MODULE
q $K9 $S/silk_clean.py $T/s.kicad_pcb --check $MODULE
cp $T/s.kicad_pcb "$OUT"
