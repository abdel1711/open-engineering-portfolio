import asyncio
import unittest

from poc import inspect_server


class MCPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = asyncio.run(inspect_server())

    def test_discovery(self):
        self.assertIn("add", self.report["tools"])
        self.assertEqual(set(self.report["schema"]["required"]), {"a", "b"})

    def test_real_call(self):
        r = self.report["success"]
        self.assertFalse(r.get("isError", False))
        self.assertEqual(r["content"][0]["text"], "5")

    def test_missing_argument(self):
        self.assertTrue(self.report["invalid"]["isError"])
