"""Carry-wedge forecasts, exact comparisons and disk sonification."""
import cmath
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / "docs" / "carry_eclipse"))
from audit import pair_gaps, square_probe  # noqa: E402
from examples import carry_eclipse as eclipse  # noqa: E402
from referee import verify_white as VW  # noqa: E402


class CarryEclipseTests(unittest.TestCase):
    def test_grid_wins_before_smooth_crest(self):
        law, low, r = eclipse.heights(3001, 2999, 1549)
        harmonic, high, s = eclipse.heights(3001, 8997, 1549)
        self.assertLess(harmonic[1542], law[1542])
        for n in (1543, 1546, 1548, 1549):
            self.assertGreater(harmonic[n], law[n])
            _, a = eclipse.crest(low, n, r[n])
            _, b = eclipse.crest(high, n, s[n])
            self.assertGreaterEqual(a, law[n])
            self.assertGreaterEqual(b, harmonic[n])
            self.assertEqual(b > a, n == 1549)

    def test_3023_retake_uses_full_maxima(self):
        path = ROOT / "certs/community/syracuse_q3023_n17.cert.json"
        self.assertEqual(VW.verify_file(path)["result"]["crossovers"], [(3023, 17)])
        gaps = pair_gaps(3023, 347)
        self.assertGreater(gaps[346][0], 0)
        self.assertLess(gaps[347][1], 0)

    def test_square_anchors_cover_nonunit_hole_and_transient_swap(self):
        path = eclipse.LAB_DIR / "square_tier.cert.json"
        anchors = json.loads(path.read_bytes())["central_value_enclosures"]
        self.assertEqual(VW.verify_file(path)["result"]["central_checked"], len(anchors))
        for q in (9, 11):
            self.assertEqual(square_probe(q, 5), [a for a in anchors if a["q"] == q])

    def test_real_stack_preserves_phase_control_locks_it(self):
        starts, low = eclipse.disk_stacks(3001, 2999, 12)
        _, high = eclipse.disk_stacks(3001, 8997, 12, starts)
        self.assertFalse(any(high[0]))
        for seed, rows in ((2999, low), (8997, high)):
            exact = VW._certify_wedge_int128_from_scratch(3001, 12, seed)
            for n, (lo, hi) in exact.items():
                self.assertAlmostEqual(max(map(abs, rows[n-1])), float((lo + hi) / 2))
        real, control = eclipse.voices(low, high)
        for a, b in zip(real, control):
            self.assertAlmostEqual(sum(abs(v)**2 for v in a), sum(abs(v)**2 for v in b))

        def dispersion(row):
            return cmath.phase(row[9] * row[8].conjugate()) - cmath.phase(row[3] * row[2].conjugate())

        self.assertAlmostEqual(dispersion(control[-1]), 0)
        self.assertGreater(abs(dispersion(real[-1])), 0.001)
