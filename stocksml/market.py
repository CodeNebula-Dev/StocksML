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


def tls_context():
    """Use the system trust store on Python installations with no bundled CAs."""
    context = ssl.create_default_context()
    if not context.get_ca_certs() and Path("/etc/ssl/cert.pem").is_file():
        context.load_verify_locations(cafile="/etc/ssl/cert.pem")
    return context


def fetch(url, *, results_key=None):
    """Retrieve a bounded response from a fixed provider with certificate checks."""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc not in HOSTS:
        raise Unavailable("Unsupported provider.")
    try:
        opener = build_opener(SameOrigin(), HTTPSHandler(context=tls_context()))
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
    annual: Optional[dict] = None
    bank: Optional[dict] = None


@dataclass(frozen=True)
class Prices:
    end: date
    close: D
    change20: Optional[D]
    volume_ratio: Optional[D]
    source: str


class _CompanyPage(HTMLParser):
    """Keep each statement's header, units and date columns together."""

    def __init__(self):
        super().__init__()
        self.name = []
        self.identifiers = set()
        self.sections = {key: ([], []) for key in ("quarters", "profit-loss", "balance-sheet", "ratios")}
        self.section = None
        self.in_name = self.in_table = self.in_summary = False
        self.summary_row = None
        self.books = []
        self.row = self.cell = None
        self.anchor = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1" and not self.name:
            self.in_name = True
        elif tag == "a":
            self.anchor = []
        elif tag == "ul" and attrs.get("id") == "top-ratios":
            self.in_summary = True
        elif tag == "li" and self.in_summary:
            self.summary_row = []
        elif tag == "section":
            self.section = self.sections.get(attrs.get("id"))
        elif tag == "table" and self.section and "data-table" in (attrs.get("class") or "").split():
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
        if self.summary_row is not None:
            self.summary_row.append(data)
        if self.section and not self.in_table:
            self.section[0].append(data)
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
        elif tag == "li" and self.summary_row is not None:
            text = " ".join(" ".join(self.summary_row).split())
            match = re.fullmatch(r"Book Value\s*₹\s*(\S+)", text, re.I)
            if match:
                self.books.append(match[1])
            self.summary_row = None
        elif tag == "ul":
            self.in_summary = False
        elif tag in ("td", "th") and self.cell is not None:
            self.row.append(self.date_key or " ".join(" ".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None and self.section:
            self.section[1].append(self.row)
            self.row = None
        elif tag == "table":
            self.in_table = False
        elif tag == "section":
            self.section = None


def _amount(value):
    clean = value.strip().replace("−", "-")
    if not re.fullmatch(r"-?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{2})*,[0-9]{3}|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?", clean):
        raise ValueError("Missing or malformed amount")
    return D(clean.replace(",", ""))


def _statement_inputs(page, today, bank_scope=None):
    """Read optional public tables independently. Never align years by position."""
    def statement(key, fields):
        intro, rows = page.sections[key]
        heading = " ".join(" ".join(intro).split())
        scope = re.search(r"\b(Standalone|Consolidated)\b", heading, re.I)
        if not rows or not scope or scope[1].casefold() != (bank_scope or "Consolidated").casefold():
            return {}
        if key != "ratios" and not re.search(r"\b(?:Standalone|Consolidated) Figures in Rs\.? Crores\b", heading, re.I):
            return {}
        dates = rows[0][1:]
        if not dates or len(dates) != len(set(dates)):
            return {}
        for value in dates:
            if value == "TTM" and key == "profit-loss":
                continue
            try:
                day = date.fromisoformat(value)
            except ValueError:
                return {}
            if day.year < 1900 or day > today or day.day != calendar.monthrange(day.year, day.month)[1]:
                return {}
        result = {key: {} for key in dates}
        seen = set()
        for row in rows[1:]:
            if not row:
                continue
            name = fields.get(row[0].rstrip(" +").casefold())
            if not name:
                continue
            if name in seen:
                return {}
            seen.add(name)
            if len(row) != len(dates)+1:
                continue
            for day, raw in zip(dates, row[1:]):
                if name in ("roce", "gnpa", "nnpa", "crar", "pcr", "nim", "roa"):
                    if not raw.endswith("%"):
                        continue
                    raw = raw[:-1]
                try:
                    result[day][name] = _amount(raw)
                except ValueError:
                    pass
        return result

    if bank_scope:
        annual = statement("profit-loss", {"net profit": "profit", "net interest margin %": "nim",
                                           "return on assets %": "roa"})
        annual.pop("TTM", None)
        return dict(years=annual,
                    quarters=statement("quarters", {"gross npa %": "gnpa", "net npa %": "nnpa",
                                                     "capital adequacy ratio %": "crar",
                                                     "provision coverage ratio %": "pcr"}),
                    balances=statement("balance-sheet", {"total assets": "assets", "deposits": "deposits",
                                                         "advances": "loans", "gross advances": "loans"}))
    income = statement("profit-loss", {"sales": "sales", "revenue": "sales", "net profit": "profit",
                                       "eps in rs": "eps"})
    balance = statement("balance-sheet", {"equity capital": "capital", "reserves": "reserves",
                                         "borrowings": "debt"})
    ratios = statement("ratios", {"roce %": "roce"})
    ttm = income.pop("TTM", {})
    for day, row in income.items():
        row.update(balance.get(day, {}))
        row.update(ratios.get(day, {}))
        if "capital" in row and "reserves" in row:
            row["equity"] = row["total_equity"] = row["capital"] + row["reserves"]
    try:
        book = _amount(page.books[0]) if len(page.books) == 1 else None
    except ValueError:
        book = None
    return dict(years=income, ttm_eps=ttm.get("eps"), book=book)


def parse_financials(body, symbol, url, today):
    page = _CompanyPage()
    page.feed(body)
    page.close()
    name = " ".join(" ".join(page.name).split())
    if page.identifiers != {symbol} or not name:
        raise Unavailable("Unable to verify the exact NSE symbol on the company page.")
    intro, rows = page.sections["quarters"]
    heading = " ".join(" ".join(intro).split())
    scope = re.search(r"\b(Consolidated|Standalone) Figures in Rs\.? Crores\b", heading, re.I)
    if not scope or not rows:
        raise Unavailable("Quarterly scope, units or table unavailable.")
    fields = {}
    for row in rows[1:]:
        if row:
            label = row[0].rstrip(" +").casefold()
            if label in ("sales", "revenue", "net profit") and label in fields:
                raise Unavailable("Ambiguous financial table.")
            fields[label] = row[1:]
    dates = rows[0][1:]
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
    # A financing-profit or NPA row also occurs for non-bank lenders.
    financing = "financing profit" in fields or "gross npa %" in fields
    bank = financing and bool(re.search(r"\bbank\b", name, re.I))
    basis = scope[1].title()
    statements = _statement_inputs(page, today, basis if bank else None)
    return Financials(name, basis, tuple(sorted(periods, key=lambda q: q.end)),
                      url, financing, tuple(sorted(missing)), None if bank else statements,
                      statements if bank else None)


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
    data = parse_financials(body, symbol, url, today)
    if data.bank is not None and url != base and data.scope == "Consolidated":
        # Use a single issuer scope for the entire bank review, including the chart.
        try:
            standalone = parse_financials(get(base), symbol, base, today)
            if (standalone.bank is not None and standalone.scope == "Standalone"
                    and standalone.quarters[-1].end >= data.quarters[-1].end):
                return standalone
        except (Unavailable, OSError):
            pass
    return data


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
