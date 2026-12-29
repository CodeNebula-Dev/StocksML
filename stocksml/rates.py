"""Offline learning-rate comparison. Never train on a target before it is graded."""

from decimal import Context, Decimal as D, localcontext

from .adaptive import INITIAL, RATE, blend, direction, update
from .validation import experiment

RATES = (D("0.25"), RATE, D("2"))
LABELS = ("Slow · 0.25", "Current · 1", "Fast · 2", "Adaptive mixture", "Four-quarter mean")


def replay(events):
    """One set of three experts per rate and an independent mixture per company."""
    states, pending, records = {}, {}, []
    for event in events:
        symbol, target = key = event["symbol"], event["target"]
        if event["kind"] == "skip":
            continue
        weights, mix = states.get(symbol, ([INITIAL] * len(RATES), INITIAL))
        if event["kind"] == "forecast":
            estimates = event["estimates"]
            inputs = tuple(estimates[k] for k in ("last", "mean", "persistence"))
            calls = tuple(blend(w, inputs) for w in weights)
            if calls[RATES.index(RATE)] != estimates["adaptive"]:
                raise ValueError("Current rate diverged from the frozen experiment.")
            row = dict(symbol=symbol, target=target, issued=event["date"],
                       inputs=inputs, mix=mix, predictions=(*calls, blend(mix, calls), inputs[1]))
            records.append(row)
            pending[key] = row
        elif event["kind"] == "score":
            row = pending.pop(key)
            actual = event["actual"]
            row.update(actual=actual, checked=event["date"])
            # Even a delayed grade must use the original predictions and today's weights.
            states[symbol] = (
                [update(w, row["inputs"], actual, rate=rate) for w, rate in zip(weights, RATES)],
                update(mix, row["predictions"][:len(RATES)], actual))
    return records


def measurements(records):
    rows = [r for r in records if "actual" in r]
    if not rows:
        return []
    stats = []
    for i, name in enumerate(LABELS):
        errors = [abs(r["predictions"][i] - r["actual"]) for r in rows]
        hits = sum(direction(r["predictions"][i], r["inputs"][0]) ==
                   direction(r["actual"], r["inputs"][0]) for r in rows)
        stats.append((name, sum(errors) / len(rows), hits))
    return stats


def report():
    expanded, _, _, extra = experiment()
    keys = {(s["symbol"], s["target"]) for s in extra}
    with localcontext(Context(prec=28)):
        records = replay(expanded["events"])
        additions = [r for r in records if (r["symbol"], r["target"]) in keys]
        all_stats, extra_stats = measurements(records), measurements(additions)
    lines = ["# Does changing the learning rate help?", "",
             "[Paper](../research/Manuscript.md) · [Original comparison](Validation-FY26.md)", "",
             "Offline experiment on next-quarter owner margin. Each company starts with equal weights. "
             "Three copies use different fixed learning rates. A fourth prediction averages their "
             "forecasts with weights that learn from each copy’s past errors. All updates use "
             "only eligible outcomes, with the same 2 pp cap and 10% recovery share.", "",
             "Mean absolute error (MAE) uses uncapped percentage points (pp). Lower is better. "
             "Direction compares the forecast and outcome with the latest reported margin. "
             "The additional cases are included in the full sample.", "",
             f"| Method | MAE · {expanded['pooled']['scored']} cases | Correct direction | "
             f"MAE · {len(keys)} added cases | Correct direction · added |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for (name, mae, hits), (_, added, extra_hits) in zip(all_stats, extra_stats):
        lines.append(f"| {name} | {mae:.5f} | {hits} | {added:.5f} | {extra_hits} |")
    lines += ["", "## How much influence did each rate have?", "",
              "Shares at the last issue date per company. The outstanding quarter contributes no error.", "",
              "| Company | Issued | Target | Slow | Current | Fast |", "| --- | --- | --- | ---: | ---: | ---: |"]
    for r in records:
        if "actual" not in r:
            shares = " | ".join(f"{w:.2%}" for w in r["mix"])
            lines.append(f"| {r['symbol']} | {r['issued']} | {r['target']} | {shares} |")
    lines += ["", "We chose these settings after seeing the earlier results. This is a sensitivity "
              "analysis on three IT issuers. It provides no independent test of future accuracy. "
              "The dashboard retains its existing rate. No news signals enter this replay.", "",
              "Reproduce with `python3 -m stocksml.rates`."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
