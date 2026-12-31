# Miata ECU motherboard 1989-1995 (NA6 / NA8), rev 0.27

The motherboard replaces the stock Mazda ECU board inside the **stock ECU case**. It carries:

- the stock harness header;
- the year-independent I/O: the wideband sensor connector (AEM X-Series sensor harness), USB-C, the MAP sensor and the add-on header (flex fuel, nitrous, CAN, boost);
- the lands for the universal daughterboard, which does all the engine control (including the wideband controller): a castellated module soldered flat onto JD1 / JD2.

![This motherboard with the daughterboard soldered on](renders/assembly.jpg)

![The same, the daughterboard lifted off its lands](renders/assembly_lifted.jpg)

## Changes in this revision
- Rev 0.27: **the add-on header J5 is on the bottom edge, between the wideband plug and USB-C,** so its plug goes in from outside the case. It is a JST PUD side-entry header (S20B-PUDSS-1, two rows of ten at 2.0 mm), the same family as the wideband plug, where it was an upright Molex Micro-Fit 3.0 inside the case. **The plug and the pin numbers changed:** housing PUDP-20V-S with SPUD-001T-P0.5 contacts for 22 to 26 AWG wire, and odd / even numbers, those of the ribbon-cable header of earlier revisions; the names are printed above the header. The wideband plug J2 and the fuses F1 and F4 stand 6 mm further left. Same circuit; it goes with daughterboard rev 0.15 or 0.16. Every track is new (scripts/mb_rev27.sh, with v3ai/router). **Not checked on hardware:** no plug has been tried in a case.
- Rev 0.26: **the harness header's holes are 1.3 mm with 1.8 mm pads, as on the other boards,** where they were 1.1 mm with 1.5 mm; TE asks for 1.35 mm. The pins stand where they did. The bigger pads left too little room for the tracks between them, so every track is new (scripts/mb_rev26.sh, with v3ai/router). Same circuit, parts and places; it goes with daughterboard rev 0.15 or 0.16.
- Rev 0.25: **the case holes are 5.5 mm (H1, the recessed one, 5.0 mm), as on the stock board,** where they were 4.5 mm. The same six places, which photographs of stock boards confirm within about 0.7 mm. No track, part or connector changed.
- Rev 0.24: **the wideband plug J2 takes AEM's X-Series sensor harness (30-3427) again:** a JST PUD side-entry header (S08B-PUDSS-1, two rows of four at 2.0 mm) in AEM's pin order, where rev 0.21 to 0.23 had a Micro-Fit 2x4 for Innovate's LSU 4.9 cable. Innovate's cable has no wire for the sensor's trim resistor, which this wideband controller reads, and its pins 5 to 8 were not as guessed; AEM's harness is sold ready-made with all six wires, and AEM publishes its pins and wire colours. They are printed beside the header: 1 green (trim resistor), 2 white (heater -), 3 orange (common), 5 red (pump), 6 black (sense), 8 brown (heater +); 4 and 7 are empty. The header stands where the Micro-Fit stood, its middle 45 mm from the board's left edge; its body is 10 mm wide. **Not checked on hardware:** AEM does not say that its pin numbers are JST's, and no harness has been plugged in, so compare the wire colours with the print before the first use. JST rates the contacts at 3 A; the heater fuse F1 is unchanged (5 A hold). **Every track is new again:** all tracks and vias were taken off and the board was routed from nothing (scripts/mb_rev24.sh), nothing placed by hand, with the injector outputs routed first after the supply and the heater; every via in an injector's path has a second one beside it. Same circuit and parts otherwise, same daughterboard (rev 0.15).
- Rev 0.23: **the wideband heater fuse F1 holds 5 A** (LUTE 2920L500/30GR: 5 A hold, 10 A trip, 30 V), where it held 3 A (2920L300/30GR). The 3 A part holds only about 2 A at 60 °C, less than a cold heater draws early in its warm-up, and other LSU controllers fuse the heater at 5 to 10 A. Same 2920 size and place, same tracks and circuit, same daughterboard (rev 0.15).
- Rev 0.22: **the resistors and diodes beside the daughterboard's solder lands moved at least 9 mm away from them** (D1-D4, R20-R22, R27, R29, R30, R1 and R6; they were 0.6 to 3.1 mm away), so a soldering iron reaches every castellation. The diodes, R28, R29 and R30 are one row, centred on the board, under the harness connector; the pull-ups are a block left of J5, level with its middle, and R1 / R6 stand right of it. **J5 is turned 180 degrees and its pin numbers changed:** the latch faces the daughterboard, every signal stays at the same place on the board, and the signal of pin n is now on pin 21 - n. Every track is new again (scripts/mb_rev22.sh). Same parts, same nets, same daughterboard (rev 0.15).
- Rev 0.21, for daughterboard rev 0.15 (a rev 0.14 module does not fit: D5 is in its way). **Every track is new:** the board was routed from nothing (scripts/mb_rev21.sh, with v3ai/router), where earlier revisions patched older routing; less signal track, fewer signal vias, and the battery feed 1.2 mm wide with two or three vias at every layer change. **J5's connector and pin numbers changed:** it is a vertical Molex Micro-Fit 3.0 2x10 (43045-2012) above the USB-C, for 20-24 AWG wire, where it was a 2.54 mm ribbon-cable header; its names are printed above and below it. **J2's connector and pins changed:** it is a right-angle Micro-Fit 3.0 2x4 (43045-0802) meant for Innovate's LSU 4.9 cable instead of AEM's harness. Innovate publishes no pinout, so the pin order is a guess (the Bosch plug's own), printed on the board as one: meter the cable first. The MAP sensor is back on the right with its barb at the bottom edge and C1-C3 above its leads. D5, the boost valve's diode, stands in a notch in the daughterboard's right edge, so a module turned round cannot lie on its lands. F1, F4, R35 and R36 moved to make room. Same circuit and parts otherwise.
- Rev 0.20: the bottom edge carries, left to right, the wideband plug J2, the MAP sensor U2, USB-C J4 and the add-on header J5. U2 is turned so its barb points straight at the edge (47.4 mm from the board's left edge, its tip at the edge), with C1-C3 beside its leads. J5 is a right-angle 2x10 box header (On Shore 302-R201 type) whose shroud face is on the board edge, centred 112.6 mm from the left edge, so the ribbon plug goes in from outside the case; same pads and pin order (pin 1 at the right, odd pins the row nearer the daughterboard), and its pin names stand above it in two bands (the even pins' names next to it, the odd pins' above those). The heater fuse F1 moved right of J2, J2's wire-colour legend above J2, and R35 / R36 to the right of J5. Because nearly everything along the bottom edge moved, the copper below the daughterboard was cleared and routed afresh (scripts/mb_rev20.sh), with the ground stitching vias put back where they fit; the supply tracks keep their widths.
- Rev 0.19: no silkscreen lies on a pad, on a part or on other silkscreen any more (scripts/silk_clean.py, which now runs at every change and fails the build on any overlap): references that sat under their part or on a pad moved beside it; the 48 pads of the harness header no longer carry silkscreen, and its maker's captions ("48 PIN CONNECTOR", "174917-6") are gone; the daughterboard's land rows are labelled JD1 / JD2 (they read J1 / J2, the names of the harness header and the wideband plug), and the DAUGHTERBOARD text the module covers is gone; the MAP sensor's hint is one line, "MPX5700AP marking up", beside the sensor instead of under its body. JP6 ships on AFM for 1989-93 as for 1994-95: the firmware reads the stock air-temperature sensor in the airflow meter by default, the meter stays plugged in and its fuel-pump contact runs the pump through the stock circuit opening relay, so the pump output is on 2T every year. JP6 on BOOST is only for a 1989-93 car whose airflow meter is taken out (INSTALL.md). The year jumpers JP1-JP4 are gone: the pins that differ between 1989-93 and 1994-95 are on the 0R 0805 links R38-R42 where the headers were, each named on the silkscreen with its years (INJ3 94-95, INJ4 94-95, FAN2 90-93, FAN2 94-95, 2R 94-95), and JLCPCB fits them for the car: the board is assembled in two versions, each with its own BOM and CPL (fab/..._for-1989-93_ / _for-1994-95_), from one PCB. Nothing to set by hand for the car's years; a link can still be added or taken off with an iron. PAIR (injectors 3 / 4 in parallel with 1 / 2, only for a rev 0.9 daughterboard) is gone. JP5 (tach after a coil-on-plug conversion) and JP6 (airflow meter or BOOST) stay headers: they are owner's choices. The copper that led only to the old headers' INJ1 / INJ2 pins is gone and the links are joined at their nets' own widths (scripts/mb_links.sh). Same pinout.
- Rev 0.18: J5's pin names are on both sides of the header, each next to its own row: the odd pins' names above it (the row nearer the daughterboard), the even pins' below it, all outside the shroud, so they stay readable with the ribbon cable's plug fitted. Pin numbers 1 / 2 and 19 / 20 at the shroud's ends replace the pin-1 triangle. To make room, the flex-fuel input's pull-up R35 and the nitrous input's pull-down R36 moved to the free board left of J5, and the tracks round them and under the names were joined again, with no via under a name (scripts/j5_mb.sh); J5's reference moved below the pin numbers. Same parts, nets and pinout.
- Rev 0.17: the add-on header J5's pins are named on the silkscreen below the header, where they stay readable with the ribbon cable's plug fitted: the even pins (the row nearer the board edge) in the band next to the header, the odd pins below them (scripts/j5_labels.py). Five ground stitching vias under the names moved sideways and U4's reference moved to its right; same copper otherwise, same parts and pinout.
- Rev 0.16, for daughterboard rev 0.13, the castellated module: JD1 / JD2 are rows of 40 SMD lands (1.5 x 3.0 mm, 1.2 mm under the module and 1.8 mm beyond its edge) instead of 1x40 sockets, and the standoff holes HD1-HD4 are gone. The module is soldered flat to the lands, so nothing may sit under it: the freewheel diodes D1 / D2 and the injector clamps D3 / D4 above JD1, the TPS links R29 / R30 beside them, the pull-ups R20-R22 and R27 below JD2. The tracks that met the sockets on the bottom copper now reach the lands through vias beside them. The copper near the lands and the moved parts is ripped and joined again at the board's own rules (scripts/castellate_mb.sh); the wideband heater's return (1.0 mm) takes a new way to JD2, and the board's smallest via is 0.5 mm (0.3 mm hole) where a 0.6 mm one does not fit. The clamps' tab pours stay behind no longer (the clamps are not fitted with a rev 0.10 or later daughterboard; the ground pour takes their place), and the board's title moves up 2.5 mm, clear of them. Same nets and pinout; the earlier, socketed daughterboards do not fit.
- Rev 0.15: R21 / R22 fitted (4.7 kΩ to 12 V, C23162): the A/C request and clutch switches close to ground, and the firmware reads them active low. For daughterboard rev 0.12 (STM32F405, TJA1042 CAN transceivers); any daughterboard from rev 0.10 fits.
- Rev 0.14: no via in or against any SMD pad (they moved beside their pads); JP6 ships on BOOST for 1989-93, where the firmware runs the fuel pump relay on 2O (the airflow meter's plug takes the GM air-temperature sensor that ships with every board).
- 2026-11-15, no change to the board: on 1989-93 cars JP1 and JP2 now carry no shunt, so each of the two injector wires has one driver (INJ1, INJ2), as on rusEFI's and Speeduino's boards for these cars. Before, both sat on PAIR and two drivers shared each wire. The firmware is unchanged (batch firing).
- Rev 0.13: the wideband sensor connector J2 is now a JST PUD side-entry header (S08B-PUDSS-1, two rows of four at 2.0 mm) instead of rev 0.12's Molex Micro-Fit 2x4. AEM's instructions for the X-Series gauge name the harness's replacement terminal, JST SPUD-001T-P0.5, which is the contact of JST's PUD series (plug housing PUDP-08V-S): a Micro-Fit header would not have taken the plug. The wire colour of each pin is printed beside the connector, to check a harness against by eye. The board is routed again; nothing else changed.
- Rev 0.12: one board for 1989-93 and 1994-95 (same case and header); the pins that differ are on jumpers JP1-JP6, set for the car (table below). Rev 0.12 is for daughterboard rev 0.10 (a rev 0.9 daughterboard fits too, without the new functions). The wideband sensor connector J2 is a Molex Micro-Fit 2x4 for the off-the-shelf AEM X-Series sensor harness (30-3427) instead of the 2x3 for a hand-made lead; that plug family was a guess, and wrong: corrected in rev 0.13. The separate air-temperature connector J3 and its jumper are gone: the stock sensor's harness wire goes straight to the air-temperature input. The add-on header J5 is a 2x10 box header for a ribbon cable and gains the flex-fuel input (4.7k pull-up to 5 V, R35), the nitrous arming input (10k pull-down, R36) and the CAN bus; a boost valve on it has its own freewheel diode (D5), and its +12 V fuse F4 holds 1.1 A instead of 0.5 A. The tach output only reaches cavity 2I through JP5, left open: 2I is the igniter's signal into the ECU. D3/D4 are not fitted with a rev 0.10 daughterboard, which clamps each injector driver itself. Sequential injection on 1989-93 is now two jumpers (JP1/JP2 to SEQ), not solder links.
- Rev 0.11, for daughterboard rev 0.9: the throttle position sensor conversion uses the stock throttle switch plug, as rusEFI's Hellen NA6 and MRE boards do, instead of rev 0.10's separate lead: J6 is gone. Harness pin 1N (the manual cars' idle contact) is no longer wired straight to the sensor 5 V: it goes through R28 (0R, not fitted), so a car with the stock switch no longer shorts the 5 V to ground at every idle (rev 0.10 and earlier did, if 1N is the idle contact as the rusEFI sources say). Pin 2L goes through R29 (0R, fitted) to the spare analog AUX1 as before, or through R30 (0R, not fitted) to the TPS input. For a sensor on the stock plug: fit R28, move R29 to R30. The links are hand-routed into the rev 0.9 copper; nothing else moved.
- Rev 0.10 (replaced by 0.11): J6, a 4-pin connector for a separate TPS lead.
- Rev 0.9, for daughterboard rev 0.9: the daughterboard sits 16 mm lower, centred on the board (42 mm from the top, as up to rev 0.7), with its J1 on its top edge again: JD1 and the upper standoffs HD1/HD2 are back at their rev 0.7 places, JD2, the lower standoffs HD3/HD4, the AUX header J5 (with F4 beside it) and the parts placed against JD2 (CAN termination R1/R6, pull-up options) are 16 mm lower, and the board is routed again. Not compatible with a rev 0.8 daughterboard.
- Rev 0.8, for daughterboard rev 0.8: the harness's sensor 5 V (1N, 2K) and the AUX header pin J5-14 now come from the daughterboard's protected 5 V (V5_EXT, JD1 pin 13, which was a ground pin): a sensor 5 V wire shorted to the battery no longer back-feeds the MAP sensor and the ECU's own 5 V. The MAP sensor keeps its own supply (V5_SENS). The daughterboard outline on the silkscreen is 16 mm taller (125 x 76 mm): its new strip of output drivers overhangs the free area above JD1. D3/D4 (the batch injector clamps) are now SMCJ30A (33.3-36.8 V breakdown) instead of SMCJ40A: the new daughterboard drivers clamp at 40 V minimum, so a 40 V TVS could leave the turn-off energy in a driver; at 30 V the TVS always clamps first. Not-fitted option R27: 4.7k pull-up from the protected 5 V for the manual cars' TPS idle switch on 2L.
- Rev 0.7: LSU heater fuse F1 is a 3 A hold PTC (LUTE 2920L300/30GR, 30 V, 2920 size) instead of the 2 A 1812 part. A cold LSU 4.9 heater draws 1.6-2.3 A rms at the start of the wideband's warm-up, more than the old fuse holds once warm, so it could trip and the controller time out. No 1812 PTC holds 3 A above 8 V.
- Rev 0.6: freewheel diode D1 on the idle valve and D2 on the purge solenoid (2X) to its +12 V feed (the PWM turn-off energy no longer goes into the daughterboard driver); F4 resettable fuse on the AUX +12 V pin J5-15; not-fitted 12 V pull-up options R20-R22 for the VSS / A/C / clutch inputs. INJ1+INJ4 drive 2U and INJ2+INJ3 drive 2V in parallel (R23/R24), with an SMCJ40A clamp per wire (D3/D4), so no driver carries two injectors; 2Y/2Z are only reached through the not-fitted sequential-conversion links R25/R26.
- Rev 0.5: IAT source is now a removable jumper (JP1, 1x3 2.54 mm header + shunt) instead of the R4 / R5 0R links: shunt on EXT (default) reads the IAT connector J3, on STOCK the stock harness sensor; labelled on the silkscreen.
- Rev 0.4: MAP sensor is now the MPX5700AP (absolute, case 867B, one barb; LCSC C90152) instead of the MPX5700DP: new footprint with the real lozenge body and offset barb, holes on the NXP 23.11 mm spacing with 3.3 mm M3 clearance drills.
- Rev 0.3: sensor 5 V now on both 1N (NA6, per the Hellen NA6 map) and 2K; spare low side on 1R (the early cars' BLK/GRN fan-relay wire); 2S left open (it is only used on 94-95).
- Rev 0.2: wideband controller moved to the daughterboard; J5 centred; MAP sensor rotated 90 deg clockwise; LSU connector 6 mm right; SWD header removed; heater fuse now 30 V rated.

## Files
| Path | What |
|---|---|
| `miata_mb_8995.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 7 project. Root schematic plus three sheets: harness, daughterboard, I/O |
| `miata_mb_8995_schematic.pdf` | Schematic PDF |
| `fab/miata-ecu-motherboard-1989-95-rev0.27_jlcpcb_gerbers.zip` | The PCB (2 layers, 1.6 mm): one PCB for every year |
| `fab/miata-ecu-motherboard-1989-95-rev0.27_for-YEARS_jlcpcb_bom.csv`, `fab/miata-ecu-motherboard-1989-95-rev0.27_for-YEARS_jlcpcb_cpl.csv` | JLC assembly files, one pair per version: YEARS is `1989-93` or `1994-95`. Upload the pair for your car's years: the versions differ only in which year links JLCPCB fits (see Year links). The JLC BOM is the SMD parts and USB-C only |
| `fab/miata-ecu-motherboard-1989-95-rev0.27_for-YEARS_self_order_bom.csv` | Everything you order and fit yourself: harness header, through-hole connectors, MAP sensor, shunt and screws, plus the not-fitted options. Its columns load into LCSC's BOM tool |
| `fab/miata-ecu-motherboard-1989-95-rev0.27_for-YEARS_parts_list.csv` | Every part, including the hand-fitted and not-fitted ones |
| `fab/drc_report.txt` | KiCad DRC |
| `ecu_mb.pretty/`, `fp-lib-table` | Project footprints (harness header, MAP sensor lying flat, USB-C, M4 case hole) |
| `renders/` | Top and bottom copper; `assembly.jpg` / `assembly_lifted.jpg`, the 3D render of this board with the daughterboard (`scripts/render_photos.py`) |
| `scripts/` (repo top level) | The design source; how the released boards were made from it: [README](../../../README.md#rebuilding) |

## Case fit
Stock NA case (same for 1990-95). Outline and holes come from the rusEFI microRusEFI NA plug-and-play board, which fits this case, measured against its known 48-pin header footprint, and from the early Hellen NA6 KiCad board (rev a/b), which uses the same Mazda case outline. H1 is a recessed boss: stack 3 M4 washers under the board.

Board: **154.0 × 161.5 mm**, 1.6 mm. The origin is the top-left corner and y points down, toward the bottom edge.

| Hole | x, y (mm) |
|---|---|
| H1 | 17.00, 7.30 |
| H2 | 137.00, 7.30 |
| H3 | 4.00, 84.00 |
| H4 | 150.00, 84.00 |
| H5 | 4.00, 143.00 |
| H6 | 150.00, 143.00 |

All holes are plated with a 7 mm pad and tied to GND, for M4 screws: 5.5 mm, and 5.0 mm at H1, as on the stock board. Harness header terminal 1A sits at (39.70, 18.13) mm (lower pin row).

## Harness header
TE **174917-6**, 48 pins: plug 1 = 1A-1V (22 pins), plug 2 = 2A-2Z (26 pins); rusEFI's 1990 page calls the second plug 3A-3Z. New from distributors or LCSC (C592838, few in stock), or desolder one from a stock ECU. Distributors describe it with two different pitches: check a listing against the footprint. Fitted by hand.

| Pin | Net | Use | Stock function / note |
|---|---|---|---|
| 1B | `VBAT_IN` | ECU power (main relay) | main relay output: ECU power |
| 1C | `VIGN_IN` | switched 12 V sense (wakes the logic supply) | starter (START) signal: battery only while cranking. Not ignition-on: the firmware doesn't use it as ignition sense |
| 1E | `OUT_CEL` | check engine lamp |  |
| 1G | `OUT_IGN1` | ignition 1 (5 V logic) | igniter 1&4 (wasted spark) / COP 1 |
| 1H | `OUT_IGN2` | ignition 2 (5 V logic) | igniter 2&3 (wasted spark) / COP 2 |
| 1J | `OUT_AC` | A/C relay | A/C relay |
| 1L | `OUT_FAN` | fan relay | radiator fan relay |
| 1M | `IN_SW1` | 12 V switch input 1 | vehicle speed sensor |
| 1N | `HARN_1N` | option link R28 | manual cars: the stock throttle switch's idle contact (closes to ground at idle). 5 V only through R28 (not fitted), for a 0-5 V sensor on the stock plug |
| 1Q | `IN_SW2` | 12 V switch input 2 | A/C switch |
| 1R | `HARN_1R` | year link R40 | A/C extra cooling fan relay (BLK/GRN) on 1990-91: second fan output through link R40 (fitted on the 1989-93 version) |
| 1V | `IN_SW3` | 12 V switch input 3 | clutch switch |
| 2A | `GND` | ground |  |
| 2B | `GND` | ground | power ground |
| 2C | `GND` | ground |  |
| 2D | `GND` | ground | signal ground |
| 2E | `IN_HALL1` | hall input 1 (crank) | CAS crank (SGT, open collector) |
| 2F | `GND` | ground | AFM ground |
| 2G | `IN_HALL2` | hall input 2 (cam) | CAS cam (SGC) |
| 2I | `HARN_2I` | jumper JP5 | stock: the igniter's signal INTO the ECU (the igniter drives the tachometer itself). JP5 open. |
| 2K | `V5_EXT` | sensor 5 V reference (out; protected, short-to-battery proof) | 5 V sensor reference (protected harness 5 V) |
| 2L | `HARN_2L` | option links R29 / R30 | manual cars: the throttle switch's other contact. R29 (fitted) to the spare analog AUX1, or R30 (not fitted) to the TPS input after a sensor conversion |
| 2M | `IN_TPS` | TPS | throttle position sensor: 1994-95, and 1989-93 automatics (a 1989-93 manual car's converted sensor comes in on 2L through R30) |
| 2N | `IN_AUX2` | spare analog 2 | stock narrowband O2 |
| 2O | `HARN_2O` | jumper JP6 | airflow meter signal. JP6: AFM = the spare analog input (every year; the meter stays plugged in for its air-temperature sensor), BOOST = the fuel pump relay on a 1989-93 car whose meter comes out (linked to the pump contact in the meter plug) |
| 2P | `IN_IAT` | air temperature (the stock sensor) | air temperature sensor in the airflow meter |
| 2Q | `IN_CLT` | coolant temp |  |
| 2R | `HARN_2R` | year link R42 | 1994-95: pressure regulator control solenoid, through link R42 (fitted on the 1994-95 version). Not connected on 1989-93 |
| 2S | `HARN_2S` | year link R41 | 1994-95: condenser fan relay, second fan output through link R41 (fitted on the 1994-95 version) |
| 2T | `OUT_FP` | fuel pump relay | fuel pump relay |
| 2U | `OUT_INJ1` | injector 1 | 1989-93: two injectors on this wire, one driver. 1994-95: injector 1 |
| 2V | `OUT_INJ2` | injector 2 | 1989-93: the other two injectors, one driver. 1994-95: injector 2 |
| 2W | `OUT_IACV` | idle air valve |  |
| 2X | `OUT_VVT` | PWM low side (VVT driver) | purge solenoid (VVT driver reused, set as purge / generic PWM) |
| 2Y | `HARN_2Y` | year link R38 | 1994-95: injector 3, through link R38 (fitted on the 1994-95 version). 1989-93: empty until the car has one wire per injector |
| 2Z | `HARN_2Z` | year link R39 | 1994-95: injector 4, through link R39 (fitted on the 1994-95 version). 1989-93: A/T control unit on automatics, never fit R39 there |

Not connected: 1A, 1D, 1F, 1I, 1K, 1O, 1P, 1S, 1T, 1U, 2H, 2J.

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

**Year links (0R 0805, fitted by JLCPCB):** this one board covers 1989-93 and 1994-95. The pins that differ between them are on 0R links, each named on the silkscreen with the years it is for, and JLCPCB fits the links for your car's years: order the assembly version for them (its own BOM and CPL, see Files). Nothing to set by hand. Up to rev 0.18 these were the jumper headers JP1-JP4.

| Link | Marked | 1989-93 | 1994-95 | What it does |
|---|---|---|---|---|
| R38 | INJ3 94-95 | not fitted | fitted | Injector 3 on its own wire 2Y (was JP1 on SEQ). Fitted on 1994-95. 1989-93: not fitted (the stock harness has two injectors on each of 2U and 2V, one driver each); fit it by hand only for a 1989-93 car rewired with one wire per injector |
| R39 | INJ4 94-95 | not fitted | fitted | Injector 4 on its own wire 2Z (was JP2 on SEQ). Fitted on 1994-95. 1989-93: not fitted; NEVER on a 1989-93 automatic, where 2Z is the A/T control unit |
| R40 | FAN2 90-93 | fitted | not fitted | Second fan relay output on 1R, the 1990-91 A/C fan (was JP3 on 90-93). Fitted on 1989-93 |
| R41 | FAN2 94-95 | not fitted | fitted | Second fan relay output on 2S, the condenser fan (was JP3 on 94-95). Fitted on 1994-95 |
| R42 | 2R 94-95 | not fitted | fitted | Pressure regulator control solenoid on 2R (was JP4). Fitted on 1994-95 |

**Option jumpers (2.54 mm headers with shunts, in the margins beside the daughterboard):** the two choices an owner may change later. Both ship set for a stock car.

| Jumper | Marked | 1989-93 | 1994-95 | What it does |
|---|---|---|---|---|
| JP5 | TACH COP | open | open | Leave OPEN with the stock igniter: it drives the tachometer and sends its signal to the ECU on 2I. Fit only after a coil-on-plug conversion with the igniter removed: the ECU then drives the tachometer through 2I (R37 is its 12 V pull-up; join the two tach wires at the old igniter plug) |
| JP6 | 2O | AFM | AFM | Airflow meter signal wire 2O: AFM = to the spare analog input (every year: the meter stays plugged in for its air-temperature sensor, and on 1989-93 its pump contact runs the fuel pump as stock). BOOST = the boost driver on that wire, only on a 1989-93 car whose airflow meter comes out: it then runs the fuel pump relay (link the meter plug's pump-contact cavity to its signal cavity, set the Fuel pump pin to the boost output) |

**Protection:** D1 (and D2 where the VVT driver runs a coil) freewheel the PWM valve coils into their own +12 V feed, and D5 does the same for a boost valve on the add-on header, so the drivers don't absorb the turn-off energy. F4 fuses the add-on header's +12 V pin (1.1 A hold: a boost valve draws about 0.5 A).

**Switch inputs (R20-R22):** the A/C request and clutch switches close to ground (the stock ECU's tables: B+ open, under 2.5 V closed), so R21 and R22 pull them up to 12 V and the firmware reads both active low (fitted from motherboard rev 0.15 for 1989-95 and rev 0.11 for 1996-2005; on an earlier board fit them by hand, 4.7 kΩ 0603). R20, the vehicle speed pull-up, is not fitted: fit it only if your car's speed signal switches to ground or is open collector.

**Throttle position sensor (manual cars):** the 1989-93 manual cars have no throttle position sensor, only a two-contact switch. The ECU calculates fuel from the MAP sensor, so the car runs without one, but rusEFI then flags the throttle sensor as failed and drops closed-loop idle. A 0-5 V sensor fits on the stock wiring, as on rusEFI's Hellen NA6 and MRE boards: the switch plug has three wires, the idle contact (1N), ground (2D) and the full-throttle contact (2L), and a sensor needs 5 V, ground and a signal. **Board links:** fit R28 (0R 0805) to put the protected 5 V on 1N, and move the 0R from R29 to R30 so that 2L goes to the TPS input instead of AUX1. Until R28 is fitted, 1N is open: with the stock switch fitted, 5 V on 1N would be shorted to ground at every idle. **Sensor:** a Kia sensor with the same 3-pin Mazda plug (0K01118911 and the others in the self-order BOM) plugs into the stock plug, on a printed mount (Thingiverse 3414132, print in ASA); or Flyin' Miata's TPS upgrade kit. **Before fitting R28,** unplug the switch and check on your car which plug wire reaches 1N, 2L and 2D, and on the sensor which pins are the ends of its track (constant resistance between them at any throttle): those must meet 1N and 2D, and the third (the wiper) 2L. In TunerStudio, calibrate the throttle closed and wide open (a reversed sensor calibrates the same way). **Automatics** already have a sensor on 2M (with its 5 V on 2K): leave R28 and R30 off. Every part is in the self-order BOM.

**Throttle switch contact (R27, not fitted):** on the manual cars 2L is one of the throttle switch's contacts, which closes to ground. Fit the 4.7 kΩ pull-up to the protected 5 V only if you keep the stock switch and want the ECU to read it (on AUX1, through R29); never with a sensor on 2L.

**Sensor 5 V:** the harness's 5 V reference and the add-on header pin J5-14 come from the daughterboard's protected 5 V regulator (V5_EXT; it survives a short to the battery or to ground). The MAP sensor has its own supply (V5_SENS), so a damaged sensor wire doesn't take the MAP reading with it.

**Injectors (1989-93):** the stock harness has two injectors on each of 2U and 2V (about 1.8 A per wire). R38 and R39 are not fitted: one daughterboard driver works each wire (INJ1 on 2U, INJ2 on 2V), as on rusEFI's and Speeduino's boards for these cars, and rusEFI's batch mode opens each wire once per revolution. The INJ3 and INJ4 drivers switch with nothing connected. 1993 California cars have one wire per injector (Mazda's 1993 diagram: injector 3 on 2Y, injector 4 on 2Z) and need both links, or cylinders 3 and 4 get no fuel; a car rewired that way too: solder a 0R 0805 (or a wire) on R38 and R39; the firmware can then be set to sequential. **Never fit R39 on any other 1989-93 automatic: 2Z goes to the A/T control unit there.** D3/D4 (SMCJ30A, not fitted) are the paired wires' clamps for a rev 0.9 daughterboard, which does not fit this board.

**Tachometer (1989-95):** cavity 2I is the igniter's signal into the ECU; the igniter drives the tachometer itself. JP5 is left open and the firmware has no tach output on these years. Only after a coil-on-plug conversion with the igniter removed: fit JP5, set the tach output in TunerStudio, and join the two tach wires at the old igniter plug (R37 is the 12 V pull-up the tachometer then needs).

## Assembly
- The daughterboard (rev 0.13 on) is a castellated module: it lies flat on the board and its 80 edge half-holes are soldered to the lands JD1 / JD2, by reflow or with an iron ([INSTALL.md](../../../INSTALL.md#soldering-the-daughterboard-to-the-motherboard)). Solder it on before the harness header, so the lands are easy to reach.
- Fitted by hand (all in `fab/miata-ecu-motherboard-1989-95-rev0.27_for-YEARS_self_order_bom.csv`): the harness header (new: TE 174917-6, LCSC C592838, few in stock; or salvage one from a stock ECU), the wideband sensor connector, the add-on header, any jumper headers and their shunts, the MAP sensor, and any not-fitted option links. JLCPCB fits only the SMD parts and USB-C. USB-C has through-hole shell pegs: check in JLC's quote whether that needs Standard PCBA.
- The case needs cut-outs in its bottom edge for the wideband plug, the add-on header's plug, USB-C and the MAP hose.

## Still to verify
- The case geometry: hole centres and header 1A position, with calipers on a stock case.
- Your car's fan wiring: early cars switch the fan relay on 1R, later ones on 1L; both are driven (fan and spare outputs).
- LCSC stock for the harness header (C592838), the MAP sensor (C90152), J2 (C412098), J5 (C495200), the USB-C socket (C3020560) and the fuses F1 (C19078763) and F4 (C883150).
- Harness pins 1N and 2L on a 1989-93 car: with the throttle switch unplugged, which plug wire reaches each (the rusEFI sources give 1N = idle contact, 2D = ground, 2L = full-throttle contact). Do this before fitting R28.
- The TPS conversion on a manual car: the sensor and mount against your throttle body, and the sensor's output across the throttle travel (calibrate closed and wide open in TunerStudio).
