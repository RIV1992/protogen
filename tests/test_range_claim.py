"""Exact reference answers for the Protogen threshold task. No model is run."""
from fractions import Fraction
from pathlib import Path
import unittest


def value(x):
    """The task specifies f(x) = 4x(1-x) for real x in [0, 1]."""
    return 4 * x * (1 - x)


def product(p, q):
    """Multiply polynomials represented by coefficients in ascending order."""
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return tuple(out)


class ThresholdTask(unittest.TestCase):
    def test_rule_is_present_in_both_model_guides(self):
        # A local ownership check. Semantic and visual review remain separate.
        root = Path(__file__).resolve().parents[1]
        for folder, heading in (("skills", "Check a claim about the full range"),
                                ("locales/ru/skills", "Проверь вывод для всего диапазона")):
            with self.subTest(edition=folder):
                guide = (root / folder / "protogen/references/models.md").read_text(encoding="utf-8")
                self.assertIn("## " + heading + "\n", guide)

    def test_endpoints_miss_a_counterexample(self):
        threshold = Fraction(4, 5)
        for x in (0, 1):
            self.assertEqual(value(x), 0)
            self.assertLessEqual(value(x), threshold)
        self.assertGreater(value(Fraction(1, 2)), threshold)

    def test_inclusive_upper_bound_for_all_real_inputs(self):
        # Coefficient identity 4x(1-x) + (2x-1)^2 = 1.
        # The square is nonnegative for every real x and zero at x = 1/2.
        f = product((0, 4), (1, -1))
        square = product((-1, 2), (-1, 2))
        self.assertEqual(tuple(a + b for a, b in zip(f, square, strict=True)), (1, 0, 0))
        self.assertEqual(value(Fraction(1, 2)), 1)

    def test_same_bound_does_not_prove_a_strict_threshold(self):
        at_maximum = value(Fraction(1, 2))
        self.assertLessEqual(at_maximum, 1)
        self.assertFalse(at_maximum < 1)
        self.assertLess(value(0), 1)

    def test_unknown_input_does_not_determine_the_exact_value(self):
        self.assertNotEqual(value(0), value(Fraction(1, 2)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
