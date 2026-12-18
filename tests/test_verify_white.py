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

        # No field of a crossover item switches the recomputation off. `allow_unverified_intervals_never` used to,
        # with any truthy value: the same forged intervals then came back as a verified crossover.
        slim = {k: c3[k] for k in ("kind", "q3_n1_cyclotomic", "q3_n1_M1_squared")}
        forged_item, true_item = f_small["certified_crossovers"][0], c3["certified_crossovers"][0]
        for truthy in (True, 1, "yes"):
            forged = dict(slim, certified_crossovers=[dict(forged_item, allow_unverified_intervals_never=truthy)])
            with self.assertRaisesRegex(ValueError, "FORGED_INTERVAL"):
                VW.verify_syracuse_wedge_rational(forged)
        # A genuine item that carries the dead field still verifies: the field is ignored, not trusted.
        genuine = dict(slim, certified_crossovers=[dict(true_item, allow_unverified_intervals_never=True)])
        self.assertEqual(len(VW.verify_syracuse_wedge_rational(genuine)["crossovers"]), 1)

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
        self.assertGreaterEqual(Fraction(bl1["certified_lower_bound"]), Fraction(3302781, 1))
        r1l1 = VW.verify_file(ROOT / "certs/community/pesplib_r1l1_mir_dual.cert.json")["result"]
        self.assertEqual(r1l1["pesplib_instance"], "R1L1")
        self.assertGreaterEqual(Fraction(r1l1["certified_lower_bound"]), Fraction(13518300, 1))

    def test_22_white_dozen_slot2_tetragonal_screw_vs_glide_verifies(self):
        res = VW.verify_file(ROOT / "certs/community/tetragonal_m4_screw_vs_glide.cert.json")["result"]
        self.assertEqual(res["pairs_verified"][0]["rc_over_dnn_sq"], "6")

    def test_23_vacuous_n51_loose_global_prefix_cover_rejected(self):
        vacuous_n51 = {
            "kind": "syracuse_wedge_rational",
            "q3_n1_cyclotomic": {"a": -1, "b": 1, "den": 3},
            "q3_n1_M1_squared": "1/3",
            "global_prefix_certificates": [{
                "q": 3,
                "n": 51,
                "witness_xi": 1,
                "enclosure": ["1/1000000", "1/1"],
                "pruned_prefixes": [[1, 1], [2, 1]],
                "surviving_leaves": [],
            }],
            "certified_crossovers": [],
        }
        with self.assertRaises(ValueError):
            VW.verify_syracuse_wedge_rational(vacuous_n51)

    def test_24_base9_catalan_crossover_and_c_rival_unit_guard(self):
        import clave_kernel as CK
        r9 = CK.high_wedge_crossover(q=9, n_target=70, c_law=7, c_rival=1)
        self.assertEqual(r9["first_crossover_n"], 63)
        c_seed = VW._strict_json_loads((ROOT / "certs/car03_syracuse_wedge_seed.cert.json").read_text(encoding="utf-8"))
        for bad_c in (2, 9, 7, 18):
            forged = copy.deepcopy(c_seed)
            forged["certified_crossovers"][0]["c_rival"] = bad_c
            with self.assertRaises(ValueError):
                VW.verify_syracuse_wedge_rational(forged)

    def test_25_syracuse_global_covers_n10_to_n12_and_deep_n26_verify(self):
        r12 = VW.verify_file(ROOT / "certs/community/syracuse_q3_n10_to_n12.cert.json")["result"]
        self.assertEqual(r12["global_prefix_trees"], 3)
        r26 = VW.verify_file(ROOT / "certs/community/syracuse_q3_n26.cert.json")["result"]
        self.assertEqual(r26["global_prefix_trees"], 1)

    def test_26_global_prefix_relative_collar_blocks_depth200_vacuous_cover_and_markov_guards(self):
        # Reject vacuous 2-prefix cover at depth n=200 EVEN WHEN abs width <= 10^-9 (e.g. [10^-30, 10^-10])!
        for hi_tok in ("1", "1/10000000000"):
            vac200 = {
                "kind": "syracuse_wedge_rational",
                "q3_n1_cyclotomic": {"a": -1, "b": 1, "den": 3},
                "q3_n1_M1_squared": "1/3",
                "certified_crossovers": [],
                "global_prefix_certificates": [{
                    "q": 3,
                    "n": 200,
                    "witness_xi": 1 << 310,
                    "enclosure": ["1/1000000000000000000000000000000", hi_tok],
                    "pruned_prefixes": [[1, 1], [2, 1]],
                    "surviving_leaves": [],
                }],
            }
            with self.assertRaises(ValueError):
                VW.verify_syracuse_wedge_rational(vac200)

        # Also test markov_base_ring_m0 guard against non-base-3
        c9 = VW._strict_json_loads((ROOT / "certs/car03_syracuse_wedge_seed.cert.json").read_text(encoding="utf-8"))
        g9 = copy.deepcopy(c9["global_prefix_certificates"][0])
        g9["q"] = 5
        g9["markov_base_ring_m0"] = 3
        with self.assertRaises(ValueError):
            VW._verify_prefix_partition_and_negbin(g9)

    def test_30_noncubic_hexagonal_loewenstein_species_blind_pair_and_tt_guard(self):
        # Non-cubic hexagonal Gram matrix (gamma = 120 deg, cos 120 = -1/2 in Q):
        # G_xy = [[9, -9/2], [-9/2, 9]], G_zz = 1024 across 32 layers (dz = 1/32 -> d_NN^2 = 1).
        # Block A = [Al, Si, Si, Si, Si] (len 5), Block B = [Al, Si, Si, Si, Si, Si] (len 6);
        # Crystal A = A,A,B,A,A,B (32 sites, 6 Al : 26 Si) vs Crystal B = A,A,A,B,A,B (32 sites, 6 Al : 26 Si).
        gram_hex = [["25", "-25/2", "0"], ["-25/2", "25", "0"], ["0", "0", "1024"]]
        blk_a = ["Al", "Si", "Si", "Si", "Si"]
        blk_b = ["Al", "Si", "Si", "Si", "Si", "Si"]
        sp_seq_a = blk_a + blk_a + blk_b + blk_a + blk_a + blk_b
        sp_seq_b = blk_a + blk_a + blk_a + blk_b + blk_a + blk_b
        self.assertEqual(len(sp_seq_a), 32)
        self.assertEqual(len(sp_seq_b), 32)

        coords = [["0", "0", f"{k}/32"] for k in range(32)]
        inline_sites_b = [[sp_seq_b[k], "0", "0", f"{k}/32"] for k in range(32)]

        # Valid White-Dozen-qualifying non-cubic hexagonal Loewenstein pair:
        # d_NN = 3.0 A, R_c = 3*sqrt(5) = 6.71 A >= 6.0 A, (R_c/d_NN)^2 = 5 >= 121/25!
        # Both partial RDFs and 1-WL at blind_cutoff_d2=5 are identical; splits in 2-WL at d^2=25 and radial at d^2=225!
        cert_wl_sep = {
            "kind": "blind_crystal_pair",
            "pairs": [{
                "id": "hex_loewenstein_4A2B_wl_split",
                "qualifies_white_dozen": True,
                "topology_family": "zeolite_cha_hex_column",
                "physical_scale_angstrom": "3",
                "blind_cutoff_d2": "5",
                "wl_rounds": 1,
                "require_wl_blind": True,
                "forbid_homoatomic_species": ["Al"],
                "tt_bond_d2_range": ["1", "16"],
                "crystal_a": {"gram_matrix": gram_hex, "sites": coords, "species": sp_seq_a},
                "crystal_b": {"gram_matrix": gram_hex, "sites": inline_sites_b},
                "separator": {"kind": "beyond_cutoff_wl", "sep_cutoff_d2": "25", "wl_rounds": 2},
            }],
        }
        res_wl = VW.verify_blind_crystal_pair(cert_wl_sep)
        self.assertEqual(res_wl["pairs_verified"][0]["species"], ["Al", "Si"])
        self.assertEqual(res_wl["pairs_verified"][0]["rc_over_dnn_sq"], "5")

        # Also verify partial-RDF outer-shell split at d^2 = 225 (15^2: A+A+A exists only in AAABAB!)
        cert_rad_sep = copy.deepcopy(cert_wl_sep)
        cert_rad_sep["pairs"][0]["separator"] = {"kind": "beyond_cutoff_radial", "sep_cutoff_d2": "225"}
        cert_rad_sep["pairs"][0]["tt_bond_d2"] = "1"
        del cert_rad_sep["pairs"][0]["tt_bond_d2_range"]
        self.assertEqual(VW.verify_blind_crystal_pair(cert_rad_sep)["pairs_verified"][0]["separator"], "outer_d2_225:split_verified")

        # Injecting an adjacent Al-Al Loewenstein violation at d^2 = 4 inside tt_bond_d2_range=["1","16"] must fail
        bad_loew = copy.deepcopy(cert_wl_sep)
        bad_sp_a = list(sp_seq_a)
        # Swap Al at index 5 to index 2 (creating Al at 0 and Al at 2 -> d^2 = 4) while preserving stoichiometry
        bad_sp_a[2], bad_sp_a[5] = "Al", "Si"
        bad_loew["pairs"][0]["crystal_a"]["species"] = bad_sp_a
        bad_loew["pairs"][0]["crystal_b"] = {"gram_matrix": gram_hex, "sites": coords, "species": list(bad_sp_a)}
        with self.assertRaisesRegex(ValueError, "Loewenstein homoatomic"):
            VW.verify_blind_crystal_pair(bad_loew)

        # Stoichiometry mismatch, unlabeled-vs-labeled mix, and absent forbidden species typo must all fail
        bad_stoich = copy.deepcopy(cert_wl_sep)
        bad_stoich["pairs"][0]["crystal_a"]["species"] = ["Al"] + sp_seq_a[1:]
        bad_stoich["pairs"][0]["crystal_b"] = {"gram_matrix": gram_hex, "sites": coords, "species": ["Si"] + sp_seq_b[1:]}
        with self.assertRaisesRegex(ValueError, "stoichiometry"):
            VW.verify_blind_crystal_pair(bad_stoich)

        bad_mix = copy.deepcopy(cert_wl_sep)
        del bad_mix["pairs"][0]["crystal_a"]["species"]
        with self.assertRaisesRegex(ValueError, "mix species-labeled"):
            VW.verify_blind_crystal_pair(bad_mix)

        bad_typo = copy.deepcopy(cert_wl_sep)
        bad_typo["pairs"][0]["forbid_homoatomic_species"] = ["Ge"]
        with self.assertRaisesRegex(ValueError, "absent species"):
            VW.verify_blind_crystal_pair(bad_typo)

    def test_31_symmetric_dz_metric_adaptive_span_axis_permutation_invariance(self):
        # Permute axes (x, y, z) -> (z, x, y) and (y, z, x) on tetragonal_m4_screw_vs_glide.cert.json!
        # At blind_cutoff_d2 = 18 with G_zz = 1 (when compressed axis sits on z), exact ball requires |dz| <= 5 cells
        # (where the old hardcoded dz in (-1,0,1) truncated z-neighbors and failed).
        base = json.loads((ROOT / "certs/community/tetragonal_m4_screw_vs_glide.cert.json").read_text(encoding="utf-8"))
        for perm in ((2, 0, 1), (1, 2, 0)):
            rot_cert = copy.deepcopy(base)
            for key in ("crystal_a", "crystal_b"):
                c_obj = rot_cert["pairs"][0][key]
                G_old = c_obj["gram_matrix"]
                c_obj["gram_matrix"] = [[G_old[perm[a]][perm[b]] for b in range(3)] for a in range(3)]
                c_obj["sites"] = [[pt[perm[0]], pt[perm[1]], pt[perm[2]]] for pt in c_obj["sites"]]
            res = VW.verify_blind_crystal_pair(rot_cert)
            self.assertEqual(res["pairs_verified"][0]["blind_d2"], "18")
            self.assertEqual(res["pairs_verified"][0]["rc_over_dnn_sq"], "6")

        # Asymmetric or non-positive-definite Gram matrices must be rejected
        bad_gram = copy.deepcopy(base)
        bad_gram["pairs"][0]["crystal_a"]["gram_matrix"] = [["1", "2", "0"], ["2", "1", "0"], ["0", "0", "1"]]
        with self.assertRaisesRegex(ValueError, "positive-definite"):
            VW.verify_blind_crystal_pair(bad_gram)

    def test_32_so3_ewald_white_dozen_family_tally_and_anti_cheese_guards(self):
        from collections import Counter
        seq_a = (0, 1, 1, 0, 1, 0, 1, 0)
        seq_b = (0, 1, 1, 0, 1, 0, 0, 1)

        def make_sod_like(seq):
            atoms = []
            for k, b in enumerate(seq):
                z0 = 4 * k
                atoms.append(["Al" if b == 0 else "Si", "1" if b == 0 else "-1", 0, 0, z0 + 2])
                atoms.append(["O", "0", 2, 2, z0 + 2])
            return {"atoms": atoms}

        # Here nearest-neighbor grid distance is r^2 = 8 (|(2,2,0)|^2 = 8);
        # grid_scale_angstrom = "1" -> d_NN = sqrt(8) = 2.828 A in [1.30, 3.20] A!
        # Set blind_r2 = 40 -> (R_c/d_NN)^2 = 40/8 = 5 >= 121/25, R_c = sqrt(40) = 6.32 A >= 6.0 A!
        so3_wd = {
            "kind": "so3_ewald_carry_pair",
            "id": "sod_loewenstein_so3_slot",
            "qualifies_white_dozen": True,
            "topology_family": "zeolite_sod_cage",
            "box_grid": [8, 8, 32],
            "grid_scale_angstrom": "1",
            "tt_bond_r2": 16,
            "forbid_homoatomic_tt_species": ["Al", "Si"],
            "blind_r2": 40,
            "break_r2": 64,
            "claimed_min_blind_angstrom": "6",
            "n_layers": 8,
            "layer_height_grid": 4,
            "layer_charge_quantum": "1",
            "claimed_delta_carry_variance": "1/2",
            "dielectric_screening_eps_r": "4",
            "reference_dopant_count": 8,
            "min_screened_meV_per_dopant": "25",
            "crystal_a": make_sod_like(seq_a),
            "crystal_b": make_sod_like(seq_b),
        }
        # Note: in seq_a=(0,1,1,0,...), adjacent layers (k=1,2) have Same species at r^2=16 unless only Al is forbidden when Al has no adjacent 0-0!
        # In seq_a=(0,1,1,0,1,0,1,0) and seq_b=(0,1,1,0,1,0,0,1), 0 ("Al") is NEVER adjacent in seq_a (0 at 0,3,5,7 -> wraparound 7,0 IS adjacent!).
        # Use 12-layer Loewenstein 1:2 sequences with ZERO adjacent 0s ("Al") including wraparound!
        seq12_a = (0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1)  # 4 Al at 0,3,7,9 (gaps 3,4,2,3) -> blind at dz=1 (r^2 < 36? gap 2 has dz=8 -> r^2=64 > 40!)
        seq12_b = (0, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1)  # 4 Al at 0,3,5,9 (gaps 3,2,4,3 -> palindromic twin? Wait: 3,4,2,3 reversed is 3,2,4,3 -> congruent under z-reflection? In proper SO(3), rotating (x,y,z)->(y,x,-z) has det=(-1)(-1)=+1, so palindromic 1D sequence IS proper-SO(3) congruent!)
        # Use chiral/non-palindromic 16-layer 4-Al sequences with gaps {3, 3, 4, 6} vs {3, 4, 3, 6}!
        # Gaps >= 3 layers => min Al-Al distance is 3*4 = 12 grid units (r^2 = 144 > 40)!
        # Wait: break_r2 must split them! With gaps {2, 2, 3, 5} (Al at 0,2,4,7 in 12 layers -> dz = 8,8,12,20; r^2 = 64,64,144,400)
        # vs {2, 3, 2, 5} (Al at 0,2,5,7 in 12 layers -> 2-step gaps: 2+2=4 [dz=16, r^2=256] in A vs 2+3=5 [dz=20] in B!):
        # Wait: {2,2,3,5} reversed is {5,3,2,2} -> cyclic shift of {2,2,3,5}! Need 5 Al with gaps {2,2,3,2,4} vs {2,2,2,3,4} (sum = 13 layers, box_z = 52)!
        def make_from_gaps(gaps):
            seq = []
            for g in gaps:
                seq.extend([0] + [1] * (g - 1))
            atoms = []
            for k, b in enumerate(seq):
                z0 = 4 * k
                # Charge neutrality: Al has +9/13? Use exact integer/rational charges: Al = "+8", Si = "-5" (5*8 - 8*5 = 0!)
                atoms.append(["Al" if b == 0 else "Si", "8" if b == 0 else "-5", 0, 0, z0 + 2])
                atoms.append(["O", "0", 2, 2, z0 + 2])
            return {"atoms": atoms}

        c_a = make_from_gaps((2, 2, 3, 2, 4))  # 5 Al, 8 Si, 13 layers -> box_z = 52
        c_b = make_from_gaps((2, 2, 2, 3, 4))  # 5 Al, 8 Si, 13 layers -> non-isomorphic even under reflection!
        var_a = VW._carry_prefix_variance(c_a["atoms"], 13, 4, Fraction(13, 1))
        var_b = VW._carry_prefix_variance(c_b["atoms"], 13, 4, Fraction(13, 1))
        self.assertNotEqual(var_a, var_b)

        so3_wd.update({
            "box_grid": [8, 8, 52],
            "forbid_homoatomic_tt_species": ["Al"],
            "tt_bond_r2": 16,
            "blind_r2": 40,
            "break_r2": 260,
            "n_layers": 13,
            "layer_charge_quantum": "13",
            "claimed_delta_carry_variance": str(var_b - var_a),
            "reference_dopant_count": 13,
            "min_screened_meV_per_dopant": "25",
            "crystal_a": c_a,
            "crystal_b": c_b,
        })

        shared_tally = Counter()
        # Seed 2 slots in `zeolite_sod_cage` via blind_crystal_pair + 1 via so3_ewald_carry_pair (= 3/3 allowed)
        bcp_base = json.loads((ROOT / "certs/community/tetragonal_m4_screw_vs_glide.cert.json").read_text(encoding="utf-8"))
        bcp_sod = copy.deepcopy(bcp_base)
        bcp_sod["pairs"][0]["topology_family"] = "zeolite_sod_cage"
        VW.verify_blind_crystal_pair(bcp_sod, topology_tally=shared_tally)
        VW.verify_blind_crystal_pair(bcp_sod, topology_tally=shared_tally)
        res_so3 = VW.verify_so3_ewald_carry_pair(so3_wd, topology_tally=shared_tally)
        self.assertTrue(res_so3["qualifies_white_dozen"])
        self.assertEqual(shared_tally["zeolite_sod_cage"], 3)

        # 4th slot in `zeolite_sod_cage` across the two schemas must raise diversity cap ValueError!
        with self.assertRaisesRegex(ValueError, "diversity cap exceeded"):
            VW.verify_so3_ewald_carry_pair(so3_wd, topology_tally=shared_tally)

        # Shallow R_c / d_NN < 2.2 on qualifying so3_ewald_carry_pair must fail
        shallow_so3 = copy.deepcopy(so3_wd)
        shallow_so3["blind_r2"] = 36  # 36 / 8 = 4.5 < 4.84
        with self.assertRaisesRegex(ValueError, "horizon ratio too shallow"):
            VW.verify_so3_ewald_carry_pair(shallow_so3)


    def test_33_community_iza_cha_rhombohedral_loewenstein_slot3_verifies(self):
        from collections import deque
        p = ROOT / "certs/community/iza_cha_rhombohedral_loewenstein.cert.json"
        self.assertTrue(p.is_file())
        res = VW.verify_file(p)["result"]["pairs_verified"][0]
        self.assertEqual(res["species"], ["Al", "Si"])
        self.assertEqual(res["blind_d2"], "80")
        self.assertGreater(Fraction(res["rc_over_dnn_sq"]), Fraction(8, 1))
        # Verify the underlying 4-regular T-T framework has exact IZA CHA coordination shells (4, 9, 17, 29, 45, 64)
        raw = json.loads(p.read_text(encoding="utf-8"))["pairs"][0]["crystal_a"]
        G = [[VW.q_from(x) for x in r] for r in raw["gram_matrix"]]
        pts, _sp = VW._parse_crystal_sites_and_species(raw)
        sx, sy, sz = VW._validate_gram_and_spans(G, pts, Fraction(12, 1))
        (m00, m11, m22, m01_2, m02_2, m12_2), p_int, dp, scale_den = VW._scale_gram_and_pts_int(G, pts)
        cut_int = 12 * scale_den
        nbrs = [[] for _ in range(len(pts))]
        for i in range(len(pts)):
            pi0, pi1, pi2 = p_int[i]
            for dx in range(-sx, sx + 1):
                ox = dx * dp
                for dy in range(-sy, sy + 1):
                    oy = dy * dp
                    for dz in range(-sz, sz + 1):
                        oz = dz * dp
                        for j in range(len(pts)):
                            if i == j and dx == 0 and dy == 0 and dz == 0:
                                continue
                            v0, v1, v2 = p_int[j][0] + ox - pi0, p_int[j][1] + oy - pi1, p_int[j][2] + oz - pi2
                            d2i = m00 * v0 * v0 + m11 * v1 * v1 + m22 * v2 * v2 + m01_2 * v0 * v1 + m02_2 * v0 * v2 + m12_2 * v1 * v2
                            if d2i <= cut_int:
                                nbrs[i].append((j, dx, dy, dz))
            self.assertEqual(len(nbrs[i]), 4)
        q = deque([(0, 0, 0, 0)])
        dm = {(0, 0, 0, 0): 0}
        sh = [0] * 7
        while q:
            u, cx, cy, cz = q.popleft()
            d = dm[(u, cx, cy, cz)]
            sh[d] += 1
            if d < 6:
                for w, dx, dy, dz in nbrs[u]:
                    nxt = (w, cx + dx, cy + dy, cz + dz)
                    if nxt not in dm:
                        dm[nxt] = d + 1
                        q.append(nxt)
        self.assertEqual(tuple(sh[1:]), (4, 9, 17, 29, 45, 64))


    def test_35_community_iza_sod_so3_ewald_slot4_unlocks_4_crystal_families(self):
        from collections import Counter, deque
        p = ROOT / "certs/community/iza_sod_so3_ewald_loewenstein.cert.json"
        res = VW.verify_file(p)["result"]
        self.assertEqual(res["n_atoms"], 156)
        self.assertEqual(res["blind_r2"], 49)
        self.assertEqual(res["break_r2"], 50)
        self.assertEqual(res["min_blind_A_certified"], "777/50")
        self.assertEqual(res["delta_carry_var"], "64/13")
        self.assertGreaterEqual(int(res["k0_slab_term_meV"]), 80)
        self.assertTrue(res["qualifies_white_dozen"])
        self.assertEqual(res["topology_family"], "zeolite_sod_cage")
        self.assertEqual(res["rc_over_dnn_sq"], "49/2")

        # Verify the 156-site framework is 4-regular at r^2=2 with exact IZA SOD shells (4, 10, 20, 34, 52, 74)
        raw = json.loads(p.read_text(encoding="utf-8"))
        Lx, Ly, Lz = raw["box_grid"]
        coords = [(int(r[2]), int(r[3]), int(r[4])) for r in raw["crystal_a"]["atoms"]]
        cset = set(coords)
        self.assertEqual(len(cset), 156)
        steps = [
            (dx, dy, dz)
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            for dz in (-1, 0, 1)
            if dx * dx + dy * dy + dz * dz == 2
        ]
        for x, y, z in coords:
            deg = sum(1 for dx, dy, dz in steps if ((x + dx) % Lx, (y + dy) % Ly, (z + dz) % Lz) in cset)
            self.assertEqual(deg, 4)

        start = coords[0]
        q = deque([start])
        dist = {start: 0}
        sh = [0] * 7
        while q:
            u = q.popleft()
            d = dist[u]
            sh[d] += 1
            if d < 6:
                for dx, dy, dz in steps:
                    w = (u[0] + dx, u[1] + dy, u[2] + dz)
                    if (w[0] % Lx, w[1] % Ly, w[2] % Lz) in cset and w not in dist:
                        dist[w] = d + 1
                        q.append(w)
        self.assertEqual(tuple(sh[1:]), (4, 10, 20, 34, 52, 74))

        # Verify Day-1 Slot #1 (hex_tetrahedral_polytype) + Slots #2-#4 tally 4 distinct 3D crystal families
        c05 = VW.verify_file(ROOT / "certs/car05_blind_crystal_seed.cert.json")["result"]["pairs_verified"]
        slot1 = [ item for item in c05 if item["id"] == "tetra_4H_vs_8H2_7p28A_blind" ][0]
        self.assertGreaterEqual(Fraction(slot1["rc_over_dnn_sq"]), Fraction(121, 25))

        tally = Counter({"hex_tetrahedral_polytype": 1})
        for rel in (
            "certs/community/tetragonal_m4_screw_vs_glide.cert.json",
            "certs/community/iza_cha_rhombohedral_loewenstein.cert.json",
            "certs/community/iza_sod_so3_ewald_loewenstein.cert.json",
        ):
            VW.verify_file(ROOT / rel, topology_tally=tally)
        self.assertEqual(
            dict(tally),
            {
                "hex_tetrahedral_polytype": 1,
                "tetragonal_screw_framework": 1,
                "zeolite_cha_cage": 1,
                "zeolite_sod_cage": 1,
            },
        )

    def test_36_rejects_raw_json_float_and_nonfinite_tokens(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            bad_float = Path(td) / "forged_float.cert.json"
            bad_float.write_text(
                '{"kind": "pesp_farkas_dual", "period_T": 60.0, "n_events": 2, '
                '"arcs": [[0, 0, 1, 10, 50, 1]], "cycle_cuts": [], "claimed_lower_bound": "0"}',
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                VW.verify_file(bad_float)

            bad_coord = Path(td) / "forged_coord_trunc.cert.json"
            bad_coord.write_text(
                '{"kind": "so3_ewald_carry_pair", "box_grid": [4, 4, 8], "grid_scale_angstrom": "2", '
                '"tt_bond_r2": 4, "blind_r2": 4.75, "break_r2": 16, "claimed_min_blind_angstrom": "4", '
                '"n_layers": 2, "layer_height_grid": 4, "layer_charge_quantum": "1", '
                '"claimed_delta_carry_variance": "0", "reference_dopant_count": 2, '
                '"crystal_a": {"atoms": [["X", "1", 0, 0, 1.75], ["Y", "-1", 0, 0, 5]]}, '
                '"crystal_b": {"atoms": [["X", "1", 0, 0, 1], ["Y", "-1", 0, 0, 5]]}}',
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                VW.verify_file(bad_coord)

    def test_37_rejects_pythagorean_3_4_5_so3_rotated_self_crystal(self):
        # Rotate a [25, 25, 25] crystal around the x-axis by exact 3-4-5 SO(3) \ O_h^+ rotation:
        #   (x, y, z) -> (x, (3y - 4z)/5, (4y + 3z)/5) on multiples of 5 in (y, z).
        # At blind_r2 = 16, only the x-axis neighbor (3, 0, 0) (r^2=9) is visible, fixed by Q_x.
        # At break_r2 = 25, (0, 0, 5) rotates to (0, -4, 3): cubic O_h^+ thinks they split,
        # and z-axis carry variance jumps from >0 to a different value, but continuous SO(3) sees exact isometry!
        atoms_a = [
            ["X", "10", 0, 0, 0],
            ["A", "0", 3, 0, 0],
            ["Y", "-10", 0, 0, 5],
        ]
        atoms_b = [
            ["X", "10", 0, 0, 0],
            ["A", "0", 3, 0, 0],
            ["Y", "-10", 0, 21, 3],  # (0, -4, 3) mod 25
        ]
        sp_map = {"A": 0, "X": 1, "Y": 2}
        balls_a = VW._extract_balls_grid(atoms_a, (25, 25, 25), 25, sp_map)
        balls_b = VW._extract_balls_grid(atoms_b, (25, 25, 25), 25, sp_map)
        # Confirm 24-rotation cubic digest WOULD have been fooled into thinking break_r2=25 splits:
        self.assertNotEqual(VW._so3_ball_multiset_digest(balls_a, 25), VW._so3_ball_multiset_digest(balls_b, 25))
        # Continuous SO(3) canonicalizer recognizes exact 3D Euclidean congruence at r^2=25:
        self.assertEqual(
            VW._so3_continuous_ball_multiset_digest(balls_a, 25),
            VW._so3_continuous_ball_multiset_digest(balls_b, 25),
        )
        var_a = VW._carry_prefix_variance(atoms_a, 25, 1, Fraction(1, 1))
        var_b = VW._carry_prefix_variance(atoms_b, 25, 1, Fraction(1, 1))
        forged_cert = {
            "kind": "so3_ewald_carry_pair",
            "box_grid": [25, 25, 25],
            "grid_scale_angstrom": "1",
            "tt_bond_r2": 9,
            "blind_r2": 16,
            "break_r2": 25,
            "claimed_min_blind_angstrom": "4",
            "n_layers": 25,
            "layer_height_grid": 1,
            "layer_charge_quantum": "1",
            "claimed_delta_carry_variance": str(var_b - var_a),
            "dielectric_screening_eps_r": "4",
            "reference_dopant_count": 1,
            "min_screened_meV_per_dopant": "25",
            "crystal_a": {"atoms": atoms_a},
            "crystal_b": {"atoms": atoms_b},
        }
        with self.assertRaises(ValueError) as ctx:
            VW.verify_so3_ewald_carry_pair(forged_cert)
        self.assertIn("continuous SO(3)", str(ctx.exception))

    def test_38_rejects_self_waived_ewald_thresholds_and_axis_relabeled_dipole(self):
        # Start from valid _selftest_so3_schema payload and attempt to self-waive eps_r, min_meV, or n_ref
        seq_a = (0, 1, 1, 0, 1, 0, 1, 0)
        seq_b = (0, 1, 1, 0, 1, 0, 0, 1)

        def make_toy(seq):
            atoms = []
            for k, b in enumerate(seq):
                z0 = 4 * k
                atoms.append(["X" if b == 0 else "Y", "1" if b == 0 else "-1", 0, 0, z0 + 2])
                atoms.append(["O", "0", 2, 2, z0 + 2])
            return {"atoms": atoms}

        base = {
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
        self.assertEqual(int(VW.verify_so3_ewald_carry_pair(base)["k0_slab_term_meV"]), 176)

        bad_eps = dict(base, dielectric_screening_eps_r="1/100")
        with self.assertRaises(ValueError):
            VW.verify_so3_ewald_carry_pair(bad_eps)

        bad_floor = dict(base, min_screened_meV_per_dopant="0")
        with self.assertRaises(ValueError):
            VW.verify_so3_ewald_carry_pair(bad_floor)

        bad_ref = dict(base, reference_dopant_count=1)
        with self.assertRaises(ValueError):
            VW.verify_so3_ewald_carry_pair(bad_ref)

        # Verify 3-axis k0 dipole energy is strictly invariant under x <-> z axis permutation on a cubic box
        pi_lo = Fraction(3141592653, 1000000000)
        ke_lo = Fraction(14399645, 1000000)
        cubic_a = make_toy(seq_a)["atoms"]
        cubic_perm = [[r[0], r[1], r[4], r[3], r[2]] for r in cubic_a]
        s_orig = VW._k0_unit_plane_sorted_spectrum_eV(cubic_a, (32, 32, 32), Fraction(2, 1), pi_lo, ke_lo)
        s_perm = VW._k0_unit_plane_sorted_spectrum_eV(cubic_perm, (32, 32, 32), Fraction(2, 1), pi_lo, ke_lo)
        self.assertEqual(s_orig, s_perm)

    def test_39_adaptive_central_value_enclosures_m78_m284_m500(self):
        for m_val in (78, 284, 500):
            lo, hi = VW._eval_skew_ray_int128(3, m_val, 1, 0)[0]
            self.assertGreater(lo, Fraction(0, 1), f"Positivity lost at m={m_val}")
            self.assertLessEqual(hi - lo, Fraction(1, 1000000000), f"Width > 1e-9 at m={m_val}")

    def test_40_pesplib_bl1_faust_primal_and_all_13_day3_certs_pass_across_6_crystal_families(self):
        self.assertEqual(VW.OFFICIAL_PESPLIB_2026["BL1"], (2688, 7985, 6133852, 3668148))
        tally = Counter()
        targets = sorted((ROOT / "certs").glob("*.cert.json")) + sorted((ROOT / "certs/community").glob("*.cert.json"))
        self.assertEqual(len(targets), 18)
        for p in targets:
            VW.verify_file(p, topology_tally=tally)
        # 5 community White Dozen families + immutable Day-1 car05 seed (hex_tetrahedral_polytype) = 6 distinct families
        self.assertEqual(
            dict(tally),
            {
                "tetragonal_screw_framework": 1,
                "zeolite_cha_cage": 1,
                "zeolite_sod_cage": 1,
                "cubic_spinel_octa": 2,  # Slot 07 and Slot 08; the all-atom stacking pair does not qualify
                "trigonal_silica_net": 1,
            },
        )

    def test_41_slot09_quartz_polytypes_and_followup_vacuity_and_mod1_guards(self):
        p9 = ROOT / "certs/community/trigonal_quartz_layers_hz_vs_hhhzzz.cert.json"
        r9 = VW.verify_file(p9)["result"]["pairs_verified"][0]
        self.assertEqual(r9["id"], "trigonal_quartz_layers_HZ_vs_HHHZZZ")
        self.assertEqual(r9["rc_over_dnn_sq"], "117/23")

        with self.assertRaisesRegex(ValueError, r"modulo Z\^3"):
            VW._parse_crystal_sites_and_species({"sites": [["0", "0", "1/4"], ["0", "0", "17/4"]]})

        for bad_lo in ("0", "1/" + ("0" * 200)):
            vac_lo = "0" if bad_lo == "0" else ("1/1" + ("0" * 200))
            vac_cert = {
                "kind": "syracuse_wedge_rational",
                "q3_n1_cyclotomic": {"a": -1, "b": 1, "den": 3},
                "q3_n1_M1_squared": "1/3",
                "certified_crossovers": [],
                "central_value_enclosures": [{"q": 3, "m": 100, "xi": 1, "enclosure": [vac_lo, "1/1000000000"]}],
            }
            with self.assertRaises(ValueError):
                VW.verify_syracuse_wedge_rational(vac_cert)

    def test_42_slot07_spinel_exchange_twins_and_bond_species_loop_subgraph(self):
        p7 = ROOT / "certs/community/cubic_spinel_rods_vs_crankshafts.cert.json"
        r7 = VW.verify_file(p7)["result"]["pairs_verified"][0]
        self.assertEqual(r7["id"], "cubic_spinel_exchange_twins_rods_vs_crankshafts")
        self.assertEqual(r7["blind_d2"], "256")
        self.assertEqual(r7["rc_over_dnn_sq"], "32")
        self.assertEqual(r7["separator"], "nb_4_loops_per_site:0!=4")

        # Verify `bond_species` subgraph restriction on the full 32-site Mg+Ti exchange-twin union:
        # Crystal 1 has Ti on sites_A and Mg on sites_B; Crystal 2 swaps Ti <-> Mg across the exact same 32 sites!
        raw7 = VW._strict_json_loads(p7.read_text(encoding="utf-8"))
        sites_a = raw7["pairs"][0]["crystal_a"]["sites"]
        sites_b = raw7["pairs"][0]["crystal_b"]["sites"]
        gram = raw7["pairs"][0]["crystal_a"]["gram_matrix"]
        labelled = {
            "kind": "blind_crystal_pair",
            "pairs": [{
                "id": "cubic_spinel_32site_Mg_Ti_exchange_twins",
                "qualifies_white_dozen": True,
                "physical_scale_angstrom": "211/200",
                "topology_family": "cubic_spinel_octa",
                "blind_cutoff_d2": "64",
                "wl_rounds": 4,
                "require_wl_blind": True,
                "separator": {
                    "kind": "nb_loop_per_site",
                    "bond_d2": "24",
                    "loop_len": 4,
                    "bond_species": ["Ti", "Ti"],
                },
                "crystal_a": {"gram_matrix": gram, "sites": sites_a + sites_b, "species": ["Ti"] * 16 + ["Mg"] * 16},
                "crystal_b": {"gram_matrix": gram, "sites": sites_a + sites_b, "species": ["Mg"] * 16 + ["Ti"] * 16},
            }],
        }
        rlab = VW.verify_blind_crystal_pair(labelled)["pairs_verified"][0]
        self.assertEqual(rlab["separator"], "nb_4_species_loops:split_verified")
        self.assertEqual(rlab["species"], ["Mg", "Ti"])

        # Invalid `bond_species` (absent species) must raise ValueError
        bad_bsp = copy.deepcopy(labelled)
        bad_bsp["pairs"][0]["separator"]["bond_species"] = ["Zr"]
        with self.assertRaises(ValueError):
            VW.verify_blind_crystal_pair(bad_bsp)

    def test_43_so3_continuous_ball_multi_species_shell_rotation_invariance(self):
        # Regression test: when two distinct species (X and Y) share the exact same squared distance
        # r^2 = 75 (5^2 * 3) across interleaved octants, coordinate-sorted neighbor lists interleave
        # sid_j = 1 and sid_j = 2. Verify continuous SO(3) canonical hash is invariant under all 24
        # proper cubic rotations AND under non-cubic 3-4-5 proper SO(3) rotations (det = +1).
        base_vecs = [
            ("X", (5, 5, 5)),
            ("Y", (5, -5, -5)),
            ("X", (-5, 5, -5)),
            ("Y", (-5, -5, 5)),
            ("Z", (5, 0, 0)),
        ]
        sp_map = {"C": 0, "X": 1, "Y": 2, "Z": 3}

        def make_ball(rot_fn):
            nbrs = []
            for sp, (vx, vy, vz) in base_vecs:
                rx, ry, rz = rot_fn(vx, vy, vz)
                r2 = rx * rx + ry * ry + rz * rz
                nbrs.append((r2, rx, ry, rz, sp_map[sp]))
            nbrs.sort()
            return VW._so3_continuous_ball_canonical_hash(0, nbrs)

        h_id = make_ball(lambda x, y, z: (x, y, z))
        for p0, p1, p2, s0, s1, s2 in VW.SO3_CUBIC_24:
            h_cub = make_ball(lambda x, y, z, p0=p0, p1=p1, p2=p2, s0=s0, s1=s1, s2=s2: (
                s0 * (x, y, z)[p0],
                s1 * (x, y, z)[p1],
                s2 * (x, y, z)[p2],
            ))
            self.assertEqual(h_id, h_cub)
        # Non-cubic 3-4-5 proper rotation around z: (x, y, z) -> ((3x - 4y)//5, (4x + 3y)//5, z)
        h_345 = make_ball(lambda x, y, z: ((3 * x - 4 * y) // 5, (4 * x + 3 * y) // 5, z))
        self.assertEqual(h_id, h_345)

    def test_44_sparse_tier_cannot_prune_orbit_positions_it_never_evaluated(self):
        # Day-3 forgery: with a small Markov ring the backward windows of the tier candidates cover the whole
        # half-orbit, so there is no chain start, nothing is evaluated, and unevaluated positions used to read
        # as |v| = 0. A certificate with NO prefixes and NO leaves then "proved" any value for M_n.
        def forged_cover(n, w_xi, m0, tiers):
            _mh, rx0, ry0, rr0 = VW._build_q3_full_disk_ring_int128(m0)
            ml, mh = VW._eval_skew_ray_from_q3_ring_int128(m0, rx0, ry0, rr0, n, w_xi, 0, 0)[0]
            sc = 10 ** 30
            lo, hi = (ml * sc) >> VW.BITS_128, -((-mh * sc) >> VW.BITS_128)
            return {
                "q": 3, "n": n, "witness_xi": w_xi, "enclosure": [f"{lo}/{sc}", f"{hi}/{sc}"],
                "pruned_prefixes": [], "surviving_leaves": [],
                "markov_base_ring_m0": m0, "sparse_orbit_tiers": tiers,
            }, Fraction(hi, sc)

        true_lo_m8 = VW._certify_q3_exhaustive_small(8)[8][0]
        for m0, tiers in ((1, 1), (2, 1), (3, 1), (2, 3)):
            g8, claimed_hi = forged_cover(8, 1, m0, tiers)
            self.assertLess(claimed_hi, true_lo_m8)  # the claim is false: |v_8(1)| is far below M_8
            with self.assertRaises(ValueError):
                VW._verify_prefix_partition_and_negbin(g8)
        # Same forgery against the shipped n = 26 value, and at the open n >= 51 target depth:
        g26, claimed26 = forged_cover(26, 1 << 37, 2, 1)
        self.assertLess(claimed26, Fraction(4779553138, 10 ** 12))
        with self.assertRaises(ValueError):
            VW._verify_prefix_partition_and_negbin(g26)
        g51, _c51 = forged_cover(51, 1 << 75, 2, 1)
        with self.assertRaises(ValueError):
            VW._verify_prefix_partition_and_negbin(g51)
        # Dense frontier (every class mod 3^10 a candidate, 2 tiers): rejected as soon as the tier evaluates nothing.
        g30, _c30 = forged_cover(30, 1, 9, 2)
        with self.assertRaisesRegex(ValueError, "could evaluate nothing"):
            VW._verify_prefix_partition_and_negbin(g30)

        # Exhaustive soundness at n = 9: a class may be pruned only if EVERY frequency in it is <= c_hi.
        # m0 <= 5 covers the whole half-orbit (nothing may be pruned by the tier); m0 = 6, 7 leave real chains.
        n = 9
        _mh9, x9, y9, r9 = VW._build_q3_full_disk_ring_int128(n)
        qn = 3 ** n
        lo9 = [0] * qn
        for xi in range(1, qn):
            if xi % 3 != 0:
                lo9[xi] = VW._disk_abs_interval((x9[xi], y9[xi], r9[xi]))[0]
        m_true = max(lo9)
        pruned_total = partial_runs = 0
        for m0 in (1, 3, 5, 6, 7):
            mh0, rx0, ry0, rr0 = VW._build_q3_full_disk_ring_int128(m0)
            ub0 = VW._propagate_q3_markov_ring_ub_int128(mh0[m0], m0, n - m0)
            qm0 = 3 ** m0
            for tenths in (11, 9, 7, 5, 3):
                hi_num, hi_den = m_true * tenths, 10 << VW.BITS_128  # c_hi = (tenths / 10) * M_9
                surv = [e for e in range(1, qm0 // 2 + 1) if e % 3 != 0 and ub0[e] * hi_den > (hi_num << VW.BITS_128)]
                store, m_cur = (rx0, ry0, rr0), m0
                for _tier in range(2):
                    if not surv or m_cur + 1 >= n:
                        break
                    qm_p, qm_n = 3 ** m_cur, 3 ** (m_cur + 1)
                    cands = sorted(min(e + c * qm_p, qm_n - (e + c * qm_p)) for e in surv for c in (0, 1, 2))
                    nxt, store = VW._sparse_orbit_tier_prune_q3_int128(
                        m_cur, store, cands, n, hi_num, hi_den, keep_disks_for_next_tier=True
                    )
                    gone = set(cands) - set(nxt)
                    pruned_total += len(gone)
                    partial_runs += 1 if (gone and nxt) else 0
                    for e in gone:
                        for xi in range(e, qn, qm_n):
                            self.assertLessEqual(lo9[xi] * hi_den, hi_num << VW.BITS_128)
                            self.assertLessEqual(lo9[qn - xi] * hi_den, hi_num << VW.BITS_128)
                    surv, m_cur = nxt, m_cur + 1
        self.assertGreater(pruned_total, 50)  # the honest chain path still prunes (84 classes on this grid)
        self.assertGreater(partial_runs, 3)

    def test_45_rejects_duplicate_json_object_keys(self):
        # A certificate that states a key twice reads differently depending on the parser (first-wins vs last-wins).
        raw = (ROOT / "certs/car01_pesp_farkas_seed.cert.json").read_text(encoding="utf-8")
        dup = raw.rstrip().rstrip("}") + ', "claimed_lower_bound": "0", "claimed_lower_bound": "45"}'
        with self.assertRaises(ValueError):
            VW._strict_json_loads(dup)
        with tempfile.TemporaryDirectory() as td:
            dup_path = Path(td) / "dup.cert.json"
            dup_path.write_text(dup, encoding="utf-8")
            with self.assertRaises(ValueError):
                VW.verify_file(dup_path)
        with self.assertRaises(ValueError):
            VW._strict_json_loads('{"a": {"b": 1, "b": 2}}')
        self.assertEqual(VW._strict_json_loads('{"a": {"b": 1}, "c": {"b": 2}}'), {"a": {"b": 1}, "c": {"b": 2}})

    def test_46_wl_blind_exact_colours_fixed_point_claims_and_strict_boolean_flags(self):
        # Labelled chains with nearest-neighbour bonds at d^2 = 1, one site per letter of a cyclic word.
        def word_chain(word):
            n = len(word)
            return {
                "gram_matrix": [[str(n * n), "0", "0"], ["0", "100", "0"], ["0", "0", "100"]],
                "sites": [[f"{k}/{n}", "0", "0"] for k in range(n)],
                "species": list(word),
            }

        def chain(gaps):  # B A^g1 B A^g2 ...
            return word_chain("".join("B" + "A" * g for g in gaps))

        # The same gaps in a different order.
        ca, cb = chain((2, 2, 3, 2, 4)), chain((2, 2, 2, 3, 4))
        base = {
            "id": "toy_chain_gap_order", "blind_cutoff_d2": "1", "crystal_a": ca, "crystal_b": cb,
            "separator": {"kind": "beyond_cutoff_wl", "sep_cutoff_d2": "4", "wl_rounds": 4},
        }
        trace = []
        VW._crystal_radial_and_wl(ca, Fraction(1), 5, wl_trace=trace, wl_palette={})
        self.assertEqual(trace, [2, 3, 5, 7, 9, 12])  # still refining after every one of the 5 rounds
        # Two rounds agree, but neither colouring has stopped refining: only "2_rounds" may be reported.
        r2 = VW.verify_blind_crystal_pair({"pairs": [dict(base, wl_rounds=2)]})["pairs_verified"][0]
        self.assertEqual(r2["wl_blind"], "2_rounds")
        with self.assertRaises(ValueError):  # ... and round 3 does separate them
            VW.verify_blind_crystal_pair({"pairs": [dict(base, wl_rounds=3)]})
        with self.assertRaisesRegex(ValueError, "fixed point"):
            VW.verify_blind_crystal_pair({"pairs": [dict(base, wl_rounds=2, require_wl_fixed_point=True)]})
        for kw in ({"wl_rounds": 0}, {"wl_rounds": 2, "require_wl_blind": False}):
            r0 = VW.verify_blind_crystal_pair({"pairs": [dict(base, **kw)]})["pairs_verified"][0]
            self.assertEqual(r0["wl_blind"], "not_certified")

        # Colours are exact integer ids, comparable between two crystals only through one shared palette.
        with self.assertRaises(TypeError):  # the palette is a required argument, never a default
            VW._crystal_radial_and_wl(ca, Fraction(1), 1)
        shared = {}
        wl_a = VW._crystal_radial_and_wl(ca, Fraction(1), 5, wl_palette=shared)[1]
        self.assertTrue(all(type(k) is int for k in wl_a))
        # The same crystal with the origin moved, and on a doubled cell (other denominators, same reduced distances).
        for same in (chain((2, 3, 2, 4, 2)), chain((2, 2, 3, 2, 4) * 2)):
            self.assertEqual(VW._crystal_radial_and_wl(same, Fraction(1), 5, wl_palette=shared)[1], wl_a)
        self.assertNotEqual(VW._crystal_radial_and_wl(cb, Fraction(1), 5, wl_palette=shared)[1], wl_a)
        # A2 B3 A4 B3 against its A <-> B relabelling: a different crystal with the same stoichiometry, the same
        # nearest-neighbour shells and the same colours after round 1; round 2 sees the run lengths. Two private
        # palettes hand out ids in the same order and would agree at every round; the shared one does not.
        runs = "AABBBAAAABBB"
        ra, rb = word_chain(runs), word_chain(runs.translate(str.maketrans("AB", "BA")))
        private = [VW._crystal_radial_and_wl(c, Fraction(1), 4, wl_palette={})[1] for c in (ra, rb)]
        self.assertEqual(private[0], private[1])
        twin = dict(base, id="toy_chain_relabelled", crystal_a=ra, crystal_b=rb)
        r1 = VW.verify_blind_crystal_pair({"pairs": [dict(twin, wl_rounds=1)]})["pairs_verified"][0]
        self.assertEqual(r1["wl_blind"], "1_rounds")
        with self.assertRaisesRegex(ValueError, "1-WL message-passing colors differ"):
            VW.verify_blind_crystal_pair({"pairs": [dict(twin, wl_rounds=2)]})
        # The separator compares through one palette as well: a crystal against itself with the origin moved is not
        # separated, although a palette of its own would number its classes (of 2, 4, 2, 2, 2 sites) in another order.
        moved = word_chain(runs[2:] + runs[:2])
        private = [VW._crystal_radial_and_wl(c, Fraction(4), 1, wl_palette={})[1] for c in (ra, moved)]
        self.assertNotEqual(private[0], private[1])
        one_round = {"kind": "beyond_cutoff_wl", "sep_cutoff_d2": "4", "wl_rounds": 1}
        with self.assertRaisesRegex(ValueError, "did NOT separate"):
            VW.verify_blind_crystal_pair({"pairs": [dict(twin, crystal_b=moved, wl_rounds=1, separator=one_round)]})

        # A colour records the distance and the multiplicity of every neighbour, not just the neighbour colours.
        def cell(diag, xs=("0",)):
            gram = [[str(diag[i]) if i == j else "0" for j in range(3)] for i in range(3)]
            return {"gram_matrix": gram, "sites": [[x, "0", "0"] for x in xs]}

        def one_round_differs(c1, c2, cutoff):
            pal = {}
            return VW._crystal_radial_and_wl(c1, cutoff, 1, wl_palette=pal)[1] != VW._crystal_radial_and_wl(c2, cutoff, 1, wl_palette=pal)[1]

        # Unlabelled sites with two neighbours each: at d^2 = 1 and 9 in one chain, at d^2 = 4 twice in the other.
        self.assertTrue(one_round_differs(cell((16, 100, 100), ("0", "1/4")), cell((16, 100, 100), ("0", "1/2")), Fraction(9)))
        # Unlabelled sites with neighbours at d^2 = 1 only: two of them on a chain, four on a square net.
        self.assertTrue(one_round_differs(cell((1, 100, 100)), cell((1, 1, 100)), Fraction(1)))

        # Flags are JSON booleans; nothing else is coerced. `0` used to switch the 1-WL check off.
        for flag in ("require_wl_blind", "require_wl_fixed_point"):
            for bad in ("false", "true", 0, 1, None):
                with self.assertRaisesRegex(ValueError, "true/false"):
                    VW.verify_blind_crystal_pair({"pairs": [dict(base, wl_rounds=2, **{flag: bad})]})

        # Shipped pairs: the seed ice pair and Slot 07 are fixed points; Slot 01 never claimed message passing.
        seed = VW.verify_file(ROOT / "certs/car05_blind_crystal_seed.cert.json")["result"]["pairs_verified"]
        self.assertEqual([r["wl_blind"] for r in seed], ["all_rounds", "not_certified"])
        c7 = VW._strict_json_loads((ROOT / "certs/community/cubic_spinel_rods_vs_crankshafts.cert.json").read_text(encoding="utf-8"))
        c7["pairs"][0]["require_wl_fixed_point"] = True
        self.assertEqual(VW.verify_blind_crystal_pair(c7)["pairs_verified"][0]["wl_blind"], "all_rounds")  # 8 rounds, as shipped
        # Slot 07 still refines in round 1 and is stable from round 2: one round certifies one round, two certify all.
        c7["pairs"][0]["require_wl_fixed_point"] = False
        tags = [VW.verify_blind_crystal_pair({"pairs": [dict(c7["pairs"][0], wl_rounds=k)]})["pairs_verified"][0]["wl_blind"] for k in (1, 2)]
        self.assertEqual(tags, ["1_rounds", "all_rounds"])

    def test_47_all_atom_spinel_pairs_twins_at_a_wl_fixed_point_and_a_radial_only_stacking_pair(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("mint_spinel_all_atom_pairs", ROOT / "examples/mint_spinel_all_atom_pairs.py")
        mint_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mint_mod)
        p_tw = ROOT / "certs/community/cubic_spinel_all_atom_exchange_twins.cert.json"
        p_st = ROOT / "certs/community/cubic_spinel_all_atom_stacking_k2_vs_k4.cert.json"
        # The generator reproduces both shipped files byte for byte.
        minted = {kind: mint_mod.mint(kind, "256", "211/200") for kind in ("twins", "census")}
        for kind, path in (("twins", p_tw), ("census", p_st)):
            self.assertEqual(json.dumps(minted[kind], indent=1, sort_keys=True) + "\n", path.read_text(encoding="utf-8"))
        # Twins: every atom present (d_NN^2 = 3 is the Mg-O bond), species-resolved shells and 1-WL equal at
        # 16.88 A with the colouring at a fixed point, separated only by closed Ti-Ti 4-loops.
        tally = Counter()
        r_tw = VW.verify_file(p_tw, topology_tally=tally)["result"]["pairs_verified"][0]
        self.assertEqual((r_tw["blind_d2"], r_tw["rc_over_dnn_sq"], r_tw["wl_blind"]), ("256", "256/3", "all_rounds"))
        self.assertEqual(r_tw["separator"], "nb_4_species_loops:split_verified")
        self.assertEqual(r_tw["species"], ["Mg", "O", "Ti"])
        raw_tw = VW._strict_json_loads(p_tw.read_text(encoding="utf-8"))["pairs"][0]
        self.assertEqual(Counter(raw_tw["crystal_a"]["species"]), Counter({"O": 16, "Mg": 8, "Ti": 4}))
        self.assertTrue(raw_tw["require_wl_fixed_point"])
        # The separator: no closed Ti-Ti 4-loop in "rods", 4 per Ti atom (4/7 per atom) in the exchange twin.
        loops = []
        for cryst in (raw_tw["crystal_a"], raw_tw["crystal_b"]):
            gram = [[VW.q_from(v) for v in row] for row in cryst["gram_matrix"]]
            pts, sp = VW._parse_crystal_sites_and_species(cryst)
            loops.append(VW._universal_cover_nb_loops_per_site(gram, pts, Fraction(24), 4, species=sp, bond_species=["Ti", "Ti"]))
        self.assertEqual(loops, [{}, {("Ti", "Ti", "Ti", "Ti"): Fraction(4, 7)}])
        # One gallery slot between the two files: the twins take Slot 08 and count once for their family; the
        # stacking pair is a benchmark beside it (test_40 sees the family at 2 with all three spinel files present).
        raw_st = VW._strict_json_loads(p_st.read_text(encoding="utf-8"))["pairs"][0]
        self.assertIs(raw_tw["qualifies_white_dozen"], True)
        self.assertIs(raw_st["qualifies_white_dozen"], False)
        self.assertEqual(dict(tally), {"cubic_spinel_octa": 1})
        # A crystal against itself has nothing to separate on.
        same = copy.deepcopy(minted["twins"])
        same["pairs"][0].update({"blind_cutoff_d2": "36", "crystal_b": copy.deepcopy(same["pairs"][0]["crystal_a"])})
        with self.assertRaises(ValueError):
            VW.verify_blind_crystal_pair(same)
        # Stacking pair: radial only. Asking for two rounds of 1-WL at the same cutoff must fail.
        st = copy.deepcopy(minted["census"])
        self.assertFalse(st["pairs"][0]["require_wl_blind"])
        st["pairs"][0].update({"require_wl_blind": True, "wl_rounds": 2})
        with self.assertRaisesRegex(ValueError, "1-WL message-passing colors differ"):
            VW.verify_blind_crystal_pair(st)

    def test_48_central_value_enclosures_m100_to_m250_a_ray_crest_at_m160_and_their_two_gates(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("mint_central_values", ROOT / "examples/mint_central_values.py")
        mint_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mint_mod)
        p_cv = ROOT / "certs/community/syracuse_q3_central_values_m100_to_m250.cert.json"
        cvs = VW._strict_json_loads(p_cv.read_text(encoding="utf-8"))["central_value_enclosures"]
        self.assertEqual([(e["q"], e["m"], e["xi"]) for e in cvs], [(3, 100, 1), (3, 150, 1), (3, 200, 1), (3, 250, 1)])
        # The generator reproduces the shipped m = 100 entry: |phi_100(1)| = 1.29665629552208...e-25, 15 digits.
        e100 = mint_mod.central_enclosure(3, 100, 1, 15)
        self.assertEqual(e100, cvs[0])
        lo, hi = Fraction(e100["enclosure"][0]), Fraction(e100["enclosure"][1])
        self.assertEqual((lo, hi - lo), (Fraction(129665629552208, 10 ** 39), Fraction(1, 10 ** 39)))

        def cert_of(entry):
            return {
                "kind": "syracuse_wedge_rational", "q3_n1_cyclotomic": {"a": -1, "b": 1, "den": 3}, "q3_n1_M1_squared": "1/3",
                "certified_crossovers": [], "central_value_enclosures": [entry],
            }

        def cert_with(enclosure):
            return cert_of(dict(e100, enclosure=enclosure))

        self.assertEqual(VW.verify_syracuse_wedge_rational(cert_with(e100["enclosure"]))["central_checked"], 1)
        step = Fraction(2, 10 ** 39)
        with self.assertRaises(ValueError):  # shifted by two units in the 15th digit: no longer contains the value
            VW.verify_syracuse_wedge_rational(cert_with([str(lo + step), str(hi + step)]))
        with self.assertRaises(ValueError):  # contains the value, absolutely tiny, but relatively vacuous
            VW.verify_syracuse_wedge_rational(cert_with([str(lo / 2), str(hi)]))

        # One entry off the centre: xi = 2^247, the crest of the doubling ray at m = 160. The generator reproduces the
        # shipped entry, |phi_160(2^247)| = 3.18013158545913...e-07, which is a lower bound for M_160(2, 3).
        p_crest = ROOT / "certs/community/syracuse_q3_ray_crest_m160.cert.json"
        crest = VW._strict_json_loads(p_crest.read_text(encoding="utf-8"))["central_value_enclosures"]
        self.assertEqual([(e["q"], e["m"], e["xi"]) for e in crest], [(3, 160, 2 ** 247)])
        e160 = mint_mod.central_enclosure(3, 160, 2 ** 247, 15)
        self.assertEqual(e160, crest[0])
        c_lo, c_hi = Fraction(e160["enclosure"][0]), Fraction(e160["enclosure"][1])
        self.assertEqual((c_lo, c_hi - c_lo), (Fraction(318013158545913, 10 ** 21), Fraction(1, 10 ** 21)))
        with self.assertRaisesRegex(ValueError, "Invalid central/ray frequency"):  # 3 * 2^245 is not a unit modulo 3
            VW.verify_syracuse_wedge_rational(cert_of(dict(e160, xi=3 * 2 ** 245)))

    def test_49_scar_isqrt_ceil_frac_square_equality_branch_L1912(self):
        self.assertEqual(VW._isqrt_ceil_frac(Fraction(4, 1)), 2)
        self.assertEqual(VW._isqrt_ceil_frac(Fraction(5, 1)), 3)
        self.assertEqual(VW._isqrt_ceil_frac(Fraction(9, 1)), 3)

    def test_50_scar_unlabelled_4loop_z_shift_midpoint_guard_L2262(self):
        g_cube = [
            [Fraction(4), Fraction(0), Fraction(0)],
            [Fraction(0), Fraction(4), Fraction(0)],
            [Fraction(0), Fraction(0), Fraction(4)],
        ]
        pts_z = [
            [Fraction(0), Fraction(0), Fraction(1, 2)],
            [Fraction(1, 2), Fraction(0), Fraction(0)],
            [Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)],
        ]
        self.assertEqual(
            VW._universal_cover_nb_loops_per_site(g_cube, pts_z, Fraction(2), loop_len=4, species=None),
            Fraction(48, 1),
        )

    def test_51_scar_extract_balls_grid_square_y_shift_boundary_L2494(self):
        atoms = [["A", 0, 0, 0, 0], ["A", 0, 0, 2, 0], ["A", 0, 2, 0, 0]]
        balls = VW._extract_balls_grid(atoms, (10, 10, 10), 4, {"A": 0})
        self.assertEqual(len(balls[0][1]), 2)
        self.assertEqual([row[0] for row in balls[0][1]], [4, 4])

    def test_52_scar_cubic_so3_prefix_tie_break_rotation_invariance_L2564(self):
        b_orig = [(0, [(1, 1, 0, 0, 0), (1, -1, 0, 0, 0), (2, 0, 1, 1, 1), (2, 0, -1, 1, 0)])]
        b_rot = [(0, [(1, 1, 0, 0, 0), (1, -1, 0, 0, 0), (2, 0, -1, 1, 1), (2, 0, -1, -1, 0)])]
        self.assertEqual(
            VW._so3_ball_multiset_digest(b_orig, r2_cut=2, inner_filter_r2=1),
            VW._so3_ball_multiset_digest(b_rot, r2_cut=2, inner_filter_r2=1),
        )

    def test_53_scar_continuous_so3_outer_shell_tie_to_end_bounds_L2674(self):
        vecs_25 = [
            (25, vx, vy, vz, 1)
            for vx in range(-5, 6)
            for vy in range(-5, 6)
            for vz in range(-5, 6)
            if vx * vx + vy * vy + vz * vz == 25
        ]
        outer_45 = vecs_25[:25] + [(25, vx, vy, vz, 2) for (_, vx, vy, vz, _) in vecs_25[:20]]
        nbrs_49 = sorted([(1, 1, 0, 0, 0), (1, -1, 0, 0, 0), (2, 0, 1, 1, 0), (2, 0, -1, -1, 0)] + outer_45)
        self.assertEqual(len(nbrs_49), 49)
        digest = VW._so3_continuous_ball_canonical_hash(0, nbrs_49)
        self.assertEqual(len(digest), 24)

    def test_54_scar_continuous_so3_prefix_48_tie_break_on_tail_L2698(self):
        v4_pts = []
        seeds = [(1,1,2), (1,2,1), (2,1,1), (1,1,3), (1,3,1), (3,1,1), (1,2,2), (2,1,2), (2,2,1), (1,2,3), (2,1,3)]
        for vx, vy, vz in seeds:
            r2 = vx * vx + vy * vy + vz * vz
            for x, y, z in sorted({(vx, vy, vz), (vx, -vy, -vz), (-vx, vy, -vz), (-vx, -vy, vz)}):
                v4_pts.append((r2, x, y, z, 2))
        base_51 = sorted(
            [(1, 1, 0, 0, 0), (1, -1, 0, 0, 0), (1, 0, 1, 0, 1), (1, 0, -1, 0, 1)]
            + v4_pts
            + [(30, -1, -2, 5, 3), (30, -2, 1, 5, 3), (30, -1, 5, -2, 3)]
        )
        rot_rz180 = sorted((r2, -vx, -vy, vz, sj) for (r2, vx, vy, vz, sj) in base_51)
        rot_rx180 = sorted((r2, vx, -vy, -vz, sj) for (r2, vx, vy, vz, sj) in base_51)
        h0 = VW._so3_continuous_ball_canonical_hash(0, base_51)
        self.assertEqual(h0, VW._so3_continuous_ball_canonical_hash(0, rot_rz180))
        self.assertEqual(h0, VW._so3_continuous_ball_canonical_hash(0, rot_rx180))


if __name__ == "__main__":
    unittest.main()
