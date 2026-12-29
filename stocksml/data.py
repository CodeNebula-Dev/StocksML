"""Date-only consolidated quarterly releases shared by reports and learning."""

import csv
import re
from calendar import monthrange
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit

FILINGS = Path(__file__).with_name("filings.csv")
AMOUNTS = ("revenue", "owner_profit", "prev_revenue", "prev_profit",
           "year_ago_revenue", "year_ago_profit")
FIELDS = ("symbol", "quarter_end", "published_on", "eligible_on", *AMOUNTS,
          "source", "scope", "accounting_basis", "unit")


def shift_quarter(period, count):
    """Move an ISO quarter end by an integer number of quarters."""
    day = date.fromisoformat(period)
    year, month = divmod(day.year * 12 + day.month - 1 + 3 * count, 12)
    return date(year, month + 1, monthrange(year, month + 1)[1]).isoformat()


def margin(row, period=""):
    revenue = Decimal(row[period + "revenue"])
    profit = Decimal(row[period + "profit" if period else "owner_profit"])
    return 100 * profit / revenue


def version_key(row):
    return row["symbol"], row["quarter_end"], row["eligible_on"]


def validate(row):
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9&-]{0,29}", row["symbol"]):
        raise ValueError("Invalid NSE symbol")
    for key in ("quarter_end", "published_on", "eligible_on"):
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", row[key]):
            raise ValueError(f"Use YYYY-MM-DD in {key}")
    end, published, eligible = (date.fromisoformat(row[k]) for k in
                               ("quarter_end", "published_on", "eligible_on"))
    if end.month % 3 or end.day != monthrange(end.year, end.month)[1]:
        raise ValueError("Expected a March, June, September or December quarter end")
    if not end <= published < eligible or eligible.weekday() >= 5:
        raise ValueError("Require period end <= publication < eligible weekday")
    if (row["scope"], row["accounting_basis"], row["unit"]) != (
            "consolidated", "IndAS", "INR_crore"):
        raise ValueError("Use consolidated IndAS in INR_crore")
    source = urlsplit(row["source"])
    if (source.scheme != "https" or not source.hostname or source.username is not None
            or any(ch.isspace() for ch in row["source"])):
        raise ValueError("Provide a public HTTPS source")
    for name in AMOUNTS:
        # Restrict inputs to ordinary decimal figures in crore. A loss is valid.
        if not re.fullmatch(r"-?[0-9]{1,15}(?:\.[0-9]{1,8})?", row[name]):
            raise ValueError(f"Invalid amount in {name}")
        if name.endswith("revenue") and Decimal(row[name]) <= 0:
            raise ValueError(f"Expected positive {name}")


def read_filings(path, cutoff):
    """Ignore unrequested fields such as editorial opinions. Never infer a date."""
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        names = reader.fieldnames or []
        if len(names) != len(set(names)) or set(FIELDS) - set(names):
            raise ValueError(f"{path} needs unique headers including {', '.join(FIELDS)}")
        for raw in reader:
            try:
                if None in raw or None in raw.values():
                    raise ValueError("Wrong column count")
                row = {k: raw[k].strip() for k in FIELDS}
                day = date.fromisoformat(row["eligible_on"])
                if day > cutoff:
                    continue
                validate(row)
                yield row
            except (ValueError, InvalidOperation) as error:
                raise ValueError(f"{path} line {reader.line_num} · {error}") from error


def ordered_versions(rows):
    """Preserve the first citation when two sources report the same facts."""
    records = {}
    for row in rows:
        key = version_key(row)
        if key not in records:
            records[key] = row
            continue
        first = records[key]
        for field in FIELDS:
            if field == "source" or first[field] == row[field]:
                continue
            if field in AMOUNTS and Decimal(first[field]) == Decimal(row[field]):
                continue
            raise ValueError(f"Conflicting {field} for {key[0]} on {key[1]} (eligible {key[2]}).")
    ordered = sorted(records.values(), key=lambda r: (r["eligible_on"], r["symbol"], r["quarter_end"]))
    published = {}
    for row in ordered:
        key = row["symbol"], row["quarter_end"]
        if row["published_on"] < published.get(key, ""):
            raise ValueError(f"Earlier publication cannot replace a later version for {key}")
        published[key] = row["published_on"]
    return ordered


def available(path, cutoff):
    latest = {}
    for row in ordered_versions(read_filings(path, cutoff)):
        latest[row["symbol"], row["quarter_end"]] = row
    return [latest[k] for k in sorted(latest)]
