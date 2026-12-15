#!/usr/bin/env python3
"""Mint a zero-float Carry-Wedge crossover `.cert.json` for any odd base `q`.

Example:
  python3 -I -B examples/mint_carry_crossover.py --q 2049 --out certs/community/wedge_q2049_n225.cert.json
"""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import clave_kernel as CK  # noqa: E402
from referee import verify_white as VW  # noqa: E402


def bracket_1e12(iv: tuple) -> list:
    scale = 10 ** 12
    lo, hi = iv
    il = (lo.numerator * scale) // lo.denominator
    ih = (hi.numerator * scale + hi.denominator - 1) // hi.denominator
    if il == ih:
        ih += 1
    return [f"{il}/{scale}", f"{ih}/{scale}"]


def find_crossover_depth(q: int, max_n: int = 800) -> int:
    for probe_cap in (120, 360, max_n):
        res = CK.high_wedge_crossover(q=q, n_target=min(probe_cap, max_n), c_law=q - 2, c_rival=1)
        if res.get("first_crossover_n") is not None:
            return int(res["first_crossover_n"])
    raise RuntimeError(f"Base q={q} did not cross unity within n <= {max_n} (Fermat valley < 1)")


def main() -> int:
    ap = argparse.ArgumentParser(description="Mint a zero-float base-q carry-wedge crossover certificate.")
    ap.add_argument("--q", type=int, required=True, help="Odd modulus base q >= 9 (e.g. 1025, 2049, 4097)")
    ap.add_argument("--n-star", type=int, default=0, help="Known crossover depth n_* (0 = auto-discover)")
    ap.add_argument("--out", type=str, required=True, help="Output .cert.json path")
    args = ap.parse_args()

    n_star = args.n_star or find_crossover_depth(args.q)
    t1 = VW._certify_wedge_int128_from_scratch(args.q, n_star, 1)
    tt = VW._certify_wedge_int128_from_scratch(args.q, n_star, args.q - 2)
    cert = {
        "kind": "syracuse_wedge_rational",
        "q3_n1_cyclotomic": {"a": -1, "b": 1, "den": 3},
        "q3_n1_M1_squared": "1/3",
        "certified_crossovers": [{
            "q": args.q,
            "n_star": n_star,
            "prev_seed1": bracket_1e12(t1[n_star - 1]),
            "prev_seed_top": bracket_1e12(tt[n_star - 1]),
            "curr_seed1": bracket_1e12(t1[n_star]),
            "curr_seed_top": bracket_1e12(tt[n_star]),
        }],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MINTED_AND_VERIFIED: {out_p} -> {VW.verify_file(out_p)['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
