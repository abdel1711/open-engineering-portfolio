"""Bounded read-only native process checks."""

import json
import subprocess
import sys

CHECKS = {
    "python-version": lambda: [sys.executable, "--version"],
    "sqlite-import": lambda: [
        sys.executable,
        "-c",
        "import sqlite3; print(sqlite3.sqlite_version)",
    ],
}


def check(name, timeout=10):
    if name not in CHECKS:
        raise ValueError("Unknown check")
    try:
        p = subprocess.run(
            CHECKS[name](), check=False, capture_output=True, text=True, timeout=timeout
        )
        return {
            "check": name,
            "status": "PASS" if p.returncode == 0 else "FAIL",
            "exit_code": p.returncode,
            "output": p.stdout.strip()[:500],
        }
    except subprocess.TimeoutExpired:
        return {"check": name, "status": "BLOCKED", "reason": "timeout"}
    except OSError:
        return {"check": name, "status": "BLOCKED", "reason": "execution unavailable"}


if __name__ == "__main__":
    results = [check(n) for n in CHECKS]
    print(json.dumps(results, indent=2))
    sys.exit(0 if all(r["status"] == "PASS" for r in results) else 1)
