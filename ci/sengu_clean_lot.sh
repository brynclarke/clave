#!/bin/sh
# 11-stage clean-lot bare-metal rebuild & SHA-256 immutability verification
set -eu

SRC_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
CLEAN_LOT="$(mktemp -d /tmp/clave_sengu_XXXXXX)"
META_DIR="$(mktemp -d /tmp/clave_sengu_meta_XXXXXX)"
trap 'rm -rf "$CLEAN_LOT" "$META_DIR"' EXIT

echo "[1/11] Verifying pre-run SHA256SUMS manifest..."
# The lot is filled from what SHA256SUMS lists and nothing else (plus the manifest and .git).
# In the lot, SHA256SUMS must list every non-.git file once with a matching digest, here and
# again at [11/11], and must match git ls-files wherever a git index tracks it. A .git that
# git cannot read stops the lot; a copy with no index passes with one notice.
cd "$SRC_ROOT"
cut -c67- SHA256SUMS | while IFS= read -r f; do
    case "$f" in ''|/*|..|../*|*/..|*/../*) echo "SHA256SUMS: unusable path: '$f'" >&2; exit 1 ;; esac
    if [ -L "$f" ]; then echo "SHA256SUMS: symbolic link, not copied: '$f'" >&2; exit 1; fi
    mkdir -p "$CLEAN_LOT/$(dirname -- "$f")"
    cp -p -- "$f" "$CLEAN_LOT/$f"
done
cp -p SHA256SUMS "$CLEAN_LOT/"
if [ -e .git ]; then cp -R .git "$CLEAN_LOT/"; fi
cd "$CLEAN_LOT"
sha256sum -c --quiet SHA256SUMS
# Sound the working files on disk in CLEAN_LOT in every mode (clone, worktree, submodule, vendored, or export),
# and compare against git ls-files whenever a repository tracks this tree.
cut -c67- SHA256SUMS | LC_ALL=C sort >"$META_DIR/listed.raw"
LC_ALL=C sort -u "$META_DIR/listed.raw" >"$META_DIR/listed.u"
uniq -d "$META_DIR/listed.raw" >"$META_DIR/dups"
find . -path ./.git -prune -o ! -type d ! -path ./SHA256SUMS -print | sed 's|^\./||' | LC_ALL=C sort -u >"$META_DIR/disk.u"

INDEX_AT="$SRC_ROOT"
if [ -d .git ]; then INDEX_AT="$CLEAN_LOT"; fi
if [ ! -e "$SRC_ROOT/.git" ] && ! git -C "$INDEX_AT" ls-files --error-unmatch SHA256SUMS >/dev/null 2>&1; then
    LC_ALL=C comm -23 "$META_DIR/disk.u" "$META_DIR/listed.u" >"$META_DIR/dsk_unlisted"
    LC_ALL=C comm -13 "$META_DIR/disk.u" "$META_DIR/listed.u" >"$META_DIR/lst_missing"
    if [ -s "$META_DIR/dsk_unlisted" ] || [ -s "$META_DIR/lst_missing" ] || [ -s "$META_DIR/dups" ]; then
        echo "SHA256SUMS and the exported clean-lot files differ:" >&2
        sed 's/^/  on disk, not listed: /' "$META_DIR/dsk_unlisted" >&2
        sed 's/^/  listed, not on disk: /' "$META_DIR/lst_missing" >&2
        sed 's/^/  listed twice: /' "$META_DIR/dups" >&2
        exit 1
    fi
    echo "SHA256SUMS: digests and disk-file bijection verified; git-index coverage unverified (no git repository tracks $SRC_ROOT/SHA256SUMS)"
else
    if ! git -C "$INDEX_AT" rev-parse --is-inside-work-tree >/dev/null; then
        echo "SHA256SUMS: cannot compare against tracked paths; no git index at $SRC_ROOT" >&2
        exit 1
    fi
    git -C "$INDEX_AT" -c core.quotePath=off ls-files | grep -vx SHA256SUMS | LC_ALL=C sort -u >"$META_DIR/tracked.u"
    LC_ALL=C comm -23 "$META_DIR/tracked.u" "$META_DIR/listed.u" >"$META_DIR/trk_unlisted"
    LC_ALL=C comm -13 "$META_DIR/tracked.u" "$META_DIR/listed.u" >"$META_DIR/lst_untracked"
    LC_ALL=C comm -23 "$META_DIR/disk.u" "$META_DIR/listed.u" | LC_ALL=C comm -23 - "$META_DIR/trk_unlisted" >"$META_DIR/dsk_untracked"
    if [ -s "$META_DIR/trk_unlisted" ] || [ -s "$META_DIR/lst_untracked" ] || [ -s "$META_DIR/dsk_untracked" ] || [ -s "$META_DIR/dups" ]; then
        echo "SHA256SUMS and the clean-lot tree differ:" >&2
        sed 's/^/  tracked, not listed: /' "$META_DIR/trk_unlisted" >&2
        sed 's/^/  listed, not tracked: /' "$META_DIR/lst_untracked" >&2
        sed 's/^/  untracked on disk, not listed: /' "$META_DIR/dsk_untracked" >&2
        sed 's/^/  listed twice: /' "$META_DIR/dups" >&2
        exit 1
    fi
fi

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
PYTHONDONTWRITEBYTECODE=1 python3 -I -B quaternion_hecke/x30_7_sexagesimal_hinge.py --self-check
PYTHONDONTWRITEBYTECODE=1 python3 -I -B quaternion_hecke/build_t5_level11.py >/dev/null
PYTHONDONTWRITEBYTECODE=1 python3 -I -B examples/unitary_jewels.py --self-check
PYTHONDONTWRITEBYTECODE=1 python3 -I -B examples/pauling_ice_clathrate_loops.py --self-check
PYTHONDONTWRITEBYTECODE=1 python3 -I -B examples/zugzwang_triangulation_parlor.py --self-check
PYTHONDONTWRITEBYTECODE=1 python3 -I -B -m unittest discover -s tests

echo "[10/11] Running 18-probe adversarial security & anti-forgery regression suite..."
PYTHONDONTWRITEBYTECODE=1 python3 -I -B ci/verify_peer_probes.py

echo "[11/11] Verifying post-run SHA256SUMS immutability..."
sha256sum -c --quiet SHA256SUMS
find . -path ./.git -prune -o ! -type d ! -path ./SHA256SUMS -print | sed 's|^\./||' | LC_ALL=C sort -u >"$META_DIR/post_disk.u"
LC_ALL=C comm -23 "$META_DIR/post_disk.u" "$META_DIR/listed.u" >"$META_DIR/post_created"
if [ -s "$META_DIR/post_created" ]; then
    echo "CLEAN_LOT post-run immutability violated by newly created files:" >&2
    sed 's/^/  created during run, not listed: /' "$META_DIR/post_created" >&2
    exit 1
fi
echo "CLEAN_LOT_REBUILD_OK (11/11 stages passed, 0 byte mutations)"
