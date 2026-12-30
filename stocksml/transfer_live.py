"""Save the shared model independently of the original four-quarter watches."""

from collections import defaultdict
from contextlib import closing
from dataclasses import asdict
import csv
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3

from . import amounts, eps, sectors, transfer
from .data import shift_quarter
from .learn import IST, last_cutoff
from .ledger import encode


SCHEMA = """
CREATE TABLE IF NOT EXISTS shared_groups (
    symbol TEXT PRIMARY KEY, sector TEXT NOT NULL, captured TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS shared_events (
    name TEXT, symbol TEXT, period TEXT, kind TEXT, payload TEXT NOT NULL,
    PRIMARY KEY(name,symbol,period,kind));
"""


def archive(spec, cutoff):
    """Use only the reviewed first-release register, never a current review table."""
    result = {}
    for symbol in sectors.SECTORS:
        if spec == eps.EPS:
            rows = eps.read(eps.SEED, symbol, cutoff)
        else:
            rows = amounts.observations(spec, symbol, amounts.archives(cutoff, symbol=symbol))
        result[symbol] = {row.period: asdict(row) for row in rows}
    return result


def comparisons(name):
    with Path(__file__).with_name("peer-comparisons.csv").open(encoding="utf8", newline="") as f:
        return [dict(symbol=r["symbol"], sector=r["sector"], quarter_end=r["quarter_end"],
                     eligible_on=r["eligible_on"], source=r["source"], previous=r["previous_"+name],
                     value=r[name]) for r in csv.DictReader(f)]


def _advance(conn, spec, entries, now, groups, revisions):
    cutoff = last_cutoff(now)
    stamp = now.isoformat()
    pool = archive(spec, cutoff)
    extra = comparisons(spec.name)
    watches = dict(conn.execute("SELECT symbol,minimum FROM numeric_watch WHERE name=?", (spec.name,)))
    active = {sym for sym, data in entries.items() if sym in watches and not data.get("failed")}
    for symbol in set(watches) - active:
        pool.pop(symbol, None)
    # For watched companies the immutable records are authoritative. Earlier
    # archived quarters may fill the peer pool only for unwatched companies.
    for symbol in active:
        pool[symbol] = {}
    for symbol, period, payload in conn.execute(
            "SELECT symbol,period,payload FROM numeric_events WHERE name=? AND kind='fact'", (spec.name,)):
        if symbol in active:
            row = json.loads(payload)
            if row["captured"] <= stamp and row["eligible"] <= cutoff.isoformat():
                pool[symbol][period] = row
    calls, scores = {}, {}
    for symbol, target, kind, raw in conn.execute(
            "SELECT symbol,period,kind,payload FROM shared_events WHERE name=? ORDER BY period,symbol", (spec.name,)):
        if symbol not in active:
            continue
        payload = json.loads(raw)
        if payload["captured"] > stamp:
            raise ValueError("Shared forecast clock predates recorded evidence.")
        (scores if kind == "score" else calls)[symbol, target] = payload

    def save(symbol, target, kind, record):
        payload = encode(dict(record, captured=stamp))
        conn.execute("INSERT INTO shared_events VALUES (?,?,?,?,?)", (spec.name, symbol, target, kind, payload))
        return json.loads(payload)

    # Resolve every eligible outcome before issuing any forecasts, regardless of symbol order.
    for symbol, target in sorted(calls.keys() - scores.keys()):
        fact = pool[symbol].get(target)
        if fact:
            result = transfer.settle(calls[symbol, target], fact)
            scores[symbol, target] = save(symbol, target, "score", result)

    histories = defaultdict(list)
    for key, call in calls.items():
        histories[key[0]].append(dict(call, score=scores.get(key)))
    results = {}
    for symbol in sorted(active):
        history = histories[symbol]
        latest = entries[symbol]["latest"]
        reason = ""
        if not latest or latest["period"] < watches[symbol]:
            reason = "An eligible filing for the latest reported quarter is required."
        elif any(not transfer.comparable(latest, fact) for end, fact in pool[symbol].items()
                 if shift_quarter(latest["period"], -3) <= end <= latest["period"]):
            reason = "The issuer or unit changed. Check the reporting basis."
        else:
            base = latest["period"]
            target = shift_quarter(base, 1)
            if target <= now.date().isoformat():
                reason = "The next quarter has already ended. Waiting for a newer filing."
            elif (symbol, target) not in calls:
                call = transfer.issue(symbol, base, pool, groups, scores.values(), cutoff.isoformat(), extra,
                                      revenue=spec == amounts.REVENUE)
                if call:
                    saved = save(symbol, target, "call", call)
                    history.append(dict(saved, score=None))
                else:
                    reason = "No comparable changes are available from this company or other issuers yet."
        history.sort(key=lambda row: row["target"], reverse=True)
        if history and history[0]["score"] is None and not reason:
            reason = "Waiting for the first eligible result for the saved prediction."
        graded = [row["score"] for row in history if row["score"] and "absolute" in row["score"]]
        n = len(graded)
        results[symbol] = dict(history=history, note=reason, graded=n,
                               mae=sum(D(s["absolute"]) for s in graded)/n if n else None,
                               last_mae=sum(D(s["baseline"]) for s in graded)/n if n else None)
        # Revised statements can illustrate a first estimate during a hold.
        # Use an isolated pool. No fact, call, outcome or learned state is written.
        revised = revisions.get(symbol)
        if (revised and not history and not latest and revised.period == watches[symbol]
                and revised.eligible <= cutoff.isoformat() and revised.symbol == symbol
                and shift_quarter(revised.period, 1) > now.date().isoformat()):
            preview_pool = {**pool, symbol: {revised.period: asdict(revised)}}
            results[symbol]["preview"] = transfer.issue(symbol, revised.period, preview_pool, groups,
                                                         scores.values(), cutoff.isoformat(), extra,
                                                         revenue=spec == amounts.REVENUE)
    return results


def advance(db, now, forecasts, specs, issuers, revisions):
    if not any(forecasts.values()):
        return {}
    now = now.astimezone(IST)
    snapshots = {}
    with closing(sqlite3.connect(db, timeout=10)) as conn, conn:
        conn.executescript(SCHEMA)
        conn.execute("BEGIN IMMEDIATE")
        for symbol, issuer in issuers.items():
            sector = transfer.classify(symbol, issuer)
            if sector:
                conn.execute("INSERT INTO shared_groups VALUES (?,?,?) ON CONFLICT(symbol) DO UPDATE "
                             "SET sector=excluded.sector,captured=excluded.captured "
                             "WHERE shared_groups.sector<>excluded.sector AND shared_groups.captured<=excluded.captured",
                             (symbol, sector, now.isoformat()))
        groups = dict(conn.execute("SELECT symbol,sector FROM shared_groups WHERE captured<=?", (now.isoformat(),)))
        groups.update(sectors.SECTORS)
        for entries in forecasts.values():
            for symbol in entries:
                groups.setdefault(symbol, transfer.classify(symbol))
        for key, spec in specs.items():
            if forecasts[key]:
                current = {symbol: row for (field, symbol), row in revisions.items() if field == key}
                snapshots[key] = _advance(conn, spec, forecasts[key], now, groups, current)
    return snapshots
