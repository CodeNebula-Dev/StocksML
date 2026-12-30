"""Local English-language evidence review. No URL fetching, article storage or voting."""

from datetime import datetime, timedelta
from decimal import Decimal as D
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from .events import scenario
from .news import (CHECKS, OTHER, QUALIFIER, SCREEN_HOURS, UNCERTAIN, WINDOW,
                   _matches, _words, classify, names_for)

ARTICLES = Path(__file__).resolve().parents[1] / "data" / "private" / "articles"
MAX_BYTES = 256 * 1024
ISSUERS = {"INFY": "infosys.com", "HCLTECH": "hcltech.com", "TCS": "tcs.com",
           "RELIANCE": "ril.com", "M&M": "mahindra.com", "SUNPHARMA": "sunpharma.com",
           "TATACONSUM": "tataconsumer.com"}
EXCHANGES = {"nseindia.com", "nsearchives.nseindia.com", "archives.nseindia.com", "bseindia.com"}
SHORT = re.compile(r"\b(?:today|tomorrow|this (?:week|month|quarter)|next (?:week|month|quarter)|"
                   r"short[- ]term|immediately|within (?:a|one|1) quarter)\b", re.I)
LONG = re.compile(r"\b(?:long[- ]term|multi[- ]?year|next year|over (?:a|one) year|"
                  r"(?:one|two|three|four|five|ten)[ -]years?)\b", re.I)
DURATION = re.compile(r"\b([1-9]\d{0,2})[ -](days?|weeks?|months?|quarters?|years?)\b", re.I)
NUMBER = r"(?:\d{1,3}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
MONEY = re.compile(r"(?:₹|\bINR\b|\bRs\.?)\s*(" + NUMBER + r")\s*(crores?|cr|lakhs?|million|billion)\b", re.I)
COST = r"(?:tax demand|penalt(?:y|ies)|fine|charge)"
ORDER = r"(?:orders?|contracts?|deals?)"
AMOUNT_WORDS = re.compile(r"\b(?:up to|between|at least|around|about|approx\w*|more than|less than)\b", re.I)
RESOLUTION = re.compile(r"\b(?:denied|denies|refuted|withdrawn|withdraws|dismissed|overturned|"
                        r"quashed|revoked|cancelled|canceled|restored|resolved|settled|set aside)\b", re.I)
ANONYMOUS = re.compile(r"\b(?:unnamed|anonymous|sources? (?:say|says|said)|people familiar|"
                       r"people aware|sources? familiar|unidentified sources?)\b", re.I)
DOCUMENT = re.compile(r"\b(?:exchange filing|regulatory filing|annual report|quarterly report|"
                      r"filed with (?:the )?(?:NSE|BSE)|company statement|stock exchange disclosure)\b", re.I)


def domain(url):
    """Only use publisher metadata. The Google redirect is never a publisher."""
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        if (parsed.scheme != "https" or parsed.username is not None or parsed.port not in (None, 443)
                or not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", host)
                or not url.isascii() or re.search(r"[\s\\<>]", url)):
            return ""
        return host.removeprefix("www.")
    except (TypeError, ValueError, AttributeError):
        return ""


def provenance(symbol, url, text=""):
    host = domain(url)
    if ANONYMOUS.search(text):
        return dict(host=host, label="Anonymous sourcing",
                    reason="Unnamed sources are mentioned. Check a dated primary disclosure before relying on the claim.")
    if not host or host == "news.google.com":
        return dict(host="", label="Limited sourcing", reason="No usable publisher domain. Verify the original outlet.")
    if host == ISSUERS.get(symbol):
        label, note = "Issuer domain", "First-party lead. Check the original statement and independent reporting."
    elif host in EXCHANGES:
        label, note = "Exchange domain", "Look for a filing with this company, period and date."
    elif DOCUMENT.search(text):
        label, note = "Document mentioned", "A document is mentioned. Compare the article with its original wording and date."
    else:
        label, note = "Unverified outlet", "Publisher domain only. Seek a filing or independent confirmation."
    return dict(host=host, label=label, reason=note)


def horizon(text):
    short, long = bool(SHORT.search(text)), bool(LONG.search(text))
    for number, unit in DURATION.findall(text):
        limit = {"day": 90, "week": 13, "month": 3, "quarter": 1, "year": 0}[unit.lower().rstrip("s")]
        short |= int(number) <= limit
        long |= int(number) > limit
    if short and long:
        return "Short and long term"
    if short:
        return "Short term · up to one quarter"
    if long:
        return "Long term · beyond one quarter"
    return "Timing unclear"


def estimate(sentences, signal, revenue, aliases):
    """A single directly linked nominal amount, never an expected profit or a price."""
    if signal not in ("Risk to check", "Potential support"):
        return dict(reason="No unambiguous direction for an amount.")
    if not revenue or revenue <= 0:
        return dict(reason="No comparable recent quarterly revenue for scale.")
    matches = [(s, m) for s in sentences for m in MONEY.finditer(s)]
    if len(matches) != 1:
        return dict(reason="Need one clearly stated INR event amount in a company-specific sentence.")
    sentence, match = matches[0]
    if classify(sentence, aliases)[1] != signal or not _matches(sentence[:match.start()], aliases):
        return dict(reason="The amount may belong to a different party.")
    if (AMOUNT_WORDS.search(sentence) or QUALIFIER.search(sentence) or UNCERTAIN.search(sentence)
            or re.search(r"\b(?:per (?:month|year|quarter|annum)|annual(?:ly)?|each year|"
                         r"monthly|yearly|consortium|jointly|shared with|bid value)\b", sentence, re.I)
            or re.search(r"\b(?:billion|million|crores?|lakhs?|cr)\b\s*(?:to|[-–])", sentence, re.I)
            or len(re.findall(r"₹|\b(?:INR|Rs)\b", sentence, re.I)) != 1):
        return dict(reason="Amount, status or attribution is uncertain.")
    cost = signal == "Risk to check"
    event = COST if cost else ORDER
    before, after = sentence[:match.start()], sentence[match.end():]
    linked = (re.search(r"\b" + event + r"\s*(?:(?:worth|of|for|totalling|valued at)\s*)?$", before, re.I)
              or re.match(r"\s+(?:(?:new|rail|supply|service|construction)\s+)?" + event + r"\b", after, re.I))
    if not linked:
        return dict(reason="The amount cannot be tied safely to a charge or order.")
    unit = match[2].lower().rstrip("s")
    amount = D(match[1].replace(",", "")) * {"lakh": D(".01"), "million": D(".1"),
                                              "billion": 100, "cr": 1, "crore": 1}[unit]
    if amount <= 0 or amount > D("1e12"):
        return dict(reason="The reported amount needs review.")
    scale = amount * 100 / revenue
    if cost:
        note = (f"If the entire amount reduced owner profit in one quarter at unchanged sales, "
                f"owner margin would fall by {scale:.4f} pp. Payment and accounting treatment are unknown.")
    else:
        note = "Order value is a sales opportunity. Delivery, recognition and costs determine eventual profit."
    kind = "cost" if cost else "order"
    projection = scenario(kind, amount, revenue, sentence)
    return dict(kind=kind, amount_cr=amount, scale_pct=scale, **projection,
                reason=f"₹{amount:,f} crore equals {scale:.4f}% of the latest quarter’s revenue. "
                       f"{note} {projection['timing']}")


def analyse(symbol, name, text, source, published, now, revenue, *, full=False):
    """Scan every sentence for direct company evidence. Return derived features only."""
    aliases = names_for(symbol, name)
    lines = re.split(r"(?<=[!?])\s+|(?<!\bRs\.)(?<=\.)\s+|[\r\n]+", text, flags=re.I)
    lines = [" ".join(s.split()) for s in lines if s.strip()]
    related = [s for s in lines if _matches(s, aliases)
               and not (symbol in OTHER and re.search(OTHER[symbol], _words(s)))]
    if not related and full:
        raise ValueError("No direct company match. Check the company name in the text.")
    labels = [classify(s, aliases) for s in related]
    signals = {sig for _, sig in labels}
    risk = bool(signals & {"Risk to check", "Mixed"})
    benefit = bool(signals & {"Potential support", "Mixed"})
    # A later qualification can refer to the event without repeating the issuer.
    caveat = bool(RESOLUTION.search(text) or ANONYMOUS.search(text) or any(QUALIFIER.search(s) for s in related))
    if caveat or "Unconfirmed" in signals:
        signal = "Unconfirmed"
    elif risk and benefit:
        signal = "Mixed"
    elif risk or benefit:
        signal = "Risk to check" if risk else "Potential support"
    else:
        signal = "Context"
    topics = list(dict.fromkeys(topic for topic, _ in labels if topic != "Context"))
    timing = horizon(" ".join(related))
    impact = estimate(related, signal, revenue, aliases)
    if impact.get("duration") and timing == "Timing unclear":
        timing = horizon(f"{impact['duration']} months")
    factors = {"Company named": 25 if related else 0, "Recognised business event": 25 if topics else 0,
               "Clear directional cue": 25 if signal in {"Risk to check", "Potential support"} else 0,
               "Published within 72 hours": 15 if timedelta(0) <= now - published <= timedelta(hours=SCREEN_HOURS) else 0,
               "Timing mentioned": 10 if timing != "Timing unclear" else 0}
    return dict(mode="Article" if full else "Headline", signal=signal, topics=topics,
                sentences=len(lines), matched=len(related), relevance=sum(factors.values()), factors=factors,
                source=provenance(symbol, source, text), horizon=timing, published=published,
                impact=impact, check=CHECKS[topics[0] if topics else "Context"],
                caution="Possible dispute, resolution or attribution issue. Check the latest disclosure." if caveat else "")


def article(record, symbol, name, now, revenue):
    if not isinstance(record, dict) or record.get("permitted") is not True:
        raise ValueError("Confirm permission to analyse this text locally.")
    if record.get("symbol") != symbol:
        raise ValueError("The article symbol must match the reviewed company.")
    text, source = record.get("text"), record.get("source")
    if not isinstance(text, str) or not text.strip() or len(text.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Provide non-empty article text within the size limit.")
    if not isinstance(source, str) or not domain(source) or domain(source) == "news.google.com":
        raise ValueError("Use the original publisher’s HTTPS address.")
    try:
        published = datetime.fromisoformat(record["published"].replace("Z", "+00:00"))
        if published.tzinfo is None or not now - WINDOW <= published <= now:
            raise ValueError
    except (AttributeError, TypeError, KeyError, ValueError, OverflowError):
        raise ValueError("Provide a publication time with time zone from the last seven days.") from None
    return analyse(symbol, name, text, source, published, now, revenue, full=True)


def private_articles(symbol, name, now, revenue, root=ARTICLES):
    """Optional, user-managed licensed inputs. Never persist or echo their contents."""
    folder = root / symbol
    if root.is_symlink() or folder.is_symlink() or not folder.is_dir():
        return (), 0
    rows, seen, skipped = [], set(), 0
    for path in sorted(folder.glob("*.json")):
        try:
            if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
                raise ValueError
            raw = json.loads(path.read_text(encoding="utf-8"))
            assessment = article(raw, symbol, name, now, revenue)
            key = raw["source"].split("#", 1)[0]
            if key in seen:
                raise ValueError
            seen.add(key)
            rows.append(assessment)
        except (ValueError, OSError, RecursionError):
            skipped += 1
    return tuple(sorted(rows, key=lambda r: r["published"], reverse=True)), skipped
