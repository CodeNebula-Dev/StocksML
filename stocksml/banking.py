"""Descriptive bank disclosures. No bank observations enter the margin forecast."""

from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
from urllib.parse import urlsplit

from .data import shift_quarter

PRIVATE = Path(__file__).resolve().parents[1] / "data" / "private" / "banks"
FIELDS = {
    "quarters": {"gnpa", "nnpa", "crar", "pcr", "gross_npa", "net_npa", "gross_advances",
                 "net_advances", "capital", "risk_assets", "provisions"},
    "years": {"profit", "interest_earned", "interest_paid", "earning_assets", "nim", "roa"},
    "balances": {"deposits", "loans", "assets"},
}
# Last item indicates whether a higher level is favourable (+1), concerning (-1)
# or requires a separate comparison (0).
MEASURES = {
    "gnpa": ("Gross NPA", "Gross non-performing assets ratio", "quarters", -1),
    "nnpa": ("Net NPA", "Net non-performing assets ratio", "quarters", -1),
    "pcr": ("PCR", "Provision coverage ratio", "quarters", 1),
    "crar": ("CRAR", "Capital to risk-weighted assets", "quarters", 1),
    "nim": ("NIM", "Net interest margin", "years", 1),
    "roa": ("ROA", "Return on assets", "years", 1),
    "loans": ("Loan growth", "Year-on-year growth in advances", "balances", 0),
    "deposits": ("Deposit growth", "Year-on-year growth in deposits", "balances", 0),
}
CHECKS = {
    "gnpa": "Check new defaults, write-offs and loan growth.",
    "nnpa": "Check provisions and recoveries alongside gross NPA.",
    "pcr": "Check whether both periods use the same write-off convention.",
    "crar": "Check the bank’s disclosed capital requirements and risk weights.",
    "nim": "Compare changes in loan yields and funding costs.",
    "roa": "Check provisions, taxes and exceptional gains.",
    "loans": "Check the lending mix and subsequent defaults.",
    "deposits": "Check deposit mix, maturity and funding costs.",
}
NEEDED = {
    "gnpa": "Need the gross NPA ratio or gross bad loans and gross advances.",
    "nnpa": "Need the net NPA ratio or net bad loans and net advances.",
    "pcr": "Need disclosed coverage or provisions against gross bad loans and their gross amount.",
    "crar": "Need the capital ratio or eligible capital and risk-weighted assets.",
    "nim": "Need disclosed NIM or annual interest earned, interest paid and average earning assets.",
    "roa": "Need disclosed ROA or annual profit and both opening and closing assets.",
    "loans": "Need comparable advances at the same date one year apart.",
    "deposits": "Need comparable deposits at the same date one year apart.",
}
RATIOS = {"gnpa": ("gross_npa", "gross_advances"), "nnpa": ("net_npa", "net_advances"),
          "pcr": ("provisions", "gross_npa"), "crar": ("capital", "risk_assets")}
MAX_AGE = {"quarters": 155, "balances": 245, "years": 550}


def reviewed(document, symbol, scope, today):
    """Validate the complete bank snapshot before replacing any public observations."""
    if (document["symbol"] != symbol or document["scope"] != scope or document["unit"] != "INR_crore"
            or scope not in ("Standalone", "Consolidated")):
        raise ValueError("Bank identity, scope or units do not match.")
    source = urlsplit(document["source"])
    release = date.fromisoformat(document["available_on"])
    if source.scheme != "https" or not source.hostname or release > today:
        raise ValueError("Check source and release date.")
    result = dict(source=document["source"], available_on=document["available_on"], reviewed=True)
    for table, keys in FIELDS.items():
        result[table] = {}
        for day, row in document[table].items():
            end = date.fromisoformat(day)
            if (end.year < 1900 or end >= release or day != shift_quarter(day, 0)
                    or end.month % 3 or set(row) - keys):
                raise ValueError("Check statement date or fields.")
            values = {}
            for key, raw in row.items():
                if raw is None:
                    continue
                number = D(str(raw))
                if (not number.is_finite() or abs(number) > D("1e16") or number.as_tuple().exponent < -12
                        or (number < 0 and key not in {"nim", "profit", "roa", "crar", "capital"})):
                    raise ValueError("Invalid bank input.")
                values[key] = number
            result[table][day] = values
    if len({d[5:7] for d in result["years"]}) > 1:
        raise ValueError("Inconsistent annual periods.")
    return result


def load_reviewed(symbol, data, today, root=PRIVATE):
    path = root / (symbol + ".json")
    if path.is_symlink() or not path.is_file():
        return None
    if path.stat().st_size > 128 * 1024:
        raise ValueError("File too large")
    doc = json.loads(path.read_text(encoding="utf-8"), parse_float=D)
    snapshot = reviewed(doc, symbol, data.scope, today)
    if max(snapshot["quarters"], default="") != data.quarters[-1].end.isoformat():
        raise ValueError("Bank quarters do not match.")
    for table in ("years", "balances"):
        if max(snapshot[table], default="") < max(data.bank[table], default=""):
            raise ValueError("Bank snapshot is older than the provider.")
    return snapshot


def _value(bank, key, day):
    row = bank[MEASURES[key][2]][day]
    if key in ("loans", "deposits"):
        past = bank["balances"][shift_quarter(day, -4)][key]
        now = row[key]
        if past <= 0 or now < 0:
            raise ValueError("Need a positive starting balance and a non-negative ending balance.")
        return 100 * (now / past - 1), f"100 × ({now:,} ÷ {past:,} − 1)", "Calculated"
    if key in row:
        value = row[key]
        formula = "Percentage from the statement"
        status = "Reported" if bank.get("reviewed") else "Provider"
    else:
        status = "Calculated"
        if key == "nim":
            earned, paid = row["interest_earned"], row["interest_paid"]
            top, bottom = earned - paid, row["earning_assets"]
            formula = f"100 × ({earned:,} − {paid:,}) ÷ {bottom:,}"
        elif key == "roa":
            start = bank["balances"][shift_quarter(day, -4)]["assets"]
            finish = bank["balances"][day]["assets"]
            if min(start, finish) <= 0:
                raise ValueError("Both asset balances must be positive.")
            top, bottom = row["profit"], (start + finish)/2
            status = "Proxy"
            formula = f"100 × {top:,} ÷ average({start:,}, {finish:,})"
        else:
            num, den = RATIOS[key]
            top, bottom = row[num], row[den]
            formula = f"100 × {top:,} ÷ {bottom:,}"
        if bottom <= 0:
            raise ValueError("A positive denominator is required.")
        value = 100 * top / bottom
    if (key in ("gnpa", "nnpa") and not 0 <= value <= 100) or (key == "pcr" and value < 0):
        raise ValueError("Ratio outside the expected range. Check the disclosure.")
    return value, formula, status


def _balance_period(bank):
    """Use a common pair for funding growth. An unmatched interim is not a year."""
    balances = bank["balances"]
    latest = max(balances, default=None)
    annual = max(bank["years"], default=None)
    if (latest and annual and annual < latest and shift_quarter(latest, -4) not in balances
            and annual in balances and shift_quarter(annual, -4) in balances):
        return annual
    return latest


def assess(view):
    data, today = view.financials, view.observed.date()
    bank = data.bank
    rows = {}
    for key, (label, name, table, sign) in MEASURES.items():
        day = _balance_period(bank) if table == "balances" else max(bank[table], default=None)
        annual_balance = table == "balances" and day in bank["years"]
        item = rows[key] = dict(label=label, name=name, unit="%", value=None, prior=None, end=day,
                                status="Missing", effect="Excluded", note="", check=CHECKS[key])
        try:
            limit = MAX_AGE["years" if annual_balance else table]
            if not day or not 0 <= (today - date.fromisoformat(day)).days <= limit:
                raise ValueError("No current statement for this period.")
            value, formula, status = _value(bank, key, day)
            prior = None
            try:
                prior, _, basis = _value(bank, key, shift_quarter(day, -4))
                if (basis == "Proxy") != (status == "Proxy"):
                    prior = None
            except (KeyError, ValueError):
                pass
            effect = "Context"
            reason = "No matching reading a year earlier."
            if not sign:
                reason = "Compare loan and deposit growth on the same dates."
            elif value <= 0 and key in ("nim", "roa", "crar"):
                effect, reason = "Caution", "Zero or negative. Check the underlying statement."
            elif prior is not None:
                diff = value - prior
                effect = "Neutral" if not diff else "Supports" if sign * diff > 0 else "Caution"
                reason = f"Change over one year · {diff:+.2f} percentage points."
            item.update(value=value, prior=prior, formula=formula, status=status, effect=effect, reason=reason)
            if status == "Proxy":
                item["note"] = "Opening and closing assets approximate average assets."
            if annual_balance and day != max(bank[table]):
                item["note"] = "Using year-end balances. The newer interim date has no year-ago match."
        except KeyError:
            item["reason"] = NEEDED[key]
        except ValueError as exc:
            item["reason"] = str(exc)
    support = [r["name"].lower() for r in rows.values() if r["effect"] == "Supports"]
    risks = [r["name"].lower() for r in rows.values() if r["effect"] == "Caution"]
    notes = []
    if support:
        notes.append("Favourable changes in " + ", ".join(support) + ".")
    if risks:
        notes.append("Review " + ", ".join(risks) + ".")
    loans, deposits = rows["loans"]["value"], rows["deposits"]["value"]
    if loans is not None and deposits is not None:
        gap = loans - deposits
        if gap > 0:
            risks.append("funding")
            rows["loans"].update(effect="Caution", reason=f"Growth exceeded deposits by {gap:.2f} percentage points.")
            notes.append(f"Loans grew {gap:.2f} percentage points faster than deposits. Check funding sources.")
        elif gap < 0:
            notes.append(f"Deposit growth exceeded loan growth by {-gap:.2f} percentage points.")
        else:
            notes.append("Loans and deposits grew at the same rate.")
    if not notes:
        notes.append("There is too little comparable evidence to judge the trend.")
    available = sum(r["value"] is not None for r in rows.values())
    if available < len(rows):
        missing = len(rows)-available
        notes.append(f"{missing} measure{'s' if missing > 1 else ''} excluded. Check the bank’s disclosures.")
    headline = ("Mixed bank signals" if support and risks else "Bank risks to check" if risks else
                "Favourable bank signals" if support else "Limited bank evidence")
    return dict(bank=True, scope=data.scope, rows=rows, available=available, headline=headline,
                summary=" ".join(notes), warning=view.issues.get("parameters"), end=max(bank["quarters"], default=None),
                source=bank.get("source", data.source), available_on=bank.get("available_on"),
                reviewed=bool(bank.get("reviewed")))
