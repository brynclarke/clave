#!/usr/bin/env python3
"""Repository Architecture & Reproducibility Referee.

Enforces 7 concrete software and scientific invariants across the repository:
  1. Stdlib-Only AST Import Closure (Python 3.9+ compatible)
  2. Onboarding Track & Path Integrity (`SWITCHBOARD.yaml`)
  3. Compact Reference Implementation Cap (`lanes/*.py` <= 150 lines)
  4. Seeded Determinism (bans unseeded global RNG calls inside `lanes/`)
  5. Vertex/Arc Relabeling Invariance across 20 random permutations
  6. Null-Baseline, Residual & Subgroup Reversal Claim Schema Checks
  7. Standalone Zero-Jargon Export Isolation (`exports/*.py`)
"""

import ast
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from lanes.dial import build_two_orbit_cubic_motif, minimal_separation_horizon, permute_graph  # noqa: E402
from lanes.field import maxplus_critical_cycle_mean, permute_arcs  # noqa: E402

LORE_TOKENS = ("clave", "iykyk", "clathrate", "wormhole", "louisiane", "drei-glaser", "crucible")

FALLBACK_STDLIB_39 = {
    "__future__", "abc", "argparse", "array", "ast", "atexit", "base64", "bisect", "cmath", "collections", "concurrent", "copy",
    "csv", "ctypes", "dataclasses", "datetime", "decimal", "enum", "fractions",
    "functools", "glob", "gzip", "hashlib", "heapq", "hmac", "importlib", "inspect",
    "io", "itertools", "json", "logging", "math", "operator", "os", "pathlib",
    "pickle", "platform", "pprint", "queue", "random", "re", "secrets", "shlex",
    "shutil", "signal", "socket", "sqlite3", "stat", "statistics", "string",
    "struct", "subprocess", "sys", "tempfile", "textwrap", "threading", "time",
    "timeit", "traceback", "types", "typing", "unittest", "urllib", "uuid",
    "warnings", "wave", "weakref", "xml", "zipfile", "zlib",
}
STDLIB_NAMES = set(getattr(sys, "stdlib_module_names", FALLBACK_STDLIB_39)) | FALLBACK_STDLIB_39 | set(sys.builtin_module_names)


def parse_simple_yaml_paths(yaml_text: str) -> list:
    paths = []
    for raw in yaml_text.splitlines():
        line = raw.strip()
        if line.startswith("- ") or line.startswith("entry:"):
            val = line.split(":", 1)[1].strip() if line.startswith("entry:") else line[2:].strip()
            paths.append(val)
    return paths


def check_switchboard(root: Path) -> list:
    sw = root / "SWITCHBOARD.yaml"
    if not sw.is_file():
        return ["missing SWITCHBOARD.yaml"]
    txt = sw.read_text(encoding="utf-8")
    errs = []
    for idx, line in enumerate(txt.splitlines(), 1):
        if line.startswith(" ") and (len(line) - len(line.lstrip(" "))) % 2 != 0:
            errs.append(f"SWITCHBOARD.yaml line {idx}: odd indentation")
    for rel in parse_simple_yaml_paths(txt):
        if not (root / rel).exists():
            errs.append(f"SWITCHBOARD broken path: {rel}")
    return errs


def check_ast_imports_and_line_caps(root: Path) -> list:
    local_mods = {p.stem for p in root.rglob("*.py")} | {
        "lanes", "harbors", "crucible", "scars", "referee", "exports", "tests", "examples", "ci",
    }
    errs = []
    for pf in sorted(root.rglob("*.py")):
        if pf.name == "iykyk_ledger.py":
            continue
        src = pf.read_text(encoding="utf-8")
        if pf.parent.name == "lanes" and pf.name != "__init__.py":
            n_lines = len(src.splitlines())
            if n_lines > 150:
                errs.append(f"{pf.name}: {n_lines} lines exceeds 150-line reference module cap")
        tree = ast.parse(src, filename=str(pf))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    top = a.name.split(".")[0]
                    if top not in STDLIB_NAMES and top not in local_mods:
                        errs.append(f"{pf.name}: non-stdlib module {top}")
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                top = node.module.split(".")[0]
                if top not in STDLIB_NAMES and top not in local_mods:
                    errs.append(f"{pf.name}: non-stdlib module {top}")
            if pf.parent.name == "lanes" and isinstance(node, ast.Attribute):
                if isinstance(node.value, ast.Name) and node.value.id == "random" and node.attr in ("random", "shuffle", "randint"):
                    errs.append(f"{pf.name}: global unseeded random.{node.attr} forbidden (use random.Random(seed))")
    return errs


def check_relabeling_invariance() -> list:
    errs = []
    motif = build_two_orbit_cubic_motif()
    arcs_5 = [(0, 0, 2.0, 1), (0, 1, 5.0, 1), (1, 0, 3.0, 2), (1, 1, 3.0, 1)]
    for seed in range(1, 21):
        if minimal_separation_horizon(permute_graph(motif, seed), 6) != 2:
            errs.append(f"Dial permutation drift at seed {seed}")
        c_s, res_s = maxplus_critical_cycle_mean(2, permute_arcs(2, arcs_5, seed))
        if abs(c_s - 3.0) > 1e-12 or res_s > 1e-12:
            errs.append(f"Field permutation drift at seed {seed}")
    return errs


def check_standalone_exports(root: Path) -> list:
    exp_dir = root / "exports"
    py_exports = sorted(p for p in exp_dir.glob("*.py"))
    errs = []
    if len(py_exports) < 3:
        errs.append("exports/ requires >= 3 standalone utility modules")
    for pf in py_exports:
        src = pf.read_text(encoding="utf-8")
        low = src.lower()
        for tok in LORE_TOKENS:
            if tok in low:
                errs.append(f"exports/{pf.name} leaks project-internal token '{tok}'")
        tree = ast.parse(src, filename=str(pf))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.split(".")[0] not in STDLIB_NAMES:
                        errs.append(f"exports/{pf.name} imports non-stdlib module '{a.name}'")
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module.split(".")[0] not in STDLIB_NAMES:
                    errs.append(f"exports/{pf.name} imports internal module '{node.module}'")
    return errs


def audit_claim_record(rec: dict) -> list:
    issues = []
    for req in ("apricot_null_baseline", "intra_group_positive_fraction", "worst_case_disconfirming_gap", "equation_residual"):
        if rec.get(req) is None:
            issues.append(f"brady_missing_{req}")
    if issues:
        return issues
    if abs(float(rec["equation_residual"])) > 1e-6:
        issues.append("coyote_stalled_residual")
    if float(rec["headline_metric"]) > 0.35 and float(rec["intra_group_positive_fraction"]) <= 0.50:
        issues.append("simpson_group_reversal")
    if abs(float(rec["apricot_null_baseline"])) >= abs(float(rec["headline_metric"])) - 1e-4:
        issues.append("apricot_null_ties_or_wins")
    if (float(rec["val_R"]) < 1.0) != (float(rec["val_2R"]) < 1.0):
        issues.append("cone_slope_padding_flip")
    return issues


def selftest() -> int:
    all_errs = (
        check_switchboard(ROOT)
        + check_ast_imports_and_line_caps(ROOT)
        + check_relabeling_invariance()
        + check_standalone_exports(ROOT)
    )
    assert all_errs == [], f"Referee errors: {all_errs}"
    bad = {
        "headline_metric": 0.59,
        "apricot_null_baseline": 0.60,
        "intra_group_positive_fraction": 0.40,
        "worst_case_disconfirming_gap": -0.31,
        "equation_residual": 0.12,
        "val_R": 0.9822,
        "val_2R": 1.0133,
    }
    assert len(audit_claim_record(bad)) == 4
    print("REFEREE_7GATE_OK (imports_py39+, switchboard, <=150L_lanes, 20seed_determinism, relabel_invariance, claim_schema, standalone_exports)")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 referee/clave_referee.py --selftest")
