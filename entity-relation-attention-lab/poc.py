"""Generic additive attention bias demonstration using synthetic scores.
Not a novel relation encoding or a trained Transformer.
"""

import math


def softmax(values):
    if not values:
        raise ValueError("Empty score row")
    peak = max(values)
    exps = [math.exp(v - peak) for v in values]
    return [x / sum(exps) for x in exps]


def attention(scores, bias=None):
    if not scores or not all(len(row) == len(scores) for row in scores):
        raise ValueError("Square score matrix required")
    if bias is None:
        bias = [[0] * len(scores) for _ in scores]
    if len(bias) != len(scores) or any(len(row) != len(scores) for row in bias):
        raise ValueError("Incompatible bias shape")
    return [
        softmax([a + b for a, b in zip(row, offset)])
        for row, offset in zip(scores, bias)
    ]


def demo():
    scores = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    bias = [[0, 1, 0], [0, 0, 1], [0, 0, 0]]
    return {
        "baseline": attention(scores),
        "illustrative_additive_bias": attention(scores, bias),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(demo(), indent=2))
