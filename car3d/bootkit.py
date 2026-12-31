"""Rain channel round the boot opening of 1999-2005 (body_nb.py): the sheet of deck and quarters folds down beside the lid, its upright inner edge carries the rubber seal."""
import numpy as np
A = lambda v: np.array(v, float)
def channel(te, ts, rear, y1, dz=.026):
    """te, ts: seam of the lid in front (any order) and at the side (front to rear). rear: the seal's line round the rear corner, after the side. y1: where the outer edge ends at the lamp."""
    te = te[np.argsort(te[:, 0])]; hz = lambda P, i, v, k: np.interp(v, P[:, i], P[:, k]); f = lambda x: A([x, hz(te, 0, x, 1), hz(te, 0, x, 2)]); g = lambda y: A([hz(ts, 1, y, 0), y, hz(ts, 1, y, 2)])
    O = [f(x) for x in np.linspace(0, .40, 21)]; I = [p + [0, .022, -dz] for p in O]; s0 = g(2.51); a, c = I[-1], s0 + [-.026, 0, -dz]; b = A([c[0], a[1] + .004, (a[2] + c[2]) / 2])
    O += [f(x) for x in np.linspace(.41, te[-1, 0], 9)] + [g(y) for y in np.linspace(ts[0, 1] + .004, 2.50, 6)]; I += [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t ** 2 for t in np.linspace(0, 1, 17)[1:-1]]
    sd = [g(y) for y in np.linspace(2.51, 2.83, 17)]; O += sd; I += [p + [-.026, 0, -dz] for p in sd]; O += [g(y) for y in np.linspace(2.845, y1, 9)]; w = A([I[-1], *rear]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]; I += [A([np.interp(t, l / l[-1], w[:, k]) for k in range(3)]) for t in np.linspace(0, 1, 10)[1:]]
    O, I = A(O), A(I); I = np.stack([np.convolve(np.pad(I[:, k], 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid') for k in range(3)], 1); I[:3, 0] = O[:3, 0]; d = (I - O) * [1, 1, 0]; d /= np.linalg.norm(d, axis=1)[:, None]; fl = np.minimum(I[:, 2] - .0112, O[:, 2] - .016); Z = lambda P, z: np.stack([P[:, 0], P[:, 1], z], 1)
    return [Z(O - d * .0022, O[:, 2] - .010), Z(O - d * .0020, fl + .004), Z(O + d * .002, fl), Z(I - d * .0035, fl), Z(I - d * .0005, fl + .003), Z(I - d * .0005, I[:, 2] + .001)]
N_FRONT = 21      # points of the front run; the rest belongs to the quarter
SEAL_NB = [(0, 2.939), (.12, 2.945), (.25, 2.948), (.35, 2.955), (.40, 2.955), (.44, 2.940)]; SEAL_NB_Z = .763
