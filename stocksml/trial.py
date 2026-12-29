"""Predeclared 2027 pilot. Inspect the planned denominator even when no calls exist."""

from datetime import date, datetime, timedelta

from .data import shift_quarter
from .feedback import CONTEXT_VERSION, context_summary
from .judgement import IST

SYMBOLS = ("INFY", "TCS", "HCLTECH")
TARGETS = tuple(shift_quarter("2027-03-31", i) for i in range(4))
LEAD_DAYS = 30
GRADE_DAYS = 90


def window(target):
    day = date.fromisoformat(target)
    start = date.fromisoformat(shift_quarter(target, -1)) + timedelta(days=1)
    return start, day - timedelta(days=LEAD_DAYS), day + timedelta(days=GRADE_DAYS)


def _date(timestamp):
    return datetime.fromisoformat(timestamp).astimezone(IST).date()


def cohort(companies, now):
    """Audit all planned company-quarters against first issue and actual check dates."""
    if now.tzinfo is None:
        raise ValueError("The trial clock needs a time zone.")
    today = now.astimezone(IST).date()
    rows, pairs = [], []
    expired = 0
    for target in TARGETS:
        start, end, deadline = window(target)
        for symbol in SYMBOLS:
            items = companies.get(symbol, {}).get("history", ())
            p = next((item for item in items if item["target"] == target), None)
            if not p or datetime.fromisoformat(p["issued"]) > now:
                status = "Upcoming" if today < start else "Open" if today <= end else "Missed window"
            elif not start <= _date(p["issued"]) <= end:
                status = "Outside window"
            elif p.get("context_trial", {}).get("version") != CONTEXT_VERSION:
                status = "No paired call"
            elif (p["score"] and datetime.fromisoformat(p["score"]["checked"]) <= now
                  and _date(p["score"]["checked"]) <= deadline):
                status = "Graded"
                pairs.append((p, p["score"]))
            elif today > deadline:
                status = "Missing at deadline"
                expired += 1
                pairs.append((p, None))
            else:
                status = "Awaiting result" if p["has_base"] else "Missing reference"
                pairs.append((p, None))
            rows.append(dict(symbol=symbol, target=target, start=start.isoformat(), end=end.isoformat(),
                             deadline=deadline.isoformat(), status=status))
    stats = context_summary(pairs)
    stats["pending"] -= expired
    stats["expired"] = expired
    return dict(rows=rows, stats=stats)


def report(plan):
    lines = ["2027 pilot · Check dates in IST · read-only local preview"]
    for target in TARGETS:
        start, end, deadline = window(target)
        lines.append(f"{target} · Issue {start} through {end} · Grade by {deadline}")
        lines.append("  " + " · ".join(f"{r['symbol']} {r['status']}" for r in plan["rows"]
                                       if r["target"] == target))
    s = plan["stats"]
    lines.append(f"{len(plan['rows'])} planned · {s['saved']} paired · {s['pending']} pending · "
                 f"{s['graded']} graded · {s['expired']} missing at deadline")
    if s["graded"]:
        lines.append(f"Mean loss · context {s['loss']:.4f} · original {s['original_loss']:.4f} · "
                     f"difference {s['difference']:+.4f} · {s['changed']} changed · "
                     f"{s['informed']} with earlier matching feedback")
    else:
        lines.append("No graded pairs. Relative performance is unknown.")
    return "\n".join(lines)


if __name__ == "__main__":
    from .readiness import preview
    now = datetime.now(IST)
    print(report(cohort(preview(now=now), now)))
