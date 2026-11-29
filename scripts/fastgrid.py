"""fastgrid.py: load fastgrid.c (compiled on first use with the system C compiler into ~/.cache/miata-ecus, keyed by
the source's hash, so nothing is built into the repo) and wrap its two functions for numpy arrays.

    dt_octile(goal2d)                         -> float32 grid: steps to the nearest goal cell, obstacles ignored
    astar(free, via, own, goal, lcost, via_layers, h, G, VIA, BEND, plane, limit[, soft, SOFT])
                                              -> (cells as (layer, j, i) array, cost) or (None, reason)
                                                 soft: float grid, a blocked cell's extra cost per mm (0 = never)
free / own / goal are uint8 arrays shaped (layers, ny, nx); via is (ny, nx)."""
import ctypes
import hashlib
import os
import subprocess

import numpy as np

_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fastgrid.c')
_lib = None


def lib():
    global _lib
    if _lib is None:
        src = open(_SRC, 'rb').read()
        d = os.path.join(os.path.expanduser('~'), '.cache', 'miata-ecus')
        os.makedirs(d, exist_ok=True)
        so = os.path.join(d, f'fastgrid-{hashlib.sha256(src).hexdigest()[:16]}.so')
        if not os.path.exists(so):
            tmp = so + f'.{os.getpid()}.tmp'
            subprocess.run(['cc', '-O3', '-march=native', '-shared', '-fPIC', '-o', tmp, _SRC, '-lm'], check=True)
            os.replace(tmp, so)
        L = ctypes.CDLL(so)
        P = np.ctypeslib.ndpointer
        L.dt_octile.argtypes = [ctypes.c_int, ctypes.c_int, P(np.uint8, flags='C'), P(np.float32, flags='C')]
        L.dt_octile.restype = None
        L.astar.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, P(np.uint8, flags='C'), P(np.uint8, flags='C'),
                            P(np.uint8, flags='C'), P(np.uint8, flags='C'), P(np.float32, flags='C'),
                            P(np.uint8, flags='C'), ctypes.c_void_p, ctypes.c_float, ctypes.c_float, ctypes.c_float,
                            ctypes.c_int, ctypes.c_int64, ctypes.POINTER(ctypes.c_float), P(np.int32, flags='C'),
                            ctypes.c_int64, ctypes.c_void_p, ctypes.c_float]
        L.astar.restype = ctypes.c_int64
        _lib = L
    return _lib


def dt_octile(goal2d):
    g = np.ascontiguousarray(goal2d, dtype=np.uint8)
    ny, nx = g.shape
    d = np.empty((ny, nx), dtype=np.float32)
    lib().dt_octile(nx, ny, g, d)
    return d


def astar(free, via, own, goal, lcost, via_layers, h, G, VIA, BEND, plane, limit, soft=None, SOFT=0.0):
    nl, ny, nx = free.shape
    c = lambda a, t=np.uint8: np.ascontiguousarray(a, dtype=t)
    free, via, own, goal = c(free), c(via), c(own), c(goal)
    lcost, via_layers = c(lcost, np.float32), c(via_layers)
    hp = None if h is None else c(h, np.float32)
    sp = None if soft is None else c(soft, np.float32)
    out = np.empty(nl * nx * ny if nl * nx * ny < 4_000_000 else 4_000_000, dtype=np.int32)
    cost = ctypes.c_float()
    n = lib().astar(nx, ny, nl, free, via, own, goal, lcost, via_layers,
                    None if hp is None else hp.ctypes.data_as(ctypes.c_void_p), G, VIA, BEND, 1 if plane else 0,
                    int(limit), ctypes.byref(cost), out, len(out),
                    None if sp is None else sp.ctypes.data_as(ctypes.c_void_p), SOFT)
    if n < 0:
        return None, {-1: 'no path', -2: 'limit', -3: 'path too long'}[int(n)]
    s = out[:n].astype(np.int64)
    return np.stack([s // (nx * ny), (s % (nx * ny)) // nx, s % nx], axis=1), cost.value
