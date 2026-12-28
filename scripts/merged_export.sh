#!/bin/bash
# merged_export.sh <year module>: checks a merged board, then writes its fab files, schematic PDF and renders. Changes no board.
# Any check that fails stops it. The board's own checks are those of reexport.sh; in addition:
#   merged netlist (both design sources), core_stamp.py check (the daughterboard's half is today's daughterboard),
#   merged_pours.py (its pours keep their copper), KiCad's schematic parity (parts, pads and nets as drawn).
# Runs the checks at the same time (JOBS is not needed: about eight processes). Needs KiCad 9, as reexport.sh.
set -eo pipefail
MOD=$1; S=$(dirname "$(realpath "$0")"); ROOT=$(realpath $S/..)
export PYTHONPATH=$S/kicad9${PYTHONPATH:+:$PYTHONPATH}
read -r P YEAR REV < <(cd $S && python3 -c "import merged_common as M; p, y = M.PROJECTS['$MOD']; print(p, y, M.REVS['$MOD'])")
D=$ROOT/merged/$YEAR; B=$D/$P.kicad_pcb; TMP=$(mktemp -d); trap 'rm -rf $TMP' EXIT
echo "merged board $YEAR rev $REV"
py() { /usr/bin/python3 "$@"; }
kicad_drc() {
  kicad-cli pcb drc --schematic-parity --format json --severity-error --severity-warning -o $TMP/drc.json $B > /dev/null 2>&1
  py -c "
import json, sys, collections; d = json.load(open('$TMP/drc.json'))
skip = ('courtyards_overlap', 'starved_thermal')
bad = [v for v in d['violations'] if v['severity'] == 'error' and v['type'] not in skip] + d['unconnected_items']
# J1 / J2 are drawn as the daughterboard's castellated edges and are plain holes here (core_stamp.py)
# the rest are KiCad's formalities, the same on the released boards: names for unconnected pins, USB pins the socket has no pad for, BOM flags
par = [v for v in d['schematic_parity'] if not (
    v['description'].startswith(('Pad missing net given by schematic (unconnected-', 'No pad found for pin')) or 'Exclude from bill' in v['description']
    or v['type'] == 'footprint_symbol_mismatch' and any(i['description'] in ('Footprint J1', 'Footprint J2') for i in v['items']))]
for v in bad + par: print(v['type'], v['description'], *(i['description'] for i in v['items']), sep='; ')
n = collections.Counter(v['type'] for v in d['violations'])
print(f'{len(bad)} errors or unconnected, {len(par)} differences from the schematic; not counted: ' + ', '.join(f'{n[k]} {k}' for k in skip))
sys.exit(1 if bad or par else 0)"
}
netlist() {
  kicad-cli sch export netlist --format kicadsexpr -o $TMP/$P.net $D/$P.kicad_sch > /dev/null 2>&1
  python3 $S/check_merged_netlist.py $MOD $TMP/$P.net
}
start() { local n=$1; shift; ( rc=0; "$@" > $TMP/$n.txt 2>&1 || rc=$?; echo $rc > $TMP/$n.rc ) & }
start core            python3 $S/core_stamp.py check $B
start netlist         netlist
start part_numbers    python3 $S/check_lcsc.py
start kicad_drc       kicad_drc
start drc_report      py $S/drc.py $B $TMP/drc_full.txt
start pours           py $S/merged_pours.py $B
start via_hole_gap    py $S/via_hole_gap.py $B --check
start jlc_spacing     py $S/jlc_spacing.py $B
start jlc_fab_check   py $S/jlc_fab_check.py $B
start silkscreen      py $S/silk_clean.py $B --check
start track_current   py $S/track_current.py $B --all
wait
bad=0
for n in core netlist part_numbers kicad_drc drc_report pours via_hole_gap jlc_spacing jlc_fab_check silkscreen track_current; do
  sed -i '/Debug: \|swig\|memory leak/d' $TMP/$n.txt
  if [ "$(cat $TMP/$n.rc)" = 0 ]; then echo "  $n: $(tail -1 $TMP/$n.txt)"; else echo "  $n FAILED"; tail -${LINES_SHOWN:-25} $TMP/$n.txt; bad=1; fi
done
[ $bad = 0 ] || { echo "nothing exported"; exit 1; }
F=$D/fab; rm -rf $F; mkdir -p $F/gerbers $D/renders
PRE=miata-ecu-$YEAR-merged-rev${REV}_
sed -E '1s|for .*/([^/]+\.kicad_pcb) \*\*|for \1 **|' $TMP/drc_full.txt > $F/drc_report.txt
sed "1s|^.*/\($P.kicad_pcb\)|\1|" $TMP/track_current.txt > $F/track_current.txt
kicad-cli pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
  --subtract-soldermask --no-x2 -o $F/gerbers/ $B > /dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th --generate-map --map-format gerberx2 -o $F/gerbers/ $B > /dev/null
( cd $F/gerbers && python3 -m zipfile -c ../${PRE}jlcpcb_gerbers.zip * ); rm -rf $F/gerbers
( cd $S && py merged_export.py $MOD $B $F 2>&1 | grep "BOM lines" )
( cd $D && kicad-cli sch export pdf -o ${P}_schematic.pdf $P.kicad_sch > /dev/null 2>&1 )
bash $S/render.sh $B $D/renders/top_copper_silk.png F.Cu,F.SilkS,Edge.Cuts 2400
bash $S/render.sh $B $D/renders/bottom_copper.png B.Cu,B.SilkS,Edge.Cuts 2400
bash $S/render.sh $B $D/renders/inner_signal.png In2.Cu,In3.Cu,Edge.Cuts 2400
rm -f $D/*.kicad_prl $D/fp-info-cache
echo "exported merged/$YEAR"
