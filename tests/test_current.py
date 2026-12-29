"""Synthetic responses only. No provider access or stored company data."""
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from email.utils import format_datetime
from io import StringIO
import json
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

from stocksml.__main__ import main
from stocksml.judgement import business, lookup, render, research, synthesis
from stocksml.market import Unavailable, fetch, nse_symbol, parse_financials, prices
from stocksml.news import classify, names_for, news_evidence, parse_feed, selected

NOW = datetime(2026, 4, 24, 12, tzinfo=timezone.utc)
TODAY = NOW.date()
DATES = ("2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31")


def page(revenue=(100, 100, 100, 100, 120), profit=(10, 10, 10, 10, 15), dates=DATES):
    def row(label, values):
        return f"<tr><td>{label} +</td>" + "".join(f"<td>{x}</td>" for x in values) + "</tr>"
    return ('<h1>Example Tools Ltd</h1><h1>Other</h1><a>NSE: EXAMPLE</a>'
            '<section id="quarters">Consolidated Figures in Rs. Crores'
            '<table class="data-table"><tr><th></th>' +
            "".join(f'<th data-date-key="{day}">Q</th>' for day in dates) +
            "</tr>" + row("Sales", revenue) + row("Net Profit", profit) + "</table></section>")


def series(days=21, lag=0, symbol="EXAMPLE"):
    rows = [{"date": (TODAY - timedelta(days=days - 1 - i + lag)).isoformat(),
             "close": 100 + i, "volume": 200 if i == days - 1 else 100} for i in range(days)]
    return json.dumps({"meta": {"symbol": symbol, "exchange": "NSE"}, "data": rows[::-1]})


def story(title, key=1, when=NOW):
    return (f"<item><title>{escape(title)} - Daily</title><source>Daily</source>"
            f"<link>https://news.google.com/rss/articles/sample{key}</link>"
            f"<pubDate>{format_datetime(when)}</pubDate></item>")


def rss(*items):
    return "<rss><channel>" + "".join(items) + "</channel></rss>"


def read(*items, symbol="EXAMPLE", name="Example Tools Ltd"):
    return parse_feed(rss(*items), names_for(symbol, name), NOW, "test", symbol)


def review(html=None, raw=None, feed=None, now=NOW):
    sources = {"www.screener.in": html if html is not None else page(),
               "api.tejhq.dev": raw if raw is not None else series(),
               "news.google.com": feed if feed is not None else rss()}

    def get(url):
        value = sources[urlsplit(url).netloc]
        if isinstance(value, Exception):
            raise value
        return value
    return lookup("example.ns", get=get, clock=lambda: now)


class MarketTests(unittest.TestCase):
    def test_symbol_and_provider_boundary(self):
        for raw in (" nse:m&m ", "M&M.NS"):
            self.assertEqual(nse_symbol(raw), "M&M")
        for raw in ("", "../INFY", "NSE:ACME/ONE", "ACME?q=1", "GO OG"):
            with self.assertRaises(ValueError):
                nse_symbol(raw)
        for url in ("http://news.google.com/", "https://bad.example/"):
            with self.assertRaises(Unavailable):
                fetch(url)

    def test_table_identity_scope_and_columns(self):
        result = parse_financials(page(), "EXAMPLE", "test", TODAY)
        self.assertEqual(result.name, "Example Tools Ltd")
        self.assertEqual(result.quarters[-1].margin, D("12.5"))
        for html in (page().replace("EXAMPLE", "SOMEONE"), page().replace("Crores", "Millions"),
                     page(dates=DATES[:-1]), page(dates=DATES[:-1] + (DATES[1],)),
                     page(dates=DATES[:-1] + ("2026-06-30",))):
            with self.assertRaises(Unavailable):
                parse_financials(html, "EXAMPLE", "test", TODAY)

    def test_standalone_only_on_404(self):
        def get(url):
            if "consolidated" in url:
                raise Unavailable("HTTP 404 from provider.")
            if "screener" in url:
                return page().replace("Consolidated", "Standalone")
            return series() if "tejhq" in url else rss()
        self.assertEqual(lookup("EXAMPLE", get=get, clock=lambda: NOW).financials.scope, "Standalone")

    def test_prices_sort_trim_and_calculate(self):
        result = prices("EXAMPLE", TODAY, lambda url: series())
        self.assertEqual((result.end, result.close, result.change20, result.volume_ratio),
                         (TODAY, 120, 20, 2))
        future = prices("EXAMPLE", TODAY, lambda url: series(lag=-1))
        self.assertEqual(future.close, 119)
        self.assertIsNone(future.change20)
        for raw in (series(symbol="OTHER"), series(0), "bad", series().replace("120", "NaN")):
            with self.assertRaises(Unavailable):
                prices("EXAMPLE", TODAY, lambda url: raw)


class NewsTests(unittest.TestCase):
    def test_trial_is_stricter_than_original_without_changing_it(self):
        for title, original, trial in [
                ("Example Tools raises guidance", 1, 1),
                ("Example Tools wins a new contract", 1, 1),
                ("Example Tools faces a tax demand", -1, -1),
                ("Example Tools faces tax demand, appeal pending", -1, None),
                ("Example Tools revenue rises", 1, None),
                ("Example Tools profit falls after contract expiry", -1, None),
                ("Example Tools denies allegations of fraud", None, None),
                ("Supplier wins a contract from Example Tools", None, None),
                ("Example Tools profit falls despite sales growth", 0, None)]:
            with self.subTest(title=title):
                audit = news_evidence(read(story(title)), NOW)
                self.assertEqual((audit["original"], audit["trial"]), (original, trial))
                self.assertTrue(audit["rows"][0]["check"])
                self.assertTrue(audit["rows"][0]["reason"])

    def test_trial_bounds_and_no_vote_inflation(self):
        a = story("Example Tools wins a contract", when=NOW - timedelta(hours=72))
        b = story("Example Tools faces a tax demand", 2)
        c = story("Example Tools raises guidance", 3)
        self.assertEqual(news_evidence(read(a), NOW)["trial"], 1)
        self.assertIsNone(news_evidence(read(a), NOW + timedelta(seconds=1))["trial"])
        result = news_evidence(read(a, b, c), NOW)
        self.assertEqual(result["original"], 0)
        self.assertIsNone(result["trial"])
        self.assertIn("Conflicting", result["reason"])
        self.assertIn("unavailable", news_evidence(None, NOW)["reason"])
        self.assertIsNone(news_evidence(read(), NOW)["trial"])

    def test_time_identity_and_opinion_filters(self):
        items = read(story("Example Tools wins a contract"),
                     story("Example Tools appoints CEO", 2, NOW - timedelta(days=7)),
                     story("Example Tools profit rises", 3, NOW + timedelta(seconds=1)),
                     story("Example Tools revenue grows", 4, NOW - timedelta(days=7, seconds=1)),
                     story("Example Toolshed wins a contract", 5),
                     story("Analysts raise Example Tools target price", 6),
                     story("Example Tools trades below strike", 7),
                     story("Example Tools fire", 8).replace("news.google.com", "bad.example"))
        self.assertEqual((len(items.items), items.excluded), (2, 6))
        self.assertEqual(items.items[0].title, "Example Tools wins a contract")
        self.assertEqual(items.items[0].signal, "Potential support")

    def test_unreadable_is_different_from_empty(self):
        self.assertFalse(read().items)
        for value in ("<!DOCTYPE rss><rss/>", "<invalid", "<rss/>", rss("<item/>"),
                      rss(story("Example Tools").replace(format_datetime(NOW), "unknown"))):
            with self.assertRaises(Unavailable):
                parse_feed(value, ("Example Tools",), NOW, "test", "EXAMPLE")

    def test_near_duplicates_require_same_numbers_and_time(self):
        result = read(story("Example Tools wins a 200 crore rail contract"),
                      story("Example Tools wins 200 crore rail contract today", 2, NOW - timedelta(hours=1)),
                      story("Example Tools wins 220 crore rail contract", 3),
                      story("Example Tools wins 200 crore rail contract overseas", 4, NOW - timedelta(days=3)),
                      story("Example Tools wins a 200 crore rail contract", 5))
        self.assertEqual((result.duplicates, len(result.items)), (2, 3))

    def test_subject_uncertainty_and_conflicting_reports(self):
        cases = {"Supplier wins a contract from Example Tools": "Context",
                 "Example Tools may win a contract": "Unconfirmed",
                 "Example Tools denies tax demand": "Unconfirmed",
                 "Example Tools faces a tax demand": "Risk to check",
                 "Example Tools profit falls despite revenue growth": "Mixed",
                 "Example Tools profit rises 10% as sales fall": "Mixed",
                 "Example Tools wins a new contract": "Potential support"}
        for title, direction in cases.items():
            self.assertEqual(classify(title, ("Example Tools",))[1], direction, title)

    def test_other_entities_and_short_aliases(self):
        self.assertFalse(read(story("L&T Finance wins a deal"), symbol="LT",
                              name="Larsen & Toubro Ltd").items)
        self.assertFalse(read(story("M&M Financial profit rises"), symbol="M&M",
                              name="Mahindra & Mahindra Ltd").items)
        items = read(story("tcs results discussed"), story("TCS marathon begins", 2),
                     story("TCS wins contract", 3), symbol="TCS", name="Tata Consultancy Services Ltd")
        self.assertEqual(len(items.items), 1)

    def test_selection_bounds_visible_evidence(self):
        result = read(*(story(f"Example Tools wins {i} contracts", i, NOW - timedelta(hours=i))
                        for i in range(8)))
        self.assertEqual(selected(result.items), result.items[:6])


class ReviewTests(unittest.TestCase):
    def test_extra_stories_ranked_separately_from_original_votes(self):
        feed = rss(*(story(f"Example Tools wins {i} contracts", i, NOW - timedelta(hours=i))
                     for i in range(7)),
                   story("Example Tools wins a contract for 3 years", 8, NOW - timedelta(hours=10)))
        view = review(feed=feed)
        before = news_evidence(view.news, view.observed)
        extra = research(view)["others"]
        self.assertEqual(len(extra), 2)
        self.assertIn("3 years", extra[0]["title"])
        self.assertEqual(before, news_evidence(view.news, view.observed))
        self.assertEqual(before["summary"]["reviewed"], 6)

    def test_recent_margin_can_challenge_the_annual_trend(self):
        view = review(html=page(profit=(10, 11, 14, 16, 15)))
        self.assertIn("slipped this quarter", research(view)["trend"])
        self.assertIn("Sales rose while profit fell", research(view)["trend"])
        self.assertIn("12.50%", research(view)["test"])

    def test_conflicting_news_and_missing_data(self):
        view = review(feed=rss(story("Example Tools wins a contract"),
                               story("Example Tools faces tax demand", 2)))
        self.assertIn("different directions", research(view)["event"])
        view = review(html=TimeoutError())
        self.assertIsNone(research(view)["revenue"])
        self.assertIn("No usable", research(view)["event"])

    def test_disputed_event_withholds_impact_and_appears_in_judgement(self):
        view = review(feed=rss(story("Example Tools faces a ₹4 crore penalty, appeal pending")))
        self.assertIn("possible dispute", research(view)["event"])
        self.assertNotIn("amount_cr", research(view)["stories"][0]["impact"])

    def test_news_changes_judgement_without_rewriting_financials(self):
        good = story("Example Tools wins a contract")
        bad = story("Example Tools faces a tax demand", 2)
        views = [review(feed=rss(*items)) for items in [(good,), (bad,), (good, bad)]]
        self.assertEqual(len({business(x) for x in views}), 1)
        self.assertEqual(business(views[0])[0], "Improving revenue and margin")
        for text in ("+20.0%", "+2.50 percentage points", "12.50%", "2.00×", "17:30 IST",
                     "buyer and supplier", "Potential support", "0.20–0.50"):
            self.assertIn(text, render(views[0]))
        self.assertIn("potential cash cost", synthesis(views[1])[3])
        self.assertIn("mixed", synthesis(views[2])[2])

    def test_no_coverage_and_no_results(self):
        self.assertIn("No matching", render(review()))
        partial = review(raw="{}", feed=TimeoutError())
        self.assertIn("News unavailable", render(partial))
        self.assertIn("Price feed unavailable", render(partial))
        unknown = review(html=page().replace("EXAMPLE", "OTHER"))
        self.assertIsNone(unknown.news)
        self.assertIn("Insufficient evidence", render(unknown))
        self.assertIn("unverified", render(unknown))

    def test_incomplete_or_nonconsecutive_history(self):
        gap = render(review(html=page(profit=(10, 10, 10, "—", 15))))
        self.assertNotIn("Quarter on quarter", gap)
        self.assertNotIn("0.20–0.50", gap)
        self.assertEqual(business(review(html=page(profit=(10, 10, 10, 10, "—"))))[0],
                         "Insufficient evidence")
        self.assertEqual(business(review(html=page(revenue=(0, 100, 100, 100, 120))))[0],
                         "Limited history")

    def test_stale_results(self):
        report = render(review(now=NOW + timedelta(days=165), raw=series(lag=-150)))
        self.assertIn("Stale financials", report)
        self.assertIn("Stale price", report)
        self.assertNotIn("raw close moved", report)

    def test_direction_boundaries_and_divergence(self):
        # Exactly +2% revenue and +0.50 pp margin both qualify.
        at_limit = page(revenue=(100, 100, 100, 100, 102), profit=(10, 10, 10, 10, "10.71"))
        self.assertEqual(business(review(html=at_limit))[0], "Improving revenue and margin")
        stable = page(profit=(10, 10, 10, 10, 12))
        self.assertEqual(business(review(html=stable))[0], "Revenue growing, margin broadly stable")
        weak = page(revenue=(100, 100, 100, 100, 90), profit=(10, 10, 10, 10, 5))
        self.assertIn("diverge", render(review(html=weak)))

    def test_interactive_symbol_prompt(self):
        with patch("stocksml.judgement.lookup", return_value=review()) as current, \
                patch("sys.argv", ["stocksml"]), patch("sys.stdin.isatty", return_value=True), \
                patch("builtins.input", return_value="example"), redirect_stdout(StringIO()):
            self.assertEqual(main(), 0)
            current.assert_called_once_with("EXAMPLE")

    def test_finance_and_losses(self):
        bank = page().replace("Sales", "Revenue").replace("</table>",
                   "<tr><td>Financing Profit +</td></tr></table>")
        self.assertIn("sector review", business(review(html=bank))[0])
        label, evidence = business(review(html=page(profit=(-1, 10, 10, 10, -2))))
        self.assertEqual(label, "Loss-making")
        self.assertIn("₹-1.00 cr", evidence)

    def test_cli_historical_mode_does_not_use_lookup(self):
        with patch("stocksml.judgement.lookup", return_value=review()) as current, redirect_stdout(StringIO()):
            with patch("sys.argv", ["stocksml", "INFY", "--as-of", "2025-10-17"]):
                main()
            current.assert_not_called()
            with patch("sys.argv", ["stocksml", "EXAMPLE"]):
                self.assertEqual(main(), 0)
            current.assert_called_once_with("EXAMPLE")
