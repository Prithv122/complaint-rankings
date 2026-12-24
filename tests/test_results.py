"""The committed results, the README and the data must agree."""

import csv
import json

import pytest

from complaint_rankings import analysis, cli, data, ranking, report

RESULTS = data.ROOT / "results"


def committed(name):
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def test_readme_shows_exactly_the_committed_results():
    results = {name: committed(name) for name in ("q1", "q2", "simulation")}
    readme = (data.ROOT / "README.md").read_text(encoding="utf-8")
    block = readme.split("<!-- results:start -->\n")[1].split("<!-- results:end -->")[0]
    assert block == report.render(results)


def test_next_year_results_reproduce_from_the_data():
    fresh, saved = analysis.q2(data.load()), committed("q2")
    assert fresh["passed"] == saved["passed"]
    assert fresh["main"]["insurer_years"] == saved["main"]["insurer_years"]
    assert fresh["main"]["deviance"] == pytest.approx(saved["main"]["deviance"], rel=1e-3)
    for name, comparison in saved["main"]["comparisons"].items():
        assert fresh["main"]["comparisons"][name] == pytest.approx(comparison, abs=1e-3)


def test_ranking_counts_reproduce_from_the_data():
    saved = committed("q1")["all_insurers"]
    for year, table in data.load().items():
        fresh = ranking.analyse_year(table)
        for key in ("insurers", "adjacent_distinguishable", "adjacent_bonferroni"):
            assert fresh[key] == saved[str(year)][key], (year, key)


def test_command_line_runs_offline(tmp_path, synthetic_table):
    source = tmp_path / "synthetic.csv"
    with source.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["naic", "upheld_complaints", "premiums_written_in_millions", "rank", "filing_year"]
        )
        for year, rows in synthetic_table.items():
            writer.writerows([k, i.upheld, i.premium, i.rank, year] for k, i in rows.items())
    cli.main(["analyse", "--data", str(source), "--out", str(tmp_path), "--replications", "3"])
    for name in ("q1.json", "q2.json", "simulation.json", "summary.md", "rank_intervals.png"):
        assert (tmp_path / name).stat().st_size > 0
