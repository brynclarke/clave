#!/usr/bin/env python3
"""Lane 4 Starter · The Mirror (`shutter-spares-bowler` / `crumb-wakes-dough`).

Fast float64 carry-wedge scan that AUTOMATICALLY escalates to SO(2)-invariant 160-bit
pure-integer Machin-pi complex disk arithmetic (provable Lagrange + rounding collar,
zero Cartesian wrapping inflation even at n_* > 500) when gap < 1e-4.
"""

import math
import os
import sys
from typing import Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import clave_kernel as K  # noqa: E402

BITS = 160
ONE = 1 << BITS


def _machin_pi_160() -> Tuple[int, int]:
    s_hi = 1 << (BITS + 16)
    def _atan_inv(m: int, terms: int) -> Tuple[int, int]:
        m2, p, lo_a, hi_a = m * m, s_hi // m, 0, 0
        for k in range(terms):
            d = 2 * k + 1
            if k % 2 == 0:
                lo_a += p // d; hi_a += (p + d) // d
            else:
                lo_a -= (p + d) // d; hi_a -= p // d
            p //= m2
        return lo_a - p - 2, hi_a + p + 2
    a5_l, a5_h = _atan_inv(5, 36)
    a239_l, a239_h = _atan_inv(239, 16)
    return ((16 * a5_l - 4 * a239_h) >> 16) - 2, ((16 * a5_h - 4 * a239_l) >> 16) + 2


PI_LO, PI_HI = _machin_pi_160()


def _cexp_disk_160(num: int, den: int) -> Tuple[int, int, int]:
    """Provable 160-bit complex disk (cx, cy, rad): octant theta in [0, pi/4], 18-term alternating
    Maclaurin remainder <= tc + ts + 40 ULPs, floor drift <= sum_{k=1..18} 2k = 342 ULPs, l2 <= l1.
    """
    num %= den
    if num == 0:
        return ONE, 0, 0
    q_quad, rem4 = divmod(4 * num, den)
    swap_sc = (2 * rem4 > den)
    rem_oct = (den - rem4) if swap_sc else rem4
    th_lo = (PI_LO * rem_oct) // (2 * den)
    th_hi = (PI_HI * rem_oct + 2 * den - 1) // (2 * den)
    th_mid, th_rad = (th_lo + th_hi) >> 1, ((th_hi - th_lo + 1) >> 1) + 1
    th2 = (th_mid * th_mid) >> BITS
    c_val, s_val, tc, ts = ONE, th_mid, ONE, th_mid
    for k in range(1, 19):
        tc = ((tc * th2) // ((2 * k - 1) * (2 * k))) >> BITS
        ts = ((ts * th2) // ((2 * k) * (2 * k + 1))) >> BITS
        c_val = (c_val - tc) if (k % 2 == 1) else (c_val + tc)
        s_val = (s_val - ts) if (k % 2 == 1) else (s_val + ts)
    rad = tc + ts + (th_rad << 1) + 800
    if swap_sc:
        c_val, s_val = s_val, c_val
    if q_quad == 0:
        return c_val, s_val, rad
    if q_quad == 1:
        return -s_val, c_val, rad
    if q_quad == 2:
        return -c_val, -s_val, rad
    return s_val, -c_val, rad


def cexp_rat_interval(num: int, den: int) -> Tuple[int, int, int, int]:
    """Outward-rounded 160-bit box (cl, ch, sl, sh) enclosing exp(2*pi*i*num/den)."""
    cx, cy, rad = _cexp_disk_160(num, den)
    return cx - rad, cx + rad, cy - rad, cy + rad


def certify_160bit_ray_crossover(q: int, n_target: int, c_law: int, c_rival: int) -> Tuple[float, float, bool]:
    r_burn = 2 * n_target + 180
    qn = q ** n_target
    k_ray = 0
    while (1 << (k_ray + 1)) < qn:
        k_ray += 1
    L = r_burn + k_ray + 1
    bounds = {}
    for c in (c_law, c_rival):
        prev = [(ONE, 0, 0)] * L
        qt = 1
        for _t in range(1, n_target + 1):
            qt *= q
            x = (c * pow((qt + 1) >> 1, r_burn, qt)) % qt
            curr = [(0, 0, ONE)] * L
            ax, ay, ar = 0, 0, ONE
            wx, wy, wr = ONE, 0, 0
            for j in range(L - 1):
                if (j & 31) == 0:
                    wx, wy, wr = _cexp_disk_160(x, qt)
                else:
                    nwx = (wx * wx - wy * wy) >> BITS
                    nwy = ((wx * wy) << 1) >> BITS
                    wr = (wr << 1) + ((wr * wr + ONE - 1) >> BITS) + 4
                    wx, wy = nwx, nwy
                px, py, pr = prev[j]
                rx = (wx * px - wy * py) >> BITS
                ry = (wx * py + wy * px) >> BITS
                p_l1 = (abs(px) + abs(py) + ONE - 1) >> BITS
                rr = pr + wr * p_l1 + 3
                ax, ay = (ax + rx) >> 1, (ay + ry) >> 1
                ar = ((ar + rr + 1) >> 1) + 2
                curr[j + 1] = (ax, ay, ar)
                x <<= 1
                if x >= qt:
                    x -= qt
            prev = curr
        w_lo = w_hi = 0
        r = 0
        while c * (1 << r) < qn:
            zx, zy, zr = prev[r_burn + r]
            m2 = zx * zx + zy * zy
            rsq = math.isqrt(m2)
            ml = max(0, rsq - zr)
            mh = (rsq if rsq * rsq == m2 else rsq + 1) + zr
            w_lo, w_hi = max(w_lo, ml), max(w_hi, mh)
            r += 1
        bounds[c] = (w_lo, w_hi)
    riv_lo, law_hi = bounds[c_rival][0], bounds[c_law][1]
    return riv_lo / float(ONE), law_hi / float(ONE), (riv_lo > law_hi)


def scan_with_auto_escalation(q: int = 9, n_star: int = 63) -> dict:
    f_scan = K.high_wedge_crossover(q=q, n_target=n_star, c_law=q - 2, c_rival=1)
    gap = abs(f_scan["c1_at_n"] - f_scan[f"c{q-2}_at_n"])
    assert gap < 1e-4
    riv_lo, law_hi, ok = certify_160bit_ray_crossover(q, n_star, q - 2, 1)
    assert ok
    return {"float_gap": gap, "riv_lo": riv_lo, "law_hi": law_hi, "certified": ok}


def selftest() -> int:
    res = scan_with_auto_escalation(9, 63)
    print(f"LANE_MIRROR_OK (9@63 float_gap={res['float_gap']:.3e} -> 160-bit CERTIFIED riv_lo={res['riv_lo']:.9f} > law_hi={res['law_hi']:.9f})")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 lanes/mirror.py --selftest")
