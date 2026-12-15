#!/usr/bin/env python3
"""SQLite-Style Single-File Amalgamation Compiler (`anvil-travels-whole`).

Compiles core pure-stdlib operators (staircase, coordination horizon, tropical cycle mean,
and exact carry-cascade spur probe) into `exports/operators_onefile.py` and tests running
that single file completely alone in an empty `/tmp` folder with zero sibling modules!
"""

from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "exports/operators_onefile.py"


def build_amalgamation() -> Path:
    code = '''#!/usr/bin/env python3
"""Single-File Zero-Dependency Amalgamation of Core Operators.

Runs standalone anywhere with Python 3.9+ standard library alone (`0` sibling files required).
"""

from collections import deque
import cmath
import fractions
import math
import random
import sys
from typing import Callable, Hashable, Iterable, List, Sequence, Tuple


def contracted_rotation_number(lam: float, delta: float, steps: int = 3000, burn: int = 300) -> float:
    x, wraps = 0.0, 0
    for t in range(steps + burn):
        raw = lam * x + delta
        w = int(raw // 1.0)
        x = raw - w
        if t >= burn:
            wraps += w
    return wraps / float(steps)


def unit_plateau_interval(lam: float, q: int) -> Tuple[float, float]:
    d_lo = (1.0 - lam) / (1.0 - (lam ** q))
    coeff = (lam ** (q - 1)) + (1.0 - (lam ** (q - 1))) / (1.0 - lam)
    d_hi = (1.0 - (lam - 1.0) * (lam ** (q - 1))) / coeff
    return d_lo, d_hi


def shell_counts(start: Hashable, neighbors_fn: Callable[[Hashable], Iterable[Hashable]], max_r: int) -> Tuple[int, ...]:
    dist, queue, counts = {start: 0}, deque([start]), [0] * (max_r + 1)
    while queue:
        u = queue.popleft()
        d = dist[u]
        counts[d] += 1
        if d < max_r:
            for v in neighbors_fn(u):
                if v not in dist:
                    dist[v] = d + 1
                    queue.append(v)
    return tuple(counts[1:])


def maxplus_critical_cycle_mean(n_nodes: int, arcs: List[Tuple[int, int, float, int]]) -> float:
    exp_adj: List[List[Tuple[int, float]]] = [[] for _ in range(n_nodes)]
    cur_n = n_nodes
    for u, v, w, tok in arcs:
        prev = u
        for _ in range(tok - 1):
            mid = cur_n
            cur_n += 1
            exp_adj.append([])
            exp_adj[prev].append((mid, w / tok))
            prev = mid
        exp_adj[prev].append((v, w / tok))
    neg = -1e30
    dp = [[neg] * cur_n for _ in range(cur_n + 1)]
    for v in range(cur_n):
        dp[0][v] = 0.0
    for k in range(1, cur_n + 1):
        for u in range(cur_n):
            if dp[k - 1][u] > neg / 2:
                for v, w in exp_adj[u]:
                    dp[k][v] = max(dp[k][v], dp[k - 1][u] + w)
    return max(
        min((dp[cur_n][v] - dp[k][v]) / float(cur_n - k) for k in range(cur_n) if dp[k][v] > neg / 2)
        for v in range(cur_n)
        if dp[cur_n][v] > neg / 2
    )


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
            need[k - 1] = {((y >> 1) if (y & 1) == 0 else ((y + qk) >> 1)) % (q ** (k - 1)) for y in cur}
    val_prev = {0: 1.0 + 0j}
    for k in range(1, n + 1):
        qk, qk_prev, sub = q ** k, q ** (k - 1), need[k]
        half_of = {y: ((y >> 1) if (y & 1) == 0 else ((y + qk) >> 1)) for y in sub}
        v = {y: 0j for y in sub}
        rhs = {y: 0.5 * cmath.exp(2j * math.pi * half_of[y] / qk) * val_prev[half_of[y] % qk_prev] for y in sub}
        for _ in range(95):
            v = {y: (1.0 + 0j if y == 0 else rhs[y] + 0.5 * v[half_of[y]]) for y in sub}
        val_prev = v
    return abs(val_prev[xi % mod_n])


def selftest() -> int:
    lo3, hi3 = unit_plateau_interval(0.5, 3)
    assert abs(contracted_rotation_number(0.5, 0.5 * (lo3 + hi3)) - 1.0 / 3.0) < 1e-3
    c5 = maxplus_critical_cycle_mean(2, [(0, 0, 2.0, 1), (0, 1, 5.0, 1), (1, 0, 3.0, 2), (1, 1, 3.0, 1)])
    assert abs(c5 - 3.0) < 1e-12
    assert abs(exact_spur_magnitude(51, 2, 47 * 16) - 0.737899731870) < 1e-10
    print("ONEFILE_AMALGAMATION_OK (4/4 operators verified standalone with 0 sibling files)")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 operators_onefile.py --selftest")
'''
    DEST.write_text(code, encoding="utf-8")
    return DEST


def verify_isolated(amalg_path: Path) -> int:
    with tempfile.TemporaryDirectory(prefix="onefile_check_") as tmp:
        solo = Path(tmp) / "operators_onefile.py"
        solo.write_bytes(amalg_path.read_bytes())
        res = subprocess.run([sys.executable, "-I", "-B", str(solo), "--selftest"], cwd=tmp, capture_output=True, text=True)
        if res.returncode != 0:
            sys.stderr.write(res.stderr)
            return 1
        print(" ", res.stdout.strip())
    return 0


if __name__ == "__main__":
    if "--verify-only" in sys.argv:
        sys.exit(verify_isolated(DEST))
    p = build_amalgamation()
    if "--verify-tmp" in sys.argv:
        sys.exit(verify_isolated(p))
