# Protocol

Fixed on 2026-12-24, before any held-out year was scored. Changes after this commit are listed
at the bottom, with the reason.

## What had been looked at

- **Development data:** filing years 2009-2015, 2017 and 2018. Every choice below was made on these.
- **All years, structure only:** row counts, duplicate rows, duplicate NAIC codes, name changes,
  rank continuity, missing values, and whether one year's values repeat the previous year's.
  A few 2023 rows were also visible in the first lines of the download.
- No model was fitted and no forecast scored on 2019 or later.

## Data

- Source: data.ny.gov `h2wd-9xfe`, snapshot committed in `data/` and pinned by SHA-256.
- Count: upheld complaints closed in the filing year. Exposure: premiums written in $ million
  (the published two-year average). Insurer key: NAIC code (names change).
- Exact duplicate rows are dropped. Rows sharing a code and year are added up.
- 2016 repeats 2015 value for value and is excluded as history and as a target.

## Model

`upheld ~ Poisson(rate x premium)`, `rate ~ Gamma(shape a, mean m)`; `a` and `m` by maximum
marginal likelihood (negative binomial), one fit per cross-section. Posterior for an insurer:
`Gamma(a + upheld, a/m + premium)`. Overdispersion is checked per year (Pearson dispersion and a
likelihood-ratio test against Poisson).

## Q1: can neighbouring ranks be told apart?

- Table: every insurer in the published year (no size rule). Sensitivity: premium >= $5m.
- Pair: two insurers next to each other in the published order (ranks i and i+1).
- **Distinguishable:** posterior probability that the better-ranked insurer has the lower true rate
  is at least 0.95 (computed exactly, not from interval overlap). Claims made this way have a
  model-based expected false share of at most 5%.
- Stricter version: probability at least 1 - 0.05/(number of pairs), which bounds the chance of
  any false claim in that year's table at 5%.
- Also reported: share of all pairs distinguishable, and 90% rank intervals from joint posterior
  draws.

## Q2: does shrinking predict next year better?

- Targets: 2019-2024, one year ahead. Only years before the target are used to fit anything.
  Given: the target year's premium.
- Scored insurers: premium >= $5m in both the target year and the year before. Priors and market
  rates use insurers with premium >= $5m.
- Every method predicts `relative rate x previous year's market rate x target premium`, so all
  share the same guess about the overall level.

| Method | Relative rate from |
|---|---|
| `raw` | last year's upheld / expected |
| `shrunk` (main) | Gamma-Poisson posterior mean from last year |
| `market` | 1 for everyone |
| `pooled3` | upheld / expected over the last 3 available years |
| `shrunk3` (secondary) | posterior mean over the same 3 years |

- A raw ratio of zero predicts zero, which has infinite deviance. `raw` and `pooled3` predictions
  are therefore floored at **0.5 expected complaints**, the floor that scored best for them on the
  development years. Sensitivity: 0.1, 0.25 and 1.
- **Metric:** Poisson deviance summed over insurer-years, divided by total premium. Secondary (no
  floor needed to be finite): mean squared error of counts.
- **Improvement:** `1 - deviance(shrunk) / deviance(raw)`.
- **Uncertainty:** percentile 95% interval from 2,000 bootstrap resamples of insurers (all of an
  insurer's years move together), seed 0.
- **Pass rule:** improvement of at least 5% **and** interval lower bound above 0. Otherwise the
  result is reported as not passing.
- Sensitivity, not part of the pass rule: size rule $0, $1m, $10m.

## Simulation check

Insurers with known gamma-distributed rates, using a real year's premiums, 500 replications. Report
coverage of 90% rate intervals and rank intervals, and the share of claimed neighbouring pairs whose
true order is the opposite (target <= 5%). Repeat with log-normal true rates of the same mean and
variance, to see what happens when the model is wrong.

## Why these choices (development years)

- A size rule of $5m: below it, one complaint dominates the ratio, and small and large insurers'
  complaint rates differ far more.
- Three years for `pooled3`: lowest development deviance of 1, 2 or 3 years.
- On development years `shrunk` beat floored `raw` by only about 3%, so the 5% bar may well not be met.

## Changes after the first commit

- Descriptive additions to the Q1 output only: the number of neighbouring pairs in which both
  insurers have zero upheld complaints, and the pooled count of claims over all years. The
  criteria, models, years, metrics and pass rule are unchanged.

### Post-hoc, after the results were seen (independent review, 2026-12-24)

No registered criterion, model, year, metric or pass rule changed, and the registered count stays
12 of 2,287. Added and labelled post-hoc:

- Q1: claims among pairs with at least one complaint; the count with the prior fitted on insurers of
  at least $5m premium; the count from an exact conditional binomial test (one-sided 5%).
- Q2: the direct comparison of three-year pooled raw ratios with one year's raw ratio.
- Simulation: true rates that depend on insurer size, 2015 and 2024 premiums.
- `dev` command reproducing the development-year scoring. That scoring was first done with
  uncommitted scripts before the protocol commit.
- Fitting: a Nelder-Mead retry when L-BFGS-B fails.
- `dev` gives 0.02062 for one-year shrinkage at $5m where the original script gave 0.02072, probably
  because that script's optimiser stopped early. The gap over floored `raw` is about 3% either way,
  and no choice changes.
