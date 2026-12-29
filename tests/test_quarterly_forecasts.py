"""Offline controls for the matched study and the live multi-target path."""

import csv
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal as D
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from stocksml import amounts, comparison, eps, targets
from stocksml.dashboard import example, present
from stocksml.data import FIELDS, shift_quarter
from stocksml.judgement import IST, Review
from stocksml.market import Financials, Quarter
from stocksml.outcomes import provider_batch
from stocksml.tracker import NUMERICAL, Tracker


NOW = datetime(2026, 12, 29, 18, 10, tzinfo=IST)
NEXT = datetime(2027, 1, 18, 18, 0, tzinfo=IST)
BASE = "2026-09-30"
URL = "https://example.invalid/statement"


def view(symbol="RELIANCE"):
    quarters = tuple(Quarter(date.fromisoformat(shift_quarter(BASE, i)), D(200), D(10))
                     for i in range(-4, 1))
    data = Financials(symbol, "Consolidated", quarters, URL, False, ())
    return Review(symbol, NOW, data, None, None, {"prices": "offline", "news": "offline"})


def feed(**changes):
    row = dict(symbol="RELIANCE", isin=amounts.ISSUERS["RELIANCE"], period_months=3,
               nature="consolidated", period_end="2026-12-31", format="indas",
               is_reporting_period=True, flags=[], is_revision=False,
               broadcast_at="2027-01-15T12:00:00+05:30", face_value=10, basic_eps="18",
               revenue_from_operations=3200005000000, pat_attributable_to_owners=-470000000)
    return provider_batch("RELIANCE", NEXT, "sample", get=Mock(
        return_value=json.dumps({"data": [dict(row, **changes)]})))


class QuarterlyForecasts(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.db = self.root / "test.db"
        self.inbox = self.root / "inbox"
        self.tracker = Tracker(self.db, self.inbox, clock=lambda: NOW, key="")

    def test_four_reliance_quarters_without_key_and_correct_units(self):
        payload = present(*self.tracker.review("RELIANCE", lambda _: view()))
        for key, expected in zip(NUMERICAL, ("15.94", "301854.67", "21573.50")):
            result = payload[key]
            self.assertEqual((result["pending"], result["graded"]), (1, 0))
            call, = result["history"]
            self.assertEqual(call["target"], "2026-12-31")
            self.assertEqual([f["period"] for f in call["inputs"]],
                             [shift_quarter(BASE, i) for i in range(-3, 1)])
            self.assertEqual(f"{D(call['prediction']):.2f}", expected)
            self.assertIn("per share" if key == "eps" else "crore", eps.describe(result))
            self.assertEqual(self.tracker.check()[key]["RELIANCE"], result)
        self.assertFalse(payload["state"]["api"])

    def test_missing_dates_explain_the_source(self):
        status, _ = self.tracker.check(view("EXAMPLE"))
        for key in NUMERICAL:
            result = status[key]["EXAMPLE"]
            self.assertIn("No results key", result["note"])
            self.assertEqual(len(result["missing"]), 4)
            self.assertFalse(result["history"])

    def test_local_next_release_changes_only_two_weights_once_after_restart(self):
        self.tracker.check(view())
        item = dict(amounts.archives(date.max)[-1], symbol="RELIANCE", revenue="330000",
                    owner_profit="21400", published_on="2027-01-15", quarter_end="2026-12-31",
                    eligible_on="2027-01-18", source=URL)
        with (self.inbox / "quarter.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerow(item)
        early = Tracker(self.db, self.inbox, key="", clock=lambda: NEXT.replace(hour=17))
        self.assertEqual(early.check()["revenue"]["RELIANCE"]["graded"], 0)
        restart = Tracker(self.db, self.inbox, key="", clock=lambda: NEXT)
        state = restart.check()
        self.assertEqual(state["eps"]["RELIANCE"]["graded"], 0)
        self.assertEqual(state["eps"]["RELIANCE"]["pending"], 1)
        repeat = restart.check()
        for key in ("revenue", "owner_profit"):
            value = state[key]["RELIANCE"]
            self.assertEqual((value["graded"], value["pending"]), (1, 1))
            new, old = value["history"]
            self.assertEqual(old["score"]["actual"], item[key])
            self.assertEqual(new["weights"], old["score"]["after"])
            self.assertNotEqual(new["weights"], old["weights"])
            self.assertEqual(new["target"], "2027-03-31")
            self.assertEqual(repeat[key], state[key])
        self.assertNotEqual(state["revenue"]["RELIANCE"]["weights"],
                            state["owner_profit"]["RELIANCE"]["weights"])

    def test_feed_units_and_partial_coverage(self):
        results = feed()
        self.assertEqual(results.revenue[0].value, D("320000.5"))
        self.assertEqual(results.owner_profit[0].value, D("-47"))
        self.assertFalse(results.eps)
        self.assertEqual(feed(pat_attributable_to_owners=0).owner_profit[0].value, 0)
        self.assertFalse(feed(pat_attributable_to_owners=None, profit_after_tax=80).owner_profit)
        self.assertTrue(feed(revenue_from_operations=None).owner_profit)
        for change in (dict(is_revision=True), dict(period_months=12), dict(flags=["check"])):
            self.assertFalse(any(feed(**change)))

    def test_single_request_and_independent_grading(self):
        self.tracker.check(view())
        source = Mock(return_value=feed(pat_attributable_to_owners=None))
        tracker = Tracker(self.db, self.inbox, key="sample", clock=lambda: NEXT, source=source)
        tracker.check()
        state = tracker.check()
        source.assert_called_once()
        self.assertEqual([state[k]["RELIANCE"]["graded"] for k in NUMERICAL], [0, 1, 0])

    def test_identity_change_blocks_learning_and_same_date_conflict_rolls_back(self):
        self.tracker.check(view())
        other = feed(isin="INE000A01021").revenue[0]
        status = targets.advance(self.db, amounts.REVENUE, "RELIANCE", NEXT, [other])
        self.assertEqual((status["excluded"], status["graded"], status["pending"]), (1, 0, 0))
        self.assertIn("issuer", status["note"])
        with self.assertRaises(ValueError):
            targets.advance(self.db, amounts.REVENUE, "RELIANCE", NEXT, feed().revenue)

    def test_single_private_eps_result_extends_bundled_history(self):
        folder = self.root / "eps"
        folder.mkdir()
        with eps.SEED.open() as source:
            original = [r for r in csv.DictReader(source) if r["symbol"] == "RELIANCE"][-1]
        with (folder / "RELIANCE.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=eps.FIELDS)
            writer.writeheader()
            writer.writerow(dict(original, quarter_end="2026-12-31", published_on="2027-01-15",
                                 eligible_on="2027-01-18", diluted_eps="17", source=URL))
        rows = eps.filings("RELIANCE", NEXT, folder)
        self.assertEqual(len(rows), 5)
        self.assertEqual(eps.replay(rows)["graded"], 1)

    def test_teaching_example_has_independent_amounts(self):
        for key, value, change in (("revenue", "1011.56", "5.726"), ("owner_profit", "93.56", "1.028")):
            data = example(True)[key]
            call, previous = data["history"]
            self.assertEqual(f"{D(call['prediction']):.2f}", value)
            self.assertEqual(f"{D(call['learning_effect']):.3f}", change)
            self.assertEqual(call["weights"], previous["score"]["after"])

    def test_matched_dates_sources_and_amount_comparatives(self):
        rows = amounts.archives(date.max)
        index = {(r["symbol"], r["quarter_end"]): r for r in rows}
        self.assertEqual(len(rows), 49)
        for symbol, isin in amounts.ISSUERS.items():
            filings = list(eps.read(eps.SEED, symbol, date.max))
            self.assertEqual(len(filings), 4 if symbol == "RELIANCE" else 15)
            for f in filings:
                row = index[symbol, f.period]
                self.assertEqual(f.eligible, row["eligible_on"])
                self.assertEqual(f.basis.split("/")[0], isin)
                self.assertEqual(f.source.split("#")[0], row["source"].split("#")[0])
                for offset, prefix in ((-1, "prev_"), (-4, "year_ago_")):
                    comp = index.get((symbol, shift_quarter(f.period, offset)))
                    if comp:
                        self.assertEqual(row[prefix+"revenue"], comp["revenue"])
                        self.assertEqual(row[prefix+"profit"], comp["owner_profit"])

    def test_matched_replay_and_published_table(self):
        runs = comparison.study()
        self.assertEqual(len(runs), 9)
        for (key, symbol), run in runs.items():
            self.assertEqual((run["graded"], run["pending"]), (11, 1))
            for call in run["history"]:
                self.assertLess(call["captured"][:10], call["target"])
                self.assertTrue(all(r["eligible"] <= call["captured"][:10] for r in call["inputs"]))
                if call["score"]:
                    self.assertLess(call["captured"][:10], call["score"]["eligible"])
        for spec, expected in zip(NUMERICAL.values(), ("1.6451", "2055.3612", "567.8370")):
            calls = [c for symbol in comparison.COMPANIES for c in runs[spec.name, symbol]["history"]]
            means, counts = comparison.metrics(calls)
            self.assertEqual(sum(counts), 33)
            self.assertEqual(f"{means['adaptive']:.4f}", expected)
        published = eps.SEED.parents[1] / "reports" / "Quarterly-Comparison.md"
        self.assertEqual(comparison.report()+"\n", published.read_text())


if __name__ == "__main__":
    unittest.main()
