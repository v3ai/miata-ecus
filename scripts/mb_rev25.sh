#!/bin/bash
# mb_rev25.sh <motherboard rev 0.24 / 0.20 / 0.21 .kicad_pcb (KiCad 7)> <out.kicad_pcb> <year module> <new rev> [work dir]
#
# The change order to motherboards rev 0.25 (1989-95) / 0.21 (1996-97) / 0.22 (1999-2005; 1999-2000 then went to 0.23, same steps): the stock cases' own outline,
# screw holes and header place. Outline, holes and places come from the year module.
#   1. mb_rev25.py         outline, case holes, header and bottom edge; takes off every track and via, draws no-via areas
#                          under the printed names. On 1989-95 only the holes grow: no routing, straight to step 6
#   2. v3ai/router         routes the whole board, as in mb_rev24.sh
#                          The nets' order is mb_rev24_nets.txt's; which injector outputs are kept from being moved for later
#                          nets is chosen per board (PROTECT), so that every one of their vias has room for its second hole
#   3. mb_rev21_finish.py  doubles the vias that carry current, takes the no-via areas out, fills the ground pours
#   4. mb_tjoin.py         through tracks cut at the router's short T-joints, which KiCad's check otherwise calls open
#   5. mb_spokes.py        ground pads the new tracks left with a single copper spoke get a second way to ground
#   6. silk_clean.py       the silkscreen rule, then --check
# ROUTER = v3ai/router's bin/router, K9 = a python with pcbnew 9, KICAD9_CLI = KiCad 9's
# kicad-cli, python3 = KiCad 7's. Afterwards: reexport.sh.
set -e
SRC=$(realpath "$1"); OUT=$2; MOD=$3; REV=$4; T=${5:-$(mktemp -d)}
S=$(cd "$(dirname "$0")" && pwd)
K9=${K9:-python3}; ROUTER=${ROUTER:?path of v3ai/router bin/router}
MODULE="--keepout 114.5,94.75,236.2,165.25 --keepout 236.2,94.75,239.5,126.7 --keepout 236.2,133.3,239.5,165.25"
q() { "$@" 2>&1 | grep --line-buffered -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]; }
for f in a r f t p s; do cp "${SRC%.kicad_pcb}.kicad_pro" $T/$f.kicad_pro; done
q python3 $S/mb_rev25.py "$SRC" $T/a.kicad_pcb $MOD $REV
case $MOD in mb_na96) p=12;; mb_nb1) p=34;; mb_nb2) p=13;; *) p=3;; esac; PROTECT=${PROTECT:-$p}
sed -E "s/^(OUT_INJ[1-4] .*) protect priority/\1 priority/; s/^(OUT_INJ[$PROTECT] .*) priority/\1 protect priority/" \
  $S/mb_rev24_nets.txt > $T/nets.txt
if [ $MOD = mb_na6 ]; then cp $T/a.kicad_pcb $T/p.kicad_pcb; else
$ROUTER route $T/a.kicad_pcb -o $T/r.kicad_pcb --strip --strict --via-pad-gap 100 --hole-gap 450 --via-pitch 850 \
  --net-opts $T/nets.txt --stitch GND:4000 -j ${JOBS:-4} 2>&1 | grep "^connections\|^result\|^unrouted"
[ "${PIPESTATUS[0]}" = 0 ]
q python3 $S/mb_rev21_finish.py $T/r.kicad_pcb $T/f.kicad_pcb
q python3 $S/mb_tjoin.py $T/f.kicad_pcb $T/t.kicad_pcb
kicad9=${KICAD9_CLI:-kicad-cli}
"$kicad9" pcb drc --severity-error --format json -o $T/drc.json $T/t.kicad_pcb > /dev/null 2>&1
q python3 $S/mb_spokes.py $T/t.kicad_pcb $T/drc.json $T/p.kicad_pcb
fi
q $K9 $S/silk_clean.py $T/p.kicad_pcb $T/s.kicad_pcb $MODULE
q $K9 $S/silk_clean.py $T/s.kicad_pcb --check $MODULE
cp $T/s.kicad_pcb "$OUT"
