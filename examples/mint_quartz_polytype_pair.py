#!/usr/bin/env python3
"""Mint a White Dozen `blind_crystal_pair` from two stacking polytypes of beta-quartz-type layers.

Every layer is a hexagonal lattice (a = 2 units, gamma = 120 degrees) on one of the four cosets of L/2L:
(0,0), (1/2,0), (1/2,1/2), (0,1/2). A layer never repeats the coset of the one or two layers below it, so each
site has two bonds up and two down (a 4-connected T-net with one first-shell geometry throughout). Layer k+3
then has exactly two choices, written as a cyclic word over {H, Z}:
  H  helical turn: return to the coset of layer k      all-H = quartz net (qtz)
  Z  zigzag turn:  take the one coset not yet used     all-Z = diamond / cristobalite net (dia)
Any two words agree on every distance shell through two layers. The default pair, (HZ) against (HHHZZZ), also
agrees through three layers and under 1-WL at every round, and first differs at the fourth layer (d^2 = 16 h^2).

With h^2 = 8/15 and 5/2 Angstrom per unit the metric is that of beta-quartz: a = 5.00 A, 1.83 A per layer
(5.48 A per three layers), T-T = 3.10 A.

Example:
  python3 -I -B examples/mint_quartz_polytype_pair.py --out certs/community/trigonal_quartz_layers_hz_vs_hhhzzz.cert.json
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import verify_white as VW  # noqa: E402

COSETS = (("0", "0"), ("1/2", "0"), ("1/2", "1/2"), ("0", "1/2"))


def stack_cosets(word: str) -> list:
    """Coset index of every layer over one full translational period of the cyclic H/Z word."""
    if not word or set(word) - {"H", "Z"}:
        raise ValueError("Stacking word must be a non-empty string over {H, Z}")
    seq, seen, k = [0, 1, 2], {}, 0
    while True:
        state = (seq[k], seq[k + 1], seq[k + 2], k % len(word))
        if state in seen:
            return seq[seen[state]:k]
        seen[state] = k
        seq.append(seq[k] if word[k % len(word)] == "H" else ({0, 1, 2, 3} - set(seq[k:k + 3])).pop())
        k += 1


def build_crystal(word: str, h_sq: Fraction) -> dict:
    layers = stack_cosets(word)
    n = len(layers)
    gram = [["4", "-2", "0"], ["-2", "4", "0"], ["0", "0", f"{Fraction(n * n, 1) * h_sq}"]]
    sites = [[COSETS[c][0], COSETS[c][1], f"{Fraction(k, n)}"] for k, c in enumerate(layers)]
    return {"period_layers": n, "stacking_word": word, "gram_matrix": gram, "sites": sites}


def main() -> int:
    ap = argparse.ArgumentParser(description="Mint a zero-float blind pair of quartz-layer stacking polytypes.")
    ap.add_argument("--word-a", default="HZ", help="Cyclic H/Z stacking word of crystal A")
    ap.add_argument("--word-b", default="HHHZZZ", help="Cyclic H/Z stacking word of crystal B")
    ap.add_argument("--h-sq", default="8/15", help="Squared layer spacing in units of (a/2)^2 (beta-quartz: 8/15)")
    ap.add_argument("--scale", default="5/2", help="Angstrom per unit (5/2 -> a = 5.00 A, T-T = 3.10 A)")
    ap.add_argument("--blind", default="39/5", help="blind_cutoff_d2: last common shell (default pair: 39/5)")
    ap.add_argument("--sep", default="128/15", help="sep_cutoff_d2: first shell that differs (16 h^2 = 128/15)")
    ap.add_argument("--family", default="trigonal_silica_net", help="Parent topology family tag")
    ap.add_argument("--out", required=True, help="Output .cert.json path")
    args = ap.parse_args()

    h_sq = Fraction(args.h_sq)
    cert = {
        "kind": "blind_crystal_pair",
        "pairs": [{
            "id": f"trigonal_quartz_layers_{args.word_a}_vs_{args.word_b}",
            "qualifies_white_dozen": True,
            "physical_scale_angstrom": args.scale,
            "topology_family": args.family,
            "blind_cutoff_d2": args.blind,
            "wl_rounds": 8,
            "require_wl_blind": True,
            "separator": {"kind": "beyond_cutoff_radial", "sep_cutoff_d2": args.sep},
            "crystal_a": build_crystal(args.word_a, h_sq),
            "crystal_b": build_crystal(args.word_b, h_sq),
        }],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MINTED_AND_VERIFIED: {out_p} -> {VW.verify_file(out_p)['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
