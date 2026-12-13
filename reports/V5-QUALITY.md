# V5 quality evidence

Generated from the local quality tool outputs. This is scoped POC evidence, not independent certification or a production security guarantee.

| Check | Observed result |
| --- | --- |
| Test runner | 80 tests passed |
| Combined statement/branch coverage | 90.42% (85% gate) |
| Statement coverage | 92.21% |
| Branch coverage | 85.33% |
| Ruff and format checks | exit 0 |
| Bandit raw findings | 7 low, 2 medium, 0 high |
| Configured Bandit threshold | exit 0 |
| pip-audit | 0 known vulnerabilities in audited records; exit 0 |
| CycloneDX SBOM | 47 listed components |

Coverage measures in-process lab source; test files, the validation runner, and child process execution are not claimed as covered. Inspect the raw coverage report for measured files.

Bandit findings are not suppressed: subprocess use is fixed/allowlisted, seeded pseudo-randomness is for non-security experiments, and the SQL identifier findings are medium severity/low confidence. The SQL identifier quoting and catalog checks are tested with adversarial identifiers. This is a limited review, not proof of no injection vulnerability. The gate blocks high severity findings and medium severity findings with medium/high confidence.

Reproduce: install runtime dependencies using `pip install --require-hashes -r requirements.lock.txt`, install quality dependencies using `pip install -r requirements-quality.txt`, then `python quality_gates.py`. The latter retains raw reports and nonzero tool results. The runtime lock is universal, includes platform markers and hashes; audit tooling's transitive dependencies are not fully locked.

Raw evidence: [tests](v5-tests.json), [coverage](v5-coverage.json), [Bandit](v5-bandit.json), [dependency audit](v5-pip-audit.json), [SBOM](v5-sbom.json), [gate codes](v5-gates.json).

The same test suite passed in [Linux Docker](v5-linux.json).
