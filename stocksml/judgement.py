"""On-demand research judgement. The historical learner never imports this module."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from typing import Optional
import re

from .data import shift_quarter
from .banking import load_reviewed as bank_inputs
from .impact import support
from .market import Financials, Prices, Unavailable, fetch, financials, nse_symbol, prices
from .news import CHECKS, News, headlines, news_evidence, selected
from .story import analyse, private_articles
from .parameters import assess as assess_parameters, load_reviewed

IST = timezone(timedelta(hours=5, minutes=30))
VERSION = "company-review-v1"


@dataclass(frozen=True)
class Review:
    symbol: str
    observed: datetime
    financials: Optional[Financials]
    prices: Optional[Prices]
    news: Optional[News]
    issues: dict
    articles: tuple = ()


def _observation(fn, *args):
    try:
        return fn(*args), None
    except (Unavailable, ValueError, ArithmeticError, OSError, RecursionError) as exc:
        return None, str(exc) if isinstance(exc, Unavailable) else "Provider response unavailable or invalid."


def lookup(raw, *, get=fetch, clock=lambda: datetime.now(IST)):
    """Only on-demand current requests. The injected clock and transport are for tests."""
    symbol = nse_symbol(raw)
    start = clock().astimezone(IST)
    issues = {}
    feed = None
    with ThreadPoolExecutor(max_workers=2) as pool:
        price_job = pool.submit(_observation, prices, symbol, start.date(), get)
        data, why = _observation(financials, symbol, start.date(), get)
        if not data:
            issues["financials"] = why
            issues["news"] = "Company name unverified. Headline matching withheld."
        else:
            feed, why = _observation(headlines, symbol, data.name, start, get)
            if not feed:
                issues["news"] = why
        market, why = price_job.result()
        if not market:
            issues["prices"] = why
    if data and data.bank is not None:
        try:
            snapshot = bank_inputs(symbol, data, start.date())
            if snapshot:
                data = replace(data, bank=snapshot)
        except (OSError, ValueError, KeyError, AttributeError, TypeError, RecursionError, ArithmeticError):
            issues["parameters"] = "Local bank file failed the reporting checks. Showing provider data."
    elif data and not data.financing and data.scope == "Consolidated":
        try:
            snapshot = load_reviewed(symbol, start.date(), data.annual)
            if snapshot:
                data = replace(data, annual=snapshot)
        except (OSError, ValueError, KeyError, AttributeError, TypeError, RecursionError, ArithmeticError):
            issues["parameters"] = "Local annual file is invalid, older or unavailable. Showing provider data."
    view = Review(symbol, start, data, market, feed, issues)
    if not data:
        return view
    try:
        articles, skipped = private_articles(symbol, data.name, start, comparable_revenue(view))
        if skipped:
            issues["articles"] = f"{skipped} local files skipped. Check dates, issuer, permissions and duplicates."
    except OSError:
        articles = ()
        issues["articles"] = "Local article folder could not be read."
    return Review(symbol, start, data, market, feed, issues, articles)


def _periods(data):
    by_date = {q.end.isoformat(): q for q in data.quarters}
    last = data.quarters[-1].end.isoformat()
    return [by_date.get(shift_quarter(last, k)) for k in range(-4, 1)]


def _growth(x, y):
    return 100 * (x / y - 1)


def persistence(view):
    """Measure the same four-quarter path for both the browser and the CLI."""
    data = view.financials
    if not data or data.financing or business(view)[0] in {"Insufficient evidence", "Stale financials"}:
        return None
    _, first, second, prior, latest = _periods(data)
    if not (first and second and prior):
        return None
    path = [q.margin - first.margin for q in (second, prior, latest)]
    return dict(reference=first.end, gap=path[-1], fraction=support(path, D("0.20"), D("0.50")))


def _profit_change(current, earlier):
    if earlier.profit > 0 and current.profit >= 0:
        return f"{_growth(current.profit, earlier.profit):+.1f}%"
    return f"₹{current.profit - earlier.profit:+,.2f} cr"


def business(view):
    data = view.financials
    if not data:
        return "Insufficient evidence", view.issues["financials"]
    year, _, _, prior, latest = _periods(data)
    if data.missing and data.missing[-1] > latest.end:
        return "Insufficient evidence", "The latest reported column lacks usable figures."
    if (view.observed.date() - latest.end).days > 155:
        return "Stale financials", "The latest usable quarter ended over 155 days ago."
    if not year:
        return "Limited history", "The matching quarter one year earlier is unavailable."
    growth = _growth(latest.revenue, year.revenue)
    gap = latest.margin - year.margin
    evidence = (f"Revenue {growth:+.1f}% and net profit {_profit_change(latest, year)} year on year. "
                f"Net margin moved {gap:+.2f} percentage points (pp).")
    if prior:
        evidence += f" Margin changed {latest.margin - prior.margin:+.2f} pp since the previous quarter."
    if data.bank is not None:
        return "Bank review", (f"Reported revenue {growth:+.1f}% and net profit "
                               f"{_profit_change(latest, year)} year on year.")
    if data.financing:
        return "Financial business · sector review needed", (
            evidence + " Check asset quality, funding costs and capital adequacy separately.")
    if latest.profit < 0:
        label = "Loss-making"
    elif growth >= 2 and gap >= D("0.50"):
        label = "Improving revenue and margin"
    elif growth <= -2 and gap <= D("-0.50"):
        label = "Revenue and margin under pressure"
    elif abs(growth) < 2 and abs(gap) < D("0.50"):
        label = "Little year-on-year change"
    elif abs(gap) < D("0.50"):
        label = "Revenue growing" if growth > 0 else "Revenue falling"
        label += ", margin broadly stable"
    elif abs(growth) < 2:
        label = "Margin rising" if gap > 0 else "Margin falling"
        label += ", revenue broadly stable"
    else:
        label = "Mixed financial signals"
    return label, evidence


def comparable_revenue(view):
    data = view.financials
    if (not data or data.financing or data.scope != "Consolidated"
            or business(view)[0] in {"Insufficient evidence", "Stale financials"}):
        return None
    return data.quarters[-1].revenue


def research(view):
    """Separate current interpretation from the saved headline-based prediction."""
    label, _ = business(view)
    data = view.financials
    revenue = comparable_revenue(view)
    items = selected(view.news.items) if view.news and data else ()
    def assess(item):
        return analyse(view.symbol, data.name, item.title, item.source_url, item.published,
                       view.observed, revenue)

    stories = [assess(item) for item in items]
    # A research reader can see beyond the small vote set without altering its inputs.
    others = []
    if view.news and data:
        ranked = [(item, assess(item)) for item in view.news.items if item not in items]
        ranked.sort(key=lambda pair: (pair[1]["relevance"], pair[0].published), reverse=True)
        for item, assessment in ranked[:3]:
            others.append(dict(title=item.title, url=item.url, publisher=item.publisher,
                               review=assessment))
    summary = "A comparable annual and quarterly margin trend cannot be established."
    test = "Verify the latest consolidated filing and its matching comparison periods."
    if data and label not in {"Insufficient evidence", "Stale financials", "Limited history"}:
        year, _, _, prior, latest = _periods(data)
        annual = latest.margin - year.margin
        if data.bank is not None:
            summary = "Compare loan quality, funding, capital and returns across matching reporting periods."
            test = "Check new defaults, recoveries and the cost of deposits in the next bank disclosure."
        elif data.financing:
            summary = "Financing businesses need a sector-specific assessment."
            test = "Compare asset quality, funding costs and capital adequacy."
        elif not prior:
            summary = "The missing prior quarter prevents a check on recent momentum."
        else:
            recent = latest.margin - prior.margin
            if annual * recent < 0:
                summary = ("Margin is up over the year but slipped this quarter. The earlier gain may be fading."
                           if annual > 0 else
                           "Margin is down over the year but rose this quarter. A recovery is possible.")
            elif annual and recent:
                summary = ("Margin rose over both comparison periods." if recent > 0
                           else "Margin fell over both comparison periods.")
            else:
                summary = "One comparison is flat. There is no consistent two-period direction."
            if latest.revenue > prior.revenue and latest.profit < prior.profit:
                summary += " Sales rose while profit fell. Check costs and one-off charges."
            elif latest.revenue < prior.revenue and latest.margin > prior.margin:
                summary += " The gain came alongside lower sales. Check whether cost savings will last."
            test = (f"Compare next quarter’s net margin with {latest.margin:.2f}% now. "
                    "Check one-off items before attributing the change to an event.")
            if data.scope != "Consolidated":
                summary += " Only the parent company is covered."
    candidates = [(f"Headline {i}", a) for i, a in enumerate(stories, 1)]
    candidates += [(f"Article {i}", a) for i, a in enumerate(view.articles, 1)]
    candidates += [(f"Extra headline {i}", a["review"]) for i, a in enumerate(others, 1)]
    direct = [(key, a) for key, a in candidates if a["signal"] in {"Risk to check", "Potential support", "Mixed"}]
    qualifications = [key for key, row in candidates if row["caution"] and row["topics"]]
    if qualifications:
        contrary = (f"{qualifications[0]} has a possible dispute, resolution or attribution issue. "
                    "Confirm the company’s role and current status before relying on the reported effect.")
    elif direct:
        key, lead = max(direct, key=lambda pair: (pair[1]["relevance"], pair[1]["mode"] == "Article"))
        signals = {a["signal"] for _, a in direct}
        if len(signals) > 1 or "Mixed" in signals:
            contrary = "Reports point in different directions. Verify both the potential benefit and the cost."
        elif lead["signal"] == "Risk to check":
            contrary = f"{key} raises a possible downside. {lead['check']}"
        else:
            contrary = f"{key} suggests a possible benefit. {lead['check']}"
        if lead["impact"].get("amount_cr") and len(signals) == 1:
            contrary += " " + lead["impact"]["reason"]
    elif candidates:
        contrary = "No clear event direction survived the additional checks. The financial trend needs separate verification."
    else:
        contrary = "No usable recent event evidence. A missing report cannot rule out a risk."
    parameters = assess_parameters(view)
    return dict(trend=summary, event=contrary, test=test, parameters=parameters,
                stories=stories, articles=view.articles,
                revenue=revenue, others=others)


def synthesis(view, parameters=None):
    """Use only displayed news, never turn story volume into a directional score."""
    label, evidence = business(view)
    items = selected(view.news.items) if view.news else ()
    risks = [x for x in items if x.signal in {"Risk to check", "Mixed"}]
    upside = [x for x in items if x.signal in {"Potential support", "Mixed"}]
    if not view.news:
        news = "News unavailable. No conclusion about recent events."
    elif not items:
        news = "No matching recent headlines passed the filters. Coverage may be incomplete."
    elif risks and upside:
        news = "Recent headlines are mixed. Verify both the reported risks and possible benefits."
    elif risks:
        news = "A recent risk headline warrants a check before relying on the financial trend."
    elif upside:
        news = "A possible benefit appears in the headlines. Its financial impact is unverified."
    else:
        news = "The selected headlines give context without a clear directional signal."
    focus = next(iter(risks or upside), None)
    if not focus:
        focus = next((x for x in items if x.topic != "Context"), None)
    followup = CHECKS[focus.topic] if focus else "Check the next filing for revenue, margins and cash conversion."
    if focus:
        followup = f"Headline {items.index(focus) + 1} · {followup}"
    if risks and label == "Improving revenue and margin":
        news += " Check whether the new exposure could erode the reported margin gain."
    elif upside and label in {"Revenue and margin under pressure", "Loss-making"}:
        news += " Look for evidence of a recovery in the next results before revising the weak assessment."
    market = view.prices
    if market and (view.observed.date() - market.end).days <= 7 and market.change20 is not None:
        news += f" The raw close moved {market.change20:+.1f}% over 20 observations."
        if ((label == "Improving revenue and margin" and market.change20 < 0)
                or (label == "Revenue and margin under pressure" and market.change20 > 0)):
            news += " Price and business trends diverge over different time windows. Check corporate actions."
    metrics = parameters or assess_parameters(view)
    if metrics.get("bank") and not focus:
        followup = "Check provisions, funding costs and capital in the bank’s next disclosure."
    if metrics.get("bank") and label == "Bank review":
        label = metrics["headline"]
    elif metrics["available"] and label not in {"Stale financials", "Insufficient evidence", "Limited history"}:
        label = f"{label} · {metrics['headline'].lower()}"
    return label, evidence, news, followup


def _safe(text):
    # Keep provider text from adding terminal controls, Markdown links or headings.
    text = " ".join("".join(c for c in text if c.isprintable()).split())
    return re.sub(r"([\\`*_{}\[\]<>|])", r"\\\1", text)


def render(view, *, cases=None):
    data, market, feed = view.financials, view.prices, view.news
    insight = research(view)
    metrics = insight["parameters"]
    label, evidence, news, followup = synthesis(view, metrics)
    name = f" · {_safe(data.name)}" if data else ""
    lines = [f"# {view.symbol}{name}", "",
             f"Lookup started {view.observed:%d %b %Y, %H:%M} IST · {VERSION}",
             "", f"## {label}", "", evidence, "", news, "", f"**Next check** · {followup}",
             "", insight["trend"], "", insight["event"], "", insight["test"],
             "", f"**{metrics['headline']}** · {metrics['summary']}",
             "", f"## Parameters · {metrics['available']} of 8 available", ""]
    if metrics["warning"]:
        lines.append(metrics["warning"])
    if metrics["end"]:
        if metrics.get("bank"):
            lines.append(f"{data.scope} bank review · See the period shown for each measure.")
        else:
            lines.append(f"Annual period ending {metrics['end']} · " +
                         ("Reviewed filing inputs" if metrics["reviewed"] else
                          "Provider snapshot. Check EPS basis, group profit, lease coverage and ROCE definition."))
    lines += ["", "| Measure | Value | Basis | Effect on judgement | Calculation |",
              "| --- | ---: | --- | --- | --- |"]
    for item in metrics["rows"].values():
        unit, val = item["unit"], item["value"]
        display = "—" if val is None else f"₹{val:.2f}" if unit == "₹" else f"{val:.2f}{unit}"
        basis = item["status"] + (" · " + item["end"] if item.get("end") else "")
        if val is not None and item["note"]:
            basis += " · " + item["note"]
        lines.append(f"| {item['label']} | {display} | {basis} | "
                     f"{item['effect']} · {item['reason']} | {item.get('formula', '—')} |")
    if metrics.get("bank"):
        note = "These are observed bank measures. The next-quarter margin model excludes banks."
    else:
        note = ("These measures describe reported results and prices. For eligible companies the model "
                "tracks next quarter’s owner-margin direction and, with comparable filings, "
                "separate diluted EPS, operating revenue and owners’ net profit estimates. Use --track to save forecasts.")
    lines += ["", note,
              "", "## Financial history", ""]
    if data:
        year, first, second, prior, latest = _periods(data)
        lines += [f"[{data.scope} quarterly results]({data.source}) · Screener · ₹ crore",
                  "", "| Quarter end | Revenue | Net profit | Net margin |",
                  "| --- | ---: | ---: | ---: |"]
        for q in data.quarters[-5:]:
            lines.append(f"| {q.end} | {q.revenue:,.2f} | {q.profit:,.2f} | {q.margin:.2f}% |")
        lines.append("")
        if prior:
            lines.append(f"Quarter on quarter · Revenue {_growth(latest.revenue, prior.revenue):+.1f}% · "
                         f"Net profit {_profit_change(latest, prior)}.")
        if data.missing:
            lines.append("Excluded incomplete columns · " + ", ".join(map(str, data.missing)) + ".")
        effect = persistence(view)
        if effect:
            lines.append(f"Against {effect['reference']}, the margin gap is {effect['gap']:+.2f} pp. "
                         f"The original shift remains open across {effect['fraction']:.1%} of the "
                         "0.20–0.50 pp tolerance range. This measures rule sensitivity.")
        lines += ["", "Net profit may include minority interests. The historical owner-margin "
                  "learner uses a different accounting measure."]
    else:
        lines.append("Financials unavailable. Check the symbol and provider coverage.")
    lines.extend(["", "## Market context", ""])
    if market:
        stale = (view.observed.date() - market.end).days > 7
        lines.append(f"[TejHQ · NSE close]({market.source}) · {market.end} · ₹{market.close:,.2f}")
        if stale:
            lines.append("Stale price. Market movement withheld.")
        elif market.change20 is not None:
            lines.append(f"20-observation price change {market.change20:+.2f}%. "
                         "Raw closes can reflect splits, bonuses and dividends.")
            if market.volume_ratio is not None:
                lines.append(f"Last volume was {market.volume_ratio:.2f}× the preceding 20-observation average.")
        else:
            lines.append("Fewer than 21 usable closing observations.")
    else:
        lines.append("Price feed unavailable. " + view.issues["prices"])
    lines += ["", "## Recent news · 7 days", ""]
    audit = news_evidence(feed, view.observed)
    if metrics.get("bank"):
        lines.append("Headlines provide context only. No bank forecast is made.")
    else:
        lines.append(("News skipped · " if audit["original"] is None else "News vote · ") + audit["summary"]["reason"])
    if feed:
        items = selected(feed.items)
        label_for = {None: "Abstain", 0: "Stable", 1: "Up", -1: "Down"}
        if not metrics.get("bank"):
            lines += [f"Current news vote · {label_for[audit['original']]} · "
                      f"{audit['hours']}-hour trial · {label_for[audit['trial']]}. {audit['reason']}", ""]
        lines.append(f"[Google News India RSS]({feed.source}) · Showing {len(items)} of "
                     f"{len(feed.items)} retained headlines · {feed.duplicates} duplicates grouped · "
                     f"{feed.excluded} excluded.")
        lines.append("")
        for i, item in enumerate(items, 1):
            when = item.published.astimezone(IST)
            lines.append(f"{i}. **{item.topic} · {item.signal}** · {when:%d %b %Y %H:%M} IST · "
                         f"{_safe(item.publisher)} · [{_safe(item.title)}]({item.url})")
            row = audit["rows"][i - 1]
            if not metrics.get("bank"):
                lines.append(f"   Trial · {row['reason']} {row['check']}")
            lines.append("   " + _story_line(insight["stories"][i - 1]))
        lines += ["", "Labels use headline text only. Check the linked reporting and company disclosures."]
        if insight["others"]:
            lines += ["", "## Extra headlines by relevance · outside the forecast", ""]
            for i, extra in enumerate(insight["others"], 1):
                lines.append(f"{i}. [{_safe(extra['title'])}]({extra['url']}) · {_story_line(extra['review'])}")
    else:
        lines.append(view.issues.get("news", "News unavailable."))
    if view.articles or view.issues.get("articles"):
        lines += ["", "## Permitted local articles · research only", ""]
        for i, row in enumerate(view.articles, 1):
            lines.append(f"{i}. {row['signal']} · {_story_line(row)}")
        if view.issues.get("articles"):
            lines.append(view.issues["articles"])
    if cases is None and data and not data.financing and data.bank is None:
        from .amounts import archives
        from .events import follow_all
        from .learn import last_cutoff
        cutoff = last_cutoff(view.observed)
        cases = follow_all(archives(cutoff, symbol=view.symbol), cutoff.isoformat(), symbol=view.symbol)
    for case in cases or ():
        lines += ["", "## Reviewed event · " + case["event"], "",
                  f"[{case['period']}]({case['source']}) · ₹{case['signed_cr']:+,.2f} crore · "
                  f"{case['scale_pct']:+.3f}% of operating revenue.",
                  f"{case['material']} material quarter(s) in the initial direction · {case['status']}.",
                  "Year-on-year owner-margin gaps include all business changes. Attribution is unknown."]
        for p in case["path"]:
            lines.append(f"- {p['period']} · {p['gap']:+.3f} pp · {p['status']}")
    lines += ["", "Personal research snapshot. No price target or trade instruction. "
                  "Tracked calls require independent owner results for grading."]
    return "\n".join(lines)


def _story_line(row):
    source = row["source"]
    impact = row["impact"]
    extra = ""
    if impact.get("schedule"):
        extra = " Even delivery by quarter (₹ crore, 50% / 100% fulfilled) · " + ", ".join(
            f"Q{q['quarter']} {q['half_cr']:.2f} / {q['full_cr']:.2f}" for q in impact["schedule"])
    elif "half_pp" in impact:
        extra = f" Half recognised at unchanged sales would move margin by {impact['half_pp']:.4f} pp."
    return (f"Relevance {row['relevance']}/100 · {source['label']} {source['host']} · "
            f"{row['horizon']}. {row['caution']} {impact['reason']}{extra}").strip()
