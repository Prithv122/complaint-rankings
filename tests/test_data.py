import csv

from complaint_rankings import data


def row(naic, year, upheld, premium, rank=1, name="X"):
    return {
        "naic": naic,
        "company_name": name,
        "upheld_complaints": str(upheld),
        "premiums_written_in_millions": str(premium),
        "rank": str(rank),
        "filing_year": str(year),
    }


def test_clean_drops_exact_duplicates_and_2016():
    rows = [row("1", 2024, 2, 10.0), row("1", 2024, 2, 10.0), row("1", 2016, 9, 10.0)]
    assert data.clean(rows) == {2024: {"1": data.Insurer(2, 10.0, 1)}}


def test_clean_adds_rows_sharing_a_code():
    rows = [row("1", 2014, 0, 9.0, 26), row("1", 2014, 1, 7.0, 130)]
    assert data.clean(rows)[2014]["1"] == data.Insurer(1, 16.0, 26)


def test_committed_snapshot_is_the_pinned_download():
    assert data.sha256(data.SNAPSHOT) == data.SHA256
    table = data.load()
    assert min(table) == 2009 and max(table) == 2024 and 2016 not in table


def test_2016_in_the_snapshot_repeats_2015():
    with data.SNAPSHOT.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_year = {
        year: sorted(
            tuple(v for k, v in r.items() if k != "filing_year")
            for r in rows
            if r["filing_year"] == year
        )
        for year in ("2015", "2016")
    }
    assert by_year["2015"] == by_year["2016"]
