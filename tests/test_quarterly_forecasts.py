"""Offline controls for the matched study and the live multi-target path."""

import csv
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from stocksml import amounts, comparison, eps, targets
from stocksml.dashboard import example, present
from stocksml.data import FIELDS, ordered_versions, shift_quarter
from stocksml.judgement import IST, Review
from stocksml.market import Financials, Quarter
from stocksml.outcomes import Result, ResultBatch, provider_batch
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

    def write_reviewed(self, *items):
        with (self.inbox / "reviewed.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(items)

    def test_infy_and_reliance_duplicate_citations_do_not_block_issuance(self):
        infy = amounts.archives(date.max, symbol="INFY")[-1]
        ril = amounts.archives(date.max, symbol="RELIANCE")[-1]
        self.write_reviewed(dict(infy, source=URL, revenue="49244.00"),
                            dict(ril, source=ril["source"].split("#")[0]))
        self.assertEqual(amounts.archives(date.max, self.inbox), amounts.archives(date.max))
        for symbol in ("INFY", "RELIANCE"):
            payload = present(*self.tracker.review(symbol, view))
            self.assertFalse(payload["state"]["warnings"])
            for key in NUMERICAL:
                self.assertEqual(payload[key]["pending"], 1)
                description = eps.describe(payload[key])
                self.assertIn("Reported · 2026-09-30", description)
                self.assertIn("Predicted · 2026-12-31", description)
        self.assertEqual(self.tracker.check()["revenue"]["INFY"]["latest"]["source"], infy["source"])

    def test_true_conflict_visible_and_other_issuer_still_works(self):
        row = amounts.archives(date.max, symbol="INFY")[-1]
        for field in ("revenue", "owner_profit", "year_ago_profit", "published_on", "unit"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "Conflicting "+field):
                ordered_versions([row, dict(row, source=URL, **{field: "1"})])
        self.write_reviewed(dict(row, source=URL, revenue="49245"))
        fail, _ = self.tracker.check(view("INFY"))
        self.assertIn("Conflicting revenue for INFY on 2026-09-30", fail["revenue"]["INFY"]["note"])
        self.assertFalse(fail["companies"]["INFY"]["history"][0]["has_base"])
        self.assertEqual(fail["eps"]["INFY"]["pending"], 1)
        other, _ = self.tracker.check(view())
        self.assertEqual(other["revenue"]["RELIANCE"]["pending"], 1)
        self.write_reviewed(dict(row, source=URL))
        fixed = self.tracker.check()
        self.assertEqual(fixed["revenue"]["INFY"]["pending"], 1)
        self.assertFalse(fixed["warnings"])
        self.assertTrue(fixed["companies"]["INFY"]["history"][0]["has_base"])

    def test_manual_refresh_fetches_only_selected_issuer_inside_six_hours(self):
        now = NOW
        def result(symbol, when, key):
            row = amounts.archives(when.date(), symbol=symbol)[-1]
            fact = Result(symbol, BASE, row["eligible_on"], D(100)*D(row["owner_profit"])/D(row["revenue"]), URL)
            return ResultBatch([fact], [])

        source = Mock(side_effect=result)
        reader = Mock(side_effect=view)
        t = Tracker(self.db, self.inbox, clock=lambda: now, key="fake", source=source)
        t.review("RELIANCE", reader)
        t.review("INFY", reader)
        original = t.check()
        self.assertEqual(source.call_count, 2)
        now += timedelta(minutes=2)
        _, refreshed, _ = t.review("RELIANCE", reader, refresh=True)
        self.assertFalse(refreshed["warnings"])
        self.assertEqual(source.call_count, 3)
        self.assertEqual(reader.call_count, 3)
        self.assertEqual(source.call_args.args[0], "RELIANCE")
        self.assertEqual(refreshed["results_checked"]["RELIANCE"], now.isoformat())
        self.assertEqual(refreshed["results_checked"]["INFY"], NOW.isoformat())
        self.assertEqual(original["revenue"], refreshed["revenue"])
        source.side_effect = OSError("offline")
        now += timedelta(minutes=2)
        _, outage, _ = t.review("RELIANCE", reader, refresh=True)
        self.assertEqual(outage["results_checked"], refreshed["results_checked"])
        self.assertIn("connection failed", " ".join(outage["warnings"]))
        self.assertEqual(original["revenue"], outage["revenue"])

    def test_live_preview_requires_four_fresh_open_quarters_and_never_trains(self):
        sample = view("EXAMPLE")
        payload = present(*self.tracker.review("EXAMPLE", view))
        check = payload["sales_check"]
        self.assertEqual(check["prediction"], D(200))
        self.assertEqual(check["target"], "2026-12-31")
        for key in NUMERICAL:
            self.assertEqual(self.tracker.check()[key]["EXAMPLE"]["history"], [])
        for patch in (dict(scope="Standalone"), dict(financing=True),
                      dict(quarters=sample.financials.quarters[-3:])):
            bad = replace(sample, financials=replace(sample.financials, **patch))
            self.assertIsNone(amounts.sales_check(bad, NOW, payload["revenue"]))
        self.assertIsNone(amounts.sales_check(sample, NOW+timedelta(minutes=11), payload["revenue"]))
        closed = NOW.replace(day=31)
        withheld = amounts.sales_check(replace(sample, observed=closed), closed, payload["revenue"])
        self.assertNotIn("prediction", withheld)

    def test_public_sales_cannot_replace_or_grade_recorded_figures(self):
        payload = present(*self.tracker.review("INFY", view))
        self.assertEqual(len(payload["sales_check"]["differences"]), 4)
        self.assertNotIn("prediction", payload["sales_check"])
        self.assertEqual(payload["revenue"]["latest"]["value"], "49244")
        self.assertEqual(payload["revenue"]["graded"], 0)

    def test_revenue_trend_comparison_uses_only_new_paired_calls(self):
        rows = amounts.observations(amounts.REVENUE, "RELIANCE", amounts.archives(date.max))
        old = targets.advance(self.db, amounts.REVENUE, "RELIANCE", NOW, rows, minimum=BASE)
        still = self.tracker.check()["revenue"]["RELIANCE"]
        self.assertEqual(still, old)
        self.assertNotIn("trend", still["history"][0])
        updated = targets.advance(self.db, amounts.REVENUE, "RELIANCE", NEXT, feed().revenue,
                                  compare_trend=True)
        self.assertIsNone(updated["trend_comparison"])
        call = updated["history"][0]
        self.assertEqual(D(call["trend"]), D("320000.5")+(D("320000.5")-D("298621"))/3)
        demo = example(True)
        comparison = demo["revenue"]["trend_comparison"]
        self.assertEqual(comparison["count"], 1)
        self.assertEqual(f"{comparison['trend']:.2f}", "66.67")
        self.assertEqual(f"{comparison['adaptive']:.2f}", "150.83")
        self.assertNotIn("trend", demo["owner_profit"]["history"][0])
        self.assertNotIn("trend", demo["eps"]["history"][0])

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
        self.assertEqual(len(rows), 9)
        self.assertEqual(eps.replay(rows)["graded"], 5)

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
        self.assertEqual(len(rows), 76)
        for symbol, isin in amounts.ISSUERS.items():
            filings = list(eps.read(eps.SEED, symbol, date.max))
            self.assertEqual(len(filings), 8 if symbol in ("RELIANCE", "TATACONSUM") else 15)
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
