"""Fictional press reports and source metadata. No live requests or article storage."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from email.utils import format_datetime
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from stocksml.dashboard import inspect_article
from stocksml.ledger import encode
from stocksml.news import Item, News, parse_feed, vote_summary
from stocksml.story import analyse, article, horizon, private_articles, provenance


NOW = datetime(2026, 1, 23, 12, tzinfo=timezone.utc)


def story(text, **changes):
    record = dict(symbol="EXAMPLE", source="https://publisher.example/story",
                  text=text, permitted=True, published=NOW.isoformat())
    return dict(record, **changes)


def inspect(text, **changes):
    return article(story(text, **changes), "EXAMPLE", "Example Tools Ltd", NOW, D(1000))


class ArticleTests(unittest.TestCase):
    def test_no_implicit_permission_bad_source_or_wrong_issuer(self):
        text = "Example Tools faces a tax demand."
        for overrides in (dict(permitted=False), dict(permitted="true"), dict(symbol="OTHER"),
                          dict(source="http://example.org"), dict(source="https://news.google.com/articles/1"),
                          dict(source="https://bad.test@www.infosys.com"), dict(published="2026-01-23"),
                          dict(published=(NOW+timedelta(seconds=1)).isoformat()),
                          dict(published=(NOW-timedelta(days=7, seconds=1)).isoformat())):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                inspect(text, **overrides)
        with self.assertRaises(ValueError):
            inspect("Example Toolshed faces a fine.")
        self.assertEqual(inspect(text, published=(NOW-timedelta(days=7)).isoformat())["relevance"], 75)

    def test_full_body_impact_and_no_text_in_output(self):
        text = ("Private passage. A vendor wins a ₹10 crore contract. "
                "Example Tools faces a tax demand of ₹5 crore this quarter.")
        row = inspect_article(story(text, company="Example Tools Ltd", revenue="1000"), NOW)
        self.assertEqual((row["sentences"], row["matched"]), (3, 1))
        self.assertEqual(row["impact"]["scale_pct"], D("0.50"))
        self.assertEqual(row["impact"]["kind"], "cost")
        self.assertEqual(row["relevance"], 100)
        self.assertNotIn("Private passage", encode(row))
        self.assertNotIn("https://publisher.example/story", encode(row))
        self.assertIn("Short term", row["horizon"])

    def test_order_value_is_never_recorded_as_profit(self):
        row = inspect("Example Tools wins a ₹1,250 crore contract over 3 years.")
        self.assertEqual(row["impact"]["amount_cr"], 1250)
        self.assertEqual(row["impact"]["kind"], "order")
        self.assertIn("Long term", row["horizon"])
        self.assertNotIn("owner margin would", row["impact"]["reason"])

    def test_suppresses_uncertain_attribution_amounts_and_denials(self):
        for text in ("Example Tools faces a tax demand of ₹5 crore. It was withdrawn.",
                     "Example Tools faces a tax demand of about ₹5 crore.",
                     "Example Tools faces a ₹3 crore penalty and a ₹6 crore tax demand.",
                     "Example Tools faces a tax demand of ₹5 crore, sources said.",
                     "Example Tools wins a contract. Vendor wins a ₹20 crore order from Example Tools.",
                     "Example Tools revenue rises to ₹80 crore.",
                     "Example Tools faces a tax demand of ₹5 crore. Example Tools wins a contract."):
            with self.subTest(text=text):
                self.assertNotIn("amount_cr", inspect(text)["impact"])

    def test_units_and_stale_base(self):
        for value, amount in (("Rs. 50 lakh", "0.5"), ("INR 2 million", "0.2"),
                              ("₹2.5 billion", "250"), ("₹1,00,000 crore", "100000")):
            with self.subTest(value=value):
                row = inspect(f"Example Tools faces a tax demand of {value} next month.")
                self.assertEqual(row["impact"]["amount_cr"], D(amount))
        r = analyse("EXAMPLE", "Example Tools", "Example Tools faces a ₹5 crore penalty",
                    "", NOW, NOW, None)
        self.assertNotIn("scale_pct", r["impact"])

    def test_horizon_is_explicit(self):
        self.assertEqual(horizon("Orders increased"), "Timing unclear")
        self.assertIn("Short term", horizon("delivery in 3 months"))
        self.assertIn("Long term", horizon("delivery in 4 months"))
        self.assertEqual(horizon("starts this month and lasts 2 years"), "Short and long term")

    def test_issuer_host_is_scoped_and_source_metadata_is_read(self):
        for host, label in [("www.infosys.com", "Issuer domain"), ("www.nseindia.com", "Exchange domain"),
                            ("infosys.com.other.example", "Unverified outlet"), ("", "Limited sourcing")]:
            self.assertEqual(provenance("INFY", "https://" + host)["label"], label)
        self.assertEqual(provenance("OTHER", "https://infosys.com")["label"], "Unverified outlet")
        self.assertEqual(inspect("Example Tools wins a contract, sources say.")["source"]["label"],
                         "Anonymous sourcing")
        self.assertEqual(inspect("Example Tools cites an exchange filing.")["source"]["label"],
                         "Document mentioned")
        xml = (f"<rss><channel><item><pubDate>{format_datetime(NOW)}</pubDate>"
               "<title>Example Tools wins an order</title><source url='https://example.org'>Paper</source>"
               "<link>https://news.google.com/rss/articles/test</link></item></channel></rss>")
        feed = parse_feed(xml, ("Example Tools",), NOW, "", "EXAMPLE")
        self.assertEqual(feed.items[0].source_url, "https://example.org")

    def test_authorised_local_ingestion_isolated_by_symbol_and_source(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / "EXAMPLE"
            folder.mkdir()
            doc = story("Example Tools wins a contract.")
            for n, record in enumerate([doc, doc, dict(doc, permitted=False), dict(doc, symbol="OTHER")]):
                (folder/f"{n}.json").write_text(json.dumps(record))
            (folder/"bad.json").write_text("invalid")
            rows, skipped = private_articles("EXAMPLE", "Example Tools", NOW, D(100), root)
            self.assertEqual((len(rows), skipped), (1, 4))
            self.assertEqual(rows[0]["signal"], "Potential support")
            self.assertEqual(private_articles("OTHER", "Other", NOW, D(100), root), ((), 0))

    def test_summary_separates_empty_unavailable_and_filtered(self):
        self.assertIsNone(vote_summary(None)["received"])
        self.assertIn("no headlines", vote_summary(News((), "", 0, 0))["reason"])
        self.assertIn("None of the 4", vote_summary(News((), "", 0, 4))["reason"])
        items = tuple(Item(NOW, "private", "source", "", "Context", label)
                      for label in ("Context", "Unconfirmed"))
        row = vote_summary(News(items, "", 2, 5))
        self.assertEqual((row["received"], row["reviewed"], row["uncertain"]), (9, 2, 1))
        self.assertNotIn("private", encode(row))
        self.assertIn("1 context only", row["reason"])
