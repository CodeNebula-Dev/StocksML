"""Dated model selection and interval comparisons on the reviewed register only."""

from decimal import Decimal as D
from functools import lru_cache

from . import sectors, selection, transfer_live, transfer_study
from .comparison import STUDY
from .data import shift_quarter


def replay(rows, pool, name, short=False):
    """Freeze each decision before admitting its outcome to the dated feedback pool."""
    scores = []
    for row in sorted(rows, key=lambda p: (p["issue"], p["symbol"])):
        symbol, target = row["symbol"], row["target"]
        base = shift_quarter(target, -1)
        origin = pool[symbol][base]
        if short:
            models = dict(last=row["last"], shared=row["shared_prediction"])
        else:
            models = {k: row[k] for k in ("last", "fixed", "variable", "combined")}
            if name != "margin":
                models["shared"] = row["shared"]
            if name == "revenue":
                models["drift"] = row["drift"]
        recent = None
        if name != "margin":
            recent = [row["last"]] if short else selection.recent_values(pool[symbol], base, row["issue"])
        call = selection.issue(name, symbol, base, origin, models, scores, row["issue"], recent=recent)
        fact = pool[symbol][target]
        if (fact["eligible"] != row["grade"] or origin["eligible"] != row["issue"]
                or (name != "margin" and (D(fact["value"]) != row["actual"] or D(origin["value"]) != row["last"]))):
            raise ValueError("Unmatched selector inputs or dates.")
        result = dict(fact, target=target, actual=row["actual"])
        score = dict(selection.settle(call, result), archive=True)
        scores.append(score)
        yield dict(call, score=score)


@lru_cache(maxsize=1)
def archive():
    """Historical seeds stay separate from the prospective SQLite ledger."""
    groups = {}
    pairs = transfer_study.walk_forward()
    for spec, _, _ in STUDY:
        pool = transfer_live.archive(spec, sectors.CUTOFF)
        full = [p for p in pairs if p["name"] == spec.name]
        short, _ = transfer_study.held_out(pool, sectors.SECTORS, revenue=spec.name == "revenue")
        groups[spec.name, False] = tuple(replay(full, pool, spec.name))
        groups[spec.name, True] = tuple(replay(short, pool, spec.name, short=True))
    return groups


def margin_trial():
    # Owner margin shares the first-release dates and issuer checks of owner profit.
    pool = transfer_live.archive(STUDY[2][0], sectors.CUTOFF)
    return tuple(replay([r for r in sectors.sample() if r["name"] == "margin"], pool, "margin"))


def _points(rows, baseline):
    models = list(rows[0]["estimates"])
    header = ["Company", "n", *[selection.LABELS[k] for k in models], "Equal", "Leader", "Blend", "W / T / L"]
    yield "| " + " | ".join(header) + " |"
    yield "| --- |" + " ---: |" * (len(header)-1)
    for symbol in [*sectors.SECTORS, "All"]:
        scores = [r["score"] for r in rows if symbol in ("All", r["symbol"])]
        n = len(scores)
        errors = [sum(s["errors"][k] for s in scores)/n for k in models]
        errors += [sum(s[k] for s in scores)/n for k in ("equal", "leading", "absolute")]
        diffs = [s["absolute"]-s["errors"][baseline] for s in scores]
        tally = f"{sum(d < 0 for d in diffs)} / {diffs.count(0)} / {sum(d > 0 for d in diffs)}"
        yield f"| {symbol} | {n} | " + " | ".join(f"{v:,.4f}" for v in errors) + f" | {tally} |"


def _bands(rows):
    usable = [r for r in rows if r["interval"]]
    n = len(usable)
    yield f"Identical interval dates for all methods. {len(rows)-n} forecasts lacked nine earlier errors."
    yield ""
    yield "| Method | Inside / issued | Coverage | Mean width | Mean interval score |"
    yield "| --- | ---: | ---: | ---: | ---: |"
    labels = dict(selection.LABELS, equal="Equal", leading="Leader", selector="Blend")
    for key in [*rows[0]["estimates"], "equal", "leading", "selector"]:
        bands = [r["score"]["interval"] if key == "selector" else
                 selection.assess(r["benchmarks"][key], r["score"]["actual"]) for r in usable]
        hits = sum(b["hit"] for b in bands)
        width = sum(b["width"] for b in bands)/n
        score = sum(b["score"] for b in bands)/n
        yield (f"| {labels[key]} | {hits} / {n} | {hits/n:.1%} | "
               f"{width:,.4f} | {score:,.4f} |")


def report():
    lines = ["# Adaptive selection and prediction ranges", "",
             "[Algorithm and worked example](../Docs/25-Adaptive-Selection-and-Uncertainty.md) · "
             "[Shared model comparison](Shared-Forecasts.md)", "",
             "Run `python3 -m stocksml.selection_study` offline. Six companies, first releases through "
             f"{sectors.END}, register cutoff {sectors.CUTOFF}. Each trial starts empty. Outcomes count "
             "only once eligible on the forecast date. The archive contains no private tracker results.", "",
             "Point columns show mean absolute error. Equal averages the listed models. Leader uses the "
             "lowest past penalty, averaging ties. Blend uses all learned weights. W / T / L counts smaller, "
             "equal and larger misses for Blend against the named reference. The All row gives every "
             "forecast equal weight. A large issuer can dominate rupee errors.", "",
             "Ranges target 80%. The interval score adds ten times the distance missed to the width. "
             "Lower error and interval score are better. Compare within a measure. Dates and issuers overlap "
             "across experiments, so counts cannot be added as independent evidence.", ""]
    for short in (False, True):
        if short:
            lines += ["## Simulated one-filing starts", "",
                      "Reference for W / T / L is Shared. Each new case retains only one level. We withhold "
                      "the issuer’s own selection scores and use previous errors at other companies. "
                      "The issuer may have contributed peer information to those companies. Four early pairs "
                      "per measure have no peer changes. This experiment reuses many full-history outcomes.", ""]
        else:
            lines += ["## Four or more consecutive quarters", "",
                      "Reference for W / T / L is Fixed rate. Trend and seasonality is the Patterns trial. "
                      "Revenue trend extrapolates the mean of the last three changes. The owner-margin "
                      "experiment is historical only and compares numerical margins without news.", ""]
        for name, label, unit in sectors.TARGETS:
            if name == "margin" and short:
                continue
            rows = margin_trial() if name == "margin" else archive()[name, short]
            means = {k: sum(r["weights"][k] for r in rows)/len(rows) for k in rows[0]["weights"]}
            influence = " · ".join(f"{selection.LABELS[k]} {v:.2%}" for k, v in
                                   sorted(means.items(), key=lambda p: -p[1]))
            lines += [f"### {label} · {unit}", "", f"Mean influence at issue · {influence}", "",
                      *_points(rows, "shared" if short else "fixed"),
                      "", *_bands(rows), ""]
    return "\n".join(lines).rstrip()


if __name__ == "__main__":
    print(report())
