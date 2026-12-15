#!/usr/bin/env python3
"""verify_white.py — Zero-Float Exact Referee for The White Keystone (`Γx = Tz`).

SUPERSTITION ENFORCED AS CODE (Gate 0):
  On every invocation, this script parses its own AST and aborts if ANY floating-point
  or complex literal, banned type identifier, or numerical float library (`math`, `cmath`,
  `numpy`, `scipy`, `decimal`) appears anywhere in its syntax tree. Every proof check runs
  exclusively over unbounded `int` and `fractions.Fraction`.

Supported `.cert.json` kinds:
  1. `pesp_farkas_dual`        — Exact modulo-T Odijk cycle cuts, general Chvatal-Gomory /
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
    "BL1": (2688, 7985, 6134104, 3668148),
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
        aid, sgn = int(aid_raw), int(sgn_raw)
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
        aid = int(aid_str)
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
    ml = _isqrt_floor(m2) - zr
    if ml < 0:
        ml = 0
    mh = _isqrt_ceil(m2) + zr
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


def _eval_skew_ray_int128(q: int, m: int, eta: int, max_back: int = 0) -> list:
    if q < 3 or q % 2 == 0 or m < 1:
        raise ValueError(f"Invalid skew-ray parameters q={q}, m={m}")
    r_burn = 2 * m + 160
    L = r_burn + max_back + 1
    prev = [(ONE_128, 0, 0)] * L
    unit_disk = (0, 0, ONE_128)
    qt = 1
    for _t in range(1, m + 1):
        qt *= q
        eta_t = eta % qt
        inv2 = (qt + 1) >> 1
        x = (eta_t * pow(inv2, L - 1, qt)) % qt
        curr = [unit_disk] * L
        acc = unit_disk
        ph = (ONE_128, 0, 0)
        for j in range(L - 1):
            if (j & 31) == 0:
                ph = _cexp_disk128(x, qt)
            else:
                wx, wy, wr = ph
                ph = (
                    (wx * wx - wy * wy) >> BITS_128,
                    ((wx * wy) << 1) >> BITS_128,
                    (wr << 1) + ((wr * wr + ONE_128 - 1) >> BITS_128) + 4,
                )
            acc = _cdisk_half_step(acc, ph, prev[j])
            curr[j + 1] = acc
            x <<= 1
            if x >= qt:
                x -= qt
        prev = curr
    out = []
    for a in range(max_back + 1):
        ml, mh = _disk_abs_interval(prev[L - 1 - a])
        out.append((Fraction(ml, ONE_128), Fraction(mh, ONE_128)))
    return out


def _certify_wedge_int128_from_scratch(q: int, n_max: int, c_seed: int) -> dict:
    """Zero-wrapping SO(2) complex-disk evaluator certifying W_n(q, c_seed) for arbitrary n_max."""
    r_burn = 2 * n_max + 180
    qn = q ** n_max
    k_ray = 0
    while c_seed * (1 << (k_ray + 1)) < qn:
        k_ray += 1
    L = r_burn + k_ray + 1
    prev = [(ONE_128, 0, 0)] * L
    unit_disk = (0, 0, ONE_128)
    out = {}
    qt = 1
    for t in range(1, n_max + 1):
        qt *= q
        x = (c_seed * pow((qt + 1) >> 1, r_burn, qt)) % qt
        curr = [unit_disk] * L
        acc = unit_disk
        ph = (ONE_128, 0, 0)
        for j in range(L - 1):
            if (j & 31) == 0:
                ph = _cexp_disk128(x, qt)
            else:
                wx, wy, wr = ph
                ph = (
                    (wx * wx - wy * wy) >> BITS_128,
                    ((wx * wy) << 1) >> BITS_128,
                    (wr << 1) + ((wr * wr + ONE_128 - 1) >> BITS_128) + 4,
                )
            acc = _cdisk_half_step(acc, ph, prev[j])
            curr[j + 1] = acc
            x <<= 1
            if x >= qt:
                x -= qt
        prev = curr
        if t >= n_max - 1:
            w_lo = w_hi = 0
            r = 0
            while c_seed * (1 << r) < qt:
                ml, mh = _disk_abs_interval(prev[r_burn + r])
                if ml > w_lo:
                    w_lo = ml
                if mh > w_hi:
                    w_hi = mh
                r += 1
            out[t] = (Fraction(w_lo, ONE_128), Fraction(w_hi, ONE_128))
    return out


def _build_q3_rings_hi_int128(m_max: int) -> dict:
    prev_ring = {0: (ONE_128, 0, 0)}
    rings_hi = {}
    qt = 1
    unit_disk = (0, 0, ONE_128)
    for t in range(1, m_max + 1):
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
        rings_hi[t] = {xi: Fraction(_disk_abs_interval(curr_ring[xi])[1], ONE_128) for xi in range(1, qt) if xi % 3 != 0}
        prev_ring = curr_ring
    return rings_hi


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
    """Verify a declarative Negative-Binomial prefix-tree global M_n(2, q) cover over ALL (q-1)*q^{n-1} units."""
    q = _as_bounded_int(gcert["q"], "q")
    n = _as_bounded_int(gcert["n"], "n")
    if not (3 <= q <= MAX_WEDGE_Q and q % 2 == 1 and 2 <= n <= MAX_PREFIX_N):
        raise ValueError(f"Global prefix cert parameters (q={q}, n={n}) outside [3..{MAX_WEDGE_Q}, 2..{MAX_PREFIX_N}]")
    if len(gcert["pruned_prefixes"]) + len(gcert["surviving_leaves"]) > MAX_PREFIX_NODES:
        raise ValueError("Prefix tree node count exceeds DoS cap")
    c_lo, c_hi = q_from(gcert["enclosure"][0]), q_from(gcert["enclosure"][1])
    if not (0 < c_lo <= c_hi):
        raise ValueError("Invalid global M_n enclosure")

    prefixes = [(int(row[0]), int(row[1])) for row in gcert["pruned_prefixes"]]
    leaves = [int(x) for x in gcert["surviving_leaves"]]

    # 1. Exact digit-trie disjointness + Haar measure completeness sum == (q - 1) / q
    trie = {}
    LEAF_MARK = -1
    measure = Fraction(0, 1)
    qn = q ** n

    def _insert_cylinder(val: int, depth: int):
        if not (1 <= depth <= n):
            raise ValueError(f"Invalid cylinder depth {depth}")
        q_d = q ** depth
        if not (1 <= val < q_d) or (val % q == 0):
            raise ValueError(f"Invalid unit residue ({val} mod {q}^{depth})")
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

    # 2. Fast base-3 cached rings for shallow depths m <= 8, exact skew-ray for deeper m or general q
    max_shallow = max([m for _e, m in prefixes if q == 3 and m <= 8] or [0])
    q3_rings = _build_q3_rings_hi_int128(max_shallow) if max_shallow > 0 else {}

    for eta, m in prefixes:
        d = n - m
        qm = q ** m
        inv2 = (qm + 1) >> 1
        amax = 4 * d + 48
        comb = 1
        tot = Fraction(0, 1)
        mass = Fraction(0, 1)
        if q == 3 and m in q3_rings:
            ring_m = q3_rings[m]
            z = (eta * pow(inv2, d, qm)) % qm
            for a in range(d, amax + 1):
                if a > d:
                    comb = comb * (a - 1) // (a - d)
                w = Fraction(comb, 1 << a)
                mass += w
                tot += w * ring_m[z]
                z = (z * inv2) % qm
        else:
            ray = _eval_skew_ray_int128(q, m, eta, amax)
            for a in range(d, amax + 1):
                if a > d:
                    comb = comb * (a - 1) // (a - d)
                w = Fraction(comb, 1 << a)
                mass += w
                tot += w * ray[a][1]
        ub = tot + (Fraction(1, 1) - mass)
        if ub > c_hi:
            raise ValueError(f"Pruned prefix ({eta} mod {q}^{m}) bound {ub} exceeds claimed upper bound {c_hi}")

    # 3. Verify every surviving leaf and the extremal lower-bound witness
    for xi in leaves:
        _l_lo, l_hi = _eval_skew_ray_int128(q, n, xi, 0)[0]
        if l_hi > c_hi:
            raise ValueError(f"Surviving leaf xi={xi} upper enclosure {l_hi} exceeds claimed {c_hi}")

    w_xi = int(gcert["witness_xi"])
    if not (1 <= w_xi < qn) or (w_xi % q == 0):
        raise ValueError(f"Invalid witness_xi={w_xi}")
    w_lo, w_hi = _eval_skew_ray_int128(q, n, w_xi, 0)[0]
    if not (c_lo <= w_lo and w_hi <= c_hi):
        raise ValueError(f"Witness xi={w_xi} interval [{w_lo}, {w_hi}] not enclosed in [{c_lo}, {c_hi}]")
    return {"q": q, "n": n, "prefixes": len(prefixes), "leaves": len(leaves)}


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
            if not (c_lo <= t_lo and t_hi <= c_hi and (c_hi - c_lo) <= Fraction(1, 1000000000)):
                raise ValueError(f"Forged or loose Base-3 Syracuse enclosure at n={lvl}: caller={[c_lo, c_hi]} vs true={[t_lo, t_hi]}")

    central_checked = 0
    for cv in cert.get("central_value_enclosures", []):
        cq, cm, cxi = _as_bounded_int(cv["q"], "q"), _as_bounded_int(cv["m"], "m"), _as_bounded_int(cv["xi"], "xi")
        if not (3 <= cq <= MAX_WEDGE_Q and cq % 2 == 1 and 1 <= cm <= MAX_CENTRAL_M):
            raise ValueError(f"central_value_enclosures (q={cq}, m={cm}) outside DoS bounds")
        if not (1 <= cxi < cq ** cm) or (cxi % cq == 0):
            raise ValueError(f"Invalid central/ray frequency xi={cxi} mod {cq}^{cm}")
        c_lo, c_hi = q_from(cv["enclosure"][0]), q_from(cv["enclosure"][1])
        t_lo, t_hi = _eval_skew_ray_int128(cq, cm, cxi, 0)[0]
        if not (c_lo <= t_lo and t_hi <= c_hi and (c_hi - c_lo) <= Fraction(1, 1000000000)):
            raise ValueError(f"Forged central/ray enclosure at (q={cq}, m={cm}, xi={cxi})")
        central_checked += 1

    global_trees = [_verify_prefix_partition_and_negbin(gc) for gc in cert.get("global_prefix_certificates", [])]

    crossovers_verified = []
    for item in cert["certified_crossovers"]:
        q = _as_bounded_int(item["q"], "q")
        n_star = _as_bounded_int(item["n_star"], "n_star")
        if not (3 <= q <= MAX_WEDGE_Q and q % 2 == 1 and 2 <= n_star <= MAX_WEDGE_N_STAR):
            raise ValueError(f"Crossover (q={q}, n_*={n_star}) outside [3..{MAX_WEDGE_Q} odd, 2..{MAX_WEDGE_N_STAR}]")
        lo1_prev, hi1_prev = q_from(item["prev_seed1"][0]), q_from(item["prev_seed1"][1])
        lot_prev, hit_prev = q_from(item["prev_seed_top"][0]), q_from(item["prev_seed_top"][1])
        lo1_curr, hi1_curr = q_from(item["curr_seed1"][0]), q_from(item["curr_seed1"][1])
        lot_curr, hit_curr = q_from(item["curr_seed_top"][0]), q_from(item["curr_seed_top"][1])
        if not (lo1_prev <= hi1_prev and lot_prev <= hit_prev and lo1_curr <= hi1_curr and lot_curr <= hit_curr):
            raise ValueError(f"Inverted interval on q={q}")
        if not (hi1_prev < lot_prev):
            raise ValueError(f"At n={n_star-1} for q={q}, seed 1 upper bound not strictly below q-2 lower bound")
        if not (lo1_curr > hit_curr):
            raise ValueError(f"At n_*={n_star} for q={q}, seed 1 lower bound not strictly above q-2 upper bound")

        if not item.get("allow_unverified_intervals_never", False):
            true_1 = _certify_wedge_int128_from_scratch(q, n_star, 1)
            true_t = _certify_wedge_int128_from_scratch(q, n_star, q - 2)
            for (c_lo, c_hi), (t_lo, t_hi), tag in [
                ((lo1_prev, hi1_prev), true_1[n_star - 1], f"q={q},n={n_star-1},c=1"),
                ((lot_prev, hit_prev), true_t[n_star - 1], f"q={q},n={n_star-1},c={q-2}"),
                ((lo1_curr, hi1_curr), true_1[n_star], f"q={q},n={n_star},c=1"),
                ((lot_curr, hit_curr), true_t[n_star], f"q={q},n={n_star},c={q-2}"),
            ]:
                if not (c_lo <= t_lo and t_hi <= c_hi):
                    raise ValueError(f"FORGED_INTERVAL on {tag}: caller [{c_lo}, {c_hi}] does not enclose operator [{t_lo}, {t_hi}]")
            if not (true_1[n_star - 1][1] < true_t[n_star - 1][0] and true_1[n_star][0] > true_t[n_star][1]):
                raise ValueError(f"Operator crossover verification failed at q={q}, n_*={n_star}")
        crossovers_verified.append((q, n_star))

    return {
        "q3_M1_sq": str(norm_sq),
        "q3_exhaustive_checked": len(cert.get("q3_exhaustive_enclosures", {})),
        "central_checked": central_checked,
        "global_prefix_trees": len(global_trees),
        "crossovers": crossovers_verified,
    }


def _gram_dist2(v: list, G: list) -> Fraction:
    acc = Fraction(0, 1)
    for a in range(3):
        for b in range(3):
            acc += v[a] * G[a][b] * v[b]
    return acc


def _min_nn_dist2(G: list, pts: list) -> Fraction:
    best = None
    n = len(pts)
    for i in range(n):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in range(n):
                        if i == j and dx == 0 and dy == 0 and dz == 0:
                            continue
                        v = [pts[j][0] + dx - pts[i][0], pts[j][1] + dy - pts[i][1], pts[j][2] + dz - pts[i][2]]
                        d2 = _gram_dist2(v, G)
                        if d2 <= 0:
                            raise ValueError("Degenerate zero/negative interatomic distance in crystal")
                        if best is None or d2 < best:
                            best = d2
    if best is None:
        raise ValueError("Empty crystal site list")
    return best


def _crystal_radial_and_wl(cryst: dict, cutoff_d2: Fraction, wl_rounds: int, cell_span: int = 2) -> tuple:
    G = [[q_from(x) for x in row] for row in cryst["gram_matrix"]]
    pts = [[q_from(x) for x in pt] for pt in cryst["sites"]]
    n = len(pts)
    adj = [[] for _ in range(n)]
    radial_shells = []
    for i in range(n):
        dlist = []
        for dx in range(-cell_span, cell_span + 1):
            for dy in range(-cell_span, cell_span + 1):
                for dz in range(-1, 2):
                    for j in range(n):
                        if i == j and dx == 0 and dy == 0 and dz == 0:
                            continue
                        v = [pts[j][0] + dx - pts[i][0], pts[j][1] + dy - pts[i][1], pts[j][2] + dz - pts[i][2]]
                        d2 = _gram_dist2(v, G)
                        if d2 <= cutoff_d2:
                            dlist.append(d2)
                            adj[i].append((j, d2))
        radial_shells.append(tuple(sorted(Counter(dlist).items())))

    radial_hist = Counter(radial_shells)
    radial_intensive = {k: Fraction(cnt, n) for k, cnt in radial_hist.items()}

    colors = ["0"] * n
    for _ in range(wl_rounds):
        next_colors = []
        for i in range(n):
            sig = sorted((colors[j], f"{d2.numerator}/{d2.denominator}") for j, d2 in adj[i])
            next_colors.append(hashlib.sha256((colors[i] + "|" + json.dumps(sig)).encode("utf-8")).hexdigest()[:16])
        colors = next_colors
    wl_hist = Counter(colors)
    wl_intensive = {k: Fraction(cnt, n) for k, cnt in wl_hist.items()}
    return radial_intensive, wl_intensive, G, pts


def _universal_cover_nb_loops_per_site(G: list, pts: list, bond_d2: Fraction, loop_len: int) -> Fraction:
    n = len(pts)
    nbrs = [[] for _ in range(n)]
    for i in range(n):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in range(n):
                        if i == j and dx == 0 and dy == 0 and dz == 0:
                            continue
                        v = [pts[j][0] + dx - pts[i][0], pts[j][1] + dy - pts[i][1], pts[j][2] + dz - pts[i][2]]
                        if _gram_dist2(v, G) == bond_d2:
                            nbrs[i].append((j, dx, dy, dz))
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
        rad_a, wl_a, Ga, pts_a = _crystal_radial_and_wl(pair["crystal_a"], blind_d2, wl_rounds, cell_span=3)
        rad_b, wl_b, Gb, pts_b = _crystal_radial_and_wl(pair["crystal_b"], blind_d2, wl_rounds, cell_span=3)
        if rad_a != rad_b:
            raise ValueError(f"Pair `{pair['id']}` radial shells differ inside blind cutoff {blind_d2}")
        if pair.get("require_wl_blind", True) and wl_a != wl_b:
            raise ValueError(f"Pair `{pair['id']}` 1-WL message-passing colors differ at cutoff {blind_d2}")

        dnn_a = _min_nn_dist2(Ga, pts_a)
        dnn_b = _min_nn_dist2(Gb, pts_b)
        if dnn_a != dnn_b:
            raise ValueError(f"Nearest-neighbor bond mismatch on `{pair['id']}`: {dnn_a} != {dnn_b}")
        horizon_ratio_sq = blind_d2 / dnn_a

        # White Dozen qualifying anti-cheese guards:
        #   1. Dimensionless shell horizon R_c / d_NN >= 11/5 = 2.2 (horizon_ratio_sq >= 121/25)
        #   2. Physical bond length d_NN in [13/10, 16/5] A (1.30..3.20 A) AND R_c >= 6 A
        #   3. Explicit `topology_family` capped at <= 3 pairs per parent topology across the suite
        if pair.get("qualifies_white_dozen", False):
            if horizon_ratio_sq < Fraction(121, 25):
                raise ValueError(
                    f"White Dozen horizon ratio too shallow on `{pair['id']}`: "
                    f"(R_c/d_NN)^2 = {horizon_ratio_sq} < 121/25 (require R_c/d_NN >= 11/5)"
                )
            scale_A = q_from(pair["physical_scale_angstrom"])
            dnn_phys_A2 = dnn_a * scale_A * scale_A
            rc_phys_A2 = blind_d2 * scale_A * scale_A
            if not (Fraction(169, 100) <= dnn_phys_A2 <= Fraction(256, 25)):
                raise ValueError(
                    f"Unphysical nearest-neighbor bond scale on `{pair['id']}`: "
                    f"d_NN^2 = {dnn_phys_A2} A^2 outside [1.30^2, 3.20^2] A^2"
                )
            if rc_phys_A2 < Fraction(36, 1):
                raise ValueError(f"White Dozen physical cutoff R_c^2 = {rc_phys_A2} A^2 < 36 A^2 (6.0 A)")
            fam = str(pair.get("topology_family", "")).strip().lower()
            if not fam:
                raise ValueError(f"White Dozen pair `{pair['id']}` missing `topology_family`")
            local_tally[fam] += 1
            if local_tally[fam] > 3:
                raise ValueError(f"White Dozen diversity cap exceeded: >3 pairs in topology_family `{fam}`")

        sep = pair["separator"]
        if sep["kind"] == "nb_loop_per_site":
            bond_d2 = q_from(sep["bond_d2"])
            L = int(sep["loop_len"])
            la = _universal_cover_nb_loops_per_site(Ga, pts_a, bond_d2, L)
            lb = _universal_cover_nb_loops_per_site(Gb, pts_b, bond_d2, L)
            if la == lb:
                raise ValueError(f"Pair `{pair['id']}` did NOT separate on {L}-loops")
            sep_val = f"nb_{L}_loops_per_site:{la}!={lb}"
        elif sep["kind"] == "beyond_cutoff_radial":
            sep_d2 = q_from(sep["sep_cutoff_d2"])
            ra2, _, _, _ = _crystal_radial_and_wl(pair["crystal_a"], sep_d2, 1, cell_span=3)
            rb2, _, _, _ = _crystal_radial_and_wl(pair["crystal_b"], sep_d2, 1, cell_span=3)
            if ra2 == rb2:
                raise ValueError(f"Pair `{pair['id']}` did NOT separate at outer cutoff {sep_d2}")
            sep_val = f"outer_d2_{sep_d2}:split_verified"
        else:
            raise ValueError(f"Unknown separator kind `{sep['kind']}`")
        verified_pairs.append({
            "id": pair["id"],
            "blind_d2": str(blind_d2),
            "rc_over_dnn_sq": str(horizon_ratio_sq),
            "separator": sep_val,
        })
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
        sp, q_val, x, y, z = row[0], q_from(row[1]), int(row[2]), int(row[3]), int(row[4])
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


def _carry_prefix_variance(atoms: list, n_layers: int, layer_height_grid: int, charge_quantum: Fraction) -> Fraction:
    layer_q = [Fraction(0, 1) for _ in range(n_layers)]
    for row in atoms:
        q_val = q_from(row[1])
        z = int(row[4])
        k = z // layer_height_grid
        layer_q[k] += q_val
    if sum(layer_q) != Fraction(0, 1):
        raise ValueError("Crystal supercell is not globally charge-neutral")
    phi = []
    cur = Fraction(0, 1)
    for lq in layer_q:
        step = lq / charge_quantum
        cur += step
        phi.append(cur)
    mean_phi = sum(phi) / Fraction(n_layers, 1)
    return sum((p - mean_phi) * (p - mean_phi) for p in phi)


def verify_so3_ewald_carry_pair(cert: dict) -> dict:
    box = tuple(int(x) for x in cert["box_grid"])
    grid_scale_A = q_from(cert["grid_scale_angstrom"])
    blind_r2 = int(cert["blind_r2"])
    break_r2 = int(cert["break_r2"])
    if not (0 < blind_r2 < break_r2 <= MAX_SO3_BREAK_R2) or any(not (1 <= b <= 128) for b in box):
        raise ValueError("so3_ewald_carry_pair box or break_r2 outside DoS bounds")

    atoms_a = cert["crystal_a"]["atoms"]
    atoms_b = cert["crystal_b"]["atoms"]
    if len(atoms_a) > MAX_SO3_ATOMS or len(atoms_a) != len(atoms_b):
        raise ValueError("Atom count mismatch between Crystal A and Crystal B")

    sp_list = sorted({row[0] for row in atoms_a} | {row[0] for row in atoms_b})
    sp_map = {s: idx for idx, s in enumerate(sp_list)}
    if Counter(row[0] for row in atoms_a) != Counter(row[0] for row in atoms_b):
        raise ValueError("Stoichiometry mismatch between Crystal A and Crystal B")

    balls_a = _extract_balls_grid(atoms_a, box, break_r2, sp_map)
    balls_b = _extract_balls_grid(atoms_b, box, break_r2, sp_map)

    tt_r2 = int(cert["tt_bond_r2"])
    forb_sp = set(cert.get("forbid_homoatomic_tt_species", []))
    if forb_sp:
        va = _check_forbidden_homoatomic_tt(balls_a, atoms_a, forb_sp, tt_r2, sp_map)
        vb = _check_forbidden_homoatomic_tt(balls_b, atoms_b, forb_sp, tt_r2, sp_map)
        if va != 0 or vb != 0:
            raise ValueError(f"Homoatomic T-O-T violation detected (va={va}, vb={vb})")

    ms_a_blind = _so3_ball_multiset_digest(balls_a, blind_r2)
    ms_b_blind = _so3_ball_multiset_digest(balls_b, blind_r2)
    if ms_a_blind != ms_b_blind:
        raise ValueError(f"All-atom SO(3) 3D ball congruence FAILED at r^2={blind_r2}")

    ms_a_break = _so3_ball_multiset_digest(balls_a, break_r2)
    ms_b_break = _so3_ball_multiset_digest(balls_b, break_r2)
    if ms_a_break == ms_b_break:
        raise ValueError(f"Crystals failed to split in SO(3) 3D balls at r^2={break_r2}")

    claimed_min_A = q_from(cert["claimed_min_blind_angstrom"])
    actual_r2_A2 = Fraction(blind_r2, 1) * grid_scale_A * grid_scale_A
    if actual_r2_A2 < claimed_min_A * claimed_min_A:
        raise ValueError(f"Blind radius squared {actual_r2_A2} below claimed ({claimed_min_A})^2")

    n_layers = int(cert["n_layers"])
    layer_h = int(cert["layer_height_grid"])
    q_quant = q_from(cert["layer_charge_quantum"])
    var_a = _carry_prefix_variance(atoms_a, n_layers, layer_h, q_quant)
    var_b = _carry_prefix_variance(atoms_b, n_layers, layer_h, q_quant)
    delta_var = var_b - var_a
    if delta_var != q_from(cert["claimed_delta_carry_variance"]):
        raise ValueError(f"Carry-prefix variance split {delta_var} != claimed {cert['claimed_delta_carry_variance']}")

    pi_lo = Fraction(3141592653, 1000000000)
    ke_lo = Fraction(14399645, 1000000)
    a_perp_A = Fraction(box[0], 1) * grid_scale_A
    ewald_coeff_lo_eV = (Fraction(2, 1) * pi_lo * ke_lo / a_perp_A) * (q_quant * q_quant)
    dE_vac_lo_meV = abs(delta_var) * ewald_coeff_lo_eV * Fraction(1000, 1) - Fraction(1, 1)
    eps_screen = q_from(cert.get("dielectric_screening_eps_r", "4"))
    n_ref_sites = int(cert["reference_dopant_count"])
    dE_scr_per_site_lo_meV = (dE_vac_lo_meV / eps_screen) / Fraction(n_ref_sites, 1)
    min_req_meV = q_from(cert.get("min_screened_meV_per_dopant", "25"))
    if dE_scr_per_site_lo_meV < min_req_meV:
        raise ValueError(f"Screened Ewald split {dE_scr_per_site_lo_meV} meV below required {min_req_meV} meV")

    return {
        "n_atoms": len(atoms_a),
        "blind_r2": blind_r2,
        "break_r2": break_r2,
        "min_blind_A_certified": str(claimed_min_A),
        "var_phi_a": str(var_a),
        "var_phi_b": str(var_b),
        "delta_carry_var": str(delta_var),
        "screened_meV_per_dopant_floor": str(int(dE_scr_per_site_lo_meV)),
    }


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
    cert = json.loads(raw_bytes.decode("utf-8"))
    kind = cert.get("kind")
    if kind not in DISPATCH:
        raise ValueError(f"Unsupported `.cert.json` kind: {kind!r}")
    if kind == "blind_crystal_pair":
        res = verify_blind_crystal_pair(cert, topology_tally=topology_tally)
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
        vault = json.loads(vault_path.read_text(encoding="utf-8"))
        raw_bytes = witness_path.read_bytes()
        raw_sha = hashlib.sha256(raw_bytes).hexdigest()
        matched_slot = None
        for slot_id, meta in vault.get("sealed_bonus_slots", {}).items():
            if meta.get("commitment_sha256") == raw_sha:
                matched_slot = slot_id
                break
        if matched_slot is None:
            raise SystemExit(f"VAULT_MISMATCH: witness sha256={raw_sha} not found in {vault_path.name}")
        doc = json.loads(raw_bytes.decode("utf-8"))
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
