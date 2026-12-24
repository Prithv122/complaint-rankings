import numpy as np
import pytest

from complaint_rankings import analysis, predict
from complaint_rankings.data import Insurer

TARGET = 2021


def real_predictions(table, target):
    rows = predict.backtest(table, [target])
    return np.array([[row[name] for name in predict.METHODS] for row in rows])


def leaky_predictions(table, target):
    """Planted leak: the overall level is taken from the year being predicted."""
    level = sum(i.upheld for i in table[target].values()) / sum(
        i.premium for i in table[target].values()
    )
    return np.array([level * i.premium for i in table[target].values()])


def assert_blind_to_future(predictions, table, target):
    changed = {
        year: {
            # The target year's premium is a legitimate input; everything later is not.
            k: Insurer(
                i.upheld * 7 + 3 if year >= target else i.upheld,
                i.premium * (1 + int(k) % 5) if year > target else i.premium,
                i.rank,
            )
            for k, i in rows.items()
        }
        for year, rows in table.items()
    }
    np.testing.assert_allclose(predictions(table, target), predictions(changed, target))


def test_predictions_do_not_use_the_target_or_later_years(synthetic_table):
    assert_blind_to_future(real_predictions, synthetic_table, TARGET)


def test_the_leak_check_catches_a_planted_leak(synthetic_table):
    with pytest.raises(AssertionError):
        assert_blind_to_future(leaky_predictions, synthetic_table, TARGET)


def later_premium_leak(table, target):
    """Planted leak: exposure is taken from the year after the target."""
    return np.array([i.premium for i in table[target + 1].values()])


def test_the_leak_check_catches_a_later_premium(synthetic_table):
    with pytest.raises(AssertionError):
        assert_blind_to_future(later_premium_leak, synthetic_table, TARGET)


def test_history_reaching_the_target_year_is_refused(synthetic_table):
    with pytest.raises(ValueError, match="history reaches"):
        predict.predict(synthetic_table, TARGET, {"0": 10.0})


def test_raw_is_floored_and_market_uses_last_year():
    history = {2020: {"a": Insurer(0, 10.0, 1), "b": Insurer(10, 10.0, 2)}}
    out = predict.predict(history, 2021, {"a": 20.0, "b": 20.0})
    assert out["raw"] == pytest.approx({"a": 0.5, "b": 20.0})
    assert out["market"] == pytest.approx({"a": 10.0, "b": 10.0})


def test_deviance_by_hand():
    d = predict.poisson_deviance(np.array([0.0, 2.0, 1.0]), np.array([3.0, 2.0, 0.0]))
    assert d[0] == pytest.approx(6.0)  # 2 * mu
    assert d[1] == pytest.approx(0.0)
    assert np.isinf(d[2])


@pytest.mark.parametrize(
    ("improvement", "low", "expected"),
    [(0.0501, 0.001, True), (0.05, 0.001, True), (0.0499, 0.001, False), (0.2, -0.001, False)],
)
def test_pass_rule_on_both_sides(improvement, low, expected):
    assert analysis.passes({"improvement": improvement, "low": low}) is expected
