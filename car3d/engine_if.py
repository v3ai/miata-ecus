"""Where the engine's pieces meet: cylinder block <-> head, water pump, belt drive, gearbox. Metres, car axes (see hard.py). Owner: system `block`.
Traced from the manual's drawings (deck view, front and rear views, end plate), scaled on the 91 mm bore pitch and the 221.5 mm deck height: about +-2 mm.
Reminder: intake = -x (car's right), exhaust = +x (car's left), front = -y. Use:  from engine_if import *"""
import math, os, hard
from hard import CRANK, CYL_Y, DECK_Z, BLOCK_Y, BELL_Y, PULLEY_FRONT_Y
B6 = int(os.environ.get('CAR_YEAR', 1996)) < 1994                                     # 1990-93: the 1.6 (B6ZE)
# The 1.6: smaller bore and stroke in the same block height, and the cylinders 84 mm apart instead of 91 (est, +-1.5: Mazda's drawing of the head from above, scaled on the cams' distance, gives 85.5;
# the photos of six cars, scaled on the cover's width, give 82 to 84; the shorter block, about 22 mm, asks for 84). The gearbox end stays where it is, so the front of the engine stands 21 mm further back.
# Everything below is written for the 1.8 and closed up at the end by y16(); systems that build in the 1.8's lengths and close up themselves set hard.RAW before they import this file.
if B6: BORE, STROKE = .0780, .0836                                                   # 1994-97: hard.py (83 x 85 mm)
if B6 and not getattr(hard, 'RAW', 0): CYL_Y, BLOCK_Y, PULLEY_FRONT_Y = [-.045, .046, .137, .228], (-.100, .290), -.2055
SHORT = .021
_KN = [(-1., 0.)] + [(q, d) for k in range(3) for q, d in ((.091 * k + .0125, .007 * k), (.091 * k + .0335, .007 * k + .0035), (.091 * k + .0575, .007 * k + .0035), (.091 * k + .0785, .007 * k + .007))] + [(2., .021)]
def close_up(d):
    """Distance behind cylinder 1 on the 1.8 -> on the 1.6: what stands at a cylinder or a main bearing stays as it is, the webs between them give up 3.5 mm each."""
    for (a, u), (b, v) in zip(_KN, _KN[1:]):
        if d <= b: return d - (u + (v - u) * (d - a) / (b - a))
def open_up(d):
    """The other way round."""
    for (a, u), (b, v) in zip(_KN, _KN[1:]):
        if d <= b - v: return a + (d - a + u) * (b - a) / (b - v - a + u)
def y16(y): return close_up(y + .045) - .045 + SHORT                                 # car y of a place on the 1.8 -> the same place on the 1.6
def y18(y): return open_up(y + .045 - SHORT) - .045
_Y = CYL_Y[0] - .075                                                                # all y below were traced with cylinder 1 at .075; this moves them with the engine
_y = lambda *v: tuple(round(a + _Y, 4) for a in v)
_c = lambda x, z: (round(x, 4), round(CRANK[1] + z, 4))                               # (x, height above the crank) -> (x, z)

# ---- deck plane z = DECK_Z ------------------------------------------------------------------------------------------
BOLT_Y = [CYL_Y[0] - .0455 + .091 * k for k in range(5)]                             # rows of head bolts: before 1, between the cylinders, after 4
BOLT_X = .045
HEAD_BOLTS = [(s * BOLT_X, y) for y in BOLT_Y for s in (-1, 1)]                       # ten bolts: (x, y); [0] front intake side, [1] front exhaust side ...
HEAD_BOLT_D = .011; HEAD_BOLT_DEPTH = .060                                           # thread in the block; hole in the head .012-.013
DOWELS = [(-BOLT_X, BOLT_Y[0]), (-BOLT_X, BOLT_Y[4])]; DOWEL_D = (.0165, .0135); DOWEL_UP = .006     # ring dowels round these two bolts: outer/inner diameter, height above the deck
DECK_X = (-.074, .066)                                                              # sealing width of the deck (bulges to -.082 round the drains on the intake side)
# deck outline (x, y), front exhaust corner first, clockwise seen from above; the head and gasket may follow it
DECK_OUTLINE = [(x, y + _Y) for x, y in ((.079, .020), (.079, .030), (.062, .047), (.060, .150), (.060, .330), (.061, .368), (.066, .384), (.079, .392), (.079, .410),
                (-.079, .410), (-.079, .388), (-.064, .372), (-.063, .345), (-.080, .326), (-.082, .311), (-.080, .296), (-.063, .280), (-.066, .240), (-.072, .220), (-.066, .206),
                (-.062, .190), (-.062, .040), (-.079, .034), (-.079, .020))]
# water passages through deck, gasket and head: (x, y, length along y, width along x); a slot is a rounded rectangle, length == width = round hole
WATER = [(.0525, y + _Y, .019, .0095) for y in (.0985, .1480, .1880, .2350, .2800, .3300)] + [(.0530, .0600 + _Y, .011, .011), (.0530, .3660 + _Y, .011, .011)] \
      + [(-.0525, y + _Y, .019, .0095) for y in (.0560, .0965, .1480, .1880, .2800, .3300, .3690)] \
      + [(s * .0275, y, .0095, .0095) for y in BOLT_Y[1:4] for s in (-1, 1)] + [(s * .0230, .0268 + _Y, .0075, .0075) for s in (-1, 1)]      # between the bores; two in front of cylinder 1
# oil coming back from the head (open into the crankcase)
DRAINS = [(x, y + _Y, a, b) for x, y, a, b in ((.0615, .0395, .016, .016), (.0580, .3865, .014, .014), (-.0690, .3865, .021, .013), (-.0700, .3035, .024, .015))]
OIL_FEED = (-.0635, .2175 + _Y, .0050)                                                    # (x, y, d) pressed-in orifice: the only oil way up to the head, beside the middle bolt on the intake side
GASKET_T = .0012; GASKET_BORE = .0795 if B6 else .0845

# ---- front face y = FRONT_Y ------------------------------------------------------------------------------------------
FRONT_Y = BLOCK_Y[0]
WATER_PUMP = _c(0.0, .158)                                                          # (x, z) of the pump shaft
WATER_CAVITY = (*_c(0.0, .160), .046)                                                # open pump chamber in the block: x, z, radius
WATER_PUMP_BOLTS = [_c(-.041, .204), _c(.050, .175), _c(-.052, .121), _c(.025, .092)]   # M8, threads along y in the block
WATER_PUMP_LOW = .086                                                                # the pump body ends this far above the crank; the oil pump starts below
TENSIONER = _c(-.087, .172); IDLER = _c(.072, .178)                                  # (x, z) of the lock bolts, M10: both screw into the WATER PUMP body, as on the car
TENSIONER_R = .0275; IDLER_R = .0275
OIL_PUMP_BOLTS = [_c(-.067, .098), _c(-.095, .060), _c(-.041, .057), _c(.036, .057), _c(-.100, .008), _c(.103, .015)]
# front outline of the oil pump body (x, z)
OIL_PUMP_OUTLINE = [_c(*p) for p in ((-.122, -.015), (-.168, -.006), (-.176, .004), (-.172, .016), (-.158, .021), (-.110, .046), (-.106, .066), (-.090, .072), (-.080, .108), (-.066, .112), (-.054, .106), (-.028, .068), (.040, .070), (.052, .064), (.058, .050), (.098, .028), (.114, .024), (.118, .010), (.118, -.015),
                    (.062, -.015), (.052, -.034), (.034, -.050), (.012, -.058), (-.012, -.058), (-.034, -.050), (-.052, -.034), (-.062, -.015))]
OIL_PUMP_FACE_Y = FRONT_Y - .022                                                     # front of the pump round the crank seal
# belt drive on the crank nose (front is -y). Belt planes: the y of the middle of each belt
CRANK_SPROCKET = dict(teeth=23, pitch=.008, pitch_r=.02929, tip_r=.0286, tooth=.003, y=_y(-.0150, -.0395))     # belt 145 x 8 mm, round teeth; cam wheels 46 teeth, r .05857; at A = 0 a tooth centre stands at 12 o'clock
# where the drives stand along the engine: timing belt from a photo down on a 1996 engine without its cam cover (+-4 mm); accessory belts and pulleys from an engine photographed without its
# front covers, a pump photographed twice, the pulleys' spacing in Mazda's side photo (+-10 mm for the crank pulley, +-6 mm for the water pump's)
TIMING_BELT_Y = -.0270 + _Y; TIMING_BELT_W = .0220
PULLEY_R = .0665 if B6 else .0650; PULLEY_R_ALT = .0665 if B6 else .0735; ALT_BELT_Y = -.0600 + _Y; PS_BELT_Y = -.0790 + _Y; RIB_PITCH = .00285          # alternator + water pump belt inside, steering/air conditioning belt outside; four ribs each
PULLEY_Y = (-.0510 + _Y, PULLEY_FRONT_Y)          # rear and front edge of its rim
ALT_BELT_V = B6                                                                      # 1990-93: one plain V belt (12 mm wide at the top) in the alternator + water pump plane, its top edge flush with PULLEY_R; the other belt has four ribs in every year
V_GROOVE = ((-.0056, 0), (-.0020, -.0100), (.0020, -.0100), (.0056, 0))              # its groove: (along y, from the pulley's outer radius)

# ---- sides ----------------------------------------------------------------------------------------------------------
PAN_Z = CRANK[1] - .015                                                              # joint of block and oil pan
OIL_FILTER = (-.090, .160 + _Y, CRANK[1] + .085)                                          # centre of the filter seat on the intake side; axis along -x; seat at this x
ALT_PIVOT = (*_c(-.162, .006), -.025 + _Y)                                                # lower alternator bolt in the oil pump's arm: x, z, front y; bolt along y
CORE_PLUG_Z = CRANK[1] + .150                                                        # row of core plugs, both sides
# engine mounts: aluminium bracket on the block's side above the deep part of the pan, rubber block under it, stud down and out into the front subframe
ENGINE_MOUNT_BOLTS = [(.225 + _Y, _c(0, .040)[1]), (.225 + _Y, _c(0, .010)[1]), (.315 + _Y, _c(0, .010)[1])]      # (y, z) on the block, both sides
ENGINE_MOUNT_L = (.178, .268 + _Y, CRANK[1] - .092); ENGINE_MOUNT_R = (-.178, .268 + _Y, CRANK[1] - .092)  # foot of the rubber mount = its seat on the subframe
ENGINE_MOUNT_DIR_L = (.5, 0, -.866); ENGINE_MOUNT_DIR_R = (-.5, 0, -.866)              # way of the stud (M10, 25 mm long) out of that seat
DIPSTICK = (.083, .345 + _Y, CRANK[1] - .030)                                             # its tube enters the oil pan here, exhaust side, near the bell housing

# ---- rear face ------------------------------------------------------------------------------------------------------
REAR_Y = BLOCK_Y[1]; END_PLATE_Y = (BELL_Y - .0015, BELL_Y)                          # the 1.5 mm end plate lies between block and bell housing (front, rear face)
BELL_BOLTS_BLOCK = [_c(.060, .168), _c(-.093, .166), _c(-.182, .086), _c(.158, .008), _c(-.166, -.008)]    # (x, z); [2] goes through bell and starter only; the last two carry the locating dowels
BELL_BOLTS_PAN = [_c(.112, -.096), _c(.049, -.134), _c(-.020, -.142), _c(-.093, -.119)]                    # these hold bell housing and oil pan together
BELL_DOWELS = BELL_BOLTS_BLOCK[3:]; BELL_DOWEL_D = .014
STARTER = _c(-.141, .066); STARTER_HOLE_R = .034                                    # axis of the starter pinion, opening in the end plate
FLYWHEEL_R = .1385; RING_GEAR_R = .1430                                              # outer edge of the plate; tips of the ring gear
CRANK_FLANGE_Y = .4260 + _Y; FLYWHEEL_FACE_Y = .4490 + _Y                                      # rear of the crank flange; clutch friction face of the flywheel (rearward)
CLUTCH_BOLT_R = .1090 if B6 else .1165; FLYWHEEL_BOLT_R = .0305                                       # radii of the six clutch cover bolts and the six flywheel bolts
PILOT_BEARING = (*_y(.4370, .4480), .0175)                                           # y front, rear face, outer radius: 15 x 35 x 11 ball bearing in the FLYWHEEL's hub, flush with the hub's rear face (built by `block`)

# ---- plug wires: the two holders in the valley of the cam cover (built by `head`) and the wires in them (built by `intake`) -----------
VALLEY_Z = DECK_Z + .149                                                             # floor of the valley between the two humps; the discs of the plug boots lie on it
COMB = dict(y=_y(.2220, .3220), pitch=.0090, z=DECK_Z + .1678)                       # y of both combs; four slots at x = -1.5, -.5, .5, 1.5 times the pitch; z = middle of a wire lying in its slot

if B6 and not getattr(hard, 'RAW', 0):                                               # 1990-93: close up (see the top). The rubber mounts keep their place on the subframe
    CYL_Y, BOLT_Y, BLOCK_Y = [y16(y) for y in CYL_Y], [y16(y) for y in BOLT_Y], tuple(y16(y) for y in BLOCK_Y)
    HEAD_BOLTS, DOWELS, DECK_OUTLINE = [[(x, y16(y)) for x, y in q] for q in (HEAD_BOLTS, DOWELS, DECK_OUTLINE)]
    WATER, DRAINS = [[(x, y16(y), a, b) for x, y, a, b in q] for q in (WATER, DRAINS)]; OIL_FEED = (OIL_FEED[0], y16(OIL_FEED[1]), OIL_FEED[2])
    FRONT_Y, OIL_PUMP_FACE_Y, TIMING_BELT_Y, ALT_BELT_Y, PS_BELT_Y, PULLEY_FRONT_Y = [y16(y) for y in (FRONT_Y, OIL_PUMP_FACE_Y, TIMING_BELT_Y, ALT_BELT_Y, PS_BELT_Y, PULLEY_FRONT_Y)]
    CRANK_SPROCKET = {**CRANK_SPROCKET, 'y': tuple(y16(y) for y in CRANK_SPROCKET['y'])}; PULLEY_Y = tuple(y16(y) for y in PULLEY_Y)
    OIL_FILTER = (OIL_FILTER[0], y16(OIL_FILTER[1]), OIL_FILTER[2]); ALT_PIVOT = (*ALT_PIVOT[:2], y16(ALT_PIVOT[2])); ENGINE_MOUNT_BOLTS = [(y16(y), z) for y, z in ENGINE_MOUNT_BOLTS]
    COMB = {**COMB, 'y': tuple(y16(y) for y in COMB['y'])}
