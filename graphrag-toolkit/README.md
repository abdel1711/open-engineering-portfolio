# GraphRAG Toolkit

**Trace answers back to documents, entities and relationships.**

A proposed modular toolkit for reproducible graph-based retrieval from independently licensed or synthetic documents.

Status: initial educational proof of concept; broader roadmap remains design / pre-alpha.

## Proposed features

- Document ingestion and deterministic chunk IDs.
- Pluggable entity and relationship extraction with evidence spans.
- Graph storage adapter (initial candidate: Neo4j).
- Hybrid text and graph retrieval with configurable traversal limits.
- Evaluation of extraction and retrieval against independent reference datasets.
- Provenance-aware answer context export and error reporting.

## Architecture

Documents -> ingestion -> extraction adapter -> graph store -> retrieval -> evidence package -> optional answer generator.

Inputs: document collection, extraction configuration, retrieval query, graph policy.
Outputs: document/chunk IDs, entities, relationships, source evidence, ranked retrieval results and evaluation reports.

## Example

Use a synthetic collection describing fictional organizations and software components. Run relationship and multi-hop retrieval tasks. Keep expected answers outside extraction inputs; score actual pipeline outputs independently.

## Proposed layout

src/graphrag_toolkit/ (ingest, extraction, graph, retrieval, eval); examples/; evaluation/; tests/; docs/.

## Roadmap

V0.1: document schema and ingestion. V0.2: graph extraction interface and Neo4j adapter. V0.3: retrieval and provenance. V0.4: independent evaluation and baseline comparison. Later: additional stores and extraction providers.

Success criteria: traceable evidence, repeatable ingestion, bounded traversal, explicit extraction failures and independently measured retrieval quality. No proprietary documents or manually substituted model outputs.

## Executable demonstration (V0.1)

Bounded graph traversal and evidence IDs using explicit synthetic edges. No LLM extraction, vector retrieval or answer generation is implemented yet.

From this directory, run `python -B -m unittest discover -p test*.py -v`. Run `python poc.py` for the demonstration. See the root README for dependencies and shared validation.
