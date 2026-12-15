#!/usr/bin/env python3
"""verify_peer_probes.py — Active Regression Suite Against All 18 Adversarial & Cross-Read Probes."""

from collections import Counter
import copy
import glob
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import clave_kernel as CK  # noqa: E402
from crucible import crucible as CR  # noqa: E402
from lanes import dial as DL  # noqa: E402
from lanes import seams as SM  # noqa: E402
from referee import compare_runs as CMP  # noqa: E402
from referee import iykyk_ledger as IYK  # noqa: E402
from referee import verify_white as VW  # noqa: E402


def main() -> int:
    # Probe 1: `while True:` kernel in `_load_recombine_fn` MUST be rejected!
    inf_src = "import math, cmath\ndef recombine_bond(P, tau_list, F_list, deg_v, deg_u):\n    while True:\n        P = P + 1\n    return 0.5\n"
    try:
        CK._load_recombine_fn(inf_src)
        raise AssertionError("EXPLOIT_OPEN: `while True` kernel was accepted!")
    except ValueError:
        pass

    # Probe 2: CPU-bomb bounded `for` loop MUST be killed by 2.0s subprocess timeout!
    bomb_src = "import math, cmath\ndef recombine_bond(P, tau_list, F_list, deg_v, deg_u):\n    acc = 0.0\n    for i in range(1000000000):\n        acc += 0.5\n    return 0.5\n"
    try:
        CK._load_recombine_fn(bomb_src)
        raise AssertionError("EXPLOIT_OPEN: billion-step loop bypassed subprocess timeout!")
    except ValueError:
        pass

    # Probe 3: Editing `F1` standing loss in memory (at gen=0 OR forged gen=1!) MUST fail `verify_frontier_object`!
    fr = CK.get_frontier(verify_seal=True)
    fr["records"]["F1"]["loss"] = 1.0
    fr["genesis_sha"] = CK.frontier_seal_digest(fr)
    try:
        CK.verify_frontier_object(fr)
        raise AssertionError("EXPLOIT_OPEN: self-recomputed generation-0 seal was accepted!")
    except ValueError:
        pass

    fr_gen1 = CK.get_frontier(verify_seal=True)
    g0_snap = copy.deepcopy(fr_gen1)
    fr_gen1["generation"] = 1
    fr_gen1["parent_sha"] = g0_snap["genesis_sha"]
    fr_gen1["ancestry"] = [g0_snap]
    fr_gen1["records"]["F1"]["loss"] = 1.0  # forged loss not matching witness!
    fr_gen1["genesis_sha"] = CK.frontier_seal_digest(fr_gen1)
    try:
        CK.verify_frontier_object(fr_gen1)
        raise AssertionError("EXPLOIT_OPEN: forged generation-1 post-genesis frontier was accepted!")
    except ValueError:
        pass

    # Probe 4: Shape-conditional F2 bomb (`if len(tau_list) == 4` or cumulative multi-call stall) MUST be rejected!
    shape_bomb = (
        "import math, cmath\n"
        "def recombine_bond(P, tau_list, F_list, deg_v, deg_u):\n"
        "    acc = 0.25\n"
        "    if len(tau_list) >= 4:\n"
        "        for i in range(1000000000):\n"
        "            acc = 0.25\n"
        "    return acc\n"
    )
    try:
        CK._load_recombine_fn(shape_bomb)
        raise AssertionError("EXPLOIT_OPEN: shape-conditional len>=4 bomb bypassed F2 validation!")
    except ValueError:
        pass

    # Also test cumulative budget guard when individual calls take ~3ms x 1000 calls > 2.0s
    cum_bomb = (
        "import math, cmath\n"
        "def recombine_bond(P, tau_list, F_list, deg_v, deg_u):\n"
        "    acc = 0.25\n"
        "    for i in range(45000):\n"
        "        acc = 0.5 * math.sin(acc) + 0.25\n"
        "    return 0.25\n"
    )
    try:
        CK.eval_f2_ring_kernel(cum_bomb)
        raise AssertionError("EXPLOIT_OPEN: cumulative multi-call stall bypassed eval_f2_ring_kernel budget!")
    except ValueError:
        pass

    # Probe 5: Holdout seeds MUST vary cryptographically with candidate witness!
    s_pub = CK.fresh_seeds(128)
    s_h1 = CK.holdout_seeds_for_witness([[12, 4, 0], [13, 7, 0]], 128)
    s_h2 = CK.holdout_seeds_for_witness([[12, 4, 1], [13, 7, 0]], 128)
    assert s_h1 != s_pub and s_h1 != s_h2

    # Probe 6: Unified `clave.py status` and `clave.py bench info` MUST work AND leak 0 `/tmp/clave31_*` dirs!
    before = set(glob.glob("/tmp/clave31_*"))
    subprocess.run([sys.executable, "-I", "-B", str(ROOT / "clave.py"), "status"], check=True, capture_output=True)
    subprocess.run([sys.executable, "-I", "-B", str(ROOT / "clave.py"), "bench", "info"], check=True, capture_output=True)
    after = set(glob.glob("/tmp/clave31_*"))
    assert not (after - before), f"EXPLOIT_OPEN: leaked temp dirs {after - before}"

    # Probe 7: `crucible/crucible.py` MUST NOT contain plaintext answers (`9/14`, `0.999720`, `1.000092`, `debrief`)!
    cruc_raw = (ROOT / "crucible/crucible.py").read_text(encoding="utf-8")
    for leak_tok in ("9/14", "0.999720", "1.000092", "0.571429", '"debrief"'):
        assert leak_tok not in cruc_raw, f"EXPLOIT_OPEN: cold-track plaintext `{leak_tok}` leaked in crucible.py!"
    try:
        CR.seal_blob("q9_n=63", "secret")
        raise AssertionError("EXPLOIT_OPEN: 1-integer vault key accepted!")
    except ValueError:
        pass
    with tempfile.TemporaryDirectory(prefix="probe_cruc_") as td:
        env = {**os.environ, "CLAVE_HOME": td, "PYTHONDONTWRITEBYTECODE": "1"}
        subprocess.run([sys.executable, "-I", "-B", str(ROOT / "crucible/crucible.py"), "ask", "wheel_staircase_vec8"], env=env, check=True, capture_output=True)
        subprocess.run([sys.executable, "-I", "-B", str(ROOT / "crucible/crucible.py"), "bet", "wheel_staircase_vec8", "0.330", "0.336"], env=env, check=True, capture_output=True)
        out_s = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "crucible/crucible.py"), "settle", "wheel_staircase_vec8"], env=env, check=True, capture_output=True, text=True).stdout
        assert "PASS" in out_s

    # Probe 8: Dimensionless Rite-VII EDI separation ratio MUST exceed 100x + cubic slope 3/2!
    edi = SM.verify_edi_dimensionless_horizon()
    soft = SM.verify_cubic_softness_seam()
    assert edi["ratio_r6_over_r5"] > 100.0 and soft["dpsi_0"] == "3/2"

    # Probe 9: Forged `9@63` AND forged `513@329` (n_* > 100, live_recompute omitted!) MUST BOTH be rejected!
    c3 = json.loads((ROOT / "certs/car03_syracuse_wedge_seed.cert.json").read_text(encoding="utf-8"))
    forged_9 = copy.deepcopy(c3)
    forged_9["certified_crossovers"] = [forged_9["certified_crossovers"][0]]
    forged_9["certified_crossovers"][0]["curr_seed1"] = ["99/100", "100/100"]
    forged_9["certified_crossovers"][0]["curr_seed_top"] = ["1/100", "2/100"]
    try:
        VW.verify_syracuse_wedge_rational(forged_9)
        raise AssertionError("EXPLOIT_OPEN: `verify_white.py` accepted forged 9@63 interval!")
    except ValueError:
        pass

    forged_513 = copy.deepcopy(c3)
    for it in forged_513["certified_crossovers"]:
        if it["q"] == 513:
            forged_513["certified_crossovers"] = [it]
            break
    forged_513["certified_crossovers"][0].pop("live_recompute", None)
    forged_513["certified_crossovers"][0]["curr_seed1"] = ["99/100", "100/100"]
    forged_513["certified_crossovers"][0]["curr_seed_top"] = ["1/100", "2/100"]
    forged_513["certified_crossovers"][0]["prev_seed1"] = ["1/100", "2/100"]
    forged_513["certified_crossovers"][0]["prev_seed_top"] = ["99/100", "100/100"]
    try:
        VW.verify_syracuse_wedge_rational(forged_513)
        raise AssertionError("EXPLOIT_OPEN: `verify_white.py` accepted forged 513@329 (n>100) interval!")
    except ValueError:
        pass

    # Probe 10: Forged Base-3 Syracuse exhaustive level-2 interval MUST be rejected!
    forged_q3 = copy.deepcopy(c3)
    forged_q3["certified_crossovers"] = []
    forged_q3["q3_exhaustive_enclosures"]["2"] = ["390000000000/1000000000000", "390000000001/1000000000000"]
    try:
        VW.verify_syracuse_wedge_rational(forged_q3)
        raise AssertionError("EXPLOIT_OPEN: `verify_white.py` accepted forged Base-3 Syracuse level-2 value!")
    except ValueError:
        pass

    # Probe 11: Zero-float MIR/CG Cut DAG derives exact bound=45 AND rejects non-integer cycle coeff & spoofed PESPlib!
    mir_cert = {
        "kind": "pesp_farkas_dual",
        "period_T": 60,
        "n_events": 3,
        "arcs": [[1, 0, 1, 25, 45, 1], [2, 1, 2, 25, 45, 1], [3, 2, 0, 25, 45, 1]],
        "cg_mir_dag": {
            "kirchhoff_cycles": [{"id": "k0", "signed_arcs": [[1, 1], [2, 1], [3, 1]]}],
            "steps": [
                {"cycle_eq_weights": {"k0": "1/60"}, "rounding": "mir"},
                {"cycle_eq_weights": {"k0": "-1/60"}, "rounding": "mir"},
                {"prior_cut_weights": {"0": "45", "1": "45"}, "rounding": "none"},
            ],
            "final_step": 2,
        },
        "claimed_lower_bound": "45",
    }
    assert VW.verify_pesp_farkas_dual(mir_cert)["certified_lower_bound"] == "45"

    bad_mir = copy.deepcopy(mir_cert)
    bad_mir["cg_mir_dag"]["steps"][0]["cycle_eq_weights"]["k0"] = "1/40"
    try:
        VW.verify_pesp_farkas_dual(bad_mir)
        raise AssertionError("EXPLOIT_OPEN: non-integer cycle coefficient accepted in MIR rounding!")
    except ValueError:
        pass

    spoof_pesp = copy.deepcopy(mir_cert)
    spoof_pesp["pesplib_instance"] = "R1L1"
    try:
        VW.verify_pesp_farkas_dual(spoof_pesp)
        raise AssertionError("EXPLOIT_OPEN: 3-node graph accepted as official PESPlib R1L1!")
    except ValueError:
        pass

    # Probe 12: Prefix-tree partition missing 1 leaf OR forged central value phi_15(1) MUST be rejected!
    bad_tree = copy.deepcopy(c3)
    bad_tree["certified_crossovers"] = []
    bad_tree["global_prefix_certificates"][0]["surviving_leaves"].pop()
    try:
        VW.verify_syracuse_wedge_rational(bad_tree)
        raise AssertionError("EXPLOIT_OPEN: incomplete prefix-tree cover accepted!")
    except ValueError:
        pass

    bad_cv = copy.deepcopy(c3)
    bad_cv["certified_crossovers"] = []
    bad_cv["central_value_enclosures"][0]["enclosure"] = ["1/10", "100000001/1000000000"]
    try:
        VW.verify_syracuse_wedge_rational(bad_cv)
        raise AssertionError("EXPLOIT_OPEN: forged central value phi_15(1) accepted!")
    except ValueError:
        pass

    # Probe 13: White Dozen anti-cheese guards MUST reject 50 A lattice inflation & >3 same-topology pairs!
    c5 = json.loads((ROOT / "certs/car05_blind_crystal_seed.cert.json").read_text(encoding="utf-8"))
    cheese_scale = copy.deepcopy(c5)
    cheese_scale["pairs"][1]["qualifies_white_dozen"] = True
    cheese_scale["pairs"][1]["physical_scale_angstrom"] = "50"
    cheese_scale["pairs"][1]["topology_family"] = "hex_tetrahedral_ice"
    try:
        VW.verify_blind_crystal_pair(cheese_scale)
        raise AssertionError("EXPLOIT_OPEN: artificial 50 A lattice inflation accepted for White Dozen!")
    except ValueError:
        pass

    valid_wd = {"kind": "blind_crystal_pair", "pairs": [copy.deepcopy(c5["pairs"][1])]}
    valid_wd["pairs"][0]["qualifies_white_dozen"] = True
    valid_wd["pairs"][0]["physical_scale_angstrom"] = "9/2"
    valid_wd["pairs"][0]["topology_family"] = "hex_tetrahedral_ice"
    tally = Counter({"hex_tetrahedral_ice": 3})
    try:
        VW.verify_blind_crystal_pair(valid_wd, topology_tally=tally)
        raise AssertionError("EXPLOIT_OPEN: 4th pair in same topology_family bypassed diversity cap!")
    except ValueError:
        pass

    # Probe 14: `scars/run_scars.py` MUST fail if `lanes/` is deleted!
    with tempfile.TemporaryDirectory(prefix="probe_scars_") as td:
        sub = Path(td) / "repo"
        shutil.copytree(ROOT / "scars", sub / "scars")
        shutil.copytree(ROOT / "referee", sub / "referee")
        shutil.copy2(ROOT / "clave_kernel.py", sub / "clave_kernel.py")
        # Deliberately omit `lanes/`!
        rc_no_lanes = subprocess.run([sys.executable, "-I", "-B", str(sub / "scars/run_scars.py")], capture_output=True).returncode
        assert rc_no_lanes != 0, "EXPLOIT_OPEN: scars/run_scars.py still passed with `lanes/` deleted!"

    # Probe 15: `lanes/dial.py` motif MUST have exactly 2 true automorphism orbits AND separate 2/2 at R_min=2!
    motif = DL.build_two_orbit_cubic_motif()
    assert DL.automorphism_orbit_count(motif) == 2
    assert len({DL.coordination_sequence(motif, v, 2) for v in range(len(motif))}) == 2

    # Probe 16: `compare_runs.py` MUST flag BOTH doubling of 2.3e-13 AND 18% cut in 4.914e-6 gap as SNAPPED!
    rep_cmp = {
        r["path"]: r["state"]
        for r in CMP.compare_trees(
            {"tiny": 2.3e-13, "gap": 4.914e-6, "ulp": 1.0},
            {"tiny": 4.6e-13, "gap": 4.02948e-6, "ulp": 1.0 + 2e-16},
        )
    }
    assert rep_cmp["root.tiny"] == "SNAPPED" and rep_cmp["root.gap"] == "SNAPPED" and rep_cmp["root.ulp"] == "THERMAL_FLEX"

    # Probe 17: `iykyk_ledger.py` MUST NOT carry retracted unique-base-9 claim OR plaintext private witnesses!
    iyk_raw = (ROOT / "referee/iykyk_ledger.py").read_text(encoding="utf-8")
    assert "unique_catalan_inversion" not in iyk_raw and "solitary 9:8 resonance" not in iyk_raw
    for entry in IYK.CULTURAL_ROSETTA_ATLAS:
        if entry["rank"] == 0:
            assert "witness" not in entry and "math_operator" not in entry

    # Probe 18: FS-isolated F2 subprocess MUST block `open` / file reads even if attempted!
    assert "open" not in CK._SAFE_BUILTINS and "__import__" not in CK._SAFE_BUILTINS

    print(
        f"PEER_PROBES_18_OF_18_CLOSED (513@329_recompute_ok=True, zero_crucible_leak=True, "
        f"dial_2orbit_exact=True, rel_tol_ok=True, f2_fs_iso_ok=True)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
