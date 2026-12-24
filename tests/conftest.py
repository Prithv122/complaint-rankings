import numpy as np
import pytest

from complaint_rankings.data import Insurer


@pytest.fixture
def synthetic_table():
    """Forty made-up insurers over 2015-2024 with stable gamma-distributed rates."""
    rng = np.random.default_rng(1)
    premiums = rng.lognormal(2.5, 1.2, 40) + 1
    rates = rng.gamma(1.0, 0.05, 40)
    table = {}
    for year in range(2015, 2025):
        y = rng.poisson(rates * premiums)
        order = np.lexsort((-premiums, y / premiums))
        rank = {int(j): position + 1 for position, j in enumerate(order)}
        table[year] = {str(j): Insurer(int(y[j]), float(premiums[j]), rank[j]) for j in range(40)}
    return table
