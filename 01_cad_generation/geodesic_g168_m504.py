import numpy as np

try:
    import trimesh
except ImportError:
    trimesh = None

def generate_spherical_geodesic_mesh(r_sphere=60.0, tooth_amp=2.8, n_meridians=24, n_parallels=21):
    if trimesh is None:
        raise RuntimeError("Установите trimesh: pip install trimesh")

    u = np.linspace(0.0, 2.0 * np.pi, n_meridians * 4, endpoint=False)
    v = np.linspace(0.05 * np.pi, 0.95 * np.pi, n_parallels * 4)
    uu, vv = np.meshgrid(u, v)

    wave = np.sin(n_meridians * uu) * np.sin(n_parallels * vv)
    r = r_sphere + tooth_amp * wave

    x = r * np.sin(vv) * np.cos(uu)
    y = r * np.sin(vv) * np.sin(uu)
    z = r * np.cos(vv)

    rows, cols = x.shape
    vertices = np.column_stack([x.ravel(), y.ravel(), z.ravel()])

    faces = []
    for i in range(rows - 1):
        for j in range(cols):
            j_next = (j + 1) % cols
            p0, p1 = i * cols + j, i * cols + j_next
            p2, p3 = (i + 1) * cols + j, (i + 1) * cols + j_next
            faces.extend([[p0, p2, p1], [p1, p2, p3]])

    north_idx, south_idx = len(vertices), len(vertices) + 1
    vertices = np.vstack([vertices, [0.0, 0.0, r_sphere], [0.0, 0.0, -r_sphere]])
    base = (rows - 1) * cols

    for j in range(cols):
        j_next = (j + 1) % cols
        faces.append([north_idx, j, j_next])
        faces.append([south_idx, base + j_next, base + j])

    return trimesh.Trimesh(vertices=vertices, faces=np.array(faces), process=True)

if __name__ == "__main__":
    mesh = generate_spherical_geodesic_mesh()
    mesh.export("geodesic_g168_m504.stl")
    print(f"OK: geodesic_g168_m504.stl ({len(mesh.vertices)} вершин)")
