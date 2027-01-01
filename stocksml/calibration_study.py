"""Compare the new range with the original and all matched forecast models."""

import argparse
from decimal import Decimal as D
from pathlib import Path

from . import quarterly_panel as panel, sectors, selection, selection_study
from .comparison import STUDY

LABELS = dict(selection.LABELS, equal="Equal", leading="Leader",
              original="Blend · original", adaptive="Blend · adaptive")


def measure(rows, method, scaled=False):
    """Calculate all quantities on exactly the same dates with both ranges."""
    observations = []
    for row in rows:
        score = row["score"]
        if not score.get("calibrated") or not score.get("interval"):
            continue
        if method in ("original", "adaptive"):
            error = score["absolute"]
            interval = score["calibrated" if method == "adaptive" else "interval"]
        else:
            error = score["errors"][method] if method in selection.LABELS else score[method]
            interval = selection.assess(row["benchmarks"][method], D(score["actual"]))
        scale = D(row["scale"]) if scaled else D(1)
        observations.append((row["symbol"], D(error)/scale, interval["hit"],
                             D(interval["width"])/scale, D(interval["score"])/scale))
    n = len(observations)
    if not n:
        return None
    symbols, errors, hits, widths, scores = zip(*observations)
    return dict(n=n, companies=len(set(symbols)), hits=sum(hits), coverage=D(sum(hits))/n,
                error=sum(errors)/n, width=sum(widths)/n, score=sum(scores)/n)


def _table(rows, scaled):
    matched = [r for r in rows if r["score"].get("calibrated") and r["score"]["interval"]]
    n = len(matched)
    switched = sum(r["interval"]["rank"] != r["calibration"]["interval"]["rank"] for r in matched)
    yield (f"{len(rows)} point predictions across {len({r['symbol'] for r in rows})} firms. "
           f"{n} matched ranges across {len({r['symbol'] for r in matched})} firms. "
           f"The adaptive rank changed for {switched} of those forecasts.")
    if not n:
        return
    yield ""
    yield "| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |"
    yield "| --- | ---: | ---: | ---: | ---: | ---: |"
    for method in [*rows[0]["estimates"], "equal", "leading", "original", "adaptive"]:
        result = measure(rows, method, scaled)
        yield (f"| {LABELS[method]} | {result['error']:,.4f} | {result['hits']} / {n} | "
               f"{result['coverage']:.1%} | {result['width']:,.4f} | {result['score']:,.4f} |")


def _reviewed():
    yield "## Reviewed first releases"
    yield ""
    yield ("Each experiment starts empty. Errors, widths and scores use the units in the headings. "
           "The earlier selection report includes all point forecasts. Here even point errors are "
           "restricted to matched range dates. The margin test is numerical and historical only.")
    for short in (False, True):
        for name, label, unit in sectors.TARGETS:
            if short and name == "margin":
                continue
            rows = selection_study.margin_trial() if name == "margin" else selection_study.archive()[name, short]
            yield ""
            yield f"### {label} · {unit} · " + ("one-filing simulation" if short else "full history")
            yield ""
            yield from _table(rows, False)


def _balance(rows):
    """Give every issuer one vote, regardless of the number of reporting dates."""
    matched = [r for r in rows if r["score"].get("calibrated") and r["score"]["interval"]]
    symbols = sorted({r["symbol"] for r in matched})
    results = []
    for symbol in symbols:
        cases = [r for r in matched if r["symbol"] == symbol]
        results.append([measure(cases, method, True) for method in ("original", "adaptive")])
    if not results:
        return "— | — | — | — | —"
    old, new = zip(*results)
    wins = sum(after["score"] < before["score"] for before, after in results)
    ties = sum(after["score"] == before["score"] for before, after in results)

    def average(group, field):
        return sum(row[field] for row in group)/len(group)

    return (f"{average(old,'coverage'):.1%} | {average(new,'coverage'):.1%} | "
            f"{average(old,'score'):.4f} | {average(new,'score'):.4f} | "
            f"{wins} / {ties} / {len(symbols)-wins-ties}")


def _wide(raw):
    groups, pools = panel.read(raw)
    runs, empty = {}, {}
    for spec, _, _ in STUDY:
        runs[spec.name] = panel.run(spec, groups, pools[spec.name])
        empty[spec.name] = panel.run(spec, groups, pools[spec.name], seeded=False)
    counts = {s: [sum(r["symbol"] == s for r in runs[spec.name][short] if r["score"].get("calibrated"))
                  for spec, _, _ in STUDY for short in (True, False)] for s in groups}
    short_n = sum(sum(c[::2]) for c in counts.values())
    full_n = sum(sum(c[1::2]) for c in counts.values())
    full_companies = sum(any(c[1::2]) for c in counts.values())
    yield "## Additional NSE companies · historical scenarios"
    yield ""
    yield (f"Source · [Archived roster and quarterly financials]({panel.SOURCE}) by avinashladdha, "
           "with NSE symbols and Yahoo Finance fields. From the 1 May 2026 list of 100, exclude 23 "
           f"financial or holding companies and all six reviewed firms. Of the {len(counts)} remaining, "
           f"**{sum(any(c) for c in counts.values())} have scored ranges**. Symbols recur across measures "
           "and history lengths. A missing quarter breaks the input sequence. "
           f"Of {short_n+full_n} matched cases, {short_n} used short histories and {full_n} used "
           f"four or more quarters across {full_companies} firms.")
    yield ""
    yield ("The snapshot lacks reliable release times, currency and first-release verification. Use "
           "quarter end plus 60 days, advanced to a weekday, as a timing scenario. All methods see the "
           "same clock. Exposure to restatements, corporate actions and selection by later membership "
           "limits interpretation. These figures have no role in live training.")
    yield ""
    yield ("Each error, width and interval score below is divided by that case’s larger of one or the "
           "absolute previous level before averaging. The results are unitless. Small denominators and "
           "large shocks can dominate. Income to common shareholders is a proxy for owner profit. "
           "Only earlier eligible reviewed grades initialise the selector. The wide panel then learns "
           "from its own earlier quarters. The two-model path uses one to three levels. Full needs four "
           "consecutive inputs and an actual next result.")
    cases = {key: trials[True] + trials[False] for key, trials in runs.items()}
    yield ""
    yield "### All eligible histories by measure"
    yield ""
    yield ("Count each forecast once. The final row pools hits only. It weights measures by their "
           "number of forecasts and does not represent independent observations.")
    yield ""
    yield "| Measure | Firms | Ranges | Original hits | Adaptive hits | Original coverage | Adaptive coverage |"
    yield "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"
    for name, rows in [*cases.items(), ("All", [r for batch in cases.values() for r in batch])]:
        old, new = (measure(rows, method, True) for method in ("original", "adaptive"))
        yield (f"| {panel.FIELDS.get(name, 'All')} | {new['companies']} | {new['n']} | {old['hits']} | "
               f"{new['hits']} | {old['coverage']:.1%} | {new['coverage']:.1%} |")
    for short in (True, False):
        for spec, _, _ in STUDY:
            yield ""
            yield f"### {panel.FIELDS[spec.name]} · " + ("short history" if short else "full history")
            yield ""
            yield from _table(runs[spec.name][short], True)
    yield ""
    yield "### Equal weight per company"
    yield ""
    yield ("First average within each company, then average the company results. W / T / L counts "
           "companies with lower, equal or higher scaled interval scores under adaptive calibration.")
    yield ""
    yield "| Measure | Inputs | Original coverage | Adaptive coverage | Original score | Adaptive score | W / T / L |"
    yield "| --- | --- | ---: | ---: | ---: | ---: | --- |"
    for spec, _, _ in STUDY:
        for short, rows in runs[spec.name].items():
            yield f"| {panel.FIELDS[spec.name]} | {'1–3' if short else '4+'} | {_balance(rows)} |"
    yield ""
    yield "### Outcomes by target quarter"
    yield ""
    yield ("Each cell gives original hits / adaptive hits / ranges, combining both history lengths. "
           "Many companies report in the same quarter, so these are only seven distinct time periods.")
    yield ""
    yield "| Quarter | Diluted EPS | Operating revenue | Common shareholder income |"
    yield "| --- | ---: | ---: | ---: |"
    for target in sorted({row["target"] for rows in cases.values() for row in rows}):
        cells = []
        for spec, _, _ in STUDY:
            rows = [r["score"] for r in cases[spec.name] if r["target"] == target and r["score"].get("calibrated")]
            cells.append(f"{sum(r['interval']['hit'] for r in rows)} / "
                         f"{sum(r['calibrated']['hit'] for r in rows)} / {len(rows)}")
        yield f"| {target} | " + " | ".join(cells) + " |"
    yield ""
    yield "### Sensitivity to the historical starting data"
    yield ""
    yield ("Remove the six-company selection history and rerun from an empty selector. Shared can still "
           "use earlier peer changes. The remaining dates differ from the main study because nine errors "
           "are required. Compare original and adaptive within each row only.")
    yield ""
    yield "| Measure | Inputs | Firms | Matched | Original coverage | Adaptive coverage | Original score | Adaptive score |"
    yield "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"
    for spec, _, _ in STUDY:
        for short, rows in empty[spec.name].items():
            old, new = (measure(rows, method, True) for method in ("original", "adaptive"))
            start = f"| {panel.FIELDS[spec.name]} | {'1–3' if short else '4+'} |"
            if new:
                yield (f"{start} {new['companies']} | {new['n']} | {old['coverage']:.1%} | "
                       f"{new['coverage']:.1%} | {old['score']:.4f} | {new['score']:.4f} |")
            else:
                yield f"{start} 0 | 0 | — | — | — | — |"
    yield ""
    yield "### Audit by NSE symbol"
    yield ""
    yield "Counts of graded, paired prediction ranges in the initialised study. A zero means no eligible pairs."
    yield ""
    yield "| Symbol | EPS 1–3 | EPS 4+ | Revenue 1–3 | Revenue 4+ | Income 1–3 | Income 4+ |"
    yield "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"
    for symbol, numbers in sorted(counts.items()):
        yield f"| {symbol} | " + " | ".join(map(str, numbers)) + " |"
    yield ""
    yield f"Archive SHA-256 · `{panel.DIGEST}`"
    yield ""
    yield ("Run `python3 -m stocksml.calibration_study --download` for both studies or replace "
           "`--download` with `--file PATH` for the same pinned ZIP offline.")


def report(raw=None):
    lines = ["# Adaptive range calibration · matched results", "",
             "[Mathematics and examples](../Docs/26-Adaptive-Calibration.md) · "
             "[Original forecasts](Adaptive-Selection.md)", "",
             "All ranges target 80% coverage. Original and adaptive use the identical blend estimate. "
             "The adaptive rule changes only the residual rank. Lower interval scores reward smaller "
             "widths and penalise misses by ten times their distance outside the range. Counts refer "
             "to company-quarters. They are correlated across measures and companies.", "",
             "Run `python3 -m stocksml.calibration_study` for the reviewed study offline.", "",
             *_reviewed()]
    if raw is not None:
        lines += ["", *_wide(raw)]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--download", action="store_true", help="Include the pinned public archive.")
    source.add_argument("--file", type=Path, help="Offline copy of the pinned ZIP.")
    args = parser.parse_args()
    try:
        raw = args.file.read_bytes() if args.file else panel.download() if args.download else None
        print(report(raw))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
