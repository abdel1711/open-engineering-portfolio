# Contributing

This is a public pre-alpha engineering portfolio with a scoped MIT-licensed component. Code contributions are welcome to [MCP Validation Toolkit](mcp-validation-toolkit/CONTRIBUTING.md) under its MIT license. The other nine labs remain outside that grant; see [licensing scope](LICENSE-SCOPE.md). Do not assume permission to redistribute other materials or submit third-party code without rights.

For feedback, open an issue describing the problem, reproduction, expected/observed behavior and environment. Use only synthetic or authorized public examples. Never include secrets or personal data.

For approved development: create a fresh Python 3.12 environment, install `python -m pip install --require-hashes -r requirements.lock.txt`, and run `python -B validate.py`. Install quality tools separately or run the CI workflow. Report actual failures and preserve independent test references. A green test suite is not a security certification.
