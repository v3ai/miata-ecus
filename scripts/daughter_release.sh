#!/bin/bash
# daughter_release.sh <finished board> <outdir>
# Part number check, wired schematic, schematic <-> design netlist check, board linked to the schematic, silkscreen
# cleared off pads and parts, DRC and the other board checks (any failure stops the release), JLC fab files, track width
# against current (per layer), schematic PDF, parts workbook, renders and a copy of the design scripts. The silkscreen step
# needs pcbnew 9 ($K9, README "Rebuilding").
set -eo pipefail
BRD=$(realpath $1); OUT=$(realpath -m $2)
S=$(dirname $(realpath $0))
P=miata_ecu_daughter
SCH=$(mktemp -d); TMP=$(mktemp -d); trap 'rm -rf $SCH $TMP' EXIT
export PYTHONPATH=$S/kicad9${PYTHONPATH:+:$PYTHONPATH}      # changes nothing under KiCad 7
K9=${K9:-/usr/bin/python3}
check() {   # <name> <command...>: prints the check's last line; if it fails, prints all it said and stops the release
  local name=$1 rc=0; shift
  "$@" > $TMP/$name.txt 2>&1 || rc=$?
  if [ $rc = 0 ]; then echo "  $name: $(grep -v 'Debug: \|swig\|memory leak' $TMP/$name.txt | tail -1)"; return; fi
  cat $TMP/$name.txt; echo "  $name FAILED (exit $rc): not released"; exit 1
}
check part_numbers python3 $S/check_lcsc.py
mkdir -p $OUT/fab $OUT/renders
( cd $S && python3 gen_sch2.py $SCH $P > /dev/null )
cp $SCH/*.kicad_sch $OUT/
cp $S/$P.kicad_pro $OUT/$P.kicad_pro          # project template: net classes, 0.15 mm rules
( cd $OUT && kicad-cli sch export netlist --format kicadsexpr -o $SCH/$P.net $P.kicad_sch >/dev/null 2>&1 )
python3 $S/check_sch_netlist.py $SCH/$P.net
cp $BRD $OUT/${P}_in.kicad_pcb
cp $OUT/$P.kicad_pro $OUT/${P}_in.kicad_pro      # the board's rules (0.15 mm clearance) load with it
/usr/bin/python3 $S/link_board.py $OUT/${P}_in.kicad_pcb $SCH/fp_paths.txt $SCH/$P.net.names.json $OUT/$P.kicad_pcb
rm -f $OUT/${P}_in.kicad_pcb $OUT/${P}_in.kicad_pro $OUT/*.kicad_prl
/usr/bin/python3 $S/silk_jlc.py $OUT/$P.kicad_pcb > /dev/null                 # JLCPCB silkscreen minimums
/usr/bin/python3 $S/via_hole_gap.py $OUT/$P.kicad_pcb $OUT/$P.kicad_pcb | grep -v leak | tail -1   # 0.45 mm via to pad hole
check silk_clean $K9 $S/silk_clean.py $OUT/$P.kicad_pcb $TMP/s.kicad_pcb --fab-refs      # silkscreen off pads and parts
cp $TMP/s.kicad_pcb $OUT/$P.kicad_pcb
check silkscreen $K9 $S/silk_clean.py $OUT/$P.kicad_pcb --check
check drc /usr/bin/python3 $S/drc.py $OUT/$P.kicad_pcb $OUT/fab/drc_report.txt
check jlc_spacing /usr/bin/python3 $S/jlc_spacing.py $OUT/$P.kicad_pcb
check jlc_fab_check /usr/bin/python3 $S/jlc_fab_check.py $OUT/$P.kicad_pcb
check track_current /usr/bin/python3 $S/track_current.py $OUT/$P.kicad_pcb --all   # track width against current, per layer
grep -v 'Debug: \|swig\|memory leak' $TMP/track_current.txt > $OUT/fab/track_current.txt
bash $S/export.sh $OUT/$P.kicad_pcb $OUT/fab > /dev/null
rm -rf $OUT/fab/gerbers
( cd $OUT && kicad-cli sch export pdf -o ${P}_schematic.pdf $P.kicad_sch >/dev/null 2>&1 )
( cd $S && /usr/bin/python3 parts_xlsx.py $OUT/miata_ecu_daughterboard_parts.xlsx > /dev/null )
bash $S/render.sh $OUT/$P.kicad_pcb $OUT/renders/top_copper_silk.png F.Cu,F.SilkS,Edge.Cuts
bash $S/render.sh $OUT/$P.kicad_pcb $OUT/renders/bottom_copper.png B.Cu,B.SilkS,Edge.Cuts
mkdir -p $OUT/scripts
for f in bom.py order_bom.py build_pcb.py check_sch_netlist.py check_lcsc.py mb_common.py mb_later.py mb_na6.py mb_na96.py mb_nb1.py mb_nb2.py silk_clean.py daughter_finish.py daughter_make.sh daughter_release.sh design.py drc.py \
         export.sh flip_headers.py gen_sch.py gen_sch2.py link_board.py mpn.json parts_xlsx.py placement.py render.sh \
         route.py route_eco.py hand_route.py hand_route_all.py clean_dangling.py nudge_part.py jlc_spacing.py jlc_fab_check.py silk_jlc.py via_hole_gap.py daughter_patch.py tab_copper.py clamp_copper.py via_out_of_pad.py track_current.py sympins.py $P.kicad_pro stm32f407v_lqfp100_pins.txt wb_build.py wb_module.py wideband.py wb_clean.py wb_preview.py daughter_readme_v03.py daughter_readme_v04.py daughter_readme_v05.py; do
  cp $S/$f $OUT/scripts/
done
cp -r $S/wideband_ref $S/kicad9 $OUT/scripts/
echo released $OUT
