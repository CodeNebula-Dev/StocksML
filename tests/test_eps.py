"""Offline arithmetic, timestamp, issuer, persistence and dashboard tests for diluted EPS."""

import csv
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal as D
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from stocksml import eps, targets
from stocksml.adaptive import INITIAL
from stocksml.dashboard import example, present
from stocksml.feedback import advance as margin_advance
from stocksml.judgement import IST, Review
from stocksml.market import Financials, Quarter
from stocksml.outcomes import ResultBatch, provider_batch
from stocksml.tracker import Tracker

SYMBOL = "EXAMPLE"
ISSUE = datetime(2026, 1, 23, 18, 15, tzinfo=IST)
CHECK = datetime(2026, 4, 23, 18, 15, tzinfo=IST)
PERIODS = ["2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31"]
DATES = ["2025-04-23", "2025-07-23", "2025-10-23", "2026-01-23", "2026-04-23"]
VALUES = ["4.00", "5.00", "6.00", "7.08", "5.41"]
URL = "https://example.invalid/results"
ISIN = "INE000A01021"
ROWS = [eps.observation(SYMBOL, end, day, x, ISIN, "5.00", URL)
        for end, day, x in zip(PERIODS, DATES, VALUES)]


def view(symbol=SYMBOL):
    quarters = tuple(Quarter(date.fromisoformat(d), D(100), D(i+1)) for i, d in enumerate(
        ["2024-12-31"] + PERIODS[:4]))
    data = Financials("Example Company", "Consolidated", quarters, URL, False, ())
    return Review(symbol, ISSUE, data, None, None, {"prices": "offline", "news": "offline"})


def write(path, n=4, **changes):
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=eps.FIELDS)
        writer.writeheader()
        for end, when, x in zip(PERIODS[:n], DATES, VALUES):
            row = dict(zip(eps.FIELDS, [SYMBOL, end, when[:-2]+"22", when, x, ISIN,
                                       "5", "original", URL, "consolidated", "IndAS", "INR_per_share"]))
            writer.writerow(dict(row, **changes))


class TestNumericalTargets(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "forward.sqlite3"
        self.file = self.root / "eps" / (SYMBOL+".csv")

    def run_eps(self, now=ISSUE, rows=ROWS, minimum=PERIODS[3]):
        return targets.advance(self.db, eps.EPS, SYMBOL, now, rows, minimum=minimum)

    def test_worked_example_and_unchanged_original(self):
        first = self.run_eps()
        p = first["history"][0]
        self.assertEqual(p["experts"], ["7.08", "4.00", "5.52"])
        self.assertEqual(p["scale"], "5.52")
        self.assertEqual(len(p["inputs"]), 4)
        self.assertIsNone(p["score"])
        self.assertEqual(f"{D(p['prediction']):.4f}", "5.5333")
        self.assertEqual(self.run_eps(CHECK.replace(hour=17)), first)
        second = self.run_eps(CHECK)
        new, old = second["history"]
        self.assertEqual({**old, "score": None}, p)
        score = old["score"]
        self.assertEqual(score["errors"], ["1.67", "-1.41", "0.11"])
        self.assertEqual([f"{D(x):.2%}" for x in score["after"]], ["26.66%", "28.96%", "44.38%"])
        self.assertEqual(new["weights"], score["after"])
        self.assertEqual(f"{D(new['prediction']):.2f}", "5.50")
        self.assertEqual(f"{D(new['equal']):.2f}", "5.43")
        self.assertEqual(f"{D(new['learning_effect']):.4f}", "0.0690")
        self.assertEqual(D(new["learning_effect"]) + D(new["input_effect"]),
                         D(new["prediction"]) - D(old["prediction"]))
        self.assertEqual(second["mae"]["mean"], D(".11"))
        self.assertEqual(second, self.run_eps(CHECK, [], None))
        self.assertEqual(second, self.run_eps(CHECK, list(reversed(ROWS))))
        self.assertEqual(example(True)["eps"]["history"][0]["weights"], new["weights"])

    def test_clipping_zero_and_negative_earnings(self):
        call = targets.predict(eps.EPS, [D(0), D(-1), D(0), D(-1)], INITIAL)
        self.assertEqual(call["scale"], 1)
        score = targets.evaluate(eps.EPS, call, D(-100))
        self.assertEqual(score["losses"], [1, 1, 1])
        self.assertEqual(score["absolute"]["adaptive"], D("99.5"))
        self.assertTrue(all(abs(w-INITIAL[0]) < D("1e-25") for w in score["after"]))
        tied = targets.predict(eps.EPS, [D(0)] * 4, INITIAL)
        self.assertEqual(targets.evaluate(eps.EPS, tied, D(0))["error"], 0)

    def test_gap_no_retroactive_issue_and_clock_protection(self):
        gap = self.run_eps(rows=ROWS[:2]+ROWS[3:4])
        self.assertEqual(gap["missing"], [PERIODS[2]])
        self.assertFalse(gap["history"])
        closed = self.run_eps(ISSUE.replace(month=3, day=31), ROWS[:4])
        self.assertFalse(closed["history"])
        late = self.run_eps(CHECK)
        self.assertEqual(late["graded"], 0)
        self.assertEqual(late["history"][0]["target"], "2026-06-30")
        with self.assertRaises(ValueError):
            self.run_eps()

    def test_conflict_rollback_and_ignored_revision(self):
        self.run_eps()
        with self.assertRaises(ValueError):
            self.run_eps(CHECK, [ROWS[-1], replace(ROWS[-1], value=D(55))])
        self.assertEqual(self.run_eps(CHECK, [])["graded"], 0)
        normal = self.run_eps(CHECK)
        revision = replace(ROWS[-1], eligible="2026-04-24", value=D(44))
        self.assertEqual(self.run_eps(CHECK.replace(day=24), [revision]), normal)
        with self.assertRaises(ValueError):
            targets.advance(
                self.db, replace(eps.EPS, rate=D(1)), SYMBOL, CHECK, [])

    def test_separate_company_target_and_share_basis(self):
        self.run_eps()
        self.run_eps(CHECK)
        for spec, symbol in [(eps.EPS, "OTHER"), (targets.Target("synthetic", "units", D(2)), SYMBOL)]:
            r = targets.advance(self.db, spec, symbol, CHECK, [replace(v, symbol=symbol) for v in ROWS],
                                minimum=PERIODS[-1])
            self.assertEqual(r["weights"], INITIAL)
            self.assertEqual(r["graded"], 0)
        self.assertEqual(targets.registered(self.db, eps.EPS), {SYMBOL, "OTHER"})
        with self.assertRaises(ValueError):
            self.run_eps(CHECK, [replace(ROWS[0], symbol="WRONG")])

    def test_changed_share_basis_excluded(self):
        self.run_eps()
        other = replace(ROWS[-1], basis="changed")
        summary = self.run_eps(CHECK, [other])
        self.assertEqual((summary["excluded"], summary["graded"], summary["pending"]), (1, 0, 0))
        self.assertEqual(summary["weights"], INITIAL)
        self.assertIn("basis", summary["note"])
        self.assertFalse(summary["mae"])

    def test_csv_units_and_cutoff(self):
        write(self.file, 5)
        self.assertEqual(eps.filings(SYMBOL, ISSUE, self.file.parent), ROWS[:4])
        for bad in [dict(symbol="OTHER"), dict(scope="standalone"), dict(unit="INR_crore"),
                    dict(share_basis=""), dict(isin=""), dict(source="file:///tmp"),
                    dict(diluted_eps="NaN"), dict(face_value="0"), dict(quarter_end="2025-02-28"),
                    dict(published_on="2026-05-01"), dict(eligible_on="2025-04-26")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                write(self.file, 1, **bad)
                eps.filings(SYMBOL, ISSUE, self.file.parent)

    def test_restart_and_automatic_new_call_without_margin_result(self):
        write(self.file)
        tracker = Tracker(self.db, self.root / "outcomes", key="", clock=lambda: ISSUE)
        result = present(*tracker.review(SYMBOL, lambda _: view()))
        self.assertEqual(result["eps"]["pending"], 1)
        self.assertEqual(result["company"]["pending"], 1)
        write(self.file, 5)
        reader = Mock()
        again = Tracker(self.db, self.root / "outcomes", key="", clock=lambda: CHECK)
        state = again.maintain(reader)
        self.assertEqual(state["eps"][SYMBOL]["graded"], 1)
        self.assertEqual(state["eps"][SYMBOL]["pending"], 1)
        self.assertEqual(state["companies"][SYMBOL]["graded"], 0)
        self.assertEqual(again.maintain(reader)["eps"], state["eps"])
        reader.assert_not_called()
        self.assertEqual(margin_advance(self.db, CHECK)[SYMBOL]["weights"], INITIAL)

    def test_bad_file_isolated_and_ineligible_issuer(self):
        write(self.file, 1, unit="crore")
        tracker = Tracker(self.db, self.root / "inbox", key="", clock=lambda: ISSUE)
        status, company = tracker.check(view())
        self.assertTrue(status["eps"][SYMBOL]["failed"])
        self.assertTrue(status["warnings"])
        self.assertEqual(company["pending"], 1)
        write(self.file)
        recovered = tracker.check()
        self.assertFalse(recovered["warnings"])
        self.assertEqual(recovered["eps"][SYMBOL]["pending"], 1)
        for bad in [dict(scope="Standalone"), dict(financing=True), dict(bank={})]:
            v = replace(view(), financials=replace(view().financials, **bad))
            self.assertIsNone(eps.review_period(v, ISSUE))
        self.assertIsNone(eps.review_period(view(), CHECK))

    def test_result_feed_and_throttle(self):
        source = Mock(return_value=ResultBatch([], ROWS[:4]))
        tracker = Tracker(self.db, self.root / "outcomes", key="sample", clock=lambda: ISSUE, source=source)
        state, _ = tracker.check(view())
        self.assertEqual(state["eps"][SYMBOL]["pending"], 1)
        tracker.check()
        source.assert_called_once()
        self.assertNotIn("sample", json.dumps(state, default=str))

    def test_provider_requires_explicit_diluted_value(self):
        def batch(**changes):
            row = dict(symbol=SYMBOL, isin=ISIN, period_months=3, nature="consolidated",
                       period_end="2026-03-31", format="indas", is_reporting_period=True,
                       flags=[], is_revision=False, broadcast_at="2026-04-22T12:00:00+05:30",
                       pat_attributable_to_owners=9, revenue_from_operations=100,
                       face_value=5, basic_eps=6, diluted_eps="5.41")
            return provider_batch(SYMBOL, CHECK, "fake", get=Mock(return_value=json.dumps(
                {"data":[dict(row, **changes)]})))
        self.assertEqual(batch().eps[0].value, D("5.41"))
        self.assertEqual(batch(pat_attributable_to_owners=None).eps[0].value, D("5.41"))
        for changes in ({"diluted_eps": None}, {"face_value": 0}, {"diluted_eps": "Infinity"}):
            self.assertFalse(batch(**changes).eps)
            self.assertEqual(batch(**changes).margins[0].value, 9)
        for changes in ({"period_months": 12}, {"flags": ["bad"]}, {"is_revision": True},
                        {"broadcast_at": "2026-04-23T12:00:00+05:30"}):
            self.assertFalse(batch(**changes).eps)

    def test_reproducible_walk_forward_without_lookahead(self):
        rows = list(eps.read(eps.SEED, "INFY", date.max))
        run = eps.replay(rows)
        self.assertEqual((len(rows), run["graded"], run["pending"]), (15, 11, 1))
        self.assertEqual(f"{run['mae']['adaptive']:.4f}", "1.4364")
        self.assertLess(run["mae"]["mean"], run["mae"]["adaptive"])
        prefix = eps.replay(rows[:4])
        first = run["history"][-1]
        self.assertEqual(prefix["history"][0], {**first, "score": None})
        self.assertEqual(eps.report()+"\n", (eps.SEED.parents[1]/"reports"/"EPS-Infosys.md").read_text())
