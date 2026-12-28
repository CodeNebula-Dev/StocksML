"""Prospective, per-company direction calls. No retrospective forecasts or replay weights."""

from contextlib import closing
from dataclasses import asdict
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3

from .adaptive import INITIAL, RATE, SHARE
from .data import shift_quarter
from .judgement import IST, VERSION as REVIEW_VERSION, _periods, business
from .learn import last_cutoff
from .ledger import encode
from .news import selected

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "data" / "private"
DATABASE = PRIVATE / "forward.sqlite3"
INBOX = PRIVATE / "outcomes"
VERSION = "owner-direction-v1"
BAND = D("0.50")
CUTOFF = D("0.25")
EXPERTS = ("Business", "Market", "News")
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
    signals = {item.signal for item in selected(view.news.items)} if view.news else set()
    good = bool(signals & {"Potential support", "Mixed"})
    bad = bool(signals & {"Risk to check", "Mixed"})
    news = int(good) - int(bad) if good or bad else None
    return [trend, market, news]


def combine(weights, votes):
    active = [(w, v) for w, v in zip(weights, votes) if v is not None]
    if not active:
        raise ValueError("No active experts")
    return sum(w * v for w, v in active) / sum(w for w, _ in active)


def learn(weights, votes, actual):
    """Sleeping experts receive the active weighted average exponential multiplier."""
    losses = [None if v is None else D(abs(v - actual)) / 2 for v in votes]
    factors = [None if loss is None else (-RATE * loss).exp() for loss in losses]
    average = combine(weights, factors)
    posterior = [w if factor is None else w * factor / average
                 for w, factor in zip(weights, factors)]
    return losses, [(1 - SHARE) * p + SHARE / len(weights) for p in posterior]


def propose(view, weights, now):
    label, _ = business(view)
    data = view.financials
    if not data or label in {"Limited history", "Insufficient evidence", "Stale financials"}:
        return None, "Need usable current and year-ago financials."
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
    return dict(symbol=view.symbol, base=base, target=target, issued=now.isoformat(),
                observed=view.observed.isoformat(), assessment=label, config=CONFIG,
                votes=votes, weights=weights, strength=strength, call=call,
                equal_call=sign(combine(INITIAL, votes), CUTOFF)), None


def grade(prediction, base, target, weights, now):
    change = D(target["value"]) - D(base["value"])
    actual = sign(change, D(prediction["config"]["band_pp"]))
    losses, after = learn(weights, prediction["votes"], actual)
    return dict(checked=now.isoformat(), actual=actual, change_pp=change,
                correct=prediction["call"] == actual,
                loss=D(abs(prediction["call"] - actual)) / 2,
                equal_loss=D(abs(prediction["equal_call"] - actual)) / 2,
                losses=losses, before=weights, after=after, base=base, result=target)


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
    return {k: json.loads(v) for k, v in conn.execute(
        f"SELECT {column}, payload FROM {table} WHERE symbol=? ORDER BY {column}", (symbol,))}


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
    last = conn.execute("SELECT payload FROM scores WHERE symbol=? ORDER BY rowid DESC LIMIT 1",
                        (symbol,)).fetchone()
    latest = json.loads(last[0]) if last else None
    weights = tuple(map(D, latest["after"])) if latest else INITIAL
    for period, prediction in calls.items():
        if period in scores or period not in facts or prediction["base"] not in facts:
            continue
        base, target = facts[prediction["base"]], facts[period]
        if base["isin"] and target["isin"] and base["isin"] != target["isin"]:
            raise ValueError("Company identifier changed. Check the filings.")
        score = grade(prediction, base, target, weights, now)
        _append(conn, "scores", symbol, period, score)
        scores[period] = json.loads(encode(score))
        weights = score["after"]
    note = None
    if view:
        prediction, note = propose(view, weights, now)
        if prediction:
            period = prediction["target"]
            if period in calls:
                note = "Original forecast preserved."
            elif period in facts or (calls and period <= max(calls)) or (facts and period <= max(facts)):
                note = "This review is behind the recorded evidence."
            else:
                _append(conn, "calls", symbol, period, prediction)
                calls[period] = json.loads(encode(prediction))
                note = "New forecast saved on this device."
    history = [dict(**p, score=scores.get(t), has_base=p["base"] in facts,
                    has_result=t in facts) for t, p in reversed(list(calls.items()))]
    n = len(scores)
    return dict(symbol=symbol, weights=weights, history=history, note=note,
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
        if view:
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
        return {symbol: _refresh(conn, symbol, now, view if view and symbol == view.symbol else None)
                for symbol in sorted(symbols)}
