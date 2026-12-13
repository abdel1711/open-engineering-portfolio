# Sensitivity Lab

**Understand what drives a complex model before spending more compute optimizing it.**

A general-purpose Python toolkit proposal for global sensitivity analysis, design of experiments, uncertainty propagation and reproducible optimization. Any deterministic or stochastic function can be supplied through a small model interface; no domain-specific simulator is bundled.

Status: initial educational proof of concept; broader roadmap remains design / pre-alpha. The features below are planned, not implemented or validated.

## Why this matters

Parameter sweeps grow exponentially with dimensionality. Sensitivity analysis can identify influential parameters, distinguish main effects from interactions and support better allocation of simulation budgets.

## Planned capabilities

- Parameter-space declaration: names, bounds, distributions, units and optional constraints.
- Sampling: pseudorandom Monte Carlo, Latin hypercube, low-discrepancy Sobol sequences and structured factorial designs.
- Screening: Morris elementary effects (mu-star and sigma).
- Variance-based sensitivity: first-order, total-order and optional second-order Sobol indices with bootstrap confidence intervals.
- Uncertainty propagation: output distributions, quantiles, confidence intervals and convergence diagnostics.
- Optimization adapters: random search, differential evolution and optional Bayesian or multi-objective optimization; compare equal evaluation budgets.
- Reproducible runs: seeds, evaluation budget, failures, versioned configuration and exportable results.

A Sobol sequence is a sampling design; Sobol sensitivity indices are variance-decomposition quantities. The toolkit will keep those concepts distinct. Standard Sobol indices assume independent inputs; correlated inputs require a separately defined method. Arbitrary constrained sampling must not be passed off as a valid standard Sobol design.

## Architecture

```mermaid
flowchart LR
  A[Parameter specification] --> B[Sampling adapter]
  B --> C[Model evaluation interface]
  C --> D[Run dataset]
  D --> E[Sensitivity and uncertainty]
  D --> F[Optimization adapters]
  E --> G[Report and evidence]
  F --> G
```

Inputs: model callable, parameter definitions, sampling scheme, seed, budget.
Outputs: evaluated samples, status and provenance per evaluation, sensitivity estimates, uncertainty summaries, optimization history and machine-readable report.

## Independent demonstration

Use the public mathematical Ishigami function as a benchmark, plus a synthetic cost-quality function for optimization. No industrial model or external proprietary resource is needed. Compare numerical sensitivity estimates with independently computed analytical references only during evaluation; references must not enter the estimator.

## Proposed repository layout

- src/sensitivity_lab/ : model contracts, sampling, analysis, optimization adapters
- examples/ : synthetic models
- tests/ : sampler contracts, analytic benchmarks, reproducibility
- docs/ : methods, assumptions and tutorials
- reports/ : generated experiment artifacts (not committed as fabricated examples)

## Roadmap

1. V0.1: define model contract, parameter schema and sampling adapters using SciPy/SALib where appropriate.
2. V0.2: integrate Morris and Sobol workflows; implement evaluation-budget and convergence reporting.
3. V0.3: uncertainty propagation and independent benchmark comparisons.
4. V0.4: optimization adapters and CLI report export.
5. Later: optional parallel executors and surrogate-assisted design.

Success criteria: reproducible sample generation, documented assumptions, correct estimator behavior on analytic benchmarks, transparent evaluation counts, explicit errors and no hidden substitution of model outputs.

## Non-goals

No domain-specific physics, geometry, hardware, private datasets or proprietary optimizer implementation. Prefer established numerical libraries rather than rewriting their algorithms.

## Executable demonstration (V0.1)

Monte Carlo first- and total-order Sobol index estimates using Jansen estimators. Tests compare against analytical additive and interaction examples. Low-discrepancy Sobol sequences, Morris and optimizers remain planned.

From this directory, run `python -B -m unittest discover -p test*.py -v`. Run `python poc.py` for the demonstration. See the root README for dependencies and shared validation.

## Native scientific workflow (V0.2)

`study.py` delegates sampling and analysis to SALib 1.5.2 and global optimization to SciPy 1.15.3. The model is a caller-provided scalar function and is evaluated on actual samples. The report includes evaluation counts, seeds and confidence intervals. The independent analytic Ishigami reference is used only in tests.

Run from this directory after installing the root requirements:

```sh
python study.py --method sobol --samples 2048
python study.py --method morris --samples 32
python study.py --method optimize
```

Current scope: finite independent uniform inputs, first/total Sobol indices, Morris screening, unconstrained bounded scalar optimization. Correlated inputs, parallel orchestration and multiobjective optimization remain future work.

Reference: https://salib.readthedocs.io/en/latest/user_guide/basics.html
