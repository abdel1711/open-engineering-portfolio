# Predictive Graph Intelligence

**Can latent prediction improve evidence retrieval over a knowledge graph?**

Status: research proposal with a small educational latent-prediction demonstration; not an implemented JEPA model.

Explore graph-conditioned representation learning inspired by Joint-Embedding Predictive Architectures (JEPA). Compare a conventional graph retrieval baseline against an experimental latent prediction approach using independent synthetic graphs and held-out tasks. Evaluate ranking quality (MRR, Recall@k), evidence provenance, generalization and inference cost. Guard against target leakage and representation collapse. No improvement is assumed.

Milestones: define a benchmark; establish retrieval baselines; evaluate public representation-learning methods; report ablations and negative results. Detailed experimental architecture is outside the public scope.

Public background: [I-JEPA (CVPR 2023)](https://arxiv.org/abs/2301.08243).

## Executable demonstration (V0.1)

A linear latent predictor learns from synthetic graph neighborhoods, using separate train/test seeds and a fixed target representation. It is an educational predictive-learning experiment, not a JEPA implementation or evidence of improved GraphRAG retrieval.

From this directory, run `python -B -m unittest discover -p test*.py -v`. Run `python poc.py` for the demonstration. See the root README for dependencies and shared validation.
