#!/bin/bash
# mb_rev27.sh <motherboard rev 0.26 / 0.21 / 0.23 / 0.22 .kicad_pcb (KiCad 7)> <out.kicad_pcb> <year module> <new rev> [work dir]
#
# The change order to motherboards rev 0.27 (1989-95) / 0.22 (1996-97) / 0.24 (1999-2000) / 0.23 (2001-05): the add-on header J5 on
# the bottom edge, a JST PUD between the wideband plug and USB-C.
#   1. mb_rev27.py         J5, J2, F1 and F4 at their new places, names printed; takes off every track and via
#   2.-6.                  v3ai/router and the finishing steps of mb_rev25.sh, with the same nets file and rules
# ROUTER, K9, KICAD9_CLI, JOBS and PROTECT as in mb_rev25.sh. Afterwards: reexport.sh.
set -e
SRC=$(realpath "$1"); OUT=$2; MOD=$3; REV=$4; T=${5:-$(mktemp -d)}
S=$(cd "$(dirname "$0")" && pwd)
K9=${K9:-python3}; ROUTER=${ROUTER:?path of v3ai/router bin/router}
MODULE="--keepout 114.5,94.75,236.2,165.25 --keepout 236.2,94.75,239.5,126.7 --keepout 236.2,133.3,239.5,165.25"
q() { "$@" 2>&1 | grep --line-buffered -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]; }
for f in a r f t p s; do cp "${SRC%.kicad_pcb}.kicad_pro" $T/$f.kicad_pro; done
q python3 $S/mb_rev27.py "$SRC" $T/a.kicad_pcb $MOD $REV
case $MOD in mb_na6) p=34;; mb_na96) p=12;; mb_nb1) p=34;; mb_nb2) p=12;; *) p=3;; esac; PROTECT=${PROTECT:-$p}
sed -E "s/^(OUT_INJ[1-4] .*) protect priority/\1 priority/; s/^(OUT_INJ[$PROTECT] .*) priority/\1 protect priority/" \
  $S/mb_rev24_nets.txt > $T/nets.txt
$ROUTER route $T/a.kicad_pcb -o $T/r.kicad_pcb --strip --strict --via-pad-gap 100 --hole-gap 450 --via-pitch 850 \
  --net-opts $T/nets.txt --stitch GND:4000 -j ${JOBS:-4} 2>&1 | grep "^connections\|^result\|^unrouted"
[ "${PIPESTATUS[0]}" = 0 ]
q python3 $S/mb_rev21_finish.py $T/r.kicad_pcb $T/f.kicad_pcb
q python3 $S/mb_tjoin.py $T/f.kicad_pcb $T/t.kicad_pcb
kicad9=${KICAD9_CLI:-kicad-cli}
"$kicad9" pcb drc --severity-error --format json -o $T/drc.json $T/t.kicad_pcb > /dev/null 2>&1
q python3 $S/mb_spokes.py $T/t.kicad_pcb $T/drc.json $T/p.kicad_pcb
q $K9 $S/silk_clean.py $T/p.kicad_pcb $T/s.kicad_pcb $MODULE
q $K9 $S/silk_clean.py $T/s.kicad_pcb --check $MODULE
cp $T/s.kicad_pcb "$OUT"
