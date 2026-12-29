"""Coordinate local result checks, the optional results API and the personal viewer."""

import csv
from datetime import datetime, timedelta
from decimal import DecimalException
import os
from pathlib import Path
import sqlite3
from threading import Lock

from .data import shift_quarter
from .feedback import DATABASE, INBOX, advance
from .judgement import IST, lookup
from . import eps, targets
from .outcomes import ResultBatch, provider_batch, reviewed
from .trial import cohort


class Tracker:
    """Poll only registered symbols through an authorised results source."""

    def __init__(self, db=DATABASE, inbox=INBOX, *, key=None, clock=None, source=provider_batch, trial=False):
        self.db, self.inbox = db, inbox
        self.key = os.environ.get("TEJHQ_API_KEY", "").strip() if key is None else key
        self.clock = clock or (lambda: datetime.now(IST))
        self.source = source
        self.lock = Lock()
        self.due = {}
        self.errors = {}
        self.remote = {}
        self.eps_folder = Path(db).parent / "eps"
        self.remote_eps = {}
        self.eps_retries = {}
        self.state = {}
        self.followups = set()
        self.trial = trial
        self.attempted = {}
        self.started = self.clock()
        self.inbox.mkdir(parents=True, exist_ok=True)

    def status(self):
        return self.state

    def _eps(self, symbols, now, view, warnings):
        """A bad EPS file pauses this symbol only. Other targets still settle."""
        snapshot = {}
        period = eps.review_period(view, now)
        if period:
            self.eps_retries[view.symbol] = period
        symbols.update(self.eps_retries)
        for symbol in sorted(symbols):
            current = view and view.symbol == symbol
            if current and view.financials and (view.financials.financing or view.financials.bank is not None):
                self.eps_retries.pop(symbol, None)
                continue
            try:
                rows = eps.filings(symbol, now, self.eps_folder, self.remote_eps.get(symbol, ()))
                snapshot[symbol] = targets.advance(self.db, eps.EPS, symbol, now, rows,
                                                   minimum=self.eps_retries.get(symbol))
                self.eps_retries.pop(symbol, None)
            except (ValueError, OSError, DecimalException, csv.Error, sqlite3.Error):
                message = f"{symbol} · EPS check failed. Check share units, dates and conflicting results."
                warnings.append(message)
                previous = self.state.get("eps", {}).get(symbol, {})
                snapshot[symbol] = dict(previous, symbol=symbol, note=message, history=previous.get("history", []),
                                        graded=previous.get("graded", 0), failed=True)
        return snapshot

    def check(self, view=None):
        with self.lock:
            now = self.clock()
            warnings = []
            eps_symbols = set()
            try:
                # With no new view, obtain the list of tracked companies after a restart.
                eps_symbols = targets.registered(self.db, eps.EPS)
                tracked = set(self.state.get("companies", {})) | eps_symbols
                if not self.state:
                    tracked.update(advance(self.db, now))
                if view and view.financials and view.financials.bank is None:
                    tracked.add(view.symbol)
                if self.key:
                    for symbol in sorted(tracked):
                        if symbol in self.due and now < self.due[symbol]:
                            continue
                        try:
                            batch = self.source(symbol, now, self.key)
                            if isinstance(batch, ResultBatch):
                                rows = batch.margins
                                self.remote_eps[symbol] = batch.eps
                            else:
                                rows = batch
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
                warnings.append("Owner-margin check failed. Check the inbox, database and clock.")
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
            margin_failed = bool(warnings)
            eps_status = self._eps(eps_symbols, now, view, warnings)
            self.state = dict(companies={k: v for k, v in summary.items() if v["history"]}, eps=eps_status,
                              pilot=cohort(summary, now), collect_pilot=self.trial,
                              warnings=warnings + list(self.errors.values()), api=bool(self.key),
                              checked=now.isoformat(), failed=bool(warnings), margin_failed=margin_failed)
            if view:
                return self.state, summary.get(view.symbol)
            return self.state

    def review(self, symbol, reader=lookup):
        view = reader(symbol)
        status, company = self.check(view)
        return view, status, company

    def maintain(self, reader=lookup):
        """Review after a grade and optionally try open pilot slots once per evening."""
        if self.check()["margin_failed"]:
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
