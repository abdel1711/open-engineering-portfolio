import asyncio
from pathlib import Path
import unittest
from audit import audit

FIXTURE=Path(__file__).with_name("example_server.py")
class AuditTests(unittest.TestCase):
    def test_discovery_only(self):
        r=asyncio.run(audit(FIXTURE,["add"]))
        self.assertTrue(r["passed"])
        self.assertEqual(r["mode"],"discovery")
        self.assertEqual(r["tool_count"],1)
        self.assertFalse(any(c["check"].startswith("fixture_") for c in r["checks"]))
    def test_missing_expected(self):
        self.assertFalse(asyncio.run(audit(FIXTURE,["missing"]))["passed"])
    def test_native_fixture_probes(self):
        r=asyncio.run(audit(FIXTURE,["add"],True))
        self.assertTrue(r["passed"])
        self.assertTrue(any(c["check"]=="fixture_invalid_call" for c in r["checks"]))
    def test_probes_restricted(self):
        with self.assertRaises(ValueError):
            asyncio.run(audit(Path(__file__),[],True))
