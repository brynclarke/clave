#!/usr/bin/env python3
"""Serotinous Prescribed Adversarial Burn (`brushfire-thaws-resin`).

Runs boundary perturbations across registered frontier claims: surviving claims harden;
cracking claims trigger orbital swap and unseal a new resin-locked research question!
"""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from lanes.wheel import contracted_rotation_number, unit_plateau_interval  # noqa: E402
from scars.eleusis_prober import best_dyadic_line  # noqa: E402


def run_prescribed_burn() -> dict:
    # Probe 1 (Survives fire): Wheel 1/3 plateau holds across interior perturbations eps in {0.1, 0.5, 0.9}
    lo3, hi3 = unit_plateau_interval(0.5, 3)
    wheel_holds = all(
        abs(contracted_rotation_number(0.5, lo3 + alpha * (hi3 - lo3), steps=1800) - 1.0 / 3.0) < 1e-3
        for alpha in (0.15, 0.50, 0.85)
    )
    # Probe 2 (Melts serotinous resin at q=51): Naive universal (q-2) level-2 law cracks under odd-q sweep,
    # releasing the next-tier frontier question ("Classify the exact 367/1500 cousin-ray phase boundary")!
    cracked_at = None
    for q in (9, 15, 27, 51):
        if best_dyadic_line(q, 2, q - 4) > best_dyadic_line(q, 2, q - 2):
            cracked_at = q
            break
    unsealed_seed = (
        "NEW_SEED_UNSEALED: Classify exact phase boundary separating (q-2)*2^e and (q-4)*2^e at n=2,3."
        if cracked_at == 51
        else None
    )
    assert wheel_holds is True and cracked_at == 51 and unsealed_seed is not None
    return {"wheel_hardened": wheel_holds, "cracked_q": cracked_at, "unsealed": unsealed_seed}


def selftest() -> int:
    res = run_prescribed_burn()
    print(f"PRESCRIBED_BURN_OK (wheel_hardened={res['wheel_hardened']}; resin melted at q={res['cracked_q']} -> new seed released)")
    return 0


if __name__ == "__main__":
    sys.exit(selftest())
