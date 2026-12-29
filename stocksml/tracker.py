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
from . import amounts, eps, targets
from .learn import last_cutoff
from .outcomes import ResultBatch, provider_batch, reviewed
from .trial import cohort


NUMERICAL = {"eps": eps.EPS, "revenue": amounts.REVENUE, "owner_profit": amounts.PROFIT}
LABELS = {"eps": "EPS", "revenue": "Revenue", "owner_profit": "Net profit"}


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
        self.remote_results = {}
        self.retries = {key: {} for key in NUMERICAL}
        self.state = {}
        self.followups = set()
        self.trial = trial
        self.attempted = {}
        self.started = self.clock()
        self.inbox.mkdir(parents=True, exist_ok=True)

    def status(self):
        return self.state

    def _forecasts(self, watches, now, view, warnings):
        """One transaction per company and numerical target. Separate from margin scores."""
        snapshot = {key: {} for key in NUMERICAL}
        period = eps.review_period(view, now)
        statements = None
        if period or any(watches.values()) or any(self.retries.values()):
            try:
                statements = amounts.archives(last_cutoff(now), self.inbox)
            except (ValueError, OSError, DecimalException, csv.Error):
                warnings.append("Check quarterly amounts and the reviewed outcomes inbox.")
        for key, spec in NUMERICAL.items():
            retries = self.retries[key]
            if period:
                retries[view.symbol] = period
            for symbol in sorted(watches[key] | retries.keys()):
                if (view and view.symbol == symbol and view.financials
                        and (view.financials.financing or view.financials.bank is not None)):
                    retries.pop(symbol, None)
                    continue
                try:
                    remote = getattr(self.remote_results.get(symbol), key, ())
                    if key == "eps":
                        rows = eps.filings(symbol, now, self.eps_folder, remote)
                    elif statements is not None:
                        rows = amounts.observations(spec, symbol, statements, remote)
                    else:
                        raise ValueError("Invalid statements")
                    result = targets.advance(self.db, spec, symbol, now, rows, minimum=retries.get(symbol))
                    if result["missing"] and not result["pending"]:
                        if not self.key:
                            result["note"] += " No results key is configured. The public review uses a separate source."
                        elif symbol in self.errors and symbol not in self.remote_results:
                            result["note"] += " The online results request failed. The dashboard will retry."
                        else:
                            result["note"] += " The results feed did not supply all required comparable quarters."
                    snapshot[key][symbol] = result
                    retries.pop(symbol, None)
                except (ValueError, OSError, DecimalException, csv.Error, sqlite3.Error):
                    message = f"{symbol} · {LABELS[key]} check failed. Check units, dates and conflicting results."
                    warnings.append(message)
                    prior = self.state.get(key, {}).get(symbol, {})
                    snapshot[key][symbol] = dict(prior, symbol=symbol, note=message, history=prior.get("history", []),
                                                 graded=prior.get("graded", 0), failed=True)
        return snapshot

    def check(self, view=None):
        with self.lock:
            now = self.clock()
            warnings = []
            watches = {key: set() for key in NUMERICAL}
            try:
                # With no new view, obtain the list of tracked companies after a restart.
                watches = {key: targets.registered(self.db, spec) for key, spec in NUMERICAL.items()}
                tracked = set(self.state.get("companies", {})).union(*watches.values())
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
                                self.remote_results[symbol] = batch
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
            forecasts = self._forecasts(watches, now, view, warnings)
            self.state = dict(companies={k: v for k, v in summary.items() if v["history"]}, **forecasts,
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
