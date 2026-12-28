#!/bin/bash
# reexport.sh daughter | <year module> <short> <rev> <board folder>
#   e.g. reexport.sh daughter        reexport.sh mb_na6 8995 0.14 boards/mother/1989-95
#
# Regenerates, in place, everything in a released board folder that is derived from the finished board and the
# design scripts, WITHOUT changing the board itself: the schematic sheets (and their netlist check against the
# design; a sheet is only rewritten when it differs other than in its ids), the schematic PDF (when a sheet changed), the DRC report, the JLC fab files and BOMs, the parts workbook / list, the track
# current report (daughterboard) and the 2D renders. Use it after a change order on a finished board (for example
# via_out_of_pad.py + backport_copper.py) instead of the full make / release scripts, which also place and route.
#
# The board's own checks run first, and any one that fails stops the export with what it said: schematic against design,
# every LCSC number against its real part and value (check_lcsc.py), no via too near a pad's hole (via_hole_gap.py),
# KiCad DRC through both its Python module (drc.py, the report) and kicad-cli (no errors, nothing unconnected; courtyard
# overlaps and starved thermals are counted out loud but allowed), JLCPCB's part spacing and board limits
# (jlc_spacing.py, jlc_fab_check.py), the silkscreen rule (silk_clean.py), the track currents (daughterboard) or the
# ground islands (motherboards). They change nothing on the board. The checks of all the boards together
# (firmware/tools/board_checks.py and the pin checks) are not run here: README, "Making a release". Needs KiCad 9, both kicad-cli (KiCad 7's has no "pcb drc") and pcbnew for /usr/bin/python3
# (if it is not the system's own, put its folder on PYTHONPATH); the scripts' two KiCad 7 call forms come from scripts/kicad9. The schematic sheets
# are drawn from KiCad 7's symbol library: KiCad 9's has renamed parts, so without a KiCad 7 beside it set KICAD_SYMBOLS to
# a copy of kicad-symbols 7.0 (https://gitlab.com/kicad/libraries/kicad-symbols, tag 7.0.11).
set -eo pipefail
S=$(dirname $(realpath $0)); ROOT=$S/..
export PYTHONPATH=$S/kicad9${PYTHONPATH:+:$PYTHONPATH}
TMP=$(mktemp -d); trap 'rm -rf $TMP' EXIT
py() { /usr/bin/python3 "$@"; }
U='s/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}//g'
SCH_CHANGED=0
put_sheets() {   # <dir>: copy the generated sheets in only where they differ from the board's other than in their ids
  for f in $TMP/*.kicad_sch; do
    local b=$(basename $f)
    if [ -f $1/$b ] && cmp -s <(sed -E "$U" $f) <(sed -E "$U" $1/$b); then continue; fi
    cp $f $1/$b; SCH_CHANGED=1; echo "  schematic sheet changed: $b"
  done
}
check() {   # <name> <command...>: one check. Prints its last line; if it fails, prints all it said and stops the export
  local name=$1 rc=0; shift
  "$@" > $TMP/$name.txt 2>&1 || rc=$?
  sed -i '/Debug: \|swig\|memory leak/d' $TMP/$name.txt
  if [ $rc = 0 ]; then echo "  $name: $(tail -1 $TMP/$name.txt)"; return; fi
  cat $TMP/$name.txt; echo "  $name FAILED (exit $rc): nothing more is exported"; exit 1
}
kicad_drc() {   # <board>: the gate: KiCad's own DRC, errors only, with the board's rules
  kicad-cli pcb drc --format json --severity-error -o $TMP/drc.json $(realpath $1)
  py -c "
import json, sys; d = json.load(open('$TMP/drc.json'))
# not counted: courtyard overlaps (reviewed: the bodies clear and the pads meet JLC's spacing table) and, on the
# motherboards, starved thermals (pad spokes the pour cannot complete, listed in the DRC report; KiCad 9 refills
# report a few more than KiCad 7's saved fill)
SKIP = ('courtyards_overlap', 'starved_thermal')
bad = [v for v in d['violations'] if v['type'] not in SKIP] + d['unconnected_items']
for v in bad: print(v['type'], v['description'], *(i['description'] for i in v['items']), sep='; ')
n = {t: sum(v['type'] == t for v in d['violations']) for t in SKIP}
u = len(d['unconnected_items'])
print(f'{len(bad) - u} errors, {u} unconnected; not counted: ' + ', '.join(f'{k} {t}' for t, k in n.items()))
sys.exit(1 if bad else 0)"
}
board_checks() {   # <board> <report> [silk_clean.py options]: the report is replaced once every check here has passed
  local B=$1
  check part_numbers python3 $S/check_lcsc.py
  check via_hole_gap py $S/via_hole_gap.py $B --check
  check drc_report py $S/drc.py $B $TMP/drc_full.txt
  check kicad_drc kicad_drc $B
  check jlc_spacing py $S/jlc_spacing.py $B
  check jlc_fab_check py $S/jlc_fab_check.py $B
  # the silkscreen rule: nothing printed on a pad, a part, other silkscreen or the edge (if it fails: silk_clean.py)
  check silkscreen py $S/silk_clean.py $B --check "${@:3}"
  if [ "$P" = miata_ecu_daughter ]; then check track_current py $S/track_current.py $B --all
  else check gnd_islands py $S/mb_gnd_islands.py $B --check; fi
  sed -E '1s|for .*/([^/]+\.kicad_pcb) \*\*|for \1 **|' $TMP/drc_full.txt > $2     # the file name, not this machine's path
}
if [ "$1" = daughter ]; then
  D=$ROOT/boards/daughter; P=miata_ecu_daughter; B=$D/$P.kicad_pcb
  REV=$(cd $S && py -c 'import design; print(design.REV)' 2>/dev/null | tail -1)
  echo "daughterboard rev $REV"
  ( cd $S && python3 gen_sch2.py $TMP $P > /dev/null )
  put_sheets $D
  ( cd $D && kicad-cli sch export netlist --format kicadsexpr -o $TMP/$P.net $P.kicad_sch >/dev/null 2>&1 )
  check schematic_vs_design python3 $S/check_sch_netlist.py $TMP/$P.net
  board_checks $B $D/fab/drc_report.txt
  sed "1s|^.*/\($P.kicad_pcb\)|boards/daughter/\1|" $TMP/track_current.txt > $D/fab/track_current.txt
  rm -f $D/fab/*_jlcpcb_gerbers.zip $D/fab/*_jlcpcb_bom.csv $D/fab/*_jlcpcb_cpl.csv $D/fab/*_self_order_bom.csv
  FABPREFIX=miata-ecu-daughterboard-rev${REV}_ bash $S/export.sh $B $D/fab > /dev/null
  rm -rf $D/fab/gerbers
  [ $SCH_CHANGED = 1 ] || [ ! -f $D/${P}_schematic.pdf ] && ( cd $D && kicad-cli sch export pdf -o ${P}_schematic.pdf $P.kicad_sch >/dev/null 2>&1 )
  ( cd $S && py parts_xlsx.py $D/miata_ecu_daughterboard_parts.xlsx > /dev/null )
  bash $S/render.sh $B $D/renders/top_copper_silk.png F.Cu,F.SilkS,Edge.Cuts
  bash $S/render.sh $B $D/renders/bottom_copper.png B.Cu,B.SilkS,Edge.Cuts
else
  MOD=$1; SHORT=$2; REV=$3; D=$(realpath $4); P=miata_mb_$SHORT; B=$D/$P.kicad_pcb
  export MBREV=$REV
  echo "motherboard $SHORT rev $REV"
  ( cd $S && python3 gen_sch_mb.py $MOD $TMP $P > $TMP/gen_sch.txt ) || { cat $TMP/gen_sch.txt; exit 1; }; tail -1 $TMP/gen_sch.txt
  put_sheets $D
  ( cd $D && kicad-cli sch export netlist --format kicadsexpr -o $TMP/$P.net $P.kicad_sch >/dev/null 2>&1 )
  check schematic_vs_design python3 $S/check_mb_netlist.py $MOD $TMP/$P.net
  # the soldered-down daughterboard, less the notch that D5 stands in (daughterboard rev 0.15 on)
  board_checks $B $D/fab/drc_report.txt --keepout 114.5,94.75,236.2,165.25 --keepout 236.2,94.75,239.5,126.7 \
    --keepout 236.2,133.3,239.5,165.25
  py $S/mb_export.py $MOD $B $D/fab
  rm -rf $D/fab/gerbers
  [ $SCH_CHANGED = 1 ] || [ ! -f $D/${P}_schematic.pdf ] && ( cd $D && kicad-cli sch export pdf -o ${P}_schematic.pdf $P.kicad_sch >/dev/null 2>&1 )
  bash $S/render.sh $B $D/renders/top_copper_silk.png F.Cu,F.SilkS,Edge.Cuts 2400
  bash $S/render.sh $B $D/renders/bottom_copper.png B.Cu,B.SilkS,Edge.Cuts 2400
  ( cd $S && python3 mb_readme.py $MOD $D/README.md | tail -1 )
fi
rm -f $D/*.kicad_prl $D/fp-info-cache
echo "re-exported $D"
