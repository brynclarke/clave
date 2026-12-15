#!/usr/bin/env python3
"""Standalone Multi-Stage Carry / Fractional-N Accumulator Spur Evaluator.

Zero external dependencies. Evaluates exact stationary spectral tone |phi_n(xi)| on Z_{q^n}
and benchmarks targeted arithmetic rays (q-2)*2^e, (q-4)*2^e against a blind 64-draw random probe.
"""

import cmath
import math
import random
import sys


def exact_spur_magnitude(q: int, n: int, xi: int) -> float:
    mod_n = q ** n
    if xi % mod_n == 0:
        return 1.0
    need = {n: {xi % mod_n}}
    for k in range(n, 0, -1):
        qk = q ** k
        cur = set(need[k])
        stack = list(cur)
        while stack:
            y = stack.pop()
            h = (y >> 1) if (y & 1) == 0 else ((y + qk) >> 1)
            if h not in cur:
                cur.add(h)
                stack.append(h)
        need[k] = cur
        if k > 1:
            qk_prev = q ** (k - 1)
            need[k - 1] = {((y >> 1) if (y & 1) == 0 else ((y + qk) >> 1)) % qk_prev for y in cur}

    val_prev = {0: 1.0 + 0j}
    for k in range(1, n + 1):
        qk = q ** k
        qk_prev = q ** (k - 1)
        sub = need[k]
        half_of = {y: ((y >> 1) if (y & 1) == 0 else ((y + qk) >> 1)) for y in sub}
        v = {y: 0j for y in sub}
        rhs = {y: 0.5 * cmath.exp(2j * math.pi * half_of[y] / qk) * val_prev[half_of[y] % qk_prev] for y in sub}
        for _ in range(95):
            v = {y: (1.0 + 0j if y == 0 else rhs[y] + 0.5 * v[half_of[y]]) for y in sub}
        val_prev = v
    return abs(val_prev[xi % mod_n])


def selftest() -> int:
    # Test on prime q=11, n=4 (M=14,641): blind 64-sample primitive frequency probe vs targeted arithmetic rays
    q, n = 11, 4
    mod_n = q ** n
    rng = random.Random(1784)
    prim_draws = []
    while len(prim_draws) < 64:
        cand = rng.randrange(1, mod_n)
        if cand % q != 0:
            prim_draws.append(cand)
    blind_null_max = max(exact_spur_magnitude(q, n, xi) for xi in prim_draws)
    ray_max = max(
        exact_spur_magnitude(q, n, c * (1 << e))
        for c in (q - 2, q - 4)
        for e in range(16)
        if c * (1 << e) < mod_n
    )
    # Also verify q=51, n=2 exact cousin takeover 47*2^4 > 49*2^5
    s_47 = exact_spur_magnitude(51, 2, 47 * 16)
    s_49 = exact_spur_magnitude(51, 2, 49 * 32)
    assert abs(s_47 - 0.737899731870) < 1e-10 and s_47 > s_49 and ray_max > blind_null_max * 1.15
    print(f"DDS_SPUR_EXPORT_OK (q=11,n=4 ray_max={ray_max:.6f} beats 64-draw blind null={blind_null_max:.6f}; q=51 47*2^4={s_47:.6f})")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 exports/dds_spur_probe.py --selftest")
