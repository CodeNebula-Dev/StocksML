"""One-step learning-rate experiment. Forecasts and sensitivities freeze together."""

from decimal import Decimal as D

from .adaptive import blend

VERSION = "log-rate-v1"
LOW, HIGH, LIMIT = D("0.25"), D(4), D("0.50")


def issue(inputs, baseline_weights, initial_rate, previous=None):
    """Differentiate only through the most recent update, holding older state fixed."""
    if previous and previous.get("version") != VERSION:
        raise ValueError("Unknown learning-rate experiment.")
    weights = tuple(map(D, previous["after"] if previous else baseline_weights))
    rate = D(previous["rate"] if previous else initial_rate)
    tangent = tuple(map(D, previous["tangent"])) if previous else (D(0),) * len(weights)
    active = [i for i, x in enumerate(inputs) if x is not None]
    if not active or len(inputs) != len(weights):
        raise ValueError("The rate experiment needs active estimates and matching weights.")
    votes = [D(inputs[i]) for i in active]
    mass = sum(weights[i] for i in active)
    prediction = blend([weights[i] for i in active], votes)
    slope = sum(tangent[i] * (D(inputs[i]) - prediction) for i in active) / mass
    return dict(version=VERSION, rate=rate, weights=weights, prediction=prediction, slope=slope)


def settle(frozen, actual, scale, losses, share, *, current=None):
    """Grade the saved prediction, adjust log rate, then take one fixed-share step.

    For overlapping margin calls the evidence can arrive out of order. Score
    with the original slope and apply the update to the latest learned state.
    """
    if frozen["version"] != VERSION or (current and current["version"] != VERSION):
        raise ValueError("Unknown learning-rate experiment.")
    before = D(current["rate"] if current else frozen["rate"])
    weights = tuple(map(D, current["after"] if current else frozen["weights"]))
    error = D(frozen["prediction"]) - D(actual)
    if scale <= 0 or len(weights) != len(losses) or not 0 <= share <= 1:
        raise ValueError("Invalid scale, losses or recovery share.")
    gradient = D((error > 0) - (error < 0)) * D(frozen["slope"]) / scale
    step = max(-LIMIT, min(LIMIT, -gradient))
    rate = max(LOW, min(HIGH, before * step.exp()))
    active = [i for i, value in enumerate(losses) if value is not None]
    if not active or any(not 0 <= losses[i] <= 1 for i in active):
        raise ValueError("Need bounded losses for at least one active rule.")
    mass = D(1) if len(active) == len(weights) else sum(weights[i] for i in active)
    raw = {i: weights[i] * (-rate * losses[i]).exp() for i in active}
    total = sum(raw.values())
    mean_loss = sum(raw[i] * losses[i] for i in active) / total
    after, tangent = [], []
    for i, w in enumerate(weights):
        amount = (1 - share) * raw[i] * mass / total if i in raw else (1 - share) * w
        after.append(amount + share / len(weights))
        tangent.append(amount * rate * (mean_loss - losses[i]) if i in raw else D(0))
    return dict(version=VERSION, rate=rate, before=before, gradient=gradient,
                after=after, tangent=tangent, absolute=abs(error))


def comparison(scores):
    """Only prospectively paired level forecasts enter this comparison."""
    paired = [s for s in scores if "speed" in s]
    if not paired:
        return None
    n = len(paired)
    return dict(count=n, fixed=sum(D(s["absolute"]["adaptive"]) for s in paired)/n,
                variable=sum(D(s["speed"]["absolute"]) for s in paired)/n)
