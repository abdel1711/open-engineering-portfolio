import unittest

from poc import demo, fit, graph_examples, predict


class PredictionTests(unittest.TestCase):
    def test_heldout_loss(self):
        r = demo()
        self.assertLess(r["predictor_mse"], 0.1 * r["zero_baseline_mse"])

    def test_independent_splits(self):
        self.assertNotEqual(graph_examples(10, 1), graph_examples(10, 2))

    def test_predict_without_target(self):
        x, _ = graph_examples(1, 2)[0]
        self.assertEqual(len(predict(fit(graph_examples(20, 1)), x)), 2)

    def test_deterministic(self):
        x = graph_examples(20, 1)
        self.assertEqual(fit(x), fit(x))


class PredictionBoundaryTests(unittest.TestCase):
    def test_empty_training_set(self):
        with self.assertRaises(ValueError):
            fit([])
