"""Q1: how much of a published ranking can the data support?"""

import numpy as np

from . import model
from .data import Insurer

CRITERION = 0.95


def arrays(insurers: list[Insurer]) -> tuple[np.ndarray, np.ndarray]:
    return (
        np.array([i.upheld for i in insurers], float),
        np.array([i.premium for i in insurers], float),
    )


def analyse_year(table: dict[str, Insurer], min_premium: float = 0.0, seed: int = 0) -> dict:
    insurers = sorted((i for i in table.values() if i.premium >= min_premium), key=lambda i: i.rank)
    y, e = arrays(insurers)
    n = len(insurers)
    prior = model.fit_prior(y, e)
    shape, rate = model.posterior(prior, y, e)

    # Neighbours in the published order: is the better-ranked one really lower?
    adjacent = model.prob_lower(shape[:-1], rate[:-1], shape[1:], rate[1:])
    bonferroni = 1 - (1 - CRITERION) / (n - 1)
    first, second = np.triu_indices(n, 1)
    every = model.prob_lower(shape[first], rate[first], shape[second], rate[second])

    low, high = model.rank_intervals(shape, rate, np.random.default_rng(seed))
    return {
        "insurers": n,
        "zero_upheld": int(np.sum(y == 0)),
        "prior_shape": prior.a,
        "prior_mean": prior.m,
        **model.overdispersion(y, e),
        "adjacent_pairs": n - 1,
        "adjacent_both_zero": int(np.sum((y[:-1] == 0) & (y[1:] == 0))),
        "adjacent_distinguishable": int(np.sum(adjacent >= CRITERION)),
        "adjacent_reversed": int(np.sum(adjacent <= 1 - CRITERION)),
        "adjacent_bonferroni": int(np.sum(adjacent >= bonferroni)),
        "all_pairs_distinguishable_share": float(
            np.mean(np.maximum(every, 1 - every) >= CRITERION)
        ),
        "median_rank_interval_width": float(np.median(high - low + 1)),
        "intervals": [
            {"rank": i.rank, "low": int(lo), "high": int(hi)}
            for i, lo, hi in zip(insurers, low, high, strict=True)
        ],
    }
