# Miata ECU motherboard 1999-2000 (NB1), rev 0.24

The motherboard replaces the stock Mazda ECU board inside the **stock ECU case**. It carries:

- the stock harness header;
- the year-independent I/O: the wideband sensor connector (AEM X-Series sensor harness), USB-C, the MAP sensor and the add-on header (flex fuel, nitrous, CAN, boost);
- the lands for the universal daughterboard, which does all the engine control (including the wideband controller): a castellated module soldered flat onto JD1 / JD2.

![This motherboard with the daughterboard soldered on](renders/assembly.jpg)

![The same, the daughterboard lifted off its lands](renders/assembly_lifted.jpg)

## Changes in this revision
- Rev 0.24: **the add-on header J5 is on the bottom edge, between the wideband plug and USB-C,** so its plug goes in from outside the case. It is a JST PUD side-entry header (S20B-PUDSS-1, two rows of ten at 2.0 mm), the same family as the wideband plug, where it was an upright Molex Micro-Fit 3.0 inside the case. **The plug and the pin numbers changed:** housing PUDP-20V-S with SPUD-001T-P0.5 contacts for 22 to 26 AWG wire, and odd / even numbers, those of the ribbon-cable header of earlier revisions; the names are printed above the header. The wideband plug J2 and the fuses F1 and F4 stand 6 mm further left. Same circuit; it goes with daughterboard rev 0.15 or 0.16. Every track is new (scripts/mb_rev27.sh, with v3ai/router). **Not checked on hardware:** no plug has been tried in a case.
- Rev 0.23: **the harness header is the 76-position TE 178780-1 again, and the stock case is cut for it.** Rev 0.22 had the car's own 64-position 176122-6, an old part that is hard to buy. The header stands where it does on the 1996-97 board, clear of both corner screws, and the case's opening has to be widened by about 17 mm at the plug 1 end and 3 mm at the plug 3 end (INSTALL.md, section 3). Outline, screw holes, circuit and all other parts as rev 0.22; same daughterboard (rev 0.15); every track is new (scripts/mb_rev25.sh).
- Rev 0.22: **the board has the stock case's own outline and screw holes.** 154 x 159 mm with a hole in each corner (5.1 mm) and one on the right edge (4.6 mm), worked out from photographs of opened stock ECUs, where earlier revisions had the 1989-95 outline and holes as a stand-in: on those, all four stock corner screws fall where there is no board. **Not yet checked on a case.** **The harness header is the car's own 64-position TE 176122-6 again,** in the stock place, where rev 0.8 to 0.21 had the 76-position 178780-1: that one takes the same plugs but is 130 mm wide, too wide for the opening in the 1999-2000 case. The wideband plug, USB-C and the MAP sensor stand 2.5 mm higher, with the bottom edge. Same circuit and parts otherwise, same daughterboard (rev 0.15); every track is new (scripts/mb_rev25.sh).
- Rev 0.21: **the wideband plug J2 takes AEM's X-Series sensor harness (30-3427) again:** a JST PUD side-entry header (S08B-PUDSS-1, two rows of four at 2.0 mm) in AEM's pin order, where rev 0.18 to 0.20 had a Micro-Fit 2x4 for Innovate's LSU 4.9 cable. Innovate's cable has no wire for the sensor's trim resistor, which this wideband controller reads, and its pins 5 to 8 were not as guessed; AEM's harness is sold ready-made with all six wires, and AEM publishes its pins and wire colours. They are printed beside the header: 1 green (trim resistor), 2 white (heater -), 3 orange (common), 5 red (pump), 6 black (sense), 8 brown (heater +); 4 and 7 are empty. The header stands where the Micro-Fit stood, its middle 45 mm from the board's left edge; its body is 10 mm wide. **Not checked on hardware:** AEM does not say that its pin numbers are JST's, and no harness has been plugged in, so compare the wire colours with the print before the first use. JST rates the contacts at 3 A; the heater fuse F1 is unchanged (5 A hold). **Every track is new again:** all tracks and vias were taken off and the board was routed from nothing (scripts/mb_rev24.sh), nothing placed by hand, with the injector outputs routed first after the supply and the heater; every via in an injector's path has a second one beside it (two had none before). Same circuit and parts otherwise, same daughterboard (rev 0.15).
- Rev 0.20: **the wideband heater fuse F1 holds 5 A** (LUTE 2920L500/30GR: 5 A hold, 10 A trip, 30 V), where it held 3 A (2920L300/30GR). The 3 A part holds only about 2 A at 60 °C, less than a cold heater draws early in its warm-up, and other LSU controllers fuse the heater at 5 to 10 A. Same 2920 size and place, same tracks and circuit, same daughterboard (rev 0.15).
- Rev 0.19: **the resistors and diodes beside the daughterboard's solder lands moved at least 9 mm away from them** (D1, R37, R20-R22, R1 and R6; they were 0.6 to 3.1 mm away), so a soldering iron reaches every castellation. Those at the top are in a row centred on the board under the harness connector; the pull-ups are a block left of J5, level with its middle, and R1 / R6 stand right of it. **J5 is turned 180 degrees and its pin numbers changed:** the latch faces the daughterboard, every signal stays at the same place on the board, and the signal of pin n is now on pin 21 - n. Every track is new again (scripts/mb_rev22.sh). Same parts, same nets, same daughterboard (rev 0.15).
- Rev 0.18, for daughterboard rev 0.15 (a rev 0.14 module does not fit: D5 is in its way). **Every track is new:** the board was routed from nothing (scripts/mb_rev21.sh, with v3ai/router), where earlier revisions patched older routing; less signal track, fewer signal vias, and the battery feed 1.2 mm wide with two or three vias at every layer change. **J5's connector and pin numbers changed:** it is a vertical Molex Micro-Fit 3.0 2x10 (43045-2012) above the USB-C, for 20-24 AWG wire, where it was a 2.54 mm ribbon-cable header; its names are printed above and below it. **J2's connector and pins changed:** it is a right-angle Micro-Fit 3.0 2x4 (43045-0802) meant for Innovate's LSU 4.9 cable instead of AEM's harness. Innovate publishes no pinout, so the pin order is a guess (the Bosch plug's own), printed on the board as one: meter the cable first. The MAP sensor is back on the right with its barb at the bottom edge and C1-C3 above its leads. D5, the boost valve's diode, stands in a notch in the daughterboard's right edge, so a module turned round cannot lie on its lands. F1, F4, R35 and R36 moved to make room. Same circuit and parts otherwise. D6 / R43 (not fitted) are now to the right of J5 and work as before.
- Rev 0.17: footprints for a pull-up on the alternator control wire (1O), NOT FITTED: D6 (1N4148W, SOD-123) and R43 (1k 1206) in series from 5 V to the alternator output, right of J5. The alternator's regulator takes a logic-level PWM signal on 1O; if, key on with the stock ECU unplugged, that wire reads near 0 V (the regulator does not pull it up itself), fit both before turning on alternator control (firmware/README.md, First start, step 7). The tracks to them were joined (scripts/mb_altpu.sh). Same pinout; nothing else moved.
- Rev 0.16: the bottom edge carries, left to right, the wideband plug J2, the MAP sensor U2, USB-C J4 and the add-on header J5. U2 is turned so its barb points straight at the edge (47.4 mm from the board's left edge, its tip at the edge), with C1-C3 beside its leads. J5 is a right-angle 2x10 box header (On Shore 302-R201 type) whose shroud face is on the board edge, centred 112.6 mm from the left edge, so the ribbon plug goes in from outside the case; same pads and pin order (pin 1 at the right, odd pins the row nearer the daughterboard), and its pin names stand above it in two bands (the even pins' names next to it, the odd pins' above those). The heater fuse F1 moved right of J2, J2's wire-colour legend above J2, and R35 / R36 to the right of J5. Because nearly everything along the bottom edge moved, the copper below the daughterboard was cleared and routed afresh (scripts/mb_rev20.sh), with the ground stitching vias put back where they fit; the supply tracks keep their widths.
- Rev 0.15: R37, a not-fitted 2.2 kOhm 1206 tachometer pull-up from 12 V to the tach output (the output is an open-drain driver; fit it only if the car's wiring does not pull the tach wire up, quickstart); the tracks at its pads were joined again (scripts/mb_rev19.sh). Also: no silkscreen lies on a pad, on a part or on other silkscreen any more (scripts/silk_clean.py, which now runs at every change and fails the build on any overlap): references that sat under their part or on a pad moved beside it; the daughterboard's land rows are labelled JD1 / JD2 (they read J1 / J2, the names of the harness header and the wideband plug), and the DAUGHTERBOARD text the module covers is gone; the MAP sensor's hint is one line, "MPX5700AP marking up", beside the sensor instead of under its body. Same pinout.
- Rev 0.14: J5's pin names are on both sides of the header, each next to its own row: the odd pins' names above it (the row nearer the daughterboard), the even pins' below it, all outside the shroud, so they stay readable with the ribbon cable's plug fitted. Pin numbers 1 / 2 and 19 / 20 at the shroud's ends replace the pin-1 triangle. To make room, the flex-fuel input's pull-up R35 and the nitrous input's pull-down R36 moved to the free board left of J5, and the tracks round them and under the names were joined again, with no via under a name (scripts/j5_mb.sh); J5's reference moved below the pin numbers. Same parts, nets and pinout.
- Rev 0.13: the add-on header J5's pins are named on the silkscreen below the header, where they stay readable with the ribbon cable's plug fitted: the even pins (the row nearer the board edge) in the band next to the header, the odd pins below them (scripts/j5_labels.py). Five ground stitching vias under the names moved sideways and U4's reference moved to its right; same copper otherwise, same parts and pinout.
- Rev 0.12, for daughterboard rev 0.13, the castellated module: JD1 / JD2 are rows of 40 SMD lands (1.5 x 3.0 mm, 1.2 mm under the module and 1.8 mm beyond its edge) instead of 1x40 sockets, and the standoff holes HD1-HD4 are gone. The module is soldered flat to the lands, so nothing may sit under it: the freewheel diode D1 above JD1, the pull-ups R20-R22 below JD2. The tracks that met the sockets on the bottom copper now reach the lands through vias beside them. The copper near the lands and the moved parts is ripped and joined again at the board's own rules (scripts/castellate_mb.sh); the wideband heater's return (1.0 mm) takes a new way to JD2, and the board's smallest via is 0.5 mm (0.3 mm hole) where a 0.6 mm one does not fit. Same nets and pinout; the earlier, socketed daughterboards do not fit.
- Rev 0.11: R21 / R22 fitted (4.7 kΩ to 12 V, C23162): the A/C request and clutch switches close to ground, and the firmware reads them active low; the harness-header holes are 1.3 mm (were 1.1 mm; TE asks for 1.35 mm), same 1.8 mm pads. For daughterboard rev 0.12 (STM32F405, TJA1042 CAN transceivers); any daughterboard from rev 0.10 fits.
- Rev 0.10: no via in or against any SMD pad (they moved beside their pads; AUX_VBAT re-routed at D5); fuse F2 is now BHFUSE BSMD1812-200-30V (C960026); the air-temperature input reads the GM sensor that ships with every board, on the stock sensor's plug.
- Rev 0.9: the wideband sensor connector J2 is now a JST PUD side-entry header (S08B-PUDSS-1, two rows of four at 2.0 mm) instead of rev 0.8's Molex Micro-Fit 2x4. AEM's instructions for the X-Series gauge name the harness's replacement terminal, JST SPUD-001T-P0.5, which is the contact of JST's PUD series (plug housing PUDP-08V-S): a Micro-Fit header would not have taken the plug. The wire colour of each pin is printed beside the connector, to check a harness against by eye. The board is routed again; nothing else changed.
- Rev 0.8, for daughterboard rev 0.10 (a rev 0.9 daughterboard fits too, without the new functions). The wideband sensor connector J2 is a Molex Micro-Fit 2x4 for the off-the-shelf AEM X-Series sensor harness (30-3427) instead of the 2x3 for a hand-made lead; that plug family was a guess, and wrong: corrected in rev 0.9. The separate air-temperature connector J3 and its jumper are gone: the stock sensor's harness wire goes straight to the air-temperature input. The add-on header J5 is a 2x10 box header for a ribbon cable and gains the flex-fuel input (4.7k pull-up to 5 V, R35), the nitrous arming input (10k pull-down, R36) and the CAN bus; a boost valve on it has its own freewheel diode (D5), and its +12 V fuse F4 holds 1.1 A instead of 0.5 A. The harness header is now TE 178780-1 (76 positions, in stock at distributors) with this car's four plugs on it, instead of TE 176122-6.
- Rev 0.7, for daughterboard rev 0.9: the daughterboard sits 16 mm lower, centred on the board (42 mm from the top, as up to rev 0.7), with its J1 on its top edge again: JD1 and the upper standoffs HD1/HD2 are back at their rev 0.7 places, JD2, the lower standoffs HD3/HD4, the AUX header J5 (with F4 beside it) and the parts placed against JD2 (CAN termination R1/R6, pull-up options) are 16 mm lower, and the board is routed again. Not compatible with a rev 0.8 daughterboard.
- Rev 0.6, for daughterboard rev 0.8: the harness's sensor 5 V (2I) and the AUX header pin J5-14 now come from the daughterboard's protected 5 V (V5_EXT, JD1 pin 13, which was a ground pin): a sensor 5 V wire shorted to the battery no longer back-feeds the MAP sensor and the ECU's own 5 V. The MAP sensor keeps its own supply (V5_SENS). The daughterboard outline on the silkscreen is 16 mm taller (125 x 76 mm): its new strip of output drivers overhangs the free area above JD1.
- Rev 0.5: LSU heater fuse F1 is a 3 A hold PTC (LUTE 2920L300/30GR, 30 V, 2920 size) instead of the 2 A 1812 part. A cold LSU 4.9 heater draws 1.6-2.3 A rms at the start of the wideband's warm-up, more than the old fuse holds once warm, so it could trip and the controller time out. No 1812 PTC holds 3 A above 8 V.
- Rev 0.4: freewheel diode D1 on the idle valve to its +12 V feed (the PWM turn-off energy no longer goes into the daughterboard driver); F4 resettable fuse on the AUX +12 V pin J5-15; not-fitted 12 V pull-up options R20-R22 for the VSS / A/C / clutch inputs.
- Rev 0.3: IAT source is now a removable jumper (JP1, 1x3 2.54 mm header + shunt) instead of the R4 / R5 0R links: shunt on EXT (default) reads the IAT connector J3, on STOCK the stock harness sensor; labelled on the silkscreen.
- Rev 0.2: MAP sensor is now the MPX5700AP (absolute, case 867B, one barb; LCSC C90152) instead of the MPX5700DP: new footprint with the real lozenge body and offset barb, holes on the NXP 23.11 mm spacing with 3.3 mm M3 clearance drills.
- Rev 0.1: first release (design complete, case geometry provisional).

## Files
| Path | What |
|---|---|
| `miata_mb_9900.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 7 project. Root schematic plus three sheets: harness, daughterboard, I/O |
| `miata_mb_9900_schematic.pdf` | Schematic PDF |
| `fab/miata-ecu-motherboard-1999-2000-rev0.24_jlcpcb_gerbers.zip`, `fab/miata-ecu-motherboard-1999-2000-rev0.24_jlcpcb_bom.csv`, `fab/miata-ecu-motherboard-1999-2000-rev0.24_jlcpcb_cpl.csv` | JLC fabrication and assembly files (2 layers, 1.6 mm). The JLC BOM is the SMD parts and USB-C only |
| `fab/miata-ecu-motherboard-1999-2000-rev0.24_self_order_bom.csv` | Everything you order and fit yourself: harness header, through-hole connectors, MAP sensor, shunt and screws, plus the not-fitted options. Its columns load into LCSC's BOM tool |
| `fab/miata-ecu-motherboard-1999-2000-rev0.24_parts_list.csv` | Every part, including the hand-fitted and not-fitted ones |
| `fab/drc_report.txt` | KiCad DRC |
| `ecu_mb.pretty/`, `fp-lib-table` | Project footprints (harness header, MAP sensor lying flat, USB-C, M4 case hole) |
| `renders/` | Top and bottom copper; `assembly.jpg` / `assembly_lifted.jpg`, the 3D render of this board with the daughterboard (`scripts/render_photos.py`) |
| `scripts/` (repo top level) | The design source; how the released boards were made from it: [README](../../../README.md#rebuilding) |

## Case fit
**Measured from photographs, not yet checked on a case.** The outline and the five case holes are those of the stock 1996-2005 board, worked out from photographs of opened stock ECUs; the stock pattern is the same on all these years ([how it was measured](../../../research/stock_ecu_hole_patterns.md)). Expect the holes to be right within about 0.5 mm (the header stands where the 1996-97 board has it). **Measure a stock board or fit one pilot board in the case before ordering more** (ORDERING.md, "Order in this sequence"). On the stock board the side screw H3 also goes through the foot of the heat sink, which this board does not have: fill that gap with washers, or leave the screw out. The height inside the case has not been measured. **The opening for the plugs must be widened** by about 17 mm at the plug 1 end and 3 mm at the plug 3 end: the 178780-1 is 130 mm wide, the stock header 109 mm ([INSTALL.md, section 3](../../../INSTALL.md#3-fit-the-board-in-the-case)).

Board: **154.0 × 159.0 mm**, 1.6 mm. The origin is the top-left corner and y points down, toward the bottom edge.

| Hole | x, y (mm) |
|---|---|
| H1 | 5.08, 5.06 |
| H2 | 148.92, 5.06 |
| H3 | 148.92, 71.00 |
| H4 | 5.08, 154.04 |
| H5 | 148.92, 154.04 |

The four corner holes are 5.1 mm plated with a 7.4 mm pad, the side hole H3 is 4.6 mm with a 7 mm pad. All are tied to GND. Harness header terminal 1A sits at (16.10, 21.60) mm (lower pin row).

## Harness header
TE **178780-1**, 76 positions, the same header as the 1996-97 board; the car's own is the 64-position 176122-6, an old part that is hard to buy, whose three plugs are the same housings: plug 1 = 1A-1V (22), plug 2 = 2A-2P (16), plug 3 = 3A-3Z (26). The 12-position bay between plugs 1 and 2 has no harness plug and is not connected. Fitted by hand. **The stock case must be cut for it:** the header is 130 mm wide, the car's own 109 mm ([INSTALL.md, section 3](../../../INSTALL.md#3-fit-the-board-in-the-case)).

| Pin | Net | Use | Stock function / note |
|---|---|---|---|
| 1B | `VBAT_IN` | ECU power (main relay) | ECU +12 V from the main relay |
| 1E | `OUT_CEL` | check engine lamp | MIL |
| 1I | `OUT_LS7` | spare low side | A/C (condenser) fan relay |
| 1O | `OUT_ALT` | PWM low side (alternator driver) | alternator control: a logic-level PWM signal to the regulator in the alternator, not the field coil |
| 1P | `IN_SW2` | 12 V switch input 2 | A/C switch |
| 1R | `OUT_FAN` | fan relay | radiator cooling fan relay |
| 1S | `OUT_AC` | A/C relay | A/C compressor relay |
| 1U | `OUT_VVT` | PWM low side (VVT driver) | front HO2S heater (PWM low side; no VVT on NB1) |
| 2B | `IN_IAT` | air temperature (the stock sensor) | intake air temperature sensor (in the air filter box) |
| 2C | `IN_AUX2` | spare analog 2 | front HO2S |
| 2D | `IN_SW1` | 12 V switch input 1 | vehicle speed sensor |
| 2E | `IN_CLT` | coolant temp | coolant temperature |
| 2F | `IN_KNOCK` |  | knock sensor |
| 2H | `IN_HALL2` | hall input 2 (cam) | cam position sensor (hall, 3-wire) |
| 2I | `V5_EXT` | sensor 5 V reference (out; protected, short-to-battery proof) | +5 V sensor reference |
| 2J | `IN_HALL1` | hall input 1 (crank) | crank position sensor (hall, 3-wire) |
| 2K | `OUT_TACH` | tach out | tachometer |
| 2L | `IN_AUX3` | spare analog 3 | MAF signal |
| 3A | `GND` | ground |  |
| 3B | `GND` | ground |  |
| 3C | `GND` | ground | power grounds |
| 3E | `IN_TPS` | TPS | throttle position sensor |
| 3F | `GND` | ground | sensor ground |
| 3G | `OUT_IGN1` | ignition 1 (5 V logic) | igniter cylinders 1 & 4 |
| 3H | `OUT_IGN2` | ignition 2 (5 V logic) | igniter cylinders 2 & 3 |
| 3I | `IN_SW3` | 12 V switch input 3 | clutch switch |
| 3J | `IN_AUX1` | spare analog 1 | rear HO2S |
| 3M | `OUT_IACV` | idle air valve | idle air control valve (low side) |
| 3N | `OUT_FP` | fuel pump relay | fuel pump relay |
| 3O | `IAC_12V` |  | idle valve +12 V supply (fused, F2) |
| 3Q | `OUT_MAINRLY` | main relay control | VICS solenoid (spare relay-driver channel) |
| 3W | `OUT_INJ1` | injector 1 |  |
| 3X | `OUT_INJ2` | injector 2 |  |
| 3Y | `OUT_INJ3` | injector 3 |  |
| 3Z | `OUT_INJ4` | injector 4 |  |

Not connected: 1A, 1C, 1D, 1F, 1G, 1H, 1J, 1K, 1L, 1M, 1N, 1Q, 1T, 1V, 2A, 2G, 2M, 2N, 2O, 2P, 3D, 3K, 3L, 3P, 3R, 3S, 3T, 3U, 3V.

## Bottom edge, left to right
| Ref | What | Notes |
|---|---|---|
| J2 | Wideband sensor (JST PUD side-entry header S08B-PUDSS-1, 2×4, 2.0 mm) | For the **AEM X-Series sensor harness 30-3427** and a Bosch LSU 4.9. Pin 1 trim (LSU RT, green wire), 2 heater − (white), 3 common (VM, orange), 5 pump current (IP, red), 6 sense (UN, black), 8 heater + (brown); 4 and 7 empty. Pins 1/2 are the first column, odd pins in the row away from the board edge; the colours are printed beside the connector. The pin functions and the terminal (JST SPUD-001T-P0.5, the PUD series' contact) are from AEM's instructions for the gauge; AEM does not say that its pin numbers are JST's, and **nobody has plugged a harness into this board yet: compare the wire colours with the print before the first use** ([INSTALL.md](../../../INSTALL.md#header-pin-maps)). Heater fed from the main relay through F1 (5 A hold, 30 V, 2920); JST rates the contacts at 3 A. The controller is on the daughterboard |
| J5 | Add-on header (JST PUD side-entry header S20B-PUDSS-1, 2×10, 2.0 mm) | Plug PUDP-20V-S, contacts SPUD-001T-P0.5, 22-26 AWG with insulation of 0.95 to 1.5 mm, 3 A a contact. Pins below |
| J4 | USB-C | USB 2.0 device: tuning, logging, DFU |
| U2 | MPX5700AP | Absolute MAP sensor (15-700 kPa, case 867B). Lies flat on 2 × M3, marking side up, leads bent 90° down, the single barb pointing down at the bottom edge |

**Air temperature:** the car's own sensor's harness wire goes straight to the air temperature input, and the firmware is set for the stock Mazda sensor's curve: on 1989-97 the sensor is inside the airflow meter, so the meter stays plugged in; on 1999-2005 it is the separate sensor in the air filter box. A GM open-element sensor on the same wires is the option for a car whose airflow meter comes out ([INSTALL.md](../../../INSTALL.md#7-air-temperature)). The pull-up is 2.7 kΩ.

**CAN:** R1 + R6 terminate the bus at the ECU end; remove R6 if the bus is terminated elsewhere. The bus is on the add-on header (J5-19 CAN H, J5-20 CAN L) for a dash or gauges; it is the bus the on-board wideband controller reports on, at 500 kbit/s.

**Add-on header (J5, JST PUD 2×10):** what the stock harness has no pins for.

| Pin | Net | Use |
|---|---|---|
| 1 | `OUT_IGN3` | ignition 3 (5 V logic), coil-on-plug |
| 2 | `OUT_IGN4` | ignition 4 (5 V logic), coil-on-plug |
| 3 | `OUT_BOOST` | boost valve, low side (freewheel diode D5 to pin 15 on the board) |
| 4 | `OUT_ALT` | alternator driver, low side |
| 5 | `OUT_MAINRLY` | main relay driver, low side |
| 6 | `IN_KNOCK` | knock sensor |
| 7 | `VR1_P` | VR input 1 + |
| 8 | `VR1_N` | VR input 1 − |
| 9 | `VR2_P` | VR input 2 + |
| 10 | `VR2_N` | VR input 2 − |
| 11 | `IN_AFR` | external 0-5 V wideband |
| 12 | `IN_FLEX` | flex-fuel sensor signal (4.7 kΩ pull-up to 5 V on the board, R35) |
| 13 | `IN_N2O` | nitrous arming switch: 12 V = armed (10 kΩ pull-down on the board, R36) |
| 14 | `V5_EXT` | sensor 5 V (protected) |
| 15 | `AUX_VBAT` | +12 V from the main relay through F4 (1.1 A hold) |
| 16 | `GND` | ground |
| 17 | `GND` | ground |
| 18 | `GND` | ground |
| 19 | `CAN_H` | CAN high |
| 20 | `CAN_L` | CAN low |

**Flex fuel** (GM / Continental type sensor): signal to J5-12, sensor +12 V from J5-15, ground to J5-18. In TunerStudio set the flex sensor input to "Flex input (J2-24)" (J2-24 is the daughterboard module's own pin name; on this board it is J5-12). **Nitrous:** arming switch from +12 V to J5-13; in TunerStudio enable nitrous control, set the trigger to "Nitrous arm (J2-25)" (J5-13 here) and pick a spare output (boost on J5-3, or the second fan output) for the solenoid relay. **Boost valve:** between J5-15 (+12 V) and J5-3. All of these need a rev 0.10 or later daughterboard.

**Protection:** D1 (and D2 where the VVT driver runs a coil) freewheel the PWM valve coils into their own +12 V feed, and D5 does the same for a boost valve on the add-on header, so the drivers don't absorb the turn-off energy. F4 fuses the add-on header's +12 V pin (1.1 A hold: a boost valve draws about 0.5 A).

**Switch inputs (R20-R22):** the A/C request and clutch switches close to ground (the stock ECU's tables: B+ open, under 2.5 V closed), so R21 and R22 pull them up to 12 V and the firmware reads both active low (fitted from motherboard rev 0.15 for 1989-95 and rev 0.11 for 1996-2005; on an earlier board fit them by hand, 4.7 kΩ 0603). R20, the vehicle speed pull-up, is not fitted: fit it only if your car's speed signal switches to ground or is open collector.

**Sensor 5 V:** the harness's 5 V reference and the add-on header pin J5-14 come from the daughterboard's protected 5 V regulator (V5_EXT; it survives a short to the battery or to ground). The MAP sensor has its own supply (V5_SENS), so a damaged sensor wire doesn't take the MAP reading with it.

## Assembly
- The daughterboard (rev 0.13 on) is a castellated module: it lies flat on the board and its 80 edge half-holes are soldered to the lands JD1 / JD2, by reflow or with an iron ([INSTALL.md](../../../INSTALL.md#soldering-the-daughterboard-to-the-motherboard)). Solder it on before the harness header, so the lands are easy to reach.
- Fitted by hand (all in `fab/miata-ecu-motherboard-1999-2000-rev0.24_self_order_bom.csv`): the harness header (new: TE 178780-1, LCSC C5166246, few in stock; or salvage one from a 1996-97 ECU (a 1999-2000 one has another header)), the wideband sensor connector, the add-on header, any jumper headers and their shunts, the MAP sensor, and any not-fitted option links. JLCPCB fits only the SMD parts and USB-C. USB-C has through-hole shell pegs: check in JLC's quote whether that needs Standard PCBA.
- The case needs cut-outs in its bottom edge for the wideband plug, the add-on header's plug, USB-C and the MAP hose.

## Still to verify
- **The case outline, mounting holes and header position: measured from photographs, not yet on a case.**
- 2K: tach output per three sources, "unused" per one; check on the harness.
- 3O feeds +12 V to the idle valve through F2 (2 A resettable).
- 3Q (VICS solenoid) is driven by the spare relay-driver channel (OUT_MAINRLY net, a ZXMS6004FF since daughterboard rev 0.8): the main relay itself is key-switched on NB1.
- 1U (front O2 heater) uses the PWM low side normally used for VVT (NB1 has no VVT).
- Left open: 1A (battery backup), 1D/1L (diagnostic link), 1K/1N (A/T), 1T (alternator sense), 1H, 3K, 3P (EU fuel pump), the EGR stepper (2M-2P), purge (3L), CDCV (3U), rear O2 heater (3V), brake / power-steering / neutral switches.
