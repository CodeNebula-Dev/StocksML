"""Walk forward through first releases. Forecasts and feedback are separate events."""

from collections import defaultdict
from decimal import Decimal as D
from itertools import groupby

from .data import margin, ordered_versions, shift_quarter, version_key
from .impact import support

VERSION = "owner-margin-v1"
LOW, HIGH = D("0.20"), D("0.50")   # percentage points
CAP, RATE, SHARE = D("2"), D("1"), D("0.10")
INITIAL = (D(1) / 3,) * 3
MODELS = ("last", "mean", "seasonal", "persistence", "equal_seasonal", "equal",
          "adaptive_seasonal", "adaptive")


def blend(weights, predictions):
    # Centre on the first prediction so equal inputs give an exact tie.
    base = predictions[0]
    return base + sum(w * (p - base) for w, p in zip(weights, predictions)) / sum(weights)


def update(weights, predictions, actual, *, rate=RATE):
    """Exponential loss update, then redistribute a fixed share uniformly."""
    losses = [min(D(1), abs(p - actual) / CAP) for p in predictions]
    scaled = [w * (-rate * loss).exp() for w, loss in zip(weights, losses)]
    normalizer = sum(scaled)
    return tuple((1 - SHARE) * x / normalizer + SHARE / len(weights) for x in scaled)


def direction(value, reference):
    return "up" if value > reference else "down" if value < reference else "flat"


def forecast(window, weights, control_weights):
    """Issue a next-quarter estimate using only the four input versions."""
    margins = [margin(row) for row in window]
    seasonal, last = margins[0], margins[-1]
    mean = sum(margins) / 4
    a = support((m - seasonal for m in margins[1:]), LOW, HIGH)
    persistence = seasonal + a * (last - seasonal)
    experts = (last, mean, persistence)
    control = (last, mean, seasonal)
    estimates = {
        "last": last, "mean": mean, "seasonal": seasonal, "persistence": persistence,
        "equal_seasonal": blend(INITIAL, control),
        "equal": blend(INITIAL, experts),
        "adaptive_seasonal": blend(control_weights, control),
        "adaptive": blend(weights, experts),
    }
    # Counterfactual at today's learned weights, changing only the third input.
    bridge = blend(weights, control)
    return {
        "kind": "forecast", "symbol": window[-1]["symbol"],
        "date": window[-1]["eligible_on"], "target": shift_quarter(window[-1]["quarter_end"], 1),
        "inputs": [version_key(row) for row in window], "margins": margins,
        "support": a, "estimates": estimates, "weights": weights,
        "current_effect_pp": estimates["adaptive"] - bridge,
        "weight_history_effect_pp": bridge - estimates["adaptive_seasonal"],
        "control_weights": control_weights, "direction": direction(estimates["adaptive"], last),
    }


def settle(prediction, row, weights, control_weights):
    """Learn from the first eligible outcome using the original expert estimates."""
    estimates = prediction["estimates"]
    actual = margin(row)
    errors = {name: value - actual for name, value in estimates.items()}
    common = (estimates["last"], estimates["mean"])
    return {
        "kind": "score", "symbol": row["symbol"], "target": row["quarter_end"],
        "date": row["eligible_on"], "outcome": version_key(row), "actual": actual,
        "errors": errors, "absolute_error": abs(errors["adaptive"]),
        "direction_correct": prediction["direction"] == direction(actual, estimates["last"]),
        "weights_before": weights, "control_before": control_weights,
        "weights_after": update(weights, (*common, estimates["persistence"]), actual),
        "control_after": update(control_weights, (*common, estimates["seasonal"]), actual),
    }


def _company(rows):
    """Handle every release on a given date together, then issue at most once."""
    latest, pending = {}, {}
    weights = control_weights = INITIAL
    for day, batch in groupby(rows, key=lambda r: r["eligible_on"]):
        first = []
        for row in batch:
            period = row["quarter_end"]
            if period not in latest:
                first.append(period)
            latest[period] = row

        # Corrections can enter future windows. They never grade a second time.
        for period in first:
            if period in pending:
                score = settle(pending.pop(period), latest[period], weights, control_weights)
                weights, control_weights = score["weights_after"], score["control_after"]
                yield score

        for period in first:
            periods = [shift_quarter(period, i) for i in range(-3, 1)]
            missing = [p for p in periods if p not in latest]
            target = shift_quarter(period, 1)
            if day >= target or missing:
                reason = "target period already ended" if day >= target else "insufficient history"
                yield {"kind": "skip", "symbol": latest[period]["symbol"], "target": target,
                       "date": day, "reason": reason, "missing": missing}
                continue
            issued = forecast([latest[p] for p in periods], weights, control_weights)
            pending[target] = issued
            yield issued


def replay(rows):
    """Weights are local to a company. Emit events in deterministic cutoff order."""
    by_symbol = defaultdict(list)
    for row in ordered_versions(rows):
        by_symbol[row["symbol"]].append(row)
    events = [event for group in by_symbol.values() for event in _company(group)]
    return sorted(events, key=lambda e: (e["date"], e["symbol"], e["kind"] != "score", e["target"]))


def metrics(events):
    """Compare all methods on precisely the same observed targets for one company."""
    scores = [e for e in events if e["kind"] == "score"]
    n = len(scores)
    return {
        "scored": n, "pending": sum(e["kind"] == "forecast" for e in events) - n,
        "skipped": sum(e["kind"] == "skip" for e in events),
        "direction_hits": sum(e["direction_correct"] for e in scores),
        "mean_error": sum(e["errors"]["adaptive"] for e in scores) / n if n else None,
        "mae": {key: sum(abs(e["errors"][key]) for e in scores) / n for key in MODELS} if n else {},
    }
