"""1989-1995 Miata (NA6 B6ZE 1.6 and NA8 BP 1.8) motherboard. Rev 0.12 merges the 1989-93 and 1994-95 boards: same
case, same header, and the few pins that differ are on 0R links that JLCPCB fits for the car's years (rev 0.19, see
LINKS) or on the two jumpers an owner may change (JUMPERS).

Stock case: the NA 48-pin case (same case for 1990-95). Outline and holes from the rusEFI
microRusEFI NA PnP board (fits this case) and the early Hellen NA6 board (same Mazda case
family). Harness header TE 174917-6: plug 1 = 1A-1V (22), plug 2 = 2A-2Z (26).
(rusEFI's 1990 / Hellen pages call the 26-pin plug "3A-3Z".)
"""
import math
import mb_common as C

NAME = 'miata_mb_8995'
TITLE = 'Miata ECU motherboard 1989-1995 (NA6 / NA8)'
W, H = 154.0, 161.5

# ---- outline: Mazda NA case, notched corners (all mm, origin top-left, y down)
# (kind, start, end, centre) arcs; concave notch arcs bulge into the board
OUTLINE = [
    ('L', (15.5, 0.0), (138.5, 0.0)),
    ('A', (138.5, 0.0), (141.5, 3.0), (138.5, 3.0)),
    ('L', (141.5, 3.0), (141.5, 3.5)),
    ('A', (141.5, 3.5), (147.5, 9.5), (147.5, 3.5)),
    ('L', (147.5, 9.5), (151.0, 9.5)),
    ('A', (151.0, 9.5), (154.0, 12.5), (151.0, 12.5)),
    ('L', (154.0, 12.5), (154.0, 146.0)),
    ('A', (154.0, 146.0), (151.0, 149.0), (151.0, 146.0)),
    ('L', (151.0, 149.0), (148.5, 149.0)),
    ('A', (148.5, 149.0), (142.5, 155.0), (148.5, 155.0)),
    ('L', (142.5, 155.0), (142.5, 159.0)),
    ('A', (142.5, 159.0), (140.0, 161.5), (140.0, 159.0)),
    ('L', (140.0, 161.5), (14.0, 161.5)),
    ('A', (14.0, 161.5), (11.5, 159.0), (14.0, 159.0)),
    ('L', (11.5, 159.0), (11.5, 155.0)),
    ('A', (11.5, 155.0), (5.5, 149.0), (5.5, 155.0)),
    ('L', (5.5, 149.0), (3.0, 149.0)),
    ('A', (3.0, 149.0), (0.0, 146.0), (3.0, 146.0)),
    ('L', (0.0, 146.0), (0.0, 12.5)),
    ('A', (0.0, 12.5), (3.0, 9.5), (3.0, 12.5)),
    ('L', (3.0, 9.5), (6.5, 9.5)),
    ('A', (6.5, 9.5), (12.5, 3.5), (6.5, 3.5)),
    ('L', (12.5, 3.5), (12.5, 3.0)),
    ('A', (12.5, 3.0), (15.5, 0.0), (15.5, 3.0)),
]

# case bosses, M4. J27-J32 are the microRusEFI NA PnP names.
CASE_HOLES = {
    'H1': (17.0, 7.3),     # J27, recessed boss: stack 3 M4 washers under the board
    'H2': (137.0, 7.3),    # J28
    'H3': (4.0, 84.0),     # J29
    'H4': (150.0, 84.0),   # J30
    'H5': (4.0, 143.0),    # J31
    'H6': (150.0, 143.0),  # J32
}

# the stock board's own holes: 5.5 mm, 5.0 mm at the recessed boss (research/stock_ecu_hole_patterns.md)
HOLE_FP = {'H1': 'ecu_mb:MountingHole_M4_5.0mm_Pad7'}
HOLE_FP_OTHER = 'ecu_mb:MountingHole_M4_5.5mm_Pad7'
HOLES_TEXT = 'All holes are plated with a 7 mm pad and tied to GND, for M4 screws: 5.5 mm, and 5.0 mm at H1, as on the stock board.'

CASE_NOTE = ('Stock NA case (same for 1990-95). Outline and holes come from the rusEFI microRusEFI NA plug-and-play '
             'board, which fits this case, measured against its known 48-pin header footprint, and from the early Hellen '
             'NA6 KiCad board (rev a/b), which uses the same Mazda case outline. H1 is a recessed boss: stack 3 M4 washers under the board.')
HEADER_DESC = ('TE **174917-6**, 48 pins: plug 1 = 1A-1V (22 pins), plug 2 = 2A-2Z (26 pins); rusEFI\'s 1990 page calls the '
               'second plug 3A-3Z. New from distributors or LCSC (C592838, few in stock), or desolder one from a stock ECU. Distributors '
               'describe it with two different pitches: check a listing against the footprint. Fitted by hand.')
CHANGES = [C.J5_EDGE.format(rev='0.27'),
           'Rev 0.26: **the harness header\'s holes are 1.3 mm with 1.8 mm pads, as on the other boards,** where they were 1.1 mm with 1.5 mm; TE asks for 1.35 mm. The pins stand where they did. The bigger pads left too little room for the tracks between them, so every track is new (scripts/mb_rev26.sh, with v3ai/router). Same circuit, parts and places; it goes with daughterboard rev 0.15 or 0.16.',
           'Rev 0.25: **the case holes are 5.5 mm (H1, the recessed one, 5.0 mm), as on the stock board,** where they were 4.5 mm. The same six places, which photographs of stock boards confirm within about 0.7 mm. No track, part or connector changed.',
           "Rev 0.24: **the wideband plug J2 takes AEM's X-Series sensor harness (30-3427) again:** a JST PUD side-entry header (S08B-PUDSS-1, two rows of four at 2.0 mm) in AEM's pin order, where rev 0.21 to 0.23 had a Micro-Fit 2x4 for Innovate's LSU 4.9 cable. Innovate's cable has no wire for the sensor's trim resistor, which this wideband controller reads, and its pins 5 to 8 were not as guessed; AEM's harness is sold ready-made with all six wires, and AEM publishes its pins and wire colours. They are printed beside the header: 1 green (trim resistor), 2 white (heater -), 3 orange (common), 5 red (pump), 6 black (sense), 8 brown (heater +); 4 and 7 are empty. The header stands where the Micro-Fit stood, its middle 45 mm from the board's left edge; its body is 10 mm wide. **Not checked on hardware:** AEM does not say that its pin numbers are JST's, and no harness has been plugged in, so compare the wire colours with the print before the first use. JST rates the contacts at 3 A; the heater fuse F1 is unchanged (5 A hold). **Every track is new again:** all tracks and vias were taken off and the board was routed from nothing (scripts/mb_rev24.sh), nothing placed by hand, with the injector outputs routed first after the supply and the heater; every via in an injector's path has a second one beside it. Same circuit and parts otherwise, same daughterboard (rev 0.15).",
           "Rev 0.23: **the wideband heater fuse F1 holds 5 A** (LUTE 2920L500/30GR: 5 A hold, 10 A trip, 30 V), where it held 3 A (2920L300/30GR). The 3 A part holds only about 2 A at 60 °C, less than a cold heater draws early in its warm-up, and other LSU controllers fuse the heater at 5 to 10 A. Same 2920 size and place, same tracks and circuit, same daughterboard (rev 0.15).", "Rev 0.22: **the resistors and diodes beside the daughterboard's solder lands moved at least 9 mm away from them** (D1-D4, R20-R22, R27, R29, R30, R1 and R6; they were 0.6 to 3.1 mm away), so a soldering iron reaches every castellation. The diodes, R28, R29 and R30 are one row, centred on the board, under the harness connector; the pull-ups are a block left of J5, level with its middle, and R1 / R6 stand right of it. **J5 is turned 180 degrees and its pin numbers changed:** the latch faces the daughterboard, every signal stays at the same place on the board, and the signal of pin n is now on pin 21 - n. Every track is new again (scripts/mb_rev22.sh). Same parts, same nets, same daughterboard (rev 0.15).",
           "Rev 0.21, for daughterboard rev 0.15 (a rev 0.14 module does not fit: D5 is in its way). **Every track is new:** the board was routed from nothing (scripts/mb_rev21.sh, with v3ai/router), where earlier revisions patched older routing; less signal track, fewer signal vias, and the battery feed 1.2 mm wide with two or three vias at every layer change. **J5's connector and pin numbers changed:** it is a vertical Molex Micro-Fit 3.0 2x10 (43045-2012) above the USB-C, for 20-24 AWG wire, where it was a 2.54 mm ribbon-cable header; its names are printed above and below it. **J2's connector and pins changed:** it is a right-angle Micro-Fit 3.0 2x4 (43045-0802) meant for Innovate's LSU 4.9 cable instead of AEM's harness. Innovate publishes no pinout, so the pin order is a guess (the Bosch plug's own), printed on the board as one: meter the cable first. The MAP sensor is back on the right with its barb at the bottom edge and C1-C3 above its leads. D5, the boost valve's diode, stands in a notch in the daughterboard's right edge, so a module turned round cannot lie on its lands. F1, F4, R35 and R36 moved to make room. Same circuit and parts otherwise.",
           "Rev 0.20: the bottom edge carries, left to right, the wideband plug J2, the MAP sensor U2, USB-C J4 and the add-on header J5. U2 is turned so its barb points straight at the edge (47.4 mm from the board's left edge, its tip at the edge), with C1-C3 beside its leads. J5 is a right-angle 2x10 box header (On Shore 302-R201 type) whose shroud face is on the board edge, centred 112.6 mm from the left edge, so the ribbon plug goes in from outside the case; same pads and pin order (pin 1 at the right, odd pins the row nearer the daughterboard), and its pin names stand above it in two bands (the even pins' names next to it, the odd pins' above those). The heater fuse F1 moved right of J2, J2's wire-colour legend above J2, and R35 / R36 to the right of J5. Because nearly everything along the bottom edge moved, the copper below the daughterboard was cleared and routed afresh (scripts/mb_rev20.sh), with the ground stitching vias put back where they fit; the supply tracks keep their widths.",
           'Rev 0.19: no silkscreen lies on a pad, on a part or on other silkscreen any more (scripts/silk_clean.py, which now runs at every change and fails the build on any overlap): references that sat under their part or on a pad moved beside it; the 48 pads of the harness header no longer carry silkscreen, and its maker\'s captions ("48 PIN CONNECTOR", "174917-6") are gone; the daughterboard\'s land rows are labelled JD1 / JD2 (they read J1 / J2, the names of the harness header and the wideband plug), and the DAUGHTERBOARD text the module covers is gone; the MAP sensor\'s hint is one line, "MPX5700AP marking up", beside the sensor instead of under its body. JP6 ships on AFM for 1989-93 as for 1994-95: the firmware reads the stock air-temperature sensor in the airflow meter by default, the meter stays plugged in and its fuel-pump contact runs the pump through the stock circuit opening relay, so the pump output is on 2T every year. JP6 on BOOST is only for a 1989-93 car whose airflow meter is taken out (INSTALL.md). The year jumpers JP1-JP4 are gone: the pins that differ between 1989-93 and 1994-95 are on the 0R 0805 links R38-R42 where the headers were, each named on the silkscreen with its years (INJ3 94-95, INJ4 94-95, FAN2 90-93, FAN2 94-95, 2R 94-95), and JLCPCB fits them for the car: the board is assembled in two versions, each with its own BOM and CPL (fab/..._for-1989-93_ / _for-1994-95_), from one PCB. Nothing to set by hand for the car\'s years; a link can still be added or taken off with an iron. PAIR (injectors 3 / 4 in parallel with 1 / 2, only for a rev 0.9 daughterboard) is gone. JP5 (tach after a coil-on-plug conversion) and JP6 (airflow meter or BOOST) stay headers: they are owner\'s choices. The copper that led only to the old headers\' INJ1 / INJ2 pins is gone and the links are joined at their nets\' own widths (scripts/mb_links.sh). Same pinout.', "Rev 0.18: J5's pin names are on both sides of the header, each next to its own row: the odd pins' names above it (the row nearer the daughterboard), the even pins' below it, all outside the shroud, so they stay readable with the ribbon cable's plug fitted. Pin numbers 1 / 2 and 19 / 20 at the shroud's ends replace the pin-1 triangle. To make room, the flex-fuel input's pull-up R35 and the nitrous input's pull-down R36 moved to the free board left of J5, and the tracks round them and under the names were joined again, with no via under a name (scripts/j5_mb.sh); J5's reference moved below the pin numbers. Same parts, nets and pinout.", "Rev 0.17: the add-on header J5's pins are named on the silkscreen below the header, where they stay readable with the ribbon cable's plug fitted: the even pins (the row nearer the board edge) in the band next to the header, the odd pins below them (scripts/j5_labels.py). Five ground stitching vias under the names moved sideways and U4's reference moved to its right; same copper otherwise, same parts and pinout.", "Rev 0.16, for daughterboard rev 0.13, the castellated module: JD1 / JD2 are rows of 40 SMD lands (1.5 x 3.0 mm, 1.2 mm under the module and 1.8 mm beyond its edge) instead of 1x40 sockets, and the standoff holes HD1-HD4 are gone. The module is soldered flat to the lands, so nothing may sit under it: the freewheel diodes D1 / D2 and the injector clamps D3 / D4 above JD1, the TPS links R29 / R30 beside them, the pull-ups R20-R22 and R27 below JD2. The tracks that met the sockets on the bottom copper now reach the lands through vias beside them. The copper near the lands and the moved parts is ripped and joined again at the board's own rules (scripts/castellate_mb.sh); the wideband heater's return (1.0 mm) takes a new way to JD2, and the board's smallest via is 0.5 mm (0.3 mm hole) where a 0.6 mm one does not fit. The clamps' tab pours stay behind no longer (the clamps are not fitted with a rev 0.10 or later daughterboard; the ground pour takes their place), and the board's title moves up 2.5 mm, clear of them. Same nets and pinout; the earlier, socketed daughterboards do not fit.",
           "Rev 0.15: R21 / R22 fitted (4.7 kΩ to 12 V, C23162): the A/C request and clutch switches close to ground, and the firmware reads them active low. For daughterboard rev 0.12 (STM32F405, TJA1042 CAN transceivers); any daughterboard from rev 0.10 fits.",
           "Rev 0.14: no via in or against any SMD pad (they moved beside their pads); JP6 ships on BOOST for 1989-93, where the firmware runs the fuel pump relay on 2O (the airflow meter's plug takes the GM air-temperature sensor that ships with every board).",
           "2026-11-15, no change to the board: on 1989-93 cars JP1 and JP2 now carry no shunt, so each of the two injector wires has one driver (INJ1, INJ2), as on rusEFI's and Speeduino's boards for these cars. Before, both sat on PAIR and two drivers shared each wire. The firmware is unchanged (batch firing).",
           "Rev 0.13: the wideband sensor connector J2 is now a JST PUD side-entry header (S08B-PUDSS-1, two rows of four at 2.0 mm) instead of rev 0.12's Molex Micro-Fit 2x4. AEM's instructions for the X-Series gauge name the harness's replacement terminal, JST SPUD-001T-P0.5, which is the contact of JST's PUD series (plug housing PUDP-08V-S): a Micro-Fit header would not have taken the plug. The wire colour of each pin is printed beside the connector, to check a harness against by eye. The board is routed again; nothing else changed.",
           "Rev 0.12: one board for 1989-93 and 1994-95 (same case and header); the pins that differ are on jumpers JP1-JP6, set for the car (table below). Rev 0.12 is for daughterboard rev 0.10 (a rev 0.9 daughterboard fits too, without the new functions). The wideband sensor connector J2 is a Molex Micro-Fit 2x4 for the off-the-shelf AEM X-Series sensor harness (30-3427) instead of the 2x3 for a hand-made lead; that plug family was a guess, and wrong: corrected in rev 0.13. The separate air-temperature connector J3 and its jumper are gone: the stock sensor's harness wire goes straight to the air-temperature input. The add-on header J5 is a 2x10 box header for a ribbon cable and gains the flex-fuel input (4.7k pull-up to 5 V, R35), the nitrous arming input (10k pull-down, R36) and the CAN bus; a boost valve on it has its own freewheel diode (D5), and its +12 V fuse F4 holds 1.1 A instead of 0.5 A. The tach output only reaches cavity 2I through JP5, left open: 2I is the igniter's signal into the ECU. D3/D4 are not fitted with a rev 0.10 daughterboard, which clamps each injector driver itself. Sequential injection on 1989-93 is now two jumpers (JP1/JP2 to SEQ), not solder links.",
           "Rev 0.11, for daughterboard rev 0.9: the throttle position sensor conversion uses the stock throttle switch plug, as rusEFI's Hellen NA6 and MRE boards do, instead of rev 0.10's separate lead: J6 is gone. Harness pin 1N (the manual cars' idle contact) is no longer wired straight to the sensor 5 V: it goes through R28 (0R, not fitted), so a car with the stock switch no longer shorts the 5 V to ground at every idle (rev 0.10 and earlier did, if 1N is the idle contact as the rusEFI sources say). Pin 2L goes through R29 (0R, fitted) to the spare analog AUX1 as before, or through R30 (0R, not fitted) to the TPS input. For a sensor on the stock plug: fit R28, move R29 to R30. The links are hand-routed into the rev 0.9 copper; nothing else moved.", "Rev 0.10 (replaced by 0.11): J6, a 4-pin connector for a separate TPS lead.", "Rev 0.9, for daughterboard rev 0.9: the daughterboard sits 16 mm lower, centred on the board (42 mm from the top, as up to rev 0.7), with its J1 on its top edge again: JD1 and the upper standoffs HD1/HD2 are back at their rev 0.7 places, JD2, the lower standoffs HD3/HD4, the AUX header J5 (with F4 beside it) and the parts placed against JD2 (CAN termination R1/R6, pull-up options) are 16 mm lower, and the board is routed again. Not compatible with a rev 0.8 daughterboard.", "Rev 0.8, for daughterboard rev 0.8: the harness's sensor 5 V (1N, 2K) and the AUX header pin J5-14 now come from the daughterboard's protected 5 V (V5_EXT, JD1 pin 13, which was a ground pin): a sensor 5 V wire shorted to the battery no longer back-feeds the MAP sensor and the ECU's own 5 V. The MAP sensor keeps its own supply (V5_SENS). The daughterboard outline on the silkscreen is 16 mm taller (125 x 76 mm): its new strip of output drivers overhangs the free area above JD1. D3/D4 (the batch injector clamps) are now SMCJ30A (33.3-36.8 V breakdown) instead of SMCJ40A: the new daughterboard drivers clamp at 40 V minimum, so a 40 V TVS could leave the turn-off energy in a driver; at 30 V the TVS always clamps first. Not-fitted option R27: 4.7k pull-up from the protected 5 V for the manual cars' TPS idle switch on 2L.",
           "Rev 0.7: LSU heater fuse F1 is a 3 A hold PTC (LUTE 2920L300/30GR, 30 V, 2920 size) instead of the 2 A 1812 part. A cold LSU 4.9 heater draws 1.6-2.3 A rms at the start of the wideband's warm-up, more than the old fuse holds once warm, so it could trip and the controller time out. No 1812 PTC holds 3 A above 8 V.",
           'Rev 0.6: freewheel diode D1 on the idle valve and D2 on the purge solenoid (2X) to its +12 V feed (the PWM turn-off energy no longer goes into the daughterboard driver); F4 resettable fuse on the AUX +12 V pin J5-15; not-fitted 12 V pull-up options R20-R22 for the VSS / A/C / clutch inputs. INJ1+INJ4 drive 2U and INJ2+INJ3 drive 2V in parallel (R23/R24), with an SMCJ40A clamp per wire (D3/D4), so no driver carries two injectors; 2Y/2Z are only reached through the not-fitted sequential-conversion links R25/R26.',
           'Rev 0.5: IAT source is now a removable jumper (JP1, 1x3 2.54 mm header + shunt) instead of the R4 / R5 0R links: shunt on EXT (default) reads the IAT connector J3, on STOCK the stock harness sensor; labelled on the silkscreen.',
           'Rev 0.4: MAP sensor is now the MPX5700AP (absolute, case 867B, one barb; LCSC C90152) instead of the MPX5700DP: new footprint with the real lozenge body and offset barb, holes on the NXP 23.11 mm spacing with 3.3 mm M3 clearance drills.',
           'Rev 0.3: sensor 5 V now on both 1N (NA6, per the Hellen NA6 map) and 2K; spare low side on 1R (the early cars\' '
           'BLK/GRN fan-relay wire); 2S left open (it is only used on 94-95).',
           'Rev 0.2: wideband controller moved to the daughterboard; J5 centred; MAP sensor rotated 90 deg clockwise; LSU '
           'connector 6 mm right; SWD header removed; heater fuse now 30 V rated.']
VERIFY = ['The case geometry: hole centres and header 1A position, with calipers on a stock case.',
          'Your car\'s fan wiring: early cars switch the fan relay on 1R, later ones on 1L; both are driven (fan and spare outputs).',
          'LCSC stock for the harness header (C592838), the MAP sensor (C90152), J2 (C412098), J5 (C495200), the USB-C socket '
          '(C3020560) and the fuses F1 (C19078763) and F4 (C883150).',
          'Harness pins 1N and 2L on a 1989-93 car: with the throttle switch unplugged, which plug wire reaches each (the '
          'rusEFI sources give 1N = idle contact, 2D = ground, 2L = full-throttle contact). Do this before fitting R28.',
          'The TPS conversion on a manual car: the sensor and mount against your throttle body, and the sensor\'s output '
          'across the throttle travel (calibrate closed and wide open in TunerStudio).']
HDR_1A = (39.7, 18.13)        # pad 1A of the 174917 (lower row); header centred on the board
DAUGHTER = (14.5, 42.0)       # daughterboard top-left corner on this board

# ---- stock harness -> daughterboard signal map (Mazda pin names)
HARNESS = {
    # plug 1, 22 pins
    '1A': '',            # constant +12 V (memory): not used, the ECU runs off the main relay
    '1B': 'VBAT_IN',     # main relay output: ECU power
    '1C': 'VIGN_IN',     # starter (START) signal: battery only while cranking. Not ignition-on: the firmware doesn't use it as ignition sense
    '1D': '',            # diagnosis / data link
    '1E': 'OUT_CEL',
    '1F': '',
    '1G': 'OUT_IGN1',    # igniter 1&4 (wasted spark) / COP 1
    '1H': 'OUT_IGN2',    # igniter 2&3 (wasted spark) / COP 2
    '1I': '',
    '1J': 'OUT_AC',      # A/C relay
    '1K': '',
    '1L': 'OUT_FAN',     # radiator fan relay
    '1M': 'IN_SW1',      # vehicle speed sensor
    '1N': 'HARN_1N',     # manual cars: the stock throttle switch's idle contact (closes to ground at idle). 5 V only through R28 (not fitted), for a 0-5 V sensor on the stock plug
    '1O': '',            # brake light switch
    '1P': '',            # power steering switch
    '1Q': 'IN_SW2',      # A/C switch
    '1R': 'HARN_1R',     # A/C extra cooling fan relay (BLK/GRN) on 1990-91: second fan output through link R40 (fitted on the 1989-93 version)
    '1S': '',
    '1T': '',
    '1U': '',
    '1V': 'IN_SW3',      # clutch switch
    # plug 2, 26 pins (rusEFI "3x")
    '2A': 'GND', '2B': 'GND',   # power ground
    '2C': 'GND', '2D': 'GND',   # signal ground
    '2E': 'IN_HALL1',    # CAS crank (SGT, open collector)
    '2F': 'GND',         # AFM ground
    '2G': 'IN_HALL2',    # CAS cam (SGC)
    '2H': '',
    '2I': 'HARN_2I',     # stock: the igniter's signal INTO the ECU (the igniter drives the tachometer itself). JP5 open.
                         # Coil-on-plug without the igniter: JP5 fitted, the ECU drives the tachometer through this wire
    '2J': '',
    '2K': 'V5_EXT',      # 5 V sensor reference (protected harness 5 V)
    '2L': 'HARN_2L',     # manual cars: the throttle switch's other contact. R29 (fitted) to the spare analog AUX1, or R30 (not fitted) to the TPS input after a sensor conversion
    '2M': 'IN_TPS',      # throttle position sensor: 1994-95, and 1989-93 automatics (a 1989-93 manual car's converted sensor comes in on 2L through R30)
    '2N': 'IN_AUX2',     # stock narrowband O2
    '2O': 'HARN_2O',     # airflow meter signal. JP6: AFM = the spare analog input (every year; the meter stays plugged in for its air-temperature sensor), BOOST = the fuel pump relay on a 1989-93 car whose meter comes out (linked to the pump contact in the meter plug)
    '2P': 'IN_IAT',      # air temperature sensor in the airflow meter
    '2Q': 'IN_CLT',
    '2R': 'HARN_2R',     # 1994-95: pressure regulator control solenoid, through link R42 (fitted on the 1994-95 version). Not connected on 1989-93
    '2S': 'HARN_2S',     # 1994-95: condenser fan relay, second fan output through link R41 (fitted on the 1994-95 version)
    '2T': 'OUT_FP',      # fuel pump relay
    '2U': 'OUT_INJ1',    # 1989-93: two injectors on this wire, one driver. 1994-95: injector 1
    '2V': 'OUT_INJ2',    # 1989-93: the other two injectors, one driver. 1994-95: injector 2
    '2W': 'OUT_IACV',
    '2X': 'OUT_VVT',     # purge solenoid (VVT driver reused, set as purge / generic PWM)
    '2Y': 'HARN_2Y',     # 1994-95: injector 3, through link R38 (fitted on the 1994-95 version). 1989-93: empty until the car has one wire per injector
    '2Z': 'HARN_2Z',     # 1994-95: injector 4, through link R39 (fitted on the 1994-95 version). 1989-93: A/T control unit on automatics, never fit R39 there
}


# Year links (rev 0.19): 0R 0805 links JLCPCB fits for the car's years, so the board comes set for its car. Two
# assembly versions of the one PCB (1989-93 / 1994-95: two JLC BOMs from mb_export.py). Up to rev 0.18 these were the
# headers JP1-JP4; their PAIR position (injectors 3 / 4 in parallel with 1 / 2) was only for a rev 0.9 daughterboard,
# which does not fit a castellated motherboard, and is gone.
# (ref, {pad: net}, silkscreen name, years it is fitted, description)
LINKS = [
    ('R38', {1: 'OUT_INJ3', 2: 'HARN_2Y'}, 'INJ3 94-95', ('1994-95',),
     'Injector 3 on its own wire 2Y (was JP1 on SEQ). Fitted on 1994-95. 1989-93: not fitted (the stock harness has '
     'two injectors on each of 2U and 2V, one driver each); fit it by hand only for a 1989-93 car rewired with one '
     'wire per injector'),
    ('R39', {1: 'OUT_INJ4', 2: 'HARN_2Z'}, 'INJ4 94-95', ('1994-95',),
     'Injector 4 on its own wire 2Z (was JP2 on SEQ). Fitted on 1994-95. 1989-93: not fitted; NEVER on a 1989-93 '
     'automatic, where 2Z is the A/T control unit'),
    ('R40', {1: 'OUT_LS7', 2: 'HARN_1R'}, 'FAN2 90-93', ('1989-93',),
     'Second fan relay output on 1R, the 1990-91 A/C fan (was JP3 on 90-93). Fitted on 1989-93'),
    ('R41', {1: 'OUT_LS7', 2: 'HARN_2S'}, 'FAN2 94-95', ('1994-95',),
     'Second fan relay output on 2S, the condenser fan (was JP3 on 94-95). Fitted on 1994-95'),
    ('R42', {1: 'OUT_ALT', 2: 'HARN_2R'}, '2R 94-95', ('1994-95',),
     'Pressure regulator control solenoid on 2R (was JP4). Fitted on 1994-95'),
]
YEARS = ('1989-93', '1994-95')
LINK_LCSC = 'C17477'     # 0R 0805, UNI-ROYAL 0805W8F0000T5E (JLC basic)

# Jumpers an owner may change (2.54 mm headers with shunts, fitted by hand). (ref, pins, nets, silkscreen name,
# {pin: position label}, description)
JUMPERS = [
    ('JP5', 2, {1: 'OUT_TACH', 2: 'HARN_2I'}, 'TACH COP', {},
     'Leave OPEN with the stock igniter: it drives the tachometer and sends its signal to the ECU on 2I. Fit only '
     'after a coil-on-plug conversion with the igniter removed: the ECU then drives the tachometer through 2I (R37 '
     'is its 12 V pull-up; join the two tach wires at the old igniter plug)'),
    ('JP6', 3, {1: 'IN_AUX3', 2: 'HARN_2O', 3: 'OUT_BOOST'}, '2O', {1: 'AFM', 3: 'BOOST'},
     'Airflow meter signal wire 2O: AFM = to the spare analog input (every year: the meter stays plugged in for its '
     'air-temperature sensor, and on 1989-93 its pump contact runs the fuel pump as stock). BOOST = the boost driver '
     'on that wire, only on a 1989-93 car whose airflow meter comes out: it then runs the fuel pump relay (link the '
     'meter plug\'s pump-contact cavity to its signal cavity, set the Fuel pump pin to the boost output)'),
]


# Where the shunts sit for each range of years (pin pairs; a jumper not named is left open). Used by the checking
# tools (mb_y8993.py / mb_y9495.py) and the README.
# 1989-93 since 2026-11-15: no shunt on JP1 / JP2 (one driver per two-injector wire, as on rusEFI's and Speeduino's
# boards for these cars); before that both sat on PAIR.
# 1989-93 rev 0.14 to 0.18: JP6 on BOOST (the meter was replaced by a GM air-temperature sensor). Since rev 0.19 the
# meter stays plugged in for the car's own air-temperature sensor, its pump contact runs the pump as stock, and JP6
# sits on AFM on every year. Rev 0.19: JP1-JP4 are the fitted links R38-R42 (LINKS).
SHUNTS = {'1989-93': {'JP6': (1, 2)}, '1994-95': {'JP6': (1, 2)}}


def variant_parts(year):
    """The parts as JLCPCB assembles the board for one range of years (one of its two assembly versions): the year
    links (LINKS) for those years carry their LCSC number, the others are not fitted (self-order BOM, optional)."""
    out = []
    for p in build_parts():
        link = next((k for k in LINKS if k[0] == p['ref']), None)
        if link:
            fit = year in link[3]
            p = dict(p, lcsc=LINK_LCSC if fit else '', desc=('' if fit else 'NOT FITTED: ') + link[4])
        out.append(p)
    return out


def year_parts(year):
    """The board as one range of years is fitted, for the simulation and checking tools: the assembly version for
    those years (variant_parts), with each jumper replaced by 0R links, one per shunt position ("R_JP6A" = pins 1-2,
    "R_JP6B" = 2-3, "R_JP5" for a two-pin jumper; the R makes the tools treat them as the links they are), fitted where
    that year's shunt sits and not fitted elsewhere. The tools already follow fitted 0R links between nets."""
    out = []
    for p in [dict(q, pads=dict(q['pads'])) for q in variant_parts(year)]:
        j = next((j for j in JUMPERS if j[0] == p['ref']), None)
        if j is None:
            out.append(p)
            continue
        ref, n, pads = j[0], j[1], j[2]
        pos = SHUNTS[year].get(ref)
        for k, (a, b_) in enumerate([(1, 2)] if n == 2 else [(1, 2), (2, 3)]):
            fit = pos == (a, b_)
            out.append(dict(ref='R_' + ref + ('' if n == 2 else 'AB'[k]), value='0R', fp=p['fp'], lcsc='C5305' if fit else '',
                            pads={'1': pads[a], '2': pads[b_]},
                            desc=('' if fit else 'NOT FITTED: ') + f'{ref} shunt on pins {a}-{b_} ({j[3]}), as fitted for {year}'))
    return out


def build_parts(harness=None, idle_pullup=True, tps_links=True):
    C.parts.clear()
    C.add('J1', 'TE 174917-6', 'ecu_mb:TE_174917-6_48P', '', harness or HARNESS,
          'Stock harness header, 48 pins (22 + 26). Hand-solder')
    for ref in CASE_HOLES:
        C.add(ref, 'M4', HOLE_FP.get(ref, HOLE_FP_OTHER), '', {1: 'GND'}, 'Case mounting boss, M4 x 10')
    C.common_parts()
    # idle valve 2W and purge solenoid 2X: both fed from the main relay
    C.protection_parts('VBAT_IN', 'VBAT_IN')
    for ref, n, pads, name, labels, desc in JUMPERS:
        C.add(ref, name, f'Connector_PinHeader_2.54mm:PinHeader_1x0{n}_P2.54mm_Vertical', 'C49257' if n == 3 else '',
              pads, desc + '. Shunt: 2.54 mm jumper cap (LCSC C5305), fitted by hand')
        C.SILK[ref] = (name, labels)
    # year links: fitted by JLCPCB in the assembly version for their years (variant_parts); in this base list, none
    for ref, pads, name, years, desc in LINKS:
        C.add(ref, '0R', 'Resistor_SMD:R_0805_2012Metric', '', pads,
              f'Year link ({name} on the silkscreen), fitted by JLCPCB on the {" / ".join(years)} boards. {desc}')
    # 1989-93 stock harness: two injectors on each of 2U and 2V. A TVS per wire takes their turn-off energy (about
    # 37.5 V at 1.8 A, below the VND7NV04 drivers' 40 V minimum clamp)
    # Rev 0.12: not fitted. A rev 0.10 daughterboard clamps each injector itself (diode + TVS to the battery input, about
    # 32 V), below these parts' 33.3 V minimum: they take nothing (firmware/tools/sim_inj_clamp.py). Fit them (SMCJ30A,
    # LCSC C224048) only to run this board with a rev 0.9 daughterboard on a 1989-93 car.
    for ref, net, pin in (('D3', 'OUT_INJ1', '2U'), ('D4', 'OUT_INJ2', '2V')):
        C.add(ref, 'SMCJ30A', 'Diode_SMD:D_SMC', '', {1: net, 2: 'GND'},
              f'NOT FITTED with a rev 0.10 or later daughterboard, which clamps the injectors itself. With a rev 0.9 daughterboard '
              f'on a 1989-93 car: fit (SMCJ30A, SMC, LCSC C224048), clamp for the two injectors on {pin}')
    C.add('R37', '1k', 'Resistor_SMD:R_2512_6332Metric', '', {1: 'VBAT_IN', 2: 'OUT_TACH'},
          'Tachometer pull-up to 12 V for the coil-on-plug case (JP5 fitted): the stock tachometer needs it once the '
          'igniter is gone. 2512, 1 W (0.2 W at 14.4 V)')
    if idle_pullup:
        # 1989-93 2L: the manual cars' throttle switch contact closes to ground and has no pull-up of its own
        C.add('R27', '4.7k', 'Resistor_SMD:R_0603_1608Metric', '', {1: 'V5_EXT', 2: 'IN_AUX1'},
              'NOT FITTED: 5 V pull-up for the stock throttle switch contact on 2L (manual cars, R29 fitted). Fit (4.7k '
              '0603, LCSC C23162; 1.1 mA with the switch closed) to read the stock switch; never with a sensor on 2L')
    if tps_links:
        # rev 0.11: 1989-93 manual cars have a two-contact throttle switch, not a throttle position sensor. Its plug
        # has three wires: idle contact (1N), signal ground (2D) and the other contact (2L). Like rusEFI's Hellen NA6
        # and MRE boards, a 0-5 V sensor plugs into that stock plug: R28 puts the protected 5 V on 1N, and R30 (in
        # place of R29) takes 2L to the TPS input. Until then 1N is left open: with the stock switch fitted, 5 V on 1N
        # would be shorted to ground at every idle (rev 0.10 and earlier wired 1N straight to the sensor 5 V).
        r0805 = 'Resistor_SMD:R_0805_2012Metric'
        C.add('R28', '0R', r0805, '', {1: 'HARN_1N', 2: 'V5_EXT'},
              'NOT FITTED: TPS conversion only (manual cars): protected 5 V to 1N for a 0-5 V sensor on the stock plug. '
              'Never with the stock throttle switch: it shorts 1N to ground at idle')
        C.add('R29', '0R', r0805, 'C17477', {1: 'HARN_2L', 2: 'IN_AUX1'},
              'Stock: 2L to the spare analog input AUX1 (remove for a TPS conversion)')
        C.add('R30', '0R', r0805, '', {1: 'HARN_2L', 2: 'IN_TPS'},
              'NOT FITTED: TPS conversion only (manual cars): 2L to the TPS input, in place of R29. '
              'Never on an automatic: its sensor is on 2M')
    return C.parts


def placement():
    dx, dy = DAUGHTER
    P = {'J1': (HDR_1A[0], HDR_1A[1], 0)}
    P.update({k: (x, y, 0) for k, (x, y) in CASE_HOLES.items()})
    # daughterboard sockets: pin 1 under daughter J1/J2 pin 1, pins run +x -> rotate -90. Rev 0.9: the daughterboard
    # (125 x 76 mm) has J1 on its top edge and J2 on its bottom edge again, so JD2 and the lower standoffs sit 16 mm
    # lower than in rev 0.7 and the board is centred top to bottom
    import placement as dpl
    P['JD1'] = (dx + 13.0, dy + dpl.J1_Y, 90)
    P['JD2'] = (dx + 13.0, dy + dpl.J2_Y, 90)
    # (no standoffs from daughterboard rev 0.13: the castellated module is soldered to JD1 / JD2)
    # CAN termination, left of the MAP sensor (rev 0.22)
    P['R1'] = (102.9, 130.0, 0)
    P['R6'] = (102.9, 133.0, 180)
    # bottom edge, left to right: LSU, IAT, USB-C, MAP. Connector mouths at the edge.
    # JST PUD 2x4 (rev 0.24 / 0.20 / 0.21, scripts/mb_rev24.py): circuit 1 at the given point, 1/2 the left column,
    # the odd row away from the edge; the body's middle is 3 mm right of circuit 1, its mating face on the board edge
    # rev 0.27 (scripts/mb_rev27.py): J2, F1 and F4 6 mm further left, and the add-on header J5 between J2 and USB-C: JST PUD
    # 2x10, the same way round and the same distance from the edge
    P['J2'] = (36.0, 149.4, 0)
    P['J5'] = (50.72, 149.4, 0)
    P['F1'] = (39.0, 141.5, 180)       # lies flat above J2
    P['J4'] = (80.0, 157.6, 0)
    P['R2'] = (73.5, 151.0, 90)
    P['R3'] = (86.5, 151.0, 90)
    P['U4'] = (80.0, 149.0, 0)
    # MAP: right of the USB-C, barb pointing straight at the bottom edge, its filter caps in a row above its leads
    P['U2'] = (118.88, 146.0, 180)
    CAPS_X = 118.88                    # the middle of U2's six leads
    P['C3'] = (CAPS_X - 2.54, 125.89, 90)
    P['C1'] = (CAPS_X, 125.89, 90)
    P['C2'] = (CAPS_X + 2.54, 125.89, 90)
    C.protection_place(P)
    # 1989-93 injector clamps (D3 / D4, below): above JD1 by its injector pins (under the daughterboard up to rev 0.15)
    # year / option jumpers in the margins beside the daughterboard, where they can be reached with it fitted (the
    # band between the harness header and the daughterboard is the router's bus: nothing through-hole goes there)
    # (clear of the case bosses H3 / H4 at y = 84: their 7 mm pads reach y = 80.5)
    for ref, x, y in (('JP5', 6.5, 63.0), ('JP6', 147.5, 46.0)):
        if ref in C.SILK:
            P[ref] = (x, y, 0)
    # rev 0.19: the year links R38-R42 where the year headers JP1-JP4 were (scripts/mb_links.py)
    for ref, x, y in (('R38', 147.5, 60.8), ('R39', 147.5, 71.8), ('R40', 6.5, 50.0), ('R41', 6.5, 55.5),
                      ('R42', 6.5, 75.27)):
        P[ref] = (x, y, 0)
    P['R37'] = (6.5, 94.0, 90)       # below H3
    # rev 0.22: one row under the harness header, centred on the board, 9 mm clear of the daughterboard's lands
    # (scripts/mockup_lands.py works the places out): R28, D3, D4, R29, R30, D1, D2
    P['D3'] = (61.75, 31.0, 0)         # 1989-93 injector clamps
    P['D4'] = (72.75, 31.0, 0)
    P['D1'] = (88.55, C.ROW_Y, 0)
    P['D2'] = (96.75, C.ROW_Y, 0)
    # 2L idle-switch pull-up option: in the block of pull-ups, above R35
    P['R27'] = (56.5, 128.5, 0)
    # rev 0.11 TPS links, in the same row
    P['R28'] = (54.7, C.ROW_Y, 90)
    P['R29'] = (79.8, C.ROW_Y, 90)
    P['R30'] = (82.9, C.ROW_Y, 90)
    return P
