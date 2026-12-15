#!/usr/bin/env python3
"""Scale-Aware Structural Run Comparator (`wafer-spans-keystone`).

Classifies every numeric leaf between two run outputs using RELATIVE tolerances
(with an absolute zero-floor strictly for comparisons against exact analytical 0.0):
  - INTACT       : exact bit-for-bit equality (`diff == 0.0`)
  - THERMAL_FLEX : IEEE-754 ULP rounding drift (`rel_diff <= rel_round_tol`, default `1e-12`)
  - SNAPPED      : material scientific or scale-relative divergence (`rel_diff > rel_round_tol`
                   whenever exceeding `rel_mat_tol`, default `1e-6`, or intermediate unexpected drift)
"""

import sys
from typing import Any, Dict, List


def compare_trees(
    a: Any,
    b: Any,
    path: str = "root",
    rel_round_tol: float = 1e-12,
    rel_mat_tol: float = 1e-6,
    abs_zero_tol: float = 1e-15,
) -> List[Dict[str, Any]]:
    report: List[Dict[str, Any]] = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a.keys()) | set(b.keys())):
            if k not in a or k not in b:
                report.append({"path": f"{path}.{k}", "state": "SNAPPED", "diff": "missing_key"})
            else:
                report.extend(compare_trees(a[k], b[k], f"{path}.{k}", rel_round_tol, rel_mat_tol, abs_zero_tol))
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            report.append({"path": path, "state": "SNAPPED", "diff": "length_mismatch"})
        else:
            for idx, (xa, xb) in enumerate(zip(a, b)):
                report.extend(compare_trees(xa, xb, f"{path}[{idx}]", rel_round_tol, rel_mat_tol, abs_zero_tol))
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        fa, fb = float(a), float(b)
        diff = abs(fa - fb)
        scale = max(abs(fa), abs(fb))
        if diff == 0.0:
            state = "INTACT"
            rel_diff = 0.0
        elif min(abs(fa), abs(fb)) == 0.0 and scale <= abs_zero_tol:
            # Analytical zero vs sub-ULP noise (e.g. 0.0 vs 1e-16)
            state = "THERMAL_FLEX"
            rel_diff = diff
        else:
            rel_diff = diff / scale
            if rel_diff <= rel_round_tol:
                state = "THERMAL_FLEX"
            else:
                state = "SNAPPED"
        report.append({"path": path, "state": state, "diff": diff, "rel_diff": rel_diff})
    else:
        report.append({"path": path, "state": "INTACT" if a == b else "SNAPPED", "diff": 0.0 if a == b else "val"})
    return report


def selftest() -> int:
    run1 = {
        "c_star": 4.0,
        "phi": 0.5773502691896257,
        "ratio": 1.013326,
        "tiny_residual": 2.3e-13,
        "certified_gap": 4.914e-6,
    }
    run2 = {
        "c_star": 4.0,
        "phi": 0.5773502691896261,
        "ratio": 0.982200,
        "tiny_residual": 4.6e-13,     # 2x doubling at 1e-13 scale -> MUST SNAP!
        "certified_gap": 4.02948e-6,  # 18% cut in 4.9e-6 gap -> MUST SNAP!
    }
    rep = {r["path"]: r["state"] for r in compare_trees(run1, run2)}
    assert rep["root.c_star"] == "INTACT"
    assert rep["root.phi"] == "THERMAL_FLEX"
    assert rep["root.ratio"] == "SNAPPED"
    assert rep["root.tiny_residual"] == "SNAPPED"
    assert rep["root.certified_gap"] == "SNAPPED"
    print("RUN_COMPARATOR_OK (classified c_star=INTACT, 7e-16_rel=THERMAL_FLEX, 2x_tiny & 18pct_gap_cut=SNAPPED)")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 referee/compare_runs.py --selftest")
