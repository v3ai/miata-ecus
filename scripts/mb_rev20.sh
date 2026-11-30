#!/bin/bash
# mb_rev20.sh <motherboard rev 0.19 / 0.15 .kicad_pcb (KiCad 7)> <out.kicad_pcb> <8995 | 9697 | 9900 | 0105> [work dir]
#
# The change order to motherboards rev 0.20 (1989-95) / 0.16 (1996-2005): the bottom edge, left to right, is the
# wideband plug J2, the MAP sensor U2 (barb at the edge), USB-C J4 and a right-angle add-on header J5.
#   1. mb_rev20.py        (KiCad 7 text) J5 replaced by the right-angle header, U2 / C1-C3 / F1 / R35 / R36 moved,
#                         J5's names in two bands above it, J2's legend moved, revision
#   2. j5_clear.py        the no-via rectangles round J5's names (novia.txt); a via under a name goes (a lone ground
#                         via moves aside)
#   3. strip_rip.py       every track and via below y 169 (the daughterboard's lower land row ends at 167.3) but the
#                         ground vias of pads' stubs: almost everything in the strip moved, so it is routed afresh rather than
#                         patched; tracks crossing the line are cut at it. strip_stubs.py then takes what led to the
#                         moved parts' old places above the line, rip_conflicts.py what fouls them in their new ones
#   4. finish_route.py    joins everything, never with a via under a name, in an order that gives the long and wide
#                         runs the clear strip first: the battery feed VBAT_IN (1.2 mm), the heater HTR_PWR /
#                         LSU_HTR_N (1.0 mm), the wideband sensor's signals, USB, the MAP sensor, J5's supply and
#                         output pins (0.5 mm), then every other net; J5's ground pins; drop_orphans.py; then anything
#                         still open with a far larger search budget
#   5. improve_route.py (each strip net re-routed with the rest in place, kept where better), finish_route.py again
#      for anything open; via_out_of_pad.py, restitch.py (the stitching vias step 3 took, where they fit), stitch_islands.py (NOVIA),
#      tidy_dangling.py; with PAD_ROOM="REF.PAD:LAYER ..." pad_room.py takes the other nets' tracks out of a square
#      round each such pad and finish_route.py joins them again round it (NOTRACK; then --trim takes off the old
#      way's stubs the new join leaves dangling), for a pad no short ground track
#      can reach the pour from (rev 0.20 / 0.16: PAD_ROOM=J5.16:B.Cu on 8995 and 9900); thermal_spokes.py (a ground pad whose thermal spokes the new tracks cut gets a short
#      track into the pour or to a ground neighbour: KiCad's starved thermals); j5_clear.py --check
#   6. backport_copper.py carries the copper into the KiCad 7 file from step 1
#   7. silk_clean.py      the silkscreen rule (the daughterboard's outline counts as a part), then --check
# Steps 2-7 need pcbnew 9 ($K9). Afterwards: KiCad DRC, jlc_fab_check.py, then reexport.sh.
set -e
SRC=$(realpath "$1"); OUT=$2; Y=$3; T=${4:-$(mktemp -d)}
S=$(cd "$(dirname "$0")" && pwd)
PRO=${SRC%.kicad_pcb}.kicad_pro
K9=${K9:-python3}
MODULE=114.5,94.75,239.5,165.25
G="/Wideband, MAP, USB, AUX"      # the sheet path in the heater and AUX supply nets' names
q() { "$@" 2>&1 | grep --line-buffered -v "Debug\|swig\|leak"; }
# finish_route.py may rip other nets' tracks out of a join's way and join them again, never the supply feeds'
fin() { TW=${TW:-0.25} TW_MIN=${TW_MIN:-0.2} CL=0.22 LIMIT=${LIMIT:-3000000} NOVIA=$T/novia.txt \
        PROTECT="VBAT_IN,$G/HTR_PWR,LSU_HTR_N" MINW="$MINW" q $K9 $S/finish_route.py "$@"; }
# the narrowest each supply may be joined at, for its current (F4 1.1 A hold feeds AUX_VBAT; the outputs 0.5 mm as J5's)
MINW="VBAT_IN=1.0;$G/HTR_PWR=0.8;LSU_HTR_N=0.8;$G/AUX_VBAT=0.5;OUT_BOOST=0.5;OUT_ALT=0.5;OUT_MAINRLY=0.5"
# RESUME=d2 reuses the work dir up to the improved board (d2) and runs only the last join and the tail
if [ "$RESUME" != d2 ]; then
python3 $S/mb_rev20.py "$SRC" $T/a.kicad_pcb $Y
for f in a s1 r s c c1 p1 p2 p2f p3 p4 p5 p6 p7 p8 d d1 d2 d3 o o2 g t tr t2 ts b; do cp "$PRO" $T/$f.kicad_pro; done
q $K9 $S/j5_clear.py $T/a.kicad_pcb $T/s1.kicad_pcb $T/novia.txt
# STITCH=clear (default) also takes the strip's ground stitching vias out while it is routed and puts them back after
# (restitch.py); STITCH=keep leaves them. Which routes better depends on the board: run both, keep the better.
rm -f $T/stitch.txt
if [ "${STITCH:-clear}" = clear ]; then q $K9 $S/strip_rip.py $T/s1.kicad_pcb $T/r.kicad_pcb 169 $T/stitch.txt
else q $K9 $S/strip_rip.py $T/s1.kicad_pcb $T/r.kicad_pcb 169; fi
q $K9 $S/strip_stubs.py $T/r.kicad_pcb $T/s.kicad_pcb | tail -1
q $K9 $S/rip_conflicts.py $T/s.kicad_pcb $T/c.kicad_pcb | tail -1
q $K9 $S/rip_conflicts.py $T/c.kicad_pcb $T/c1.kicad_pcb | tail -1
TW=1.2 TW_MIN=1.0 fin $T/c1.kicad_pcb $T/p1.kicad_pcb VBAT_IN > $T/finish.log || true
TW=1.0 TW_MIN=0.8 fin $T/p1.kicad_pcb $T/p2.kicad_pcb "$G/HTR_PWR" LSU_HTR_N >> $T/finish.log || true
# FIRST="net ...": nets a full run left open, joined straight after the supply feeds (a late net loses to the earlier ones)
if [ -n "$FIRST" ]; then fin $T/p2.kicad_pcb $T/p2f.kicad_pcb $FIRST >> $T/finish.log || true; else cp $T/p2.kicad_pcb $T/p2f.kicad_pcb; fi
fin $T/p2f.kicad_pcb $T/p3.kicad_pcb LSU_UN LSU_RT LSU_VM LSU_IP >> $T/finish.log || true
TW=0.4 TW_MIN=0.25 fin $T/p3.kicad_pcb $T/p4.kicad_pcb USB_DP USB_DM USB_VBUS >> $T/finish.log || true
TW=0.4 TW_MIN=0.25 fin $T/p4.kicad_pcb $T/p5.kicad_pcb IN_MAP V5_SENS >> $T/finish.log || true
TW=0.5 fin $T/p5.kicad_pcb $T/p6.kicad_pcb "$G/AUX_VBAT" OUT_BOOST OUT_ALT OUT_MAINRLY >> $T/finish.log || true
fin $T/p6.kicad_pcb $T/p7.kicad_pcb >> $T/finish.log || true
# J5's ground pins can be left on a pour island cut off by the tracks between its rows: a track to the rest
fin $T/p7.kicad_pcb $T/p8.kicad_pcb GND:J5:16 GND:J5:17 GND:J5:18 >> $T/finish.log || true
q $K9 $S/drop_orphans.py $T/p8.kicad_pcb $T/d.kicad_pcb >> $T/finish.log
LIMIT=20000000 fin $T/d.kicad_pcb $T/d1.kicad_pcb >> $T/finish.log || true
# every net of the strip again with all the others in place, kept where shorter / fewer vias; then anything still open
VIA_COST=3 TW=0.25 TW_MIN=0.2 CL=0.22 LIMIT=3000000 NOVIA=$T/novia.txt PROTECT="VBAT_IN,$G/HTR_PWR,LSU_HTR_N" MINW="$MINW" \
  q $K9 $S/improve_route.py $T/d1.kicad_pcb $T/d2.kicad_pcb 169 4 >> $T/finish.log
fi
# the last join may rip more rounds: on a full strip one net can need several neighbours moved in turn
RIP_MAX=12 LIMIT=20000000 fin $T/d2.kicad_pcb $T/d3.kicad_pcb >> $T/finish.log || true
grep "NO PATH\|NO VIA\|left open\|improve_route" $T/finish.log || true
q $K9 $S/via_out_of_pad.py $T/d3.kicad_pcb $T/o.kicad_pcb | tail -1
if [ -s $T/stitch.txt ]; then NOVIA=$T/novia.txt q $K9 $S/restitch.py $T/o.kicad_pcb $T/o2.kicad_pcb $T/stitch.txt | tail -1
else cp $T/o.kicad_pcb $T/o2.kicad_pcb; fi
NOVIA=$T/novia.txt q $K9 $S/stitch_islands.py $T/o2.kicad_pcb $T/g.kicad_pcb | tail -3
q $K9 $S/tidy_dangling.py $T/g.kicad_pcb $T/t.kicad_pcb | tail -1
if [ -n "$PAD_ROOM" ]; then
  : > $T/notrack.txt; : > $T/notrack.txt.nets
  q $K9 $S/pad_room.py $T/t.kicad_pcb $T/tr.kicad_pcb $T/notrack.txt $PAD_ROOM
  NOTRACK=$T/notrack.txt fin $T/tr.kicad_pcb $T/t2.kicad_pcb >> $T/finish.log
  mapfile -t CUT < $T/notrack.txt.nets
  q $K9 $S/finish_route.py --trim $T/t2.kicad_pcb $T/t2.kicad_pcb "${CUT[@]}"
else cp $T/t.kicad_pcb $T/t2.kicad_pcb; fi
q $K9 $S/thermal_spokes.py $T/t2.kicad_pcb $T/ts.kicad_pcb | tail -1
$K9 $S/j5_clear.py $T/ts.kicad_pcb /dev/null $T/novia.txt --check 2>&1 | grep -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]
python3 $S/backport_copper.py $T/a.kicad_pcb $T/ts.kicad_pcb $T/b.kicad_pcb
q $K9 $S/silk_clean.py $T/b.kicad_pcb "$OUT" --keepout $MODULE
cp "$PRO" "${OUT%.kicad_pcb}.kicad_pro" 2>/dev/null || true
$K9 $S/silk_clean.py "$OUT" --check --keepout $MODULE 2>&1 | grep -v "Debug\|swig\|leak"; [ "${PIPESTATUS[0]}" = 0 ]
