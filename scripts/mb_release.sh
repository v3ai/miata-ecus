#!/bin/bash
# mb_release.sh <year module> <short name, e.g. 8993> <routed board> <schematic dir> <outdir>
# Checks the part numbers, links the board to the schematic, clears the silkscreen off pads and parts, runs the board's
# checks (any failure stops the release) and exports the fab files and the schematic PDF. The silkscreen step needs
# pcbnew 9 ($K9, README "Rebuilding").
set -eo pipefail
TMP=$(mktemp -d); trap 'rm -rf $TMP' EXIT
MOD=$1; SHORT=$2; BRD=$(realpath $3); SCH=$(realpath $4); OUT=$5
S=$(dirname $(realpath $0))
P=miata_mb_$SHORT
export PYTHONPATH=$S/kicad9${PYTHONPATH:+:$PYTHONPATH}      # changes nothing under KiCad 7
K9=${K9:-/usr/bin/python3}
# the soldered-down daughterboard, less the notch that D5 stands in (as in reexport.sh)
MODULE="--keepout 114.5,94.75,236.2,165.25 --keepout 236.2,94.75,239.5,126.7 --keepout 236.2,133.3,239.5,165.25"
check() {   # <name> <command...>: prints the check's last line; if it fails, prints all it said and stops the release
  local name=$1 rc=0; shift
  "$@" > $TMP/$name.txt 2>&1 || rc=$?
  if [ $rc = 0 ]; then echo "  $name: $(grep -v 'Debug: \|swig\|memory leak' $TMP/$name.txt | tail -1)"; return; fi
  cat $TMP/$name.txt; echo "  $name FAILED (exit $rc): not released"; exit 1
}
check part_numbers python3 $S/check_lcsc.py
mkdir -p $OUT/fab
cp $SCH/*.kicad_sch $OUT/
cp $BRD $OUT/$P.kicad_pcb.tmp
cp $(ls $(dirname $BRD)/*_placed.kicad_pro | head -1) $OUT/$P.kicad_pro
cp $OUT/$P.kicad_pro $OUT/$P.kicad_pcb.kicad_pro 2>/dev/null || true
( cd $OUT && kicad-cli sch export netlist --format kicadsexpr -o $TMP/$P.net $P.kicad_sch >/dev/null 2>&1 )
python3 $S/check_mb_netlist.py $MOD $TMP/$P.net
cp $OUT/$P.kicad_pro $OUT/${P}_in.kicad_pro
mv $OUT/$P.kicad_pcb.tmp $OUT/${P}_in.kicad_pcb
/usr/bin/python3 $S/link_board.py $OUT/${P}_in.kicad_pcb $SCH/fp_paths.txt $TMP/$P.net.names.json $OUT/$P.kicad_pcb
rm -f $OUT/${P}_in.kicad_pcb $OUT/${P}_in.kicad_pro $OUT/$P.kicad_pcb.kicad_pro $OUT/*.kicad_prl
/usr/bin/python3 $S/mb_tvs_copper.py $OUT/$P.kicad_pcb      # 1989-93 injector clamps: heat-spreading copper
/usr/bin/python3 $S/mb_cleanup.py $OUT/$P.kicad_pcb
/usr/bin/python3 $S/silk_jlc.py $OUT/$P.kicad_pcb > /dev/null                 # JLCPCB silkscreen minimums
/usr/bin/python3 $S/via_hole_gap.py $OUT/$P.kicad_pcb $OUT/$P.kicad_pcb | grep -v leak | tail -1   # 0.45 mm via to pad hole
/usr/bin/python3 $S/mb_gnd_islands.py $OUT/$P.kicad_pcb | grep -v leak        # ground pads the pours could not reach
check silk_clean $K9 $S/silk_clean.py $OUT/$P.kicad_pcb $TMP/s.kicad_pcb $MODULE      # silkscreen off pads and parts
cp $TMP/s.kicad_pcb $OUT/$P.kicad_pcb
check silkscreen $K9 $S/silk_clean.py $OUT/$P.kicad_pcb --check $MODULE
check drc /usr/bin/python3 $S/drc.py $OUT/$P.kicad_pcb $OUT/fab/drc_report.txt
check jlc_spacing /usr/bin/python3 $S/jlc_spacing.py $OUT/$P.kicad_pcb
check jlc_fab_check /usr/bin/python3 $S/jlc_fab_check.py $OUT/$P.kicad_pcb
/usr/bin/python3 $S/mb_export.py $MOD $OUT/$P.kicad_pcb $OUT/fab
( cd $OUT && kicad-cli sch export pdf -o ${P}_schematic.pdf $P.kicad_sch >/dev/null 2>&1 )
mkdir -p $OUT/ecu_mb.pretty && cp $S/../mb/ecu_mb.pretty/*.kicad_mod $OUT/ecu_mb.pretty/
cat > $OUT/fp-lib-table <<EOF
(fp_lib_table
  (lib (name "ecu_mb")(type "KiCad")(uri "\${KIPRJMOD}/ecu_mb.pretty")(options "")(descr "Miata ECU motherboard footprints"))
)
EOF
echo released $OUT
