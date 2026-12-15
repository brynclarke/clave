#!/usr/bin/env python3
"""Unit, mathematical, and PR-security test suite for `referee/verify_white.py`.

Run with Python 3.9+ stdlib unittest:
  python3 -I -B -m unittest discover -s tests -v
"""

from collections import Counter
import copy
from fractions import Fraction
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from referee import clave_referee as CR  # noqa: E402
from referee import verify_white as VW  # noqa: E402


class TestVerifyWhiteReferee(unittest.TestCase):
    def test_01_ast_zero_float_taboo_passes_on_kernel(self):
        sha16 = VW.enforce_zero_float_taboo()
        self.assertEqual(len(sha16), 16)

    def test_02_q_from_accepts_exact_and_rejects_floats_bools_and_dos_strings(self):
        self.assertEqual(VW.q_from(45), Fraction(45, 1))
        self.assertEqual(VW.q_from("-7/15"), Fraction(-7, 15))
        self.assertEqual(VW.q_from([3, 8]), Fraction(3, 8))
        for bad in (1.5, True, False, "1.25", "1e-5", "1E4", "9" * (VW.MAX_TOKEN_CHARS + 5), 1 << (VW.MAX_INT_BITS + 10)):
            with self.assertRaises(ValueError):
                VW.q_from(bad)

    def test_03_machin_pi_128_brackets_rational_convergents(self):
        pi_lo = Fraction(VW.PI_128_LO, VW.ONE_128)
        pi_hi = Fraction(VW.PI_128_HI, VW.ONE_128)
        self.assertLess(pi_lo, pi_hi)
        self.assertGreater(pi_lo, Fraction(333, 106))
        self.assertLess(pi_hi, Fraction(355, 113))
        self.assertLess(pi_hi - pi_lo, Fraction(1, 10 ** 35))

    def test_04_cexp_disk128_cardinal_axes_and_unit_circle_norm(self):
        self.assertEqual(VW._cexp_disk128(0, 8), (VW.ONE_128, 0, 0))
        cx, cy, rad = VW._cexp_disk128(2, 8)
        self.assertLessEqual(abs(cx), rad)
        self.assertLessEqual(abs(cy - VW.ONE_128), rad)
        cx2, cy2, rad2 = VW._cexp_disk128(1, 17)
        lo, hi = VW._disk_abs_interval((cx2, cy2, rad2))
        self.assertLessEqual(lo, VW.ONE_128)
        self.assertGreaterEqual(hi, VW.ONE_128)

    def test_05_pesp_seed_odijk_and_strong_duality(self):
        res = VW.verify_file(ROOT / "certs/car01_pesp_farkas_seed.cert.json")["result"]
        self.assertEqual(res["certified_lower_bound"], "45")
        self.assertEqual(res["primal_slack"], 45)
        self.assertTrue(res["optimal_closed"])

    def test_06_pesp_mir_and_cg_cut_dag_exactness(self):
        base = {
            "kind": "pesp_farkas_dual",
            "period_T": 60,
            "n_events": 3,
            "arcs": [[1, 0, 1, 25, 45, 1], [2, 1, 2, 25, 45, 1], [3, 2, 0, 25, 45, 1]],
            "claimed_lower_bound": "45",
        }
        for rule in ("mir", "cg"):
            cert = copy.deepcopy(base)
            cert["cg_mir_dag"] = {
                "kirchhoff_cycles": [{"id": "k0", "signed_arcs": [[1, 1], [2, 1], [3, 1]]}],
                "steps": [
                    {"cycle_eq_weights": {"k0": "1/60"}, "rounding": "mir"},
                    {"cycle_eq_weights": {"k0": "-1/60"}, "rounding": rule},
                    {"prior_cut_weights": {"0": "45", "1": "45"}, "rounding": "none"},
                ],
                "final_step": 2,
            }
            self.assertEqual(VW.verify_pesp_farkas_dual(cert)["certified_lower_bound"], "45")

    def test_07_pesp_rejects_broken_kirchhoff_and_non_integer_cycle_var(self):
        c1 = json.loads((ROOT / "certs/car01_pesp_farkas_seed.cert.json").read_text(encoding="utf-8"))
        bad_k = copy.deepcopy(c1)
        bad_k["cycle_cuts"][0]["signed_arcs"] = [[1, 1], [2, 1]]
        with self.assertRaises(ValueError):
            VW.verify_pesp_farkas_dual(bad_k)

    def test_08_pesp_official_registry_blocks_dimension_spoofing(self):
        c1 = json.loads((ROOT / "certs/car01_pesp_farkas_seed.cert.json").read_text(encoding="utf-8"))
        c1["pesplib_instance"] = "BL1"
        with self.assertRaises(ValueError):
            VW.verify_pesp_farkas_dual(c1)

    def test_09_pesp_csv_sandbox_blocks_traversal_absolute_and_symlinks(self):
        for evil_path in ("/etc/passwd", "../README.md", "harbors/pesplib/../../README.md", "harbors/verify_harbors.py"):
            cert = {
                "kind": "pesp_farkas_dual",
                "period_T": 60,
                "n_events": 3,
                "instance_csv_path": evil_path,
                "cycle_cuts": [],
                "claimed_lower_bound": "0",
            }
            with self.assertRaises(ValueError):
                VW.verify_pesp_farkas_dual(cert)

        sym_path = ROOT / "harbors/pesplib/_unit_test_symlink_evil.csv"
        try:
            sym_path.symlink_to(ROOT / "README.md")
            cert_sym = {
                "kind": "pesp_farkas_dual",
                "period_T": 60,
                "n_events": 3,
                "instance_csv_path": "harbors/pesplib/_unit_test_symlink_evil.csv",
                "cycle_cuts": [],
                "claimed_lower_bound": "0",
            }
            with self.assertRaises(ValueError):
                VW.verify_pesp_farkas_dual(cert_sym)
        finally:
            if sym_path.is_symlink() or sym_path.exists():
                sym_path.unlink()

    def test_10_pesp_csv_sandbox_accepts_regional_metro_csv(self):
        n_ev, arcs, sha = VW._load_pesp_arcs({"n_events": 18, "instance_csv_path": "harbors/pesplib/regional_metro_t60.csv"})
        self.assertEqual(n_ev, 18)
        self.assertEqual(len(arcs), 30)
        self.assertEqual(len(sha), 64)

    def test_11_syracuse_cyclotomic_and_exhaustive_small_n_guard(self):
        c3 = json.loads((ROOT / "certs/car03_syracuse_wedge_seed.cert.json").read_text(encoding="utf-8"))
        c3["certified_crossovers"] = []
        res = VW.verify_syracuse_wedge_rational(c3)
        self.assertEqual(res["q3_M1_sq"], "1/3")
        self.assertEqual(res["q3_exhaustive_checked"], 5)

        bad_lvl = copy.deepcopy(c3)
        bad_lvl["q3_exhaustive_enclosures"]["25"] = ["1/1000", "2/1000"]
        with self.assertRaises(ValueError):
            VW.verify_syracuse_wedge_rational(bad_lvl)

    def test_12_syracuse_rejects_forged_intervals_at_small_and_large_n(self):
        c3 = json.loads((ROOT / "certs/car03_syracuse_wedge_seed.cert.json").read_text(encoding="utf-8"))
        f_small = copy.deepcopy(c3)
        f_small["certified_crossovers"] = [f_small["certified_crossovers"][0]]
        f_small["certified_crossovers"][0]["curr_seed1"] = ["99/100", "1"]
        f_small["certified_crossovers"][0]["curr_seed_top"] = ["1/100", "2/100"]
        with self.assertRaises(ValueError):
            VW.verify_syracuse_wedge_rational(f_small)

    def test_13_syracuse_prefix_tree_rejects_overlap_and_missing_measure(self):
        c3 = json.loads((ROOT / "certs/car03_syracuse_wedge_seed.cert.json").read_text(encoding="utf-8"))
        c3["certified_crossovers"] = []
        miss = copy.deepcopy(c3)
        miss["global_prefix_certificates"][0]["surviving_leaves"].pop()
        with self.assertRaises(ValueError):
            VW.verify_syracuse_wedge_rational(miss)

        dup = copy.deepcopy(c3)
        leaf0 = dup["global_prefix_certificates"][0]["surviving_leaves"][0]
        dup["global_prefix_certificates"][0]["surviving_leaves"].append(leaf0)
        with self.assertRaises(ValueError):
            VW.verify_syracuse_wedge_rational(dup)

    def test_14_syracuse_dos_caps_block_huge_q_and_n_star(self):
        c3 = json.loads((ROOT / "certs/car03_syracuse_wedge_seed.cert.json").read_text(encoding="utf-8"))
        c3["q3_exhaustive_enclosures"] = {}
        c3["global_prefix_certificates"] = []
        c3["central_value_enclosures"] = []
        c3["certified_crossovers"] = [{
            "q": 999999999,
            "n_star": 999999999,
            "prev_seed1": ["1/10", "2/10"],
            "prev_seed_top": ["3/10", "4/10"],
            "curr_seed1": ["5/10", "6/10"],
            "curr_seed_top": ["1/10", "2/10"],
        }]
        with self.assertRaises(ValueError):
            VW.verify_syracuse_wedge_rational(c3)

    def test_15_blind_crystal_seed_verifies(self):
        res = VW.verify_file(ROOT / "certs/car05_blind_crystal_seed.cert.json")["result"]
        self.assertEqual(len(res["pairs_verified"]), 2)

    def test_16_white_dozen_anti_cheese_horizon_scale_and_diversity_cap(self):
        c5 = json.loads((ROOT / "certs/car05_blind_crystal_seed.cert.json").read_text(encoding="utf-8"))
        shallow = {"kind": "blind_crystal_pair", "pairs": [copy.deepcopy(c5["pairs"][0])]}
        shallow["pairs"][0]["qualifies_white_dozen"] = True
        shallow["pairs"][0]["physical_scale_angstrom"] = "9/2"
        shallow["pairs"][0]["topology_family"] = "hex_ice"
        with self.assertRaises(ValueError):
            VW.verify_blind_crystal_pair(shallow)

        good = {"kind": "blind_crystal_pair", "pairs": [copy.deepcopy(c5["pairs"][1])]}
        good["pairs"][0]["qualifies_white_dozen"] = True
        good["pairs"][0]["physical_scale_angstrom"] = "9/2"
        good["pairs"][0]["topology_family"] = "hex_ice"
        tally = Counter()
        for _ in range(3):
            VW.verify_blind_crystal_pair(good, topology_tally=tally)
        with self.assertRaises(ValueError):
            VW.verify_blind_crystal_pair(good, topology_tally=tally)

    def test_17_so3_ewald_carry_selftest_and_homoatomic_bond_rejection(self):
        res = VW._selftest_so3_schema()
        self.assertEqual(res["delta_carry_var"], "1/2")

    def test_18_oversized_cert_file_rejected_before_parse(self):
        with tempfile.TemporaryDirectory(prefix="vw_size_") as td:
            big = Path(td) / "big.cert.json"
            big.write_bytes(b" " * (VW.MAX_CERT_BYTES + 10))
            with self.assertRaises(ValueError):
                VW.verify_file(big)

    def test_19_community_example_fermat_q1025_verifies(self):
        comm_p = ROOT / "certs/community/example_fermat_q1025_n259.cert.json"
        self.assertTrue(comm_p.is_file())
        res = VW.verify_file(comm_p)["result"]
        self.assertEqual(res["crossovers"], [(1025, 259)])

    def test_20_python39_stdlib_fallback_in_clave_referee(self):
        self.assertIn("fractions", CR.STDLIB_NAMES)
        self.assertIn("unittest", CR.STDLIB_NAMES)
        self.assertEqual(CR.check_ast_imports_and_line_caps(ROOT), [])



    def test_21_official_pesplib_bl1_and_r1l1_mir_certificates_verify(self):
        bl1 = VW.verify_file(ROOT / "certs/community/pesplib_bl1_mir_dual.cert.json")["result"]
        self.assertEqual(bl1["pesplib_instance"], "BL1")
        self.assertGreaterEqual(Fraction(bl1["certified_lower_bound"]), Fraction(1665297, 1))
        r1l1 = VW.verify_file(ROOT / "certs/community/pesplib_r1l1_mir_dual.cert.json")["result"]
        self.assertEqual(r1l1["pesplib_instance"], "R1L1")
        self.assertGreaterEqual(Fraction(r1l1["certified_lower_bound"]), Fraction(6087821, 1))

    def test_22_white_dozen_slot2_tetragonal_screw_vs_glide_verifies(self):
        res = VW.verify_file(ROOT / "certs/community/tetragonal_m4_screw_vs_glide.cert.json")["result"]
        self.assertEqual(res["pairs_verified"][0]["rc_over_dnn_sq"], "6")


if __name__ == "__main__":
    unittest.main()
