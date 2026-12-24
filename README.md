# Complaint rankings

> New York ranks motor insurers by complaint ratio every year. How much of that order can the data
> support, and does adjusting for noise predict the next year better?

**Stack:** Python 3.12 · numpy · scipy · matplotlib · pytest · ruff · uv

![90% rank intervals for the latest published ranking](results/rank_intervals.png)

## The problem

The New York State Department of Financial Services publishes a table of motor insurers ordered by
upheld complaints per $ million of premium. A reader naturally takes position 20 to be better than
position 21. Many insurers have zero, one or two upheld complaints in a year, so much of that order
may be chance. The department's own notes warn that one or two complaints can move a small insurer
a long way. This project puts numbers on it.

A complaint ratio is not proof of wrongdoing, and nothing here rates any insurer's conduct.

## The data

| | |
|---|---|
| Source | [Automobile Insurance Company Complaint Rankings](https://data.ny.gov/d/h2wd-9xfe) (`h2wd-9xfe`), New York State Department of Financial Services, via data.ny.gov |
| Snapshot | `data/complaint_rankings.csv`, filing years 2009-2024, downloaded 2026-12-24, SHA-256 pinned in `src/complaint_rankings/data.py` |
| Licence | [OPEN-NY Terms of Use](https://data.ny.gov/download/77gx-ii52/application/pdf): a non-exclusive, revocable licence to use the content; reuse needs no approval or attribution. The data is **not** covered by this repository's MIT licence. |

**Columns that matter.** `upheld_complaints` counts complaints closed in the filing year where the
department agreed with the consumer. `premiums_written_in_millions` is the average of that year's and
the previous year's New York premiums, so neighbouring years share exposure (the complaint counts do
not overlap). `ratio` is the first divided by the second, and `rank` orders it from lowest.
Complaints sent only to an insurer are not included.

**Problems found, and what was done.**

| Finding | Handling |
|---|---|
| 2016 repeats 2015 value for value for every insurer | 2016 excluded; which year is right cannot be told from the table |
| 2024 rows appear twice | exact duplicates dropped |
| One NAIC code appears twice in 2014 with different figures | counts and premiums added |
| Some codes change company name | insurers are linked by NAIC code |
| For very small insurers the published ratio differs from upheld / published premium | looks like rounding of the premium column; counts and premiums are used, not the ratio |

## Architecture

```mermaid
flowchart LR
    A[data.ny.gov h2wd-9xfe] -->|fetch, SHA-256| B[committed snapshot]
    B --> C[clean]
    C --> D[Gamma-Poisson empirical Bayes]
    D --> E[Q1: order of neighbours, rank intervals]
    D --> F[Q2: one-year-ahead backtest]
    D --> G[simulation with known rates]
    E --> H[results/*.json and figure]
    F --> H
    G --> H
```

## Key decisions and trade-offs

- **Protocol first.** [PROTOCOL.md](PROTOCOL.md) was committed before any year from 2019 on was
  scored, with the model, the size rule, the metric and the pass rule.
- **Counts, not ratios.** `upheld ~ Poisson(rate x premium)` with gamma-distributed rates. A common
  Poisson rate fits badly in every year, so the rates really do differ between insurers.
- **Probability of order, not overlapping intervals.** Whether two intervals overlap is not a test
  of whether two rates differ. The probability that one gamma posterior is below another is computed
  exactly. A pair counts at 0.95, which keeps the expected false share of claims at or below 5%
  under the model; "strict" is a Bonferroni level across the whole table.
- **A floor for the raw ratio.** A raw ratio of zero predicts zero complaints, which the deviance
  scores as infinitely wrong. Raw predictions are floored at half a complaint, the value that was
  kindest to them on the development years. The size of the gain depends on this choice (see below).
- **Empirical Bayes, not full Bayes.** The prior is fitted and then treated as known, so intervals
  are slightly narrower than they should be. That makes Q1's answer generous to the ranking.

## Results

<!-- results:start -->
### In short

- The published order between neighbours is supported for 12 of 2287 neighbouring pairs (0.5%).
- Shrinking one year's ratio beat using it raw by 10.7% [7.2%, 13.4%] in next-year Poisson deviance; the pre-set pass rule was met.
- It did **not** clearly beat simply pooling three years of raw ratios: -8.9% [-34.3%, 10.0%].

Brackets are 95% insurer-bootstrap intervals.

### Q1: neighbouring ranks

Over 15 yearly tables, the data support the published order for **12 of 2287 neighbouring pairs (0.5%)**. Among insurers with at least $5m of premium: 11 of 1622 neighbouring pairs (0.7%).

| Year | Insurers | Neighbouring pairs | Both zero | Distinguishable | Strict | All pairs distinguishable | Median 90% rank interval (places) |
|---|---|---|---|---|---|---|---|
| 2009 | 181 | 180 | 64 | 1 | 1 | 33.0% | 82 |
| 2010 | 179 | 178 | 61 | 0 | 0 | 16.7% | 114 |
| 2011 | 169 | 168 | 67 | 1 | 0 | 12.4% | 118 |
| 2012 | 172 | 171 | 82 | 2 | 0 | 15.3% | 110 |
| 2013 | 171 | 170 | 83 | 1 | 0 | 21.0% | 98 |
| 2014 | 169 | 168 | 69 | 1 | 0 | 26.1% | 91 |
| 2015 | 158 | 157 | 88 | 1 | 0 | 9.1% | 116 |
| 2017 | 159 | 158 | 83 | 1 | 0 | 14.7% | 104 |
| 2018 | 151 | 150 | 88 | 1 | 0 | 15.3% | 104 |
| 2019 | 139 | 138 | 74 | 1 | 0 | 9.4% | 105 |
| 2020 | 135 | 134 | 62 | 0 | 0 | 9.6% | 101 |
| 2021 | 135 | 134 | 74 | 0 | 0 | 19.0% | 80 |
| 2022 | 132 | 131 | 58 | 1 | 0 | 12.5% | 91 |
| 2023 | 124 | 123 | 51 | 0 | 0 | 8.1% | 98.5 |
| 2024 | 128 | 127 | 46 | 1 | 1 | 25.8% | 62.5 |

### Q2: predicting the next year, 2019-2024

587 insurer-years, 113 insurers, 2656 upheld complaints.

| Method | Poisson deviance per $1m (lower is better) | Mean squared error of counts |
|---|---|---|
| `raw` | 0.02476 | 49.2 |
| `shrunk` | 0.02211 | 46.7 |
| `market` | 0.03106 | 82.8 |
| `pooled3` | 0.02031 | 42.2 |
| `shrunk3` | 0.01942 | 41.3 |

**Pass rule (shrunk beats raw by at least 5.0%, interval above zero): met.** Improvement 10.7% [7.2%, 13.4%].

| Comparison (improvement in deviance, 95% interval) | |
|---|---|
| shrunk against raw | 10.7% [7.2%, 13.4%] |
| shrunk against market | 28.8% [4.8%, 48.3%] |
| shrunk against pooled3 | -8.9% [-34.3%, 10.0%] |
| shrunk3 against pooled3 | 4.4% [2.0%, 7.4%] |
| shrunk3 against shrunk | 12.2% [-5.5%, 28.4%] |
| raw against market | 20.3% [-6.0%, 42.6%] |

| shrunk against raw, varied | Improvement |
|---|---|
| target 2019 | 9.0% [2.7%, 16.4%] |
| target 2020 | 12.8% [6.2%, 21.8%] |
| target 2021 | 6.0% [-1.7%, 12.1%] |
| target 2022 | 3.3% [-7.7%, 12.0%] |
| target 2023 | 21.0% [5.9%, 27.5%] |
| target 2024 | 12.8% [-0.2%, 21.6%] |
| floor 0.1 expected complaints | 22.4% [16.5%, 27.7%] |
| floor 0.25 expected complaints | 14.8% [10.7%, 18.5%] |
| floor 1.0 expected complaints | 11.1% [7.5%, 16.0%] |
| minimum premium $0m | 6.2% [-0.2%, 10.4%] |
| minimum premium $1m | 11.1% [7.9%, 14.2%] |
| minimum premium $10m | 9.9% [6.3%, 12.4%] |

### Does the method do what it says?

Simulated insurers with known rates, 2024 premiums.

| True rates | Replications | 90% rate interval coverage | 90% rank interval coverage | Claimed pairs per table | False share of claims |
|---|---|---|---|---|---|
| gamma | 500 | 89.8% | 91.4% | 0.90 | 1.8% |
| lognormal | 500 | 91.4% | 88.9% | 1.18 | 4.2% |
<!-- results:end -->

Every number above is generated from `results/*.json`, and a test fails if they differ.

**Reading them.** Telling neighbours apart is almost never possible; telling apart insurers far
from each other sometimes is (the "all pairs" column). Shrinkage is a real improvement over one
year's raw ratio, but averaging three years of raw ratios, which needs no model, had lower error
still (the direct comparison is not clear-cut). The gain varies from year to year, and some
single-year intervals include zero.

### Limits

- Complaint and premium records are taken as published; the 2016 copy shows they can be wrong.
- The model treats years as independent and ignores market-wide shocks within a year.
- Premium is a rough measure of exposure: a price rise changes it without any new customers.
- Insurers that appear for the first time are not scored in Q2.
- The simulation uses the model's own count distribution; the log-normal run only tests the
  assumption about how rates vary between insurers.

## How to run

Needs [uv](https://docs.astral.sh/uv/). From a clone of this repository:

```bash
uv sync --all-groups
uv run pytest
uv run complaint-rankings analyse
```

`analyse` rewrites `results/` (about a minute). `uv run complaint-rankings fetch` downloads the
current table and says whether the publisher has changed it since the snapshot.

## What I'd change at 100x scale

- A hierarchical model across years, so each insurer's history informs its rate, in place of a
  fixed window.
- Policy or vehicle-year exposure in place of premium.
- Publishing intervals or tiers next to the ratio, in place of a numbered order.
- Versioned snapshots with checks that reject a year that repeats another.

## Licence

Code: MIT, see [LICENSE](LICENSE). Data: see "The data" above.
