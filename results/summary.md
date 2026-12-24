### In short

- The published order between neighbours is supported for 12 of 2287 neighbouring pairs (0.5%). Post-hoc checks of the same count give 5 to 22.
- Shrinking one year's ratio beat using it raw by 10.7% [7.2%, 13.4%] in next-year Poisson deviance; the pre-set pass rule was met. The target year's premium is treated as known, and an insurer needs at least $5m of premium in the target year and the year before. With no size rule the gain is 6.2% [-0.2%, 10.4%], which would not pass.
- Simply pooling three years of raw ratios had **lower** error than one-year shrinkage (shrunk against pooled: -8.9% [-34.3%, 10.0%]).

Brackets are 95% insurer-bootstrap intervals.

### Q1: neighbouring ranks

Over 15 yearly tables, the data support the published order for **12 of 2287 neighbouring pairs (0.5%)**. Among insurers with at least $5m of premium: 11 of 1622 neighbouring pairs (0.7%).

| Year | Insurers | Neighbouring pairs | Both zero | Distinguishable | Strict | All pairs distinguishable | Median 90% rank interval (places) | With a complaint* | Prior from $5m+* | Binomial test* |
|---|---|---|---|---|---|---|---|---|---|---|
| 2009 | 181 | 180 | 64 | 1 | 1 | 33.0% | 82 | 1 | 1 | 0 |
| 2010 | 179 | 178 | 61 | 0 | 0 | 16.7% | 114 | 0 | 2 | 0 |
| 2011 | 169 | 168 | 67 | 1 | 0 | 12.4% | 118 | 1 | 1 | 0 |
| 2012 | 172 | 171 | 82 | 2 | 0 | 15.3% | 110 | 2 | 3 | 0 |
| 2013 | 171 | 170 | 83 | 1 | 0 | 21.0% | 98 | 1 | 2 | 1 |
| 2014 | 169 | 168 | 69 | 1 | 0 | 26.1% | 91 | 1 | 2 | 1 |
| 2015 | 158 | 157 | 88 | 1 | 0 | 9.1% | 116 | 1 | 2 | 0 |
| 2017 | 159 | 158 | 83 | 1 | 0 | 14.7% | 104 | 1 | 1 | 0 |
| 2018 | 151 | 150 | 88 | 1 | 0 | 15.3% | 104 | 1 | 2 | 0 |
| 2019 | 139 | 138 | 74 | 1 | 0 | 9.4% | 105 | 1 | 2 | 0 |
| 2020 | 135 | 134 | 62 | 0 | 0 | 9.6% | 101 | 0 | 0 | 0 |
| 2021 | 135 | 134 | 74 | 0 | 0 | 19.0% | 80 | 0 | 1 | 1 |
| 2022 | 132 | 131 | 58 | 1 | 0 | 12.5% | 91 | 0 | 1 | 1 |
| 2023 | 124 | 123 | 51 | 0 | 0 | 8.1% | 98.5 | 0 | 0 | 0 |
| 2024 | 128 | 127 | 46 | 1 | 1 | 25.8% | 62.5 | 1 | 2 | 1 |

\* Post-hoc, added after the results were seen; not part of the protocol.

- 1050 of the 2287 pairs are two insurers with no upheld complaints. Among the other 1237, 11 are distinguishable (0.9%). A claim inside a both-zero pair rests on the prior and the difference in premium alone.
- With the prior fitted on insurers of at least $5m premium the count is 22; with an exact conditional binomial test (one-sided 5%, no prior) it is 5.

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

The target year's premium is treated as known, and an insurer needs at least $5m of premium in the target year and the year before. With no size rule the gain is 6.2% [-0.2%, 10.4%], which would not pass.

Three-year pooling had the lower error than one-year shrinkage. Post-hoc direct comparison, pooled against one year's raw ratio: 18.0% [-1.0%, 34.4%].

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

Post-hoc: true rates that depend on insurer size (below and at or above $5m), fitted with the usual single prior.

| Premiums from | 90% rate interval coverage, under $5m | $5m and over | False share of claims |
|---|---|---|---|
| 2015 | 52.4% | 93.4% | 8.2% |
| 2024 | 74.8% | 90.0% | 3.9% |
