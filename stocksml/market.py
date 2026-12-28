"""One-company, present-day market observations. No writes to the replay archive."""

import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal as D
from html.parser import HTMLParser
from http.client import HTTPException
import json
from pathlib import Path
import re
import ssl
from typing import Optional
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, HTTPSHandler, Request

LIMIT = 4 * 1024 * 1024
HOSTS = {"www.screener.in", "api.tejhq.dev", "news.google.com"}


class Unavailable(ValueError):
    """A provider did not give usable evidence."""


def nse_symbol(raw):
    symbol = raw.strip().upper().removeprefix("NSE:").removesuffix(".NS")
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9&-]{0,29}", symbol):
        raise ValueError("Enter one NSE equity symbol, for example INFY or M&M.")
    return symbol


class SameOrigin(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != "https" or target.netloc != urlsplit(req.full_url).netloc:
            raise Unavailable("Unexpected redirect from provider.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, *, results_key=None):
    """Retrieve a bounded response from a fixed provider with certificate checks."""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc not in HOSTS:
        raise Unavailable("Unsupported provider.")
    try:
        context = ssl.create_default_context()
        if not context.get_ca_certs() and Path("/etc/ssl/cert.pem").is_file():
            context.load_verify_locations(cafile="/etc/ssl/cert.pem")
        opener = build_opener(SameOrigin(), HTTPSHandler(context=context))
        req = Request(url, headers={"User-Agent": "StocksML/1.0 (personal quarterly research)",
                                    "Accept-Encoding": "identity"})
        if results_key:
            if parsed.netloc != "api.tejhq.dev" or parsed.path != "/v1/results":
                raise Unavailable("Unexpected quarterly results endpoint.")
            # Never forward credentials on a redirect, even on the same host.
            req.add_unredirected_header("Authorization", "Bearer " + results_key)
        with opener.open(req, timeout=10) as response:
            raw = response.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise Unavailable("Response exceeds size limit.")
        return raw.decode("utf-8-sig")
    except HTTPError as exc:
        raise Unavailable(f"HTTP {exc.code} from {parsed.hostname}.") from exc
    except (OSError, HTTPException, UnicodeError) as exc:
        raise Unavailable(f"Connection or decoding failure at {parsed.hostname}.") from exc


@dataclass(frozen=True)
class Quarter:
    end: date
    revenue: D
    profit: D

    @property
    def margin(self):
        return 100 * self.profit / self.revenue


@dataclass(frozen=True)
class Financials:
    name: str
    scope: str
    quarters: tuple
    source: str
    financing: bool
    missing: tuple


@dataclass(frozen=True)
class Prices:
    end: date
    close: D
    change20: Optional[D]
    volume_ratio: Optional[D]
    source: str


class _CompanyPage(HTMLParser):
    """Restrict the extraction to the issuer header and quarterly results table."""

    def __init__(self):
        super().__init__()
        self.name = []
        self.identifiers = set()
        self.section_text = []
        self.rows = []
        self.in_name = self.in_quarters = self.in_table = False
        self.row = self.cell = None
        self.anchor = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1" and not self.name:
            self.in_name = True
        elif tag == "a":
            self.anchor = []
        elif tag == "section" and attrs.get("id") == "quarters":
            self.in_quarters = True
        elif tag == "table" and self.in_quarters and "data-table" in (attrs.get("class") or "").split():
            self.in_table = True
        elif tag == "tr" and self.in_table:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
            self.date_key = attrs.get("data-date-key") if tag == "th" else None

    def handle_data(self, data):
        if self.in_name:
            self.name.append(data)
        if self.anchor is not None:
            self.anchor.append(data)
        if self.in_quarters and not self.in_table:
            self.section_text.append(data)
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "h1":
            self.in_name = False
        elif tag == "a" and self.anchor is not None:
            found = re.fullmatch(r"NSE:\s*([A-Z0-9&-]+)", " ".join(self.anchor).strip())
            if found:
                self.identifiers.add(found[1])
            self.anchor = None
        elif tag in ("td", "th") and self.cell is not None:
            self.row.append(self.date_key or " ".join(" ".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        elif tag == "table":
            self.in_table = False
        elif tag == "section":
            self.in_quarters = False


def _amount(value):
    clean = value.strip().replace("−", "-")
    if not re.fullmatch(r"-?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{2})*,[0-9]{3}|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?", clean):
        raise ValueError("Missing or malformed amount")
    return D(clean.replace(",", ""))


def parse_financials(body, symbol, url, today):
    page = _CompanyPage()
    page.feed(body)
    page.close()
    name = " ".join(" ".join(page.name).split())
    if page.identifiers != {symbol} or not name:
        raise Unavailable("Unable to verify the exact NSE symbol on the company page.")
    heading = " ".join(" ".join(page.section_text).split())
    scope = re.search(r"\b(Consolidated|Standalone) Figures in Rs\.? Crores\b", heading, re.I)
    if not scope or not page.rows:
        raise Unavailable("Quarterly scope, units or table unavailable.")
    fields = {}
    for row in page.rows[1:]:
        if row:
            label = row[0].rstrip(" +").casefold()
            if label in ("sales", "revenue", "net profit") and label in fields:
                raise Unavailable("Ambiguous financial table.")
            fields[label] = row[1:]
    dates = page.rows[0][1:]
    sales = fields.get("sales", fields.get("revenue", []))
    profit = fields.get("net profit", [])
    if not dates or len(dates) != len(sales) or len(dates) != len(profit):
        raise Unavailable("Quarter dates and financial columns do not match.")
    periods, missing, seen = [], [], set()
    for key, revenue, net in zip(dates, sales, profit):
        try:
            end = date.fromisoformat(key)
        except ValueError as error:
            raise Unavailable("Unrecognised quarter label.") from error
        if (end in seen or end.month % 3 or end.day != calendar.monthrange(end.year, end.month)[1]
                or end > today):
            raise Unavailable("Ambiguous, incomplete or future reporting period.")
        seen.add(end)
        try:
            q = Quarter(end, _amount(revenue), _amount(net))
            if q.revenue <= 0:
                raise ValueError("Non-positive denominator")
            periods.append(q)
        except ValueError:
            missing.append(end)
    if not periods:
        raise Unavailable("No usable quarterly revenue and profit pair.")
    return Financials(name, scope[1].title(), tuple(sorted(periods, key=lambda q: q.end)),
                      url, "financing profit" in fields, tuple(sorted(missing)))


def financials(symbol, today, get=fetch):
    base = "https://www.screener.in/company/" + quote(symbol, safe="") + "/"
    url = base + "consolidated/"
    try:
        body = get(url)
    except Unavailable as error:
        if not str(error).startswith("HTTP 404 "):
            raise
        url = base
        body = get(url)
    return parse_financials(body, symbol, url, today)


def prices(symbol, today, get=fetch):
    path = "https://api.tejhq.dev/v1/ohlcv/nse/" + quote(symbol, safe="")
    url = path + "?" + urlencode({"from": today - timedelta(days=90), "to": today})
    raw = get(url)
    try:
        payload = json.loads(raw, parse_float=D)
        meta = payload["meta"]
        if meta["symbol"] != symbol or meta["exchange"] != "NSE":
            raise ValueError("Symbol mismatch")
        history = {}
        for row in payload["data"]:
            day = date.fromisoformat(row["date"])
            if day > today or day < today - timedelta(days=90):
                continue
            close, volume = D(str(row["close"])), D(str(row["volume"]))
            if (day in history or not close.is_finite() or close <= 0
                    or not volume.is_finite() or volume < 0):
                raise ValueError("Invalid close or volume")
            history[day] = (close, volume)
        days = sorted(history)
        last = days[-1]
        close, volume = history[last]
        change = ratio = None
        if len(days) >= 21:
            change = 100 * (close / history[days[-21]][0] - 1)
            base = sum(history[d][1] for d in days[-21:-1]) / 20
            if base:
                ratio = volume / base
        return Prices(last, close, change, ratio, url)
    except (ValueError, KeyError, IndexError, TypeError, ArithmeticError) as error:
        raise Unavailable("Missing or invalid NSE closing-price history.") from error
