import numpy as np
import pytest

from complaint_rankings import model, ranking, simulate
from complaint_rankings.data import Insurer


def test_shrinkage_by_hand():
    # Prior Gamma(2, 4): mean 0.5, worth $4m of exposure.
    # A: 0 complaints on $4m -> Gamma(2, 8), mean 0.25 (halfway from 0 to 0.5).
    # B: 6 complaints on $4m -> Gamma(8, 8), mean 1.0 (halfway from 1.5 to 0.5).
    shape, rate = model.posterior(model.Prior(2, 0.5), np.array([0, 6]), np.array([4.0, 4.0]))
    assert shape / rate == pytest.approx([0.25, 1.0])


def test_probability_of_order_for_exponentials():
    # For exponential variables P(X1 < X2) = rate1 / (rate1 + rate2).
    assert model.prob_lower(1, 3.0, 1, 1.0) == pytest.approx(0.75)


def test_probability_of_order_matches_sampling():
    rng = np.random.default_rng(0)
    x, y = rng.gamma(2.3, 1 / 5, 400_000), rng.gamma(4.1, 1 / 7, 400_000)
    assert model.prob_lower(2.3, 5, 4.1, 7) == pytest.approx(np.mean(x < y), abs=0.003)


def test_fit_recovers_known_prior():
    rng = np.random.default_rng(0)
    e = rng.uniform(5, 500, 3000)
    y = rng.poisson(rng.gamma(2.0, 0.05 / 2.0, 3000) * e).astype(float)
    prior = model.fit_prior(y, e)
    assert prior.a == pytest.approx(2.0, rel=0.15)
    assert prior.m == pytest.approx(0.05, rel=0.05)


def test_equal_premium_pairs_with_no_complaints_are_not_distinguishable():
    table = {str(j): Insurer(0, 10.0, j + 1) for j in range(5)}
    table["5"] = Insurer(40, 10.0, 6)
    result = ranking.analyse_year(table)
    assert result["adjacent_both_zero"] == 4
    assert result["adjacent_distinguishable"] == 1  # only the step up to 40 complaints


@pytest.mark.parametrize("kind", ["gamma", "lognormal"])
def test_simulated_coverage_and_false_claims(kind):
    premiums = np.random.default_rng(2).lognormal(2.5, 1.2, 80) + 1
    result = simulate.simulate(
        premiums, model.Prior(1.0, 0.05), replications=200, true_rates=kind, draws=600
    )
    assert 0.86 <= result["rate_interval_coverage"] <= 0.94
    assert 0.86 <= result["rank_interval_coverage"] <= 0.96
    assert result["false_claim_share"] <= 0.06


def test_unequal_premiums_can_separate_two_insurers_with_no_complaints():
    table = {"0": Insurer(0, 3000.0, 1), "1": Insurer(0, 1.0, 2)}
    table |= {str(j): Insurer(3, 100.0, j + 1) for j in range(2, 22)}
    result = ranking.analyse_year(table)
    assert result["adjacent_distinguishable"] == 1  # the two with no complaints
    assert result["adjacent_distinguishable_with_a_complaint"] == 0
    assert result["adjacent_binomial"] == 0  # without a prior, two zeros say nothing


def test_fit_falls_back_when_the_first_optimiser_fails(monkeypatch):
    rng = np.random.default_rng(3)
    e = rng.uniform(5, 200, 300)
    y = rng.poisson(rng.gamma(2.0, 0.025, 300) * e).astype(float)
    expected = model.fit_prior(y, e)
    real = model.optimize.minimize

    def abnormal(*args, **kwargs):
        result = real(*args, **kwargs)
        if kwargs["method"] == "L-BFGS-B":
            result.success, result.message = False, "ABNORMAL"
        return result

    monkeypatch.setattr(model.optimize, "minimize", abnormal)
    assert model.fit_prior(y, e) == pytest.approx(expected, rel=1e-4)
