# Spherical Gear & Cell-i Solver (v2.1.0)

3-DOF spherical gear ($G_{168}$), barrel spline ($M_{504}$), and 3-step `cell_i` mechanical solver discretized on a 504-step cycle ($360^\circ / 504 \approx 0.7143^\circ$).

## Directory Layout
- `00_core_kernel/` — Branchless x86-64 NASM kernels (`euler_kernel_x86_64.asm`, `cell_i_step_solver.asm`).
- `01_cad_generation/` — Parametric STL/DXF scripts (`geodesic_g168_m504.py`, `barrel_splines_k24.py`, `cell_i_cam_integrator.py`).
- `02_cae_simulation/` — Torque and phase-shift verification (`phase_shift_test.py`, `cell_i_cascade_kinematics.py`).
- `03_plm_documentation/` — ISO/DIN parts lists (`bom.csv`, `bom_cell_i_cascade.csv`).

## Cell-i Mechanical Solver & Cascade
- **3-Step Trajectory:** `phase` transitions `1 -> 0 -> 2 -> 3` with `!i` direction flip at `0` and auto-lock (`closed = 1`) on step 3.
- **D/A Integrator:** Accumulates `mod_4` stroke (`0, 6, 3 mm`) via one-way clutch `HF0612` to trigger a `12 mm` pulse on the next stage.
- **Cascade Load:** Input torque stays under `1.21 N·m` across 8 cells (`120 N·m` drive limit).

## Quick Run
```bash
python3 02_cae_simulation/phase_shift_test.py
python3 02_cae_simulation/cell_i_cascade_kinematics.py
python3 01_cad_generation/cell_i_cam_integrator.py
```

## Author & License
- **Sergey Loginov** (`ma555ter`) — MIT License.
