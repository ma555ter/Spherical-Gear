"""
Spherical_Gear_Euler_504 | 02_cae_simulation/cell_i_cascade_kinematics.py
Верификация силового баланса, моментов и фазовой траектории каскада из N ячеек.
"""
import numpy as np


def simulate_cascade(n_cells: int = 8) -> dict:
    alpha = np.radians(24.0)
    mu = 0.15
    eta_cam = (np.cos(alpha) - mu * np.sin(alpha)) / (np.cos(alpha) + mu * np.sin(alpha))
    eta_bearing = 0.96

    f_active_cell = (10.0 + 5.1 + 3.2) / (eta_cam * eta_bearing)
    f_cascade_max = f_active_cell + (n_cells - 1) * 1.2 + 27.2

    r_crank = 0.015
    k_dyn = 1.4
    torque_in = f_cascade_max * r_crank * k_dyn

    mod4_steps = [0, 2, 1]
    stroke_mm = [m * 3.0 for m in mod4_steps]

    return {
        "n_cells": n_cells,
        "eta_total_cell": round(eta_cam * eta_bearing, 4),
        "peak_force_N": round(f_cascade_max, 2),
        "required_input_torque_Nm": round(torque_in, 3),
        "safety_factor_vs_120Nm": round(120.0 / torque_in, 1),
        "mod4_stroke_sequence_mm": stroke_mm,
        "accumulated_stroke_per_cell_mm": sum(stroke_mm),
    }


if __name__ == "__main__":
    for k, v in simulate_cascade(n_cells=8).items():
        print(f"{k}: {v}")
