"""Run historical research examples from the project root."""

import argparse
from datetime import date
from decimal import Decimal, InvalidOperation

from .reports import company_report, cost_report


def main():
    parser = argparse.ArgumentParser(prog="python3 -m stocksml",
                                     description="Generate a StocksML Markdown report offline.")
    parser.add_argument("symbol", type=str.upper, choices=("INFY", "TCS", "HCLTECH", "DEMO"))
    parser.add_argument("--as-of", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="Research cutoff at 18:00 IST, required for a company")
    parser.add_argument("--through", type=int, choices=range(1, 7),
                        help="Last quarter for the fictional DEMO (default 6)")
    parser.add_argument("--threshold", default="0.50",
                        help="Band in percentage points, or rupees for DEMO (default 0.50)")
    args = parser.parse_args()
    try:
        threshold = Decimal(args.threshold)
        if not threshold.is_finite() or threshold < 0:
            parser.error("Threshold must be finite and non-negative.")
        if args.symbol == "DEMO":
            if args.as_of is not None:
                parser.error("Use --through for DEMO.")
            report = cost_report(args.through or 6, threshold)
        else:
            if args.as_of is None or args.through is not None:
                parser.error("A company requires --as-of YYYY-MM-DD and does not use --through.")
            report = company_report(args.symbol, args.as_of, threshold)
    except (InvalidOperation, ValueError, OSError) as error:
        parser.error(str(error))
    print(report)


if __name__ == "__main__":
    main()
