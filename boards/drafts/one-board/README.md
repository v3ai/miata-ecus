# The combined board (draft): one PCB per year range

**This is the design being worked on.** Each ECU is one PCB with the motherboard's and the daughterboard's circuit on it, one board per year range:
`one8993`, `one9495`, `one9697`, `one9900`, `one0105`. They are the boards in the [3D viewer](https://singularityboards.com/viewer/).
**Not for ordering:** nothing here has been built, and the parts lists and schematics do not describe these boards yet.

The daughterboard part is the same on all five: 60 mm tall, [`h60`](../short-layout/README.md) (similar parts packed together, the space shared
between the groups; 70.5 mm before 2026-12-29). Its wiring is a quick test: the wide power copper is still to come.

## 1989-93 and 1994-95: two boards instead of one
| | `one8993` | `one9495` | shared board |
|---|---|---|---|
| Links between years | none | none | 5 |
| Solder jumpers | 2 (tachometer, airflow meter wire) | 1 (tachometer) | 3 |
| Parts | 298 | 294 | 303 |

**1989-93**
- The main radiator fan's relay wire is 1R (1L is empty in Mazda's 1990 table, page F-129), so the fan output goes to 1R. The shared
  board drove 1R as a second fan. The second fan output is not connected.
- Throttle sensor: 1N carries 5 V through R28, now 270 ohm, and 2L joins 2M as the throttle signal. There is nothing to set: a manual car
  with the kit's sensor uses 1N, 2D and 2L, an automatic its own sensor on 2M. On an automatic 1N is a contact that closes to ground at idle;
  R28 then limits it to 19 mA. With the kit's 2 kohm sensor the signal tops out near 4.2 V, which the throttle calibration takes care of.
- R38 and R39 (injectors 3 and 4 on 2Y and 2Z) stay as empty places, for a car wired with one wire per injector. Never fit R39 on an automatic.

**1994-95**
- Injectors 3 and 4, the condenser fan (2S) and the pressure regulator solenoid (2R) are plain tracks.
- 1N (idle contact), 1R (EGR solenoid) and 2L (rear defroster relay) are not connected. The shared board tied 2L to an analog input.
- From a redrawn 1994 wiring diagram; no Mazda original has been found for 1994-95.

## Changed on 2026-12-29
- No printed outline round the daughterboard part.
- The MAP sensor stands 14.74 mm further left: 4.7 mm from USB-C, the same as USB-C from the add-on plug. CAN and USB pass left of its leads. The hose hole moves
  with it: cases `one-...` in [`case/`](../../../case/README.md).
- BOOT and RESET are XUNPU TS-1088-AR02016 (C720477, a JLCPCB basic part): 3.9 x 3.0 x 2.0 mm with a black 1.8 mm button in a metal frame, instead of 6 x 6 x 5 mm.

- The pin names of J202 (wideband) and J205 (add-on) are printed on the bottom, each beside its pin with its number. Four to six stitching vias on each board moved up to 3 mm for them, one went.
- One board for 1989-95 again, with three solder bridges on the left edge: [plan](combine-1989-95.md).

## Checked
On all five: no open connections, the netlist against the circuit, no spacing errors, no overlapping parts, only 45 and 90 degree tracks. Left: one warning, on C53:
it joins the ground pour through one spoke instead of two, and has its own track to a ground via as well. Currents were calculated for the motherboard halves only
(all under 10 C rise).

Simulation and verification, with the list of what to fix: [verification/](verification/README.md).
