"""Hard points of the car, in metres. x = car's LEFT (US driver's side) is +, y = 0 at the FRONT axle and grows to the REAR, z = up from the ground.
Values marked # est are working values chosen so that all systems meet; the published ones are Mazda's."""
WHEELBASE = 2.265; TRACK_F = 1.410; TRACK_R = 1.430; LENGTH = 3.947; WIDTH = 1.675; HEIGHT = 1.224      # US car
Y_NOSE = -0.805; Y_TAIL = 3.142      # Mazda brochure 1995: overhangs 805 and 880 mm (tail 3 mm shorter for the US length)
TYRE_R = 0.2888; TYRE_W = 0.185; RIM_R = 0.1778; RIM_W = 0.1524; WHEEL_Z = 0.281; WHEEL_OFFSET = 0.045   # 185/60R14 on 14x6 +45
FW = (TRACK_F / 2, 0.0, WHEEL_Z); RW = (TRACK_R / 2, WHEELBASE, WHEEL_Z)     # left wheel centres
# engine: upright, crank along y, front of the engine to the front of the car. Intake is on the car's RIGHT (-x), exhaust on the LEFT (+x)
CRANK = (0.0, 0.345); BORE = 0.083; STROKE = 0.085; ROD = 0.133; PITCH = 0.091      # (x, z) of the crank; pitch est
CYL_Y = [-0.045, 0.046, 0.137, 0.228]                                              # cylinder 1 at the front; from Mazda's side elevation (jp95_xray_side), +-0.01
DECK_Z = CRANK[1] + 0.2215; HEAD_TOP_Z = DECK_Z + 0.1339; COVER_TOP_Z = HEAD_TOP_Z + 0.054     # est
BLOCK_Y = (-0.100, 0.290); PULLEY_FRONT_Y = -0.2055; BELL_Y = 0.305                      # est; bell housing face
CAM_X = (-0.0735, 0.0735); CAM_Z = DECK_Z + 0.1255                                   # intake cam, exhaust cam; from the manual's drawings, and the 145 x 8 mm belt closes with them
VALVE_TILT = 25                                                                    # est degrees from upright
# gearbox and driveline
GBOX_Y = (0.305, 1.066); MAIN_Z = 0.345; COUNTER = (0.0, 0.2765); SHIFT = (0.0, 1.088, 0.62)       # est: input/main shaft height, countershaft (x, z), top of the lever's turret
SHAFT_Y = (1.090, 2.025); DIFF = (0.0, 2.265, 0.300); DIFF_FLANGE = (0.0, 2.025, 0.272)          # est; flange scaled from the side view in Mazda's manual; both are the 1.6 car's (1990-93): from 1994 on the flange face is at y 1.977, driveline.py takes the 48 mm off
PPF_X = -0.110                                                                      # est; power plant frame runs right of the shaft
# body
FIREWALL_Y = 0.395; TOE_Y = 0.560;      # upper firewall (z 0.55 to 0.85, from the 1995 bay photo and Mazda's drawing, +-0.03); the toe board slopes back to TOE_Y at the floor
COWL_Y = 0.560; WS_BASE = (0.0, 0.500, 0.860); WS_TOP = (0.0, 1.080, 1.190)   # glass, from Mazda's side elevation, centre line; base corners about (0.66, 0.74); skin.py decides
FLOOR_Z = 0.205; RAIL_Z = 0.160; TUNNEL_TOP_Z = 0.450; TUNNEL_HW = 0.150; SILL_X = (0.640, 0.790); SILL_Z = (0.150, 0.334)  # roof beside the lever and cup holder, from two photos solved together, +-0.008 (0.480 under the arm rest box); sill flange, side photos, +-0.010
RADIATOR_Y = -0.420; TOWER_F = (0.4905, 0.027, 0.641); TOWER_R = (0.492, 2.311, 0.540)          # tops of the spring towers, left: x and spacing published (Mazda 1990 manual, underbody dimensions); front z +-0.015, rear z +-0.02 from Mazda's side photo
HEATER_PIPES = [(0.130, 0.632), (0.190, 0.632)]      # est from photos: (x, z) where the two heater pipes pass the firewall, 34 mm holes
DOOR_Y = (0.610, 1.765); SEAT_L = (0.350, 1.500, 0.250); SEAT_R = (-0.350, 1.500, 0.250); HEADREST = (1.835, 0.850, 1.010)            # doors from side photos (seams at mid height, +-0.02); seat est
STEER = (0.350, 1.077, 0.771); STEER_R = 0.185; COLUMN_TILT = 19                                    # est wheel centre
BULKHEAD_Y = 1.823; BULKHEAD = ((1.677, 0.205), (1.823, 0.548)); SEAT_BOLTS = [(0.205, 1.128, 0.250), (0.532, 1.128, 0.250), (0.212, 1.527, 0.243), (0.575, 1.527, 0.243)]; TRUNK_FLOOR_Z = 0.420; TANK = (0.0, 2.040, 0.455); TANK_FLANGE = ((1.773, 0.344), (2.263, 0.468)); TANK_TOP = ((1.930, 0.573), (2.200, 0.625)); TANK_LOW = (1.855, 0.259); FILLER = (2.475, 0.805); BATTERY = ((2.58, 0.54), (2.77, 0.74)); SPARE = ((2.112, 0.569), (2.628, 0.684))                                # est
# rough outer skin until body.glb is there: y, top z on the centre line, half width, z of the widest line
SKIN = [(-0.79, .50, .30, .42), (-0.70, .625, .58, .45), (-0.55, .675, .69, .48), (-0.30, .735, .775, .52), (0.0, .790, .825, .56), (0.30, .840, .820, .56), (0.50, .880, .815, .55),
        (1.0, .885, .820, .55), (1.56, .890, .830, .55), (2.0, .890, .835, .57), (2.265, .880, .8375, .58), (2.60, .850, .800, .58), (2.90, .800, .720, .57), (3.05, .740, .620, .55), (3.157, .50, .45, .45)]
# second generation, 1999-2005: only the body differs here; skin.py gives its surface and edges by itself (see JOINTS.md). Published: length, width, height
import os as _os
if int(_os.environ.get('CAR_YEAR') or 1996) >= 1999:
    LENGTH = 3.945; WIDTH = 1.676; HEIGHT = 1.228; Y_NOSE = -0.805; Y_TAIL = 3.140
    DOOR_Y = (0.616, 1.769); SILL_X = (0.640, 0.804); SILL_LINE_Z = 0.267; SILL_LOW_Z = 0.166      # seams at mid height, door's lower edge, sill's lower edge: from the solved photos, +-5 mm
    HIGH_LAMP = (0.0, 3.032, 0.802); PLATE = (0.0, 3.028, 0.645); TRUNK_LOCK = (-0.200, 3.025, 0.578); ANTENNA = (0.648, 2.751, 0.793); TAIL_PIPE = (-0.514, 0.267)      # middle of the high brake lamp's slot, of the plate on the recess floor, lock, antenna (now left), pipe (x, z)
