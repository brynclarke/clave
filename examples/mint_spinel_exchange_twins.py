#!/usr/bin/env python3
"""Mint a White Dozen `blind_crystal_pair` from the two octahedral halves of one ordered inverse spinel.

Ideal spinel in units of a/8 (every coordinate an odd integer on the octahedral 16d sites):
  octahedral sites  (5,5,5), (5,7,7), (7,5,7), (7,7,5)  + fcc translations (0,4,4), (4,0,4), (4,4,0)
An inverse spinel B[AB]O4 (Mg[MgTi]O4, qandilite) puts one A and one B on every two octahedral sites. Anderson's
rule (Phys. Rev. 102, 1008, 1956) asks every tetrahedron of octahedral sites to carry two A and two B. The
ordering used here obeys it and has 8 octahedral sites per primitive cell (space group C2/c):
  sublattice (5,5,5)             all Ti
  sublattice (7,7,5)             all Mg
  sublattices (5,7,7), (7,5,7)   Ti / Mg alternating with the parity of (x + y - z - 5) / 8, in antiphase
Seen down z, every octahedral chain along [110] (z = 1 mod 4) and along [1-10] (z = 3 mod 4) alternates Ti, Mg.

Crystal A is the Ti half and crystal B the octahedral-Mg half of that one ordering (equivalently, the Ti
sublattices of the ordering and of its twin with Mg and Ti exchanged). They agree on every distance shell at
every radius, not only inside the stated cutoff:
  * same-direction chains: shifting a site one step along its own chain flips the colour of every site on the
    parallel chains and keeps all distances among them;
  * crossing chains: the mirror through the site that contains its chain maps each crossing chain onto itself
    about a bond midpoint, so equidistant sites pair up as one Ti and one Mg, whatever the phase.
Hence each Ti site and the Mg site one step along its chain have identical distance histograms. Both halves
have two site classes that the same map preserves, so 1-WL agrees at every round as well.

They are not congruent. Nearest-neighbour Ti strings are straight rods in A and period-4 crankshafts in B, and
the graph of second neighbours (d^2 = 24) has no closed 4-loop in A and four per site in B. That loop count is
the separator; no radial shell ever separates the pair.

Scale 211/200 Angstrom per unit is a = 8.44 A (synthetic Mg2TiO4): Ti-Ti = 2.98 A, default cutoff 2a = 16.88 A.
The cell (4,-4,0), (8,8,0), (0,0,16) is orthorhombic with 16 sites per half.

Example:
  python3 -I -B examples/mint_spinel_exchange_twins.py --out certs/community/cubic_spinel_rods_vs_crankshafts.cert.json
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import verify_white as VW  # noqa: E402

OCT_BASIS = ((5, 5, 5), (5, 7, 7), (7, 5, 7), (7, 7, 5))


def octahedral_sublattice(x: int, y: int, z: int):
    """Index 0..3 of the octahedral sublattice holding (x, y, z), or None if it is not an octahedral site."""
    if x % 2 == 0 or y % 2 == 0 or z % 2 == 0:
        return None
    pattern = (x % 4 == 1, y % 4 == 1, z % 4 == 1)
    k = {(True, True, True): 0, (True, False, False): 1, (False, True, False): 2, (False, False, True): 3}.get(pattern)
    if k is None:
        return None
    tx, ty, tz = x - OCT_BASIS[k][0], y - OCT_BASIS[k][1], z - OCT_BASIS[k][2]
    if tx % 4 or ty % 4 or tz % 4 or ((tx + ty + tz) // 4) % 2:
        return None
    return k


def is_ti(x: int, y: int, z: int) -> bool:
    """Colouring rule of the ordering (True = Ti, False = octahedral Mg)."""
    k = octahedral_sublattice(x, y, z)
    if k is None:
        raise ValueError(f"({x}, {y}, {z}) is not an octahedral site")
    if k == 0:
        return True
    if k == 3:
        return False
    even = ((x + y - z - 5) // 8) % 2 == 0
    return even if k == 1 else not even


def build_half(want_ti: bool, cells_c: int) -> dict:
    """One octahedral half in the cell a = (4,-4,0), b = (8,8,0), c = (0,0,16*cells_c)."""
    sites = []
    for z in range(16 * cells_c):
        for x in range(12):
            for y in range(-4, 8):
                if octahedral_sublattice(x, y, z) is None:
                    continue
                fa, fb, fc = Fraction(x - y, 8), Fraction(x + y, 16), Fraction(z, 16 * cells_c)
                if 0 <= fa < 1 and 0 <= fb < 1 and is_ti(x, y, z) == want_ti:
                    sites.append((fa, fb, fc))
    return {
        "octahedral_half": "Ti" if want_ti else "Mg",
        "gram_matrix": [["32", "0", "0"], ["0", "128", "0"], ["0", "0", f"{256 * cells_c * cells_c}"]],
        "sites": [[f"{c}" for c in s] for s in sorted(sites)],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Mint the zero-float blind pair of exchange twins on inverse spinel.")
    ap.add_argument("--scale", default="211/200", help="Angstrom per unit of a/8 (211/200 -> a = 8.44 A)")
    ap.add_argument("--blind", default="256", help="blind_cutoff_d2 in units of (a/8)^2 (256 = two lattice parameters); "
                    "above 256 use --cells-c 2 and a referee that enumerates periodic images completely")
    ap.add_argument("--bond", default="24", help="bond_d2 of the separating loop graph (24 = second Ti-Ti shell)")
    ap.add_argument("--loop-len", type=int, default=4, help="Length of the closed non-backtracking loops counted")
    ap.add_argument("--cells-c", type=int, default=1, help="Cell length along c in units of 2a")
    ap.add_argument("--family", default="cubic_spinel_octa", help="Parent topology family tag")
    ap.add_argument("--out", required=True, help="Output .cert.json path")
    args = ap.parse_args()

    if args.cells_c < 1:
        raise ValueError("--cells-c must be at least 1")
    cert = {
        "kind": "blind_crystal_pair",
        "pairs": [{
            "id": "cubic_spinel_exchange_twins_rods_vs_crankshafts",
            "qualifies_white_dozen": True,
            "physical_scale_angstrom": args.scale,
            "topology_family": args.family,
            "blind_cutoff_d2": args.blind,
            "wl_rounds": 8,
            "require_wl_blind": True,
            "separator": {"kind": "nb_loop_per_site", "bond_d2": args.bond, "loop_len": args.loop_len},
            "crystal_a": build_half(True, args.cells_c),
            "crystal_b": build_half(False, args.cells_c),
        }],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MINTED_AND_VERIFIED: {out_p} -> {VW.verify_file(out_p)['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
