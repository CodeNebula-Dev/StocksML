"""Prospective, per-company direction calls. No retrospective forecasts or replay weights."""

from contextlib import closing
from dataclasses import asdict
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3

from .adaptive import INITIAL, RATE, SHARE
from . import speed
from .data import shift_quarter
from .judgement import IST, VERSION as REVIEW_VERSION, _periods, business
from .learn import last_cutoff
from .ledger import encode
from .news import news_evidence, news_vote, selected

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "data" / "private"
DATABASE = PRIVATE / "forward.sqlite3"
INBOX = PRIVATE / "outcomes"
VERSION = "owner-direction-v1"
BAND = D("0.50")
CUTOFF = D("0.25")
EXPERTS = ("Business", "Market", "News")
CONTROL_VERSION = "paired-direction-v1"
CONTEXT_VERSION = "news-context-v1"
CONTEXT_PRIOR = 4
PAIR_INITIAL = (D("0.5"), D("0.5"))
METHODS = ("adaptive", "equal", "no_news", "equal_no_news", "business", "stable")
CONFIG = dict(version=VERSION, review=REVIEW_VERSION, band_pp=BAND, cutoff=CUTOFF,
              change20_pct=2, eta=RATE, share=SHARE, order=EXPERTS)


def sign(value, threshold):
    return 1 if value >= threshold else -1 if value <= -threshold else 0


def direction(value):
    return {-1: "Down", 0: "Stable", 1: "Up"}[value]


def opinions(view):
    """Only derived rule calls leave the transient review. Missing signals abstain."""
    year, _, _, _, latest = _periods(view.financials)
    trend = sign(latest.margin - year.margin, BAND)
    price = view.prices
    market = None
    if (price and price.change20 is not None and
            0 <= (view.observed.date() - price.end).days <= 7):
        market = sign(price.change20, D(2))
    news = news_vote(selected(view.news.items)) if view.news else None
    return [trend, market, news]


def combine(weights, votes):
    active = [(w, v) for w, v in zip(weights, votes) if v is not None]
    if not active:
        raise ValueError("No active experts")
    return sum(w * v for w, v in active) / sum(w for w, _ in active)


def learn(weights, votes, actual, *, rate=RATE):
    """Sleeping experts receive the active weighted average exponential multiplier."""
    losses = [None if v is None else D(abs(v - actual)) / 2 for v in votes]
    factors = [None if loss is None else (-rate * loss).exp() for loss in losses]
    average = combine(weights, factors)
    posterior = [w if factor is None else w * factor / average
                 for w, factor in zip(weights, factors)]
    return losses, [(1 - SHARE) * p + SHARE / len(weights) for p in posterior]


def propose(view, weights, now):
    label, _ = business(view)
    data = view.financials
    if not data or label in {"Limited history", "Insufficient evidence", "Stale financials"}:
        return None, "Need usable current and year-ago financials."
    if data.bank is not None:
        return None, "Bank measures are descriptive. The owner-margin model excludes banks."
    if data.financing or data.scope != "Consolidated":
        return None, "Forecasts require a comparable consolidated non-financial company."
    if not 0 <= (now - view.observed).total_seconds() <= 600:
        return None, "Review expired. Refresh the company."
    base = data.quarters[-1].end.isoformat()
    target = shift_quarter(base, 1)
    if now.date().isoformat() >= target:
        return None, "The target quarter has ended. Wait for a fresh quarterly report."
    votes = opinions(view)
    strength = combine(weights, votes)
    call = sign(strength, CUTOFF)
    audit = news_evidence(view.news, view.observed)
    trial = combine(weights, [*votes[:2], audit["trial"]])
    screen = dict(version=audit["version"], hours=audit["hours"], vote=audit["trial"],
                  call=sign(trial, CUTOFF), strength=trial, reason=audit["reason"])
    return dict(symbol=view.symbol, base=base, target=target, issued=now.isoformat(),
                observed=view.observed.isoformat(), assessment=label, config=CONFIG,
                votes=votes, weights=weights, strength=strength, call=call, screen=screen,
                news_summary=audit["summary"],
                equal_call=sign(combine(INITIAL, votes), CUTOFF)), None


def explain(prediction, reference=None):
    """Explain only the original decision. Current stories must never fill old gaps."""
    votes = prediction["votes"]
    weights = tuple(map(D, prediction["weights"]))
    active = [i for i, v in enumerate(votes) if v is not None]
    total = sum(weights[i] for i in active)
    shares = [w / total if i in active else D(0) for i, w in enumerate(weights)]
    cutoff = D(prediction["config"]["cutoff"])
    call = prediction["call"]
    groups = {value: [EXPERTS[i] for i in active if votes[i] == value] for value in (1, 0, -1)}
    reasons = [f"{' and '.join(names)} voted {direction(value)}"
               for value, names in groups.items() if names]
    if len(active) == 1:
        sensitivity = "Only Business voted. Removing it would leave no prediction."
    else:
        changes = []
        for i in active:
            reduced = [v if j != i else None for j, v in enumerate(votes)]
            alternative = sign(combine(weights, reduced), cutoff)
            if alternative != call:
                changes.append(f"Without {EXPERTS[i]}, the call would be {direction(alternative)}.")
        sensitivity = ("Yes. " + " ".join(changes) if changes
                       else "No. Removing any one active vote leaves the direction unchanged.")
    band = D(prediction["config"]["band_pp"])
    if reference:
        level = D(reference["value"])
        low, high = level - band, level + band
        condition = {1: f"at or above {high:.4f}%", -1: f"at or below {low:.4f}%",
                     0: f"strictly between {low:.4f}% and {high:.4f}%"}[call]
        test = f"Owner margin must be {condition}. The tracker grades using unrounded figures."
    else:
        change = {1: f"rise by at least {band} percentage points",
                  -1: f"fall by at least {band} percentage points",
                  0: f"move by less than {band} percentage points in either direction"}[call]
        test = (f"Owner margin must {change} from the reference quarter. "
                "The exact target needs a verified reference margin.")
    fallback = ("No directional news vote was saved. This older record lacks the exact reason."
                if votes[2] is None else "The earlier record has no headline breakdown.")
    return dict(balance=". ".join(reasons) + ".", sensitivity=sensitivity, test=test, shares=shares,
                news=prediction.get("news_summary", {}).get("reason", fallback))


def outcome_review(prediction, score):
    """Compare the realised grade with the same frozen votes except News."""
    if not score:
        return None
    actual, votes = score["actual"], prediction["votes"]
    matched = [name for name, vote in zip(EXPERTS, votes) if vote == actual]
    verdict = (f"Votes matching the result · {', '.join(matched)}." if matched
               else "None of the active rules called the observed direction.")
    if votes[2] is None:
        return "News skipped this decision and received no error penalty. " + verdict
    alt = sign(combine(tuple(map(D, prediction["weights"][:2])), votes[:2]),
               D(prediction["config"]["cutoff"]))
    with_news, without_news = D(score["loss"]), D(abs(alt - actual)) / 2
    if with_news == without_news:
        effect = f"No. News did not change the loss of {with_news:g}."
    else:
        change = "Yes. News lowered" if with_news < without_news else "No. News increased"
        effect = f"{change} the loss from {without_news:g} to {with_news:g}."
    call = prediction["call"]
    comparison = (f"The model predicted {direction(call)} with or without News." if alt == call
                  else f"Adding News changed the prediction from {direction(alt)} to {direction(call)}.")
    return f"{effect} {comparison} {verdict}"


def grade(prediction, base, target, weights, now):
    change = D(target["value"]) - D(base["value"])
    actual = sign(change, D(prediction["config"]["band_pp"]))
    losses, after = learn(weights, prediction["votes"], actual)
    return dict(checked=now.isoformat(), actual=actual, change_pp=change,
                correct=prediction["call"] == actual,
                loss=D(abs(prediction["call"] - actual)) / 2,
                equal_loss=D(abs(prediction["equal_call"] - actual)) / 2,
                losses=losses, before=weights, after=after, base=base, result=target)


def _control_calls(prediction, pair_weights):
    """Freeze the extra controls without changing the main forecast or its weights."""
    pair = prediction["votes"][:2]
    threshold = D(prediction["config"]["cutoff"])
    return dict(version=CONTROL_VERSION, pair_weights=list(map(str, pair_weights)),
                no_news=sign(combine(pair_weights, pair), threshold),
                equal_no_news=sign(combine(PAIR_INITIAL, pair), threshold),
                business=pair[0], stable=0)


def paired_controls(calls, scores):
    """Replay one company's two-expert learner on its own feedback clock.

    A score becomes knowable when checked, even if its target quarter ended much
    earlier. In a shared check, scoring precedes issue. Retain stored controls
    for new calls and reconstruct only those absent from older ledgers.
    """
    if any(score["checked"] <= calls[key]["issued"] for key, score in scores.items()):
        raise ValueError("Every result must follow its forecast.")
    updates = iter(sorted(scores.items(), key=lambda item: item[1]["checked"]))
    next_update = next(updates, None)
    weights = PAIR_INITIAL
    rows = {}
    for target, prediction in sorted(calls.items(), key=lambda item: item[1]["issued"]):
        while next_update and next_update[1]["checked"] <= prediction["issued"]:
            key, score = next_update
            _, weights = learn(weights, calls[key]["votes"][:2], score["actual"])
            next_update = next(updates, None)
        controls = prediction.get("controls") or _control_calls(prediction, weights)
        rows[target] = controls
    return rows


def context_forecast(prediction, calls, scores):
    """Freeze an experimental reweighting alongside the original decision.

    Called only at issue. Scores are in the ledger's update order, including
    ties when several filings were checked together before this new decision.
    """
    group = ("unavailable" if not prediction["news_summary"]["reviewed"] else
             "event" if prediction["screen"]["vote"] in (-1, 1) else "other")
    local, n = INITIAL, 0
    for target, score in scores.items():
        past = calls[target]
        saved = past.get("context_trial", {})
        if (group == "unavailable" or saved.get("version") != CONTEXT_VERSION
                or saved.get("group") != group or past["symbol"] != prediction["symbol"]
                or score["checked"] > prediction["issued"]):
            continue
        # Unanimity or a lone expert reveals no difference in their errors.
        if len({v for v in past["votes"] if v is not None}) < 2:
            continue
        _, local = learn(local, past["votes"], score["actual"])
        n += 1
    mix = D(n) / (n + CONTEXT_PRIOR)
    original = tuple(map(D, prediction["weights"]))
    weights = [w + mix * (u - w) for w, u in zip(original, local)]
    strength = combine(weights, prediction["votes"])
    return dict(version=CONTEXT_VERSION, group=group, n=n, prior=CONTEXT_PRIOR, mix=mix,
                local_weights=local, weights=weights, strength=strength,
                call=sign(strength, D(prediction["config"]["cutoff"])))


def context_summary(rows):
    """Compare only pairs actually saved together. Rows may span several issuers."""
    pairs = [(p, score) for p, score in rows
             if p.get("context_trial", {}).get("version") == CONTEXT_VERSION]
    graded = [(p, score) for p, score in pairs if score is not None]
    n = len(graded)
    losses = [D(abs(p["context_trial"]["call"] - s["actual"])) / 2 for p, s in graded]
    base = [D(s["loss"]) for _, s in graded]
    return dict(saved=len(pairs), graded=n, pending=len(pairs)-n,
                unavailable=sum(p["context_trial"]["group"] == "unavailable" for p, _ in pairs),
                informed=sum(p["context_trial"]["n"] > 0 for p, _ in graded),
                changed=sum(p["call"] != p["context_trial"]["call"] for p, _ in graded),
                hits=losses.count(0), original_hits=base.count(0),
                loss=sum(losses) / n if n else None, original_loss=sum(base) / n if n else None,
                difference=(sum(losses) - sum(base)) / n if n else None)


def screen_comparison(calls, scores):
    """Compare only calls with a screened prediction saved before the outcome."""
    matched = [k for k in scores if "screen" in calls[k]]
    n = len(matched)
    losses = [D(abs(calls[k]["screen"]["call"] - scores[k]["actual"])) / 2 for k in matched]
    original = [D(scores[k]["loss"]) for k in matched]
    return dict(graded=n, saved=sum("screen" in p for p in calls.values()),
                changed=sum(calls[k]["screen"]["call"] != calls[k]["call"] for k in matched),
                abstained=sum(calls[k]["screen"]["vote"] is None for k in matched),
                hits=losses.count(0), loss=sum(losses) / n if n else None,
                original_loss=sum(original) / n if n else None,
                difference=(sum(losses) - sum(original)) / n if n else None)


def comparison(calls, scores, controls):
    """Compare predictions on identical graded targets, including market abstentions."""
    n = len(scores)
    totals = {key: dict(hits=0, loss=D(0), disagreements=0) for key in METHODS}
    for target, score in scores.items():
        p = calls[target]
        predictions = dict(controls[target], adaptive=p["call"], equal=p["equal_call"])
        for name, stats in totals.items():
            call = predictions[name]
            stats["hits"] += call == score["actual"]
            stats["loss"] += D(abs(call - score["actual"])) / 2
            stats["disagreements"] += call != p["call"]
    for stats in totals.values():
        stats["loss"] = stats["loss"] / n if n else None
    paired = [s for s in scores.values() if "speed" in s]
    rates = None
    if paired:
        rates = dict(count=len(paired), fixed=sum(D(s["loss"]) for s in paired) / len(paired),
                     variable=sum(D(s["speed"]["loss"]) for s in paired) / len(paired))
    return dict(methods=totals, graded=n, screen=screen_comparison(calls, scores),
                speed=rates,
                context=context_summary((p, scores.get(t)) for t, p in calls.items()),
                news_active=sum(calls[t]["votes"][2] is not None for t in scores),
                reconstructed=sum("controls" not in p for p in calls.values()))


SCHEMA = """
CREATE TABLE IF NOT EXISTS config (id INTEGER PRIMARY KEY, spec TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS observations (
    symbol TEXT, period TEXT, payload TEXT NOT NULL, PRIMARY KEY(symbol,period));
CREATE TABLE IF NOT EXISTS calls (
    symbol TEXT, target TEXT, payload TEXT NOT NULL, PRIMARY KEY(symbol,target));
CREATE TABLE IF NOT EXISTS scores (
    symbol TEXT, target TEXT, payload TEXT NOT NULL, PRIMARY KEY(symbol,target));
"""


def _records(conn, table, symbol):
    column = "period" if table == "observations" else "target"
    order = "rowid" if table == "scores" else column
    return {k: json.loads(v) for k, v in conn.execute(
        f"SELECT {column}, payload FROM {table} WHERE symbol=? ORDER BY {order}", (symbol,))}


def _append(conn, table, symbol, period, payload):
    conn.execute(f"INSERT INTO {table} VALUES (?,?,?)", (symbol, period, encode(payload)))


def _refresh(conn, symbol, now, view):
    facts = _records(conn, "observations", symbol)
    calls = _records(conn, "calls", symbol)
    scores = _records(conn, "scores", symbol)
    if any(t > now.isoformat() for t in [*(f["issued"] for f in calls.values()),
                                        *(s["checked"] for s in scores.values())]):
        raise ValueError("Clock predates a recorded decision.")
    # More than one delayed outcome can arrive at exactly the same check.
    # The insertion order is the order of learning, even for older targets.
    latest = next(reversed(scores.values()), None)
    weights = tuple(map(D, latest["after"])) if latest else INITIAL
    rate_state = next((s["speed"] for s in reversed(scores.values()) if "speed" in s), None)
    for period, prediction in calls.items():
        if period in scores or period not in facts or prediction["base"] not in facts:
            continue
        base, target = facts[prediction["base"]], facts[period]
        if base["isin"] and target["isin"] and base["isin"] != target["isin"]:
            raise ValueError("Company identifier changed. Check the filings.")
        score = grade(prediction, base, target, weights, now)
        if "speed" in prediction:
            trial = prediction["speed"]
            rate_state = speed.settle(trial, score["actual"], D(2), score["losses"], SHARE,
                                      current=rate_state)
            rate_state["loss"] = D(abs(trial["call"] - score["actual"])) / 2
            score["speed"] = rate_state
        _append(conn, "scores", symbol, period, score)
        scores[period] = json.loads(encode(score))
        weights = score["after"]
    note = new_target = None
    if view:
        prediction, note = propose(view, weights, now)
        if prediction:
            period = prediction["target"]
            if period in calls:
                note = "Original forecast preserved."
            elif period in facts or (calls and period <= max(calls)) or (facts and period <= max(facts)):
                note = "This review is behind the recorded evidence."
            else:
                new_target = period
                calls[period] = json.loads(encode(prediction))
                note = "New forecast saved on this device."
    controls = paired_controls(calls, scores)
    if new_target:
        candidate = speed.issue(calls[new_target]["votes"], weights, RATE, rate_state)
        candidate["call"] = sign(candidate["prediction"], CUTOFF)
        calls[new_target]["speed"] = json.loads(encode(candidate))
        calls[new_target]["controls"] = controls[new_target]
        trial = context_forecast(calls[new_target], calls, scores)
        calls[new_target]["context_trial"] = json.loads(encode(trial))
        _append(conn, "calls", symbol, new_target, calls[new_target])
    history = [dict(p, controls=controls[t], reconstructed="controls" not in p,
                    explanation=explain(p, facts.get(p["base"])),
                    outcome_review=outcome_review(p, scores.get(t)),
                    score=scores.get(t), has_base=p["base"] in facts,
                    reference=facts.get(p["base"]),
                    has_result=t in facts) for t, p in reversed(list(calls.items()))]
    n = len(scores)
    return dict(symbol=symbol, weights=weights, history=history, note=note,
                comparison=comparison(calls, scores, controls),
                pending=len(history) - n, graded=n, hits=sum(s["correct"] for s in scores.values()),
                loss=sum(D(s["loss"]) for s in scores.values()) / n if n else None,
                equal_loss=sum(D(s["equal_loss"]) for s in scores.values()) / n if n else None)


def advance(db, now, results=(), view=None):
    """One transaction. Freeze each eligible observation once, settle, then issue."""
    if now.tzinfo is None:
        raise ValueError("The feedback clock needs a time zone.")
    now = now.astimezone(IST)
    if db != ":memory:":
        Path(db).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db, timeout=10)) as conn, conn:
        conn.executescript(SCHEMA)
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("INSERT OR IGNORE INTO config VALUES(1,?)", (encode(CONFIG),))
        if conn.execute("SELECT spec FROM config WHERE id=1").fetchone()[0] != encode(CONFIG):
            raise ValueError("Use a separate database for a changed model.")
        symbols = {r[0] for r in conn.execute("SELECT DISTINCT symbol FROM calls")}
        if view and (not view.financials or view.financials.bank is None):
            symbols.add(view.symbol)
        for row in sorted(results, key=lambda r: (r.eligible, r.symbol, r.period)):
            if row.symbol not in symbols or date.fromisoformat(row.eligible) > last_cutoff(now):
                continue
            if row.period >= row.eligible or not row.value.is_finite():
                raise ValueError("Invalid result date or margin.")
            saved = conn.execute("SELECT payload FROM observations WHERE symbol=? AND period=?",
                                 (row.symbol, row.period)).fetchone()
            if saved:
                previous = json.loads(saved[0])
                if previous["eligible"] == row.eligible and D(previous["value"]) != row.value:
                    raise ValueError("Conflicting values for the same release.")
                continue
            _append(conn, "observations", row.symbol, row.period,
                    dict(**asdict(row), captured=now.isoformat()))
        # Include descriptive bank reviews in the response without importing their outcomes.
        if view:
            symbols.add(view.symbol)
        return {symbol: _refresh(conn, symbol, now, view if view and symbol == view.symbol else None)
                for symbol in sorted(symbols)}
