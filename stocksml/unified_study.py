"""Walk-forward comparisons for the single quarterly forecast, including its own range."""

import argparse
from decimal import Decimal as D
from pathlib import Path

from . import quarterly_panel as panel, selection, selection_study
from .comparison import STUDY


def compare(rows, scaled=False):
    """Pair every point with the same outcome and every range with the same issued subset."""
    models = rows[0]["estimates"].keys()
    errors = {k: [] for k in [*models, "equal", "leading", "blend", "change", "unified"]}
    ranges = {k: [] for k in ("Original", "Adaptive", "Recent change", "Unified")}
    for row in rows:
        score = row["score"]
        final = score["unified"]
        if score["errors"].keys() != models or final["version"] != selection.UNIFIED:
            raise ValueError("Inconsistent model set or unified version.")
        scale = D(row["scale"]) if scaled else D(1)
        losses = dict(score["errors"], equal=score["equal"], leading=score["leading"],
                      blend=score["absolute"], change=score["regime"]["absolute"], unified=final["absolute"])
        for k, loss in losses.items():
            errors[k].append(D(loss)/scale)
        bands = (score["interval"], score.get("calibrated"), score["regime"]["interval"], final["interval"])
        if all(bands):
            for key, band in zip(ranges, bands):
                ranges[key].append((band["hit"], D(band["width"])/scale, D(band["score"])/scale))
    points, intervals = {}, {}
    for k, values in errors.items():
        diffs = [x-y for x, y in zip(errors["unified"], values)]
        points[k] = dict(mae=sum(values)/len(rows), wins=sum(d < 0 for d in diffs),
                         ties=diffs.count(0), losses=sum(d > 0 for d in diffs))
    for k, values in ranges.items():
        if values:
            hits, widths, scores = zip(*values)
            intervals[k] = dict(n=len(values), hits=sum(hits), width=sum(widths)/len(values),
                                score=sum(scores)/len(values))
    return points, intervals


def _tables(label, rows, scaled):
    points, ranges = compare(rows, scaled)
    names = dict(selection.LABELS, equal="Equal", leading="Leader", blend="Adaptive blend",
                 change="Recent change", unified="Unified")
    yield f"### {label} · {len(rows)} cases · {len({r['symbol'] for r in rows})} firms"
    yield ""
    yield "| Point method | Mean absolute error | Unified better / tied / worse |"
    yield "| --- | ---: | ---: |"
    for k in names:
        if k not in points:
            continue
        p = points[k]
        tally = "—" if k == "unified" else f"{p['wins']} / {p['ties']} / {p['losses']}"
        yield f"| {names[k]} | {p['mae']:,.5f} | {tally} |"
    yield ""
    yield "| Range | Inside / matched | Coverage | Mean width | Mean interval score |"
    yield "| --- | ---: | ---: | ---: | ---: |"
    for k, r in ranges.items():
        yield (f"| {k} | {r['hits']} / {r['n']} | {r['hits']/r['n']:.1%} | "
               f"{r['width']:,.5f} | {r['score']:,.5f} |")
    yield ""


def _coverage(rows):
    """Pool binary outcomes without combining monetary units or averaging percentages."""
    bands = []
    for row in rows:
        score = row["score"]
        pair = [score["interval"], score.get("calibrated"), score["regime"]["interval"],
                score["unified"]["interval"]]
        if all(pair):
            bands.append(pair)
    if not bands:
        return "No matched ranges."
    labels = ("Original", "Adaptive", "Recent change", "Unified")
    parts = []
    for key, group in zip(labels, zip(*bands)):
        hits = sum(item["hit"] for item in group)
        parts.append(f"{key} {hits}/{len(group)} ({hits/len(group):.1%})")
    return "Pooled range coverage · " + " · ".join(parts) + "."


def report(raw=None):
    lines = ["# Unified quarterly forecast · matched comparisons", "",
             "[Algorithm, examples and interpretation](../Docs/28-Unified-Forecast.md) · "
             "[Previous trial](Regime-Comparison.md)", "",
             "Each forecast uses only previously eligible outcomes. A case is one company, target quarter "
             "and measure. The last point column compares Unified with the method on that row before rounding. "
             "Equal averages all available methods. Leader chooses the lowest past penalty and averages ties.", "",
             "All ranges target 80%. Original and Adaptive surround the previous blend. "
             "Width and interval score use only cases with all four ranges. The score adds ten times "
             "the distance outside the range to its width. Smaller errors and scores are better.", ""]
    for short in (False, True):
        title = "one-filing simulation" if short else "four or more prior quarters"
        lines.extend([f"## Six reviewed companies · {title}", "",
                      "Use the stated units for errors, widths and scores. The two experiments share "
                      "issuers and periods. Keep the results separate.", ""])
        reviewed = selection_study.archive()
        lines.extend([_coverage([r for spec, _, _ in STUDY for r in reviewed[spec.name, short]]), ""])
        for spec, label, unit in STUDY:
            lines.extend(_tables(f"{label} · {unit}", reviewed[spec.name, short], False))
    lines.append("Run `python3 -m stocksml.unified_study` offline to reproduce the reviewed experiments.")
    if raw is not None:
        groups, panels = panel.read(raw)
        tables, cases, full = [], [], set()
        for spec, _, _ in STUDY:
            runs = panel.run(spec, groups, panels[spec.name])
            full.update(r["symbol"] for r in runs[False])
            for short in (True, False):
                label = panel.FIELDS[spec.name] + (" · 1–3 prior" if short else " · 4+ prior")
                tables.extend(_tables(label, runs[short], True))
                cases.extend(runs[short])
        complete = sum("fixed" in row["estimates"] for row in cases)
        lines.extend(["", "## Additional NSE companies · separate historical simulation", "",
                      f"The [pinned archive]({panel.SOURCE}) contributes {len(cases)} cases across "
                      f"{len({r['symbol'] for r in cases})} firms. {len(full)} firms provide {complete} full cases. "
                      "The rest have one to three prior levels. The simulated 60-day release lag, possible "
                      "revisions and common shareholder income proxy limit interpretation. No external "
                      "simulated outcomes enter live learning.", "",
                      "The following errors, widths and scores are unitless. Each uses the same divisor "
                      "across methods, the larger of one and the magnitude of the latest level. "
                      "Near-zero levels can make scaled errors large. Each case counts once.", "",
                      _coverage(cases), "", *tables,
                      "Run `python3 -m stocksml.unified_study --download` or use `--file PATH` with "
                      f"the pinned ZIP. SHA-256 `{panel.DIGEST}`."])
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
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
