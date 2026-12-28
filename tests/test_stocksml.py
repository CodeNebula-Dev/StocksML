import csv
import unittest
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory

from stocksml.impact import track
from stocksml.reports import FILINGS, company_report, cost_report


BAND = D("0.50")


class ImpactTests(unittest.TestCase):
    def test_flat_cost_retains_full_saving(self):
        result = cost_report(2, BAND)
        self.assertIn("₹8.00 lakh", result)
        self.assertIn("Q2 | ₹55.00 | +0.00 | ₹5.00 | ₹4.00 | 100.0% | 2", result)
        self.assertNotIn("Q3", result)

    def test_end_requires_confirmation(self):
        self.assertNotIn("Fade confirmed", cost_report(5, BAND))
        result = cost_report(6, BAND)
        self.assertIn("₹11.30 lakh", result)
        self.assertIn("4 quarters", result)
        self.assertIn("Fade confirmed", result)

    def test_lower_threshold_extends_the_run(self):
        result = cost_report(6, D("0.20"))
        self.assertIn("5 quarters", result)
        self.assertIn("Possible fade", result)
        self.assertNotIn("Fade confirmed", result)

    def test_missing_period_cannot_confirm_or_extend_a_run(self):
        readings = list(track([D(2), BAND, None, -BAND, D(3)], BAND))
        self.assertEqual([r.status for r in readings],
                         ["New run", "Possible fade", "Missing", "Possible fade", "Resumed"])
        self.assertEqual(readings[-1].run, 1)
        self.assertIsNone(readings[2].retained)

    def test_reversal_starts_a_new_run(self):
        readings = list(track([D(0), D(-2), D(-2), D(1)], BAND))
        self.assertIsNone(readings[0].retained)
        self.assertEqual(readings[-1].status, "Reversed")
        self.assertEqual(readings[-1].run, 1)
        self.assertEqual(readings[-1].retained, -50)

    def test_invalid_threshold(self):
        for band in [D("-1"), D("NaN"), D("Infinity")]:
            with self.subTest(band=band), self.assertRaises(ValueError):
                cost_report(2, band)


class FilingTests(unittest.TestCase):
    def test_no_results_on_quarter_end(self):
        result = company_report("INFY", date(2025, 3, 31), BAND)
        self.assertIn("No eligible filing", result)
        self.assertNotIn("40925", result)

    def test_cutoff_and_peer_availability(self):
        result = company_report("INFY", date(2025, 4, 21), BAND)
        for expected in ["17.19%", "+0.89 pp", "-3.83 pp", "TCS", "7033 / 40925"]:
            self.assertIn(expected, result)
        self.assertNotIn("HCLTECH", result)
        self.assertNotIn("2025-06-30", result)
        self.assertIn("HCLTECH", company_report("INFY", date(2025, 4, 23), BAND))

    def test_later_comparisons_require_matching_periods(self):
        result = company_report("INFY", date(2025, 7, 24), BAND)
        self.assertIn("Possible fade", result)
        self.assertNotIn("Fade confirmed", result)
        self.assertNotIn("TCS", result)
        self.assertNotIn("HCLTECH", result)
        self.assertIn("Fade confirmed", company_report("INFY", date(2025, 10, 17), BAND))

    def test_replay_excludes_later_revision_and_previous_opinions(self):
        cutoff = date(2025, 4, 21)
        original = company_report("INFY", cutoff, BAND)
        with FILINGS.open() as source:
            row = next(r for r in csv.DictReader(source)
                       if r["symbol"] == "INFY" and r["quarter_end"] == "2025-03-31")
        with TemporaryDirectory() as folder:
            file = Path(folder) / "sample.csv"
            for opinion in ["positive", "negative", ""]:
                row["opinion"] = opinion
                with file.open("w", newline="") as dest:
                    writer = csv.DictWriter(dest, fieldnames=list(row))
                    writer.writeheader()
                    with FILINGS.open() as source:
                        writer.writerows(dict(r, opinion=opinion) for r in csv.DictReader(source))
                    writer.writerow(dict(row, eligible_on="2025-04-22", owner_profit="8000"))
                self.assertEqual(company_report("INFY", cutoff, BAND, file), original)
                self.assertIn("8000 / 40925", company_report("INFY", date(2025, 4, 22), BAND, file))


if __name__ == "__main__":
    unittest.main()
