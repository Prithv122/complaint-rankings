"""Check the Q1 method on insurers whose true rates are known."""

import numpy as np

from . import model
from .ranking import CRITERION


def simulate(
    premiums: np.ndarray,
    prior: model.Prior,
    *,
    replications: int = 500,
    true_rates: str = "gamma",
    seed: int = 0,
    draws: int = 1000,
) -> dict:
    """Draw true rates and counts, refit, and compare claims with the truth.

    `true_rates="lognormal"` keeps the mean and variance but breaks the model's assumption.
    """
    rng = np.random.default_rng(seed)
    n = len(premiums)
    covered, rank_covered = [], []
    claims = false = strict_claims = strict_false = tables_with_false = 0
    strict = 1 - (1 - CRITERION) / (n - 1)
    for _ in range(replications):
        if true_rates == "gamma":
            truth = rng.gamma(prior.a, prior.m / prior.a, n)
        else:
            variance = np.log1p(1 / prior.a)
            truth = rng.lognormal(np.log(prior.m) - variance / 2, np.sqrt(variance), n)
        y = rng.poisson(truth * premiums).astype(float)
        fitted = model.fit_prior(y, premiums)
        shape, rate = model.posterior(fitted, y, premiums)

        # 90% credible interval for each true rate, checked through its posterior CDF.
        cdf = model.special.gammainc(shape, rate * truth)
        covered.append(np.mean((cdf >= 0.05) & (cdf <= 0.95)))
        low, high = model.rank_intervals(shape, rate, rng, draws)
        true_rank = truth.argsort().argsort() + 1
        rank_covered.append(np.mean((true_rank >= low) & (true_rank <= high)))

        # Publish as the department does: by observed ratio, larger premium first on ties.
        order = np.lexsort((-premiums, y / premiums))
        p = model.prob_lower(shape[order][:-1], rate[order][:-1], shape[order][1:], rate[order][1:])
        wrong = truth[order][:-1] >= truth[order][1:]
        claimed = p >= CRITERION
        claims += int(claimed.sum())
        false += int((claimed & wrong).sum())
        strict_claimed = p >= strict
        strict_claims += int(strict_claimed.sum())
        strict_false += int((strict_claimed & wrong).sum())
        tables_with_false += bool((strict_claimed & wrong).any())
    return {
        "true_rates": true_rates,
        "replications": replications,
        "insurers": n,
        "prior_shape": prior.a,
        "prior_mean": prior.m,
        "rate_interval_coverage": float(np.mean(covered)),
        "rank_interval_coverage": float(np.mean(rank_covered)),
        "claimed_pairs_per_table": claims / replications,
        "false_claim_share": false / claims if claims else 0.0,
        "strict_claims_per_table": strict_claims / replications,
        "strict_false_claim_share": strict_false / strict_claims if strict_claims else 0.0,
        "strict_tables_with_a_false_claim": tables_with_false / replications,
    }


def size_dependent(
    premiums: np.ndarray,
    small: model.Prior,
    large: model.Prior,
    threshold: float,
    *,
    replications: int = 500,
    seed: int = 0,
) -> dict:
    """Post-hoc: true rates that differ by insurer size, fitted with the usual single prior."""
    rng = np.random.default_rng(seed)
    is_small = premiums < threshold
    shape_true = np.where(is_small, small.a, large.a)
    mean_true = np.where(is_small, small.m, large.m)
    covered_small, covered_large = [], []
    claims = false = 0
    for _ in range(replications):
        truth = rng.gamma(shape_true, mean_true / shape_true)
        y = rng.poisson(truth * premiums).astype(float)
        shape, rate = model.posterior(model.fit_prior(y, premiums), y, premiums)
        cdf = model.special.gammainc(shape, rate * truth)
        inside = (cdf >= 0.05) & (cdf <= 0.95)
        covered_small.append(np.mean(inside[is_small]))
        covered_large.append(np.mean(inside[~is_small]))
        order = np.lexsort((-premiums, y / premiums))
        p = model.prob_lower(shape[order][:-1], rate[order][:-1], shape[order][1:], rate[order][1:])
        claimed = p >= CRITERION
        claims += int(claimed.sum())
        false += int((claimed & (truth[order][:-1] >= truth[order][1:])).sum())
    return {
        "replications": replications,
        "threshold": threshold,
        "small_insurers": int(is_small.sum()),
        "large_insurers": int((~is_small).sum()),
        "small_prior_mean": small.m,
        "large_prior_mean": large.m,
        "coverage_small": float(np.mean(covered_small)),
        "coverage_large": float(np.mean(covered_large)),
        "claimed_pairs_per_table": claims / replications,
        "false_claim_share": false / claims if claims else 0.0,
    }
