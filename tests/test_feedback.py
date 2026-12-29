"""Prospective feedback tests use synthetic statements, clocks and local temporary files."""
from contextlib import closing
import csv
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from stocksml.adaptive import INITIAL, update
from stocksml.dashboard import example, present
from stocksml.data import FIELDS
from stocksml.feedback import advance, combine, learn, opinions, paired_controls, propose, sign
from stocksml.judgement import IST, Review
from stocksml.market import Financials, Prices, Quarter, Unavailable, fetch
from stocksml.news import News, Item
from stocksml.outcomes import Result, provider
from stocksml.readiness import preview, report
from stocksml.tracker import Tracker

ISSUE = datetime(2026, 1, 23, 18, 15, tzinfo=IST)
CHECK = datetime(2026, 4, 23, 18, 15, tzinfo=IST)
BASE = Result("EXAMPLE", "2025-12-31", "2026-01-23", D(10), "https://example.invalid/base")
TARGET = Result("EXAMPLE", "2026-03-31", "2026-04-23", D(9), "https://example.invalid/result")


def review(second=False):
    now = CHECK if second else ISSUE
    days = ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31"]
    quarters = tuple(Quarter(date.fromisoformat(day), D(100), D(m)) for day, m in
                     zip(days, [8, 8, 9, 9, 10, 9]))[:5 + int(second)]
    financials = Financials("Example", "Consolidated", quarters, "", False, ())
    market = Prices(now.date(), D(100), D(2), D(1), "")
    item = Item(now, "Example faces tax demand", "Lab", "", "Regulation", "Risk to check")
    return Review("EXAMPLE", now, financials, market, News((item,), "", 0, 0), {})


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        for row in rows:
            published = date.fromisoformat(row.eligible) - timedelta(days=1)
            writer.writerow([row.symbol, row.period, published, row.eligible, "100", row.value,
                             "100", "10", "100", "9", row.source, "consolidated", "IndAS", "INR_crore"])


class TestVotes(unittest.TestCase):
    def test_all_three_sources(self):
        view = review()
        self.assertEqual(opinions(view), [1, 1, -1])
        market = replace(view.prices, end=ISSUE.date() - timedelta(days=8))
        missing = replace(view, prices=market, news=None)
        self.assertEqual(opinions(missing), [1, None, None])
        self.assertEqual(combine(INITIAL, opinions(missing)), 1)
        self.assertEqual(opinions(replace(view, news=News((), "", 0, 0)))[2], None)
        mixed = replace(view.news.items[0], signal="Mixed")
        self.assertEqual(opinions(replace(view, news=News((mixed,), "", 0, 0)))[2], 0)

    def test_boundaries(self):
        for threshold in [D("0.50"), D("0.25")]:
            self.assertEqual([sign(x, threshold) for x in (-threshold, D(0), threshold)], [-1, 0, 1])
        self.assertEqual(learn(INITIAL, [1, 0, -1], 1)[0], [0, D(".5"), 1])

    def test_softmax_and_inactive_rule(self):
        losses, after = learn(INITIAL, [1, 1, -1], -1)
        self.assertEqual(losses, [1, 1, 0])
        for got, expected in zip(after, update(INITIAL, [D(1), D(1), D(-1)], D(-1))):
            self.assertAlmostEqual(got, expected, places=24)
        self.assertEqual([round(x * 100, 1) for x in after], list(map(D, ["22.4","22.4","55.2"])))
        prior = tuple(map(D, [".5", ".3", ".2"]))
        losses, after = learn(prior, [None, -1, 1], 1)
        self.assertIsNone(losses[0])
        self.assertEqual(after[0], D(".45") + D(".1")/3)
        self.assertAlmostEqual(sum(after), D(1), places=24)

    def test_withhold_ineligible_forecast(self):
        v = review()
        for f in (replace(v.financials, scope="Standalone"), replace(v.financials, financing=True),
                  replace(v.financials, quarters=v.financials.quarters[1:])):
            self.assertIsNone(propose(replace(v, financials=f), INITIAL, ISSUE)[0])
        day = datetime(2026, 3, 31, 12, tzinfo=IST)
        self.assertIsNone(propose(replace(v, observed=day), INITIAL, day)[0])
        self.assertIsNone(propose(v, INITIAL, ISSUE + timedelta(minutes=15))[0])

    def test_walkthrough_really_learns(self):
        self.assertEqual(example()["company"]["graded"], 0)
        c = example(True)["company"]
        self.assertEqual([p["call"] for p in c["history"]], [0, 1])
        self.assertEqual(c["history"][0]["equal_call"], 1)
        self.assertEqual(c["history"][1]["score"]["actual"], -1)
        self.assertEqual(c["loss"], 1)
        self.assertEqual(c["pending"], 1)

    def test_what_if_example_matches_real_update_and_does_not_grade(self):
        demo = example()
        self.assertEqual(len(demo["scenarios"]), 9)
        scenario = next(r for r in demo["scenarios"] if r["rate"] == 1 and r["actual"] == -1)
        self.assertEqual(scenario["call"], 0)
        self.assertEqual([round(w * 100, 2) for w in scenario["after"]],
                         [D("22.41"), D("22.41"), D("55.18")])
        scored = example(True)["company"]["history"][1]["score"]
        self.assertEqual(list(map(str, scenario["after"])), scored["after"])
        self.assertFalse(demo["company"]["history"][0]["score"])

    def test_no_news_uses_only_feedback_already_received(self):
        def call(when):
            return dict(issued=when.isoformat(), votes=[1, -1, 1], config={"cutoff": "0.25"})

        calls = {"first": call(ISSUE), "before": call(CHECK - timedelta(seconds=1)),
                 "after": call(CHECK)}
        scores = {"first": {"checked": CHECK.isoformat(), "actual": -1}}
        rows = paired_controls(calls, scores)
        self.assertEqual(rows["first"], rows["before"])
        self.assertEqual(rows["before"]["no_news"], 0)
        self.assertEqual(rows["after"]["no_news"], -1)
        self.assertEqual(rows["after"]["equal_no_news"], 0)
        self.assertAlmostEqual(float(rows["after"]["pair_weights"][0]), 0.2920473)
        calls["first"]["votes"][2] = -1
        self.assertEqual(paired_controls(calls, scores), rows)
        scores["first"]["checked"] = ISSUE.isoformat()
        with self.assertRaises(ValueError):
            paired_controls(calls, scores)


class TestForwardLedger(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.db = root / "forward.sqlite3"
        self.inbox = root / "batches"
        self.case = review()

    def snapshot(self, day=ISSUE, results=(), view=None):
        return advance(self.db, day, results, view)["EXAMPLE"]

    def test_readiness_only_changes_a_copy(self):
        self.assertEqual(preview(self.db, self.inbox, ISSUE), {})
        self.assertFalse(self.db.exists())
        self.snapshot(view=self.case)
        original = self.db.read_bytes()
        self.inbox.mkdir()
        write_csv(self.inbox / "results.csv", [BASE, TARGET])
        state = preview(self.db, self.inbox, ISSUE)
        self.assertIn("1 pending · 1 with reference · 0 graded", report(state))
        self.assertIn("Accuracy unavailable", report(state))
        self.assertEqual(preview(self.db, self.inbox, CHECK)["EXAMPLE"]["graded"], 1)
        self.assertEqual(original, self.db.read_bytes())
        self.assertFalse(self.snapshot()["history"][0]["has_base"])

    def test_feedback_records_reason_without_text_and_does_not_backfill_from_today(self):
        item = replace(self.case.news.items[0], signal="Unconfirmed")
        case = replace(self.case, news=News((item,), "", 3, 2))
        record = self.snapshot(ISSUE, [BASE], case)["history"][0]
        self.assertEqual(record["votes"][2], None)
        self.assertEqual(record["news_summary"]["received"], 6)
        self.assertIn("1 unconfirmed", record["explanation"]["news"])
        self.assertEqual(record["explanation"]["shares"], [D("0.5"), D("0.5"), 0])
        later = self.snapshot(ISSUE, [BASE], self.case)["history"][0]
        self.assertEqual(later, record)
        self.assertNotIn(item.title, json.dumps(later, default=str))
        self.assertIn("10.5000%", later["explanation"]["test"])

    def test_forecast_explanation_uses_only_frozen_votes(self):
        original = self.snapshot(ISSUE, [BASE], self.case)["history"][0]
        self.assertIn("Without Business, the call would be Stable", original["explanation"]["sensitivity"])
        self.assertIn("News voted Down", original["explanation"]["balance"])
        scored = self.snapshot(CHECK, [TARGET], review(True))["history"][1]
        self.assertEqual(original["explanation"], scored["explanation"])
        self.assertIn("matching the result · News", scored["outcome_review"])
        self.assertIn("did not change the loss", scored["outcome_review"])
        self.assertIn("predicted Up with or without News", scored["outcome_review"])

    def test_only_one_voter_and_no_verified_reference(self):
        p = self.snapshot(view=replace(self.case, prices=None, news=None))["history"][0]
        self.assertEqual(p["explanation"]["shares"], [1, 0, 0])
        self.assertIn("leave no prediction", p["explanation"]["sensitivity"])
        self.assertIn("rise by at least 0.50 percentage points", p["explanation"]["test"])
        self.assertIsNone(p["outcome_review"])
        graded = self.snapshot(CHECK, [BASE, TARGET])["history"][0]
        self.assertIn("News skipped", graded["outcome_review"])
        self.assertIn("10.5000%", graded["explanation"]["test"])

    def test_feedback_distinguishes_unanimous_votes_and_skips(self):
        p = self.snapshot(view=replace(self.case, news=None))["history"][0]
        self.assertEqual(p["explanation"]["shares"], [D("0.5"), D("0.5"), 0])
        self.assertTrue(p["explanation"]["sensitivity"].startswith("No."))
        self.assertIn("unavailable", p["explanation"]["news"])

    def test_news_can_raise_the_error_even_when_it_prevents_an_extreme_call(self):
        p = self.snapshot(view=replace(self.case, prices=None))["history"][0]
        self.assertEqual(p["call"], 0)
        self.assertTrue(p["explanation"]["sensitivity"].startswith("Yes."))
        self.assertIn("less than 0.50", p["explanation"]["test"])
        self.assertIsNone(p["outcome_review"])
        target = replace(TARGET, value=D("10.50"))
        result = self.snapshot(CHECK, [BASE, target])["history"][0]
        self.assertEqual(result["score"]["actual"], 1)
        self.assertIn("strictly between 9.5000% and 10.5000%", result["explanation"]["test"])
        self.assertIn("No. News increased the loss from 0 to 0.5", result["outcome_review"])
        self.assertIn("from Up to Stable", result["outcome_review"])

    def test_only_prospective_news_screen_scores_and_primary_stays_frozen(self):
        case = replace(self.case, prices=None)
        old = replace(case.news.items[0], published=ISSUE - timedelta(days=4))
        view = replace(case, news=replace(case.news, items=(old,)))
        start = self.snapshot(ISSUE, [BASE], view)
        p = start["history"][0]
        self.assertEqual(p["call"], 0)
        self.assertEqual(p["screen"]["call"], 1)
        self.assertIsNone(p["screen"]["vote"])
        self.assertIsNone(start["comparison"]["screen"]["loss"])
        repeat = self.snapshot(ISSUE, [BASE], case)
        self.assertEqual(repeat["history"][0], p)
        done = self.snapshot(CHECK, [TARGET])
        m = done["comparison"]["screen"]
        self.assertIn("Yes. News lowered the loss from 1 to 0.5", done["history"][0]["outcome_review"])
        self.assertEqual((m["abstained"], m["difference"]), (1, D("0.5")))
        self.assertEqual((m["graded"], m["changed"], m["loss"], m["original_loss"]),
                         (1, 1, D(1), D("0.5")))
        self.assertEqual(list(done["weights"]), learn(INITIAL, [1, None, -1], -1)[1])

    def test_issued_once_and_original_votes_never_replaced(self):
        original = self.snapshot(ISSUE, [BASE], self.case)
        repeat = self.snapshot(ISSUE, [BASE], replace(self.case, prices=None, news=None))
        self.assertEqual(repeat["history"], original["history"])
        self.assertEqual(repeat["pending"], 1)
        with closing(sqlite3.connect(self.db)) as con:
            stored = con.execute("SELECT payload FROM calls").fetchone()[0]
        self.assertNotIn("Example faces tax demand", stored)
        self.assertNotIn("quarterly results", stored)
        with self.assertRaises(ValueError):
            self.snapshot(ISSUE - timedelta(seconds=1))

    def test_late_base_wrong_target_and_exact_cutoff(self):
        self.snapshot(view=self.case)
        unknown = replace(BASE, period="2025-09-30")
        holding = self.snapshot(CHECK.replace(hour=17), [unknown, TARGET])
        self.assertFalse(holding["history"][0]["has_result"])
        holding = self.snapshot(CHECK.replace(minute=0), [TARGET])
        self.assertTrue(holding["history"][0]["has_result"])
        self.assertEqual(holding["graded"], 0)
        done = self.snapshot(CHECK, [BASE])
        self.assertEqual(done["graded"], 1)
        self.assertEqual(done["history"][0]["score"]["change_pp"], "-1")

    def test_controls_exclude_pending_and_keep_separate_weights(self):
        def conflicting(view):
            return replace(view, prices=replace(view.prices, change20=D(-2)), news=None)

        c = self.snapshot(ISSUE, [BASE], conflicting(self.case))
        self.assertFalse(c["history"][0]["reconstructed"])
        self.assertTrue(all(r["loss"] is None for r in c["comparison"]["methods"].values()))
        c = self.snapshot(CHECK, [TARGET], conflicting(review(True)))
        new, old = c["history"]
        self.assertEqual((old["controls"]["no_news"], new["controls"]["no_news"]), (0, -1))
        self.assertEqual(new["controls"]["equal_no_news"], 0)
        self.assertEqual(c["comparison"]["graded"], 1)
        self.assertEqual(c["comparison"]["news_active"], 0)
        m = c["comparison"]["methods"]
        self.assertEqual(m["adaptive"]["loss"], c["loss"])
        self.assertEqual(m["equal"]["loss"], c["equal_loss"])
        self.assertEqual(m["stable"], dict(hits=0, loss=D("0.5"), disagreements=0))
        self.assertEqual(m["business"], dict(hits=0, loss=D(1), disagreements=1))
        self.assertEqual(self.snapshot(CHECK)["history"], c["history"])

    def test_legacy_controls_do_not_rewrite_frozen_records(self):
        self.snapshot(ISSUE, [BASE], replace(self.case, prices=None))
        with closing(sqlite3.connect(self.db)) as con, con:
            row = json.loads(con.execute("SELECT payload FROM calls").fetchone()[0])
            del row["controls"]
            del row["screen"]
            del row["news_summary"]
            original = json.dumps(row)
            con.execute("UPDATE calls SET payload=?", (original,))
        c = self.snapshot(CHECK, [TARGET], review(True))
        self.assertEqual(c["comparison"]["reconstructed"], 1)
        self.assertIn("earlier record", c["history"][1]["explanation"]["news"])
        self.assertEqual(c["comparison"]["screen"]["saved"], 1)
        self.assertEqual(c["comparison"]["screen"]["graded"], 0)
        self.assertIsNone(c["comparison"]["screen"]["loss"])
        self.assertEqual(c["comparison"]["news_active"], 1)
        self.assertEqual(c["comparison"]["methods"]["stable"]["hits"], 0)
        self.assertEqual([p["reconstructed"] for p in c["history"]], [False, True])
        self.assertEqual(c["history"][1]["controls"]["no_news"], 1)
        with closing(sqlite3.connect(self.db)) as con:
            self.assertEqual(con.execute("SELECT payload FROM calls WHERE target=?",
                                         (TARGET.period,)).fetchone()[0], original)

    def test_update_before_next_forecast_and_corrections(self):
        self.snapshot(ISSUE, [BASE], self.case)
        first = self.snapshot(CHECK, [TARGET], review(True))
        new, old = first["history"]
        self.assertEqual(new["weights"], old["score"]["after"])
        self.assertEqual((new["call"], new["equal_call"]), (0, 1))
        self.assertEqual((first["hits"], first["graded"], first["pending"]), (0, 1, 1))
        revision = replace(TARGET, eligible="2026-04-24", value=D(11))
        later = self.snapshot(CHECK + timedelta(days=1), [TARGET, revision])
        self.assertEqual(first["history"], later["history"])
        with self.assertRaises(ValueError):
            self.snapshot(CHECK, [replace(TARGET, value=D(8))])

    def test_identifier_change_rolls_back(self):
        self.snapshot(ISSUE, [replace(BASE, isin="AAA")], self.case)
        with self.assertRaises(ValueError):
            self.snapshot(CHECK, [replace(TARGET, isin="BBB")])
        self.assertFalse(self.snapshot(CHECK)["history"][0]["has_result"])

    def test_symbols_isolated(self):
        self.snapshot(ISSUE, [BASE], self.case)
        other = replace(self.case, symbol="ELSE")
        advance(self.db, ISSUE, [], other)
        all_results = advance(self.db, CHECK, [TARGET])
        self.assertEqual(all_results["ELSE"]["graded"], 0)
        self.assertEqual(all_results["ELSE"]["weights"], INITIAL)
        self.assertEqual(all_results["EXAMPLE"]["graded"], 1)

    def test_restart_inbox_and_automatic_followup(self):
        first = Tracker(self.db, self.inbox, key="", clock=lambda: ISSUE)
        write_csv(self.inbox / "a.csv", [BASE])
        first.check(self.case)
        write_csv(self.inbox / "b.csv", [TARGET])
        second = Tracker(self.db, self.inbox, key="", clock=lambda: CHECK)
        reader = Mock(return_value=review(True))
        state = second.maintain(reader)
        self.assertEqual(state["companies"]["EXAMPLE"]["graded"], 1)
        self.assertEqual(state["companies"]["EXAMPLE"]["history"][0]["call"], 0)
        second.maintain(reader)
        reader.assert_called_once_with("EXAMPLE")
        (self.inbox / "bad.csv").write_text("no,header")
        with unittest.mock.patch("builtins.print"):
            state = second.maintain(reader)
        self.assertTrue(state["failed"])
        self.assertEqual(state["companies"]["EXAMPLE"]["graded"], 1)

    def test_results_api_throttle_and_outage(self):
        now = ISSUE
        source = Mock(side_effect=[Unavailable("connection"), [BASE]])
        tracker = Tracker(self.db, self.inbox, key="fake", source=source, clock=lambda: now)
        state, company = tracker.check(self.case)
        self.assertTrue(state["warnings"])
        self.assertFalse(company["history"][0]["has_base"])
        tracker.check()
        self.assertEqual(source.call_count, 1)
        now += timedelta(minutes=15)
        state = tracker.check()
        self.assertTrue(state["companies"]["EXAMPLE"]["history"][0]["has_base"])
        self.assertEqual(source.call_count, 2)
        self.assertNotIn("fake", json.dumps(state, default=str))

    def test_dashboard_with_missing_data(self):
        failed = replace(self.case, financials=None, news=None, prices=None,
                         issues={"prices":"offline", "financials":"offline", "news":"offline"})
        tracker = Tracker(self.db, self.inbox, clock=lambda: ISSUE, key="")
        result = present(*tracker.review("EXAMPLE", lambda _: failed))
        self.assertEqual(result["label"], "Insufficient evidence")
        self.assertFalse(result["state"]["companies"])
        self.assertEqual(result["quarters"], [])


class TestFeed(unittest.TestCase):
    def rows(self, when=CHECK, **kwargs):
        row = dict(symbol="EXAMPLE", isin="ABC", nature="consolidated", period_months=3,
                   period_end="2026-03-31", format="indas", is_reporting_period=True, flags=[],
                   broadcast_at="2026-04-22T14:00:00+05:30", is_revision=False,
                   revenue_from_operations=1000000000, pat_attributable_to_owners=90000000)
        row.update(kwargs)
        fake = Mock(return_value=json.dumps({"data":[row]}))
        return provider("EXAMPLE", when, "example-key", fake)

    def test_data_origin_and_publication(self):
        self.assertEqual(self.rows()[0].value, D(9))
        self.assertEqual(self.rows()[0].eligible, "2026-04-23")
        self.assertFalse(self.rows(when=CHECK.replace(hour=17)))
        self.assertEqual(self.rows(when=CHECK + timedelta(days=5),
                             broadcast_at="2026-04-24T13:00:00+05:30")[0].eligible, "2026-04-27")
        with self.assertRaises(Unavailable):
            fetch("https://www.screener.in/", results_key="fake")

    def test_no_fallback_to_total_profit(self):
        for changes in [dict(pat_attributable_to_owners=None,profit_after_tax=1000),
                        dict(is_revision=True), dict(period_months=6), dict(flags=["warning"]),
                        dict(format="bank"), dict(is_reporting_period=False)]:
            self.assertFalse(self.rows(**changes))
        for changes in [dict(symbol="WRONG"), dict(nature="standalone"), dict(revenue_from_operations=0),
                        dict(broadcast_at="2026-01-03T12:00:00+05:30")]:
            with self.assertRaises(Unavailable):
                self.rows(**changes)
