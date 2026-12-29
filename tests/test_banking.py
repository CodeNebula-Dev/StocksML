"""Bank reviews use fictional disclosures and never create a forward call."""

from contextlib import closing
from dataclasses import replace
from datetime import datetime
from decimal import Decimal as D
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from stocksml.banking import load_reviewed, reviewed
from stocksml.dashboard import bank_example, example, present
from stocksml.feedback import INITIAL, advance, propose
from stocksml.judgement import IST, Review, lookup, render
from stocksml.market import Unavailable, financials, parse_financials
from stocksml.outcomes import Result
from stocksml.parameters import assess
from stocksml.tracker import Tracker

NOW = datetime(2026, 4, 23, 18, 15, tzinfo=IST)
TODAY = NOW.date()
SYMBOL = "MEADOWBANK"
OLD, END = "2025-03-31", "2026-03-31"
FIXTURE = Path(__file__).resolve().parents[1] / "stocksml" / "example-bank.json"


def document():
    return json.loads(FIXTURE.read_text())


def page(scope="Standalone", name="Meadow Bank", balance_scope=None):
    def table(section, rows, basis, dates=(OLD, END)):
        header = "".join(f'<th data-date-key="{day}">date</th>' for day in dates)
        body = "".join(f"<tr><td>{key}</td>" + "".join(f"<td>{v}</td>" for v in values) + "</tr>"
                       for key, values in rows.items())
        return (f'<section id="{section}">{basis} Figures in Rs. Crores<table class="data-table">'
                f'<tr><th></th>{header}</tr>{body}</table></section>')

    return (f"<h1>{name}</h1><a>NSE: {SYMBOL}</a>"
            + table("quarters", {"Revenue": [250, 280], "Net Profit": [38, 50], "Financing Profit": [9, 12],
                                 "Gross NPA %": ["2.5%", "1.96%"], "Net NPA %": ["1.02%", "0.60%"]}, scope)
            + table("profit-loss", {"Net Profit": [144, 182, 193], "Financing Margin %": ["4%", "5%", "6%"]},
                    scope, (OLD, END, "TTM"))
            + table("balance-sheet", {"Deposits +": ["10,000", "11,000"], "Total Assets": [13000, 15000]},
                    balance_scope or scope))


def view(doc=None, html=None):
    data = parse_financials(html or page(), SYMBOL, "https://example.invalid", TODAY)
    if doc is not None:
        data = replace(data, bank=reviewed(doc, SYMBOL, data.scope, TODAY))
    return Review(SYMBOL, NOW, data, None, None, {"prices": "Unavailable", "news": "Unavailable"})


class BankReview(unittest.TestCase):
    def test_full_exercise_arithmetic_and_judgement(self):
        result = bank_example()
        p = result["insight"]["parameters"]
        self.assertEqual(result["label"], "Mixed bank signals")
        self.assertIsNone(result["company"])
        self.assertIsNone(result["effect"])
        self.assertEqual(p["available"], 8)
        rows = p["rows"]
        self.assertEqual({k: f"{v['value']:.2f}" for k, v in rows.items()},
                         dict(gnpa="1.96", nnpa="0.60", pcr="70.00", crar="15.00",
                              nim="3.40", roa="1.30", loans="15.00", deposits="10.00"))
        self.assertEqual(rows["roa"]["status"], "Proxy")
        self.assertEqual(rows["roa"]["prior"], D("1.2"))
        self.assertEqual(rows["gnpa"]["effect"], "Supports")
        for key in ("loans", "nim", "crar"):
            self.assertEqual(rows[key]["effect"], "Caution")
        self.assertIn("5.00 percentage points", p["summary"])
        self.assertIn("8 of 8 available", render(view(document())))
        self.assertTrue(example()["bank_example_available"])

    def test_provider_scope_units_and_absence(self):
        p = assess(view())
        self.assertEqual(p["available"], 4)
        self.assertEqual(p["rows"]["gnpa"]["status"], "Provider")
        self.assertEqual(p["rows"]["roa"]["value"], D("1.3"))
        self.assertEqual(p["rows"]["deposits"]["value"], D(10))
        self.assertEqual(p["rows"]["nim"]["effect"], "Excluded")
        self.assertIsNone(p["rows"]["loans"]["value"])
        self.assertEqual(assess(view(html=page(balance_scope="Consolidated")))["available"], 2)
        self.assertEqual(assess(view(html=page().replace("1.96%", "1.96")))["available"], 3)

    def test_bank_uses_a_single_current_scope_and_verified_symbol(self):
        consolidated = page("Consolidated").replace("1.96%", "3.21%")
        for other in (page(), page().replace(SYMBOL, "WRONG"), page().replace(END, "2025-12-31"), ""):
            data = financials(SYMBOL, TODAY, lambda url: consolidated if url.endswith("consolidated/") else other)
            expected = "Standalone" if other == page() else "Consolidated"
            self.assertEqual(data.scope, expected)
            self.assertEqual(data.bank["quarters"][END]["gnpa"], D("1.96" if expected == "Standalone" else "3.21"))
        def unavailable(url):
            if url.endswith("consolidated/"):
                return consolidated
            raise Unavailable("unavailable")
        self.assertEqual(financials(SYMBOL, TODAY, unavailable).scope, "Consolidated")

    def test_financing_company_without_bank_name_gets_no_bank_rules(self):
        lender = view(html=page("Consolidated", name="Meadow Finance"))
        self.assertTrue(lender.financials.financing)
        self.assertIsNone(lender.financials.bank)
        self.assertEqual(assess(lender)["available"], 0)
        self.assertIsNone(propose(lender, INITIAL, NOW)[0])

    def test_no_forecast_or_update_even_for_consolidated_bank(self):
        for scope in ("Standalone", "Consolidated"):
            bank = view(html=page(scope))
            prediction, reason = propose(bank, INITIAL, NOW)
            self.assertIsNone(prediction)
            self.assertIn("excludes banks", reason)
            company = advance(":memory:", NOW, view=bank)[SYMBOL]
            self.assertEqual(company["history"], [])
            self.assertEqual(company["graded"], 0)
            self.assertTrue(present(bank, None, company)["insight"]["parameters"]["bank"])

    def test_no_bank_requests_to_result_feed_or_bank_outcomes_in_ledger(self):
        with TemporaryDirectory() as directory:
            db, source = Path(directory) / "test.db", Mock()
            tracker = Tracker(db, Path(directory), key="sample", source=source, clock=lambda: NOW)
            state, company = tracker.check(view())
            source.assert_not_called()
            self.assertNotIn(SYMBOL, state["companies"])
            self.assertEqual(company["history"], [])
            advance(db, NOW, [Result(SYMBOL, END, "2026-04-21", D(10), "sample")], view())
            with closing(sqlite3.connect(db)) as conn:
                for table in ("observations", "scores", "calls"):
                    self.assertEqual(conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0], 0)

    def test_bank_file_validation(self):
        for field, value in (("symbol", "OTHER"), ("scope", "Consolidated"), ("unit", "INR"),
                             ("source", "file:///private"), ("available_on", "2026-04-24"),
                             ("available_on", END), ("quarters", {"2026-03-30": {}}),
                             ("years", {END: {"earning_assets": "NaN"}}),
                             ("quarters", {END: {"unknown": 1}}), ("balances", {OLD: {"loans": -10}})):
            with self.subTest(field=field), self.assertRaises(ValueError):
                reviewed({**document(), field: value}, SYMBOL, "Standalone", TODAY)

    def test_file_age_and_invalid_local_fallback(self):
        with TemporaryDirectory() as directory:
            target = Path(directory) / (SYMBOL + ".json")
            data = view().financials
            doc = document()
            target.write_text(json.dumps(doc))
            self.assertTrue(load_reviewed(SYMBOL, data, TODAY, Path(directory))["reviewed"])
            for section in ("quarters", "balances", "years"):
                stale = document()
                del stale[section][END]
                target.write_text(json.dumps(stale))
                with self.assertRaises(ValueError):
                    load_reviewed(SYMBOL, data, TODAY, Path(directory))

        def get(url):
            if "screener.in" in url:
                return page()
            raise Unavailable("offline")
        with patch("stocksml.judgement.bank_inputs", side_effect=ValueError("invalid")):
            result = assess(lookup(SYMBOL, get=get, clock=lambda: NOW))
            self.assertEqual(result["available"], 4)
            self.assertIn("provider", result["warning"])

    def test_annual_pair_for_unmatched_interim_and_same_dates_for_gap(self):
        doc = document()
        doc["balances"]["2026-09-30"] = {"deposits": 20000, "loans": 30000}
        doc["available_on"] = "2026-10-31"
        later = NOW.replace(month=12)
        def evaluate():
            v = view()
            bank = reviewed(doc, SYMBOL, "Standalone", later.date())
            return assess(replace(v, observed=later, financials=replace(v.financials, bank=bank)))
        rows = evaluate()["rows"]
        self.assertIsNone(rows["gnpa"]["value"])
        self.assertEqual(rows["deposits"]["end"], END)
        self.assertIn("interim", rows["deposits"]["note"])
        doc["balances"]["2025-09-30"] = {"deposits": 16000}
        p = evaluate()
        self.assertIsNone(p["rows"]["loans"]["value"])
        self.assertEqual(p["rows"]["deposits"]["value"], D(25))
        self.assertNotIn("faster", p["summary"])

    def test_bad_denominators_stale_observations_and_incomparable_returns(self):
        doc = document()
        doc["years"][END].update(roa=1.4, earning_assets=0)
        doc["quarters"][END].update(gross_npa=9500, risk_assets=0)
        doc["balances"][OLD]["deposits"] = 0
        v = view(doc)
        rows = assess(v)["rows"]
        self.assertEqual(rows["roa"]["status"], "Reported")
        self.assertIsNone(rows["roa"]["prior"])
        for k in ("deposits", "gnpa", "crar", "nim"):
            self.assertIsNone(rows[k]["value"])
        self.assertEqual(assess(replace(v, observed=NOW.replace(year=2028)))["available"], 0)


if __name__ == "__main__":
    unittest.main()
