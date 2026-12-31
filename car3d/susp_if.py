"""Where chassis pieces meet: subframes, arms, uprights, hubs, dampers, steering. Metres, car axes (see hard.py). Owner: system `suspension`.
LEFT side is given; the right side is the mirror (x -> -x) unless a name says otherwise. Use:  from susp_if import *
Published: bolt patterns and damper tops (Mazda workshop manual, underbody dimensions; y = station - 0.621 from the side elevation, z = height + 0.104 worked out), angles, springs, rack stroke.
Traced: arm lengths and pivots, from the manual's plan views and exploded drawings, fitted to its camber and caster tables, checked on the maker's side elevation of the 1.8 car; about +-5 mm. Everything at normal ride height, wheels straight."""
import math, os
from hard import TRACK_F, TRACK_R, WHEELBASE, WHEEL_Z, WHEEL_OFFSET, STEER, COLUMN_TILT

# ---- front corner ----------------------------------------------------------------------------------------------------
F_WHEEL = (TRACK_F / 2, 0.0, WHEEL_Z)                    # wheel centre
F_WHEEL_FACE = TRACK_F / 2 + WHEEL_OFFSET                # x of the plane the road wheel is clamped to = outer face of the disc's hat (.750)
F_HUB_FACE = F_WHEEL_FACE - .0065                        # x of the hub flange's outer face; the 6.5 mm hat of the disc sits between
F_LBJ = (.6587, -.006, .166); F_UBJ = (.6146, .0117, .386)          # ball centres: kingpin 11 1/3 deg, caster 4.6 deg
F_LOW = ((.329, .018, .172), (.329, .348, .172))         # lower arm axis: centres of the front and rear bush (cam bolts along y)
F_UP = ((.360, -.096, .3645), (.360, .118, .3455))       # upper arm axis: front and rear bush; one long bolt through both
F_TRE = (.664, -.111, .2015)                             # ball centre of the tie rod end (in front of the axle)
F_DAMPER_LOW = (.5560, -.0030, .2080)                    # damper eye on the lower arm, bolt along y
F_DAMPER_TOP = (.4905, .0270, .6410)                     # centre of the top mount where it touches the tower from below (published)
F_TOP_STUDS_R = .0480; F_TOP_STUDS_DIR = (.0, 1.0)       # two M8 studs of the top mount, this far from its centre, along (x, y)
F_TOP_HOLE_R = .0310                                     # opening of the tower round the mount's neck
F_SPINDLE_AXIS = (1, 0, 0)                               # camber drawn as 0
F_CALIPER_BOLTS = ((.6830, .0905, .3440), (.6830, .1000, .2380))    # two M12 holes of the upright (behind the axle), bolts along x, heads inboard; contact face for the caliper bracket is x = .6830, bracket outside
F_SHIELD_FACE = .6700                                    # x of the upright's face the splash shield bolts to; three M6 at radius
F_SHIELD_BOLTS = [(.6700, .038 * math.cos(math.radians(a)), WHEEL_Z + .038 * math.sin(math.radians(a))) for a in (75, 195, 315)]; F_SHIELD_HOLE_R = .0315
F_ABS_RING = (.6805, .0365, .008)                        # sensor wheel pressed on the hub's inner end: x centre, inner radius, width (outer radius about .042)
F_ABS_SENSOR = (.6805, -.0290, WHEEL_Z + .0330)          # sensor tip points here from inboard/front; boss on the upright beside it
# ---- rear corner -----------------------------------------------------------------------------------------------------
R_WHEEL = (TRACK_R / 2, WHEELBASE, WHEEL_Z); R_WHEEL_FACE = TRACK_R / 2 + WHEEL_OFFSET; R_HUB_FACE = R_WHEEL_FACE - .0065
R_LOW_OUT = ((.655, 2.193, .176), (.655, 2.337, .176))   # lower arm's two outer bushes (one long bolt through the upright)
R_LOW_IN = ((.248, 2.100, .198), (.248, 2.430, .198))    # its inner bushes, cam bolts along y
R_UP_OUT = (.600, 2.200, .395)                           # bush in the top of the upright (leans inboard and forward, in front of the damper), bolt along y; fork of the upper arm round it
R_UP_IN = ((.390, 2.160, .392), (.390, 2.370, .392))     # upper arm's inner bushes
R_DAMPER_LOW = (.561, 2.318, .186); R_DAMPER_TOP = (.492, 2.311, .540)       # behind the half shaft; top x, y published, z from the side elevation, +-.02
R_CALIPER_BOLTS = ((.6900, 2.1700, .3270), (.6900, 2.1680, .2260))  # two M10 ears of the upright, IN FRONT of the axle, bolts along x, heads inboard; bracket face x = .6900
R_BEARING = (.6980, .0370, .0370)                        # wheel bearing: x centre, outer radius, width
R_SPLINE = (.6640, .7700)                                # half shaft stub runs through the hub between these x; spline outer radius
R_SPLINE_R = .0130; R_SHAFT_SHOULDER = .6640             # outer joint's shoulder rests on the bearing inner ring / hub end here (x)
R_HUB_NUT = (.7560, .0190)                               # nut seat on the hub: x, radius of the nut's collar (M22; hub nut belongs to `driveline`)
R_SHIELD_FACE = .7130; R_SHIELD_R = .0430                # shield is pressed on the upright's round collar: x, radius
R_ABS_SENSOR = (.6500, 2.2650, WHEEL_Z + .0560)          # sensor on the upright's inner side, reads the ring on the outer drive joint
# ---- front subframe (steel) --------------------------------------------------------------------------------------------
F_SUB_STUDS = ((.406, -.029, .394), (.406, .041, .394))  # M12 studs of the body rail through the subframe's top pad; pad top z = F_PAD_Z, nuts below. Rail underside sits on the pad
F_PAD_Z = .4040                                          # published 290 is the stud's end: the pad's top lies about 10 mm higher
F_SUB_REAR = ((.300, .396, .267), (.300, .518, .183))    # two bolts from below into weld nuts of the sloping rail; the ear's top face touches the rail at these z
F_BEAM = dict(x=(-.250, .250), y=(-.002, .090), z=(.146, .188))      # lower cross beam: the engine and its pan must stay above z .190 here, above z .245 in front of it (rack)
F_SUB_INNER_X = .262                                     # behind the mount perches (y .190 to .440) the subframe's inside stays outside this |x|
ENGINE_PERCH = dict(centre=(.178, .148, .253), axis=(.5, 0, -.866), size=(.075, .080))    # = ENGINE_MOUNT_L of engine_if; top face of the perch, 12 mm hole, nut from below
PERFORMANCE_ROD_Y = .522                                 # 1994-97 cross rod between the rear bolts, z about .175
# ---- rear subframe ------------------------------------------------------------------------------------------------------
R_SUB_STUDS = ((.400, 2.072, .413), (.400, 2.446, .423)) # M12 studs of the body rail; pad top z = R_PAD_Z, nuts below
R_PAD_Z = .4250
DIFF_MOUNTS = (.255, 2.305, .398)                        # centre of the differential carrier's rubber mount: a stud points DOWN from the subframe's cup here, M12, mount hangs below; z = underside of the cup
R_SUB_CLEAR = dict(x=.225, y=(2.12, 2.42), z=.375)       # room for the differential: nothing of the subframe inside |x|, y, below z (cross beams run at y 2.085 and 2.445)
R_BEAM_Y = (2.085, 2.445)                                # middle of front and rear cross beam, each 60 mm deep, z .365 to .420
# ---- anti-roll bars -----------------------------------------------------------------------------------------------------
F_ARB_BOX = ((.370, -.301, .378), (.370, -.245, .378))   # two M8 weld nuts under the bracket below each front rail (published first one); bracket is ours, bolted to the rail's side at z .43
F_ARB_Y = -.273; F_ARB_D = .019; R_ARB_D = .012 if int(os.environ.get('CAR_YEAR', 1996)) < 1994 else .011          # rear bar 12 mm to 1993 (1990 manual), 11 mm after
R_ARB_MOUNT = (.330, 2.492, .335)                        # clamp of the rear bar on the rear beam's back
# ---- steering --------------------------------------------------------------------------------------------------------------
RACK = dict(y=-.056, z=.200, x_clamp=(-.192, .131), r=.0225)    # rack housing axis along x, in front of the beam, below the crank pulley
RACK_STROKE = .1210; RACK_BALL_X = .306                  # stroke lock to lock (published); inner tie rod ball at rest
PINION = ((.215, -.0445, .1912), (.2560, .0345, .2932))  # pinion axis: beside the rack bar, top of the splined end
JOINT_LOW = (.2710, .0640, .3310)                        # centre of the lower joint of the intermediate shaft
JOINT_UP = (STEER[0], .3450, STEER[2] - (STEER[1] - .3450) * math.tan(math.radians(COLUMN_TILT)))  # centre of the upper joint, in the engine bay: the column runs straight on through the firewall (side elevation)
FIREWALL_SHAFT_HOLE_R = .036                             # the column's shaft passes the firewall on the column's own axis (from STEER along -COLUMN_AXIS, y about .40 to .46); free radius with its boot
COLUMN_AXIS = (0, math.cos(math.radians(COLUMN_TILT)), math.sin(math.radians(COLUMN_TILT)))        # towards the driver
_on = lambda d: tuple(round(STEER[i] - COLUMN_AXIS[i] * d, 4) for i in range(3))
COLUMN_TOP = _on(.040); WHEEL_SEAT = _on(.036)           # end of the column tube; cone seat of the steering wheel (M14 nut)
COLUMN_BRACKET = _on(.372)                               # upper bracket: two slotted ears 0.065 left and right of this point, bolted UP to the dash beam (M8)
COLUMN_LOWER_BRACKET = _on(.610)                         # lower bracket: two ears 0.055 left and right, bolted to the pedal bracket / bulkhead
COLUMN_TUBE_R = .0230; LOCK_AT = _on(.170)               # column tube; where the ignition lock housing clamps on
HOSE_PORTS = dict(pressure=(.2130, .0020, .2660), back=(.2520, -.0170, .2460))  # power steering unions on the valve housing (hoses belong to `cooling` up to here)

# ---- 1999-2005: another front end (Mazda 1999 workshop manual: camber and caster table, steering axis 11 deg 38 min; US brochure: roll centre 20 mm lower). Front track 1405 with offset 45, 1415 with offset 40 ----
if int(os.environ.get('CAR_YEAR', 1996)) >= 1999:         # inner pivots, subframes, rack, bars and the whole rear corner stay; ball centres solved from that table, +-5 mm like the rest
    TRACK_F = 1.405; F_WHEEL_FACE = .7475; F_HUB_FACE = F_WHEEL_FACE - .0065; _in = lambda p: (round(p[0] - .0025, 5), *p[1:])          # hub, disc, caliper and upright stand 2.5 mm further in
    F_WHEEL = (TRACK_F / 2, 0.0, WHEEL_Z); F_LBJ = (.6562, -.0079, .1709); F_UBJ = (.6127, .0135, .3823); F_TRE = (.6615, -.1110, .2051); F_DAMPER_LOW = (.5560, -.0030, .2114)
    F_CALIPER_BOLTS = tuple(_in(p) for p in F_CALIPER_BOLTS); F_SHIELD_FACE -= .0025; F_SHIELD_BOLTS = [_in(p) for p in F_SHIELD_BOLTS]; F_ABS_RING = _in(F_ABS_RING); F_ABS_SENSOR = _in(F_ABS_SENSOR)

# ---- boolean with a check, for the two systems that build on this file (from susp_if import _cut) --------------------------------
def _volume(me):
    import numpy as np
    if not len(me.polygons): return 0.
    me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v = v - v.mean(0)
    t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t); a, b, c = v[t.reshape(-1, 3)].transpose(1, 0, 2); return float((a * np.cross(b, c)).sum() / 6)
def _cracks(me):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); n = sum(len(e.link_faces) & 1 for e in bm.edges); bm.free(); return n
def _cut(o, tools, op='DIFFERENCE', keep=False):
    """lib.cut, but the volume must come out possible: the exact solver now and then drops a whole piece, or leaves a crack, without a word. Then the other solver is asked; if that fails too it is printed."""
    import bpy, lib
    tools = tools if isinstance(tools, (list, tuple)) else [tools]; lib.apply(o)
    for t in tools:
        lib.apply(t); a, b = _volume(o.data), _volume(t.data)
        if b < 0: t.data = t.data.copy(); t.data.flip_normals(); b = -b          # a tool turned inside out
        e = 2e-3 * max(abs(a), abs(b)); me = o.data.copy(); n = _cracks(me); lo, hi = (max(a, b), a + b) if op == 'UNION' else (a - b, a); first = None
        for solver in ('EXACT', 'MANIFOLD'):
            o.data = me.copy(); lib.mod(o, 'BOOLEAN', operation=op, object=t, solver=solver); lib.apply(o); v = _volume(o.data)
            if lo - e <= v <= hi + e and _cracks(o.data) <= n: break
            first = first or o.data
        else: o.data = first; print('BOOLEAN DOUBTFUL', o.name, t.name, op, 'cm3: %.3f with %.3f gives %.3f' % (a * 1e6, b * 1e6, v * 1e6)); continue
        if solver != 'EXACT': print('boolean: other solver used for', o.name, [round(q, 3) for q in o.data.vertices[0].co], op, '%.3f with %.3f cm3 gives %.3f' % (a * 1e6, b * 1e6, v * 1e6))
    if not keep: [bpy.data.objects.remove(t) for t in tools]
    return o
