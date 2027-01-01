#!/usr/bin/env python3
"""Lay the MAP sensor's 3D model over a photo of the real part, to see whether it has the real shape.

  python scripts/map_photo_check.py <photo.jpg> <out.png>      needs trimesh, cascadio, scipy, OpenCV

The photo is LCSC's second one of C90152 (MPX5700AP), 900 x 900: https://www.lcsc.com/product-detail/C90152.html . It is LCSC's,
so it is not in this repository. The part stands on a 1 mm grid: the crossings of its red 1 cm lines give the camera, the two
mounting holes and the barb's tip the part's place. Left: the model's edges in yellow on the photo. Right: the model itself.
The leads differ: straight on the photo, bent for the board on the model.
"""
import os, sys
import cascadio, cv2, numpy as np, trimesh
from scipy.optimize import least_squares

PHOTO, OUT = sys.argv[1:3]
STEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'boards', '3dmodels', 'MPX5700AP_867B_Flat.step')
# (cm along the right ruler, cm along the left ruler): pixel
GRID = {(0, 0): (451.5, 733.5), (1, 0): (593.5, 639), (2, 0): (731, 546), (3, 0): (863.5, 456), (0, 1): (307, 643), (0, 2): (165, 555.5),
        (0, 3): (26, 470), (1, 1): (446.5, 552.5), (3, 1): (717.5, 374), (1, 3): (172.5, 385)}
# part: mm from the middle between the holes, right, toward the barb, up from the seat: pixel
PART = {(-11.555, 0, 8): (335, 194), (11.555, 0, 8): (653.3, 386.7), (4.06, 19.8, 6.25): (824, 188)}


def proj(f, R, t, X):
    Y = (R @ np.asarray(X, float).T).T + t
    return Y[:, :2] / Y[:, 2:] * f + 450, Y


def camera():
    X = np.array([(a * 10, b * 10, 0) for a, b in GRID], float); x = np.array(list(GRID.values())); best = None
    for f0 in (1500, 3000, 6000):
        _, r, t = cv2.solvePnP(X, x, np.array([[f0, 0, 450], [0, f0, 450], [0, 0, 1.]]), None)
        s = least_squares(lambda q: (proj(q[0] * 1000, cv2.Rodrigues(q[1:4])[0], q[4:], X)[0] - x).ravel(), np.r_[f0 / 1000, r.ravel(), t.ravel()], x_scale=[1, 1, 1, 1, 10, 10, 50])
        best = s if best is None or s.cost < best.cost else best
    print(f'grid: {np.sqrt(2 * best.cost / len(x)):.1f} px off on average')
    return best.x[0] * 1000, cv2.Rodrigues(best.x[1:4])[0], best.x[4:]


f, R, t = camera(); up = np.sign((-R.T @ t)[2])


def place(q, X):                                        # the part flat on the grid: two shifts and a turn
    c, s = np.cos(q[2]), np.sin(q[2])
    return np.column_stack([q[0] + X[:, 0] * c - up * X[:, 1] * s, q[1] + X[:, 0] * s + up * X[:, 1] * c, up * X[:, 2]])


X, x = np.array(list(PART), float), np.array(list(PART.values()))
fit = min((least_squares(lambda q: (proj(f, R, t, place(q, X))[0] - x).ravel(), [15, 15, a]) for a in np.arange(0, 6.3, .7)), key=lambda s: s.cost)
print('holes and barb: px off', np.abs(fit.fun).round(1).tolist(), '(one pixel is about 0.05 mm)')
glb = OUT + '.glb'; cascadio.step_to_glb(STEP, glb, tol_linear=.01, tol_angular=.15); sc = trimesh.load(glb); os.remove(glb)
m = trimesh.util.concatenate([sc.geometry[g].copy().apply_transform(M) for M, g in (sc.graph[n] for n in sc.graph.nodes_geometry)])
V = place(fit.x, m.vertices * 1000 + [0, 3.81, 0]); uv, Y = proj(f, R, t, V); F = m.faces; S = 2
im = cv2.resize(cv2.imread(PHOTO), None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC); ren = im.copy()
N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
shade = 55 + 95 * np.abs(N @ (np.array([.3, -.5, .8 * up]) / .99))
for i in np.argsort(-Y[F].mean(1)[:, 2]):
    cv2.fillConvexPoly(ren, (uv[F[i]] * S * 16).astype(np.int32), [float(shade[i])] * 3, cv2.LINE_8, 4)
edge = cv2.morphologyEx(ren, cv2.MORPH_GRADIENT, np.ones((3, 3))).max(2); ov = im.copy()
ov[(edge > 45) & (np.abs(ren.astype(int) - im).sum(2) > 0)] = (0, 230, 255)
cv2.imwrite(OUT, np.hstack([ov[140:1240, 340:1720], ren[140:1240, 340:1720]]))
