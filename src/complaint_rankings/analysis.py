"""Run the protocol and write results/."""

import json
from pathlib import Path

import numpy as np

from . import data, model, predict, ranking, report, simulate
from .analysis_rules import PASS_IMPROVEMENT, passes
from .figure import rank_interval_figure

TARGETS = [2019, 2020, 2021, 2022, 2023, 2024]
SIZE_SIMULATION_YEARS = (2015, 2024)  # post-hoc

# Development years, the only ones used to make the choices in PROTOCOL.md.
LAST_DEVELOPMENT_YEAR = 2018
DEVELOPMENT_TARGETS = [2012, 2013, 2014, 2015, 2017, 2018]


def q1(table: data.Table) -> dict:
    return {
        "criterion": ranking.CRITERION,
        "all_insurers": {str(y): ranking.analyse_year(v) for y, v in table.items()},
        "premium_at_least_5m": {
            str(y): ranking.analyse_year(v, predict.MIN_PREMIUM) for y, v in table.items()
        },
    }


def q2(table: data.Table) -> dict:
    rows = predict.backtest(table, TARGETS)
    main = predict.score(rows)
    primary = main["comparisons"]["shrunk_vs_raw"]
    return {
        "targets": TARGETS,
        "min_premium": predict.MIN_PREMIUM,
        "floor": predict.FLOOR,
        "pass_rule": {"min_improvement": PASS_IMPROVEMENT, "lower_bound_above": 0.0},
        "passed": passes(primary),
        "main": main,
        "by_year": {
            str(y): predict.score([r for r in rows if r["year"] == y])["comparisons"][
                "shrunk_vs_raw"
            ]
            for y in TARGETS
        },
        "floor_sensitivity": {
            str(f): predict.score(predict.backtest(table, TARGETS, floor=f))["comparisons"][
                "shrunk_vs_raw"
            ]
            for f in (0.1, 0.25, 1.0)
        },
        "size_sensitivity": {
            str(s): predict.score(predict.backtest(table, TARGETS, min_premium=s))["comparisons"][
                "shrunk_vs_raw"
            ]
            for s in (0.0, 1.0, 10.0)
        },
    }


def simulation(table: data.Table, replications: int = 500) -> dict:
    year = max(table)
    y, e = ranking.arrays(list(table[year].values()))
    prior = model.fit_prior(y, e)
    return {
        "premiums_from_year": year,
        "scenarios": {
            kind: simulate.simulate(
                np.asarray(e), prior, replications=replications, true_rates=kind
            )
            for kind in ("gamma", "lognormal")
        },
    }


def size_simulation(table: data.Table, replications: int = 500) -> dict:
    out = {}
    for year in SIZE_SIMULATION_YEARS:
        y, e = ranking.arrays(list(table[year].values()))
        sized = e >= predict.MIN_PREMIUM
        out[str(year)] = simulate.size_dependent(
            e,
            model.fit_prior(y[~sized], e[~sized]),
            model.fit_prior(y[sized], e[sized]),
            predict.MIN_PREMIUM,
            replications=replications,
        )
    return out


def development(table: data.Table) -> dict:
    """Reproduce the choices made before the protocol, on development years only."""
    table = {year: v for year, v in table.items() if year <= LAST_DEVELOPMENT_YEAR}
    everyone = [i for v in table.values() for i in v.values()]
    targets = [t for t in DEVELOPMENT_TARGETS if t in table and t > min(table)]
    out = {"targets": targets, "sizes": {}}
    for size in (0.0, 1.0, 5.0, 10.0):
        entry = {}
        for window in (1, 2, 3):
            windows = ((window, "raw", "shrunk"),)
            for floor in (0.01, 0.05, 0.1, 0.25, 0.5, 1.0):
                rows = predict.backtest(
                    table, targets, min_premium=size, floor=floor, windows=windows
                )
                y = np.array([r["upheld"] for r in rows], float)
                total = sum(r["premium"] for r in rows)
                for name in ("raw", "shrunk"):
                    mu = np.array([r[name] for r in rows])
                    value = float(predict.poisson_deviance(y, mu).sum() / total)
                    if name == "shrunk":
                        entry[f"shrunk_{window}y"] = value
                    else:
                        entry[f"raw_{window}y_floor_{floor:g}"] = value
        below = [i for i in everyone if i.premium < size]
        above = [i for i in everyone if i.premium >= size]
        entry["complaint_rate_below"] = (
            sum(i.upheld for i in below) / sum(i.premium for i in below) if below else None
        )
        entry["complaint_rate_at_or_above"] = sum(i.upheld for i in above) / sum(
            i.premium for i in above
        )
        out["sizes"][f"{size:g}"] = entry
    return out


def write(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8", newline="\n")


def run(source: Path, out: Path, replications: int = 500) -> dict:
    table = data.load(source)
    out.mkdir(parents=True, exist_ok=True)
    results = {"q1": q1(table), "q2": q2(table), "simulation": simulation(table, replications)}
    results["simulation"]["size_dependent"] = size_simulation(table, replications)
    for name, value in results.items():
        write(out / f"{name}.json", value)
    (out / "summary.md").write_text(report.render(results), encoding="utf-8", newline="\n")
    latest = str(max(table))
    rank_interval_figure(
        int(latest), results["q1"]["all_insurers"][latest], out / "rank_intervals.png"
    )
    return results
