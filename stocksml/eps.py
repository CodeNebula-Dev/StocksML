"""Quarterly diluted earnings per share. Run an isolated historical replay with -m stocksml.eps."""

import csv
from datetime import date, datetime, time
from decimal import Decimal as D
from itertools import groupby
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from .data import shift_quarter
from .learn import IST, last_cutoff
from .market import nse_symbol
from .selection import LABELS
from .targets import METHODS, Observation, Target, advance
from .transfer import comparable

EPS = Target("diluted_eps", "INR_per_share", D(1))
SEED = Path(__file__).with_name("eps-filings.csv")
FIELDS = ("symbol", "quarter_end", "published_on", "eligible_on", "diluted_eps", "isin",
          "face_value", "share_basis", "source", "scope", "accounting_basis", "unit")


def observation(symbol, end, eligible, value, isin, face, source, basis="original"):
    """Require explicit diluted EPS and a stable identifier for the share unit."""
    if (nse_symbol(symbol) != symbol or not re.fullmatch(r"IN[A-Z0-9]{9}[0-9]", isin)
            or not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", basis)
            or not re.fullmatch(r"-?[0-9]{1,10}(?:\.[0-9]{1,10})?", str(value))
            or not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,10})?", str(face)) or D(str(face)) <= 0):
        raise ValueError("Invalid diluted EPS, face value or share identifier.")
    url = urlsplit(source)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or any(c.isspace() or not c.isprintable() for c in source)):
        raise ValueError("Need an HTTPS source.")
    return Observation(symbol, end, eligible, D(str(value)), source,
                       f"{isin}/{D(str(face)).normalize():f}/{basis}")


def read(path, symbol, cutoff):
    """Only original results, one consolidated three-month period per line."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if sorted(reader.fieldnames or []) != sorted(FIELDS):
            raise ValueError("Check EPS headers.")
        for row in reader:
            if path == SEED and row["symbol"] != symbol:
                continue
            if None in row or None in row.values() or row["symbol"] != symbol:
                raise ValueError("Invalid EPS row or symbol.")
            end, published, eligible = (date.fromisoformat(row[k]) for k in FIELDS[1:4])
            if eligible > cutoff:
                continue
            if (not end <= published < eligible or eligible.weekday() >= 5 or end.month % 3
                    or shift_quarter(row["quarter_end"], 0) != row["quarter_end"]
                    or (row["scope"], row["accounting_basis"], row["unit"]) !=
                    ("consolidated", "IndAS", EPS.unit)):
                raise ValueError("Check dates, units and consolidation in EPS inputs.")
            yield observation(symbol, row["quarter_end"], row["eligible_on"], row["diluted_eps"],
                              row["isin"], row["face_value"], row["source"], row["share_basis"])


def filings(symbol, now, folder, remote=()):
    """Prefer a reviewed local source over the bundled example and overlapping API data."""
    path = folder / (nse_symbol(symbol) + ".csv")
    cutoff = last_cutoff(now)
    if path.is_symlink():
        raise ValueError("Linked EPS input.")
    local = list(read(path, symbol, cutoff)) if path.is_file() else []
    covered = {r.period for r in local}
    local.extend(r for r in read(SEED, symbol, cutoff) if r.period not in covered)
    periods = {r.period for r in local}
    return local + [r for r in remote if r.period not in periods]


def review_period(view, now):
    """Register only after identifying an eligible non-financial issuer."""
    if not view or not view.financials:
        return None
    data = view.financials
    if (data.scope != "Consolidated" or data.bank is not None or data.financing
            or not 0 <= (now - view.observed).total_seconds() <= 600 or not data.quarters):
        return None
    latest = data.quarters[-1].end
    if (data.missing and max(data.missing) > latest) or not 0 <= (now.astimezone(IST).date() - latest).days <= 155:
        return None
    return latest.isoformat()


def replay(rows, spec=EPS):
    """Use simulated filing cutoffs in a temporary ledger, never the live track record."""
    ordered = sorted(rows, key=lambda r: (r.eligible, r.period))
    if not ordered:
        raise ValueError("No eligible quarterly filings.")
    with TemporaryDirectory() as folder:
        db = Path(folder) / "replay.db"
        for when, batch in groupby(ordered, key=lambda r: r.eligible):
            now = datetime.combine(date.fromisoformat(when), time(18), IST)
            cases = list(batch)
            summary = advance(db, spec, ordered[0].symbol, now, cases, minimum=max(r.period for r in cases))
        return summary


def _unified_lines(call, unit):
    final = call["unified"]
    lines = [f"Main forecast · Unified · Predicted · {call['target']} · "
             f"₹{D(final['prediction']):,.2f} {unit} · experimental"]
    band = final["interval"]
    if band:
        lines.append(f"Unified 80% target range · ₹{D(band['lower']):,.2f} to ₹{D(band['upper']):,.2f} "
                     f"{unit} · {final['support']} prior errors. Actual results may fall outside.")
    else:
        lines.append(f"Unified range pending · {final['support']} of {call['minimum']} prior errors.")
    if final["tested"]:
        lines.append(f"Earlier unified ranges contained {final['hits']} of {final['tested']} results.")
    lines.append(f"Weighted model disagreement · ₹{D(final['disagreement']):,.2f} {unit}. "
                 "The range also reflects earlier forecast errors.")
    lines.append("Final influence · " + " / ".join(f"{LABELS[k]} {D(w):.1%}"
                 for k, w in sorted(final["weights"].items(), key=lambda pair: -D(pair[1]))))
    lines.append("Component estimates and research comparisons")
    return lines


def describe(summary, key=None):
    key = key or summary.get("target", EPS.name)
    if key == EPS.name:
        key = "eps"
    title = {"eps": "Quarterly diluted EPS", "revenue": "Revenue from operations",
             "owner_profit": "Net profit attributable to owners"}[key]
    unit = "per share" if key == "eps" else "crore"
    lines = [f"{title} · ₹ {unit}", "Four-quarter model · " + summary["note"]]
    reported = summary.get("latest")
    if reported:
        lines.append(f"Reported · {reported['period']} · ₹{D(reported['value']):,.2f} {unit}")
    main = next((c for c in summary["history"] if not c["score"]), None)
    study = summary.get("selection", {})
    current = next(iter(study.get("history", [])), None)
    shared = summary.get("shared", {})
    reference = main or next(iter(shared.get("history", [])), None)
    unified = (current and current.get("unified") and not current["score"] and not summary.get("failed")
               and reference and not reference["score"] and comparable(reference, current)
               and (reference["base"], reference["target"]) == (current["base"], current["target"])
               and D(main["experts"][0] if main else reference["last"]) == D(current["estimates"]["last"]))
    if unified:
        lines.extend(_unified_lines(current, unit))
    elif main:
        lines.append(f"Main forecast · Four-quarter model · Predicted · {main['target']} · "
                     f"₹{D(main['prediction']):,.2f} {unit}")
    if study.get("unified", {}).get("graded"):
        results = study["unified"]
        lines.append(f"Unified MAE · ₹{D(results['mae']):,.3f} {unit} on {results['graded']} results.")
    if study.get("history"):
        trial = study["history"][0]
        label = "Previously predicted" if trial["score"] else "Predicted"
        lines.append(f"{label} · Adaptive blend trial · {trial['target']} · ₹{D(trial['prediction']):,.2f} {unit}")
        lines.append(" / ".join(f"{LABELS[k]} {D(w):.1%}" for k, w in
                                sorted(trial["weights"].items(), key=lambda pair: -D(pair[1]))))
        condition = trial.get("regime")
        if condition:
            lines.append(f"Recent change trial · {condition['label']} · {condition['matches']} earlier matches · "
                         f"₹{D(condition['prediction']):,.2f} {unit} for {trial['target']}")
            if condition["interval"]:
                interval = condition["interval"]
                lines.append(f"Recent change trial range · ₹{D(interval['lower']):,.2f} to "
                             f"₹{D(interval['upper']):,.2f} {unit} · 80% target")
        band = trial["interval"]
        if band:
            lines.append(f"Blend 80% target range · ₹{D(band['lower']):,.2f} to ₹{D(band['upper']):,.2f} {unit}"
                         f" · {trial['support']} prior errors, {trial['archived']} from replay · experimental")
            calibration = trial.get("calibration")
            if calibration and calibration["interval"]:
                adjusted = calibration["interval"]
                lines.append(f"Adaptive range · ₹{D(adjusted['lower']):,.2f} to ₹{D(adjusted['upper']):,.2f} "
                             f"{unit} · {calibration['misses']} misses in {calibration['tested']} earlier "
                             f"adaptive ranges · same 80% target")
        else:
            lines.append(f"Blend range pending · {trial['support']} of {trial['minimum']} prior errors.")
        if study["graded"]:
            lines.append(f"Blend MAE ₹{study['mae']:,.3f} on {study['graded']} results · "
                         f"{study['hits']} of {study['ranges']} original ranges contained the actual result.")
            if study.get("calibrated_ranges"):
                lines.append(f"Adaptive coverage · {study['calibrated_hits']} of "
                             f"{study['calibrated_ranges']} tracked outcomes inside.")
    if shared.get("history"):
        trial = shared["history"][0]
        label = "Previously predicted" if trial["score"] else "Predicted"
        if not trial["score"]:
            label = "Component" if unified else "Comparison only" if main else "Main forecast · Limited history"
        lines.append(f"{label} · Shared model · {trial['target']} · ₹{D(trial['prediction']):,.2f} {unit}")
        own = "1 company quarter" if trial["quarters"] == 1 else f"{trial['quarters']} company quarters"
        sector = f"{len(trial['related'])} peers in {trial['sector']}" if trial["sector"] else "No sector match"
        lines.append(f"{own} · {len(trial['peers'])} other companies · {sector}")
        if (main and not trial["score"] and (main["base"], main["target"]) == (trial["base"], trial["target"])
                and comparable(main, trial) and D(main["experts"][0]) == D(trial["last"])):
            lines.append("Same quarter, different methods. The four-quarter model combines this company's levels. "
                         "Shared applies typical changes to the latest amount. The filing will grade both.")
        lines.append(" / ".join(f"{name.title()} {D(weight):.1%}"
                                for name, weight in trial["weights"].items()))
        if shared["graded"]:
            lines.append(f"Shared MAE ₹{shared['mae']:.3f} · repeat last ₹{shared['last_mae']:.3f} "
                         f"across {shared['graded']} outcomes")
    elif shared.get("preview"):
        preview = shared["preview"]
        lines.append(f"Revised filing · Preview only · {preview['target']} · "
                     f"₹{D(preview['prediction']):,.2f} {unit} · never saved or graded")
    elif shared.get("note"):
        lines.append(shared["note"])
    if summary["history"]:
        call = summary["history"][0]
        label = "Predicted" if call["score"] is None else "Previously predicted"
        if unified or call is not main:
            lines.append(f"{label} · {call['target']} · ₹{D(call['prediction']):,.2f} {unit} · Four-quarter model")
        if "trend" in call:
            lines.append(f"Trend benchmark · ₹{D(call['trend']):,.2f} {unit}")
        if "patterns" in call:
            trial = call["patterns"]
            _, trend, seasonal = trial["votes"]
            value = f"₹{D(seasonal):,.2f}" if seasonal is not None else "needs five quarters"
            lines.append(f"Trend and seasonality trial · ₹{D(trial['trial']['prediction']):,.2f} {unit} · "
                         f"trend ₹{D(trend):,.2f} · adjusted seasonal {value}")
        lines.append(" / ".join(f"{name} ₹{D(v):.2f} ({D(w):.1%})" for name, v, w in zip(
            ("Last", "Year ago", "Mean"), call["experts"], call["weights"])))
        if "learning_effect" in call:
            lines.append(f"With the same inputs the latest weight update moved the forecast by "
                         f"₹{D(call['learning_effect']):+.3f} {unit}.")
    if summary["graded"]:
        lines.append(f"{summary['graded']} graded · MAE ₹{summary['mae']['adaptive']:.3f} {unit}")
    paired = summary.get("pattern_comparison")
    if paired:
        lines.append(f"{paired['count']} matched · fixed MAE ₹{paired['fixed']:.3f} · "
                     f"variable ₹{paired['variable']:.3f} · trend and seasonality ₹{paired['combined']:.3f}")
    return "\n".join(lines)


def report():
    rows = list(read(SEED, "INFY", date.max))
    run = replay(rows)
    lines = ["# Infosys · historical diluted EPS replay", "",
             "[Method and definitions](../Docs/18-Adaptive-EPS.md) · "
             "[Filing register](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/eps-filings.csv)", "",
             f"{len(rows)} quarterly filings · {run['graded']} graded · {run['pending']} pending in this archive.",
             "All amounts are ₹ per share. Each estimate uses only previously eligible results. "
             "The last pending row reflects the archive cutoff. These are simulated decisions.", "",
             "| Target | Last | Year ago | Mean | Equal | Adaptive | Reported | Absolute error |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for call in reversed(run["history"]):
        score = call["score"]
        values = [*call["experts"], call["equal"], call["prediction"]]
        actual = f"{score['actual']} | {D(score['absolute']['adaptive']):.3f}" if score else "— | —"
        lines.append(f"| {call['target']} | " + " | ".join(f"{D(x):.3f}" for x in values) + f" | {actual} |")
    lines.append("| **Mean absolute error** | " + " | ".join(f"{run['mae'][k]:.4f}" for k in METHODS) + " | — | — |")
    lines.extend(["", "One company and a small set of quarters cannot establish future skill. "
                  "Reproduce with `python3 -m stocksml.eps`.", "", "## Sources", ""])
    lines.extend(f"- [{r.period} · ₹{r.value}]({r.source}) · Eligible {r.eligible}" for r in rows)
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
