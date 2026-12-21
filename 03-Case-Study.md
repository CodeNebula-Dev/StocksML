# 03 · Infosys and the impact on profitability

[StocksML](README.md) / [Parameters](02-Parameters.md) / [Implementation plan](04-Implementation-Plan.md)

**How much did Infosys earn for shareholders per ₹100 of sales in the March 2025 quarter?** First examine the figures and decide how much evidence there is for a lasting shift in profitability. Then compare your reading with two headlines about the same results.

This is a retrospective teaching exercise. It combines documents read later, including annual accounts and a later peer release. Only the timeline exercise tests what could have been available at a specific cutoff. None of the calculations constitutes a live forecast.

## 1 · Reconstruct the earnings event

Use the [Infosys audited consolidated results, pages 12–13](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12). All amounts below are ₹ crore. Calculate percentage changes before rounding.

| Measure | Mar 2024 | Dec 2024 | Mar 2025 | vs Mar 2024 | vs Dec 2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Revenue from operations | 37,923 | 41,764 | 40,925 | +7.92% | −2.01% |
| Profit attributable to owners | 7,969 | 6,806 | 7,033 | −11.75% | +3.34% |

- **Year over year** uses `100 × (7,033 / 7,969 − 1)`. The March quarter earned less than a year earlier.
- **Quarter over quarter** uses `100 × (7,033 / 6,806 − 1)`. Profit rose from December even as revenue fell.
- **Whose profit?** Total group profit was ₹7,038 crore. ₹5 crore belonged to non-controlling interests. This explains why two numbers from the same filing can both be valid.
- **What else changed?** Note 1(d) records ₹1,916 crore of interest on tax refunds in the March 2024 quarter and ₹328 crore in March 2025. That makes the earlier comparison unusually demanding. These are pre-tax amounts. Subtracting them directly from after-tax profit would distort the comparison.

### What did this mean per ₹100 of sales?

Use the figures above to calculate `100 × profit attributable to owners / revenue from operations`. This measures how much the business earned for shareholders per ₹100 of sales. Dividends paid to shareholders are a separate measure.

| Quarter | Profit per ₹100 of sales |
| --- | ---: |
| March 2024 | ₹21.01 |
| December 2024 | ₹16.30 |
| March 2025 | ₹17.19 |

**Independent reading.** Using the unrounded ratios, the business earned ₹0.89 more per ₹100 of sales than in December and ₹3.83 less than in March a year earlier. The choice of reference period matters. The tax-refund disclosure complicates the annual comparison, and a single quarter of recovery gives us little evidence of a lasting shift. Compare operating margins, tax expense and cash generation over subsequent quarters as they become available.

Record this reading before opening the coverage below. The headlines are useful for understanding how people framed the result. The numbers and their limitations form the basis of our view.

## 2 · Replay the news without hindsight

Keep one earnings event, `INFY-FY25-Q4-RESULTS`, with separate claims for each measure and comparison period. Times below are IST.

| Evidence | What the system should do |
| --- | --- |
| 31 Mar 2025 · reporting period ends | Exclude the results. The reporting date says which period was measured. |
| 17 Apr · 16:10 · [board meeting ends](https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_85350_17042025233634_iXBRL_WEB.html) | Record board approval separately. Meeting end alone cannot establish when a particular document reached the public. |
| 17 Apr · [issuer guidance](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/ifrs-inr-press-release.pdf#page=1) | Management expected 0–3% FY26 revenue growth in constant currency. Store that as a projection. Keep it separate from reported INR growth. Apply the date-only rule until timing is verified. |
| 17 Apr · 16:33 first published, 18 Apr · 11:47 updated · [Business Standard](https://www.business-standard.com/companies/quarterly-results/infosys-q4fy25-results-it-major-reports-125041700760_1.html) | The available article highlights the year-over-year decline. Its revised text cannot enter a 17 Apr 18:00 report. The original version would need its own archived copy and availability time. |
| 21 Apr · 17:06 · [PTI via Business Standard](https://www.business-standard.com/companies/news/infosys-stock-jumps-on-q4-profit-uptick-adds-12-563-cr-in-valuation-125042100827_1.html) | The later report emphasises the sequential increase. Link it to the same earnings event. Its observations about the share price belong to 21 Apr. |

**Comparison after recording the view.** Each headline highlights one comparison period. Neither establishes how long the improvement will last or whether earnings beat expectations. We lack a verified prior consensus in this exercise.

**Test for the future news tool.** Repeating either article ten times must leave the earnings event count at one. Removing the comparison labels should cause the system to flag an ambiguous claim. The original filing wins if an article’s figures conflict with it.

## 3 · Compare three businesses using the same definitions

Use the consolidated Ind AS financial years ending 31 March 2024 and 31 March 2025. The first two columns of figures run from FY24 to FY25 in ₹ crore. Margin is owner profit divided by revenue. The company links lead to the source tables.

| Company | Revenue | Owner profit | Revenue growth | Profit growth | Owner margin FY24 → FY25 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Infosys](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12) | 153,670 → 162,990 | 26,233 → 26,713 | 6.06% | 1.83% | 17.07% → 16.39% |
| [TCS](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 240,893 → 255,324 | 45,908 → 48,553 | 5.99% | 5.76% | 19.06% → 19.02% |
| [HCLTech](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2025.pdf#page=22) | 109,913 → 117,055 | 15,702 → 17,390 | 6.50% | 10.75% | 14.29% → 14.86% |

**What stands out?** All three grew revenue by about 6%. TCS had the highest ending margin. HCLTech had the fastest profit growth and the lowest ending margin. Infosys’ margin fell by 0.68 percentage points. Each answers a different question. A return comparison still needs the prices paid, distributions and subsequent outcomes.

**Timing trap.** [HCLTech announced results on 22 April](https://www.hcltech.com/en-us/press-releases/hcltech-delivers-another-year-industry-leading-growth). Its FY25 figures cannot appear in an Infosys judgement dated 17 or 21 April.

## 4 · Rebuild the eight Infosys parameters

Use the [FY25 consolidated statements](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/consolidated/consol-fy25-annual-finstatement.pdf) for the balance sheet, income, cash flow, outstanding shares in note 2.12 and diluted shares in note 2.23. The starting revenue for CAGR comes from the [FY22 income statement](https://www.infosys.com/investors/reports-filings/quarterly-results/2021-2022/q4/documents/consolidated/consol-fy22-annual-finstatement.pdf#page=3).

For the two price ratios only, use the **₹1,449 NSE quote** in the [21 April report](https://www.business-standard.com/companies/news/infosys-stock-jumps-on-q4-profit-uptick-adds-12-563-cr-in-valuation-125042100827_1.html) as an illustrative price. This is a press quote. A backtest requires a verified market series. Rupee amounts and share counts below are both in crore, so dividing them produces rupees per share.

| Parameter | Arithmetic | Result |
| --- | --- | ---: |
| Diluted EPS | 26,713 ÷ 415.2051184 weighted diluted shares | ₹64.34 |
| P/E | 1,449 ÷ 64.34 | 22.52× |
| P/B | 1,449 ÷ (95,818 ÷ 414.3607528 period-end shares) | 6.27× |
| ROE | 26,713 ÷ average of 88,116 and 95,818 | 29.05% |
| ROCE | (37,608 + 416) ÷ average of (137,814 − 38,794) and (148,903 − 42,850) | 37.08% |
| Debt-to-equity | No outstanding borrowings per liquidity disclosure. Including leases gives (5,772 + 2,455) ÷ 96,203 | 0.00× excluding leases, 0.086× including leases |
| Owner net margin | 26,713 ÷ 162,990 | 16.39% |
| Three-year revenue CAGR | (162,990 ÷ 121,641) raised to ⅓, minus 1 | 10.25% |

**Cash check.** Operating cash flow divided by total group profit rose from `25,210 / 26,248 = 0.96×` to `35,694 / 26,750 = 1.33×`. The cash flow statement also shows lower cash taxes. Check whether the improvement persists across several years.

**Price sensitivity.** Suppose diluted EPS grew 10% over a year and the market then paid 18×. The implied price would be `₹64.34 × 1.10 × 18 = ₹1,273.93`, about **12.08% below** the illustration price before dividends. The growth rate and exit multiple are hypothetical. This is the core idea from [Pre](Pre.md) in numbers.

## 5 · What the first report should say

| Horizon | Assessment from this exercise | What would help distinguish the explanations? |
| --- | --- | --- |
| 1 and 5 sessions | **Insufficient evidence for direction.** A later story describes a move that has already occurred. | A verified pre-release expectation, original timestamps, same-session market and sector returns, volume and trading costs. |
| About 3 months | **Persistence is uncertain.** Owner margin recovered 0.89 percentage points from December. How much of that reflects recurring operations remains open. | Check the next quarter’s revenue, operating margin, other income and tax expense. |
| 1 and 3 years | **Strong FY25 cash conversion, with valuation risk.** Per-share growth and the exit multiple both matter. One year of ROE cannot establish durability. | Check rolling multi-year ROCE, reinvestment, dilution, contract conversion into revenue and the historical range of comparable valuations. |

**Forecast status for all three horizons** — untested. A reasoned account of past results can be useful even if it never predicts excess returns.

### Reusable research note

Copy this block into a new company note. Freeze it before looking at later outcomes.

```text
Company / NSE symbol / ISIN
Research cutoff with timezone / horizon / benchmark
Source links, versions, period, publication and availability times
Facts on growth, margins, cash, debt, valuation and market behaviour
Reference level and rationale / first observed effect / latest level and date
Magnitude and duration / who felt the impact / what persists or has faded
Plausible explanations / evidence for each / unresolved uncertainty
Independent view by horizon / relevance at this price / next measurement
Save the view above before opening earlier opinions or ratings
Separate comparison after saving / previous views / later observations
Forecast if validated, otherwise reason to abstain
Separate later evaluation ID / date outcome becomes observable
```
