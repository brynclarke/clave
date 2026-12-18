#!/usr/bin/env python3
"""Build an exact level-11 norm-5 quaternion Schreier graph and Ramanujan check.

Pure Python 3.9+ standard library. No floating-point arithmetic.
"""

from collections import Counter, deque
from fractions import Fraction
from itertools import product
import ast
import hashlib
import json


P = 5
LEVEL = 11
DEGREE = P + 1
BOUND_SQUARED = 4 * P
EXPECTED_VERTICES = 330


def qmul(x, y):
    """Multiply quaternions in the basis (1, i, j, ij), i^2=-1, j^2=-7."""
    a, b, c, d = x
    e, f, g, h = y
    return (
        a * e - b * f - 7 * c * g - 7 * d * h,
        a * f + b * e + 7 * c * h - 7 * d * g,
        a * g + c * e - b * h + d * f,
        a * h + d * e + b * g - c * f,
    )


def qnorm(x):
    a, b, c, d = x
    return a * a + b * b + 7 * c * c + 7 * d * d


def order_element(a, b, c, d):
    """Element a+b*i+c*(1+j)/2+d*(i+ij)/2 of the maximal order."""
    return (Fraction(2 * a + c, 2), Fraction(2 * b + d, 2),
            Fraction(c, 2), Fraction(d, 2))


def order_norm(a, b, c, d):
    return a * a + a * c + 2 * c * c + b * b + b * d + 2 * d * d


def order_elements_of_norm(n):
    # For the only norms used here (1 and 5), [-3,3]^4 contains every solution.
    return [
        order_element(a, b, c, d)
        for a, b, c, d in product(range(-3, 4), repeat=4)
        if order_norm(a, b, c, d) == n
    ]


def right_unit_classes(elements, units):
    unseen = set(elements)
    all_elements = set(elements)
    classes = []
    while unseen:
        x = min(unseen, key=repr)
        orbit = frozenset(qmul(x, u) for u in units)
        if len(orbit) != len(units) or not orbit <= all_elements:
            raise AssertionError("invalid right-unit orbit in the norm shell")
        unseen.difference_update(orbit)
        classes.append(x)
    return sorted(classes, key=repr)


def mod_inverse(x, modulus):
    return pow(x % modulus, -1, modulus)


def projective_normalize(x, modulus):
    x = tuple(v % modulus for v in x)
    for v in x:
        if v:
            inv = mod_inverse(v, modulus)
            return tuple((w * inv) % modulus for w in x)
    raise ValueError("zero quaternion has no projective class")


def qmul_mod(x, y, modulus):
    return projective_normalize(qmul(x, y), modulus)


def mod_quaternion(x, modulus):
    out = []
    for v in x:
        if not isinstance(v, Fraction):
            v = Fraction(v)
        out.append((v.numerator * mod_inverse(v.denominator, modulus)) % modulus)
    return projective_normalize(tuple(out), modulus)


def build_group(generators, modulus):
    identity = (1, 0, 0, 0)
    seen = {identity}
    queue = deque([identity])
    while queue:
        x = queue.popleft()
        for g in generators:
            y = qmul_mod(x, g, modulus)
            if y not in seen:
                seen.add(y)
                queue.append(y)
    return seen


def right_coset(x, unit, modulus):
    return frozenset((x, qmul_mod(x, unit, modulus)))


def build_adjacency():
    units = order_elements_of_norm(1)
    shell = order_elements_of_norm(P)
    if len(units) != 4 or len(shell) != 24:
        raise AssertionError("unexpected maximal-order norm representation counts")

    alpha = right_unit_classes(shell, units)
    if len(alpha) != DEGREE:
        raise AssertionError("norm-p right-unit classes do not have degree p+1")

    unit_i = mod_quaternion((Fraction(0), Fraction(1), Fraction(0), Fraction(0)), LEVEL)
    alpha_mod = [mod_quaternion(x, LEVEL) for x in alpha]
    if any((qnorm(g) % LEVEL) == 0 for g in [unit_i] + alpha_mod):
        raise AssertionError("a proposed projective generator is singular at the level")
    group = build_group([unit_i] + alpha_mod, LEVEL)
    if len(group) != LEVEL * (LEVEL * LEVEL - 1) // 2:
        raise AssertionError("generated projective group has unexpected order")

    cosets = {}
    for x in sorted(group):
        coset = right_coset(x, unit_i, LEVEL)
        if len(coset) != 2:
            raise AssertionError("projective unit stabilizer does not have order two")
        cosets.setdefault(coset, len(cosets))
    if len(cosets) != EXPECTED_VERTICES:
        raise AssertionError("right-unit quotient has unexpected vertex count")

    adjacency = [[0] * len(cosets) for _ in range(len(cosets))]
    for coset, v in cosets.items():
        reps = sorted(coset)
        neighbor_multisets = []
        for rep in reps:
            neighbors = Counter()
            for g in alpha_mod:
                y = qmul_mod(rep, g, LEVEL)
                target = right_coset(y, unit_i, LEVEL)
                neighbors[cosets[target]] += 1
            neighbor_multisets.append(neighbors)
        if any(m != neighbor_multisets[0] for m in neighbor_multisets[1:]):
            raise AssertionError("adjacency depends on the chosen right-coset representative")
        for w, multiplicity in neighbor_multisets[0].items():
            adjacency[v][w] = multiplicity

    if any(sum(row) != DEGREE for row in adjacency):
        raise AssertionError("graph is not (p+1)-regular")
    if any(adjacency[i][j] != adjacency[j][i]
           for i in range(len(adjacency)) for j in range(len(adjacency))):
        raise AssertionError("Hecke adjacency is not symmetric")
    if any(adjacency[i][i] for i in range(len(adjacency))):
        raise AssertionError("unexpected loop in the level graph")
    if any(value > 1 for row in adjacency for value in row):
        raise AssertionError("unexpected parallel edge in the level graph")
    return adjacency


def graph_properties(adjacency):
    n = len(adjacency)
    color = [-1] * n
    color[0] = 0
    queue = deque([0])
    connected_count = 0
    bipartite = True
    while queue:
        v = queue.popleft()
        connected_count += 1
        for w, multiplicity in enumerate(adjacency[v]):
            if not multiplicity:
                continue
            if w == v:
                bipartite = False
            elif color[w] == -1:
                color[w] = 1 - color[v]
                queue.append(w)
            elif color[w] == color[v]:
                bipartite = False
    return connected_count == n, bipartite


def threshold_matrix(adjacency):
    n = len(adjacency)
    square = [[0] * n for _ in range(n)]
    for i, row in enumerate(adjacency):
        for k, a_ik in enumerate(row):
            if a_ik:
                for j, a_kj in enumerate(adjacency[k]):
                    if a_kj:
                        square[i][j] += a_ik * a_kj
    return [
        [BOUND_SQUARED * (i == j) - square[i][j] for j in range(n)]
        for i in range(n)
    ]


def symmetric_inertia(matrix):
    """Exact fraction-free symmetric Bareiss / Sylvester inertia over Z (zero ast.Div)."""
    n = len(matrix)
    a = [[int(val) for val in row] for row in matrix]
    positive = 0
    negative = 0
    zero = 0
    prev_det = 1
    k = 0

    def swap(x, y):
        if x == y:
            return
        a[x], a[y] = a[y], a[x]
        for row in a:
            row[x], row[y] = row[y], row[x]

    while k < n:
        best_i = None
        best_deg = n + 1
        for i in range(k, n):
            if a[i][i] != 0:
                row_i = a[i]
                deg = sum(1 for j in range(k + 1, n) if row_i[j] != 0)
                if deg < best_deg:
                    best_deg = deg
                    best_i = i
                    if deg <= 1:
                        break
        if best_i is not None:
            swap(k, best_i)
            d = a[k][k]
            if (d > 0) == (prev_det > 0):
                positive += 1
            else:
                negative += 1
            row_k = a[k]
            if prev_det == 1:
                for i in range(k + 1, n):
                    row_i = a[i]
                    aik = row_i[k]
                    if aik == 0:
                        for j in range(i, n):
                            val = d * row_i[j]
                            row_i[j] = val
                            a[j][i] = val
                    else:
                        for j in range(i, n):
                            val = d * row_i[j] - aik * row_k[j]
                            row_i[j] = val
                            a[j][i] = val
            else:
                for i in range(k + 1, n):
                    row_i = a[i]
                    aik = row_i[k]
                    if aik == 0:
                        for j in range(i, n):
                            num = d * row_i[j]
                            q, rem = divmod(num, prev_det)
                            if rem != 0:
                                raise AssertionError("non-exact Bareiss 1x1 division")
                            row_i[j] = q
                            a[j][i] = q
                    else:
                        for j in range(i, n):
                            num = d * row_i[j] - aik * row_k[j]
                            q, rem = divmod(num, prev_det)
                            if rem != 0:
                                raise AssertionError("non-exact Bareiss 1x1 division")
                            row_i[j] = q
                            a[j][i] = q
            prev_det = d
            k += 1
            continue

        pair = next(
            ((i, j) for i in range(k, n) for j in range(i + 1, n) if a[i][j] != 0),
            None,
        )
        if pair is None:
            zero += n - k
            break
        i, j = pair
        swap(k, i)
        if j == k:
            j = i
        swap(k + 1, j)
        b = a[k][k + 1]
        if not b or a[k][k] or a[k + 1][k + 1]:
            raise AssertionError("invalid zero-diagonal 2x2 pivot")
        positive += 1
        negative += 1
        b_sq = b * b
        p_sq = prev_det * prev_det
        new_det, rem_det = divmod(-b_sq, prev_det)
        if rem_det != 0:
            raise AssertionError("non-exact Bareiss 2x2 minor")
        row_k = a[k]
        row_k1 = a[k + 1]
        for r in range(k + 2, n):
            row_r = a[r]
            ark = row_r[k]
            ark1 = row_r[k + 1]
            for s in range(r, n):
                num = b * (ark * row_k1[s] + ark1 * row_k[s]) - b_sq * row_r[s]
                q, rem = divmod(num, p_sq)
                if rem != 0:
                    raise AssertionError("non-exact Bareiss 2x2 update")
                row_r[s] = q
                a[s][r] = q
        prev_det = new_det
        k += 2
    return positive, negative, zero


def selfcheck():
    source = open(__file__, "rb").read()
    if any(byte >= 128 for byte in source):
        raise AssertionError("non-ASCII byte found")
    tree = ast.parse(source.decode("ascii"), feature_version=(3, 9))
    banned_types = {"fl" + "oat", "com" + "plex"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Div):
            raise AssertionError("ast.Div operator found")
        if isinstance(node, ast.Constant) and type(node.value).__name__ in banned_types:
            raise AssertionError("floating-point or complex literal found")
        if isinstance(node, ast.Name) and node.id in banned_types:
            raise AssertionError("banned numeric identifier found")
    if symmetric_inertia([[0, 2, 3], [2, 0, 5], [3, 5, 7]]) != (1, 2, 0):
        raise AssertionError("3x3 bordered 2x2 pivot self-check failed")
    if symmetric_inertia([[0, 1], [1, 0]]) != (1, 1, 0):
        raise AssertionError("zero-diagonal 2x2 pivot self-check failed")
    if symmetric_inertia([[0, 0], [0, 0]]) != (0, 0, 2):
        raise AssertionError("zero-matrix inertia self-check failed")
    if symmetric_inertia([[2, 1], [1, 2]]) != (2, 0, 0):
        raise AssertionError("positive inertia self-check failed")
    if symmetric_inertia([[1, 2], [2, 1]]) != (1, 1, 0):
        raise AssertionError("mixed inertia self-check failed")
    for x in ((1, 2, -1, 3), (0, 1, 1, -2)):
        for y in ((2, -1, 0, 1), (1, 0, -2, 1)):
            if qnorm(qmul(x, y)) != qnorm(x) * qnorm(y):
                raise AssertionError("reduced norm multiplicativity self-check failed")

    adjacency = build_adjacency()
    connected, bipartite = graph_properties(adjacency)
    if not connected or bipartite:
        raise AssertionError("expected a connected non-bipartite quotient graph")

    inertia = symmetric_inertia(threshold_matrix(adjacency))
    expected_negative = 2 if bipartite else 1
    if inertia[1] != expected_negative:
        raise AssertionError(f"Ramanujan threshold failed: inertia={inertia}")

    edge_count = sum(sum(row) for row in adjacency) // 2
    adjacency_bytes = (
        "\n".join(",".join(str(value) for value in row) for row in adjacency) + "\n"
    ).encode("ascii")
    result = {
        "adjacency_sha256": hashlib.sha256(adjacency_bytes).hexdigest(),
        "degree": DEGREE,
        "edges_with_multiplicity": edge_count,
        "inertia_20I_minus_A2": {
            "positive": inertia[0],
            "negative": inertia[1],
            "zero": inertia[2],
        },
        "projective_group_order": LEVEL * (LEVEL * LEVEL - 1) // 2,
        "level": LEVEL,
        "norm_p_right_unit_classes": DEGREE,
        "norm_p_elements": 4 * DEGREE,
        "ramanujan_bound_squared": BOUND_SQUARED,
        "status": "EXACT_RAMANUJAN_CERTIFICATE",
        "vertices": len(adjacency),
    }
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    selfcheck()
