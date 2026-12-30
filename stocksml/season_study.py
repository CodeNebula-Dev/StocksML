"""Matched historical test of the trend and seasonality trial. No live records."""

from decimal import Decimal as D

from . import adaptive, patterns, sectors, speed
from .data import shift_quarter
from .sectors import SECTORS, TARGETS, mean_error

CONTROLS = ("fixed", "variable", "last", "year", "drift", "trend", "combined")


def sample(common=False):
    """Also refit with each new vote disabled throughout, including past updates."""
    pairs = sectors.sample(common)
    states = {}
    for p in pairs:
        call = p["patterns"]
        for label, disabled in (("no_season", 2), ("no_trend", 1)):
            key = p["symbol"], p["name"], label
            previous = states.get(key)
            if previous and (previous["grade"] > p["issue"] or
                             shift_quarter(previous["target"], 1) != p["target"]):
                raise ValueError("The comparison requires consecutive, settled forecasts.")
            votes = list(call["votes"])
            votes[disabled] = None
            trial = speed.issue(votes, adaptive.INITIAL, D(p["before"]),
                                previous["trial"] if previous else None)
            p[label] = trial["prediction"]
            score = patterns.settle(dict(call, votes=votes, trial=trial), p["actual"])
            states[key] = dict(grade=p["grade"], target=p["target"], trial=score["trial"])
    return pairs


def record(group, control):
    diffs = [abs(p["combined"] - p["actual"]) - abs(p[control] - p["actual"]) for p in group]
    return f"{sum(d < 0 for d in diffs)} / {diffs.count(0)} / {sum(d > 0 for d in diffs)}"


def errors(group, names):
    return " | ".join(f"{mean_error(group, name):,.6f}" for name in names)


def relative_change(group, method):
    """Average issuer-level changes in MAE so large issuers cannot set the scale."""
    changes = []
    for symbol in SECTORS:
        company = [p for p in group if p["symbol"] == symbol]
        if not company or not (base := mean_error(company, "fixed")):
            return None
        changes.append(100 * (mean_error(company, method)/base - 1))
    return sum(changes)/len(changes)


def results(pairs):
    yield "### Sensitivity to company size"
    yield ""
    yield ("Compute the percentage change in each company’s MAE against its own fixed-rate MAE, "
           "then average the six percentages. Negative means lower error. A dash means a missing "
           "or zero baseline. Small baseline errors can make these percentages unstable.")
    yield ""
    yield "| Measure | Variable | Last | Year ago | Drift | Trend | Combined |"
    yield "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"
    for name, label, _ in TARGETS:
        group = [p for p in pairs if p["name"] == name]
        values = [relative_change(group, k) for k in CONTROLS[1:]]
        yield f"| {label} | " + " | ".join("—" if v is None else f"{v:+.5f}%" for v in values) + " |"
    yield ""
    for name, label, unit in TARGETS:
        group = [p for p in pairs if p["name"] == name]
        yield f"### {label} · {unit}"
        yield ""
        yield "| Company | n | Fixed | Variable | Last | Year ago | Drift | Trend | Combined | vs fixed | vs variable |"
        yield "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |"
        for issuer in (*SECTORS, "Pooled"):
            selected = [p for p in group if issuer in (p["symbol"], "Pooled")]
            yield (f"| {issuer} | {len(selected)} | {errors(selected, CONTROLS)} | "
                   f"{record(selected, 'fixed')} | {record(selected, 'variable')} |")
        yield ""
        yield "**Only forecasts with an observable annual change**"
        yield ""
        yield "| Company | n | Fixed | Variable | Year ago | Seasonal | No trend | No season | Combined |"
        yield "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
        for issuer in (*SECTORS, "Pooled"):
            selected = [p for p in group if issuer in (p["symbol"], "Pooled") and p["seasonal"] is not None]
            methods = ("fixed", "variable", "year", "seasonal", "no_trend", "no_season", "combined")
            yield f"| {issuer} | {len(selected)} | {errors(selected, methods)} |"
        yield ""


def report():
    windows = [("All available quarters", sample()), ("Same start for all companies", sample(True))]
    lines = ["# Trend and seasonality across six NSE companies", "",
             "[Maths, examples and interpretation](../Docs/23-Trend-and-Seasonality.md) · "
             "[Source statements and dates](Sector-Comparison.md) · [Paper](../research/Manuscript.md)", "",
             "The company tables report mean absolute error (MAE) in the heading’s unit. "
             "Lower is better. The two final columns in each first table count wins / ties / losses "
             "for Combined against each existing model using unrounded errors. Pooled means weight each "
             "company-quarter equally within a measure. Compare methods across a row.", "",
             "Fixed and Variable learn weights at a fixed or variable rate respectively. Last repeats "
             "the latest report. Year ago repeats the matching quarter. Drift extends the change from the "
             "first to the fourth observation in the latest four. Trend fits a median slope. Seasonal adds "
             "the median annual change to Year ago. Combined learns weights for Last, Trend and Seasonal. "
             "It uses just Last and Trend for the first prediction.", "",
             "No trend and No season each disable that vote throughout training and prediction. "
             "These and Seasonal appear on the same restricted rows in the second tables. "
             "Numerical margin uses owner profit divided by operating revenue, expressed as a percentage. "
             "This replay has no historical news votes or share price targets.", "",
             "Four initial disclosures precede each series of scores. The longer run starts in March 2023 "
             "for INFY, TCS, HCLTECH and SUNPHARMA and December 2024 for the others. The second run resets "
             "all inputs and learning in December 2024. The runs overlap. Both end in September 2026 with "
             "a filing cutoff of 30 November 2026. These are exploratory replays."]
    for heading, pairs in windows:
        n = sum(p["seasonal"] is not None for p in pairs)
        lines.extend(["", f"## {heading}", "",
                      f"{len(pairs)} matched forecasts across four measures. Seasonal was available for {n}.",
                      "", *results(pairs)])
    lines.extend(["## Forecast register", "",
                  "Here the numbers are forecasts and outcomes. Input count is the number of consecutive "
                  "quarters available to the new trial, capped at eight. A dash marks an inactive vote. "
                  "Dates follow the 18:00 IST eligibility rule. Displays round to six places after scoring."])
    for heading, pairs in windows:
        lines.extend(["", f"### {heading}", "",
                      "| Company | Measure | Issued | Target | Graded | Inputs | Fixed | Variable | "
                      "Trend | Seasonal | Combined | Actual |",
                      "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
        for p in sorted(pairs, key=lambda p: (p["symbol"], p["name"], p["target"])):
            values = ["—" if p[k] is None else f"{p[k]:.6f}"
                      for k in ("fixed", "variable", "trend", "seasonal", "combined", "actual")]
            lines.append(f"| {p['symbol']} | {p['name']} | {p['issue']} | {p['target']} | {p['grade']} | "
                         f"{p['patterns']['quarters']} | " + " | ".join(values) + " |")
    lines += ["", "Run `python3 -m stocksml.season_study` to reproduce the full report offline."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
