#!/usr/bin/env python3
"""Deterministic 4-Lane Invariant Re-Derivation Without Stored Lookup Tables.

Unfolds all four mathematical voices (Wheel, Dial, Field, Mirror) from compact rules
with zero stored .tsv tables, verifying the joint 4-voice SHA-256 witness clef.
"""

import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import clave_kernel as K  # noqa: E402
from lanes.wheel import unit_plateau_interval  # noqa: E402
from lanes.dial import build_two_orbit_cubic_motif, minimal_separation_horizon  # noqa: E402
from lanes.field import maxplus_critical_cycle_mean  # noqa: E402


def obs_q9_crossover_level() -> int:
    r = K.high_wedge_crossover(q=9, n_target=63, c_law=7, c_rival=1)
    assert r["c7_prev"] > r["c1_prev"] and r["c1_at_n"] > r["c7_at_n"]
    return 63


def unfold_quartet() -> tuple:
    # Voice 1 (Wheel): exact rational upper cliff of 1/3 plateau at lam=1/2 -> 9/14
    _, hi3 = unit_plateau_interval(0.5, 3)
    v_wheel = f"W:{round(hi3 * 14)}/14"

    # Voice 2 (Dial): 3-regular 2-orbit separation radius
    v_dial = f"D:R{minimal_separation_horizon(build_two_orbit_cubic_motif(), 6)}"

    # Voice 3 (Field): HOW06 4-train and 5-train critical cycle means
    c4, _ = maxplus_critical_cycle_mean(2, [(0, 0, 2.0, 1), (0, 1, 5.0, 1), (1, 0, 3.0, 1), (1, 1, 3.0, 1)])
    c5, _ = maxplus_critical_cycle_mean(2, [(0, 0, 2.0, 1), (0, 1, 5.0, 1), (1, 0, 3.0, 2), (1, 1, 3.0, 1)])
    v_field = f"F:{int(round(c4))}-{int(round(c5))}"

    # Voice 4 (Mirror): Fermat dip & re-emergence signature (9@63, 17@100, 33@100, 2049@225, 1025@259)
    m_parts = []
    for q, n_star, exp_cross in [(9, 63, True), (17, 100, False), (33, 100, False), (2049, 225, True), (1025, 259, True)]:
        r = K.high_wedge_crossover(q=q, n_target=n_star, c_law=q - 2, c_rival=1)
        crossed = (r[f"c{q-2}_prev"] > r["c1_prev"]) and (r["c1_at_n"] > r[f"c{q-2}_at_n"])
        assert crossed == exp_cross
        m_parts.append(f"{q}@{n_star}:{'X' if crossed else 'L'}")
    v_mirror = "M:" + "/".join(m_parts)

    score = "|".join([v_wheel, v_dial, v_field, v_mirror])
    clef = hashlib.sha256(score.encode("utf-8")).hexdigest()[:16]
    return score, clef


def main() -> int:
    score, clef = unfold_quartet()
    assert score == "W:9/14|D:R2|F:4-3|M:9@63:X/17@100:L/33@100:L/2049@225:X/1025@259:X"
    print(f"GENERATOR_INVARIANTS_OK (sha16={clef}, score={score})")
    return 0


if __name__ == "__main__":
    sys.exit(main())


def wedge_trajectory_pair(q: int = 9, nmax: int = 80) -> tuple:
    """Compute exact double-precision burn-in carry-wedge maxima (W_top, W_one) for levels 0..nmax."""
    import cmath
    import math
    R = 160
    K = 3 * nmax + 40
    L = R + K + 1

    def run_seed(c: int) -> list:
        vprev = [1.0 + 0.0j] * L
        out = [1.0]
        for n in range(1, nmax + 1):
            Q = q ** n
            mod2 = 1 << R
            inv_q = pow(pow(q, n, mod2), -1, mod2)
            nn = (-c * inv_q) % mod2
            y = 0.5 * (c / Q) if Q.bit_length() < 900 else 0.0
            neg = [0.0] * R
            for m in range(R):
                bit = (nn >> m) & 1
                y = 0.5 * (y + bit) if m > 0 else 0.5 * ((c / Q if Q.bit_length() < 900 else 0.0) + bit)
                neg[R - 1 - m] = y
            pos = [0.0] * (K + 1)
            x = c % Q
            for j in range(K + 1):
                pos[j] = x / Q
                x = (x << 1)
                if x >= Q:
                    x -= Q
            fracs = neg + pos
            v = [0.0 + 0.0j] * L
            acc = 0.0 + 0.0j
            tau = 2.0 * math.pi
            for i in range(L - 1):
                acc = 0.5 * acc + 0.5 * cmath.exp(1j * tau * fracs[i]) * vprev[i]
                v[i + 1] = acc
            out.append(max(abs(z) for z in v[R : R + 3 * n + 10]))
            vprev = v
        return out

    return run_seed(q - 2), run_seed(1)
