"""Run real quality tools; retain non-green outcomes and reports."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from validate import LABS

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "quality-output"


def run(args, timeout=120):
    try:
        p = subprocess.run(
            args,
            cwd=ROOT,
            check=False,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        print(f"{Path(args[0]).name} {' '.join(args[1:4])}: {p.returncode}", flush=True)
        if p.returncode:
            print(p.stderr[-1500:], file=sys.stderr)
        return p.returncode
    except (OSError, subprocess.TimeoutExpired) as e:
        print(type(e).__name__, file=sys.stderr)
        return 124


def python(*args):
    return [sys.executable, "-m", *args]


def main():
    OUT.mkdir(exist_ok=True)
    gates = {}
    gates["ruff"] = run(python("ruff", "check", "."))
    gates["format"] = run(python("ruff", "format", "--check", "."))
    gates["tests"] = run(
        [sys.executable, "-B", "validate.py", "--report", "quality-output/tests.json"]
    )
    # Coverage is scoped to in-process lab source; child MCP server execution is
    # not assumed to be covered. Separate processes avoid module-name collisions.
    os.environ["COVERAGE_FILE"] = str(OUT / ".coverage")
    gates["coverage_erase"] = run(python("coverage", "erase"))
    codes = [
        run(
            python(
                "coverage",
                "run",
                "--parallel-mode",
                "--source",
                ".",
                "-m",
                "unittest",
                "discover",
                "-s",
                lab,
                "-p",
                "test*.py",
            )
        )
        for lab in LABS
    ]
    gates["coverage_tests"] = max(codes)
    gates["coverage_combine"] = run(python("coverage", "combine"))
    gates["coverage_report"] = run(
        python("coverage", "json", "-o", "quality-output/coverage.json")
    )
    gates["coverage_threshold"] = run(python("coverage", "report", "--fail-under=85"))
    excludes = ",".join(
        p.as_posix() for lab in LABS for p in Path(lab).glob("test*.py")
    )
    gates["bandit_raw"] = run(
        python(
            "bandit",
            "-r",
            *LABS,
            "validate.py",
            "-x",
            excludes,
            "-f",
            "json",
            "-o",
            "quality-output/bandit.json",
        )
    )
    # Retain ALL findings; block high severity and medium with medium/high confidence.
    if gates["bandit_raw"] in (0, 1) and (OUT / "bandit.json").exists():
        findings = json.loads((OUT / "bandit.json").read_text(encoding="utf-8"))[
            "results"
        ]
        gates["bandit_threshold"] = int(
            any(
                x["issue_severity"] == "HIGH"
                or (x["issue_severity"] == "MEDIUM" and x["issue_confidence"] != "LOW")
                for x in findings
            )
        )
    else:
        gates["bandit_threshold"] = 2
    gates["dependency_audit"] = run(
        python(
            "pip_audit",
            "-r",
            "requirements.lock.txt",
            "--no-deps",
            "--disable-pip",
            "--require-hashes",
            "-f",
            "json",
            "-o",
            "quality-output/pip-audit.json",
        )
    )
    cyclonedx = shutil.which(
        "cyclonedx-py",
        path=str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", ""),
    )
    gates["sbom"] = (
        run(
            [
                cyclonedx,
                "requirements",
                "requirements.lock.txt",
                "--output-reproducible",
                "--of",
                "JSON",
                "-o",
                "quality-output/sbom.json",
            ]
        )
        if cyclonedx
        else 2
    )
    passed = all(v == 0 for k, v in gates.items() if k != "bandit_raw")
    result = {
        "exit_codes": gates,
        "configured_gates_passed": passed,
        "bandit_raw_is_retained": True,
        "scope": "public labs, not production certification",
    }
    (OUT / "gates.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
