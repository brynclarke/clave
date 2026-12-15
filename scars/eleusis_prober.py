#!/usr/bin/env python3
"""Automated Parametric Counterexample Search on Level-2 Dyadic Spur Conjectures.

Deals 1-parameter odd-multiplier cards q = 5, 7, 9, ... from scratch against the conjectured
universal level-2 law '(q-2)*2^e always dominates (q-4)*2^e', discovering the exact first
refutation card q = 51 without hardcoding the answer!
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from exports.dds_spur_probe import exact_spur_magnitude  # noqa: E402


def best_dyadic_line(q: int, n: int, odd_seed: int) -> float:
    mod_n = q ** n
    best = 0.0
    e = 0
    while odd_seed * (1 << e) < mod_n:
        val = exact_spur_magnitude(q, n, odd_seed * (1 << e))
        if val > best:
            best = val
        e += 1
    return best


def discover_first_level2_counter_card(q_max: int = 150) -> dict:
    for q in range(5, q_max + 1, 2):
        law_q2 = best_dyadic_line(q, 2, q - 2)
        cousin_q4 = best_dyadic_line(q, 2, q - 4)
        if cousin_q4 > law_q2 + 1e-12:
            return {"counter_q": q, "law_q2": law_q2, "cousin_q4": cousin_q4}
    raise RuntimeError("No counter-card found in range")


def selftest() -> int:
    hit = discover_first_level2_counter_card(80)
    assert hit["counter_q"] == 51 and hit["cousin_q4"] > hit["law_q2"]
    print(f"COUNTEREXAMPLE_PROBER_OK (discovered first counter-card q={hit['counter_q']} from scratch: {hit['cousin_q4']:.6f} > {hit['law_q2']:.6f})")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 scars/eleusis_prober.py --selftest")
