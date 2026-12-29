"""The supplemental replay is separate from both the original pilot and live calls."""

from datetime import date
from pathlib import Path
import unittest

from stocksml.data import FILINGS
from stocksml.ledger import run
from stocksml.learn import report as pilot_report
from stocksml.validation import CUTOFF, EXTENSION, experiment, reconcile, report


class TestValidation(unittest.TestCase):
    def test_matched_targets_and_unchanged_pilot(self):
        expanded, forecasts, scores, extra = experiment()
        self.assertEqual((len(expanded["filings"]), len(forecasts), len(scores), len(extra)),
                         (39, 30, 27, 8))
        self.assertEqual(expanded["pooled"]["direction_hits"], 21)
        self.assertEqual({m["scored"] for m in expanded["metrics"].values()}, {9})
        for s in scores:
            f = forecasts[s["symbol"], s["target"]]
            self.assertLess(f["date"], s["target"])
            self.assertLess(s["target"], s["date"])
        original = run(CUTOFF)
        self.assertEqual(original["pooled"]["scored"], 19)
        for event in original["events"]:
            self.assertIn(event, expanded["events"])

    def test_publication_is_not_eligibility(self):
        paths = (FILINGS, EXTENSION)
        before = date(2025, 7, 10)
        self.assertEqual(run(before), run(before, paths))
        eligible = run(date(2025, 7, 11), paths)
        scores = [e["symbol"] for e in eligible["events"]
                  if e["target"] == "2025-06-30" and e["kind"] == "score"]
        self.assertEqual(scores, ["TCS"])

    def test_changed_comparatives_require_review(self):
        rows = run(CUTOFF, (FILINGS, EXTENSION))["filings"]
        tcs = next(r for r in rows if r["symbol"] == "TCS" and r["quarter_end"] == "2026-03-31")
        for key in ("prev_revenue", "prev_profit", "year_ago_revenue", "year_ago_profit"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                reconcile(rows, [dict(tcs, **{key: "0"})])

    def test_published_results_are_reproducible(self):
        folder = Path(__file__).resolve().parents[1] / "reports"
        self.assertEqual((folder / "Validation-FY26.md").read_text(encoding="utf-8"), report() + "\n")
        pilot = (folder / "Adaptive-2026-04-24.md").read_text(encoding="utf-8")
        self.assertEqual(pilot, pilot_report(run(CUTOFF)) + "\n")
