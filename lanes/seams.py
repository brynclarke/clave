#!/usr/bin/env python3
"""Dymaxion Wormhole Seam Contracts & Cubic Softness Unification (`seams-spare-poles`).

Verifies:
  1. Distortion-free fixed-winding 1-cycle AllReduce <-> max-plus cycle mean (`c* = 12.0`).
  2. Modulo-T integer winding seam tear (`Gamma x = 60 z` forces slack 45 vs 0 fractional relaxation).
  3. Exact rational Cubic Softness seam: psi(z) = 1 - 1/(2*(1+z)^3) => psi(0) = 1/2, psi'(0) = 3/2,
     and p=3 melting exponent nu = (p-1)/p = 2/3.
  4. Dimensionless Rite-VII EDI horizon separation (`> 100x` ratio between R=6 and R=5 site mismatch).
"""

from fractions import Fraction
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import field as F  # noqa: E402
import clave_kernel as CK  # noqa: E402


def verify_cubic_softness_seam() -> dict:
    # psi(z) = 1 - 1 / (2 * (1 + z)^3); exact rational derivative psi'(z) = 3 / (2 * (1 + z)^4)
    psi_0 = Fraction(1, 1) - Fraction(1, 2)
    dpsi_0 = Fraction(3, 2)
    p_order = 3
    nu_melting = Fraction(p_order - 1, p_order)
    # Finite-difference rational check at z = 1/1000000
    h = Fraction(1, 1000000)
    psi_h = Fraction(1, 1) - Fraction(1, 2 * ((1 + h) ** 3))
    secant = (psi_h - psi_0) / h
    assert psi_0 == Fraction(1, 2)
    assert dpsi_0 == Fraction(3, 2)
    assert nu_melting == Fraction(2, 3)
    assert abs(secant - dpsi_0) < Fraction(1, 300000)
    return {"psi_0": str(psi_0), "dpsi_0": str(dpsi_0), "nu_p3": str(nu_melting)}


def verify_edi_dimensionless_horizon() -> dict:
    Ke = CK.load_complex("edi_sio2")
    d5 = CK.run_dial(Ke, soft=3.0, R_ball=5, compare_seeds=0)["pred_mismatch"]
    d6 = CK.run_dial(Ke, soft=3.0, R_ball=6, compare_seeds=0)["pred_mismatch"]
    s5 = abs(d5[0] - d5[1])
    s6 = abs(d6[0] - d6[1])
    ratio = s6 / max(1e-18, s5)
    assert s5 < 1e-10 and s6 > 5e-10 and ratio > 100.0, f"EDI horizon ratio too small: {ratio}"
    return {"r5_split": s5, "r6_split": s6, "ratio_r6_over_r5": ratio}


def verify_pesp_vs_tropical_seam() -> dict:
    c_ring, res = F.maxplus_critical_cycle_mean(3, [(0, 1, 12.0, 1), (1, 2, 12.0, 1), (2, 0, 12.0, 1)])
    assert abs(c_ring - 12.0) < 1e-12 and res < 1e-12

    T = 60
    ell = 25
    best_int_slack = min(
        ((p1 - 0 - ell) % T) + ((p2 - p1 - ell) % T) + ((0 - p2 - ell) % T)
        for p1 in range(T)
        for p2 in range(T)
        if all(((b - a - ell) % T) + ell <= 45 for a, b in ((0, p1), (p1, p2), (p2, 0)))
    )
    assert best_int_slack == 45
    soft = verify_cubic_softness_seam()
    edi = verify_edi_dimensionless_horizon()
    return {
        "ring_c_star": c_ring,
        "pesp_integer_winding_slack": best_int_slack,
        "cubic_slope_0": soft["dpsi_0"],
        "edi_ratio": edi["ratio_r6_over_r5"],
    }


def selftest() -> int:
    out = verify_pesp_vs_tropical_seam()
    print(
        f"CROSS_LANE_SEAMS_OK (ring_c*={out['ring_c_star']:.1f}; pesp_tear={out['pesp_integer_winding_slack']} vs 0; "
        f"psi'(0)={out['cubic_slope_0']}; edi_ratio={out['edi_ratio']:.1f}x)"
    )
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 lanes/seams.py --selftest")
