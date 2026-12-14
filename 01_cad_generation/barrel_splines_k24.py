import numpy as np

try:
    import trimesh
except ImportError:
    trimesh = None

def generate_barrel_spline_mesh(r_pitch=24.0, tooth_height=2.2, teeth_k24=24, slices_k21=21, length=42.0, crown_drop=0.65):
    if trimesh is None:
        raise RuntimeError("Установите trimesh: pip install trimesh")

    n_theta = teeth_k24 * 12
    theta = np.linspace(0.0, 2.0 * np.pi, n_theta, endpoint=False)
    z_vals = np.linspace(-length / 2.0, length / 2.0, slices_k21)
    tooth_profile = np.tanh(2.5 * np.sin(teeth_k24 * theta)) * (tooth_height / 2.0)

    vertices = []
    for z in z_vals:
        crowning = crown_drop * (1.0 - (z / (length / 2.0))**2)
        r = r_pitch + tooth_profile + crowning
        vertices.append(np.column_stack([r * np.cos(theta), r * np.sin(theta), np.full_like(theta, z)]))

    vertices = np.vstack(vertices)
    faces = []
    for i in range(slices_k21 - 1):
        for j in range(n_theta):
            j_next = (j + 1) % n_theta
            p0, p1 = i * n_theta + j, i * n_theta + j_next
            p2, p3 = (i + 1) * n_theta + j, (i + 1) * n_theta + j_next
            faces.extend([[p0, p1, p2], [p1, p3, p2]])

    c_bot, c_top = len(vertices), len(vertices) + 1
    vertices = np.vstack([vertices, [0.0, 0.0, -length / 2.0], [0.0, 0.0, length / 2.0]])
    top_base = (slices_k21 - 1) * n_theta

    for j in range(n_theta):
        j_next = (j + 1) % n_theta
        faces.append([c_bot, j_next, j])
        faces.append([c_top, top_base + j, top_base + j_next])

    return trimesh.Trimesh(vertices=vertices, faces=np.array(faces), process=True)

if __name__ == "__main__":
    mesh = generate_barrel_spline_mesh()
    mesh.export("barrel_splines_k24_m504.stl")
    print(f"OK: barrel_splines_k24_m504.stl ({len(mesh.vertices)} вершин)")
