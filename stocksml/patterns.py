"""Independent next-quarter trial with a rolling trend and adjusted seasonal level."""

from decimal import Decimal as D
from statistics import median

from . import speed
from .adaptive import INITIAL
from .data import shift_quarter


VERSION = "quarterly-patterns-v1"
WINDOW = 8


def older_inputs(facts, inputs, isin):
    """Extend the validated four quarters backwards, stopping at the first break."""
    older = []
    for lag in range(1, WINDOW - len(inputs) + 1):
        row = facts.get(shift_quarter(inputs[0]["period"], -lag))
        if not row or row["basis"] != inputs[0]["basis"]:
            break
        # EPS already embeds issuer identity in its basis. For other records,
        # do not bridge a change in identifier coverage with older history.
        if row.get("isin", "") != isin:
            break
        older.append(row)
    return older[::-1]


def issue(values, scale, rate, share, previous=None, *, revenue=False):
    """Values are consecutive, comparable filings through the forecast origin."""
    y = tuple(map(D, values[-WINDOW:]))
    n = len(y)
    if n < 4 or not all(x.is_finite() for x in y) or scale <= 0:
        raise ValueError("Need four comparable quarterly values and a positive scale.")
    if previous and previous["version"] != VERSION:
        raise ValueError("Unknown trend and seasonality experiment.")

    # Theil–Sen slope with the joint median intercept. Index n is one step ahead.
    slope = median((y[j]-y[i]) / (j-i) for j in range(n) for i in range(j))
    intercept = median(value - i*slope for i, value in enumerate(y))
    trend = intercept + n*slope
    changes = [y[i] - y[i-4] for i in range(4, n)]
    seasonal = y[-4] + median(changes) if changes else None
    if revenue:
        trend = max(D(0), trend)
        if seasonal is not None:
            seasonal = max(D(0), seasonal)

    # Reuse the variable-rate rule with separate state and an inactive seasonal
    # expert until at least one year-on-year change is observable.
    votes = (y[-1], trend, seasonal)
    trial = speed.issue(votes, INITIAL, rate, previous["trial"] if previous else None)
    return dict(version=VERSION, quarters=n, scale=scale, share=share, slope=slope,
                intercept=intercept, year_ago=y[-4], changes=changes, votes=votes, trial=trial)


def settle(frozen, actual):
    """Only the original votes learn. Missing estimates receive no loss."""
    if frozen["version"] != VERSION:
        raise ValueError("Unknown trend and seasonality experiment.")
    scale = D(frozen["scale"])
    errors = [None if x is None else abs(D(x)-actual) for x in frozen["votes"]]
    losses = [None if x is None else min(D(1), x/scale) for x in errors]
    trial = speed.settle(frozen["trial"], actual, scale, losses, D(frozen["share"]))
    return dict(version=VERSION, errors=errors, losses=losses, trial=trial)


def comparison(scores):
    paired = [s for s in scores if "speed" in s and s.get("patterns", {}).get("version") == VERSION]
    if not paired:
        return None
    n = len(paired)
    return dict(count=n, seasonal_count=sum(s["patterns"]["errors"][2] is not None for s in paired),
                fixed=sum(D(s["absolute"]["adaptive"]) for s in paired)/n,
                variable=sum(D(s["speed"]["absolute"]) for s in paired)/n,
                combined=sum(D(s["patterns"]["trial"]["absolute"]) for s in paired)/n)
