#!/bin/sh
# 11-stage clean-lot bare-metal rebuild & SHA-256 immutability verification
set -eu

SRC_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
CLEAN_LOT="$(mktemp -d /tmp/clave_sengu_XXXXXX)"
trap 'rm -rf "$CLEAN_LOT"' EXIT

cp -R "$SRC_ROOT"/. "$CLEAN_LOT"/
cd "$CLEAN_LOT"

echo "[1/11] Verifying pre-run SHA256SUMS manifest..."
sha256sum -c --quiet SHA256SUMS

echo "[2/11] Running runtime preflight, C99/Python bit-parity & standalone 1-file check..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B clave.py >/dev/null
PYTHONDONTWRITEBYTECODE=1 python3 -I -B clave.py bench preflight
PYTHONDONTWRITEBYTECODE=1 python3 -I -B ci/build_amalgamation.py --verify-only

echo "[3/11] Running four lane operators & cross-lane modulo-T seam checks..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B lanes/wheel.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B lanes/dial.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B lanes/field.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B lanes/mirror.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B lanes/seams.py --selftest

echo "[4/11] Verifying external published baselines (Syracuse q=3, IZA SOD/CRS, PESPlib, Farey 1/q)..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B harbors/verify_harbors.py

echo "[5/11] Verifying hash-chained interval scoring & 4-lane generator invariants..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B crucible/crucible.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B crucible/canons_quartet.py

echo "[6/11] Running negative-result guards, counterexample search & boundary perturbation..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B scars/run_scars.py
PYTHONDONTWRITEBYTECODE=1 python3 -I -B scars/eleusis_prober.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B scars/orbit_swap.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B scars/prescribed_burn.py --selftest

echo "[7/11] Running 7-gate repository referee, numerical drift classifier & live claim audit..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B referee/clave_referee.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B referee/compare_runs.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B referee/spot_audit.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B referee/iykyk_ledger.py selftest >/dev/null

echo "[8/11] Verifying zero-dependency standalone export utilities..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B exports/dds_spur_probe.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B exports/pesp_timetable_eval.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B exports/crystal_horizon_probe.py --selftest
PYTHONDONTWRITEBYTECODE=1 python3 -I -B exports/operators_onefile.py --selftest

echo "[9/11] Running AST-float-banned rational certificate referee (verify_white.py)..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B referee/verify_white.py
PYTHONDONTWRITEBYTECODE=1 python3 -I -B referee/verify_white.py --selftest-so3
PYTHONDONTWRITEBYTECODE=1 python3 -I -B -m unittest discover -s tests

echo "[10/11] Running 18-probe adversarial security & anti-forgery regression suite..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B ci/verify_peer_probes.py

echo "[11/11] Verifying post-run SHA256SUMS immutability..."
sha256sum -c --quiet SHA256SUMS
echo "CLEAN_LOT_REBUILD_OK (11/11 stages passed, 0 byte mutations)"
