"""Reproduce the FY26 margin experiment separately from the frozen 31-filing pilot."""

from datetime import date
from pathlib import Path

from .adaptive import direction, metrics
from .data import FILINGS, shift_quarter
from .ledger import event_key, run

CUTOFF = date(2026, 4, 24)
EXTENSION = Path(__file__).resolve().parents[1] / "research" / "filings-fy26.csv"


def reconcile(rows, additions):
    """Check the two comparison columns against their separately dated releases."""
    indexed = {(row["symbol"], row["quarter_end"]): row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError("The FY26 comparison expects one release per company-quarter.")
    for row in additions:
        for prefix, offset in (("prev_", -1), ("year_ago_", -4)):
            key = row["symbol"], shift_quarter(row["quarter_end"], offset)
            ref = indexed.get(key)
            if not ref or (row[prefix+"revenue"], row[prefix+"profit"]) != (
                    ref["revenue"], ref["owner_profit"]):
                raise ValueError(f"Review {prefix}comparative for {key} before scoring.")


def experiment():
    pilot = run(CUTOFF)
    expanded = run(CUTOFF, (FILINGS, EXTENSION))
    original = {event_key(e): e for e in pilot["events"]}
    current = {event_key(e): e for e in expanded["events"]}
    if any(current.get(k) != v for k, v in original.items()):
        raise ValueError("A previously recorded forecast or result changed.")
    added = [r for r in expanded["filings"] if r not in pilot["filings"]]
    reconcile(expanded["filings"], added)
    forecasts = {(e["symbol"], e["target"]): e for e in current.values() if e["kind"] == "forecast"}
    scores = [e for e in current.values() if e["kind"] == "score"]
    extra = [e for e in scores if event_key(e) not in original]
    if {(e["symbol"], e["target"]) for e in extra} != {(r["symbol"], r["quarter_end"]) for r in added}:
        raise ValueError("An added filing does not match a new score.")
    return expanded, forecasts, scores, extra


def report():
    expanded, forecasts, scores, extra = experiment()
    lines = [
        "# FY26 · Does adapting the weights help?",
        "",
        "[Methods](../Docs/12-Dynamic-Weights-and-GARCH.md) · [Source register](../research/References.md) · "
        "[Original pilot](Adaptive-2026-04-24.md)",
        "",
        f"Replayed {len(expanded['filings'])} filings for INFY, TCS and HCLTECH through {CUTOFF} at 18:00 IST. "
        f"All original events match. Each of the {len(extra)} added statements agrees with both its prior "
        "quarter and year-ago comparison for revenue and owner profit.",
        "",
        "## Matched absolute errors",
        "",
        "Mean absolute error in percentage points (pp) of next-quarter owner margin. Lower is better. "
        "Each row compares the same company-quarters. The delta is adaptive minus equal, "
        "using the same three experts including persistence. A negative delta favours adaptation. "
        "The two seasonal columns replace persistence with the same quarter last year.",
        "",
        "| Sample | Scored | Four-quarter mean | Equal | Adaptive | Delta (pp) | Seasonal equal | Seasonal adaptive |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    extra_keys = {event_key(s) for s in extra}
    groups = [("Frozen pilot", [s for s in scores if event_key(s) not in extra_keys]),
              ("Added FY26", extra)]
    groups.extend((symbol, [s for s in scores if s["symbol"] == symbol])
                  for symbol in sorted(expanded["metrics"]))
    groups.append(("Expanded", scores))
    for name, subset in groups:
        m = metrics(subset)["mae"]
        lines.append(f"| {name} | {len(subset)} | {m['mean']:.4f} | {m['equal']:.4f} | "
                     f"{m['adaptive']:.4f} | {m['adaptive']-m['equal']:+.5f} | "
                     f"{m['equal_seasonal']:.4f} | {m['adaptive_seasonal']:.4f} |")
    lines += ["", "## Direction and size", "",
              "Direction uses the sign of the change from the latest known margin with no tolerance band. "
              "The dashboard uses a different target and a separate ledger.", "",
              "| Rule | Correct direction | Mean absolute error (pp) |",
              "| --- | ---: | ---: |"]
    for key, label in (("last", "Repeat latest"), ("mean", "Four-quarter mean"),
                       ("equal", "Equal with persistence"), ("adaptive", "Adaptive with persistence"),
                       ("equal_seasonal", "Equal with seasonal rule"),
                       ("adaptive_seasonal", "Adaptive with seasonal rule")):
        hits = 0
        for result in scores:
            f = forecasts[result["symbol"], result["target"]]["estimates"]
            hits += direction(f[key], f["last"]) == direction(result["actual"], f["last"])
        lines.append(f"| {label} | {hits}/{len(scores)} | {expanded['pooled']['mae'][key]:.4f} |")
    lines += ["", f"## {len(extra)} additional outcomes", "",
              "The first two June forecasts already existed in the original pilot. Later forecasts use only "
              "results eligible by their issue dates. Errors below are absolute.", "",
              "| Company | Issued | Target | Graded | Forecast | Actual | Adaptive error (pp) | Equal error (pp) |",
              "| --- | --- | --- | --- | ---: | ---: | ---: | ---: |"]
    for s in extra:
        f = forecasts[s["symbol"], s["target"]]
        lines.append(f"| {s['symbol']} | {f['date']} | {s['target']} | {s['date']} | "
                     f"{f['estimates']['adaptive']:.4f}% | {s['actual']:.4f}% | "
                     f"{s['absolute_error']:.4f} | {abs(s['errors']['equal']):.4f} |")
    lines += ["", "This is a retrospective development sample from three IT companies. "
              "No tuning was performed for the extension. No independent holdout or stock-return claim follows. "
              f"The {expanded['pooled']['pending']} pending cases have no effect on these averages.", "",
              "Regenerate from the repository root with `python3 -m stocksml.validation`. "
              "For the full event history use `python3 -m stocksml.learn --as-of 2026-04-24 "
              "--feed research/filings-fy26.csv --json`."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
