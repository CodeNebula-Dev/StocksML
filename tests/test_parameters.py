"""Synthetic annual statements plus the arithmetic of the existing Infosys exercise."""

from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from stocksml.dashboard import example, present
from stocksml.feedback import INITIAL, propose
from stocksml.judgement import IST, Review, lookup, render, synthesis
from stocksml.market import Financials, Prices, Quarter, parse_financials
from stocksml.parameters import assess, load_reviewed, reviewed_inputs

NOW = datetime(2026, 1, 23, 18, 30, tzinfo=IST)
TODAY = NOW.date()
FIXTURE = Path(__file__).resolve().parents[1] / "stocksml" / "example-parameters.json"
DATES = ["2022-03-31", "2023-03-31", "2024-03-31", "2025-03-31"]


def document():
    return json.loads(FIXTURE.read_text())


def sample(doc=None):
    annual = reviewed_inputs(doc or document(), "HARBOUR", TODAY)
    qs = tuple(Quarter(date.fromisoformat(d), D(100+i), D(8+i)) for i, d in enumerate(
        ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31"]))
    data = Financials("Harbour Works", "Consolidated", qs, "", False, (), annual)
    return Review("HARBOUR", NOW, data, Prices(TODAY, D("386.40"), D(4), D(1), ""), None,
                  {"news": "unavailable"})


def statement(name, dates, rows, scope="Consolidated"):
    head = "".join(f'<th data-date-key="{d}">date</th>' for d in dates)
    body = "".join("<tr><td>" + key + "</td>" + "".join(f"<td>{x}</td>" for x in values) + "</tr>"
                   for key, values in rows.items())
    return (f'<section id="{name}">{scope} Figures in Rs. Crores<table class="data-table">'
            f'<tr><th></th>{head}</tr>{body}</table></section>')


def page(scope="Consolidated", balance_dates=None):
    return ('<h1>Harbour Works</h1><a>NSE: HARBOUR</a>'
            '<ul id="top-ratios"><li>Book Value <span>₹ <span>100</span></span></li></ul>'
            + statement("quarters", ["2025-12-31"], {"Sales": [400], "Net Profit": [44]})
            + statement("profit-loss", DATES + ["TTM"], {"Sales&nbsp; +": [2400,2650,3000,3200,3500],
                "Net Profit +": [200,215,270,320,340], "EPS in Rs": [12,14,17,20,"22.08"]})
            + statement("balance-sheet", balance_dates or DATES[::-1],
                        {"Equity Capital": [100,100,100,100], "Reserves": [1500,1300,1100,900],
                         "Borrowings +": [320,210,200,190]}, scope)
            + statement("ratios", DATES, {"ROCE %": ["15%","18%","21%","22%"]}))


def provider(html):
    return replace(sample(), financials=parse_financials(html, "HARBOUR", "", TODAY))


class Parameters(unittest.TestCase):
    def test_all_eight_and_leases_in_the_dashboard(self):
        metrics = example()["insight"]["parameters"]
        self.assertEqual(metrics["available"], 8)
        rows = metrics["rows"]
        expected = dict(eps="20.00", pe="17.50", pb="3.86", roe="21.33", roce="22.00",
                        de="0.20", margin="10.00", cagr="10.06")
        self.assertEqual({k: f"{r['value']:.2f}" for k, r in rows.items()}, expected)
        self.assertEqual(rows["de"]["with_leases"], D("0.25"))
        self.assertEqual(rows["roe"]["prior"], 100 * D(270)/1300)
        self.assertEqual(rows["roce"]["prior"], 21)
        self.assertEqual(rows["pe"]["effect"], "Price context")
        self.assertIn("Leverage", metrics["summary"])
        self.assertIn("mixed annual signals", example()["label"])

    def test_infosys_fy25_case_study(self):
        # 03-Case-Study.md section 4. Quote and availability here are illustrative.
        doc = document()
        doc.update(symbol="INFY", ttm_eps="64.34", ttm_end="2025-03-31",
                   available_on="2025-04-21", share_basis_through="2025-04-21")
        doc["years"] = {"2022-03-31": dict(sales=121641), "2023-03-31": dict(sales=146767),
                        "2024-03-31": dict(sales=153670, equity=88116, assets=137814, current_liabilities=38794),
                        "2025-03-31": dict(sales=162990, profit=26713, equity=95818, total_equity=96203,
                            shares="414.3607528", diluted_shares="415.2051184", diluted_profit=26713,
                            pbt=37608, finance_cost=416, assets=148903, current_liabilities=42850,
                            debt=0, leases=8227)}
        now = NOW.replace(year=2025, month=4, day=21)
        original = sample()
        annual = reviewed_inputs(doc, "INFY", now.date())
        data = replace(original.financials, annual=annual, quarters=original.financials.quarters[:2])
        v = replace(original, symbol="INFY", observed=now, financials=data,
                    prices=replace(original.prices, end=now.date(), close=D(1449)))
        rows = assess(v)["rows"]
        self.assertEqual([f"{rows[k]['value']:.2f}" for k in ("eps","pe","pb","roe","roce","de","margin","cagr")],
                         ["64.34","22.52","6.27","29.05","37.08","0.00","16.39","10.25"])
        self.assertEqual(f"{rows['de']['with_leases']:.3f}", "0.086")

    def test_provider_tables_join_by_date_without_ttm_leakage(self):
        p = assess(provider(page()))
        self.assertEqual(p["available"], 8)
        self.assertFalse(p["reviewed"])
        rows = p["rows"]
        self.assertEqual(rows["eps"]["value"], 20)
        self.assertEqual(rows["pe"]["value"], D("17.5"))
        self.assertEqual(rows["pb"]["value"], D("3.864"))
        self.assertEqual(rows["roce"]["status"], "Provider")
        self.assertEqual(rows["roe"]["status"], "Proxy")
        self.assertEqual(rows["de"]["value"], D("0.2"))
        self.assertEqual(rows["margin"]["value"], 10)
        self.assertIn("320", rows["roe"]["formula"])
        self.assertIn("minority", rows["margin"]["note"])

    def test_optional_table_failure_preserves_quarterly_results(self):
        for html in (page("Standalone"), page(balance_dates=[DATES[-1]]*4),
                     page().replace("1,500","?").replace(">1500<",">—<")):
            v = provider(html)
            self.assertEqual(v.financials.quarters[0].margin, 11)
            rows = assess(v)["rows"]
            self.assertIsNone(rows["de"]["value"])
            self.assertIsNone(rows["roe"]["value"])
            self.assertEqual(rows["eps"]["value"], 20)
        bad = page().replace('data-date-key="TTM"', 'data-date-key="2030-03-31"')
        self.assertEqual(assess(provider(bad))["available"], 0)
        other = page().replace('id="ratios">Consolidated', 'id="ratios">Standalone / View Consolidated')
        self.assertIsNone(assess(provider(other))["rows"]["roce"]["value"])

    def test_negative_values_are_never_silently_clipped(self):
        doc = document()
        doc["years"]["2025-03-31"].update(diluted_eps="-2", profit=-32, equity=-100)
        doc.update(ttm_eps=-1)
        rows = assess(sample(doc))["rows"]
        self.assertEqual(rows["eps"]["value"], -2)
        self.assertEqual(rows["margin"]["effect"], "Caution")
        for k in ("pe", "pb", "roe"):
            self.assertEqual(rows[k]["effect"], "Excluded")
            self.assertIsNone(rows[k]["value"])

    def test_both_capital_endpoints_and_complete_growth_window(self):
        doc = document()
        del doc["years"]["2023-03-31"]
        doc["years"]["2024-03-31"].update(current_liabilities=2500)
        doc["years"]["2025-03-31"].update(total_equity=0)
        rows = assess(sample(doc))["rows"]
        for key in ("roce","cagr","de"):
            self.assertIsNone(rows[key]["value"])
        self.assertIsNotNone(rows["roe"]["value"])

    def test_price_availability_and_split_basis(self):
        v = sample()
        for quote in (None, replace(v.prices, end=TODAY-timedelta(days=8)),
                      replace(v.prices, end=TODAY+timedelta(days=1))):
            p = assess(replace(v, prices=quote))
            self.assertEqual(p["available"], 6)
            self.assertIsNone(p["rows"]["pe"]["value"])
        doc = document()
        doc["share_basis_through"] = "2026-01-20"
        self.assertEqual(assess(sample(doc))["available"], 6)
        doc = document()
        doc["ttm_end"] = "2025-09-30"
        self.assertIsNone(assess(sample(doc))["rows"]["pe"]["value"])

    def test_label_and_valuation_respond_without_changing_forecast(self):
        v = sample()
        doc = document()
        doc["years"]["2025-03-31"]["debt"] = 100
        better = sample(doc)
        self.assertIn("favourable annual", synthesis(better)[0])
        self.assertNotEqual(synthesis(v)[0], synthesis(better)[0])
        self.assertEqual(propose(v, INITIAL, NOW), propose(better, INITIAL, NOW))
        costlier = replace(v, prices=replace(v.prices, close=2*v.prices.close))
        for key in ("pe", "pb"):
            self.assertEqual(assess(costlier)["rows"][key]["value"], 2*assess(v)["rows"][key]["value"])
        self.assertIn("P/E 35.00×", assess(costlier)["summary"])
        self.assertIn("8 of 8 available", render(v))
        self.assertEqual(present(v, None, None)["insight"]["parameters"], assess(v))

    def test_zero_growth_turnaround_and_declining_earnings(self):
        doc = document()
        doc["years"]["2025-03-31"].update(sales=2400, diluted_eps=10)
        p = assess(sample(doc))
        self.assertEqual(p["rows"]["cagr"]["effect"], "Neutral")
        self.assertEqual(p["rows"]["eps"]["effect"], "Caution")
        doc["years"]["2025-03-31"].update(sales=3200, diluted_eps=-10)
        self.assertIn("weak earnings", assess(sample(doc))["summary"])

    def test_scope_and_freshness(self):
        v = sample()
        for data in (None, replace(v.financials, financing=True), replace(v.financials, scope="Standalone")):
            self.assertEqual(assess(replace(v, financials=data))["available"], 0)
        self.assertEqual(assess(replace(v, observed=NOW.replace(year=2027)))["available"], 0)

    def test_local_snapshot_metadata_and_strict_values(self):
        doc = document()
        for changes in (dict(symbol="TCS"), dict(unit="INR"), dict(basis="IFRS"), dict(scope="Standalone"),
                        dict(available_on="2028-01-01"), dict(source="http://example.org"),
                        dict(ttm_eps="NaN"), dict(share_basis_through="2030-01-01")):
            with self.assertRaises(ValueError):
                reviewed_inputs(dict(doc, **changes), "HARBOUR", TODAY)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"HARBOUR.json"
            path.write_text(json.dumps(doc))
            inputs = load_reviewed("HARBOUR", TODAY, None, Path(tmp))
            self.assertEqual(inputs["years"]["2025-03-31"]["eps"], 20)
            with self.assertRaises(ValueError):
                load_reviewed("HARBOUR", TODAY, dict(years={"2026-03-31":{}}), Path(tmp))

    def test_lookup_uses_valid_file_and_recovers_from_bad_one(self):
        v = sample()
        for result in (v.financials.annual, ValueError("bad metadata")):
            with patch("stocksml.judgement.load_reviewed", side_effect=[result]):
                checked = lookup("HARBOUR", get=lambda u: page(), clock=lambda: NOW)
            self.assertEqual(assess(checked)["reviewed"], isinstance(result, dict))
            self.assertEqual(bool(assess(checked)["warning"]), isinstance(result, ValueError))
