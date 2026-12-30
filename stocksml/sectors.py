"""Two historical windows for comparing learning-rate policies across companies."""

from datetime import date
from decimal import Decimal as D
from functools import lru_cache

from . import adaptive, amounts, eps, events, patterns
from .comparison import STUDY
from .data import margin, shift_quarter
from .speed_study import level_pairs, margin_pairs, metrics

SECTORS = {"INFY": "IT services", "TCS": "IT services", "HCLTECH": "IT services",
           "RELIANCE": "Diversified", "SUNPHARMA": "Pharmaceuticals", "TATACONSUM": "Consumer goods"}
START = "2024-12-31"
END = "2026-09-30"
CUTOFF = date(2026, 11, 30)
TARGETS = [(spec.name, name, unit) for spec, name, unit in STUDY] + [
    ("margin", "Owner margin", "percentage points")]


def _margin_trials(pairs, disclosures):
    """Replay the numerical margin challenger at the archived forecast dates."""
    lookup = {(r["symbol"], r["quarter_end"]): r for r in disclosures}
    states = {}
    for pair in pairs:
        symbol, target = pair["symbol"], pair["target"]
        previous = states.get(symbol)
        if previous and previous["grade"] > pair["issue"]:
            raise ValueError("The preceding margin result is still unknown.")
        history = []
        for lag in range(1, patterns.WINDOW + 1):
            row = lookup.get((symbol, shift_quarter(target, -lag)))
            if not row or row["eligible_on"] > pair["issue"]:
                break
            history.append(margin(row))
        if not history or history[0] != pair["last"]:
            raise ValueError("Margin windows disagree.")
        call = patterns.issue(history[::-1], adaptive.CAP, adaptive.RATE, adaptive.SHARE,
                              previous["score"] if previous else None)
        states[symbol] = dict(grade=pair["grade"], score=patterns.settle(call, pair["actual"]))
        yield dict(pair, patterns=call)


def sample(common=False):
    """Freeze a first-release panel, resetting *all* weights at the chosen start."""
    runs, disclosures, expected = {}, [], set()
    for symbol in SECTORS:
        start = START if common or symbol in ("TATACONSUM", "RELIANCE") else "2023-03-31"
        periods = [shift_quarter(start, i) for i in range(8 if start == START else 15)]
        rows = [r for r in amounts.archives(CUTOFF, symbol=symbol) if start <= r["quarter_end"] <= END]
        earnings = [r for r in eps.read(eps.SEED, symbol, CUTOFF) if start <= r.period <= END]
        if ([r["quarter_end"] for r in rows] != periods or [r.period for r in earnings] != periods
                or [r["eligible_on"] for r in rows] != [r.eligible for r in earnings]
                or len({r.basis for r in earnings}) != 1
                or any(r.basis.split("/")[0] != amounts.ISSUERS[symbol] for r in earnings)):
            raise ValueError(f"Check quarterly coverage, share units and first release dates for {symbol}.")
        disclosures.extend(rows)
        expected.update((symbol, name, period) for name, _, _ in TARGETS for period in periods[4:])
        for spec, _, _ in STUDY:
            inputs = earnings if spec == eps.EPS else amounts.observations(spec, symbol, rows)
            runs[spec.name, symbol] = eps.replay(inputs, spec)
    margins = margin_pairs(adaptive.replay(disclosures))
    pairs = [*level_pairs(runs), *_margin_trials(margins, disclosures)]
    if (len(pairs) != len(expected) or {(p["symbol"], p["name"], p["target"]) for p in pairs} != expected
            or any(not p["issue"] < p["target"] < p["grade"] <= CUTOFF.isoformat() for p in pairs)):
        raise ValueError("Unmatched or mistimed quarterly forecast.")
    for p in pairs:
        call = p["patterns"]
        last, trend, seasonal = call["votes"]
        year = D(call["year_ago"])
        if D(last) != p["last"]:
            raise ValueError("Different starting values in a matched comparison.")
        p.update(year=year, drift=p["last"] + (p["last"] - year)/3, trend=D(trend),
                 seasonal=None if seasonal is None else D(seasonal), combined=D(call["trial"]["prediction"]))
    return pairs


def mean_error(group, method):
    return sum(abs(p[method] - p["actual"]) for p in group) / len(group)


@lru_cache(maxsize=1)
def dashboard_results():
    """Compute the independent historical comparison once per dashboard session."""
    pairs = sample()
    output = {}
    for symbol, sector in SECTORS.items():
        rows = []
        for name, label, unit in TARGETS:
            subset = [p for p in pairs if p["symbol"] == symbol and p["name"] == name]
            rows.append(dict(label=label, unit=unit, last=mean_error(subset, "last"),
                             drift=mean_error(subset, "drift"), combined=mean_error(subset, "combined"),
                             trend=mean_error(subset, "trend"),
                             seasonal_count=sum(p["seasonal"] is not None for p in subset), **metrics(subset)))
        output[symbol] = dict(sector=sector, first=min(p["target"] for p in pairs if p["symbol"] == symbol),
                              end=END, rows=rows)
    return output


def relative_error(pairs, sector, name):
    """Each issuer gets equal influence within its group, regardless of size."""
    ratios = []
    for symbol, group in SECTORS.items():
        if group == sector:
            rows = [p for p in pairs if p["symbol"] == symbol and p["name"] == name]
            baseline = mean_error(rows, "fixed")
            if not baseline:
                return None
            ratios.append(100*(mean_error(rows, "variable")/baseline - 1))
    return sum(ratios)/len(ratios)


def results(pairs):
    yield "### Relative change in average error by business group"
    yield ""
    yield ("Each company contributes its percentage change in MAE versus the fixed rate. "
           "Only IT services has more than one company. A negative percentage favours the variable rate.")
    yield ""
    yield "| Business group | EPS | Revenue | Owner profit | Owner margin |"
    yield "| --- | ---: | ---: | ---: | ---: |"
    for sector in dict.fromkeys(SECTORS.values()):
        values = [relative_error(pairs, sector, name) for name, _, _ in TARGETS]
        yield f"| {sector} | " + " | ".join(f"{v:+.5f}%" if v is not None else "—" for v in values) + " |"
    yield ""
    for name, label, unit in TARGETS:
        group = [p for p in pairs if p["name"] == name]
        yield f"### {label} · {unit}"
        yield ""
        yield "| Company | Pairs | Last | Equal | Fixed | Variable | Variable − fixed | W / T / L |"
        yield "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
        for issuer in (*SECTORS, "Pooled"):
            selected = [p for p in group if issuer in (p["symbol"], "Pooled")]
            stats = metrics(selected)
            fields = " | ".join(f"{mean_error(selected, k):.6f}" for k in ("last", "equal", "fixed", "variable"))
            yield (f"| {issuer} | {len(selected)} | {fields} | {stats['delta']:+.6f} | "
                   f"{stats['wins']} / {stats['ties']} / {stats['losses']} |")
        yield ""


def report():
    full, shared = sample(), sample(common=True)
    disclosures = amounts.archives(CUTOFF)
    rows = {(r["symbol"], r["quarter_end"]): r for r in disclosures}
    lines = ["# Historical results across four business groups", "",
             "[Maths, examples and limitations](../Docs/22-Sectors-and-News-Impact.md) · "
             "[Paper](../research/Manuscript.md)", "",
             "All columns labelled Last, Equal, Fixed and Variable are mean absolute errors. "
             "A negative difference favours the variable rate. W / T / L compares unrounded errors. "
             "Pooled rows give each company-quarter one vote within a target. "
             "The historical margin experiment estimates a level without news. No private ledger is used.", "",
             "## 1 · Same starting date", "",
             f"{len(shared)} forecast pairs. Every company starts in December 2024 with equal weights. "
             "Four disclosures initialise the rules. The four outcomes run from December 2025 through September 2026. "
             "The first two forecasts coincide by design. This leaves only two opportunities per company "
             "and target for the learned rate to change a prediction.", "", *results(shared),
             "## 2 · All available history", "",
             f"{len(full)} forecast pairs. The IT companies and Sun Pharma start in March 2023. "
             "Reliance and Tata Consumer start in December 2024. This overlaps the first exercise. "
             "The two sets must not be added together.", "", *results(full),
             "## 3 · What happened after the reviewed events?", "",
             "The signed item is the amount described by the issuer, in ₹ crore. "
             "The gap is owner margin minus the same quarter a year earlier. "
             "Each path stops at reversal, confirmed fade, missing information or the archive boundary. "
             "The amount and the company-wide gap have different accounting meanings. "
             "No causal attribution is assumed.", ""]
    for case in events.follow_all(disclosures, CUTOFF.isoformat()):
        lines.extend([f"### {case['symbol']} · [{case['event']}]({case['source']})", "",
                      f"Signed item ₹{case['signed_cr']:+,.2f} crore ({case['scale_pct']:+.4f}% of operating revenue). "
                      f"Material quarters in the initial direction **{case['material']}**. "
                      f"Last assessment **{case['status']}**.", "",
                      "| Result | Eligible | Year-on-year gap (pp) | Equivalent gap (₹ crore) | Status |",
                      "| --- | --- | ---: | ---: | --- |"])
        for p in case["path"]:
            lines.append(f"| [{p['period']}]({p['source']}) | {p['eligible']} | {p['gap']:+.4f} | "
                         f"{p['gap_cr']:+.2f} | {p['status']} |")
        lines.append("")
    lines += ["### Sensitivity to the size of the neutral band", "",
              "| Company | ±0.25 pp | ±0.50 pp | ±1.00 pp |", "| --- | --- | --- | --- |"]
    for item in events.register():
        checks = [events.follow(item, disclosures, CUTOFF.isoformat(), band=D(x)) for x in (".25", ".5", "1")]
        lines.append("| " + item["symbol"] + " | " + " | ".join(
            f"{c['material']} material · {c['status']}" for c in checks) + " |")
    lines.extend(["", "## 4 · Audit trail", "",
                  "EPS is ₹ per share. Sales and profit are ₹ crore. All links point to consolidated statements. "
                  "Dates use the study’s 18:00 IST eligibility convention.", "",
                  "| Company | Business group | Quarter | Published | Eligible | Sales | Owner profit | Diluted EPS |",
                  "| --- | --- | --- | --- | --- | ---: | ---: | ---: |"])
    for symbol, sector in SECTORS.items():
        for observation in eps.read(eps.SEED, symbol, CUTOFF):
            r = rows[symbol, observation.period]
            lines.append(f"| {symbol} | {sector} | [{observation.period}]({r['source']}) | {r['published_on']} | "
                         f"{observation.eligible} | {r['revenue']} | {r['owner_profit']} | "
                         f"[{observation.value}]({observation.source}) |")
    lines.extend(["", "## 5 · Individual forecast comparisons", "",
                  "The table records the rate used at issue and the one learned after the corresponding outcome. "
                  "The shared window is replayed from scratch. The longer window carries earlier feedback forward."])
    for heading, pairs in (("Same starting date", shared), ("All history", full)):
        lines.extend(["", f"### {heading}", "",
                      "| Company | Measure | Issued | Target | Graded | Fixed | Variable | Actual | η before | η after |",
                      "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"])
        for p in sorted(pairs, key=lambda row: (row["symbol"], row["name"], row["target"])):
            lines.append(f"| {p['symbol']} | {p['name']} | {p['issue']} | {p['target']} | {p['grade']} | "
                         + " | ".join(f"{p[k]:.6f}" for k in ("fixed", "variable", "actual", "before", "after")) + " |")
    lines += ["", "Run `python3 -m stocksml.sectors` to reproduce this report offline."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
