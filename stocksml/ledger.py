"""Local replay ledger. Keep earlier inputs and decisions immutable across runs."""

import json
import sqlite3
from contextlib import closing
from decimal import Context, localcontext
from pathlib import Path

from .adaptive import CAP, HIGH, LOW, RATE, SHARE, VERSION, metrics, replay
from .data import FILINGS, ordered_versions, read_filings, version_key


def encode(record):
    return json.dumps(record, sort_keys=True, default=str, ensure_ascii=False, allow_nan=False)


def event_key(event):
    return event["symbol"], event["target"], event["kind"]


def _store(conn, kind, key, value):
    conn.execute("INSERT INTO records VALUES (?, ?, ?, ?, ?)", (kind, *key, encode(value)))


def _history(conn, name):
    return {(a, b, c): payload for a, b, c, payload in conn.execute(
        "SELECT symbol, period, version, payload FROM records WHERE category = ?", (name,))}


def _advance(conn, incoming, day):
    conn.execute("""CREATE TABLE IF NOT EXISTS records (
        category TEXT, symbol TEXT, period TEXT, version TEXT, payload TEXT NOT NULL,
        PRIMARY KEY (category, symbol, period, version))""")
    conn.execute("CREATE TABLE IF NOT EXISTS runs (cutoff TEXT PRIMARY KEY, config TEXT NOT NULL)")
    prior = conn.execute("SELECT cutoff, config FROM runs ORDER BY cutoff DESC LIMIT 1").fetchone()
    config = {"version": VERSION, "low_pp": LOW, "high_pp": HIGH, "cap_pp": CAP,
              "learning_rate": RATE, "uniform_share": SHARE}
    if prior and (day < prior[0] or encode(config) != prior[1]):
        raise ValueError("Earlier cutoff or changed model. Use a fresh ledger for a separate replay.")

    saved = _history(conn, "filing")
    rows = ordered_versions([json.loads(r) for r in saved.values()] + incoming)
    for row in rows:
        key = version_key(row)
        if key not in saved:
            if prior and row["eligible_on"] <= prior[0]:
                raise ValueError(f"Backdated import {key}. Replay in a fresh ledger.")
            _store(conn, "filing", key, row)

    # Rebuild small histories from dated inputs. Compare rather than overwrite.
    events = replay(rows)
    existing = _history(conn, "event")
    for event in events:
        key = event_key(event)
        original = existing.pop(key, None)
        if original is None:
            if prior and event["date"] <= prior[0]:
                raise ValueError(f"Missing historical event {key}")
            _store(conn, "event", key, event)
        elif original != encode(event):
            raise ValueError(f"Cannot rewrite a frozen event {key}")
    if existing:
        raise ValueError("Replay lost a previously stored event.")
    if not prior or day != prior[0]:
        conn.execute("INSERT INTO runs VALUES (?, ?)", (day, encode(config)))
    summaries = {s: metrics([e for e in events if e["symbol"] == s])
                 for s in sorted({r["symbol"] for r in rows})}
    return {"cutoff": day, "config": config, "filings": rows, "events": events,
            "metrics": summaries, "pooled": metrics(events)}


def run(cutoff, paths=(FILINGS,), db=None, *, through_latest=False):
    """Import the eligible subset, validate, replay, then commit the whole run."""
    incoming = [row for path in paths for row in read_filings(path, cutoff)]
    if through_latest and not incoming:
        return None
    day = max(r["eligible_on"] for r in incoming) if through_latest else cutoff.isoformat()
    if db is not None:
        Path(db).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db if db is not None else ":memory:")) as conn:
        with conn, localcontext(Context(prec=28)):
            conn.execute("BEGIN IMMEDIATE")
            return _advance(conn, incoming, day)
