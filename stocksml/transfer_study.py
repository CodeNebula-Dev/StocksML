"""Leave an issuer out, supply one observed level, and predict the next result."""

import argparse
from collections import defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal as D
import hashlib
import io
from pathlib import Path
import re
from urllib.request import build_opener, HTTPSHandler

from . import sectors, transfer, transfer_live
from .comparison import STUDY
from .data import shift_quarter
from .market import SameOrigin, tls_context

SAMPLE = "https://raw.githubusercontent.com/Busineessfree/india-quarterly-results/main/india_quarterly_results_sample.csv"
DIGEST = "310ef16c480096cc5fcdc01fbecea0b095f165cd9977018f1c202b31f5b3ffe7"


def external(raw):
    """A noisy, separate research sample. Nothing here is an eligible live outcome."""
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected research sample. Check its version and terms before use.")
    pool, groups = defaultdict(dict), {}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        symbol, sector = row["exchange_code"], row["sector"]
        end, report = row["quarter_end"], row["report_date"]
        if (not re.fullmatch("[A-Z0-9][A-Z0-9&-]{0,29}", symbol) or not sector or
                sector in ("Financial Services", "Investment Industry", "Fintech") or
                row["basis"] != "consolidated" or not row["revenue_inr"] or not end < report
                or shift_quarter(end, 0) != end or int(end[5:7]) % 3):
            continue
        revenue = D(row["revenue_inr"])/D("1e7")
        eligible = date.fromisoformat(report) + timedelta(days=1)
        while eligible.weekday() > 4:
            eligible += timedelta(days=1)
        if revenue <= 0 or eligible.isoformat() >= shift_quarter(end, 1):
            continue
        if end in pool[symbol]:
            raise ValueError("Duplicate issuer quarter in research sample.")
        pool[symbol][end] = dict(symbol=symbol, period=end, eligible=eligible.isoformat(), source=row["source"],
                                 basis="sample-consolidated", value=revenue)
        # Freeze the earliest observed sector for the supplementary screen.
        if symbol not in groups or end < groups[symbol][0]:
            groups[symbol] = end, sector
    return dict(pool), {s: v[1] for s, v in groups.items()}


def held_out(pool, groups, *, revenue=False):
    """Reset the held-out company's entire history at each eligible quarter."""
    rows = []
    skipped = 0
    for symbol, series in sorted(pool.items()):
        for base, origin in sorted(series.items()):
            actual = series.get(shift_quarter(base, 1))
            if not actual or not transfer.comparable(origin, actual):
                continue
            if not base < origin["eligible"] < actual["period"] < actual["eligible"]:
                raise ValueError("Invalid issue or grade date.")
            isolated = {**pool, symbol: {base: origin}}
            call = transfer.issue(symbol, base, isolated, groups, [], origin["eligible"], revenue=revenue)
            if not call:
                skipped += 1
                continue
            score = transfer.settle(call, actual)
            rows.append(dict(symbol=symbol, sector=groups[symbol], target=call["target"],
                             issue=origin["eligible"], grade=actual["eligible"], peers=len(call["peers"]),
                             matched=len(call["related"]), baseline=score["baseline"], actual=score["actual"],
                             last=call["last"], shared_prediction=call["prediction"],
                             universal=score["errors"]["universal"], shared=score["absolute"], scale=call["scale"]))
    return rows, skipped


def walk_forward():
    """Compare against all three existing learners on their original issue dates."""
    pairs = [p for p in sectors.sample() if p["name"] != "margin"]
    for spec, _, _ in STUDY:
        pool = transfer_live.archive(spec, sectors.CUTOFF)
        scores = []
        for p in sorted((p for p in pairs if p["name"] == spec.name), key=lambda x: (x["issue"], x["symbol"])):
            sym, base = p["symbol"], shift_quarter(p["target"], -1)
            call = transfer.issue(sym, base, pool, sectors.SECTORS, scores, p["issue"], revenue=spec.name == "revenue")
            grade = transfer.settle(call, pool[sym][p["target"]])
            if grade["actual"] != p["actual"] or call["last"] != p["last"] or grade["eligible"] != p["grade"]:
                raise ValueError("Mismatched target or filing versions.")
            p["shared"] = call["prediction"]
            scores.append(grade)
    return pairs


def metrics(rows):
    n = len(rows)
    def average(key):
        return sum(p[key] for p in rows) / n
    return (f"{n} | {sum(bool(p['matched']) for p in rows)} | {average('baseline'):,.4f} | "
            f"{average('universal'):,.4f} | {average('shared'):,.4f} | "
            f"{sum(p['shared'] < p['baseline'] for p in rows)} / "
            f"{sum(p['shared'] == p['baseline'] for p in rows)} / "
            f"{sum(p['shared'] > p['baseline'] for p in rows)}")


def report(raw=None):
    lines = ["# How much can a new company borrow from other issuers?", "",
             "[Methods and examples](../Docs/24-Shared-Forecasts.md) · [Reviewed statements](Sector-Comparison.md)", "",
             "## One known quarter per company", "",
             "For each forecast the held-out company supplies only the last level. Its other quarters and "
             "all learned feedback are withheld. The sector estimate uses a subset of the other companies. "
             "Only transitions available by that forecast’s issue date can train the rules. The first "
             "quarter without peer changes is skipped. Repeat, Global and Shared are mean absolute errors. "
             "W / T / L compares Shared to repeating the latest level. Smaller errors are better.", ""]
    for spec, label, unit in STUDY:
        pool = transfer_live.archive(spec, sectors.CUTOFF)
        rows, skipped = held_out(pool, sectors.SECTORS, revenue=spec.name == "revenue")
        lines += [f"### {label} · {unit}", "", f"{skipped} skipped for lack of peer changes.", "",
                  "| Company | Scored | With peers in sector | Repeat | Global | Shared | W / T / L |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | --- |"]
        for symbol in [*sectors.SECTORS, "Pooled"]:
            subset = [p for p in rows if symbol in (p["symbol"], "Pooled")]
            lines.append(f"| {symbol} | {metrics(subset)} |")
        lines.append("")
    lines += ["## After four reports, on matched quarters", "",
              "Here each issuer keeps its earlier history. The shared model uses only feedback already "
              "eligible on the issue date, starting from the first four-quarter comparison. "
              "Patterns is the existing trend and seasonality trial. The numbers are mean absolute errors.", "",
              "| Measure | n | Repeat | Fixed | Variable | Patterns | Shared |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    pairs = walk_forward()
    for spec, label, unit in STUDY:
        group = [p for p in pairs if p["name"] == spec.name]
        values = " | ".join(f"{sectors.mean_error(group, m):,.4f}" for m in
                            ("last", "fixed", "variable", "combined", "shared"))
        lines.append(f"| {label} · {unit} | {len(group)} | {values} |")
    lines += ["", "These experiments overlap and share companies and dates. They exclude private records, "
              "news, supplemental auto comparisons and any later filings.", "",
              "Run `python3 -m stocksml.transfer_study` to reproduce the above offline."]
    if raw is not None:
        pool, groups = external(raw)
        rows, skipped = held_out(pool, groups, revenue=True)
        first = {}
        for row in rows:
            first.setdefault(row["symbol"], row)
        lines += ["", "## Separate test on a wider sample", "",
                  "Source · [Fliar Research, India Quarterly Results 2019–2026, public sample]"
                  "(https://github.com/Busineessfree/india-quarterly-results) under "
                  "[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). "
                  "StocksML filtered the sample, converted rupees into crore and computed new statistics.", "",
                  f"{len(first)} issuer codes from {len(set(p['sector'] for p in rows))} source sectors "
                  f"had scoreable pairs. {skipped} pairs lacked earlier peer data. "
                  f"{sum(r['source']=='news report' for s in pool.values() for r in s.values())} of "
                  f"{sum(map(len,pool.values()))} retained quarterly inputs are derived from news reports. "
                  "This tests the cold-start procedure on reported consolidated revenue. The issuer codes, "
                  "accounting definitions and release dates have weaker verification than the six-company "
                  "archive. These observations never enter live learning.", "",
                  "| Revenue · ₹ crore | Scored | With peers in sector | Repeat | Global | Shared | W / T / L |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
                  f"| First scored pair per issuer | {metrics(list(first.values()))} |",
                  f"| All eligible pairs | {metrics(rows)} |", "",
                  "The first-pair subset overlaps the second row. Run `python3 -m stocksml.transfer_study --sample` "
                  "to include this public dataset, or pass `--file PATH` for the same CSV offline.", "",
                  f"Sample SHA-256 · `{DIGEST}`"]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--sample", action="store_true", help="Include the public non-commercial research sample.")
    source.add_argument("--file", type=Path, help="Local copy of the public research sample.")
    args = parser.parse_args()
    try:
        raw = args.file.read_bytes() if args.file else None
        if args.sample:
            opener = build_opener(SameOrigin(), HTTPSHandler(context=tls_context()))
            with opener.open(SAMPLE, timeout=30) as response:
                raw = response.read(5_000_001)
        print(report(raw))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
