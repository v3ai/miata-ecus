#!/bin/bash
# merged_build.sh <year module> [work dir]      e.g. ROUTER=.../router/bin/router merged_build.sh mb_na96
#
# A merged board from its two sources: the released motherboard (parts and outline) and the daughterboard (whole).
#   1. gen_sch_mb.py --merged    the schematic; only written when it changed other than in its ids
#   2. merged_base.py            the motherboard's half on six layers
#   3. core_stamp.py stamp       the daughterboard's half
#   4. merged_areas.py, v3ai/router, merged_finish.py     the motherboard's tracks, round the core
#   5. mb_spokes.py, silk_clean.py                        as on the motherboards
#   6. backport_copper.py, core_stamp.py                  back into a KiCad 7 file; the core exactly as in its source
# A change to the daughterboard that leaves its connection points and outer edge alone needs only: merged_update.sh.
# ROUTED = a board already routed from step 4 (skips the router, about 3 minutes).
# ROUTER = v3ai/router's bin/router (made with commit 2103bd8), JOBS, KICAD_SYMBOLS as in reexport.sh. Needs KiCad 9.
# Afterwards: merged_export.sh <year module>, the checks and the fab files.
set -eo pipefail
MOD=$1; T=${2:-$(mktemp -d)}; S=$(dirname "$(realpath "$0")"); ROOT=$S/..; ROUTER=${ROUTER:?path of v3ai/router bin/router}
export PYTHONPATH=$S/kicad9${PYTHONPATH:+:$PYTHONPATH}
q() { /usr/bin/python3 "$@" 2>&1 | grep --line-buffered -v "Debug: \|swig\|memory leak"; }
read -r P YEAR REV SHORT < <(cd $S && python3 -c "import merged_common as M; p, y = M.PROJECTS['$MOD']; print(p, y, M.REVS['$MOD'], p[-4:])")
D=$ROOT/merged/$YEAR; MB=$ROOT/motherboards/$YEAR/miata_mb_$SHORT; mkdir -p $T/sch
# 1.
U='s/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}//g'
( cd $S && MBREV=$REV python3 gen_sch_mb.py $MOD $T/sch $P --merged ../../daughterboard )
for f in $T/sch/*.kicad_sch; do
  cmp -s <(sed -E "$U" $f) <(sed -E "$U" $D/$(basename $f)) || { echo "the schematic changed: $(basename $f)"; NEW=1; }
done
[ -z "$NEW" ] || cp $T/sch/*.kicad_sch $D/             # all of them: their ids belong together
# 2., 3.
q $S/merged_base.py $MOD $MB.kicad_pcb $D/$P.kicad_sch $T/base.kicad_pcb
q $S/core_stamp.py stamp $T/base.kicad_pcb $D/$P.kicad_sch $T/a.kicad_pcb
# 4. the router works to the motherboard's rules (0.2 mm), the finished board is checked to the daughterboard's (0.15 mm)
cp $D/$P.kicad_pro $T/a.kicad_pro
q $S/merged_areas.py $T/a.kicad_pcb $T/b.kicad_pcb $T/nets.txt $MOD
cp $MB.kicad_pro $T/b.kicad_pro
if [ -z "$ROUTED" ]; then
  ROUTED=$T/r.kicad_pcb
  $ROUTER route $T/b.kicad_pcb -o $ROUTED --strict --no-retry --via-pad-gap 100 --hole-gap 450 --via-pitch 850 \
    --net-opts $T/nets.txt --stitch GND:4000 --layer-dir In2.Cu=v,In3.Cu=v,F.Cu=h,B.Cu=v --budget 1500 -j ${JOBS:-4} | grep "^connections\|^result\|^unrouted"
fi
for f in f p s; do cp $D/$P.kicad_pro $T/$f.kicad_pro; done
q $S/merged_finish.py $T/a.kicad_pcb $ROUTED $T/f.kicad_pcb; cp $D/$P.kicad_pro $T/f.kicad_pro
# 5.
kicad-cli pcb drc --severity-error --format json -o $T/f.json $T/f.kicad_pcb > /dev/null
q $S/mb_spokes.py $T/f.kicad_pcb $T/f.json $T/p.kicad_pcb
# 6.
q $S/backport_copper.py $T/a.kicad_pcb $T/p.kicad_pcb $T/k7.kicad_pcb
q $S/silk_clean.py $T/k7.kicad_pcb $T/s.kicad_pcb
q $S/core_stamp.py stamp $T/s.kicad_pcb $D/$P.kicad_sch $T/out.kicad_pcb
q $S/core_stamp.py check $T/out.kicad_pcb
cp $T/out.kicad_pcb $D/$P.kicad_pcb
python3 $S/models3d.py $D/$P.kicad_pcb
echo "built merged/$YEAR/$P.kicad_pcb"
