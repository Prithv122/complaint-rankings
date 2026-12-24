"""Q1: how much of a published ranking can the data support?"""

import numpy as np
from scipy import stats

from . import model
from .data import Insurer

CRITERION = 0.95
SIZED_PRIOR_MIN_PREMIUM = 5.0  # post-hoc sensitivity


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

    # Post-hoc: how much do the claims depend on the prior?
    claimed = adjacent >= CRITERION
    both_zero = (y[:-1] == 0) & (y[1:] == 0)
    sized = e >= SIZED_PRIOR_MIN_PREMIUM
    other_shape, other_rate = model.posterior(model.fit_prior(y[sized], e[sized]), y, e)
    other = model.prob_lower(other_shape[:-1], other_rate[:-1], other_shape[1:], other_rate[1:])
    # No prior at all: under equal rates, y[i] given y[i] + y[i+1] is binomial.
    p_values = stats.binom.cdf(y[:-1], y[:-1] + y[1:], e[:-1] / (e[:-1] + e[1:]))

    low, high = model.rank_intervals(shape, rate, np.random.default_rng(seed))
    return {
        "insurers": n,
        "zero_upheld": int(np.sum(y == 0)),
        "prior_shape": prior.a,
        "prior_mean": prior.m,
        **model.overdispersion(y, e),
        "adjacent_pairs": n - 1,
        "adjacent_both_zero": int(both_zero.sum()),
        "adjacent_distinguishable": int(claimed.sum()),
        "adjacent_distinguishable_with_a_complaint": int(np.sum(claimed & ~both_zero)),
        "adjacent_distinguishable_sized_prior": int(np.sum(other >= CRITERION)),
        "adjacent_binomial": int(np.sum(p_values <= 1 - CRITERION)),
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
