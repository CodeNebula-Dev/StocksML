"""The supplemental replay is separate from both the original pilot and live calls."""

from datetime import date
from pathlib import Path
import unittest

from stocksml.data import FILINGS
from stocksml.ledger import run
from stocksml.learn import report as pilot_report
from stocksml import rates
from stocksml.validation import CUTOFF, EXTENSION, experiment, reconcile, report


class TestValidation(unittest.TestCase):
    def test_rate_replay_reproduces_fixed_model_and_report(self):
        expanded, _, _, _ = experiment()
        rows = rates.replay(expanded["events"])
        results = rates.measurements(rows)
        self.assertEqual(results[1][1], expanded["pooled"]["mae"]["adaptive"])
        self.assertEqual(len(rows), 30)
        self.assertEqual(len(results), 5)
        self.assertEqual(rates.measurements([r for r in rows if "actual" not in r]), [])
        file = Path(__file__).resolve().parents[1] / "reports" / "Learning-Rates.md"
        self.assertEqual(file.read_text(encoding="utf-8"), rates.report() + "\n")

    def test_rate_mixture_does_not_see_later_outcomes(self):
        events = experiment()[0]["events"]
        partial = rates.replay([e for e in events if e["date"] < "2025-10-01"])
        full = {(r["symbol"], r["target"]): r for r in rates.replay(events)}
        for r in partial:
            final = full[r["symbol"], r["target"]]
            self.assertEqual(r["mix"], final["mix"])
            self.assertEqual(r["predictions"], final["predictions"])
            self.assertAlmostEqual(sum(r["mix"]), 1, places=24)
        self.assertTrue(any(r["mix"] != rates.INITIAL for r in partial))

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
