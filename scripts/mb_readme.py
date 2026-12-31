"""README for one year's motherboard release, generated from its year module so the pin table
always matches the board.  usage: MBREV=<rev> mb_readme.py <year module> <out README.md>

Year modules may define: HEADER_DESC, CASE_NOTE (provisional outline / where the numbers come
from), CHANGES (list of str), VERIFY (list of str), and comments on their HARNESS lines."""
import sys, re, importlib, inspect, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REV = os.environ.get('MBREV') or sys.exit('mb_readme.py: set MBREV to the board\'s revision')
M = importlib.import_module(sys.argv[1])
import mb_common as C
M.build_parts()

# pin comments from the module source (and its base modules)
comments = {}
mods = [M] + [importlib.import_module(n) for n in getattr(M, 'BASES', [])]
for mod in reversed(mods):
    for line in inspect.getsource(mod).splitlines():
        for m in re.finditer(r"'(\d[A-Z])':\s*'([^']*)',?\s*(?:#\s*(.*))?$", line.strip()):
            if m.group(3):
                comments[m.group(1)] = m.group(3).strip()
H = M.HARNESS
used = [(p, n) for p, n in H.items() if n]
unused = [p for p, n in H.items() if not n]

ROLE = {'VBAT_IN': 'ECU power (main relay)', 'VIGN_IN': 'switched 12 V sense (wakes the logic supply)', 'GND': 'ground',
        'V5_SENS': 'sensor 5 V reference (out)', 'V5_EXT': 'sensor 5 V reference (out; protected, short-to-battery proof)', 'IN_IAT': 'air temperature (the stock sensor)'}
ROLE.update({'HARN_1N': 'option link R28', 'HARN_2L': 'option links R29 / R30', 'HARN_1R': 'year link R40', 'HARN_2S': 'year link R41',
             'HARN_2I': 'jumper JP5', 'HARN_2O': 'jumper JP6', 'HARN_2R': 'year link R42', 'HARN_2Y': 'year link R38', 'HARN_2Z': 'year link R39'})
for n in ('INJ1', 'INJ2', 'INJ3', 'INJ4'):
    ROLE['OUT_' + n] = f'injector {n[-1]}'
ROLE.update({'OUT_IGN1': 'ignition 1 (5 V logic)', 'OUT_IGN2': 'ignition 2 (5 V logic)', 'OUT_IACV': 'idle air valve',
             'OUT_FP': 'fuel pump relay', 'OUT_CEL': 'check engine lamp', 'OUT_TACH': 'tach out', 'OUT_AC': 'A/C relay',
             'OUT_FAN': 'fan relay', 'OUT_LS7': 'spare low side', 'OUT_VVT': 'PWM low side (VVT driver)',
             'OUT_ALT': 'PWM low side (alternator driver)', 'OUT_BOOST': 'PWM low side (boost driver)',
             'OUT_MAINRLY': 'main relay control', 'IN_TPS': 'TPS', 'IN_CLT': 'coolant temp',
             'IN_AUX1': 'spare analog 1', 'IN_AUX2': 'spare analog 2', 'IN_AUX3': 'spare analog 3',
             'IN_SW1': '12 V switch input 1', 'IN_SW2': '12 V switch input 2', 'IN_SW3': '12 V switch input 3',
             'IN_HALL1': 'hall input 1 (crank)', 'IN_HALL2': 'hall input 2 (cam)',
             'HARN_CRANK': 'crank sensor (hall/VR select)', 'HARN_CRANK_RTN': 'crank sensor return (VR)',
             'HARN_CAM': 'cam sensor (hall/VR select)', 'HARN_CAM_RTN': 'cam sensor return (VR)'})

W, Hh = M.W, M.H
holes = M.CASE_HOLES
o = []
o.append(f'# {M.TITLE}, rev {REV}\n')
o.append('The motherboard replaces the stock Mazda ECU board inside the **stock ECU case**. It carries:\n')
o.append('- the stock harness header;')
o.append('- the year-independent I/O: the wideband sensor connector (AEM X-Series sensor harness), USB-C, the MAP sensor and the add-on header (flex fuel, nitrous, CAN, boost);')
o.append('- the lands for the universal daughterboard, which does all the engine control (including the wideband controller): a castellated module soldered flat onto JD1 / JD2.\n')
o.append('![This motherboard with the daughterboard soldered on](renders/assembly.jpg)\n')
o.append('![The same, the daughterboard lifted off its lands](renders/assembly_lifted.jpg)\n')
if getattr(M, 'CHANGES', None):
    o.append('## Changes in this revision')
    o += [f'- {c}' for c in M.CHANGES]
    o.append('')
P = M.NAME
F = 'fab/' + C.fab_prefix(sys.argv[1], REV)     # fab file names carry year and rev
o.append('## Files')
o.append('| Path | What |\n|---|---|')
o.append(f'| `{P}.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 7 project. Root schematic plus three sheets: harness, daughterboard, I/O |')
o.append(f'| `{P}_schematic.pdf` | Schematic PDF |')
VAR = [f'for-{y}_' for y in getattr(M, 'YEARS', ())] if hasattr(M, 'variant_parts') else ['']
FV = F + ('for-YEARS_' if VAR != [''] else '')          # the per-version files, named once for the table
if VAR != ['']:
    o.append(f'| `{F}jlcpcb_gerbers.zip` | The PCB (2 layers, 1.6 mm): one PCB for every year |')
    o.append(f'| `{FV}jlcpcb_bom.csv`, `{FV}jlcpcb_cpl.csv` | JLC assembly files, one pair per version: YEARS is '
             + ' or '.join(f'`{y}`' for y in M.YEARS) + '. Upload the pair for your car\'s years: the versions differ only in '
             'which year links JLCPCB fits (see Year links). The JLC BOM is the SMD parts and USB-C only |')
else:
    o.append(f'| `{F}jlcpcb_gerbers.zip`, `{F}jlcpcb_bom.csv`, `{F}jlcpcb_cpl.csv` | JLC fabrication and assembly files (2 layers, 1.6 mm). The JLC BOM is the SMD parts and USB-C only |')
o.append(f'| `{FV}self_order_bom.csv` | Everything you order and fit yourself: harness header, through-hole connectors, MAP sensor, shunt and screws, plus the not-fitted options. Its columns load into LCSC\'s BOM tool |')
o.append(f'| `{FV}parts_list.csv` | Every part, including the hand-fitted and not-fitted ones |')
o.append('| `fab/drc_report.txt` | KiCad DRC |')
o.append('| `ecu_mb.pretty/`, `fp-lib-table` | Project footprints (harness header, MAP sensor lying flat, USB-C, M4 case hole) |')
o.append('| `renders/` | Top and bottom copper; `assembly.jpg` / `assembly_lifted.jpg`, the 3D render of this board with the daughterboard (`scripts/render_photos.py`) |')
o.append('| `scripts/` (repo top level) | The design source; how the released boards were made from it: [README](../../../README.md#rebuilding) |\n')
o.append('## Case fit')
o.append(getattr(M, 'CASE_NOTE', '') + '\n')
o.append(f'Board: **{W:.1f} × {Hh:.1f} mm**, 1.6 mm. The origin is the top-left corner and y points down, toward the bottom edge.\n')
o.append('| Hole | x, y (mm) |\n|---|---|')
o += [f'| {k} | {x:.2f}, {y:.2f} |' for k, (x, y) in holes.items()]
o.append(f'\n{M.HOLES_TEXT} '
         f'Harness header terminal {"1A" if "1A" in M.HARNESS else "2A"} sits at ({M.HDR_1A[0]:.2f}, {M.HDR_1A[1]:.2f}) mm (lower pin row).\n')
o.append('## Harness header')
o.append(getattr(M, 'HEADER_DESC', '') + '\n')
o.append('| Pin | Net | Use | Stock function / note |\n|---|---|---|---|')
for p, n in sorted(used, key=lambda t: (t[0][0], t[0][1])):
    o.append(f'| {p} | `{n}` | {ROLE.get(n, "")} | {comments.get(p, "")} |')
o.append(f'\nNot connected: {", ".join(sorted(unused))}.\n')
o.append('## Bottom edge, left to right')
o.append('| Ref | What | Notes |\n|---|---|---|')
o.append('| J2 | Wideband sensor (JST PUD side-entry header S08B-PUDSS-1, 2×4, 2.0 mm) | For the **AEM X-Series sensor harness 30-3427** and a Bosch LSU 4.9. Pin 1 trim (LSU RT, green wire), 2 heater − (white), 3 common (VM, orange), 5 pump current (IP, red), 6 sense (UN, black), 8 heater + (brown); 4 and 7 empty. Pins 1/2 are the first column, odd pins in the row away from the board edge; the colours are printed beside the connector. The pin functions and the terminal (JST SPUD-001T-P0.5, the PUD series\' contact) are from AEM\'s instructions for the gauge; AEM does not say that its pin numbers are JST\'s, and **nobody has plugged a harness into this board yet: compare the wire colours with the print before the first use** ([INSTALL.md](../../../INSTALL.md#header-pin-maps)). Heater fed from the main relay through F1 (5 A hold, 30 V, 2920); JST rates the contacts at 3 A. The controller is on the daughterboard |')
o.append('| J5 | Add-on header (JST PUD side-entry header S20B-PUDSS-1, 2×10, 2.0 mm) | Plug PUDP-20V-S, contacts SPUD-001T-P0.5, 22-26 AWG with insulation of 0.95 to 1.5 mm, 3 A a contact. Pins below |')
o.append('| J4 | USB-C | USB 2.0 device: tuning, logging, DFU |')
o.append('| U2 | MPX5700AP | Absolute MAP sensor (15-700 kPa, case 867B). Lies flat on 2 × M3, marking side up, leads bent 90° down, the single barb pointing down at the bottom edge |\n')
o.append('**Air temperature:** the car\'s own sensor\'s harness wire goes straight to the air temperature input, and the firmware '
         'is set for the stock Mazda sensor\'s curve: on 1989-97 the sensor is inside the airflow meter, so the meter stays plugged in; on '
         '1999-2005 it is the separate sensor in the air filter box. A GM open-element sensor on the same wires is the option for a car '
         'whose airflow meter comes out ([INSTALL.md](../../../INSTALL.md#7-air-temperature)). The pull-up is 2.7 kΩ.\n')
o.append('**CAN:** R1 + R6 terminate the bus at the ECU end; remove R6 if the bus is terminated elsewhere. The bus is on the add-on header '
         '(J5-19 CAN H, J5-20 CAN L) for a dash or gauges; it is the bus the on-board wideband controller reports on, at 500 kbit/s.\n')
AUXROLE = {'OUT_IGN3': 'ignition 3 (5 V logic), coil-on-plug', 'OUT_IGN4': 'ignition 4 (5 V logic), coil-on-plug',
           'OUT_BOOST': 'boost valve, low side (freewheel diode D5 to pin 15 on the board)', 'OUT_ALT': 'alternator driver, low side',
           'OUT_MAINRLY': 'main relay driver, low side', 'IN_KNOCK': 'knock sensor', 'VR1_P': 'VR input 1 +', 'VR1_N': 'VR input 1 −',
           'VR2_P': 'VR input 2 +', 'VR2_N': 'VR input 2 −', 'IN_AFR': 'external 0-5 V wideband',
           'IN_FLEX': 'flex-fuel sensor signal (4.7 kΩ pull-up to 5 V on the board, R35)',
           'IN_N2O': 'nitrous arming switch: 12 V = armed (10 kΩ pull-down on the board, R36)',
           'V5_EXT': 'sensor 5 V (protected)', 'AUX_VBAT': '+12 V from the main relay through F4 (1.1 A hold)', 'GND': 'ground',
           'CAN_H': 'CAN high', 'CAN_L': 'CAN low'}
o.append('**Add-on header (J5, JST PUD 2×10):** what the stock harness has no pins for.\n')
o.append('| Pin | Net | Use |\n|---|---|---|')
o += [f'| {k} | `{C.AUX[k]}` | {AUXROLE.get(C.AUX[k], "")} |' for k in sorted(C.AUX)]
o.append('\n**Flex fuel** (GM / Continental type sensor): signal to J5-12, sensor +12 V from J5-15, ground to J5-18. In TunerStudio set the '
         'flex sensor input to "Flex input (J2-24)" (J2-24 is the daughterboard module\'s own pin name; on this board it is J5-12). '
         '**Nitrous:** arming switch from +12 V to J5-13; in TunerStudio enable nitrous control, '
         'set the trigger to "Nitrous arm (J2-25)" (J5-13 here) and pick a spare output (boost on J5-3, or the second fan output) for the solenoid relay. '
         '**Boost valve:** between J5-15 (+12 V) and J5-3. All of these need a rev 0.10 or later daughterboard.\n')
if any(p['ref'] in ('R7', 'R10') for p in C.parts):
    o.append('**Crank / cam sensor type:** each trigger has three 0R links. Fit the hall link for a hall / open-collector sensor, '
             'or the two VR links for a 2-wire magnetic sensor. The default for this car is assembled; see the parts list.\n')
if getattr(M, 'LINKS', None):
    o.append('**Year links (0R 0805, fitted by JLCPCB):** this one board covers 1989-93 and 1994-95. The pins that differ '
             'between them are on 0R links, each named on the silkscreen with the years it is for, and JLCPCB fits the links '
             'for your car\'s years: order the assembly version for them (its own BOM and CPL, see Files). Nothing to set '
             'by hand. Up to rev 0.18 these were the jumper headers JP1-JP4.\n')
    o.append('| Link | Marked | 1989-93 | 1994-95 | What it does |\n|---|---|---|---|---|')
    for ref, pads, name, years, desc in M.LINKS:
        f = lambda y: 'fitted' if y in years else 'not fitted'
        o.append(f'| {ref} | {name} | {f("1989-93")} | {f("1994-95")} | {desc} |')
    o.append('')
if getattr(M, 'JUMPERS', None):
    o.append('**Option jumpers (2.54 mm headers with shunts, in the margins beside the daughterboard):** the two choices an '
             'owner may change later. Both ship set for a stock car.\n')
    o.append('| Jumper | Marked | 1989-93 | 1994-95 | What it does |\n|---|---|---|---|---|')
    for ref, n, pads, name, labels, desc in M.JUMPERS:
        def pos(year):
            sh = M.SHUNTS[year].get(ref)
            if sh is None:
                return 'open'
            if n == 2:
                return 'fitted'
            return labels.get(sh[0] if sh[0] != 2 else sh[1], f'{sh[0]}-{sh[1]}')
        o.append(f'| {ref} | {name} | {pos("1989-93")} | {pos("1994-95")} | {desc} |')
    o.append('')
o.append('**Protection:** D1 (and D2 where the VVT driver runs a coil) freewheel the PWM valve coils into their own +12 V feed, '
         'and D5 does the same for a boost valve on the add-on header, so the drivers don\'t absorb the turn-off energy. F4 fuses the '
         'add-on header\'s +12 V pin (1.1 A hold: a boost valve draws about 0.5 A).\n')
o.append('**Switch inputs (R20-R22):** the A/C request and clutch switches close to ground (the stock ECU\'s tables: B+ '
         'open, under 2.5 V closed), so R21 and R22 pull them up to 12 V and the firmware reads both active low (fitted from '
         'motherboard rev 0.15 for 1989-95 and rev 0.11 for 1996-2005; on an earlier board fit them by hand, 4.7 kΩ 0603). R20, the vehicle speed pull-up, is not fitted: fit '
         'it only if your car\'s speed signal switches to ground or is open collector.\n')
if any(p['ref'] == 'R28' for p in C.parts):
    o.append('**Throttle position sensor (manual cars):** the 1989-93 manual cars have no throttle position sensor, only '
             'a two-contact switch. The ECU calculates fuel from the MAP sensor, so the car runs without one, but rusEFI '
             'then flags the throttle sensor as failed and drops closed-loop idle. A 0-5 V sensor fits on the stock wiring, as on rusEFI\'s Hellen NA6 and MRE boards: the '
             'switch plug has three wires, the idle contact (1N), ground (2D) and the full-throttle contact (2L), and a '
             'sensor needs 5 V, ground and a signal. **Board links:** fit R28 (0R 0805) to put the protected 5 V on 1N, '
             'and move the 0R from R29 to R30 so that 2L goes to the TPS input instead of AUX1. Until R28 is fitted, 1N '
             'is open: with the stock switch fitted, 5 V on 1N would be shorted to ground at every idle. '
             '**Sensor:** a Kia sensor with the same 3-pin Mazda plug (0K01118911 and the others in the self-order BOM) '
             'plugs into the stock plug, on a printed mount (Thingiverse 3414132, print in ASA); or Flyin\' Miata\'s TPS '
             'upgrade kit. **Before fitting R28,** unplug the switch and check on your car which plug wire reaches 1N, '
             '2L and 2D, and on the sensor which pins are the ends of its track (constant resistance between them at any '
             'throttle): those must meet 1N and 2D, and the third (the wiper) 2L. In TunerStudio, calibrate the throttle '
             'closed and wide open (a reversed sensor calibrates the same way). **Automatics** already have a sensor on 2M '
             '(with its 5 V on 2K): leave R28 and R30 off. Every part is in the self-order BOM.\n')
if any(p['ref'] == 'R27' for p in C.parts):
    o.append('**Throttle switch contact (R27, not fitted):** on the manual cars 2L is one of the throttle switch\'s '
             'contacts, which closes to ground. Fit the 4.7 kΩ pull-up to the protected 5 V only if you keep the stock '
             'switch and want the ECU to read it (on AUX1, through R29); never with a sensor on 2L.\n')
o.append('**Sensor 5 V:** the harness\'s 5 V reference and the add-on header pin J5-14 come from the daughterboard\'s '
         'protected 5 V regulator (V5_EXT; it survives a short to the battery or to ground). The MAP sensor has its own '
         'supply (V5_SENS), so a damaged sensor wire doesn\'t take the MAP reading with it.\n')
if getattr(M, 'JUMPERS', None):
    o.append('**Injectors (1989-93):** the stock harness has two injectors on each of 2U and 2V (about 1.8 A per wire). R38 and R39 are '
             'not fitted: one daughterboard driver works each wire (INJ1 on 2U, INJ2 on 2V), as on rusEFI\'s and Speeduino\'s boards for these '
             'cars, and rusEFI\'s batch mode opens each wire once per revolution. The INJ3 and INJ4 drivers switch with nothing connected. '
             "1993 California cars have one wire per injector (Mazda's 1993 diagram: injector 3 on 2Y, injector 4 on 2Z) and need both links, or cylinders 3 and 4 get no fuel; a car rewired that way too: solder a 0R 0805 (or a wire) on R38 and R39; the firmware "
             'can then be set to sequential. **Never fit R39 on any other 1989-93 automatic: 2Z goes to the A/T control unit there.** D3/D4 (SMCJ30A, not '
             'fitted) are the paired wires\' clamps for a rev 0.9 daughterboard, which does not fit this board.\n')
    o.append('**Tachometer (1989-95):** cavity 2I is the igniter\'s signal into the ECU; the igniter drives the tachometer itself. JP5 '
             'is left open and the firmware has no tach output on these years. Only after a coil-on-plug conversion with the igniter '
             'removed: fit JP5, set the tach output in TunerStudio, and join the two tach wires at the old igniter plug (R37 is the 12 V '
             'pull-up the tachometer then needs).\n')
TPSJ = ''
# where the harness header comes from: all three are current TE parts (stock seen 2026-12-21: LCSC had 32 of C592838, 18 of C5166246)
HDR_SRC = {'mb_nb2': 'new: TE 353830-5, from distributors, LCSC has none; or salvage one from a stock ECU',
           'mb_na96': 'new: TE 178780-1, LCSC C5166246, few in stock; or salvage one from a stock ECU',
           'mb_nb1': 'new: TE 178780-1, LCSC C5166246, few in stock; or salvage one from a 1996-97 ECU (a 1999-2000 one has another header)'}.get(
    sys.argv[1], 'new: TE 174917-6, LCSC C592838, few in stock; or salvage one from a stock ECU')
o.append('## Assembly')
o.append('- The daughterboard (rev 0.13 on) is a castellated module: it lies flat on the board and its 80 edge half-holes are soldered to the lands JD1 / JD2, by reflow or with an iron ([INSTALL.md](../../../INSTALL.md#soldering-the-daughterboard-to-the-motherboard)). Solder it on before the harness header, so the lands are easy to reach.')
o.append(f'- Fitted by hand (all in `{FV}self_order_bom.csv`): the harness header ({HDR_SRC}), the wideband sensor connector{TPSJ}, the add-on header, any jumper headers and their shunts, the MAP sensor, and any not-fitted option links. JLCPCB fits only the SMD parts and USB-C. USB-C has through-hole shell pegs: check in JLC\'s quote whether that needs Standard PCBA.')
o.append('- The case needs cut-outs in its bottom edge for the wideband plug, the add-on header\'s plug, USB-C and the MAP hose.\n')
o.append('## Still to verify')
o += [f'- {v}' for v in getattr(M, 'VERIFY', ['The case geometry, against a stock case with calipers.'])]
open(sys.argv[2], 'w').write('\n'.join(o) + '\n')
print('wrote', sys.argv[2], len(used), 'pins used')
