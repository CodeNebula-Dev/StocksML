# 17 · Which numbers are measured and which are predicted?

[StocksML](../README.md) · [The original eight measures](16-Parameter-Engine.md) · [Forecast rules](10-Automated-Feedback-and-Outcomes.md) · [Paper](../research/Manuscript.md)

**The eight cards in Parameters describe evidence we already have.** For eligible non-financial companies, the dashboard forecasts how owner profit per ₹100 of operating revenue will change. The separate [EPS engine](18-Adaptive-EPS.md) estimates next quarter's consolidated diluted earnings per share.

| What you see | Where it comes from | When we can check it |
| --- | --- | --- |
| EPS, P/E, P/B, ROE, ROCE, debt/equity, annual profit margin and three-year sales growth | Reported figures, provider values, labelled approximations and a recent close where needed | Now, against the underlying statements and price |
| Business judgement | Rules interpreting the available evidence and explaining conflicting signals | Now, by tracing each calculation and source |
| Owner-margin forecast | The combined Business, Market and News votes, where available | Later, using eligible results for both the reference quarter and the next quarter |
| Quarterly diluted EPS forecast | Four consecutive diluted EPS results and company-specific weights | After the next comparable eligible EPS disclosure |
| [Operating revenue and net profit forecasts](19-Quarterly-Forecasts.md) | Four consecutive consolidated amounts per target in ₹ crore | When the respective three-month result becomes eligible |
| Learned weights | Earlier errors for that same company | After a forecast is graded |
| Bank measures | Bank disclosures and comparable balances | Now, against the bank's statements. Banks get no forecast or learning update. |

The word **parameter** has two uses here. In [Pre](../Pre.md) it means a financial measure to inspect. In machine learning a learned parameter is a value such as the influence of News. Changing that influence affects later predictions. It leaves every earlier reported figure unchanged.

## What would count as a correct forecast?

Suppose the owners earned ₹100 crore on operating revenue of ₹1,000 crore. The quarter's owner margin was 10%. Let $P_t$ be profit attributable to owners of the parent and $R_t$ be revenue from operations for quarter $t$.

$$
m_t = 100 P_t/R_t, \qquad \Delta m = m_{t+1}-m_t.
$$

| If the next quarter reports… | Change from 10% | Observed class |
| --- | ---: | --- |
| ₹105 crore on ₹1,000 crore | +0.50 percentage points | Up |
| ₹103 crore on ₹1,000 crore | +0.30 percentage points | Stable |
| ₹95 crore on ₹1,000 crore | −0.50 percentage points | Down |

The boundaries belong to Up and Down. Stable requires an absolute change strictly below 0.50 percentage points. If the saved call was Up, only the first of these three outcomes agrees. These are example outcomes. The owner-margin model gives a direction and leaves the exact margin unknown.

**Why can two margin numbers differ?** The annual card covers a full year and may use group profit as a proxy. The Business vote compares the latest quarterly net margin with the same quarter last year. The actual outcome compares two consecutive quarters using verified owner profit. The annual card has no vote of its own. The [numerical research replay](../Model/README.md) separately estimates a margin level from historical filings.

The price slider is a what-if exercise. Moving it by 10% scales P/E and P/B by 10% while holding the denominators fixed. No future price or return is inferred.

## A bank with improving loan quality and a reason for caution

Open **Learning example → Parameters → Try the bank example**. Meadow Bank is fictional. Its loans grew faster than its deposits. At the same time a smaller fraction of its loan book was classified as troubled. Investigate where the extra funding came from, what it cost and whether the bank wrote off bad loans. The ratios alone cannot identify the cause.

The amounts below are in ₹ crore. For the exercise the latest observation ends on 31 March 2026. The comparison ends on 31 March 2025. The annual income figures cover twelve months. Balance figures describe a single date. See the [input file](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/example-bank.json).

| Measure | Calculation for the latest period | Prior → current | How to read it |
| --- | --- | --- | --- |
| Gross NPA | 100 × gross non-performing advances / gross advances = 100 × 180 / 9,200 | 2.50% → 1.96% | The share of troubled loans fell. Check write-offs and the growth of the denominator. |
| Net NPA | 100 × net non-performing advances / net advances = 100 × 54 / 9,074 | 1.02% → 0.60% | Less exposure remains after the applicable deductions. Use the disclosed net amounts. |
| Provision coverage ratio (PCR) | 100 × provisions against bad loans / gross bad loans = 100 × 126 / 180 | 60% → 70% | More provision for each ₹100 of troubled loans. Compare consistent write-off conventions. |
| Capital to risk-weighted assets ratio (CRAR) | 100 × eligible capital / risk-weighted assets = 100 × 1,275 / 8,500 | 16% → 15% | Capital grew, yet risk-weighted assets grew faster. Check the applicable requirements separately. |
| Net interest margin (NIM) | 100 × (interest earned − interest paid) / average interest-earning assets = 100 × (1,080 − 672) / 12,000 | 3.50% → 3.40% | Net interest income rose from ₹350 crore to ₹408 crore. Income per ₹100 of earning assets fell. |
| Return on assets (ROA), proxy | 100 × annual net profit / average of opening and closing assets = 100 × 182 / ((13,000 + 15,000) / 2) | 1.20% → 1.30% | Profit rose relative to average assets. The two balances approximate the period average. |
| Loan growth | 100 × (current advances / advances a year earlier − 1) = 100 × (9,200 / 8,000 − 1) | 8.11% → 15% | The bank expanded lending. Compare the funding behind that growth. |
| Deposit growth | 100 × (current deposits / deposits a year earlier − 1) = 100 × (11,000 / 10,000 − 1) | 5.26% → 10% | Deposit growth trails loan growth by 5 percentage points. This gap compares rates, so it cannot quantify a cash shortfall. |

The prior growth rates use March 2024 advances of ₹7,400 crore and deposits of ₹9,500 crore. Because the two growth rates start from different bases, the ₹ amounts tell a separate story. Loans increased by ₹1,200 crore and deposits by ₹1,000 crore. Other asset, liability and capital movements are needed to reconcile the balance sheet.

**Definition sources.** The gross and net ratios use their respective advance bases. [RBI asset classification circular, Annex 1](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/74MIR010714FL.pdf#page=85) The simple coverage measure requires consistent treatment of provisions and write-offs. [RBI provisioning circular, §5.10](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/74MCIR010710_F.pdf#page=33) Capital is compared with risk-weighted exposures. [RBI glossary](https://www.rbi.org.in/scripts/Glossary.aspx) The annual NIM denominator is average interest-earning assets. The RBI basis for ROA uses average working funds over the year. Our two-balance estimate is labelled **Proxy**. [RBI commercial bank disclosures, business ratios](https://rbi.org.in/SCRIPTs/BS_ViewMasDirections.aspx?id=13143) These references explain definitions. StocksML performs no regulatory compliance test.

## How a review reaches its conclusion

1. **Verify identity and scope.** The provider page must match the NSE symbol. The current bank heuristic requires the separate word “Bank” in the company name and a financing-profit or gross-NPA row. It can miss banks with other naming or table conventions. Other recognised financing companies stay outside the industrial ratios and forecasts. Prefer the bank's standalone table when it is at least as current as the consolidated one. Keep one scope throughout the review.
2. **Match dates.** Use quarter-end bad-loan ratios, coverage and capital, annual NIM and ROA, and same-date year-over-year loan and deposit balances. If an interim date lacks a prior-year column, use the latest matching financial year-end pair and label the fallback. A missing cell stays missing. No interpolation, zero filling or mixing March with September.
3. **Check age.** The project allows 155 days from a quarter end, 245 days from an interim balance date and 550 days from a full year-end. These are observation limits selected for this prototype. The comparison column uses the same date a year earlier. The tool withholds a comparison between reported ROA and a two-balance proxy.
4. **Compute and explain.** Prefer directly supplied percentages. Otherwise calculate from the displayed components. Missing inputs or invalid denominators exclude that measure. A provider's financing margin cannot substitute for NIM. Lower gross or net NPA and higher PCR, CRAR, NIM or ROA support the descriptive review. Opposite moves prompt caution. Non-positive NIM, CRAR or ROA also prompt caution. An unchanged reading is neutral unless the non-positive check applies.
5. **Compare funding.** If both growth rates exist, subtract deposit growth from loan growth. A positive gap raises a funding question. A zero or negative gap alone establishes no benefit. Favourable changes alongside a caution produce **Mixed bank signals**. With only favourable changes or only cautions the headline reflects that direction. If neither is present, the headline reports limited evidence. Incomplete or stale quarterly history can take precedence over that headline.
6. **Keep the model separate.** No bank headline, ratio or news item issues a direction call or changes the learned weights. The example verifies arithmetic and interpretation. Predictive skill remains untested.

## When the public table is incomplete

The current [Screener](https://www.screener.in/) page may omit required components. A manual coverage check of standalone HDFCBANK, ICICIBANK and SBIN returned four usable cards for each. These were both NPA ratios, an ROA proxy and deposit growth. March 2025 and March 2026 were the matched balance dates because a September 2025 comparison was missing. Coverage varies as pages change. None of these observations enters the paper's forecast sample.

For additional coverage, save a locally reviewed file under `data/private/banks/<NSE_SYMBOL>.json` using the [example structure](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/example-bank.json). Replace all fictional inputs, including the source and dates. This optional step requires reading the original disclosure. StocksML does not authenticate it.

- Supply the exact symbol and scope, `INR_crore`, an HTTPS source and the date the entire snapshot became available. Use ISO quarter ends strictly before that release date. Future releases are rejected.
- Include three tables. In `quarters` use stated percentages `gnpa`, `nnpa`, `pcr`, `crar` or their raw components. In `years` use stated `nim`, `roa` or annual amounts. The `earning_assets` field is a period average. In `balances` use point-in-time `assets`, `loans` and `deposits`. Enter 3.4 for 3.4%. Use consistent definitions across dates.
- The latest quarter must match the latest usable provider quarter. Annual and balance tables must be at least as current as their provider counterparts. A valid local snapshot replaces the entire bank table set. Omitted values stay unavailable. A rejected snapshot gives a warning and preserves provider coverage.
- Reproduce the calculation checks with `python3 -m unittest discover -s tests -p 'test_banking.py'`. The tests use fictional data and temporary files.

## Which figures have separate forecasts?

The [first numerical target](18-Adaptive-EPS.md) predicts quarterly diluted EPS. The [Infosys replay](../reports/EPS-Infosys.md) compares adaptive weights and four alternatives on identical targets. The [expanded study](../reports/Quarterly-Comparison.md) covers EPS, revenue and owner profit across three companies. These records stay separate from the owner-margin trial.
