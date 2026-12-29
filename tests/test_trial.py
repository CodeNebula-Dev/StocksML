"""The context comparison and the planned cohort use only fictional inputs here."""

from contextlib import closing
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from stocksml.dashboard import context_example
from stocksml.data import shift_quarter
from stocksml.feedback import advance, context_summary, learn, INITIAL
from stocksml.judgement import IST, Review
from stocksml.market import Financials, Prices, Quarter
from stocksml.news import News, Item
from stocksml.outcomes import Result
from stocksml.tracker import Tracker
from stocksml.trial import SYMBOLS, cohort, report, window

JAN = datetime(2027, 1, 23, 18, 15, tzinfo=IST)
APR = JAN.replace(month=4)
JUL = JAN.replace(month=7)


def review(when, symbol="INFY", age=1, signal="Risk to check"):
    end = (when.date().replace(day=1) - timedelta(days=1)).isoformat()
    quarters = tuple(Quarter(date.fromisoformat(shift_quarter(end, k)), D(100), D(10 + k))
                     for k in range(-4, 1))
    data = Financials("Test", "Consolidated", quarters, "", False, ())
    market = Prices(when.date(), D(100), D(3), D(1), "")
    feed = None
    if age is not None:
        item = Item(when - timedelta(days=age), "Test faces tax demand", "Test", "",
                    "Regulation", signal)
        feed = News((item,), "", 0, 0)
    return Review(symbol, when, data, market, feed, {})


def filing(when, margin):
    return Result("INFY", (when.date().replace(day=1) - timedelta(days=1)).isoformat(), when.date().isoformat(),
                  D(margin), "https://example.invalid/filing")


class Trial(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name)/"test.sqlite3"
        self.inbox = Path(folder.name)/"inbox"

    def issue(self, when, margin=None, **kwargs):
        rows = [filing(when, margin)] if margin is not None else []
        return advance(self.db, when, rows, review(when, **kwargs))["INFY"]

    def test_worked_example_matches_three_real_ledger_steps(self):
        demo = context_example()
        first = self.issue(JAN, 10, age=4)["history"][0]
        self.assertEqual(first["context_trial"]["group"], "other")
        second = self.issue(APR, 11)["history"][0]
        self.assertEqual(second["context_trial"]["n"], 0)
        company = self.issue(JUL, 10)
        third = company["history"][0]
        t = third["context_trial"]
        self.assertEqual(advance(self.db, JUL)["INFY"]["history"], company["history"])
        self.assertEqual(t["n"], 1)
        self.assertEqual(D(t["mix"]), D("0.2"))
        self.assertEqual((third["call"], t["call"], demo["other"]["call"]), (1, 0, 1))
        self.assertEqual(D(t["strength"]), demo["event"]["strength"])
        self.assertEqual(tuple(map(D, third["weights"])), tuple(demo["weights"]))
        self.assertAlmostEqual(float(demo["other"]["strength"]), 0.355026407)
        self.assertEqual(company["comparison"]["context"]["graded"], 2)
        self.assertEqual(company["comparison"]["context"]["changed"], 0)
        later = JUL.replace(month=10)
        done = advance(self.db, later, [filing(later, 10)])["INFY"]
        stats = done["comparison"]["context"]
        self.assertEqual((stats["graded"], stats["changed"], stats["informed"]), (3, 1, 1))
        self.assertEqual(stats["difference"], -D("0.5")/3)
        self.assertEqual(done["history"][0]["context_trial"], t)
        self.assertEqual(done["weights"], learn(tuple(demo["weights"]), third["votes"], 0)[1])
        self.assertEqual(cohort({"INFY": done}, later)["stats"], dict(stats, expired=0))

    def test_late_grade_never_changes_an_issued_comparison(self):
        self.issue(JAN, 10)
        original = self.issue(APR)["history"][0]
        self.assertEqual(original["context_trial"]["n"], 0)
        checked = APR + timedelta(days=1)
        late = advance(self.db, checked, [filing(APR, 9)])["INFY"]
        self.assertEqual(late["history"][0]["context_trial"], original["context_trial"])
        self.assertEqual(self.issue(JUL)["history"][0]["context_trial"]["n"], 1)

    def test_missing_coverage_falls_back_and_does_not_learn(self):
        first = self.issue(JAN, 10, age=None)["history"][0]
        self.assertEqual(first["context_trial"]["group"], "unavailable")
        self.assertEqual(first["context_trial"]["call"], first["call"])
        item = self.issue(APR, 9, age=4)
        self.assertEqual(item["history"][0]["context_trial"]["n"], 0)
        self.assertEqual(item["comparison"]["context"]["unavailable"], 1)

    def test_agreement_is_excluded_from_local_training(self):
        self.issue(JAN, 10, signal="Potential support")
        item = self.issue(APR, 9)["history"][0]
        self.assertEqual(item["context_trial"]["n"], 0)
        self.assertEqual(item["context_trial"]["local_weights"], list(map(str, INITIAL)))

    def test_older_calls_never_acquire_a_trial(self):
        self.issue(JAN, 10)
        with closing(sqlite3.connect(self.db)) as conn, conn:
            row = json.loads(conn.execute("SELECT payload FROM calls").fetchone()[0])
            del row["context_trial"]
            conn.execute("UPDATE calls SET payload=?", (json.dumps(row),))
        item = self.issue(APR, 11)
        self.assertNotIn("context_trial", item["history"][1])
        self.assertEqual(item["history"][0]["context_trial"]["n"], 0)
        self.assertEqual(item["comparison"]["context"]["graded"], 0)
        self.assertEqual(cohort({"INFY": item}, APR)["rows"][0]["status"], "No paired call")
        self.assertIsNone(context_summary([(row, None)])["difference"])

    def test_fixed_denominator_and_date_boundaries(self):
        start, end, deadline = window("2027-03-31")
        self.assertEqual([str(d) for d in (start, end, deadline)],
                         ["2027-01-01", "2027-03-01", "2027-06-29"])
        for day, expected in [("2026-12-31","Upcoming"), ("2027-01-01","Open"),
                              ("2027-03-01","Open"), ("2027-03-02","Missed window")]:
            plan = cohort({}, datetime.fromisoformat(day).replace(tzinfo=IST))
            self.assertEqual(len(plan["rows"]), 12)
            self.assertEqual(plan["rows"][0]["status"], expected)
        self.assertIn("No graded pairs", report(plan))
        company = self.issue(JAN)
        self.assertEqual(cohort({"INFY": company}, JAN)["rows"][0]["status"], "Missing reference")
        company["history"][0]["issued"] = "2027-03-01T18:30:00+00:00"
        self.assertEqual(cohort({"INFY": company}, APR)["rows"][0]["status"], "Outside window")

    def test_grading_deadline_is_separate_from_normal_learning(self):
        self.issue(JAN, 10)
        day = datetime(2027, 6, 30, 18, tzinfo=IST)
        data = advance(self.db, day, [filing(APR, 9)])
        self.assertEqual(data["INFY"]["graded"], 1)
        self.assertEqual(cohort(data, day)["rows"][0]["status"], "Missing at deadline")
        stats = cohort(data, day)["stats"]
        self.assertEqual((stats["graded"], stats["pending"], stats["expired"], stats["saved"]), (0, 0, 1, 1))
        self.assertEqual(cohort(data, APR)["stats"]["pending"], 1)
        data["INFY"]["history"][0]["score"]["checked"] = "2027-06-29T23:59:59+05:30"
        self.assertEqual(cohort(data, day)["stats"]["graded"], 1)

    def test_collection_is_opt_in_only_and_stops_after_issuance(self):
        clock = Mock(return_value=JAN.replace(hour=17))
        read = Mock(side_effect=lambda symbol: review(clock(), symbol))
        plain = Tracker(self.db, self.inbox, key="", clock=lambda: JAN)
        plain.maintain(read)
        pilot = Tracker(self.db, self.inbox, key="", clock=clock, trial=True)
        pilot.maintain(read)
        read.assert_not_called()
        clock.return_value = JAN
        status = pilot.maintain(read)
        self.assertEqual(set(status["companies"]), set(SYMBOLS))
        self.assertEqual(status["pilot"]["stats"]["pending"], 3)
        clock.return_value = JAN + timedelta(days=1)
        pilot.maintain(read)
        restarted = Tracker(self.db, self.inbox, key="", clock=clock, trial=True)
        self.assertEqual(restarted.maintain(read)["pilot"], status["pilot"])
        self.assertEqual(read.call_count, 3)

    def test_retry_only_once_per_evening_for_unavailable_filings(self):
        clock = Mock(return_value=JAN)
        missing = Mock(side_effect=lambda s: Review(s, clock(), None, None, None, {"financials": "No result"}))
        pilot = Tracker(self.db, self.inbox, key="", clock=clock, trial=True)
        pilot.maintain(missing)
        pilot.maintain(missing)
        self.assertEqual(missing.call_count, 3)
        clock.return_value = JAN + timedelta(days=1)
        pilot.maintain(missing)
        self.assertEqual(missing.call_count, 6)
        clock.return_value = JAN.replace(month=3)
        pilot.maintain(missing)
        self.assertEqual(missing.call_count, 6)
