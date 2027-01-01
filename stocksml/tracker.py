"""Coordinate local result checks, the optional results API and the personal viewer."""

import csv
from datetime import date, datetime, timedelta
from decimal import DecimalException
from pathlib import Path
import re
import sqlite3
from threading import Lock

from .data import shift_quarter
from .connect import configured, monitor_status
from .feedback import DATABASE, INBOX, advance
from .judgement import IST, lookup
from .market import nse_symbol
from . import amounts, eps, events, selection_live, targets, transfer_live
from .learn import last_cutoff
from .outcomes import ResultBatch, local_batches, provider_batch
from .selection import CALIBRATION, REGIME, UNIFIED
from .trial import cohort


NUMERICAL = {"eps": eps.EPS, "revenue": amounts.REVENUE, "owner_profit": amounts.PROFIT}
LABELS = {"eps": "EPS", "revenue": "Revenue", "owner_profit": "Net profit"}
# The issuer's September 2026 filing separates investment income which the
# results feed includes in its operations total. Keep the narrower definition.
REVIEW_REVENUE = {"M&M": "Use reviewed operating revenue for M&M revenue and margin. "
                  "The feed's September 2026 total includes investment income. EPS and owner profit remain connected."}


def filing_period(view, now, batch):
    """An identified consolidated filing can carry a lookup during a public-table outage."""
    if not view or view.financials is not None or not batch or not batch.issuer.strip():
        return None
    if not 0 <= (now - view.observed).total_seconds() <= 600:
        return None
    if re.search(r"\b(?:bank|banking|finance|financial|insurance|nbfc)\b", batch.issuer, re.I):
        return None
    rows = [*batch.revenue, *batch.owner_profit, *batch.eps, *(row for _, row in batch.revised)]
    candidates = [(row.period, row.isin or row.basis.split("/")[0]) for row in rows
                  if row.symbol == view.symbol and row.eligible <= last_cutoff(now).isoformat()]
    ids = {isin for _, isin in candidates}
    if len(ids) != 1 or not re.fullmatch(r"IN[A-Z0-9]{9}[0-9]", next(iter(ids))):
        return None
    latest = max(period for period, _ in candidates)
    if 0 <= (now.astimezone(IST).date() - date.fromisoformat(latest)).days <= 155:
        return latest
    return None


class Tracker:
    """Poll only registered symbols through an authorised results source."""

    def __init__(self, db=DATABASE, inbox=INBOX, *, key=None, clock=None, source=provider_batch, trial=False):
        self.db, self.inbox = db, inbox
        self.key, self.key_source = configured() if key is None else (key, "Session" if key else "No key")
        self.clock = clock or (lambda: datetime.now(IST))
        self.source = source
        self.lock = Lock()
        self.due = {}
        self.errors = {}
        self.remote = {}
        self.eps_folder = Path(db).parent / "eps"
        self.remote_results = {}
        self.results_checked = {}
        self.retries = {key: {} for key in NUMERICAL}
        self.state = {}
        self.followups = set()
        self.trial = trial
        self.attempted = {}
        self.started = self.clock()
        self.inbox.mkdir(parents=True, exist_ok=True)

    def status(self):
        return self.state

    def _forecasts(self, watches, now, view, warnings, statements, conflicts):
        """One transaction per company and numerical target. Separate from margin scores."""
        snapshot = {key: {} for key in NUMERICAL}
        period = eps.review_period(view, now)
        if view and not period and view.symbol not in self.errors and view.symbol not in REVIEW_REVENUE:
            period = filing_period(view, now, self.remote_results.get(view.symbol))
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
                    if key == "revenue" and symbol in REVIEW_REVENUE:
                        remote = ()
                    if key == "eps":
                        rows = eps.filings(symbol, now, self.eps_folder, remote)
                    else:
                        if statements is None or symbol in conflicts:
                            raise ValueError(conflicts.get(symbol, "Invalid statements"))
                        rows = amounts.observations(spec, symbol, statements.get(symbol, ()), remote)
                    result = targets.advance(self.db, spec, symbol, now, rows, minimum=retries.get(symbol),
                                             compare_trend=spec == amounts.REVENUE)
                    batch = self.remote_results.get(symbol)
                    if batch:
                        result["feed"] = dict(history=batch.history, received=batch.received,
                                              rejected=batch.rejected, accepted=len(remote))
                    if result["missing"] and not result["pending"]:
                        if not self.key:
                            result["note"] += " No results key is configured. The public review uses a separate source."
                        elif symbol in REVIEW_REVENUE and key == "revenue":
                            result["note"] += " " + REVIEW_REVENUE[symbol]
                        elif symbol in self.errors and symbol not in self.remote_results:
                            result["note"] += " The online results request failed. The dashboard will retry."
                        elif batch and any(k == key for k, _ in batch.revised) and not remote:
                            result["note"] += " The feed returned a revision. Only original filings can be saved and graded."
                        elif batch and not remote and batch.received > batch.rejected:
                            field = {"eps": "diluted EPS with a comparable share basis",
                                     "owner_profit": "profit attributable to owners",
                                     "revenue": "operating revenue"}[key]
                            result["note"] += f" The filing did not supply eligible {field}."
                        elif batch and batch.rejected and not remote:
                            result["note"] += " The filing is flagged, incompatible or not yet eligible."
                        elif batch and batch.history == "latest":
                            result["note"] += " This feed covers the latest period only. Eligible filings accumulate automatically."
                        elif batch and batch.rejected:
                            result["note"] += " Some filings were revised, flagged, incompatible or not yet eligible."
                        else:
                            result["note"] += " The results feed did not supply all required comparable quarters."
                    snapshot[key][symbol] = result
                    retries.pop(symbol, None)
                except (ValueError, OSError, DecimalException, csv.Error, sqlite3.Error) as exc:
                    reason = "Check the reviewed file format, dates and units."
                    if isinstance(exc, sqlite3.Error):
                        reason = "The local forecast database could not be read or updated."
                    elif isinstance(exc, ValueError) and str(exc).startswith(("Conflicting ", "Clock predates")):
                        reason = str(exc)
                    message = f"{symbol} · {LABELS[key]} check failed. {reason}"
                    if key == "eps" or symbol not in conflicts:
                        warnings.append(message)
                    prior = self.state.get(key, {}).get(symbol, {})
                    snapshot[key][symbol] = dict(prior, symbol=symbol, note=message, history=prior.get("history", []),
                                                 graded=prior.get("graded", 0), failed=True)
        return snapshot

    def check(self, view=None, *, refresh=False):
        with self.lock:
            now = self.clock()
            warnings = []
            statements, conflicts = None, {}
            watches = {key: set() for key in NUMERICAL}
            try:
                # With no new view, obtain the list of tracked companies after a restart.
                watches = {key: targets.registered(self.db, spec) for key, spec in NUMERICAL.items()}
                tracked = set(self.state.get("companies", {})).union(*watches.values())
                if not self.state:
                    tracked.update(advance(self.db, now))
                if view and (not view.financials or
                             (view.financials.bank is None and not view.financials.financing)):
                    tracked.add(nse_symbol(view.symbol))
                if self.key:
                    for symbol in sorted(tracked):
                        force = refresh and view is not None and symbol == view.symbol
                        if not force and symbol in self.due and now < self.due[symbol]:
                            continue
                        try:
                            batch = self.source(symbol, now, self.key)
                            if isinstance(batch, ResultBatch):
                                rows = batch.margins
                                self.remote_results[symbol] = batch
                            else:
                                rows = batch
                            self.remote[symbol] = rows
                            self.results_checked[symbol] = self.clock().isoformat()
                            self.errors.pop(symbol, None)
                            if not rows and not (isinstance(batch, ResultBatch) and (any(batch) or batch.revised)):
                                self.errors[symbol] = f"{symbol} · No eligible original owner result returned."
                            self.due[symbol] = now + timedelta(hours=6)
                        except (ValueError, OSError, DecimalException, RecursionError) as exc:
                            message = "Results connection failed."
                            if str(exc).startswith(("HTTP 401 ", "HTTP 403 ")):
                                message = "TejHQ rejected the request. Check the key and plan."
                            elif str(exc).startswith("HTTP 429 "):
                                message = "TejHQ rate limit reached."
                            self.errors[symbol] = f"{symbol} · {message} Retrying in 15 minutes."
                            self.due[symbol] = now + timedelta(minutes=15)
                now = self.clock()
                rows, statements, conflicts = local_batches(self.inbox, now)
                for symbol in tracked - conflicts.keys() - REVIEW_REVENUE.keys():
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
            warnings.extend(f"{issue} Amounts and margin updates paused for {symbol}."
                            for symbol, issue in conflicts.items())
            forecasts = self._forecasts(watches, now, view, warnings, statements, conflicts)
            try:
                issuers = {symbol: batch.issuer for symbol, batch in self.remote_results.items() if batch.issuer}
                revisions = {(key, sym): row for sym, batch in self.remote_results.items()
                             if sym not in self.errors and sym not in REVIEW_REVENUE
                             for key, row in reversed(batch.revised)}
                shared = transfer_live.advance(self.db, now, forecasts, NUMERICAL, issuers, revisions)
            except (ValueError, OSError, DecimalException, csv.Error, sqlite3.Error):
                shared = {}
                warnings.append("Shared forecasts could not update. Check the registered filings and database.")
            try:
                selection = selection_live.advance(self.db, now, forecasts, NUMERICAL, shared)
            except (ValueError, OSError, DecimalException, csv.Error, sqlite3.Error):
                selection = {}
                warnings.append("Model selection paused. Check the historical register, filings and database.")
            followups = {}
            if statements is not None:
                cutoff = last_cutoff(now).isoformat()
                for event in events.register():
                    symbol = event["symbol"]
                    if symbol not in tracked or symbol in conflicts:
                        continue
                    try:
                        rows = list(statements.get(symbol, ()))
                        if all(symbol in forecasts[k] and not forecasts[k][symbol].get("failed")
                               for k in ("revenue", "owner_profit")):
                            facts = targets.recorded_facts(self.db, symbol, amounts.SPECS)
                            rows.extend(events.extensions(symbol, amounts.ISSUERS[symbol], facts, cutoff))
                        case = events.follow(event, rows, cutoff)
                        if case:
                            followups.setdefault(symbol, []).append(case)
                    except (ValueError, DecimalException, sqlite3.Error):
                        warnings.append(f"{symbol} · Event follow-up unavailable. Check the filing history.")
            connection = ("Disconnected" if not self.key else "Check connection" if self.errors else
                          "Verified" if self.results_checked else "Awaiting first request")
            self.state = dict(companies={k: v for k, v in summary.items() if v["history"]}, **forecasts,
                              event_cases=followups, shared=shared, selection=selection,
                              calibration_version=CALIBRATION, regime_version=REGIME, unified_version=UNIFIED,
                              pilot=cohort(summary, now), collect_pilot=self.trial,
                              warnings=warnings + list(self.errors.values()), api=bool(self.key),
                              connection=dict(status=connection, source=self.key_source,
                                              monitor=monitor_status() if self.db == DATABASE else None),
                              filing_notes={s: REVIEW_REVENUE[s] for s in self.results_checked if s in REVIEW_REVENUE},
                              results_checked=dict(self.results_checked), checked=now.isoformat(),
                              failed=bool(warnings), margin_failed=margin_failed)
            if view:
                return self.state, summary.get(view.symbol)
            return self.state

    def review(self, symbol, reader=lookup, *, refresh=False):
        view = reader(symbol)
        status, company = self.check(view, refresh=refresh)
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
