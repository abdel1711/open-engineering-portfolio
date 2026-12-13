import unittest

from poc import check


class DevOpsTests(unittest.TestCase):
    def test_native_version(self):
        r = check("python-version")
        self.assertEqual(r["exit_code"], 0)
        self.assertIn("Python", r["output"])

    def test_sqlite(self):
        self.assertEqual(check("sqlite-import")["status"], "PASS")

    def test_allowlist(self):
        with self.assertRaises(ValueError):
            check("arbitrary")

    def test_timeout(self):
        self.assertEqual(check("python-version", timeout=0)["status"], "BLOCKED")
