"""Walk-forward comparison of fixed and learned rates, with no personal ledger access."""

from decimal import Decimal as D

from . import comparison, speed
from .adaptive import CAP, RATE, SHARE, INITIAL
from .validation import experiment


def level_pairs(runs=None):
    if runs is None:
        runs = comparison.study()
    for (name, symbol), run in runs.items():
        for call in reversed(run["history"]):
            score = call["score"]
            if not score or "speed" not in score:
                continue
            trial = call["speed"]
            yield dict(name=name, symbol=symbol, target=call["target"], issue=call["captured"][:10],
                       grade=score["eligible"], fixed=D(call["prediction"]), variable=D(trial["prediction"]),
                       actual=D(score["actual"]), before=D(trial["rate"]), after=D(score["speed"]["rate"]),
                       last=D(call["experts"][0]), equal=D(call["equal"]), patterns=call.get("patterns"))


def margin_pairs(events=None):
    """Replay the archived continuous margin model, which never saw news votes."""
    if events is None:
        events = experiment()[0]["events"]
    states, pending = {}, {}
    for event in events:
        symbol, target = key = event["symbol"], event["target"]
        if event["kind"] == "forecast":
            values = event["estimates"]
            inputs = tuple(values[k] for k in ("last", "mean", "persistence"))
            trial = speed.issue(inputs, INITIAL, RATE, states.get(symbol))
            pending[key] = event["date"], values, inputs, trial
        elif event["kind"] == "score":
            issue, values, inputs, trial = pending.pop(key)
            actual = event["actual"]
            losses = [min(D(1), abs(x-actual)/CAP) for x in inputs]
            state = speed.settle(trial, actual, CAP, losses, SHARE, current=states.get(symbol))
            states[symbol] = state
            yield dict(name="margin", symbol=symbol, target=target, issue=issue, grade=event["date"],
                       fixed=values["adaptive"], variable=trial["prediction"], actual=actual,
                       last=values["last"], equal=values["equal"],
                       before=trial["rate"], after=state["rate"])


def metrics(pairs):
    n = len(pairs)
    errors = [(abs(p["fixed"]-p["actual"]), abs(p["variable"]-p["actual"])) for p in pairs]
    diffs = [v-f for f, v in errors]
    return dict(n=n, fixed=sum(f for f, _ in errors)/n, variable=sum(v for _, v in errors)/n,
                delta=sum(diffs)/n, wins=sum(x < 0 for x in diffs), ties=diffs.count(0),
                losses=sum(x > 0 for x in diffs))


def report():
    pairs = [*level_pairs(), *margin_pairs()]
    sections = [(spec.name, label, unit, spec.rate) for spec, label, unit in comparison.STUDY]
    sections.append(("margin", "Historical owner margin", "percentage points", RATE))
    lines = ["# Can changing the learning rate reduce the next error?", "",
             "[Derivation and worked example](../Docs/21-Adaptive-Learning-Rates.md) · "
             "[Quarterly disclosures](Quarterly-Comparison.md) · [Margin experiment](Validation-FY26.md)", "",
             "Both methods update expert weights. Only the second changes its learning rate. "
             "MAE means average absolute error in the section’s unit. A negative difference favours the learned rate. "
             "Wins, ties and losses compare the two unrounded misses. The first two predictions start identically.", "",
             "Each company starts afresh. The three level tests cover March 2024 through September 2026. "
             "The continuous margin test ends in March 2026. These related outcomes share issuers and dates. "
             "The live direction model has no historical news votes in this study.", ""]
    for name, label, unit, initial in sections:
        group = [p for p in pairs if p["name"] == name]
        lines.extend([f"## {label} · {unit}", "",
                      f"| Company | Pairs | Fixed η = {initial} MAE | Variable η MAE | Difference | W / T / L | Next η |",
                      "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
        for symbol in (*comparison.COMPANIES, "Pooled"):
            subset = [p for p in group if symbol in ("Pooled", p["symbol"])]
            m = metrics(subset)
            rate = "—" if symbol == "Pooled" else f"{subset[-1]['after']:.6f}"
            lines.append(f"| {symbol} | {m['n']} | {m['fixed']:.6f} | {m['variable']:.6f} | "
                         f"{m['delta']:+.6f} | {m['wins']} / {m['ties']} / {m['losses']} | {rate} |")
        lines.extend(["", "### Forecasts in release order within each company", "",
                      "| Company | Target | Issued | Graded | Fixed | Variable | Actual | η at issue | η after grade |",
                      "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"])
        for p in sorted(group, key=lambda r: (r["symbol"], r["target"])):
            lines.append(f"| {p['symbol']} | {p['target']} | {p['issue']} | {p['grade']} | " +
                         " | ".join(f"{p[k]:.6f}" for k in ("fixed", "variable", "actual", "before", "after")) +
                         " |")
        lines.append("")
    lines.extend(["Reproduce offline with `python3 -m stocksml.speed_study`. "
                  "Pending forecasts are excluded. These development comparisons establish neither a "
                  "general advantage nor the performance of the prospective direction model."])
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
