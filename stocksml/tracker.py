"""Coordinate local result checks, the optional results API and the personal viewer."""

import csv
from datetime import datetime, timedelta
from decimal import DecimalException
import os
import sqlite3
from threading import Lock

from .data import shift_quarter
from .feedback import DATABASE, INBOX, advance
from .judgement import IST, lookup
from .outcomes import provider, reviewed
from .trial import cohort


class Tracker:
    """Poll only registered symbols through an authorised results source."""

    def __init__(self, db=DATABASE, inbox=INBOX, *, key=None, clock=None, source=provider, trial=False):
        self.db, self.inbox = db, inbox
        self.key = os.environ.get("TEJHQ_API_KEY", "").strip() if key is None else key
        self.clock = clock or (lambda: datetime.now(IST))
        self.source = source
        self.lock = Lock()
        self.due = {}
        self.errors = {}
        self.remote = {}
        self.state = {}
        self.followups = set()
        self.trial = trial
        self.attempted = {}
        self.started = self.clock()
        self.inbox.mkdir(parents=True, exist_ok=True)

    def status(self):
        return self.state

    def check(self, view=None):
        with self.lock:
            now = self.clock()
            warnings = []
            try:
                # With no new view, obtain the list of tracked companies after a restart.
                tracked = set(self.state.get("companies", {}))
                if not self.state:
                    tracked.update(advance(self.db, now))
                if view and view.financials and view.financials.bank is None:
                    tracked.add(view.symbol)
                if self.key:
                    for symbol in sorted(tracked):
                        if symbol in self.due and now < self.due[symbol]:
                            continue
                        try:
                            rows = self.source(symbol, now, self.key)
                            self.remote[symbol] = rows
                            self.errors.pop(symbol, None)
                            if not rows:
                                self.errors[symbol] = f"{symbol} · No eligible original owner result returned."
                            self.due[symbol] = now + timedelta(hours=6)
                        except (ValueError, OSError, DecimalException, RecursionError):
                            self.errors[symbol] = f"{symbol} · Results connection failed. Retrying in 15 minutes."
                            self.due[symbol] = now + timedelta(minutes=15)
                now = self.clock()
                rows = reviewed(self.inbox, now)
                for symbol in tracked:
                    rows.extend(self.remote.get(symbol, ()))
                summary = advance(self.db, now, rows, view)
            except (ValueError, OSError, DecimalException, csv.Error, sqlite3.Error) as exc:
                # Keep the last successful snapshot. Never report a failed write as saved.
                summaries = self.state.get("companies", {})
                summary = {k: dict(v, note=None) for k, v in summaries.items()}
                warnings.append("Check failed. No new decision saved. Check the inbox, database and clock.")
                print("Feedback check failed ·", type(exc).__name__, str(exc)[:240], flush=True)
            for symbol, item in summary.items():
                if not item["history"]:
                    continue
                prediction = item["history"][0]
                score = prediction["score"]
                if (score and datetime.fromisoformat(score["checked"]) >= self.started
                        and shift_quarter(prediction["target"], 1) > now.astimezone(IST).date().isoformat()
                        and symbol != getattr(view, "symbol", None)
                        and item["graded"] > self.state.get("companies", {}).get(symbol, {}).get("graded", 0)):
                    self.followups.add(symbol)
                if not score:
                    self.followups.discard(symbol)
            self.state = dict(companies={k: v for k, v in summary.items() if v["history"]},
                              pilot=cohort(summary, now), collect_pilot=self.trial,
                              warnings=warnings + list(self.errors.values()), api=bool(self.key),
                              checked=now.isoformat(), failed=bool(warnings))
            if view:
                return self.state, summary.get(view.symbol)
            return self.state

    def review(self, symbol, reader=lookup):
        view = reader(symbol)
        status, company = self.check(view)
        return view, status, company

    def maintain(self, reader=lookup):
        """Review after a grade and optionally try open pilot slots once per evening."""
        if self.check()["failed"]:
            return self.state
        with self.lock:
            symbols, self.followups = self.followups, set()
            now = self.clock().astimezone(IST)
            if self.trial and now.hour >= 18:
                for slot in self.state["pilot"]["rows"]:
                    symbol = slot["symbol"]
                    if slot["status"] == "Open" and self.attempted.get(symbol) != now.date():
                        symbols.add(symbol)
                        self.attempted[symbol] = now.date()
        for symbol in sorted(symbols):
            self.review(symbol, reader)
        return self.state

    def poll(self, stop):
        while not stop.wait(30):
            self.maintain()
