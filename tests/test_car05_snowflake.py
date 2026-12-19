"""Unit and anti-forgery tests for Car 5 (Pauling's Hexagonal Snowflake):
  - Gate-0 zero-float Pauling-Nagle loop expansions across Ih, Ic, sI, sII, sH
  - Nagle u^12 (114 vs 111) linked-cluster split and u^14 (1044 vs 1068) 8/9 rebound
  - T = 2 Lasker-Reichhelm (1901) corresponding-squares, post-capture corridor, & anti-forgery saddle proof
"""

import copy
from fractions import Fraction
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from examples import pauling_ice_clathrate_loops as pauling  # noqa: E402
from examples import zugzwang_triangulation_parlor as parlor  # noqa: E402
from referee import verify_white as VW  # noqa: E402


class Car05PaulingSnowflakeTests(unittest.TestCase):
    def test_gate0_ast_hygiene_on_both_car05_modules(self):
        g_ice = pauling.audit_gate0_source(Path(pauling.__file__).resolve())
        g_zz = parlor.audit_gate0_source(Path(parlor.__file__).resolve())
        self.assertTrue(g_ice["gate0_clean"])
        self.assertTrue(g_zz["gate0_clean"])

    def test_five_water_frameworks_and_nagle_u12_split(self):
        rep = pauling.build_car05_loop_report(include_u14=False)
        self.assertEqual(rep["status"], "WHITE")
        self.assertEqual(
            [c["ice_orientations_W"] for c in rep["finite_pauling_nagle_identities"]],
            [18, 38, 90],
        )
        fw = rep["five_water_frameworks"]
        self.assertEqual(set(fw.keys()), {"Ih", "Ic", "sI", "sII", "sH"})
        self.assertEqual(fw["sI"]["vertices_per_primitive_cell"], 46)
        self.assertEqual(fw["sII"]["vertices_per_primitive_cell"], 34)
        self.assertEqual(fw["sH"]["vertices_per_primitive_cell"], 34)
        for clath in ("sI", "sII", "sH"):
            self.assertEqual(fw[clath]["euler_3torus_cage_closure"]["chi_T3"], 0)

        split = rep["ih_vs_ic_12bond_nagle_split"]
        self.assertEqual(split["Ih"]["nagle_series_a"], {"6": "2", "8": "3", "10": "36", "12": "114"})
        self.assertEqual(split["Ic"]["nagle_series_a"], {"6": "2", "8": "3", "10": "36", "12": "111"})
        self.assertEqual(
            pauling.parse_frac(split["Ih"]["W_per_site_through_u12"])
            - pauling.parse_frac(split["Ic"]["W_per_site_through_u12"]),
            Fraction(1, 118098),
        )

        seed_res = VW.verify_file(ROOT / "certs" / "car05_blind_crystal_seed.cert.json")
        self.assertEqual(len(seed_res["result"]["pairs_verified"]), 2)

    def test_lasker_reichhelm_1901_saddle_corridors_and_anti_forgery(self):
        cert = parlor.solve_lasker_reichhelm_arena()
        self.assertEqual(cert["classical_breakthrough_ply_horizon"], 17)
        verdict = parlor.verify_saddle_certificate(cert)
        self.assertEqual(verdict["status"], "WHITE")
        self.assertEqual(verdict["certified_max_plies"], 27)
        self.assertEqual(verdict["unique_first_move"], "b1")
        self.assertEqual(verdict["reciprocal_zugzwang_count"], 13)
        self.assertTrue(verdict["post_capture_corridors_verified"])

        forged_move = copy.deepcopy(cert)
        forged_move["winning_rank_witness"]["a1-a7-w"]["move"] = "b2"
        with self.assertRaisesRegex(ValueError, "leaves W_win"):
            parlor.verify_saddle_certificate(forged_move)

        forged_rank = copy.deepcopy(cert)
        forged_rank["winning_rank_witness"]["a1-a7-w"]["rank"] = 26
        with self.assertRaisesRegex(ValueError, "Non-decreasing rank"):
            parlor.verify_saddle_certificate(forged_rank)

        forged_fort = copy.deepcopy(cert)
        victim_key = next(k for k in forged_fort["drawing_fortress_witness"] if k.endswith("-w"))
        del forged_fort["drawing_fortress_witness"][victim_key]
        with self.assertRaisesRegex(ValueError, "leaves D_fort"):
            parlor.verify_saddle_certificate(forged_fort)

    def test_committed_car05_snowflake_json_ledgers_and_u14_rebound(self):
        loops_json = ROOT / "docs" / "car05_snowflake" / "pauling_5framework_loops.json"
        saddle_json = ROOT / "docs" / "car05_snowflake" / "lasker_reichhelm_1901_saddle.json"
        self.assertTrue(loops_json.is_file())
        self.assertTrue(saddle_json.is_file())
        loops_obj = pauling.strict_json_loads(loops_json.read_text(encoding="ascii"))
        saddle_obj = parlor.strict_json_loads(saddle_json.read_text(encoding="ascii"))

        ver_loops = pauling.verify_car05_loop_ledger(loops_obj)
        self.assertEqual(ver_loops["a12_split"], [114, 111])
        self.assertEqual(ver_loops["a14_rebound"], [1044, 1068])
        u14 = loops_obj["ih_vs_ic_14bond_rebound"]
        self.assertEqual(u14["cancelled_fraction_of_u12_lead"], "8/9")
        self.assertEqual(
            pauling.parse_frac(u14["Ih"]["W_per_site_through_u14"])
            - pauling.parse_frac(u14["Ic"]["W_per_site_through_u14"]),
            Fraction(1, 1062882),
        )
        self.assertEqual(parlor.verify_saddle_certificate(saddle_obj)["certified_max_plies"], 27)


if __name__ == "__main__":
    unittest.main()
