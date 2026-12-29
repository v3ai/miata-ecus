"""viewer_export.py: the cases of the current boards as models for the 3D viewer, viewer/case_<name>.glb.gz.b64.txt

  python case/viewer_export.py [name ...]      (needs CadQuery, trimesh and gltfpack; run it after every change to case.py)

The solids are case.py's own, in place round the board. Axes as in the viewer: x right, y up from the board's underside, z down the board; mm from the
board's top left corner. index.html shifts them by the board's centre.
"""
import base64, gzip, os, subprocess, sys, tempfile
import numpy as np, trimesh
from trimesh.visual.material import PBRMaterial
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import case as C
OUT = os.path.join(os.path.dirname(C.HERE), 'viewer'); GLTFPACK = os.environ.get('GLTFPACK', 'gltfpack')


def mesh(part):
    """one mesh, smooth inside each CAD face and sharp between faces"""
    V, N, F, n = [], [], [], 0
    part.val().mesh(.05, .2)                    # the whole solid at once, so that neighbouring faces share their edge points
    for f in part.val().Faces():
        v, t = f.tessellate(.05, .2); m = trimesh.Trimesh([p.toTuple() for p in v], t, process=False)
        V.append(m.vertices); N.append(m.vertex_normals); F.append(np.array(t) + n); n += len(v)
    turn = lambda a: np.vstack(a)[:, [0, 2, 1]] * [1, 1, -1]
    m = trimesh.Trimesh(turn(V), np.vstack(F), vertex_normals=turn(N), process=False)
    solid = trimesh.Trimesh(m.vertices, m.faces, process=False); solid.merge_vertices(merge_norm=True, digits_vertex=5); solid.update_faces(solid.nondegenerate_faces())
    assert solid.is_watertight and abs(solid.volume / part.val().Volume() - 1) < .01, ('inside out or open', solid.is_watertight, solid.volume, part.val().Volume())
    return m


for name in sys.argv[1:] or [n for n in C.SPECS if n.startswith(('new-', 'one-'))]:
    s = trimesh.Scene()
    for k, p in C.Case(name).parts().items():
        m = mesh(p); m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(name=k, baseColorFactor=[60, 64, 68, 255], metallicFactor=0, roughnessFactor=.7))
        s.add_geometry(m, node_name=k)
    with tempfile.TemporaryDirectory() as d:
        s.export(d + '/a.glb', include_normals=True)
        subprocess.run([GLTFPACK, '-i', d + '/a.glb', '-o', d + '/b.glb'], check=True, capture_output=True)
        t = base64.b64encode(gzip.compress(open(d + '/b.glb', 'rb').read(), 9, mtime=0)).decode()
    f = os.path.join(OUT, f'case_{name}.glb.gz.b64.txt'); open(f, 'w').write(t)
    print(name, sum(len(g.faces) for g in s.geometry.values()), 'triangles', len(t) // 1024, 'kB', s.bounds.round(1).tolist())
