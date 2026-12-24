"""Things shared by every year-specific motherboard: the daughterboard mating headers,
USB-C, MAP sensor, IAT and LSU connectors, CAN termination and the AUX header. Each year module adds its harness header, outline, holes and pin mapping."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import design as daughter

import os as _os
MBLIB = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'mb', 'ecu_mb.pretty'))

parts = []
SILK = {}      # jumper silkscreen: ref -> (name, {pad number: position label}); filled by the year modules


def add(ref, value, fp, lcsc, pads, desc='', side='F'):
    parts.append(dict(ref=ref, value=value, fp=fp, lcsc=lcsc, pads={str(k): v for k, v in pads.items()},
                      desc=desc, side=side))


def common_parts():
    """Everything except the harness header and the case holes."""
    # daughterboard lands: same pin numbers and nets as the daughter's J1/J2. From daughterboard rev 0.13 its J1 / J2
    # are castellated edges and the module reflows flat onto these SMD lands (up to rev 0.12: 1x40 sockets C124412,
    # and four M3 x 11 mm standoffs HD1-HD4). Nothing may sit under the module (DAUGHTER_KEEPOUT).
    add('JD1', 'Lands 1x40 (daughter J1)', 'ecu_mb:CastellatedLand_1x40_P2.54mm_TopEdge', '',
        daughter.J1, '40 SMD lands, 2.54 mm, for the daughterboard\'s castellated top edge J1 (power + outputs)')
    add('JD2', 'Lands 1x40 (daughter J2)', 'ecu_mb:CastellatedLand_1x40_P2.54mm_BottomEdge', '',
        {k: ('GND' if v == 'HTR_GND' else v) for k, v in daughter.J2.items()},
        '40 SMD lands, 2.54 mm, for the daughterboard\'s castellated bottom edge J2 (inputs + comms)')

    # CAN bus termination at the ECU end (the wideband controller now lives on the daughterboard)
    add('R1', '120', 'Resistor_SMD:R_0603_1608Metric', 'C22787', {1: 'CAN_H', 2: 'CAN_T'}, 'CAN termination')
    add('R6', '0R', 'Resistor_SMD:R_0603_1608Metric', 'C21189', {1: 'CAN_T', 2: 'CAN_L'},
        'CAN termination link: fitted = 120R terminator active; remove if the bus is terminated elsewhere')
    # LSU 4.9 sensor connector: signals and heater low side go to the daughterboard's
    # on-board wideband controller; the heater is fed from the main relay through F1
    # 2026-11-02 (rev 0.7 / 0.5): 3 A hold. A cold LSU 4.9 heater draws 1.6-2.3 A rms at the start of the wideband's
    # warm-up ramp, above the old 2 A hold (about 1.6 A once the board is at 60 C), so the PTC could trip and the
    # controller time out. No 1812 part holds 3 A at more than 8 V, so this is the 2920 size (LUTE 2920L300/30GR,
    # 3 A hold / 5 A trip, 30 V).
    # 2026-12-15 (rev 0.23 / 0.19 / 0.20): 5 A hold, in line with other LSU controllers (5-10 A); the 3 A part holds
    # only about 2 A at 60 C, below a cold heater's warm-up peak. Same series and size (LUTE 2920L500/30GR,
    # 5 A hold / 10 A trip, 30 V). F1 is all that protects J2 and the heater wiring: the heater switch Q101 (VND14NV04)
    # is on the low side and limits at 12-24 A, which protects only itself. 5 A is the inline fuse AEM recommends for this
    # harness; kept by decision on 2026-12-22, with J2's contacts rated 3 A (TODO.md, D3).
    add('F1', '5A hold', 'Fuse:Fuse_2920_7451Metric', 'C19078763', {1: 'VBAT_IN', 2: 'HTR_PWR'},
        'Resettable fuse for the LSU heater supply (LUTE 2920L500/30GR: 5 A hold, 10 A trip, 30 V)')
    # The wideband connector takes AEM's X-Series sensor harness (30-3427), 8 positions. AEM's instructions for the
    # 30-0300 gauge (document 10-0300, 2017) give the pin functions and wire colours (1 trim, 2 heater -, 3 common,
    # 5 pump, 6 sense, 8 heater +) and name the replacement terminal: JST SPUD-001T-P0.5. That is the contact of JST's
    # PUD series (2.0 mm pitch, two rows, locking; housing PUDP-08V-S, 3 A a contact), so the board header is the PUD
    # side-entry header S08B-PUDSS-1. JST numbers the circuits 1/2 in the first column, odd numbers in the row away
    # from the mating face; that AEM's pin numbers are JST's is not stated by AEM: the wire colours are on the
    # silkscreen to check a harness against.
    # History: this header up to rev 0.20 (1989-95) / 0.16 (1996-97) / 0.17 (1999-2005); a Micro-Fit 3.0 2x4 for
    # Innovate's LSU 4.9 cable on the three revisions after (that cable has no wire for the trim resistor, which the
    # wideband reads); AEM's again from rev 0.24 / 0.20 / 0.21 (scripts/mb_rev24.py), where the Micro-Fit stood.
    add('J2', 'AEM 30-3427', 'Connector_JST:JST_PUD_S08B-PUDSS-1_2x04_P2.00mm_Horizontal', '',
        {1: 'LSU_RT', 2: 'LSU_HTR_N', 3: 'LSU_VM', 4: '', 5: 'LSU_IP', 6: 'LSU_UN', 7: '', 8: 'HTR_PWR'},
        'Wideband sensor harness AEM 30-3427 (to a Bosch LSU 4.9). JST PUD side-entry header S08B-PUDSS-1. AEM pin: '
        '1 trim (RT, green), 2 heater - (white), 3 common (VM, orange), 5 pump (IP, red), 6 sense (UN, black), '
        '8 heater + (brown); 4 and 7 empty')
    # Rev 0.10: no air-temperature connector or jumper any more: the stock sensor wire goes straight to the input
    # (year modules map their air-temperature cavity to IN_IAT).

    # Rev 0.10: the CAN bus (shared with the on-board wideband, 500 kbit/s) now leaves the board on J5 (pins 19 and 20 from rev 0.27 / 0.22 / 0.24 / 0.23) for gauges;
    # R1 / R6 above are its terminator.
    # flex-fuel sensor (open-collector 50-150 Hz output) and nitrous arming switch (12 V or 5 V = armed)
    add('R35', '4.7k', 'Resistor_SMD:R_0603_1608Metric', 'C23162', {1: 'V5_EXT', 2: 'IN_FLEX'}, 'Flex-fuel sensor signal pull-up to 5 V')
    add('R36', '10k', 'Resistor_SMD:R_0603_1608Metric', 'C25804', {1: 'IN_N2O', 2: 'GND'},
        'Nitrous arming input pull-down: an open wire reads "not armed"')
    add('D5', 'SS34', 'Diode_SMD:D_SMA', 'C8678', {1: 'AUX_VBAT', 2: 'OUT_BOOST'},
        'Boost valve freewheel diode to the AUX +12 V pin (feed the valve from J5-15)')

    # MAP
    add('U2', 'MPX5700AP', MBLIB.split('/')[-1].replace('.pretty', '') + ':MPX5700AP_867B_Flat', 'C90152',
        {1: 'IN_MAP', 2: 'GND', 3: 'V5_SENS', 4: '', 5: '', 6: ''},
        'MAP sensor, 15-700 kPa absolute, single barbed port (case 867B). Lies flat, marking up, leads bent 90 deg, 2x M3 screws')
    add('C1', '1u', 'Capacitor_SMD:C_0603_1608Metric', 'C15849', {1: 'V5_SENS', 2: 'GND'}, 'MAP supply')
    add('C2', '10n', 'Capacitor_SMD:C_0603_1608Metric', 'C57112', {1: 'V5_SENS', 2: 'GND'}, 'MAP supply')
    add('C3', '470p', 'Capacitor_SMD:C_0603_1608Metric', 'C1620', {1: 'IN_MAP', 2: 'GND'}, 'MAP output filter')

    # USB-C (device, 5 V sink)
    usb = {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'A4': 'USB_VBUS', 'A9': 'USB_VBUS',
           'B4': 'USB_VBUS', 'B9': 'USB_VBUS', 'A5': 'USB_CC1', 'B5': 'USB_CC2', 'A6': 'USB_DP', 'B6': 'USB_DP',
           'A7': 'USB_DM', 'B7': 'USB_DM', 'A8': '', 'B8': '', 'S1': 'GND'}
    add('J4', 'USB-C', 'ecu_mb:USB_C_GCT_USB4105_16P', 'C3020560', usb,
        'USB-C for tuning and firmware (USB 2.0 FS)')
    add('R2', '5.1k', 'Resistor_SMD:R_0603_1608Metric', 'C23186', {1: 'USB_CC1', 2: 'GND'}, 'USB-C sink CC1')
    add('R3', '5.1k', 'Resistor_SMD:R_0603_1608Metric', 'C23186', {1: 'USB_CC2', 2: 'GND'}, 'USB-C sink CC2')
    add('U4', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 'C7519',
        {1: 'USB_DP', 2: 'GND', 3: 'USB_DM', 4: 'USB_DM', 5: 'USB_VBUS', 6: 'USB_DP'}, 'USB ESD protection')

    # AUX: everything the stock harness has no pin for
    # Rev 0.10: 20 pins. 1-11 and 14-16 as before; 12/13 were a spare UART and are now the flex-fuel and nitrous
    # arming inputs; 17/18 ground, 19/20 CAN. The nitrous relay coil goes on any free driver.
    # Rev 0.21 / 0.17 / 0.18: vertical Molex Micro-Fit 3.0 above the USB-C, for 20-24 AWG wire instead of a ribbon
    # cable. Molex numbers 1-10 along one row and 11-20 along the other, so every pin number changed; the old pairs
    # (1/2, 3/4 ...) are the new columns (1/11, 2/12 ...)
    # Rev 0.22 / 0.18 / 0.19: the header is turned 180 degrees, latch toward the daughterboard. Every signal keeps its
    # place on the board, so pin n's signal went to pin 21 - n
    # Rev 0.27 / 0.22 / 0.24 / 0.23 (scripts/mb_rev27.py): a 2 mm JST PUD side-entry header on the bottom edge, between the
    # wideband plug and USB-C, so that the plug goes in from outside the case. JST numbers odd / even (1/2 the left column,
    # the odd row toward the daughterboard), which gives every signal the number it had on the ribbon-cable header
    add('J5', 'S20B-PUDSS-1', 'Connector_JST:JST_PUD_S20B-PUDSS-1_2x10_P2.00mm_Horizontal', '', AUX,
        'Add-on I/O: COP 3/4, boost, alternator, main relay, knock, VR crank/cam, external AFR, flex-fuel sensor, nitrous '
        'arming switch, CAN for gauges, 5 V, +12 V (fused, F4)')
    # The AUX +12 V pin leaves the board, so it has its own resettable fuse. Rev 0.10: 1.1 A hold (0.5 A before): a
    # boost valve (about 0.45 A), a flex sensor and a nitrous relay coil together stay under it.
    add('F4', '1.1A hold', 'Fuse:Fuse_1812_4532Metric', 'C883150', {1: 'VBAT_IN', 2: 'AUX_VBAT'},
        'Resettable fuse for the AUX +12 V pin J5-15 (BHFUSE BSMD1812-110-33V: 1.1 A hold, 2.2 A trip, 33 V, 1812; the '
        'daughterboard\'s F1 is the same part)')


# the change order's entry in the year modules' CHANGES
J5_EDGE = ('Rev {rev}: **the add-on header J5 is on the bottom edge, between the wideband plug and USB-C,** so its plug goes in from '
           'outside the case. It is a JST PUD side-entry header (S20B-PUDSS-1, two rows of ten at 2.0 mm), the same family as the '
           'wideband plug, where it was an upright Molex Micro-Fit 3.0 inside the case. **The plug and the pin numbers changed:** '
           'housing PUDP-20V-S with SPUD-001T-P0.5 contacts for 22 to 26 AWG wire, and odd / even numbers, those of the ribbon-cable '
           'header of earlier revisions; the names are printed above the header. The wideband plug J2 and the fuses F1 and F4 stand 6 mm '
           'further left. Same circuit; it goes with daughterboard rev 0.15 or 0.16. Every track is new (scripts/mb_rev27.sh, with v3ai/router). '
           '**Not checked on hardware:** no plug has been tried in a case.')

AUX = {1: 'OUT_IGN3', 2: 'OUT_IGN4', 3: 'OUT_BOOST', 4: 'OUT_ALT', 5: 'OUT_MAINRLY', 6: 'IN_KNOCK', 7: 'VR1_P', 8: 'VR1_N',
       9: 'VR2_P', 10: 'VR2_N', 11: 'IN_AFR', 12: 'IN_FLEX', 13: 'IN_N2O', 14: 'V5_EXT', 15: 'AUX_VBAT', 16: 'GND',
       17: 'GND', 18: 'GND', 19: 'CAN_H', 20: 'CAN_L'}


def protection_parts(iac_supply, vvt_supply=None):
    """Freewheel diodes for the PWM valve coils (idle valve always; VVT driver only where it drives a coil) to the
    valve's own +12 V feed, the 12 V pull-ups of the A/C and clutch inputs, and a not-fitted one for vehicle speed."""
    add('D1', 'SS34', 'Diode_SMD:D_SMA', 'C8678', {1: iac_supply, 2: 'OUT_IACV'},
        f'Idle valve freewheel diode (to its +12 V feed, {iac_supply}): keeps the PWM turn-off energy out of the driver')
    if vvt_supply:
        add('D2', 'SS34', 'Diode_SMD:D_SMA', 'C8678', {1: vvt_supply, 2: 'OUT_VVT'},
            f'VVT-driver coil freewheel diode (to its +12 V feed, {vvt_supply})')
    add('R20', '4.7k', 'Resistor_SMD:R_0603_1608Metric', '', {1: 'VBAT_IN', 2: 'IN_SW1'},
        'NOT FITTED: 12 V pull-up for the vehicle speed input. Fit (4.7k 0603, LCSC C23162: 48 mW at 15 V with the '
        'signal low) only if your car\'s speed signal switches to ground or is open collector')
    # fitted from rev 0.15 (1989-95) / 0.11 (1996-2005). The stock ECU's tables give B+ with the A/C or clutch switch open and under 2.5 V closed
    # (the switch pulls the wire to ground against the ECU's pull-up); without these the inputs never change
    for ref, net, what in (('R21', 'IN_SW2', 'A/C request'), ('R22', 'IN_SW3', 'clutch switch')):
        add(ref, '4.7k', 'Resistor_SMD:R_0603_1608Metric', 'C23162', {1: 'VBAT_IN', 2: net},
            f'12 V pull-up for the {what} input (the switch closes to ground; 48 mW at 15 V with it closed). '
            'The firmware reads the input active low')


def protection_place(P, vvt=True):
    """Rev 0.22 / 0.18 / 0.19 (scripts/mockup_lands.py): nothing within 9 mm of the daughterboard's lands but C1-C3. The
    pull-up options stand where they did beside the upright J5 of those revisions. The freewheel diodes D1 / D2 are in the row under the harness
    header, which is centred on the board: its places are the year modules' (ROW_Y)."""
    for k, ref in enumerate(('R20', 'R21', 'R22')):
        P[ref] = (51.2, 128.5 + 3 * k, 0)
    P['F4'] = (39.0, 134.5, 180)           # above J2 and the heater fuse F1; both 6 mm further left since scripts/mb_rev27.py
    # boost valve freewheel diode: in the half-moon notch of the daughterboard's right edge (daughterboard rev 0.15),
    # where it keeps the module from sitting down turned 180 degrees
    P['D5'] = (140.22, 80.0, 0)
    P['R35'] = (56.5, 131.5, 0)            # flex pull-up and arming pull-down, under them
    P['R36'] = (56.5, 134.5, 0)
    return P


ROW_Y = 32.5                              # the row of diodes and resistors under the harness header


# The castellated daughterboard (rev 0.13 on) on the motherboard: x 14.5-139.5, y 44.75-115.25 (its long edges on the
# JD1 / JD2 pad rows). No part may sit there; tracks and tented vias may.
DAUGHTER_KEEPOUT = (14.5, 44.75, 139.5, 115.25)


def trigger_select(refs, sig, rtn, hall, vr_p, vr_n, default, label):
    """Crank/cam input that works with either sensor type, picked by which 0R links are fitted:
       hall: sig -> hall input (the daughterboard has the pull-up)
       vr:   sig -> VR+ and rtn -> VR- (rtn = the sensor's return pin, or GND if it has none)
    refs = three resistor refs (hall, vr+, vr-). Only the default option is assembled."""
    r_h, r_p, r_n = refs
    fit = lambda opt: 'C21189' if default == opt else ''
    add(r_h, '0R', 'Resistor_SMD:R_0603_1608Metric', fit('hall'), {1: sig, 2: hall},
        f'{label}: hall sensor link (fit for a hall / open-collector sensor)')
    add(r_p, '0R', 'Resistor_SMD:R_0603_1608Metric', fit('vr'), {1: sig, 2: vr_p},
        f'{label}: VR sensor + link (fit with {r_n} for a 2-wire magnetic sensor)')
    add(r_n, '0R', 'Resistor_SMD:R_0603_1608Metric', fit('vr'), {1: rtn, 2: vr_n},
        f'{label}: VR sensor - link (fit with {r_p})')


def nets():
    out = []
    for p in parts:
        for n in p['pads'].values():
            if n and n not in out:
                out.append(n)
    return out


YEAR_NAME = {'mb_na6': '1989-95', 'mb_na96': '1996-97', 'mb_nb1': '1999-2000', 'mb_nb2': '2001-05'}


def fab_prefix(module, rev):
    """Prefix of a motherboard's fab files, e.g. miata-ecu-motherboard-1989-93-rev0.9_"""
    return f'miata-ecu-motherboard-{YEAR_NAME.get(module, module)}-rev{rev}_'
