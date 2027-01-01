# The 3D car: where to read what

- `SPEC.md`: files, units, how a system is built. `YEARS.md`: the model years. `JOINTS.md`: where systems meet. `PHOTOS.md`, `CREDITS.md`: sources.
- `run.sh` builds, `check.py` checks, `pack.py` puts the 1996-97 car into `viewer/car`, then `pack_years.py` the other years.

## Python modules for packing
`pack.py`, `pack_years.py` and `explain.py` need these (tried with Python 3.12). None of them goes onto the page.

| Module | Tried with | Licence | For |
|---|---|---|---|
| numpy | 2.5.5 | BSD-3-Clause (with parts under 0BSD, MIT, Zlib, CC0) | everything |
| scipy | 1.18.1 | BSD-3-Clause | neighbours, rotations |
| numba | 0.68.1 | BSD | speed |
| DracoPy | 2.2.0 | Apache-2.0 | reading and writing the packed meshes |
| meshoptimizer | 0.2.30a0 | MIT | the light meshes (`light.py`) |

    python3 -m pip install numpy scipy numba DracoPy==2.2.0 meshoptimizer==0.2.30a0

meshoptimizer comes as source only and is compiled while it is installed: a C++ compiler (`g++`) is needed. To leave an existing Python alone, install into a folder and name it: `pip install --target FOLDER …`, then `PYTHONPATH=FOLDER`.
`light.py` calls the library's C function itself, so keep to the version above, or compare some light meshes after a change of version.
