# DevOps Automation Toolkit

**Make deployment readiness visible, repeatable and auditable.**

A proposed toolkit for configuration validation, deployment preflight checks and evidence collection across development environments.

Status: initial educational proof of concept; broader roadmap remains design / pre-alpha.

## Proposed features

- Declarative preflight configuration with environment-specific requirements.
- Dependency, configuration, artifact and service-health checks.
- Optional adapters for Docker Compose and CI environments.
- Read-only checks by default; explicitly scoped deployment actions only.
- Evidence manifest: command, version, status, timestamps and redacted diagnostics.
- CI templates and documented rollback guidance.

## Architecture

Environment + policy -> preflight runner -> native tool adapters -> evidence collector -> readiness report.

Inputs: non-secret environment specification, allowed commands, check definitions and artifact references.
Outputs: PASS/FAIL/BLOCKED/NOT VERIFIED results, redacted logs, manifest and exit code.

## Example

Deploy a fictional HTTP service in an isolated local container environment, validate its configuration and health endpoint, then demonstrate how a deliberately incorrect configuration produces an actual failed check.

## Proposed layout

src/devops_toolkit/ (policy, runner, adapters, evidence); examples/; tests/; docs/; .github/workflows/ (planned).

## Roadmap

V0.1: check manifest and read-only runner. V0.2: Docker adapter and health checks. V0.3: CI examples and evidence report. Later: additional environment adapters.

Success criteria: safe defaults, bounded execution, repeatable checks, meaningful exit codes and no secret leakage. Native tools produce results; the toolkit orchestrates and reports them.

## Executable demonstration (V0.1)

Read-only native subprocess checks for Python and SQLite, allowlist and timeouts. No deployment engine or production audit coverage yet.

From this directory, run `python -B -m unittest discover -p test*.py -v`. Run `python poc.py` for the demonstration. See the root README for dependencies and shared validation.
