"""Isolated research panel from a pinned public quarterly snapshot, never a live feed."""

import ast
import csv
from datetime import date, timedelta
from decimal import Decimal as D
import hashlib
import io
from itertools import groupby
from urllib.request import build_opener, HTTPSHandler
from zipfile import ZipFile

from . import eps, sectors, selection, selection_study, transfer, transfer_live
from .data import shift_quarter
from .market import SameOrigin, nse_symbol, tls_context
from .targets import Observation

REVISION = "7b5e4ff262559279dbd5bfa0c428f7556f2b35c5"
DIGEST = "0ea6e6a2e6f84b8a75eed4a3458420eeb70a339a7728561428324e367279befb"
REPO = "avinashladdha/nse100_quarterly_data"
URL = f"https://codeload.github.com/{REPO}/zip/{REVISION}"
SOURCE = f"https://github.com/{REPO}/tree/{REVISION}/data"
ROSTER = "nifty100_20260501_023800.csv"
FIELDS = {"diluted_eps": "Diluted EPS", "revenue": "Operating Revenue",
          "owner_profit": "Net Income Common Stockholders"}
EXCLUDE = {"Non Banking Financial Company (NBFC)", "Private Sector Bank", "Public Sector Bank",
           "Investment Company", "Holding Company", "Financial Institution", "Life Insurance",
           "Asset Management Company"}


def download():
    opener = build_opener(SameOrigin(), HTTPSHandler(context=tls_context()))
    with opener.open(URL, timeout=30) as response:
        return response.read(2_000_001)


def proxy_date(end):
    """A scenario clock. The snapshot does not identify first-release dates."""
    day = date.fromisoformat(end) + timedelta(days=60)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day.isoformat()


def read(raw):
    """Check identity before parsing, read selected CSV members in memory only."""
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected quarterly archive. Verify its revision and digest.")
    groups, ids = {}, set()
    panels = {name: {} for name in FIELDS}
    with ZipFile(io.BytesIO(raw)) as archive:
        def records(path):
            key = f"nse100_quarterly_data-{REVISION}/data/{path}"
            return csv.DictReader(io.StringIO(archive.read(key).decode("utf-8-sig")))

        for row in records(ROSTER):
            symbol = nse_symbol(row["Symbol"])
            meta = ast.literal_eval(row["meta"])
            isin, industry = meta["isin"], meta["industry"]
            if (meta["symbol"] != symbol or not isin or isin in ids or row["Series"] != "EQ"
                    or meta["segment"] != "EQUITY" or meta["isDelisted"] or meta["isSuspended"]):
                raise ValueError("Check archived NSE roster and share identities.")
            ids.add(isin)
            if industry in EXCLUDE or symbol in sectors.SECTORS:
                continue
            groups[symbol] = industry
            for name in FIELDS:
                panels[name][symbol] = {}
            for record in records(f"quarterly/{symbol}.csv"):
                end = record[""]
                if end < meta["listingDate"]:
                    continue
                if (int(end[5:7]) % 3 or shift_quarter(end, 0) != end or end > "2026-06-30"):
                    raise ValueError("Unexpected reporting period in snapshot.")
                for name, column in FIELDS.items():
                    if not record.get(column):
                        continue
                    value = D(record[column])
                    if (not value.is_finite() or end in panels[name][symbol]
                            or (name == "revenue" and value <= 0)):
                        raise ValueError("Invalid or duplicate company-quarter.")
                    panels[name][symbol][end] = dict(symbol=symbol, isin=isin, period=end, value=value,
                        basis="Research snapshot / "+column, eligible=proxy_date(end), source=SOURCE)
    if len(ids) != 100 or len(groups) != 71:
        raise ValueError("Unexpected company cohort.")
    return groups, panels


def _full_forecasts(series, spec):
    """Reset the original learners at a gap. Never invent the missing quarter."""
    def offset(item):
        i, end = item
        return int(end[:4])*4 + int(end[5:7])//3 - i

    result = {}
    for _, block in groupby(enumerate(sorted(series)), key=offset):
        rows = [Observation(**series[end]) for _, end in block]
        if len(rows) >= 5:
            for call in eps.replay(rows, spec)["history"]:
                if call["score"]:
                    result[call["target"]] = call
    return result


def run(spec, groups, panel, *, seeded=True):
    """Walk forward over all scoreable pairs with a common clock for each quarter.

    Only the six reviewed issuers can initialise the selector. External grades
    then update later simulated decisions. All state is local to this run.
    """
    name = spec.name
    if set(groups) != set(panel) or set(panel) & sectors.SECTORS.keys():
        raise ValueError("The external roster must be disjoint from the reviewed archive.")
    pool = {**transfer_live.archive(spec, sectors.CUTOFF), **panel}
    sectors_by_symbol = {**sectors.SECTORS, **groups}
    numeric = {s: _full_forecasts(series, spec) for s, series in panel.items()}
    cases = sorted((end, s) for s, series in panel.items() for end in series
                   if shift_quarter(end, -1) in series)
    shared_grades, grades = [], []
    results = {True: [], False: []}
    seeds = {short: [r["score"] for r in selection_study.archive()[name, short]] if seeded else []
             for short in results}
    for target, batch in groupby(cases, key=lambda case: case[0]):
        base = shift_quarter(target, -1)
        frozen = []
        for _, symbol in batch:
            origin = panel[symbol][base]
            cutoff = origin["eligible"]
            shared = transfer.issue(symbol, base, pool, sectors_by_symbol, shared_grades, cutoff,
                                    revenue=name == "revenue")
            if not shared:
                raise ValueError("Missing peer history.")
            models = dict(last=shared["last"], shared=shared["prediction"])
            full = numeric[symbol].get(target)
            if full:
                if full["captured"][:10] != cutoff or D(full["experts"][0]) != shared["last"]:
                    raise ValueError("Mismatched point forecasts.")
                models.update(fixed=D(full["prediction"]), variable=D(full["speed"]["prediction"]),
                              combined=D(full["patterns"]["trial"]["prediction"]))
                if name == "revenue":
                    models["drift"] = models["last"] + (models["last"]-D(full["experts"][1]))/3
            short = full is None
            recent = selection.recent_values(panel[symbol], base, cutoff)
            call = selection.issue(name, symbol, base, origin, models, seeds[short]+grades, cutoff, recent=recent)
            frozen.append((symbol, short, shared, call))
        # Never give an alphabetically later symbol access to a same-target result.
        for symbol, short, shared, call in frozen:
            result = transfer.settle(shared, panel[symbol][target])
            score = selection.settle(call, result)
            shared_grades.append(result)
            grades.append(score)
            results[short].append(dict(call, score=score))
    return results
