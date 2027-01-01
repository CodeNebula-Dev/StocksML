"""Checks for the independent quarterly change forecast and its historical comparison."""

from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from stocksml import eps, regime_study, selection
from stocksml.data import shift_quarter
from stocksml.tracker import Tracker
from test_quarterly_forecasts import BASE, NEXT, NOW, feed, view
from test_selection import predict, prior


def issue(values, rows=(), name="revenue"):
    return selection.issue(name, "ABC", BASE, dict(basis="same"),
                           dict(last=values[-1] if values else 100, shared=110),
                           rows, "2026-12-29", recent=values)


def grade(i, state="rise", **changes):
    trial = dict(version=selection.REGIME, state=state, scale=100, absolute=i+1)
    return prior(str(i), **{"regime": trial, **changes})


class ChangeTrial(unittest.TestCase):
    def test_state_boundaries_sign_and_missing_history(self):
        for inputs, state in [([100], "unknown"), ([95, 100], "steady"), ([100, 95], "steady"),
                              ([94, 100], "rise"), ([100, 94], "fall"), ([75, 100], "sharp_rise"),
                              ([100, 75], "sharp_fall"), ([-10, -9], "rise"), ([0, 0], "steady")]:
            self.assertEqual(issue(inputs, name="owner_profit")["regime"]["state"], state)
        for inputs in ([], [100]*5, ["NaN", 100]):
            with self.assertRaises(ValueError):
                issue(inputs)
        with self.assertRaises(ValueError):
            selection.issue("revenue", "ABC", BASE, dict(basis="same"), dict(last=90, shared=110),
                            [], "2026-12-29", recent=[90, 100])

    def test_only_consecutive_comparable_facts_known_at_issue(self):
        rows = {shift_quarter(BASE, -i): dict(value=100-i, eligible="2026-11-01", basis="same")
                for i in range(-1, 5)}

        def recent():
            return selection.recent_values(rows, BASE, "2026-12-29")

        self.assertEqual(recent(), [97, 98, 99, 100])
        previous = rows[shift_quarter(BASE, -1)]
        older = rows[shift_quarter(BASE, -2)]
        previous["isin"], older["isin"] = "A", "B"
        self.assertEqual(recent(), [99, 100])
        previous["basis"] = "other"
        self.assertEqual(recent(), [100])
        previous.update(basis="same", eligible="2026-12-30")
        self.assertEqual(recent(), [100])
        del rows[shift_quarter(BASE, -1)]
        self.assertEqual(recent(), [100])
        del rows[BASE]
        self.assertEqual(recent(), [])

    def test_halfway_after_eight_matches_without_changing_the_ordinary_blend(self):
        matches = [grade(i) for i in range(8)]
        rows = matches + [grade(i, "fall", errors=dict(last=0, shared=9)) for i in range(8, 16)]
        call = issue([90, 100], rows)
        trial = call.pop("regime")
        self.assertEqual(call.pop("unified")["version"], selection.UNIFIED)
        self.assertEqual(call, predict(rows))
        self.assertEqual((trial["matches"], trial["influence"], trial["change"]), (8, D(".5"), D(".1")))
        expected = (call["weights"]["shared"] + predict(matches)["weights"]["shared"])/2
        self.assertAlmostEqual(trial["weights"]["shared"], expected)
        self.assertAlmostEqual(trial["prediction"], 100+10*expected)
        self.assertGreater(trial["prediction"], call["prediction"])

    def test_legacy_foreign_future_and_unknown_cases_cannot_invent_matches(self):
        rows = [prior(), grade(1, regime=dict(version="future")), grade(2, eligible="2026-12-30"),
                grade(3, name="owner_profit"), grade(4, target="2026-12-31"), grade(5, "unknown")]
        for values in ([100], [90, 100]):
            call = issue(values, rows)
            trial = call["regime"]
            self.assertEqual((trial["matches"], trial["support"], trial["influence"]), (0, 1, 0))
            self.assertEqual((trial["weights"], trial["prediction"]), (call["weights"], call["prediction"]))

    def test_own_scale_and_rank_use_all_prior_trial_errors(self):
        rows = [grade(i, "fall") for i in range(9)]
        levels = [100, 90, 80, 2]
        self.assertIsNone(issue(levels, rows[:-1])["regime"]["interval"])
        trial = issue(levels, rows)["regime"]
        self.assertEqual((trial["matches"], trial["scale"], trial["interval"]["rank"]), (0, 85, 8))
        self.assertEqual(trial["interval"]["upper"]-trial["prediction"], D("6.80"))
        self.assertEqual(trial["prediction"]-trial["interval"]["lower"], D("6.80"))
        low = selection.issue("revenue", "ABC", BASE, dict(basis="same"), dict(last=2, shared=2),
                              rows, "2026-12-29", recent=levels)
        self.assertEqual(low["regime"]["interval"]["lower"], 0)

    def test_settlement_scores_only_issued_trials_and_comparable_results(self):
        call = issue([90, 100], [grade(i) for i in range(9)])
        result = dict(target=call["target"], eligible="2027-01-18", symbol="ABC",
                      basis="same", source="test", actual=120)
        score = selection.settle(call, result)["regime"]
        self.assertEqual(score["absolute"], 120-call["regime"]["prediction"])
        self.assertFalse(score["interval"]["hit"])
        self.assertNotIn("regime", selection.settle(call, dict(result, basis="other")))
        self.assertNotIn("regime", selection.settle(predict(), result))

    def test_two_eps_forecasts_and_a_separately_graded_trial_survive_restart(self):
        with TemporaryDirectory() as folder:
            def tracker(now, result=None):
                return Tracker(Path(folder)/"test.db", Path(folder)/"inbox", clock=lambda: now,
                               source=Mock(return_value=result), key="test" if result else "")

            state, _ = tracker(NOW).check(view())
            eps_study = state["selection"]["eps"]["RELIANCE"]
            main, = state["eps"]["RELIANCE"]["history"]
            shared = state["shared"]["eps"]["RELIANCE"]
            other, = shared["history"]
            self.assertEqual((main["target"], main["base"]), (other["target"], other["base"]))
            self.assertEqual([f"{D(c['prediction']):.2f}" for c in (main, other)], ["15.94", "19.24"])
            self.assertEqual(list(map(D, eps_study["history"][0]["regime"]["values"])),
                             list(map(D, ["13.78", "12.54", "15.48", "18.88"])))
            lines = eps.describe(dict(state["eps"]["RELIANCE"], selection=eps_study, shared=shared))
            for phrase in ("Main forecast", "Same quarter, different methods", "Recent change trial"):
                self.assertIn(phrase, lines)
            old = state["selection"]["revenue"]["RELIANCE"]["history"][0]["regime"]
            after = tracker(NEXT, feed()).check()["selection"]
            graded = after["revenue"]["RELIANCE"]["history"][1]
            self.assertEqual(graded["regime"], old)
            self.assertEqual(D(graded["score"]["regime"]["absolute"]),
                             abs(D(old["prediction"])-D(graded["score"]["actual"])))
            self.assertEqual(after, tracker(NEXT).check()["selection"])

    def test_published_reviewed_results_reproduce(self):
        text = Path("reports/Regime-Comparison.md").read_text()
        self.assertEqual(regime_study.report(), text.split("\n\n## Additional NSE")[0])
