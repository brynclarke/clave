#!/usr/bin/env python3
"""Mint declarative Negative-Binomial, 128-bit 1-step Markov ring-propagated, and Multi-Tier
Sparse Orbit-Chain Base-3 Syracuse global M_n(2, 3) certificates (`syracuse_wedge_rational`).

Examples:
  python3 -I -B examples/mint_syracuse_prefix_cover.py --levels 10 11 12 --out certs/community/syracuse_q3_n10_to_n12.cert.json
  python3 -I -B examples/mint_syracuse_prefix_cover.py --levels 30 31 32 33 34 35 --out certs/community/syracuse_q3_n30_to_n35.cert.json
"""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import verify_white as VW  # noqa: E402


def mint_q3_level(n: int, markov_m0: int = -1, sparse_tiers: int = -1, ring_depth: int = 11) -> dict:
    if not (2 <= n <= VW.MAX_PREFIX_N):
        raise ValueError(f"Level n={n} outside [2, {VW.MAX_PREFIX_N}]")
    if markov_m0 < 0:
        use_m0 = 14 if n >= 43 else (12 if n >= 37 else (11 if n >= 27 else 0))
    else:
        use_m0 = markov_m0
    if use_m0 > 0 and use_m0 >= n:
        use_m0 = 0
    if sparse_tiers < 0:
        use_sp = (2 if n >= 43 else (4 if n >= 35 else (3 if n == 34 else (2 if n >= 32 else (1 if n >= 29 else 0))))) if use_m0 > 0 else 0
    else:
        use_sp = sparse_tiers
    if use_m0 + use_sp >= n:
        use_sp = max(0, n - 1 - use_m0)

    seed_m = use_m0 if use_m0 > 0 else min(ring_depth, max(1, n - 1))
    rings_mh, rx0, ry0, rr0 = VW._build_q3_full_disk_ring_int128(seed_m)

    qn = 3 ** n
    one128 = VW.ONE_128
    b128 = VW.BITS_128

    best_lo = 0
    best_hi = 0
    w_xi = 1
    for k in range(max(1, (6 * n) // 5 - 2), 2 * n + 10):
        xi = pow(2, k, qn)
        xi_can = xi if (xi << 1) < qn else (qn - xi)
        if n > seed_m:
            ml, mh = VW._eval_skew_ray_from_q3_ring_int128(seed_m, rx0, ry0, rr0, n, xi_can, 0, 0)[0]
        else:
            fl_lo, fl_hi = VW._eval_skew_ray_int128(3, n, xi_can, 0)[0]
            ml = (fl_lo * one128).numerator
            mh = (fl_hi * one128).numerator
        if ml > best_lo:
            best_lo, best_hi, w_xi = ml, mh, xi_can

    scale = 10 ** 12
    lo_num = (best_lo * scale) >> b128
    hi_num = (best_hi * scale + one128 - 1) >> b128
    if hi_num <= lo_num:
        hi_num = lo_num + 1

    front_m = use_m0 + use_sp
    start_m = (front_m + 1) if use_m0 > 0 else 1
    nb_weights = {}
    for m in range(start_m, n):
        d = n - m
        amax = (2 * d + 40 + 8 * VW._isqrt_floor(d)) if (m > seed_m) else (4 * d + 48)
        comb = 1
        ws = []
        mass_num = 0
        for a in range(d, amax + 1):
            if a > d:
                comb = comb * (a - 1) // (a - d)
            w_sc = comb << (amax - a)
            ws.append(w_sc)
            mass_num += w_sc
        tail_num = (1 << amax) - mass_num
        nb_weights[m] = (d, amax, ws, tail_num)

    pruned = []
    leaves = []

    def dfs(eta: int, m: int, qm: int):
        eta_conj = qm - eta
        if m == n:
            eta_can = eta if (eta << 1) < qm else eta_conj
            if n > seed_m:
                _ml, mh = VW._eval_skew_ray_from_q3_ring_int128(seed_m, rx0, ry0, rr0, n, eta_can, 0, 0)[0]
            else:
                _fl_lo, fl_hi = VW._eval_skew_ray_int128(3, n, eta_can, 0)[0]
                mh = (fl_hi * one128).numerator
            if mh * scale > hi_num * one128:
                raise RuntimeError(f"Leaf {eta} exceeded candidate witness upper bound")
            leaves.append(eta)
            if eta_conj != eta:
                leaves.append(eta_conj)
            return
        d, amax, ws, tail_num = nb_weights[m]
        eta_can = eta if (eta << 1) < qm else eta_conj
        if m in rings_mh:
            ring_m = rings_mh[m]
            inv2 = (qm + 1) >> 1
            z = (eta_can * pow(inv2, d, qm)) % qm
            tot_num = 0
            for w_sc in ws:
                tot_num += w_sc * ring_m[z]
                z = (z * inv2) % qm
        else:
            ray_slice = VW._eval_skew_ray_from_q3_ring_int128(seed_m, rx0, ry0, rr0, m, eta_can, d, amax)
            tot_num = 0
            for w_sc, (_ml_u, mh_val) in zip(ws, ray_slice):
                tot_num += w_sc * mh_val
        if (tot_num + (tail_num << b128)) * scale <= hi_num * (1 << (amax + b128)):
            pruned.append([eta, m])
            if eta_conj != eta:
                pruned.append([eta_conj, m])
            return
        qm1 = qm * 3
        for c in (0, 1, 2):
            dfs(eta + c * qm, m + 1, qm1)

    if use_m0 > 0:
        qm0 = 3 ** use_m0
        ub0 = VW._propagate_q3_markov_ring_ub_int128(rings_mh[use_m0], use_m0, n - use_m0)
        hi_scaled = hi_num << b128
        cur_surv = [e for e in range(1, qm0 // 2 + 1) if (e % 3 != 0) and (ub0[e] * scale > hi_scaled)]
        cur_store = (rx0, ry0, rr0)
        m_cur = use_m0
        for idx_t in range(use_sp):
            qm_p = 3 ** m_cur
            qm_n = qm_p * 3
            half_n = qm_n >> 1
            cands = sorted(
                (e_p + c * qm_p) if (e_p + c * qm_p) <= half_n else (qm_n - (e_p + c * qm_p))
                for e_p in cur_surv
                for c in (0, 1, 2)
            )
            cur_surv, cur_store = VW._sparse_orbit_tier_prune_q3_int128(
                m_cur, cur_store, cands, n, hi_num, scale, keep_disks_for_next_tier=(idx_t + 1 < use_sp)
            )
            m_cur += 1
        cur_store = None
        if 2 * len(cur_surv) > VW.MAX_PREFIX_NODES:
            raise RuntimeError(
                f"n={n}: {2 * len(cur_surv)} residue classes mod 3^{front_m} survive the Markov ring and sparse tiers, "
                f"more than the referee's {VW.MAX_PREFIX_NODES}-node cap can cover (out of reach for this bound)"
            )
        qm_f = 3 ** front_m
        qm_f1 = qm_f * 3
        for e_f in cur_surv:
            for c in (0, 1, 2):
                dfs(e_f + c * qm_f, front_m + 1, qm_f1)
    else:
        dfs(1, 1, 3)

    entry = {
        "q": 3,
        "n": n,
        "witness_xi": w_xi,
        "enclosure": [f"{lo_num}/{scale}", f"{hi_num}/{scale}"],
        "pruned_prefixes": pruned,
        "surviving_leaves": leaves,
    }
    if use_m0 > 0:
        entry["markov_base_ring_m0"] = use_m0
        if use_sp > 0:
            entry["sparse_orbit_tiers"] = use_sp
    return entry


def main() -> int:
    ap = argparse.ArgumentParser(description="Mint zero-float Base-3 Syracuse global prefix-tree certificates.")
    ap.add_argument("--levels", type=int, nargs="+", required=True, help="Target level(s) n >= 2 (e.g. 30 31 32 33 34 35 or 51)")
    ap.add_argument("--markov-m0", type=int, default=-1, help="1-step Markov base ring depth (-1 = auto)")
    ap.add_argument("--sparse-tiers", type=int, default=-1, help="Sparse orbit tiers above m0 (-1 = auto)")
    ap.add_argument("--ring-depth", type=int, default=11, help="Precomputed q=3 ring depth when markov-m0=0 (default: 11)")
    ap.add_argument("--out", type=str, required=True, help="Output .cert.json path")
    args = ap.parse_args()

    trees = [
        mint_q3_level(lv, markov_m0=args.markov_m0, sparse_tiers=args.sparse_tiers, ring_depth=args.ring_depth)
        for lv in args.levels
    ]
    cert = {
        "kind": "syracuse_wedge_rational",
        "q3_n1_cyclotomic": {"a": -1, "b": 1, "den": 3},
        "q3_n1_M1_squared": "1/3",
        "global_prefix_certificates": trees,
        "certified_crossovers": [],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MINTED_AND_VERIFIED: {out_p} -> {VW.verify_file(out_p)['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
