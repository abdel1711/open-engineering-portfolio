"""Toy latent prediction from synthetic graph neighborhoods, not a JEPA implementation."""

import random


def graph_examples(n, seed):
    rng = random.Random(seed)
    examples = []
    for _ in range(n):
        # Each independent toy graph has two context nodes and one masked target.
        left = [rng.uniform(-1, 1), rng.uniform(-1, 1)]
        right = [rng.uniform(-1, 1), rng.uniform(-1, 1)]
        # Synthetic graph generator defines a target feature; predictor never sees it at inference.
        target = [0.6 * left[0] + 0.4 * right[0], 0.2 * left[1] + 0.8 * right[1]]
        # Fixed, nonlearned target representation.
        latent = [target[0] + target[1], target[0] - target[1]]
        examples.append((left + right, latent))
    return examples


def predict(w, x):
    return [sum(a * b for a, b in zip(row, x)) for row in w]


def fit(examples, epochs=80, lr=0.4):
    if not examples or epochs < 1:
        raise ValueError("Invalid training set")
    w = [[0.0] * 4 for _ in range(2)]
    for _ in range(epochs):
        grad = [[0.0] * 4 for _ in range(2)]
        for x, y in examples:
            for j, (p, t) in enumerate(zip(predict(w, x), y)):
                for k, v in enumerate(x):
                    grad[j][k] += 2 * (p - t) * v
        w = [
            [v - lr * g / len(examples) for v, g in zip(row, dr)]
            for row, dr in zip(w, grad)
        ]
    return w


def mse(examples, w):
    return sum((p - t) ** 2 for x, y in examples for p, t in zip(predict(w, x), y)) / (
        2 * len(examples)
    )


def demo():
    train, test = graph_examples(300, 1), graph_examples(150, 2)
    return {
        "zero_baseline_mse": mse(test, [[0] * 4, [0] * 4]),
        "predictor_mse": mse(test, fit(train)),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(demo(), indent=2))
