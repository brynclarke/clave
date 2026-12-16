"""Small regressions for the exploratory forecast and disk sonification."""
import cmath
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from examples import carry_eclipse as eclipse  # noqa: E402
from referee import verify_white as VW  # noqa: E402


class CarryEclipseTests(unittest.TestCase):
    def test_grid_wins_before_smooth_crest(self):
        law, low, r = eclipse.heights(3001, 2999, 1549)
        harmonic, high, s = eclipse.heights(3001, 8997, 1549)
        self.assertLess(harmonic[1542], law[1542])
        self.assertGreater(harmonic[1543], law[1543])
        for n in (1543, 1548, 1549):
            _, a = eclipse.crest(low, n, r[n])
            _, b = eclipse.crest(high, n, s[n])
            self.assertGreaterEqual(a, law[n])
            self.assertGreaterEqual(b, harmonic[n])
            self.assertEqual(b > a, n == 1549)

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
