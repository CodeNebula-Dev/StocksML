"""Look up one NSE company now, or run the original offline research examples."""

import argparse
import csv
import os
import re
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from .reports import company_report, cost_report


def _display(report):
    """Keep long article URLs clickable in terminals and intact in plain Markdown."""
    if sys.stdout.isatty() and os.environ.get("TERM") != "dumb":
        def hyperlink(match):
            label, url = match.groups()
            return f"\033]8;;{url}\033\\{label} ↗\033]8;;\033\\"
        report = re.sub(r"(?<!\\)\[((?:\\.|[^\[\]\\\n])+)\]\((https://[!-~]+?)\)", hyperlink, report)
    print(report)


def main():
    parser = argparse.ArgumentParser(prog="python3 -m stocksml",
                                     description=__doc__)
    parser.add_argument("symbol", type=str.upper, nargs="?",
                        help="NSE equity symbol for a current lookup, or DEMO for fictional costs")
    parser.add_argument("--as-of", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="Offline impact study only (INFY, TCS, HCLTECH) at 18:00 IST")
    parser.add_argument("--through", type=int, choices=range(1, 7),
                        help="Last quarter for the fictional DEMO (default 6)")
    parser.add_argument("--threshold",
                        help="Band in percentage points, or rupees for DEMO (default 0.50)")
    parser.add_argument("--track", action="store_true",
                        help="Track margin direction, EPS, operating revenue and net profit when eligible")
    args = parser.parse_args()
    if not args.symbol:
        if sys.stdin.isatty():
            args.symbol = input("NSE symbol · ").strip().upper()
        if not args.symbol:
            parser.error("Enter an NSE company symbol.")
    if args.track and (args.as_of is not None or args.symbol == "DEMO"):
        parser.error("--track requires a current company review.")
    try:
        if args.symbol != "DEMO" and args.as_of is None:
            if args.through is not None or args.threshold is not None:
                parser.error("--through and --threshold apply only to offline research.")
            from .judgement import lookup, render
            if args.track:
                from .amounts import sales_check
                from .feedback import direction
                from .tracker import NUMERICAL, Tracker
                from .eps import describe
                review, state, record = Tracker().review(args.symbol, refresh=True)
                _display(render(review, cases=state["event_cases"].get(review.symbol, [])))
                print("\n## Forecast tracking\n")
                print("TejHQ ·", state["connection"]["status"])
                if review.symbol in state["filing_notes"]:
                    print(state["filing_notes"][review.symbol])
                for warning in state["warnings"]:
                    print(warning)
                if record:
                    print(record["note"] or "No new call.")
                    if record["history"]:
                        call = record["history"][0]
                        print(f"Latest saved call · {call['target']} · Owner margin {direction(call['call'])}")
                        explanation = call["explanation"]
                        print(explanation["balance"])
                        print("Would removing one expert change the prediction?", explanation["sensitivity"])
                        print("News when saved ·", "No vote" if call["votes"][2] is None else direction(call["votes"][2]),
                              "·", explanation["news"])
                        if "speed" in call:
                            trial = call["speed"]
                            print(f"Variable-rate trial · {direction(trial['call'])} · η {float(trial['rate']):.5f}")
                        print(explanation["test"])
                        print(f"{record['pending']} pending · {record['hits']} correct in {record['graded']} graded.")
                for key in NUMERICAL:
                    if review.symbol in state[key]:
                        target = dict(state[key][review.symbol],
                                      selection=state.get("selection", {}).get(key, {}).get(review.symbol, {}),
                                      shared=state.get("shared", {}).get(key, {}).get(review.symbol, {}))
                        print("\n" + describe(target, key))
                        if target["history"] and "speed" in target["history"][0]:
                            trial = target["history"][0]["speed"]
                            print(f"Variable-rate trial · ₹{float(trial['prediction']):,.3f} "
                                  f"{'per share' if key == 'eps' else 'crore'} · η {float(trial['rate']):.5f}")
                live = sales_check(review, datetime.fromisoformat(state["checked"]),
                                   state["revenue"].get(review.symbol))
                if live and "prediction" in live and not state.get("shared", {}).get("revenue", {}).get(
                        review.symbol, {}).get("history"):
                    print(f"\nPredicted sales preview · {live['target']} · ₹{live['prediction']:,.2f} crore"
                          " · public table, equal weights, unsaved")
                print("Run python3 -m stocksml.dashboard to monitor results.")
                available = review.financials or any(
                    group.get(review.symbol, {}).get("history") for group in state.get("shared", {}).values())
                return 0 if available and not state["failed"] else 1
            review = lookup(args.symbol)
            _display(render(review))
            return 0 if review.financials else 1
        threshold = Decimal(args.threshold if args.threshold is not None else "0.50")
        if not threshold.is_finite() or threshold < 0:
            parser.error("Threshold must be finite and non-negative.")
        if args.symbol == "DEMO":
            if args.as_of is not None:
                parser.error("Use --through for DEMO.")
            report = cost_report(args.through or 6, threshold)
        else:
            if args.symbol not in ("INFY", "TCS", "HCLTECH") or args.through is not None:
                parser.error("The offline --as-of study covers INFY, TCS and HCLTECH without --through.")
            report = company_report(args.symbol, args.as_of, threshold)
    except (InvalidOperation, ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    print(report)


if __name__ == "__main__":
    sys.exit(main())
