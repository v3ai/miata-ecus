# Merged boards

One year's motherboard and the daughterboard on a single 4-layer PCB: no module to solder on, no castellated edges.
**Never built or tested.** The two-board ECUs in `boards/daughter/` and `boards/mother/` are still the ones to order.

| Years | Folder | Rev | Year module | Harness header |
|---|---|---|---|---|
| 1989-95 | [`1989-95/`](1989-95/) | 0.1 | `mb_na6` | TE 174917-6, 48 pins |
| 1996-97 | [`1996-97/`](1996-97/) | 0.4 | `mb_na96` | TE 178780-1, 76 pins |
| 1999-2000 | [`1999-2000/`](1999-2000/) | 0.1 | `mb_nb1` | TE 178780-1, 76 pins; the stock case must be cut for it |
| 2001-05 | [`2001-05/`](2001-05/) | 0.1 | `mb_nb2` | TE 353830-5, 72 pins |

The 1989-95 board is one PCB with two assembly versions, as before: use the BOM and placement files `..._for-1989-93_...` or
`..._for-1994-95_...`. Its jumpers are JP205 (tach) and JP206 (airflow meter / boost), its year links R238 to R242.

## One daughterboard, one source

The daughterboard is designed in `boards/daughter/`, nowhere else.

- **Schematic:** the merged project's root sheet shows it as a box with a pin for every signal of J1 / J2. The box opens
  `boards/daughter/miata_ecu_daughter.kicad_sch` itself, not a copy.
- **PCB:** `scripts/core_stamp.py` puts the daughterboard's parts, tracks, vias, pours and printing into the merged board,
  locked and in a group named CORE. Do not edit them there: the next stamp overwrites it, and the check fails until then.

After a change to the daughterboard:

```sh
# for each year module: mb_na6 mb_na96 mb_nb1 mb_nb2
scripts/merged_update.sh mb_na96      # puts today's daughterboard in, about half a minute, no routing
scripts/merged_export.sh mb_na96      # every check, then the fab files; stops if the core is not today's daughterboard
```

If a connection point (J1 / J2) moved or changed, or the motherboard changed, build it afresh; this routes the motherboard's
tracks again (3 to 10 minutes) and needs [v3ai/router](https://github.com/v3ai/router):

```sh
ROUTER=path/to/router/bin/router scripts/merged_build.sh mb_na96 && scripts/merged_export.sh mb_na96
```

Both need KiCad 9, and `merged_build.sh` needs KiCad 7's symbols (`KICAD_SYMBOLS`, see `scripts/reexport.sh`).
KiCad may add its own notes about the merged project to the daughterboard's sheets if you save them from there; open the
daughterboard's own project to edit them.

## 3D view

Every part shows in KiCad 9's 3D viewer. KiCad's library has no model for the harness header, the JST plugs, the MAP sensor,
the microSD socket, the buttons and the fuses; those are drawn for this project in `boards/3dmodels/`
(`scripts/models3d_make.py`, needs CadQuery). They are for looking at: sizes come from makers' drawings, listings and
photographs, small details are by eye. Do not cut a case to them without checking a real part. `scripts/models3d.py <board>`
points a board's parts at the models; `merged_build.sh` does it by itself.

## What differs from the two boards

| | Two boards | Merged |
|---|---|---|
| Part numbers | both start at 1 | daughterboard's unchanged; the motherboard's + 200 (J1 is J201, F1 is F201) |
| J1 / J2 of the daughterboard | castellated edges, soldered to JD1 / JD2 | two rows of 40 plated holes (0.9 mm hole, 1.6 mm pad), open on both sides, usable as test points. A silkscreen line goes round them and the daughterboard's area |
| Layers | 4 and 2 | 4 |
| Wideband heater's return | meets ground at JD2-39/40 | meets ground at the net tie NT201, same place |
| Boost diode | D5, in the module's notch | D205, above the AUX connector J205 whose pins 3 and 15 it joins |
| Motherboard tracks | under the module | round the daughterboard's area, on the outer layers |

## Ordering notes

Nothing is to be ordered yet. When it is, at JLCPCB:

- **4 layers, 1.6 mm, 1 oz outside, 0.5 oz inside. Surface finish: LeadFree HASL.**
- **Via covering: Plugged.** The vias are closed with solder-mask ink. No via sits in or against a solder pad, so nothing needs filling with epoxy
  or capping (JLCPCB does not offer that on 4 layers at present, read 2026-12-28). The J1 / J2 holes are pads, not vias: they stay open and get the
  HASL finish.
- **PCB colour: Black.** The colour is not in the Gerbers. KiCad shows what `scripts/board_color.py` wrote into the boards.
- KiCad's 3D viewer draws every via as a tiny open hole, filled or not.

## Checked, and not

`merged_export.sh` passes: the netlist against both design sources pad by pad, the core against `boards/daughter/`, KiCad's
DRC and schematic parity, JLCPCB's limits and spacing, silkscreen, the core's pours and its track currents (`fab/`).

Not done:

- Nothing has been built, and the outline has not been tried in a case.
- 1989-95: two layer changes of injector 4's track (OUT_INJ4, used on 1994-95 cars only) have a single 0.35 mm via, there is no room for a
  second one. It carries one injector, about 1.2 A at most.
- The sensor inputs' tracks run round the core and are longer than on the two-board versions, up to 267 mm (IN_AUX1, 1989-95), and run beside
  switching outputs for longer: at most about 100 mm at one stretch or several together (IN_TPS beside OUT_IGN4 on 2001-05, IN_AUX1 beside OUT_IGN4 on
  1996-97, the crank and cam inputs beside OUT_BOOST for 74 mm on 1996-97). They lie 0.2 mm above a ground plane; by a hand estimate the coupling is about
  2 pF a pair, which the input filters take out. It has not been simulated or measured.
- Heat is a model's answer (`board_thermal.py`, the bare merged board in free air, sustained 7200 rpm, 20 mH). Air around the board at which a part reaches
  its rating, on the 1989-95 board: sequential, clamps 107 °C and processor 76 °C; a stock-wired 1989-93 car in batch mode, clamps **43 °C** (25 °C with two
  boards) and processor 64 °C. Run those cars sequentially all the same. The other three years have the same daughterboard area. Nothing has been measured.
- `track_current.py` rates the daughterboard's half only; the motherboard's tracks have the widths of the two-board version.
- The fault simulator, order lists and shop still describe two boards. The shop has to: it sells the boards ordered in November 2026. The 3D viewer shows
  the merged boards too, as a design that is not for sale.
- CI does not run the merged board's checks yet.
