#!/usr/bin/env python3
"""verify_white.py — Zero-Float Exact Referee for The White Keystone (`Γx = Tz`).

SUPERSTITION ENFORCED AS CODE (Gate 0):
  On every invocation, this script parses its own AST and aborts if ANY floating-point
  or complex literal, banned type identifier, or numerical float library (`math`, `cmath`,
  `numpy`, `scipy`, `decimal`) appears anywhere in its syntax tree. Every proof check runs
  exclusively over unbounded `int` and `fractions.Fraction`.

Supported `.cert.json` kinds:
  1. `pesp_farkas_dual`        — Exact modulo-T Nachtigall change-cycle / Odijk cuts, Chvatal-Gomory /
                                 Nemhauser-Wolsey MIR cut DAGs, official 22-instance PESPlib
                                 topology pinning, and primal timetable verification (`T=60`).
  2. `syracuse_wedge_rational` — Exact `Q(zeta_3)` cyclotomic norms, 128-bit Machin-pi live
                                 recomputation of exhaustive Base-3 Syracuse, arbitrary-`n`
                                 Negative-Binomial prefix-tree global `M_n(2,q)` covers,
                                 central-value `phi_m(u)` enclosures, and carry-wedge crossovers.
  3. `blind_crystal_pair`      — Exact rational Gram-matrix periodic distance-shell & 1-WL
                                 indistinguishability verifier + White Dozen anti-cheese guards
                                 (`R_c / d_NN >= 11/5`, physical bond scale, topology diversity).
  4. `so3_ewald_carry_pair`    — Exact all-atom 3D `SO(3)` Euclidean ball congruence verifier across
                                 all 24 proper cubic rotations (`det Q = +1`), homoatomic bond guard,
                                 and exact rational Carry-Cocycle Variance Ewald lower bound.
"""

import ast
from collections import Counter
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import stat
import sys

BANNED_MODULES = {"math", "cmath", "numpy", "scipy", "decimal"}
ALLOWED_CONST_TYPES = {"int", "str", "bool", "bytes", "NoneType"}
BANNED_TYPE_NAMES = {"fl" + "oat", "com" + "plex"}

# Official 22 PESPlib benchmark instances (timpasslib.aalto.fi/pesplib.html, Dec 2026):
#   name -> (events, activities, best_primal_slack_2026, best_unverified_lb_2026)
# True (n_events, n_arcs, best_primal_2026, best_unverified_lb_2026) verified from Aalto set-01/02/03 tarballs
# (Note: pesplib.html summary table included `#` comment lines on Set-01 [+1], Set-02 [+3], and R4L2 [10755 vs 10735]).
OFFICIAL_PESPLIB_2026 = {
    "R1L1": (3664, 6385, 29824049, 20230655),
    "R1L2": (3668, 6543, 30055723, 19414800),
    "R1L3": (4184, 7031, 28339653, 18786300),
    "R1L4": (4760, 8528, 25877852, 16822200),
    "R2L1": (4156, 7361, 39943601, 25082000),
    "R2L2": (4204, 7563, 38783647, 24867400),
    "R2L3": (5048, 8286, 36765606, 23152300),
    "R2L4": (7660, 13173, 31497313, 18941500),
    "R3L1": (4516, 9145, 42089847, 25077800),
    "R3L2": (4452, 9251, 43281389, 25272600),
    "R3L3": (5724, 11169, 37654146, 21642500),
    "R3L4": (8180, 15657, 31553558, 16479500),
    "R4L1": (4932, 10262, 46345944, 27243900),
    "R4L2": (5048, 10735, 46062018, 26368200),
    "R4L3": (6368, 13238, 43245224, 22701400),
    "R4L4": (8384, 17754, 35799285, 17961400),
    "BL1": (2688, 7985, 6133852, 3668148),  # Primal updated to 6,133,852 (Faust, Dec 7, 2026)
    "BL2": (2606, 7485, 6282830, 3943811),
    "BL3": (3044, 9308, 6337431, 3571976),
    "BL4": (3816, 13499, 5775151, 3131491),
    "R1L1v": (3664, 6495, 42391128, 29620775),
    "R4L4v": (8384, 18020, 60097211, 32296041),
}

OFFICIAL_PESPLIB_SHA256 = {
    "R1L1": "b35e1f0b3c906db234f98af62f6f540630ccbe59cc6406361ceeb22b1f88c545",
    "R1L2": "b60fbf721dff2a8fbf3d579390782f87a9a2333c406423ea8d93b77be0690629",
    "R1L3": "37932997425d4505dbab3a03ddf042ab0c2632b13e45f37b4516534f977096a6",
    "R1L4": "e185a64a2034caedf32a1ff3e81507c2c6784bc5bde9fafedc640480b72193a5",
    "R2L1": "dbcded37a62d43dc7b1795521fdec6943d6d716b686720979ef7462683723683",
    "R2L2": "555c1b0d4165c4dd7412a42bdcfeedc00b0270a0237f179515f980a7cbabd81c",
    "R2L3": "589764b56f5ed7ebf792b8411a049435ce2ef975d8f7fa33ec671582b58640d6",
    "R2L4": "5126371c30f221ba4e8937e44cac5b2190d32d8b6a09bff2ae985c6f131cd2be",
    "R3L1": "c17d54ba0e40f958aec8e947a6eb000efa4390d2e94b5d9166106bc32bd7361a",
    "R3L2": "2465733f5e4e9b58f3f9a64c0d8b9b61346993656dfc0ec874b6ce32bc4423e6",
    "R3L3": "98896d60a3c6e277e7a890a93547e69e89018c1d313f8dca41e625e96d787add",
    "R3L4": "117525bb2db5eb8c53076e2056d6735b3413dae94b83e4eb6dab90ff1055d86e",
    "R4L1": "3042bd648680b3b40428708049c8b49e830127b4e73437280add84fc31dde989",
    "R4L2": "8f5d90173e1cd575b168db84d227e10abc9c64d8502037ad2bad5e849b21baf1",
    "R4L3": "9aea2d21dfeb0ddc60e130247b9d74f3c7ca4a16e21822a32b8c6827b2522f33",
    "R4L4": "c7d9b369b0657253b9391bb09475f8d44e7bb9dbf93c85ccb41e4a2986c3872d",
    "BL1": "154b0ef1a4a28aedf24bf437b88e3b2dce9b0a37e29fb7683a6f38d30c980a24",
    "BL2": "d237c73315fd2562f3d25d5e02f5a64f3e23999d161aeb73592d6268648b5335",
    "BL3": "49f1cf43c137a2d62685d810eb6459f8c67459193e5f5f56f61cbdc62d8fe80d",
    "BL4": "f10a66ac7d2a5575753f17a2c1770e0da1fd330100d11f60418ad6bfe3f4de5c",
    "R1L1v": "58956e9e3c7a7139c1001e5741bd3778d0a2ac338eeb1630d8346f25adde7493",
    "R4L4v": "41df22bbe6d28833779a7f0ce24dcbf8f5520b9cead5bfc8f654809c0f990e47",
}


def enforce_zero_float_taboo() -> str:
    src_bytes = Path(__file__).resolve().read_bytes()
    tree = ast.parse(src_bytes.decode("utf-8"), filename=__file__)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and type(node.value).__name__ not in ALLOWED_CONST_TYPES:
            raise RuntimeError(f"FLOAT_TABOO_VIOLATION: literal {node.value!r} at line {node.lineno}")
        if isinstance(node, ast.Name) and node.id in BANNED_TYPE_NAMES:
            raise RuntimeError(f"FLOAT_TABOO_VIOLATION: identifier `{node.id}` at line {node.lineno}")
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in BANNED_MODULES:
                    raise RuntimeError(f"FLOAT_TABOO_VIOLATION: import `{alias.name}`")
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in BANNED_MODULES:
            raise RuntimeError(f"FLOAT_TABOO_VIOLATION: from `{node.module}` import")
    return hashlib.sha256(src_bytes).hexdigest()[:16]


MAX_CERT_BYTES = 4 * 1024 * 1024
MAX_CSV_BYTES = 5 * 1024 * 1024
MAX_TOKEN_CHARS = 2048
MAX_INT_BITS = 8192
MAX_PESP_EVENTS = 25000
MAX_PESP_ARCS = 60000
MAX_PESP_CUTS = 25000
MAX_WEDGE_Q = 65537
MAX_WEDGE_N_STAR = 1600
MAX_SYRACUSE_EXHAUSTIVE_N = 9
MAX_CENTRAL_M = 600
MAX_PREFIX_N = 400
MAX_PREFIX_NODES = 100000
MAX_MARKOV_RING_M0 = 14
MAX_SPARSE_ORBIT_TIERS = 4
MAX_CRYSTAL_SITES = 512
MAX_WL_ROUNDS = 8
MAX_SO3_ATOMS = 2000
MAX_SO3_BREAK_R2 = 4096


def _as_bounded_int(val, label: str = "int") -> int:
    if isinstance(val, bool) or not isinstance(val, int):
        if isinstance(val, str) and len(val) <= MAX_TOKEN_CHARS and val.lstrip("-").isdigit():
            iv = int(val)
        else:
            raise ValueError(f"Expected exact integer for {label}, got {val!r}")
    else:
        iv = val
    if iv.bit_length() > MAX_INT_BITS:
        raise ValueError(f"Integer bit-length {iv.bit_length()} exceeds {MAX_INT_BITS} limit on {label}")
    return iv


def _as_json_bool(val, label: str = "flag") -> bool:
    """A flag is the JSON literal `true` or `false`. `0`, `1`, `"false"` and `null` are rejected, never coerced."""
    if type(val) is not bool:
        raise ValueError(f"Expected JSON true/false for {label}, got {val!r}")
    return val


def _reject_json_decimal_token(tok: str):
    raise ValueError(f"Raw decimal/scientific or non-finite JSON token forbidden in `.cert.json`: {tok!r}")


def _reject_duplicate_json_keys(pairs: list) -> dict:
    """A repeated key is silently resolved last-wins by `json`; other readers may resolve it differently."""
    out = {}
    for key, val in pairs:
        if key in out:
            raise ValueError(f"Duplicate JSON object key forbidden in `.cert.json`: {key!r}")
        out[key] = val
    return out


def _strict_json_loads(text: str):
    return json.loads(
        text,
        parse_float=_reject_json_decimal_token,
        parse_constant=_reject_json_decimal_token,
        object_pairs_hook=_reject_duplicate_json_keys,
    )


def q_from(val) -> Fraction:
    if isinstance(val, int) and not isinstance(val, bool):
        if val.bit_length() > MAX_INT_BITS:
            raise ValueError("Rational integer token exceeds bit-length cap")
        return Fraction(val, 1)
    if isinstance(val, str):
        if len(val) > MAX_TOKEN_CHARS:
            raise ValueError(f"Rational string length {len(val)} exceeds {MAX_TOKEN_CHARS}-char DoS cap")
        if "." in val or "e" in val.lower():
            raise ValueError(f"Decimal/scientific notation forbidden in `.cert.json`: {val!r} (use 'p/q' or int)")
        f = Fraction(val)
        if f.numerator.bit_length() > MAX_INT_BITS or f.denominator.bit_length() > MAX_INT_BITS:
            raise ValueError("Rational numerator/denominator exceeds bit-length cap")
        return f
    if isinstance(val, list) and len(val) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in val):
        if val[0].bit_length() > MAX_INT_BITS or val[1].bit_length() > MAX_INT_BITS:
            raise ValueError("Rational pair exceeds bit-length cap")
        return Fraction(val[0], val[1])
    raise ValueError(f"Invalid exact rational token: {val!r}")


def _resolve_sandboxed_pesplib_csv(raw_rel: str) -> Path:
    """Confine `instance_csv_path` strictly to regular, non-symlink `.csv` files inside `harbors/pesplib/`."""
    if not isinstance(raw_rel, str) or not raw_rel.strip():
        raise ValueError("Empty instance_csv_path")
    rel = Path(raw_rel)
    if rel.is_absolute() or ".." in rel.parts or rel.suffix.lower() not in (".csv", ".txt"):
        raise ValueError(f"Unsafe instance_csv_path `{raw_rel}`: must be a relative `.csv` inside `harbors/pesplib/`")
    repo_root = Path(__file__).resolve().parent.parent
    sandbox_dir = (repo_root / "harbors" / "pesplib").resolve()
    cand = repo_root / rel
    cur = cand
    while cur != repo_root and cur != cur.parent:
        if cur.exists() and cur.is_symlink():
            raise ValueError(f"Symlink forbidden in instance_csv_path: `{raw_rel}`")
        cur = cur.parent
    if not cand.exists():
        raise ValueError(f"PESPlib CSV not found inside sandbox: `{raw_rel}`")
    st = cand.lstat()
    if not stat.S_ISREG(st.st_mode):
        raise ValueError(f"Non-regular file forbidden in instance_csv_path: `{raw_rel}`")
    if st.st_size > MAX_CSV_BYTES:
        raise ValueError(f"PESPlib CSV exceeds {MAX_CSV_BYTES}-byte limit: `{raw_rel}`")
    resolved = cand.resolve(strict=True)
    if resolved.parent != sandbox_dir:
        raise ValueError(f"Path `{raw_rel}` escapes `harbors/pesplib/` sandbox")
    return resolved


def _ceil_frac(q: Fraction) -> int:
    return -((-q.numerator) // q.denominator)


def _floor_frac(q: Fraction) -> int:
    return q.numerator // q.denominator


def _proper_cubic_so3_rotations() -> list:
    rots = []
    for perm in itertools.permutations((0, 1, 2)):
        inv = (1 if perm[0] > perm[1] else 0) + (1 if perm[0] > perm[2] else 0) + (1 if perm[1] > perm[2] else 0)
        p_sgn = -1 if (inv % 2 == 1) else 1
        for s0 in (-1, 1):
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    if p_sgn * s0 * s1 * s2 == 1:
                        rots.append((perm[0], perm[1], perm[2], s0, s1, s2))
    if len(rots) != 24:
        raise RuntimeError("SO(3) cubic group generation error")
    return rots


SO3_CUBIC_24 = _proper_cubic_so3_rotations()


def _load_pesp_arcs(cert: dict) -> tuple:
    n_events = _as_bounded_int(cert["n_events"], "n_events")
    if not (1 <= n_events <= MAX_PESP_EVENTS):
        raise ValueError(f"n_events={n_events} outside [1, {MAX_PESP_EVENTS}]")
    arcs = {}
    if "arcs" in cert:
        if len(cert["arcs"]) > MAX_PESP_ARCS:
            raise ValueError(f"Arc count {len(cert['arcs'])} exceeds {MAX_PESP_ARCS} cap")
        for row in cert["arcs"]:
            aid, u, v, ell, up, w = [_as_bounded_int(x, "arc_field") for x in row]
            if not (0 <= u < n_events and 0 <= v < n_events and 0 <= ell <= up and w >= 0):
                raise ValueError(f"Invalid PESP arc {row}")
            if aid in arcs:
                raise ValueError(f"Duplicate PESP arc id {aid}")
            arcs[aid] = (u, v, ell, up, w)
    elif "instance_csv_path" in cert:
        csv_path = _resolve_sandboxed_pesplib_csv(cert["instance_csv_path"])
        raw_rows = []
        nodes = set()
        for line in csv_path.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = [int(p.strip()) for p in s.split(";")]
            if len(parts) != 6:
                raise ValueError(f"Invalid PESPlib CSV line: {s}")
            aid, orig, targ, ell, up, w = parts
            raw_rows.append((aid, orig, targ, ell, up, w))
            nodes.add(orig)
            nodes.add(targ)
        shift = -1 if (min(nodes) == 1 and max(nodes) == n_events) else 0
        for aid, orig, targ, ell, up, w in raw_rows:
            u, v = orig + shift, targ + shift
            if not (0 <= u < n_events and 0 <= v < n_events and 0 <= ell <= up and w >= 0) or aid in arcs:
                raise ValueError(f"Invalid or duplicate PESPlib CSV arc {(aid, orig, targ, ell, up, w)}")
            arcs[aid] = (u, v, ell, up, w)
    else:
        raise ValueError("pesp_farkas_dual requires either `arcs` or `instance_csv_path`")

    canon_lines = [f"{aid};{u};{v};{ell};{up};{w}" for aid, (u, v, ell, up, w) in sorted(arcs.items())]
    canon_sha = hashlib.sha256("\n".join(canon_lines).encode("utf-8")).hexdigest()
    if "canonical_arcs_sha256" in cert and cert["canonical_arcs_sha256"] != canon_sha:
        raise ValueError(f"PESP canonical_arcs_sha256 mismatch: expected {cert['canonical_arcs_sha256']} != {canon_sha}")
    return n_events, arcs, canon_sha


def _verify_kirchhoff_cycle(n_events: int, arcs: dict, signed_arcs: list, cid: str) -> tuple:
    if not signed_arcs:
        raise ValueError(f"Empty signed_arcs in cycle `{cid}`")
    balance = {}
    ell_sum = 0
    pos_arcs, neg_arcs = [], []
    seen = set()
    for aid_raw, sgn_raw in signed_arcs:
        aid, sgn = _as_bounded_int(aid_raw, "cycle_arc_id"), _as_bounded_int(sgn_raw, "cycle_arc_sign")
        if sgn not in (1, -1) or aid not in arcs or aid in seen:
            raise ValueError(f"Invalid signed arc {(aid, sgn)} in cycle `{cid}`")
        seen.add(aid)
        u, v, ell, _up, _w = arcs[aid]
        if not (0 <= u < n_events and 0 <= v < n_events):
            raise ValueError(f"Vertex out of range in cycle `{cid}`")
        balance[u] = balance.get(u, 0) - sgn
        balance[v] = balance.get(v, 0) + sgn
        ell_sum += sgn * ell
        if sgn == 1:
            pos_arcs.append(aid)
        else:
            neg_arcs.append(aid)
    if any(b != 0 for b in balance.values()):
        raise ValueError(f"Cycle `{cid}` violates Kirchhoff vertex conservation")
    return ell_sum, pos_arcs, neg_arcs


def verify_pesp_farkas_dual(cert: dict) -> dict:
    T = _as_bounded_int(cert["period_T"], "period_T")
    if not (2 <= T <= 100000):
        raise ValueError("period_T must lie in [2, 100000]")
    if len(cert.get("cycle_cuts", [])) > MAX_PESP_CUTS:
        raise ValueError("cycle_cuts count exceeds DoS cap")
    n_events, arcs, canon_sha = _load_pesp_arcs(cert)

    inst_name = cert.get("pesplib_instance")
    if inst_name is not None:
        if inst_name not in OFFICIAL_PESPLIB_2026:
            raise ValueError(f"Unknown official PESPlib instance `{inst_name}`")
        exp_ev, exp_act, _best_p, _best_lb = OFFICIAL_PESPLIB_2026[inst_name]
        exp_sha = OFFICIAL_PESPLIB_SHA256[inst_name]
        if T != 60 or n_events != exp_ev or len(arcs) != exp_act or canon_sha != exp_sha:
            raise ValueError(
                f"PESPlib `{inst_name}` topology/SHA256 mismatch: got (T={T}, V={n_events}, A={len(arcs)}, sha={canon_sha[:16]}), "
                f"expected (T=60, V={exp_ev}, A={exp_act}, sha={exp_sha[:16]})"
            )

    dual_lhs_by_arc = {aid: Fraction(0, 1) for aid in arcs}
    dual_bound = Fraction(0, 1)

    # Modulo-T Nachtigall (1996) change-cycle slack inequalities (Odijk 1996 cycle periodicity):
    for cut in cert.get("cycle_cuts", []):
        lam = q_from(cut["multiplier"])
        if lam < 0:
            raise ValueError("Farkas cycle multiplier must be >= 0")
        ell_sum, pos_arcs, neg_arcs = _verify_kirchhoff_cycle(n_events, arcs, cut["signed_arcs"], str(cut.get("id", "?")))
        alpha = (-ell_sum) % T
        if alpha == 0:
            continue
        c_pos = Fraction(T - alpha, 1)
        c_neg = Fraction(alpha, 1)
        rhs = Fraction(alpha * (T - alpha), 1)
        for aid in pos_arcs:
            dual_lhs_by_arc[aid] += lam * c_pos
        for aid in neg_arcs:
            dual_lhs_by_arc[aid] += lam * c_neg
        dual_bound += lam * rhs

    for aid_str, mu_raw in cert.get("upper_multipliers", {}).items():
        aid = _as_bounded_int(aid_str, "upper_multiplier_arc_id")
        mu = q_from(mu_raw)
        if mu < 0:
            raise ValueError("Upper-bound Farkas multiplier must be >= 0")
        _u, _v, ell, up, _w = arcs[aid]
        dual_lhs_by_arc[aid] -= mu
        dual_bound -= mu * Fraction(up - ell, 1)

    # Optional Complete Zero-Float Chvatal-Gomory / Nemhauser-Wolsey MIR Cut DAG
    if "cg_mir_dag" in cert:
        dag = cert["cg_mir_dag"]
        k_cycles = {}
        for kc in dag.get("kirchhoff_cycles", []):
            kid = str(kc["id"])
            ell_sum, pos_a, neg_a = _verify_kirchhoff_cycle(n_events, arcs, kc["signed_arcs"], kid)
            s_map = {a: 1 for a in pos_a}
            for a in neg_a:
                s_map[a] = -1
            # Cycle equality: sum_a s_a * y_a - T * z_kid == -ell_sum
            k_cycles[kid] = (s_map, Fraction(-ell_sum, 1))

        derived = []
        if len(dag.get("steps", [])) > MAX_PESP_CUTS:
            raise ValueError("cg_mir_dag steps exceed DoS cap")
        for idx, step in enumerate(dag.get("steps", [])):
            c_vec = {}
            d_vec = {}
            beta = Fraction(0, 1)

            for kid, eta_raw in step.get("cycle_eq_weights", {}).items():
                if kid not in k_cycles:
                    raise ValueError(f"Unknown kirchhoff_cycle `{kid}` in DAG step {idx}")
                eta = q_from(eta_raw)
                s_map, rhs_eq = k_cycles[kid]
                for aid, sgn in s_map.items():
                    c_vec[aid] = c_vec.get(aid, Fraction(0, 1)) + eta * sgn
                d_vec[kid] = d_vec.get(kid, Fraction(0, 1)) - eta * Fraction(T, 1)
                beta += eta * rhs_eq

            for aid_str, mu_raw in step.get("upper_bound_weights", {}).items():
                aid = int(aid_str)
                mu = q_from(mu_raw)
                if mu < 0 or aid not in arcs:
                    raise ValueError(f"Invalid upper_bound_weight in DAG step {idx}")
                _u, _v, ell, up, _w = arcs[aid]
                c_vec[aid] = c_vec.get(aid, Fraction(0, 1)) - mu
                beta -= mu * Fraction(up - ell, 1)

            for aid_str, nu_raw in step.get("lower_zero_weights", {}).items():
                aid = int(aid_str)
                nu = q_from(nu_raw)
                if nu < 0 or aid not in arcs:
                    raise ValueError(f"Invalid lower_zero_weight in DAG step {idx}")
                c_vec[aid] = c_vec.get(aid, Fraction(0, 1)) + nu

            for pid_str, lam_raw in step.get("prior_cut_weights", {}).items():
                pid = int(pid_str)
                lam = q_from(lam_raw)
                if lam < 0 or not (0 <= pid < len(derived)):
                    raise ValueError(f"Invalid prior_cut_weight `{pid}` in DAG step {idx}")
                pc, pd, pbeta = derived[pid]
                for aid, val in pc.items():
                    c_vec[aid] = c_vec.get(aid, Fraction(0, 1)) + lam * val
                for kid, val in pd.items():
                    d_vec[kid] = d_vec.get(kid, Fraction(0, 1)) + lam * val
                beta += lam * pbeta

            rule = step.get("rounding", "none")
            if rule in ("mir", "cg"):
                for kid, dval in d_vec.items():
                    if dval.denominator != 1:
                        raise ValueError(f"Non-integer cycle coefficient d[{kid}]={dval} before `{rule}` rounding at step {idx}")
                if rule == "cg":
                    c_vec = {aid: Fraction(_ceil_frac(val), 1) for aid, val in c_vec.items() if _ceil_frac(val) != 0}
                    beta = Fraction(_ceil_frac(beta), 1)
                else:
                    b_fl = _floor_frac(beta)
                    f = beta - Fraction(b_fl, 1)
                    if f > 0:
                        c_vec = {aid: val / f for aid, val in c_vec.items() if val > 0}
                        beta = Fraction(b_fl + 1, 1)
                    else:
                        c_vec = {aid: val for aid, val in c_vec.items() if val > 0}
            elif rule != "none":
                raise ValueError(f"Unknown DAG rounding rule `{rule}`")
            derived.append((c_vec, d_vec, beta))

        if "final_step" in dag:
            f_idx = int(dag["final_step"])
            fc, fd, fbeta = derived[f_idx]
            if any(val != 0 for val in fd.values()):
                raise ValueError(f"Uneliminated integer cycle variable in final DAG step: {fd}")
            for aid, val in fc.items():
                dual_lhs_by_arc[aid] += val
            dual_bound += fbeta

    for aid, (_u, _v, _ell, _up, w) in arcs.items():
        if dual_lhs_by_arc[aid] > Fraction(w, 1):
            raise ValueError(f"Farkas dual infeasibility on arc {aid}: {dual_lhs_by_arc[aid]} > {w}")

    claimed_lb = q_from(cert["claimed_lower_bound"])
    if dual_bound < claimed_lb:
        raise ValueError(f"Certified dual bound {dual_bound} < claimed {claimed_lb}")

    out = {
        "canonical_arcs_sha16": canon_sha[:16],
        "certified_lower_bound": str(dual_bound),
        "primal_slack": None,
        "optimal_closed": False,
    }

    if "primal_potentials" in cert and "primal_durations" in cert:
        pi = [int(x) for x in cert["primal_potentials"]]
        if len(pi) != n_events or any(not (0 <= p < T) for p in pi):
            raise ValueError("Invalid primal_potentials")
        durs = {int(k): int(v) for k, v in cert["primal_durations"].items()}
        total_slack = 0
        for aid, (u, v, ell, up, w) in arcs.items():
            d = durs[aid]
            if not (ell <= d <= up):
                raise ValueError(f"Primal duration {d} outside [{ell}, {up}] on arc {aid}")
            if (pi[v] - pi[u] - d) % T != 0:
                raise ValueError(f"Modulo-{T} tension mismatch on arc {aid}")
            total_slack += w * (d - ell)
        if Fraction(total_slack, 1) < dual_bound:
            raise ValueError("Weak duality violated")
        out["primal_slack"] = total_slack
        out["optimal_closed"] = (Fraction(total_slack, 1) == dual_bound)

    if inst_name is not None:
        _ev, _act, best_p_2026, best_lb_2026 = OFFICIAL_PESPLIB_2026[inst_name]
        out["pesplib_instance"] = inst_name
        out["beats_2026_unverified_lb"] = (dual_bound > Fraction(best_lb_2026, 1))
        out["beats_2026_primal_record"] = (out["primal_slack"] is not None and out["primal_slack"] < best_p_2026)
    return out


def _isqrt_floor(n: int) -> int:
    if n <= 0:
        return 0
    x = 1 << ((n.bit_length() + 1) >> 1)
    while True:
        y = (x + n // x) >> 1
        if y >= x:
            return x
        x = y


BITS_128 = 128
ONE_128 = 1 << BITS_128


def _machin_pi_128() -> tuple:
    s_hi = 1 << (BITS_128 + 16)
    def _atan_inv(m: int, terms: int) -> tuple:
        m2, p, lo_a, hi_a = m * m, s_hi // m, 0, 0
        for k in range(terms):
            d = 2 * k + 1
            if k % 2 == 0:
                lo_a += p // d
                hi_a += (p + d) // d
            else:
                lo_a -= (p + d) // d
                hi_a -= p // d
            p //= m2
        return lo_a - p - 2, hi_a + p + 2
    a5_l, a5_h = _atan_inv(5, 30)
    a239_l, a239_h = _atan_inv(239, 12)
    return ((16 * a5_l - 4 * a239_h) >> 16) - 2, ((16 * a5_h - 4 * a239_l) >> 16) + 2


PI_128_LO, PI_128_HI = _machin_pi_128()


def _isqrt_ceil(n: int) -> int:
    r = _isqrt_floor(n)
    return r if r * r == n else r + 1


def _cexp_disk128(num: int, den: int) -> tuple:
    """SO(2)-invariant 128-bit complex disk (cx, cy, rad) enclosing exp(2*pi*i*num/den).

    Proof of remainder & rounding collar (rad / 2^128):
      1. Octant reduction maps theta_true into [0, pi/4] (< 1), enclosed in [th_lo, th_hi]
         via Machin's alternating atan(1/5), atan(1/239) bounds [PI_128_LO, PI_128_HI].
         Setting th_mid = (th_lo + th_hi) >> 1 gives |theta_true - th_mid/2^128| <= th_rad/2^128
         with th_rad = ((th_hi - th_lo + 1) >> 1) + 1.
      2. At x0 = th_mid/2^128 in [0, pi/4], the alternating Maclaurin series truncated at
         k = 15 has Leibniz remainder <= x0^32/32! <= tc_exact(15) <= tc + 32 ULPs (cos)
         and <= ts + 32 ULPs (sin). Floor truncation of th2 and each of 15 recurrence steps
         drifts term k by <= 2*k ULPs (sum_{k=1..15} 2*k = 240 ULPs).
      3. By 1-Lipschitz continuity of cos and sin and l2 <= l1 in R^2:
         |(cos theta_true - c_val/2^128) + i*(sin theta_true - s_val/2^128)|
           <= (tc + ts + 2 * th_rad + 600) / 2^128.
    """
    num %= den
    if num == 0:
        return ONE_128, 0, 0
    q_quad, rem4 = divmod(4 * num, den)
    swap_sc = (2 * rem4 > den)
    rem_oct = (den - rem4) if swap_sc else rem4
    th_lo = (PI_128_LO * rem_oct) // (2 * den)
    th_hi = (PI_128_HI * rem_oct + 2 * den - 1) // (2 * den)
    th_mid = (th_lo + th_hi) >> 1
    th_rad = ((th_hi - th_lo + 1) >> 1) + 1
    th2 = (th_mid * th_mid) >> BITS_128
    c_val, s_val, tc, ts = ONE_128, th_mid, ONE_128, th_mid
    for k in range(1, 16):
        tc = ((tc * th2) // ((2 * k - 1) * (2 * k))) >> BITS_128
        ts = ((ts * th2) // ((2 * k) * (2 * k + 1))) >> BITS_128
        c_val = (c_val - tc) if (k % 2 == 1) else (c_val + tc)
        s_val = (s_val - ts) if (k % 2 == 1) else (s_val + ts)
    rad = tc + ts + (th_rad << 1) + 600
    if swap_sc:
        c_val, s_val = s_val, c_val
    if q_quad == 0:
        return c_val, s_val, rad
    if q_quad == 1:
        return -s_val, c_val, rad
    if q_quad == 2:
        return -c_val, -s_val, rad
    return s_val, -c_val, rad


def _disk_abs_interval(disk: tuple) -> tuple:
    zx, zy, zr = disk
    m2 = zx * zx + zy * zy
    rf = _isqrt_floor(m2)
    ml = rf - zr
    if ml < 0:
        ml = 0
    mh = (rf if rf * rf == m2 else (rf + 1)) + zr
    return ml, mh


def _cdisk_half_step(acc: tuple, phase_disk: tuple, prev_disk: tuple) -> tuple:
    ax, ay, ar = acc
    wx, wy, wr = phase_disk
    px, py, pr = prev_disk
    rx = (wx * px - wy * py) >> BITS_128
    ry = (wx * py + wy * px) >> BITS_128
    p_l1_ceil = (abs(px) + abs(py) + ONE_128 - 1) >> BITS_128
    rr = pr + wr * p_l1_ceil + 3
    return (ax + rx) >> 1, (ay + ry) >> 1, ((ar + rr + 1) >> 1) + 2


def _euclid_gcd(a: int, b: int) -> int:
    a = -a if a < 0 else a
    b = -b if b < 0 else b
    while b:
        a, b = b, a % b
    return a


def _cexp_top160_disk128(num: int, den: int) -> tuple:
    """Fast 160-bit top-limb SO(2) disk enclosure of exp(2*pi*i*num/den) for arbitrary-precision den.

    When den >= 2^176, shifting both num and den right by sh = bit_length(den) - 168 leaves
    den_top >= 2^167, bounding |num/den - num_top/den_top| <= 2 / 2^167 = 2^-166, which changes
    exp(2*pi*i*theta) by <= 2*pi*2^-166 < 1 ULP of 2^-128 (conservatively collared by +6 ULPs).
    """
    if den < (1 << 176):
        return _cexp_disk128(num, den)
    num %= den
    if num == 0:
        return ONE_128, 0, 0
    sh = den.bit_length() - 168
    cx, cy, cr = _cexp_disk128(num >> sh, den >> sh)
    return cx, cy, cr + 6


def _machin_pi_bits(bits: int) -> tuple:
    guard = 24
    s_hi = 1 << (bits + guard)
    terms5 = (bits + guard) // 4 + 6
    terms239 = (bits + guard) // 15 + 4

    def _atan_inv(m_val: int, terms: int) -> tuple:
        m2, p, lo_a, hi_a = m_val * m_val, s_hi // m_val, 0, 0
        for k in range(terms):
            d = 2 * k + 1
            if k % 2 == 0:
                lo_a += p // d
                hi_a += (p + d) // d
            else:
                lo_a -= (p + d) // d
                hi_a -= p // d
            p //= m2
        return lo_a - p - 2, hi_a + p + 2

    a5_l, a5_h = _atan_inv(5, terms5)
    a239_l, a239_h = _atan_inv(239, terms239)
    return ((16 * a5_l - 4 * a239_h) >> guard) - 2, ((16 * a5_h - 4 * a239_l) >> guard) + 2


def _eval_skew_ray_scaled(q: int, m: int, eta: int, max_back: int, bits: int, r_burn: int) -> list:
    one = 1 << bits
    one_m1 = one - 1
    pi_lo, pi_hi = _machin_pi_bits(bits)
    k_mac = bits // 6 + 14
    ulp_collar = k_mac * (k_mac + 2) * 2 + 128
    top_keep = bits + 40

    def _cexp_scaled(num: int, den: int) -> tuple:
        if den >= (1 << (top_keep + 8)):
            num %= den
            if num == 0:
                return one, 0, 0
            sh = den.bit_length() - top_keep
            cx, cy, cr = _cexp_scaled(num >> sh, den >> sh)
            return cx, cy, cr + 16
        num %= den
        if num == 0:
            return one, 0, 0
        q_quad, rem4 = divmod(4 * num, den)
        swap_sc = (2 * rem4 > den)
        rem_oct = (den - rem4) if swap_sc else rem4
        th_lo = (pi_lo * rem_oct) // (2 * den)
        th_hi = (pi_hi * rem_oct + 2 * den - 1) // (2 * den)
        th_mid = (th_lo + th_hi) >> 1
        th_rad = ((th_hi - th_lo + 1) >> 1) + 1
        th2 = (th_mid * th_mid) >> bits
        c_val, s_val, tc, ts = one, th_mid, one, th_mid
        for k in range(1, k_mac):
            tc = ((tc * th2) // ((2 * k - 1) * (2 * k))) >> bits
            ts = ((ts * th2) // ((2 * k) * (2 * k + 1))) >> bits
            c_val = (c_val - tc) if (k & 1) else (c_val + tc)
            s_val = (s_val - ts) if (k & 1) else (s_val + ts)
        rad = tc + ts + (th_rad << 1) + ulp_collar
        if swap_sc:
            c_val, s_val = s_val, c_val
        if q_quad == 0:
            return c_val, s_val, rad
        if q_quad == 1:
            return -s_val, c_val, rad
        if q_quad == 2:
            return -c_val, -s_val, rad
        return s_val, -c_val, rad

    L = r_burn + max_back + 1
    px_arr = [one] * L
    py_arr = [0] * L
    pr_arr = [0] * L
    qt = 1
    for _t in range(1, m + 1):
        qt *= q
        eta_t = eta % qt
        inv2 = (qt + 1) >> 1
        x = (eta_t * pow(inv2, L - 1, qt)) % qt
        cx_arr = [0] * L
        cy_arr = [0] * L
        cr_arr = [one] * L
        ax, ay, ar = 0, 0, one
        wx, wy, wr = one, 0, 0
        for j in range(L - 1):
            if (j & 31) == 0:
                wx, wy, wr = _cexp_scaled(x, qt)
            else:
                nwx = (wx * wx - wy * wy) >> bits
                nwy = ((wx * wy) << 1) >> bits
                wr = (wr << 1) + ((wr * wr + one_m1) >> bits) + 4
                wx, wy = nwx, nwy
            px, py, pr = px_arr[j], py_arr[j], pr_arr[j]
            rx = (wx * px - wy * py) >> bits
            ry = (wx * py + wy * px) >> bits
            abx = -px if px < 0 else px
            aby = -py if py < 0 else py
            rr = pr + wr * ((abx + aby + one_m1) >> bits) + 3
            ax = (ax + rx) >> 1
            ay = (ay + ry) >> 1
            ar = ((ar + rr + 1) >> 1) + 2
            j1 = j + 1
            cx_arr[j1], cy_arr[j1], cr_arr[j1] = ax, ay, ar
            x <<= 1
            if x >= qt:
                x -= qt
        px_arr, py_arr, pr_arr = cx_arr, cy_arr, cr_arr

    out = []
    for a in range(max_back + 1):
        idx = L - 1 - a
        ml, mh = _disk_abs_interval((px_arr[idx], py_arr[idx], pr_arr[idx]))
        out.append((Fraction(ml, one), Fraction(mh, one)))
    return out


def _negbin_burn_for(m: int, target_bits: int) -> int:
    """Smallest integer j >= 2*m with sum_{i < m} C(j, i) * 2^target_bits <= 2^j (pure int)."""
    def _tail_ok(j_val: int) -> bool:
        c_val = 1
        s_val = 1
        for i in range(1, m):
            c_val = (c_val * (j_val - i + 1)) // i
            s_val += c_val
        return (s_val << target_bits) <= (1 << j_val)

    lo_j, hi_j = 2 * m, 2 * m + 64
    while not _tail_ok(hi_j):
        hi_j <<= 1
    while lo_j < hi_j:
        mid_j = (lo_j + hi_j) >> 1
        if _tail_ok(mid_j):
            hi_j = mid_j
        else:
            lo_j = mid_j + 1
    return lo_j


def _eval_skew_ray_int128(q: int, m: int, eta: int, max_back: int = 0) -> list:
    if q < 3 or q % 2 == 0 or m < 1:
        raise ValueError(f"Invalid skew-ray parameters q={q}, m={m}")
    if m > 50:
        bits_scaled = 2 * m + 128
        burn_scaled = _negbin_burn_for(m, m + 128)
        return _eval_skew_ray_scaled(q, m, eta, max_back, bits=bits_scaled, r_burn=burn_scaled)
    b128 = BITS_128
    one128 = ONE_128
    one_m1 = one128 - 1
    r_burn = 2 * m + 160
    L = r_burn + max_back + 1
    px_arr = [one128] * L
    py_arr = [0] * L
    pr_arr = [0] * L
    qt = 1
    for _t in range(1, m + 1):
        qt *= q
        eta_t = eta % qt
        inv2 = (qt + 1) >> 1
        x = (eta_t * pow(inv2, L - 1, qt)) % qt
        cx_arr = [0] * L
        cy_arr = [0] * L
        cr_arr = [one128] * L
        ax = 0
        ay = 0
        ar = one128
        wx = one128
        wy = 0
        wr = 0
        for j in range(L - 1):
            if (j & 31) == 0:
                wx, wy, wr = _cexp_top160_disk128(x, qt)
            else:
                nwx = (wx * wx - wy * wy) >> b128
                nwy = ((wx * wy) << 1) >> b128
                wr = (wr << 1) + ((wr * wr + one_m1) >> b128) + 4
                wx = nwx
                wy = nwy
            px = px_arr[j]
            py = py_arr[j]
            pr = pr_arr[j]
            rx = (wx * px - wy * py) >> b128
            ry = (wx * py + wy * px) >> b128
            abx = -px if px < 0 else px
            aby = -py if py < 0 else py
            rr = pr + wr * ((abx + aby + one_m1) >> b128) + 3
            ax = (ax + rx) >> 1
            ay = (ay + ry) >> 1
            ar = ((ar + rr + 1) >> 1) + 2
            j1 = j + 1
            cx_arr[j1] = ax
            cy_arr[j1] = ay
            cr_arr[j1] = ar
            x <<= 1
            if x >= qt:
                x -= qt
        px_arr = cx_arr
        py_arr = cy_arr
        pr_arr = cr_arr
    out = []
    for a in range(max_back + 1):
        idx = L - 1 - a
        ml, mh = _disk_abs_interval((px_arr[idx], py_arr[idx], pr_arr[idx]))
        out.append((Fraction(ml, one128), Fraction(mh, one128)))
    return out


def _certify_wedge_int128_from_scratch(q: int, n_max: int, c_seed: int) -> dict:
    """Zero-wrapping SO(2) complex-disk evaluator certifying W_n(q, c_seed) for arbitrary n_max."""
    b128 = BITS_128
    one128 = ONE_128
    one_m1 = one128 - 1
    three_128 = 3 * one128
    r_burn = 2 * n_max + 180
    qn = q ** n_max
    k_ray = (qn - 1).bit_length() + 1
    while k_ray > 0 and c_seed * (1 << k_ray) >= qn:
        k_ray -= 1
    L = r_burn + k_ray + 1
    px_arr = [one128] * L
    py_arr = [0] * L
    pr_arr = [0] * L
    out = {}
    qt = 1
    for t in range(1, n_max + 1):
        qt *= q
        L_t = L - (n_max - t)
        cx_arr = [0] * L_t
        cy_arr = [0] * L_t
        cr_arr = [one128] * L_t
        ax = 0
        ay = 0
        ar = one128

        # Exact small-angle plateau [r_burn, j_plat_hi): c_seed * 2^(r + 136) < qt => |exp(2*pi*i*x/qt) - 1| < 2^-128
        kt = (qt - 1).bit_length() - c_seed.bit_length() - 137
        while kt >= 0 and (c_seed << (kt + 137)) < qt:
            kt += 1
        j_plat_lo = r_burn
        j_plat_hi = (r_burn + kt + 1) if kt >= 0 else r_burn
        if j_plat_hi > L_t - 1:
            j_plat_hi = L_t - 1

        seg1_end = j_plat_lo if j_plat_lo < (L_t - 1) else (L_t - 1)
        x = (c_seed * pow((qt + 1) >> 1, r_burn, qt)) % qt
        wx = one128
        wy = 0
        wr = 0
        for j in range(0, seg1_end):
            if (j & 63) == 0:
                wx, wy, wr = _cexp_top160_disk128(x, qt)
            else:
                nwx = (wx * wx - wy * wy) >> b128
                nwy = ((wx * wy) << 1) >> b128
                wr = (wr << 1) + ((wr * wr + one_m1) >> b128) + 4
                wx = nwx
                wy = nwy
            px = px_arr[j]
            py = py_arr[j]
            pr = pr_arr[j]
            rx = (wx * px - wy * py) >> b128
            ry = (wx * py + wy * px) >> b128
            abx = -px if px < 0 else px
            aby = -py if py < 0 else py
            rr = pr + wr * ((abx + aby + one_m1) >> b128) + 3
            ax = (ax + rx) >> 1
            ay = (ay + ry) >> 1
            ar = ((ar + rr + 1) >> 1) + 2
            j1 = j + 1
            cx_arr[j1] = ax
            cy_arr[j1] = ay
            cr_arr[j1] = ar
            x <<= 1
            if x >= qt:
                x -= qt

        if j_plat_hi > seg1_end:
            for j in range(seg1_end, j_plat_hi):
                px = px_arr[j]
                py = py_arr[j]
                pr = pr_arr[j]
                abx = -px if px < 0 else px
                aby = -py if py < 0 else py
                p_l1 = 3 if (abx + aby <= three_128) else ((abx + aby + one_m1) >> b128)
                ax = (ax + px) >> 1
                ay = (ay + py) >> 1
                ar = ((ar + pr + p_l1 + 4) >> 1) + 2
                j1 = j + 1
                cx_arr[j1] = ax
                cy_arr[j1] = ay
                cr_arr[j1] = ar
            x = (c_seed << (j_plat_hi - r_burn)) % qt

        for idx_tail, j in enumerate(range(j_plat_hi, L_t - 1)):
            if (idx_tail & 63) == 0:
                wx, wy, wr = _cexp_top160_disk128(x, qt)
            else:
                nwx = (wx * wx - wy * wy) >> b128
                nwy = ((wx * wy) << 1) >> b128
                wr = (wr << 1) + ((wr * wr + one_m1) >> b128) + 4
                wx = nwx
                wy = nwy
            px = px_arr[j]
            py = py_arr[j]
            pr = pr_arr[j]
            rx = (wx * px - wy * py) >> b128
            ry = (wx * py + wy * px) >> b128
            abx = -px if px < 0 else px
            aby = -py if py < 0 else py
            rr = pr + wr * ((abx + aby + one_m1) >> b128) + 3
            ax = (ax + rx) >> 1
            ay = (ay + ry) >> 1
            ar = ((ar + rr + 1) >> 1) + 2
            j1 = j + 1
            cx_arr[j1] = ax
            cy_arr[j1] = ay
            cr_arr[j1] = ar
            x <<= 1
            if x >= qt:
                x -= qt

        px_arr = cx_arr
        py_arr = cy_arr
        pr_arr = cr_arr
        if t >= n_max - 1:
            w_lo = w_hi = 0
            r = 0
            while c_seed * (1 << r) < qt:
                idx = r_burn + r
                ml, mh = _disk_abs_interval((px_arr[idx], py_arr[idx], pr_arr[idx]))
                if ml > w_lo:
                    w_lo = ml
                if mh > w_hi:
                    w_hi = mh
                r += 1
            out[t] = (Fraction(w_lo, one128), Fraction(w_hi, one128))
    return out


_Q3_FULL_RING_CACHE = {}


def clear_q3_ring_cache() -> None:
    """Clear memoized Base-3 128-bit complex-disk rings (for cold-start benchmarking & testing)."""
    _Q3_FULL_RING_CACHE.clear()


def _build_q3_full_disk_ring_int128(m_max: int) -> tuple:
    """Build exact 128-bit complex-disk ring (rx, ry, rr) at depth m_max and mh rings for 1 <= t <= m_max.

    Exploits 64-step phase doubling and Euler's primitive-root half-period 2^(3^(t-1)) == -1 (mod 3^t),
    giving v_t(3^t - x) == conj(v_t(x)) identically with zero loss of 128-bit enclosure rigor.
    """
    if m_max in _Q3_FULL_RING_CACHE:
        return _Q3_FULL_RING_CACHE[m_max]
    b128 = BITS_128
    one128 = ONE_128
    one_m1 = one128 - 1
    prev_x = [one128]
    prev_y = [0]
    prev_r = [0]
    rings_mh = {}
    qt = 1
    for t in range(1, m_max + 1):
        q_old = qt
        qt *= 3
        curr_x = [0] * qt
        curr_y = [0] * qt
        curr_r = [one128] * qt
        for eta in range(q_old):
            i3 = 3 * eta
            curr_x[i3] = prev_x[eta]
            curr_y[i3] = prev_y[eta]
            curr_r[i3] = prev_r[eta]
        burn = 96
        x = 1
        ax = 0
        ay = 0
        ar = one128
        wx = one128
        wy = 0
        wr = 0
        for step in range(burn + q_old):
            if (step & 63) == 0:
                wx, wy, wr = _cexp_disk128(x, qt)
            else:
                nwx = (wx * wx - wy * wy) >> b128
                nwy = ((wx * wy) << 1) >> b128
                wr = (wr << 1) + ((wr * wr + one_m1) >> b128) + 4
                wx = nwx
                wy = nwy
            sub = x % q_old
            px = prev_x[sub]
            py = prev_y[sub]
            pr = prev_r[sub]
            rx = (wx * px - wy * py) >> b128
            ry = (wx * py + wy * px) >> b128
            abx = -px if px < 0 else px
            aby = -py if py < 0 else py
            rr = pr + wr * ((abx + aby + one_m1) >> b128) + 3
            ax = (ax + rx) >> 1
            ay = (ay + ry) >> 1
            ar = ((ar + rr + 1) >> 1) + 2
            nx = x << 1
            if nx >= qt:
                nx -= qt
            if step >= burn:
                cn = qt - nx
                curr_x[nx] = ax
                curr_y[nx] = ay
                curr_r[nx] = ar
                curr_x[cn] = ax
                curr_y[cn] = -ay
                curr_r[cn] = ar
            x = nx
        mh_arr = [0] * qt
        half_qt = qt >> 1
        for xi in range(1, half_qt + 1):
            if xi % 3 != 0:
                cx_i, cy_i = curr_x[xi], curr_y[xi]; mh_val = _isqrt_ceil(cx_i * cx_i + cy_i * cy_i) + curr_r[xi]
                mh_arr[xi] = mh_val
                mh_arr[qt - xi] = mh_val
        rings_mh[t] = mh_arr
        prev_x = curr_x
        prev_y = curr_y
        prev_r = curr_r
    res = (rings_mh, prev_x, prev_y, prev_r)
    if m_max in (11, 12):
        _Q3_FULL_RING_CACHE[m_max] = res
    return res


def _build_q3_rings_mh_int128(m_max: int) -> dict:
    return _build_q3_full_disk_ring_int128(m_max)[0]


def _build_q3_rings_hi_int128(m_max: int) -> dict:
    rings_mh = _build_q3_rings_mh_int128(m_max)
    return {t: {xi: Fraction(arr[xi], ONE_128) for xi in range(1, len(arr)) if xi % 3 != 0} for t, arr in rings_mh.items()}


def _propagate_q3_markov_ring_ub_int128(mh_m0: list, m0: int, steps_d: int) -> list:
    """Exact 128-bit integer 1-step Markov ceiling propagation on (Z/3^m0 Z)^x across d = n - m0 levels.

    Proof of unconditional soundness:
      Let W_k(eta) := max_{xi == eta (mod 3^m0)} |v_{m0 + k}(xi)| * 2^128.
      From v_t(2*xi) = (v_t(xi) + exp(2*pi*i*xi/3^t) * v_{t-1}(xi mod 3^{t-1})) / 2 and triangle inequality,
      W_{k+1}(2*eta mod 3^m0) <= (W_{k+1}(eta) + W_k(eta)) / 2 for every unit eta in (Z/3^m0 Z)^x.
      Because 2 is a primitive root mod 3^m0 with half-period H = 3^{m0-1} (2^H == -1 mod 3^m0) and
      W_k(3^m0 - eta) == W_k(eta), initializing acc = ONE_128 >= W_{k+1}(2^{H - burn}) and iterating
      ceiling integer halving acc = (acc + u_prev + 1) >> 1 around the contiguous half-orbit preserves
      acc >= W_{k+1} at every step unconditionally, tightening the initial ceiling by 2^-140 < 2^-128.
    """
    if steps_d < 0:
        raise ValueError(f"Markov propagation steps_d={steps_d} must be >= 0")
    qm = 3 ** m0
    if steps_d == 0:
        return list(mh_m0)
    H = qm // 3
    orb_x = [0] * H
    orb_u = [0] * H
    x = 1
    for s in range(H):
        orb_x[s] = x
        orb_u[s] = mh_m0[x]
        x <<= 1
        if x >= qm:
            x -= qm
    burn = 140 if H >= 140 else H
    one128 = ONE_128
    for _ in range(steps_d):
        acc = one128
        for val in orb_u[H - burn :]:
            acc = (acc + val + 1) >> 1
        new_orb = [0] * H
        for idx, val in enumerate(orb_u):
            new_orb[idx] = acc
            acc = (acc + val + 1) >> 1
        orb_u = new_orb
    out = [0] * qm
    for x_val, u_val in zip(orb_x, orb_u):
        out[x_val] = u_val
        out[qm - x_val] = u_val
    return out


def _eval_skew_ray_from_q3_ring_int128(
    m0: int, rx0: list, ry0: list, rr0: list, m: int, eta: int, min_back: int = 0, max_back: int = 0
) -> list:
    """Exact 128-bit skew-ray evaluator for q=3 seeded directly from the certified depth-m0 complex-disk ring.

    Returns [(ml, mh), ...] in raw 2^128 integer units for backward steps a in [min_back .. max_back].
    Because cx_arr[0]=0, cy_arr[0]=0, cr_arr[0]=ONE_128 encloses |v_t| <= 1 unconditionally at j=0,
    every r_burn >= 1 yields a 100% rigorous interval enclosure; r_burn = 3*(m - m0) + 88 keeps the
    multi-stage binomial burn-in radius below 10^-22.
    """
    if m <= m0:
        raw = _eval_skew_ray_int128(3, m, eta, max_back)
        return [((raw[a][0] * ONE_128).numerator, (raw[a][1] * ONE_128).numerator) for a in range(min_back, max_back + 1)]
    b128 = BITS_128
    one128 = ONE_128
    one_m1 = one128 - 1
    dm = m - m0
    r_burn = (3 * dm + 88) if (min_back == 0 and max_back == 0) else (3 * dm + 68)
    L = r_burn + max_back + 1
    qm0 = 3 ** m0
    inv2_0 = (qm0 + 1) >> 1
    z = (eta * pow(inv2_0, L - 1, qm0)) % qm0
    px_arr = [0] * L
    py_arr = [0] * L
    pr_arr = [0] * L
    for j in range(L):
        px_arr[j] = rx0[z]
        py_arr[j] = ry0[z]
        pr_arr[j] = rr0[z]
        z <<= 1
        if z >= qm0:
            z -= qm0

    qt = qm0
    for _t in range(m0 + 1, m + 1):
        qt *= 3
        eta_t = eta % qt
        inv2 = (qt + 1) >> 1
        x = (eta_t * pow(inv2, L - 1, qt)) % qt
        cx_arr = [0] * L
        cy_arr = [0] * L
        cr_arr = [one128] * L
        ax = 0
        ay = 0
        ar = one128
        wx = one128
        wy = 0
        wr = 0
        for j in range(L - 1):
            if (j & 63) == 0:
                wx, wy, wr = _cexp_top160_disk128(x, qt)
            else:
                nwx = (wx * wx - wy * wy) >> b128
                nwy = ((wx * wy) << 1) >> b128
                wr = (wr << 1) + ((wr * wr + one_m1) >> b128) + 4
                wx = nwx
                wy = nwy
            px = px_arr[j]
            py = py_arr[j]
            pr = pr_arr[j]
            rx = (wx * px - wy * py) >> b128
            ry = (wx * py + wy * px) >> b128
            abx = -px if px < 0 else px
            aby = -py if py < 0 else py
            rr = pr + wr * ((abx + aby + one_m1) >> b128) + 3
            ax = (ax + rx) >> 1
            ay = (ay + ry) >> 1
            ar = ((ar + rr + 1) >> 1) + 2
            j1 = j + 1
            cx_arr[j1] = ax
            cy_arr[j1] = ay
            cr_arr[j1] = ar
            x <<= 1
            if x >= qt:
                x -= qt
        px_arr = cx_arr
        py_arr = cy_arr
        pr_arr = cr_arr

    span = max_back - min_back + 1
    out = [None] * span
    base_idx = L - 1 - min_back
    if min_back == 0 and max_back == 0:
        ml, mh = _disk_abs_interval((px_arr[base_idx], py_arr[base_idx], pr_arr[base_idx]))
        return [(ml, mh)]
    for k in range(span):
        idx = base_idx - k
        zx = px_arr[idx]
        zy = py_arr[idx]
        out[k] = (0, _isqrt_ceil(zx * zx + zy * zy) + pr_arr[idx])
    return out



def _sparse_orbit_tier_prune_q3_int128(
    m_prev: int,
    parent_store: tuple,
    cand_half_etas: list,
    n_target: int,
    hi_num: int,
    hi_den: int,
    keep_disks_for_next_tier: bool = False,
) -> tuple:
    """Zero-float 128-bit Sparse Bytearray Merged-Orbit Chain Pruner at depth m = m_prev + 1 (q = 3).

    Coalesces backward halving windows [eta * 2^-amax .. eta * 2^-d] across all surviving candidates
    on the canonical half-orbit (Z/3^m Z)^x / {+1, -1} using an early-exit remaining-depth bytearray,
    evaluates each contiguous orbit chain once from unit_disk (0, 0, ONE_128), and applies ceiling-scaled
    64-bit Negative-Binomial bounds (w64 * mh64 / 2^128 + tail128 / 2^128 >= exact NegBin upper bound).
    """
    b128 = BITS_128
    one128 = ONE_128
    one_m1 = one128 - 1
    m = m_prev + 1
    qm_prev = 3 ** m_prev
    qm = qm_prev * 3
    half_qm = qm >> 1
    half_prev = qm_prev >> 1

    d = n_target - m
    if d <= 0:
        raise ValueError("Sparse orbit tier m must satisfy m < n")
    amax = 2 * d + 40 + 8 * _isqrt_floor(d)
    r_burn = 60
    span_len = (amax - d) + r_burn

    comb = 1
    ws64 = []
    mass_num = 0
    for a in range(d, amax + 1):
        if a > d:
            comb = comb * (a - 1) // (a - d)
        mass_num += comb << (amax - a)
        ws64.append(((comb << 64) + (1 << a) - 1) >> a)
    tail_num = (1 << amax) - mass_num
    tail128 = ((tail_num << 128) + (1 << amax) - 1) >> amax

    inv2 = (qm + 1) >> 1
    pow_inv2_d = pow(inv2, d, qm)
    n_cands = len(cand_half_etas)
    cand_z_newest = [0] * n_cands

    need_bm = bytearray(half_qm + 1)
    touched = []
    t_app = touched.append
    for idx_e, eta in enumerate(cand_half_etas):
        z_new = (eta * pow_inv2_d) % qm
        cand_z_newest[idx_e] = z_new
        cur = z_new
        rem = span_len + 1
        while rem > 0:
            c_cur = cur if cur <= half_qm else (qm - cur)
            prev_rem = need_bm[c_cur]
            if prev_rem >= rem:
                break
            if prev_rem == 0:
                t_app(c_cur)
            need_bm[c_cur] = rem if rem < 255 else 255
            cur = (cur >> 1) if ((cur & 1) == 0) else ((cur + qm) >> 1)
            rem -= 1

    chain_starts = []
    cs_app = chain_starts.append
    for c in touched:
        p_can = (c >> 1) if ((c & 1) == 0) else ((qm - c) >> 1)
        if need_bm[p_can] == 0:
            cs_app(c)

    is_dense_parent = (len(parent_store) == 3)
    if is_dense_parent:
        rx_p, ry_p, rr_p = parent_store
    else:
        p_idx_map, sx_p, sy_p, sr_p = parent_store

    # Soundness defaults: a position that no chain evaluates must read as the trivial enclosure |v| <= 1,
    # never as 0. When the needed windows cover the whole half-orbit (small m_prev, or dense candidates)
    # the cycle has no chain start, nothing below is evaluated, and every candidate must then SURVIVE.
    ceil64_unit = ((2 * one128) >> 64) + 1
    mh64_arr = [ceil64_unit] * (half_qm + 1)
    if keep_disks_for_next_tier:
        slot_map = [0] * (half_qm + 1)
        sx_cur = [0]
        sy_cur = [0]
        sr_cur = [one128]  # slot 0 == "no stored disk" == unit disk (0, 0, ONE_128) for child-tier lookups
        sx_app, sy_app, sr_app = sx_cur.append, sy_cur.append, sr_cur.append
    else:
        slot_map = sx_cur = sy_cur = sr_cur = None

    if touched and not chain_starts:
        # Whole half-orbit needed: no chain start, nothing evaluated, every candidate keeps the bound >= 1 > c_hi.
        child_store = (slot_map, sx_cur, sy_cur, sr_cur) if keep_disks_for_next_tier else None
        return list(cand_half_etas), child_store

    for c_start in chain_starts:
        ax = 0
        ay = 0
        ar = one128
        mh64_arr[c_start] = ceil64_unit
        if keep_disks_for_next_tier:
            slot_map[c_start] = len(sx_cur)
            sx_app(0)
            sy_app(0)
            sr_app(one128)
        cur_c = c_start
        step_cnt = 0
        wx = one128
        wy = 0
        wr = 0
        while True:
            z2 = cur_c << 1
            flip = z2 > half_qm
            nxt_c = (qm - z2) if flip else z2
            if need_bm[nxt_c] == 0 or nxt_c == c_start:
                break
            if (step_cnt & 63) == 0:
                wx, wy, wr = _cexp_top160_disk128(cur_c, qm)
            sub = cur_c % qm_prev
            if is_dense_parent:
                px, py, pr = rx_p[sub], ry_p[sub], rr_p[sub]
            else:
                if sub <= half_prev:
                    pslot = p_idx_map[sub]
                    px, py, pr = sx_p[pslot], sy_p[pslot], sr_p[pslot]
                else:
                    pslot = p_idx_map[qm_prev - sub]
                    px, py, pr = sx_p[pslot], -sy_p[pslot], sr_p[pslot]
            rx = (wx * px - wy * py) >> b128
            ry = (wx * py + wy * px) >> b128
            abx = -px if px < 0 else px
            aby = -py if py < 0 else py
            rr = pr + wr * ((abx + aby + one_m1) >> b128) + 3
            ax = (ax + rx) >> 1
            ay = (ay + ry) >> 1
            ar = ((ar + rr + 1) >> 1) + 2
            if flip:
                ay = -ay
            mh64_arr[nxt_c] = ((_isqrt_ceil(ax * ax + ay * ay) + ar) >> 64) + 1
            if keep_disks_for_next_tier:
                slot_map[nxt_c] = len(sx_cur)
                sx_app(ax)
                sy_app(ay)
                sr_app(ar)
            nwx = (wx * wx - wy * wy) >> b128
            nwy = ((wx * wy) << 1) >> b128
            wr = (wr << 1) + ((wr * wr + one_m1) >> b128) + 4
            wx = nwx
            wy = -nwy if flip else nwy
            cur_c = nxt_c
            step_cnt += 1

    surv = []
    hi_thresh = hi_num << b128
    for idx_e, eta in enumerate(cand_half_etas):
        cur = cand_z_newest[idx_e]
        tot128 = tail128
        for w64 in ws64:
            c_cur = cur if cur <= half_qm else (qm - cur)
            tot128 += w64 * mh64_arr[c_cur]
            cur = (cur >> 1) if ((cur & 1) == 0) else ((cur + qm) >> 1)
        if tot128 * hi_den > hi_thresh:
            surv.append(eta)

    if keep_disks_for_next_tier and surv:
        extra_need = bytearray(half_qm + 1)
        extra_touched = []
        pow_inv2_dm1 = pow(inv2, max(0, d - 3), qm)
        for eta in surv:
            cur = (eta * pow_inv2_dm1) % qm
            for _ in range(5):
                c_cur = cur if cur <= half_qm else (qm - cur)
                if slot_map[c_cur] == 0 and extra_need[c_cur] == 0:
                    extra_need[c_cur] = 1
                    extra_touched.append(c_cur)
                cur = (cur >> 1) if ((cur & 1) == 0) else ((cur + qm) >> 1)
        for c in extra_touched:
            p_can = (c >> 1) if ((c & 1) == 0) else ((qm - c) >> 1)
            if slot_map[p_can] != 0:
                ps = slot_map[p_can]
                ax, ay, ar = sx_cur[ps], sy_cur[ps], sr_cur[ps]
                cur_c = p_can
                step_cnt = 0
                wx, wy, wr = one128, 0, 0
                while True:
                    z2 = cur_c << 1
                    flip = z2 > half_qm
                    nxt_c = (qm - z2) if flip else z2
                    if slot_map[nxt_c] != 0 or extra_need[nxt_c] == 0:
                        break
                    if (step_cnt & 63) == 0:
                        wx, wy, wr = _cexp_top160_disk128(cur_c, qm)
                    sub = cur_c % qm_prev
                    if is_dense_parent:
                        px, py, pr = rx_p[sub], ry_p[sub], rr_p[sub]
                    else:
                        if sub <= half_prev:
                            pslot = p_idx_map[sub]
                            px, py, pr = sx_p[pslot], sy_p[pslot], sr_p[pslot]
                        else:
                            pslot = p_idx_map[qm_prev - sub]
                            px, py, pr = sx_p[pslot], -sy_p[pslot], sr_p[pslot]
                    rx = (wx * px - wy * py) >> b128
                    ry = (wx * py + wy * px) >> b128
                    abx = -px if px < 0 else px
                    aby = -py if py < 0 else py
                    rr = pr + wr * ((abx + aby + one_m1) >> b128) + 3
                    ax = (ax + rx) >> 1
                    ay = (ay + ry) >> 1
                    ar = ((ar + rr + 1) >> 1) + 2
                    if flip:
                        ay = -ay
                    slot_map[nxt_c] = len(sx_cur)
                    sx_app(ax)
                    sy_app(ay)
                    sr_app(ar)
                    nwx = (wx * wx - wy * wy) >> b128
                    nwy = ((wx * wy) << 1) >> b128
                    wr = (wr << 1) + ((wr * wr + one_m1) >> b128) + 4
                    wx = nwx
                    wy = -nwy if flip else nwy
                    cur_c = nxt_c
                    step_cnt += 1

    child_store = (slot_map, sx_cur, sy_cur, sr_cur) if keep_disks_for_next_tier else None
    return surv, child_store



def _eval_1step_ray_from_sparse_store_int128(
    m_front: int, sparse_store: tuple, eta: int, min_back: int, max_back: int
) -> list:
    """1-stage 128-bit skew-ray slice at depth m = m_front + 1 seeded from frontier_sparse_store (fallback None if outside cone)."""
    slot_map, sx_p, sy_p, sr_p = sparse_store
    qm_prev = 3 ** m_front
    half_prev = qm_prev >> 1
    qm = qm_prev * 3
    r_burn = 54
    L = r_burn + max_back + 1
    inv2_p = (qm_prev + 1) >> 1
    z = (eta * pow(inv2_p, L - 1, qm_prev)) % qm_prev
    px_arr = [0] * L
    py_arr = [0] * L
    pr_arr = [0] * L
    for j in range(L):
        if z <= half_prev:
            ps = slot_map[z]
            if ps == 0:
                return None
            px_arr[j] = sx_p[ps]
            py_arr[j] = sy_p[ps]
            pr_arr[j] = sr_p[ps]
        else:
            ps = slot_map[qm_prev - z]
            if ps == 0:
                return None
            px_arr[j] = sx_p[ps]
            py_arr[j] = -sy_p[ps]
            pr_arr[j] = sr_p[ps]
        z <<= 1
        if z >= qm_prev:
            z -= qm_prev

    b128 = BITS_128
    one128 = ONE_128
    one_m1 = one128 - 1
    inv2 = (qm + 1) >> 1
    x = ((eta % qm) * pow(inv2, L - 1, qm)) % qm
    cx_arr = [0] * L
    cy_arr = [0] * L
    cr_arr = [one128] * L
    ax = 0
    ay = 0
    ar = one128
    wx = one128
    wy = 0
    wr = 0
    for j in range(L - 1):
        if (j & 63) == 0:
            wx, wy, wr = _cexp_top160_disk128(x, qm)
        else:
            nwx = (wx * wx - wy * wy) >> b128
            nwy = ((wx * wy) << 1) >> b128
            wr = (wr << 1) + ((wr * wr + one_m1) >> b128) + 4
            wx = nwx
            wy = nwy
        px = px_arr[j]
        py = py_arr[j]
        pr = pr_arr[j]
        rx = (wx * px - wy * py) >> b128
        ry = (wx * py + wy * px) >> b128
        abx = -px if px < 0 else px
        aby = -py if py < 0 else py
        rr = pr + wr * ((abx + aby + one_m1) >> b128) + 3
        ax = (ax + rx) >> 1
        ay = (ay + ry) >> 1
        ar = ((ar + rr + 1) >> 1) + 2
        j1 = j + 1
        cx_arr[j1] = ax
        cy_arr[j1] = ay
        cr_arr[j1] = ar
        x <<= 1
        if x >= qm:
            x -= qm

    span = max_back - min_back + 1
    out = [None] * span
    base_idx = L - 1 - min_back
    for k in range(span):
        idx = base_idx - k
        zx = cx_arr[idx]
        zy = cy_arr[idx]
        out[k] = (0, _isqrt_ceil(zx * zx + zy * zy) + cr_arr[idx])
    return out


def _certify_q3_exhaustive_small(n_max: int = 5) -> dict:
    prev_ring = {0: (ONE_128, 0, 0)}
    out = {}
    qt = 1
    unit_disk = (0, 0, ONE_128)
    for t in range(1, n_max + 1):
        q_old = qt
        qt *= 3
        curr_ring = {3 * eta: disk for eta, disk in prev_ring.items()}
        phi = 2 * q_old
        burn = 90
        x = 1
        acc = unit_disk
        for step in range(burn + phi):
            acc = _cdisk_half_step(acc, _cexp_disk128(x, qt), prev_ring[x % q_old])
            nx = x << 1
            if nx >= qt:
                nx -= qt
            if step >= burn:
                curr_ring[nx] = acc
            x = nx
        best_lo = best_hi = 0
        for xi in range(1, qt):
            if xi % 3 == 0:
                continue
            ml, mh = _disk_abs_interval(curr_ring[xi])
            if ml > best_lo:
                best_lo = ml
            if mh > best_hi:
                best_hi = mh
        out[t] = (Fraction(best_lo, ONE_128), Fraction(best_hi, ONE_128))
        prev_ring = curr_ring
    return out


def _verify_prefix_partition_and_negbin(gcert: dict) -> dict:
    """Verify a declarative Negative-Binomial (and optional 1-step Markov base-ring) global M_n(2, q) cover."""
    q = _as_bounded_int(gcert["q"], "q")
    n = _as_bounded_int(gcert["n"], "n")
    if not (3 <= q <= MAX_WEDGE_Q and q % 2 == 1 and 2 <= n <= MAX_PREFIX_N):
        raise ValueError(f"Global prefix cert parameters (q={q}, n={n}) outside [3..{MAX_WEDGE_Q}, 2..{MAX_PREFIX_N}]")
    if len(gcert["pruned_prefixes"]) + len(gcert["surviving_leaves"]) > MAX_PREFIX_NODES:
        raise ValueError("Prefix tree node count exceeds DoS cap")
    c_lo, c_hi = q_from(gcert["enclosure"][0]), q_from(gcert["enclosure"][1])
    # Two-tier relative + absolute anti-vacuity collar: blocks 2-prefix vacuous covers at every depth n -> inf
    rel_tol = Fraction(1, 1000000000) if n > 51 else Fraction(1, 50000000)
    if (
        not (Fraction(0, 1) < c_lo <= c_hi < Fraction(1, 1))
        or (c_hi - c_lo) > Fraction(1, 1000000000)
        or (c_hi - c_lo) > c_lo * rel_tol
    ):
        raise ValueError(
            f"Invalid or loose global M_n enclosure [{c_lo}, {c_hi}] "
            f"(require c_hi < 1, abs width <= 10^-9, and rel width <= {rel_tol})"
        )

    markov_m0 = _as_bounded_int(gcert.get("markov_base_ring_m0", 0), "markov_base_ring_m0")
    sparse_tiers = _as_bounded_int(gcert.get("sparse_orbit_tiers", 0), "sparse_orbit_tiers")
    if markov_m0 != 0:
        if q != 3 or not (1 <= markov_m0 <= MAX_MARKOV_RING_M0 and 0 <= sparse_tiers <= MAX_SPARSE_ORBIT_TIERS):
            raise ValueError(f"Invalid markov_base_ring_m0={markov_m0}, sparse_orbit_tiers={sparse_tiers}")
        if markov_m0 + sparse_tiers >= n or markov_m0 + sparse_tiers > 16:
            raise ValueError(f"Tier frontier m0+sparse_tiers={markov_m0 + sparse_tiers} exceeds bounds for n={n}")
    elif sparse_tiers != 0:
        raise ValueError("sparse_orbit_tiers requires markov_base_ring_m0 > 0")

    prefixes = [(int(row[0]), int(row[1])) for row in gcert["pruned_prefixes"]]
    leaves = [int(x) for x in gcert["surviving_leaves"]]

    # 1. Optional 128-bit 1-step Markov base-ring + Sparse Orbit Tiers + exact digit-trie Haar completeness
    trie = {}
    LEAF_MARK = -1
    qn = q ** n
    hi_num = c_hi.numerator
    hi_den = c_hi.denominator
    ram_frontier_m = markov_m0 + sparse_tiers

    if markov_m0 > 0:
        q3_rings_mh, rx0, ry0, rr0 = _build_q3_full_disk_ring_int128(markov_m0)
        qm0 = 3 ** markov_m0
        ub_m0 = _propagate_q3_markov_ring_ub_int128(q3_rings_mh[markov_m0], markov_m0, n - markov_m0)
        hi_scaled = hi_num << BITS_128
        cur_half_surv = [e0 for e0 in range(1, qm0 // 2 + 1) if (e0 % 3 != 0) and (ub_m0[e0] * hi_den > hi_scaled)]
        measure = Fraction(2 * (qm0 // 3) - 2 * len(cur_half_surv), qm0)
        cur_store = (rx0, ry0, rr0)
        m_cur = markov_m0
        for idx_t in range(sparse_tiers):
            qm_p = 3 ** m_cur
            qm_n = qm_p * 3
            half_n = qm_n >> 1
            cands = sorted(
                (e_p + c * qm_p) if (e_p + c * qm_p) <= half_n else (qm_n - (e_p + c * qm_p))
                for e_p in cur_half_surv
                for c in (0, 1, 2)
            )
            nxt_surv, nxt_store = _sparse_orbit_tier_prune_q3_int128(
                m_cur, cur_store, cands, n, hi_num, hi_den, keep_disks_for_next_tier=(idx_t + 1 < sparse_tiers)
            )
            measure += Fraction(2 * (len(cands) - len(nxt_surv)), qm_n)
            cur_half_surv = nxt_surv
            cur_store = nxt_store
            m_cur += 1
            # A tier that kept no disk leaves only unit disks to its children: later tiers cannot prune at all,
            # so the frontier is exactly 3^tiers_left times larger. Each unpruned class needs >= 1 listed cylinder.
            tiers_left = sparse_tiers - idx_t - 1
            blind_store = nxt_store is not None and len(nxt_store[1]) == 1
            if blind_store and 2 * len(cur_half_surv) * (3 ** tiers_left) > MAX_PREFIX_NODES:
                raise ValueError(
                    f"Sparse orbit tier at depth {m_cur} could evaluate nothing: {2 * len(cur_half_surv) * (3 ** tiers_left)} "
                    f"residue classes stay unpruned, more than the {MAX_PREFIX_NODES}-node cap can cover"
                )
        if 2 * len(cur_half_surv) > MAX_PREFIX_NODES:
            raise ValueError(
                f"Markov ring + sparse tiers leave {2 * len(cur_half_surv)} residue classes unpruned at depth {m_cur}: "
                f"more than the {MAX_PREFIX_NODES}-node cap can cover"
            )
        frontier_sparse_store = None
        cur_store = None
        qm_front = 3 ** ram_frontier_m
        surviving_base = set()
        for e_f in cur_half_surv:
            surviving_base.add(e_f)
            surviving_base.add(qm_front - e_f)
        qm0 = qm_front
        ring_seed_m0 = markov_m0
    else:
        frontier_sparse_store = None
        surviving_base = None
        qm0 = 0
        measure = Fraction(0, 1)
        if q == 3:
            ring_seed_m0 = min(11, max(1, n - 1))
            q3_rings_mh, rx0, ry0, rr0 = _build_q3_full_disk_ring_int128(ring_seed_m0)
        else:
            ring_seed_m0 = 0
            q3_rings_mh, rx0, ry0, rr0 = {}, [], [], []
        frontier_sparse_store = None

    def _insert_cylinder(val: int, depth: int):
        if not (1 <= depth <= n):
            raise ValueError(f"Invalid cylinder depth {depth}")
        q_d = q ** depth
        if not (1 <= val < q_d) or (val % q == 0):
            raise ValueError(f"Invalid unit residue ({val} mod {q}^{depth})")
        if surviving_base is not None:
            if depth <= ram_frontier_m or (val % qm0) not in surviving_base:
                raise ValueError(f"Cylinder ({val}, {depth}) overlaps Markov-pruned base ring m0={markov_m0}")
        node = trie
        tmp = val
        for step in range(depth):
            if LEAF_MARK in node:
                raise ValueError(f"Overlapping prefix cover at ({val}, {depth})")
            dig = tmp % q
            tmp //= q
            if step == depth - 1:
                if dig in node:
                    raise ValueError(f"Duplicate or ancestor overlap in prefix cover at ({val}, {depth})")
                node[dig] = {LEAF_MARK: True}
            else:
                node = node.setdefault(dig, {})

    for eta, m in prefixes:
        if m >= n:
            raise ValueError(f"Pruned prefix depth {m} must be < n={n}")
        _insert_cylinder(eta, m)
        measure += Fraction(1, q ** m)

    for xi in leaves:
        _insert_cylinder(xi, n)
        measure += Fraction(1, qn)

    if measure != Fraction(q - 1, q):
        raise ValueError(f"Incomplete prefix partition of (Z/{q}^{n}Z)^x: covered measure {measure} != {(q-1)}/{q}")

    # 2. Exact Negative-Binomial upper bounds (seeded from certified q=3 disk ring when m > ring_seed_m0)
    nb_cache = {}
    checked_canon = set()

    for eta, m in prefixes:
        qm = q ** m
        eta_can = eta if (eta << 1) < qm else (qm - eta)
        key = (m, eta_can)
        if key in checked_canon:
            continue
        if m not in nb_cache:
            d = n - m
            amax = (2 * d + 40 + 8 * _isqrt_floor(d)) if (q == 3 and m > ring_seed_m0) else (4 * d + 48)
            comb = 1
            ws = []
            mass_num = 0
            for a in range(d, amax + 1):
                if a > d:
                    comb = comb * (a - 1) // (a - d)
                w_sc = comb << (amax - a)
                ws.append(w_sc)
                mass_num += w_sc
            tail_num = (1 << amax) - mass_num
            nb_cache[m] = (d, amax, ws, tail_num)
        d, amax, ws, tail_num = nb_cache[m]
        if q == 3 and m in q3_rings_mh:
            ring_mh = q3_rings_mh[m]
            inv2 = (qm + 1) >> 1
            z = (eta_can * pow(inv2, d, qm)) % qm
            tot_num = 0
            for w_sc in ws:
                tot_num += w_sc * ring_mh[z]
                z = (z * inv2) % qm
            ub = Fraction(tot_num + (tail_num << BITS_128), 1 << (amax + BITS_128))
        elif q == 3 and ring_seed_m0 > 0 and m > ring_seed_m0:
            ray_slice = None
            if frontier_sparse_store is not None and m == ram_frontier_m + 1:
                ray_slice = _eval_1step_ray_from_sparse_store_int128(ram_frontier_m, frontier_sparse_store, eta_can, d, amax)
            if ray_slice is None:
                ray_slice = _eval_skew_ray_from_q3_ring_int128(ring_seed_m0, rx0, ry0, rr0, m, eta_can, d, amax)
            tot_num = 0
            for w_sc, (_ml_unused, mh_val) in zip(ws, ray_slice):
                tot_num += w_sc * mh_val
            ub = Fraction(tot_num + (tail_num << BITS_128), 1 << (amax + BITS_128))
        else:
            ray = _eval_skew_ray_int128(q, m, eta_can, amax)
            tot_num = 0
            for idx_a, w_sc in enumerate(ws):
                tot_num += w_sc * ((ray[d + idx_a][1] * ONE_128).numerator)
            ub = Fraction(tot_num + (tail_num << BITS_128), 1 << (amax + BITS_128))
        if ub > c_hi:
            raise ValueError(f"Pruned prefix ({eta} mod {q}^{m}) bound {ub} exceeds claimed upper bound {c_hi}")
        checked_canon.add(key)

    # 3. Verify every surviving leaf (up to exact conjugation |v_n(q^n - xi)| == |v_n(xi)|) and lower-bound witness
    checked_leaves = set()
    for xi in leaves:
        xi_can = xi if (xi << 1) < qn else (qn - xi)
        if xi_can in checked_leaves:
            continue
        if q == 3 and ring_seed_m0 > 0 and n > ring_seed_m0:
            _ml_l, mh_l = _eval_skew_ray_from_q3_ring_int128(ring_seed_m0, rx0, ry0, rr0, n, xi_can, 0, 0)[0]
            l_hi = Fraction(mh_l, ONE_128)
        else:
            _l_lo, l_hi = _eval_skew_ray_int128(q, n, xi_can, 0)[0]
        if l_hi > c_hi:
            raise ValueError(f"Surviving leaf xi={xi} upper enclosure {l_hi} exceeds claimed {c_hi}")
        checked_leaves.add(xi_can)

    w_xi = int(gcert["witness_xi"])
    if not (1 <= w_xi < qn) or (w_xi % q == 0):
        raise ValueError(f"Invalid witness_xi={w_xi}")
    if q == 3 and ring_seed_m0 > 0 and n > ring_seed_m0:
        w_xi_can = w_xi if (w_xi << 1) < qn else (qn - w_xi)
        w_ml, w_mh = _eval_skew_ray_from_q3_ring_int128(ring_seed_m0, rx0, ry0, rr0, n, w_xi_can, 0, 0)[0]
        w_lo, w_hi = Fraction(w_ml, ONE_128), Fraction(w_mh, ONE_128)
    elif n <= 51:
        w_lo, w_hi = _eval_skew_ray_int128(q, n, w_xi, 0)[0]
    else:
        w_lo, w_hi = _eval_skew_ray_scaled(
            q, n, w_xi, 0, bits=2 * n + 128, r_burn=_negbin_burn_for(n, n + 128)
        )[0]
    if not (c_lo <= w_lo and w_hi <= c_hi):
        raise ValueError(f"Witness xi={w_xi} interval [{w_lo}, {w_hi}] not enclosed in [{c_lo}, {c_hi}]")
    out_info = {"q": q, "n": n, "prefixes": len(prefixes), "leaves": len(leaves)}
    if markov_m0 > 0:
        out_info["markov_m0"] = markov_m0
        if sparse_tiers > 0:
            out_info["sparse_orbit_tiers"] = sparse_tiers
    return out_info

def verify_syracuse_wedge_rational(cert: dict) -> dict:
    a_num = int(cert["q3_n1_cyclotomic"]["a"])
    b_num = int(cert["q3_n1_cyclotomic"]["b"])
    denom = int(cert["q3_n1_cyclotomic"]["den"])
    if (a_num, b_num, denom) != (-1, 1, 3):
        raise ValueError("Cyclotomic witness for v_1(1) in Q(zeta_3) does not solve doubling fixed-point")
    norm_sq = Fraction(a_num * a_num - a_num * b_num + b_num * b_num, denom * denom)
    if norm_sq != q_from(cert["q3_n1_M1_squared"]):
        raise ValueError(f"M_1^2 mismatch: {norm_sq}")

    if "q3_exhaustive_enclosures" in cert:
        req_lvls = [_as_bounded_int(k, "q3_lvl") for k in cert["q3_exhaustive_enclosures"]]
        if any(not (1 <= lv <= MAX_SYRACUSE_EXHAUSTIVE_N) for lv in req_lvls):
            raise ValueError(f"Exhaustive Base-3 level outside [1, {MAX_SYRACUSE_EXHAUSTIVE_N}] (use global_prefix_certificates for larger n)")
        true_q3 = _certify_q3_exhaustive_small(max(req_lvls))
        for lvl_str, pair in cert["q3_exhaustive_enclosures"].items():
            lvl = int(lvl_str)
            c_lo, c_hi = q_from(pair[0]), q_from(pair[1])
            t_lo, t_hi = true_q3[lvl]
            if not (Fraction(0, 1) < c_lo <= t_lo and t_hi <= c_hi and (c_hi - c_lo) <= Fraction(1, 1000000000)):
                raise ValueError(f"Forged or loose Base-3 Syracuse enclosure at n={lvl}: caller={[c_lo, c_hi]} vs true={[t_lo, t_hi]}")

    central_checked = 0
    for cv in cert.get("central_value_enclosures", []):
        cq, cm, cxi = _as_bounded_int(cv["q"], "q"), _as_bounded_int(cv["m"], "m"), _as_bounded_int(cv["xi"], "xi")
        if not (3 <= cq <= MAX_WEDGE_Q and cq % 2 == 1 and 1 <= cm <= MAX_CENTRAL_M):
            raise ValueError(f"central_value_enclosures (q={cq}, m={cm}) outside DoS bounds")
        if not (1 <= cxi < cq ** cm) or (cxi % cq == 0):
            raise ValueError(f"Invalid central/ray frequency xi={cxi} mod {cq}^{cm}")
        c_lo, c_hi = q_from(cv["enclosure"][0]), q_from(cv["enclosure"][1])
        t_lo, t_hi = _eval_skew_ray_scaled(
            cq, cm, cxi, 0, bits=2 * cm + 128, r_burn=_negbin_burn_for(cm, cm + 128)
        )[0]
        rel_tol = Fraction(1, 1000000000) if cm > 51 else Fraction(1, 50000000)
        if not (
            Fraction(0, 1) < c_lo <= t_lo
            and t_hi <= c_hi
            and (c_hi - c_lo) <= Fraction(1, 1000000000)
            and (c_hi - c_lo) <= c_lo * rel_tol
        ):
            raise ValueError(f"Forged or vacuous central/ray enclosure at (q={cq}, m={cm}, xi={cxi})")
        central_checked += 1

    global_trees = [_verify_prefix_partition_and_negbin(gc) for gc in cert.get("global_prefix_certificates", [])]

    crossovers_verified = []
    for item in cert["certified_crossovers"]:
        q = _as_bounded_int(item["q"], "q")
        n_star = _as_bounded_int(item["n_star"], "n_star")
        c_rival = _as_bounded_int(item.get("c_rival", 1), "c_rival")
        if not (3 <= q <= MAX_WEDGE_Q and q % 2 == 1 and 2 <= n_star <= MAX_WEDGE_N_STAR):
            raise ValueError(f"Crossover (q={q}, n_*={n_star}) outside [3..{MAX_WEDGE_Q} odd, 2..{MAX_WEDGE_N_STAR}]")
        if not (1 <= c_rival < 4 * q and c_rival % 2 == 1 and _euclid_gcd(c_rival, q) == 1 and c_rival != (q - 2)):
            raise ValueError(f"Invalid rival seed c_rival={c_rival} for base q={q} (require odd unit != q-2 in [1, 4q))")
        rev_prev = item.get("prev_seed_rival", item.get("prev_seed1"))
        rev_curr = item.get("curr_seed_rival", item.get("curr_seed1"))
        if rev_prev is None or rev_curr is None:
            raise ValueError(f"Missing prev_seed1/prev_seed_rival or curr_seed1/curr_seed_rival on q={q}")
        lo1_prev, hi1_prev = q_from(rev_prev[0]), q_from(rev_prev[1])
        lot_prev, hit_prev = q_from(item["prev_seed_top"][0]), q_from(item["prev_seed_top"][1])
        lo1_curr, hi1_curr = q_from(rev_curr[0]), q_from(rev_curr[1])
        lot_curr, hit_curr = q_from(item["curr_seed_top"][0]), q_from(item["curr_seed_top"][1])
        if not (lo1_prev <= hi1_prev and lot_prev <= hit_prev and lo1_curr <= hi1_curr and lot_curr <= hit_curr):
            raise ValueError(f"Inverted interval on q={q}")
        if not (hi1_prev < lot_prev):
            raise ValueError(f"At n={n_star-1} for q={q}, rival seed {c_rival} upper bound not strictly below q-2 lower bound")
        if not (lo1_curr > hit_curr):
            raise ValueError(f"At n_*={n_star} for q={q}, rival seed {c_rival} lower bound not strictly above q-2 upper bound")

        # Always recomputed from scratch. No certificate field can switch this off: `allow_unverified_intervals_never`
        # used to, with any truthy value, and is now ignored.
        true_r = _certify_wedge_int128_from_scratch(q, n_star, c_rival)
        true_t = _certify_wedge_int128_from_scratch(q, n_star, q - 2)
        for (c_lo, c_hi), (t_lo, t_hi), tag in [
            ((lo1_prev, hi1_prev), true_r[n_star - 1], f"q={q},n={n_star-1},c={c_rival}"),
            ((lot_prev, hit_prev), true_t[n_star - 1], f"q={q},n={n_star-1},c={q-2}"),
            ((lo1_curr, hi1_curr), true_r[n_star], f"q={q},n={n_star},c={c_rival}"),
            ((lot_curr, hit_curr), true_t[n_star], f"q={q},n={n_star},c={q-2}"),
        ]:
            if not (c_lo <= t_lo and t_hi <= c_hi):
                raise ValueError(f"FORGED_INTERVAL on {tag}: caller [{c_lo}, {c_hi}] does not enclose operator [{t_lo}, {t_hi}]")
        if not (true_r[n_star - 1][1] < true_t[n_star - 1][0] and true_r[n_star][0] > true_t[n_star][1]):
            raise ValueError(f"Operator crossover verification failed at q={q}, n_*={n_star}, c_rival={c_rival}")
        crossovers_verified.append((q, n_star))

    return {
        "q3_M1_sq": str(norm_sq),
        "q3_exhaustive_checked": len(cert.get("q3_exhaustive_enclosures", {})),
        "central_checked": central_checked,
        "global_prefix_trees": len(global_trees),
        "crossovers": crossovers_verified,
    }


def _gram_dist2(v: list, G: list) -> Fraction:
    v0, v1, v2 = v[0], v[1], v[2]
    acc = G[0][0] * v0 * v0 + G[1][1] * v1 * v1 + G[2][2] * v2 * v2
    g01, g02, g12 = G[0][1], G[0][2], G[1][2]
    if g01:
        acc += (g01 + g01) * v0 * v1
    if g02:
        acc += (g02 + g02) * v0 * v2
    if g12:
        acc += (g12 + g12) * v1 * v2
    return acc


def _isqrt_ceil_frac(q: Fraction) -> int:
    if q <= Fraction(0, 1):
        return 0
    prod = q.numerator * q.denominator
    r = _isqrt_floor(prod)
    root_ceil = r if (r * r == prod) else (r + 1)
    return (root_ceil + q.denominator - 1) // q.denominator


def _validate_gram_and_spans(
    G: list, pts: list, cutoff_d2: Fraction, min_span: int = 1, max_span: int = 12
) -> tuple:
    """Verify exact rational 3x3 Gram matrix symmetry + Sylvester positive-definiteness,
    and return symmetric metric-adaptive Cauchy-Schwarz periodic cell spans `(sx, sy, sz)`
    guaranteeing no lattice image within `cutoff_d2` can be missed along `x`, `y`, or `z`.
    """
    if len(G) != 3 or any(len(row) != 3 for row in G):
        raise ValueError("gram_matrix must be 3x3")
    if G[0][1] != G[1][0] or G[0][2] != G[2][0] or G[1][2] != G[2][1]:
        raise ValueError("gram_matrix must be symmetric")
    if not pts:
        raise ValueError("Empty crystal site list")

    cof00 = G[1][1] * G[2][2] - G[1][2] * G[2][1]
    cof11 = G[0][0] * G[2][2] - G[0][2] * G[2][0]
    cof22 = G[0][0] * G[1][1] - G[0][1] * G[1][0]
    det3 = (
        G[0][0] * cof00
        - G[0][1] * (G[1][0] * G[2][2] - G[1][2] * G[2][0])
        + G[0][2] * (G[1][0] * G[2][1] - G[1][1] * G[2][0])
    )
    if G[0][0] <= Fraction(0, 1) or cof22 <= Fraction(0, 1) or det3 <= Fraction(0, 1):
        raise ValueError("gram_matrix must be strictly positive-definite")

    cofs = (cof00, cof11, cof22)
    spans = []
    for a in range(3):
        p_min = min(pt[a] for pt in pts)
        p_max = max(pt[a] for pt in pts)
        coord_span = _ceil_frac(p_max - p_min)
        rad_span = _isqrt_ceil_frac((cofs[a] * cutoff_d2) / det3)
        sp_a = rad_span + coord_span
        if sp_a < min_span:
            sp_a = min_span
        if sp_a > max_span:
            raise ValueError(f"Periodic lattice cell span {sp_a} on axis {a} exceeds DoS cap {max_span}")
        spans.append(sp_a)
    return spans[0], spans[1], spans[2]


def _parse_crystal_sites_and_species(cryst: dict) -> tuple:
    """Parse `sites` (`[[x, y, z], ...]` or `[[species, x, y, z], ...]`) and optional `species` list."""
    raw_sites = cryst["sites"]
    if not raw_sites:
        raise ValueError("Empty crystal site list")
    has_explicit_sp = "species" in cryst and cryst["species"] is not None
    inline_sp = []
    pts = []
    mode = None
    for row in raw_sites:
        if not isinstance(row, list) or len(row) not in (3, 4):
            raise ValueError("Each crystal site must be `[x, y, z]` or `[species, x, y, z]`")
        if len(row) == 4:
            if has_explicit_sp or mode == 3:
                raise ValueError("Cannot mix 4-element `[species, x, y, z]` sites with 3-element sites or `species` list")
            mode = 4
            sp_raw = row[0]
            if not isinstance(sp_raw, str) or not (1 <= len(sp_raw.strip()) <= 32):
                raise ValueError(f"Invalid site species label: {sp_raw!r}")
            inline_sp.append(sp_raw.strip())
            pts.append([q_from(row[1]), q_from(row[2]), q_from(row[3])])
        else:
            if mode == 4:
                raise ValueError("Cannot mix 4-element `[species, x, y, z]` sites with 3-element sites")
            mode = 3
            pts.append([q_from(row[0]), q_from(row[1]), q_from(row[2])])

    red_pts = []
    seen_mod1 = set()
    for pt in pts:
        rpt = [c - Fraction(c.numerator // c.denominator, 1) for c in pt]
        t_rpt = tuple(rpt)
        if t_rpt in seen_mod1:
            raise ValueError(f"Duplicate or lattice-equivalent periodic crystal site modulo Z^3: {rpt}")
        seen_mod1.add(t_rpt)
        red_pts.append(rpt)

    if has_explicit_sp:
        sp_list_raw = cryst["species"]
        if not isinstance(sp_list_raw, list) or len(sp_list_raw) != len(red_pts):
            raise ValueError("Crystal `species` list must match `sites` length")
        sp_out = []
        for sp_raw in sp_list_raw:
            if not isinstance(sp_raw, str) or not (1 <= len(sp_raw.strip()) <= 32):
                raise ValueError(f"Invalid site species label: {sp_raw!r}")
            sp_out.append(sp_raw.strip())
        return red_pts, sp_out
    if mode == 4:
        return red_pts, inline_sp
    return red_pts, None


def _lcm_int(a: int, b: int) -> int:
    g = a
    x = b
    while x:
        g, x = x, g % x
    return (a // g) * b


def _scale_gram_and_pts_int(G: list, pts: list) -> tuple:
    """Clear rational denominators of `G` (by `dg`) and `pts` (by `dp`) into exact integers
    so `v^T G v == d2_int / (dg * dp^2)` with zero inner-loop `Fraction` allocations.
    """
    dg = 1
    for a in range(3):
        for b in range(3):
            dg = _lcm_int(dg, G[a][b].denominator)
    dp = 1
    for pt in pts:
        for a in range(3):
            dp = _lcm_int(dp, pt[a].denominator)
    m00 = int(G[0][0] * dg)
    m11 = int(G[1][1] * dg)
    m22 = int(G[2][2] * dg)
    m01_2 = 2 * int(G[0][1] * dg)
    m02_2 = 2 * int(G[0][2] * dg)
    m12_2 = 2 * int(G[1][2] * dg)
    p_int = [(int(pt[0] * dp), int(pt[1] * dp), int(pt[2] * dp)) for pt in pts]
    scale_den = dg * dp * dp
    return (m00, m11, m22, m01_2, m02_2, m12_2), p_int, dp, scale_den


def _min_nn_dist2(G: list, pts: list) -> Fraction:
    if not pts:
        raise ValueError("Empty crystal site list")
    ub_d2 = min(G[0][0], G[1][1], G[2][2])
    sx, sy, sz = _validate_gram_and_spans(G, pts, ub_d2)
    (m00, m11, m22, m01_2, m02_2, m12_2), p_int, dp, scale_den = _scale_gram_and_pts_int(G, pts)
    best_int = None
    n = len(p_int)
    for i in range(n):
        pi0, pi1, pi2 = p_int[i]
        for j in range(i + 1, n):
            v0, v1, v2 = p_int[j][0] - pi0, p_int[j][1] - pi1, p_int[j][2] - pi2
            d2i = m00 * v0 * v0 + m11 * v1 * v1 + m22 * v2 * v2 + m01_2 * v0 * v1 + m02_2 * v0 * v2 + m12_2 * v1 * v2
            if d2i <= 0:
                raise ValueError("Degenerate zero/negative interatomic distance in crystal")
            if best_int is None or d2i < best_int:
                best_int = d2i
    for dx in range(-sx, sx + 1):
        ox = dx * dp
        for dy in range(-sy, sy + 1):
            oy = dy * dp
            for dz in range(-sz, sz + 1):
                if dx < 0 or (dx == 0 and dy < 0) or (dx == 0 and dy == 0 and dz <= 0):
                    continue
                oz = dz * dp
                for i in range(n):
                    pi0, pi1, pi2 = p_int[i][0] - ox, p_int[i][1] - oy, p_int[i][2] - oz
                    for j in range(n):
                        v0, v1, v2 = p_int[j][0] - pi0, p_int[j][1] - pi1, p_int[j][2] - pi2
                        d2i = m00 * v0 * v0 + m11 * v1 * v1 + m22 * v2 * v2 + m01_2 * v0 * v1 + m02_2 * v0 * v2 + m12_2 * v1 * v2
                        if d2i <= 0:
                            raise ValueError("Degenerate zero/negative interatomic distance in crystal")
                        if best_int is None or d2i < best_int:
                            best_int = d2i
    if best_int is None:
        raise ValueError("Empty crystal site list")
    return Fraction(best_int, scale_den)


def _crystal_radial_and_wl(
    cryst: dict, cutoff_d2: Fraction, wl_rounds: int, cell_span: int = 2, wl_trace: list = None, *, wl_palette: dict
) -> tuple:
    """Intensive per-site radial-shell histogram and 1-WL colour histogram of one periodic crystal.

    1-WL colours are exact integer ids drawn from `wl_palette` (no hashing), so the WL histograms of two
    crystals are comparable only when both calls were handed the SAME dict. Give every compared pair of
    crystals one fresh `{}` of its own; the argument is required so that this cannot be left to a default.
    """
    G = [[q_from(x) for x in row] for row in cryst["gram_matrix"]]
    pts, species = _parse_crystal_sites_and_species(cryst)
    sx, sy, sz = _validate_gram_and_spans(G, pts, cutoff_d2, min_span=1)
    (m00, m11, m22, m01_2, m02_2, m12_2), p_int, dp, scale_den = _scale_gram_and_pts_int(G, pts)
    cut_int = (cutoff_d2.numerator * scale_den) // cutoff_d2.denominator
    frac_cache = {}

    n = len(pts)
    adj = [[] for _ in range(n)]
    dlists = [[] for _ in range(n)]
    for i in range(n):
        pi0, pi1, pi2 = p_int[i]
        for j in range(i + 1, n):
            v0, v1, v2 = p_int[j][0] - pi0, p_int[j][1] - pi1, p_int[j][2] - pi2
            d2i = m00 * v0 * v0 + m11 * v1 * v1 + m22 * v2 * v2 + m01_2 * v0 * v1 + m02_2 * v0 * v2 + m12_2 * v1 * v2
            if d2i <= cut_int:
                d2 = frac_cache.get(d2i)
                if d2 is None:
                    d2 = Fraction(d2i, scale_den)
                    frac_cache[d2i] = d2
                dlists[i].append(d2 if species is None else (species[j], d2))
                dlists[j].append(d2 if species is None else (species[i], d2))
                adj[i].append((j, d2))
                adj[j].append((i, d2))

    for dx in range(-sx, sx + 1):
        ox = dx * dp
        for dy in range(-sy, sy + 1):
            oy = dy * dp
            for dz in range(-sz, sz + 1):
                if dx < 0 or (dx == 0 and dy < 0) or (dx == 0 and dy == 0 and dz <= 0):
                    continue
                oz = dz * dp
                for i in range(n):
                    pi0, pi1, pi2 = p_int[i][0] - ox, p_int[i][1] - oy, p_int[i][2] - oz
                    for j in range(n):
                        v0, v1, v2 = p_int[j][0] - pi0, p_int[j][1] - pi1, p_int[j][2] - pi2
                        d2i = m00 * v0 * v0 + m11 * v1 * v1 + m22 * v2 * v2 + m01_2 * v0 * v1 + m02_2 * v0 * v2 + m12_2 * v1 * v2
                        if d2i <= cut_int:
                            d2 = frac_cache.get(d2i)
                            if d2 is None:
                                d2 = Fraction(d2i, scale_den)
                                frac_cache[d2i] = d2
                            dlists[i].append(d2 if species is None else (species[j], d2))
                            dlists[j].append(d2 if species is None else (species[i], d2))
                            adj[i].append((j, d2))
                            adj[j].append((i, d2))

    radial_shells = []
    for i in range(n):
        shell_sig = tuple(sorted(Counter(dlists[i]).items()))
        radial_shells.append(shell_sig if species is None else (species[i], shell_sig))

    radial_hist = Counter(radial_shells)
    radial_intensive = {k: Fraction(cnt, n) for k, cnt in radial_hist.items()}

    # Exact colour refinement. The palette gives one integer id to each distinct key it is shown: ("init", species)
    # before round 1, then (own colour, multiset of (neighbour colour, distance)). Two sites, in either crystal that
    # shares the palette, carry the same id exactly when their keys are equal, and an id determines the id it refined.
    # Distances enter as reduced (numerator, denominator), which does not depend on how a cell was scaled.
    colors = [wl_palette.setdefault(("init", None if species is None else species[i]), len(wl_palette)) for i in range(n)]
    if wl_trace is not None:
        wl_trace.append(len(set(colors)))  # class count before round 1, then after every round
    for _ in range(wl_rounds):
        next_colors = []
        for i in range(n):
            sig = tuple(sorted(Counter((colors[j], d2.numerator, d2.denominator) for j, d2 in adj[i]).items()))
            next_colors.append(wl_palette.setdefault((colors[i], sig), len(wl_palette)))
        colors = next_colors
        if wl_trace is not None:
            wl_trace.append(len(set(colors)))
    wl_hist = Counter(colors)
    wl_intensive = {k: Fraction(cnt, n) for k, cnt in wl_hist.items()}
    return radial_intensive, wl_intensive, G, pts


def _check_loewenstein_homoatomic_gram(
    G: list, pts: list, species: list, forb_species: set, lo_d2: Fraction, hi_d2: Fraction, pair_id: str
) -> None:
    sx, sy, sz = _validate_gram_and_spans(G, pts, hi_d2, min_span=1)
    (m00, m11, m22, m01_2, m02_2, m12_2), p_int, dp, scale_den = _scale_gram_and_pts_int(G, pts)
    lo_num, lo_den = lo_d2.numerator, lo_d2.denominator
    hi_num, hi_den = hi_d2.numerator, hi_d2.denominator
    forb_idx = [i for i, sp in enumerate(species) if sp in forb_species]
    for pos_a, i in enumerate(forb_idx):
        sp_i = species[i]
        pi0, pi1, pi2 = p_int[i]
        for j in forb_idx[pos_a + 1 :]:
            if species[j] != sp_i:
                continue
            v0, v1, v2 = p_int[j][0] - pi0, p_int[j][1] - pi1, p_int[j][2] - pi2
            d2i = m00 * v0 * v0 + m11 * v1 * v1 + m22 * v2 * v2 + m01_2 * v0 * v1 + m02_2 * v0 * v2 + m12_2 * v1 * v2
            if lo_num * scale_den <= d2i * lo_den and d2i * hi_den <= hi_num * scale_den:
                raise ValueError(f"Loewenstein homoatomic `{sp_i}-{sp_i}` violation on `{pair_id}` at d^2={Fraction(d2i, scale_den)}")
    for dx in range(-sx, sx + 1):
        ox = dx * dp
        for dy in range(-sy, sy + 1):
            oy = dy * dp
            for dz in range(-sz, sz + 1):
                if dx < 0 or (dx == 0 and dy < 0) or (dx == 0 and dy == 0 and dz <= 0):
                    continue
                oz = dz * dp
                for i in forb_idx:
                    sp_i = species[i]
                    pi0, pi1, pi2 = p_int[i][0] - ox, p_int[i][1] - oy, p_int[i][2] - oz
                    for j in forb_idx:
                        if species[j] != sp_i:
                            continue
                        v0, v1, v2 = p_int[j][0] - pi0, p_int[j][1] - pi1, p_int[j][2] - pi2
                        d2i = m00 * v0 * v0 + m11 * v1 * v1 + m22 * v2 * v2 + m01_2 * v0 * v1 + m02_2 * v0 * v2 + m12_2 * v1 * v2
                        if lo_num * scale_den <= d2i * lo_den and d2i * hi_den <= hi_num * scale_den:
                            raise ValueError(f"Loewenstein homoatomic `{sp_i}-{sp_i}` violation on `{pair_id}` at d^2={Fraction(d2i, scale_den)}")


def _universal_cover_nb_loops_per_site(
    G: list, pts: list, bond_d2: Fraction, loop_len: int, species: list = None, bond_species: list = None
):
    if loop_len < 3 or loop_len > 16:
        raise ValueError("nb_loop_per_site `loop_len` must lie in [3, 16]")
    allowed_sp = None
    hetero_pair = None
    if bond_species is not None:
        if species is None:
            raise ValueError("nb_loop_per_site `bond_species` requires per-site `species` labels")
        if not isinstance(bond_species, list) or not (1 <= len(bond_species) <= 16):
            raise ValueError("nb_loop_per_site `bond_species` must be a non-empty list of species labels")
        vocab = set(species)
        for s in bond_species:
            if not isinstance(s, str) or s not in vocab:
                raise ValueError(f"nb_loop_per_site `bond_species` label {s!r} absent from crystal species")
        allowed_sp = set(bond_species)
        if len(bond_species) == 2 and bond_species[0] != bond_species[1]:
            hetero_pair = {(bond_species[0], bond_species[1]), (bond_species[1], bond_species[0])}
    sx, sy, sz = _validate_gram_and_spans(G, pts, bond_d2, min_span=1)
    n = len(pts)
    nbrs = [[] for _ in range(n)]
    for i in range(n):
        if allowed_sp is not None and species[i] not in allowed_sp:
            continue
        for dx in range(-sx, sx + 1):
            for dy in range(-sy, sy + 1):
                for dz in range(-sz, sz + 1):
                    for j in range(n):
                        if allowed_sp is not None and species[j] not in allowed_sp:
                            continue
                        if hetero_pair is not None and (species[i], species[j]) not in hetero_pair:
                            continue
                        if i == j and dx == 0 and dy == 0 and dz == 0:
                            continue
                        v = [pts[j][0] + dx - pts[i][0], pts[j][1] + dy - pts[i][1], pts[j][2] + dz - pts[i][2]]
                        if _gram_dist2(v, G) == bond_d2:
                            nbrs[i].append((j, dx, dy, dz))
    if species is None and loop_len % 2 == 0:
        half = loop_len // 2
        tot = 0
        for i0 in range(n):
            dp = {}
            for e_idx, (j, dx, dy, dz) in enumerate(nbrs[i0]):
                dp[(e_idx, j, dx, dy, dz, i0, -dx, -dy, -dz)] = 1
            for _ in range(2, half + 1):
                ndp = {}
                for (e0, u, x, y, z, pu, pdx, pdy, pdz), c in dp.items():
                    for (w, dx, dy, dz) in nbrs[u]:
                        if w == pu and dx == pdx and dy == pdy and dz == pdz:
                            continue
                        k = (e0, w, x + dx, y + dy, z + dz, u, -dx, -dy, -dz)
                        ndp[k] = ndp.get(k, 0) + c
                dp = ndp
            by_end = {}
            for (e0, u, x, y, z, pu, pdx, pdy, pdz), c in dp.items():
                by_end.setdefault((u, x, y, z), []).append((e0, pu, pdx, pdy, pdz, c))
            for lst in by_end.values():
                for e1, pu1, pdx1, pdy1, pdz1, c1 in lst:
                    for e2, pu2, pdx2, pdy2, pdz2, c2 in lst:
                        if e1 != e2 and not (pu1 == pu2 and pdx1 == pdx2 and pdy1 == pdy2 and pdz1 == pdz2):
                            tot += c1 * c2
        return Fraction(tot, n)

    # General species-aware (or odd-length) rooted universal-cover non-backtracking loop profile
    motif_counts = Counter()
    for i0 in range(n):
        sp0 = "0" if species is None else species[i0]
        frontier = {}
        for j, dx, dy, dz in nbrs[i0]:
            sp_j = "0" if species is None else species[j]
            key = (j, dx, dy, dz, i0, -dx, -dy, -dz, dx, dy, dz, (sp0, sp_j))
            frontier[key] = frontier.get(key, 0) + 1
        for step in range(2, loop_len + 1):
            nxt = {}
            for (u, x, y, z, pu, pdx, pdy, pdz, fx, fy, fz, seq), c in frontier.items():
                for w, dx, dy, dz in nbrs[u]:
                    if w == pu and dx == pdx and dy == pdy and dz == pdz:
                        continue
                    nx, ny, nz = x + dx, y + dy, z + dz
                    if step == loop_len:
                        if w == i0 and nx == 0 and ny == 0 and nz == 0:
                            # Ensure tail step does not reverse initial outgoing step
                            if not (u == i0 and -dx == fx and -dy == fy and -dz == fz):
                                motif_counts[seq] += c
                    else:
                        sp_w = "0" if species is None else species[w]
                        nk = (w, nx, ny, nz, u, -dx, -dy, -dz, fx, fy, fz, seq + (sp_w,))
                        nxt[nk] = nxt.get(nk, 0) + c
            frontier = nxt
    if species is None:
        return Fraction(sum(motif_counts.values()), n)
    return {seq: Fraction(cnt, n) for seq, cnt in motif_counts.items()}


def _check_and_tally_white_dozen(
    item_id: str,
    horizon_ratio_sq: Fraction,
    dnn_phys_A2: Fraction,
    rc_phys_A2: Fraction,
    raw_family: str,
    local_tally: Counter,
) -> str:
    if horizon_ratio_sq < Fraction(121, 25):
        raise ValueError(
            f"White Dozen horizon ratio too shallow on `{item_id}`: "
            f"(R_c/d_NN)^2 = {horizon_ratio_sq} < 121/25 (require R_c/d_NN >= 11/5)"
        )
    if not (Fraction(169, 100) <= dnn_phys_A2 <= Fraction(256, 25)):
        raise ValueError(
            f"Unphysical nearest-neighbor bond scale on `{item_id}`: "
            f"d_NN^2 = {dnn_phys_A2} A^2 outside [1.30^2, 3.20^2] A^2"
        )
    if rc_phys_A2 < Fraction(36, 1):
        raise ValueError(f"White Dozen physical cutoff R_c^2 = {rc_phys_A2} A^2 < 36 A^2 (6.0 A)")
    fam = str(raw_family).strip().lower()
    if not fam:
        raise ValueError(f"White Dozen pair `{item_id}` missing `topology_family`")
    local_tally[fam] += 1
    if local_tally[fam] > 3:
        raise ValueError(f"White Dozen diversity cap exceeded: >3 pairs in topology_family `{fam}`")
    return fam


def verify_blind_crystal_pair(cert: dict, topology_tally: Counter = None) -> dict:
    verified_pairs = []
    local_tally = topology_tally if topology_tally is not None else Counter()
    for pair in cert["pairs"]:
        blind_d2 = q_from(pair["blind_cutoff_d2"])
        wl_rounds = _as_bounded_int(pair.get("wl_rounds", 3), "wl_rounds")
        if not (Fraction(0, 1) < blind_d2 <= Fraction(500, 1) and 0 <= wl_rounds <= MAX_WL_ROUNDS):
            raise ValueError("blind_crystal_pair cutoff or wl_rounds outside DoS bounds")
        if len(pair["crystal_a"]["sites"]) > MAX_CRYSTAL_SITES or len(pair["crystal_b"]["sites"]) > MAX_CRYSTAL_SITES:
            raise ValueError("Crystal site count exceeds DoS cap")
        require_wl = _as_json_bool(pair.get("require_wl_blind", True), f"`require_wl_blind` on pair `{pair['id']}`")
        require_fixed_point = _as_json_bool(
            pair.get("require_wl_fixed_point", False), f"`require_wl_fixed_point` on pair `{pair['id']}`"
        )

        _pts_a_chk, sp_a = _parse_crystal_sites_and_species(pair["crystal_a"])
        _pts_b_chk, sp_b = _parse_crystal_sites_and_species(pair["crystal_b"])
        if (sp_a is None) != (sp_b is None):
            raise ValueError(f"Pair `{pair['id']}` cannot mix species-labeled and unlabeled crystals")
        if sp_a is not None:
            stoich_a = {s: Fraction(c, len(sp_a)) for s, c in Counter(sp_a).items()}
            stoich_b = {s: Fraction(c, len(sp_b)) for s, c in Counter(sp_b).items()}
            if stoich_a != stoich_b:
                raise ValueError(f"Pair `{pair['id']}` intensive stoichiometry mismatch: {stoich_a} != {stoich_b}")

        tr_a, tr_b, blind_palette = [], [], {}
        rad_a, wl_a, Ga, pts_a = _crystal_radial_and_wl(
            pair["crystal_a"], blind_d2, wl_rounds, cell_span=3, wl_trace=tr_a, wl_palette=blind_palette
        )
        rad_b, wl_b, Gb, pts_b = _crystal_radial_and_wl(
            pair["crystal_b"], blind_d2, wl_rounds, cell_span=3, wl_trace=tr_b, wl_palette=blind_palette
        )
        if rad_a != rad_b:
            raise ValueError(f"Pair `{pair['id']}` radial shells differ inside blind cutoff {blind_d2}")
        if require_wl and wl_a != wl_b:
            raise ValueError(f"Pair `{pair['id']}` 1-WL message-passing colors differ at cutoff {blind_d2}")
        # What the pair establishes about message passing. Colours are exact ids from one palette shared by the two
        # crystals, and an id determines the id it refined, so histograms that are equal after the last round were
        # equal after every earlier round. Refinement only splits classes: an unchanged class count across the last
        # round means the partition is already stable in that crystal. With both stable and the histograms equal,
        # "old id -> new id" is one and the same bijection in both crystals, so the next round hands equal ids to
        # equal classes again, and the histograms stay equal for any number of rounds.
        if not require_wl or wl_rounds == 0:
            wl_blind = "not_certified"
        elif tr_a[-1] == tr_a[-2] and tr_b[-1] == tr_b[-2]:
            wl_blind = "all_rounds"
        else:
            wl_blind = f"{wl_rounds}_rounds"
        if require_fixed_point and wl_blind != "all_rounds":
            raise ValueError(
                f"Pair `{pair['id']}` asks for a 1-WL fixed point but only `{wl_blind}` is established at cutoff {blind_d2} "
                f"(class counts per round: {tr_a} vs {tr_b})"
            )

        if "forbid_homoatomic_species" in pair:
            forb_raw = pair["forbid_homoatomic_species"]
            if sp_a is None or not isinstance(forb_raw, list) or not forb_raw:
                raise ValueError(f"Pair `{pair['id']}` `forbid_homoatomic_species` requires species-labeled sites")
            forb_set = {str(s).strip() for s in forb_raw if isinstance(s, str) and str(s).strip()}
            present_sp = set(sp_a)
            if not forb_set or not forb_set.issubset(present_sp):
                raise ValueError(f"Pair `{pair['id']}` `forbid_homoatomic_species` names absent species")
            if "tt_bond_d2_range" in pair:
                rng = pair["tt_bond_d2_range"]
                if not isinstance(rng, list) or len(rng) != 2:
                    raise ValueError(f"Pair `{pair['id']}` `tt_bond_d2_range` must be `[lo_d2, hi_d2]`")
                lo_tt, hi_tt = q_from(rng[0]), q_from(rng[1])
            elif "tt_bond_d2" in pair:
                tt_raw = pair["tt_bond_d2"]
                if isinstance(tt_raw, list) and len(tt_raw) == 2 and not all(isinstance(x, int) for x in tt_raw):
                    lo_tt, hi_tt = q_from(tt_raw[0]), q_from(tt_raw[1])
                else:
                    lo_tt = hi_tt = q_from(tt_raw)
            else:
                raise ValueError(f"Pair `{pair['id']}` `forbid_homoatomic_species` requires `tt_bond_d2` or `tt_bond_d2_range`")
            if not (Fraction(0, 1) < lo_tt <= hi_tt <= Fraction(500, 1)):
                raise ValueError(f"Invalid `tt_bond_d2` window [{lo_tt}, {hi_tt}] on `{pair['id']}`")
            _check_loewenstein_homoatomic_gram(Ga, pts_a, sp_a, forb_set, lo_tt, hi_tt, pair["id"])
            _check_loewenstein_homoatomic_gram(Gb, pts_b, sp_b, forb_set, lo_tt, hi_tt, pair["id"])

        dnn_a = _min_nn_dist2(Ga, pts_a)
        dnn_b = _min_nn_dist2(Gb, pts_b)
        if dnn_a != dnn_b:
            raise ValueError(f"Nearest-neighbor bond mismatch on `{pair['id']}`: {dnn_a} != {dnn_b}")
        horizon_ratio_sq = blind_d2 / dnn_a

        if pair.get("qualifies_white_dozen", False):
            scale_A = q_from(pair["physical_scale_angstrom"])
            _check_and_tally_white_dozen(
                pair["id"],
                horizon_ratio_sq,
                dnn_a * scale_A * scale_A,
                blind_d2 * scale_A * scale_A,
                pair.get("topology_family", ""),
                local_tally,
            )

        sep = pair["separator"]
        if sep["kind"] == "nb_loop_per_site":
            bond_d2 = q_from(sep["bond_d2"])
            L = _as_bounded_int(sep["loop_len"], "loop_len")
            bsp = sep.get("bond_species")
            la = _universal_cover_nb_loops_per_site(Ga, pts_a, bond_d2, L, species=sp_a, bond_species=bsp)
            lb = _universal_cover_nb_loops_per_site(Gb, pts_b, bond_d2, L, species=sp_b, bond_species=bsp)
            if la == lb:
                raise ValueError(f"Pair `{pair['id']}` did NOT separate on {L}-loops")
            sep_val = f"nb_{L}_loops_per_site:{la}!={lb}" if sp_a is None else f"nb_{L}_species_loops:split_verified"
        elif sep["kind"] == "beyond_cutoff_radial":
            sep_d2 = q_from(sep["sep_cutoff_d2"])
            if not (blind_d2 < sep_d2 <= Fraction(500, 1)):
                raise ValueError(f"Invalid `sep_cutoff_d2` {sep_d2} on `{pair['id']}`")
            sep_palette = {}  # the 1-WL half of the result is not used by this separator
            ra2, _, _, _ = _crystal_radial_and_wl(pair["crystal_a"], sep_d2, 1, cell_span=3, wl_palette=sep_palette)
            rb2, _, _, _ = _crystal_radial_and_wl(pair["crystal_b"], sep_d2, 1, cell_span=3, wl_palette=sep_palette)
            if ra2 == rb2:
                raise ValueError(f"Pair `{pair['id']}` did NOT separate at outer cutoff {sep_d2}")
            sep_val = f"outer_d2_{sep_d2}:split_verified"
        elif sep["kind"] == "beyond_cutoff_wl":
            sep_d2 = q_from(sep["sep_cutoff_d2"])
            sep_wl = _as_bounded_int(sep.get("wl_rounds", wl_rounds), "sep_wl_rounds")
            if not (blind_d2 < sep_d2 <= Fraction(500, 1) and 1 <= sep_wl <= MAX_WL_ROUNDS):
                raise ValueError(f"Invalid `beyond_cutoff_wl` parameters on `{pair['id']}`")
            sep_palette = {}
            ra2, wa2, _, _ = _crystal_radial_and_wl(pair["crystal_a"], sep_d2, sep_wl, cell_span=3, wl_palette=sep_palette)
            rb2, wb2, _, _ = _crystal_radial_and_wl(pair["crystal_b"], sep_d2, sep_wl, cell_span=3, wl_palette=sep_palette)
            if ra2 == rb2 and wa2 == wb2:
                raise ValueError(f"Pair `{pair['id']}` did NOT separate in {sep_wl}-WL at outer cutoff {sep_d2}")
            sep_val = f"outer_wl{sep_wl}_d2_{sep_d2}:split_verified"
        else:
            raise ValueError(f"Unknown separator kind `{sep['kind']}`")
        rec = {
            "id": pair["id"],
            "blind_d2": str(blind_d2),
            "rc_over_dnn_sq": str(horizon_ratio_sq),
            "separator": sep_val,
            "wl_blind": wl_blind,
        }
        if sp_a is not None:
            rec["species"] = sorted(set(sp_a))
        verified_pairs.append(rec)
    return {"pairs_verified": verified_pairs}


def _extract_balls_grid(atoms: list, box: tuple, max_r2: int, sp_map: dict) -> list:
    Lx, Ly, Lz = box
    max_r = _isqrt_floor(max_r2) + 1
    nx_span = max_r // Lx + 1
    ny_span = max_r // Ly + 1
    nz_span = max_r // Lz + 1

    z_buckets = [[] for _ in range(Lz)]
    parsed = []
    for idx, row in enumerate(atoms):
        if not isinstance(row[0], str) or not row[0]:
            raise ValueError(f"Atom {idx} species must be non-empty string")
        sp, q_val = row[0], q_from(row[1])
        x, y, z = _as_bounded_int(row[2], "atom_x"), _as_bounded_int(row[3], "atom_y"), _as_bounded_int(row[4], "atom_z")
        if not (0 <= x < Lx and 0 <= y < Ly and 0 <= z < Lz):
            raise ValueError(f"Atom {idx} outside box {box}: {(x, y, z)}")
        sid = sp_map[sp]
        parsed.append((sid, q_val, x, y, z))
        z_buckets[z].append((idx, sid, x, y, z))

    x_shifts = {}
    for d in range(-Lx + 1, Lx):
        x_shifts[d] = [(d + dx * Lx, (d + dx * Lx) ** 2) for dx in range(-nx_span, nx_span + 1) if (d + dx * Lx) ** 2 <= max_r2]
    y_shifts = {}
    for d in range(-Ly + 1, Ly):
        y_shifts[d] = [(d + dy * Ly, (d + dy * Ly) ** 2) for dy in range(-ny_span, ny_span + 1) if (d + dy * Ly) ** 2 <= max_r2]

    balls = []
    for i, (sid_i, _qi, xi, yi, zi) in enumerate(parsed):
        nbrs = []
        if nz_span == 1 and max_r * 2 < Lz:
            for dz_off in range(-max_r, max_r + 1):
                dz2 = dz_off * dz_off
                if dz2 > max_r2:
                    continue
                rem_xy = max_r2 - dz2
                zt = (zi + dz_off) % Lz
                for j, sid_j, xj, yj, _zj in z_buckets[zt]:
                    for vx, vx2 in x_shifts[xj - xi]:
                        if vx2 > rem_xy:
                            continue
                        rem_y = rem_xy - vx2
                        for vy, vy2 in y_shifts[yj - yi]:
                            if vy2 <= rem_y:
                                r2 = vx2 + vy2 + dz2
                                if r2 > 0:
                                    nbrs.append((r2, vx, vy, dz_off, sid_j))
        else:
            for j, (sid_j, _qj, xj, yj, zj) in enumerate(parsed):
                for dz in range(-nz_span, nz_span + 1):
                    vz = (zj - zi) + dz * Lz
                    dz2 = vz * vz
                    if dz2 > max_r2:
                        continue
                    rem_xy = max_r2 - dz2
                    for vx, vx2 in x_shifts[xj - xi]:
                        if vx2 > rem_xy:
                            continue
                        for vy, vy2 in y_shifts[yj - yi]:
                            r2 = vx2 + vy2 + dz2
                            if 0 < r2 <= max_r2:
                                nbrs.append((r2, vx, vy, vz, sid_j))
        nbrs.sort()
        balls.append((sid_i, nbrs))
    return balls


def _so3_ball_multiset_digest(balls: list, r2_cut: int, inner_filter_r2: int = 72) -> Counter:
    pref_cut = inner_filter_r2 if inner_filter_r2 < r2_cut else r2_cut
    counts = Counter()
    for sid_i, nbrs in balls:
        pref_end = 0
        n_tot = len(nbrs)
        while pref_end < n_tot and nbrs[pref_end][0] <= pref_cut:
            pref_end += 1
        full_end = pref_end
        while full_end < n_tot and nbrs[full_end][0] <= r2_cut:
            full_end += 1

        pref_nbrs = nbrs[:pref_end]
        best_pref = None
        cand_rots = []
        for rot in SO3_CUBIC_24:
            p0, p1, p2, s0, s1, s2 = rot
            img = []
            for r2, vx, vy, vz, sj in pref_nbrs:
                vec = (vx, vy, vz)
                rx, ry, rz = s0 * vec[p0], s1 * vec[p1], s2 * vec[p2]
                packed = (r2 << 32) | ((rx + 256) << 22) | ((ry + 256) << 12) | ((rz + 256) << 2) | sj
                img.append(packed)
            img.sort()
            t_img = tuple(img)
            if best_pref is None or t_img < best_pref:
                best_pref = t_img
                cand_rots = [rot]
            elif t_img == best_pref:
                cand_rots.append(rot)

        if full_end == pref_end:
            best_full = best_pref
        else:
            full_nbrs = nbrs[:full_end]
            best_full = None
            for rot in cand_rots:
                p0, p1, p2, s0, s1, s2 = rot
                img = []
                for r2, vx, vy, vz, sj in full_nbrs:
                    vec = (vx, vy, vz)
                    rx, ry, rz = s0 * vec[p0], s1 * vec[p1], s2 * vec[p2]
                    packed = (r2 << 32) | ((rx + 256) << 22) | ((ry + 256) << 12) | ((rz + 256) << 2) | sj
                    img.append(packed)
                img.sort()
                t_img = tuple(img)
                if best_full is None or t_img < best_full:
                    best_full = t_img

        raw_bytes = b"".join(x.to_bytes(6, "big") for x in best_full)
        h = hashlib.sha256(f"{sid_i}|".encode("utf-8") + raw_bytes).hexdigest()[:24]
        counts[h] += 1
    return counts


def _check_forbidden_homoatomic_tt(balls: list, atoms: list, forbidden_species: set, tt_bond_r2: int, sp_map: dict) -> int:
    forb_ids = {sp_map[s] for s in forbidden_species}
    violations = 0
    for (sid_i, nbrs), _row in zip(balls, atoms):
        if sid_i not in forb_ids:
            continue
        for r2, _vx, _vy, _vz, sid_j in nbrs:
            if r2 > tt_bond_r2:
                break
            if r2 == tt_bond_r2 and sid_j == sid_i:
                violations += 1
    return violations


def _so3_continuous_ball_canonical_hash(sid_i: int, full_nbrs: list) -> str:
    """Exact zero-float continuous SO(3) canonical digest of a 3D Euclidean atom-centered ball.

    Handles Rank 0 (empty), Rank 1 (1D collinear up to 180-deg flip in SO(3)), and Rank >= 2
    (2D/3D right-handed orthogonal integer frame e1 = u1, e3 = u1 x u2, e2 = e3 x u1, which
    uniquely determines Q in continuous SO(3) without floating-point arithmetic). Groups shells
    by SO(3)-invariant `(r2, sid_j)` keys, orders by `(len(grp), r2, sid_j)`, prunes multiple
    candidate frames on an SO(3)-invariant inner `r2` shell boundary, and packs projected tuples
    injectively into 128-bit non-negative integers.
    """
    if not full_nbrs:
        return hashlib.sha256(f"R0|{sid_i}".encode("utf-8")).hexdigest()[:24]

    by_shell = {}
    for item in full_nbrs:
        k = (item[0], item[4])
        grp = by_shell.get(k)
        if grp is None:
            by_shell[k] = [item]
        else:
            grp.append(item)

    shells = sorted(by_shell.items(), key=lambda kv: (len(kv[1]), kv[0][0], kv[0][1]))
    s1_key, s1 = shells[0]
    s2_found = None
    for s_key, s_grp in shells:
        noncol = []
        for u1 in s1:
            u1x, u1y, u1z = u1[1], u1[2], u1[3]
            for u2 in s_grp:
                u2x, u2y, u2z = u2[1], u2[2], u2[3]
                cx = u1y * u2z - u1z * u2y
                cy = u1z * u2x - u1x * u2z
                cz = u1x * u2y - u1y * u2x
                if cx != 0 or cy != 0 or cz != 0:
                    dot12 = u1x * u2x + u1y * u2y + u1z * u2z
                    noncol.append((dot12, u1, u2, (cx, cy, cz)))
        if noncol:
            s2_found = (s_key, noncol)
            break

    bias = 536870912
    if s2_found is None:
        n1 = s1_key[0]
        best_line = None
        for u1 in s1:
            u1x, u1y, u1z = u1[1], u1[2], u1[3]
            proj = sorted(
                (r2 << 42) | (sj << 30) | (vx * u1x + vy * u1y + vz * u1z + bias)
                for r2, vx, vy, vz, sj in full_nbrs
            )
            if best_line is None or proj < best_line:
                best_line = proj
        hdr = f"R1|{sid_i}|{n1}|".encode("utf-8")
        raw = b"".join(x.to_bytes(8, "big") for x in best_line)
        return hashlib.sha256(hdr + raw).hexdigest()[:24]

    s2_key, noncol = s2_found
    min_dot = min(item[0] for item in noncol)
    cand_frames = [item for item in noncol if item[0] == min_dot]
    n1 = s1_key[0]
    n2 = s2_key[0]
    n3 = n1 * n2 - min_dot * min_dot
    hdr = f"R3|{sid_i}|{s1_key}|{s2_key}|{min_dot}|{n3}|".encode("utf-8")

    n_tot = len(full_nbrs)
    if len(cand_frames) > 1 and n_tot > 48:
        pref_r2 = full_nbrs[47][0]
        pref_end = 48
        while pref_end < n_tot and full_nbrs[pref_end][0] == pref_r2:
            pref_end += 1
        if pref_end < n_tot:
            pref_slice = full_nbrs[:pref_end]
            best_pref = None
            kept = []
            for frm in cand_frames:
                _dot12, u1, _u2, (e3x, e3y, e3z) = frm
                e1x, e1y, e1z = u1[1], u1[2], u1[3]
                e2x = e3y * e1z - e3z * e1y
                e2y = e3z * e1x - e3x * e1z
                e2z = e3x * e1y - e3y * e1x
                p_list = [
                    (r2 << 102)
                    | (sj << 90)
                    | ((vx * e1x + vy * e1y + vz * e1z + bias) << 60)
                    | ((vx * e2x + vy * e2y + vz * e2z + bias) << 30)
                    | (vx * e3x + vy * e3y + vz * e3z + bias)
                    for r2, vx, vy, vz, sj in pref_slice
                ]
                p_list.sort()
                if best_pref is None or p_list < best_pref:
                    best_pref = p_list
                    kept = [(frm, p_list)]
                elif p_list == best_pref:
                    kept.append((frm, p_list))
            tail_slice = full_nbrs[pref_end:]
            best_img = None
            for frm, p_head in kept:
                _dot12, u1, _u2, (e3x, e3y, e3z) = frm
                e1x, e1y, e1z = u1[1], u1[2], u1[3]
                e2x = e3y * e1z - e3z * e1y
                e2y = e3z * e1x - e3x * e1z
                e2z = e3x * e1y - e3y * e1x
                p_tail = [
                    (r2 << 102)
                    | (sj << 90)
                    | ((vx * e1x + vy * e1y + vz * e1z + bias) << 60)
                    | ((vx * e2x + vy * e2y + vz * e2z + bias) << 30)
                    | (vx * e3x + vy * e3y + vz * e3z + bias)
                    for r2, vx, vy, vz, sj in tail_slice
                ]
                p_tail.sort()
                full_list = p_head + p_tail
                if best_img is None or full_list < best_img:
                    best_img = full_list
            raw = b"".join(x.to_bytes(16, "big") for x in best_img)
            return hashlib.sha256(hdr + raw).hexdigest()[:24]

    best_img = None
    for _dot12, u1, _u2, (e3x, e3y, e3z) in cand_frames:
        e1x, e1y, e1z = u1[1], u1[2], u1[3]
        e2x = e3y * e1z - e3z * e1y
        e2y = e3z * e1x - e3x * e1z
        e2z = e3x * e1y - e3y * e1x
        proj = [
            (r2 << 102)
            | (sj << 90)
            | ((vx * e1x + vy * e1y + vz * e1z + bias) << 60)
            | ((vx * e2x + vy * e2y + vz * e2z + bias) << 30)
            | (vx * e3x + vy * e3y + vz * e3z + bias)
            for r2, vx, vy, vz, sj in full_nbrs
        ]
        proj.sort()
        if best_img is None or proj < best_img:
            best_img = proj
    raw = b"".join(x.to_bytes(16, "big") for x in best_img)
    return hashlib.sha256(hdr + raw).hexdigest()[:24]

def _so3_continuous_ball_multiset_digest(balls: list, r2_cut: int) -> Counter:
    counts = Counter()
    for sid_i, nbrs in balls:
        end_idx = 0
        n_tot = len(nbrs)
        while end_idx < n_tot and nbrs[end_idx][0] <= r2_cut:
            end_idx += 1
        counts[_so3_continuous_ball_canonical_hash(sid_i, nbrs[:end_idx])] += 1
    return counts


def _carry_prefix_variance_axis(
    atoms: list,
    axis: int,
    n_layers: int,
    layer_height_grid: int,
    charge_quantum: Fraction,
) -> Fraction:
    layer_q = [Fraction(0, 1) for _ in range(n_layers)]
    coord_idx = 2 + axis
    for row in atoms:
        q_val = q_from(row[1])
        c_val = _as_bounded_int(row[coord_idx], "atom_coord")
        k = c_val // layer_height_grid
        layer_q[k] += q_val
    if sum(layer_q) != Fraction(0, 1):
        raise ValueError("Crystal supercell is not globally charge-neutral")
    phi = []
    cur = Fraction(0, 1)
    for lq in layer_q:
        cur += lq / charge_quantum
        phi.append(cur)
    mean_phi = sum(phi) / Fraction(n_layers, 1)
    return sum((p - mean_phi) * (p - mean_phi) for p in phi)


def _carry_prefix_variance(atoms: list, n_layers: int, layer_height_grid: int, charge_quantum: Fraction) -> Fraction:
    return _carry_prefix_variance_axis(atoms, 2, n_layers, layer_height_grid, charge_quantum)


def _k0_unit_plane_sorted_spectrum_eV(
    atoms: list,
    box: tuple,
    grid_scale_A: Fraction,
    pi_lo: Fraction,
    ke_lo: Fraction,
) -> tuple:
    """Exact G_perp = 0 reciprocal-line Coulomb term (2*pi*k_e/A_perp) * int (sigma - mean)^2 du
    evaluated over unit grid planes (h = 1) along each box axis u in {0, 1, 2}, sorted ascending.
    Matches the direct reciprocal line sum identically on arbitrary orthorhombic boxes [Lx, Ly, Lz]
    and removes axis-relabeling artifacts and n_layers/layer_height_grid dependence.
    """
    ax_len = [Fraction(box[u], 1) * grid_scale_A for u in range(3)]
    vol_A3 = ax_len[0] * ax_len[1] * ax_len[2]
    terms = []
    for u in range(3):
        lu = box[u]
        plane_q = [Fraction(0, 1) for _ in range(lu)]
        c_idx = 2 + u
        for row in atoms:
            plane_q[_as_bounded_int(row[c_idx], "atom_coord")] += q_from(row[1])
        if sum(plane_q) != Fraction(0, 1):
            raise ValueError("Crystal supercell is not globally charge-neutral")
        run = Fraction(0, 1)
        pref = []
        for pq in plane_q:
            run += pq
            pref.append(run)
        mean_p = sum(pref) / Fraction(lu, 1)
        var_planes = sum((p - mean_p) * (p - mean_p) for p in pref)
        area_perp = vol_A3 / ax_len[u]
        e_u = (Fraction(2, 1) * pi_lo * ke_lo * grid_scale_A / area_perp) * var_planes
        terms.append(e_u)
    return tuple(sorted(terms))


def verify_so3_ewald_carry_pair(cert: dict, topology_tally: Counter = None) -> dict:
    local_tally = topology_tally if topology_tally is not None else Counter()
    if not isinstance(cert.get("box_grid"), list) or len(cert["box_grid"]) != 3:
        raise ValueError("box_grid must be a 3-integer list [Lx, Ly, Lz]")
    box = tuple(_as_bounded_int(x, "box_grid") for x in cert["box_grid"])
    grid_scale_A = q_from(cert["grid_scale_angstrom"])
    if grid_scale_A <= Fraction(0, 1):
        raise ValueError("grid_scale_angstrom must be > 0")
    blind_r2 = _as_bounded_int(cert["blind_r2"], "blind_r2")
    break_r2 = _as_bounded_int(cert["break_r2"], "break_r2")
    if (
        not (0 < blind_r2 < break_r2 <= MAX_SO3_BREAK_R2)
        or any(not (1 <= b <= 256) for b in box)
        or (box[0] * box[1] * box[2] > 262144)
    ):
        raise ValueError("so3_ewald_carry_pair box or break_r2 outside DoS bounds")

    atoms_a = cert["crystal_a"]["atoms"]
    atoms_b = cert["crystal_b"]["atoms"]
    if not atoms_a or len(atoms_a) > MAX_SO3_ATOMS or len(atoms_a) != len(atoms_b):
        raise ValueError("Atom count mismatch or out of bounds between Crystal A and Crystal B")

    sp_list = sorted({row[0] for row in atoms_a} | {row[0] for row in atoms_b})
    sp_map = {s: idx for idx, s in enumerate(sp_list)}
    balls_a = _extract_balls_grid(atoms_a, box, break_r2, sp_map)
    balls_b = _extract_balls_grid(atoms_b, box, break_r2, sp_map)
    if Counter(row[0] for row in atoms_a) != Counter(row[0] for row in atoms_b):
        raise ValueError("Stoichiometry mismatch between Crystal A and Crystal B")
    if Counter((row[0], q_from(row[1])) for row in atoms_a) != Counter((row[0], q_from(row[1])) for row in atoms_b):
        raise ValueError("Species/charge multiset mismatch between Crystal A and Crystal B")

    # Reject exact duplicate coordinates inside the box:
    if len({(int(r[2]), int(r[3]), int(r[4])) for r in atoms_a}) != len(atoms_a):
        raise ValueError("Duplicate atom coordinates in Crystal A")
    if len({(int(r[2]), int(r[3]), int(r[4])) for r in atoms_b}) != len(atoms_b):
        raise ValueError("Duplicate atom coordinates in Crystal B")

    tt_r2 = _as_bounded_int(cert["tt_bond_r2"], "tt_bond_r2")
    forb_sp = set(cert.get("forbid_homoatomic_tt_species", []))
    if forb_sp:
        if any(s not in sp_map for s in forb_sp):
            raise ValueError("forbid_homoatomic_tt_species references absent species")
        va = _check_forbidden_homoatomic_tt(balls_a, atoms_a, forb_sp, tt_r2, sp_map)
        vb = _check_forbidden_homoatomic_tt(balls_b, atoms_b, forb_sp, tt_r2, sp_map)
        if va != 0 or vb != 0:
            raise ValueError(f"Homoatomic T-O-T violation detected (va={va}, vb={vb})")

    # Require cubic O_h^+ AND continuous SO(3) congruence at blind_r2, and continuous SO(3) split at break_r2:
    if _so3_ball_multiset_digest(balls_a, blind_r2) != _so3_ball_multiset_digest(balls_b, blind_r2):
        raise ValueError(f"All-atom cubic SO(3) 3D ball congruence FAILED at r^2={blind_r2}")
    if _so3_continuous_ball_multiset_digest(balls_a, blind_r2) != _so3_continuous_ball_multiset_digest(balls_b, blind_r2):
        raise ValueError(f"All-atom continuous SO(3) 3D ball congruence FAILED at r^2={blind_r2}")
    if _so3_continuous_ball_multiset_digest(balls_a, break_r2) == _so3_continuous_ball_multiset_digest(balls_b, break_r2):
        raise ValueError(f"Crystals failed to split under exact continuous SO(3) 3D ball congruence at r^2={break_r2}")

    claimed_min_A = q_from(cert["claimed_min_blind_angstrom"])
    actual_r2_A2 = Fraction(blind_r2, 1) * grid_scale_A * grid_scale_A
    if actual_r2_A2 < claimed_min_A * claimed_min_A:
        raise ValueError(f"Blind radius squared {actual_r2_A2} below claimed ({claimed_min_A})^2")

    # Optional legacy binned carry-variance check (verified strictly whenever supplied):
    var_a_str, var_b_str, dvar_str = None, None, None
    if "n_layers" in cert or "claimed_delta_carry_variance" in cert:
        n_layers = _as_bounded_int(cert["n_layers"], "n_layers")
        layer_h = _as_bounded_int(cert["layer_height_grid"], "layer_height_grid")
        if n_layers < 1 or layer_h < 1 or n_layers * layer_h != box[2]:
            raise ValueError(f"Invalid layer partition: n_layers={n_layers} * layer_height_grid={layer_h} != Lz={box[2]}")
        q_quant = q_from(cert.get("layer_charge_quantum", "1"))
        if q_quant <= Fraction(0, 1):
            raise ValueError("layer_charge_quantum must be > 0")
        var_a = _carry_prefix_variance(atoms_a, n_layers, layer_h, q_quant)
        var_b = _carry_prefix_variance(atoms_b, n_layers, layer_h, q_quant)
        delta_var = var_b - var_a
        if "claimed_delta_carry_variance" in cert and delta_var != q_from(cert["claimed_delta_carry_variance"]):
            raise ValueError(f"Carry-prefix variance split {delta_var} != claimed {cert['claimed_delta_carry_variance']}")
        var_a_str, var_b_str, dvar_str = str(var_a), str(var_b), str(delta_var)

    # Referee-pinned screening floor (eps_r >= 4), threshold floor (>= 25 meV), and DERIVED charged-atom count:
    eps_screen = q_from(cert.get("dielectric_screening_eps_r", "4"))
    if eps_screen < Fraction(4, 1):
        raise ValueError(f"dielectric_screening_eps_r={eps_screen} below referee minimum 4")
    min_req_meV = q_from(cert.get("min_screened_meV_per_dopant", "25"))
    if min_req_meV < Fraction(25, 1):
        raise ValueError(f"min_screened_meV_per_dopant={min_req_meV} below referee minimum 25 meV")

    charged_sp_counts = Counter(row[0] for row in atoms_a if q_from(row[1]) != Fraction(0, 1))
    derived_charged_count = sum(charged_sp_counts.values())
    if derived_charged_count == 0:
        raise ValueError("No nonzero formal charges present in so3_ewald_carry_pair")
    if "reference_dopant_count" in cert:
        sup_ref = _as_bounded_int(cert["reference_dopant_count"], "reference_dopant_count")
        valid_ref_counts = set(charged_sp_counts.values()) | {derived_charged_count}
        if sup_ref not in valid_ref_counts or sup_ref * 20 < len(atoms_a):
            raise ValueError(
                f"reference_dopant_count={sup_ref} must match a nonzero-charge species stoichiometry "
                f"(or total charged count {derived_charged_count}) representing >= 5% of cell atoms"
            )
        denom_sites = sup_ref
    else:
        denom_sites = derived_charged_count

    pi_lo = Fraction(3141592653, 1000000000)
    ke_lo = Fraction(14399645, 1000000)
    spec_a = _k0_unit_plane_sorted_spectrum_eV(atoms_a, box, grid_scale_A, pi_lo, ke_lo)
    spec_b = _k0_unit_plane_sorted_spectrum_eV(atoms_b, box, grid_scale_A, pi_lo, ke_lo)
    diff_k0_eV = sum(abs(eb - ea) for ea, eb in zip(spec_a, spec_b))
    k0_vac_meV = diff_k0_eV * Fraction(1000, 1) - Fraction(1, 1)
    k0_slab_term_meV = (k0_vac_meV / eps_screen) / Fraction(denom_sites, 1)
    if k0_slab_term_meV < min_req_meV:
        raise ValueError(f"k0_slab_term_meV={k0_slab_term_meV} below required {min_req_meV} meV (charged_sites={denom_sites})")

    out = {
        "n_atoms": len(atoms_a),
        "n_charged_atoms": derived_charged_count,
        "blind_r2": blind_r2,
        "break_r2": break_r2,
        "min_blind_A_certified": str(claimed_min_A),
        "k0_slab_term_meV": str(int(k0_slab_term_meV)),
        "screened_meV_per_dopant_floor": str(int(k0_slab_term_meV)),
    }
    if dvar_str is not None:
        out["var_phi_a"] = var_a_str
        out["var_phi_b"] = var_b_str
        out["delta_carry_var"] = dvar_str

    if cert.get("qualifies_white_dozen", False):
        if any(not nbrs for _sid, nbrs in balls_a) or any(not nbrs for _sid, nbrs in balls_b):
            raise ValueError("Disconnected atom without neighbors within break_r2 in White Dozen pair")
        dnn_r2_a = min(nbrs[0][0] for _sid, nbrs in balls_a)
        dnn_r2_b = min(nbrs[0][0] for _sid, nbrs in balls_b)
        if dnn_r2_a <= 0 or dnn_r2_a != dnn_r2_b:
            raise ValueError(f"Nearest-neighbor r^2 mismatch in White Dozen SO(3) pair: {dnn_r2_a} != {dnn_r2_b}")
        horizon_ratio_sq = Fraction(blind_r2, dnn_r2_a)
        dnn_phys_A2 = Fraction(dnn_r2_a, 1) * grid_scale_A * grid_scale_A
        fam = _check_and_tally_white_dozen(
            str(cert.get("id", "so3_ewald_carry_pair")),
            horizon_ratio_sq,
            dnn_phys_A2,
            actual_r2_A2,
            cert.get("topology_family", ""),
            local_tally,
        )
        out["qualifies_white_dozen"] = True
        out["topology_family"] = fam
        out["rc_over_dnn_sq"] = str(horizon_ratio_sq)
    return out


DISPATCH = {
    "pesp_farkas_dual": verify_pesp_farkas_dual,
    "syracuse_wedge_rational": verify_syracuse_wedge_rational,
    "blind_crystal_pair": verify_blind_crystal_pair,
    "so3_ewald_carry_pair": verify_so3_ewald_carry_pair,
}


def verify_file(path: Path, topology_tally: Counter = None) -> dict:
    st = path.stat()
    if st.st_size > MAX_CERT_BYTES:
        raise ValueError(f"Certificate `{path.name}` size {st.st_size} exceeds {MAX_CERT_BYTES}-byte DoS cap")
    raw_bytes = path.read_bytes()
    cert = _strict_json_loads(raw_bytes.decode("utf-8"))
    kind = cert.get("kind")
    if kind not in DISPATCH:
        raise ValueError(f"Unsupported `.cert.json` kind: {kind!r}")
    if kind in ("blind_crystal_pair", "so3_ewald_carry_pair"):
        res = DISPATCH[kind](cert, topology_tally=topology_tally)
    else:
        res = DISPATCH[kind](cert)
    return {
        "file": path.name,
        "kind": kind,
        "sha256_full": hashlib.sha256(raw_bytes).hexdigest(),
        "sha256": hashlib.sha256(raw_bytes).hexdigest()[:16],
        "result": res,
    }


def _selftest_so3_schema() -> dict:
    seq_a = (0, 1, 1, 0, 1, 0, 1, 0)
    seq_b = (0, 1, 1, 0, 1, 0, 0, 1)

    def make_toy(seq: tuple) -> dict:
        atoms = []
        for k, b in enumerate(seq):
            z0 = 4 * k
            atoms.append(["X" if b == 0 else "Y", "1" if b == 0 else "-1", 0, 0, z0 + 2])
            atoms.append(["O", "0", 2, 2, z0 + 2])
        return {"atoms": atoms}

    toy_cert = {
        "kind": "so3_ewald_carry_pair",
        "box_grid": [4, 4, 32],
        "grid_scale_angstrom": "2",
        "tt_bond_r2": 4,
        "forbid_homoatomic_tt_species": ["X", "Y"],
        "blind_r2": 16,
        "break_r2": 64,
        "claimed_min_blind_angstrom": "8",
        "n_layers": 8,
        "layer_height_grid": 4,
        "layer_charge_quantum": "1",
        "claimed_delta_carry_variance": "1/2",
        "dielectric_screening_eps_r": "4",
        "reference_dopant_count": 8,
        "min_screened_meV_per_dopant": "25",
        "crystal_a": make_toy(seq_a),
        "crystal_b": make_toy(seq_b),
    }
    return verify_so3_ewald_carry_pair(toy_cert)


def main(argv: list) -> int:
    code_sha = enforce_zero_float_taboo()
    if "--selftest-so3" in argv:
        res = _selftest_so3_schema()
        print(f"SO3_EWALD_SCHEMA_SELFTEST_OK (kernel_sha={code_sha}, delta_var={res['delta_carry_var']})")
        return 0

    if "--verify-vault" in argv:
        idx = argv.index("--verify-vault")
        vault_path = Path(argv[idx + 1])
        witness_path = Path(argv[idx + 2])
        vault = _strict_json_loads(vault_path.read_text(encoding="utf-8"))
        raw_bytes = witness_path.read_bytes()
        raw_sha = hashlib.sha256(raw_bytes).hexdigest()
        matched_slot = None
        for slot_id, meta in vault.get("sealed_bonus_slots", {}).items():
            if meta.get("commitment_sha256") == raw_sha:
                matched_slot = slot_id
                break
        if matched_slot is None:
            raise SystemExit(f"VAULT_MISMATCH: witness sha256={raw_sha} not found in {vault_path.name}")
        doc = _strict_json_loads(raw_bytes.decode("utf-8"))
        if "kind" in doc:
            w_res = verify_file(witness_path)
            payload_info = json.dumps(w_res["result"], sort_keys=True)
        else:
            payload_info = json.dumps({"committed_target_slot": doc.get("slot", matched_slot)}, sort_keys=True)
        print(f"VAULT_UNSEAL_VERIFIED (slot={matched_slot}, sha256={raw_sha[:16]}..., floats_in_ast=0) -> {payload_info}")
        return 0

    root = Path(__file__).resolve().parent.parent
    targets = [Path(a) for a in argv if not a.startswith("--")]
    if not targets:
        cert_dir = root / "certs"
        comm_dir = cert_dir / "community"
        targets = sorted(cert_dir.glob("*.cert.json")) + (sorted(comm_dir.glob("*.cert.json")) if comm_dir.is_dir() else [])
    if not targets:
        raise SystemExit("No `.cert.json` files found to verify")
    topo_tally = Counter()
    results = [verify_file(p, topology_tally=topo_tally) for p in targets]
    print(f"VERIFY_WHITE_ZERO_FLOAT_OK (kernel_sha={code_sha}, floats_in_ast=0, certs={len(results)})")
    for r in results:
        print(f"  [WHITE] {r['file']} ({r['kind']}, sha={r['sha256']}) -> {json.dumps(r['result'], sort_keys=True)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
