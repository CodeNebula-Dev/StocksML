"""Hierarchical one-quarter estimates. Every pool is restricted to one target."""

from decimal import Decimal as D
from statistics import median
import re

from .data import shift_quarter

VERSION = "shared-growth-v1"
CAP = D("0.50")


# Broad research groups, not a claim of official index membership. No ticker
# selects an algorithm or a weight. A missing match disables the sector vote.
GROUPS = {
    "Automobiles": r"MARUTI|MOTORS?|MOTOCORP|MOTORCYCLES?|AUTOMOBILES?|AUTO|EICHERMOT|HEROMOTOCO|TVSMOTOR|BAJAJ-AUTO|ASHOKLEY|M&M",
    "IT services": r"INFOSYS|SOFTWARE|TECH MAHINDRA|TECHM|WIPRO|HCLTECH|COFORGE|MPHASIS|LTIM|PERSISTENT|TCS|INFY",
    "Pharmaceuticals": r"PHARMA(?:CEUTICALS)?|LABORATORIES|LABS|CIPLA|LUPIN|DIVISLAB|DRREDDY|SUNPHARMA",
    "Consumer goods": r"CONSUMER|HINDUNILVR|NESTLEIND|BRITANNIA|DABUR|GODREJCP|MARICO|TATACONSUM",
    "Steel": r"STEEL|TATASTEEL|JSWSTEEL|SAIL",
    "Cement": r"CEMENTS?|ULTRACEMCO|AMBUJACEM|SHREECEM",
    "Power": r"POWER|ELECTRICITY|NTPC|POWERGRID|TATAPOWER|ADANIPOWER",
    "Telecommunications": r"TELECOM|AIRTEL|BHARTIARTL",
    "Oil and gas": r"PETROLEUM|OIL|ONGC|BPCL|IOC|GAIL",
}


def classify(symbol, issuer=""):
    """Exact symbols and whole words only. Ambiguity falls back to global."""
    words = symbol + " " + issuer.upper()
    found = [k for k, pattern in GROUPS.items() if re.search(r"\b(?:" + pattern + r")\b", words)]
    return found[0] if len(found) == 1 else None


def comparable(a, b):
    return (a["basis"] == b["basis"] and
            (not a.get("isin") or not b.get("isin") or a["isin"] == b["isin"]))


def identity(row):
    # EPS stores the ISIN as the first element of its basis string.
    return row.get("isin") or (row["basis"].split("/")[0] if "/" in row["basis"] else "")


def relative(a, b):
    delta = (D(b) - D(a)) / max(abs(D(a)), D(1))
    return max(-CAP, min(CAP, delta))


def changes(rows, base):
    """At most eight recent quarter-to-quarter transitions, newest first."""
    result = []
    for i in range(8):
        day = shift_quarter(base, -i)
        a, b = rows.get(shift_quarter(day, -1)), rows.get(day)
        if not a or not b or not comparable(a, b) or a["eligible"] >= b["eligible"]:
            continue
        result.append(relative(a["value"], b["value"]))
    return result


def _skill(samples, expert):
    rewards = [D(row["reward"][expert]) for row in samples if expert in row["reward"]]
    return sum(rewards, D(0)) / (len(rewards) + 2)


def issue(symbol, base, pool, groups, feedback, cutoff, comparisons=(), *, revenue=False):
    """Forecast from first releases available on cutoff. Never borrow a peer's level."""
    origin = pool[symbol][base]
    if origin["eligible"] > cutoff:
        raise ValueError("The forecast origin is not eligible.")
    own_id = identity(origin)
    sector = groups.get(symbol)
    company, peers, related, origins = [], {}, {}, {}
    ids = set()
    for ticker, rows in sorted(pool.items()):
        past = {end: row for end, row in rows.items() if end <= base and row["eligible"] <= cutoff}
        if not past:
            continue
        newest = past[max(past)]
        issuer = identity(newest)
        if ticker != symbol and issuer and (issuer == own_id or issuer in ids):
            continue
        # Discard earlier regimes after a known change of unit or security.
        boundary = max((end for end, row in past.items() if not comparable(row, newest)), default="")
        past = {end: row for end, row in past.items() if end > boundary}
        if ticker == symbol:
            # Only an unbroken history through this company's origin is usable.
            for i in range(1, 9):
                end = shift_quarter(base, -i)
                if end not in past:
                    break
                company.append(end)
            company = changes({end: past[end] for end in [base] + company}, base)
            continue
        series = changes(past, base)
        if not series:
            continue
        if issuer:
            ids.add(issuer)
        origins[ticker] = newest
        peers[ticker] = median(series)
        if sector and groups.get(ticker) == sector:
            related[ticker] = peers[ticker]

    # A published comparative is useful as a single peer change from its
    # publication onward. Never put either column into an outcome ledger.
    supplemental = {}
    for item in comparisons:
        ticker = item["symbol"]
        if (ticker == symbol or ticker in peers or item["eligible_on"] > cutoff
                or not shift_quarter(base, -7) <= item["quarter_end"] <= base):
            continue
        peers[ticker] = relative(item["previous"], item["value"])
        supplemental[ticker] = item["source"]
        if sector and item["sector"] == sector:
            related[ticker] = peers[ticker]
    sources = dict(universal=list(peers.values()), sector=list(related.values()), company=company)
    evidence = dict(universal=D(len(peers))/(len(peers)+1),
                    sector=D(len(related))/(len(related)+2), company=D(len(company))/4)
    if not any(sources.values()):
        return None
    # A small number of observations should not swing a new issuer far from its last level.
    last = D(origin["value"])
    scale = max(D(1), abs(last))
    eligible = [s for s in feedback if s["eligible"] <= cutoff and s["target"] <= base
                and s.get("version") == VERSION and "reward" in s]
    local = [s for s in eligible if s["symbol"] == symbol and comparable(s, origin)]
    others = [s for s in eligible if s["symbol"] in origins and comparable(s, origins[s["symbol"]])]
    estimates, raw, skill = {}, {}, {}
    for expert, values in sources.items():
        if not values:
            continue
        estimates[expert] = last + scale * median(values) / 2
        if revenue:
            estimates[expert] = max(D(0), estimates[expert])
        relevant = [s for s in others if expert != "sector" or (s["symbol"] in related and s["sector"] == sector)]
        own = [s for s in local if expert != "sector" or s["sector"] == sector]
        skill[expert] = _skill(relevant, expert) + _skill(own, expert)
        raw[expert] = evidence[expert] * (D(2) * skill[expert]).exp()
    weights = {k: v/sum(raw.values()) for k, v in raw.items()}
    prediction = last + sum(weights[k]*(x-last) for k, x in estimates.items())
    return dict(version=VERSION, symbol=symbol, target=shift_quarter(base, 1), base=base, sector=sector,
                basis=origin["basis"], isin=origin.get("isin", ""), source=origin["source"], cutoff=cutoff,
                last=last, scale=scale, peers=sorted(peers), related=sorted(related), quarters=len(company)+1,
                local_scores=len(local), peer_scores=len(others), estimates=estimates, weights=weights,
                skill=skill, peer_changes=peers, supplemental=supplemental, prediction=prediction)


def settle(call, fact):
    """Reward improvement over simply carrying the last known value forward."""
    if call["version"] != VERSION or call["target"] != fact["period"] or fact["symbol"] != call["symbol"]:
        raise ValueError("Wrong transfer model, quarter or issuer.")
    score = dict(version=VERSION, symbol=call["symbol"], target=call["target"], sector=call["sector"],
                 basis=call["basis"], isin=call.get("isin", ""), eligible=fact["eligible"], source=fact["source"])
    if not comparable(call, fact):
        return dict(score, excluded="Issuer or reporting basis changed.")
    y, scale = D(fact["value"]), D(call["scale"])
    baseline = abs(D(call["last"])-y)
    errors = {k: abs(D(value)-y) for k, value in call["estimates"].items()}
    reward = {k: min(D(1), baseline/scale) - min(D(1), error/scale) for k, error in errors.items()}
    return dict(score, actual=y, absolute=abs(D(call["prediction"])-y), baseline=baseline,
                errors=errors, reward=reward)
