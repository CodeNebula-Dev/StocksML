# 01 · Source

[StocksML](README.md) / Phase 1 · [Original vocabulary](Pre.md) · [Next — Parameters](02-Parameters.md)

**First exercise.** Imagine reading a March earnings report on 31 March. Could you have known those numbers then? For the Infosys example the answer is no. The reporting period had ended, but the board considered the results on 17 April. The [consolidated filing](https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_85350_17042025233634_iXBRL_WEB.html) distinguishes the two dates. Getting this wrong would let the model see the future.

## Learn to read one business

1. **Income statement.** Start with revenue from operations. Follow expenses, other income and tax to profit. Check how much belongs to the parent’s shareholders. Compare the same quarter last year and the immediately preceding quarter.
2. **Balance sheet.** Locate assets, liabilities, shareholders’ equity, cash, borrowings and leases at the reporting date. These are balances at an instant. Adding four quarterly balance sheets would count the same capital repeatedly.
3. **Cash flow statement.** Compare operating cash flow with profit over the same period. Check receivables, taxes and capital expenditure before deciding whether a change can last.
4. **Market record.** Find the share price, volume and benchmark for the relevant session. A ₹100 share can represent a larger company than a ₹1,000 share. Multiply price by outstanding shares to compare market capitalisation.
5. **News and disclosures.** Identify the new fact, the earlier expectation and the business variable it might change. Write down the strongest alternative explanation.

This joins the fundamental, technical and quantitative approaches in [Pre](Pre.md). The first two suggest explanations. Quantitative testing measures whether the proposed explanations have worked on unseen dates. [SEBI’s introduction to fundamental and technical analysis](https://investor.sebi.gov.in/tech_fund_analysis.html) is a useful first reading.

## Where to look

| Need | Starting point | Record or verify |
| --- | --- | --- |
| Company facts | [NSE results](https://www.nseindia.com/companies-listing/corporate-filings-financial-results), [company announcements](https://www.nseindia.com/companies-listing/corporate-filings-announcements) and the issuer’s investor relations page | Original filing, publication time, corrections, accounting basis, consolidated scope and units. See the [three issuer documents](03-Case-Study.md). |
| Daily market history | [NSE reports](https://www.nseindia.com/all-reports) for reference and [historical data products](https://www.nseindia.com/static/market-data/eod-historical-data-subscription) for access evaluation | Security, exchange, series, session, open, high, low, close, traded shares and value. Identify raw and adjusted fields. |
| Dividends, splits and bonuses | [NSE corporate actions](https://www.nseindia.com/companies-listing/corporate-filings-actions) and issuer notices | Announcement time, ex-date, amount or ratio and security affected. A proposed dividend and a paid dividend are different events. |
| Benchmark | [Nifty Indices historical reports](https://www.niftyindices.com/reports) and [total return methodology](https://www.niftyindices.com/resources/index-concepts/total-return-index) | Select **Nifty 50 Total Returns Index** for returns including reinvested dividends. Keep the same dates and return convention on both sides. |
| Constituents and identity | [Nifty 50 index page](https://www.niftyindices.com/indices/equity/broad-based-indices/NIFTY--50), dated change notices and security records | Keep membership intervals, delistings, symbol changes and ISIN history. An ISIN identifies a security. Map it to a stable internal company ID over time. |
| News and expectations | Issuer statements, an independent report such as [this dated example](https://www.business-standard.com/companies/quarterly-results/infosys-q4fy25-results-it-major-reports-125041700760_1.html), then a licensed archive for scale | Publisher, author, original and updated times, URL, security, claim, comparison period and supporting source. Record missing coverage. |

**Access matters before automation.** [NSE website terms, clauses 8–9](https://www.nseindia.com/static/nse-terms-of-use) restrict reuse and prohibit systematic or automated collection from the website. Use the links for manual research. Verify permission for storage, historical replay, model training and redistribution separately. Use synthetic test records while access is unresolved.

The [on-demand review](Docs/08-Automated-Data-and-News.md) reads one company's quarterly table, daily price history and recent RSS headlines. Treat [Screener data](https://www.screener.in/guides/terms/) as temporary personal viewing. Check the [TejHQ interface](https://github.com/tejhq/tej-sdk-py/blob/master/README.md) and publisher permissions before any broader use. A ticker request does not create a filing archive or establish rights to build one. The paper still needs a permitted historical source with version and first-availability records.

## How a fact enters a report

Use one row per fact and version. Keep original values and units beside the converted values. Store timestamps with their timezone and display Indian market times in IST (`Asia/Kolkata`).

| Record | Minimum fields |
| --- | --- |
| Identity | `company_id`, `security_id`, `isin`, `symbol`, `exchange`, `valid_from`, `valid_to` |
| Observation | `metric`, `period_start`, `period_end`, `scope`, `accounting_basis`, `value`, `unit`, `currency` |
| Evidence | `source_url`, `page_or_table`, `version`, `published_at`, `first_seen_at`, `retrieved_at`, `time_precision` |
| Decision | `as_of`, `available_at`, `eligible`, `exclusion_reason`, `formula_version` |

**Worked conversion.** The [INFY consolidated exchange record](https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_85350_17042025233634_iXBRL_WEB.html) reports FY25 operating revenue in rupees. Divide 1,629,900,000,000 by 10,000,000 to get **₹162,990 crore**. The [standalone record](https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_85349_17042025233035_iXBRL_WEB.html) gives ₹136,592 crore. Both are valid. Use the consolidated value for the group comparison.

### What was knowable at the time?

- **Proposed daily cutoff** is 18:00 IST on each NSE trading day. Use information available by that time. A later story waits for the following cutoff. Use an exchange calendar for holidays.
- **Live collection.** A version becomes usable at the later of its public release and the time our pipeline first captured it. Record the actual processing delay.
- **Historical reconstruction.** Use a verifiable archived version and release time plus a documented delay assumption. Keep today’s retrieval time separate. If only a publication date is reliable, defer to the next trading day’s cutoff and exclude from precise event timing. If the version or date is unverified, keep it for reading only.
- **Corrections.** Append a new version with its own time. A past report must still reproduce the old version. Recompute each derived value only after all its inputs are eligible.

## Turn news into a testable claim

For each event, keep one event ID and link all coverage. Store the affected company, event type, metric, period, comparison basis, previous expectation and its source, new value, possible effect, uncertainty and next check. Example event types include results, guidance revisions, contract wins, regulation and management departures.

1. **Extract the claim.** “Profit increased” needs a base period. “Strong orders” needs a value, expected delivery window and an indication of how much is new business.
2. **Verify and group.** Compare with the original disclosure. A syndicated story adds a source link. A later change in guidance creates a new event linked to the earlier one.
3. **Assess surprise.** Compare actuals only with an expectation recorded before release, in the same units and scope. If unavailable, mark surprise unknown. A positive growth rate alone cannot establish a beat.
4. **Specify the link.** For example, a contract could lift revenue over several years while upfront hiring lowers next-quarter margins. Identify the next filing that could confirm either effect.
5. **Keep facts and interpretation separate.** Distinguish a reported figure, management’s projection, a journalist’s interpretation and our hypothesis. A missing feed, no relevant event and mixed evidence are three distinct states.

## Practical check

Cover the [worked answers](03-Case-Study.md) and try three tasks. Convert one filing into crore, compute growth using both possible comparison periods, and decide which article version could enter a report dated 17 April 2025. If the answer changes when later news is added to the archive, identify the timestamp or version that leaked.
