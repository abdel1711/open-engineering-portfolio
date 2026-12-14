# Contributing to Engineering MCP Audit

This is an MIT-licensed pre-alpha project. Contributions are welcome for the
original source, tests and documentation within this directory only.

## Quick start

From the repository root, use a fresh Python 3.12 virtual environment:

```sh
python -m pip install --require-hashes -r requirements-dev.lock.txt
python -m pip install --no-build-isolation --no-deps ./mcp-validation-toolkit
engineering-mcp-audit --expect add --probe-fixture --include-contract > baseline.json
engineering-mcp-audit --baseline baseline.json
python -B validate.py
```

Open an issue describing your use case, expected and actual results, revision
and OS. Use only a synthetic server or a server you own and are authorized to
test. Never attach credentials, actual private server schemas or private
resources. Sensitive security reports go through the repository security policy.

For a pull request, use a scoped branch, add independent tests, document
limitations and explain the actual validation commands and results. By
submitting code to this MIT-licensed directory, confirm that you have the
right to contribute it under the MIT license. Identify any third-party
material and preserve its required notices; do not copy code of unknown origin.

All required CI checks must pass. Automated review is not human approval.
No response-time or production-support commitment is implied.
