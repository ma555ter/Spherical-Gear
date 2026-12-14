"""
Spherical_Gear_Euler_504 | 01_cad_generation/cell_i_cam_integrator.py
Параметрический генератор STL для 3-шагового кулачкового ротора (cell_i)
и срывного интегратора D/A (порог 12 мм, обгонная муфта HF0612).
"""
import numpy as np

try:
    import trimesh
except ImportError:
    trimesh = None


def smooth_step(t: np.ndarray) -> np.ndarray:
    return t - np.sin(2.0 * np.pi * t) / (2.0 * np.pi)


def generate_mod4_profile(radii: list[float], n_points: int = 504) -> np.ndarray:
    angles = np.linspace(0, 2 * np.pi, n_points, endpoint=False)
    deg = (np.degrees(angles) + 45.0) % 360.0
    sec = (deg // 90.0).astype(int)
    next_sec = (sec + 1) % 4
    local_deg = deg - sec * 90.0

    t = np.where(local_deg < 60.0, 0.0, smooth_step((local_deg - 60.0) / 30.0))
    r_arr = np.array(radii)
    r = r_arr[sec] * (1.0 - t) + r_arr[next_sec] * t

    return np.column_stack([r * np.cos(angles), r * np.sin(angles)])


def extrude_cam_disk(contour_2d: np.ndarray, height: float = 4.0, bore_r: float = 5.05):
    if trimesh is None:
        raise RuntimeError("Установите trimesh: pip install trimesh shapely")
    from shapely.geometry import Polygon, Point

    outer = Polygon(contour_2d)
    bore = Point(0, 0).buffer(bore_r, resolution=64)
    bolts = [
        Point(16.0 * np.cos(a), 16.0 * np.sin(a)).buffer(1.6, resolution=32)
        for a in np.radians([45, 135, 225, 315])
    ]
    poly = outer.difference(bore)
    for b in bolts:
        poly = poly.difference(b)
    return trimesh.creation.extrude_polygon(poly, height=height)


def build_all_stl(out_dir: str = ".") -> None:
    rf_contour = generate_mod4_profile([30.0, 33.0, 36.0, 39.0], n_points=504)
    rb_contour = generate_mod4_profile([30.0, 39.0, 36.0, 33.0], n_points=504)

    extrude_cam_disk(rf_contour, height=4.0).export(f"{out_dir}/cell_i_cam_forward_m504.stl")
    extrude_cam_disk(rb_contour, height=4.0).export(f"{out_dir}/cell_i_cam_backward_m504.stl")
    print("STL-файлы кулачкового ротора успешно сгенерированы (M504).")


if __name__ == "__main__":
    build_all_stl()
