"""Eligible consolidated owner margins. Personal viewer tables never enter this feed."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal as D
import json
from urllib.parse import urlencode

from .data import FILINGS, margin, ordered_versions, read_filings, shift_quarter
from .eps import observation as eps_observation
from .amounts import ARCHIVES, provider_amount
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


@dataclass(frozen=True)
class ResultBatch:
    margins: list
    eps: list
    revenue: tuple = ()
    owner_profit: tuple = ()
    history: str = ""
    issuer: str = ""
    received: int = 0
    rejected: int = 0
    revised: tuple = ()  # In-memory preview inputs. Excluded from iteration and scoring.

    def __iter__(self):
        return iter((self.margins, self.eps, self.revenue, self.owner_profit))


def local_batches(inbox, now, seed=FILINGS):
    """Check a single snapshot before either the margin or amount learner writes.

    Extended statements validate overlapping inbox rows without expanding the
    original margin study. An inconsistent issuer cannot block the other issuers.
    """
    cutoff = last_cutoff(now)
    original, extended = defaultdict(list), defaultdict(list)
    for path in [seed, *sorted(inbox.glob("*.csv"))]:
        for row in read_filings(path, cutoff):
            original[row["symbol"]].append(row)
    for path in ARCHIVES[1:]:
        for row in read_filings(path, cutoff):
            extended[row["symbol"]].append(row)
    results, statements, conflicts = [], {}, {}
    for symbol in sorted(original.keys() | extended.keys()):
        try:
            rows = ordered_versions(original[symbol])
            statements[symbol] = ordered_versions(extended[symbol] + rows)
        except ValueError as exc:
            conflicts[symbol] = str(exc)
            continue
        results.extend(Result(symbol, r["quarter_end"], r["eligible_on"], margin(r), r["source"])
                       for r in rows)
    return results, statements, conflicts


def reviewed(inbox, now, seed=FILINGS):
    """A standalone preview must surface any rejected issuer."""
    results, _, conflicts = local_batches(inbox, now, seed)
    if conflicts:
        raise ValueError(" ".join(conflicts.values()))
    return results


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
        rows, history = [], ""
        for page in range(10):
            items, meta = body["data"], body.get("meta", {})
            if not isinstance(items, list) or meta.get("symbol", symbol) != symbol:
                raise ValueError
            if not page:
                history = meta.get("history", "")
                if history not in ("latest", "last_4", "full"):
                    history = ""
            if meta.get("offset", len(rows)) != len(rows):
                raise ValueError
            rows.extend(items)
            if not meta.get("truncated"):
                break
            if not items or page == 9:
                raise ValueError
            body = json.loads(get(url + "&offset=" + str(len(rows)), results_key=key), parse_float=D)
        accepted, issuer = 0, ""
        results, eps, revenues, profits, revised = [], [], [], [], []
        for r in rows:
            if r["symbol"] != symbol or r["nature"] != "consolidated":
                raise ValueError
            if (r["period_months"] != 3 or not isinstance(r["is_revision"], bool)
                    or r["is_reporting_period"] is not True or r["flags"] != []
                    or r["format"].lower().replace(" ", "").replace("-", "") != "indas"):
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
            revision = r["is_revision"]
            accepted += int(not revision)
            if not issuer and isinstance(r.get("company"), str):
                issuer = r["company"][:200]
            if r.get("diluted_eps") is not None and r.get("face_value") is not None:
                try:
                    item = eps_observation(symbol, day.isoformat(), eligible.isoformat(),
                                           r["diluted_eps"], r.get("isin"), r["face_value"], url)
                    if revision:
                        revised.append(("eps", item))
                    else:
                        eps.append(item)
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
                        if revision:
                            revised.append(("revenue" if destination is revenues else "owner_profit", item))
                        else:
                            destination.append(item)
            if revision:
                continue
            if r.get("pat_attributable_to_owners") is None or r.get("revenue_from_operations") is None:
                continue
            profit = D(str(r["pat_attributable_to_owners"]))
            revenue = D(str(r["revenue_from_operations"]))
            if (not profit.is_finite() or not revenue.is_finite() or revenue <= 0
                    or not r["isin"] or not isinstance(r["isin"], str)):
                raise ValueError
            results.append(Result(symbol, day.isoformat(), eligible.isoformat(),
                                  100 * profit / revenue, url, r["isin"]))
        return ResultBatch(results, eps, tuple(revenues), tuple(profits), history,
                           issuer, len(rows), len(rows)-accepted, tuple(revised))
    except (ArithmeticError, ValueError, KeyError, TypeError, AttributeError) as exc:
        if isinstance(exc, Unavailable):
            raise
        raise Unavailable("Invalid results response. Check the filing source.") from exc
