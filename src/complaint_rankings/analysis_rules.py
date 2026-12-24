"""The protocol's pass rule."""

PASS_IMPROVEMENT = 0.05


def passes(comparison: dict) -> bool:
    """At least 5% better, with the interval above zero."""
    return bool(comparison["improvement"] >= PASS_IMPROVEMENT and comparison["low"] > 0)
