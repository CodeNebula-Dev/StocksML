"""Checks against public releases and synthetic stories. Never query live services."""

from datetime import date
from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from stocksml import amounts, events, sectors
from stocksml.dashboard import example, present
from stocksml.judgement import render
from stocksml.ledger import encode
from stocksml.news import names_for
from stocksml.story import analyse
from stocksml.tracker import Tracker
from test_quarterly_forecasts import NOW, view


def impact(sentence):
    return analyse("LAB", "Example Tools", "Example Tools "+sentence, "", NOW, NOW, D(1000))["impact"]


class NewsScenarios(unittest.TestCase):
    def test_partial_final_period_and_conservation(self):
        x = impact("wins a ₹120 crore contract over eight months.")
        self.assertEqual(x["duration"], 8)
        self.assertEqual([q["full_cr"] for q in x["schedule"]], [45, 45, 30])
        self.assertEqual(sum(q["half_cr"] for q in x["schedule"]), 60)
        self.assertEqual(x["schedule"][0]["sales_pct"], D("4.5"))
        for term, months in [("over 7 months", 7), ("for two years", 24), ("over the next 3 quarters", 9)]:
            rows = impact("secured a contract worth INR 10 million "+term)["schedule"]
            self.assertEqual(sum(p["months"] for p in rows), months)
            self.assertEqual(sum(p["full_cr"] for p in rows), 1)
            self.assertEqual([p["quarter"] for p in rows], list(range(1, len(rows)+1)))

    def test_terms_cannot_be_inferred_from_unrelated_dates(self):
        for detail in ("", "within 2 months", "starting in 1 year", "over 3 to 5 years", "over 1.5 years",
                       "over three years with a one year extension", "with a warranty for 2 years",
                       "for 12 years", "with payment due in 2 months"):
            with self.subTest(detail=detail):
                self.assertNotIn("schedule", impact("wins a ₹120 crore contract "+detail))
        for sentence in ("wins a ₹5 crore contract per year for 3 years",
                         "may win a ₹5 crore contract over 3 months", "wins a ₹5 crore contract jointly",
                         "wins a ₹5 crore order and a ₹10 crore order over 3 months"):
            self.assertNotIn("amount_cr", impact(sentence))

    def test_cost_stress_never_guesses_a_payment_period(self):
        x = impact("faces a ₹5 crore tax demand with payment due in 2 months.")
        self.assertEqual((x["half_pp"], x["full_pp"]), (D("-.25"), D("-.5")))
        self.assertIsNone(x["duration"])
        self.assertNotIn("schedule", x)
        self.assertNotIn("full_pp", impact("faces a ₹5 crore penalty. It was withdrawn."))

    def test_aliases_and_demo(self):
        self.assertIn("Tata Consumer", names_for("TATACONSUM", "Tata Consumer Products Ltd"))
        a = analyse("SUNPHARMA", "Sun Pharmaceutical Industries Ltd", "Sun Pharma wins a ₹5 crore order for two years.",
                    "https://sunpharma.com/", NOW, NOW, D(100))
        self.assertEqual(a["source"]["label"], "Issuer domain")
        self.assertIn("Long term", a["horizon"])
        self.assertEqual(a["impact"]["duration"], 24)
        self.assertEqual(example(True)["insight"]["articles"][0]["impact"]["duration"], 8)
        other = analyse("SUNPHARMA", "Sun Pharmaceutical Industries Ltd",
                        "Sun Pharma Advanced Research wins a ₹5 crore order.", "", NOW, NOW, D(100))
        self.assertEqual(other["matched"], 0)


class EventTests(unittest.TestCase):
    def setUp(self):
        self.rows = amounts.archives(date.max)
        self.cases = {event["symbol"]: event for event in events.register()}

    def test_date_cutoff_stops_before_future_results(self):
        event = self.cases["SUNPHARMA"]
        self.assertIsNone(events.follow(event, self.rows, "2025-07-31"))
        initial = events.follow(event, self.rows, "2025-08-01")
        self.assertEqual((len(initial["path"]), initial["material"], initial["status"]), (1, 1, "Still open"))
        self.assertEqual(round(initial["path"][0]["gap_cr"], 2), D("-825.62"))
        final = events.follow(event, self.rows, "2026-11-30")
        self.assertEqual(final["path"][:1], initial["path"])
        self.assertEqual([p["status"] for p in final["path"]],
                         ["New run", "Continuing", "Possible fade", "Reversed"])
        self.assertEqual(final["material"], 2)

    def test_missing_data_is_not_a_fade(self):
        partial = [r for r in self.rows if r["quarter_end"] != "2025-09-30"]
        case = events.follow(self.cases["RELIANCE"], partial, "2026-11-30")
        self.assertEqual((case["status"], len(case["path"])), ("Missing quarter", 1))

    def test_threshold_sensitivity_and_opposite_item(self):
        event = self.cases["TATACONSUM"]
        main = events.follow(event, self.rows, "2026-11-30")
        self.assertFalse(main["aligned"])
        self.assertEqual((main["material"], main["status"]), (2, "Still open"))
        wide = events.follow(event, self.rows, "2026-11-30", band=D("1"))
        self.assertEqual((wide["material"], wide["status"]), (1, "Fade confirmed"))

    def test_continuation_needs_both_verified_amounts(self):
        def row(day, value):
            return dict(eligible=day, value=value, isin="demo", basis="b", source="test")
        facts = {"revenue": {"2026-12-31": row("2027-01-25", 100), "2025-12-31": row("2026-01-28", 100)},
                 "owner_profit": {"2025-12-31": row("2026-01-28", 10)}}
        def extension(cutoff="2027-01-25"):
            return list(events.extensions("TATACONSUM", "demo", facts, cutoff))
        self.assertEqual(extension(), [])
        current = facts["owner_profit"]["2026-12-31"] = row("2027-01-25", 10)
        self.assertEqual(extension("2027-01-24"), [])
        case = events.follow(self.cases["TATACONSUM"], self.rows+extension(), "2027-01-25")
        self.assertEqual(case["status"], "Fade confirmed")
        current.update(isin="changed")
        self.assertEqual(extension(), [])

    def test_dashboard_and_terminal_see_the_same_history(self):
        with TemporaryDirectory() as tmp:
            t = Tracker(Path(tmp)/"db", Path(tmp)/"inbox", clock=lambda: NOW, key="")
            for symbol in ("SUNPHARMA", "TATACONSUM"):
                v, state, company = t.review(symbol, view)
                payload = present(v, state, company)
                case, = state["event_cases"][symbol]
                self.assertIn(case["event"], render(v))
                self.assertIn(case["event"], encode(payload))
                self.assertTrue(all(payload[k]["pending"] == 1 for k in ("eps", "revenue", "owner_profit")))
                self.assertEqual(t.check()["event_cases"][symbol], [case])
                self.assertEqual(company["graded"], 0)


class SectorReplayTests(unittest.TestCase):
    def test_same_windows_and_no_future_information(self):
        for common, n in ((False, 208), (True, 96)):
            rows = sectors.sample(common)
            self.assertEqual(len(rows), n)
            self.assertTrue(all(r["issue"] < r["target"] < r["grade"] for r in rows))
            for ticker in sectors.SECTORS:
                for name, _, _ in sectors.TARGETS:
                    group = [r for r in rows if r["symbol"] == ticker and r["name"] == name]
                    self.assertEqual(len(group), 4 if common or ticker in ("TATACONSUM","RELIANCE") else 11)
                    self.assertTrue(all(r["fixed"] == r["variable"] for r in group[:2]))
                    self.assertTrue(all(a["grade"] == b["issue"] and a["after"] == b["before"]
                                        for a, b in zip(group, group[1:])))
                    if common:
                        self.assertEqual(group[0]["target"], "2025-12-31")

    def test_revenue_benchmark_and_report(self):
        rows = sectors.sample()
        rev = [p for p in rows if p["name"] == "revenue"]
        self.assertLess(sectors.mean_error(rev, "last"), sectors.mean_error(rev, "variable"))
        self.assertTrue(all(sectors.relative_error(rows, s, "revenue") < 0 for s in set(sectors.SECTORS.values())))
        path = Path(__file__).resolve().parents[1]/"reports"/"Sector-Comparison.md"
        self.assertEqual(path.read_text(), sectors.report()+"\n")
