"""case.py: printed ECU cases shaped like the stock ones, for the current boards and the boards ordered in November 2026.

  python case/case.py [name ...]     writes <name>/*.stl (turned the way they print), gauge.stl and assembly.step   (needs CadQuery; boards.json from boards.py)

Two shapes, as Mazda had them:
  frame   1989-95: a frame open on both sides and two lids
  shell   1996-2005: a deep shell with sunk corners over the parts, and one lid under the board
Sizes in mm from the board's top left corner, component side up, harness header at the top: x right, y down, z up from the board's underside.
In the solid models y points the other way (up), so that they are not mirror images. What was measured, and how well: README.md.
"""
import json, os, sys
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); REV = '0.2'
DATA = json.load(open(os.path.join(HERE, 'boards.json')))

T = 1.6                                    # board thickness
WALL, GAP = 2.4, 0.45                      # case wall; between the wall and the board's edge
FLOOR = -4.6                               # inside of the lower lid: below the MAP sensor's strap (-3.6) and the screw heads (-3)
LID = 3.0                                  # lid thickness where the screws go
INSERT, DEEP, FREE = 5.6, 9.0, 4.5         # M4 heat-set insert: hole, depth; M4 clearance
POST = 5.2                                 # radius of the screw posts
PAD = 8.0                                  # bracket pads: solid from the outside of the wall
M5, M5_DEEP = 6.4, 6.0                     # M5 heat-set insert, 5.8 mm long, for the stock brackets: hole, depth
# The stock brackets' M5 screws, in pairs, one high and one low. Solved from photographs of bare stock cases, good to about 1 mm.
REAR_L, REAR_R = (10.2, 21.3), (142.9, 132.6)       # rear wall: x of the outer and the inner hole; high-low at the left end, low-high at the right
SIDE, SIDE_FRAME = (153.8, 143.3), (156.9, 146.5)   # heat-sink side, near the header: low, high; measured from the rear wall, because one bracket spans both
REAR_L_FRAME, REAR_R_FRAME = (11.1, 21.4), (142.3, 131.9)                         # the same on the 1989-95 case
HEAD = (11.3, 21.8)                                 # header end, left of the header: low, high; x
LEFT = (148.7, 138.3)                               # left side, 1996-97 only: high, low; from the rear wall

FRAME, SHELL = dict(top=24.1, bottom=-2.0), dict(top=24.5, bottom=0.0)       # inside height over the board; lower edge of the walls
# x, y of the four lid screws where the board has notches for them (stock 1989-95 positions, from the scan of an open case)
NOTCH = [(5.05, 2.3), (148.95, 2.3), (5.05, 156.4), (148.95, 156.4)]

# rear openings: x0, x1, height above the board's underside (all open downwards, so the board can go in from below)
NEW_REAR = [('sensor', 32.7, 45.4, 11.6), ('add-on', 47.4, 71.9, 11.6), ('usb', 73.8, 86.2, 7.4)]        # the strips between them: 2 mm
ONE_REAR = [('sensor', 32.7, 45.4, 11.6), ('add-on', 51.4, 71.9, 11.6), ('usb', 73.8, 86.2, 7.4)]        # the combined boards: the add-on plug has 16 pins
OLD_REAR = [('sensor', 17.8, 34.2, 12.6), ('air', 47.0, 60.0, 9.6), ('usb', 73.0, 87.0, 7.4)]
SPECS = {
    'new-1989-95': dict(kind='frame', boards=['new-1989-95'], x=(-2.95, 156.95), y=(-6.5, 165.4), rear=NEW_REAR, hose=[(114.9, 7.7, 10, 10)], blank=None),
    'new-1996-2000': dict(kind='shell', boards=['new-1996-97', 'new-1999-2000'], y=(-7.0, None), rear=NEW_REAR, hose=[(114.9, 7.7, 10, 10)], blank=None, left=True),
    'new-2001-05': dict(kind='shell', boards=['new-2001-05'], y=(-7.0, None), rear=NEW_REAR, hose=[(114.9, 7.7, 10, 10)], blank=None, front_pad=(6, 32)),
    # the combined boards (boards/drafts/one-board): the same outline and plugs, the MAP sensor 12.2 mm further left, a shorter add-on plug
    'one-1989-95': dict(kind='frame', boards=['new-1989-95'], x=(-2.95, 156.95), y=(-6.5, 165.4), rear=ONE_REAR, hose=[(102.7, 7.7, 10, 10)], blank=None),
    'one-1996-2000': dict(kind='shell', boards=['new-1996-97', 'new-1999-2000'], y=(-7.0, None), rear=ONE_REAR, hose=[(102.7, 7.7, 10, 10)], blank=None, left=True),
    'one-2001-05': dict(kind='shell', boards=['new-2001-05'], y=(-7.0, None), rear=ONE_REAR, hose=[(102.7, 7.7, 10, 10)], blank=None, front_pad=(6, 32)),
    'ordered-1989-95': dict(kind='frame', boards=['ordered-1989-93'], x=(-2.95, 156.95), y=(-6.5, 165.4), rear=OLD_REAR, hose=[(100, 7.7, 18, 10)], blank=(62, 85, 15, 20)),
    'ordered-1996-97': dict(kind='shell', boards=['ordered-1996-97'], y=(-10.45, None), rear=OLD_REAR, hose=[(100, 7.7, 18, 10)], blank=(62, 85, 15, 20), left=True),
    'ordered-1999-2000': dict(kind='shell', boards=['ordered-1999-2000'], y=(-10.45, None), rear=OLD_REAR, hose=[(100, 7.7, 18, 10)], blank=(62, 85, 15, 20)),
    'ordered-2001-05': dict(kind='shell', boards=['ordered-2001-05'], y=(-10.45, None), rear=OLD_REAR, hose=[(100, 7.7, 18, 10)], blank=(62, 85, 15, 20), front_pad=(6, 28)),
}


def box(x0, x1, y0, y1, z0, z1, r=0):
    b = cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, -y1, z0))
    return b.edges('|Z').fillet(r) if r else b


def cyl(x, y, r, z0, z1):
    return cq.Workplane('XY').circle(r).extrude(z1 - z0).translate((x, -y, z0))


def slot(x, z, w, h, y0, y1):
    """a round-ended hole through a front or rear wall"""
    s = cq.Workplane('XZ').slot2D(w, h) if w > h else cq.Workplane('XZ').circle(h / 2)
    return s.extrude(y1 - y0).translate((x, -y0, z))                # XZ extrudes towards -y, which is down the board


class Case:
    def __init__(self, name):
        s = self.s = SPECS[name]; self.name = name; b = self.b = DATA[s['boards'][0]]; self.frame = s['kind'] == 'frame'
        W, H = b['size']; z = FRAME if self.frame else SHELL
        self.x0, self.x1 = s.get('x') or (-GAP - WALL, W + GAP + WALL)
        self.y0, self.y1 = s['y'][0], s['y'][1] or H + GAP + WALL
        self.top, self.bottom = z['top'], z['bottom']; self.roof = self.top + WALL
        notched = b['outline'] and min(abs(p[0]) + abs(p[1]) for p in b['outline']) > 6          # the 1989-95 outline, with its corners cut out
        corner = lambda h: (h[0] < 10 or h[0] > W - 10) and (h[1] < 10 or h[1] > H - 10)
        self.lid_at = NOTCH if notched else [h for h in b['holes'].values() if corner(h)]
        self.board_at = [h for h in b['holes'].values() if notched or not corner(h)]
        h = b['header']; e = 3.5 if '353830' in h['type'] else 3.85
        self.hx = (h['pads_x'][0] - e - 1.0, h['pads_x'][1] + e + 1.0)                            # header opening: the housing and 1 mm each side
        self.low = 1.1 if '353830' in h['type'] else 4.7                                          # the lid's tongue closes the opening up to here
        self.back = h['y'] - 7.0                                                                  # back of the two-row header's housing

        zh = 19.1 if self.frame else 20.2; zl = zh - 10; new = 'ordered' not in name; e = self.y1; side, rl, rr = (SIDE_FRAME, REAR_L_FRAME, REAR_R_FRAME) if self.frame else (SIDE, REAR_L, REAR_R)
        self.m5 = {'rear, left end': ('rear', [(rl[0], zh)] + ([(rl[1], zl)] if new else [])),      # ordered boards: the wideband plug is where the low one was
                   'rear, right end': ('rear', [(rr[0], zl), (rr[1], zh)]), 'heat-sink side': ('right', [(e - side[0], zl), (e - side[1], zh)])}
        if self.frame or s.get('front_pad'):
            self.m5['header end'] = ('front', [(HEAD[0], zl), (HEAD[1], zh)])
        if s.get('left'):
            self.m5['left side'] = ('left', [(e - LEFT[0], zh), (e - LEFT[1], zl)])

    def bore(self, wall, at, z, d, deep, out=1):
        """a round hole into one of the four walls, from the outside"""
        if wall in ('rear', 'front'):
            return slot(at, z, d, d, self.y1 - deep, self.y1 + out) if wall == 'rear' else slot(at, z, d, d, self.y0 - out, self.y0 + deep)
        c = cq.Workplane('YZ').circle(d / 2).extrude(deep + out); return c.translate(((self.x0 - out) if wall == 'left' else self.x1 - deep, -at, z))

    def lid_deep(self, x, y, z0):
        """depth of a lid screw's insert hole; shorter in the corner where a bracket's low M5 insert sits right beside it"""
        return min(DEEP, self.m5['heat-sink side'][1][0][1] - M5 / 2 - 1 - z0) if x > 77 and y < 77 else DEEP

    def gauge(self):
        """thin copies of the walls with the bracket holes, to hold against a stock ECU; laid side by side, outside up"""
        zt = self.top if self.frame else self.roof; g = None; at = 0
        for wall in dict.fromkeys(w for w, _ in self.m5.values()):
            a, b = (self.x0, self.x1) if wall in ('rear', 'front') else (self.y0, self.y1); h = [q for w, hs in self.m5.values() if w == wall for q in hs]
            if wall in ('front', 'left'):
                b = a + 45
            m = (lambda u: b - u) if wall in ('front', 'right') else (lambda u: u - a)                  # as seen from outside the wall
            p = cq.Workplane('XY').box(b - a, zt - self.bottom, 2, centered=False)
            for u, z in h:
                p = p.cut(cq.Workplane('XY').circle(2.75).extrude(4).translate((m(u), z - self.bottom, -1)))
            p = p.translate((0, at, 0)); at += zt - self.bottom + 4; g = p if g is None else g.add(p)
        return g

    # ------------------------------------------------------------------ the part round the board
    def body(self):
        x0, x1, y0, y1 = self.x0, self.x1, self.y0, self.y1; frame = self.frame; zt = self.top if frame else self.roof
        o = box(x0, x1, y0, y1, self.bottom, zt, 9 if not frame else 8)
        inner = box(x0 + WALL, x1 - WALL, y0 + WALL, y1 - WALL, self.bottom - 1, self.top + (1 if frame else 0), 5.5)
        if not frame:
            o = o.edges('>Z').fillet(1.2)                                                       # leaves a 1.2 mm lip over the header opening
            for x, y in self.lid_at:                                                              # the sunk corners
                a = (x0 - 1, x0 + 8) if x < 77 else (x1 - 8, x1 + 1); c = (y0 - 1, y + (3 if self.s.get('left') and x < 77 else 4)) if y < 77 else (y - 4, y1 + 1)
                o = o.cut(box(*a, *c, 14, zt + 1)); g = WALL
                inner = inner.cut(box(a[0], a[1] + (g if x < 77 else 0), c[0], c[1] + g, 14 - g, zt) if x < 77 and y < 77 else
                                  box(a[0] - (g if x > 77 else 0), a[1] + (g if x < 77 else 0), c[0] - (g if y > 77 else 0), c[1] + (g if y < 77 else 0), 14 - g, zt))
            for x, y in [h for h in self.board_at if h[0] > 146 and 60 < h[1] < 90][:1]:          # and the one over the side screw
                o = o.cut(box(x - 2.5, x1 + 1, y - 6, y + 6, 14, zt + 1)); inner = inner.cut(box(x - 2.5 - WALL, x1 + 1, y - 6 - WALL, y + 6 + WALL, 14 - WALL, zt))
        s = o.cut(inner); keep = box(x0 + .5, x1 - .5, y0 + .5, y1 - .5, self.bottom, zt, 7.5).intersect(o)
        # posts: board screws and lid screws, from the board's upper side (or the lower lid) to the top
        add = []
        for x, y in self.board_at:
            p = cyl(x, y, POST, T, zt)
            if x < 12 or x > 142:                                                                 # joined to the side wall
                p = p.union(box(x0 + 1, x, y - POST, y + POST, T + .4, zt) if x < 77 else box(x, x1 - 1, y - POST, y + POST, T + .4, zt))
            elif y < 12 and frame:                                                               # 1989-95: joined to the front wall
                p = p.union(box(x - 4, x + 4, y0 + 1, y, T + .4, zt))
            add.append(p)
        for x, y in self.lid_at:
            z0 = self.bottom if frame or self.b['outline'][0][1] > 9 or self.lid_at is NOTCH else T
            p = cyl(x, y, POST, z0, zt if frame else 14); a = (x0 + 1, x) if x < 77 else (x, x1 - 1); c = (y0 + 1, y) if y < 77 else (y, y1 - 1)
            add.append(p.union(box(*a, *c, z0, zt) if frame else box(*a, *c, z0, 14)))
        # bracket pads
        pads = [(x0, x0 + PAD, 10, 34), (x1 - PAD, x1, 3, 34), (x0, x0 + PAD, 116, 137), (x1 - PAD, x1, 116, 137),
                (5, 32, y1 - PAD, y1), (126, 150, y1 - PAD, y1)] if 'ordered' not in self.name else [
                (x0, x0 + PAD, 10, 34), (x1 - PAD, x1, 3, 34), (x0, x0 + PAD, 116, 137), (x1 - PAD, x1, 116, 137),
                (5, 16, y1 - 6.4, y1), (127.5, 150, y1 - 6.4, y1)]                                      # the MAP sensor lies closer to this wall
        if self.s.get('front_pad'):
            pads.append((*self.s['front_pad'], y0, y0 + PAD))
        if frame:
            pads.append((6, 30, y0, y0 + PAD)) if self.hx[0] > 31 else None
        for a0, a1, b0, b1 in pads:
            add.append(box(a0, a1, b0, b1, 4.4 if frame else 6.0, zt))
        if frame and self.back:                                                                   # the stock frame's bar behind the header, over its pins
            add.append(box(self.board_at[0][0], self.board_at[1][0], self.back + .5, self.back + 7, 17.0, zt))
        else:                                                                                     # ribs under the roof, like the casting's
            for x in (38.5, 77, 115.5):
                add.append(box(x - .8, x + .8, 38, y1 - 1, self.top - 1.8, zt))
            for y in (55, 90, 125):
                add.append(box(x0 + 1, x1 - 1, y - .8, y + .8, self.top - 1.8, zt))
        for p in add:
            s = s.union(p.intersect(keep))
        # holes
        for x, y in self.board_at:
            s = s.cut(cyl(x, y, INSERT / 2, T - .1, T + DEEP))
        for x, y in self.lid_at:
            z0 = T if (not frame and self.lid_at is not NOTCH) else self.bottom
            s = s.cut(cyl(x, y, INSERT / 2, z0 - .1, z0 + self.lid_deep(x, y, z0)))
            s = s.cut(cyl(x, y, INSERT / 2, zt - DEEP, zt + .1) if frame else cyl(x, y, 2.2, T, 14.1 if self.lid_deep(x, y, z0) == DEEP else T + .1))
        s = s.cut(box(*self.hx, y0 - 1, y0 + WALL + .5, self.bottom - 1, self.top + (1 if frame else 0)))
        for _, a, c, h in self.s['rear']:
            s = s.cut(box(a, c, y1 - WALL - 3, y1 + 1, self.bottom - 1, h))
        for x, z, w, h in self.s['hose']:
            s = s.cut(slot(x, z, w, h, y1 - WALL - 3, y1 + 1))
        if self.s['blank']:
            a, c, z0, z1 = self.s['blank']                                                        # thin spot to cut out for the add-on header's leads
            s = s.cut(box(a, c, y1 - WALL - .1, y1 - .8, z0, z1))
        for wall, hs in self.m5.values():                                                         # the stock brackets' screws
            for at, z in hs:
                s = s.cut(self.bore(wall, at, z, M5, M5_DEEP + (.5 if wall == 'rear' and 'ordered' in self.name else 0)))
        return s

    # ------------------------------------------------------------------ lids
    def lid(self, lower=True):
        """drawn as the lower lid; the upper one (frame only) is the same plate the other way up, with a flatter dish"""
        x0, x1, y0, y1 = self.x0, self.x1, self.y0, self.y1; zr = self.bottom if lower else -self.top; dish = (FLOOR if lower else zr - .8)
        out = min(dish - WALL, zr - LID - .6); r = 8 if self.frame else 9
        d = 2.0; s = box(x0, x1, y0, y1, zr - LID, zr, r).edges('<Z').chamfer(d - .1)      # prints without support but for the corners

        def plan(d, k):
            p = box(x0 + d, x1 - d, y0 + d, y1 - d, -60, 60, 4)
            for x, y in self.lid_at:                                                              # keeps clear of the corner screws
                a = (x0 - 1, x + k) if x < 77 else (x - k, x1 + 1); c = (y0 - 1, y + k) if y < 77 else (y - k, y1 + 1)
                p = p.cut(box(*a, *c, -61, 61, 3))
            return p
        s = s.union(plan(d, 5.0).intersect(box(x0, x1, y0, y1, out, zr - 1)))
        s = s.cut(plan(d + WALL, 5.0 + WALL).intersect(box(x0, x1, y0, y1, dish, zr + 1)))
        if lower and not self.frame:                                                              # solder joints near the board's edge
            s = s.cut(plan(WALL + .3, 5.5).intersect(box(x0, x1, y0 + WALL + .3, y1 - WALL - .3, -1.2, 1)))
        if lower:                                                                                 # the board screws' heads
            for x, y in self.board_at:
                rim = box(x0 + .05, x1 - .05, y0 + .05, y1 - .05, out, zr - .5, r)
                s = s.union(cyl(x, y, 7.2, FLOOR - 1.2, zr - .5).intersect(rim)).cut(cyl(x, y, 4.8, -3.4, zr + 1))
        for x, y in self.lid_at:
            s = s.cut(cyl(x, y, FREE / 2, -60, 60))
            if self.frame:                                                                        # countersunk, as stock
                s = s.cut(cq.Workplane('XY').circle(4.4).workplane(offset=2.3).circle(FREE / 2).loft().translate((x, -y, zr - LID)))
        if lower:
            c = .3; s = s.union(box(self.hx[0] + c, self.hx[1] - c, y0, y0 + WALL, zr - 1, self.low))
        return s

    def parts(self):
        p = {('frame' if self.frame else 'shell'): self.body(), ('lid-bottom' if self.frame else 'lid'): self.lid()}
        if self.frame:
            p['lid-top'] = self.lid(False).rotate((77, 0, 0), (77, 1, 0), 180)                     # turned over: x mirrors about the board's middle, z changes sign
        return p


def flat(part, name):
    """the way it prints: shell on its roof, frame on its top edge, lids on their outside"""
    s = part.rotate((0, 0, 0), (1, 0, 0), 180) if name in ('shell', 'frame', 'lid-top') else part
    b = s.val().BoundingBox(); return s.translate((-b.xmin, -b.ymin, -b.zmin))


if __name__ == '__main__':
    for n in sys.argv[1:] or list(SPECS):
        c = Case(n); d = os.path.join(HERE, n); os.makedirs(d, exist_ok=True); a = cq.Assembly(name=n)
        for k, p in c.parts().items():
            v = p.val(); q = p.solids().size(); bb = v.BoundingBox()
            assert q == 1 and v.isValid(), (n, k, q, v.isValid())
            cq.exporters.export(flat(p, k), os.path.join(d, k + '.stl'), tolerance=.05, angularTolerance=.2)
            a.add(p, name=k, color=cq.Color(.25, .27, .29) if 'lid' not in k else cq.Color(.5, .53, .56))
            print(f'{n:18s} {k:10s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:5.1f} mm  {p.val().Volume() / 1000:6.1f} cm3')
        a.export(os.path.join(d, 'assembly.step')); cq.exporters.export(c.gauge(), os.path.join(d, 'gauge.stl'), tolerance=.05, angularTolerance=.2)
