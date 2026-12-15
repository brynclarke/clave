#!/usr/bin/env python3
"""Lane 3 Starter · The Field (`stride-past-ledge` / `crumb-wakes-dough`).

Exact multi-token max-plus critical cycle-mean solver (Karp DP + Kleene-star eigenvector)
reporting its own machine-zero tropical eigen-residual.
"""

import random
import sys
from typing import List, Tuple


def maxplus_critical_cycle_mean(n_nodes: int, arcs: List[Tuple[int, int, float, int]]) -> Tuple[float, float]:
    exp_adj: List[List[Tuple[int, float]]] = [[] for _ in range(n_nodes)]
    cur_n = n_nodes
    for u, v, w, tok in arcs:
        if tok < 1:
            raise ValueError("Cycle arcs require tokens >= 1")
        prev = u
        for _ in range(tok - 1):
            mid = cur_n
            cur_n += 1
            exp_adj.append([])
            exp_adj[prev].append((mid, w / tok))
            prev = mid
        exp_adj[prev].append((v, w / tok))

    neg_inf = -1e30
    dp = [[neg_inf] * cur_n for _ in range(cur_n + 1)]
    for v in range(cur_n):
        dp[0][v] = 0.0
    for k in range(1, cur_n + 1):
        for u in range(cur_n):
            if dp[k - 1][u] <= neg_inf / 2:
                continue
            for v, w in exp_adj[u]:
                if dp[k - 1][u] + w > dp[k][v]:
                    dp[k][v] = dp[k - 1][u] + w

    c_star, v_crit = neg_inf, 0
    for v in range(cur_n):
        if dp[cur_n][v] <= neg_inf / 2:
            continue
        bound = min((dp[cur_n][v] - dp[k][v]) / float(cur_n - k) for k in range(cur_n) if dp[k][v] > neg_inf / 2)
        if bound > c_star:
            c_star, v_crit = bound, v

    pot = [neg_inf] * cur_n
    pot[v_crit] = 0.0
    for _ in range(cur_n):
        for u in range(cur_n):
            for v, w in exp_adj[u]:
                if pot[u] + w - c_star > pot[v]:
                    pot[v] = pot[u] + w - c_star
    residual = max(
        abs(max(pot[u] + w for u in range(cur_n) for v, w in exp_adj[u] if v == node) - (pot[node] + c_star))
        for node in range(cur_n)
    )
    return c_star, residual


def permute_arcs(n_nodes: int, arcs: List[Tuple[int, int, float, int]], seed: int) -> List[Tuple[int, int, float, int]]:
    perm = list(range(n_nodes))
    random.Random(seed).shuffle(perm)
    out = [(perm[u], perm[v], w, tok) for u, v, w, tok in arcs]
    random.Random(seed + 1).shuffle(out)
    return out


def selftest() -> int:
    arcs_4 = [(0, 0, 2.0, 1), (0, 1, 5.0, 1), (1, 0, 3.0, 1), (1, 1, 3.0, 1)]
    arcs_5 = [(0, 0, 2.0, 1), (0, 1, 5.0, 1), (1, 0, 3.0, 2), (1, 1, 3.0, 1)]
    c4, res4 = maxplus_critical_cycle_mean(2, arcs_4)
    c5, res5 = maxplus_critical_cycle_mean(2, arcs_5)
    c5_rot, res5_rot = maxplus_critical_cycle_mean(2, permute_arcs(2, arcs_5, 1795))
    assert abs(c4 - 4.0) < 1e-12 and res4 < 1e-12 and abs(c5 - 3.0) < 1e-12 and res5 < 1e-12
    assert abs(c5 - c5_rot) < 1e-12 and res5_rot < 1e-12
    print(f"LANE_FIELD_OK (HOW06 4-train c*={c4:.1f}, 5-train c*={c5:.1f}, eigen_residual={res5:.1e})")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 lanes/field.py --selftest")
