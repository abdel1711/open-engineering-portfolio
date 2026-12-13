# Data Engineering Toolkit

**Turn data quality and metadata expectations into reproducible engineering checks.**

A proposed collection of interoperable tools for data contracts, metadata validation, quality tests and lineage examples.

Status: initial proof of concept for SQLite nullability and uniqueness checks; remaining features are planned.

## Proposed features

- Declarative dataset contracts: schema, types, ownership and quality expectations.
- Checks for freshness, nullability, uniqueness, referential integrity and schema drift.
- Metadata import/export adapters for public standards.
- Lineage events with dataset, job and run identifiers; initial candidate: OpenLineage.
- Machine-readable validation reports suitable for CI or scheduled pipelines.
- Examples using synthetic tabular datasets and local SQL engines.

## Architecture

Dataset + contract -> engine adapter -> quality checks -> metadata and lineage events -> report.

Inputs: dataset reference, schema contract, thresholds, run metadata.
Outputs: actual check results, violations, lineage events and exit codes.

## Example

Generate fictional orders and customers. Run a transformation that produces daily aggregates. Detect a schema drift or broken foreign key, and record upstream/downstream dataset relationships without using customer data.

## Proposed layout

src/data_engineering_toolkit/ (contracts, adapters, quality, lineage, reports); examples/; tests/; docs/.

## Roadmap

V0.1: contracts and SQL checks. V0.2: lineage event integration and metadata adapter. V0.3: CI examples and quality reports. Later: optional interoperability with catalog platforms.

Success criteria: independently reproducible checks, documented thresholds, no invented lineage and clear distinction between catalog metadata and runtime evidence. Prefer established engines and standards.

## Executable proof of concept

From this directory, run `python -m unittest -v test_quality.py` and `python demo.py`. Uses the Python standard library and SQLite; no external data. This initial example does not implement full data contracts, lineage or production integration.
