"""Company-specific headline evidence. No article downloads, ratings or price targets."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import re
from urllib.parse import urlencode, urlsplit
import xml.etree.ElementTree as ET

from .market import Unavailable, fetch

WINDOW = timedelta(days=7)
HEADLINE_VERSION = "headline-v3"
ALIASES = {
    "SUNPHARMA": ("Sun Pharma",), "TATACONSUM": ("Tata Consumer",),
    "TCS": ("TCS",), "HCLTECH": ("HCLTech", "HCL Tech"), "RELIANCE": ("RIL",),
    "LT": ("L&T",), "M&M": ("M&M",), "SBIN": ("SBI",), "ITC": ("ITC",),
    "HINDUNILVR": ("HUL",), "BHARTIARTL": ("Airtel",), "WIPRO": ("Wipro",),
}
# Patterns describe questions to check. Direction is deliberately conservative.
RULES = (
    ("Regulation", r"penalt(?:y|ies)|fined|probe|lawsuit|investigation|fraud|tax demand|recall|sanction|ban|show cause",
     "Check the filing for the amount, status and potential cash cost."),
    ("Operations", r"shutdown|outage|strike|disruption|explosion|breach|fire|layoffs?",
     "Check delivery delays, downtime and remediation costs."),
    ("Orders", r"contracts?|orders?|tender|deals?|mandate",
     "Identify buyer and supplier, delivery dates and costs before inferring a sales impact."),
    ("Earnings", r"earnings|revenue|sales|profit|guidance|results|margin|losses?|pat|ebitda",
     "Check the comparison period, operating margin and exceptional items."),
    ("Investment", r"acqui\w+|merger|stake|invests?|investment|expands?|expansion|capex|partnership|launch\w*|divest\w*",
     "Check funding needs and the timing of any new cash flow."),
    ("Capital", r"dividends?|buyback|rights issue|bonus issue|stock split|fundrais\w*",
     "Check the payout, share count and ex-date before interpreting price changes."),
    ("Leadership", r"resigns?|resignation|steps down|ceo|cfo|chief executive|appoint\w*",
     "Check the effective date and any change to guidance."),
)
CHECKS = {topic: question for topic, _, question in RULES}
CHECKS["Context"] = "Look for a dated company disclosure before drawing a conclusion."
OPINION = re.compile(r"\b(?:price target|target price|should you|buy or sell|stocks? to (?:buy|watch)|"
                     r"technical analysis|brokerage|analysts?|top picks?|multibagger|rating|buy call|"
                     r"buy,? sell or hold|predicts? .{0,20}% gains?|betting on these)\b", re.I)
BOILERPLATE = re.compile(r"\b(?:stock price, news|share price (?:today|live)|live updates?|"
                         r"open interest|option chain|(?:put|call) (?:options?|contracts?)|(?:above|below) strike|strike price|"
                         r"stock price today|share price target|52.week (?:high|low)|historical prices)\b", re.I)
UNCERTAIN = re.compile(r"\b(?:not|no|never|denies|denied|deny|unlikely|may|might|could|rumou?rs?|"
                       r"plans?|eyes?|weighs?|expected|consider\w*|talks|reportedly|likely|preview|seeks?|"
                       r"quash\w*|withdraw\w*|dismiss\w*|overturn\w*|cleared|avoids?|refutes?)\b|\?", re.I)
# Require a direct grammatical subject for a directional label. Ambiguity stays visible.
SUBJECT = r"\bissuer (?:s )?(?:(?:limited|ltd|has|q[1-4]|fy[0-9]+|quarterly|consolidated|net|reports?|posts?|a|an) ){0,5}"
DECLINE = re.compile(r"\b(?:profits?|revenue|sales|margins?|pat) (?:fell|fall\w*|drop\w*|declin\w*|slip\w*|down|plung\w*)\b")
INCREASE = re.compile(r"\b(?:profits?|revenue|sales|margins?|pat) (?:rose|grew|ris\w*|surge\w*|grow\w*|up|jump\w*|climb\w*)\b")
RISK = re.compile(SUBJECT + r"(?:(?:faces |gets |receives |under |hit by |served |a |rs |crore |[0-9]+ ){0,7}"
                  r"(?:fined|fraud|shutdown|outage|tax demand|penalt(?:y|ies)|investigation|"
                  r"probe|lawsuit|recall|show cause|breach|layoffs?|cuts? guidance|loses? (?:a )?contract)|"
                  + DECLINE.pattern + r")\b")
SUPPORT = re.compile(SUBJECT + r"(?:(?:wins?|won|bags?|bagged|secures?|secured|lands?|landed)\b.{0,55}\b(?:orders?|contracts?|deals?|mandate)|"
                     r"raises? guidance|" + INCREASE.pattern + r")\b")
OTHER = {
    "SUNPHARMA": r"\bsun pharma(?:ceutical)? advanced research\b",
    "M&M": r"(?:mahindra and mahindra|m and m) (?:financial|finance)|"
           r"\b(?:cand(?:y|ies)|chocolates?|mars wrigley|hackettstown|peanuts?|confectionery|snacks?)\b",
    "SBIN": r"sbi (?:life|cards?|mutual|general)|sbi mf",
    "TCS": r"tcs (?:london |new york )?marathon|tax collected at source",
    "ITC": r"itc hotels|input tax credit",
    "HDFCBANK": r"hdfc bank subsidiary",
    "LT": r"l and t (?:finance|technology|tech services|mutual|semiconductor)",
}
CONFLICT = re.compile(r"\b(?:despite|but|irregularities|while|amid|however|allegations|recap|whereas)\b", re.I)


@dataclass(frozen=True)
class Item:
    published: datetime
    title: str
    publisher: str
    url: str
    topic: str
    signal: str
    source_url: str = ""


@dataclass(frozen=True)
class News:
    items: tuple
    source: str
    duplicates: int
    excluded: int


def _words(text):
    return " ".join(re.findall(r"[^\W_]+", text.casefold().replace("&", " and ").replace("’", "")))


def names_for(symbol, name):
    primary = re.sub(r"\s+(?:Ltd\.?|Limited)$", "", name, flags=re.I).strip()
    return tuple(dict.fromkeys((primary, *ALIASES.get(symbol, ()))))


def _matches(title, aliases):
    text = " " + _words(title) + " "
    for name in aliases:
        term = _words(name)
        if not term or " " + term + " " not in text:
            continue
        if len(term) < 4 and not re.search(r"(?<!\w)" + re.escape(name.upper()) + r"(?!\w)", title):
            continue
        return True
    return False


def _ambiguous_symbol(symbol, title):
    """A short alias may also denote a product, a town event or a different issuer."""
    text = _words(title)
    if symbol in OTHER and re.search(OTHER[symbol], text):
        return True
    if symbol == "M&M" and "mahindra" not in text:
        return not re.search(r"\b(?:tractors?|suvs?|autos?|automotive|vehicles?|evs?|"
                             r"nse|bse|sensex|nifty|crore|rs|pat|earnings|profits?|revenue|sales|"
                             r"margins?|orders?|contracts?|guidance)\b", text)
    return False


def classify(title, aliases):
    text = _words(title)
    for alias in sorted(aliases, key=len, reverse=True):
        text = re.sub(r"\b" + re.escape(_words(alias)) + r"\b", "issuer", text)
    topic = next((label for label, pattern, _ in RULES
                  if re.search(r"\b(?:" + pattern + r")\b", title, re.I)), "Context")
    if UNCERTAIN.search(title):
        return topic, "Unconfirmed"
    risk, support = bool(RISK.search(text)), bool(SUPPORT.search(text))
    if (risk or support) and CONFLICT.search(title):
        return topic, "Mixed"
    if (risk and support) or (risk and INCREASE.search(text)) or (support and DECLINE.search(text)):
        return topic, "Mixed"
    if risk:
        return topic, "Risk to check"
    if support:
        return topic, "Potential support"
    return topic, "Context"


def _signature(title, aliases):
    text = " " + _words(title) + " "
    for name in aliases:
        text = text.replace(" " + _words(name) + " ", " ")
    return frozenset(text.split()) - {"a", "an", "in", "at", "by", "the", "on", "of", "for", "to", "and"}


def _duplicates(item, words, kept):
    for other, previous in kept:
        if other.url == item.url or _words(item.title) == _words(other.title):
            return True
        if (other.published - item.published > timedelta(hours=48)
                or other.topic != item.topic or other.signal != item.signal):
            continue
        if {w for w in words if w.isdigit()} != {w for w in previous if w.isdigit()}:
            continue
        if len(words & previous) >= 3 and len(words & previous) / len(words | previous) >= 0.65:
            return True
    return False


def parse_feed(body, aliases, now, url, symbol):
    if re.search(r"<!DOCTYPE|<!ENTITY", body, re.I):
        raise Unavailable("Unsupported news document.")
    try:
        channel = ET.fromstring(body).find("channel")
    except ET.ParseError as exc:
        raise Unavailable("News feed could not be read.") from exc
    if channel is None:
        raise Unavailable("News feed did not contain an RSS channel.")
    rows = channel.findall("item")
    relevant = []
    valid = 0
    for row in rows:
        try:
            instant = parsedate_to_datetime(row.findtext("pubDate", ""))
            if instant.tzinfo is None:
                continue
            published = instant.astimezone(timezone.utc)
            link = row.findtext("link", "").strip()
            parts = urlsplit(link)
            if (parts.scheme != "https" or parts.netloc != "news.google.com"
                    or not parts.path.startswith(("/rss/articles/", "/articles/", "/read/"))
                    or not link.isascii() or not link.isprintable() or re.search(r'[\s()<>"]', link)):
                continue
        except (TypeError, ValueError, OverflowError):
            continue
        publisher = " ".join(row.findtext("source", "").split())
        title = " ".join(row.findtext("title", "").removesuffix(" - " + publisher).split())
        if not title or not publisher or len(title) > 400 or len(publisher) > 120:
            continue
        valid += 1
        if (not now - WINDOW <= published <= now or not _matches(title, aliases)
                or _ambiguous_symbol(symbol, title)
                or OPINION.search(title) or BOILERPLATE.search(title)):
            continue
        source = row.find("source")
        relevant.append(Item(published, title, publisher, link, *classify(title, aliases),
                             source.attrib.get("url", "") if source is not None else ""))
    if rows and not valid:
        raise Unavailable("No readable timestamped items in returned feed.")
    kept = []
    for item in sorted(relevant, key=lambda i: (i.published, i.url), reverse=True):
        words = _signature(item.title, aliases)
        if not _duplicates(item, words, kept):
            kept.append((item, words))
    return News(tuple(i for i, _ in kept), url, len(relevant) - len(kept), len(rows) - len(relevant))


def headlines(symbol, name, now, get=fetch):
    names = names_for(symbol, name)
    query = " OR ".join('"' + alias.replace('"', '') + '"' for alias in names)
    url = "https://news.google.com/rss/search?" + urlencode(
        {"q": query + " when:7d", "hl": "en-IN", "gl": "IN", "ceid": "IN:en"})
    return parse_feed(get(url), names, now, url, symbol)


def selected(items):
    """Make the headline evidence used by the judgement fully visible."""
    latest = items[:2]
    rest = sorted(items[2:], key=lambda i: (i.signal not in {"Risk to check", "Mixed", "Potential support"},
                                            i.topic == "Context"))
    visible = list(latest)
    for item in rest:
        if len(visible) == 6:
            break
        if item.signal in {"Context", "Unconfirmed"} and any(x.topic == item.topic for x in visible):
            continue
        visible.append(item)
    return tuple(visible)


# Compare a conservative screen with the original vote on the very same headlines.
# Never change the input to owner-direction-v1 or infer importance from story counts.
SCREEN_VERSION = "news-screen-v1"
SCREEN_HOURS = 72
QUALIFIER = re.compile(
    r"\b(?:alleged|allegedly|possible|potential|unverified|speculation|reportedly|"
    r"appeal\w*|disput\w*|challeng\w*|revers\w*|relief|stay(?:ed|s)?|"
    r"set aside|resolv\w*|resum\w*|restor\w*|settle\w*|cancel\w*|lifted|"
    r"historic\w*|last year|previously|subsidiary|unit|arm)\b", re.I)
GUIDANCE = re.compile(r"\b(?:raises?|cuts?) guidance\b", re.I)
EVENT = re.compile(
    r"\b(?:(?:wins?|won|bags?|bagged|secures?|secured|lands?|landed|loses?)\b.{0,55}\b(?:contracts?|orders?|deals?|mandate)|"
    r"fined|fraud|shutdown|outage|tax demand|penalt(?:y|ies)|investigation|probe|lawsuit|"
    r"recall|show cause|breach|layoffs?)\b", re.I)


def news_vote(items):
    signals = {item.signal for item in items}
    good = bool(signals & {"Potential support", "Mixed"})
    bad = bool(signals & {"Risk to check", "Mixed"})
    return int(good) - int(bad) if good or bad else None


def screen_reason(item, now):
    """Explain inclusion without assigning an estimated impact size."""
    if item.signal == "Unconfirmed":
        return None, "The wording is uncertain or negated."
    if item.signal == "Context":
        return None, "No direct directional claim about this company was recognised."
    if not timedelta(0) <= now - item.published <= timedelta(hours=SCREEN_HOURS):
        return None, "Outside the shorter publication window."
    if QUALIFIER.search(item.title):
        return None, "Timing, company role or resolution needs verification."
    if item.signal == "Mixed":
        return 0, "Competing cues in one headline block a directional vote."
    if not (GUIDANCE.search(item.title) or EVENT.search(item.title)):
        return None, "No direct order, operating incident, regulatory risk or guidance change."
    if item.signal == "Risk to check":
        return -1, "A direct risk may reduce margin. Check the amount and timing."
    if item.signal == "Potential support":
        return 1, "A reported benefit may help margin. Check delivery costs and timing."
    return None, "No eligible direction."


def vote_summary(feed):
    """Keep enough information to explain an abstention after the feed changes."""
    if feed is None:
        return dict(reason="News source unavailable. No headlines could be assessed.", rules=HEADLINE_VERSION,
                    received=None, retained=None, reviewed=0)
    items = selected(feed.items)
    counts = {key: sum(i.signal == label for i in items) for key, label in (
        ("context", "Context"), ("uncertain", "Unconfirmed"), ("risk", "Risk to check"),
        ("support", "Potential support"), ("mixed", "Mixed"))}
    received = len(feed.items) + feed.duplicates + feed.excluded
    vote = news_vote(items)
    if not received:
        reason = "The news source returned no headlines."
    elif not items:
        reason = f"None of the {received} returned entries passed the time, issuer and content checks."
    elif vote is None:
        reason = (f"{len(items)} reviewed · {counts['context']} context only · "
                  f"{counts['uncertain']} unconfirmed. No clear risk or support signal.")
    elif vote == 0:
        reason = "Both risk and support cues were present. Stable is an active vote."
    elif vote == 1:
        reason = "The selected headlines contained potential support and no opposing risk signal."
    else:
        reason = "The selected headlines contained a potential risk and no opposing support signal."
    return dict(reason=reason, rules=HEADLINE_VERSION, received=received, retained=len(feed.items), reviewed=len(items),
                duplicates=feed.duplicates, excluded=feed.excluded, **counts)


def news_evidence(feed, now):
    """Return an auditable current review. Only aggregate signals may be frozen."""
    items = selected(feed.items) if feed else ()
    rows = []
    for item in items:
        vote, reason = screen_reason(item, now)
        rows.append(dict(vote=vote, reason=reason, check=CHECKS[item.topic]))
    votes = {row["vote"] for row in rows if row["vote"] is not None}
    if not feed:
        reason = "News source unavailable."
    elif not votes:
        reason = "No displayed headline passed the shorter screen."
    elif 0 in votes or len(votes) > 1:
        reason = "Conflicting evidence. The screened rule abstains."
    else:
        reason = "Eligible headlines point in one direction. Repeated reports add no weight."
    trial = 1 if votes == {1} else -1 if votes == {-1} else None
    return dict(version=SCREEN_VERSION, hours=SCREEN_HOURS, original=news_vote(items),
                summary=vote_summary(feed),
                trial=trial, reason=reason, rows=rows)
