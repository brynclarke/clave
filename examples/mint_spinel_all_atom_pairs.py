#!/usr/bin/env python3
"""Mint all-atom, species-labelled inverse-spinel `Mg[MgTi]O4` pairs (`blind_crystal_pair`, family `cubic_spinel_octa`).

Every atom of the ideal spinel is present (tetrahedral Mg on 8a, octahedral Mg / Ti on 16d, oxygen on 32e with
u = 3/8), in units of a/8, so the nearest-neighbour distance is the real Mg-O bond (d^2 = 3) instead of the
octahedral-octahedral contact used by the sublattice pair of Slot 07. All orderings obey Anderson's rule
(two Mg and two Ti on every octahedral tetrahedron) and are periodic stackings along [110]:
cell a1 = (0,4,4), a2 = (4,0,4), a3 = (8k, 8k, 0).

  --pair twins    White Dozen Slot 08. Ordering "rods" (k = 1, 28 atoms) against its Mg <-> Ti exchange twin on
                  the octahedral sites. Species-resolved radial shells and 1-WL agree at the blind cutoff, 1-WL
                  at a fixed point; the pair separates on closed Ti-Ti 4-loops (`bond_species`).
  --pair census   Companion radial-split benchmark, not a gallery slot (`qualifies_white_dozen` is false). Two
                  different orderings with k = 2 (56 atoms) and k = 4 (112 atoms). Species-resolved radial
                  shells agree through d^2 = 84 and differ at d^2 = 88. In a census of the 4,474 Anderson
                  orderings with at most 32 octahedral sites this is the last radial split inside a 13.0 A
                  horizon (d^2 = 152); pairs still blind there may split further out or never. Radial only:
                  1-WL separates the two at round 2, so `require_wl_blind` is false.

Why the twins are radially blind at every cutoff (the certificate itself states d^2 = 256). Let h = x + y - z.
In "rods", octahedral sublattice 0 = (5,5,5) + FCC is all Ti, sublattice 3 = (7,7,5) + FCC is all Mg, sublattice
1 = (5,7,7) + FCC is Ti where h = 5 (mod 16) and Mg where h = 13, and sublattice 2 = (7,5,7) + FCC is the reverse.
The twin exchanges Ti and Mg on all four. Two symmetries of the parent spinel matter. The mirror
m: (x,y,z) -> (y,x,z) keeps h, fixes sublattices 0 and 3 and exchanges 1 and 2, so it exchanges Ti and Mg on
{1, 2} and nowhere else. The half-turn rho: (x,y,z) -> (-x,-y,z) exchanges sublattices 0 and 3.
  (1) Every tetrahedral site, every site of sublattices 0 and 3 and every oxygen bonded to both 1 and 2 lies on a
      mirror plane x - y = 4k of that family. Seen from it, the Ti and the Mg of {1, 2} sit at identical distances.
  (2) Every tetrahedral site, every site of sublattices 1 and 2 and every other oxygen is fixed by a parent symmetry
      that exchanges sublattices 0 and 3 (the z half-turn through a tetrahedral site, the mirror x + y = const
      through the rest). Seen from it, sublattice 0 and sublattice 3 sit at identical distances.
Send each atom of "rods" to an atom of the twin: tetrahedral atoms to themselves, the other atoms of (1) by rho,
the other atoms of (2) by m. The image has the same species and, by (1) and (2), the same number of each species
at every distance, so the two crystals have the same histogram of per-site species-resolved shells at every
cutoff. The map is not one isometry and cannot be: the closed Ti-Ti 4-loop counts differ. Only the 4 tetrahedral
atoms keep their own shells; the other 24 are matched to an atom at another position. This argument is about
radial shells. 1-WL is certified by the referee at the stated cutoff and is not claimed beyond it.

Examples:
  python3 -I -B examples/mint_spinel_all_atom_pairs.py --pair twins  --out certs/community/cubic_spinel_all_atom_exchange_twins.cert.json
  python3 -I -B examples/mint_spinel_all_atom_pairs.py --pair census --out certs/community/cubic_spinel_all_atom_stacking_k2_vs_k4.cert.json
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import verify_white as VW  # noqa: E402

FCC = ((0, 0, 0), (0, 4, 4), (4, 0, 4), (4, 4, 0))
TET = ((0, 0, 0), (2, 2, 2))
OCT = ((5, 5, 5), (5, 7, 7), (7, 5, 7), (7, 7, 5))
OXY = ((3, 3, 3), (3, -3, -3), (-3, 3, -3), (-3, -3, 3), (-1, -1, -1), (5, 5, -1), (5, -1, 5), (-1, 5, 5))

# Ti positions (units a/8) inside one stacking period; every other octahedral site carries Mg.
TI_RODS_K1 = ((5, 5, 5), (5, 7, 7), (9, 9, 5), (11, 9, 7))
TI_STACK_K2 = ((5, 5, 5), (5, 7, 7), (9, 9, 5), (9, 11, 7), (13, 13, 5), (13, 15, 7), (17, 17, 5), (19, 17, 7))
TI_STACK_K4 = (
    (5, 5, 5), (5, 7, 7), (9, 9, 5), (9, 11, 7), (13, 13, 5), (13, 15, 7), (17, 17, 5), (19, 17, 7),
    (21, 21, 5), (21, 23, 7), (25, 25, 5), (25, 27, 7), (29, 29, 5), (29, 31, 7), (33, 35, 7), (35, 33, 7),
)


def _frac(p: tuple, k: int) -> tuple:
    """Exact coordinates of p on the cell a1 = (0,4,4), a2 = (4,0,4), a3 = (8k,8k,0), reduced into [0, 1)."""
    x, y, z = p
    f = (Fraction(y + z - x, 8), Fraction(x + z - y, 8), Fraction(x + y - z, 16 * k))
    return tuple(c - (c.numerator // c.denominator) for c in f)


def _residues(basis: tuple) -> frozenset:
    """Positions of one sublattice modulo 8 (every lattice translation of the cubic cell is 0 modulo 8)."""
    return frozenset(tuple((b[i] + t[i]) % 8 for i in range(3)) for b in basis for t in FCC)


TET_RES, OCT_RES, OXY_RES = _residues(TET), _residues(OCT), _residues(OXY)


def all_atom_crystal(k: int, ti_positions: tuple, exchange: bool = False, name: str = "") -> dict:
    ti = {_frac(p, k) for p in ti_positions}
    if len(ti) != len(ti_positions) or len(ti) != 4 * k:
        raise ValueError("Ti list must hold 4k distinct octahedral sites of the cell")
    atoms = {}
    span = 8 * k + 16
    for x in range(-8, span):
        for y in range(-8, span):
            for z in range(-8, 16):
                p = (x, y, z)
                res = (x % 8, y % 8, z % 8)
                if res in OCT_RES:
                    el = "Ti" if ((_frac(p, k) in ti) != exchange) else "Mg"
                elif res in TET_RES:
                    el = "Mg"
                elif res in OXY_RES:
                    el = "O"
                else:
                    continue
                atoms[_frac(p, k)] = el
    if not ti.issubset({f for f, el in atoms.items() if (el == "Ti") != exchange}):
        raise ValueError("A listed Ti position is not an octahedral site")
    if len(atoms) != 28 * k:
        raise ValueError(f"Expected {28 * k} atoms in the cell, found {len(atoms)}")
    keys = sorted(atoms, key=lambda f: (atoms[f], f))
    gram = [[32, 16, 32 * k], [16, 32, 32 * k], [32 * k, 32 * k, 128 * k * k]]
    out = {
        "gram_matrix": [[str(v) for v in row] for row in gram],
        "sites": [[str(c) for c in f] for f in keys],
        "species": [atoms[f] for f in keys],
    }
    if name:
        out["name"] = name
    return out


def mint(pair_kind: str, blind: str, scale: str) -> dict:
    common = {"physical_scale_angstrom": scale, "topology_family": "cubic_spinel_octa"}
    if pair_kind == "twins":
        pair = dict(
            common,
            qualifies_white_dozen=True,  # Slot 08, the second cubic_spinel_octa slot after Slot 07
            id="cubic_spinel_all_atom_exchange_twins_Mg2TiO4",
            blind_cutoff_d2=blind,
            wl_rounds=8,
            require_wl_blind=True,
            require_wl_fixed_point=True,
            separator={"kind": "nb_loop_per_site", "bond_d2": "24", "loop_len": 4, "bond_species": ["Ti", "Ti"]},
            crystal_a=all_atom_crystal(1, TI_RODS_K1, name="Mg2TiO4 rods ordering (k = 1)"),
            crystal_b=all_atom_crystal(1, TI_RODS_K1, exchange=True, name="octahedral Mg <-> Ti exchange twin"),
        )
    elif pair_kind == "census":
        pair = dict(
            common,
            qualifies_white_dozen=False,  # a benchmark beside Slot 08: it takes no gallery slot and no family count
            id="cubic_spinel_all_atom_stacking_k2_vs_k4_Mg2TiO4",
            blind_cutoff_d2="84",
            wl_rounds=0,
            require_wl_blind=False,
            separator={"kind": "beyond_cutoff_radial", "sep_cutoff_d2": "88"},
            crystal_a=all_atom_crystal(2, TI_STACK_K2, name="Mg2TiO4 stacking ordering, k = 2 (census 17)"),
            crystal_b=all_atom_crystal(4, TI_STACK_K4, name="Mg2TiO4 stacking ordering, k = 4 (census 1293)"),
        )
    else:
        raise ValueError(f"Unknown pair `{pair_kind}`")
    return {"kind": "blind_crystal_pair", "pairs": [pair]}


def main() -> int:
    ap = argparse.ArgumentParser(description="Mint all-atom species-labelled Mg2TiO4 inverse-spinel pairs.")
    ap.add_argument("--pair", choices=("twins", "census"), required=True)
    ap.add_argument("--blind", type=str, default="256", help="Blind cutoff d^2 in (a/8)^2 for --pair twins (default 256 = 16.88 A)")
    ap.add_argument("--scale", type=str, default="211/200", help="Angstrom per a/8 (default 211/200: a = 8.44 A)")
    ap.add_argument("--out", type=str, required=True, help="Output .cert.json path")
    args = ap.parse_args()
    cert = mint(args.pair, args.blind, args.scale)
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(cert, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MINTED_AND_VERIFIED: {out_p} -> {VW.verify_file(out_p)['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
