# Entity-Relation Attention Lab

**Explore how structured relationships can inform attention.**

Status: research proposal with a generic educational demonstration. Compare standard attention against published relation-aware methods on synthetic graph-labelled inputs. Evaluate graph reasoning, robustness to noisy edges, ablations, compute cost and generalization to unseen graphs. Use equal training budgets and held-out evaluation. No novel mechanism, trained model or measured improvement is claimed.

Milestones: public baseline reproduction; synthetic benchmark; comparison; documented results. Specific model architecture and integration details are outside the public scope.

Public background: [Self-Attention with Relative Position Representations (NAACL 2018)](https://aclanthology.org/N18-2074/).

## Executable demonstration (V0.1)

A generic additive bias on synthetic attention scores, with softmax and shape tests. No trained Transformer, learned relation encoding or novel integration mechanism.

From this directory, run `python -B -m unittest discover -p test*.py -v`. Run `python poc.py` for the demonstration. See the root README for dependencies and shared validation.
