#!/usr/bin/env python3
"""Gate-0 zero-float model and verifier for the one-vertex sexagesimal
quaternion cube complex X_{30; 7} hinged at discriminant D = 7.

Mathematical setting:
  B_{inf, 7} = (-1, -7)_Q  with  i^2 = -1, j^2 = -7, i*j = -j*i.
  Maximal order O = Z[1, i, (1 + j)/2, (i + i*j)/2]  (reduced discriminant 7).
  Eichler mass = (7 - 1)/24 = 1/4 = 1/|O^x| with O^x = {+1, -1, +i, -i},
  so O has class number h(O) = 1.

Inverting the sexagesimal radical 30 = 2 * 3 * 5 folds the three Bruhat-Tits
trees T_2 x T_3 x T_5 (valences 3, 4, 6) onto a single vertex with C_2
projective stabilizer, producing:
  - 13 canonical first-quadrant generators (3 of norm 2, 4 of norm 3, 6 of norm 5)
  - 54 bijective commuting squares: 12 on (2,3), 18 on (2,5), 24 on (3,5)
  - 72 Yang-Baxter coherent (2, 3, 5) 3-cubes
  - A 196-vertex torsion-free congruence cover via the Frobenius-jet quotient
    O -> F_{49}[j] / (j^2 = 0, j*u = u^7 * j), whose commuting integer Hecke
    operators T_2, T_3, T_5 are certified simultaneously Ramanujan (lambda^2 < 4p)
    using pure integer minimal-polynomial annihilation and Sturm chains.

Gate-0 invariants enforced by AST self-audit:
  - 0 floating-point or complex literals or AST names
  - 0 ast.Div (true division) nodes
  - 0 external dependencies (Python 3.9+ stdlib only)
  - Strict 7-bit ASCII source and strict JSON certificate parsing
"""

import argparse
import ast
from collections import deque
import hashlib
import json
def gcd(a: int, b: int) -> int:
    """Euclid on integers; the referee bans the math module in Gate-0 sources."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a
from pathlib import Path
import sys


PRIMES = (2, 3, 5)
UNITS = (
    (2, 0, 0, 0),   # +1
    (-2, 0, 0, 0),  # -1
    (0, 2, 0, 0),   # +i
    (0, -2, 0, 0),  # -i
)
UNIT_TO_LABEL = {
    (2, 0, 0, 0): "+1",
    (-2, 0, 0, 0): "-1",
    (0, 2, 0, 0): "+i",
    (0, -2, 0, 0): "-i",
}
LABEL_TO_UNIT = {v: k for k, v in UNIT_TO_LABEL.items()}


# ---------------------------------------------------------------------------
# 1. Gate-0 AST and strict JSON hygiene
# ---------------------------------------------------------------------------

def audit_gate0_source(src_path: Path) -> dict:
    raw = src_path.read_bytes()
    for idx, b in enumerate(raw):
        if b >= 128:
            raise ValueError(f"Non-ASCII byte 0x{b:02x} at offset {idx}")
    text = raw.decode("ascii")
    tree = ast.parse(text, filename=str(src_path))
    banned_names = {"fl" + "oat", "com" + "plex"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Div):
            raise ValueError(f"Gate-0 violation: ast.Div at line {node.lineno}")
        if (
            isinstance(node, ast.Constant)
            and node.value is not None
            and not isinstance(node.value, (int, str, bytes))
        ):
            raise ValueError(f"Gate-0 violation: non-integer literal at line {node.lineno}")
        if isinstance(node, ast.Name) and node.id in banned_names:
            raise ValueError(f"Gate-0 violation: banned name {node.id} at line {node.lineno}")
    sha = hashlib.sha256(raw).hexdigest()
    return {"bytes": len(raw), "sha256": sha, "gate0_clean": True}


def strict_json_loads(text: str):
    def reject_bad_const(tok: str):
        raise ValueError(f"Banned JSON constant: {tok}")

    def reject_decimal_str(tok: str):
        raise ValueError(f"Banned JSON decimal literal: {tok}")

    def no_dup_pairs(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"Duplicate JSON key: {k}")
            out[k] = v
        return out

    return json.loads(
        text,
        parse_float=reject_decimal_str,
        parse_constant=reject_bad_const,
        object_pairs_hook=no_dup_pairs,
    )


# ---------------------------------------------------------------------------
# 2. Exact half-integer quaternion arithmetic in O subset (-1, -7)_Q
# ---------------------------------------------------------------------------

def in_order(q: tuple) -> bool:
    x0, x1, x2, x3 = q
    return ((x0 - x2) & 1) == 0 and ((x1 - x3) & 1) == 0


def qadd(p: tuple, q: tuple) -> tuple:
    return (p[0] + q[0], p[1] + q[1], p[2] + q[2], p[3] + q[3])


def qConj(p: tuple) -> tuple:
    return (p[0], -p[1], -p[2], -p[3])


def qmul(p: tuple, q: tuple) -> tuple:
    a0, a1, a2, a3 = p
    b0, b1, b2, b3 = q
    c0 = a0 * b0 - a1 * b1 - 7 * a2 * b2 - 7 * a3 * b3
    c1 = a0 * b1 + a1 * b0 + 7 * a2 * b3 - 7 * a3 * b2
    c2 = a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1
    c3 = a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0
    if (c0 & 1) or (c1 & 1) or (c2 & 1) or (c3 & 1):
        raise ValueError("Product fell outside half-integer lattice")
    res = (c0 // 2, c1 // 2, c2 // 2, c3 // 2)
    if not in_order(res):
        raise ValueError("Product fell outside maximal order O")
    return res


def qnrd(p: tuple) -> int:
    prod = qmul(p, qConj(p))
    if prod[1] != 0 or prod[2] != 0 or prod[3] != 0 or (prod[0] & 1) != 0:
        raise ValueError("Non-integral reduced norm")
    return prod[0] // 2


def qtrd(p: tuple) -> int:
    if not in_order(p):
        raise ValueError("Not in maximal order O")
    return p[0]


def qdiv_int(p: tuple, m: int):
    if m <= 0:
        raise ValueError("Divisor must be positive")
    if (p[0] % m) != 0 or (p[1] % m) != 0 or (p[2] % m) != 0 or (p[3] % m) != 0:
        return None
    cand = (p[0] // m, p[1] // m, p[2] // m, p[3] // m)
    return cand if in_order(cand) else None


def isqrt_floor(n: int) -> int:
    if n < 0:
        raise ValueError("Negative integer square root")
    if n == 0:
        return 0
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def format_quat(q: tuple) -> str:
    x0, x1, x2, x3 = q
    if (x0 & 1) == 0 and (x1 & 1) == 0 and (x2 & 1) == 0 and (x3 & 1) == 0:
        coeffs = (x0 // 2, x1 // 2, x2 // 2, x3 // 2)
        halved = False
    else:
        coeffs = (x0, x1, x2, x3)
        halved = True
    names = ("", "i", "j", "ij")
    parts = []
    for c, nm in zip(coeffs, names):
        if c == 0:
            continue
        if not nm:
            parts.append(str(c))
        elif c == 1:
            parts.append(nm)
        elif c == -1:
            parts.append("-" + nm)
        else:
            parts.append(f"{c}{nm}")
    body = "0" if not parts else parts[0]
    for term in parts[1:]:
        if term.startswith("-"):
            body += " - " + term[1:]
        else:
            body += " + " + term
    if halved:
        return f"({body})/2"
    return body


def enumerate_order_norm(target_norm: int) -> list:
    four_n = 4 * target_norm
    b23 = isqrt_floor(four_n // 7)
    out = []
    for x2 in range(-b23, b23 + 1):
        for x3 in range(-b23, b23 + 1):
            rem = four_n - 7 * (x2 * x2 + x3 * x3)
            if rem < 0:
                continue
            b0 = isqrt_floor(rem)
            for x0 in range(-b0, b0 + 1):
                if ((x0 - x2) & 1) != 0:
                    continue
                rem2 = rem - x0 * x0
                s1 = isqrt_floor(rem2)
                if s1 * s1 != rem2:
                    continue
                cands = (s1,) if s1 == 0 else (-s1, s1)
                for x1 in cands:
                    if ((x1 - x3) & 1) == 0:
                        q = (x0, x1, x2, x3)
                        if qnrd(q) != target_norm:
                            raise AssertionError("Norm mismatch")
                        out.append(q)
    out.sort()
    return out


def det4_exact(m: list) -> int:
    def det3(r):
        return (
            r[0][0] * (r[1][1] * r[2][2] - r[1][2] * r[2][1])
            - r[0][1] * (r[1][0] * r[2][2] - r[1][2] * r[2][0])
            + r[0][2] * (r[1][0] * r[2][1] - r[1][1] * r[2][0])
        )

    total = 0
    for col in range(4):
        minor = [[m[row][c] for c in range(4) if c != col] for row in range(1, 4)]
        sign = 1 if (col & 1) == 0 else -1
        total += sign * m[0][col] * det3(minor)
    return total


def verify_order_and_discriminant() -> dict:
    basis = (
        (2, 0, 0, 0),
        (0, 2, 0, 0),
        (1, 0, 1, 0),
        (0, 1, 0, 1),
    )
    for a in basis:
        if not in_order(a):
            raise AssertionError("Basis element outside O")
        for b in basis:
            prod = qmul(a, b)
            if not in_order(prod):
                raise AssertionError("Basis not closed under multiplication")
    gram = [[qtrd(qmul(a, qConj(b))) for b in basis] for a in basis]
    det_g = det4_exact(gram)
    if det_g != 49:
        raise AssertionError(f"Expected Gram determinant 49 (D=7), got {det_g}")
    units = enumerate_order_norm(1)
    if tuple(sorted(units)) != tuple(sorted(UNITS)):
        raise AssertionError(f"Unexpected unit group: {units}")
    if (7 - 1) * len(units) != 24:
        raise AssertionError("Eichler single-class identity failed")
    return {"reduced_discriminant": 7, "unit_order": len(units), "class_number": 1}


# ---------------------------------------------------------------------------
# 3. Canonical first-quadrant generators, 54 commuting squares & 72 3-cubes
# ---------------------------------------------------------------------------

def build_canonical_generators() -> dict:
    gens = {}
    for p in PRIMES:
        all_p = enumerate_order_norm(p)
        if len(all_p) != 4 * (p + 1):
            raise AssertionError(f"Expected {4*(p+1)} norm-{p} elements, got {len(all_p)}")
        first_quad = sorted(q for q in all_p if q[0] > 0 and q[1] >= 0)
        if len(first_quad) != p + 1:
            raise AssertionError(f"First-quadrant gauge failed for p={p}")
        seen = set()
        for rep in first_quad:
            for u in UNITS:
                seen.add(qmul(rep, u))
        if len(seen) != len(all_p):
            raise AssertionError(f"Coset partition incomplete for p={p}")
        gens[p] = tuple(first_quad)
    return gens


def factor_prime_step(q: tuple, p: int, gens: dict) -> tuple:
    for idx, g in enumerate(gens[p]):
        for u in UNITS:
            if qmul(g, u) == q:
                return idx, u
    raise ValueError(f"Failed to factor norm-{p} element {q}")


def push_unit_past_gen(u: tuple, p: int, idx: int, gens: dict) -> tuple:
    return factor_prime_step(qmul(u, gens[p][idx]), p, gens)


def swap_commuting_pair(p: int, idx_p: int, q: int, idx_q: int, gens: dict) -> tuple:
    if p == q:
        raise ValueError("Commuting square requires distinct primes")
    gamma = qmul(gens[p][idx_p], gens[q][idx_q])
    matches = []
    for iq_out, bq in enumerate(gens[q]):
        rem = qdiv_int(qmul(qConj(bq), gamma), q)
        if rem is not None:
            ip_out, u_hol = factor_prime_step(rem, p, gens)
            if qmul(qmul(bq, gens[p][ip_out]), u_hol) != gamma:
                raise AssertionError("Square factorization identity failed")
            matches.append((iq_out, ip_out, u_hol))
    if len(matches) != 1:
        raise AssertionError(f"Expected unique square rewrite for ({p},{q}), got {len(matches)}")
    return matches[0]


def verify_squares_and_cubes(gens: dict) -> dict:
    square_tables = {}
    holonomy_counts = {}
    for p, q in ((2, 3), (2, 5), (3, 5)):
        key = f"{p}x{q}"
        rows = []
        rhs_seen = set()
        counts = {"+1": 0, "-1": 0, "+i": 0, "-i": 0}
        for ip in range(p + 1):
            for iq in range(q + 1):
                iq2, ip2, u = swap_commuting_pair(p, ip, q, iq, gens)
                rhs_seen.add((iq2, ip2))
                ulab = UNIT_TO_LABEL[u]
                counts[ulab] += 1
                rows.append({
                    "in_p": ip,
                    "in_q": iq,
                    "out_q": iq2,
                    "out_p": ip2,
                    "unit": ulab,
                })
        if len(rhs_seen) != (p + 1) * (q + 1):
            raise AssertionError(f"Square rewrite not bijective on ({p}, {q})")
        square_tables[key] = rows
        holonomy_counts[key] = counts

    if holonomy_counts["3x5"]["+i"] != 0 or holonomy_counts["3x5"]["-i"] != 0:
        raise AssertionError("Expected zero +-i projective twist on (3, 5)")

    cubes_verified = 0
    for i2 in range(3):
        for i3 in range(4):
            for i5 in range(6):
                j3, j2, u1 = swap_commuting_pair(2, i2, 3, i3, gens)
                j5, u1p = push_unit_past_gen(u1, 5, i5, gens)
                k5, k2, u2 = swap_commuting_pair(2, j2, 5, j5, gens)
                u_a = qmul(u2, u1p)
                m5, m3, u3 = swap_commuting_pair(3, j3, 5, k5, gens)
                n2, u3p = push_unit_past_gen(u3, 2, k2, gens)
                route_a = (m5, m3, n2, qmul(u3p, u_a))

                b5, b3, v1 = swap_commuting_pair(3, i3, 5, i5, gens)
                c5, c2, v2 = swap_commuting_pair(2, i2, 5, b5, gens)
                d3, v2p = push_unit_past_gen(v2, 3, b3, gens)
                u_b = qmul(v2p, v1)
                e3, e2, v3 = swap_commuting_pair(2, c2, 3, d3, gens)
                route_b = (c5, e3, e2, qmul(v3, u_b))

                if route_a != route_b:
                    raise AssertionError(f"Yang-Baxter cube mismatch at {(i2, i3, i5)}")
                direct = qmul(qmul(gens[2][i2], gens[3][i3]), gens[5][i5])
                rebuilt = qmul(
                    qmul(qmul(gens[5][route_a[0]], gens[3][route_a[1]]), gens[2][route_a[2]]),
                    route_a[3],
                )
                if direct != rebuilt:
                    raise AssertionError("Cube normal form disagreed with quaternion product")
                cubes_verified += 1

    return {
        "squares_total": 12 + 18 + 24,
        "holonomy_counts": holonomy_counts,
        "cubes_verified": cubes_verified,
        "square_tables": square_tables,
    }


def normalize_word(steps: list, gens: dict) -> dict:
    word = list(steps)
    prod_before = (2, 0, 0, 0)
    for p, idx in word:
        prod_before = qmul(prod_before, gens[p][idx])

    carry_u = (2, 0, 0, 0)
    trace = []
    n = len(word)
    while True:
        swapped = False
        for pos in range(n - 1):
            p_left, i_left = word[pos]
            p_right, i_right = word[pos + 1]
            if p_left < p_right:
                oq, op, u_hol = swap_commuting_pair(p_left, i_left, p_right, i_right, gens)
                word[pos] = (p_right, oq)
                word[pos + 1] = (p_left, op)
                u_cur = u_hol
                for tail in range(pos + 2, n):
                    pt, it = word[tail]
                    it_new, u_cur = push_unit_past_gen(u_cur, pt, it, gens)
                    word[tail] = (pt, it_new)
                carry_u = qmul(u_cur, carry_u)
                trace.append({
                    "position": pos,
                    "swap": f"({p_left}:{i_left}, {p_right}:{i_right}) -> ({p_right}:{oq}, {p_left}:{op}) * {UNIT_TO_LABEL[u_hol]}",
                    "word": [f"{pr}:{ix}" for pr, ix in word],
                    "trailing_unit": UNIT_TO_LABEL[carry_u],
                })
                swapped = True
                break
        if not swapped:
            break

    prod_after = (2, 0, 0, 0)
    for p, idx in word:
        prod_after = qmul(prod_after, gens[p][idx])
    prod_after = qmul(prod_after, carry_u)
    if prod_before != prod_after:
        raise AssertionError("Normalized word product mismatch")
    return {
        "input": [f"{p}:{idx}" for p, idx in steps],
        "normal_word": [f"{p}:{idx}" for p, idx in word],
        "trailing_unit": UNIT_TO_LABEL[carry_u],
        "quaternion": list(prod_after),
        "quaternion_pretty": format_quat(prod_after),
        "norm": qnrd(prod_after),
        "flips": len(trace),
        "trace": trace,
    }


# ---------------------------------------------------------------------------
# 4. 196-vertex torsion-free Frobenius-jet cover & Sturm Ramanujan proof
# ---------------------------------------------------------------------------

def f49_mul(u: tuple, v: tuple) -> tuple:
    return ((u[0] * v[0] - u[1] * v[1]) % 7, (u[0] * v[1] + u[1] * v[0]) % 7)


def build_frobenius_jet_cover(gens: dict) -> dict:
    gen_u = (2, 1)
    coset_of = {}
    powers = []
    cur = (1, 0)
    for k in range(8):
        powers.append(cur)
        for s in range(1, 7):
            coset_of[((cur[0] * s) % 7, (cur[1] * s) % 7)] = (k, s)
        cur = f49_mul(cur, gen_u)
    if len(coset_of) != 48:
        raise AssertionError("F_{49}^x coset table incomplete")

    inv_mod7 = (0, 1, 4, 5, 2, 3, 6)

    def jet_of_quat(q: tuple) -> tuple:
        u = ((4 * q[0]) % 7, (4 * q[1]) % 7)
        v = ((4 * q[2]) % 7, (4 * q[3]) % 7)
        return u, v

    def jet_mul(a: tuple, b: tuple) -> tuple:
        u1, v1 = a
        u2, v2 = b
        u = f49_mul(u1, u2)
        p1 = f49_mul(u1, v2)
        p2 = f49_mul(v1, (u2[0], (-u2[1]) % 7))
        return u, ((p1[0] + p2[0]) % 7, (p1[1] + p2[1]) % 7)

    def step_392(state: tuple, q: tuple) -> tuple:
        k, v = state
        u2, v2 = jet_mul((powers[k], v), jet_of_quat(q))
        k2, s_used = coset_of[u2]
        sinv = inv_mod7[s_used]
        return k2, ((v2[0] * sinv) % 7, (v2[1] * sinv) % 7)

    all_392 = [(k, (v0, v1)) for k in range(8) for v0 in range(7) for v1 in range(7)]
    i_quat = (0, 2, 0, 0)
    k_cosets = sorted({tuple(sorted((st, step_392(st, i_quat)))) for st in all_392})
    if len(k_cosets) != 196:
        raise AssertionError(f"Expected 196 vertices, got {len(k_cosets)}")
    v_of = {}
    for idx, pair in enumerate(k_cosets):
        if pair[0] == pair[1]:
            raise AssertionError("Fixed point found: cover is not torsion-free")
        v_of[pair[0]] = idx
        v_of[pair[1]] = idx

    adj = {}
    for p in PRIMES:
        rows = []
        for pair in k_cosets:
            n0 = sorted(v_of[step_392(pair[0], ap)] for ap in gens[p])
            n1 = sorted(v_of[step_392(pair[1], ap)] for ap in gens[p])
            if n0 != n1:
                raise AssertionError(f"Right K-invariance failed at p={p}")
            rows.append(tuple(n0))
        mat = [[0] * 196 for _ in range(196)]
        for u_idx, nbrs in enumerate(rows):
            for v_idx in nbrs:
                mat[u_idx][v_idx] += 1
        for r in range(196):
            for c in range(r + 1, 196):
                if mat[r][c] != mat[c][r]:
                    raise AssertionError(f"Hecke operator T_{p} is not symmetric")
        adj[p] = rows

    for p, q in ((2, 3), (2, 5), (3, 5)):
        for u_idx in range(196):
            pq_walks = []
            for mid in adj[p][u_idx]:
                pq_walks.extend(adj[q][mid])
            qp_walks = []
            for mid in adj[q][u_idx]:
                qp_walks.extend(adj[p][mid])
            pq_walks.sort()
            qp_walks.sort()
            if pq_walks != qp_walks:
                raise AssertionError(f"Hecke operators T_{p} and T_{q} failed to commute")

    return {"vertices": 196, "adj": adj}


def verify_connected_and_bipartite_structure(adj: dict) -> dict:
    info = {}
    for p in PRIMES:
        color = {}
        comps = []
        for start in range(196):
            if start in color:
                continue
            color[start] = 0
            q = deque([start])
            comp = []
            is_bip = True
            while q:
                cur = q.popleft()
                comp.append(cur)
                for nxt in adj[p][cur]:
                    if nxt not in color:
                        color[nxt] = 1 - color[cur]
                        q.append(nxt)
                    elif color[nxt] == color[cur]:
                        is_bip = False
            comps.append((len(comp), is_bip))
        info[p] = comps
    if info[2] != [(98, False), (98, False)]:
        raise AssertionError(f"Unexpected T_2 component structure: {info[2]}")
    if info[3] != [(196, True)] or info[5] != [(196, True)]:
        raise AssertionError(f"Unexpected T_3/T_5 bipartite structure: {info[3]}, {info[5]}")
    return {"T2_components": 2, "T3_bipartite_connected": True, "T5_bipartite_connected": True}


# ---------------------------------------------------------------------------
# 5. Pure-integer polynomial & Sturm-chain simultaneous Ramanujan verifier
# ---------------------------------------------------------------------------

def poly_trim(p: list) -> list:
    out = list(p)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def poly_eval(p: list, x: int) -> int:
    acc = 0
    for c in reversed(p):
        acc = acc * x + c
    return acc


def poly_add(a: list, b: list, sign: int = 1) -> list:
    n = max(len(a), len(b))
    out = [0] * n
    for idx in range(n):
        va = a[idx] if idx < len(a) else 0
        vb = b[idx] if idx < len(b) else 0
        out[idx] = va + sign * vb
    return poly_trim(out)


def poly_mul(a: list, b: list) -> list:
    out = [0] * (len(a) + len(b) - 1)
    for ia, ca in enumerate(a):
        for ib, cb in enumerate(b):
            out[ia + ib] += ca * cb
    return poly_trim(out)


def poly_deriv(p: list) -> list:
    if len(p) <= 1:
        return [0]
    return poly_trim([idx * p[idx] for idx in range(1, len(p))])


def poly_prim(p: list) -> list:
    p = poly_trim(p)
    g = 0
    for c in p:
        g = gcd(g, abs(c))
    if g <= 1:
        return p
    return [c // g for c in p]


def pseudo_rem_neg(a: list, b: list) -> list:
    a = poly_trim(a)
    b = poly_trim(b)
    db = len(b) - 1
    if db == 0:
        return [0]
    lb = b[-1]
    scale = abs(lb)
    sgn = 1 if lb > 0 else -1
    rem = list(a)
    while len(rem) - 1 >= db and rem != [0]:
        shift = len(rem) - 1 - db
        lr = rem[-1]
        rem = [c * scale for c in rem]
        for k in range(db + 1):
            rem[shift + k] -= sgn * lr * b[k]
        rem = poly_trim(rem)
    if rem == [0]:
        return [0]
    return poly_prim([-c for c in rem])


def sturm_roots_in_open_interval(f: list, lo: int, hi: int) -> int:
    if poly_eval(f, lo) == 0 or poly_eval(f, hi) == 0:
        raise ValueError("Interval endpoint is a root")
    chain = [poly_prim(f), poly_prim(poly_deriv(f))]
    while len(chain[-1]) > 1:
        nxt = pseudo_rem_neg(chain[-2], chain[-1])
        if nxt == [0]:
            raise ValueError("Polynomial is not squarefree in Sturm chain")
        chain.append(nxt)

    def variations(x_val: int) -> int:
        signs = []
        for poly in chain:
            val = poly_eval(poly, x_val)
            if val > 0:
                signs.append(1)
            elif val < 0:
                signs.append(-1)
        return sum(1 for k in range(len(signs) - 1) if signs[k] != signs[k + 1])

    return variations(lo) - variations(hi)


def squared_root_poly(f: list) -> list:
    fe = [f[2 * k] for k in range((len(f) + 1) // 2)]
    fo = [f[2 * k + 1] for k in range(len(f) // 2)] or [0]
    fe2 = poly_mul(fe, fe)
    fo2 = poly_mul(fo, fo)
    y_fo2 = [0] + fo2 if fo2 != [0] else [0]
    return poly_add(fe2, y_fo2, sign=-1)


NONTRIVIAL_FACTORS = {
    2: (
        [-1, 1],
        [13, -4, -3, 1],
        [1, -1, -2, 1],
        [-1, 3, 4, 1],
        [-1, 11, 10, -10, -6, 2, 1],
    ),
    3: (
        [0, 1],
        [-232, 0, 124, 0, -20, 0, 1],
        [49, -49, -28, 34, -1, -5, 1],
        [49, 49, -28, -34, -1, 5, 1],
    ),
    5: (
        [0, 1],
        [-232, 0, 164, 0, -24, 0, 1],
        [-49, 196, -126, -20, 38, -11, 1],
        [-49, -196, -126, 20, 38, 11, 1],
    ),
}

TRIVIAL_FACTORS = {
    2: ([-3, 1],),
    3: ([-4, 1], [4, 1]),
    5: ([-6, 1], [6, 1]),
}


def apply_poly_sparse(poly: list, adj_rows: list, vec: list) -> list:
    n = len(adj_rows)
    acc = [poly[-1] * v for v in vec]
    for coeff in reversed(poly[:-1]):
        nxt = [0] * n
        for idx, nbrs in enumerate(adj_rows):
            s = 0
            for nb in nbrs:
                s += acc[nb]
            nxt[idx] = s + coeff * vec[idx]
        acc = nxt
    return acc


def verify_sturm_ramanujan(adj: dict) -> dict:
    verify_connected_and_bipartite_structure(adj)
    summary = {}
    for p in PRIMES:
        min_poly = [1]
        for fac in TRIVIAL_FACTORS[p] + NONTRIVIAL_FACTORS[p]:
            min_poly = poly_mul(min_poly, fac)
        for basis_idx in range(196):
            e_vec = [0] * 196
            e_vec[basis_idx] = 1
            out = apply_poly_sparse(min_poly, adj[p], e_vec)
            if any(v != 0 for v in out):
                raise AssertionError(f"Minimal polynomial failed to annihilate T_{p} at e_{basis_idx}")

        ram_sq = 4 * p
        certified_roots = 0
        for fac in NONTRIVIAL_FACTORS[p]:
            deg = len(fac) - 1
            if fac == [0, 1]:
                certified_roots += 1
                continue
            is_even = all(fac[k] == 0 for k in range(1, len(fac), 2))
            if is_even:
                g_even = [fac[2 * k] for k in range((len(fac) + 1) // 2)]
                cnt = sturm_roots_in_open_interval(g_even, 0, ram_sq)
                if cnt != len(g_even) - 1:
                    raise AssertionError(f"Even factor failed Ramanujan Sturm bound at p={p}")
                certified_roots += deg
            else:
                f_sq = squared_root_poly(fac)
                cnt = sturm_roots_in_open_interval(f_sq, 0, ram_sq)
                if cnt != deg:
                    raise AssertionError(f"Factor failed Ramanujan Sturm bound at p={p}: {cnt}/{deg}")
                certified_roots += deg

        summary[f"T_{p}"] = {
            "trivial_bound": p + 1,
            "ramanujan_ceiling_sq": ram_sq,
            "min_poly_degree": len(min_poly) - 1,
            "nontrivial_distinct_roots_certified": certified_roots,
            "ramanujan_certified": True,
        }
    return summary


# ---------------------------------------------------------------------------
# 6. Certificate minting, verification & CLI
# ---------------------------------------------------------------------------

def build_full_certificate(src_path: Path) -> dict:
    gate0 = audit_gate0_source(src_path)
    order_info = verify_order_and_discriminant()
    gens = build_canonical_generators()
    sq_cube = verify_squares_and_cubes(gens)
    cover = build_frobenius_jet_cover(gens)
    ram = verify_sturm_ramanujan(cover["adj"])
    return {
        "schema": "clave.sexagesimal_hinge.v1",
        "algebra": "(-1, -7)_Q",
        "open_primes": [2, 3, 5],
        "ramified_places": ["inf", 7],
        "gate0_self_audit": gate0,
        "maximal_order": order_info,
        "canonical_generators": {
            str(p): [
                {"index": idx, "half_coords": list(q), "expr": format_quat(q), "norm": p}
                for idx, q in enumerate(gens[p])
            ]
            for p in PRIMES
        },
        "commuting_squares": {
            "total": sq_cube["squares_total"],
            "holonomy_counts": sq_cube["holonomy_counts"],
            "tables": sq_cube["square_tables"],
        },
        "yang_baxter_3cubes": {
            "verified": sq_cube["cubes_verified"],
            "expected": 72,
        },
        "frobenius_jet_cover": {
            "vertices": cover["vertices"],
            "hecke_commuting": True,
            "sturm_ramanujan": ram,
        },
    }


def verify_certificate_file(cert_path: Path, src_path: Path) -> dict:
    raw_text = cert_path.read_text(encoding="ascii")
    loaded = strict_json_loads(raw_text)
    recomputed = build_full_certificate(src_path)
    if loaded != recomputed:
        raise AssertionError("Certificate payload disagreed with exact recomputation")
    cert_sha = hashlib.sha256(cert_path.read_bytes()).hexdigest()
    return {"status": "WHITE", "cert_sha256": cert_sha, "squares": 54, "cubes": 72, "cover_vertices": 196}


def parse_word_arg(raw: str, gens: dict) -> list:
    steps = []
    for tok in raw.split(","):
        tok = tok.strip()
        if not tok:
            continue
        parts = tok.split(":")
        if len(parts) != 2:
            raise ValueError(f"Expected p:idx token, got {tok}")
        p = int(parts[0])
        idx = int(parts[1])
        if p not in gens or idx < 0 or idx >= len(gens[p]):
            raise ValueError(f"Out-of-range generator {tok}")
        steps.append((p, idx))
    if not steps:
        raise ValueError("Empty word")
    return steps


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Gate-0 zero-float verifier for the X_{30; 7} sexagesimal quaternion complex."
    )
    parser.add_argument("--self-check", action="store_true", help="Run full Gate-0 and Sturm Ramanujan audit")
    parser.add_argument("--rewrite", type=str, default="", help="Normalize a comma-separated word like 2:1,3:1,5:4")
    parser.add_argument("--emit-cert", type=str, default="", help="Write deterministic JSON certificate to path")
    parser.add_argument("--verify-cert", type=str, default="", help="Independently verify a JSON certificate")
    args = parser.parse_args(argv)

    src_path = Path(__file__).resolve()

    if args.verify_cert:
        verdict = verify_certificate_file(Path(args.verify_cert), src_path)
        print("[WHITE] CERTIFIED:", json.dumps(verdict, sort_keys=True))
        return 0

    cert = build_full_certificate(src_path)

    if args.emit_cert:
        out_p = Path(args.emit_cert)
        payload = json.dumps(cert, indent=2, sort_keys=True) + "\n"
        out_p.write_bytes(payload.encode("ascii"))
        verdict = verify_certificate_file(out_p, src_path)
        print("[WHITE] MINTED_AND_VERIFIED:", json.dumps(verdict, sort_keys=True))

    if args.rewrite:
        gens = build_canonical_generators()
        steps = parse_word_arg(args.rewrite, gens)
        res = normalize_word(steps, gens)
        print(json.dumps(res, indent=2))
        return 0

    if args.self_check or (not args.emit_cert and not args.rewrite):
        digest = {
            "status": "WHITE",
            "gate0_clean": cert["gate0_self_audit"]["gate0_clean"],
            "source_sha256": cert["gate0_self_audit"]["sha256"],
            "discriminant": cert["maximal_order"]["reduced_discriminant"],
            "class_number": cert["maximal_order"]["class_number"],
            "generators": {k: len(v) for k, v in cert["canonical_generators"].items()},
            "squares": cert["commuting_squares"]["total"],
            "holonomy_counts": cert["commuting_squares"]["holonomy_counts"],
            "yang_baxter_3cubes": cert["yang_baxter_3cubes"]["verified"],
            "cover_vertices": cert["frobenius_jet_cover"]["vertices"],
            "ramanujan": {
                k: v["ramanujan_certified"]
                for k, v in cert["frobenius_jet_cover"]["sturm_ramanujan"].items()
            },
        }
        print("[WHITE] X_{30; 7} SELF_CHECK_PASSED:", json.dumps(digest, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
