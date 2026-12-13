import unittest

from poc import dataset, demo, evaluate, train


class DistillationTests(unittest.TestCase):
    def test_training_learns(self):
        rows = dataset(500, 11)
        hold = dataset(300, 22)
        self.assertLess(
            evaluate(hold, train(rows))["log_loss"],
            evaluate(hold, [0, 0, 0])["log_loss"],
        )

    def test_soft_targets_change_student(self):
        rows = dataset(200, 11)
        self.assertNotEqual(train(rows, alpha=0), train(rows, alpha=1))

    def test_deterministic(self):
        self.assertEqual(
            train(dataset(50, 1), epochs=10), train(dataset(50, 1), epochs=10)
        )

    def test_invalid_temperature(self):
        with self.assertRaises(ValueError):
            train(dataset(10, 1), temperature=0)

    def test_evaluation_metrics(self):
        for r in demo().values():
            self.assertTrue(0 <= r["accuracy"] <= 1 and r["log_loss"] >= 0)
