# MCP Validation Toolkit

**Make tool interoperability testable instead of relying on successful demos.**

A general-purpose contract testing and diagnostics toolkit for Model Context Protocol servers, designed around published protocol specifications and supported transports.

Status: design / pre-alpha; no conformance results are claimed.

## Proposed features

- Initialization and capability negotiation checks.
- Tool discovery and declared input/output schema validation.
- Fixture-based tool invocation against explicitly allowlisted test servers.
- Error handling, timeout and malformed request diagnostics.
- Version-aware protocol profiles and optional transport adapters.
- Structured reports distinguishing protocol failure, tool failure, timeout and unsupported feature.

## Architecture

Client adapter -> protocol discovery -> test plan -> isolated execution -> evidence reporter.

Inputs: server configuration without embedded secrets, expected capabilities, version profile and synthetic fixtures.
Outputs: structured JSON test results, sanitized logs, timing data and exit codes.

## Example

A synthetic server exposes arithmetic and string transformation tools. The toolkit discovers their contracts, checks valid and invalid input handling and reports actual responses without substituting expected answers.

## Proposed layout

src/mcp_validation/ (client, discovery, contracts, runner, reports); fixtures/; examples/; tests/; docs/.

## Roadmap

V0.1: discovery and contract checks. V0.2: safe fixture runner and diagnostics. V0.3: CI integration, reporting and versioned compatibility profiles. Later: optional transport-specific testing.

Success criteria: reproducible results, no real side-effectful tool calls by default, secret-safe logs, explicit unsupported capabilities and no fabricated passes. Prefer official SDKs and existing test frameworks; complement rather than duplicate them.

## Executable demonstration (V0.1)

Native SDK stdio server, initialization, tool discovery, schema inspection, actual tool invocation and malformed-argument handling. Requires the pinned MCP SDK. This is not a full conformance suite.

From this directory, run `python -B -m unittest discover -p test*.py -v`. Run `python poc.py` for the demonstration. See the root README for dependencies and shared validation.

## Reusable local server audit (V0.2)

`audit.py` starts a trusted Python MCP server via the native SDK and performs discovery, pagination, expected tool checks and JSON Schema 2020-12 schema checks. By default it does not invoke tools. Active probes are confined to the bundled arithmetic fixture.

```sh
python audit.py --expect add
python audit.py --expect add --probe-fixture
python audit.py --server /path/to/trusted_server.py --expect tool_name
```

Exit codes: 0 checks passed, 1 checks failed, 2 execution blocked. Starting a server executes its code; only use trusted scripts in an isolated environment. This is a bounded stdio audit, not a full protocol certification or arbitrary remote scanner.

Reference: https://py.sdk.modelcontextprotocol.io/


## Installable preview (0.3.0)

The native SDK audit is packaged as a Python wheel with a console entry point.
From the repository root in an isolated Python 3.12 environment:

```sh
python -m pip install --require-hashes -r requirements.lock.txt
python -m pip install --no-deps ./mcp-validation-toolkit
engineering-mcp-audit --expect add --probe-fixture
```

The packaged fixture is the only permitted active probe. Trusted external scripts
can be discovered without invoking tools. This is a local stdio audit preview,
not comprehensive protocol certification. No open-source license has been
selected; this package is not published to PyPI.

The 0.3.1 preview uses a locked build environment and the attested-package workflow. The 0.3.0 installation evidence remains historical.
