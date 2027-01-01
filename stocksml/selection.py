"""Select among frozen quarterly forecasts using only errors known at issue."""

from decimal import Decimal as D
from math import ceil
from statistics import median

from .data import shift_quarter
from .transfer import comparable

VERSION = "quarterly-selector-v1"
WINDOW = 40
MINIMUM = 9
DECAY = D("0.8")
RATE = D(3)
SHARE = D("0.10")
ALPHA = D("0.20")
CALIBRATION = "rolling-coverage-v1"
REGIME = "quarterly-change-v1"
UNIFIED = "unified-quarterly-v1"
SHRINK = D(8)
CONDITIONS = {"unknown": "One quarter only", "steady": "Little change", "rise": "Rise",
              "fall": "Fall", "sharp_rise": "Sharp rise", "sharp_fall": "Sharp fall"}
GAIN = D("0.01")
LOW, HIGH = D("0.60"), D("0.95")
LABELS = {"last": "Repeat last", "fixed": "Fixed rate", "variable": "Variable rate",
          "combined": "Trend and seasonality", "shared": "Shared", "drift": "Revenue trend"}


def _quarters(end):
    return 4 * int(end[:4]) + int(end[5:7]) // 3


def _history(scores, name, symbol, base, cutoff, origin, models):
    # A real grade supersedes a replay of the same company-quarter, even when
    # the company had a different set of models available in the simulation.
    unique = {}
    for row in scores:
        if (row.get("version") != VERSION or row["name"] != name or "errors" not in row
                or row["target"] > base or row["eligible"] > cutoff):
            continue
        key = row["symbol"], row["target"]
        if key not in unique or not row.get("archive"):
            unique[key] = row
    eligible = []
    for row in unique.values():
        if row["errors"].keys() != models.keys():
            continue
        if row["symbol"] == symbol:
            # A one-level replay withholds the issuer's prior history.
            if (len(models) == 2 and row.get("archive")) or not comparable(origin, row):
                continue
        eligible.append(row)
    eligible.sort(key=lambda r: (r["eligible"], r["target"], r["symbol"]))
    return eligible[-WINDOW:]


def _weights(history, models, symbol, base):
    penalty = dict.fromkeys(models, D(0))
    mass = D(2)  # two neutral observations shrink small samples towards equal weights
    for row in history:
        age = _quarters(base) - _quarters(row["target"])
        importance = DECAY ** age * (2 if row["symbol"] == symbol else 1)
        errors = {key: D(value) for key, value in row["errors"].items()}
        best = min(errors.values())
        spread = max(errors.values()) - best + D("0.01") * D(row["scale"])
        for k in models:
            penalty[k] += importance * (errors[k] - best) / spread
        mass += importance
    risk = {k: loss / mass for k, loss in penalty.items()}
    raw = {k: (-RATE * loss).exp() for k, loss in risk.items()}
    total = sum(raw.values())
    weights = {k: (1-SHARE)*v/total + SHARE/len(models) for k, v in raw.items()}
    return risk, weights


def _interval(history, point, scale, name, method, quantile=1-ALPHA):
    residuals = sorted(D(row["errors"][method] if method in LABELS else row[method])
                       / D(row["scale"]) for row in history)
    return _bounds(residuals, point, scale, name, quantile)


def _bounds(residuals, point, scale, name, quantile=1-ALPHA):
    if len(residuals) < MINIMUM:
        return None
    rank = min(len(residuals), ceil((len(residuals)+1)*quantile))
    radius = scale * residuals[rank-1]
    lower, upper = point - radius, point + radius
    if name == "revenue":
        lower, upper = max(D(0), lower), max(D(0), upper)
    return dict(lower=lower, upper=upper, rank=rank, nominal=1-ALPHA)


def calibrate(history, point, scale, name):
    """Adjust the residual rank from earlier, actually issued adaptive ranges.

    History already enforces the measurement, candidate set, dates and window.
    Recompute from grades so a refresh or restart cannot apply a miss twice.
    """
    tested = [r["calibrated"] for r in history if r.get("calibrated")
              and r["calibrated"]["version"] == CALIBRATION]
    n = len(tested)
    misses = sum(not r["hit"] for r in tested)
    quantile = _quantile(n, misses)
    band = _interval(history, point, scale, name, "absolute", quantile)
    return dict(version=CALIBRATION, tested=n, misses=misses, quantile=quantile, interval=band)


def _quantile(tested, misses):
    requested = 1-ALPHA + GAIN*(misses-ALPHA*tested)
    return min(HIGH, max(LOW, requested))


def recent_values(series, base, cutoff):
    """Consecutive, same-basis levels available at issue, oldest first."""
    values = []
    identity = series.get(base)
    if not identity:
        return values
    for lag in range(4):
        record = series.get(shift_quarter(base, -lag))
        if not record or record["eligible"] > cutoff or not comparable(identity, record):
            break
        if record.get("isin") and not identity.get("isin"):
            identity = record
        values.append(D(record["value"]))
    return values[::-1]


def _point(name, models, weights):
    # Offset from the anchor to keep identical estimates exact with repeating weights.
    point = models["last"] + sum(weights[k]*(v-models["last"]) for k, v in models.items())
    return max(D(0), point) if name == "revenue" else point


def _regime(name, symbol, base, models, weights, history, recent):
    """Shrink same-condition influence towards the regular blend in sparse groups."""
    if not 1 <= len(recent) <= 4 or any(not x.is_finite() for x in recent) or recent[-1] != models["last"]:
        raise ValueError("Regime inputs must end at the same reported level.")
    change, state = None, "unknown"
    if len(recent) >= 2:
        previous, last = recent[-2:]
        change = (last-previous)/max(D(1), abs(previous), abs(last))
        state = "steady"
        if abs(change) > D(".05"):
            direction = "rise" if change > 0 else "fall"
            state = "sharp_"+direction if abs(change) >= D(".25") else direction
    past = [r for r in history if r.get("regime", {}).get("version") == REGIME]
    matched = [r for r in past if state != "unknown" and r["regime"]["state"] == state]
    influence = D(len(matched))/(len(matched)+SHRINK)
    trial = weights.copy()
    if matched:
        _, conditional = _weights(matched, models, symbol, base)
        trial = {k: w + influence*(conditional[k]-w) for k, w in weights.items()}
    point = _point(name, models, trial)
    # Keep a near-zero quarter from collapsing the scale. Never cap reported misses.
    scale = max(D(1), abs(recent[-1]), median(list(map(abs, recent))))
    residuals = sorted(D(r["regime"]["absolute"])/D(r["regime"]["scale"]) for r in past)
    return dict(version=REGIME, state=state, label=CONDITIONS[state], values=recent, change=change,
                matches=len(matched), influence=influence, weights=trial, prediction=point, scale=scale,
                support=len(past), interval=_bounds(residuals, point, scale, name))


def _unified(call, history):
    """Learn two binary choices and collapse them to one weight per underlying method.

    Both choices and the error quantile use previously frozen unified outcomes.
    Sharing a single adaptive allocation avoids giving an extra vote to the
    ordinary blend whenever the change model has no distinct evidence.
    """
    past = [r for r in history if r.get("unified", {}).get("version") == UNIFIED]

    def share(first, second):
        pairs = [dict(row, errors={k: row["unified"]["errors"][k] for k in (first, second)})
                 for row in past]
        _, fractions = _weights(pairs, (first, second), call["symbol"], call["base"])
        return fractions[second]

    # The second decision is trained on the actual adaptive branch as issued
    # at each earlier date, never on a reconstruction with today's fractions.
    change = share("blend", "change")
    adaptive = share("equal", "adaptive")
    models, weights, trial = call["estimates"], call["weights"], call["regime"]
    branch = {k: w + change*(trial["weights"][k]-w) for k, w in weights.items()}
    uniform = D(1)/len(models)
    effective = {k: uniform + adaptive*(v-uniform) for k, v in branch.items()}
    point = _point(call["name"], models, effective)
    disagreement = sum(effective[k]*abs(x-point) for k, x in models.items())
    scale = trial["scale"] + disagreement
    residuals = sorted(D(r["unified"]["absolute"])/D(r["unified"]["scale"]) for r in past)
    bands = [r["unified"]["interval"] for r in past if r["unified"]["interval"]]
    hits = sum(b["hit"] for b in bands)
    quantile = _quantile(len(bands), len(bands)-hits)
    return dict(version=UNIFIED, prediction=point, weights=effective,
                adaptive_share=adaptive, change_share=change,
                adaptive_prediction=_point(call["name"], models, branch),
                disagreement=disagreement, scale=scale, quantile=quantile,
                support=len(past), archived=sum(bool(r.get("archive")) for r in past),
                local=sum(r["symbol"] == call["symbol"] for r in past),
                tested=len(bands), hits=hits,
                interval=_bounds(residuals, point, scale, call["name"], quantile))


def issue(name, symbol, base, origin, estimates, scores, cutoff, *, recent=None):
    """Return a self-contained snapshot. No outcomes from the target quarter are inputs."""
    models = {k: D(v) for k, v in estimates.items()}
    target = shift_quarter(base, 1)
    if (not base < cutoff < target or "last" not in models or len(models) < 2
            or not models.keys() <= LABELS.keys() or any(not v.is_finite() for v in models.values())):
        raise ValueError("Invalid selector date or candidate forecasts.")
    scale = D(2) if name == "margin" else max(D(1), abs(models["last"]))
    history = _history(scores, name, symbol, base, cutoff, origin, models)
    risk, weights = _weights(history, models, symbol, base)
    leaders = sorted(k for k, v in risk.items() if v == min(risk.values()))
    point = _point(name, models, weights)
    equal = sum(models.values()) / len(models)
    leading = sum(models[k] for k in leaders) / len(leaders)
    interval = _interval(history, point, scale, name, "absolute")
    tested = [row["interval"] for row in history if row.get("interval")]
    references = dict(models, equal=equal, leading=leading)
    benchmarks = {k: _interval(history, v, scale, name, k) for k, v in references.items()} if interval else {}
    result = dict(version=VERSION, name=name, symbol=symbol, base=base, target=target, cutoff=cutoff,
                  basis=origin["basis"], isin=origin.get("isin", ""), estimates=models, scale=scale,
                  risk=risk, weights=weights, leaders=leaders, prediction=point, equal=equal, leading=leading,
                  support=len(history), local=sum(r["symbol"] == symbol for r in history),
                  archived=sum(bool(r.get("archive")) for r in history), minimum=MINIMUM,
                  prior_hits=sum(i["hit"] for i in tested), prior_ranges=len(tested),
                  interval=interval, benchmarks=benchmarks, calibration=calibrate(history, point, scale, name))
    if recent is not None:
        result["regime"] = _regime(name, symbol, base, models, weights, history, list(map(D, recent)))
        result["unified"] = _unified(result, history)
    return result


def assess(interval, actual):
    """Return the inclusive hit, width and interval score, all on the original scale."""
    lower, upper = D(interval["lower"]), D(interval["upper"])
    miss = max(lower-actual, actual-upper, D(0))
    return dict(hit=miss == 0, width=upper-lower, score=upper-lower+2*miss/(1-D(interval["nominal"])))


def settle(call, result):
    """Use the original shared-model outcome, including any comparability exclusion."""
    if (call["version"] != VERSION or call["symbol"] != result["symbol"]
            or call["target"] != result["target"] or result["eligible"] <= call["target"]):
        raise ValueError("Mismatched selector outcome.")
    score = {key: call[key] for key in ("name", "symbol", "target", "version", "scale", "basis", "isin")}
    score.update(eligible=result["eligible"], source=result["source"])
    if "excluded" in result or not comparable(call, result):
        return dict(score, excluded=result.get("excluded", "Issuer or reporting basis changed."))
    actual = D(result["actual"])
    errors = {key: abs(D(v)-actual) for key, v in call["estimates"].items()}
    interval = assess(call["interval"], actual) if call["interval"] else None
    calibration = call.get("calibration")
    if calibration and calibration["interval"]:
        score["calibrated"] = dict(assess(calibration["interval"], actual), version=calibration["version"])
    if call.get("regime"):
        trial = call["regime"]
        score["regime"] = dict(version=trial["version"], state=trial["state"], scale=trial["scale"],
                               absolute=abs(D(trial["prediction"])-actual),
                               interval=assess(trial["interval"], actual) if trial["interval"] else None)
    if call.get("unified"):
        final = call["unified"]
        # Freeze the error of each alternative for the next pair of decisions.
        alternative = dict(equal=abs(D(call["equal"])-actual), blend=abs(D(call["prediction"])-actual),
                           change=score["regime"]["absolute"], adaptive=abs(D(final["adaptive_prediction"])-actual))
        score["unified"] = dict(version=final["version"], scale=final["scale"], errors=alternative,
                                absolute=abs(D(final["prediction"])-actual),
                                interval=assess(final["interval"], actual) if final["interval"] else None)
    return dict(score, actual=actual, errors=errors, absolute=abs(D(call["prediction"])-actual),
                equal=abs(D(call["equal"])-actual), leading=abs(D(call["leading"])-actual),
                interval=interval)
