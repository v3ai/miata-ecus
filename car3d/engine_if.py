"""Where the engine's pieces meet: cylinder block <-> head, water pump, belt drive, gearbox. Metres, car axes (see hard.py). Owner: system `block`.
Traced from the manual's drawings (deck view, front and rear views, end plate), scaled on the 91 mm bore pitch and the 221.5 mm deck height: about +-2 mm.
Reminder: intake = -x (car's right), exhaust = +x (car's left), front = -y. Use:  from engine_if import *"""
import math
from hard import CRANK, CYL_Y, DECK_Z, BLOCK_Y, BELL_Y, PULLEY_FRONT_Y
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
GASKET_T = .0012; GASKET_BORE = .0845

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
CRANK_SPROCKET = dict(teeth=23, pitch=.008, pitch_r=.02929, tip_r=.0286, tooth=.003, y=_y(-.0045, -.0290))     # belt 145 x 8 mm, round teeth; cam wheels 46 teeth, r .05857; at A = 0 a tooth centre stands at 12 o'clock
TIMING_BELT_Y = -.0165 + _Y; TIMING_BELT_W = .0220
PULLEY_R = .0665; ALT_BELT_Y = -.0370 + _Y; PS_BELT_Y = -.0485 + _Y; RIB_PITCH = .00285          # alternator + water pump belt inside, steering/air conditioning belt outside; four ribs each
PULLEY_Y = (-.0305 + _Y, PULLEY_FRONT_Y)

# ---- sides ----------------------------------------------------------------------------------------------------------
PAN_Z = CRANK[1] - .015                                                              # joint of block and oil pan
OIL_FILTER = (-.090, .160 + _Y, CRANK[1] + .085)                                          # centre of the filter seat on the intake side; axis along -x; seat at this x
ALT_PIVOT = (*_c(-.162, .006), -.002 + _Y)                                                # lower alternator bolt in the oil pump's arm: x, z, front y; bolt along y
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
CLUTCH_BOLT_R = .1165; FLYWHEEL_BOLT_R = .0305                                       # radii of the six clutch cover bolts and the six flywheel bolts
PILOT_BEARING = (*_y(.4370, .4480), .0175)                                           # y front, rear face, outer radius: 15 x 35 x 11 ball bearing in the FLYWHEEL's hub, flush with the hub's rear face (built by `block`)
