"""Download, verify and clean the DFS complaint-ranking table (data.ny.gov h2wd-9xfe)."""

import csv
import hashlib
import urllib.request
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple

URL = "https://data.ny.gov/resource/h2wd-9xfe.csv?$limit=100000&$order=:id"
SHA256 = "e74e3586efade222b2de31242cbde33c5d480675fd695e3b00fcdc99ed03a5fb"
ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "data" / "complaint_rankings.csv"

# The 2016 rows repeat the 2015 rows value for value, so 2016 is treated as missing.
EXCLUDED_YEARS = (2016,)


class Insurer(NamedTuple):
    upheld: int
    premium: float  # $ million, average of the current and prior year
    rank: int  # published rank


Table = dict[int, dict[str, Insurer]]  # filing year -> NAIC code -> figures


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(destination: Path) -> str:
    """Download the current table and return its SHA-256."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL, timeout=60) as response:
        destination.write_bytes(response.read())
    return sha256(destination)


def clean(rows: Iterable[dict[str, str]]) -> Table:
    """Drop exact duplicate rows and excluded years; add up rows that share a NAIC code and year."""
    table: Table = {}
    seen = set()
    for row in rows:
        key = tuple(row.values())
        year = int(row["filing_year"])
        if key in seen or year in EXCLUDED_YEARS:
            continue
        seen.add(key)
        new = Insurer(
            int(row["upheld_complaints"]),
            float(row["premiums_written_in_millions"]),
            int(row["rank"]),
        )
        if new.premium <= 0:
            raise ValueError(f"non-positive premium: {row}")
        old = table.setdefault(year, {}).get(row["naic"])
        if old is not None:
            new = Insurer(
                old.upheld + new.upheld, old.premium + new.premium, min(old.rank, new.rank)
            )
        table[year][row["naic"]] = new
    return dict(sorted(table.items()))


def load(path: Path = SNAPSHOT) -> Table:
    with path.open(encoding="utf-8", newline="") as handle:
        return clean(csv.DictReader(handle))
