"""Independent quarterly forecasts in INR crore. No provider review tables are archived."""

from decimal import Decimal as D
from pathlib import Path

from .adaptive import INITIAL
from .data import FILINGS, ordered_versions, read_filings, shift_quarter
from .eps import review_period
from .learn import IST
from .targets import Target, Observation, predict

REVENUE = Target("revenue", "INR_crore", D(1))
PROFIT = Target("owner_profit", "INR_crore", D(1))
SPECS = (REVENUE, PROFIT)
ARCHIVES = (FILINGS, FILINGS.parents[1] / "research" / "filings-fy26.csv",
            Path(__file__).with_name("quarterly-amounts.csv"))
BASIS = "Consolidated Ind AS · INR crore"
CRORE = D(10000000)
# The original margin files predate the ISIN column in the EPS register.
ISSUERS = {"INFY": "INE009A01021", "TCS": "INE467B01029",
           "HCLTECH": "INE860A01027", "RELIANCE": "INE002A01018",
           "SUNPHARMA": "INE044A01036", "TATACONSUM": "INE192A01025"}


def archives(cutoff, inbox=None, *, symbol=None):
    """The extended archive is separate from the earlier margin experiments."""
    paths = list(ARCHIVES)
    if inbox is not None:
        paths.extend(sorted(inbox.glob("*.csv")))
    return ordered_versions(row for path in paths for row in read_filings(path, cutoff)
                            if symbol is None or row["symbol"] == symbol)


def observations(spec, symbol, rows, remote=()):
    local = [Observation(symbol, row["quarter_end"], row["eligible_on"], D(row[spec.name]),
                         row["source"], BASIS, isin=ISSUERS.get(symbol, ""))
             for row in rows if row["symbol"] == symbol]
    periods = {row.period for row in local}
    return local + [row for row in remote if row.period not in periods]


def provider_amount(symbol, end, eligible, amount, source, isin):
    value = D(str(amount))
    if not value.is_finite() or not isinstance(isin, str) or not isin:
        raise ValueError("Non-finite result or missing issuer.")
    return Observation(symbol, end, eligible, value / CRORE, source, BASIS, isin=isin)


def sales_check(view, now, tracked):
    """Check a fresh public table in memory. It cannot grade or replace saved results."""
    end = review_period(view, now)
    if not end or not tracked or tracked.get("failed"):
        return None
    public = {q.end.isoformat(): q.revenue for q in view.financials.quarters}
    dates = [shift_quarter(end, i) for i in range(-3, 1)]
    if any(day not in public for day in dates):
        return None
    values = [public[day] for day in dates]
    if any(not value.is_finite() or value <= 0 for value in values):
        return None
    target = shift_quarter(end, 1)
    check = dict(period=end, value=values[-1], target=target, source=view.financials.source)
    if tracked.get("pending"):
        saved = tracked["history"][0]
        if saved["base"] == end:
            check["differences"] = [f["period"] for f in saved["inputs"]
                                    if D(f["value"]) != public[f["period"]]]
        return check
    if (tracked.get("missing") and end >= max(tracked["missing"])
            and (not tracked.get("latest") or tracked["latest"]["period"] <= end)
            and now.astimezone(IST).date().isoformat() < target):
        preview = predict(REVENUE, values, INITIAL)
        check.update(prediction=preview["prediction"], experts=preview["experts"])
    return check
