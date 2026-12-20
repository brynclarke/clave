#!/usr/bin/env python3
"""Replay the finite evidence in docs/UNITARY_JEWELS.md using exact arithmetic.

Default: the complete twelve-note census, permutation and algebraic checks,
and four explicit 3-deck ties split by 4-decks. The larger census is opt-in.
"""

import argparse
import ast
from collections import Counter, defaultdict
import copy
from fractions import Fraction
from functools import lru_cache
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from examples import rhythm_lift as RL  # noqa: E402
from examples.pauling_ice_clathrate_loops import frac_str, parse_frac, strict_json_loads as _parse_json  # noqa: E402

SCHEMA = "clave.unitary_jewels_ledger.v1"


def audit_gate0_source(src_path: Path) -> dict:
    raw = src_path.read_bytes()
    if not raw.isascii() or b"\r" in raw:
        raise ValueError(f"{src_path}: ASCII and Unix LF required")
    try:
        tree = ast.parse(raw.decode("ascii"), filename=str(src_path), feature_version=(3, 9))
    except SyntaxError as exc:
        raise ValueError(f"Not Python 3.9 syntax: {exc}") from exc
    banned_mods = {"math", "cmath", "decimal", "numpy", "scipy"}
    for node in ast.walk(tree):
        if isinstance(node, (ast.BinOp, ast.AugAssign)) and isinstance(node.op, ast.Div):
            raise ValueError(f"Gate-0 violation: ast.Div at line {node.lineno}")
        if (
            isinstance(node, ast.Constant)
            and node.value is not None
            and not isinstance(node.value, (int, str, bytes))
        ):
            raise ValueError(f"Gate-0 violation: non-integer literal at line {node.lineno}")
        if isinstance(node, ast.Name) and node.id in {"float", "complex"}:
            raise ValueError(f"Gate-0 violation: banned name {node.id} at line {node.lineno}")
        # A type union parses as bitwise OR even under the 3.9 grammar.
        annotation = None
        if isinstance(node, (ast.AnnAssign, ast.arg)):
            annotation = node.annotation
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            annotation = node.returns
        if annotation and any(isinstance(op, ast.BitOr) for op in ast.walk(annotation)):
            raise ValueError(f"Gate-0 violation: union syntax at line {node.lineno}")
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in banned_mods:
                    raise ValueError(f"Gate-0 violation: banned import {alias.name}")
        if isinstance(node, ast.ImportFrom) and node.module:
            if node.module.split(".")[0] in banned_mods:
                raise ValueError(f"Gate-0 violation: banned import {node.module}")
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "gate0_clean": True,
    }


def strict_json_loads(text: str):
    if not text.isascii() or "\r" in text:
        raise ValueError("Ledger requires ASCII and Unix LF")
    return _parse_json(text)


def z12_add(a: tuple, b: tuple) -> tuple:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2], a[3] + b[3])


def z12_sub(a: tuple, b: tuple) -> tuple:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3])


def z12_mul(a: tuple, b: tuple) -> tuple:
    """Multiply in the power basis modulo x^4 - x^2 + 1."""
    p = [0] * 7
    for i in range(4):
        for j in range(4):
            p[i + j] += a[i] * b[j]
    for deg in (6, 5, 4):
        c = p[deg]
        if c:
            p[deg - 2] += c
            p[deg - 4] -= c
            p[deg] = 0
    return (p[0], p[1], p[2], p[3])


ZETA12_POW = [(1, 0, 0, 0)]
for _step in range(1, 12):
    ZETA12_POW.append(z12_mul(ZETA12_POW[-1], (0, 1, 0, 0)))


def z12_conj(a: tuple) -> tuple:
    out = (a[0], 0, 0, 0)
    for r in (1, 2, 3):
        if a[r]:
            out = z12_add(out, tuple(a[r] * v for v in ZETA12_POW[12 - r]))
    return out


def z12_twice_real_qsqrt3(a: tuple) -> tuple:
    """Coefficients of 1 and sqrt(3) in twice the real part."""
    return (2 * a[0] + a[2], a[1])


def fourier12(pts: tuple, k: int) -> tuple:
    value = (0, 0, 0, 0)
    for p in pts:
        value = z12_add(value, ZETA12_POW[k * p % 12])
    return value


def canon_zn(pts: tuple, n: int) -> tuple:
    # The lexicographically first nonempty translate contains zero.
    return min((tuple(sorted((p - q) % n for p in pts)) for q in pts), default=())


def canon_dn(pts: tuple, n: int) -> tuple:
    return min(canon_zn(pts, n), canon_zn(tuple(-p for p in pts), n))


def mask_orbits(n: int):
    """Visit one chord per orbit, marking all its rotations and reflections."""
    seen = bytearray(1 << n)
    full = (1 << n) - 1
    for mask in range(1 << n):
        if seen[mask]:
            continue
        pts = tuple(p for p in range(n) if (mask >> p) & 1)
        mirror = sum(1 << (n - 1 - p) for p in pts)
        orbit = {
            ((m << s) & full) | (m >> (n - s))
            for m in (mask, mirror) for s in range(n)
        }
        for member in orbit:
            seen[member] = 1
        yield pts, orbit


def interval_vec(pts: tuple, n: int) -> tuple:
    counts = [0] * (n // 2)
    m = len(pts)
    for i in range(m):
        for j in range(i + 1, m):
            d = (pts[j] - pts[i]) % n
            ic = d if d <= n - d else n - d
            counts[ic - 1] += 1
    return tuple(counts)


# Cache the small, recurring motifs, not the hundreds of thousands of chords.
@lru_cache(maxsize=16384)
def _motif(sub: tuple, n: int, handed: bool) -> tuple:
    return canon_zn(sub, n) if handed else canon_dn(sub, n)


def k_deck(pts: tuple, n: int, k: int, handed: bool = False) -> Counter:
    return Counter(_motif(sub, n, handed) for sub in combinations(pts, k))


def handed_3deck_splits(a: tuple, b: tuple, n: int) -> bool:
    """Dihedral representatives leave the orientation of the whole chord free."""
    left = k_deck(a, n, 3, handed=True)
    return (left != k_deck(b, n, 3, handed=True)
            and left != k_deck(tuple(-p % n for p in b), n, 3, handed=True))


def one_per_antipodal_pair(pts: tuple, n: int) -> bool:
    return 2 * len(pts) == n and len({p % (n // 2) for p in pts}) == len(pts)


def bispectrum_real_sq_norm12(a: tuple, b: tuple) -> Fraction:
    fa = [fourier12(a, k) for k in range(12)]
    fb = [fourier12(b, k) for k in range(12)]
    sum_q0 = 0
    sum_q1 = 0
    for k in range(12):
        for l_idx in range(12):
            m = (k + l_idx) % 12
            ba = z12_mul(z12_mul(fa[k], fa[l_idx]), z12_conj(fa[m]))
            bb = z12_mul(z12_mul(fb[k], fb[l_idx]), z12_conj(fb[m]))
            ra0, ra1 = z12_twice_real_qsqrt3(ba)
            rb0, rb1 = z12_twice_real_qsqrt3(bb)
            d0, d1 = ra0 - rb0, ra1 - rb1
            sum_q0 += d0 * d0 + 3 * d1 * d1
            sum_q1 += 2 * d0 * d1
    if sum_q1 != 0:
        raise ValueError("Irrational sqrt(3) residual did not cancel in bispectrum sum")
    return Fraction(sum_q0, 4 * 6 * 12 ** 3)


def registered_deck(pts: tuple, n: int, k: int) -> Counter:
    """Counts at fixed offsets from each possible origin, without reflection."""
    return Counter(
        tuple(sorted((p - origin) % n for p in sub if p != origin))
        for sub in combinations(pts, k) for origin in sub
    )


def verify_higher_circle_witness(rec: dict) -> dict:
    fields = {"id", "n", "chord_a", "chord_b", "one_per_antipodal_pair",
              "handed_3deck_splits", "differing_dihedral_4shapes"}
    if not isinstance(rec, dict) or rec.keys() != fields:
        raise ValueError("Invalid witness fields")
    if type(rec["id"]) is not str or not rec["id"].strip():
        raise ValueError("Expected a nonempty witness id")
    n = rec["n"]
    if type(n) is not int or not 3 <= n <= 24:
        raise ValueError("Expected integer witness n in 3..24")
    if type(rec["differing_dihedral_4shapes"]) is not int:
        raise ValueError("Expected integer differing_dihedral_4shapes")
    for key in ("handed_3deck_splits", "one_per_antipodal_pair"):
        if type(rec[key]) is not bool:
            raise ValueError(f"Expected boolean {key}")
    for key in ("chord_a", "chord_b"):
        if type(rec[key]) is not list or any(type(p) is not int for p in rec[key]):
            raise ValueError(f"Expected a list of integer pitches in {key}")
    a, b = tuple(rec["chord_a"]), tuple(rec["chord_b"])
    if len(set(a)) != len(a) or len(set(b)) != len(b) or len(a) != len(b):
        raise ValueError(f"Invalid chord witness sizes at n={n}")
    if any(not (0 <= p < n) for p in a + b):
        raise ValueError(f"Out-of-range pitch class in n={n} witness")
    if canon_dn(a, n) == canon_dn(b, n):
        raise ValueError(f"Witness chords at n={n} are dihedrally equivalent")
    if interval_vec(a, n) != interval_vec(b, n):
        raise ValueError(f"Witness chords at n={n} do not share an interval vector")
    if k_deck(a, n, 3) != k_deck(b, n, 3):
        raise ValueError(f"Witness chords at n={n} already separate on dihedral 3-deck")

    handed_splits = handed_3deck_splits(a, b, n)
    if rec["handed_3deck_splits"] != handed_splits:
        raise ValueError(f"handed_3deck_splits mismatch at n={n}")

    d4_a, d4_b = k_deck(a, n, 4), k_deck(b, n, 4)
    diff_4 = sum(d4_a[sh] != d4_b[sh] for sh in d4_a.keys() | d4_b.keys())
    if not diff_4 or rec["differing_dihedral_4shapes"] != diff_4:
        raise ValueError(f"differing_dihedral_4shapes mismatch at n={n}: {diff_4}")

    antipodal = all(one_per_antipodal_pair(c, n) for c in (a, b))
    if rec["one_per_antipodal_pair"] != antipodal:
        raise ValueError(f"one_per_antipodal_pair mismatch at n={n}")
    if antipodal:
        for k in (2, 3):
            if registered_deck(a, n, k) != registered_deck(b, n, k):
                raise ValueError(f"Antipodal n={n} witness split on registered {k}-deck")
    return {
        "n": n,
        "handed_3deck_splits": handed_splits,
        "differing_dihedral_4shapes": diff_4,
        "one_per_antipodal_pair": antipodal,
    }


def run_exhaustive_circle_census(n: int) -> dict:
    if type(n) is not int or not 3 <= n <= 24:
        raise ValueError("Census n must be in 3..24")
    by_sig = defaultdict(list)
    classes = 0
    for pts, _ in mask_orbits(n):
        classes += 1
        if len(pts) >= 3:
            by_sig[len(pts), interval_vec(pts, n)].append(pts)
    twin_pairs = fail_3 = handed_rescues = antipodal_survivors = fail_4 = 0
    for grp in by_sig.values():
        if len(grp) < 2:
            continue
        triples = {c: k_deck(c, n, 3) for c in grp}
        for a, b in combinations(grp, 2):
            twin_pairs += 1
            if triples[a] != triples[b]:
                continue
            fail_3 += 1
            if handed_3deck_splits(a, b, n):
                handed_rescues += 1
            elif all(one_per_antipodal_pair(c, n) for c in (a, b)):
                antipodal_survivors += 1
            if k_deck(a, n, 4) == k_deck(b, n, 4):
                fail_4 += 1
    return {
        "n": n,
        "dihedral_classes": classes,
        "chords_ge_3": sum(map(len, by_sig.values())),
        "interval_twin_pairs": twin_pairs,
        "dihedral_3deck_failures": fail_3,
        "handed_3deck_rescues": handed_rescues,
        "antipodal_survivors": antipodal_survivors,
        "dihedral_4deck_failures": fail_4,
    }


def check_rhythm_bridge() -> dict:
    two_torsion = [x for x in range(1, 12) if (2 * x) % 12 == 0]
    if two_torsion != [6] or (+6) - (-6) != 12:
        raise ValueError("Z -> Z/12Z 2-torsion or octave holonomy failed")
    for p_val in range(-24, 25):
        for c_val in range(-12, 13):
            if ((2 * c_val - p_val) + 6) - (2 * c_val - (p_val + 6)) != 12:
                raise ValueError("Turn-mirror commutator failed")
    p_set = (0, 2, 4, 5, 7)
    p_foil = tuple(sorted((x + 6) % 12 for x in p_set))
    if interval_vec(p_set, 12) != (1, 3, 2, 1, 3, 0) or not set(p_set).isdisjoint(p_foil):
        raise ValueError("C-G pentachord tritone-free packing failed")
    if set(range(12)) - (set(p_set) | set(p_foil)) != {3, 9}:
        raise ValueError("Empty chairs {3, 9} check failed")

    if (RL.T, RL.OMEGA) != (3001, 934) or (RL.OMEGA ** 2 + RL.OMEGA + 1) % RL.T:
        raise ValueError("rhythm_lift period or multiplier mismatch")
    rhythm_sets = [
        canon_dn(tuple(i for i, ch in enumerate(w) if ch == "b"), 12)
        for w in RL.WORDS
    ]
    if RL.WORDS != ("abbabaaabaaa", "aaabbaababaa") or rhythm_sets != [(0, 1, 3, 7), (0, 1, 4, 6)]:
        raise ValueError(f"rhythm_lift.WORDS bridge mismatch: {rhythm_sets}")
    return {
        "words": list(RL.WORDS),
        "period": RL.T,
        "omega": RL.OMEGA,
        "canonical_d12_chords": [list(c) for c in rhythm_sets],
        "forte_labels": ["4-Z29", "4-Z15"],
    }


def check_spin_lift() -> None:
    def gi_mul(u, v):
        return (u[0] * v[0] - u[1] * v[1], u[0] * v[1] + u[1] * v[0])

    def gi_add(u, v):
        return (u[0] + v[0], u[1] + v[1])

    def mat2_mul(m1, m2):
        return tuple(
            tuple(gi_add(gi_mul(row[0], m2[0][j]), gi_mul(row[1], m2[1][j])) for j in range(2))
            for row in m1
        )

    def in_su2(matrix):
        ((a, b), (c, d)), bottom = matrix
        return bottom == ((-c, d), (a, -b)) and a * a + b * b + c * c + d * d == 1

    neg_i2 = (((-1, 0), (0, 0)), ((0, 0), (-1, 0)))
    mat_a = (((0, 1), (0, 0)), ((0, 0), (0, -1)))
    mat_b = (((0, 0), (0, 1)), ((0, 1), (0, 0)))
    mat_c = mat2_mul(mat_a, mat_b)
    neg_ba = mat2_mul(neg_i2, mat2_mul(mat_b, mat_a))
    if not (
        all(in_su2(m) and mat2_mul(m, m) == neg_i2 for m in (mat_a, mat_b, mat_c))
        and mat2_mul(mat2_mul(mat_a, mat_b), mat_c) == neg_i2
        and mat_c == neg_ba
    ):
        raise ValueError("Q_8 spinor relations failed")


def check_orbit_moments() -> dict:
    s7_derangements = 0
    s7_total = 0
    for n_perm in range(1, 8):
        hist = Counter()
        total = 0
        for perm in permutations(range(n_perm)):
            total += 1
            hist[sum(1 for i, v in enumerate(perm) if i == v)] += 1
        for k_mom in range(n_perm + 1):
            acc = 0
            for x_fix, cnt in hist.items():
                prod = 1
                for j in range(k_mom):
                    prod *= (x_fix - j)
                acc += cnt * prod
            if acc != total:
                raise ValueError(f"S_{n_perm} factorial moment {k_mom} failed")
        if n_perm == 7:
            s7_derangements = hist[0]
            s7_total = total
    if s7_derangements != 1854 or s7_total != 5040 or Fraction(s7_derangements, s7_total) != Fraction(103, 280):
        raise ValueError("S_7 derangement count 1854/5040 = 103/280 failed")

    for n in range(1, 13):
        for f in range(n + 1):
            next_total = (f + 1) + f * (f - 1) + (n - f) * f
            if next_total - (n + 1) != n * (f - 1):
                raise ValueError("Chinese-Restaurant singleton martingale identity failed")

    def fixed_counts(units):
        return [sum((u * p + c) % 12 == p for p in range(12)) for u in units for c in range(12)]

    d12_fix = fixed_counts((1, 11))
    aff_fix = fixed_counts((1, 5, 7, 11))

    def moments_123(fix_counts: list) -> list:
        m = len(fix_counts)
        return [
            Fraction(sum(x for x in fix_counts), m),
            Fraction(sum(x * (x - 1) for x in fix_counts), m),
            Fraction(sum(x * (x - 1) * (x - 2) for x in fix_counts), m),
        ]

    if moments_123(d12_fix) != [1, 6, 55] or d12_fix.count(0) != 17:
        raise ValueError("D_12 factorial moments (1, 6, 55) failed")
    if moments_123(aff_fix) != [1, 5, 34] or aff_fix.count(0) != 36:
        raise ValueError("Aff(Z/12Z) factorial moments (1, 5, 34) failed")
    return {
        "s7_deals": s7_total,
        "s7_derangements": s7_derangements,
        "s7_derangement_share": frac_str(Fraction(s7_derangements, s7_total)),
        "singleton_martingale_checked_max_n": 12,
        "d12_factorial_moments_1_2_3": [1, 6, 55],
        "d12_derangements": d12_fix.count(0),
        "aff_z12_factorial_moments_1_2_3": [1, 5, 34],
        "aff_z12_derangements": aff_fix.count(0),
    }


def check_tuning() -> dict:
    if z12_mul(ZETA12_POW[11], (0, 1, 0, 0)) != (1, 0, 0, 0) or ZETA12_POW[6] != (-1, 0, 0, 0):
        raise ValueError("Z[zeta_12] ring table failed")

    f_sharp = Fraction(3 ** 6, 2 ** 9)
    g_flat = Fraction(2 ** 10, 3 ** 6)
    comma = f_sharp * Fraction(g_flat.denominator, g_flat.numerator)
    if f_sharp * g_flat != Fraction(2, 1) or comma != Fraction(531441, 524288):
        raise ValueError("Pythagorean twin tritones failed")
    units12 = [u for u in range(12) if any((u * v) % 12 == 1 for v in range(12))]
    if units12 != [1, 5, 7, 11] or any((u * u) % 12 != 1 for u in units12):
        raise ValueError("Units mod 12 V_4 structure failed")
    if any(((7 * p) % 12 != (p if p % 2 == 0 else (p + 6) % 12)) for p in range(12)):
        raise ValueError("x7 odd-foil action failed")
    return {
        "f_sharp": frac_str(f_sharp),
        "g_flat": frac_str(g_flat),
        "comma": frac_str(comma),
        "product": 2,
    }


def check_mirrors_and_flips(chords: list, intervals: list) -> int:
    total_single_flips = 0
    for mask, pts in enumerate(chords):
        iv = intervals[mask]
        fixed = [0] * 12
        for p in pts:
            fixed[2 * p % 12] += 1  # c - p = p singles out mirror c.
        if sum(fixed) != len(pts) or sum(x * (x - 1) // 2 for x in fixed) != iv[5]:
            raise ValueError("Mirror gift polynomial failed on subset")
        for p in pts:
            q_foil = (p + 6) % 12
            if (mask >> q_foil) & 1:
                continue
            total_single_flips += 1
            nxt_mask = (mask ^ (1 << p)) | (1 << q_foil)
            inc = [0] * 6
            for other in pts:
                if other != p:
                    d = (other - p) % 12
                    ic = d if d <= 6 else 12 - d
                    inc[ic - 1] += 1
            rule_ok = inc[0] == inc[4] and inc[1] == inc[3]
            if (intervals[nxt_mask] == iv) != rule_ok:
                raise ValueError("Conditional antipodal flip symmetry rule failed")
    if total_single_flips != 12288:
        raise ValueError(f"Expected 12288 single-note flips, got {total_single_flips}")
    return total_single_flips


def check_twin_moves(twins: list, shape_of: list) -> dict:
    x5_joined = comp_hex_joined = one_flip = two_flip = 0
    for a, b in twins:
        mask = sum(1 << p for p in a)
        toggles = [(1 << p) | (1 << ((p + 6) % 12)) for p in a if (p + 6) % 12 not in a]
        single = any(shape_of[mask ^ t] == b for t in toggles)
        double = not single and any(shape_of[mask ^ s ^ t] == b for s, t in combinations(toggles, 2))
        complement = shape_of[4095 ^ mask] == b
        # Reduction mod 6 retains multiplicities. A simultaneous flip cannot change them.
        if (single or double) != (canon_dn(a, 6) == canon_dn(b, 6)):
            raise ValueError("Flip closure disagrees with the folded mod-6 multiset")
        if not (single or double or complement):
            raise ValueError(f"Unconnected twins: {a}, {b}")
        one_flip += single
        two_flip += double
        comp_hex_joined += complement
        x5_joined += canon_dn(tuple(5 * p for p in a), 12) == b
    if (x5_joined, comp_hex_joined, one_flip, two_flip) != (9, 15, 11, 6):
        raise ValueError("Twin closure tallies (9, 15, 11, 6) failed")
    return {
        "twins_joined_by_x5": x5_joined,
        "twins_joined_by_1_flip": one_flip,
        "twins_joined_by_2_flips": two_flip,
        "twins_joined_by_flips_total": one_flip + two_flip,
        "twins_joined_by_complement": comp_hex_joined,
    }


def check_parseval(twins: list, orbit_sizes: dict) -> dict:
    def parts(a, b):
        def gap(k):
            left, right = k_deck(a, 12, k), k_deck(b, 12, k)
            return sum(Fraction((left[s] - right[s]) ** 2, orbit_sizes[s])
                       for s in left.keys() | right.keys())

        c3, c2 = gap(3), gap(2)
        singleton = Fraction((len(a) - len(b)) ** 2, 72)
        total = bispectrum_real_sq_norm12(a, b)
        if total != c3 + c2 + singleton:
            raise ValueError(f"Parseval mismatch on {a} vs {b}")
        return c3, c2, singleton, total

    for a, b in twins:
        c3, c2, singleton, total = parts(a, b)
        if c2 or singleton or not c3 or c3 != total:
            raise ValueError(f"Expected only a nonzero third-order gap on {a} vs {b}")

    a4 = (0, 1, 4, 6)
    b4 = (0, 1, 3, 7)
    non_twin = (0, 1, 2, 5)
    twin_4_gap = bispectrum_real_sq_norm12(a4, b4)
    if twin_4_gap != Fraction(1, 6):
        raise ValueError("4-Z15 vs 4-Z29 Parseval gap 1/6 failed")
    off_c3, off_c2, _, off_bisp = parts(a4, non_twin)
    if (off_c3, off_c2, off_bisp) != (Fraction(5, 24), Fraction(1, 4), Fraction(11, 24)):
        raise ValueError("Off-twin Parseval probe (5/24 + 1/4 = 11/24) failed")
    unequal = ((0, 1, 2), (0, 1))
    c3, c2, singleton, total = parts(*unequal)
    if (c3, c2, singleton, total) != (Fraction(1, 12), Fraction(1, 6), Fraction(1, 72), Fraction(19, 72)):
        raise ValueError("Unequal-size Parseval probe failed")
    return {
        "twin_4z15_4z29_gap": frac_str(twin_4_gap),
        "off_twin_probe_chords": [list(a4), list(non_twin)],
        "off_twin_delta_c3": frac_str(off_c3),
        "off_twin_delta_c2": frac_str(off_c2),
        "off_twin_bispectrum_total": frac_str(off_bisp),
        "unequal_size_probe_chords": [list(c) for c in unequal],
        "unequal_size_delta_c3": frac_str(c3),
        "unequal_size_delta_c2": frac_str(c2),
        "unequal_size_singleton_term": frac_str(singleton),
        "unequal_size_bispectrum_total": frac_str(total),
    }


def check_twelve_note_census() -> tuple:
    chords = [tuple(i for i in range(12) if (mask >> i) & 1) for mask in range(4096)]
    intervals = [interval_vec(c, 12) for c in chords]
    flips = check_mirrors_and_flips(chords, intervals)
    shape_of = [None] * 4096
    orbit_sizes = {}
    by_sig = defaultdict(list)
    sqrt3_el = z12_add(ZETA12_POW[1], ZETA12_POW[11])
    for pts, masks in mask_orbits(12):
        c = canon_dn(pts, 12)
        iv = interval_vec(c, 12)
        for mask in masks:
            if shape_of[mask] is not None or intervals[mask] != iv:
                raise ValueError("Inconsistent dihedral orbit")
            shape_of[mask] = c
        orbit_sizes[c] = len(masks)
        by_sig[len(c), iv].append(c)
        a1, a5 = fourier12(c, 1), fourier12(c, 5)
        diff = z12_sub(z12_mul(a1, z12_conj(a1)), z12_mul(a5, z12_conj(a5)))
        if diff != tuple(2 * (iv[0] - iv[4]) * x for x in sqrt3_el):
            raise ValueError("Galois power-spectrum v1-v5 identity failed")

    twins = [grp for grp in by_sig.values() if len(grp) > 1]
    if len(orbit_sizes) != 224 or None in shape_of or len(by_sig) != 201:
        raise ValueError("Expected 224 dihedral classes with 201 interval signatures")
    if len(twins) != 23 or any(len(t) != 2 for t in twins):
        raise ValueError("Expected exactly 23 twin pairs")
    hex_masks = [m for m, c in enumerate(chords) if len(c) == 6]
    hex_orbits = {shape_of[m] for m in hex_masks}
    self_comp_hex = {shape_of[m] for m in hex_masks if shape_of[m] == shape_of[m ^ 4095]}
    if (len(hex_masks), len(hex_orbits), len(self_comp_hex)) != (924, 50, 20):
        raise ValueError("Hexachord complement classification failed")

    tri_shapes = sorted(c for c in orbit_sizes if len(c) == 3)
    if len(tri_shapes) != 12 or sum(len(c) == 2 for c in orbit_sizes) != 6:
        raise ValueError("Expected 6 dihedral dyads and 12 dihedral trichords")
    decks = {c: k_deck(c, 12, 3) for c in orbit_sizes}
    best_pair = max(
        sum(decks[a][s1] != decks[b][s1] or decks[a][s2] != decks[b][s2] for a, b in twins)
        for s1, s2 in combinations(tri_shapes, 2)
    )

    def score(c, trio):
        return sum(decks[c][s] for s in trio)

    rulers = [trio for trio in combinations(tri_shapes, 3)
              if all(score(a, trio) != score(b, trio) for a, b in twins)]
    r1 = ((0, 1, 2), (0, 2, 6), (0, 3, 7))
    r2 = ((0, 1, 4), (0, 2, 6), (0, 2, 7))
    swapped = tuple(sorted(canon_dn(tuple(5 * p for p in s), 12) for s in r1))
    if best_pair != 22 or rulers != [r1, r2] or swapped != r2:
        raise ValueError("Minimal unweighted trichord ruler uniqueness failed")

    for mask in hex_masks:
        iv = intervals[mask]
        rhs_even = iv[1] + 2 * iv[3] + 2 * iv[5]
        for ruler in rulers:
            if score(shape_of[mask], ruler) + score(shape_of[4095 ^ mask], ruler) != rhs_even:
                raise ValueError("Hexachord odd-cancellation ruler sum law failed")

    census = {
        "subsets": len(chords),
        "dihedral_classes": len(orbit_sizes),
        "interval_signatures": len(by_sig),
        "homometric_twins": len(twins),
        "dihedral_hexachords": len(hex_orbits),
        "self_complementary_hexachords": len(self_comp_hex),
        "hexachord_twin_pairs": sum(len(a) == 6 for a, b in twins),
        "single_note_flips_tested": flips,
        **check_twin_moves(twins, shape_of),
        "best_trichord_pair_separation": best_pair,
        "unique_unweighted_trichord_rulers": [[list(s) for s in r] for r in rulers],
    }
    return census, check_parseval(twins, orbit_sizes)


@lru_cache(maxsize=1)
def _canonical_report() -> dict:
    gate0 = audit_gate0_source(Path(__file__))
    bridge = check_rhythm_bridge()
    check_spin_lift()
    moments = check_orbit_moments()
    tuning = check_tuning()
    census, parseval = check_twelve_note_census()
    witnesses = [
        {
            "id": "n18_coset_mirror_pair",
            "n": 18,
            "chord_a": [0, 1, 3, 4, 6, 9, 10, 12, 15],
            "chord_b": [0, 1, 3, 6, 7, 9, 10, 12, 15],
            "one_per_antipodal_pair": False,
            "handed_3deck_splits": True,
            "differing_dihedral_4shapes": 12,
        },
        {
            "id": "n24_antipodal_self_foil_pair",
            "n": 24,
            "chord_a": [0, 1, 3, 5, 6, 7, 8, 9, 10, 11, 14, 16],
            "chord_b": [0, 2, 3, 4, 5, 7, 8, 9, 10, 11, 13, 18],
            "one_per_antipodal_pair": True,
            "handed_3deck_splits": False,
            "differing_dihedral_4shapes": 92,
        },
        {
            "id": "n20_handed_rescue_pair",
            "n": 20,
            "chord_a": [0, 1, 2, 3, 5, 6, 8, 10, 12, 15],
            "chord_b": [0, 2, 3, 4, 5, 7, 9, 10, 13, 15],
            "one_per_antipodal_pair": False,
            "handed_3deck_splits": True,
            "differing_dihedral_4shapes": 46,
        },
        {
            "id": "n21_handed_rescue_pair",
            "n": 21,
            "chord_a": [0, 1, 3, 4, 6, 9, 10, 12, 15, 18],
            "chord_b": [0, 1, 3, 6, 7, 9, 10, 12, 15, 18],
            "one_per_antipodal_pair": False,
            "handed_3deck_splits": True,
            "differing_dihedral_4shapes": 14,
        },
    ]
    for w_rec in witnesses:
        verify_higher_circle_witness(w_rec)

    return {
        "schema": SCHEMA,
        "handles": ["santa-jolly-feller", "pirate-catches-smuggler"],
        "status": "WHITE",
        "gate0_clean": gate0["gate0_clean"],
        "rhythm_lift_bridge": bridge,
        "orbit_moments": moments,
        "pythagorean_tritones": tuning,
        "z12_census": census,
        "parseval_bispectrum": parseval,
        "fourth_order_witnesses": witnesses,
        "release_boundary": {
            "exact_and_cold_ci_verified": [
                "U01_covering_and_rhythm_lift_bridge",
                "U02_q8_su2_spin_lift",
                "U03_s1_to_s7_moments_and_singleton_martingale",
                "U04_pythagorean_comma_and_z12_galois_v4",
                "U05_n12_full_4096_census",
                "U06_n12_all_12288_conditional_antipodal_flips",
                "U07_n24_antipodal_registered_2_and_3_decks",
                "U08_checked_n18_n20_n21_n24_fourth_order_witnesses",
                "U09_mirror_gifts_and_group_moments",
                "U10_parseval_23_twins_off_twin_and_unequal_size_probes",
                "U11_trichord_rulers_and_x5_exchange",
                "U12_hexachord_ruler_cancellation",
            ],
            "reported_offline_census_not_run_in_default_ci": {
                "max_n": 24,
                "n24_dihedral_classes": 352698,
                "n24_chords_ge_3": 352684,
                "dihedral_3deck_failure_circles": {
                    "18": {"failures": 4, "handed_rescues": 4},
                    "20": {"failures": 6, "handed_rescues": 6},
                    "21": {"failures": 2, "handed_rescues": 2},
                    "24": {"failures": 68, "handed_rescues": 62, "antipodal_survivors": 6},
                },
                "dihedral_4deck_failures_through_24": 0,
            },
        },
    }


def build_unitary_jewels_report() -> dict:
    return copy.deepcopy(_canonical_report())


def _same_json(actual, expected) -> bool:
    # Python container equality alone would accept true for 1 and false for 0.
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(_same_json(actual[k], v) for k, v in expected.items())
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(_same_json(a, b) for a, b in zip(actual, expected))
    return actual == expected


def verify_unitary_jewels_ledger(doc: dict) -> dict:
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        raise ValueError("Unsupported or missing unitary jewels schema")
    fresh = _canonical_report()
    if doc.keys() != fresh.keys():
        raise ValueError("Ledger top-level keys differ from the canonical report")
    witnesses = doc["fourth_order_witnesses"]
    if type(witnesses) is not list or len(witnesses) != len(fresh["fourth_order_witnesses"]):
        raise ValueError("Expected the four canonical fourth_order_witnesses")
    for witness in witnesses:
        verify_higher_circle_witness(witness)
    for key, expected in fresh.items():
        if not _same_json(doc[key], expected):
            raise ValueError(f"Ledger mismatch in section {key!r}")
    return {
        "status": "WHITE",
        "twins_verified": fresh["z12_census"]["homometric_twins"],
        "witnesses_verified": len(witnesses),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Gate-0 verifier for Day 6 Unitary Jewels.")
    parser.add_argument("--self-check", action="store_true", help="Run Gate-0 AST and cold-CI checks.")
    parser.add_argument("--mint", type=Path, default=None, help="Write strict-JSON ledger to path.")
    parser.add_argument("--verify", type=Path, default=None, help="Verify an existing JSON ledger.")
    parser.add_argument(
        "--full-census-max-n",
        type=int,
        metavar="N",
        choices=range(3, 25),
        help="Optional offline exhaustive circle scan from 3 through N (maximum 24).",
    )
    args = parser.parse_args(argv)

    if args.verify is not None:
        if args.mint is not None or args.full_census_max_n is not None:
            parser.error("Use --verify separately from --mint and --full-census-max-n")
        loaded = strict_json_loads(args.verify.read_bytes().decode("ascii"))
        ver = verify_unitary_jewels_ledger(loaded)
        print("[WHITE] UNITARY_JEWELS_VERIFY_OK: " + json.dumps(ver, sort_keys=True))
        return 0

    report = build_unitary_jewels_report()
    if args.full_census_max_n is not None:
        scans = [run_exhaustive_circle_census(n_val) for n_val in range(3, args.full_census_max_n + 1)]
        print("[WHITE] UNITARY_JEWELS_OFFLINE_CENSUS: " + json.dumps(scans, sort_keys=True))

    if args.mint is not None:
        args.mint.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
        strict_json_loads(payload)
        args.mint.write_bytes(payload.encode("ascii"))

    summary = {
        "status": report["status"],
        "gate0_clean": report["gate0_clean"],
        "z12_classes": report["z12_census"]["dihedral_classes"],
        "z12_twins": report["z12_census"]["homometric_twins"],
        "rulers": len(report["z12_census"]["unique_unweighted_trichord_rulers"]),
        "witnesses": len(report["fourth_order_witnesses"]),
    }
    if args.self_check or args.mint is None:
        print("[WHITE] UNITARY_JEWELS_OK: " + json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
