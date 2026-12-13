import unittest

from poc import EvidenceGraph, demo


class GraphTests(unittest.TestCase):
    def test_multihop(self):
        self.assertEqual(
            [x["evidence_id"] for x in demo()], ["synthetic-01", "synthetic-02"]
        )

    def test_bound_and_cycle(self):
        g = EvidenceGraph()
        g.add("a", "r", "b", "d1")
        g.add("b", "r", "a", "d2")
        self.assertEqual(len(g.retrieve("a", 1)), 1)
        self.assertEqual(len(g.retrieve("a", 9)), 2)

    def test_idempotent(self):
        g = EvidenceGraph()
        g.add("a", "r", "b", "d")
        g.add("a", "r", "b", "d")
        self.assertEqual(len(g.retrieve("a")), 1)

    def test_unknown(self):
        self.assertEqual(EvidenceGraph().retrieve("x"), [])


class GraphBoundaryTests(unittest.TestCase):
    def test_negative_depth(self):
        with self.assertRaises(ValueError):
            EvidenceGraph().retrieve("x", -1)

    def test_empty_edge(self):
        with self.assertRaises(ValueError):
            EvidenceGraph().add("a", "", "b", "e")
