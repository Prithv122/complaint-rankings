"""The results block in the README, built only from results/*.json."""


def pct(value: float) -> str:
    return f"{100 * value:.1f}%"


def gain(c: dict) -> str:
    return f"{pct(c['improvement'])} [{pct(c['low'])}, {pct(c['high'])}]"


def ranking_table(by_year: dict) -> list[str]:
    lines = [
        "| Year | Insurers | Neighbouring pairs | Both zero | Distinguishable | Strict | "
        "All pairs distinguishable | Median 90% rank interval (places) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for year, r in by_year.items():
        lines.append(
            f"| {year} | {r['insurers']} | {r['adjacent_pairs']} | {r['adjacent_both_zero']} | "
            f"{r['adjacent_distinguishable']} | {r['adjacent_bonferroni']} | "
            f"{pct(r['all_pairs_distinguishable_share'])} | {r['median_rank_interval_width']:g} |"
        )
    return lines


def pooled(by_year: dict) -> str:
    claimed = sum(r["adjacent_distinguishable"] for r in by_year.values())
    pairs = sum(r["adjacent_pairs"] for r in by_year.values())
    return f"{claimed} of {pairs} neighbouring pairs ({pct(claimed / pairs)})"


def render(results: dict) -> str:
    q1, q2, sim = results["q1"], results["q2"], results["simulation"]
    everyone, sized = q1["all_insurers"], q1["premium_at_least_5m"]
    main = q2["main"]
    c = main["comparisons"]
    low, high = min(q2["targets"]), max(q2["targets"])

    basic = c["shrunk_vs_pooled3"]
    lines = [
        "### In short",
        "",
        f"- The published order between neighbours is supported for {pooled(everyone)}.",
        f"- Shrinking one year's ratio beat using it raw by {gain(c['shrunk_vs_raw'])} in "
        f"next-year Poisson deviance; the pre-set pass rule was "
        f"{'met' if q2['passed'] else 'not met'}.",
        f"- It did **not** clearly beat simply pooling three years of raw ratios: {gain(basic)}.",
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
        "| Comparison (improvement in deviance, 95% interval) | |",
        "|---|---|",
    ]
    lines += [
        f"| {better} against {baseline} | {gain(c[f'{better}_vs_{baseline}'])} |"
        for better, baseline in (key.split("_vs_") for key in c)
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
    return "\n".join(lines) + "\n"
