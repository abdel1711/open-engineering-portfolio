# Model Distillation Lab

**Can a compact model learn useful behavior from a larger model while reducing inference cost?**

An experimental, architecture-agnostic toolkit proposal for teacher-student knowledge distillation and transparent quality-versus-cost comparison.

Status: initial educational proof of concept; broader roadmap remains design / pre-alpha. No trained models, performance gains or validated benchmarks are claimed.

## Core experiment

Train or obtain an appropriately licensed teacher, then compare two students with the same architecture and comparable training settings:

- Baseline student: supervised training on hard labels.
- Distilled student: supervised loss plus knowledge transfer from teacher outputs.

For classification, the proposed distillation objective is:

L = (1 - alpha) * CE(y, student_logits) + alpha * T^2 * KL(softmax(teacher_logits / T) || softmax(student_logits / T))

T is the temperature and alpha balances hard-label supervision with soft-target learning. Teacher logits are generated from the training split, with the teacher frozen during student training. The held-out test split is reserved for final evaluation. Teacher selection and tuning must not use test labels.

## Architecture

```mermaid
flowchart TD
  D[Dataset and fixed splits] --> T[Teacher]
  D --> B[Baseline student]
  T --> O[Versioned teacher outputs]
  D --> S[Distilled student]
  O --> S
  T --> E[Independent evaluator]
  B --> E
  S --> E
  E --> R[Quality-cost comparison]
```

## Planned capabilities

- Teacher-output extraction and optional offline caching with model and dataset fingerprints.
- Configurable temperature, loss weights, architectures and training seeds.
- Baseline training with identical student architecture and comparable budgets.
- Quality metrics: accuracy, F1 where appropriate, calibration and per-class errors.
- Efficiency metrics: parameter count, serialized model size, peak memory, latency percentiles and throughput on a specified device and batch size.
- Reproducible experiment manifests and Pareto-style quality-cost reports.
- Later: optional feature distillation, text-model distillation, quantization and ONNX export as separately measured experiments.

## First demonstration

Use an independently selected, publicly available or synthetic classification dataset with compatible terms. Begin with a larger teacher and a smaller student, such as a small multilayer perceptron pair or a standard convolutional network pair. Never bundle training data, model weights or teacher outputs without checking rights.

Inputs: dataset and split manifest, teacher checkpoint reference, student configuration, loss configuration, device and seed.
Outputs: student checkpoints, training logs, held-out metrics and hardware-specific inference measurements.

## Proposed repository layout

- src/distillation_lab/ : teacher interface, losses, cache, training and evaluation
- configs/ : example experiment configurations
- examples/ : synthetic or public-data experiments
- tests/ : loss behavior, split isolation, cache provenance
- docs/ : theory, experiment protocol, measurement guide

## Roadmap

1. V0.1: supervised baseline, data split contract and teacher-output interface using PyTorch.
2. V0.2: temperature-based distillation, teacher cache and paired experiment.
3. V0.3: reproducible inference profiling and multi-seed comparisons.
4. V0.4: report generation and configurable architecture adapters.
5. Later: alternative model families and compression methods.

Success criteria: correct loss computation, independent test evaluation, fair baseline, documented resource costs, repeatability and transparent negative results. Distillation is not assumed to preserve quality or improve speed; both must be measured.

## Non-goals

No proprietary model extraction, unauthorized use of model outputs, claim of reproducing a teacher exactly, or publication of private weights or data.

## Executable demonstration (V0.1)

Binary soft-target learning with an explicit teacher function, a smaller linear student and independently seeded synthetic train/test data. This is a minimal numerical demonstration, not a deep network or measured deployment speedup.

From this directory, run `python -B -m unittest discover -p test*.py -v`. Run `python poc.py` for the demonstration. See the root README for dependencies and shared validation.
