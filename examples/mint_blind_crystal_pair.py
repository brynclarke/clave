#!/usr/bin/env python3
"""Mint a qualifying White Dozen `blind_crystal_pair` `.cert.json` (1-orbit screw vs glide).

Builds vertex-transitive 3D tetragonal `4_1` screw vs staircase-glide frameworks on `(Z/mZ)^2`
satisfying `R_c >= 6.0 A`, `R_c / d_NN = sqrt(6) >= 2.2`, and 4-round 1-WL blindness in < 0.8s.

Example:
  python3 -I -B examples/mint_blind_crystal_pair.py --grid-mod 4 --scale "3/2" \
      --out certs/community/tetragonal_m4_screw_vs_glide.cert.json
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import verify_white as VW  # noqa: E402


def build_screw_vs_glide(m: int, h_sq: Fraction = Fraction(2, 1)) -> tuple:
    if m < 4:
        raise ValueError("Require grid modulus m >= 4 so dz=1,2 shells match modulo m")
    xy_a = [(0, 0), (1, 0), (1, 1), (0, 1)]
    xy_b, cx, cy = [], 0, 0
    for step in range(2 * m):
        xy_b.append((cx % m, cy % m))
        cx, cy = (cx + 1, cy) if step % 2 == 0 else (cx, cy + 1)

    def pack(xy: list) -> dict:
        p = len(xy)
        g33 = Fraction(p * p, 1) * h_sq
        gram = [[f"{m * m}", "0", "0"], ["0", f"{m * m}", "0"], ["0", "0", f"{g33}"]]
        sites = [[f"{Fraction(x, m)}", f"{Fraction(y, m)}", f"{Fraction(k, p)}"] for k, (x, y) in enumerate(xy)]
        return {"period_layers": p, "gram_matrix": gram, "sites": sites}

    return pack(xy_a), pack(xy_b)


def main() -> int:
    ap = argparse.ArgumentParser(description="Mint a zero-float 1-WL-blind 3D screw vs glide crystal pair.")
    ap.add_argument("--grid-mod", type=int, default=4, help="Tetragonal in-plane grid modulus m >= 4 (e.g. 4, 5, 6)")
    ap.add_argument("--scale", default="3/2", help="Unit grid scale in Angstroms (e.g. '3/2' -> d_NN=2.60 A, R_c=6.36 A)")
    ap.add_argument("--family", default="tetragonal_screw_framework", help="Parent topology family tag")
    ap.add_argument("--out", required=True, help="Output .cert.json path")
    args = ap.parse_args()

    ca, cb = build_screw_vs_glide(args.grid_mod)
    cert = {
        "kind": "blind_crystal_pair",
        "pairs": [{
            "id": f"tetragonal_m{args.grid_mod}_screw_vs_glide",
            "qualifies_white_dozen": True,
            "physical_scale_angstrom": args.scale,
            "topology_family": args.family,
            "blind_cutoff_d2": "18",
            "wl_rounds": 4,
            "require_wl_blind": True,
            "separator": {"kind": "beyond_cutoff_radial", "sep_cutoff_d2": "20"},
            "crystal_a": ca,
            "crystal_b": cb,
        }],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MINTED_AND_VERIFIED: {out_p} -> {VW.verify_file(out_p)['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
