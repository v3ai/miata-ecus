"""check.py [name ...]: does each board go in, does everything have room, does it print? Exits with 1 if anything fails.   (CadQuery, trimesh, scipy)

  goes in    the board, the daughterboard and every part, each as its box, moved in from below: nothing may touch the frame or shell on the way
  lids       the same boxes and the board screws' heads (M4, 8 x 3 mm) against the lids; room = the smallest gap to a part, lid or body
             combined boards (one-*): also every real part near the board's edge or over 15 mm high, from viewer/n<year>_parts.json (viewer/build_all.sh)
  plugs      a straight way from outside to the header, the sensor plug, USB-C and the hose
  brackets   the M5 inserts for the stock brackets: whole wall round each, clear of other inserts and of the board's parts
  print      one closed solid a piece, fits a 180 mm bed, walls at least 1.5 mm (0.8 mm at the thin spot and where edges run out)
"""
import json, os, sys
import cadquery as cq, numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import case as C


MAP_ONE = -12.2                       # the combined boards: the MAP sensor's place against the current motherboards'


def things(key, dx_map=0):
    """{name: (x0, y0, z0, x1, y1, z1)} for one motherboard with its daughterboard on it"""
    b = C.DATA[key]; age = key.split('-')[0]; d = C.DATA['daughterboard-' + age]; W, H = b['size']; out = {}
    for r, p in b['parts'].items():
        out[r] = p
    x0, y0, z0, x1, y1, z1 = out.pop('J1'); three = '353830' in b['header']['type']; y = b['header']['y']; P = b['header']['pads_x']
    back = y - (12.1 if three else 7.0); out['header pins'] = (P[0] - 1, back, -2.4, P[1] + 1, y + 1, 14.9)
    if three:
        out['header'] = (x0, y0, 1.6, x1, back, z1)
    else:                                                                                # the housing stands on low feet that reach past its ends
        out['header'] = (P[0] - 3.85, y0, 5.5, P[1] + 3.85, back, z1); out['header feet'] = (x0, back - 8.5, 1.6, x1, back, 5.6)
    x0, y0, z0, x1, y1, z1 = out.pop('U2'); x0 += dx_map; x1 += dx_map                                               # MAP sensor: body 8 mm, strap under the board, leads, hose barb
    if age == 'new':
        out['MAP body'] = (x0, y0 + 4, 1.6, x1, y1 - 11, z1); out['MAP leads'] = (112 + dx_map, y0, -2, 126 + dx_map, y0 + 4, 3.4); out['MAP barb'] = (112.4 + dx_map, y1 - 11.2, 5.2, 117.4 + dx_map, y1, 10.2)
        out['MAP strap'] = (x0 + 2, y0 + 11.5, z0, x1 - 2, y0 + 16.5, 0)
    else:
        out['MAP body'] = (x0 + 11, y0, 1.6, x1 - 4, y1, z1); out['MAP leads'] = (x1 - 4, 135.2, -2, x1, 148.9, 3.4); out['MAP barb'] = (x0, 135.5, 5.2, x0 + 11.2, 148.6, 10.2)
        out['MAP strap'] = (125.3, y0 + 2, z0, 130.4, y1 - 2, 0)
    for r in ('J2', 'J3'):                                                               # plugs on the board's edge: only the pins go through it
        if r in out:
            x0, y0, z0, x1, y1, z1 = out.pop(r); out[r] = (x0, y0, 1.6, x1, y1, z1); out[r + ' pins'] = (x0, y0, z0, x1, y0 + 7, 1.6)
    if 'J5' in out and age == 'ordered':
        q = out['J5']; out['J5'] = (q[0], q[1], -1.6, q[3], q[4], 21.0)                  # the ribbon's socket on the 2 x 8 header, with its strain relief
    if age == 'new':                                                                     # J2 and J5, JST PUD: 8.5 mm and the plug's 0.4 mm lip (JST's drawing)
        q = out['J5']; q = [q[0] + (4 if dx_map else 0), *q[1:]]                           # the combined boards' add-on plug has 16 pins: 4 mm shorter on the left
        out['J5'] = (q[0], q[1], 1.6, q[3], q[4], 10.5); out['J5 pins'] = (q[0] + 1.3, q[1], -1.5, q[3] - 1.2, q[1] + 3.5, 1.6)
    dz = 1.6 if age == 'new' else 12.6; dx, dy = b['row1'][0] - d['row1'][0], b['row1'][1] - d['row1'][1]; w, h = d['size']
    out['daughterboard'] = (dx, dy, dz, dx + w, dy + h, dz + 1.6); top = max(p[5] for p in d['parts'].values())
    out['its parts'] = (dx, dy, dz + 1.6, dx + w, dy + h, dz + top)
    return out


def real_parts(name, key):
    """the combined board's own parts near its edge, or tall: {ref: box}. The big ones (harness header, MAP sensor, plugs) are in things()"""
    out = {}
    for y in {'new-1989-95': ('8993', '9495'), 'new-1996-97': ('9697',), 'new-1999-2000': ('9900',), 'new-2001-05': ('0105',)}[key] if name.startswith('one-') else ():
        d = json.load(open(os.path.join(HERE, '..', 'viewer', f'n{y}_parts.json'))); cx, cy = d['centre']; W, H = C.DATA[key]['size']
        for p in d['parts']:
            x0, z0, y0, x1, z1, y1 = p['box']; q = (x0 + cx, y0 + cy, z0, x1 + cx, y1 + cy, z1)
            if p['ref'] not in ('J201', 'U202', 'J202', 'J205') and (q[0] < 14 or q[1] < 14 or q[3] > W - 14 or q[4] > H - 14 or z1 > 15):
                out[f"{p['ref']} ({y})"] = q
    return out


def solid(b, grow=0, down=False):
    x0, y0, z0, x1, y1, z1 = b; g = grow; return C.box(x0 - g, x1 + g, y0 - g, y1 + g, -60 if down else z0 - g, z1 + g)


def vol(a, b):
    r = a.intersect(b); return sum(s.Volume() for s in r.solids().vals())


def run(name):
    c = C.Case(name); parts = c.parts(); body = parts['frame' if c.frame else 'shell']; lids = [p for k, p in parts.items() if 'lid' in k]; bad = []
    for key in c.s['boards']:
        b = C.DATA[key]; T = things(key, MAP_ONE if name.startswith('one-') else 0)
        plate = lambda z0, z1: cq.Workplane('XY').polyline([(x, -y) for x, y in b['outline']]).close().extrude(z1 - z0).translate((0, 0, z0))
        if vol(plate(-60, 1.59), body) > .01:
            bad.append(f'{key}: the board does not go in')
        if any(vol(plate(.01, 1.59), l) > .01 for l in lids):
            bad.append(f'{key}: the board touches a lid')
        room = {}
        for r, q in T.items():
            if vol(solid(q, down=True), body) > .01:
                bad.append(f'{key}: {r} hits the body on its way in')
            for l in lids:
                if vol(solid(q), l) > .01:
                    bad.append(f'{key}: {r} hits a lid')
            room[r] = min(body.val().distance(solid(q).val()), *(l.val().distance(solid(q).val()) for l in lids))
        for x, y in c.board_at:
            for l in lids:
                if vol(C.cyl(x, y, 4, -3, 0), l) > .01:
                    bad.append(f'{key}: no room for the screw head at {x}, {y}')
        h = T['header']
        e = 3.5 if '353830' in b['header']['type'] else 3.85; p = b['header']['pads_x']; way = (p[0] - e, p[1] + e, 1.7 if e == 3.5 else 5.5, h[5])
        ways = {'harness plugs': C.box(way[0], way[1], c.y0 - 40, h[1], way[2], way[3])}
        y1 = b['size'][1] + 1.2; q = T['J4']; x = (q[0] + q[3]) / 2; ways['USB-C plug'] = C.box(x - 6.2, x + 6.2, y1, y1 + 40, .1, 6.6)
        q = T['J2']; ways['sensor plug'] = C.box(q[0] - .4, q[3] + .4, y1, y1 + 40, .1, q[5] + .3)
        for x, z, w, hh in c.s['hose']:
            ways['hose'] = C.slot(x if w == hh else x - w / 2 + 5, z, 8.4, 8.4, y1, y1 + 40)
        if key.startswith('new'):
            q = T['J5']; ways['add-on plug'] = C.box(q[0] - .4, q[3] + .4, y1, y1 + 40, .1, q[5] + .3)
        if 'J3' in T:
            q = T['J3']; ways['air sensor plug'] = C.box(q[0] + 1, q[3] - 1, y1, y1 + 40, .1, q[5] + .5)
        for w, s in ways.items():
            if any(vol(s, p) > .01 for p in parts.values()):
                bad.append(f'{key}: the way of the {w} is blocked')
        real = real_parts(name, key)                                                         # half a millimetre round every one: all at once, then one by one if they touch
        whole = body.val().fuse(*(l.val() for l in lids)) if real else None
        if real and vol(cq.Workplane(cq.Compound.makeCompound([solid(q, .5).val() for q in real.values()])), cq.Workplane(whole)) > .01:
            bad += [f'{key}: {r} is less than 0.5 mm from the case' for r, q in real.items() if vol(solid(q, .5), cq.Workplane(whole)) > .01]
        if real:
            print(f'{name:18s} {key:18s} {len(real)} real parts near the edge or tall, 0.5 mm round each')
        near = sorted(room.items(), key=lambda kv: kv[1])[:4]; print(f'{name:18s} {key:18s} least room: ' + ', '.join(f'{r} {v:.2f}' for r, v in near))
    # the stock brackets' M5 inserts: open to the outside, held all round, clear of the other holes and of everything on the board
    holes = {f'lid screw {x}, {y}': C.cyl(x, y, C.INSERT / 2, z0, z0 + c.lid_deep(x, y, z0)) for x, y in c.lid_at for z0 in [C.T if not c.frame and c.lid_at is not C.NOTCH else c.bottom]}
    if c.frame:
        holes |= {f'upper lid screw {x}, {y}': C.cyl(x, y, C.INSERT / 2, c.top - C.DEEP, c.top) for x, y in c.lid_at}
    holes |= {f'board screw {x}, {y}': C.cyl(x, y, C.INSERT / 2, C.T, C.T + C.DEEP) for x, y in c.board_at}; least = 99.
    for n, (wall, hs) in c.m5.items():
        for at, z in hs:
            plug = c.bore(wall, at, z, C.M5, C.M5_DEEP, 0); ring = c.bore(wall, at, z, C.M5 + 1.6, C.M5_DEEP - .2, -.3).cut(c.bore(wall, at, z, C.M5 + .1, C.M5_DEEP + 1))
            full = vol(ring, body) / ring.val().Volume(); gap = min(plug.val().distance(h.val()) for h in holes.values()); least = min(least, gap)
            if vol(plug, body) > .01 or full < .97:
                bad.append(f'{n}, {at:.1f}: insert hole blocked or its wall broken ({full:.0%} there)')
            if gap < .5:
                bad.append(f'{n}, {at:.1f}: only {gap:.2f} mm to the next insert')
            tip = c.bore(wall, at, z, 5, 8.5, 0)                                          # a screw that sticks through by 2.5 mm
            for key in c.s['boards']:
                for r, q in things(key, MAP_ONE if name.startswith('one-') else 0).items():
                    if vol(tip, solid(q)) > .01:
                        bad.append(f'{key}: the screw at {n}, {at:.1f} reaches {r}')
    print(f'{name:18s} bracket inserts: {sum(len(h) for _, h in c.m5.values())}, least plastic to another insert {least:.2f} mm')
    names = list(parts)
    for i, a in enumerate(names):
        for b2 in names[i + 1:]:
            if vol(parts[a], parts[b2]) > .05:
                bad.append(f'{a} and {b2} run into each other')
    for k, p in parts.items():
        m = trimesh.load(os.path.join(HERE, name, k + '.stl')); ext = m.extents; rng = np.random.default_rng(1)
        if not m.is_watertight or len(m.split()) != 1 or max(ext[:2]) > 180:
            bad.append(f'{k}: mesh closed {m.is_watertight}, pieces {len(m.split())}, size {ext}')
        P, F = trimesh.sample.sample_surface(m, 9000, seed=1); N = m.face_normals[F]
        loc, ray, _ = m.ray.intersects_location(P - N * 1e-3, -N, multiple_hits=False); t = np.full(len(P), 99.); t[ray] = np.linalg.norm(loc - P[ray], axis=1)
        over = (m.face_normals[:, 2] < -.72) & (m.triangles_center[:, 2] > .3); print(f'{name:18s} {k:10s} thinnest 1 % of wall {np.quantile(t, .01):.2f}, least {t.min():.2f} mm; flat overhang {m.area_faces[over].sum() / 100:.1f} cm2')
        if np.quantile(t, .01) < 1.5 or t.min() < .7:
            bad.append(f'{k}: walls down to {t.min():.2f} mm')
    for b in bad:
        print('  FAIL', b)
    return not bad


if __name__ == '__main__':
    ok = [run(n) for n in sys.argv[1:] or list(C.SPECS)]
    print('OK' if all(ok) else 'FAIL'); sys.exit(0 if all(ok) else 1)
