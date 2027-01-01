"""Offline coverage feedback, proof against hindsight and archive isolation."""

from decimal import Decimal as D
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from stocksml import (amounts, calibration_study as study, eps, quarterly_panel as panel,
                      selection, selection_study)
from stocksml.data import shift_quarter
from stocksml.ledger import encode
from stocksml.tracker import Tracker
from test_quarterly_forecasts import NEXT, NOW, feed, view
from test_selection import prior, predict


def history(n, misses):
    return [prior(f"S{i:02}", absolute=i+1,
                  calibrated=dict(version=selection.CALIBRATION, hit=i >= misses)) for i in range(n)]


class CalibrationTests(unittest.TestCase):
    def test_first_range_warm_up_and_legacy_scores(self):
        self.assertIsNone(predict(history(8, 0))["calibration"]["interval"])
        rows = [prior(str(i), absolute=i+1) for i in range(9)]
        trial = predict(rows)
        self.assertEqual(trial["calibration"]["tested"], 0)
        self.assertEqual(trial["calibration"]["interval"], trial["interval"])
        self.assertEqual(trial["interval"]["rank"], 8)
        legacy = dict(trial)
        del legacy["calibration"]
        result = dict(symbol="ABC", basis="same", target=trial["target"], eligible="2027-01-18",
                      source="test", actual=104)
        self.assertNotIn("calibrated", selection.settle(legacy, result))
        self.assertNotIn("calibrated", selection.settle(predict(), result))
        self.assertNotIn("calibrated", selection.settle(trial, dict(result, excluded="revised")))

    def test_rank_moves_both_ways_without_changing_point_or_target(self):
        for misses, quantile, rank in ((0, ".72", 30), (8, ".80", 33), (12, ".84", 35), (40, ".95", 39)):
            row = predict(history(40, misses))
            adjustment = row["calibration"]
            self.assertEqual(adjustment["tested"], 40)
            self.assertEqual(adjustment["misses"], misses)
            self.assertEqual(adjustment["quantile"], D(quantile))
            self.assertEqual(adjustment["interval"]["nominal"], D(".80"))
            self.assertEqual(adjustment["interval"]["rank"], rank)
            self.assertEqual(row["interval"]["rank"], 33)
            self.assertEqual(row["prediction"], predict(history(40, 8))["prediction"])
        self.assertEqual(predict(history(9, 9))["calibration"]["interval"]["rank"], 9)

    def test_grades_both_intervals_from_frozen_values(self):
        trial = predict(history(40, 12))
        saved = json.loads(encode(trial))
        result = dict(symbol="ABC", basis="same", target=trial["target"], eligible="2027-01-18",
                      source="test", actual=trial["prediction"]+34)
        score = selection.settle(saved, result)
        self.assertEqual(score["interval"], dict(hit=False, width=66, score=76))
        self.assertEqual(score["calibrated"], dict(version=selection.CALIBRATION, hit=True, width=70, score=70))
        self.assertEqual(encode(trial), encode(saved))
        self.assertEqual(study.measure([dict(trial, score=score)], "adaptive", True)["score"], D(".7"))

    def test_window_version_release_and_target_filters(self):
        old = dict(version="different", hit=False)
        ignored = [prior("OTHER", calibrated=old), dict(history(1, 1)[0], symbol="WAIT", eligible="2027-01-18"),
                   dict(history(1, 1)[0], symbol="PROFIT", name="owner_profit")]
        trial = predict(history(10, 1)+ignored)
        self.assertEqual((trial["calibration"]["tested"], trial["calibration"]["misses"]), (10, 1))
        self.assertEqual(predict(history(44, 4)), predict(history(44, 4)[4:]))
        self.assertEqual(predict(history(40, 8)), predict(history(40, 8)*2))

    def test_live_restart_and_late_release(self):
        with TemporaryDirectory() as folder:
            def tracker(now, result=None):
                return Tracker(Path(folder)/"study.db", Path(folder)/"inbox",
                               key="test" if result else "", clock=lambda: now, source=Mock(return_value=result))
            before, _ = tracker(NOW).check(view())
            first = before["selection"]["revenue"]["RELIANCE"]["history"][0]
            self.assertEqual(before["calibration_version"], selection.CALIBRATION)
            self.assertTrue(first["calibration"]["interval"])
            partial = feed(pat_attributable_to_owners=None)
            early = tracker(NEXT.replace(hour=17), partial).check()
            self.assertEqual(before["selection"], early["selection"])
            state = tracker(NEXT, partial).check()
            result = state["selection"]["revenue"]["RELIANCE"]
            self.assertEqual(result["calibrated_ranges"], 1)
            second, old = result["history"]
            self.assertEqual(dict(old, score=None), first)
            self.assertEqual(result["calibrated_hits"], int(old["score"]["calibrated"]["hit"]))
            self.assertEqual(second["calibration"]["tested"], 40)
            self.assertEqual(state["selection"]["eps"]["RELIANCE"]["calibrated_ranges"], 0)
            self.assertEqual(state["selection"], tracker(NEXT).check()["selection"])
            self.assertIn("Adaptive coverage", eps.describe(dict(state["revenue"]["RELIANCE"], selection=result)))

    def test_reviewed_examples_and_offline_report(self):
        row = next(r for r in selection_study.archive()["revenue", True]
                   if r["symbol"] == "HCLTECH" and r["target"] == "2025-09-30")
        self.assertEqual(row["support"], 24)
        self.assertEqual(row["calibration"]["quantile"], D(".824"))
        self.assertEqual(row["calibration"]["interval"]["rank"], 21)
        self.assertFalse(row["score"]["interval"]["hit"])
        self.assertTrue(row["score"]["calibrated"]["hit"])
        report = (Path(__file__).resolve().parents[1]/"reports"/"Adaptive-Calibration.md").read_text()
        self.assertEqual(study.report(), report.split("\n\n## Additional NSE")[0])
        self.assertIsNone(study.measure([], "original"))


class PanelTests(unittest.TestCase):
    def test_bad_archive_and_overlapping_roster(self):
        with self.assertRaises(ValueError):
            panel.read(b"new unreviewed data")
        with self.assertRaises(ValueError):
            panel.run(eps.EPS, {"INFY": "Software"}, {"INFY": {}})
        self.assertEqual(panel.proxy_date("2025-12-31"), "2026-03-02")

    def sample(self, final=112):
        series = {}
        for symbol in ("FIRST", "SECOND"):
            rows = {}
            for i, value in enumerate((100, 98, 110, 108, 115, final)):
                end = shift_quarter("2024-12-31", i)
                rows[end] = dict(symbol=symbol, period=end, source="test", basis="same", isin=symbol,
                                 eligible=panel.proxy_date(end), value=D(value))
            series[symbol] = rows
        return series

    def test_frozen_before_grading_and_symbol_order_independent(self):
        groups = {"SECOND": "Group", "FIRST": "Group"}
        original = panel.run(amounts.REVENUE, groups, self.sample())
        altered = panel.run(amounts.REVENUE, groups, dict(reversed(list(self.sample(1000).items()))))
        for short in (False, True):
            self.assertEqual(len(original[short]), 6 if short else 4)
            for left, right in zip(original[short], altered[short]):
                self.assertEqual(dict(left, score=None), dict(right, score=None))
                self.assertEqual(len(left["estimates"]), 2 if short else 6)
                self.assertLess(left["cutoff"], left["target"])
                self.assertGreater(left["score"]["eligible"], left["target"])
        self.assertNotEqual(original[False][-1]["score"], altered[False][-1]["score"])

    def test_gap_starts_over_and_no_external_results_are_cached(self):
        series = self.sample()
        for rows in series.values():
            del rows["2025-06-30"]
        self.assertFalse(panel._full_forecasts(series["FIRST"], amounts.REVENUE))
        snapshot = encode(selection_study.archive()["revenue", True])
        result = panel.run(amounts.REVENUE, dict(FIRST="Auto", SECOND="Auto"), series, seeded=False)
        self.assertFalse(result[False])
        self.assertEqual(len(result[True]), 6)
        self.assertFalse(result[True][0]["interval"])
        self.assertEqual(snapshot, encode(selection_study.archive()["revenue", True]))

    def test_download_size_and_digest_fence(self):
        with patch.object(panel, "build_opener") as opener:
            read = opener.return_value.open.return_value.__enter__.return_value.read
            read.return_value = b"untrusted"
            with self.assertRaises(ValueError):
                panel.read(panel.download())
            read.assert_called_once_with(2_000_001)
