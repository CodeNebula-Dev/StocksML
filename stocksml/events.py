"""Conditional news scenarios and descriptive follow-up of reviewed event quarters."""

import csv
from decimal import Decimal as D
from pathlib import Path
import re

from .data import margin, shift_quarter
from .impact import track

REGISTER = Path(__file__).with_suffix(".csv")
BAND = D("0.50")
NUMBERS = {name: n for n, name in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}
TERM = re.compile(r"(?<![\d.])\b([1-9]\d{0,2}|" + "|".join(list(NUMBERS)[1:]) +
                  r")[ -](months?|quarters?|years?)\b", re.I)
# A number alone can be a payment deadline, past history, warranty or start delay.
SPAN = re.compile(r"\b(?:over|for|lasting|spanning)\s+(?:the next |a |an )?$", re.I)
LINK = re.compile(r"^\s+(?:supply |service |construction )?(?:contract|deal|order)s?\b", re.I)
UNSAFE = re.compile(r"\b(?:delay|warranty|extension|option|renewal|within|ago|previous|last|"
                    r"starts?|begins?|starting|after|from FY\d*|payments?|deadline|minimum|maximum|"
                    r"up to|about|approximately|between|nearly)\b|\d\s*(?:to|[–—-])\s*\d+\s*(?:month|quarter|year)", re.I)


def delivery_months(sentence):
    matches = list(TERM.finditer(sentence))
    if len(matches) != 1 or UNSAFE.search(sentence):
        return None
    m = matches[0]
    before, after = sentence[:m.start()], sentence[m.end():]
    if (not (SPAN.search(before) or LINK.match(after))
            or re.search(r"\b(?:and|or|to)\s+$", before, re.I)
            or re.search(r"\b(?:days?|weeks?)\b", sentence, re.I)):
        return None
    length, unit = m[1].lower(), m[2].lower().rstrip("s")
    months = (int(length) if length.isdigit() else NUMBERS[length]) * {"year": 12, "quarter": 3, "month": 1}[unit]
    return months if 0 < months <= 120 else None


def scenario(kind, amount, revenue, sentence):
    """A deterministic sensitivity range. No probability or assumed profit on orders."""
    if kind == "cost":
        return dict(duration=None, half_pp=-50*amount/revenue, full_pp=-100*amount/revenue,
                    timing="Recognition date and duration unknown. One quarter is a stress assumption.")
    months = delivery_months(sentence)
    if not months:
        return dict(duration=None, timing="No clear delivery term. Quarterly sales and duration are unknown.")
    rows, used = [], D(0)
    for start in range(0, months, 3):
        length = min(3, months-start)
        full = amount*length/months if start+length < months else amount-used
        used += full
        rows.append(dict(quarter=len(rows)+1, months=length, half_cr=full/2, full_cr=full,
                         sales_pct=100*full/revenue))
    term = "one month" if months == 1 else f"{months} months"
    interval = "month" if months == 1 else f"{rows[0]['months']} months"
    return dict(duration=months, schedule=rows,
                timing=f"With even delivery over {term}, the first {interval} "
                       f"would represent ₹{rows[0]['full_cr']:,.2f} crore at full delivery. "
                       "Delivery start and actual recognition are unknown.")


def register():
    with REGISTER.open(encoding="utf-8", newline="") as f:
        return [dict(row, signed_cr=D(row["signed_cr"])) for row in csv.DictReader(f)]


def follow(event, statements, cutoff, *, band=BAND):
    """Follow only the initial year-on-year owner-margin gap. Never bridge missing dates."""
    facts = {}
    for r in sorted(statements, key=lambda row: row["eligible_on"]):
        if r["symbol"] == event["symbol"] and r["eligible_on"] <= cutoff:
            facts.setdefault(r["quarter_end"], r)
    first = event["period"]
    if first not in facts:
        return None
    rows = []
    period = first
    while period in facts:
        rows.append(facts[period])
        period = shift_quarter(period, 1)
    gaps = [margin(r) - margin(r, "year_ago_") for r in rows]
    path = []
    for row, reading in zip(rows, track(gaps, band)):
        sales = D(row["revenue"])
        path.append(dict(period=row["quarter_end"], eligible=row["eligible_on"], gap=reading.gap,
                         gap_cr=sales*reading.gap/100, status=reading.status, source=row["source"]))
        if reading.status in {"Reversed", "Fade confirmed", "Within band"}:
            break
    last = path[-1]
    closed = last["status"] in {"Reversed", "Fade confirmed", "Within band"}
    status = last["status"] if closed else ("Missing quarter" if period < max(facts) else "Still open")
    size = event["signed_cr"]
    aligned = abs(gaps[0]) > band and gaps[0]*size > 0
    return dict(**event, band=band, path=path, status=status, aligned=aligned,
                material=sum(abs(p["gap"]) > band and p["gap"]*gaps[0] > 0 for p in path),
                scale_pct=100*size/D(rows[0]["revenue"]), issued=rows[0]["eligible_on"])


def follow_all(statements, cutoff, *, symbol=None, band=BAND):
    rows = list(statements)
    return [case for event in register() if symbol is None or event["symbol"] == symbol
            for case in [follow(event, rows, cutoff, band=band)] if case]


def extensions(symbol, isin, facts, cutoff):
    """Join first filings from the ledger only when both measures have the same basis."""
    sales, profits = facts["revenue"], facts["owner_profit"]
    for period in sorted(sales.keys() & profits.keys()):
        prior = shift_quarter(period, -4)
        if prior not in sales or prior not in profits:
            continue
        rows = sales[period], profits[period], sales[prior], profits[prior]
        if (any(f["isin"] != isin or f["eligible"] > cutoff for f in rows)
                or len({f["basis"] for f in rows}) != 1
                or sales[period]["eligible"] != profits[period]["eligible"]
                or sales[prior]["eligible"] != profits[prior]["eligible"]
                or sales[prior]["eligible"] >= sales[period]["eligible"]):
            continue
        yield dict(symbol=symbol, quarter_end=period, eligible_on=sales[period]["eligible"],
                   source=sales[period]["source"], revenue=rows[0]["value"], owner_profit=rows[1]["value"],
                   year_ago_revenue=rows[2]["value"], year_ago_profit=rows[3]["value"])
