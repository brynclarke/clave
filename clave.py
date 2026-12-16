#!/usr/bin/env python3
"""clave: Unified 12-Car Scoreboard, Preflight & Referee Router (`pilot-touches-rudder`).

Usage:
  python3 -I -B clave.py                            12-Car scoreboard, certificate count & runtime preflight
  python3 -I -B clave.py status                     alias for 12-Car scoreboard & runtime preflight
  python3 -I -B clave.py white [CERT.json ...]      run AST-float-banned rational certificate referee
  python3 -I -B clave.py check                      run 11-stage bare-metal clean-lot rebuild
  python3 -I -B clave.py bench [VERB ...]           run 4-operator complex benchmark suite (F1-F3, lens, info, preflight)
"""

import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys


def show_scoreboard_and_preflight(root: Path) -> int:
    py_ok = sys.version_info >= (3, 9)
    ieee_ok = (math.ldexp(1.0, -1074) > 0.0) and (0.1 + 0.2 != 0.3)
    cc_path = shutil.which("cc") or shutil.which("gcc") or "none"
    sw_ok = (root / "SWITCHBOARD.yaml").is_file()
    manifest = root / "SHA256SUMS"
    n_sealed, n_bad = 0, 0
    if manifest.is_file():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            if line.strip():
                n_sealed += 1
                sha, rel = line.split("  ", 1)
                p = root / rel
                if (not p.is_file()) or hashlib.sha256(p.read_bytes()).hexdigest() != sha:
                    n_bad += 1
    amalg_ok = (root / "exports/operators_onefile.py").is_file()
    seed_certs = sorted((root / "certs").glob("*.cert.json"))
    comm_dir = root / "certs/community"
    comm_certs = sorted(comm_dir.glob("*.cert.json")) if comm_dir.is_dir() else []
    ramp_ok = (root / "SEALED_6DAY_RAMP.json").is_file()

    healthy = py_ok and ieee_ok and sw_ok and ramp_ok and (n_sealed > 0) and (n_bad == 0) and amalg_ok
    state = "OK" if healthy else f"FAULT (hash_mismatches={n_bad})"

    lines = [
        f"clave v0.3-car3 · Preflight [{state}] · Governing Equation: Gamma * x = T * z",
        "  12-Car Jump  : [✓ Car 1] [✓ Car 2] [WHITE Car 3] [Cars 4..6 Pre-Registered] || [Cars 7..12 Open Flight -> keystone.white]",
        f"  Certificates : {len(seed_certs)} ramp seed certs | {len(comm_certs)} community paddock certs (`certs/community/`)",
        f"  Environment  : Python {sys.version.split()[0]} | IEEE-754 subnormals={ieee_ok} | C={os.path.basename(str(cc_path))} | manifest={n_sealed - n_bad}/{n_sealed}",
        "  First PR (5m): see GOOD_FIRST_CERTS.md & examples/mint_*.py",
        "  Verify Proofs: python3 -I -B clave.py white",
        "  Clean Rebuild: python3 -I -B clave.py check",
        "  Cold Bet CLI : python3 -I -B crucible/crucible.py ask",
        "  Operator Lab : python3 -I -B clave.py bench [status|info|lens|preflight]",
    ]
    print("\n".join(lines))
    return 0 if healthy else 1


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parent
    if len(sys.argv) == 1 or sys.argv[1] == "status":
        sys.exit(show_scoreboard_and_preflight(repo_root))
    verb = sys.argv[1]
    if verb == "check":
        sys.exit(subprocess.call(["sh", str(repo_root / "ci/sengu_clean_lot.sh")], cwd=str(repo_root)))
    if verb == "white":
        sys.exit(subprocess.call([sys.executable, "-I", "-B", str(repo_root / "referee/verify_white.py")] + sys.argv[2:], cwd=str(repo_root)))
    if verb in ("help", "--help", "-h"):
        print(__doc__.strip())
        sys.exit(0)
    sys.path.insert(0, str(repo_root))
    import clave_kernel as CK
    if verb == "bench":
        CK.main(sys.argv[2:] or ["status"])
    else:
        CK.main(sys.argv[1:])
