# Agent Context Toolkit

**Give agents portable, structured context without coupling memory to a single model provider.**

A proposed library for recording, retrieving, versioning and exporting context artifacts across agent workflows.

Status: initial educational proof of concept; broader roadmap remains design / pre-alpha.

## Proposed features

- Typed records: facts, decisions, tasks, evidence references, provenance and timestamps.
- Versioned portable JSON format and schema validation.
- Pluggable storage and retrieval interfaces.
- Explicit update, deduplication and conflict-handling policies.
- Context selection under a token or record budget.
- Redaction hooks, retention rules and audit exports.

## Architecture

Input adapters -> record validation -> storage interface -> retrieval and budget policy -> context package -> audit.

Inputs: synthetic records, query, context budget, access policy.
Outputs: selected records with IDs, source references, selection explanation and schema version.

## Example

A fictional software project produces a decision log and a set of tasks. A second agent retrieves relevant records by topic while preserving source references and excluding expired or restricted records.

## Proposed layout

src/agent_context/ (schema, storage, retrieval, policies, export); examples/; tests/; docs/.

## Roadmap

V0.1: schema and local storage. V0.2: retrieval, versioning and deduplication. V0.3: adapters, budget policy and audit export. Later: optional interoperable connectors.

Success criteria: deterministic IDs where appropriate, no silent overwrites, export/import round trips, enforced access boundaries and transparent provenance. No private conversation histories or provider credentials included.

## Executable demonstration (V0.1)

Deterministic content IDs, deduplication, explicit scope filtering and character budgets on synthetic records. Not a complete persistent store or production authorization system.

From this directory, run `python -B -m unittest discover -p test*.py -v`. Run `python poc.py` for the demonstration. See the root README for dependencies and shared validation.
