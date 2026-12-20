"""Exact replay, counterexamples and ledger mutations for Day 6 Unitary Jewels."""

from fractions import Fraction
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from examples import unitary_jewels as UJ  # noqa: E402


class UnitaryJewelsTests(unittest.TestCase):
    def test_gate0_ast_hygiene_on_verifier_and_test_module(self):
        g_mod = UJ.audit_gate0_source(Path(UJ.__file__).resolve())
        g_tst = UJ.audit_gate0_source(Path(__file__).resolve())
        self.assertTrue(g_mod["gate0_clean"])
        self.assertTrue(g_tst["gate0_clean"])

    def test_gate0_rejects_incompatible_source_but_allows_mask_or(self):
        cases = (
            (b"x = 1 / 2", "ast.Div"),
            (b"x = 1.5", "non-integer"),
            (b"x = 1j", "non-integer"),
            (b"x = float(1)", "banned name"),
            (b"import math", "banned import"),
            (b"from numpy.linalg import norm", "banned import"),
            (b"x = 1\r\n", "Unix LF"),
            (b"# \xff", "ASCII"),
            (b"match x:\n    case 1: pass", "3.9 syntax"),
            (b"def f(x: int | str, /): pass", "union syntax"),
            (b"def f() -> int | str: pass", "union syntax"),
            (b"x: list[int | str]", "union syntax"),
        )
        with TemporaryDirectory() as d:
            path = Path(d).joinpath("probe.py")
            for src, reason in cases:
                with self.subTest(src=src), self.assertRaisesRegex(ValueError, reason):
                    path.write_bytes(src)
                    UJ.audit_gate0_source(path)
            path.write_bytes(b"mask = (1 << p) | (1 << q)\n")
            self.assertTrue(UJ.audit_gate0_source(path)["gate0_clean"])

    def test_rhythm_lift_bridge_census_and_rulers(self):
        rep = UJ.build_unitary_jewels_report()
        self.assertEqual(rep["status"], "WHITE")
        self.assertEqual(
            rep["rhythm_lift_bridge"]["canonical_d12_chords"],
            [[0, 1, 3, 7], [0, 1, 4, 6]],
        )
        with patch.object(UJ.RL, "OMEGA", 2066):  # The other root is not this lift.
            with self.assertRaisesRegex(ValueError, "multiplier"):
                UJ.check_rhythm_bridge()
        self.assertEqual(rep["orbit_moments"]["s7_derangement_share"], "103/280")
        self.assertEqual(rep["orbit_moments"]["d12_factorial_moments_1_2_3"], [1, 6, 55])
        self.assertEqual(rep["orbit_moments"]["aff_z12_factorial_moments_1_2_3"], [1, 5, 34])
        self.assertEqual(rep["pythagorean_tritones"]["comma"], "531441/524288")

        cen = rep["z12_census"]
        self.assertEqual(cen["dihedral_classes"], 224)
        self.assertEqual(cen["interval_signatures"], 201)
        self.assertEqual(cen["homometric_twins"], 23)
        self.assertEqual(cen["dihedral_hexachords"], 50)
        self.assertEqual(cen["self_complementary_hexachords"], 20)
        self.assertEqual(cen["hexachord_twin_pairs"], 15)
        self.assertEqual(cen["single_note_flips_tested"], 12288)
        self.assertEqual((cen["twins_joined_by_1_flip"], cen["twins_joined_by_2_flips"]), (11, 6))
        self.assertEqual((cen["twins_joined_by_x5"], cen["twins_joined_by_complement"]), (9, 15))
        self.assertEqual(len(cen["unique_unweighted_trichord_rulers"]), 2)

    def test_parseval_on_twins_off_twins_and_unequal_sizes(self):
        pb = UJ.build_unitary_jewels_report()["parseval_bispectrum"]
        self.assertEqual(UJ.parse_frac(pb["twin_4z15_4z29_gap"]), Fraction(1, 6))
        self.assertEqual(UJ.parse_frac(pb["off_twin_delta_c3"]), Fraction(5, 24))
        self.assertEqual(UJ.parse_frac(pb["off_twin_delta_c2"]), Fraction(1, 4))
        self.assertEqual(UJ.parse_frac(pb["off_twin_bispectrum_total"]), Fraction(11, 24))
        parts = [UJ.parse_frac(pb["unequal_size_" + k]) for k in ("delta_c3", "delta_c2", "singleton_term")]
        self.assertEqual(parts, [Fraction(1, 12), Fraction(1, 6), Fraction(1, 72)])
        self.assertEqual(sum(parts), UJ.bispectrum_real_sq_norm12((0, 1, 2), (0, 1)))
        self.assertEqual(UJ.bispectrum_real_sq_norm12((), (0,)), Fraction(1, 72))

    def test_flip_and_small_circle_edges(self):
        self.assertEqual(UJ.interval_vec((0, 1, 5), 12), UJ.interval_vec((1, 5, 6), 12))
        self.assertNotEqual(UJ.interval_vec((0, 1), 12), UJ.interval_vec((1, 6), 12))
        n8 = UJ.run_exhaustive_circle_census(8)
        self.assertEqual((n8["dihedral_classes"], n8["chords_ge_3"]), (30, 24))
        self.assertEqual((n8["interval_twin_pairs"], n8["dihedral_3deck_failures"]), (1, 0))
        self.assertEqual(UJ.run_exhaustive_circle_census(9)["interval_twin_pairs"], 0)

    def test_handed_split_requires_both_orientations(self):
        a, b = (0, 1, 3), (0, 9, 11)
        self.assertNotEqual(UJ.k_deck(a, 12, 3, True), UJ.k_deck(b, 12, 3, True))
        self.assertFalse(UJ.handed_3deck_splits(a, b, 12))

    def test_fourth_order_separators(self):
        expected = {
            18: ((0, 1, 3, 9), 3, 4, 12),
            20: ((0, 1, 2, 4), 1, 2, 46),
            21: ((0, 1, 3, 9), 3, 4, 14),
            24: ((0, 1, 2, 3), 4, 3, 92),
        }
        records = UJ.build_unitary_jewels_report()["fourth_order_witnesses"]
        self.assertEqual({r["n"] for r in records}, set(expected))
        for r in records:
            n = r["n"]
            with self.subTest(n=n):
                a, b = r["chord_a"], r["chord_b"]
                shape, left, right, count = expected[n]
                self.assertEqual(UJ.k_deck(a, n, 3), UJ.k_deck(b, n, 3))
                self.assertEqual(UJ.k_deck(a, n, 4)[shape], left)
                self.assertEqual(UJ.k_deck(b, n, 4)[shape], right)
                self.assertEqual(r["differing_dihedral_4shapes"], count)
                self.assertEqual(r["handed_3deck_splits"], n != 24)
                self.assertEqual(UJ.registered_deck(a, n, 3) == UJ.registered_deck(b, n, 3), n == 24)

    def test_committed_unitary_jewels_ledger(self):
        ledger_path = ROOT.joinpath("docs", "unitary_jewels", "unitary_jewels_ledger.json")
        raw = ledger_path.read_bytes()
        with TemporaryDirectory() as d:
            minted = Path(d).joinpath("ledger.json")
            UJ.main(["--mint", str(minted)])
            self.assertEqual(minted.read_bytes(), raw)
        doc = UJ.strict_json_loads(raw.decode("ascii"))
        ver = UJ.verify_unitary_jewels_ledger(doc)
        self.assertEqual(ver, {"status": "WHITE", "twins_verified": 23, "witnesses_verified": 4})

    def test_strict_json(self):
        for token in ("0.166667", "1e2", "NaN", "Infinity", "-Infinity"):
            with self.subTest(token=token), self.assertRaisesRegex(ValueError, "Banned JSON"):
                UJ.strict_json_loads('{"gap": ' + token + '}')
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            UJ.strict_json_loads('{"outer": {"a": 1, "a": 2}}')
        with self.assertRaisesRegex(ValueError, "Unix LF"):
            UJ.strict_json_loads('{}\r\n')

    def test_replay_binds_metadata_and_nested_types(self):
        for key, value in (("status", "other"), ("handles", []), ("gate0_clean", 1), ("extra", True)):
            doc = UJ.build_unitary_jewels_report()
            doc[key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "top-level keys" if key == "extra" else key):
                UJ.verify_unitary_jewels_ledger(doc)
        doc = UJ.build_unitary_jewels_report()
        offline = doc["release_boundary"]["reported_offline_census_not_run_in_default_ci"]
        offline["dihedral_3deck_failure_circles"]["24"]["failures"] = 0
        with self.assertRaisesRegex(ValueError, "release_boundary"):
            UJ.verify_unitary_jewels_ledger(doc)
        doc = UJ.build_unitary_jewels_report()
        doc["orbit_moments"]["d12_factorial_moments_1_2_3"][0] = True
        with self.assertRaisesRegex(ValueError, "orbit_moments"):
            UJ.verify_unitary_jewels_ledger(doc)
        doc = UJ.build_unitary_jewels_report()
        doc["z12_census"]["homometric_twins"] = 22
        with self.assertRaisesRegex(ValueError, "z12_census"):
            UJ.verify_unitary_jewels_ledger(doc)

    def test_witness_types_and_canonical_membership(self):
        doc = UJ.build_unitary_jewels_report()
        witnesses = doc["fourth_order_witnesses"]
        first = witnesses[0]
        for key, value in (
            ("id", " "), ("n", "18"), ("chord_a", [False] + first["chord_a"][1:]),
            ("one_per_antipodal_pair", 0), ("handed_3deck_splits", 1),
            ("differing_dihedral_4shapes", "12"), ("extra", 1),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                UJ.verify_higher_circle_witness({**first, key: value})
        witnesses[-1] = first
        with self.assertRaisesRegex(ValueError, "fourth_order_witnesses"):
            UJ.verify_unitary_jewels_ledger(doc)
        witnesses.pop()
        with self.assertRaisesRegex(ValueError, "fourth_order_witnesses"):
            UJ.verify_unitary_jewels_ledger(doc)

    def test_witness_rejects_false_ties_and_false_separators(self):
        records = {r["n"]: r for r in UJ.build_unitary_jewels_report()["fourth_order_witnesses"]}
        a = records[18]
        with self.assertRaisesRegex(ValueError, "already separate"):
            UJ.verify_higher_circle_witness(dict(a, n=12, chord_a=[0, 1, 4, 6], chord_b=[0, 1, 3, 7]))
        with self.assertRaisesRegex(ValueError, "equivalent"):
            UJ.verify_higher_circle_witness(dict(a, chord_b=a["chord_a"]))
        with self.assertRaisesRegex(ValueError, "interval vector"):
            UJ.verify_higher_circle_witness(dict(a, chord_b=list(range(9))))
        with self.assertRaisesRegex(ValueError, "handed_3deck_splits"):
            UJ.verify_higher_circle_witness(dict(records[20], handed_3deck_splits=False))
        with self.assertRaisesRegex(ValueError, "differing_dihedral_4shapes"):
            UJ.verify_higher_circle_witness(dict(records[21], differing_dihedral_4shapes=12))
        with self.assertRaisesRegex(ValueError, "one_per_antipodal_pair"):
            UJ.verify_higher_circle_witness(dict(records[24], one_per_antipodal_pair=False))
        records[24]["chord_a"][-1] = 12
        with self.assertRaises(ValueError):
            UJ.verify_higher_circle_witness(records[24])


if __name__ == "__main__":
    unittest.main()
