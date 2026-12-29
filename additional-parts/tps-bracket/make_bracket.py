"""The 1989-93 throttle sensor bracket, 6061 aluminum: writes the STEP file for the machine shop, an STL for a test print
and the drawing. Needs cadquery and matplotlib. usage: make_bracket.py [original TPS_Mount.STL, to check against]
Origin: throttle shaft centre, on the face against the throttle body. Sizes in mm. Fit taken from "Mazda Miata NA Variable
TPS Mount" by nicholaschase29 (thingiverse.com/thing:3414132, CC BY)."""
import sys, math, os
import cadquery as cq
OUT = os.path.dirname(os.path.abspath(__file__))
T_EAR, T = 3.8, 10.16                 # ears; whole part (sets how deep the shaft reaches into the sensor: keep)
BORE, NOSE, NOSE_DEEP = 10.2, 15.2, 2.55     # shaft (8 mm) clearance; recess for the sensor's nose and O-ring (Bosch: 15.1 D10, at least 2.3 deep)
BOLT = (30.5, -24.5)                  # sensor screws, above and below the shaft, tapped M4 through (Bosch data sheet, 0 280 122 001)
R_SLOT, W_SLOT, A_SLOT, SPAN = 34.89, 4.4, 53.0, 16.8   # slots: radius, width, direction, degrees between end centres
R_DISC, R_EAR, W_EAR = 21.2, 42.4, 22.0

def base():
    w = cq.Workplane('XY').circle(R_DISC).extrude(T_EAR)
    for a in (A_SLOT, A_SLOT + 180):
        ear = cq.Workplane('XY').rect(R_EAR, W_EAR).extrude(T_EAR).translate((R_EAR / 2, 0, 0)).intersect(cq.Workplane('XY').circle(R_EAR).extrude(T_EAR))
        w = w.union(ear.edges('|Z').edges(cq.selectors.BoxSelector((30, -20, -1), (50, 20, 9))).fillet(2.5).rotate((0, 0, 0), (0, 0, 1), a))
    return w
def hull(circles, h):
    (y0, r0), rest = circles[0], circles[1:]; s = cq.Workplane('XY').center(0, y0).circle(r0).extrude(h)
    for y, r in rest:                 # straight flanks, tangent to both circles
        d = abs(y - y0); k = math.asin((r0 - r) / d); g = 1 if y > y0 else -1; c, n = math.cos(k), math.sin(k)
        q = [(r0 * c, y0 + g * r0 * n), (r * c, y + g * r * n), (-r * c, y + g * r * n), (-r0 * c, y0 + g * r0 * n)]
        s = s.union(cq.Workplane('XY').polyline(q).close().extrude(h)).union(cq.Workplane('XY').center(0, y).circle(r).extrude(h))
    return s
b = base().union(hull([(0, 12.8), (BOLT[0], 6.6), (BOLT[1], 6.6)], T))
b = b.cut(cq.Workplane('XY').circle(BORE / 2).extrude(T)).cut(cq.Workplane('XY').workplane(offset=T - NOSE_DEEP).circle(NOSE / 2).extrude(NOSE_DEEP))
b = b.cut(cq.Workplane('XY').pushPoints([(0, y) for y in BOLT]).circle(3.3 / 2).extrude(T))
for a in (A_SLOT, A_SLOT + 180):
    p = lambda r, d: (r * math.cos(math.radians(a + d)), r * math.sin(math.radians(a + d))); h = SPAN / 2; i, o = R_SLOT - W_SLOT / 2, R_SLOT + W_SLOT / 2
    s = cq.Workplane('XY').moveTo(*p(i, -h)).threePointArc(p(i, 0), p(i, h)).lineTo(*p(o, h)).threePointArc(p(o, 0), p(o, -h)).close().extrude(T)
    b = b.cut(s).cut(cq.Workplane('XY').pushPoints([p(R_SLOT, -h), p(R_SLOT, h)]).circle(W_SLOT / 2).extrude(T))
v = b.val(); print('solids', len(b.solids().vals()), 'valid', v.isValid(), 'volume mm3', round(v.Volume()), 'mass g', round(v.Volume() * 2.70e-3, 1), 'box', [round(x, 2) for x in (v.BoundingBox().xlen, v.BoundingBox().ylen, v.BoundingBox().zlen)])
cq.exporters.export(b, OUT + '/tps_bracket.step'); cq.exporters.export(b, OUT + '/tps_bracket_test_print.stl', tolerance=.02, angularTolerance=.05)

# ---- drawing
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
fig, (ax, ay) = plt.subplots(1, 2, figsize=(16.5, 11.7), gridspec_kw=dict(width_ratios=[3, 1.05])); K = dict(color='black', lw=1.4)
def edges(sel, z):
    for e in b.faces(sel).edges().vals():
        q = e.positions([i / 40 for i in range(41)])
        if abs(q[0].z - z) < 1e-6 and abs(q[20].z - z) < 1e-6: ax.plot([k.x for k in q], [k.y for k in q], **K)
edges('>Z', T); edges('|Z', T_EAR); edges('|Z', T - NOSE_DEEP)
for y in BOLT: ax.add_patch(Circle((0, y), 2.0, fill=False, lw=.6)); ax.plot([-9, 9], [y, y], 'k-.', lw=.4)
ax.plot([-46, 46], [0, 0], 'k-.', lw=.4); ax.plot([0, 0], [-46, 46], 'k-.', lw=.4)
D = dict(arrowprops=dict(arrowstyle='<->', lw=.7), annotation_clip=False)
def dim_v(x, y0, y1, t):
    ax.annotate('', (x, y0), (x, y1), **D); ax.text(x + .8, (y0 + y1) / 2, t, fontsize=10, va='center')
    for y in (y0, y1): ax.plot([0, x], [y, y], 'k', lw=.3)
dim_v(42, 0, BOLT[0], '%.2f' % BOLT[0]); dim_v(42, BOLT[1], 0, '%.2f' % -BOLT[1])
def note(t, xy, to): ax.annotate(t, xy, to, fontsize=10, arrowprops=dict(arrowstyle='->', lw=.7), va='center')
u = lambda r, d: (r * math.cos(math.radians(d)), r * math.sin(math.radians(d)))
note('2 x tapped M4 x 0.7, through', (-2, BOLT[0] + 1.5), (-40, 44)); note('Ø%.1f through\nØ%.1f x %.2f deep, from this side' % (BORE, NOSE, NOSE_DEEP), u(NOSE / 2, 200), (-54, -8))
note('2 x slot %.1f wide on R%.2f\n%.1f° between end centres' % (W_SLOT, R_SLOT, SPAN), u(R_SLOT, A_SLOT - 5), (24, 46)); note('R%.1f' % R_EAR, u(R_EAR, 242), (-38, -38)); note('ears %.1f thick' % T_EAR, u(27, 232), (-52, -22)); note('R%.1f' % R_DISC, u(R_DISC, 160), (-40, 18)); note('R12.8', u(12.8, 175), (-30, 5)); note('2 x R6.6', (4.7, BOLT[1] - 4.6), (14, -38))
ax.plot([0, u(48, A_SLOT)[0]], [0, u(48, A_SLOT)[1]], 'k-.', lw=.4); ax.text(5, 14.5, '%.0f° from\nhorizontal' % A_SLOT, fontsize=8, ha='center')
ax.text(-52, -44, 'ear width %.1f, corners R2.5' % W_EAR, fontsize=10)
ax.set_xlim(-56, 50); ax.set_ylim(-50, 50); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('Seen from the sensor side', fontsize=11)
# side view, shaft axis horizontal
y1 = v.BoundingBox().ymax
ay.add_patch(Rectangle((0, -y1), T_EAR, 2 * y1, fill=False, lw=1.4)); ay.add_patch(Rectangle((0, BOLT[1] - 6.6), T, BOLT[0] - BOLT[1] + 13.2, fill=False, lw=1.4))
for r, x0, x1 in ((BORE / 2, 0, T - NOSE_DEEP), (NOSE / 2, T - NOSE_DEEP, T)): [ay.plot([x0, x1], [s * r] * 2, 'k--', lw=.8) for s in (1, -1)]
ay.plot([T - NOSE_DEEP] * 2, [-NOSE / 2, NOSE / 2], 'k--', lw=.8)
for y in BOLT: [ay.plot([0, T], [y + s * 2.0] * 2, 'k--', lw=.8) for s in (1, -1)]
for x0, x1, y, t in ((0, T_EAR, -y1 - 4, '%.1f' % T_EAR), (0, T, y1 + 4, '%.2f' % T)): ay.annotate('', (x0, y), (x1, y), **D); ay.text(x1 + 1, y, t, fontsize=10, va='center')
ay.text(-3, 0, 'throttle body side', rotation=90, va='center', fontsize=9); ay.text(T + 2, 0, 'sensor side', rotation=90, va='center', fontsize=9)
ay.set_xlim(-8, 20); ay.set_ylim(-50, 50); ay.set_aspect('equal'); ay.axis('off'); ay.set_title('From the side', fontsize=11)
fig.text(.04, .03, 'Throttle position sensor bracket, 1989-93 Mazda MX-5 Miata 1.6      Aluminum 6061-T6, black anodized, threads masked      All sizes mm, ±0.1; the two M4 holes to the bore ±0.05, recess Ø15.2 ±0.05\nBreak all edges 0.3. Inside corners up to R3 are fine. No machining needed on the throttle body face beyond facing flat within 0.1.      PROTOTYPE: not yet tried on a car', fontsize=10)
fig.subplots_adjust(left=.02, right=.98, top=.95, bottom=.09, wspace=.02); fig.savefig(OUT + '/tps_bracket_drawing.pdf'); fig.savefig(OUT + '/tps_bracket_drawing.png', dpi=85)

if len(sys.argv) > 1:                 # is every part of it inside the printed mount that fits the car?
    import trimesh
    import numpy as np
    from shapely.geometry import Polygon
    a = trimesh.load(sys.argv[1]); a.merge_vertices(); n = trimesh.load(OUT + '/tps_bracket_test_print.stl')
    # a pure turn (determinant +1), never a mirror: its x, y (height), z become -x, z, y here
    M = np.array([[-25.4, 0, 0, 33.098], [0, 0, 25.4, -39.166], [0, 25.4, 0, 0], [0, 0, 0, 1.]]); assert np.linalg.det(M[:3, :3]) > 0; a.apply_transform(M)
    for z in (1.5, 7.0, 9.0):
        A, N = ([Polygon(q[:, :2]) for q in sorted(m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete, key=lambda q: -Polygon(q[:, :2]).area)] for m in (a, n))
        f = lambda L: sorted((round(h.centroid.x, 1) + 0., round(h.centroid.y, 1) + 0., round(h.area)) for h in L[1:])
        print('height', z, ': outside the printed mount', round(N[0].difference(A[0].buffer(.05)).area, 2), 'of', round(N[0].area), 'mm2 | holes', f(N), '| printed', f(A))
