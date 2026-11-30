#!/bin/bash
# mb_altpu.sh <motherboard rev 0.16 .kicad_pcb (KiCad 7), 1999-2000 or 2001-05> <out.kicad_pcb> <9900 | 0105> [work dir]
#
# The change order to motherboards rev 0.17 for 1999-2000 and 2001-05: the alternator control wire's pull-up
# footprints D6 / R43, not fitted (VERIFICATION.md, open item M5).
#   1. mb_altpu.py        (KiCad 7 text) D6 (SOD-123) and R43 (1206) right of J5, the net ALT_PU, revision
#   2. j5_clear.py writes the no-via rectangles round J5's names; rip_conflicts.py cuts what DRC finds too near the new
#      pads (twice); finish_route.py joins D6 / R43 (OUT_ALT, V5_EXT, ALT_PU) and the cut nets, never with a via
#      under a J5 name; drop_orphans.py, finish_route.py --trim on those nets, via_out_of_pad.py, stitch_islands.py,
#      tidy_dangling.py, thermal_spokes.py (KiCad's starved thermals), j5_clear.py --check, backport_copper.py into
#      the text from step 1
#   3. silk_clean.py      the silkscreen rule (the daughterboard's outline counts as a part), then --check
# Steps 2-3 need pcbnew 9 ($K9). Afterwards: KiCad DRC, jlc_fab_check.py, then reexport.sh.
set -e
SRC=$(realpath "$1"); OUT=$2; Y=$3; T=${4:-$(mktemp -d)}
S=$(cd "$(dirname "$0")" && pwd)
PRO=${SRC%.kicad_pcb}.kicad_pro
K9=${K9:-python3}
MODULE=114.5,94.75,239.5,165.25
G="/Wideband, MAP, USB, AUX"
q() { "$@" 2>&1 | grep --line-buffered -v "Debug\|swig\|leak"; }
fin() { TW=${TW:-0.25} TW_MIN=${TW_MIN:-0.2} CL=0.22 LIMIT=${LIMIT:-3000000} NOVIA=$T/novia.txt \
        PROTECT="VBAT_IN,$G/HTR_PWR,LSU_HTR_N" \
        MINW="VBAT_IN=1.0;$G/HTR_PWR=0.8;LSU_HTR_N=0.8;$G/AUX_VBAT=0.5;OUT_BOOST=0.5;OUT_ALT=0.5;OUT_MAINRLY=0.5" \
        q $K9 $S/finish_route.py "$@"; }
python3 $S/mb_altpu.py "$SRC" $T/a.kicad_pcb $Y
for f in a s c c1 c2 c3 c4 d o g t ts b; do cp "$PRO" $T/$f.kicad_pro; done
q $K9 $S/j5_clear.py $T/a.kicad_pcb $T/s.kicad_pcb $T/novia.txt
q $K9 $S/rip_conflicts.py $T/s.kicad_pcb $T/c.kicad_pcb | tail -1
q $K9 $S/rip_conflicts.py $T/c.kicad_pcb $T/c1.kicad_pcb | tail -1
fin $T/c1.kicad_pcb $T/c2.kicad_pcb OUT_ALT V5_EXT ALT_PU > $T/finish.log || true
fin $T/c2.kicad_pcb $T/c3.kicad_pcb >> $T/finish.log || true
q $K9 $S/drop_orphans.py $T/c3.kicad_pcb $T/c4.kicad_pcb >> $T/finish.log
grep "NO PATH\|NO VIA\|left open" $T/finish.log || true
q $K9 $S/finish_route.py --trim $T/c4.kicad_pcb $T/d.kicad_pcb OUT_ALT V5_EXT ALT_PU
q $K9 $S/via_out_of_pad.py $T/d.kicad_pcb $T/o.kicad_pcb | tail -1
NOVIA=$T/novia.txt q $K9 $S/stitch_islands.py $T/o.kicad_pcb $T/g.kicad_pcb | tail -3
q $K9 $S/tidy_dangling.py $T/g.kicad_pcb $T/t.kicad_pcb | tail -1
q $K9 $S/thermal_spokes.py $T/t.kicad_pcb $T/ts.kicad_pcb | tail -1
$K9 $S/j5_clear.py $T/ts.kicad_pcb /dev/null $T/novia.txt --check 2>&1 | grep -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]
python3 $S/backport_copper.py $T/a.kicad_pcb $T/ts.kicad_pcb $T/b.kicad_pcb
q $K9 $S/silk_clean.py $T/b.kicad_pcb "$OUT" --keepout $MODULE
cp "$PRO" "${OUT%.kicad_pcb}.kicad_pro" 2>/dev/null || true
$K9 $S/silk_clean.py "$OUT" --check --keepout $MODULE 2>&1 | grep -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]
