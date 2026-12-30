"""Prospective quarterly numerical targets. Each company/target has independent state."""

from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3

from .adaptive import blend, INITIAL
from . import patterns, speed
from .data import shift_quarter
from .learn import IST, last_cutoff
from .ledger import encode


@dataclass(frozen=True)
class Target:
    name: str
    unit: str
    floor: D
    rate: D = D(2)
    share: D = D("0.10")
    version: str = "quarterly-level-v1"


@dataclass(frozen=True)
class Observation:
    symbol: str
    period: str
    eligible: str
    value: D
    source: str
    basis: str
    isin: str = ""


WAITING = "Forecast saved. Waiting for the matching quarterly result."
METHODS = ("last", "seasonal", "mean", "equal", "adaptive")
SCHEMA = """
CREATE TABLE IF NOT EXISTS numeric_watch (
    name TEXT, symbol TEXT, minimum TEXT NOT NULL, config TEXT NOT NULL,
    PRIMARY KEY(name,symbol));
CREATE TABLE IF NOT EXISTS numeric_events (
    name TEXT, symbol TEXT, kind TEXT, period TEXT, payload TEXT NOT NULL,
    PRIMARY KEY(name,symbol,kind,period));
"""


def predict(spec, values, weights):
    """All inputs and the error scale must be known at issue time."""
    if len(values) != 4 or len(weights) != len(INITIAL):
        raise ValueError("Expected four quarterly values and three weights.")
    experts = values[-1], values[0], sum(values) / 4
    scale = max(spec.floor, sum(map(abs, values)) / 4)
    return dict(experts=experts, weights=weights, scale=scale, equal=blend(INITIAL, experts),
                prediction=blend(weights, experts))


def evaluate(spec, call, actual):
    """Measure raw error, then penalise each frozen expert by its own bounded loss."""
    experts = tuple(map(D, call["experts"]))
    errors = [x - actual for x in experts]
    losses = [min(D(1), abs(e) / D(call["scale"])) for e in errors]
    prior = tuple(map(D, call["weights"]))
    unnormalised = [w * (-spec.rate * loss).exp() for w, loss in zip(prior, losses)]
    total = sum(unnormalised)
    after = [(1 - spec.share) * x / total + spec.share / len(prior) for x in unnormalised]
    error = D(call["prediction"]) - actual
    absolute = [abs(e) for e in errors] + [abs(D(call["equal"]) - actual), abs(error)]
    result = dict(actual=actual, error=error, absolute=dict(zip(METHODS, absolute)),
                  errors=errors, losses=losses, after=after)
    if "trend" in call:
        result["trend_absolute"] = abs(D(call["trend"]) - actual)
    if "speed" in call:
        result["speed"] = speed.settle(call["speed"], actual, D(call["scale"]), losses, spec.share)
    if "patterns" in call:
        result["patterns"] = patterns.settle(call["patterns"], actual)
    return result


def _quarter(day):
    parsed = date.fromisoformat(day)
    if parsed.year < 1900 or parsed.month % 3 or shift_quarter(day, 0) != day:
        raise ValueError("Expected an ISO quarter end.")


def registered(db, spec):
    if db == ":memory:" or not Path(db).is_file():
        return set()
    with closing(sqlite3.connect(db, timeout=10)) as conn:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE name='numeric_watch'").fetchone():
            return set()
        return {s for s, in conn.execute("SELECT symbol FROM numeric_watch WHERE name=?", (spec.name,))}


def recorded_facts(db, symbol, specs):
    """Read only original observations, without issuing or grading forecasts."""
    with closing(sqlite3.connect(db, timeout=10)) as conn:
        return {spec.name: {period: json.loads(payload) for period, payload in conn.execute(
            "SELECT period,payload FROM numeric_events WHERE name=? AND symbol=? AND kind='fact'",
            (spec.name, symbol))} for spec in specs}


def advance(db, spec, symbol, now, observations, *, minimum=None, compare_trend=False):
    """Enrol on review, then score and issue automatically on fresh disclosures.

    A single pending prediction makes the feedback order unambiguous. No historical
    predictions are manufactured when several quarters arrive in one batch.
    """
    if now.tzinfo is None or spec.floor <= 0 or spec.rate < 0 or not 0 <= spec.share <= 1:
        raise ValueError("Check the target specification and clock.")
    now = now.astimezone(IST)
    if db != ":memory:":
        Path(db).parent.mkdir(parents=True, exist_ok=True)
    key = spec.name, symbol
    config = encode(asdict(spec))
    with closing(sqlite3.connect(db, timeout=10)) as conn, conn:
        conn.executescript(SCHEMA)
        conn.execute("BEGIN IMMEDIATE")
        watch = conn.execute("SELECT minimum, config FROM numeric_watch WHERE name=? AND symbol=?", key).fetchone()
        if watch and watch[1] != config:
            raise ValueError("This target configuration needs a separate ledger.")
        if minimum:
            _quarter(minimum)
            if minimum > now.date().isoformat():
                raise ValueError("The review cannot be future-dated.")
            if not watch:
                conn.execute("INSERT INTO numeric_watch VALUES (?,?,?,?)", (*key, minimum, config))
            elif minimum > watch[0]:
                conn.execute("UPDATE numeric_watch SET minimum=? WHERE name=? AND symbol=?", (minimum, *key))
        elif not watch:
            raise ValueError("This company has no eligible review.")
        minimum = max(minimum or "", watch[0] if watch else "")
        facts, calls, scores = {}, {}, {}
        tables = {"fact": facts, "call": calls, "score": scores}
        for kind, period, payload in conn.execute(
                "SELECT kind,period,payload FROM numeric_events WHERE name=? AND symbol=? ORDER BY period", key):
            record = json.loads(payload)
            if record["captured"] > now.isoformat():
                raise ValueError("Clock predates recorded evidence.")
            tables[kind][period] = record

        def save(kind, period, record):
            payload = encode(dict(record, captured=now.isoformat()))
            conn.execute("INSERT INTO numeric_events VALUES (?,?,?,?,?)", (*key, kind, period, payload))
            tables[kind][period] = json.loads(payload)

        cutoff = last_cutoff(now)
        for row in sorted(observations, key=lambda r: (r.eligible, r.period)):
            if row.symbol != symbol:
                raise ValueError("Wrong issuer.")
            if date.fromisoformat(row.eligible) > cutoff:
                continue
            _quarter(row.period)
            if (row.eligible <= row.period or not row.value.is_finite() or not row.basis or not row.source
                    or date.fromisoformat(row.eligible).weekday() >= 5):
                raise ValueError("Invalid observation.")
            prior = facts.get(row.period)
            if not prior:
                save("fact", row.period, asdict(row))
            elif (row.eligible < prior["eligible"] or
                  (row.eligible == prior["eligible"] and
                   (D(prior["value"]) != row.value or prior["basis"] != row.basis or
                    (row.isin and prior.get("isin") and row.isin != prior["isin"])))):
                raise ValueError(f"Conflicting original observation for {row.period}. Check the first filing and basis.")
            # A later revision cannot rewrite a frozen input or grade.

        for target in sorted(calls.keys() - scores.keys()):
            if target not in facts:
                continue
            call, fact = calls[target], facts[target]
            if fact["basis"] != call["basis"] or (call.get("isin") and fact.get("isin")
                                                   and call["isin"] != fact["isin"]):
                result = dict(excluded="Issuer or reporting basis changed. No error or weight update.")
            else:
                result = evaluate(spec, call, D(fact["value"]))
            save("score", target, dict(result, source=fact["source"], eligible=fact["eligible"]))

        latest = max(facts, default=None)
        weights = INITIAL
        previous_speed = None
        if scores:
            last = scores[max(scores)]
            if "after" in last and calls[max(scores)]["basis"] == facts[latest]["basis"]:
                weights = tuple(map(D, last["after"]))
                previous_speed = last.get("speed")
        note = ""
        reference = max(minimum, latest or "")
        periods = [shift_quarter(reference, i) for i in range(-3, 1)]
        missing = [p for p in periods if p not in facts]
        target = shift_quarter(reference, 1)
        if calls.keys() - scores.keys():
            note = WAITING
        elif missing:
            note = "Need four consecutive quarters. Missing " + ", ".join(missing) + "."
        elif (len({facts[p]["basis"] for p in periods}) != 1 or
              len({facts[p]["isin"] for p in periods if facts[p].get("isin")}) > 1):
            note = "Need four consecutive quarters with the same issuer and reporting basis."
        elif now.date().isoformat() >= target:
            note = "The target quarter has ended. Waiting for a newer filing."
        elif not calls or target > max(calls):
            inputs = [facts[p] for p in periods]
            isin = next((f["isin"] for f in inputs if f.get("isin")), "")
            if scores and isin and calls[max(scores)].get("isin") not in (None, "", isin):
                weights = INITIAL
                previous_speed = None
            estimate = predict(spec, [D(f["value"]) for f in inputs], weights)
            if speed.LOW <= spec.rate <= speed.HIGH:
                estimate["speed"] = speed.issue(estimate["experts"], weights, spec.rate, previous_speed)
                older = patterns.older_inputs(facts, inputs, isin)
                previous_trial = None
                if latest in scores and previous_speed:
                    previous_trial = scores[latest].get("patterns")
                trial = patterns.issue([f["value"] for f in older + inputs], estimate["scale"],
                                       spec.rate, spec.share, previous_trial, revenue=spec.name == "revenue")
                estimate["patterns"] = dict(trial, older_inputs=older)
            if compare_trend:
                # A separate control frozen at issue. Never feeds the three learned weights.
                current, year_ago, _ = estimate["experts"]
                estimate["trend"] = current + (current - year_ago) / 3
            # Freeze the old-weight counterfactual too. This isolates the last
            # learning step from the change in the four reported quarters.
            if latest in scores and "after" in scores[latest]:
                previous = calls[latest]
                bridge = blend(tuple(map(D, previous["weights"])), estimate["experts"])
                estimate.update(previous=D(previous["prediction"]), old_weights_estimate=bridge,
                                input_effect=bridge - D(previous["prediction"]),
                                learning_effect=estimate["prediction"] - bridge)
            save("call", target, dict(estimate, target=target, base=latest, basis=facts[latest]["basis"], isin=isin,
                                      inputs=inputs, config=asdict(spec)))
            note = WAITING

        history = [dict(calls[t], score=scores.get(t)) for t in sorted(calls, reverse=True)]
        graded = [s for s in scores.values() if "after" in s]
        n = len(graded)
        mae = {k: sum(D(s["absolute"][k]) for s in graded) / n for k in METHODS} if n else {}
        paired = [s for s in graded if "trend_absolute" in s]
        comparison = None
        if paired:
            comparison = dict(count=len(paired),
                              trend=sum(D(s["trend_absolute"]) for s in paired) / len(paired),
                              adaptive=sum(D(s["absolute"]["adaptive"]) for s in paired) / len(paired))
        return dict(symbol=symbol, target=spec.name, unit=spec.unit, history=history, weights=weights,
                    graded=n, excluded=len(scores)-n, pending=len(calls)-len(scores), mae=mae,
                    note=note, missing=missing, latest=facts.get(latest), trend_comparison=comparison,
                    speed_comparison=speed.comparison(graded), pattern_comparison=patterns.comparison(graded))
