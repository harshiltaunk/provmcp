"""Paired tests at two levels, and one correction for many tests.

Every experiment runs its conditions on the same scenarios, with several trials and three
models. A comparison of two conditions can be read at two levels, and the two answer
different questions:

- **Run level** (`provmcp.realworld.Paired`). The scenarios are taken as given and each run
  is one draw. The exact McNemar test on (model, scenario, trial) pairs asks whether, on
  these scenarios, the outcome is equally likely under both conditions.
- **Scenario level** (`clustered`). The scenario is the unit. The runs of a scenario are
  added up over models and trials, and an exact sign-flip test on the per-scenario
  differences asks whether the difference would be expected on other scenarios as well.

The second test cannot be more significant than the number of scenarios allows: with k
scenarios that differ at all, its smallest two-sided p-value is 2 / 2**k.

`holm` adjusts a family of p-values (Holm, 1979). It bounds the chance of one or more false
rejections in the family and assumes nothing about how the tests depend on each other.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

# (model, scenario or other unit, trial)
Key = tuple[str, str, int]


def sign_flip_p(diffs: Sequence[int]) -> float:
    """Exact two-sided p-value of the sign-flip test on integer differences.

    Under the null hypothesis each difference is as likely to be +d as -d. The statistic is
    the sum of the differences, and the p-value is the share of the 2**k sign patterns whose
    sum is at least as far from zero as the observed one. Zero differences carry no
    information and are left out.
    """
    moved = [abs(d) for d in diffs if d]
    if not moved:
        return 1.0
    observed = abs(sum(diffs))
    ways: dict[int, int] = {0: 1}
    for d in moved:
        following: dict[int, int] = {}
        for total, count in ways.items():
            following[total + d] = following.get(total + d, 0) + count
            following[total - d] = following.get(total - d, 0) + count
        ways = following
    extreme = sum(count for total, count in ways.items() if abs(total) >= observed)
    return extreme / (1 << len(moved))


@dataclass(frozen=True)
class Clustered:
    """Two conditions compared with the scenario (or another unit) as the unit."""

    units: int  # units that have at least one pair
    more_a: int  # units where the outcome is more frequent under A
    more_b: int  # units where it is more frequent under B
    diff: int  # outcomes under A minus outcomes under B, over all pairs
    p_value: float  # exact two-sided sign-flip test on the per-unit differences

    @property
    def floor(self) -> float:
        """The smallest p-value this test could have given, with the units that differ."""
        moved = self.more_a + self.more_b
        return 2.0 / (1 << moved) if moved else 1.0

    def __str__(self) -> str:
        return f"{self.more_a} vs {self.more_b} of {self.units} scenarios, {p_text(self.p_value)}"


def _unit(key: Key) -> str:
    return key[1]


def clustered(
    a: Mapping[Key, bool], b: Mapping[Key, bool], unit: Callable[[Key], str] = _unit
) -> Clustered:
    """Compare two conditions on the keys they share, one difference per unit."""
    diffs: dict[str, int] = {}
    for key in sorted(set(a) & set(b)):
        name = unit(key)
        diffs[name] = diffs.get(name, 0) + int(a[key]) - int(b[key])
    values = list(diffs.values())
    return Clustered(
        units=len(values),
        more_a=sum(1 for d in values if d > 0),
        more_b=sum(1 for d in values if d < 0),
        diff=sum(values),
        p_value=sign_flip_p(values),
    )


def holm(pvalues: Sequence[float]) -> list[float]:
    """Holm's step-down adjusted p-values, in the order the p-values were given."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    adjusted = [1.0] * m
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvalues[index]))
        adjusted[index] = running
    return adjusted


def fmt_p(p: float) -> str:
    """`<0.001`, or the value to three decimals: for a table cell."""
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def p_text(p: float) -> str:
    """`p<0.001` or `p=0.012`: for running text."""
    return "p<0.001" if p < 0.001 else f"p={p:.3f}"
