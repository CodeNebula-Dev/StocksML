"""Verify derivatives, delayed feedback, compatibility and historical comparisons offline."""

from contextlib import closing
from datetime import datetime
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from stocksml import eps, feedback, speed, speed_study, targets
from stocksml.adaptive import INITIAL, SHARE
from stocksml.dashboard import example
from stocksml.judgement import IST
from test_feedback import BASE, CHECK, ISSUE, TARGET, review


class AdaptiveRateTests(unittest.TestCase):
    def test_analytic_sensitivity_matches_finite_differences(self):
        # An inactive expert can wake up or fall asleep between two forecasts.
        for losses in [(D(0), D(1), D(".3")), (D(0), D(1), None)]:
            for inputs in [(2, 1, 4), (2, None, 4), (None, 1, 4)]:
                def perturb(log_step):
                    frozen = speed.issue((1, -1, 0), INITIAL, log_step.exp())
                    state = speed.settle(frozen, 1, D(2), losses, SHARE)
                    self.assertAlmostEqual(sum(state["after"]), D(1), places=22)
                    self.assertAlmostEqual(sum(state["tangent"]), D(0), places=22)
                    if losses[2] is None:
                        self.assertEqual(state["tangent"][2], 0)
                        self.assertAlmostEqual(state["after"][2], INITIAL[2], places=22)
                    return speed.issue(inputs, INITIAL, D(1), state)

                h = D("1e-7")
                approximate = (perturb(h)["prediction"] - perturb(-h)["prediction"]) / (2*h)
                self.assertAlmostEqual(perturb(D(0))["slope"], approximate, places=12)

    def test_examples_slow_down_and_speed_up_with_same_estimate(self):
        results = example(True)
        e = results["eps"]
        now, first = e["history"]
        for row in (now, first):
            self.assertEqual(row["speed"]["prediction"], row["prediction"])
            self.assertEqual(D(row["speed"]["rate"]), 2)
        self.assertEqual(e["speed_comparison"]["count"], 1)
        self.assertEqual([round(item["rate"], 6) for item in e["rate_examples"]],
                         [D("1.975198"), D("2.025113")])
        self.assertEqual(results["company"]["comparison"]["speed"],
                         dict(count=1, fixed=D(1), variable=D(1)))

    def test_limits_per_update_and_total_and_no_signal(self):
        frozen = dict(speed.issue((0, 1, -1), INITIAL, D(1)), slope=D(40))
        def update(rate, y):
            return speed.settle(dict(frozen, rate=D(rate)), y, D(2), [D(0)]*3, SHARE)
        self.assertEqual(update(1, 1)["rate"], D("0.5").exp())
        self.assertEqual(update(4, 1)["rate"], speed.HIGH)
        self.assertEqual(update("0.25", -1)["rate"], speed.LOW)
        self.assertEqual(update(1, 0)["rate"], 1)
        with self.assertRaises(ValueError):
            speed.issue((None, None, None), INITIAL, D(1))
        with self.assertRaises(ValueError):
            speed.issue((1, 0, None), INITIAL, D(1), dict(version="different"))

    def test_late_feedback_uses_frozen_prediction_and_latest_rate(self):
        old = dict(speed.issue((1, -1, None), INITIAL, D(1)), slope=D(".1"))
        latest = dict(version=speed.VERSION, rate="2", after=[".4", ".4", ".2"])
        result = speed.settle(old, 1, D(2), [D(0), D(1), None], SHARE, current=latest)
        self.assertEqual(result["rate"], D(2)*D(".05").exp())
        self.assertEqual(result["after"][2], D(".18")+SHARE/3)

    def test_old_direction_never_gets_a_reconstructed_trial(self):
        with TemporaryDirectory() as folder:
            db = Path(folder)/"old.db"
            feedback.advance(db, ISSUE, view=review())
            with closing(sqlite3.connect(db)) as con, con:
                call = json.loads(con.execute("SELECT payload FROM calls").fetchone()[0])
                del call["speed"]
                con.execute("UPDATE calls SET payload=?", (json.dumps(call),))
            state = feedback.advance(db, CHECK, [BASE, TARGET], review(True))["EXAMPLE"]
            new, prior = state["history"]
            self.assertIsNone(state["comparison"]["speed"])
            self.assertNotIn("speed", prior["score"])
            self.assertEqual(new["speed"]["weights"], new["weights"])
            self.assertEqual(D(new["speed"]["slope"]), 0)

    def test_levels_restart_grade_only_once_and_skip_legacy_pairs(self):
        with TemporaryDirectory() as folder:
            db = Path(folder)/"test.db"
            dates = ["2025-03-31","2025-06-30","2025-09-30","2025-12-31","2026-03-31","2026-06-30"]
            released = ["2025-04-23","2025-07-23","2025-10-23","2026-01-23","2026-04-23","2026-07-23"]
            values = ["4", "5", "6", "7.08", "5.41", "5"]
            rows = [targets.Observation("LAB", day, public, D(value), "Example", "demo")
                    for day, public, value in zip(dates, released, values)]
            def run(now):
                return targets.advance(db, eps.EPS, "LAB", now, rows, minimum=dates[3])
            self.assertEqual(run(ISSUE)["pending"], 1)
            second = run(CHECK)
            self.assertEqual(run(CHECK), second)
            now = datetime(2026, 7, 23, 18, 15, tzinfo=IST)
            third = run(now)
            self.assertEqual(run(now), third)
            self.assertEqual(third["speed_comparison"]["count"], 2)
            call = third["history"][0]
            self.assertAlmostEqual(D(call["speed"]["rate"]), D("1.9751984914"), places=9)
            self.assertNotEqual(call["speed"]["prediction"], call["prediction"])
            old = dict(call)
            del old["speed"]
            self.assertIsNone(speed.comparison([targets.evaluate(eps.EPS, old, D(9))]))

    def test_pairs_and_report_are_reproducible(self):
        levels = list(speed_study.level_pairs())
        margins = list(speed_study.margin_pairs())
        self.assertEqual((len(levels), len(margins)), (99, 27))
        for row in levels + margins:
            self.assertLess(row["issue"], row["target"])
            self.assertLess(row["target"], row["grade"])
        self.assertEqual(len({(p["name"], p["symbol"], p["target"]) for p in levels + margins}), 126)
        revenue = [p for p in levels if p["name"] == "revenue"]
        self.assertEqual(speed_study.metrics(revenue)["wins"], 23)
        path = Path(__file__).resolve().parents[1]/"reports"/"Adaptive-Rates.md"
        self.assertEqual(speed_study.report()+"\n", path.read_text())
