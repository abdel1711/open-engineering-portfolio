"""Monte Carlo estimates of first and total Sobol indices for independent inputs."""

import random
import statistics


def estimate(model, bounds, n=12000, seed=7):
    if n < 2 or not bounds or any(lo >= hi for lo, hi in bounds):
        raise ValueError("Invalid sample design")
    rng = random.Random(seed)

    def sample():
        return [rng.uniform(lo, hi) for lo, hi in bounds]

    a, b = [sample() for _ in range(n)], [sample() for _ in range(n)]
    fa, fb = [model(x) for x in a], [model(x) for x in b]
    var = statistics.pvariance(fa + fb)
    if var <= 0:
        raise ValueError("Output variance must be positive")
    result = []
    for j in range(len(bounds)):
        fc = [model(x[:j] + [y[j]] + x[j + 1 :]) for x, y in zip(a, b)]
        # Jansen estimators, no clipping: finite sample noise is visible.
        first = 1 - sum((v - w) ** 2 for v, w in zip(fb, fc)) / (2 * n * var)
        total = sum((v - w) ** 2 for v, w in zip(fa, fc)) / (2 * n * var)
        result.append({"parameter": j, "first_order": first, "total_order": total})
    return result


def demo():
    return estimate(lambda x: x[0] + 2 * x[1], [(0, 1), (0, 1)])


if __name__ == "__main__":
    import json

    print(json.dumps(demo(), indent=2))
