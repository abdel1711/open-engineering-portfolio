"""Audit tool contracts through the native MCP SDK; discovery-only by default."""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from engineering_mcp_audit.contract import compare, read_baseline, snapshot


async def audit(
    script, expected=(), probe_fixture=False, *, include_contract=False, baseline=None
):
    script = Path(script).resolve(strict=True)
    if not script.is_file() or script.suffix != ".py":
        raise ValueError("A trusted local Python server script is required")
    fixture = Path(__file__).with_name("example_server.py").resolve()
    if probe_fixture and script != fixture:
        raise ValueError("Active probes are limited to the bundled synthetic fixture")
    params = StdioServerParameters(command=sys.executable, args=[str(script)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write, read_timeout_seconds=10) as session:
            init = await session.initialize()
            tools = []
            cursor = None
            seen = set()
            for _ in range(100):
                page = (
                    await session.list_tools(cursor=cursor)
                    if cursor
                    else await session.list_tools()
                )
                tools.extend(page.tools)
                cursor = page.next_cursor
                if not cursor:
                    break
                if cursor in seen:
                    raise RuntimeError("Pagination loop")
                seen.add(cursor)
            else:
                raise RuntimeError("Pagination limit exceeded")
            checks = []

            def check(name, passed):
                checks.append({"check": name, "passed": bool(passed)})

            names = [t.name for t in tools]
            check("unique_tool_names", len(set(names)) == len(names))
            for name in sorted(set(expected)):
                check("expected:" + name, name in names)
            for t in tools:
                try:
                    Draft202012Validator.check_schema(t.input_schema)
                    valid = t.input_schema.get("type") == "object"
                except SchemaError:
                    valid = False
                check("input_schema:" + t.name, valid)
                if t.output_schema is not None:
                    try:
                        Draft202012Validator.check_schema(t.output_schema)
                        valid = True
                    except SchemaError:
                        valid = False
                    check("output_schema:" + t.name, valid)
            if probe_fixture:
                result = await session.call_tool("add", {"a": 2, "b": 3})
                bad = await session.call_tool("add", {"a": 2})
                check(
                    "fixture_valid_call",
                    not result.is_error and result.content[0].text == "5",
                )
                check("fixture_invalid_call", bad.is_error)
            report = {
                "protocol_version": init.protocol_version,
                "mode": "fixture_probe" if probe_fixture else "discovery",
                "tool_count": len(tools),
                "checks": checks,
                "passed": all(c["passed"] for c in checks),
            }
            if include_contract or baseline is not None:
                current = snapshot(tools)
                if baseline is not None:
                    report["contract_diff"] = compare(baseline, current)
                    report["passed"] = (
                        report["passed"] and report["contract_diff"]["passed"]
                    )
                if include_contract:
                    report["contract"] = current
            return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--server",
        type=Path,
        default=Path(__file__).with_name("example_server.py"),
        help="Trusted Python script; starting it executes its code",
    )
    p.add_argument("--expect", action="append", default=[])
    p.add_argument(
        "--probe-fixture",
        action="store_true",
        help="Allow tool invocation only on the bundled arithmetic fixture",
    )
    p.add_argument(
        "--include-contract",
        action="store_true",
        help="Include tool schemas in JSON; inspect for sensitive metadata before sharing",
    )
    p.add_argument(
        "--baseline",
        type=Path,
        help="Compare against a previous --include-contract report or snapshot",
    )
    a = p.parse_args()
    try:
        baseline = read_baseline(a.baseline) if a.baseline else None
        r = asyncio.run(
            asyncio.wait_for(
                audit(
                    a.server,
                    a.expect,
                    a.probe_fixture,
                    include_contract=a.include_contract,
                    baseline=baseline,
                ),
                30,
            )
        )
    except Exception as e:
        print(json.dumps({"status": "BLOCKED", "error_type": type(e).__name__}))
        return 2
    print(json.dumps(r, indent=2))
    return 0 if r["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
