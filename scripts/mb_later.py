"""Shared bits for the 1996-2005 motherboards: same building blocks as the NA boards, a different
harness header, and (until a stock case is measured) the NA case outline as a stand-in."""
import mb_common as C
import mb_na6 as NA

OUTLINE, CASE_HOLES, W, H, DAUGHTER = NA.OUTLINE, NA.CASE_HOLES, NA.W, NA.H, NA.DAUGHTER
CASE_NOTE_PROVISIONAL = (
    '**PROVISIONAL.** No source gives this case\'s board outline and mounting holes yet (the open-source boards for '
    'these years either use their own enclosure or a different Mazda case). Until a stock board or case is measured, '
    'this board uses the NA case outline and holes as a stand-in, with the header centred on the top edge. Moving to '
    'the real outline is a change of OUTLINE / CASE_HOLES / HDR_1A in the year module plus an automatic reroute. '
    '**Order one pilot board and fit it in the stock case before ordering more** (ORDERING.md, "Order in this sequence"): '
    'the owner\'s own pilot of two 1996-97 sets is how that case gets measured.')


def build(header_fp, header_value, header_desc, harness, fuses=(), holes=None):
    """parts for a year board: header, case holes, the common I/O, optional fused 12 V feeds"""
    C.parts.clear()
    C.add('J1', header_value, header_fp, '', harness, header_desc)
    for ref in (holes or CASE_HOLES):
        C.add(ref, 'M4', 'ecu_mb:MountingHole_M4_4.5mm_Pad7', '', {1: 'GND'}, 'Case mounting boss, M4 x 10')
    C.common_parts()
    C.add('R37', '2.2k', 'Resistor_SMD:R_1206_3216Metric', '', {1: 'VBAT_IN', 2: 'OUT_TACH'},
          'NOT FITTED: tachometer pull-up to 12 V. The tach output is an open-drain driver; fit (2.2k 1206, 0.1 W at 14.4 V)'
          ' only if the car\'s own wiring does not pull the tach wire up (quickstart: a reading near '
          '0 V on the tach wire, key on, stock ECU unplugged)')
    for ref, net, desc in fuses:
        C.add(ref, '2A hold', 'Fuse:Fuse_1812_4532Metric', 'C960026', {1: 'VBAT_IN', 2: net},
              f'Resettable fuse, {desc} (BHFUSE BSMD1812-200-30V: 2 A hold, 30 V)')
    return C.parts


def alt_pullup_parts():
    """NB boards: the alternator control wire's pull-up, NOT FITTED (VERIFICATION.md, open item M5): 5 V -> D6 -> R43
    -> OUT_ALT, as the MS3 and ECUMaster set-ups that drive the NB alternator's regulator input (a low side with 1k to
    5 V, about 5 mA). The diode keeps the regulator's own pull-up, if it has one, out of the 5 V supply."""
    C.add('D6', '1N4148W', 'Diode_SMD:D_SOD-123', '', {1: 'ALT_PU', 2: 'V5_EXT'},
          'NOT FITTED: alternator control pull-up diode (1N4148W or any small-signal SOD-123 diode; cathode to R43). '
          'Fit with R43 only if the alternator control wire reads near 0 V, key on, stock ECU unplugged (quickstart)')
    C.add('R43', '1k', 'Resistor_SMD:R_1206_3216Metric', '', {1: 'ALT_PU', 2: 'OUT_ALT'},
          'NOT FITTED: alternator control pull-up to 5 V through D6 (1k 1206, about 4 mA). Fit with D6 only if the '
          'alternator control wire reads near 0 V, key on, stock ECU unplugged (quickstart)')


ALT_PU_PLACE = {'D6': (132.0, 149.6, 270), 'R43': (132.0, 144.6, 90)}   # right of J5, above R35 / R36 (rev 0.17)


def place(hdr_1a, fuses=()):
    P = NA.placement()
    P['J1'] = (hdr_1a[0], hdr_1a[1], 0)
    for k, ref in enumerate(fuses):
        P[ref] = (8.0, 30.0 + 7.0 * k, 90)
    return P
