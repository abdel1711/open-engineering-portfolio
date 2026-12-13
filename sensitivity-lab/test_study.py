import math
import unittest

from study import ishigami, optimize, study


class NativeStudyTests(unittest.TestCase):
    def test_ishigami_analytic_indices(self):
        r = study(ishigami, ["x1", "x2", "x3"], [[-math.pi, math.pi]] * 3, n=2048)
        self.assertEqual(r["evaluations"], 2048 * 5)
        for row, s, t in zip(
            r["parameters"], [0.3139, 0.4424, 0], [0.5576, 0.4424, 0.2437]
        ):
            self.assertAlmostEqual(row["S1"], s, delta=0.06)
            self.assertAlmostEqual(row["ST"], t, delta=0.06)

    def test_morris_screening(self):
        r = study(
            lambda x: x[0] + 4 * x[1], ["a", "b"], [[0, 1]] * 2, method="morris", n=32
        )
        self.assertEqual(r["evaluations"], 96)
        self.assertAlmostEqual(r["parameters"][0]["mu_star"], 1)
        self.assertAlmostEqual(r["parameters"][1]["mu_star"], 4)

    def test_repeatable(self):
        args = (lambda x: x[0] + 2 * x[1], ["a", "b"], [[0, 1]] * 2)
        self.assertEqual(study(*args, n=128), study(*args, n=128))

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            study(lambda x: x[0], ["a"], [[0, 1]], n=15)

    def test_nonfinite_model(self):
        with self.assertRaises(ValueError):
            study(lambda x: float("nan"), ["a"], [[0, 1]], n=16)

    def test_duplicate_names(self):
        with self.assertRaises(ValueError):
            study(lambda x: 1, ["a", "a"], [[0, 1]] * 2, n=16)

    def test_optimization(self):
        r = optimize(
            lambda x: (x[0] - 0.3) ** 2 + (x[1] + 0.4) ** 2, ["x", "y"], [[-2, 2]] * 2
        )
        self.assertLess(r["objective"], 1e-8)
        self.assertGreater(r["evaluations"], 0)


class StudyBoundaryTests(unittest.TestCase):
    def test_bad_bounds_and_unknown_method(self):
        with self.assertRaises(ValueError):
            study(lambda x: x[0], ["a"], [[1, 0]], n=16)
        with self.assertRaises(ValueError):
            study(lambda x: x[0], ["a"], [[0, 1]], method="unknown", n=16)

    def test_invalid_iterations_and_nonfinite_objective(self):
        with self.assertRaises(ValueError):
            optimize(lambda x: x[0], ["a"], [[0, 1]], maxiter=0)
        from study import NonfiniteObjectiveError

        with self.assertRaises(NonfiniteObjectiveError):
            optimize(lambda x: float("inf"), ["a"], [[0, 1]])

    def test_cli_morris(self):
        import contextlib
        import io
        import json
        import sys
        from unittest.mock import patch

        from study import main

        out = io.StringIO()
        with (
            patch.object(
                sys, "argv", ["study.py", "--method", "morris", "--samples", "16"]
            ),
            contextlib.redirect_stdout(out),
        ):
            main()
        report = json.loads(out.getvalue())
        self.assertEqual(report["method"], "morris")
        self.assertEqual(report["evaluations"], 64)

    def test_cli_optimization(self):
        import contextlib
        import io
        import json
        import sys
        from unittest.mock import patch

        from study import main

        out = io.StringIO()
        with (
            patch.object(sys, "argv", ["study.py", "--method", "optimize"]),
            contextlib.redirect_stdout(out),
        ):
            main()
        self.assertLess(json.loads(out.getvalue())["objective"], 1e-8)
