"""Open StocksML locally, or check eligible results once with --check."""

import argparse
from dataclasses import asdict
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import errno
from getpass import getpass
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from threading import Event, Thread
import webbrowser

from .adaptive import INITIAL
from . import amounts, eps, sectors, selection_live, targets, transfer_live
from .banking import reviewed as reviewed_bank
from .feedback import CONFIG, ROOT, advance, combine, context_forecast, learn, sign
from .judgement import IST, Review, _growth, _periods, _profit_change, persistence, research, synthesis
from .ledger import encode
from .market import Financials, Prices, Quarter, nse_symbol
from .news import Item, News, news_evidence, selected
from .outcomes import Result
from .parameters import reviewed_inputs
from .rates import RATES
from .story import MAX_BYTES, article
from .tracker import NUMERICAL, Tracker

WEB = Path(__file__).with_name("web")
FILES = {"/": (WEB / "index.html", "text/html"), "/app.js": (WEB / "app.js", "text/javascript"),
         "/app.css": (WEB / "app.css", "text/css"),
         "/softmax": (ROOT / "Model" / "softmax-lab.html", "text/html")}


def scenarios(company):
    """What if the latest call receives each possible label? No ledger writes."""
    if not company or not company["history"]:
        return []
    p = company["history"][0]
    before = tuple(map(D, p["score"]["before"] if p["score"] else company["weights"]))
    rows = []
    for rate in RATES:
        for actual in (-1, 0, 1):
            losses, after = learn(before, p["votes"], actual, rate=rate)
            strength = combine(after, p["votes"])
            rows.append(dict(target=p["target"], actual=actual, rate=rate, losses=losses, before=before, after=after,
                             strength=strength, call=sign(strength, D(p["config"]["cutoff"]))))
    return rows


def present(view, state, company, demo=False):
    insight = research(view)
    label, evidence, context, check = synthesis(view, insight["parameters"])
    data, market, feed = view.financials, view.prices, view.news
    result = dict(symbol=view.symbol, observed=view.observed, label=label, evidence=evidence,
                  context=context, check=check, issues=view.issues, demo=demo, company=company,
                  state=state, effect=persistence(view), quarters=[], coverage=None, stories=[],
                  news_review=news_evidence(feed, view.observed), scenarios=scenarios(company),
                  insight=insight, **{key: (state or {}).get(key, {}).get(view.symbol) for key in NUMERICAL})
    if not demo and state and state.get("checked"):
        result["sales_check"] = amounts.sales_check(view, datetime.fromisoformat(state["checked"]),
                                                    result["revenue"])
    if not demo and view.symbol in sectors.SECTORS and view.observed.date() >= sectors.CUTOFF:
        try:
            result["historical"] = sectors.dashboard_results()[view.symbol]
        except (ValueError, OSError, ArithmeticError):
            result["issues"] = dict(result["issues"], historical="Check the archived filings and dates.")
    if demo and not insight["parameters"].get("bank"):
        result["bank_example_available"] = True
        result["context_demo"] = context_example()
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
        result["stories"] = [dict(title=x.title, url=x.url, publisher=x.publisher, topic=x.topic,
                                  signal=x.signal, published=x.published.astimezone(IST))
                             for x in selected(feed.items)]
    return result


def context_example():
    """Separate fictional exercise. Hold all three votes fixed across the two settings."""
    calls, scores, weights = {}, {}, INITIAL
    votes = [1, 1, -1]

    def scenario(issued, screen_vote):
        p = dict(symbol="EXERCISE", issued=issued, weights=weights, votes=votes, config=CONFIG,
                 news_summary=dict(reviewed=1), screen=dict(vote=screen_vote))
        return dict(p, context_trial=context_forecast(p, calls, scores))

    for i, (screen_vote, actual) in enumerate(((None, 1), (-1, -1))):
        calls[i] = scenario(f"2025-{1 + 3*i:02}-23", screen_vote)
        scores[i] = dict(checked=f"2025-{4 + 3*i:02}-23", actual=actual)
        _, weights = learn(weights, votes, actual)
    strength = combine(weights, votes)
    return dict(weights=weights, strength=strength, call=sign(strength, CONFIG["cutoff"]),
                event=scenario("2025-07-23", -1)["context_trial"],
                other=scenario("2025-07-23", None)["context_trial"])


def inspect_article(form, now):
    """Local what-if review with the currently displayed issuer and sales base."""
    symbol = nse_symbol(form["symbol"])
    name = form["company"]
    if not isinstance(name, str) or not name.strip() or len(name) > 200:
        raise ValueError("Choose a company with a verified name first.")
    sales = form.get("revenue")
    if sales is not None and not re.fullmatch(r"[0-9]{1,15}(?:\.[0-9]{1,8})?", str(sales)):
        raise ValueError("Invalid reference revenue.")
    return article(form, symbol, name, now, D(str(sales)) if sales is not None else None)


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
            snapshot = json.loads((WEB.parent / "example-parameters.json").read_text(encoding="utf-8"))
            if step:
                snapshot.update(available_on="2026-04-23", share_basis_through="2026-04-23",
                                ttm_end="2026-03-31", ttm_eps="23.49")
            annual = reviewed_inputs(snapshot, "HARBOUR", now.date())
            data = Financials("Harbour Works", "Consolidated", quarters[:5 + step], "", False, (), annual)
            market = Prices(now.date(), D("386.40") + 4*step, D("4.7"), D("1.23"), "")
            stories = (
                Item(now - timedelta(hours=3), ("Harbour Works faces a tax demand",
                     "Harbour Works reports an outage")[step], "Example bulletin", "",
                     ("Regulation", "Operations")[step], "Risk to check"),
                Item(now - timedelta(days=2), "Harbour Works plans factory expansion",
                     "Example bulletin", "", "Investment", "Unconfirmed"))
            articles = ()
            if step == 0:
                document = dict(symbol="HARBOUR", permitted=True, source="https://example.invalid/bulletin",
                                published=stories[0].published.isoformat(),
                                text="Harbour Works faces a tax demand of ₹5 crore this quarter. "
                                     "Harbour Works will publish a response next week.")
                articles = (article(document, "HARBOUR", data.name, now, quarters[4].revenue),)
            else:
                document = dict(symbol="HARBOUR", permitted=True, source="https://example.invalid/contract",
                                published=now.isoformat(),
                                text="Harbour Works wins a ₹120 crore supply contract over 8 months.")
                articles = (article(document, "HARBOUR", data.name, now, quarters[5].revenue),)
            view = Review("HARBOUR", now, data, market, News(stories, "", 2, 3), {}, articles)
            outcome = Result("HARBOUR", dates[4 + step], now.date().isoformat(),
                             D(margins[4 + step]), "Fictional statement")
            company = advance(Path(folder) / "walkthrough.sqlite3", now, [outcome], view)["HARBOUR"]
            # The first four sum to the illustrative TTM EPS of 22.08. The
            # fifth replaces 4.00 with 5.41, giving the later TTM of 23.49.
            releases = ("2025-04-23", "2025-07-23", "2025-10-23", "2026-01-23", "2026-04-23")
            values = ("4.00", "5.00", "6.00", "7.08", "5.41")
            rows = [targets.Observation("HARBOUR", end, release, D(value), "Fictional filing", "demo")
                    for end, release, value in zip(dates[1:5 + step], releases, values)]
            earnings = targets.advance(Path(folder) / "walkthrough.sqlite3", eps.EPS, "HARBOUR", now,
                                       rows, minimum=dates[4 + step])
            forecasts = {"eps": earnings}
            for spec, attribute in ((amounts.REVENUE, "revenue"), (amounts.PROFIT, "profit")):
                inputs = [targets.Observation("HARBOUR", q.end.isoformat(), release,
                                              getattr(q, attribute), "Fictional filing", amounts.BASIS)
                          for q, release in zip(data.quarters[1:], releases)]
                forecasts[spec.name] = targets.advance(Path(folder) / "walkthrough.sqlite3", spec,
                                                        "HARBOUR", now, inputs, minimum=dates[4 + step],
                                                        compare_trend=spec == amounts.REVENUE)
            # Use the same feedback path in an isolated database. The fictional
            # issuer can see only archive outcomes eligible at this demo step.
            db = Path(folder) / "walkthrough.sqlite3"
            entries = {k: {"HARBOUR": v} for k, v in forecasts.items()}
            shared = transfer_live.advance(db, now, entries, NUMERICAL, {}, {})
            demo_selection = selection_live.advance(db, now, entries, NUMERICAL, shared)
        if revealed:
            # Two alternative outcomes for the same frozen second prediction.
            call = earnings["history"][0]
            earnings["rate_examples"] = [
                dict(actual=value, rate=targets.evaluate(eps.EPS, call, value)["speed"]["rate"])
                for value in (D(5), D(6))]
        return dict(present(view, None, company, True), demo_selection=demo_selection, **forecasts)


def bank_example():
    """Show a complete, synthetic disclosure without creating a company or forecast."""
    now = datetime(2026, 4, 23, 18, 15, tzinfo=IST)
    doc = json.loads((WEB.parent / "example-bank.json").read_text(encoding="utf-8"))
    bank = reviewed_bank(doc, "MEADOWBANK", "Standalone", now.date())
    dates = ("2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31")
    quarters = tuple(Quarter(date.fromisoformat(day), D(revenue), D(profit))
                     for day, revenue, profit in zip(dates, (250, 260, 265, 275, 280), (38, 42, 44, 46, 50)))
    data = Financials("Meadow Bank", "Standalone", quarters, "", True, (), bank=bank)
    view = Review("MEADOWBANK", now, data, None, None, {"news": "No headlines in this exercise.",
                                                        "prices": "No price in this exercise."})
    return present(view, None, None, True)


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
        if self.path == "/api/example/bank":
            return self._reply(bank_example())
        if self.path in ("/api/example", "/api/example/result"):
            return self._reply(example(self.path.endswith("/result")))
        self._reply({}, 404)

    def do_POST(self):
        if not self._local() or self.headers.get("Origin") != self.server.origin:
            return self._reply({}, 403)
        if self.path not in ("/api/review", "/api/article"):
            return self._reply({}, 404)
        is_article = self.path == "/api/article"
        try:
            size = int(self.headers.get("Content-Length", 0))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= (MAX_BYTES if is_article else 256):
                raise ValueError
            form = json.loads(self.rfile.read(size))
            if is_article:
                return self._reply(inspect_article(form, datetime.now(IST)))
            symbol = nse_symbol(form["symbol"])
            refresh = form.get("refresh", False)
            if not isinstance(refresh, bool):
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            if is_article:
                return self._reply({"error": "Check text permissions, company match, original HTTPS source, "
                                    "publication time within seven days and the 256 KiB request limit."}, 400)
            return self._reply({"error": "Enter one NSE ticker such as INFY or M&M."}, 400)
        try:
            self._reply(present(*self.server.tracker.review(symbol, refresh=refresh)))
        except (ValueError, ArithmeticError, OSError):
            self._reply({"error": "Review incomplete. Check your sources and try again."}, 503)


def server(tracker, port):
    http = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    http.address = "127.0.0.1:" + str(http.server_port)
    http.origin = "http://" + http.address
    http.tracker = tracker
    return http


def _is_dashboard(port):
    """Recognise our local page without following redirects or requesting private records."""
    client = HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        expected = FILES["/"][0].read_bytes()
        client.request("GET", "/")
        response = client.getresponse()
        return response.status == 200 and response.read(len(expected) + 1) == expected
    except (OSError, HTTPException):
        return False
    finally:
        client.close()


def _tracker(ask_key, trial=False):
    key = getpass("TejHQ results key (hidden) · ").strip() if ask_key else None
    return Tracker(key=key, trial=trial)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765, help="Local port (default 8765, 0 picks a free port)")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--check", action="store_true", help="Check tracked outcomes once and exit")
    parser.add_argument("--trial", action="store_true",
                        help="Also review missing 2027 pilot companies after 18:00 IST in open windows")
    parser.add_argument("--ask-key", action="store_true", help="Enter a TejHQ results key privately for this session")
    args = parser.parse_args()
    if args.check:
        state = _tracker(args.ask_key, args.trial).maintain()
        print(encode(state))
        return int(bool(state["warnings"]))
    if not 0 <= args.port <= 65535:
        parser.error("Choose a port from 0 to 65535.")
    # Bind first so repeat launches never prompt for a key or start a second monitor.
    try:
        http = server(None, args.port)
    except OSError as exc:
        if exc.errno != errno.EADDRINUSE:
            raise
        if not _is_dashboard(args.port):
            parser.error(f"Port {args.port} is busy and StocksML could not be verified. "
                         "Use python3 -m stocksml.dashboard --port 0 to choose a free port.")
        origin = f"http://127.0.0.1:{args.port}"
        if args.ask_key or args.trial:
            parser.error(f"StocksML is already running at {origin}. "
                         "Stop the existing dashboard before changing the results key or pilot tracking.")
        print(f"StocksML is already running at {origin}. Reusing the existing session.", flush=True)
        if not args.no_browser:
            webbrowser.open(origin)
        return 0
    stop = Event()
    with http:
        tracker = http.tracker = _tracker(args.ask_key, args.trial)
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
