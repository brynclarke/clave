#!/usr/bin/env python3
"""Mint a zero-float PESP Odijk cycle + upper-multiplier dual `.cert.json` from a PESPlib file.

Example:
  python3 -I -B examples/mint_pesp_cycle_dual.py --csv harbors/pesplib/BL1.txt \
      --pesplib-name BL1 --out /tmp/bl1_starter_dual.cert.json
"""
import argparse
from collections import deque
from fractions import Fraction
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import verify_white as VW  # noqa: E402

def short_span_cycles(n_ev: int, arcs: dict, T: int) -> list:
    adj = [[] for _ in range(n_ev)]
    for aid, (u, v, ell, up, _w) in sorted(arcs.items()):
        adj[u].append((up - ell, v, aid, 1))
        adj[v].append((up - ell, u, aid, -1))
    for nbrs in adj:
        nbrs.sort()
    par, tree = {}, set()
    for r in range(n_ev):
        if r not in par:
            par[r], q = (None, None, 0), deque([r])
            while q:
                u = q.popleft()
                for _sp, v, aid, s in adj[u]:
                    if v not in par:
                        par[v], _ = (u, aid, s), tree.add(aid)
                        q.append(v)

    def rpath(x: int) -> list:
        out = []
        while par[x][0] is not None:
            x, aid, s = par[x]
            out.append((aid, s))
        return out

    cycs = []
    for aid, (u, v, *_r) in sorted(arcs.items()):
        if aid not in tree and u != v:
            pu, pv = rpath(u), rpath(v)
            while pu and pv and pu[-1][0] == pv[-1][0]:
                pu.pop(), pv.pop()
            c = [(a, s) for a, s in reversed(pu)] + [(aid, 1)] + [(a, -s) for a, s in pv]
            al = (-sum(s * arcs[a][2] for a, s in c)) % T
            if al and len(c) <= 16:
                cycs.append((c, al, al * (T - al)))
    return cycs

def main() -> int:
    ap = argparse.ArgumentParser(description="Optimize zero-float Odijk + upper-bound dual cuts.")
    ap.add_argument("--csv", required=True, help="Relative path inside harbors/pesplib/*.{csv,txt}")
    ap.add_argument("--period", type=int, default=60)
    ap.add_argument("--pesplib-name", default="", help="Optional official name (e.g. BL1, R1L1)")
    ap.add_argument("--out", required=True, help="Output .cert.json path")
    args = ap.parse_args()
    rows = [ln.split(";") for ln in (ROOT / args.csv).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]
    n_ev, arcs, sha = VW._load_pesp_arcs({"n_events": max(max(int(r[1]), int(r[2])) for r in rows), "instance_csv_path": args.csv})
    T, cycs, load = args.period, short_span_cycles(n_ev, arcs, args.period), {a: 0.0 for a in arcs}
    lam = [0.0] * len(cycs)
    for _sw in range(6):
        for k, (c, al, rhs) in enumerate(cycs):
            for a, s in c:
                load[a] -= lam[k] * ((T - al) if s == 1 else al)
            lam[k], slope, bps = 0.0, float(rhs), []
            for a, s in c:
                cf = float((T - al) if s == 1 else al)
                pen = (arcs[a][3] - arcs[a][2]) * cf
                if load[a] >= arcs[a][4]: slope -= pen
                else: bps.append(((arcs[a][4] - load[a]) / cf, pen))
            for bp, pen in sorted(bps) if slope > 0 else []:
                slope -= pen
                if slope <= 0:
                    lam[k] = bp
                    for a, s in c: load[a] += bp * ((T - al) if s == 1 else al)
                    break
    cuts, lhs, lb = [], {a: Fraction(0, 1) for a in arcs}, Fraction(0, 1)
    for k, (c, al, rhs) in enumerate(cycs):
        ql = Fraction(int(round(lam[k] * 720)), 720)
        if ql > 0:
            cuts.append({"id": f"c{k}", "signed_arcs": [[a, s] for a, s in c], "multiplier": f"{ql}"})
            for a, s in c: lhs[a] += ql * ((T - al) if s == 1 else al)
            lb += ql * rhs
    um = {str(a): f"{lhs[a] - arcs[a][4]}" for a in arcs if lhs[a] > arcs[a][4]}
    lb -= sum((lhs[a] - arcs[a][4]) * (arcs[a][3] - arcs[a][2]) for a in arcs if lhs[a] > arcs[a][4])
    cert = {"kind": "pesp_farkas_dual", "period_T": T, "n_events": n_ev, "instance_csv_path": args.csv, "canonical_arcs_sha256": sha, "cycle_cuts": cuts, "upper_multipliers": um, "claimed_lower_bound": str(int(lb)), **({"pesplib_instance": args.pesplib_name} if args.pesplib_name else {})}
    out_p = Path(args.out); out_p.parent.mkdir(parents=True, exist_ok=True); out_p.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MINTED_AND_VERIFIED: {out_p} -> {VW.verify_file(out_p)['result']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
