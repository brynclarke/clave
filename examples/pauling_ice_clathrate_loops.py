#!/usr/bin/env python3
"""Gate-0 zero-float Pauling-Nagle ice-rule loop expansion across all five
pre-registered Car 5 tetrahedral water frameworks: Ih, Ic, sI, sII, and sH
(`clef-unfolds-quartet`, Car 5 / 2026-12-18: Pauling's Hexagonal Snowflake).

Mathematical invariants certified without floating-point arithmetic:
  1. Exact Finite-Graph Pauling-Nagle Identity:
     For every finite 4-regular graph (or multigraph) G = (V, E) with |V| = N
     and |E| = 2N, every Eulerian subgraph H (degrees in {0, 2, 4}) satisfies
       |E(H)| - v_2(H) = 2 * v_4(H) == 0 (mod 2),
     yielding the strictly positive rational identity
       W(G) = #{2-in, 2-out orientations}
            = (3/2)^N * sum_{H Eulerian} (1/3)^{v_2(H)}.
     Verified identically against exhaustive orientation enumeration on the
     4-vertex Ih quotient multigraph (W = 18), 6-vertex Octahedron (W = 38),
     and 8-vertex K_{4,4} (W = 90).

  2. Canonical 3D Rational Distance-Thresholded Water Frameworks (Ih, Ic, sI, sII, sH):
     Constructs all five periodic 4-regular hydrogen-bond networks from exact
     rational Wyckoff generators and Gram matrices, certifying strictly positive
     global squared-distance cutoff gaps (max_bond_d2 < min_nonbond_d2) and
     3-torus polyhedral cage Euler closure chi(T^3) = V - E + F - C = 0 on the
     three clathrate hydrate hosts:
       - sI  (Pm-3n, V=46, E=92): 2 [5^12] + 6 [5^12 6^2] = 8 cages, F=54
       - sII (Fd-3m, prim V=34, conv 136): 4 [5^12] + 2 [5^12 6^4] = 6 cages, F=40
       - sH  (P6/mmm, IZA DOH / Bosoite, V=34, E=68):
             3 [5^12] + 2 [4^3 5^6 6^3] + 1 [5^12 6^8] = 6 cages, F=40
       - Ih  (P6_3/mmc, V=4, E=8): cross-checked against sealed Day-1 seed
             certs/car05_blind_crystal_seed.cert.json
       - Ic  (Fd-3m, prim V=2, E=4)

  3. Four-Rung Loop Blindness Ladder & 12-Bond Linked-Cluster Nagle Split:
     - L = 4 separates sH (c_4 = 3/34) from {sI, sII, Ih, Ic} (c_4 = 0).
     - L = 5 separates sI (c_5 = 24/23), sII (c_5 = 18/17), and {Ih, Ic} (0).
     - Simple-cycle densities c_L per site stay identical between Ih and Ic all
       the way through L = 12: (c_6, c_8, c_10, c_12) = (2, 3, 24, 94).
     - Single-vertex (6, 6) figure-eight polymers (v_2 = 10) also match (12 per
       site -> a_10 = 36 in both Ih and Ic), as does total (6, 6) Mayer pair
       exclusion (-37 per site at u^12, despite Ih having 3/2 boat-prism (4, 3)
       6-ring overlaps per site vs 0 in Ic).
     - Ih and Ic first separate in Nagle's thermodynamic ice-rule series
       W^{1/N} = (3/2) * (1 + a_6 u^6 + a_8 u^8 + a_10 u^10 + a_12 u^12 + ...)
       at u^12 (u = 1/3):
         a_12(Ih) = 114   vs   a_12(Ic) = 111   (delta = +3),
       driven by 16-bond two-vertex-pinched two-cycle polymers (|E| = 16,
       v_4 = 2, v_2 = 12: total 2-cycle v_2=12 density 55 in Ih vs 52 in Ic,
       while 1-vertex (6, 8) figure-eights remain tied at 48 == 48!).

Gate-0 invariants enforced by AST self-audit:
  - 0 floating-point or complex literals or AST names
  - 0 ast.Div (true division) nodes
  - 0 math/cmath/decimal imports; Python 3.9+ stdlib only
  - Strict 7-bit ASCII source and strict JSON certificate parsing
"""

import argparse
import ast
from collections import Counter, deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent


def audit_gate0_source(src_path: Path) -> dict:
    raw = src_path.read_bytes()
    for idx, b in enumerate(raw):
        if b >= 128:
            raise ValueError(f"Non-ASCII byte 0x{b:02x} at offset {idx}")
    text = raw.decode("ascii")
    tree = ast.parse(text, filename=str(src_path))
    banned_names = {"fl" + "oat", "com" + "plex"}
    banned_mods = {"ma" + "th", "cma" + "th", "deci" + "mal"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Div):
            raise ValueError(f"Gate-0 violation: ast.Div at line {getattr(node, 'lineno', 0)}")
        if (
            isinstance(node, ast.Constant)
            and node.value is not None
            and not isinstance(node.value, (int, str, bytes))
        ):
            raise ValueError(f"Gate-0 violation: non-integer literal at line {node.lineno}")
        if isinstance(node, ast.Name) and node.id in banned_names:
            raise ValueError(f"Gate-0 violation: banned name {node.id} at line {node.lineno}")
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
    def reject_const(tok: str):
        raise ValueError(f"Banned JSON constant: {tok}")

    def reject_decimal(tok: str):
        raise ValueError(f"Banned JSON float token: {tok}")

    def no_dups(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"Duplicate JSON key: {k}")
            out[k] = v
        return out

    return json.loads(
        text,
        parse_float=reject_decimal,
        parse_constant=reject_const,
        object_pairs_hook=no_dups,
    )


def frac_str(q: Fraction) -> str:
    if q.denominator == 1:
        return str(q.numerator)
    return f"{q.numerator}/{q.denominator}"


def parse_frac(tok: str) -> Fraction:
    if "/" in tok:
        n_s, d_s = tok.split("/", 1)
        return Fraction(int(n_s), int(d_s))
    return Fraction(int(tok), 1)


def mod1(q: Fraction) -> Fraction:
    return q - Fraction(q.numerator // q.denominator, 1)


# ---------------------------------------------------------------------------
# 1. Finite 4-regular Pauling-Nagle theorem verification
# ---------------------------------------------------------------------------

def verify_finite_pauling_nagle(name: str, n_verts: int, edges: list) -> dict:
    if len(edges) != 2 * n_verts:
        raise ValueError(f"{name}: expected {2 * n_verts} edges, got {len(edges)}")
    deg_check = [0] * n_verts
    for u, v in edges:
        deg_check[u] += 1
        deg_check[v] += 1
    if any(d != 4 for d in deg_check):
        raise ValueError(f"{name}: graph is not 4-regular: {deg_check}")

    m = len(edges)
    in_deg = [0] * n_verts
    w_exact = 0
    for mask in range(1 << m):
        for k in range(n_verts):
            in_deg[k] = 0
        for eid, (u, v) in enumerate(edges):
            if (mask >> eid) & 1:
                in_deg[v] += 1
            else:
                in_deg[u] += 1
        if all(d == 2 for d in in_deg):
            w_exact += 1

    sub_deg = [0] * n_verts
    euler_sum = Fraction(0, 1)
    n_euler = 0
    third = Fraction(1, 3)
    for mask in range(1 << m):
        for k in range(n_verts):
            sub_deg[k] = 0
        n_sub_edges = 0
        for eid, (u, v) in enumerate(edges):
            if (mask >> eid) & 1:
                sub_deg[u] += 1
                sub_deg[v] += 1
                n_sub_edges += 1
        if all((d & 1) == 0 for d in sub_deg):
            n_euler += 1
            v2 = sum(1 for d in sub_deg if d == 2)
            v4 = sum(1 for d in sub_deg if d == 4)
            if n_sub_edges - v2 != 2 * v4:
                raise AssertionError("Parity defect in Eulerian degree identity")
            euler_sum += third ** v2

    w_expansion = (Fraction(3, 2) ** n_verts) * euler_sum
    if w_expansion != Fraction(w_exact, 1):
        raise AssertionError(f"{name}: expansion {w_expansion} != brute {w_exact}")
    return {
        "graph": name,
        "vertices": n_verts,
        "edges": m,
        "eulerian_subgraphs": n_euler,
        "euler_weight_sum": frac_str(euler_sum),
        "ice_orientations_W": w_exact,
    }


# ---------------------------------------------------------------------------
# 2. Rational crystallographic builders for Ih, Ic, sI, sII, sH
# ---------------------------------------------------------------------------

def _orbit_closure(seeds: list, ops_fn) -> list:
    pts = set()
    q = deque()
    for s in seeds:
        p = (mod1(s[0]), mod1(s[1]), mod1(s[2]))
        if p not in pts:
            pts.add(p)
            q.append(p)
    while q:
        x, y, z = q.popleft()
        for nx, ny, nz in ops_fn(x, y, z):
            p = (mod1(nx), mod1(ny), mod1(nz))
            if p not in pts:
                pts.add(p)
                q.append(p)
    return sorted(pts)


def build_five_water_frameworks() -> dict:
    zero = Fraction(0, 1)
    one = Fraction(1, 1)
    two = Fraction(2, 1)
    half = Fraction(1, 2)
    neg_half = Fraction(-1, 2)

    # 1. Ih (P6_3/mmc, V=4, E=8) - cross-checked against sealed car05 seed cert
    ih_gram = [
        [one, neg_half, zero],
        [neg_half, one, zero],
        [zero, zero, Fraction(8, 3)],
    ]
    ih_sites = [
        (zero, zero, zero),
        (Fraction(1, 3), Fraction(2, 3), Fraction(1, 8)),
        (Fraction(1, 3), Fraction(2, 3), half),
        (zero, zero, Fraction(5, 8)),
    ]

    # 2. Ic (Fd-3m diamond, primitive FCC cell, V=2, E=4)
    fcc_gram = [
        [two, one, one],
        [one, two, one],
        [one, one, two],
    ]
    ic_sites = [
        (zero, zero, zero),
        (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4)),
    ]

    # 3. sI Clathrate (Pm-3n No. 223, V=46, E=92: Wyckoff 6c + 16i + 24k)
    cubic_gram = [
        [one, zero, zero],
        [zero, one, zero],
        [zero, zero, one],
    ]
    sI_sites = _orbit_closure(
        [
            (Fraction(1, 4), zero, half),
            (Fraction(11, 60), Fraction(11, 60), Fraction(11, 60)),
            (zero, Fraction(4, 13), Fraction(7, 60)),
        ],
        lambda x, y, z: (
            (-x, -y, -z),
            (-x, y, -z),
            (-x, -y, z),
            (y, z, x),
            (y + half, x + half, z + half),
        ),
    )

    # 4. sII Clathrate (Fd-3m No. 227 Origin 2, conv 136 -> prim FCC V=34, E=68: 8a + 32e + 96g)
    qtr = Fraction(1, 4)
    sII_conv = _orbit_closure(
        [
            (Fraction(1, 8), Fraction(1, 8), Fraction(1, 8)),
            (Fraction(13, 60), Fraction(13, 60), Fraction(13, 60)),
            (Fraction(11, 60), Fraction(11, 60), Fraction(37, 100)),
        ],
        lambda x, y, z: (
            (y, x, z),
            (y, z, x),
            (qtr - x, qtr - y, z),
            (-x, -y, -z),
            (x, y + half, z + half),
            (x + half, y, z + half),
        ),
    )
    if len(sII_conv) != 136:
        raise AssertionError(f"Expected 136 conventional sII sites, got {len(sII_conv)}")
    sII_prim_set = set()
    for x, y, z in sII_conv:
        sII_prim_set.add((mod1(-x + y + z), mod1(x - y + z), mod1(x + y - z)))
    sII_sites = sorted(sII_prim_set)

    # 5. sH Clathrate (P6/mmm No. 191, IZA DOH / Bosoite, V=34, E=68: 12o + 12n + 6l + 4h)
    sH_gram = [
        [one, neg_half, zero],
        [neg_half, one, zero],
        [zero, zero, Fraction(2, 3)],
    ]
    sH_sites = _orbit_closure(
        [
            (Fraction(42, 100), Fraction(21, 100), Fraction(9, 40)),
            (Fraction(31, 80), zero, Fraction(29, 80)),
            (Fraction(21, 80), Fraction(21, 160), zero),
            (Fraction(2, 3), Fraction(1, 3), Fraction(11, 80)),
        ],
        lambda x, y, z: (
            (x - y, x, z),
            (y, x, z),
            (x, y, -z),
        ),
    )

    return {
        "Ih": {
            "space_group": "P6_3/mmc (No. 194)",
            "sites": ih_sites,
            "gram": ih_gram,
            "cages": None,
        },
        "Ic": {
            "space_group": "Fd-3m (No. 227, primitive FCC)",
            "sites": ic_sites,
            "gram": fcc_gram,
            "cages": None,
        },
        "sI": {
            "space_group": "Pm-3n (No. 223, IZA MEP)",
            "sites": sI_sites,
            "gram": cubic_gram,
            "cages": {"5^12": 2, "5^12.6^2": 6, "faces_per_cell": 54, "cages_per_cell": 8},
        },
        "sII": {
            "space_group": "Fd-3m (No. 227, IZA MTN, primitive FCC of 136-site cubic)",
            "sites": sII_sites,
            "gram": fcc_gram,
            "cages": {"5^12": 4, "5^12.6^4": 2, "faces_per_cell": 40, "cages_per_cell": 6},
        },
        "sH": {
            "space_group": "P6/mmm (No. 191, IZA DOH / Bosoite)",
            "sites": sH_sites,
            "gram": sH_gram,
            "cages": {"5^12": 3, "4^3.5^6.6^3": 2, "5^12.6^8": 1, "faces_per_cell": 40, "cages_per_cell": 6},
        },
    }


def build_thresholded_4regular_net(name: str, sites: list, gram: list) -> tuple:
    v_cnt = len(sites)
    adj = []
    max_bond_d2 = Fraction(0, 1)
    min_nonbond_d2 = Fraction(999999, 1)
    for i in range(v_cnt):
        si = sites[i]
        dists = []
        for j in range(v_cnt):
            sj = sites[j]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        if i == j and dx == 0 and dy == 0 and dz == 0:
                            continue
                        dv = (
                            sj[0] + Fraction(dx, 1) - si[0],
                            sj[1] + Fraction(dy, 1) - si[1],
                            sj[2] + Fraction(dz, 1) - si[2],
                        )
                        d2 = Fraction(0, 1)
                        for a in range(3):
                            row_sum = (
                                gram[a][0] * dv[0]
                                + gram[a][1] * dv[1]
                                + gram[a][2] * dv[2]
                            )
                            d2 += dv[a] * row_sum
                        dists.append((d2, j, (dx, dy, dz)))
        dists.sort(key=lambda item: item[0])
        if dists[3][0] >= dists[4][0]:
            raise AssertionError(f"{name}: site {i} lacks local 4-NN shell gap")
        if dists[3][0] > max_bond_d2:
            max_bond_d2 = dists[3][0]
        if dists[4][0] < min_nonbond_d2:
            min_nonbond_d2 = dists[4][0]
        adj.append([(j, sh) for _, j, sh in dists[:4]])

    if max_bond_d2 >= min_nonbond_d2:
        raise AssertionError(
            f"{name}: no global distance threshold separates 4-regular net "
            f"({max_bond_d2} >= {min_nonbond_d2})"
        )
    for i in range(v_cnt):
        for j, (dx, dy, dz) in adj[i]:
            if (i, (-dx, -dy, -dz)) not in adj[j]:
                raise AssertionError(f"{name}: asymmetric directed bond {i} -> {j}")
    return adj, max_bond_d2, min_nonbond_d2


# ---------------------------------------------------------------------------
# 3. Universal-cover simple cycles & 12-bond linked-cluster Nagle expansion
# ---------------------------------------------------------------------------

def _ball_graph(adj: list, radius: int) -> tuple:
    v_cnt = len(adj)
    origins = [(i, (0, 0, 0)) for i in range(v_cnt)]
    dist = {s: 0 for s in origins}
    q = deque(origins)
    edges = set()
    while q:
        u = q.popleft()
        i, (cx, cy, cz) = u
        if dist[u] >= radius:
            continue
        for j, (dx, dy, dz) in adj[i]:
            v = (j, (cx + dx, cy + dy, cz + dz))
            e = (u, v) if u < v else (v, u)
            edges.add(e)
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    edge_list = sorted(edges)
    nbrs = {}
    for eid, (u, v) in enumerate(edge_list):
        nbrs.setdefault(u, []).append((v, eid))
        nbrs.setdefault(v, []).append((u, eid))
    return origins, dist, edge_list, nbrs


def canonical_simple_cycles(adj: list, max_len: int) -> dict:
    radius = (max_len // 2) + 1
    origins, dist, edge_list, nbrs = _ball_graph(adj, radius)
    key_fn = lambda node: (node[1], node[0])
    canon_by_len = {k: set() for k in range(4, max_len + 1)}

    for s in origins:
        s_key = key_fn(s)

        def dfs(curr, prev_eid: int, path_verts: set, path_eids: list):
            cur_len = len(path_eids)
            for nxt, eid in nbrs.get(curr, ()):
                if eid == prev_eid:
                    continue
                if nxt == s:
                    ring_len = cur_len + 1
                    if 4 <= ring_len <= max_len:
                        canon_by_len[ring_len].add(
                            frozenset(edge_list[e] for e in (path_eids + [eid]))
                        )
                    continue
                if key_fn(nxt) <= s_key or nxt in path_verts:
                    continue
                if cur_len + 1 < max_len and dist.get(nxt, 999) <= max_len - (cur_len + 1):
                    path_verts.add(nxt)
                    path_eids.append(eid)
                    dfs(nxt, eid, path_verts, path_eids)
                    path_eids.pop()
                    path_verts.remove(nxt)

        dfs(s, -1, {s}, [])
    return canon_by_len


def _shift_edge_set(eset: frozenset, dx: int, dy: int, dz: int) -> frozenset:
    out = []
    for (i, (ux, uy, uz)), (j, (vx, vy, vz)) in eset:
        a = (i, (ux + dx, uy + dy, uz + dz))
        b = (j, (vx + dx, vy + dy, vz + dz))
        if b < a:
            a, b = b, a
        out.append((a, b))
    return frozenset(out)


def _canonicalize_edge_set(eset: frozenset) -> frozenset:
    verts = {u for e in eset for u in e}
    mv = min(verts, key=lambda node: (node[1], node[0]))
    ox, oy, oz = mv[1]
    return _shift_edge_set(eset, -ox, -oy, -oz)


def _v2_of_edge_set(eset: frozenset) -> int:
    deg = Counter()
    for u, v in eset:
        deg[u] += 1
        deg[v] += 1
    return sum(1 for d in deg.values() if d == 2)


def compute_nagle_12bond_expansion(adj: list) -> dict:
    """Exact linked-cluster ice-rule series through u^12 (u = 1/3) for girth-6
    tetrahedral ices (Ih and Ic):
      W^{1/N} = (3/2) * (1 + a_6 u^6 + a_8 u^8 + a_10 u^10 + a_12 u^12 + O(u^14)).
    """
    v_cnt = len(adj)
    canon_by_len = canonical_simple_cycles(adj, 12)
    for odd_or_short in (4, 5, 7, 9, 11):
        if len(canon_by_len.get(odd_or_short, ())) != 0:
            raise AssertionError(f"Expected girth-6 even cycles, found L={odd_or_short}")

    # Translate 6-, 8-, and 10-rings across [-3..3]^3 around cell (0,0,0)
    by_vert = {6: {}, 8: {}, 10: {}}
    for ring_len in (6, 8, 10):
        local_rings = set()
        for cyc in canon_by_len[ring_len]:
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    for dz in range(-3, 4):
                        local_rings.add(_shift_edge_set(cyc, dx, dy, dz))
        for cyc in local_rings:
            verts = {u for e in cyc for u in e}
            for v in verts:
                by_vert[ring_len].setdefault(v, []).append((cyc, verts))

    # Classify 6-ring pair overlaps and all 2-cycle polymers up to v_2 <= 12:
    #   - (6, 6) sharing 1 vertex (|E|=12, v_4=1 -> v_2=10)
    #   - (6, 8) sharing 1 vertex (|E|=14, v_4=1 -> v_2=12)
    #   - (6, 10) sharing 2 vertices (|E|=16, v_4=2 -> v_2=12) [boat-pinched cage!]
    #   - (8, 8) sharing >=2 vertices (|E|=16, v_4>=2 -> v_2<=12)
    six_pair_spectra = Counter()
    overlap_6_6_total = 0
    k2_66_v10 = set()
    k2_68_v12 = set()
    k2_610_v12 = set()
    k2_88_v12 = set()

    for c1 in canon_by_len[6]:
        v1 = {u for e in c1 for u in e}
        seen_c2 = set()
        for u in v1:
            for c2, v2s in by_vert[6].get(u, ()):
                if c2 in seen_c2:
                    continue
                seen_c2.add(c2)
                overlap_6_6_total += 1
                if c2 != c1:
                    sv = len(v1 & v2s)
                    se = len(c1 & c2)
                    six_pair_spectra[(sv, se)] += 1
                    if se == 0:
                        if sv != 1:
                            raise AssertionError("Unexpected multi-vertex edge-disjoint 6-rings")
                        k2_66_v10.add(_canonicalize_edge_set(c1 | c2))

        seen_c8 = set()
        for u in v1:
            for c8, v8s in by_vert[8].get(u, ()):
                if c8 in seen_c8 or not c1.isdisjoint(c8):
                    continue
                seen_c8.add(c8)
                sv = len(v1 & v8s)
                v2_union = 6 + 8 - 2 * sv
                if v2_union == 12:
                    k2_68_v12.add(_canonicalize_edge_set(c1 | c8))
                elif v2_union < 12:
                    raise AssertionError(f"Unexpected (6,8) polymer with v_2={v2_union}")

        seen_c10 = set()
        for u in v1:
            for c10_r, v10s in by_vert[10].get(u, ()):
                if c10_r in seen_c10 or not c1.isdisjoint(c10_r):
                    continue
                seen_c10.add(c10_r)
                sv = len(v1 & v10s)
                v2_union = 6 + 10 - 2 * sv
                if v2_union == 12:
                    k2_610_v12.add(_canonicalize_edge_set(c1 | c10_r))
                elif v2_union < 12:
                    raise AssertionError(f"Unexpected (6,10) polymer with v_2={v2_union}")

    for c8_a in canon_by_len[8]:
        v8a = {u for e in c8_a for u in e}
        seen_8b = set()
        for u in v8a:
            for c8_b, v8b in by_vert[8].get(u, ()):
                if c8_b in seen_8b or not c8_a.isdisjoint(c8_b):
                    continue
                seen_8b.add(c8_b)
                sv = len(v8a & v8b)
                v2_union = 8 + 8 - 2 * sv
                if v2_union == 12:
                    k2_88_v12.add(_canonicalize_edge_set(c8_a | c8_b))
                elif v2_union < 12:
                    raise AssertionError(f"Unexpected (8,8) polymer with v_2={v2_union}")

    k2_all_v12 = k2_68_v12 | k2_610_v12 | k2_88_v12

    c6 = Fraction(len(canon_by_len[6]), v_cnt)
    c8 = Fraction(len(canon_by_len[8]), v_cnt)
    c10 = Fraction(len(canon_by_len[10]), v_cnt)
    c12 = Fraction(len(canon_by_len[12]), v_cnt)

    fig8_66 = Fraction(len(k2_66_v10), v_cnt)
    fig8_68 = Fraction(len(k2_68_v12), v_cnt)
    pinch_610 = Fraction(len(k2_610_v12), v_cnt)
    pinch_88 = Fraction(len(k2_88_v12), v_cnt)
    poly2_v12 = Fraction(len(k2_all_v12), v_cnt)
    mayer_66 = Fraction(-overlap_6_6_total, 2 * v_cnt)

    kappa_6 = c6
    kappa_8 = c8
    kappa_10 = c10 + fig8_66
    kappa_12 = c12 + poly2_v12 + mayer_66

    a_6 = kappa_6
    a_8 = kappa_8
    a_10 = kappa_10
    a_12 = kappa_12 + Fraction(1, 2) * kappa_6 * kappa_6

    u = Fraction(1, 3)
    w_partial_u12 = Fraction(3, 2) * (
        Fraction(1, 1)
        + a_6 * (u ** 6)
        + a_8 * (u ** 8)
        + a_10 * (u ** 10)
        + a_12 * (u ** 12)
    )

    pair_overlap_per_site = {
        f"v{sv}_e{se}": frac_str(Fraction(cnt, 2 * v_cnt))
        for (sv, se), cnt in sorted(six_pair_spectra.items())
    }

    return {
        "simple_cycles_per_site": {
            "6": frac_str(c6),
            "8": frac_str(c8),
            "10": frac_str(c10),
            "12": frac_str(c12),
        },
        "figure_eight_polymers_per_site": {
            "6_plus_6_v2_10": frac_str(fig8_66),
            "6_plus_8_1vert_v2_12": frac_str(fig8_68),
            "6_plus_10_2vert_v2_12": frac_str(pinch_610),
            "8_plus_8_2vert_v2_12": frac_str(pinch_88),
            "total_2cycle_v2_12": frac_str(poly2_v12),
        },
        "six_ring_pair_overlaps_per_site": pair_overlap_per_site,
        "mayer_u12_exclusion_per_site": frac_str(mayer_66),
        "cumulants_kappa": {
            "6": frac_str(kappa_6),
            "8": frac_str(kappa_8),
            "10": frac_str(kappa_10),
            "12": frac_str(kappa_12),
        },
        "nagle_series_a": {
            "6": frac_str(a_6),
            "8": frac_str(a_8),
            "10": frac_str(a_10),
            "12": frac_str(a_12),
        },
        "W_per_site_through_u12": frac_str(w_partial_u12),
    }


def compute_nagle_14bond_expansion(adj: list) -> dict:
    """Exact anchor-inverted linked-cluster expansion through u^14 (u = 1/3)
    for girth-6 tetrahedral ices (Ih and Ic):
      Ih: a_6=2, a_8=3, a_10=36, a_12=114, a_14=1044
      Ic: a_6=2, a_8=3, a_10=36, a_12=111, a_14=1068
    Demonstrates that while simple 14-cycles remain tied (582 == 582), Ic
    rebounds by -24 at u^14, cancelling 24/27 (8/9) of Ih's +3 lead at u^12
    and leaving Ih ahead by +3 / 3^14 (delta W^{1/N} = 1 / 1062882).
    """
    v_cnt = len(adj)
    canon = canonical_simple_cycles(adj, 14)
    for bad_len in (4, 5, 7, 9, 11, 13):
        if len(canon.get(bad_len, ())) != 0:
            raise AssertionError(f"Unexpected cycle length {bad_len} in girth-6 net")

    by_vert = {6: {}, 8: {}}
    for rl in (6, 8):
        local_rings = set()
        for cyc in canon[rl]:
            for dx in range(-4, 5):
                for dy in range(-4, 5):
                    for dz in range(-4, 5):
                        local_rings.add(_shift_edge_set(cyc, dx, dy, dz))
        for cyc in local_rings:
            vs = {u for e in cyc for u in e}
            for v in vs:
                by_vert[rl].setdefault(v, []).append((cyc, vs))

    k2_seed = set()
    for l_sm in (6, 8):
        for l_big in (6, 8, 10, 12):
            if l_sm > l_big:
                continue
            for c_big in canon[l_big]:
                vb = {u for e in c_big for u in e}
                for u in vb:
                    for c_sm, v_sm in by_vert[l_sm].get(u, ()):
                        if c_big.isdisjoint(c_sm):
                            sv = len(vb & v_sm)
                            if l_big + l_sm - 2 * sv <= 16:
                                k2_seed.add(_canonicalize_edge_set(c_big | c_sm))

    k3 = set()
    for p2 in k2_seed:
        deg2 = Counter(u for e in p2 for u in e)
        for u, d in deg2.items():
            if d == 4:
                continue
            for rl in (6, 8):
                for c3, _ in by_vert[rl].get(u, ()):
                    if p2.isdisjoint(c3):
                        p3 = p2 | c3
                        if _v2_of_edge_set(p3) <= 14:
                            k3.add(_canonicalize_edge_set(p3))

    k2_le14 = {p for p in k2_seed if _v2_of_edge_set(p) <= 14}
    all_poly = (
        canon[6] | canon[8] | canon[10] | canon[12] | canon[14] | k2_le14 | k3
    )
    poly_counts = Counter(_v2_of_edge_set(p) for p in all_poly)

    ov_66 = sum(
        len({c2 for u in {x for e in c1 for x in e} for c2, _ in by_vert[6].get(u, ())})
        for c1 in canon[6]
    )
    ov_68 = sum(
        len({c8 for u in {x for e in c1 for x in e} for c8, _ in by_vert[8].get(u, ())})
        for c1 in canon[6]
    )

    c14 = Fraction(len(canon[14]), v_cnt)
    k6 = Fraction(poly_counts[6], v_cnt)
    k8 = Fraction(poly_counts[8], v_cnt)
    k10 = Fraction(poly_counts[10], v_cnt)
    k12 = Fraction(poly_counts[12], v_cnt) - Fraction(ov_66, 2 * v_cnt)
    k14 = Fraction(poly_counts[14], v_cnt) - Fraction(ov_68, v_cnt)

    a6 = k6
    a8 = k8
    a10 = k10
    a12 = k12 + Fraction(1, 2) * k6 * k6
    a14 = k14 + k6 * k8

    u = Fraction(1, 3)
    w_u14 = Fraction(3, 2) * (
        Fraction(1, 1)
        + a6 * (u ** 6)
        + a8 * (u ** 8)
        + a10 * (u ** 10)
        + a12 * (u ** 12)
        + a14 * (u ** 14)
    )
    return {
        "simple_14_cycles_per_site": frac_str(c14),
        "mayer_u14_6x8_exclusion_per_site": frac_str(Fraction(-ov_68, v_cnt)),
        "cumulant_kappa_14": frac_str(k14),
        "nagle_a_14": frac_str(a14),
        "W_per_site_through_u14": frac_str(w_u14),
    }


def verify_car05_loop_ledger(ledger: dict) -> dict:
    if ledger.get("car") != 5 or ledger.get("handle") != "clef-unfolds-quartet":
        raise ValueError("Invalid Car 5 loop ledger header")
    fw = ledger.get("five_water_frameworks", {})
    if set(fw.keys()) != {"Ih", "Ic", "sI", "sII", "sH"}:
        raise ValueError("Missing required water frameworks")
    for clath in ("sI", "sII", "sH"):
        if fw[clath]["euler_3torus_cage_closure"]["chi_T3"] != 0:
            raise ValueError(f"Non-zero 3-torus Euler characteristic on {clath}")
    split = ledger["ih_vs_ic_12bond_nagle_split"]
    if (
        split["Ih"]["nagle_series_a"]["12"] != "114"
        or split["Ic"]["nagle_series_a"]["12"] != "111"
        or split["W_per_site_u12_Ih_minus_Ic"] != "1/118098"
    ):
        raise ValueError("Invalid u^12 Nagle split in Car 5 ledger")
    u14 = ledger.get("ih_vs_ic_14bond_rebound")
    if u14 is not None:
        if (
            u14["Ih"]["simple_14_cycles_per_site"] != "582"
            or u14["Ic"]["simple_14_cycles_per_site"] != "582"
            or u14["Ih"]["nagle_a_14"] != "1044"
            or u14["Ic"]["nagle_a_14"] != "1068"
            or u14["W_per_site_u14_Ih_minus_Ic"] != "1/1062882"
        ):
            raise ValueError("Invalid u^14 Nagle rebound in Car 5 ledger")
    return {
        "car": 5,
        "frameworks_verified": 5,
        "a12_split": [114, 111],
        "a14_rebound": [1044, 1068] if u14 is not None else None,
        "status": "WHITE",
    }


def verify_sealed_car05_seed_alignment(ih_sites: list, ih_gram: list) -> dict:
    seed_path = ROOT.joinpath("certs", "car05_blind_crystal_seed.cert.json")
    raw_bytes = seed_path.read_bytes()
    seed_sha = hashlib.sha256(raw_bytes).hexdigest()
    expected_sha = "e280923bfd84f29960706ad83f531f73e4c66a74136041083cf0ff9feac0a269"
    if seed_sha != expected_sha:
        raise AssertionError(f"Sealed Car 5 seed SHA mismatch: {seed_sha}")

    cert = strict_json_loads(raw_bytes.decode("utf-8"))
    if cert.get("car") != 5 or len(cert.get("pairs", ())) != 2:
        raise AssertionError("Unexpected Car 5 seed structure")

    p0 = cert["pairs"][0]
    p1 = cert["pairs"][1]
    ca_sites = [tuple(parse_frac(c) for c in row) for row in p0["crystal_a"]["sites"]]
    ca_gram = [[parse_frac(c) for c in row] for row in p0["crystal_a"]["gram_matrix"]]
    if ca_sites != ih_sites or ca_gram != ih_gram:
        raise AssertionError("Ih rational lattice disagrees with sealed Car 5 seed crystal_a")

    return {
        "seed_cert_path": "certs/car05_blind_crystal_seed.cert.json",
        "seed_sha256": seed_sha,
        "pair_1_id": p0["id"],
        "pair_1_blind_d2": p0["blind_cutoff_d2"],
        "pair_1_sep_d2": p0["separator"]["sep_cutoff_d2"],
        "pair_2_id": p1["id"],
        "pair_2_blind_d2": p1["blind_cutoff_d2"],
        "pair_2_sep_d2": p1["separator"]["sep_cutoff_d2"],
    }


def build_car05_loop_report(include_u14: bool = False) -> dict:
    gate0 = audit_gate0_source(Path(__file__).resolve())
    specs = build_five_water_frameworks()

    # Verify finite Pauling-Nagle theorem on three exact 4-regular graphs
    ih_adj, _, _ = build_thresholded_4regular_net("Ih", specs["Ih"]["sites"], specs["Ih"]["gram"])
    ih_quotient_edges = []
    seen_dir = set()
    for i in range(4):
        for j, (dx, dy, dz) in ih_adj[i]:
            if (j, i, -dx, -dy, -dz) in seen_dir:
                continue
            seen_dir.add((i, j, dx, dy, dz))
            ih_quotient_edges.append((i, j))
    oct_edges = [(i, j) for i in range(6) for j in range(i + 1, 6) if i + j != 5]
    k44_edges = [(i, 4 + j) for i in range(4) for j in range(4)]

    finite_checks = [
        verify_finite_pauling_nagle("Ih_1x1x1_quotient_multigraph", 4, ih_quotient_edges),
        verify_finite_pauling_nagle("Octahedron_K222", 6, oct_edges),
        verify_finite_pauling_nagle("Bipartite_K44", 8, k44_edges),
    ]
    if [c["ice_orientations_W"] for c in finite_checks] != [18, 38, 90]:
        raise AssertionError(f"Unexpected finite W counts: {finite_checks}")

    expected_cycles_4_to_8 = {
        "Ih": ("0", "0", "2", "0", "3"),
        "Ic": ("0", "0", "2", "0", "3"),
        "sI": ("0", "24/23", "3/23", "0", "102/23"),
        "sII": ("0", "18/17", "2/17", "0", "78/17"),
        "sH": ("3/34", "15/17", "7/34", "6/17", "63/17"),
    }

    frameworks_out = {}
    adjs = {}
    for name in ("Ih", "Ic", "sI", "sII", "sH"):
        info = specs[name]
        sites = info["sites"]
        gram = info["gram"]
        v_cnt = len(sites)
        e_cnt = 2 * v_cnt
        adj, d2_bond_max, d2_nonbond_min = build_thresholded_4regular_net(name, sites, gram)
        adjs[name] = adj

        cyc_map = canonical_simple_cycles(adj, 8)
        per_site = {}
        per_cell = {}
        # Independent ring approximation in exact rationals (for integer exponents per cell):
        # W_cell_ring_approx / (3/2)^V = prod_{L=4}^8 (1 + 1/3^L)^{C_L_cell}
        cell_ring_factor = Fraction(1, 1)
        for ring_len in range(4, 9):
            c_cell = len(cyc_map[ring_len])
            per_cell[str(ring_len)] = c_cell
            per_site[str(ring_len)] = frac_str(Fraction(c_cell, v_cnt))
            cell_ring_factor *= (Fraction(1, 1) + Fraction(1, 3 ** ring_len)) ** c_cell

        got_tuple = tuple(per_site[str(k)] for k in range(4, 9))
        if got_tuple != expected_cycles_4_to_8[name]:
            raise AssertionError(
                f"{name}: cycle density mismatch {got_tuple} != {expected_cycles_4_to_8[name]}"
            )

        cage_meta = info["cages"]
        euler_torus = None
        if cage_meta is not None:
            f_cnt = cage_meta["faces_per_cell"]
            c_cnt = cage_meta["cages_per_cell"]
            chi = v_cnt - e_cnt + f_cnt - c_cnt
            if chi != 0:
                raise AssertionError(f"{name}: 3-torus Euler characteristic {chi} != 0")
            # Verify polygonal faces of clathrate cages match total 4-, 5-, 6-rings per cell
            face_rings = per_cell["4"] + per_cell["5"] + per_cell["6"]
            if name in ("sI", "sII") and face_rings != f_cnt:
                raise AssertionError(f"{name}: cage face count {face_rings} != {f_cnt}")
            if name == "sH" and face_rings != f_cnt:
                raise AssertionError(f"sH: cage face count {face_rings} != {f_cnt}")
            euler_torus = {
                "V": v_cnt,
                "E": e_cnt,
                "F": f_cnt,
                "C": c_cnt,
                "chi_T3": chi,
                "cage_counts": {k: v for k, v in cage_meta.items() if "^" in k},
            }

        # Linearized 1-ring first-order correction per site: (3/2) * (1 + sum_{L=4}^8 c_L / 3^L)
        lin_corr = Fraction(1, 1)
        for ring_len in range(4, 9):
            lin_corr += Fraction(per_cell[str(ring_len)], v_cnt) * Fraction(1, 3 ** ring_len)
        w_lin_per_site = Fraction(3, 2) * lin_corr

        frameworks_out[name] = {
            "space_group": info["space_group"],
            "vertices_per_primitive_cell": v_cnt,
            "bonds_per_primitive_cell": e_cnt,
            "max_bond_d2": frac_str(d2_bond_max),
            "min_nonbond_d2": frac_str(d2_nonbond_min),
            "cycles_per_cell_L4_to_L8": per_cell,
            "cycles_per_site_L4_to_L8": per_site,
            "pauling_base_W": "3/2",
            "first_order_ring_W_per_site": frac_str(w_lin_per_site),
            "euler_3torus_cage_closure": euler_torus,
        }

    nagle_ih = compute_nagle_12bond_expansion(adjs["Ih"])
    nagle_ic = compute_nagle_12bond_expansion(adjs["Ic"])

    if (
        nagle_ih["nagle_series_a"]["6"] != "2"
        or nagle_ih["nagle_series_a"]["8"] != "3"
        or nagle_ih["nagle_series_a"]["10"] != "36"
        or nagle_ih["nagle_series_a"]["12"] != "114"
    ):
        raise AssertionError(f"Unexpected Ih Nagle series: {nagle_ih}")
    if (
        nagle_ic["nagle_series_a"]["6"] != "2"
        or nagle_ic["nagle_series_a"]["8"] != "3"
        or nagle_ic["nagle_series_a"]["10"] != "36"
        or nagle_ic["nagle_series_a"]["12"] != "111"
    ):
        raise AssertionError(f"Unexpected Ic Nagle series: {nagle_ic}")
    if nagle_ih["six_ring_pair_overlaps_per_site"].get("v4_e3") != "3/2":
        raise AssertionError("Expected 3/2 boat-prism (4,3) 6-ring overlap per site in Ih")
    if nagle_ic["six_ring_pair_overlaps_per_site"].get("v4_e3", "0") != "0":
        raise AssertionError("Expected 0 boat-prism (4,3) 6-ring overlap in Ic")

    seed_alignment = verify_sealed_car05_seed_alignment(
        specs["Ih"]["sites"], specs["Ih"]["gram"]
    )

    # Strict ordering of first-order residual entropy across all 5 water networks:
    # sH > sII > sI > Ih == Ic > 3/2 (at L <= 8; then Ih > Ic splits at u^12: 114 > 111!)
    w8 = {
        k: parse_frac(frameworks_out[k]["first_order_ring_W_per_site"])
        for k in ("sH", "Ih", "Ic", "sII", "sI")
    }
    if not (w8["sH"] > w8["sII"] > w8["sI"] > w8["Ih"] == w8["Ic"] > Fraction(3, 2)):
        raise AssertionError(f"Unexpected Pauling-Nagle ordering at L<=8: {w8}")
    w12_ih = parse_frac(nagle_ih["W_per_site_through_u12"])
    w12_ic = parse_frac(nagle_ic["W_per_site_through_u12"])
    if w12_ih - w12_ic != Fraction(1, 118098):
        raise AssertionError("Expected exact u^12 Ih - Ic delta of 1 / (2 * 3^10) = 1/118098")

    u14_block = None
    if include_u14:
        u14_ih = compute_nagle_14bond_expansion(adjs["Ih"])
        u14_ic = compute_nagle_14bond_expansion(adjs["Ic"])
        if u14_ih["nagle_a_14"] != "1044" or u14_ic["nagle_a_14"] != "1068":
            raise AssertionError(f"Unexpected u^14 coefficients: {u14_ih} vs {u14_ic}")
        delta_u14 = parse_frac(u14_ih["W_per_site_through_u14"]) - parse_frac(
            u14_ic["W_per_site_through_u14"]
        )
        if delta_u14 != Fraction(1, 1062882):
            raise AssertionError(f"Unexpected u^14 W delta: {delta_u14}")
        u14_block = {
            "Ih": u14_ih,
            "Ic": u14_ic,
            "blind_simple_cycles_through_L14": True,
            "a14_Ih_minus_Ic": -24,
            "cancelled_fraction_of_u12_lead": "8/9",
            "W_per_site_u14_Ih_minus_Ic": "1/1062882",
        }

    return {
        "car": 5,
        "date": "2026-12-18",
        "handle": "clef-unfolds-quartet",
        "omen": "Pauling's Hexagonal Snowflake",
        "status": "WHITE",
        "gate0_source_audit": gate0,
        "sealed_seed_alignment": seed_alignment,
        "finite_pauling_nagle_identities": finite_checks,
        "five_water_frameworks": frameworks_out,
        "ih_vs_ic_12bond_nagle_split": {
            "Ih": nagle_ih,
            "Ic": nagle_ic,
            "blind_simple_cycles_through_L12": True,
            "first_series_split_order": "u^12",
            "a12_Ih_minus_Ic": 3,
            "W_per_site_u12_Ih_minus_Ic": "1/118098",
        },
        "ih_vs_ic_14bond_rebound": u14_block,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Gate-0 zero-float Pauling-Nagle ice-rule loop expansions (Car 5)."
    )
    parser.add_argument(
        "--self-check",
        action="store_true",
        help="Run full Gate-0 AST and 5-framework ice-rule self-check without writing files.",
    )
    parser.add_argument(
        "--deep-u14",
        action="store_true",
        help="Include exact anchor-inverted u^14 Nagle rebound (1044 vs 1068).",
    )
    parser.add_argument(
        "--mint",
        type=Path,
        default=None,
        help="Write strict-JSON zero-float Car 5 loop expansion certificate to path.",
    )
    parser.add_argument(
        "--verify",
        type=Path,
        default=None,
        help="Verify an existing Car 5 loop JSON ledger without recomputing.",
    )
    args = parser.parse_args(argv)

    if args.verify is not None:
        audit_gate0_source(Path(__file__).resolve())
        loaded = strict_json_loads(args.verify.read_text(encoding="ascii"))
        ver = verify_car05_loop_ledger(loaded)
        print("[WHITE] CAR05_PAULING_VERIFY_OK: " + json.dumps(ver, sort_keys=True))
        return 0

    report = build_car05_loop_report(include_u14=bool(args.deep_u14 or args.mint is not None))
    if args.mint is not None:
        args.mint.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
        strict_json_loads(payload)
        args.mint.write_text(payload, encoding="ascii")

    summary = {
        "car": 5,
        "handle": report["handle"],
        "gate0_clean": report["gate0_source_audit"]["gate0_clean"],
        "finite_W": [c["ice_orientations_W"] for c in report["finite_pauling_nagle_identities"]],
        "frameworks": list(report["five_water_frameworks"].keys()),
        "nagle_u12_Ih_vs_Ic": [
            report["ih_vs_ic_12bond_nagle_split"]["Ih"]["nagle_series_a"]["12"],
            report["ih_vs_ic_12bond_nagle_split"]["Ic"]["nagle_series_a"]["12"],
        ],
        "status": "WHITE",
    }
    if args.self_check or args.mint is None:
        print("[WHITE] CAR05_PAULING_ICE_LOOPS_OK: " + json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
