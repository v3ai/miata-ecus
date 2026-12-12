#!/bin/bash
# mb_rev21.sh <motherboard rev 0.20 / 0.16 / 0.17 .kicad_pcb (KiCad 7)> <out.kicad_pcb> <8995 | 9697 | 9900 | 0105> [work dir]
#
# The change order to motherboards rev 0.21 (1989-95) / 0.17 (1996-97) / 0.18 (1999-2005): Micro-Fit add-on header J5 and
# wideband plug J2, the MAP sensor back on the right, D5 as the daughterboard's key, and every track routed afresh.
#   1. mb_rev21.py         places the parts, takes off every track and via, draws no-via areas under the printed names
#   2. v3ai/router         routes the whole board ($ROUTER = its bin/router; made with commit 2103bd8): the widths and
#                          the supply feeds' priority in mb_rev21_nets.txt, JLCPCB's rules (no via within 0.1 mm of an SMD
#                          pad, 0.45 mm via hole to pad hole), ground stitching on a 4 mm lattice; stops if anything is open
#   3. mb_rev21_finish.py  doubles the vias that carry current, takes the no-via areas out, fills the ground pours
#   4. silk_clean.py       the silkscreen rule, then --check
# Steps 1 and 3 need KiCad 7's python (python3), step 4 pcbnew 9 ($K9). The router gives the same result for the same
# placed board, whatever the thread count. Afterwards: reexport.sh.
set -e
SRC=$(realpath "$1"); OUT=$2; Y=$3; T=${4:-$(mktemp -d)}
S=$(cd "$(dirname "$0")" && pwd)
PRO=${SRC%.kicad_pcb}.kicad_pro
K9=${K9:-python3}; ROUTER=${ROUTER:?path of v3ai/router bin/router}
# the soldered-down daughterboard, less the notch D5 stands in
MODULE="--keepout 114.5,94.75,236.2,165.25 --keepout 236.2,94.75,239.5,126.7 --keepout 236.2,133.3,239.5,165.25"
q() { "$@" 2>&1 | grep --line-buffered -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]; }
for f in a r f s; do cp "$PRO" $T/$f.kicad_pro; done
q python3 $S/mb_rev21.py "$SRC" $T/a.kicad_pcb $Y
$ROUTER route $T/a.kicad_pcb -o $T/r.kicad_pcb --strip --strict --via-pad-gap 100 --hole-gap 450 --via-pitch 850 \
  --net-opts $S/mb_rev21_nets.txt --stitch GND:4000 -j 4 2>&1 | grep "^connections\|^result\|^unrouted"
[ "${PIPESTATUS[0]}" = 0 ]
q python3 $S/mb_rev21_finish.py $T/r.kicad_pcb $T/f.kicad_pcb
q $K9 $S/silk_clean.py $T/f.kicad_pcb $T/s.kicad_pcb $MODULE
q $K9 $S/silk_clean.py $T/s.kicad_pcb --check $MODULE
cp $T/s.kicad_pcb "$OUT"
