"""
Spherical_Gear_Euler_504 x Mechanics | 02_cae_simulation/bridge_cell_i_m504.py
Сквозная симуляция связки: cell_i (3 шага) -> Срывной интегратор D/A (12 мм) -> M504 (G168).
"""

class CellI:
    """Точная Python-модель безындикаторного 3-шагового автомата cell_i."""
    def __init__(self, cell_id: int):
        self.id = cell_id
        self.phase = 1          # 1 -> 0 -> 2 -> 3
        self.mod_4 = 1
        self.direction = 0      # 0 = unpack, 1 = archive
        self.entropy_arrow = 0  # 0 = forward, 1 = backward (!i инверсия)
        self.next_unpack = 2
        self.next_archive = 0
        self.turns_to_close = 3
        self.closed = False

    def step(self) -> tuple[bool, int]:
        if self.closed:
            return True, self.mod_4

        parity = self.phase & 1
        self.phase = self.next_archive if parity else self.next_unpack
        self.next_unpack += (parity ^ 1)

        # Расчёт mod_4 по текущей entropy_arrow (до инверсии)
        signed_phase = -self.phase if self.entropy_arrow else self.phase
        self.mod_4 = signed_phase & 3

        # Инверсия entropy_arrow при проходе точки отсчёта (parity == 1 -> phase == 0)
        self.entropy_arrow ^= parity
        self.direction = parity ^ 1

        self.turns_to_close -= 1
        if self.turns_to_close == 0:
            self.closed = True

        return self.closed, self.mod_4


class DAIntegrator:
    """Механический аккумулятор хода mod_4 с обгонной муфтой HF0612 (порог 12 мм)."""
    def __init__(self, threshold_mm: float = 12.0, step_gain_mm: float = 3.0):
        self.accumulated_mm = 0.0
        self.threshold_mm = threshold_mm
        self.step_gain_mm = step_gain_mm

    def push(self, mod_4: int) -> int:
        self.accumulated_mm += mod_4 * self.step_gain_mm
        pulses = int(self.accumulated_mm // self.threshold_mm)
        self.accumulated_mm %= self.threshold_mm
        return pulses


class SphericalGearM504:
    """Сферическая передача G168 и карданный шлиц K24 на макроцикле M504 = 3 * 168."""
    def __init__(self):
        self.tick = 0  # [0..503]

    def advance(self, pulses: int, entropy_arrow: int) -> dict:
        # Направление обхода орбиты G168 задаётся стрелой энтропии (!i)
        direction = -1 if entropy_arrow == 1 else 1
        # Каждый импульс 12 мм сдвигает шлиц на 1 орбитальный шаг (или 1 шаг M504)
        self.tick = (self.tick + pulses * direction) % 504
        return {
            "m504_tick": self.tick,
            "angle_deg": round(self.tick * (360.0 / 504.0), 4),
            "orbit_G168": self.tick // 168,
            "phase_G168": self.tick % 168,
            "spline_K24": self.tick % 24,
            "subcycle_K21": self.tick % 21,
            "dir": "BACKWARD (-1)" if direction < 0 else "FORWARD (+1)",
        }


def run_bridge_simulation(n_cells: int = 4) -> None:
    cells = [CellI(i) for i in range(n_cells)]
    integrator = DAIntegrator()
    gear = SphericalGearM504()

    print(f"{'Такт':<5} | {'Ячейка':<7} | {'Phase':<5} | {'mod_4':<5} | {'Буфер(мм)':<10} | {'Импульс':<7} | {'M504 Узел (Угол / Орбита G168 / K24)'}")
    print("-" * 92)

    active_idx = 0
    for tick in range(1, n_cells * 3 + 1):
        cell = cells[active_idx]
        is_closed, mod_4 = cell.step()
        pulses = integrator.push(mod_4)
        state = gear.advance(pulses, cell.entropy_arrow)

        print(
            f"{tick:<5} | cell_{cell.id:<2} | {cell.phase:<5} | {mod_4:<5} | "
            f"{integrator.accumulated_mm:<10.1f} | {pulses:<7} | "
            f"tick={state['m504_tick']:03d} ({state['angle_deg']:>7.3f}°) | "
            f"G168[{state['orbit_G168']}:{state['phase_G168']:03d}] | K24={state['spline_K24']:02d} | {state['dir']}"
        )

        if is_closed and active_idx < n_cells - 1:
            active_idx += 1


if __name__ == "__main__":
    run_bridge_simulation(n_cells=4)
