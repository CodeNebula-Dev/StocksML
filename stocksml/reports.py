"""Generate Markdown from dated company filings and the fictional cost example."""

import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

from .impact import track


FILINGS = Path(__file__).with_name("filings.csv")


def _available(path, cutoff):
    """Keep the most recent eligible version of each filing in this sample."""
    versions = {}
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            available = date.fromisoformat(row["eligible_on"])
            if available > cutoff:
                continue
            key = row["symbol"], row["quarter_end"]
            if date.fromisoformat(row["quarter_end"]) > available:
                raise ValueError(f"Filing available before its period ended: {key}")
            if key not in versions or row["eligible_on"] > versions[key]["eligible_on"]:
                versions[key] = row
    return [versions[k] for k in sorted(versions)]


def _margin(row, period=""):
    revenue = Decimal(row[period + "revenue"])
    profit = Decimal(row[period + "profit" if period else "owner_profit"])
    if not revenue.is_finite() or revenue <= 0 or not profit.is_finite():
        raise ValueError("Owner margin requires positive revenue and finite profit.")
    return 100 * profit / revenue


def _retention(reading):
    return "—" if reading.retained is None else f"{reading.retained:.1f}%"


def company_report(symbol, cutoff, threshold, path=FILINGS):
    filings = _available(path, cutoff)
    rows = [r for r in filings if r["symbol"] == symbol]
    lines = [f"# {symbol} · Owner margin", "",
             f"Research cutoff **{cutoff} at 18:00 IST** · Historical sample", ""]
    if not rows:
        return "\n".join(lines + ["No eligible filing in this sample by the cutoff."])

    # The pilot follows the March 2025 quarter against the preceding December.
    # Do not bridge missing quarters or silently move the starting reference.
    reference = _margin(rows[0], "prev_")
    margins = [_margin(row) for row in rows]
    for i, row in enumerate(rows):
        period = date.fromisoformat(row["quarter_end"])
        if (period.year - 2025) * 12 + period.month != 3 * (i + 1):
            raise ValueError("Missing quarter in the March 2025 study. Check coverage.")
    readings = list(track((m - reference for m in margins), threshold))
    latest, current = rows[-1], margins[-1]
    last = readings[-1]
    lines.extend([
        f"**Quarter ended {latest['quarter_end']}** · Profit attributable to owners was "
        f"₹{current:.2f} per ₹100 of sales. The gap from December 2024 was "
        f"{last.gap:+.2f} percentage points (pp).",
        "",
        f"Previous quarter **{current - _margin(latest, 'prev_'):+.2f} pp** · "
        f"Same quarter a year earlier **{current - _margin(latest, 'year_ago_'):+.2f} pp**",
        "",
        "## How long did the gap last?", "",
        f"December 2024 reference **{reference:.2f}%** · Illustrative band **±{threshold} pp**. "
        "Two consecutive quarters inside the band confirm a fade. "
        "Run counts consecutive quarters outside the band in the same direction.",
        "",
        "| Quarter ended | Margin | Gap (pp) | Retained | Run | Assessment |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ])
    for row, margin, reading in zip(rows, margins, readings):
        lines.append(f"| {row['quarter_end']} | {margin:.2f}% | {reading.gap:+.2f} | "
                     f"{_retention(reading)} | {reading.run} | {reading.status} |")
    if last.status == "Fade confirmed":
        lines.extend(["", "The last two quarters were both inside the chosen band. "
                      "The second reading confirms a fade under this rule. "
                      "A narrower band could give a different answer."])
    elif last.status == "Possible fade":
        lines.extend(["", "The gap is back inside the band. One more consecutive reading "
                      "inside the band is needed to confirm a fade."])
    elif last.run:
        side = "above" if last.gap > 0 else "below"
        unit = "quarter" if last.run == 1 else "quarters"
        lines.extend(["", f"The margin has been {side} the band for {last.run} {unit}. "
                      "The end of this run is still unknown."])
    lines.extend([
        "",
        "Retention compares each signed gap with the first gap outside the band. "
        "A negative value means the gap changed direction. All differences use unrounded figures.",
        "",
        "## Check the evidence", "",
        "Consolidated Ind AS figures in ₹ crore. Owner margin = 100 × profit attributable "
        "to owners ÷ revenue from operations. Each pair below is profit divided by revenue.",
        "",
        "| Filing | Eligible from | Quarter | Previous quarter | Year earlier |",
        "| --- | --- | ---: | ---: | ---: |",
    ])
    for row in rows:
        lines.append(f"| [{row['quarter_end']}]({row['source']}) | {row['eligible_on']} | "
                     f"{row['owner_profit']} / {row['revenue']} | "
                     f"{row['prev_profit']} / {row['prev_revenue']} | "
                     f"{row['year_ago_profit']} / {row['year_ago_revenue']} |")
    peers = [r for r in filings if r["symbol"] != symbol
             and r["quarter_end"] == latest["quarter_end"]]
    if peers:
        lines.extend(["", "**Other companies with eligible results for the same quarter**", ""])
        for row in peers:
            lines.append(f"- [{row['symbol']}]({row['source']}) · {_margin(row):.2f}% "
                         f"({row['owner_profit']} / {row['revenue']})")
    lines.extend([
        "",
        "**Open question.** How much of the gap comes from operating performance? "
        "Check other income, taxes and cash flow before treating the difference as recurring.",
        "",
        "Coverage is limited to the filings shown. Eligibility dates are conservative "
        "replay assumptions based on the following trading session. "
        "This comparison cannot identify a cause or forecast a return.",
    ])
    return "\n".join(lines)


def cost_report(through, threshold):
    """Replay the six-quarter cost example, without looking beyond the cutoff."""
    if not 1 <= through <= 6:
        raise ValueError("Choose a quarter from 1 to 6.")
    costs = [Decimal(x) for x in ("55", "55", "57", "58", "58.70", "59")[:through]]
    before, peer_before, peer_now = Decimal(60), Decimal(64), Decimal(63)
    expected = before + (peer_now - peer_before)
    gaps = [expected - cost for cost in costs]
    readings = list(track(gaps, threshold))
    total = sum(gap * 100_000 for gap in gaps)
    lines = [
        f"# Cost savings through Q{through} · Fictional example", "",
        f"**₹{total / 100_000:.2f} lakh** estimated cumulative gross saving "
        f"at 100,000 units per quarter. Latest reading **{readings[-1].status}**.",
        "",
        "The company's earlier cost was ₹60. The peer fell from ₹64 to ₹63. "
        f"If their costs moved together, the reference would be ₹{expected:.2f} per unit. "
        f"Two successive readings within ±₹{threshold} confirm a fade.",
        "",
        "| Quarter | Cost | Latest change | Saving vs ₹60 | Peer-adjusted saving | Retained | Run | Assessment |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    previous = before
    for i, (cost, reading) in enumerate(zip(costs, readings), 1):
        lines.append(f"| Q{i} | ₹{cost:.2f} | {cost - previous:+.2f} | ₹{before - cost:.2f} | "
                     f"₹{reading.gap:.2f} | {_retention(reading)} | {reading.run} | {reading.status} |")
        previous = cost
    longest = max(r.run for r in readings)
    unit = "quarter" if longest == 1 else "quarters"
    lines.extend(["", f"Longest run outside the band in one direction **{longest} {unit}**. "
                  "Savings are estimates before implementation costs, taxes and price changes."])
    return "\n".join(lines)
