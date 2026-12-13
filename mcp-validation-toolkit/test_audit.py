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


class ContractTests(unittest.TestCase):
    def test_native_snapshot_and_strict_comparison(self):
        from engineering_mcp_audit.contract import compare

        baseline = asyncio.run(audit(FIXTURE, include_contract=True))["contract"]
        report = asyncio.run(audit(FIXTURE, baseline=baseline))
        self.assertTrue(report["passed"])
        self.assertNotIn("contract", report)
        self.assertEqual(report["contract_diff"], compare(baseline, baseline))

    def test_actual_sdk_contract_drift(self):
        import tempfile

        baseline = asyncio.run(audit(FIXTURE, include_contract=True))["contract"]
        # A separate synthetic server with a changed signature and another tool.
        with tempfile.TemporaryDirectory() as temp:
            script = Path(temp) / "changed_server.py"
            script.write_text(
                "from mcp.server.mcpserver import MCPServer\n"
                "server=MCPServer('changed-fixture')\n"
                "@server.tool()\n"
                "def add(a: int, b: int, c: int) -> int:\n return a+b+c\n"
                "@server.tool()\n"
                "def extra() -> int:\n return 1\n"
                "if __name__ == '__main__':\n server.run(transport='stdio')\n",
                encoding="utf-8",
            )
            report = asyncio.run(audit(script, baseline=baseline))
        self.assertFalse(report["passed"])
        self.assertEqual(report["contract_diff"]["added"], ["extra"])
        self.assertEqual(report["contract_diff"]["removed"], [])
        self.assertEqual(
            report["contract_diff"]["changed"],
            [{"name": "add", "fields": ["input_schema"]}],
        )

    def test_removed_tool_and_order_independence(self):
        from engineering_mcp_audit.contract import compare, fingerprint

        one = {
            "schema_version": 1,
            "tools": {
                "a": {
                    "input_schema": {"type": "object", "properties": {}},
                    "output_schema": None,
                }
            },
        }
        reordered = {
            "tools": {
                "a": {
                    "output_schema": None,
                    "input_schema": {"properties": {}, "type": "object"},
                }
            },
            "schema_version": 1,
        }
        self.assertEqual(fingerprint(one), fingerprint(reordered))
        report = compare(one, {"schema_version": 1, "tools": {}})
        self.assertEqual(report["removed"], ["a"])
        self.assertFalse(report["passed"])

    def test_invalid_baseline(self):
        import tempfile

        from engineering_mcp_audit.contract import read_baseline

        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "baseline.json"
            for value in (
                '{"schema_version":1,"schema_version":1,"tools":{}}',
                '{"schema_version":2,"tools":{}}',
                '{"schema_version":1,"tools":[]}',
                '{"schema_version":1,"tools":{"x":{}}}',
            ):
                p.write_text(value, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_baseline(p)
            p.write_bytes(b" " * 2_000_001)
            with self.assertRaises(ValueError):
                read_baseline(p)

    def test_cli_snapshot_roundtrip(self):
        import contextlib
        import io
        import json
        import sys
        import tempfile
        from unittest.mock import patch

        from audit import main

        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "baseline.json"
            out = io.StringIO()
            with (
                patch.object(sys, "argv", ["audit.py", "--include-contract"]),
                contextlib.redirect_stdout(out),
            ):
                self.assertEqual(main(), 0)
            p.write_text(out.getvalue(), encoding="utf-8")
            out = io.StringIO()
            with (
                patch.object(sys, "argv", ["audit.py", "--baseline", str(p)]),
                contextlib.redirect_stdout(out),
            ):
                self.assertEqual(main(), 0)
            self.assertTrue(json.loads(out.getvalue())["contract_diff"]["passed"])
