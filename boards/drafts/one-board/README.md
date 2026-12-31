# The combined board (draft): one PCB per year range

**This is the design being worked on.** Each ECU is one PCB with the motherboard's and the daughterboard's circuit on it, one board per year range:
`one8993`, `one9495`, `one9697`, `one9900`, `one0105`. They are the boards in the [3D viewer](https://singularityboards.com/viewer/).
**Not for ordering:** nothing here has been built, and the parts lists and schematics do not describe these boards yet.

The daughterboard part is the same on all five: 60 mm tall, [`h60`](../short-layout/README.md) (similar parts packed together, the space shared
between the groups; 70.5 mm before 2026-12-29). It stands in the middle of the board, left to right and top to bottom.

## 1989-93 and 1994-95: two boards instead of one
| | `one8993` | `one9495` | shared board |
|---|---|---|---|
| Links between years | none | none | 5 |
| Solder jumpers | 2 (tachometer, airflow meter wire) | 1 (tachometer) | 3 |
| Parts | 298 | 294 | 303 |

**1989-93**
- The main radiator fan's relay wire is 1R (1L is empty in Mazda's 1990 table, page F-129), so the fan output goes to 1R. The shared
  board drove 1R as a second fan. The second fan output is not connected.
- Throttle sensor: 1N carries 5 V through R228 (R28 on the released boards), now 270 ohm, and 2L joins 2M as the throttle signal. There is nothing to set: a manual car
  with the kit's sensor uses 1N, 2D and 2L, an automatic its own sensor on 2M. On an automatic 1N is a contact that closes to ground at idle;
  R228 then limits it to 19 mA. With the kit's 2 kohm sensor the signal tops out near 4.2 V, which the throttle calibration takes care of.
- R238 and R239 (injectors 3 and 4 on 2Y and 2Z) are fitted: the 1993 California cars have one wire per injector (Mazda's 1993 wiring diagram and terminal table), and on
  the other manual cars both wires are empty. **Take R239 off for an automatic that is not a 1993 California car:** 2Z is its gearbox computer's wire (California automatics have it on 1I).

**1994-95**
- Injectors 3 and 4, the condenser fan (2S) and the pressure regulator solenoid (2R) are plain tracks.
- 1N (idle contact), 1R (EGR solenoid) and 2L (rear defroster relay) are not connected. The shared board tied 2L to an analog input.
- From a redrawn 1994 wiring diagram, checked against Mazda's own 1994 and 1995 terminal tables on 2026-12-30.

## Changed on 2026-12-29
- No printed outline round the daughterboard part.
- The MAP sensor stands 12.2 mm further left than on the released motherboards, 7.3 mm from USB-C. CAN and USB pass left of its leads. The hose hole moves
  with it: cases `one-...` in [`case/`](../../../case/README.md).
- **The add-on plug J205 has 16 pins:** JST S16B-PUDSS-1 (C545744; its plug is the PUDP-16V-S) instead of S20B-PUDSS-1. The old pins 7 to 10 were the magnetic-sensor inputs, which were already
  gone. Pins 1 to 6 stand 4 mm further right, everything else keeps its place. **The numbers change:** 1 IGN3, 2 IGN4, 3 BOOST, 4 ALT, 5 RELAY, 6 KNOCK, 7 AFR, 8 FLEX, 9 N2O, 10 +5 V, 11 +12 V,
  12 to 14 GND, 15 CAN H, 16 CAN L. A cable made for a released board's 20-pin plug does not fit. `INSTALL.md` still describes the 20-pin plug of the released boards.
- BOOT and RESET are XUNPU TS-1088-AR02016 (C720477, a JLCPCB basic part): 3.9 x 3.0 x 2.0 mm with a black 1.8 mm button in a metal frame, instead of 6 x 6 x 5 mm.

- **The daughterboard part moved down to the middle of the board:** 4.75 mm on 1996-2005, 6 mm on 1989-95. Everything between it and the plugs was routed again.
- **Pin names on the bottom, by function, without pin numbers:** J201 (harness; its cavity names on the top are gone), J202 (wideband, Bosch's names for the LSU 4.9: RT, H-, VM, IP, UN, H+), J205 (add-on). Pins that are not
  connected have no name. 1989-93: 2Y and 2Z have none either, although their links are fitted (1993 California cars).
- **Spreading copper round the injector clamps D46-D49,** on both outer layers, joined by vias. The first combined boards had lost it.
- **Wideband heater: wide copper** from Q101 to J2 instead of 0.15 mm tracks, five vias instead of one. **D6:** six more ground vias and wide battery copper.
- **J102 (SWD of the wideband processor) can be used:** its pads, on the bottom, were under solder mask, because on the soldered module they lay 0.1 mm over the motherboard's copper.
- One board for 1989-95 again, with three solder bridges on the left edge: planned, on hold ([plan](combine-1989-95.md)). The two boards above are the current design.

## Changed on 2026-12-30
From a check of the whole project:
- **Copper kept clear of the case screws:** tracks passed under or beside the screw heads at H203 (1989-95) and H201 (1989-95 and 2001-05). They moved 0.8 to 1.7 mm; on 1989-95 the 12 V copper at H201 is 2.4 mm wide.
  Now at least 5.4 mm from the screw's middle on the front and 5.0 mm on the back; the M4 pan head reaches 4.
- **1999-2000:** the fuse F202 touched the case wall; it stands 1.5 mm lower.
- **MAP sensor:** its holes are 1.0 mm with 1.65 mm pads, so that its leads go in with room to spare.
- Two vias at the heater transistor Q101 moved off its pad; two leftover track ends on 1989-95 are gone.

## Checked
On all five: no open connections, the netlist against the circuit, no spacing errors, no overlapping parts, only 45 and 90 degree tracks. Left: one remark that KiCad counts as an error, on C53:
it joins the ground pour through one spoke instead of two, and has its own track to a ground via as well. Also 160 to 166 warnings per board, almost all about the print, and two chips (U11, U106) stand 1.05 and 1.09 mm from the processor
where JLCPCB advises 1.25 mm. `scripts/verify_tools.sh` runs the copper and hole checks on these boards too. Currents were calculated for the motherboard halves only
(all under 10 C rise).

Simulation and verification, with the list of what to fix: [verification/](verification/README.md).
