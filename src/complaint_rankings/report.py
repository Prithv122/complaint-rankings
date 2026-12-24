"""The results block in the README, built only from results/*.json."""

from .analysis_rules import passes


def pct(value: float) -> str:
    return f"{100 * value:.1f}%"


def gain(c: dict) -> str:
    return f"{pct(c['improvement'])} [{pct(c['low'])}, {pct(c['high'])}]"


def ranking_table(by_year: dict) -> list[str]:
    lines = [
        "| Year | Insurers | Neighbouring pairs | Both zero | Distinguishable | Strict | "
        "All pairs distinguishable | Median 90% rank interval (places) | With a complaint* | "
        "Prior from $5m+* | Binomial test* |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for year, r in by_year.items():
        lines.append(
            f"| {year} | {r['insurers']} | {r['adjacent_pairs']} | {r['adjacent_both_zero']} | "
            f"{r['adjacent_distinguishable']} | {r['adjacent_bonferroni']} | "
            f"{pct(r['all_pairs_distinguishable_share'])} | {r['median_rank_interval_width']:g} | "
            f"{r['adjacent_distinguishable_with_a_complaint']} | "
            f"{r['adjacent_distinguishable_sized_prior']} | {r['adjacent_binomial']} |"
        )
    return lines


def pooled(by_year: dict) -> str:
    claimed = sum(r["adjacent_distinguishable"] for r in by_year.values())
    pairs = sum(r["adjacent_pairs"] for r in by_year.values())
    return f"{claimed} of {pairs} neighbouring pairs ({pct(claimed / pairs)})"


def total(by_year: dict, key: str) -> int:
    return sum(r[key] for r in by_year.values())


def render(results: dict) -> str:
    q1, q2, sim = results["q1"], results["q2"], results["simulation"]
    everyone, sized = q1["all_insurers"], q1["premium_at_least_5m"]
    main = q2["main"]
    c = main["comparisons"]
    low, high = min(q2["targets"]), max(q2["targets"])
    pairs = total(everyone, "adjacent_pairs")
    zero = total(everyone, "adjacent_both_zero")
    registered = total(everyone, "adjacent_distinguishable")
    with_complaint = total(everyone, "adjacent_distinguishable_with_a_complaint")
    sized_prior = total(everyone, "adjacent_distinguishable_sized_prior")
    binomial = total(everyone, "adjacent_binomial")
    variants = (registered, sized_prior, binomial)
    unsized = q2["size_sensitivity"]["0.0"]
    conditions = (
        "The target year's premium is treated as known, and an insurer needs at least "
        f"${q2['min_premium']:g}m of premium in the target year and the year before. With no size "
        f"rule the gain is {gain(unsized)}, which would {'' if passes(unsized) else 'not '}pass."
    )

    basic = c["shrunk_vs_pooled3"]
    lines = [
        "### In short",
        "",
        f"- The published order between neighbours is supported for {pooled(everyone)}. "
        f"Post-hoc checks of the same count give {min(variants)} to {max(variants)}.",
        f"- Shrinking one year's ratio beat using it raw by {gain(c['shrunk_vs_raw'])} in "
        f"next-year Poisson deviance; the pre-set pass rule was "
        f"{'met' if q2['passed'] else 'not met'}. {conditions}",
        f"- Simply pooling three years of raw ratios had **lower** error than one-year shrinkage "
        f"(shrunk against pooled: {gain(basic)}).",
        "",
        "Brackets are 95% insurer-bootstrap intervals.",
        "",
        "### Q1: neighbouring ranks",
        "",
        f"Over {len(everyone)} yearly tables, the data support the published order for "
        f"**{pooled(everyone)}**. Among insurers with at least $5m of premium: {pooled(sized)}.",
        "",
        *ranking_table(everyone),
        "",
        "\\* Post-hoc, added after the results were seen; not part of the protocol.",
        "",
        f"- {zero} of the {pairs} pairs are two insurers with no upheld complaints. "
        f"Among the other {pairs - zero}, {with_complaint} are distinguishable "
        f"({pct(with_complaint / (pairs - zero))}). A claim inside a both-zero pair rests on the "
        "prior and the difference in premium alone.",
        f"- With the prior fitted on insurers of at least $5m premium the count is {sized_prior}; "
        f"with an exact conditional binomial test (one-sided 5%, no prior) it is {binomial}.",
        "",
        f"### Q2: predicting the next year, {low}-{high}",
        "",
        f"{main['insurer_years']} insurer-years, {main['insurers']} insurers, "
        f"{main['upheld_total']} upheld complaints.",
        "",
        "| Method | Poisson deviance per $1m (lower is better) | Mean squared error of counts |",
        "|---|---|---|",
    ]
    lines += [
        f"| `{name}` | {main['deviance'][name]:.5f} | {main['mse'][name]:.1f} |"
        for name in main["deviance"]
    ]
    lines += [
        "",
        f"**Pass rule (shrunk beats raw by at least {pct(q2['pass_rule']['min_improvement'])}, "
        f"interval above zero): {'met' if q2['passed'] else 'not met'}.** "
        f"Improvement {gain(c['shrunk_vs_raw'])}.",
        "",
        conditions,
        "",
        "Three-year pooling had the lower error than one-year shrinkage. Post-hoc direct "
        f"comparison, pooled against one year's raw ratio: {gain(c['pooled3_vs_raw'])}.",
        "",
        "| Comparison (improvement in deviance, 95% interval) | |",
        "|---|---|",
    ]
    lines += [
        f"| {better} against {baseline} | {gain(c[f'{better}_vs_{baseline}'])} |"
        for better, baseline in (key.split("_vs_") for key in c if key != "pooled3_vs_raw")
    ]
    lines += ["", "| shrunk against raw, varied | Improvement |", "|---|---|"]
    lines += [f"| target {y} | {gain(v)} |" for y, v in q2["by_year"].items()]
    lines += [
        f"| floor {f} expected complaints | {gain(v)} |" for f, v in q2["floor_sensitivity"].items()
    ]
    lines += [
        f"| minimum premium ${float(s):g}m | {gain(v)} |" for s, v in q2["size_sensitivity"].items()
    ]
    lines += [
        "",
        "### Does the method do what it says?",
        "",
        f"Simulated insurers with known rates, {sim['premiums_from_year']} premiums.",
        "",
        "| True rates | Replications | 90% rate interval coverage | 90% rank interval coverage | "
        "Claimed pairs per table | False share of claims |",
        "|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {kind} | {s['replications']} | {pct(s['rate_interval_coverage'])} | "
        f"{pct(s['rank_interval_coverage'])} | {s['claimed_pairs_per_table']:.2f} | "
        f"{pct(s['false_claim_share'])} |"
        for kind, s in sim["scenarios"].items()
    ]
    lines += [
        "",
        "Post-hoc: true rates that depend on insurer size (below and at or above $5m), fitted "
        "with the usual single prior.",
        "",
        "| Premiums from | 90% rate interval coverage, under $5m | $5m and over | "
        "False share of claims |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {year} | {pct(s['coverage_small'])} | {pct(s['coverage_large'])} | "
        f"{pct(s['false_claim_share'])} |"
        for year, s in sim["size_dependent"].items()
    ]
    return "\n".join(lines) + "\n"
