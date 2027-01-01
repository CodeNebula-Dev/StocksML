"""Compare the recent-change trial against the same frozen quarterly forecasts."""

import argparse
from decimal import Decimal as D
from pathlib import Path

from . import quarterly_panel as panel, selection, selection_study
from .comparison import STUDY


def comparison(rows, scaled=False):
    """The denominator for evaluation is identical for every method on a given case."""
    methods = ["last", "fixed", "shared", "equal", "blend", "trial"]
    errors = {key: [] for key in methods}
    intervals = {key: [] for key in ("original", "adaptive", "trial")}
    changed = 0
    for row in rows:
        score = row["score"]
        trial = score["regime"]
        scale = D(row["scale"]) if scaled else D(1)
        for key in ("last", "fixed", "shared"):
            if key in score["errors"]:
                errors[key].append(D(score["errors"][key])/scale)
        errors["equal"].append(D(score["equal"])/scale)
        errors["blend"].append(D(score["absolute"])/scale)
        errors["trial"].append(D(trial["absolute"])/scale)
        changed += row["regime"]["prediction"] != row["prediction"]
        if score.get("calibrated") and score["interval"] and trial["interval"]:
            for key, band in (("original", score["interval"]), ("adaptive", score["calibrated"]),
                              ("trial", trial["interval"])):
                intervals[key].append((band["hit"], D(band["width"])/scale, D(band["score"])/scale))
    n = len(rows)
    losses = [a-b for a, b in zip(errors["trial"], errors["blend"])]
    stats = {}
    for key, bands in intervals.items():
        if bands:
            hits, widths, costs = zip(*bands)
            stats[key] = dict(n=len(bands), hits=sum(hits), width=sum(widths)/len(bands),
                              score=sum(costs)/len(bands))
    return dict(n=n, changed=changed, wins=sum(x < 0 for x in losses), ties=losses.count(0),
                losses=sum(x > 0 for x in losses),
                mae={k: sum(v)/n for k, v in errors.items() if v and len(v) == n}, intervals=stats)


def _tables(groups, scaled):
    yield "| Measure | Firms | Cases | Changed | Last | Fixed | Shared | Equal | Blend | Trial | Better / equal / worse |"
    yield "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
    summary = {}
    for name, rows in groups.items():
        stats = comparison(rows, scaled)
        summary[name] = stats
        errors = stats["mae"]
        methods = ("last", "fixed", "shared", "equal", "blend", "trial")
        values = " | ".join(f"{errors[k]:,.4f}" if k in errors else "—" for k in methods)
        yield (f"| {name} | {len({r['symbol'] for r in rows})} | {stats['n']} | {stats['changed']} | {values} | "
               f"{stats['wins']} / {stats['ties']} / {stats['losses']} |")
    yield ""
    yield "| Measure | Range | Inside / matched | Coverage | Mean width | Interval score |"
    yield "| --- | --- | ---: | ---: | ---: | ---: |"
    for name, stats in summary.items():
        for key, band in stats["intervals"].items():
            yield (f"| {name} | {key.title()} | {band['hits']} / {band['n']} | "
                   f"{band['hits']/band['n']:.1%} | {band['width']:,.4f} | {band['score']:,.4f} |")
    yield ""
    yield "Across all matched ranges, " + ", ".join(
        f"{key.title()} covered {sum(s['intervals'][key]['hits'] for s in summary.values())} of "
        f"{sum(s['intervals'][key]['n'] for s in summary.values())}"
        for key in ("original", "adaptive", "trial")) + ". Each case counts once."
    yield ""
    yield "| Measure | Latest change | Cases | Changed | Blend error | Trial error |"
    yield "| --- | --- | ---: | ---: | ---: | ---: |"
    for name, rows in groups.items():
        for code, label in selection.CONDITIONS.items():
            subset = [row for row in rows if row["regime"]["state"] == code]
            if subset:
                s = comparison(subset, scaled)
                yield (f"| {name} | {label} | {s['n']} | {s['changed']} | "
                       f"{s['mae']['blend']:,.4f} | {s['mae']['trial']:,.4f} |")


def report(raw=None):
    groups = {f"{label} · {unit}": selection_study.archive()[spec.name, False]
              for spec, label, unit in STUDY}
    lines = ["# Do similar recent changes help?", "",
             "[Method and examples](../Docs/27-Forecast-Comparisons-and-Regimes.md) · "
             "[Earlier interval comparison](Adaptive-Calibration.md)", "",
             "Each point column gives mean absolute error. Changed counts forecasts that differ from "
             "the ordinary adaptive blend before rounding. The last column compares the trial's errors "
             "with that blend. Smaller errors and interval scores are better.", "",
             "Last repeats the latest result. Fixed uses three company rules. Shared uses typical "
             "changes. Equal gives each available method the same weight. Blend learns weights from "
             "earlier errors. Trial also considers the most recent change.", "",
             "Original and Adaptive use the same blend estimate. Trial changes both the weights and "
             "the error scale. All target 80% coverage. Range tables require all three ranges and "
             "a comparable outcome. Point tables also include forecasts from the warm-up period.", "",
             "## Six reviewed companies · four or more prior levels", "",
             "Use the stated units for errors, widths and interval scores. The one-filing simulation "
             "cannot identify a change and retains the ordinary weights.", "",
             *_tables(groups, False), "",
             "Run `python3 -m stocksml.regime_study` to reproduce this section offline."]
    if raw is not None:
        sectors, series = panel.read(raw)
        extended, full = {}, set()
        for spec, _, _ in STUDY:
            runs = panel.run(spec, sectors, series[spec.name])
            full.update(r["symbol"] for r in runs[False])
            for short in (True, False):
                label = panel.FIELDS[spec.name] + (" · 1–3" if short else " · 4+")
                extended[label] = runs[short]
        cases = [r for rows in extended.values() for r in rows]
        companies = len({r["symbol"] for r in cases})
        quarters = len({r["target"] for r in cases})
        lines += ["", "## Additional NSE companies · historical scenarios", "",
                  f"Use the [same public snapshot]({panel.SOURCE}) and "
                  "[timing assumptions](Adaptive-Calibration.md) as the calibration study. "
                  f"The {companies} companies contribute {len(cases)} cases across {quarters} quarters. "
                  f"Only {len(full)} firms have at "
                  "least one full-model comparison. The snapshot has approximate availability dates, "
                  "unverified revisions and a proxy for owner profit. It stays outside live learning.", "",
                  "Divide each method's error, width and interval score by the same original scale "
                  "before averaging. These values are unitless. A dash marks unavailable fixed-rate "
                  "forecasts. The short-history path includes unchanged cases with a single input.", "",
                  *_tables(extended, True), "",
                  "Run `python3 -m stocksml.regime_study --download` or pass `--file PATH` for "
                  f"the existing ZIP with SHA-256 `{panel.DIGEST}`."]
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
