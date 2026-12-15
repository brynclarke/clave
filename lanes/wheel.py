#!/usr/bin/env python3
"""Lane 1 Starter · The Wheel (`crumb-wakes-dough`).

Exact contracted circle rotation x_{t+1} = (lam * x_t + delta) mod 1 and closed-form
unit-fraction 1/q devil's staircase locking plateaus (zero dead code, <=150 lines).
"""

import sys
from typing import Tuple


def contracted_rotation_number(lam: float, delta: float, steps: int = 3600, burn: int = 400) -> float:
    if not (0.0 < lam < 1.0):
        raise ValueError("lam must lie in (0, 1)")
    x = 0.0
    wraps = 0
    for t in range(steps + burn):
        raw = lam * x + delta
        w = int(raw // 1.0)
        x = raw - w
        if t >= burn:
            wraps += w
    return wraps / float(steps)


def unit_plateau_interval(lam: float, q: int) -> Tuple[float, float]:
    """Exact closed-form [delta_lo, delta_hi] locking interval for rotation number 1/q (q >= 2).

    A period-q orbit with q - 1 unwrapped steps x_k = x_0 * lam^k + delta * (1 - lam^k) / (1 - lam) < 1
    followed by a single wrap lam * x_{q-1} + delta = 1 + x_0 exists iff x_0 >= 0 and x_{q-1} < 1:
      - Lower edge (x_0 = 0):      delta_lo = (1 - lam) / (1 - lam^q)
      - Upper edge (x_{q-1} -> 1): substituting x_0 = lam + delta - 1 into x_{q-1} = 1 gives
                                   delta_hi = (1 - lam) * (1 + lam^(q-1) - lam^q) / (1 - lam^q).
    """
    if not (0.0 < lam < 1.0) or q < 2:
        raise ValueError("Requires 0 < lam < 1 and integer q >= 2")
    d_lo = (1.0 - lam) / (1.0 - (lam ** q))
    coeff = (lam ** (q - 1)) + (1.0 - (lam ** (q - 1))) / (1.0 - lam)
    d_hi = (1.0 - (lam - 1.0) * (lam ** (q - 1))) / coeff
    return d_lo, d_hi


def obs_plateau_1_3_hi() -> float:
    return unit_plateau_interval(0.5, 3)[1]


def selftest() -> int:
    for q in (2, 3, 4):
        lo, hi = unit_plateau_interval(0.5, q)
        mid = 0.5 * (lo + hi)
        rho_mid = contracted_rotation_number(0.5, mid, steps=2400, burn=300)
        assert abs(rho_mid - (1.0 / q)) < 1e-3, f"1/{q} plateau mismatch: {rho_mid}"
    lo3, hi3 = unit_plateau_interval(0.5, 3)
    assert abs(lo3 - 4.0 / 7.0) < 1e-12 and abs(hi3 - 9.0 / 14.0) < 1e-12
    print(f"LANE_WHEEL_OK (exact 1/q closed-form staircase verified for q=2,3,4; 1/3=[{lo3:.6f}, {hi3:.6f}])")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 lanes/wheel.py --selftest")
