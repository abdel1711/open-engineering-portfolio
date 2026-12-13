import unittest

from poc import attention, demo


class AttentionTests(unittest.TestCase):
    def test_normalization(self):
        for matrix in demo().values():
            for row in matrix:
                self.assertAlmostEqual(sum(row), 1)

    def test_zero_bias(self):
        a = [[1, 2], [3, 4]]
        self.assertEqual(attention(a), attention(a, [[0, 0], [0, 0]]))

    def test_generic_bias(self):
        r = demo()
        self.assertGreater(r["illustrative_additive_bias"][0][1], r["baseline"][0][1])

    def test_invalid_shape(self):
        with self.assertRaises(ValueError):
            attention([[0, 1]])


class AttentionBoundaryTests(unittest.TestCase):
    def test_empty_softmax(self):
        from poc import softmax

        with self.assertRaises(ValueError):
            softmax([])

    def test_incompatible_bias(self):
        with self.assertRaises(ValueError):
            attention([[1, 2], [3, 4]], [[0]])
