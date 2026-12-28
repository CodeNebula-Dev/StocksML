"""Open StocksML locally, or check eligible results once with --check."""

import argparse
from dataclasses import asdict
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from getpass import getpass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
import webbrowser

from .feedback import ROOT, advance
from .judgement import IST, Review, _growth, _periods, _profit_change, persistence, synthesis
from .ledger import encode
from .market import Financials, Prices, Quarter, nse_symbol
from .news import Item, News, selected
from .outcomes import Result
from .tracker import Tracker

WEB = Path(__file__).with_name("web")
FILES = {"/": (WEB / "index.html", "text/html"), "/app.js": (WEB / "app.js", "text/javascript"),
         "/app.css": (WEB / "app.css", "text/css"),
         "/softmax": (ROOT / "Model" / "softmax-lab.html", "text/html")}


def present(view, state, company, demo=False):
    label, evidence, context, check = synthesis(view)
    data, market, feed = view.financials, view.prices, view.news
    result = dict(symbol=view.symbol, observed=view.observed, label=label, evidence=evidence,
                  context=context, check=check, issues=view.issues, demo=demo, company=company,
                  state=state, effect=persistence(view), quarters=[], coverage=None, stories=[])
    if data:
        year, _, _, prior, latest = _periods(data)
        result.update(name=data.name, scope=data.scope, source=data.source, missing=data.missing,
                      quarters=[dict(**asdict(q), margin=q.margin) for q in data.quarters])
        for key, baseline in (("yoy", year), ("qoq", prior)):
            if baseline:
                result[key] = dict(revenue=_growth(latest.revenue, baseline.revenue),
                                   profit=_profit_change(latest, baseline),
                                   gap=latest.margin - baseline.margin)
    if market:
        stale = (view.observed.date() - market.end).days > 7
        result["market"] = dict(**asdict(market), stale=stale)
        if stale:
            result["market"].update(change20=None, volume_ratio=None)
    if feed:
        result["coverage"] = dict(total=len(feed.items), removed=feed.duplicates,
                                  excluded=feed.excluded, source=feed.source)
        result["stories"] = [dict(asdict(x), published=x.published.astimezone(IST))
                             for x in selected(feed.items)]
    return result


def example(revealed=False):
    """A deterministic two-step walkthrough, isolated from every real forecast."""
    dates = ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31"]
    revenue = (800, 900, 920, 970, 1000, 1100)
    margins = ("8", "8.5", "9.2", "9.5", "10", "9")
    quarters = tuple(Quarter(date.fromisoformat(day), D(r), D(m) * r / 100)
                     for day, r, m in zip(dates, revenue, margins))
    with TemporaryDirectory() as folder:
        for step in range(1 + int(revealed)):
            now = datetime(2026, (1, 4)[step], 23, 18, 15, tzinfo=IST)
            data = Financials("Harbour Works", "Consolidated", quarters[:5 + step], "", False, ())
            market = Prices(now.date(), D("386.40") + 4*step, D("4.7"), D("1.23"), "")
            stories = (
                Item(now - timedelta(hours=3), ("Harbour Works faces a tax demand",
                     "Harbour Works reports an outage")[step], "Example bulletin", "",
                     ("Regulation", "Operations")[step], "Risk to check"),
                Item(now - timedelta(days=2), "Harbour Works plans factory expansion",
                     "Example bulletin", "", "Investment", "Unconfirmed"))
            view = Review("HARBOUR", now, data, market, News(stories, "", 2, 3), {})
            outcome = Result("HARBOUR", dates[4 + step], now.date().isoformat(),
                             D(margins[4 + step]), "Fictional statement")
            company = advance(Path(folder) / "walkthrough.sqlite3", now, [outcome], view)["HARBOUR"]
        return present(view, None, company, True)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _local(self):
        return self.headers.get("Host") == self.server.address and self.headers.get(
            "Origin", self.server.origin) == self.server.origin

    def _reply(self, payload, status=200, content_type="application/json"):
        body = payload if isinstance(payload, bytes) else encode(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        script = "'unsafe-inline'" if self.path == "/softmax" else "'self'"
        self.send_header("Content-Security-Policy", "default-src 'none'; connect-src 'self'; "
                         f"script-src {script}; style-src 'self' 'unsafe-inline'; "
                         "frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._local():
            return self._reply({}, 403)
        if self.path in FILES:
            path, mime = FILES[self.path]
            return self._reply(path.read_bytes(), content_type=mime)
        if self.path == "/api/status":
            return self._reply(self.server.tracker.status())
        if self.path in ("/api/example", "/api/example/result"):
            return self._reply(example(self.path.endswith("/result")))
        self._reply({}, 404)

    def do_POST(self):
        if not self._local() or self.headers.get("Origin") != self.server.origin:
            return self._reply({}, 403)
        if self.path != "/api/review":
            return self._reply({}, 404)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= 256:
                raise ValueError
            form = json.loads(self.rfile.read(size))
            symbol = nse_symbol(form["symbol"])
        except (ValueError, KeyError, TypeError, AttributeError):
            return self._reply({"error": "Enter one NSE ticker such as INFY or M&M."}, 400)
        try:
            self._reply(present(*self.server.tracker.review(symbol)))
        except (ValueError, ArithmeticError, OSError):
            self._reply({"error": "Review incomplete. Check your sources and try again."}, 503)


def server(tracker, port):
    http = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    http.address = "127.0.0.1:" + str(http.server_port)
    http.origin = "http://" + http.address
    http.tracker = tracker
    return http


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--check", action="store_true", help="Check tracked outcomes once and exit")
    parser.add_argument("--ask-key", action="store_true", help="Enter a TejHQ results key privately for this session")
    args = parser.parse_args()
    key = getpass("TejHQ results key (hidden) · ").strip() if args.ask_key else None
    tracker = Tracker(key=key)
    if args.check:
        state = tracker.maintain()
        print(encode(state))
        return int(bool(state["warnings"]))
    stop = Event()
    with server(tracker, args.port) as http:
        tracker.maintain()
        Thread(target=tracker.poll, args=(stop,), daemon=True).start()
        print("StocksML · " + http.origin + " · Ctrl+C to stop", flush=True)
        if not args.no_browser:
            webbrowser.open(http.origin)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()


if __name__ == "__main__":
    raise SystemExit(main())
