"""Exact maximum-coverage models and separate full enumeration checks."""

from itertools import combinations


import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def masks_matrix(distances, radius):
    return distances <= radius


def evaluate(coverage, combo, population, older):
    captured = coverage[:, list(combo)].any(axis=1)
    return int(population[captured].sum()), int(older[captured].sum()), captured


def fixed_count_combinations(size, count, fixed=()):
    available = [i for i in range(size) if i not in fixed]
    for remaining in combinations(available, count - len(fixed)):
        yield tuple(sorted((*fixed, *remaining)))


def enumerate_results(coverage, k, population, older, fixed=()):
    return [
        (c, *evaluate(coverage, c, population, older)[:2])
        for c in fixed_count_combinations(coverage.shape[1], k, fixed)
    ]


def maximum_coverage(coverage, k, population, older, fixed=(), pop_floor=0):
    n, m = coverage.shape
    count = np.r_[np.ones(m), np.zeros(n)]
    link = np.c_[-coverage.astype(float), np.eye(n)]
    upper = np.ones(m + n)
    lower = np.zeros(m + n)
    lower[list(fixed)] = 1
    policy = np.r_[np.zeros(m), population]
    matrices = [count, *link, policy]
    lb = np.r_[k, np.full(n, -np.inf), pop_floor]
    ub = np.r_[k, np.zeros(n), np.inf]
    target = older if pop_floor else population
    # Integer-valued population objectives fix the primary criterion first.
    # Enumeration applies a documented deterministic tie-break to equally good solutions.
    coef = -np.r_[np.zeros(m), target]
    result = milp(
        coef,
        integrality=np.ones(n + m),
        bounds=Bounds(lower, upper),
        constraints=LinearConstraint(np.array(matrices), lb, ub),
        options={"mip_rel_gap": 0.0},
    )
    if not result.success:
        raise RuntimeError(result.message)
    chosen = tuple(np.flatnonzero(result.x[:m] > 0.5))
    counts = evaluate(coverage, chosen, population, older)[:2]
    possible = [
        row
        for row in enumerate_results(coverage, k, population, older, fixed)
        if row[1] >= pop_floor
    ]
    if pop_floor:
        best = min(possible, key=lambda row: (-row[2], -row[1], row[0]))
        assert counts[1] == best[2]
    else:
        best = min(possible, key=lambda row: (-row[1], -row[2], row[0]))
        assert counts[0] == best[1]
    assert len(chosen) == k and set(fixed).issubset(chosen)
    return best
