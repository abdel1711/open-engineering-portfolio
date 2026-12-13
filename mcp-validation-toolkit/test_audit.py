import asyncio
import unittest
from pathlib import Path

from audit import audit

FIXTURE = Path(__file__).parent / "engineering_mcp_audit" / "example_server.py"


class AuditTests(unittest.TestCase):
    def test_discovery_only(self):
        r = asyncio.run(audit(FIXTURE, ["add"]))
        self.assertTrue(r["passed"])
        self.assertEqual(r["mode"], "discovery")
        self.assertEqual(r["tool_count"], 1)
        self.assertFalse(any(c["check"].startswith("fixture_") for c in r["checks"]))

    def test_missing_expected(self):
        self.assertFalse(asyncio.run(audit(FIXTURE, ["missing"]))["passed"])

    def test_native_fixture_probes(self):
        r = asyncio.run(audit(FIXTURE, ["add"], True))
        self.assertTrue(r["passed"])
        self.assertTrue(any(c["check"] == "fixture_invalid_call" for c in r["checks"]))

    def test_probes_restricted(self):
        with self.assertRaises(ValueError):
            asyncio.run(audit(Path(__file__), [], True))


class AuditCLITests(unittest.TestCase):
    def invoke(self, args):
        import contextlib
        import io
        import json
        import sys
        from unittest.mock import patch

        from audit import main

        out = io.StringIO()
        with (
            patch.object(sys, "argv", ["audit.py", *args]),
            contextlib.redirect_stdout(out),
        ):
            code = main()
        return code, json.loads(out.getvalue())

    def test_cli_success(self):
        code, report = self.invoke(["--expect", "add", "--probe-fixture"])
        self.assertEqual(code, 0)
        self.assertTrue(report["passed"])

    def test_cli_missing_tool(self):
        code, report = self.invoke(["--expect", "absent"])
        self.assertEqual(code, 1)
        self.assertFalse(report["passed"])

    def test_cli_missing_script(self):
        code, report = self.invoke(["--server", "does-not-exist.py"])
        self.assertEqual(code, 2)
        self.assertEqual(report["status"], "BLOCKED")
