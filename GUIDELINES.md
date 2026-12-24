# Complaint rankings

## What this is

Two questions about New York's motor-insurer complaint ranking: how many neighbouring ranks can be
told apart, and does shrinking noisy ratios predict the next year better than the raw ratio.
Tier 2, analytics and statistics.

## Stack

Python 3.12, numpy, scipy, matplotlib, pytest, ruff, uv. No services, keys or GPU.

## Acceptance criteria

- [x] Protocol committed before the scoring code and results
- [x] Q1 with exact pairwise probabilities, rank intervals and multiple-pair handling
- [x] Q2 against raw, market-average and pooled baselines with insurer-bootstrap intervals
- [x] Method checked on simulated insurers with known rates
- [x] README numbers generated from `results/` and tested
- [ ] CI green on the hosted repository

## Conventions

- `uv` for dependencies; `ruff check` + `ruff format`; `pytest`.
- Neutral wording: a complaint ratio is not proof of wrongdoing. No insurer is named in prose.
- Anything added after results were seen is labelled post-hoc.
- Changes to the method go in the log at the foot of `PROTOCOL.md`.

## Project-specific notes

- `predict.predict` takes earlier years and the target premiums only. Keep it that way; the
  leakage test depends on it.
- After `analyse`, paste `results/summary.md` between the README's result markers.
- The snapshot's SHA-256 is pinned. If the publisher updates the table, treat a new snapshot as a
  new analysis rather than overwriting the old one.
