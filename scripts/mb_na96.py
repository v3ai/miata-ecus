"""1996-1997 Miata (NA8 OBD-II, BP-ZE 1.8) motherboard.

Header: TE 178780-1, 76 positions, OEM plugs 1 (22) | 2 (12, no harness plug) | 3 (16) | 4 (26).
Pin map: rusEFI wiki 1996 page, Hellen NA8-96 connector map and board netlist, DIY MSPNP Pro MM9697,
AMP and Haltech docs, Mazda TSB 006/98 (research notes: pinouts_9605.md in this release).
Crank and cam come from the cam-driven CAS (hall / open collector, 12 V fed) on 4F / 4G.
"""
import mb_later as L
from mb_later import OUTLINE, CASE_HOLES, HOLES_TEXT, W, H, DAUGHTER

NAME = 'miata_mb_9697'
TITLE = 'Miata ECU motherboard 1996-1997 (NA8 OBD2)'
HDR_1A = (16.1, 21.6)           # pegs at x 15.45 ... 138.75, y 11.4: where the stock board has them
CASE_NOTE = L.CASE_NOTE_MEASURED
HEADER_DESC = ('TE **178780-1**, 76 positions (alternates 174915-6, 3-178780-6): OEM plug 1 = 1A-1V (22), plug 2 = '
               '2A-2L (12, no harness plug: left open), plug 3 = 3A-3P (16), plug 4 = 4A-4Z (26). Hellen\'s board names '
               'the same cavities 1 / 4 / 2 / 3. Fitted by hand.')
CHANGES = [L.C.J5_EDGE.format(rev='0.22'),
           "Rev 0.21: **the board has the stock case's own outline and screw holes.** 154 x 159 mm with a hole in each corner (5.1 mm) and one on the right edge (4.6 mm), worked out from photographs of opened stock ECUs, where earlier revisions had the 1989-95 outline and holes as a stand-in: on those, all four stock corner screws fall where there is no board. **Not yet checked on a case.** The harness header sits 3.5 mm further in, where the stock board has it. The wideband plug, USB-C and the MAP sensor stand 2.5 mm higher, with the bottom edge. Same circuit and parts otherwise, same daughterboard (rev 0.15); every track is new (scripts/mb_rev25.sh).",
           "Rev 0.20: **the wideband plug J2 takes AEM's X-Series sensor harness (30-3427) again:** a JST PUD side-entry header (S08B-PUDSS-1, two rows of four at 2.0 mm) in AEM's pin order, where rev 0.17 to 0.19 had a Micro-Fit 2x4 for Innovate's LSU 4.9 cable. Innovate's cable has no wire for the sensor's trim resistor, which this wideband controller reads, and its pins 5 to 8 were not as guessed; AEM's harness is sold ready-made with all six wires, and AEM publishes its pins and wire colours. They are printed beside the header: 1 green (trim resistor), 2 white (heater -), 3 orange (common), 5 red (pump), 6 black (sense), 8 brown (heater +); 4 and 7 are empty. The header stands where the Micro-Fit stood, its middle 45 mm from the board's left edge; its body is 10 mm wide. **Not checked on hardware:** AEM does not say that its pin numbers are JST's, and no harness has been plugged in, so compare the wire colours with the print before the first use. JST rates the contacts at 3 A; the heater fuse F1 is unchanged (5 A hold). **Every track is new again:** all tracks and vias were taken off and the board was routed from nothing (scripts/mb_rev24.sh), nothing placed by hand, with the injector outputs routed first after the supply and the heater; every via in an injector's path has a second one beside it (one had none before). Same circuit and parts otherwise, same daughterboard (rev 0.15).",
           "Rev 0.19: **the wideband heater fuse F1 holds 5 A** (LUTE 2920L500/30GR: 5 A hold, 10 A trip, 30 V), where it held 3 A (2920L300/30GR). The 3 A part holds only about 2 A at 60 °C, less than a cold heater draws early in its warm-up, and other LSU controllers fuse the heater at 5 to 10 A. Same 2920 size and place, same tracks and circuit, same daughterboard (rev 0.15).", "Rev 0.18: **the resistors and diodes beside the daughterboard's solder lands moved at least 9 mm away from them** (D1, R37, R20-R22, R1 and R6; they were 0.6 to 3.1 mm away), so a soldering iron reaches every castellation. Those at the top are in a row centred on the board under the harness connector; the pull-ups are a block left of J5, level with its middle, and R1 / R6 stand right of it. **J5 is turned 180 degrees and its pin numbers changed:** the latch faces the daughterboard, every signal stays at the same place on the board, and the signal of pin n is now on pin 21 - n. Every track is new again (scripts/mb_rev22.sh). Same parts, same nets, same daughterboard (rev 0.15).",
           "Rev 0.17, for daughterboard rev 0.15 (a rev 0.14 module does not fit: D5 is in its way). **Every track is new:** the board was routed from nothing (scripts/mb_rev21.sh, with v3ai/router), where earlier revisions patched older routing; less signal track, fewer signal vias, and the battery feed 1.2 mm wide with two or three vias at every layer change. **J5's connector and pin numbers changed:** it is a vertical Molex Micro-Fit 3.0 2x10 (43045-2012) above the USB-C, for 20-24 AWG wire, where it was a 2.54 mm ribbon-cable header; its names are printed above and below it. **J2's connector and pins changed:** it is a right-angle Micro-Fit 3.0 2x4 (43045-0802) meant for Innovate's LSU 4.9 cable instead of AEM's harness. Innovate publishes no pinout, so the pin order is a guess (the Bosch plug's own), printed on the board as one: meter the cable first. The MAP sensor is back on the right with its barb at the bottom edge and C1-C3 above its leads. D5, the boost valve's diode, stands in a notch in the daughterboard's right edge, so a module turned round cannot lie on its lands. F1, F4, R35 and R36 moved to make room. Same circuit and parts otherwise.",
           "Rev 0.16: the bottom edge carries, left to right, the wideband plug J2, the MAP sensor U2, USB-C J4 and the add-on header J5. U2 is turned so its barb points straight at the edge (47.4 mm from the board's left edge, its tip at the edge), with C1-C3 beside its leads. J5 is a right-angle 2x10 box header (On Shore 302-R201 type) whose shroud face is on the board edge, centred 112.6 mm from the left edge, so the ribbon plug goes in from outside the case; same pads and pin order (pin 1 at the right, odd pins the row nearer the daughterboard), and its pin names stand above it in two bands (the even pins' names next to it, the odd pins' above those). The heater fuse F1 moved right of J2, J2's wire-colour legend above J2, and R35 / R36 to the right of J5. Because nearly everything along the bottom edge moved, the copper below the daughterboard was cleared and routed afresh (scripts/mb_rev20.sh), with the ground stitching vias put back where they fit; the supply tracks keep their widths.",
           'Rev 0.15: R37, a not-fitted 2.2 kOhm 1206 tachometer pull-up from 12 V to the tach output (the output is an open-drain driver; fit it only if the car\'s wiring does not pull the tach wire up, quickstart); the tracks at its pads were joined again (scripts/mb_rev19.sh). Also: no silkscreen lies on a pad, on a part or on other silkscreen any more (scripts/silk_clean.py, which now runs at every change and fails the build on any overlap): references that sat under their part or on a pad moved beside it; the daughterboard\'s land rows are labelled JD1 / JD2 (they read J1 / J2, the names of the harness header and the wideband plug), and the DAUGHTERBOARD text the module covers is gone; the MAP sensor\'s hint is one line, "MPX5700AP marking up", beside the sensor instead of under its body. Same pinout.', "Rev 0.14: J5's pin names are on both sides of the header, each next to its own row: the odd pins' names above it (the row nearer the daughterboard), the even pins' below it, all outside the shroud, so they stay readable with the ribbon cable's plug fitted. Pin numbers 1 / 2 and 19 / 20 at the shroud's ends replace the pin-1 triangle. To make room, the flex-fuel input's pull-up R35 and the nitrous input's pull-down R36 moved to the free board left of J5, and the tracks round them and under the names were joined again, with no via under a name (scripts/j5_mb.sh); J5's reference moved below the pin numbers. Same parts, nets and pinout.", "Rev 0.13: the add-on header J5's pins are named on the silkscreen below the header, where they stay readable with the ribbon cable's plug fitted: the even pins (the row nearer the board edge) in the band next to the header, the odd pins below them (scripts/j5_labels.py). Five ground stitching vias under the names moved sideways and U4's reference moved to its right; same copper otherwise, same parts and pinout.", "Rev 0.12, for daughterboard rev 0.13, the castellated module: JD1 / JD2 are rows of 40 SMD lands (1.5 x 3.0 mm, 1.2 mm under the module and 1.8 mm beyond its edge) instead of 1x40 sockets, and the standoff holes HD1-HD4 are gone. The module is soldered flat to the lands, so nothing may sit under it: the freewheel diode D1 above JD1, the pull-ups R20-R22 below JD2. The tracks that met the sockets on the bottom copper now reach the lands through vias beside them. The copper near the lands and the moved parts is ripped and joined again at the board's own rules (scripts/castellate_mb.sh); the wideband heater's return (1.0 mm) takes a new way to JD2, and the board's smallest via is 0.5 mm (0.3 mm hole) where a 0.6 mm one does not fit. Same nets and pinout; the earlier, socketed daughterboards do not fit.",
           "Rev 0.11: R21 / R22 fitted (4.7 kΩ to 12 V, C23162): the A/C request and clutch switches close to ground, and the firmware reads them active low; the harness-header holes are 1.3 mm (were 1.1 mm; TE asks for 1.35 mm), same 1.8 mm pads. For daughterboard rev 0.12 (STM32F405, TJA1042 CAN transceivers); any daughterboard from rev 0.10 fits.",
           "Rev 0.10: no via in or against any SMD pad (they moved beside their pads); the air-temperature input reads the GM sensor that ships with every board, on the car's own wires.",
           "Rev 0.9: the wideband sensor connector J2 is now a JST PUD side-entry header (S08B-PUDSS-1, two rows of four at 2.0 mm) instead of rev 0.8's Molex Micro-Fit 2x4. AEM's instructions for the X-Series gauge name the harness's replacement terminal, JST SPUD-001T-P0.5, which is the contact of JST's PUD series (plug housing PUDP-08V-S): a Micro-Fit header would not have taken the plug. The wire colour of each pin is printed beside the connector, to check a harness against by eye. The board is routed again; nothing else changed.",
           "Rev 0.8, for daughterboard rev 0.10 (a rev 0.9 daughterboard fits too, without the new functions). The wideband sensor connector J2 is a Molex Micro-Fit 2x4 for the off-the-shelf AEM X-Series sensor harness (30-3427) instead of the 2x3 for a hand-made lead; that plug family was a guess, and wrong: corrected in rev 0.9. The separate air-temperature connector J3 and its jumper are gone: the stock sensor's harness wire goes straight to the air-temperature input. The add-on header J5 is a 2x10 box header for a ribbon cable and gains the flex-fuel input (4.7k pull-up to 5 V, R35), the nitrous arming input (10k pull-down, R36) and the CAN bus; a boost valve on it has its own freewheel diode (D5), and its +12 V fuse F4 holds 1.1 A instead of 0.5 A. Harness header TE 178780-1 as before.",
           "Rev 0.7, for daughterboard rev 0.9: the daughterboard sits 16 mm lower, centred on the board (42 mm from the top, as up to rev 0.7), with its J1 on its top edge again: JD1 and the upper standoffs HD1/HD2 are back at their rev 0.7 places, JD2, the lower standoffs HD3/HD4, the AUX header J5 (with F4 beside it) and the parts placed against JD2 (CAN termination R1/R6, pull-up options) are 16 mm lower, and the board is routed again. Not compatible with a rev 0.8 daughterboard.", "Rev 0.6, for daughterboard rev 0.8: the harness's sensor 5 V (3I) and the AUX header pin J5-14 now come from the daughterboard's protected 5 V (V5_EXT, JD1 pin 13, which was a ground pin): a sensor 5 V wire shorted to the battery no longer back-feeds the MAP sensor and the ECU's own 5 V. The MAP sensor keeps its own supply (V5_SENS). The daughterboard outline on the silkscreen is 16 mm taller (125 x 76 mm): its new strip of output drivers overhangs the free area above JD1.",
           "Rev 0.5: LSU heater fuse F1 is a 3 A hold PTC (LUTE 2920L300/30GR, 30 V, 2920 size) instead of the 2 A 1812 part. A cold LSU 4.9 heater draws 1.6-2.3 A rms at the start of the wideband's warm-up, more than the old fuse holds once warm, so it could trip and the controller time out. No 1812 PTC holds 3 A above 8 V.",
           'Rev 0.4: freewheel diode D1 on the idle valve to its +12 V feed (the PWM turn-off energy no longer goes into the daughterboard driver); F4 resettable fuse on the AUX +12 V pin J5-15; not-fitted 12 V pull-up options R20-R22 for the VSS / A/C / clutch inputs.',
           'Rev 0.3: IAT source is now a removable jumper (JP1, 1x3 2.54 mm header + shunt) instead of the R4 / R5 0R links: shunt on EXT (default) reads the IAT connector J3, on STOCK the stock harness sensor; labelled on the silkscreen.',
           'Rev 0.2: MAP sensor is now the MPX5700AP (absolute, case 867B, one barb; LCSC C90152) instead of the MPX5700DP: new footprint with the real lozenge body and offset barb, holes on the NXP 23.11 mm spacing with 3.3 mm M3 clearance drills.',
           'Rev 0.1: first release (design complete, case geometry provisional).']
VERIFY = ['**The case outline, mounting holes and header position: measured from photographs, not yet on a case.**',
          '4E / 4H: the separate OBD-II crank-pulley sensor (VR) is left unconnected, as on every PnP board found; '
          'rusEFI uses the CAS signals on 4F / 4G.',
          '1O and 4A are tied to ground (sources agree they are grounds; power vs signal role unconfirmed).',
          '4I (possible battery backup), 4K, 1D, 1H, 1I, 1P, 3H, 3J, 3N, 3P and the other unidentified cavities are left open.',
          'Brake switch (1Q) is not read: the spare inputs are 0-5 V analog, not 12 V switch inputs.']

HARNESS = {
    '1A': 'OUT_FAN',     # cooling (radiator) fan relay
    '1B': 'OUT_LS7',     # fan No.2 / A/C condenser fan relay
    '1C': '', '1D': '',  # 1D: possibly diagnostic link - never drive
    '1E': 'OUT_CEL',     # MIL
    '1F': '',
    '1G': 'OUT_AC',      # A/C relay
    '1H': '', '1I': '', '1J': '',
    '1K': 'IN_SW2',      # A/C switch / refrigerant pressure switch
    '1L': 'IN_SW3',      # clutch switch
    '1M': 'IN_SW1',      # vehicle speed sensor
    '1N': '',
    '1O': 'GND',         # ground
    '1P': '', '1Q': '',  # 1Q: brake switch (12 V; not read)
    '1R': '',            # A/T only - never drive
    '1S': '', '1T': '',  # 1T: A/T only - never drive
    '1U': 'OUT_FP',      # fuel pump relay
    '1V': '',
    '3A': '',
    '3B': 'IN_AUX3',     # MAF signal
    '3C': 'IN_AUX2',     # front HO2S (narrowband)
    '3D': 'IN_AUX1',     # rear HO2S
    '3E': '',
    '3F': 'IN_TPS',      # throttle position sensor
    '3G': 'IN_CLT',      # coolant temperature sensor
    '3H': '',
    '3I': 'V5_EXT',      # +5 V sensor reference (TPS, MAF)
    '3J': '',
    '3K': 'IN_IAT',      # intake air temperature sensor (in the airflow meter)
    '3L': '',            # ground per one source only: left open
    '3M': 'OUT_VVT',     # front HO2S heater (PWM low side; no VVT on this engine)
    '3N': '',
    '3O': 'GND',         # sensor ground (BLK/BLU)
    '3P': '',
    '4A': 'GND',         # ground
    '4B': 'VBAT_IN',     # ECU +12 V from the main relay (WHT/RED)
    '4C': 'GND', '4D': 'GND',
    '4E': '',            # crank-pulley OBD-II sensor lead - not used
    '4F': 'IN_HALL1',    # CAS 4-pulse crank angle (SGT), hall / open collector
    '4G': 'IN_HALL2',    # CAS 2-pulse cam (SGC), hall / open collector
    '4H': '',            # crank-pulley OBD-II sensor lead - not used
    '4I': '',            # possibly battery backup - never drive
    '4J': '', '4K': '',
    '4L': 'OUT_TACH',    # tachometer
    '4M': '',
    '4N': 'OUT_IGN1',    # igniter cylinders 1 & 4
    '4O': '', '4P': '',
    '4Q': 'OUT_IACV',    # idle air control valve (low side)
    '4R': 'OUT_IGN2',    # igniter cylinders 2 & 3
    '4S': '', '4T': '',
    '4U': 'OUT_INJ1', '4V': 'OUT_INJ2', '4W': 'OUT_INJ3', '4X': 'OUT_INJ4',
    '4Y': '',
    '4Z': '',            # rear HO2S heater (not driven)
}
for k in 'ABCDEFGHIJKL':
    HARNESS.setdefault('2' + k, '')


def build_parts():
    parts = L.build('ecu_mb:TE_178780-1_76P', 'TE 178780-1', 'Stock harness header, 76 positions (OEM plugs 1/3/4 used). '
                    'Hand-solder; new from LCSC C5166246 (few in stock) or salvaged from a stock ECU', HARNESS)
    L.C.protection_parts('VBAT_IN')       # idle valve fed from the main relay; the VVT driver runs the O2 heater
    return parts


def placement():
    P = L.C.protection_place(L.place(HDR_1A), vvt=False)
    # the row under the harness header, centred on the board (rev 0.18)
    P['R37'] = (72.9, L.C.ROW_Y, 0)  # tach pull-up
    P['D1'] = (79.88, L.C.ROW_Y, 0)
    return P
