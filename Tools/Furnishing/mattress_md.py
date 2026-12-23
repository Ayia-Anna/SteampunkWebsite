"""Export a standalone rounded mattress in the bed's Y-up millimetre coordinates."""
from pathlib import Path
import numpy as np
import trimesh as tm

out = Path(__file__).resolve().parents[3] / "SteampunkArt/SourceArt/Mattress_MD_mm_Yup.obj"
center = np.array([1390., 425., 300.])
half = np.array([450., 95., 950.])
radius = 22.
core = half - radius

# Shared face grids wrap the flat panels, quarter cylinders and spherical corners.
def axis_grid(h):
    flat = np.linspace(-h, h, int(np.ceil(2*h/25)) + 1)
    arc = h + radius * np.tan(np.linspace(0, np.pi/4, 7)[1:])
    return np.r_[-arc[::-1], flat, arc]

axes = [axis_grid(h) for h in core]
indices = {}
vertices, normals, faces = [], [], []

def vertex(key):
    if key not in indices:
        p = np.array([a[i] for a, i in zip(axes, key)])
        q = np.clip(p, -core, core)
        n = (p-q) / np.linalg.norm(p-q)
        vertices.append(center + q + radius*n)
        normals.append(n)
        indices[key] = len(vertices)
    return indices[key]

for axis in range(3):
    u, v = (axis+1)%3, (axis+2)%3
    for end in (0, len(axes[axis])-1):
        for i in range(len(axes[u])-1):
            for j in range(len(axes[v])-1):
                face = []
                for x, y in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)):
                    key = [0]*3
                    key[axis], key[u], key[v] = end, x, y
                    face.append(vertex(tuple(key)))
                faces.append(face if end else face[::-1])

with out.open('w', encoding='ascii') as f:
    print('# Millimetres, Y up', 'o Mattress', sep='\n', file=f)
    for label, rows in [('v', vertices), ('vn', normals)]:
        for row in rows:
            print(label, *('%.8f' % x for x in row), file=f)
    print('s 1', file=f)
    for face in faces:
        print('f', *(f'{i}//{i}' for i in face), file=f)

mesh = tm.load(out)
assert mesh.is_volume and mesh.euler_number == 2 and len(mesh.split()) == 1
assert np.allclose(mesh.bounds, [center-half, center+half])
bed = tm.load(out.with_name('Bed_MD_mm_Yup.obj'))
assert abs(tm.boolean.intersection([bed, mesh], engine='manifold').volume) < 1e-5
print(out, len(faces), 'quads', mesh.bounds)
