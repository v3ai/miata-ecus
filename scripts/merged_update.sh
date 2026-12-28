#!/bin/bash
# merged_update.sh <year module>: brings a merged board up to today's daughterboard without routing it again. For a change that
# stays inside the daughterboard: same connection points J1 / J2, nothing new where the motherboard's tracks cross on In2 / In3.
# If it does not fit, merged_export.sh's checks say so: then build it afresh (merged_build.sh).
set -eo pipefail
MOD=$1; S=$(dirname "$(realpath "$0")"); T=$(mktemp -d); trap 'rm -rf $T' EXIT
export PYTHONPATH=$S/kicad9${PYTHONPATH:+:$PYTHONPATH}
read -r P YEAR < <(cd $S && python3 -c "import merged_common as M; print(*M.PROJECTS['$MOD'])")
D=$S/../merged/$YEAR; B=$D/$P.kicad_pcb
if python3 $S/core_stamp.py check $B; then echo "nothing to do"; exit 0; fi
python3 $S/core_stamp.py stamp $B $D/$P.kicad_sch $T/a.kicad_pcb
cp $D/$P.kicad_pro $T/a.kicad_pro
/usr/bin/python3 -c "
import pcbnew
b = pcbnew.LoadBoard('$T/a.kicad_pcb'); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save('$T/f.kicad_pcb')" 2>&1 | grep -v "Debug: \|swig\|memory leak" || true
/usr/bin/python3 $S/backport_copper.py $T/a.kicad_pcb $T/f.kicad_pcb $T/k7.kicad_pcb 2>&1 | grep -v "Debug: \|swig\|memory leak"
python3 $S/core_stamp.py stamp $T/k7.kicad_pcb $D/$P.kicad_sch $T/out.kicad_pcb
cp $T/out.kicad_pcb $B
echo "updated $B: now merged_export.sh $MOD"
