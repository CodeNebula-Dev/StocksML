"""Annual business evidence for the current review. Never used to grade a forecast."""

from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from .data import shift_quarter
from .banking import assess as assess_bank

PRIVATE = Path(__file__).resolve().parents[1] / "data" / "private" / "parameters"
NAMES = {
    "eps": ("EPS", "Earnings per share", "₹"),
    "pe": ("P/E", "Price to earnings", "×"),
    "pb": ("P/B", "Price to book", "×"),
    "roe": ("ROE", "Return on equity", "%"),
    "roce": ("ROCE", "Return on capital employed", "%"),
    "de": ("D/E", "Debt to equity", "×"),
    "margin": ("Profit margin", "Profit per ₹100 of sales", "%"),
    "cagr": ("Revenue CAGR", "Three-year compound annual growth", "%"),
}
FIELDS = {"sales", "profit", "equity", "total_equity", "shares", "diluted_eps", "diluted_shares",
          "diluted_profit", "assets", "current_liabilities", "pbt", "finance_cost", "debt", "leases"}
CHECKS = {
    "eps": "Check dilution, buybacks and unusual earnings.",
    "pe": "Compare with the issuer’s history and similar firms at comparable growth rates.",
    "pb": "Check asset quality and how much of the business depends on intangible assets.",
    "roe": "Check whether leverage or a smaller equity base explains the return.",
    "roce": "Check operating profit, exceptional income and investment timing.",
    "de": "Check interest cover, cash and repayment dates.",
    "margin": "Check taxes, one-off items and operating costs.",
    "cagr": "Check the intervening years for acquisitions and reversals.",
}
PROVIDER_NOTES = {
    "eps": "Provider EPS may differ from diluted EPS.",
    "pe": "Uses provider trailing EPS. Confirm dilution, the trailing period and any share split.",
    "pb": "Uses the provider’s current book figure. Its balance date and share adjustments are unverified.",
    "roe": "Group profit divided by average share capital plus reserves. Minority interests may differ.",
    "roce": "The provider’s capital definition may differ from the project formula.",
    "de": "Reported borrowings divided by share capital plus reserves. Lease inclusion is unclear.",
    "margin": "Group profit may include earnings belonging to minority shareholders.",
    "cagr": "Sales come from the annual income table. Check for changes in the reporting period.",
}


def _number(value):
    if value is None:
        return None
    if not re.fullmatch(r"-?[0-9]{1,16}(?:\.[0-9]{1,12})?", str(value)):
        raise ValueError("Invalid amount")
    return D(str(value))


def reviewed_inputs(document, symbol, today):
    """One reviewed snapshot, available in full by today. Never splice two sources."""
    meta = {"symbol": symbol, "scope": "Consolidated", "basis": "IndAS",
            "unit": "INR_crore", "shares_unit": "crore"}
    if any(document[k] != v for k, v in meta.items()):
        raise ValueError("Check symbol, consolidation and units")
    source = urlsplit(document["source"])
    available = date.fromisoformat(document["available_on"])
    if source.scheme != "https" or not source.hostname or available > today:
        raise ValueError("Missing source or future release")
    years = {}
    for key, values in document["years"].items():
        end = date.fromisoformat(key)
        if end.year < 1900 or end >= available or shift_quarter(key, 0) != key or set(values) - FIELDS:
            raise ValueError("Invalid annual statement")
        row = {k: _number(v) for k, v in values.items() if v is not None}
        if any(row.get(k, 0) < 0 for k in ("assets", "current_liabilities", "debt", "leases", "shares",
                                         "diluted_shares", "finance_cost")):
            raise ValueError("Check debt, balance sheet and share units")
        row["eps"] = row.get("diluted_eps")
        if row["eps"] is None and row.get("diluted_shares", 0) > 0 and "diluted_profit" in row:
            row["eps"] = row["diluted_profit"] / row["diluted_shares"]
        years[key] = row
    if not years or len({k[5:7] for k in years}) > 1:
        raise ValueError("Use comparable fiscal years")
    basis = document.get("share_basis_through")
    trailing = document.get("ttm_end")
    if (basis and date.fromisoformat(basis) > today) or (trailing and date.fromisoformat(trailing) >= available):
        raise ValueError("Unverified share or trailing period")
    return dict(years=years, ttm_eps=_number(document.get("ttm_eps")), ttm_end=trailing,
                share_basis_through=basis, source=document["source"], available_on=document["available_on"],
                reviewed=True)


def load_reviewed(symbol, today, current, root=PRIVATE):
    path = root / (symbol + ".json")
    if path.is_symlink() or not path.is_file():
        return None
    if path.stat().st_size > 128 * 1024:
        raise ValueError("File too large")
    result = reviewed_inputs(json.loads(path.read_text(encoding="utf-8"), parse_float=D), symbol, today)
    if current and max(result["years"]) < max(current["years"], default=""):
        raise ValueError("Older annual snapshot")
    return result


def _annual(key, years, end, reviewed):
    """Return value, calculation, and basis for one annual metric."""
    row = years.get(end, {})
    before = years.get(shift_quarter(end, -4), {})
    def pos(x, label):
        if x <= 0:
            raise ValueError(label + " must be positive.")
        return x

    if key == "eps":
        if row.get("eps") is None:
            raise ValueError("No comparable annual EPS.")
        if reviewed and "diluted_eps" not in row:
            return row["eps"], f"₹{row['diluted_profit']:,} cr ÷ {row['diluted_shares']:,} cr diluted shares", "Calculated"
        return (row["eps"], "Reported diluted EPS for the full year" if reviewed else
                "Annual EPS from the results table. Dilution basis unconfirmed.", "Reported" if reviewed else "Provider")
    if key == "roe":
        start, finish = [pos(r["equity"], "Equity") for r in (before, row)]
        return (200 * row["profit"] / (start + finish),
                f"100 × {row['profit']:,} ÷ average({start:,}, {finish:,})", "Calculated" if reviewed else "Proxy")
    if key == "roce":
        if not reviewed:
            return row["roce"], "Provider ROCE. Current liabilities were unavailable for our calculation.", "Provider"
        start, finish = [pos(r["assets"] - r["current_liabilities"], "Capital employed") for r in (before, row)]
        return (200 * (row["pbt"] + row["finance_cost"]) / (start + finish),
                f"100 × ({row['pbt']:,} + {row['finance_cost']:,}) ÷ average({start:,}, {finish:,})", "Calculated")
    if key == "de":
        equity = pos(row["total_equity"], "Total equity")
        if row["debt"] < 0:
            raise ValueError("Check the sign of borrowings.")
        formula = f"{row['debt']:,} ÷ {equity:,}"
        return row["debt"] / equity, formula, "Calculated" if reviewed else "Proxy"
    if key == "margin":
        return (100 * row["profit"] / pos(row["sales"], "Revenue"),
                f"100 × {row['profit']:,} ÷ {row['sales']:,}", "Calculated" if reviewed else "Proxy")
    if key == "cagr":
        levels = [pos(years[shift_quarter(end, -4*i)]["sales"], "Annual revenue") for i in (3, 2, 1, 0)]
        rate = 100 * ((levels[-1] / levels[0]) ** (D(1)/3) - 1)
        return rate, f"100 × (({levels[-1]:,} ÷ {levels[0]:,})^(1/3) − 1)", "Calculated"
    raise KeyError(key)


def _multiple(key, inputs, end, quote, latest, today):
    if not quote or not 0 <= (today - quote.end).days <= 7 or quote.close <= 0:
        raise ValueError("A positive NSE close from the last seven days is required.")
    reviewed = inputs.get("reviewed")
    if reviewed and (inputs.get("share_basis_through") or "") < quote.end.isoformat():
        raise ValueError("Share basis has not been checked through the quote date.")
    if key == "pe":
        if (today - latest).days > 155 or (reviewed and inputs.get("ttm_end") != latest.isoformat()):
            raise ValueError("Need trailing earnings through the latest current quarter.")
        denominator = inputs.get("ttm_eps")
        basis = "trailing EPS"
    elif reviewed:
        row = inputs["years"][end]
        if row["shares"] <= 0:
            raise ValueError("Positive year-end shares required.")
        denominator = row["equity"] / row["shares"]
        basis = f"book value per share ({row['equity']:,} ÷ {row['shares']:,})"
    else:
        denominator = inputs.get("book")
        basis = "provider book value per share"
    if denominator is None or denominator <= 0:
        raise ValueError(f"Need positive {basis}.")
    return (quote.close / denominator, f"₹{quote.close:,} ÷ ₹{denominator:,.4f} {basis}",
            "Calculated" if reviewed else "Proxy")


def _effect(key, value, prior):
    if key in ("pe", "pb"):
        unit = "trailing earnings" if key == "pe" else "book value"
        return "Price context", f"The price implies ₹{value:.2f} for each ₹1 of {unit}."
    if key == "cagr":
        return ("Supports" if value > 0 else "Caution" if value < 0 else "Neutral",
                "Sales grew over three years." if value > 0 else
                "Sales contracted over three years." if value < 0 else "Sales ended where they started.")
    if key != "de" and value <= 0:
        return "Caution", "This measure is zero or negative. Check the earnings base."
    if prior is None:
        return "Context", "One year is available. The trend is unknown."
    if value == prior:
        return "Neutral", "Unchanged from the previous financial year."
    up = value > prior
    labels = {"eps": "Annual earnings per share", "roe": "Return on equity",
              "roce": "Return on capital employed", "de": "Borrowings per rupee of equity",
              "margin": "Profit retained per ₹100 of sales"}
    return ("Supports" if up != (key == "de") else "Caution",
            labels[key] + (" rose." if up else " fell."))


def assess(view):
    data, quote, today = view.financials, view.prices, view.observed.date()
    if data and data.bank is not None:
        return assess_bank(view)
    inputs = data.annual if data and data.annual else {}
    years = inputs.get("years", {})
    end = max(years, default=None)
    reviewed = bool(inputs.get("reviewed"))
    problem = None
    if not data or data.scope != "Consolidated":
        problem = "Comparable consolidated accounts are required."
    elif data.financing:
        problem = "Financing businesses require a sector-specific review."
    elif not end:
        problem = "Annual financial statements unavailable."
    elif not 0 <= (today - date.fromisoformat(end)).days <= 550:
        problem = "Annual statements are stale or future-dated."
    rows = {}
    for key, (label, name, unit) in NAMES.items():
        row = rows[key] = dict(label=label, name=name, unit=unit, value=None, prior=None,
                               status="Missing", effect="Excluded", check=CHECKS[key],
                               note="" if reviewed else PROVIDER_NOTES[key])
        try:
            if problem:
                raise ValueError(problem)
            if key in ("pe", "pb"):
                if key == "pe" and data.missing and data.missing[-1] > data.quarters[-1].end:
                    raise ValueError("Latest quarterly statement is incomplete.")
                value, formula, status = _multiple(key, inputs, end, quote, data.quarters[-1].end, today)
            else:
                value, formula, status = _annual(key, years, end, reviewed)
                try:
                    row["prior"] = _annual(key, years, shift_quarter(end, -4), reviewed)[0]
                except (KeyError, ValueError):
                    pass
            if key == "de" and reviewed:
                latest = years[end]
                if "leases" in latest:
                    row["with_leases"] = (latest["debt"] + latest["leases"]) / latest["total_equity"]
                    row["note"] = (f"Including leases · ({latest['debt']:,} + {latest['leases']:,}) ÷ "
                                   f"{latest['total_equity']:,} = {row['with_leases']:.3f}×.")
                else:
                    row["note"] = "Lease-inclusive ratio unavailable."
            if key == "cagr":
                levels = [years[shift_quarter(end, -4*i)]["sales"] for i in (3, 2, 1, 0)]
                row["note"] = "Annual sales · " + " → ".join(f"{v:,}" for v in levels) + " cr."
            effect, reason = _effect(key, value, row["prior"])
            row.update(value=value, formula=formula, status=status, effect=effect, reason=reason)
        except KeyError as exc:
            row["reason"] = ("Need four consecutive annual sales figures." if key == "cagr" else
                             f"Missing {str(exc.args[0]).replace('_', ' ')} for a required year.")
        except ValueError as exc:
            row["reason"] = str(exc)
    return _judgement(rows, end, quote, inputs, data, problem, view.issues.get("parameters"))


def _judgement(rows, end, quote, inputs, data, problem, warning):
    available = sum(r["value"] is not None for r in rows.values())
    support = [r["label"] for r in rows.values() if r["effect"] == "Supports"]
    risks = [r["label"] for r in rows.values() if r["effect"] == "Caution"]
    multiples = [f"{rows[k]['label']} {rows[k]['value']:.2f}×" for k in ("pe","pb")
                 if rows[k]["value"] is not None]
    headline = ("Mixed annual signals" if support and risks else "Annual pressure" if risks else
                "Favourable annual signals" if support else "Limited annual evidence")
    notes = []
    if support:
        notes.append("Supporting evidence from " + ", ".join(support) + ".")
    if risks:
        notes.append("Concerns about " + ", ".join(risks) + ".")
        if rows["de"]["effect"] == "Caution":
            notes.append("Borrowings rose relative to equity. Check repayment capacity.")
            if rows["roe"]["effect"] == "Supports":
                notes.append("Leverage may explain part of the higher ROE.")
        elif rows["margin"]["effect"] == "Caution":
            notes.append("Check how much of each sale still reaches profit.")
        elif rows["eps"]["effect"] == "Caution":
            notes.append("Check dilution and one-off earnings.")
    if rows["cagr"]["effect"] == "Supports" and rows["eps"]["effect"] == "Caution":
        notes.append("Longer-term sales growth coincides with weak earnings per share.")
    if multiples:
        notes.append("Price context · " + " and ".join(multiples) + ". Compare with peers before judging value.")
    if not notes:
        notes.append(problem or "No comparable annual trends available.")
    if available and not inputs.get("reviewed"):
        notes.append("Provider estimates need a filing check.")
    if available < 8:
        notes.append(f"{8-available} of 8 measures excluded.")
    return dict(rows=rows, available=available, headline=headline, summary=" ".join(notes), end=end,
                quote=quote.end if quote else None, source=inputs.get("source") or (data.source if data else None),
                reviewed=bool(inputs.get("reviewed")), warning=warning,
                available_on=inputs.get("available_on"), price_source=quote.source if quote else None)
