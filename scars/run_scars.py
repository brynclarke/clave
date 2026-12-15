#!/usr/bin/env python3
"""Negative-Result Regression Guards (`shield-unhit-fuselage`).

Executes live operators across all four `lanes/` modules and `referee/clave_referee.py`
so any broken, drifted, or missing lane module fails immediately.
"""

import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import clave_kernel as CK  # noqa: E402
from lanes.dial import automorphism_orbit_count, build_two_orbit_cubic_motif, coordination_sequence  # noqa: E402
from lanes.field import maxplus_critical_cycle_mean  # noqa: E402
from lanes.mirror import certify_160bit_ray_crossover  # noqa: E402
from lanes.wheel import contracted_rotation_number, unit_plateau_interval  # noqa: E402
from referee.clave_referee import audit_claim_record  # noqa: E402


def main() -> int:
    # Scar 1 (Mirror / Fermat shallow-window truncation): live-evaluate q=257 at shallow n=100 (< 1)
    # vs post-crossover n=525 (> 1) AND verify 160-bit Catalan q=9 crossover at n=63 vs n=62!
    shallow_257 = CK.high_wedge_crossover(q=257, n_target=100, c_law=255, c_rival=1)
    deep_257 = CK.high_wedge_crossover(q=257, n_target=525, c_law=255, c_rival=1)
    r_shallow = shallow_257["c1_at_n"] / shallow_257["c255_at_n"]
    r_deep = deep_257["c1_at_n"] / deep_257["c255_at_n"]
    _, _, ok_62 = certify_160bit_ray_crossover(9, 62, 7, 1)
    _, _, ok_63 = certify_160bit_ray_crossover(9, 63, 7, 1)
    assert r_shallow < 1.0 < r_deep and (not ok_62) and ok_63
    issues_s1 = audit_claim_record({
        "headline_metric": r_deep,
        "apricot_null_baseline": 0.5,
        "intra_group_positive_fraction": 1.0,
        "worst_case_disconfirming_gap": 0.01,
        "equation_residual": 0.0,
        "val_R": r_shallow,
        "val_2R": r_deep,
    })
    assert "cone_slope_padding_flip" in issues_s1

    # Scar 2 (Dial + Referee Simpson's intra-net reversal): live Dial motif check + pooled vs intra-group reversal
    motif = build_two_orbit_cubic_motif()
    assert automorphism_orbit_count(motif) == 2
    assert len({coordination_sequence(motif, v, 1) for v in range(len(motif))}) == 1
    assert len({coordination_sequence(motif, v, 2) for v in range(len(motif))}) == 2
    xs, ys, pos = [], [], 0
    for g in range(15):
        s = 0.25 if g < 6 else -0.25
        pos += int(s > 0)
        for i in range(10):
            xs.append(1.5 * g + 0.08 * i)
            ys.append(1.5 * g + s * 0.08 * i)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    r_pool = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(
        sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)
    )
    issues_s2 = audit_claim_record({
        "headline_metric": r_pool,
        "apricot_null_baseline": 0.1,
        "intra_group_positive_fraction": pos / 15.0,
        "worst_case_disconfirming_gap": -0.25,
        "equation_residual": 0.0,
        "val_R": 1.02,
        "val_2R": 1.02,
    })
    assert r_pool > 0.95 and "simpson_group_reversal" in issues_s2

    # Scar 3 (Field / Fixed-step contraction stall vs exact Bellman residual):
    c_star, true_res = maxplus_critical_cycle_mean(2, [(0, 0, 2.0, 1), (0, 1, 5.0, 1), (1, 0, 3.0, 1), (1, 1, 3.0, 1)])
    assert abs(c_star - 4.0) < 1e-12 and true_res < 1e-12
    stalled_guess = 3.5  # fake damped iterate far from c_star = 4.0
    stalled_residual = abs(c_star - stalled_guess)
    issues_s3 = audit_claim_record({
        "headline_metric": stalled_guess,
        "apricot_null_baseline": 1.0,
        "intra_group_positive_fraction": 1.0,
        "worst_case_disconfirming_gap": 0.1,
        "equation_residual": stalled_residual,
        "val_R": 1.1,
        "val_2R": 1.1,
    })
    assert "coyote_stalled_residual" in issues_s3

    # Scar 4 (Wheel / Unlocked lam=0 vs locked lam=0.5 devil's staircase plateau):
    lo3, hi3 = unit_plateau_interval(0.5, 3)
    mid3 = 0.5 * (lo3 + hi3)
    rho_locked = contracted_rotation_number(0.5, mid3)
    rho_stalled = contracted_rotation_number(1e-3, mid3)
    rho_unlocked = contracted_rotation_number(0.9999, mid3)
    assert rho_stalled == 0.0 and abs(rho_locked - 1.0 / 3.0) < 1e-4 and rho_unlocked > 0.60

    print(
        f"SCARS_4_ARMORED_OK (q257={r_shallow:.4f}->{r_deep:.4f}, "
        f"Simpson_6/15_vs_{r_pool:.3f}, Bellman_c*={c_star:.1f}, Wheel_lock={rho_locked:.4f}_vs_{rho_unlocked:.4f})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
