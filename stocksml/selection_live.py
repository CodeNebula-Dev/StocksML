"""Prospective, append-only selection alongside the existing forecast ledgers."""

from collections import defaultdict
from contextlib import closing
from decimal import Decimal as D
import json
import sqlite3

from . import selection, selection_study, transfer
from .learn import IST, last_cutoff
from .ledger import encode

SCHEMA = """
CREATE TABLE IF NOT EXISTS selector_events (
    version TEXT, name TEXT, symbol TEXT, period TEXT, kind TEXT, payload TEXT NOT NULL,
    PRIMARY KEY(version,name,symbol,period,kind));
"""


def _models(shared, numeric):
    models = dict(last=shared["last"], shared=shared["prediction"])
    full = next((c for c in numeric["history"] if c["target"] == shared["target"]), None)
    if full is None:
        return models if shared["quarters"] < 4 else None
    if (full["score"] or full["base"] != shared["base"] or not transfer.comparable(shared, full)
            or D(full["experts"][0]) != D(shared["last"]) or "patterns" not in full or "speed" not in full):
        return None
    models.update(fixed=full["prediction"], variable=full["speed"]["prediction"],
                  combined=full["patterns"]["trial"]["prediction"])
    if numeric["target"] == "revenue":
        if "trend" not in full:
            return None
        models["drift"] = full["trend"]
    return models


def _advance(conn, name, entries, shared, now):
    stamp = now.isoformat()
    cutoff = last_cutoff(now).isoformat()
    calls, scores = {}, {}
    for symbol, target, kind, raw in conn.execute(
            "SELECT symbol,period,kind,payload FROM selector_events WHERE version=? AND name=?",
            (selection.VERSION, name)):
        row = json.loads(raw)
        if row["captured"] > stamp:
            raise ValueError("Selector clock predates recorded evidence.")
        (calls if kind == "call" else scores)[symbol, target] = row

    def save(record, kind):
        payload = encode(dict(record, captured=stamp))
        conn.execute("INSERT INTO selector_events VALUES (?,?,?,?,?,?)",
                     (selection.VERSION, name, record["symbol"], record["target"], kind, payload))
        return json.loads(payload)

    # Shared outcomes are already matched to the immutable first filing and issuer.
    # Filter by capture as well as eligibility. A revision-only preview has no history.
    sources = {(s, c["target"]): c for s, data in shared.items() for c in data["history"]
               if c["captured"] <= stamp and s in entries and not entries[s].get("failed")}
    for key in sorted(calls.keys() - scores.keys()):
        result = sources.get(key, {}).get("score")
        if result and result["eligible"] <= cutoff and result["captured"] <= stamp:
            scores[key] = save(selection.settle(calls[key], result), "score")

    # All companies' completed grades are available before the first new selection.
    for key, source in sorted(sources.items()):
        symbol, target = key
        if (key in calls or source["score"] or target <= now.date().isoformat()
                or source["base"] != (entries[symbol].get("latest") or {}).get("period")):
            continue
        models = _models(source, entries[symbol])
        if not models:
            continue
        seed = selection_study.archive()[name, len(models) == 2]
        history = [r["score"] for r in seed] + list(scores.values())
        # Restrict to the original issue snapshot even when installing on an open call.
        facts = {end: json.loads(raw) for end, raw in conn.execute(
            "SELECT period,payload FROM numeric_events WHERE name=? AND symbol=? AND kind='fact' "
            "AND period<=? ORDER BY period DESC LIMIT 4", (name, symbol, source["base"]))}
        available = {end: fact for end, fact in facts.items() if fact["captured"] <= source["captured"]}
        recent = selection.recent_values(available, source["base"], source["cutoff"])
        call = selection.issue(name, symbol, source["base"], source, models, history, cutoff,
                               recent=recent or None)
        calls[key] = save(dict(call, source=source["source"], shared_captured=source["captured"]), "call")

    histories = defaultdict(list)
    for key in sorted(calls, reverse=True):
        histories[key[0]].append(dict(calls[key], score=scores.get(key)))
    snapshots = {}
    for symbol, history in histories.items():
        if symbol not in shared:
            continue
        graded = [r["score"] for r in history if r["score"] and "absolute" in r["score"]]
        intervals = [s["interval"] for s in graded if s["interval"]]
        calibrated = [s["calibrated"] for s in graded if s.get("calibrated")
                      and s["calibrated"]["version"] == selection.CALIBRATION]
        final = [s["unified"] for s in graded if s.get("unified", {}).get("version") == selection.UNIFIED]
        ranges = [s["interval"] for s in final if s["interval"]]
        n = len(graded)
        snapshots[symbol] = dict(history=history, graded=n, ranges=len(intervals),
                                 unified=dict(graded=len(final), ranges=len(ranges), hits=sum(i["hit"] for i in ranges),
                                              mae=sum(D(s["absolute"]) for s in final)/len(final) if final else None),
                                 calibrated_ranges=len(calibrated), calibrated_hits=sum(i["hit"] for i in calibrated),
                                 hits=sum(i["hit"] for i in intervals),
                                 mae=sum(D(s["absolute"]) for s in graded)/n if n else None)
    return snapshots


def advance(db, now, forecasts, specs, shared):
    if not shared:
        return {}
    with closing(sqlite3.connect(db, timeout=10)) as conn, conn:
        conn.executescript(SCHEMA)
        conn.execute("BEGIN IMMEDIATE")
        return {key: _advance(conn, specs[key].name, forecasts[key], entries, now.astimezone(IST))
                for key, entries in shared.items()}
