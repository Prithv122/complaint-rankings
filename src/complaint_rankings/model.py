"""Gamma-Poisson empirical Bayes for complaint counts with premium as exposure.

upheld ~ Poisson(rate x exposure), rate ~ Gamma(shape=a, mean=m).
"""

from typing import NamedTuple

import numpy as np
from scipy import optimize, special, stats


class Prior(NamedTuple):
    a: float  # gamma shape
    m: float  # mean rate


def log_likelihood(prior: Prior, y: np.ndarray, e: np.ndarray) -> float:
    """Negative-binomial marginal log-likelihood of the counts."""
    a, m = prior
    mu = m * e
    return float(
        np.sum(
            special.gammaln(y + a)
            - special.gammaln(a)
            - special.gammaln(y + 1)
            - a * np.log1p(mu / a)
            + special.xlogy(y, mu / (a + mu))
        )
    )


def fit_prior(y: np.ndarray, e: np.ndarray) -> Prior:
    """Maximum marginal likelihood for (a, m)."""

    def loss(p):
        return -log_likelihood(Prior(*np.exp(p)), y, e)

    start = [0.0, np.log(max(y.sum(), 0.5) / e.sum())]  # finite when nobody complained
    bounds = [(-7, 7), (-12, 5)]
    result = optimize.minimize(loss, x0=start, method="L-BFGS-B", bounds=bounds)
    if not result.success:
        # L-BFGS-B can stop with ABNORMAL on a flat likelihood; retry without gradients.
        result = optimize.minimize(
            loss,
            x0=start,
            method="Nelder-Mead",
            bounds=bounds,
            options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 4000},
        )
    if not result.success:
        raise RuntimeError(f"prior fit failed: {result.message}")
    return Prior(*(float(v) for v in np.exp(result.x)))


def overdispersion(y: np.ndarray, e: np.ndarray) -> dict[str, float]:
    """Pearson dispersion under one common Poisson rate, and the LR test against Gamma-Poisson."""
    rate = y.sum() / e.sum()
    mu = rate * e
    poisson = float(np.sum(special.xlogy(y, mu) - mu - special.gammaln(y + 1)))
    ratio = max(0.0, 2 * (log_likelihood(fit_prior(y, e), y, e) - poisson))
    return {
        "pearson_dispersion": float(np.sum((y - mu) ** 2 / mu) / (len(y) - 1)),
        "lr_statistic": ratio,
        # The null sits on the boundary of the parameter space: half a chi-square(1) tail.
        "lr_p_value": float(0.5 * stats.chi2.sf(ratio, 1)),
    }


def posterior(prior: Prior, y: np.ndarray, e: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Posterior gamma shape and rate for each insurer."""
    return prior.a + y, prior.a / prior.m + e


def prob_lower(shape1, rate1, shape2, rate2) -> np.ndarray:
    """P(X1 < X2) for independent gamma variables, exactly.

    rate1*X1 / (rate1*X1 + rate2*X2) is Beta(shape1, shape2), and X1 < X2 exactly when
    that fraction is below rate1 / (rate1 + rate2).
    """
    return special.betainc(shape1, shape2, rate1 / (rate1 + rate2))


def rank_intervals(
    shape: np.ndarray, rate: np.ndarray, rng: np.random.Generator, draws: int = 4000
) -> tuple[np.ndarray, np.ndarray]:
    """90% interval for each insurer's rank (1 = lowest rate), from joint posterior draws."""
    samples = rng.gamma(shape, 1 / rate, size=(draws, len(shape)))
    ranks = samples.argsort(axis=1).argsort(axis=1) + 1
    low, high = np.quantile(ranks, [0.05, 0.95], axis=0, method="nearest")
    return low, high
