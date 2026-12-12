#!/bin/bash
# mb_rev22.sh <motherboard rev 0.21 / 0.17 / 0.18 .kicad_pcb (KiCad 7)> <out.kicad_pcb> <new rev> [work dir]
#
# The change order to motherboards rev 0.22 (1989-95) / 0.18 (1996-97) / 0.19 (1999-2005): resistors and diodes at least
# 9 mm from the daughterboard's lands, the add-on header J5 turned so its latch faces the daughterboard (pin n's signal is
# now on pin 21 - n), and every track routed afresh. The places are the mockup's (mockups/2026-12_land-clearance).
#   1. mockup_lands.py     places the parts, takes off every track and via, draws no-via areas under the printed names
#   2. v3ai/router         routes the whole board, as in mb_rev21.sh
#   3. mb_rev21_finish.py  doubles the vias that carry current, takes the no-via areas out, fills the ground pours
#   4. mb_spokes.py        ground pads the new tracks left with a single copper spoke get a second way to ground
#   5. silk_clean.py       the silkscreen rule, then --check
# ROUTER = v3ai/router's bin/router, K9 = a python with pcbnew 9, KICAD9_CLI = KiCad 9's
# kicad-cli, python3 = KiCad 7's. Afterwards: reexport.sh.
set -e
SRC=$(realpath "$1"); OUT=$2; REV=$3; T=${4:-$(mktemp -d)}
S=$(cd "$(dirname "$0")" && pwd)
K9=${K9:-python3}; ROUTER=${ROUTER:?path of v3ai/router bin/router}
MODULE="--keepout 114.5,94.75,236.2,165.25 --keepout 236.2,94.75,239.5,126.7 --keepout 236.2,133.3,239.5,165.25"
q() { "$@" 2>&1 | grep --line-buffered -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]; }
for f in a r f p s; do cp "${SRC%.kicad_pcb}.kicad_pro" $T/$f.kicad_pro; done
q python3 $S/mockup_lands.py "$SRC" $T/a.kicad_pcb $REV
$ROUTER route $T/a.kicad_pcb -o $T/r.kicad_pcb --strip --strict --via-pad-gap 100 --hole-gap 450 --via-pitch 850 \
  --net-opts $S/mb_rev21_nets.txt --stitch GND:4000 -j 4 2>&1 | grep "^connections\|^result\|^unrouted"
[ "${PIPESTATUS[0]}" = 0 ]
q python3 $S/mb_rev21_finish.py $T/r.kicad_pcb $T/f.kicad_pcb
kicad9=${KICAD9_CLI:-kicad-cli}
"$kicad9" pcb drc --severity-error --format json -o $T/drc.json $T/f.kicad_pcb > /dev/null 2>&1
q python3 $S/mb_spokes.py $T/f.kicad_pcb $T/drc.json $T/p.kicad_pcb
q $K9 $S/silk_clean.py $T/p.kicad_pcb $T/s.kicad_pcb $MODULE
q $K9 $S/silk_clean.py $T/s.kicad_pcb --check $MODULE
cp $T/s.kicad_pcb "$OUT"
