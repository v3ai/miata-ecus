"""Shared bits for the 1996-2005 motherboards: same building blocks as the NA boards, each with its own
harness header, on the outline and case holes of the stock 1996-2005 board."""
import mb_common as C
import mb_na6 as NA

DAUGHTER = NA.DAUGHTER
# The stock 1996-2005 board (research/stock_ecu_hole_patterns.md): a plain rectangle with a screw in each corner and one on
# the right edge. Measured from photographs of opened stock ECUs, not yet with calipers on a case. The stock board is
# 154.0 x 159.0 to 159.1 mm; the origin is its header end.
W, H, R = 154.0, 159.0, 7.0
OUTLINE = [
    ('L', (R, 0.0), (W - R, 0.0)), ('A', (W - R, 0.0), (W, R), (W - R, R)),
    ('L', (W, R), (W, H - R)), ('A', (W, H - R), (W - R, H), (W - R, H - R)),
    ('L', (W - R, H), (R, H)), ('A', (R, H), (0.0, H - R), (R, H - R)),
    ('L', (0.0, H - R), (0.0, R)), ('A', (0.0, R), (R, 0.0), (R, R)),
]
CASE_HOLES = {
    'H1': (5.08, 5.06), 'H2': (148.92, 5.06),        # corners, header end
    'H3': (148.92, 71.0),                            # right edge: held the stock board's heat sink too
    'H4': (5.08, 154.04), 'H5': (148.92, 154.04),    # corners, far end
}
HOLE_FP = {'H3': 'ecu_mb:MountingHole_M4_4.6mm_Pad7'}
HOLE_FP_CORNER = 'ecu_mb:MountingHole_M4_5.1mm_Pad7.4'
HOLES_TEXT = ('The four corner holes are 5.1 mm plated with a 7.4 mm pad, the side hole H3 is 4.6 mm with a 7 mm pad. All are tied '
              'to GND.')
UP = 2.5                            # the board is 2.5 mm shorter than the 1989-95 one: what stands on its bottom edge moves up
BOTTOM = ('J2', 'J5', 'J4', 'R2', 'R3', 'U4', 'U2', 'C1', 'C2', 'C3')
CASE_NOTE_MEASURED = (
    '**Measured from photographs, not yet checked on a case.** The outline, the five case holes and the header\'s place '
    'are those of the stock 1996-2005 board, worked out from photographs of opened stock ECUs; the stock '
    'pattern is the same on all these years ([how it was measured](../../../research/stock_ecu_hole_patterns.md)). Expect '
    'the holes to be right within about 0.5 mm and the header within about 1 mm. **Measure a stock board or fit one '
    'pilot board in the case before ordering more** (ORDERING.md, "Order in this sequence"). On the stock board the '
    'side screw H3 also goes through the foot of the heat sink, which this board does not have: fill that '
    'gap with washers, or leave the screw out. The height inside the case has not been measured.')

def build(header_fp, header_value, header_desc, harness, fuses=()):
    """parts for a year board: header, case holes, the common I/O, optional fused 12 V feeds"""
    C.parts.clear()
    C.add('J1', header_value, header_fp, '', harness, header_desc)
    for ref in CASE_HOLES:
        C.add(ref, 'M4', HOLE_FP.get(ref, HOLE_FP_CORNER), '', {1: 'GND'}, 'Case mounting boss, M4 x 10')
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


ALT_PU_PLACE = {'D6': (138.5, 129.0, 270), 'R43': (138.5, 124.0, 90)}   # right of the MAP sensor (rev 0.18)


def place(hdr_1a, fuses=()):
    P = {k: v for k, v in NA.placement().items() if k not in NA.CASE_HOLES}
    P.update({k: (x, y, 0) for k, (x, y) in CASE_HOLES.items()})
    for ref in BOTTOM:
        x, y, a = P[ref]
        P[ref] = (x, round(y - UP, 2), a)
    P['J1'] = (hdr_1a[0], hdr_1a[1], 0)
    for k, ref in enumerate(fuses):
        P[ref] = (8.0, 30.0 + 7.0 * k, 90)
    return P
