"""Shared forecasts, source restrictions and cross-company generalisation."""

from contextlib import closing
from dataclasses import replace
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from stocksml import eps, sectors, transfer, transfer_live, transfer_study
from stocksml.data import shift_quarter
from stocksml.judgement import Review
from stocksml.ledger import encode
from stocksml.market import Unavailable
from stocksml.outcomes import provider_batch
from stocksml.tracker import NUMERICAL, Tracker
from test_quarterly_forecasts import NOW, BASE, NEXT


def series(ticker, *values, end=BASE):
    rows = {}
    for i, value in enumerate(values):
        period = shift_quarter(end, i+1-len(values))
        rows[period] = dict(symbol=ticker, period=period, value=D(value), basis="uniform", source="example",
                            eligible=shift_quarter(period, 1)[:8]+"01", isin=ticker)
    return rows


def response(**changes):
    row = dict(symbol="XYZ", isin="INE000A01021", company="Example Motors Limited", period_months=3,
               nature="consolidated", period_end=BASE, format="indas", is_reporting_period=True, flags=[],
               is_revision=False, broadcast_at="2026-10-27T12:00:00+05:30", face_value=10, diluted_eps="10",
               revenue_from_operations=1000000000, pat_attributable_to_owners=100000000)
    return dict(row, **changes)


def batch(now=NOW, **changes):
    raw = json.dumps(dict(meta=dict(history="latest", clipped=True), data=[response(**changes)]))
    return provider_batch(changes.get("symbol", "XYZ"), now, "test", get=Mock(return_value=raw))


class HierarchyTests(unittest.TestCase):
    def setUp(self):
        self.pool = {"A": series("A", 100, 110), "B": series("B", 100, 90), "X": series("X", 200)}
        self.groups = {"A": "Auto", "B": "Other", "X": "Auto"}

    def issue(self, scores=()):
        return transfer.issue("X", BASE, self.pool, self.groups, scores, "2026-12-29")

    def test_hand_calculation_and_missing_group(self):
        trial = self.issue()
        self.assertEqual(trial["estimates"], {"universal": 200, "sector": 210})
        self.assertAlmostEqual(trial["weights"]["sector"], D(1)/3)
        self.assertAlmostEqual(trial["prediction"], D(200)+D(10)/3)
        del self.groups["X"]
        self.assertEqual(self.issue()["weights"], {"universal": 1})
        self.assertIsNone(transfer.classify("UNKNOWN", "New Ventures"))
        self.assertIsNone(transfer.classify("XYZ", "Power and Steel"))
        self.assertEqual(transfer.classify("XYZ", "New Motors Ltd"), "Automobiles")

    def test_one_hundred_other_companies_and_scale_invariance(self):
        for i in range(98):
            symbol = "PEER"+str(i)
            self.pool[symbol] = series(symbol, (i+1)*100, (i+1)*110)
            self.groups[symbol] = "Auto"
        self.groups["B"] = "Auto"
        trial = self.issue()
        self.assertEqual(len(trial["related"]), 100)
        self.assertEqual(trial["estimates"]["sector"], 210)
        self.assertAlmostEqual(trial["prediction"], 210)
        self.assertNotIn("X", trial["peers"])
        self.assertNotIn("company", trial["weights"])

    def test_identity_gaps_restatements_and_future_results(self):
        initial = self.issue()
        self.pool["A"].update(series("A", 500, end="2026-12-31"))
        self.assertEqual(initial, self.issue())
        self.pool["X"] = {**series("X", 300, end="2026-03-31"), **self.pool["X"]}
        self.assertNotIn("company", self.issue()["weights"])
        self.pool["A"][BASE]["eligible"] = "2026-12-30"
        self.assertEqual(self.issue()["peers"], ["B"])
        self.pool["B"][BASE]["basis"] = "new"
        self.assertIsNone(self.issue())
        self.pool["B"] = series("X", 100, 110)
        self.assertIsNone(self.issue())
        self.pool["X"][BASE]["eligible"] = "2026-12-30"
        with self.assertRaises(ValueError):
            self.issue()

    def test_own_and_external_rewards_move_weights_only_after_disclosure(self):
        first = self.issue()
        prior = dict(version=transfer.VERSION, symbol="A", target="2026-06-30", eligible="2026-07-22",
                     sector="Auto", basis="uniform", isin="A", reward={"sector": D(".4"), "universal": D(0)})
        self.assertGreater(self.issue([prior])["weights"]["sector"], first["weights"]["sector"])
        self.assertEqual(self.issue([dict(prior, eligible="2027-01-01")]), first)
        own = dict(prior, symbol="X", isin="X", reward={"sector": D("-.4"), "universal": D(0)})
        self.assertLess(self.issue([own])["weights"]["sector"], first["weights"]["sector"])
        self.assertEqual(self.issue([dict(own, basis="new")]), first)
        self.assertEqual(transfer.relative(0, 1000), D(".5"))
        self.assertEqual(transfer.relative(-100, -120), D("-.2"))

    def test_comparative_is_peer_only_and_does_not_double_count(self):
        comparisons = transfer_live.comparisons("revenue")
        origin = series("MARUTI", 100)
        groups = {"MARUTI": "Automobiles", "TVSMOTOR": "Automobiles"}
        def check(pool, cutoff):
            return transfer.issue("MARUTI", BASE, pool, groups, (), cutoff, comparisons)
        # The fictional filing date is Dec 1. Earlier comparisons cannot be used before release.
        origin[BASE]["eligible"] = "2026-10-08"
        short = check({"MARUTI": origin}, "2026-10-16")
        self.assertEqual(short["related"], ["BAJAJ-AUTO"])
        both = check({"MARUTI": origin, "TVSMOTOR": series("TVSMOTOR", 1, 2)}, "2026-12-02")
        self.assertEqual(both["related"], ["BAJAJ-AUTO", "TVSMOTOR"])
        self.assertEqual(set(both["supplemental"]), {"BAJAJ-AUTO"})
        self.assertEqual(both["peer_changes"]["TVSMOTOR"], D(".5"))


class LiveTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db, self.inbox = Path(tmp.name)/"tmp.db", Path(tmp.name)/"inbox"
        self.view = Review("XYZ", NOW, None, None, None, {"financials": "offline"})

    def tracker(self, now=NOW, result=None):
        return Tracker(self.db, self.inbox, key="test" if result else "", clock=lambda: now,
                       source=Mock(return_value=result))

    def test_new_symbol_then_next_filing_then_restart(self):
        user = self.tracker(result=batch())
        state, _ = user.check(self.view)
        for key in NUMERICAL:
            trial = state["shared"][key]["XYZ"]["history"][0]
            self.assertEqual(trial["sector"], "Automobiles")
            self.assertEqual(trial["related"], ["BAJAJ-AUTO", "TVSMOTOR"])
            self.assertEqual(trial["quarters"], 1)
            self.assertFalse(state[key]["XYZ"]["history"])
            self.assertIn("latest period only", state[key]["XYZ"]["note"])
        self.assertEqual(state["shared"], user.check()["shared"])
        user.source.assert_called_once()
        new = batch(NEXT, period_end="2026-12-31", broadcast_at="2027-01-15T12:00:00+05:30",
                    revenue_from_operations=1100000000, diluted_eps="11")
        summary = self.tracker(NEXT, new).check()["shared"]
        self.assertEqual(summary, self.tracker(NEXT).maintain()["shared"])
        item = summary["revenue"]["XYZ"]
        self.assertEqual(item["graded"], 1)
        current, old = item["history"]
        self.assertEqual(current["local_scores"], 1)
        self.assertIn("company", current["weights"])
        self.assertEqual(old["score"]["actual"], "110")
        self.assertEqual(dict(old, score=None), state["shared"]["revenue"]["XYZ"]["history"][0])
        self.assertIn("Shared model", eps.describe(dict(state["revenue"]["XYZ"],
                      shared=state["shared"]["revenue"]["XYZ"])))

    def test_partial_coverage_does_not_block_valid_measures(self):
        state, _ = self.tracker(result=batch(pat_attributable_to_owners=None)).check(self.view)
        self.assertEqual(state["connection"]["status"], "Verified")
        self.assertTrue(state["shared"]["eps"]["XYZ"]["history"])
        self.assertTrue(state["shared"]["revenue"]["XYZ"]["history"])
        self.assertFalse(state["shared"]["owner_profit"]["XYZ"]["history"])
        self.assertIn("profit attributable to owners", state["owner_profit"]["XYZ"]["note"])

    def test_new_company_uses_completed_peer_grades(self):
        self.tracker(result=batch()).check(self.view)
        def source(symbol, now, key):
            return batch(NEXT, symbol=symbol, isin="INE000A01021" if symbol == "XYZ" else "INE000A01022",
                         period_end="2026-12-31", broadcast_at="2027-01-15T12:00:00+05:30",
                         revenue_from_operations=1100000000)
        tracker = Tracker(self.db, self.inbox, key="test", clock=lambda: NEXT, source=source)
        state, _ = tracker.check(replace(self.view, symbol="ABC", observed=NEXT))
        # ABC sorts before XYZ. Its first forecast should still see XYZ's new grade.
        first = state["shared"]["revenue"]["ABC"]["history"][0]
        self.assertEqual((first["local_scores"], first["peer_scores"]), (0, 1))
        self.assertIn("XYZ", first["related"])
        self.assertNotEqual(D(first["skill"]["sector"]), 0)
        self.assertNotIn("company", first["weights"])
        self.assertEqual(tracker.check()["shared"], state["shared"])

    def test_revised_preview_never_becomes_a_fact_or_a_grade(self):
        revisions = batch(is_revision=True)
        self.assertFalse(any(revisions))
        state, _ = self.tracker(result=revisions).check(self.view)
        for key in NUMERICAL:
            data = state["shared"][key]["XYZ"]
            self.assertTrue(data["preview"])
            self.assertFalse(data["history"])
        with closing(sqlite3.connect(self.db)) as conn:
            for table in ("numeric_events", "shared_events"):
                self.assertEqual(conn.execute("SELECT count(*) FROM "+table).fetchone()[0], 0)
        self.assertNotIn("preview", self.tracker().check()["shared"]["eps"]["XYZ"])

    def test_ineligible_financials_and_missing_issuer(self):
        for item in (batch(company="Example Bank Limited"), batch(company=""),
                     batch(format="nbfc"), batch(flags=["scale_suspect"])):
            state, _ = self.tracker(result=item).check(self.view)
            self.assertFalse(state["shared"])
        stale = replace(self.view, observed=NOW.replace(hour=10))
        state, _ = self.tracker(result=batch()).check(stale)
        self.assertFalse(state["shared"])

    def test_closed_target_or_changed_identity(self):
        state, _ = self.tracker(result=batch()).check(self.view)
        next_batch = batch(NEXT, period_end="2026-12-31", broadcast_at="2027-01-15T12:00:00+05:30",
                           isin="INE000A01022")
        summary = self.tracker(NEXT, next_batch).check()["shared"]["eps"]["XYZ"]
        self.assertEqual(summary["graded"], 0)
        self.assertIn("excluded", summary["history"][-1]["score"])
        self.assertEqual(state["shared"]["eps"]["XYZ"]["history"][0]["target"], "2026-12-31")
        ended = NOW.replace(day=31)
        other = Tracker(self.db.parent/"closed.db",self.inbox,key="test",clock=lambda:ended,
                        source=Mock(return_value=batch()))
        state, _ = other.check(replace(self.view, observed=ended))
        self.assertFalse(state["shared"]["eps"]["XYZ"]["history"])

    def test_provider_paging_and_wrong_issuer(self):
        raw = [dict(meta=dict(offset=0, truncated=True), data=[response()]),
               dict(meta=dict(offset=1, truncated=False), data=[response(period_end="2026-06-30")])]
        get = Mock(side_effect=[json.dumps(x) for x in raw])
        result = provider_batch("XYZ", NOW, "private", get=get)
        self.assertEqual(len(result.eps), 2)
        self.assertIn("offset=1", get.call_args.args[0])
        self.assertNotIn("private", encode(result.__dict__))
        for meta in (dict(offset=7), dict(symbol="OTHER"), dict(truncated=True)):
            with self.assertRaises(Unavailable):
                provider_batch("XYZ", NOW, "private", get=Mock(return_value=json.dumps(dict(meta=meta, data=[]))))


class StudyTests(unittest.TestCase):
    def test_exact_archived_comparisons_and_no_sample_drift(self):
        report = (Path(__file__).resolve().parents[1]/"reports"/"Shared-Forecasts.md").read_text()
        self.assertEqual(report.split("\n\n## Separate test")[0], transfer_study.report())
        with self.assertRaises(ValueError):
            transfer_study.external(b"modified")
        for spec in NUMERICAL.values():
            pool = transfer_live.archive(spec, sectors.CUTOFF)
            rows, skipped = transfer_study.held_out(pool, sectors.SECTORS)
            self.assertEqual((len(rows), skipped), (66, 4))
            self.assertEqual({r["symbol"] for r in rows}, set(sectors.SECTORS))
            self.assertTrue(all(r["issue"] < r["target"] < r["grade"] for r in rows))
            self.assertEqual(sum(r["matched"]>0 for r in rows),39)
