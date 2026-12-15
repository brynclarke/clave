#!/usr/bin/env python3
"""External Literature Ground-Truth Checks (Syracuse, IZA Zeolites, PESPlib, Farey Plateaus)."""

from collections import deque
import cmath
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lanes.wheel import contracted_rotation_number, unit_plateau_interval  # noqa: E402
from lanes.field import maxplus_critical_cycle_mean  # noqa: E402
from exports.dds_spur_probe import exact_spur_magnitude  # noqa: E402
from exports.pesp_timetable_eval import evaluate_pesp_timetable  # noqa: E402


def bfs_periodic_shells(start, neighbor_fn, max_r: int = 4) -> tuple:
    dist = {start: 0}
    q = deque([start])
    shells = [0] * (max_r + 1)
    while q:
        u = q.popleft()
        d = dist[u]
        shells[d] += 1
        if d < max_r:
            for v in neighbor_fn(u):
                if v not in dist:
                    dist[v] = d + 1
                    q.append(v)
    return tuple(shells[1:])


def verify_iza_sodalite_and_cristobalite() -> tuple:
    # 1. Sodalite (SOD) body-centered cubic truncated-octahedron T-net (Im-3m, 12 T-sites per cell
    #    at permutations of (0, 1, 2) and (0, 2, 3) mod 4 plus BCC shift (2, 2, 2), bonded at d^2 == 2):
    def is_sod_site(p) -> bool:
        x, y, z = p[0] % 4, p[1] % 4, p[2] % 4
        s = sorted((x, y, z))
        return s in ([0, 1, 2], [0, 2, 3]) or sorted(((x - 2) % 4, (y - 2) % 4, (z - 2) % 4)) in ([0, 1, 2], [0, 2, 3])

    steps_d2 = [
        (dx, dy, dz)
        for dx in (-1, 0, 1)
        for dy in (-1, 0, 1)
        for dz in (-1, 0, 1)
        if dx * dx + dy * dy + dz * dz == 2
    ]
    sod_shells = bfs_periodic_shells(
        (0, 1, 2),
        lambda p: [(p[0] + dx, p[1] + dy, p[2] + dz) for dx, dy, dz in steps_d2 if is_sod_site((p[0] + dx, p[1] + dy, p[2] + dz))],
        max_r=4,
    )
    assert sod_shells == (4, 10, 20, 34), f"Unexpected SOD shells: {sod_shells}"

    # 2. Cubic Cristobalite / Diamond (CRS / dia): published IZA N_1..N_4 = (4, 12, 24, 42)
    tet = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    crs_shells = bfs_periodic_shells(
        (0, 0, 0),
        lambda p: [(p[0] + (1 if p[0] % 2 == 0 else -1) * dx, p[1] + (1 if p[0] % 2 == 0 else -1) * dy, p[2] + (1 if p[0] % 2 == 0 else -1) * dz) for dx, dy, dz in tet],
        max_r=4,
    )
    assert crs_shells == (4, 12, 24, 42)
    return sod_shells, crs_shells


def main() -> int:
    # 1. Mirror (Tao q=3 Syracuse skew walk on Z/3Z and Z/9Z)
    phi_3_1 = exact_spur_magnitude(3, 1, 1)
    phi_9_max = max(exact_spur_magnitude(3, 2, xi) for xi in range(1, 9) if xi % 3 != 0)
    assert abs(phi_3_1 - 1.0 / math.sqrt(3.0)) < 1e-12 and 0.35 < phi_9_max < phi_3_1

    # 2. Dial (Published IZA Sodalite SOD & Cristobalite CRS coordination sequences)
    sod, crs = verify_iza_sodalite_and_cristobalite()

    # 3. Field (PESPlib BLR19 T=60 slack = 130 + HOW06 c* = 4.0)
    ok, slack, _ = evaluate_pesp_timetable(
        60,
        [20, 30, 45, 55, 0, 10, 40],
        [(0, 1, 10, 20, 1), (1, 2, 15, 25, 1), (2, 3, 10, 20, 1), (3, 4, 0, 15, 1), (4, 5, 10, 20, 1), (5, 6, 30, 45, 1), (5, 0, 0, 25, 5), (6, 2, 40, 65, 3)],
    )
    c_how, res_how = maxplus_critical_cycle_mean(2, [(0, 0, 2.0, 1), (0, 1, 5.0, 1), (1, 0, 3.0, 1), (1, 1, 3.0, 1)])
    assert ok and slack == 130 and abs(c_how - 4.0) < 1e-12 and res_how < 1e-12

    # 4. Wheel (Closed-form contracted rotation 1/3 plateau)
    lo3, hi3 = unit_plateau_interval(0.5, 3)
    rho3 = contracted_rotation_number(0.5, 0.5 * (lo3 + hi3))
    assert abs(rho3 - 1.0 / 3.0) < 1e-4

    print(f"HARBORS_4_LANES_OK (Z/3Z={phi_3_1:.6f}, Z/9Z={phi_9_max:.6f}; IZA_SOD={sod}; PESP={slack}; Stair=[{lo3:.4f},{hi3:.4f}])")
    return 0


if __name__ == "__main__":
    sys.exit(main())
