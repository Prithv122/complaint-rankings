"""Run the protocol and write results/."""

import json
from pathlib import Path

import numpy as np

from . import data, model, predict, ranking, report, simulate
from .figure import rank_interval_figure

TARGETS = [2019, 2020, 2021, 2022, 2023, 2024]
PASS_IMPROVEMENT = 0.05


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
        "passed": bool(primary["improvement"] >= PASS_IMPROVEMENT and primary["low"] > 0),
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


def write(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8", newline="\n")


def run(source: Path, out: Path, replications: int = 500) -> dict:
    table = data.load(source)
    out.mkdir(parents=True, exist_ok=True)
    results = {"q1": q1(table), "q2": q2(table), "simulation": simulation(table, replications)}
    for name, value in results.items():
        write(out / f"{name}.json", value)
    (out / "summary.md").write_text(report.render(results), encoding="utf-8", newline="\n")
    latest = str(max(table))
    rank_interval_figure(
        int(latest), results["q1"]["all_insurers"][latest], out / "rank_intervals.png"
    )
    return results
