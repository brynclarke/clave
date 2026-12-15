#!/usr/bin/env python3
"""Standalone Crystal Coordination-Shell & Local-Cutoff Indistinguishability Calculator.

Zero external dependencies. Computes exact BFS shell counts and the minimal topological cutoff
radius R_min required for local message-passing descriptors to separate distinct framework sites.
"""

from collections import deque
import sys
from typing import Callable, Hashable, Iterable, Sequence, Tuple


def shell_counts(start: Hashable, neighbors_fn: Callable[[Hashable], Iterable[Hashable]], max_r: int) -> Tuple[int, ...]:
    dist = {start: 0}
    queue = deque([start])
    counts = [0] * (max_r + 1)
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


def separation_horizon(sites: Sequence[Hashable], neighbors_fn: Callable[[Hashable], Iterable[Hashable]], max_r: int = 10) -> int:
    target = len({shell_counts(s, neighbors_fn, max_r) for s in sites})
    for r in range(1, max_r + 1):
        if len({shell_counts(s, neighbors_fn, r) for s in sites}) == target:
            return r
    return max_r


def selftest() -> int:
    # Verify diamond/cristobalite periodic shells (4, 12, 24, 42) and 2-orbit cubic separation R_min = 2
    tet = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    dia = shell_counts(
        (0, 0, 0),
        lambda p: [(p[0] + (1 if p[0] % 2 == 0 else -1) * dx, p[1] + (1 if p[0] % 2 == 0 else -1) * dy, p[2] + (1 if p[0] % 2 == 0 else -1) * dz) for dx, dy, dz in tet],
        4,
    )
    edges = [(0, 2), (0, 3), (0, 4), (1, 5), (1, 6), (1, 7), (2, 6), (2, 7), (3, 4), (3, 5), (4, 5), (6, 7)]
    adj = {i: [] for i in range(8)}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    r_min = separation_horizon(list(range(8)), lambda u: adj[u], max_r=6)
    assert dia == (4, 12, 24, 42) and r_min == 2
    print(f"CRYSTAL_HORIZON_EXPORT_OK (periodic_dia={dia}, cubic_2orbit_R_min={r_min})")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 exports/crystal_horizon_probe.py --selftest")
