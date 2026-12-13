"""Binary soft-target distillation on independent synthetic data."""

import math
import random


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-60, min(60, z))))


def dataset(n, seed):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        x, y = rng.uniform(-2, 2), rng.uniform(-2, 2)
        teacher = 2 * x - y + 0.7 * x * y
        label = int(rng.random() < sigmoid(teacher))
        rows.append(((1, x, y), label, teacher))
    return rows


def logit(w, x):
    return sum(a * b for a, b in zip(w, x))


def train(rows, alpha=0.5, temperature=2, epochs=100, lr=0.25):
    if not rows or not 0 <= alpha <= 1 or temperature <= 0 or epochs < 1:
        raise ValueError("Invalid training configuration")
    w = [0.0] * len(rows[0][0])
    for _ in range(epochs):
        grad = [0.0] * len(w)
        for x, label, teacher in rows:
            z = logit(w, x)
            # Gradient of hard-label BCE + T^2 soft-target BCE.
            d = (1 - alpha) * (sigmoid(z) - label) + alpha * temperature * (
                sigmoid(z / temperature) - sigmoid(teacher / temperature)
            )
            for j, v in enumerate(x):
                grad[j] += d * v
        w = [v - lr * g / len(rows) for v, g in zip(w, grad)]
    return w


def evaluate(rows, w):
    p = [sigmoid(logit(w, x)) for x, _, _ in rows]
    labels = [y for _, y, _ in rows]
    eps = 1e-12
    return {
        "accuracy": sum((a >= 0.5) == bool(b) for a, b in zip(p, labels)) / len(p),
        "log_loss": -sum(
            b * math.log(max(a, eps)) + (1 - b) * math.log(max(1 - a, eps))
            for a, b in zip(p, labels)
        )
        / len(p),
    }


def demo():
    trainset, testset = dataset(500, 11), dataset(300, 22)
    return {
        name: evaluate(testset, train(trainset, alpha=a))
        for name, a in [("hard_label_student", 0), ("distilled_student", 0.7)]
    }


if __name__ == "__main__":
    import json

    print(json.dumps(demo(), indent=2))
