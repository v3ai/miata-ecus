# Merged boards

One year's motherboard and the daughterboard on a single 4-layer PCB: no module to solder on, no castellated edges.
**Pilot: 1996-97 only, rev 0.2. Never built or tested.** The two-board ECUs in `daughterboard/` and `motherboards/` are
still the ones to order.

## One daughterboard, one source

The daughterboard is designed in `daughterboard/`, nowhere else.

- **Schematic:** the merged project's root sheet shows it as a box with a pin for every signal of J1 / J2. The box opens
  `daughterboard/miata_ecu_daughter.kicad_sch` itself, not a copy.
- **PCB:** `scripts/core_stamp.py` puts the daughterboard's parts, tracks, vias, pours and printing into the merged board,
  locked and in a group named CORE. Do not edit them there: the next stamp overwrites it, and the check fails until then.

After a change to the daughterboard:

```sh
scripts/merged_update.sh mb_na96      # puts today's daughterboard in, about half a minute, no routing
scripts/merged_export.sh mb_na96      # every check, then the fab files; stops if the core is not today's daughterboard
```

If a connection point (J1 / J2) moved or changed, or the motherboard changed, build it afresh; this routes the motherboard's
tracks again (about 3 minutes) and needs [v3ai/router](https://github.com/v3ai/router):

```sh
ROUTER=path/to/router/bin/router scripts/merged_build.sh mb_na96 && scripts/merged_export.sh mb_na96
```

Both need KiCad 9, and `merged_build.sh` needs KiCad 7's symbols (`KICAD_SYMBOLS`, see `scripts/reexport.sh`).
KiCad may add its own notes about the merged project to the daughterboard's sheets if you save them from there; open the
daughterboard's own project to edit them.

## 3D view

Every part shows in KiCad 9's 3D viewer. KiCad's library has no model for the harness header, the JST plugs, the MAP sensor,
the microSD socket, the buttons and the fuses; those are drawn for this project in `3dmodels/`
(`scripts/models3d_make.py`, needs CadQuery). They are for looking at: sizes come from makers' drawings, listings and
photographs, small details are by eye. Do not cut a case to them without checking a real part. `scripts/models3d.py <board>`
points a board's parts at the models; `merged_build.sh` does it by itself.

## What differs from the two boards

| | Two boards | Merged |
|---|---|---|
| Part numbers | both start at 1 | daughterboard's unchanged; the motherboard's + 200 (J1 is J201, F1 is F201) |
| J1 / J2 of the daughterboard | castellated edges, soldered to JD1 / JD2 | 80 connection points, closed: a 1.6 mm disc on top and bottom under solder mask, joined through all layers by 0.3 mm vias (four for power and ground, one for a signal). Not usable as test points |
| Layers | 4 and 2 | 4 |
| Wideband heater's return | meets ground at JD2-39/40 | meets ground at the net tie NT201, same place |
| Boost diode | D5, in the module's notch | D205, in the right margin |
| Motherboard tracks | under the module | round the daughterboard's area, on the outer layers |

## Ordering notes

Nothing is to be ordered yet. When it is, at JLCPCB:

- **4 layers, 1.6 mm, 1 oz outside, 0.5 oz inside. Surface finish: LeadFree HASL.**
- **Via covering: Plugged.** The holes are closed with solder-mask ink, not metal; the connection points are covered by the mask on both sides. No
  via sits in or against a solder pad, so nothing needs filling with epoxy or capping (JLCPCB does not offer that on 4 layers at present, read
  2026-12-28). Do not choose Untented: it would bare the vias.
- **PCB colour: Black.** The colour is not in the Gerbers. KiCad shows what `scripts/board_color.py` wrote into the boards.
- KiCad's 3D viewer draws every via as a tiny open hole, filled or not.

## Checked, and not

`merged_export.sh` passes: the netlist against both design sources pad by pad, the core against `daughterboard/`, KiCad's
DRC and schematic parity, JLCPCB's limits and spacing, silkscreen, the core's pours and its track currents (`fab/`).

Not done:

- Nothing has been built, and the outline has not been tried in a case.
- The sensor inputs' tracks run round the core and are longer than on the two-board version, up to about twice (IN_AUX3
  105 -> 213 mm). They lie over ground, but noise on them has not been measured or simulated.
- Heat is a model's answer (`board_thermal.py`, the bare merged board in free air, sustained 7200 rpm, 20 mH): injector clamps 43 °C, drivers 27 °C
  and the processor 29 °C above the air. Nothing has been measured.
- `track_current.py` rates the daughterboard's half only; the motherboard's tracks have the widths of the two-board version.
- The fault simulator, viewer, case, shop, order lists and website still describe two boards.
- CI does not run the merged board's checks yet.
