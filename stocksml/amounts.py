"""Independent quarterly forecasts in INR crore. No provider review tables are archived."""

from decimal import Decimal as D
from pathlib import Path

from .data import FILINGS, ordered_versions, read_filings
from .targets import Target, Observation

REVENUE = Target("revenue", "INR_crore", D(1))
PROFIT = Target("owner_profit", "INR_crore", D(1))
SPECS = (REVENUE, PROFIT)
ARCHIVES = (FILINGS, FILINGS.parents[1] / "research" / "filings-fy26.csv",
            Path(__file__).with_name("quarterly-amounts.csv"))
BASIS = "Consolidated Ind AS · INR crore"
CRORE = D(10000000)
# The original margin files predate the ISIN column in the EPS register.
ISSUERS = {"INFY": "INE009A01021", "TCS": "INE467B01029",
           "HCLTECH": "INE860A01027", "RELIANCE": "INE002A01018"}


def archives(cutoff, inbox=None):
    """The extended archive is separate from the earlier margin experiments."""
    paths = list(ARCHIVES)
    if inbox is not None:
        paths.extend(sorted(inbox.glob("*.csv")))
    return ordered_versions(row for path in paths for row in read_filings(path, cutoff))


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
