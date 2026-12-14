# Open Engineering Portfolio

**Practical research directions for reproducible scientific computing, machine learning and software engineering.**

Ten independent project concepts, each with a concrete problem, a proposed architecture, input/output contracts, a synthetic or public-data demonstration, and a staged roadmap.

> **Current status: design / pre-alpha.** This repository contains research specifications and ten small executable educational demonstrations. No production readiness or adoption is claimed.

| Project | Question it aims to answer |
| --- | --- |
| [Sensitivity Lab](sensitivity-lab/README.md) | Which parameters actually drive a complex system? |
| [Model Distillation Lab](model-distillation-lab/README.md) | How can a smaller model retain useful behavior while reducing inference cost? |
| [MCP Validation Toolkit](mcp-validation-toolkit/README.md) | How can tool interoperability be tested reproducibly? |
| [Agent Context Toolkit](agent-context-toolkit/README.md) | How can agents exchange traceable, portable context? |
| [GraphRAG Toolkit](graphrag-toolkit/README.md) | How can retrieved evidence be traced through a document graph? |
| [Data Engineering Toolkit](data-engineering-toolkit/README.md) | How can data contracts, quality checks and lineage be made reproducible? |
| [DevOps Automation Toolkit](devops-automation-toolkit/README.md) | How can deployment readiness be measured and audited? |
| [Predictive Graph Intelligence](predictive-graph-intelligence/README.md) | Can latent prediction improve graph retrieval? |
| [Entity-Relation Attention Lab](entity-relation-attention-lab/README.md) | Can structured relations inform attention? |
| [Secure Frontend Lab](secure-frontend-lab/README.md) | How does server-side token handling change browser security? |

## Engineering approach

- Build on published methods, public standards and established libraries.
- Start with small, independently reproducible examples.
- Keep source provenance, configuration and evaluation evidence separate.
- Compare real measurements with independent references; report failures as well as successes.
- Prefer modular interfaces, safe defaults and measurable outcomes.

## What's next?

Extend the narrow demonstrations, maintain the scoped open-source MCP toolkit, and independently measure full research hypotheses before making release claims. The roadmaps are proposals, not delivery commitments.

Feedback on scope, relevant existing tools and missing use cases is welcome through GitHub discussions or issues if enabled.

## License and status

This is a mixed-license public portfolio. **Only [MCP Validation Toolkit](mcp-validation-toolkit/) is MIT-licensed**, starting with version 0.4.1. The other nine labs are not granted an open-source license. See [the precise licensing boundary](LICENSE-SCOPE.md). Third-party licenses and GitHub terms are unaffected. Project descriptions were prepared with AI assistance.

## Run all demonstrations' tests

Python 3.12 is the reference environment. Create a fresh virtual environment, install `requirements.lock.txt` with `python -m pip install --require-hashes -r requirements.lock.txt`, and run `python -B validate.py`. Each lab runs in its own subprocess. To use the isolated container, run `docker compose build` then `docker compose run --rm validation`. The container uses no external network at runtime. CI runs the same test command. Container and CI results must be checked separately.

Every project has a limited educational demonstration. A passing test is evidence for its stated scope only, not for the wider research proposal.

## Validation evidence

The historical V3 demonstrations passed 44 tests on Windows and 44 in an isolated Linux Docker container. See the [actual runner reports](reports/README.md) and [GitHub Actions](https://github.com/abdel1711/open-engineering-portfolio/actions). This is scoped POC evidence, not production certification.

## Flagship workflows (V4)

Three labs now include reusable or comparative workflows beyond the initial educational examples: [native scientific analysis](sensitivity-lab), [MCP contract audit](mcp-validation-toolkit), and [HTTP token-exposure comparison](secure-frontend-lab). All other labs and their original tests remain available. Full research hypotheses and production readiness remain unverified.

V4 validation: 62 tests passed on Windows and 62 on Linux Docker. See [V4 evidence](reports/README.md#v4-evidence).

## Quality and maintenance

See [contribution guidance](CONTRIBUTING.md), [security policy](SECURITY.md), [change history](CHANGELOG.md) and [agent instructions](AGENTS.md). The runtime dependency lock records resolved versions and SHA-256 hashes. Quality checks are scoped to this public repository; no external certification is implied.

### V5 measured quality

80 tests passed in a clean Windows environment; combined measured coverage 90.42%. See [quality evidence](reports/V5-QUALITY.md) for the actual reports, scope and outstanding findings.

[![CI](https://github.com/abdel1711/open-engineering-portfolio/actions/workflows/validate.yml/badge.svg)](https://github.com/abdel1711/open-engineering-portfolio/actions/workflows/validate.yml)

## V6 installable preview and maintenance

[Engineering MCP Audit 0.3.0](mcp-validation-toolkit/README.md) is a packaged local stdio audit. See the [actual installation report and artifact hashes](reports/v6-package.json), [V6 quality reports](reports/v6-gates.json), [maintenance policy](MAINTAINERS.md), [roadmap](ROADMAP.md) and [documentation page](docs/index.html). At V6 the source was public without an approved open-source license.

**Project website:** https://abdel1711.github.io/open-engineering-portfolio/

**V7 maintenance:** see [container security review](reports/V7-SECURITY.md) for the initial scanner findings, applied updates and remaining production blockers. The periodic vulnerability gate is not bypassed. The [installable preview](https://github.com/abdel1711/open-engineering-portfolio/releases/tag/portfolio-v0.6.0-preview) is not production certified.

## V8 trust and maintenance

The runtime and development dependency locks record exact versions and SHA-256 hashes. GitHub Actions use verified commit references. Private vulnerability reporting is enabled. The [fuzzing campaign](reports/v8-fuzz.json) ran 10,000 Atheris inputs with no crash; the [quality report](reports/v8-gates.json) preserves tool outcomes. The container security gate remains unsuppressed. The 0.3.1 package attestation is only valid when verified against the actual artifact. At V8 no open-source license or community adoption was claimed.

## V9 — contract regression audit

The installable MCP audit 0.4.0 captures an SDK-discovered contract and detects added, removed and structurally changed tools before upgrades. See [the CLI and scope](mcp-validation-toolkit/README.md#contract-regression-audit-040), [clean installation evidence](reports/v9-package.json), [current tests](reports/v9-tests.json) and [quality gates](reports/v9-gates.json). Snapshots may contain sensitive schema metadata; only the bundled synthetic arithmetic fixture is represented in the public report. Historical V3–V8 reports are retained. At V9 the source remained a public preview without an approved open-source license.

## V10 — scoped open-source MCP toolkit

[MCP Validation Toolkit 0.4.1](mcp-validation-toolkit/) adopts the MIT license for the toolkit only. See [license](mcp-validation-toolkit/LICENSE), [contributor quick start](mcp-validation-toolkit/CONTRIBUTING.md) and [scope](LICENSE-SCOPE.md). The portfolio is not licensed as a whole; no external adoption or production certification is claimed. Check current CI and release artifacts for validation of this version.
