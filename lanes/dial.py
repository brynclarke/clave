#!/usr/bin/env python3
"""Lane 2 Starter · The Dial (`watchcase-rotates-hairspring` / `crumb-wakes-dough`).

Permutation-invariant coordination-shell & automorphism-orbit horizon operator on finite and
periodic crystal graphs, certifying exact finite-cutoff indistinguishability radii R_min.
"""

from collections import deque
import random
import sys
from typing import List, Sequence, Tuple


def coordination_sequence(adj: Sequence[Sequence[int]], root: int, max_radius: int) -> Tuple[int, ...]:
    dist = {root: 0}
    queue = deque([root])
    shells = [0] * (max_radius + 1)
    while queue:
        u = queue.popleft()
        d = dist[u]
        shells[d] += 1
        if d < max_radius:
            for v in adj[u]:
                if v not in dist:
                    dist[v] = d + 1
                    queue.append(v)
    return tuple(shells[1:])


def automorphism_orbit_count(adj: Sequence[Sequence[int]]) -> int:
    """Exact graph automorphism vertex-orbit count via backtracking isomorphism search."""
    n = len(adj)
    edge_sets = [set(adj[u]) for u in range(n)]
    sigs = [coordination_sequence(adj, u, n) for u in range(n)]
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def backtrack(idx: int, perm: List[int], used: List[bool]) -> None:
        if idx == n:
            for u in range(n):
                ru, rv = find(u), find(perm[u])
                if ru != rv:
                    parent[ru] = rv
            return
        for cand in range(n):
            if not used[cand] and sigs[cand] == sigs[idx]:
                if all((p_u in edge_sets[idx]) == (perm[p_u] in edge_sets[cand]) for p_u in range(idx)):
                    used[cand] = True
                    perm.append(cand)
                    backtrack(idx + 1, perm, used)
                    perm.pop()
                    used[cand] = False

    backtrack(0, [], [False] * n)
    return len({find(u) for u in range(n)})


def minimal_separation_horizon(adj: Sequence[Sequence[int]], max_radius: int = 12) -> int:
    target = automorphism_orbit_count(adj)
    for r in range(1, max_radius + 1):
        if len({coordination_sequence(adj, v, r) for v in range(len(adj))}) == target:
            return r
    raise ValueError(f"Coordination shells up to R={max_radius} failed to separate all {target} site orbits")


def permute_graph(adj: Sequence[Sequence[int]], seed: int = 1795) -> List[List[int]]:
    n = len(adj)
    perm = list(range(n))
    random.Random(seed).shuffle(perm)
    inv = [0] * n
    for old, new in enumerate(perm):
        inv[new] = old
    return [[perm[nb] for nb in adj[inv[new_u]]] for new_u in range(n)]


def build_two_orbit_cubic_motif() -> List[List[int]]:
    """Double-diamond 3-regular 8-site motif: exactly 2 automorphism orbits of size 4
    (`{3,4,6,7}` spine sites -> `(3,2,2)` vs `{0,1,2,5}` bridge tips -> `(3,3,1)`).
    """
    edges = [(0, 2), (0, 3), (0, 4), (1, 5), (1, 6), (1, 7), (2, 6), (2, 7), (3, 4), (3, 5), (4, 5), (6, 7)]
    adj: List[List[int]] = [[] for _ in range(8)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def selftest() -> int:
    adj = build_two_orbit_cubic_motif()
    assert all(len(nb) == 3 for nb in adj)
    n_orb = automorphism_orbit_count(adj)
    r1_classes = len({coordination_sequence(adj, v, 1) for v in range(len(adj))})
    r0 = minimal_separation_horizon(adj, max_radius=6)
    r1 = minimal_separation_horizon(permute_graph(adj, seed=2026), max_radius=6)
    assert n_orb == 2 and r1_classes == 1 and r0 == r1 == 2
    print(f"LANE_DIAL_OK (3-regular {n_orb}-orbit motif blind at R=1, separates 2/2 orbits at R_min={r0}; relabel_invariant=True)")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 lanes/dial.py --selftest")
