"""Run each lab's tests in a separate Python process and collect real outcomes."""

import argparse
import json
import pathlib
import platform
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
LABS = (
    "sensitivity-lab",
    "model-distillation-lab",
    "mcp-validation-toolkit",
    "agent-context-toolkit",
    "graphrag-toolkit",
    "data-engineering-toolkit",
    "devops-automation-toolkit",
    "predictive-graph-intelligence",
    "entity-relation-attention-lab",
    "secure-frontend-lab",
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=pathlib.Path)
    args = parser.parse_args()
    reports = []
    for lab in LABS:
        try:
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "unittest",
                    "discover",
                    "-p",
                    "test*.py",
                    "-v",
                ],
                cwd=ROOT / lab,
                check=False,
                capture_output=True,
                text=True,
                timeout=60,
            )
            combined = proc.stdout + "\n" + proc.stderr
            match = re.search(r"Ran (\d+) tests?", combined)
            n = int(match.group(1)) if match else 0
            status = (
                "PASS"
                if proc.returncode == 0
                and n > 0
                and not re.search(
                    r"skipped=|expected failures=|unexpected successes=", combined
                )
                else "FAIL"
            )
            entry = {
                "lab": lab,
                "tests_run": n,
                "status": status,
                "exit_code": proc.returncode,
            }
            if status != "PASS":
                print(combined, file=sys.stderr)
        except subprocess.TimeoutExpired:
            entry = {
                "lab": lab,
                "tests_run": 0,
                "status": "BLOCKED",
                "reason": "timeout",
            }
        reports.append(entry)
        print(f"{lab}: {entry['status']} ({entry['tests_run']} tests)")
    report = {
        "python": platform.python_version(),
        "platform": platform.system(),
        "labs": reports,
        "total_tests": sum(x["tests_run"] for x in reports),
        "all_passed": all(x["status"] == "PASS" for x in reports),
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
