"""Native SALib/SciPy adapters for independent uniform inputs."""

import argparse
import json
import math
from importlib.metadata import version

import numpy as np
from SALib.analyze import morris as morris_analyze
from SALib.analyze import sobol as sobol_analyze
from SALib.sample import morris as morris_sample
from SALib.sample import sobol as sobol_sample
from scipy.optimize import differential_evolution


def problem(names, bounds):
    if (
        not names
        or len(names) != len(bounds)
        or len(set(names)) != len(names)
        or not all(isinstance(n, str) and n.strip() for n in names)
    ):
        raise ValueError("Unique nonempty parameter names required")
    if any(
        len(b) != 2 or not all(math.isfinite(v) for v in b) or b[0] >= b[1]
        for b in bounds
    ):
        raise ValueError("Finite increasing bounds required")
    return {
        "num_vars": len(names),
        "names": list(names),
        "bounds": [list(b) for b in bounds],
    }


def evaluate(model, x):
    y = np.asarray([model(row) for row in x], dtype=float)
    if y.shape != (len(x),) or not np.isfinite(y).all() or np.ptp(y) == 0:
        raise ValueError("Expected finite nonconstant scalar outputs")
    return y


def study(model, names, bounds, method="sobol", n=512, seed=7):
    p = problem(names, bounds)
    if not isinstance(n, int) or n < 4 or n > 16384:
        raise ValueError("Sample budget must be 4..16384")
    if method == "sobol":
        if n & (n - 1):
            raise ValueError("Sobol base sample count must be a power of two")
        x = sobol_sample.sample(p, n, calc_second_order=False, seed=seed)
        y = evaluate(model, x)
        r = sobol_analyze.analyze(
            p, y, calc_second_order=False, seed=seed, print_to_console=False
        )
        metrics = ("S1", "S1_conf", "ST", "ST_conf")
    elif method == "morris":
        x = morris_sample.sample(p, n, num_levels=4, seed=seed)
        y = evaluate(model, x)
        r = morris_analyze.analyze(
            p, x, y, num_levels=4, seed=seed, print_to_console=False
        )
        metrics = ("mu", "mu_star", "sigma", "mu_star_conf")
    else:
        raise ValueError("Unknown method")
    return {
        "method": method,
        "seed": seed,
        "evaluations": len(y),
        "salib": version("SALib"),
        "parameters": [
            {"name": name, **{k: float(r[k][i]) for k in metrics}}
            for i, name in enumerate(names)
        ],
    }


class NonfiniteObjectiveError(RuntimeError):
    """Objective returned a nonfinite value; preserve this across SciPy."""


def optimize(model, names, bounds, seed=7, maxiter=80):
    p = problem(names, bounds)
    if not isinstance(maxiter, int) or not 1 <= maxiter <= 500:
        raise ValueError("maxiter must be 1..500")

    def objective(x):
        y = float(model(x))
        if not math.isfinite(y):
            raise NonfiniteObjectiveError("Nonfinite objective")
        return y

    r = differential_evolution(
        objective, p["bounds"], seed=seed, maxiter=maxiter, polish=False
    )
    return {
        "method": "differential_evolution",
        "scipy": version("scipy"),
        "parameters": dict(zip(names, map(float, r.x))),
        "objective": float(r.fun),
        "evaluations": int(r.nfev),
        "converged": bool(r.success),
        "seed": seed,
    }


def ishigami(x):
    return math.sin(x[0]) + 7 * math.sin(x[1]) ** 2 + 0.1 * x[2] ** 4 * math.sin(x[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--method", choices=("sobol", "morris", "optimize"), default="sobol"
    )
    parser.add_argument("--samples", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=7)
    a = parser.parse_args()
    if a.method == "optimize":
        r = optimize(
            lambda x: (x[0] - 0.3) ** 2 + (x[1] + 0.4) ** 2,
            ["x", "y"],
            [[-2, 2]] * 2,
            seed=a.seed,
        )
    else:
        r = study(
            ishigami,
            ["x1", "x2", "x3"],
            [[-math.pi, math.pi]] * 3,
            method=a.method,
            n=a.samples,
            seed=a.seed,
        )
    print(json.dumps(r, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
