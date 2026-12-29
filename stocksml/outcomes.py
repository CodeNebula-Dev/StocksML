"""Eligible consolidated owner margins. Personal viewer tables never enter this feed."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal as D
import json
from urllib.parse import urlencode
from typing import NamedTuple

from .data import FILINGS, margin, ordered_versions, read_filings, shift_quarter
from .eps import observation as eps_observation
from .amounts import provider_amount
from .judgement import IST
from .learn import last_cutoff
from .market import Unavailable, fetch, nse_symbol


@dataclass(frozen=True)
class Result:
    symbol: str
    period: str
    eligible: str
    value: D
    source: str
    isin: str = ""


class ResultBatch(NamedTuple):
    margins: list
    eps: list
    revenue: tuple = ()
    owner_profit: tuple = ()


def reviewed(inbox, now, seed=FILINGS):
    """Files have the existing validated CSV contract. Honour the 18:00 IST cutoff."""
    paths = [seed, *sorted(inbox.glob("*.csv"))]
    rows = ordered_versions(r for path in paths for r in read_filings(path, last_cutoff(now)))
    return [Result(r["symbol"], r["quarter_end"], r["eligible_on"], margin(r), r["source"])
            for r in rows]


def provider(symbol, now, key, get=fetch):
    """Compatibility interface for callers interested only in margins."""
    return provider_batch(symbol, now, key, get).margins


def provider_batch(symbol, now, key, get=fetch):
    """Share one request. A missing EPS field must not block owner margins."""
    symbol = nse_symbol(symbol)
    if not key:
        raise Unavailable("A results key is required.")
    url = "https://api.tejhq.dev/v1/results?" + urlencode(
        {"symbol": symbol, "nature": "consolidated"})
    try:
        body = json.loads(get(url, results_key=key), parse_float=D)
        rows = body["data"]
        if not isinstance(rows, list):
            raise ValueError
        results, eps, revenues, profits = [], [], [], []
        for r in rows:
            if r["symbol"] != symbol or r["nature"] != "consolidated":
                raise ValueError
            if (r["period_months"] != 3 or r["is_revision"] is not False
                    or r["is_reporting_period"] is not True or r["flags"] != []
                    or r["format"].lower() != "indas"):
                continue
            day = date.fromisoformat(r["period_end"])
            if day.month % 3 or day.isoformat() != shift_quarter(day.isoformat(), 0):
                raise ValueError
            stamp = datetime.fromisoformat(r["broadcast_at"].replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                raise ValueError
            published = stamp.astimezone(IST).date()
            if published < day:
                raise ValueError
            eligible = published + timedelta(days=1)
            while eligible.weekday() > 4:
                eligible += timedelta(days=1)
            if datetime.combine(eligible, time(18), IST) > now:
                continue
            if r.get("diluted_eps") is not None and r.get("face_value") is not None:
                try:
                    eps.append(eps_observation(symbol, day.isoformat(), eligible.isoformat(),
                                               r["diluted_eps"], r.get("isin"), r["face_value"], url))
                except (ValueError, TypeError, ArithmeticError):
                    pass  # Withhold ambiguous share units without substituting basic EPS.
            if r.get("isin"):
                for field, destination in (("revenue_from_operations", revenues),
                                           ("pat_attributable_to_owners", profits)):
                    if r.get(field) is not None:
                        item = provider_amount(symbol, day.isoformat(), eligible.isoformat(),
                                               r[field], url, r["isin"])
                        if field == "revenue_from_operations" and item.value <= 0:
                            raise ValueError("Invalid operating revenue.")
                        destination.append(item)
            if r.get("pat_attributable_to_owners") is None or r.get("revenue_from_operations") is None:
                continue
            profit = D(str(r["pat_attributable_to_owners"]))
            revenue = D(str(r["revenue_from_operations"]))
            if (not profit.is_finite() or not revenue.is_finite() or revenue <= 0
                    or not r["isin"] or not isinstance(r["isin"], str)):
                raise ValueError
            results.append(Result(symbol, day.isoformat(), eligible.isoformat(),
                                  100 * profit / revenue, url, r["isin"]))
        return ResultBatch(results, eps, tuple(revenues), tuple(profits))
    except (ArithmeticError, ValueError, KeyError, TypeError, AttributeError) as exc:
        if isinstance(exc, Unavailable):
            raise
        raise Unavailable("Invalid results response. Check the filing source.") from exc
