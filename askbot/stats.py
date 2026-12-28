"""Averages and 95% intervals.

The intervals come from a bootstrap over EXAMPLES: draw the same number of examples at
random, with replacement, 5,000 times, and see how much the average moves. Repeating a run
doesn't make a small set bigger, so repeats are averaged first.
"""

import random

DRAWS = 5000
MIN_ITEMS = 5  # with fewer, an interval would look far more certain than it is


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def _middle(draws: list[float]) -> tuple[float, float]:
    draws = sorted(draws)
    return draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


def interval(values, seed: int = 0) -> tuple[float, float]:
    values, rng = list(values), random.Random(seed)
    return _middle([mean(rng.choices(values, k=len(values))) for _ in range(DRAWS)])


def per_item(rows: list[dict], value) -> dict[str, float]:
    """Average of value(row) for each example, over repeats."""
    groups: dict[str, list[float]] = {}
    for r in rows:
        groups.setdefault(r["item"], []).append(value(r))
    return {i: mean(v) for i, v in groups.items()}


def difference(new: dict[str, float], old: dict[str, float]) -> dict[str, float]:
    """new minus old, on the examples both have."""
    return {i: new[i] - old[i] for i in sorted(set(new) & set(old))}


# --- The balanced score: half "a question is needed" (open), half "it isn't" ---

def balanced(parts: dict[str, dict[str, float]]) -> float:
    """parts: {situation: {example: score}}"""
    return (mean(parts["open"].values())
            + mean(mean(parts[s].values()) for s in ("hint", "clear", "minor"))) / 2


def balanced_interval(parts: dict[str, dict[str, float]], seed: int = 0) -> tuple[float, float] | None:
    """open, hint and clear are the same examples, so they are drawn together. minor is a set of its own."""
    unclear = sorted(set(parts["open"]) & set(parts["hint"]) & set(parts["clear"]))
    minor = sorted(parts["minor"])
    if min(len(unclear), len(minor)) < MIN_ITEMS:
        return None
    per_unclear = [parts["open"][i] / 2 + (parts["hint"][i] + parts["clear"][i]) / 6 for i in unclear]
    per_minor = [parts["minor"][i] / 6 for i in minor]
    rng = random.Random(seed)
    return _middle([mean(rng.choices(per_unclear, k=len(unclear))) + mean(rng.choices(per_minor, k=len(minor)))
                    for _ in range(DRAWS)])


def show(range_: tuple[float, float] | None, signed: bool = False) -> str:
    if range_ is None:
        return "(no interval, too few examples)"
    low, high = (100 * x for x in range_)
    return f"(95% {low:+.0f} to {high:+.0f})" if signed else f"(95% {low:.0f} to {high:.0f})"


def verdict(range_: tuple[float, float] | None) -> str:
    if range_ is None:
        return "too few examples"
    if range_[0] <= 0 <= range_[1]:
        return "could be chance"
    return "better" if range_[0] > 0 else "worse"
