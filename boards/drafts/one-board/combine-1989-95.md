# One board for 1989-93 and 1994-95: plan

**Parts of this plan are wrong** (checked 2026-12-31, not corrected below yet): the voltage on 2L, "no damage expected", dropping JP6, and the detour for a link in 2Z. See [the findings](verification/links-1989-95.md).

Not built. The two drafts have the same outline, header and parts; nine harness wires differ. Six need nothing, three need a bridge.
Wire functions: [review/2026-11/kb/pinouts](../../../review/2026-11/kb/pinouts) (1991 factory sheet, 1994 factory manual, rusEFI's tables).

| Wire | 1989-93 car | 1994-95 car | On one board |
|---|---|---|---|
| 1R | radiator fan relay | EGR vent solenoid | **bridge FAN**: fan output to 1R |
| 1N | contact in the throttle switch; the kit sensor's 5 V | idle contact, transmission computer on automatics | **bridge TPS 5V**, in line with the 270 ohm R228 |
| 2L | throttle switch; the kit sensor's signal | rear defroster, 12 V when on | **bridge TPS**: 2L to the throttle input |
| 1L | no wire | radiator fan relay | plain track, same fan output |
| 2S | no wire | condenser fan relay | plain track |
| 2R | no wire | pressure regulator solenoid | plain track |
| 2Y | no wire; injector 3 on 1993 California cars | injector 3 | plain track |
| 2Z | no wire on manuals, injector 4 on 1993 California cars, transmission unit on other automatics | injector 4 | plain track; **to solve:** output 4 must stay off on the automatics but work on 1993 California cars |
| 2O | airflow meter | airflow meter | plain track to the spare input |

## Setting

| Car | FAN | TPS 5V | TPS |
|---|---|---|---|
| 1989-93 manual with the kit's throttle sensor | closed | closed | closed |
| 1989-93 automatic (has its own sensor on 2M) | closed | open | open |
| 1994-95 | open | open | open |

- All three stand in one column on the left edge, at x 6.5 mm like R40 to R42 on the released board. The same pads: 0805, for a solder blob with a bit of wire
  or a 0 ohm resistor, so JLCPCB can fit them for a 1989-93 order.
- A fourth pair there, **TACH** (2I), stays open on every stock car; it replaces the header JP5.
- The header JP6 goes. It only ran the fuel pump on 2O once the airflow meter was taken out; the other way in INSTALL.md, a wire from the
  F/P terminal of the diagnosis box to 2T, needs no jumper.
- R238 and R239 go.

## To change and check
- **Firmware:** the 1989-93 preset sets injector output 4 to "unassigned" (not possible for a 1993 California car, which needs it: a separate setting, or a fourth bridge in 2Z for automatics). In rusEFI's current source batch mode then still opens output 1 through its
  pair and only logs a warning (`fuel_schedule.cpp`). To be tried in our build and its simulator first.
- **Risk that stays:** the 1994-95 settings loaded on a 1989-93 automatic would pulse the transmission unit's wire 2Z. A fourth year bridge would stop that, but on the left
  edge it would send injector 4's current about 20 cm out of its way, past the sensor wires.
- **Wrong setting, no damage expected:** closed on 1994-95, the fan output works the EGR valve and the defroster lifts the throttle signal; open on 1989-93, the
  throttle reads 0 and only the car's own thermoswitch runs the fan.
- **Routing:** 1N, 1R, 2L and 2I have to cross the battery wire at the top left on the bottom layer. 5 V and the throttle signal already run down the left side. Not routed yet.
