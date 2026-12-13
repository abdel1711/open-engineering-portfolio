import unittest

from poc import estimate


class SensitivityTests(unittest.TestCase):
    def test_additive_analytic_reference(self):
        r = estimate(lambda x: x[0] + 2 * x[1], [(0, 1), (0, 1)], n=16000)
        for i, expected in enumerate((0.2, 0.8)):
            self.assertAlmostEqual(r[i]["first_order"], expected, delta=0.045)
            self.assertAlmostEqual(r[i]["total_order"], expected, delta=0.045)

    def test_interaction(self):
        r = estimate(lambda x: x[0] * x[1], [(-1, 1), (-1, 1)], n=16000)
        for x in r:
            self.assertAlmostEqual(x["first_order"], 0, delta=0.06)
            self.assertAlmostEqual(x["total_order"], 1, delta=0.06)

    def test_reproducibility(self):
        def f(x):
            return x[0] ** 2

        self.assertEqual(estimate(f, [(0, 1)], n=100), estimate(f, [(0, 1)], n=100))

    def test_constant(self):
        with self.assertRaises(ValueError):
            estimate(lambda x: 1, [(0, 1)], n=10)
