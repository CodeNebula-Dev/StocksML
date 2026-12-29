"""Matched, point-in-time comparisons for the three numerical quarterly forecasts."""

from datetime import date
from decimal import Decimal as D

from . import amounts, eps
from .data import shift_quarter
from .targets import METHODS

COMPANIES = ("INFY", "TCS", "HCLTECH")
STUDY = ((eps.EPS, "Diluted EPS", "₹ per share"),
         (amounts.REVENUE, "Revenue from operations", "₹ crore"),
         (amounts.PROFIT, "Net profit attributable to owners", "₹ crore"))


def study():
    statements = amounts.archives(date.max)
    runs = {}
    expected = tuple(shift_quarter("2024-03-31", i) for i in range(11))
    for symbol in COMPANIES:
        series = list(eps.read(eps.SEED, symbol, date.max))
        for spec, _, _ in STUDY:
            rows = series if spec == eps.EPS else amounts.observations(spec, symbol, statements)
            if [(r.period, r.eligible) for r in rows] != [(r.period, r.eligible) for r in series]:
                raise ValueError("The reporting or eligibility dates differ.")
            result = eps.replay(rows, spec)
            scored = tuple(p["target"] for p in reversed(result["history"])
                           if p["score"] and "after" in p["score"])
            if scored != expected:
                raise ValueError("The three-company comparison needs the same eleven target quarters.")
            runs[spec.name, symbol] = result
    return runs


def metrics(calls):
    scores = [p["score"]["absolute"] for p in calls if p["score"] and "absolute" in p["score"]]
    n = len(scores)
    means = {k: sum(D(s[k]) for s in scores)/n for k in METHODS}
    changes = [D(s["adaptive"]) - D(s["equal"]) for s in scores]
    return means, (sum(d < 0 for d in changes), changes.count(0), sum(d > 0 for d in changes))


def report():
    runs = study()
    lines = ["# Three-company quarterly forecast comparison", "",
             "[Mathematics and interpretation](../Docs/19-Quarterly-Forecasts.md) · "
             "[Study protocol](../research/Paper-Plan.md)", "",
             "Each company has 15 consolidated releases from March 2023 through September 2026. "
             "Four quarters initialise the rules. Eleven targets from March 2024 through September 2026 "
             "are scored for each company. The final, ungraded December 2026 estimate is excluded.", "",
             "Each cell is mean absolute error. Lower is better. W / T / L counts smaller, equal and larger "
             "adaptive misses versus equal weights before display rounding. The first forecast starts equal. "
             "Pooled rows give each of the 33 company-quarters one vote within a single target.", ""]
    for spec, name, unit in STUDY:
        lines.extend([f"## {name} · {unit}", "",
                      "| Company | Last | Year ago | Mean | Equal | Adaptive | Adaptive − equal | W / T / L |",
                      "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
        group = []
        for sym in (*COMPANIES, "Pooled"):
            calls = group if sym == "Pooled" else runs[spec.name, sym]["history"]
            if sym != "Pooled":
                group.extend(calls)
            m, counts = metrics(calls)
            best = min(m.values())
            values = [f"**{m[k]:.4f}**" if m[k] == best else f"{m[k]:.4f}" for k in METHODS]
            lines.append(f"| {sym} | " + " | ".join(values) +
                         f" | {m['adaptive']-m['equal']:+.4f} | " + " / ".join(map(str, counts)) + " |")
        scored = [p for p in group if p["score"]]
        above = sum(D(p["score"]["actual"]) > max(map(D, p["experts"])) for p in scored)
        below = sum(D(p["score"]["actual"]) < min(map(D, p["experts"])) for p in scored)
        lines.extend(["", f"Of {len(scored)} actuals, {above} exceeded the highest rule estimate and "
                      f"{below} fell below the lowest. Positive weights summing to one keep the forecast "
                      "inside that range.", "", "### Individual forecasts", "",
                      "| Company | Quarter end | Issued at study cutoff | Last | Year ago | Mean | Equal | Adaptive | Actual | Adaptive absolute error |",
                      "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
        for p in scored:
            s = p["score"]
            values = [*p["experts"], p["equal"], p["prediction"], s["actual"], s["absolute"]["adaptive"]]
            symbol = p["inputs"][0]["symbol"]
            lines.append(f"| {symbol} | [{p['target']}]({s['source']}) | {p['captured'][:10]} | "
                         + " | ".join(f"{D(x):.4f}" for x in values) + " |")
        lines.append("")
    lines.extend(["## Reproduction", "",
                  "Run `python3 -m stocksml.comparison` in the project directory. The replay uses temporary databases. "
                  "Quarter-end links identify the disclosed outcomes. The [input register](../research/References.md) "
                  "and the methods note explain the dates and units. Three related companies with overlapping windows "
                  "provide descriptive comparisons only."])
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
