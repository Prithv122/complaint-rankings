"""The committed results, the README and the data must agree."""

import csv
import json

import pytest

from complaint_rankings import analysis, cli, data, report

RESULTS = data.ROOT / "results"


def committed(name):
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def test_readme_shows_exactly_the_committed_results():
    results = {name: committed(name) for name in ("q1", "q2", "simulation")}
    readme = (data.ROOT / "README.md").read_text(encoding="utf-8")
    block = readme.split("<!-- results:start -->\n")[1].split("<!-- results:end -->")[0]
    assert block == report.render(results)


def assert_same(fresh, saved, path="results"):
    """Every key and value; floats and rank positions allow for platform rounding."""
    if isinstance(saved, dict):
        assert set(fresh) == set(saved), path
        for key in saved:
            assert_same(fresh[key], saved[key], f"{path}.{key}")
    elif isinstance(saved, list):
        assert len(fresh) == len(saved), path
        for index, pair in enumerate(zip(fresh, saved, strict=True)):
            assert_same(*pair, f"{path}[{index}]")
    elif path.endswith((".low", ".high", ".median_rank_interval_width")) and abs(saved) >= 1:
        assert abs(fresh - saved) <= 1, path  # ranks from random draws
    elif isinstance(saved, float):
        assert fresh == pytest.approx(saved, rel=1e-3, abs=1e-3), path
    else:
        assert fresh == saved, path


@pytest.mark.parametrize(
    ("name", "build"),
    [("q1", analysis.q1), ("q2", analysis.q2), ("development", analysis.development)],
)
def test_results_reproduce_from_the_data(name, build):
    assert_same(json.loads(json.dumps(build(data.load()))), committed(name))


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
    cli.main(["dev", "--data", str(source), "--out", str(tmp_path)])
    for name in (
        "development.json",
        "q1.json",
        "q2.json",
        "simulation.json",
        "summary.md",
        "rank_intervals.png",
    ):
        assert (tmp_path / name).stat().st_size > 0
