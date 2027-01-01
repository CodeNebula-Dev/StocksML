"""Hand calculations, temporal separation and frozen quarterly feedback."""

from contextlib import closing
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from stocksml import eps, selection, selection_study, unified_study
from stocksml.ledger import encode
from stocksml.tracker import Tracker
from test_quarterly_forecasts import BASE, NEXT, NOW, feed, view
from test_selection import prior
from test_transfer import Review, batch


def forecast(rows=(), last=100, shared=110, name="revenue"):
    return selection.issue(name, "ABC", BASE, dict(basis="same"), dict(last=last, shared=shared),
                           rows, "2026-12-29", recent=[last])


def sample(index, hit=False, **changes):
    record = dict(version=selection.UNIFIED, absolute=index+1, scale=100, interval=dict(hit=hit),
                  errors=dict(equal=9, adaptive=0, blend=0, change=9))
    return prior(**{"symbol": str(index), "unified": record, **changes})


def settle(call, **changes):
    result = dict(symbol="ABC", target=call["target"], eligible="2027-01-15", basis="same",
                  actual=109, source="example")
    return selection.settle(call, dict(result, **changes))


class UnifiedMath(unittest.TestCase):
    def test_initial_estimate_and_disagreement_are_separate_from_interval(self):
        final = forecast()["unified"]
        self.assertEqual((final["prediction"], final["disagreement"], final["scale"]), (105, 5, 105))
        self.assertEqual((final["adaptive_share"], final["change_share"]), (D(".5"), D(".5")))
        self.assertEqual(final["weights"], dict(last=D(".5"), shared=D(".5")))
        self.assertIsNone(final["interval"])
        self.assertEqual(forecast(last=-2, shared=-4, name="owner_profit")["unified"]["prediction"], -3)
        self.assertEqual(forecast(last=1, shared=-10)["unified"]["prediction"], 0)

    def test_two_decisions_and_no_double_weight_for_identical_policies(self):
        call = forecast([sample(0)])
        u = call["unified"]
        # Relative penalty of the losing method is (9/10)/(2+1) in each pair.
        expected = D(".05") + D(".9")/(1+D("-.9").exp())
        self.assertAlmostEqual(u["adaptive_share"], expected)
        self.assertAlmostEqual(u["change_share"], 1-expected)
        self.assertEqual(call["regime"]["weights"], call["weights"])
        self.assertAlmostEqual(u["weights"]["shared"], D(".5") + expected*(expected-D(".5")))
        self.assertAlmostEqual(u["prediction"], 100+10*u["weights"]["shared"])
        self.assertGreater(u["prediction"], 105)
        self.assertLess(u["prediction"], call["prediction"])

    def test_frozen_absolute_errors_and_interval_update_at_the_next_issue(self):
        rows = [sample(i) for i in range(9)]
        self.assertIsNone(forecast(rows[:-1])["unified"]["interval"])
        # Even complete model agreement leaves uncertainty from joint misses.
        call = forecast(rows, shared=100)
        final = call["unified"]
        self.assertEqual((final["disagreement"], final["quantile"], final["interval"]["rank"]),
                         (0, D(".872"), 9))
        self.assertEqual((final["interval"]["lower"], final["interval"]["upper"]), (91, 109))
        self.assertEqual(settle(call)["unified"]["interval"], dict(hit=True, width=18, score=18))
        self.assertEqual(settle(call, actual=110)["unified"]["interval"]["score"], 28)
        tighter = forecast([sample(i, hit=True) for i in range(9)], shared=100)["unified"]
        self.assertEqual(tighter["interval"]["rank"], 8)
        self.assertEqual(tighter["prediction"], final["prediction"])
        self.assertEqual(forecast(rows)["unified"]["interval"]["rank"], 9)
        wide = forecast(rows)["unified"]
        self.assertAlmostEqual(wide["interval"]["upper"]-wide["prediction"], wide["scale"]*D(".09"))

    def test_wrong_target_date_candidates_and_duplicate_grades_do_not_leak(self):
        bad = [sample(1, target="2026-12-31"), sample(2, eligible="2026-12-30"),
               sample(3, name="owner_profit"), sample(4, errors=dict(last=1, fixed=0)),
               sample(5, version="unknown"), sample(6, symbol="ABC", basis="changed")]
        self.assertEqual(forecast(bad), forecast())
        self.assertEqual(forecast([sample(0)]*2), forecast([sample(0)]))
        rows = [sample(1, unified=dict(version="old")), prior(), sample(3)]
        self.assertEqual(forecast(rows)["unified"]["support"], 1)
        self.assertEqual(forecast([sample(i) for i in range(55)])["unified"]["support"], 40)

    def test_settlement_cannot_reconstruct_an_unissued_combination(self):
        call = forecast([sample(0)])
        result = settle(json.loads(encode(call)))
        score = result["unified"]
        self.assertEqual(score["errors"]["adaptive"], abs(call["unified"]["adaptive_prediction"]-109))
        self.assertEqual(score["errors"]["blend"], result["absolute"])
        self.assertEqual(score["errors"]["change"], result["regime"]["absolute"])
        self.assertEqual(score["absolute"], abs(call["unified"]["prediction"]-109))
        self.assertNotIn("unified", settle(call, basis="revised"))
        del call["unified"]
        self.assertNotIn("unified", settle(call))

    def test_all_archived_weights_resolve_to_the_saved_forecast(self):
        for (_, short), rows in selection_study.archive().items():
            for row in rows:
                final = row["unified"]
                self.assertEqual(final["support"], row["support"])
                self.assertEqual(final["weights"].keys(), row["estimates"].keys())
                self.assertTrue(all(w > 0 for w in final["weights"].values()))
                self.assertAlmostEqual(sum(final["weights"].values()), 1)
                point = sum(row["estimates"][k]*w for k, w in final["weights"].items())
                self.assertAlmostEqual(point, final["prediction"])
                if short:
                    self.assertEqual((final["local"], len(final["weights"])), (0, 2))
                if final["interval"]:
                    self.assertLessEqual(final["interval"]["lower"], final["prediction"])
                    self.assertGreaterEqual(final["interval"]["upper"], final["prediction"])

    def test_report_and_comparable_case_counts(self):
        path = Path(__file__).resolve().parents[1]/"reports"/"Unified-Forecast.md"
        self.assertEqual(unified_study.report(), path.read_text().split("\n\n## Additional NSE")[0])
        rows = selection_study.archive()["diluted_eps", False]
        points, ranges = unified_study.compare(rows)
        self.assertEqual((points["blend"]["wins"], points["blend"]["ties"], points["blend"]["losses"]),
                         (30, 4, 18))
        self.assertEqual((ranges["Unified"]["hits"], ranges["Unified"]["n"]), (31, 40))
        self.assertTrue(all(r["n"] == 40 for r in ranges.values()))


class UnifiedLedger(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name)/"tracker.db"

    def tracker(self, now=NOW, results=None):
        return Tracker(self.db, self.db.parent/"inbox", clock=lambda: now,
                       source=Mock(return_value=results), key="test" if results else "")

    def test_live_snapshot_cli_and_partial_result_survive_restart(self):
        before, _ = self.tracker().check(view())
        self.assertEqual(before["unified_version"], selection.UNIFIED)
        for key in ("revenue", "owner_profit", "eps"):
            study = before["selection"][key]["RELIANCE"]
            call = study["history"][0]
            u = call["unified"]
            self.assertEqual(len(u["weights"]), 6 if key == "revenue" else 5)
            desc = eps.describe(dict(before[key]["RELIANCE"], selection=study,
                                     shared=before["shared"][key]["RELIANCE"]))
            self.assertEqual(desc.count("Main forecast"), 1)
            self.assertIn(f"Main forecast · Unified · Predicted · {call['target']} · ₹{D(u['prediction']):,.2f}", desc)
            self.assertIn("Unified 80% target range", desc)
            self.assertIn("Weighted model disagreement", desc)
        partial = feed(pat_attributable_to_owners=None)
        self.assertEqual(self.tracker(NEXT.replace(hour=17), partial).check()["selection"], before["selection"])
        after = self.tracker(NEXT, partial).check()["selection"]
        study = after["revenue"]["RELIANCE"]
        new, old = study["history"]
        self.assertEqual(dict(old, score=None), before["selection"]["revenue"]["RELIANCE"]["history"][0])
        self.assertEqual(study["unified"]["graded"], 1)
        self.assertEqual(study["unified"]["mae"], D(old["score"]["unified"]["absolute"]))
        self.assertNotEqual(new["unified"]["adaptive_share"], old["unified"]["adaptive_share"])
        self.assertEqual(after["eps"]["RELIANCE"]["unified"]["graded"], 0)
        self.assertEqual(self.tracker(NEXT).check()["selection"], after)

    def test_legacy_pending_call_stays_unchanged_and_ungraded_by_unified(self):
        self.tracker().check(view())
        with closing(sqlite3.connect(self.db)) as conn, conn:
            match = "WHERE kind='call' AND name='revenue' AND symbol='RELIANCE'"
            raw, = conn.execute("SELECT payload FROM selector_events " + match).fetchone()
            prior_call = json.loads(raw)
            del prior_call["unified"]
            conn.execute("UPDATE selector_events SET payload=? " + match, (encode(prior_call),))
        call = self.tracker().check()["selection"]["revenue"]["RELIANCE"]["history"][0]
        self.assertEqual(call, dict(prior_call, score=None))
        study = self.tracker(NEXT, feed()).check()["selection"]["revenue"]["RELIANCE"]
        self.assertEqual(study["unified"]["graded"], 0)
        self.assertNotIn("unified", study["history"][1]["score"])
        self.assertIn("unified", study["history"][0])

    def test_one_quarter_saved_and_revision_preview_excluded(self):
        review = Review("XYZ", NOW, None, None, None, {"financials": "offline"})
        preview, _ = self.tracker(results=batch(is_revision=True)).check(review)
        self.assertFalse(any(preview["selection"].values()))
        state, _ = self.tracker(results=batch()).check(review)
        study = state["selection"]["revenue"]["XYZ"]
        self.assertEqual(set(study["history"][0]["unified"]["weights"]), {"last", "shared"})
        desc = eps.describe(dict(state["revenue"]["XYZ"], selection=study, shared=state["shared"]["revenue"]["XYZ"]))
        self.assertEqual(desc.count("Main forecast"), 1)
        self.assertIn("Main forecast · Unified", desc)
