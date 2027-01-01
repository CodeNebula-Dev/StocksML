"""Small hand checks and prospective integration with isolated quarterly ledgers."""

from contextlib import closing
from decimal import Decimal as D
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from stocksml import eps, selection, selection_live, selection_study
from stocksml.dashboard import example
from stocksml.ledger import encode
from stocksml.tracker import NUMERICAL, Tracker
from test_quarterly_forecasts import BASE, NEXT, NOW, feed, view
from test_transfer import batch, Review


def prior(symbol="OTHER", **changes):
    record = dict(version=selection.VERSION, name="revenue", symbol=symbol, target=BASE, basis="same",
                  eligible="2026-10-29", scale=100, errors=dict(last=9, shared=0), absolute=4, equal=4, leading=9)
    return dict(record, **changes)


def predict(rows=(), models=None, name="revenue"):
    return selection.issue(name, "ABC", BASE, dict(basis="same"), models or dict(last=100, shared=110),
                           rows, "2026-12-29")


class SelectionMath(unittest.TestCase):
    def test_equal_start_and_one_observation(self):
        call = predict()
        self.assertEqual(call["prediction"], 105)
        self.assertEqual(call["weights"], dict(last=D(".5"), shared=D(".5")))
        self.assertIsNone(call["interval"])
        trial = predict([prior()])
        self.assertEqual(trial["risk"], dict(last=D(".3"), shared=0))
        self.assertAlmostEqual(trial["weights"]["shared"], D(".6898545523625036"))
        self.assertAlmostEqual(trial["prediction"], D("106.89854552362504"), places=12)
        self.assertEqual(trial["leaders"], ["shared"])
        self.assertEqual(predict([prior(errors=dict(last=1, shared=1))])["weights"], call["weights"])

    def test_feedback_is_dated_paired_versioned_and_separate(self):
        irrelevant = [prior(eligible="2026-12-30"), prior(name="owner_profit"), prior(version="old"),
                      prior(target="2026-12-31"), prior(errors=dict(last=2, variable=1)),
                      prior("ABC", basis="changed"), prior("ABC", archive=True)]
        self.assertEqual(predict(irrelevant), predict())
        with self.assertRaises(ValueError):
            selection.issue("revenue", "ABC", BASE, {}, dict(last=1, shared=2), [], "2026-12-31")
        for bad in (dict(last=1), dict(last=1, shared="NaN"), dict(last=1, unknown=2)):
            with self.assertRaises(ValueError):
                predict(models=bad)

    def test_discount_locality_and_live_override(self):
        recent = predict([prior()])
        earlier = predict([prior(target="2026-06-30", eligible="2026-07-20")])
        local = predict([prior("ABC")])
        self.assertGreater(local["weights"]["shared"], recent["weights"]["shared"])
        self.assertGreater(recent["weights"]["shared"], earlier["weights"]["shared"])
        archive = prior(archive=True, errors=dict(last=0, shared=9))
        for rows in ([prior(), archive], [archive, prior()]):
            self.assertEqual(predict(rows), recent)
        self.assertEqual(predict([prior(), prior()]), recent)

    def test_finite_rank_uses_frozen_blend_misses_and_original_scales(self):
        rows = [prior(str(i), absolute=i*2, scale=200) for i in range(1, 10)]
        self.assertIsNone(predict(rows[:-1])["interval"])
        trial = predict(rows)
        band = trial["interval"]
        self.assertEqual((trial["support"], band["rank"]), (9, 8))
        self.assertEqual(band["upper"]-band["lower"], 16)
        self.assertEqual(selection.assess(band, band["upper"]), dict(hit=True, width=16, score=16))
        for actual in (band["lower"]-D("1.5"), band["upper"]+D("1.5")):
            self.assertEqual(selection.assess(band, actual), dict(hit=False, width=16, score=31))
        self.assertEqual(trial["benchmarks"]["shared"]["upper"], 110)

    def test_bounded_window_zero_negative_and_nonnegative_revenue(self):
        rows = [prior(str(i), absolute=150) for i in range(45)]
        trial = predict(rows, dict(last=0, shared=0))
        self.assertEqual((trial["scale"], trial["support"], trial["interval"]["rank"]), (1, 40, 33))
        self.assertEqual(trial["interval"]["lower"], 0)
        self.assertEqual(trial, predict(rows[::-1], dict(last=0, shared=0)))
        loss = predict([dict(r, name="owner_profit") for r in rows], dict(last=-10, shared=-10), "owner_profit")
        self.assertEqual(loss["interval"]["lower"], -25)
        self.assertEqual(loss["prediction"], -10)

    def test_unmatched_results_never_become_grades(self):
        call = predict()
        result = dict(target=call["target"], eligible="2027-01-18", symbol="ABC", source="test",
                      actual=106, basis="same")
        self.assertEqual(selection.settle(call, result)["absolute"], 1)
        self.assertIn("excluded", selection.settle(call, dict(result, basis="changed")))
        for changes in (dict(target=BASE), dict(symbol="DEF"), dict(eligible=BASE)):
            with self.assertRaises(ValueError):
                selection.settle(call, dict(result, **changes))


class ProspectiveTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db, self.inbox = Path(tmp.name)/"test.db", Path(tmp.name)/"inbox"

    def tracker(self, now=NOW, result=None):
        return Tracker(self.db, self.inbox, key="test" if result else "", clock=lambda: now,
                       source=Mock(return_value=result))

    def test_full_then_partial_result_restart_and_idempotence(self):
        state, _ = self.tracker().check(view())
        for key in NUMERICAL:
            study = state["selection"][key]["RELIANCE"]
            call = study["history"][0]
            self.assertEqual((study["graded"], call["archived"], call["support"]), (0, 40, 40))
            self.assertEqual(call["estimates"]["fixed"], state[key]["RELIANCE"]["history"][0]["prediction"])
            self.assertEqual(call["estimates"]["shared"], state["shared"][key]["RELIANCE"]["history"][0]["prediction"])
            self.assertEqual(len(call["weights"]), 6 if key == "revenue" else 5)
            self.assertIn("80% target range", eps.describe(dict(state[key]["RELIANCE"], selection=study)))
        self.assertEqual(state["selection"], self.tracker().check()["selection"])
        partial = feed(pat_attributable_to_owners=None)
        early = self.tracker(NEXT.replace(hour=17), partial).check()
        self.assertEqual(early["selection"], state["selection"])
        tracker = self.tracker(NEXT, partial)
        after = tracker.check()
        self.assertEqual([after["selection"][k]["RELIANCE"]["graded"] for k in NUMERICAL], [0, 1, 0])
        summary = after["selection"]["revenue"]["RELIANCE"]
        new, old = summary["history"]
        self.assertEqual(dict(old, score=None), state["selection"]["revenue"]["RELIANCE"]["history"][0])
        self.assertEqual((new["archived"], new["support"], summary["ranges"]), (39, 40, 1))
        self.assertNotEqual(new["weights"], old["weights"])
        self.assertEqual(summary["hits"], int(old["score"]["interval"]["hit"]))
        self.assertEqual(encode(after["selection"]), encode(self.tracker(NEXT).check()["selection"]))

    def test_short_history_first_grade_and_new_company_same_check(self):
        review = Review("XYZ", NOW, None, None, None, {"financials": "offline"})
        state, _ = self.tracker(result=batch()).check(review)
        first = state["selection"]["revenue"]["XYZ"]["history"][0]
        self.assertEqual(set(first["weights"]), {"last", "shared"})
        self.assertEqual((first["archived"], first["local"]), (40, 0))

        def source(symbol, now, key):
            return batch(NEXT, symbol=symbol, isin="INE000A01021" if symbol == "XYZ" else "INE000A01022",
                         period_end="2026-12-31", broadcast_at="2027-01-15T12:00:00+05:30",
                         revenue_from_operations=1100000000)

        tracker = Tracker(self.db, self.inbox, key="test", clock=lambda: NEXT, source=source)
        fresh = Review("ABC", NEXT, None, None, None, {"financials": "offline"})
        after, _ = tracker.check(fresh)
        studies = after["selection"]["revenue"]
        self.assertEqual(studies["ABC"]["history"][0]["archived"], 39)
        self.assertEqual(studies["XYZ"]["history"][0]["local"], 1)
        self.assertEqual(studies["XYZ"]["history"][1]["score"]["actual"], "110")

    def test_revisions_changed_issuer_and_closed_quarter(self):
        review = Review("XYZ", NOW, None, None, None, {"financials": "offline"})
        for now, item in ((NOW, batch(is_revision=True)), (NOW.replace(day=31), batch())):
            state, _ = self.tracker(now, item).check(review)
            self.assertFalse(any(state["selection"].values()))
        self.db = self.db.parent/"issuer.db"
        self.tracker(result=batch()).check(review)
        changed = batch(NEXT, period_end="2026-12-31", broadcast_at="2027-01-15T12:00:00+05:30",
                        isin="INE000A01022")
        study = self.tracker(NEXT, changed).check()["selection"]["eps"]["XYZ"]
        self.assertEqual(study["graded"], 0)
        self.assertIn("excluded", study["history"][-1]["score"])

    def test_install_on_pending_forecast_and_clock_rollback(self):
        with patch.object(selection_live, "advance", return_value={}):
            self.tracker().check(view())
        later = NOW.replace(day=30)
        state = self.tracker(later).check()
        call = state["selection"]["eps"]["RELIANCE"]["history"][0]
        self.assertEqual(call["captured"], later.isoformat())
        self.assertEqual(call["shared_captured"], NOW.isoformat())
        with self.assertRaises(ValueError):
            selection_live.advance(self.db, NOW, state, NUMERICAL, state["shared"])
        with closing(sqlite3.connect(self.db)) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM selector_events").fetchone()[0], 3)

    def test_selection_failure_preserves_existing_forecasts(self):
        with patch.object(selection_live, "advance", side_effect=ValueError("bad replay")):
            state, _ = self.tracker().check(view())
        self.assertFalse(state["selection"])
        self.assertTrue(state["shared"]["eps"]["RELIANCE"]["history"])
        self.assertTrue(state["eps"]["RELIANCE"]["history"])
        self.assertIn("Model selection paused", " ".join(state["warnings"]))


class StudyTests(unittest.TestCase):
    def test_learning_example_frozen_prediction_then_revealed_result(self):
        before, after = example()["demo_selection"], example(True)["demo_selection"]
        for key in NUMERICAL:
            new, old = after[key]["HARBOUR"]["history"]
            self.assertEqual(dict(old, score=None), before[key]["HARBOUR"]["history"][0])
            self.assertEqual(new["local"], 1)
            self.assertTrue(old["interval"])
            self.assertNotEqual(new["weights"], old["weights"])
            self.assertEqual(after[key]["HARBOUR"]["graded"], 1)

    def test_frozen_archive_no_future_outcomes_and_report(self):
        for (name, short), rows in selection_study.archive().items():
            self.assertEqual(len(rows), 66 if short else 52)
            self.assertEqual(sum(bool(r["interval"]) for r in rows), 51 if short else 40)
            for index, row in enumerate(rows):
                past = [x for x in rows[:index] if x["score"]["eligible"] <= row["cutoff"]
                        and x["target"] <= row["base"] and (not short or x["symbol"] != row["symbol"])]
                self.assertEqual(row["support"], min(len(past), 40))
                if short:
                    self.assertEqual(row["local"], 0)
                self.assertAlmostEqual(sum(row["weights"].values()), 1)
                self.assertEqual(row["name"], name)
        path = Path(__file__).resolve().parents[1]/"reports"/"Adaptive-Selection.md"
        self.assertEqual(selection_study.report()+"\n", path.read_text())
