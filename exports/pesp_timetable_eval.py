#!/usr/bin/env python3
"""Standalone Periodic Event Scheduling Problem (PESP) Timetable & PESPlib File Verifier.

Supports both direct potential evaluation and official PESPlib semicolon-delimited files:
  Instance line : N; O; T; L; U; W   (activity id, origin, target, lower, upper, weight)
  Solution line : N; D               (activity id, periodic duration in [L, U])
Checks spanning-tree Kirchhoff modulo-T cycle compatibility (pi_T - pi_O == D mod T) and
reports exact integer weighted slack sum(W * (D - L)).
"""

from collections import deque
from pathlib import Path
import sys
import tempfile
from typing import Dict, List, Tuple


def evaluate_pesp_timetable(
    period_t: int, potentials: List[int], activities: List[Tuple[int, int, int, int, int]]
) -> Tuple[bool, int, List[str]]:
    violations = []
    weighted_slack = 0
    for idx, (u, v, ell, u_max, w) in enumerate(activities):
        slack = (potentials[v] - potentials[u] - ell) % period_t
        if ell + slack > u_max:
            violations.append(f"act_{idx}: {ell + slack} > {u_max}")
        weighted_slack += w * slack
    return len(violations) == 0, weighted_slack, violations


def verify_pesplib_files(instance_path: Path, solution_path: Path, period_t: int = 60) -> Tuple[bool, int, List[str]]:
    arcs: Dict[int, Tuple[int, int, int, int, int]] = {}
    adj: Dict[int, List[Tuple[int, int, int]]] = {}
    for raw in instance_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [int(x.strip()) for x in line.split(";")]
        aid, u, v, ell, up, w = parts[0], parts[1], parts[2], parts[3], parts[4], parts[5]
        arcs[aid] = (u, v, ell, up, w)
        adj.setdefault(u, []).append((v, aid, 1))
        adj.setdefault(v, []).append((u, aid, -1))

    durations: Dict[int, int] = {}
    for raw in solution_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [int(x.strip()) for x in line.split(";")]
        durations[parts[0]] = parts[1]

    violations: List[str] = []
    total_slack = 0
    for aid, (_u, _v, ell, up, w) in arcs.items():
        if aid not in durations:
            violations.append(f"missing_duration:{aid}")
            continue
        d = durations[aid]
        if not (ell <= d <= up):
            violations.append(f"bounds_act_{aid}:{d}_not_in_[{ell},{up}]")
        total_slack += w * (d - ell)

    if violations:
        return False, total_slack, violations

    # Reconstruct vertex potentials mod period_t along each connected component's BFS tree
    pot: Dict[int, int] = {}
    for start in sorted(adj):
        if start in pot:
            continue
        pot[start] = 0
        q = deque([start])
        while q:
            u = q.popleft()
            for v, aid, sgn in adj[u]:
                step = durations[aid] if sgn == 1 else -durations[aid]
                exp_v = (pot[u] + step) % period_t
                if v not in pot:
                    pot[v] = exp_v
                    q.append(v)
                elif pot[v] != exp_v:
                    violations.append(f"cycle_integrality_act_{aid}:pot[{v}]={pot[v]}!=exp_{exp_v}")
    return len(violations) == 0, total_slack, violations


def selftest() -> int:
    pi = [20, 30, 45, 55, 0, 10, 40]
    acts = [
        (0, 1, 10, 20, 1),
        (1, 2, 15, 25, 1),
        (2, 3, 10, 20, 1),
        (3, 4, 0, 15, 1),
        (4, 5, 10, 20, 1),
        (5, 6, 30, 45, 1),
        (5, 0, 0, 25, 5),
        (6, 2, 40, 65, 3),
    ]
    ok, obj, viols = evaluate_pesp_timetable(60, pi, acts)
    assert ok and obj == 130 and viols == []

    # Official PESPlib homepage semicolon CSV format check
    with tempfile.TemporaryDirectory() as td:
        inst_f = Path(td) / "example.csv"
        sol_f = Path(td) / "example.sol"
        inst_f.write_text("#instance example\n1; 1; 2; 50; 55; 10\n2; 2; 3; 40; 50; 20\n3; 1; 3; 30; 40; 15\n", encoding="utf-8")
        sol_f.write_text("#solution example\n1; 50\n2; 40\n3; 30\n", encoding="utf-8")
        ok2, obj2, viols2 = verify_pesplib_files(inst_f, sol_f, 60)
        assert ok2 and obj2 == 0 and viols2 == []
    print(f"PESP_EVAL_EXPORT_OK (T=60 feasible={ok}, exact_weighted_slack={obj}, pesplib_csv_ok={ok2})")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) >= 2:
        t_per = 60
        if "--period" in sys.argv:
            t_per = int(sys.argv[sys.argv.index("--period") + 1])
        ok_f, slack_f, v_f = verify_pesplib_files(Path(args[0]), Path(args[1]), t_per)
        print(f"PESPLIB_VERIFY feasible={ok_f} period={t_per} weighted_slack={slack_f} violations={len(v_f)}")
        sys.exit(0 if ok_f else 1)
    print("Usage: python3 exports/pesp_timetable_eval.py --selftest | <INSTANCE.csv> <SOLUTION.sol> [--period 60]")
