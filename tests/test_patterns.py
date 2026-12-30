"""Trend fits, seasonal matching, delayed feedback and matched historical controls."""

from contextlib import closing
from dataclasses import replace
from datetime import datetime
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from stocksml import adaptive, eps, patterns, season_study, sectors, targets
from stocksml.dashboard import example
from stocksml.learn import IST


def issue(values, **kwargs):
    return patterns.issue(values, D(10), D(2), D("0.10"), **kwargs)


class PatternTests(unittest.TestCase):
    def test_warm_up_scores_only_available_votes(self):
        with self.assertRaises(ValueError):
            issue([1, 2, 3])
        with self.assertRaises(ValueError):
            issue([1, 2, 3, "NaN"])
        first = issue([1, 2, 3, 4])
        self.assertEqual(first["votes"], (4, 5, None))
        self.assertEqual(first["trial"]["prediction"], D("4.5"))
        score = patterns.settle(first, D(5))
        self.assertEqual(score["losses"], [D(".1"), 0, None])
        weights = score["trial"]["after"]
        self.assertGreater(weights[1], weights[0])
        self.assertAlmostEqual(weights[2], D(1)/3)
        second = issue([1, 2, 3, 4, 5], previous=score)
        self.assertEqual(second["votes"], (5, 6, 6))
        self.assertEqual(second["changes"], [4])
        self.assertEqual(list(second["trial"]["weights"]), weights)
        result = patterns.settle(second, D(6))
        self.assertGreater(result["trial"]["rate"], 2)
        self.assertAlmostEqual(sum(result["trial"]["after"]), D(1))

    def test_trend_handles_a_spike_flat_series_and_losses(self):
        fitted = issue([10, 12, 14, 16, 99, 20, 22, 24])
        self.assertEqual((fitted["slope"], fitted["intercept"], fitted["votes"][1]), (2, 10, 26))
        self.assertEqual(issue([7]*8)["trial"]["prediction"], 7)
        self.assertEqual(issue([9, 7, 5, 3, 1])["votes"], (1, -1, -1))
        self.assertEqual(issue([9, 7, 5, 3, 1], revenue=True)["votes"], (1, 0, 0))

    def test_annual_change_and_quarter_alignment(self):
        # One cycle of 100/80/90/120 with 10 of annual growth.
        seasonal = issue([100, 80, 90, 120, 110, 90, 100, 130])
        self.assertEqual(seasonal["changes"], [10]*4)
        self.assertEqual(seasonal["votes"][2], 120)
        self.assertEqual(issue([100, 80, 90, 120, 110])["votes"][2], 90)
        self.assertEqual(issue([100, 80, 90, 120, 110, 86])["votes"][2], 98)
        self.assertEqual(issue([9999, 100, 80, 90, 120, 110, 90, 100, 130]), seasonal)

    def test_dashboard_and_cli_example(self):
        review = example(True)["revenue"]
        trial = review["history"][0]["patterns"]
        self.assertEqual((trial["slope"], trial["intercept"]), ("45", "880"))
        self.assertEqual(trial["votes"], ["1100", "1105", "1120"])
        self.assertAlmostEqual(D(trial["trial"]["prediction"]), D("1108.389376"), places=6)
        self.assertEqual(review["pattern_comparison"]["seasonal_count"], 0)
        self.assertIn("₹1,108.39", eps.describe(review))


class FrozenTrialTests(unittest.TestCase):
    def setUp(self):
        self.rows = list(eps.read(eps.SEED, "INFY", sectors.CUTOFF))
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name)/"forecasts.db"

    def run_at(self, index, rows=None, db=None):
        ref = self.rows[index]
        now = datetime.fromisoformat(ref.eligible + "T18:15").replace(tzinfo=IST)
        return targets.advance(db or self.db, eps.EPS, "INFY", now, self.rows if rows is None else rows,
                               minimum=ref.period)

    def test_future_filings_and_restarts(self):
        initial = self.run_at(7)
        call = initial["history"][0]
        altered = self.rows[:8] + [replace(self.rows[8], value=D(123))]
        other = self.run_at(7, altered, ":memory:")
        self.assertEqual(initial, other)
        self.assertEqual(len(call["patterns"]["older_inputs"]), 4)
        self.assertEqual(call["patterns"]["quarters"], 8)
        next_run = self.run_at(8)
        self.assertEqual(self.run_at(8), next_run)
        self.assertEqual(next_run["history"][1]["patterns"], call["patterns"])
        self.assertEqual(next_run["pattern_comparison"]["count"], 1)
        self.assertEqual(next_run["pattern_comparison"]["seasonal_count"], 1)
        old = next_run["history"][1]["score"]["patterns"]
        self.assertEqual(next_run["history"][0]["patterns"]["trial"]["weights"], old["trial"]["after"])
        self.assertEqual(self.run_at(9)["pattern_comparison"]["count"], 2)

    def test_history_stops_at_gaps_basis_or_identifier_changes(self):
        rows = [replace(row, isin="issuer") for row in self.rows]
        for replacement in ([], [replace(rows[3], basis="split")], [replace(rows[3], isin="other")],
                            [replace(rows[3], isin="")]):
            with self.subTest(replacement=replacement):
                trial = self.run_at(7, rows[:3]+replacement+rows[4:], ":memory:")["history"][0]["patterns"]
                self.assertEqual(trial["older_inputs"], [])
                self.assertIsNone(trial["votes"][2])
        self.assertEqual(self.run_at(7, rows[:5]+rows[6:], ":memory:")["pending"], 0)

    def test_old_pending_call_is_never_reconstructed(self):
        self.run_at(4)
        with closing(sqlite3.connect(self.db)) as conn, conn:
            old = json.loads(conn.execute("SELECT payload FROM numeric_events WHERE kind='call'").fetchone()[0])
            del old["patterns"]
            conn.execute("UPDATE numeric_events SET payload=? WHERE kind='call'", (json.dumps(old),))
        summary = self.run_at(5)
        self.assertIsNone(summary["pattern_comparison"])
        self.assertNotIn("patterns", summary["history"][1]["score"])
        self.assertEqual(summary["speed_comparison"]["count"], 1)
        self.assertEqual(tuple(map(D, summary["history"][0]["patterns"]["trial"]["weights"])), adaptive.INITIAL)
        self.assertEqual(self.run_at(6)["pattern_comparison"]["count"], 1)

    def test_missing_forecast_resets_learning_even_if_all_reports_arrive(self):
        self.run_at(3)
        self.run_at(4)
        later = self.run_at(7)
        self.assertEqual(later["graded"], 2)
        trial = later["history"][0]["patterns"]
        self.assertEqual(trial["quarters"], 8)
        self.assertEqual(tuple(map(D, trial["trial"]["weights"])), adaptive.INITIAL)

    def test_exclusion_resets_trial_learning(self):
        self.run_at(3)
        graded = self.run_at(4)
        self.assertNotEqual(graded["history"][0]["patterns"]["trial"]["weights"],
                            graded["history"][1]["patterns"]["trial"]["weights"])
        changed = self.rows[:5]+[replace(row, basis="new") for row in self.rows[5:]]
        summary = self.run_at(5, changed)
        self.assertEqual(summary["excluded"], 1)
        self.assertNotIn("patterns", summary["history"][0]["score"])
        after = self.run_at(8, changed)["history"][0]["patterns"]
        self.assertEqual(after["quarters"], 4)
        self.assertEqual(tuple(map(D, after["trial"]["weights"])), adaptive.INITIAL)


class StudyTests(unittest.TestCase):
    def test_relative_change_weights_each_issuer_once(self):
        rows = [dict(symbol=s, fixed=D(10), combined=D(9), actual=D(0)) for s in sectors.SECTORS]
        rows += [dict(symbol="INFY", fixed=D(10), combined=D(9), actual=D(0))]*4
        rows[1].update(fixed=D(1000), combined=D(1500))
        self.assertEqual(season_study.relative_change(rows, "combined"), 0)
        rows[1].update(fixed=D(0))
        self.assertIsNone(season_study.relative_change(rows, "combined"))

    def test_pairing_cold_starts_and_seasonal_coverage(self):
        for common, n, ready in ((False, 52, 46), (True, 24, 18)):
            rows = season_study.sample(common)
            self.assertEqual(len(rows), 4*n)
            for name, _, _ in sectors.TARGETS:
                group = [p for p in rows if p["name"] == name]
                self.assertEqual(len(group), n)
                self.assertEqual(sum(p["seasonal"] is not None for p in group), ready)
                for symbol in sectors.SECTORS:
                    run = [p for p in group if p["symbol"] == symbol]
                    self.assertEqual(len(run), 4 if common or symbol in ("RELIANCE", "TATACONSUM") else 11)
                    self.assertIsNone(run[0]["seasonal"])
                    self.assertEqual(run[0]["no_season"], run[0]["combined"])
                    self.assertEqual(run[0]["no_trend"], run[0]["last"])
                    for i, p in enumerate(run):
                        self.assertEqual(p["patterns"]["quarters"], min(8, i+4))
                        self.assertTrue(p["issue"] < p["target"] < p["grade"])
                        if i:
                            self.assertEqual(run[i-1]["grade"], p["issue"])
                            self.assertIsNotNone(p["seasonal"])

    def test_paper_and_dashboard_values(self):
        path = Path(__file__).resolve().parents[1]/"reports"/"Trend-and-Seasonality.md"
        self.assertEqual(path.read_text(), season_study.report()+"\n")
        study = sectors.dashboard_results()["SUNPHARMA"]["rows"][1]
        self.assertEqual(round(study["combined"], 6), D("416.070133"))
        self.assertEqual(study["seasonal_count"], 10)
        rows = [p for p in season_study.sample() if p["name"] == "revenue"]
        self.assertEqual(season_study.record(rows, "fixed"), "47 / 0 / 5")
        self.assertEqual(season_study.record(rows, "variable"), "47 / 0 / 5")
        self.assertLess(sectors.mean_error(rows, "drift"), sectors.mean_error(rows, "combined"))
