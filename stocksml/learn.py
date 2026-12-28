"""Replay quarterly owner-margin predictions and learn from first releases offline."""

import argparse
import csv
import sqlite3
import time
from datetime import date, datetime, timedelta, timezone
from decimal import DecimalException
from pathlib import Path

from .data import FILINGS
from .ledger import encode, run

IST = timezone(timedelta(hours=5, minutes=30))


def last_cutoff(now):
    local = now.astimezone(IST)
    return local.date() if local.hour >= 18 else local.date() - timedelta(days=1)


def snapshots(folder, data, db):
    """Poll complete local batches. A changed file or a new IST cutoff triggers replay."""
    if not folder.is_dir():
        raise ValueError(f"Create the CSV inbox first · {folder}")
    previous = None
    while True:
        cutoff = last_cutoff(datetime.now(IST))
        paths = [data, *sorted(folder.glob("*.csv"))]
        current = cutoff, [(path, path.stat().st_mtime_ns, path.stat().st_size) for path in paths]
        if current != previous:
            result = run(cutoff, paths, db, through_latest=True)
            if result is not None:
                yield result
            previous = current
        time.sleep(10)


def percentages(values):
    return " / ".join(f"{value:.1%}" for value in values)


def report(result):
    lines = [f"# StocksML · Historical feedback through {result['cutoff']} at 18:00 IST", "",
             f"{len(result['filings'])} eligible filing versions · {result['config']['version']}. "
             "Next-quarter owner margin. Errors are forecast minus first reported margin, "
             "in percentage points (pp).", ""]
    if not result["metrics"]:
        lines.append("No eligible filings.")
    pooled = result["pooled"]
    if pooled["scored"]:
        mae = pooled["mae"]
        lines.extend([f"Across {pooled['scored']} scored forecasts, direction was correct "
                      f"{pooled['direction_hits']} times. {pooled['pending']} forecasts still await a result.",
                      "", "## Did adapting help?", "",
                      "Mean absolute error in pp. Each scored company-quarter counts once. Lower is better.",
                      "", "| Third input | Equal weights | Learned weights |",
                      "| --- | ---: | ---: |",
                      f"| Same quarter last year | {mae['equal_seasonal']:.4f} | {mae['adaptive_seasonal']:.4f} |",
                      f"| Persistence blend | {mae['equal']:.4f} | {mae['adaptive']:.4f} |",
                      "", f"Four-quarter mean alone **{mae['mean']:.4f} pp**. "
                      "Compare the two columns to test weighting and the two rows to test persistence.",
                      ""])
    for symbol, summary in result["metrics"].items():
        events = [e for e in result["events"] if e["symbol"] == symbol]
        forecasts = [e for e in events if e["kind"] == "forecast"]
        scores = {e["target"]: e for e in events if e["kind"] == "score"}
        n = summary["scored"]
        lines.extend([f"## {symbol}", "",
                      f"{n} scored · {summary['pending']} pending · {summary['skipped']} skipped."])
        if events and events[-1]["kind"] == "skip":
            skip = events[-1]
            lines.append(f"Skipped {skip['target']} · {skip['reason']}.")
            if skip["missing"]:
                lines.append("Missing quarters · " + ", ".join(skip["missing"]) + ".")
        if not forecasts:
            lines.append("")
            continue
        lines.extend(["", "Weights at issue are **latest / four-quarter mean / persistence**. "
                      "Support measures the share of tolerances keeping the original episode open.",
                      "", "| Issued | Target | Support | Weights | Estimate | Direction | Scored on | Actual | Error (pp) | Direction correct |",
                      "| --- | --- | ---: | --- | ---: | --- | --- | ---: | ---: | --- |"])
        for e in forecasts:
            score = scores.get(e["target"])
            tail = "pending | — | — | —"
            if score:
                tail = (f"{score['date']} | {score['actual']:.4f}% | "
                        f"{score['errors']['adaptive']:+.4f} | "
                        f"{'yes' if score['direction_correct'] else 'no'}")
            lines.append(f"| {e['date']} | {e['target']} | {e['support']:.2%} | "
                         f"{percentages(e['weights'])} | {e['estimates']['adaptive']:.4f}% | "
                         f"{e['direction']} | {tail} |")
        if n:
            lines.extend(["", f"Direction correct on {summary['direction_hits']} of {n}. "
                          f"Mean signed error **{summary['mean_error']:+.4f} pp**.",
                          "", "| Model | Mean absolute error (pp) |", "| --- | ---: |"])
            for name, mae in summary["mae"].items():
                lines.append(f"| {name} | {mae:.4f} |")
            last = list(scores.values())[-1]
            lines.extend(["", f"Latest update on {last['date']} · "
                          f"{percentages(last['weights_before'])} → {percentages(last['weights_after'])}."])
        lines.append("")
    lines.append("This is a historical replay. Pending means the archive lacks an eligible outcome. "
                 "The sample cannot establish forecasting skill or trading profitability.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--as-of", type=date.fromisoformat, metavar="YYYY-MM-DD",
                      help="Inclusive cutoff at 18:00 IST")
    mode.add_argument("--watch", type=Path, metavar="DIR",
                      help="Watch a folder of approved CSV batches every ten seconds (requires --db)")
    parser.add_argument("--data", type=Path, default=FILINGS, help="Replace the bundled CSV")
    parser.add_argument("--feed", action="append", default=[], type=Path, help="Additional CSV batch")
    parser.add_argument("--db", type=Path, help="Persist an append-only SQLite ledger across runs")
    parser.add_argument("--json", action="store_true", help="All inputs, predictions, scores and settings")
    args = parser.parse_args()
    try:
        if args.watch:
            if not args.db or args.feed:
                parser.error("Use --watch with --db and put all additional batches in the watched folder.")
            results = snapshots(args.watch, args.data, args.db)
        else:
            results = [run(args.as_of, [args.data, *args.feed], args.db)]
        for result in results:
            print(encode(result) if args.json else report(result), flush=True)
    except KeyboardInterrupt:
        return
    except (ValueError, OSError, csv.Error, sqlite3.Error, DecimalException) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
