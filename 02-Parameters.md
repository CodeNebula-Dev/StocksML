# 02 · Parameters

[StocksML](README.md) / [Source](01-Source.md) / [Worked calculations](03-Case-Study.md)

Read a ratio as an answer to a question. A high return on equity could reflect a profitable operation, a smaller equity base after a buyback, or more borrowing. Inspect the numerator and denominator before drawing a conclusion.

## Five questions from Pre

| Question | Start with | What else could explain the figures? |
| --- | --- | --- |
| Growth | Revenue, diluted EPS and their growth rates | An acquisition lifted revenue while dilution reduced growth per share. |
| Profitability | Net margin, ROE and ROCE | A tax refund lifted net profit without improving operations. |
| Financial strength | Debt, lease obligations, cash conversion and liquidity | Cash is tied up in receivables or debt is due soon. |
| Valuation | P/E, P/B, company history and comparable peers | Earnings are temporarily high or the share price assumes unusually fast growth. |
| Risk | Volatility, drawdown, traded value and dated adverse events | Low recent volatility hides a concentrated customer base or an unresolved dispute. |

## Eight core measures

The [automated engine and worked examples](Docs/16-Parameter-Engine.md) show where the live provider differs from the definitions below. The **Parameters** tab identifies the source, calculation, comparison year, missing inputs and effect on the current judgement.

These are the project’s initial calculation choices for non-financial companies. Use consolidated Indian Accounting Standards (Ind AS) results in INR. Start with full financial years. For quarterly monitoring, keep quarter-only, year-to-date, full-year and trailing twelve-month (TTM) data distinct.

| Measure | Calculation | Interpretation and safeguards |
| --- | --- | --- |
| **EPS** · earnings per share | Use reported diluted EPS in ₹. It reflects earnings available to ordinary shareholders, adjusted for dilution, divided by weighted average diluted shares. | Check the share count, buybacks and splits. Retain basic EPS separately. Use the reported annual figure where possible. |
| **P/E** · price to earnings | Share price ÷ diluted EPS for the latest known twelve months, in multiples (×). | Compare with the company’s past and similar firms. With zero or negative earnings, mark the multiple not meaningful. |
| **P/B** · price to book | Share price ÷ (ordinary equity attributable to owners ÷ period-end ordinary shares outstanding). | Use consistent share units. Flag non-positive book value. Internally built software and expertise may be poorly represented in book value. |
| **ROE** · return on equity | Annual profit attributable to ordinary owners ÷ average opening and closing ordinary equity × 100. | Compare with leverage and changes in equity. Flag negative or near-zero equity. |
| **ROCE** · return on capital employed | (Profit before tax + finance costs) ÷ average opening and closing capital employed × 100. Here capital employed = total assets − current liabilities. | This EBIT proxy includes other income. Investigate unusual gains and keep one definition across peers. Skip non-positive capital employed. |
| **Debt-to-equity** | Current and non-current interest-bearing borrowings, including current maturities once, ÷ total equity. Show a second version adding lease liabilities. | Report as ×. Flag non-positive equity. Keep trade creditors separate. Check maturity dates and cash available to service debt. |
| **Profit margin** | Profit attributable to owners ÷ revenue from operations × 100. We call this **owner net margin** throughout. | Keep operating margin separate. Use percentage points for differences between two margins. Exclude zero or negative revenue. |
| **CAGR** · compound annual growth rate | `100 × ((end / start)^(1 / years) − 1)`. Start with three-year revenue CAGR, then test EPS. | FY22 to FY25 spans three intervals. Require comparable, positive endpoints and show intervening years. Flag losses and turnarounds separately. |

These definitions make our choices explicit where providers differ. See [ACCA’s explanation of ratio analysis](https://www.accaglobal.com/uk/en/student/exam-support-resources/fundamentals-exams-study-resources/f2/technical-articles/ratio-analysis.html) and [Infosys’ EPS calculation, note 2.23](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/consolidated/consol-fy25-annual-finstatement.pdf).

### Keep calculations comparable

- Use the same quarter last year for **year-over-year** growth and the immediately previous quarter for **quarter-over-quarter** growth. With a positive base, growth is `100 × (current / base − 1)`. For a loss or zero base, report the absolute change and whether profit crossed zero.
- Add four non-overlapping quarters for TTM flows such as revenue. Use the latest available balance sheet for stocks such as debt. For TTM EPS, document a consistent diluted share basis. A sum of four comparable, split-adjusted quarterly EPS values is an approximation. Flag material share-count changes and reconcile to annual EPS.
- Match quote and per-share figures on the same share basis. For example, a two-for-one split halves the comparable per-share earnings and price. A dividend-adjusted historical price belongs in return analysis. Use the actual contemporaneous quote for valuation.
- Start with same-industry peers and each firm’s own history. Banks and insurers need sector-specific definitions before inclusion. Retain nulls with reasons such as `not_published`, `not_meaningful` or `scope_mismatch`. A verified zero is different from missing data.

## Additional evidence worth testing

| Signal | First reproducible definition | Why check it? |
| --- | --- | --- |
| Cash conversion | Operating cash flow ÷ total group profit after tax for a matching year, when profit is positive | Tests whether reported profit turned into cash. Inspect taxes and working capital over several years. |
| Free cash flow | Operating cash flow less cash purchases of fixed assets and intangibles, recording purchases as positive outflows | Shows what remains after capital spending. Keep acquisition spending separate. |
| Momentum | Stock total return over the previous 5, 20 or 63 sessions minus Nifty 50 total return over the same sessions | Separates recent relative strength from a broad market rise. |
| Relative volume | Current split-comparable traded shares ÷ median over the prior 20 completed sessions, excluding today | Highlights unusual activity. Check for splits, index changes and block trades. |
| Volatility | Sample standard deviation of the last 20 daily total returns × √252 | Estimates annualised variability by convention. It says little about the direction of the next move. |
| Liquidity | Median daily rupee value traded over 20 sessions, plus bid–ask spread when available | Helps assess whether transaction costs could overwhelm a short-term effect. |
| Drawdown | Current total-return level ÷ highest level in the last 252 sessions including today − 1 | Shows the decline from a recent peak. A higher historical peak outside the window is excluded. |
| News and guidance | Unique verified events by type and age, guidance revision and surprise where a dated prior estimate exists | Identify a possible source of impact. Tag repeat coverage and keep missing archive coverage explicit. |
| [Remaining impact](05-Measuring-Impact.md) | Compare the current level with a stated reference level and separately with the preceding observation. Track the gap over comparable periods. | A zero recent change can coexist with a lasting benefit or cost. Record the gap in the original units, or percentage points for margins. Check other explanations before attributing it to an event. |

Require complete windows for the first version. Use trading sessions and record the data cutoff. A bullish or bearish view is an interpretation to test. Feeding our own judgement back as a fact would make the test circular.

## A useful challenge

Suppose earnings per share rise 10%, but the P/E falls from 25× to 20×. The price changes by `1.10 × 20 / 25 − 1 = −12%` before dividends. Separate business growth from the price someone is willing to pay for it. Now try the [historical case](03-Case-Study.md).
