"""Q2: predict next year's upheld complaints, using earlier years only."""

import numpy as np

from . import model
from .data import Table

METHODS = ("raw", "shrunk", "market", "pooled3", "shrunk3")
# (years pooled, name of the raw method, name of the shrunk method)
WINDOWS = ((1, "raw", "shrunk"), (3, "pooled3", "shrunk3"))
FLOOR = 0.5  # expected complaints; applies to the two raw methods
MIN_PREMIUM = 5.0


def check_history(history: Table, target_year: int) -> None:
    if not history:
        raise ValueError("no history")
    if max(history) >= target_year:
        raise ValueError(f"history reaches {max(history)}, target is {target_year}")


def predict(
    history: Table,
    target_year: int,
    premiums: dict[str, float],
    *,
    min_premium: float = MIN_PREMIUM,
    floor: float = FLOOR,
    windows: tuple = WINDOWS,
) -> dict[str, dict[str, float]]:
    """Expected upheld complaints per method for insurers seen in the last history year.

    `premiums` is the target year's exposure by NAIC code. The target's counts are never passed.
    """
    check_history(history, target_year)
    years = sorted(history)
    eligible = {
        year: {k: i for k, i in history[year].items() if i.premium >= min_premium} for year in years
    }
    market = {
        year: sum(i.upheld for i in v.values()) / sum(i.premium for i in v.values())
        for year, v in eligible.items()
    }
    last = years[-1]
    ids = [k for k, e in premiums.items() if e >= min_premium and k in eligible[last]]
    exposure = np.array([premiums[k] for k in ids])
    level = market[last] * exposure

    out = {"market": level}
    for window, raw_name, shrunk_name in windows:
        used = years[-window:]
        # Everyone in the last year, with counts and market-expected counts over the window.
        pool = list(eligible[last])
        upheld = np.array(
            [sum(eligible[t][k].upheld for t in used if k in eligible[t]) for k in pool], float
        )
        expected = np.array(
            [
                sum(eligible[t][k].premium * market[t] for t in used if k in eligible[t])
                for k in pool
            ]
        )
        prior = model.fit_prior(upheld, expected)
        shape, rate = model.posterior(prior, upheld, expected)
        row = {k: j for j, k in enumerate(pool)}
        index = [row[k] for k in ids]
        out[raw_name] = np.maximum(upheld[index] / expected[index] * level, floor)
        out[shrunk_name] = shape[index] / rate[index] * level
    names = METHODS if windows == WINDOWS else tuple(out)
    return {name: dict(zip(ids, map(float, out[name]), strict=True)) for name in names}


def poisson_deviance(y: np.ndarray, mu: np.ndarray) -> np.ndarray:
    """Per-observation Poisson deviance; infinite when mu = 0 and y > 0."""
    with np.errstate(divide="ignore", invalid="ignore"):
        term = np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0.0)
    return 2 * (term - (y - mu))


def backtest(
    table: Table,
    targets: list[int],
    *,
    min_premium: float = MIN_PREMIUM,
    floor: float = FLOOR,
    windows: tuple = WINDOWS,
) -> list[dict]:
    """One row per scored insurer-year."""
    rows = []
    for target in targets:
        history = {year: v for year, v in table.items() if year < target}
        premiums = {k: i.premium for k, i in table[target].items()}
        predictions = predict(
            history, target, premiums, min_premium=min_premium, floor=floor, windows=windows
        )
        for naic in predictions["market"]:
            rows.append(
                {
                    "year": target,
                    "naic": naic,
                    "upheld": table[target][naic].upheld,
                    "premium": premiums[naic],
                    **{name: predictions[name][naic] for name in predictions},
                }
            )
    return rows


def score(rows: list[dict], resamples: int = 2000, seed: int = 0) -> dict:
    """Exposure-weighted deviance per method and insurer-bootstrap intervals for improvements."""
    ids = sorted({r["naic"] for r in rows})
    position = {k: j for j, k in enumerate(ids)}
    group = np.array([position[r["naic"]] for r in rows])
    y = np.array([r["upheld"] for r in rows], float)
    e = np.array([r["premium"] for r in rows])
    exposure = np.bincount(group, e)
    deviance, mse = {}, {}
    per_insurer = {}
    for name in METHODS:
        mu = np.array([r[name] for r in rows])
        d = poisson_deviance(y, mu)
        per_insurer[name] = np.bincount(group, d)
        deviance[name] = float(d.sum() / e.sum())
        mse[name] = float(np.mean((y - mu) ** 2))

    picks = np.random.default_rng(seed).integers(0, len(ids), size=(resamples, len(ids)))
    totals = {name: per_insurer[name][picks].sum(axis=1) for name in METHODS}

    def compare(better: str, baseline: str) -> dict[str, float]:
        boot = 1 - totals[better] / totals[baseline]
        low, high = np.quantile(boot, [0.025, 0.975])
        return {
            "improvement": 1 - deviance[better] / deviance[baseline],
            "low": float(low),
            "high": float(high),
        }

    return {
        "insurer_years": len(rows),
        "insurers": len(ids),
        "premium_total": float(exposure.sum()),
        "upheld_total": int(y.sum()),
        "deviance": deviance,
        "mse": mse,
        "comparisons": {
            f"{a}_vs_{b}": compare(a, b)
            for a, b in (
                ("shrunk", "raw"),
                ("shrunk", "market"),
                ("shrunk", "pooled3"),
                ("shrunk3", "pooled3"),
                ("shrunk3", "shrunk"),
                ("raw", "market"),
                ("pooled3", "raw"),  # post-hoc
            )
        },
    }
