#!/usr/bin/env python3
"""Mint zero-float enclosures |phi_m(xi)| of the base-q Syracuse / carry-walk characteristic function
(`syracuse_wedge_rational`, field `central_value_enclosures`): the central value at xi = 1, or any unit frequency.

For each depth m the referee's own evaluator (2m + 128 working bits, exact binomial-tail burn-in) gives an
interval [t_lo, t_hi]. The certificate states the tightest decimal enclosure with `--digits` significant
digits around it; the referee recomputes the interval and requires
    0 < c_lo <= t_lo,  t_hi <= c_hi,  width <= 10^-9,  width <= c_lo * 10^-9  (m > 51).

`--xi-log2 K` sets xi = 2^K, a point on the doubling ray. Any |phi_m(xi)| at a unit xi is a certified lower bound
for the global maximum M_m(2, q); near the crest of the ray (for q = 3, K about 6 to 7 below m * log2(3)) it is far
larger than the central value: 3.18e-07 against 6.34e-40 at m = 160, K = 247.

Cost grows roughly like m^3: about 0.2 s at m = 100, 3 s at m = 300, 16 s at m = 500 per referee pass.

Examples. The first two reproduce the files in certs/community/ byte for byte:
  python3 -I -B examples/mint_central_values.py --m 100 150 200 250 --out certs/community/syracuse_q3_central_values_m100_to_m250.cert.json
  python3 -I -B examples/mint_central_values.py --m 160 --xi-log2 247 --out certs/community/syracuse_q3_ray_crest_m160.cert.json
Not shipped: central values at m = 300..500 (about 40 s per referee pass) and at every m from 1 to 150 (about 18 s):
  python3 -I -B examples/mint_central_values.py --m 300 350 400 450 500 --out /tmp/syracuse_q3_central_values_m300_to_m500.cert.json
  python3 -I -B examples/mint_central_values.py --m $(seq 1 150) --out /tmp/syracuse_q3_central_values_m1_to_m150_dense.cert.json
"""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import verify_white as VW  # noqa: E402


def central_enclosure(q: int, m: int, xi: int, digits: int) -> dict:
    if not (3 <= q <= VW.MAX_WEDGE_Q and q % 2 == 1 and 1 <= m <= VW.MAX_CENTRAL_M):
        raise ValueError(f"(q={q}, m={m}) outside the referee's bounds")
    if not (1 <= xi < q ** m) or xi % q == 0:
        raise ValueError(f"xi={xi} must be a unit modulo {q}^{m}")
    t_lo, t_hi = VW._eval_skew_ray_scaled(q, m, xi, 0, bits=2 * m + 128, r_burn=VW._negbin_burn_for(m, m + 128))[0]
    if t_lo <= 0:
        raise ValueError(f"No positive lower bound at (q={q}, m={m}, xi={xi})")
    # decimal exponent k with 10^(digits-1) <= t_lo * 10^k < 10^digits, all in integers
    k = digits
    while t_lo.numerator * 10 ** k < t_lo.denominator * 10 ** (digits - 1):
        k += 1
    scale = 10 ** k
    lo = (t_lo.numerator * scale) // t_lo.denominator
    hi = -((-t_hi.numerator * scale) // t_hi.denominator)
    if (hi - lo) * 10 ** 9 > lo:
        raise ValueError(f"Evaluator interval too wide for {digits} digits at m={m}")
    return {"q": q, "m": m, "xi": xi, "enclosure": [f"{lo}/{scale}", f"{hi}/{scale}"]}


def main() -> int:
    ap = argparse.ArgumentParser(description="Mint zero-float enclosures |phi_m(xi)|: central values (xi = 1) or any unit frequency.")
    ap.add_argument("--m", type=int, nargs="+", required=True, help="Depths m (1..600)")
    ap.add_argument("--q", type=int, default=3, help="Odd base q (default 3)")
    freq = ap.add_mutually_exclusive_group()
    freq.add_argument("--xi", type=int, default=1, help="Frequency xi as a decimal integer, a unit modulo q (default 1: the central value)")
    freq.add_argument("--xi-log2", type=int, metavar="K", help="Frequency xi = 2^K, a point on the doubling ray, instead of --xi")
    ap.add_argument("--digits", type=int, default=15, help="Significant decimal digits stated (default 15)")
    ap.add_argument("--out", type=str, required=True, help="Output .cert.json path")
    args = ap.parse_args()
    if not (10 <= args.digits <= 60):
        raise SystemExit("--digits must lie in [10, 60]")
    if args.xi_log2 is not None and not (0 <= args.xi_log2 <= 16 * VW.MAX_CENTRAL_M):
        raise SystemExit(f"--xi-log2 must lie in [0, {16 * VW.MAX_CENTRAL_M}]")
    xi = args.xi if args.xi_log2 is None else 2 ** args.xi_log2
    cert = {
        "kind": "syracuse_wedge_rational",
        "q3_n1_cyclotomic": {"a": -1, "b": 1, "den": 3},
        "q3_n1_M1_squared": "1/3",
        "certified_crossovers": [],
        "central_value_enclosures": [central_enclosure(args.q, m, xi, args.digits) for m in sorted(set(args.m))],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(cert, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MINTED_AND_VERIFIED: {out_p} -> {VW.verify_file(out_p)['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
