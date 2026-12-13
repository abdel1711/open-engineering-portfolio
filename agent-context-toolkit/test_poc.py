import unittest

from poc import record, select


class ContextTests(unittest.TestCase):
    def test_dedup(self):
        r = record("fact", "database ready", "synthetic")
        self.assertEqual(len(select([r, r], "database", 100)["records"]), 1)

    def test_access(self):
        r = record("fact", "database ready", "synthetic", "restricted")
        self.assertEqual(select([r], "database", 100)["records"], [])

    def test_budget(self):
        r = record("fact", "database ready", "synthetic")
        self.assertEqual(select([r], "database", 1)["records"], [])

    def test_tamper(self):
        r = record("fact", "database ready", "synthetic")
        r["text"] = "tampered"
        with self.assertRaises(ValueError):
            select([r], "tampered", 100)


class ContextBoundaryTests(unittest.TestCase):
    def test_invalid_record(self):
        with self.assertRaises(ValueError):
            record("", "text", "source")

    def test_negative_budget(self):
        with self.assertRaises(ValueError):
            select([], "database", -1)

    def test_irrelevant_record(self):
        r = record("fact", "database ready", "synthetic")
        self.assertEqual(select([r], "unrelated", 100)["records"], [])
