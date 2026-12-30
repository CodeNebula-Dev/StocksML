"""Optional live filing coverage check. Use temporary ledgers, never the personal watchlist."""

import argparse
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from .connect import configured
from .judgement import IST, Review
from .market import nse_symbol
from .tracker import NUMERICAL, Tracker

PANEL = ("MARUTI HEROMOTOCO TVSMOTOR BAJAJ-AUTO EICHERMOT ASHOKLEY "
         "WIPRO TECHM COFORGE MPHASIS PERSISTENT HINDUNILVR NESTLEIND BRITANNIA DABUR "
         "CIPLA LUPIN DRREDDY DIVISLAB TATASTEEL JSWSTEEL ULTRACEMCO SHREECEM "
         "BHARTIARTL NTPC POWERGRID TATAPOWER ONGC BPCL IOC").split()


def measure(state, symbol):
    labels = []
    for key in NUMERICAL:
        trial = state.get("shared", {}).get(key, {}).get(symbol, {})
        if trial.get("history"):
            labels.append("Saved")
        elif trial.get("preview"):
            labels.append("Preview")
        else:
            labels.append("Missing")
    return labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("symbols", nargs="*", type=nse_symbol, help="NSE symbols, or use the 30-company default.")
    args = parser.parse_args()
    key, _ = configured()
    if not key:
        parser.error("No results key configured.")
    totals = [0]*len(NUMERICAL)
    complete = 0
    symbols = list(dict.fromkeys(args.symbols or PANEL))
    print("Filing-only check in temporary databases. Each check uses results quota.")
    print("Company · EPS · Revenue · Owner profit")
    for symbol in symbols:
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            tracker = Tracker(folder/"coverage.db", folder/"inbox", key=key)
            # Exercise the same fallback used when the public company table is unavailable.
            view = Review(symbol, datetime.now(IST), None, None, None, {"financials": "Filing-only check"})
            state, _ = tracker.check(view)
            if symbol in tracker.errors and any(word in tracker.errors[symbol] for word in ("rejected", "rate limit")):
                print("Check stopped. The connection or quota needs attention.")
                return 1
            labels = measure(state, symbol)
            print(" · ".join([symbol, *labels]), flush=True)
            complete += int(all(item == "Saved" for item in labels))
            for i, label in enumerate(labels):
                totals[i] += int(label == "Saved")
        time.sleep(0.35)
    print(f"All three saved for {complete}/{len(symbols)}. EPS {totals[0]}, revenue {totals[1]}, profit {totals[2]}.")
    print("Temporary estimates discarded. This measures availability only.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
