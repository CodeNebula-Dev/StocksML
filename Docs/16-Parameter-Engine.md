# 16 · Eight financial measures and how they change a judgement

[Learning path](00-Start.md) · [Initial definitions](../02-Parameters.md) · [Working paper](../research/Manuscript.md) · [Infosys exercise](../03-Case-Study.md)

**Harbour Works is earning more on each share. Why is the judgement still mixed?** Its return on equity rose, but borrowings also increased relative to equity. The tool flags both observations. Before crediting the improvement to operations, check how the company financed it.

Open **Learning example → Parameters** before revealing the result. Expand **Calculation and checks** on a card to see its inputs. The example below uses the same [fictional statements](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/example-parameters.json) and a ₹386.40 closing price. The model never trains on this exercise.

## What is being measured?

All statement amounts are in ₹ crore. Share counts are in crore shares. Dividing one by the other cancels crore and gives rupees per share. A multiple such as 3.86× is a ratio. A margin of 10% means ₹10 of profit per ₹100 of revenue. Moving from 9% to 10% adds one **percentage point**.

The annual comparison uses years ending in March 2024 and March 2025. **Trailing twelve months (TTM)** means the latest twelve months available. In this example the TTM period ends in December 2025. The share price comes from January 2026. Distinguishing these dates explains why the P/E denominator differs from the annual EPS card.

| Item | FY24 | FY25 |
| --- | ---: | ---: |
| Revenue from operations | 3,000 | 3,200 |
| Profit attributable to ordinary owners | 270 | 320 |
| Dilution-adjusted profit | 270 | 320 |
| Weighted average diluted shares | 16 | 16 |
| Ordinary shares outstanding at year end | 16 | 16 |
| Closing ordinary equity and total equity, equal here | 1,400 | 1,600 |
| Assets | 2,500 | 2,800 |
| Current liabilities | 600 | 700 |
| Profit before tax | 350 | 400 |
| Finance costs | 28 | 40 |
| Interest-bearing borrowings excluding leases | 210 | 320 |
| Lease liabilities | 70 | 80 |

A profit or sale **accumulates over a period**. Equity is measured **at a date**. For a full-year return we average the opening and closing capital to approximate the capital available during the year. For book value per share we use the closing share count. Large transactions during the year can make the two-point average a poor approximation.

## 1. EPS · How much did each share earn?

Let $E_d$ be earnings adjusted for dilution and $N_d$ the weighted average diluted shares. Use reported diluted EPS if available. Otherwise use the matched adjusted numerator and denominator. [Ind AS 33, paragraphs 30–36](https://www.mca.gov.in/Ministry/pdf/IndAS33_2020_10112020.pdf#page=10)

$$
\mathrm{EPS}=\frac{E_d}{N_d}=\frac{320}{16}=₹20.00
$$

FY24 earned ₹16.875 per share. FY25 earned ₹20. The increase supports the annual judgement. With the same ₹320 crore earnings spread across 20 crore diluted shares, EPS would instead be ₹16. That would flag caution despite rising total profit. Check dilution, buybacks, splits and exceptional gains.

**Live data.** The public table gives annual EPS without establishing its dilution basis. The card labels it **Provider**. The reviewed file can supply diluted EPS or the two adjusted inputs.

## 2. P/E · How much does the price assume about earnings?

Let $P$ be the latest eligible close and $e$ the comparable TTM EPS. The company-level multiple is price divided by earnings per share. [NSE Indices on P/E](https://niftyindices.com/resources/index-concepts/price-earnings-ratio)

$$
\mathrm{P/E}=\frac{P}{e}=\frac{386.40}{22.08}=17.50\times
$$

The price represents ₹17.50 for each rupee of trailing earnings. The annual ₹20 would give 19.32×, a different calculation. The judgement records price context and calls for a peer or historical comparison. A high or low multiple alone cannot settle fair value.

**Safeguard.** A loss or zero trailing EPS makes this multiple unsuitable. The engine also excludes stale or missing quotes. Check that stock splits and bonus issues have been reflected on the same basis in price and EPS.

## 3. P/B · What does the market pay for recorded equity?

Let $B$ be ordinary equity attributable to owners and $N$ the period-end ordinary shares outstanding. [NSE Indices on price to book](https://www.niftyindices.com/resources/index-concepts/price-to-book-value)

$$
\mathrm{BVPS}=\frac{B}{N}=\frac{1600}{16}=₹100,\qquad
\mathrm{P/B}=\frac{P}{\mathrm{BVPS}}=\frac{386.40}{100}=3.864\times
$$

Investors are paying roughly ₹3.86 per rupee of book equity. Check asset quality and whether internally developed capabilities appear in book value. The price exercise changes both multiples while leaving operations unchanged. Non-positive book value or a missing share count blocks the reviewed calculation. The live proxy uses the provider’s book value per share with an explicit date and share-basis caveat.

## 4. ROE · What did owners earn on their equity?

Use ordinary owner earnings $E$ for the year and average ordinary equity. [ACCA on matching profits and capital](https://www.accaglobal.com/uk/en/student/exam-support-resources/fundamentals-exams-study-resources/f2/technical-articles/ratio-analysis.html)

$$
\mathrm{ROE}=100\frac{E}{(B_0+B_1)/2}
=100\frac{320}{(1400+1600)/2}=21.33\%
$$

FY24 started at ₹1,200 crore equity, giving $100(270)/1300=20.77\%$. ROE rose. The tool also finds a rising debt-to-equity ratio. It asks whether leverage helped increase the return. Either equity endpoint at or below zero blocks the ratio. A very small positive equity base can still produce an extreme figure.

**Live proxy.** Group net profit divided by average share capital plus reserves can differ from an ordinary-owner calculation. Verify the treatment of non-controlling interests.

## 5. ROCE · How efficiently was longer-term capital used?

StocksML defines capital employed as total assets less current liabilities. It approximates earnings before interest and tax with profit before tax plus finance costs. [ACCA on capital employed](https://www.accaglobal.com/uk/en/student/exam-support-resources/fundamentals-exams-study-resources/f2/technical-articles/ratio-analysis.html)

$$
C_0=2500-600=1900,\quad C_1=2800-700=2100
$$

$$
\mathrm{ROCE}=100\frac{\mathrm{PBT}+\mathrm{finance\ costs}}{(C_0+C_1)/2}
=100\frac{400+40}{2000}=22.00\%
$$

FY24 ROCE was 21%. Higher ROCE supports the judgement, subject to other income and unusual gains. Either non-positive capital endpoint blocks the calculation. When current liabilities are absent from the public table, the tool displays the provider’s stated ROCE with its own label. A provider may use a different definition.

## 6. Debt to equity · Is borrowing rising faster than equity?

Use current and non-current interest-bearing borrowings $D$ including current maturities once, total equity $T$, and separately disclosed lease liabilities $L$. Exclude trade creditors. The reviewed debt field excludes leases.

$$
D/E=\frac{D}{T}=\frac{320}{1600}=0.200\times,\qquad
(D/E)_{\text{including leases}}=\frac{D+L}{T}=\frac{320+80}{1600}=0.250\times
$$

FY24 was $210/1400=0.150\times$. Borrowings rose from ₹15 to ₹20 per ₹100 of equity. This weakens the assessment even though ROE improved. Inspect repayment dates, interest cover and cash. A verified zero is valid. Missing debt or non-positive equity prevents this calculation. Live provider borrowings may already include leases, so we never add them a second time.

## 7. Profit margin · How much does the business keep?

Use annual operating revenue $R$ and owner profit from the same consolidated period.

$$
m=100\frac{E}{R}=100\frac{320}{3200}=10.00\%
$$

FY24 retained ₹9 per ₹100 of sales, FY25 retained ₹10. The one-point gain supports profitability. Check costs, taxes and one-off income. Zero or negative sales block this measure. A loss gives a negative margin and a caution.

**Three different comparisons.** The annual card compares full years. The Business expert compares the latest quarterly group margin with the same quarter a year earlier. The feedback tracker grades the change in verified owner margin between consecutive quarters. Group profit can include minority interests. These three readings can move differently.

## 8. Revenue CAGR · What steady annual growth connects the endpoints?

A constant rate $g$ applied for $n$ intervals gives $R_n=R_0(1+g)^n$. Divide by the starting value, take the $n$th root, then subtract one. Multiply by 100 to express the rate in percent.

$$
\mathrm{CAGR}=100\left[\left(\frac{R_n}{R_0}\right)^{1/n}-1\right]
=100\left[\left(\frac{3200}{2400}\right)^{1/3}-1\right]=10.06\%
$$

FY22 through FY25 contains four observations and three growth intervals. The sales path was 2,400 → 2,650 → 3,000 → 3,200. A positive rate supports longer-term expansion. CAGR can hide temporary declines, acquisitions and slowing recent growth. StocksML requires four consecutive comparable years with positive sales and shows the path. It does not fill missing years.

## How the main judgement uses the results

The rule is deliberately inspectable. Changes use unrounded values. The signal thresholds below are design choices for research.

| Evidence | Supports | Caution | Other cases |
| --- | --- | --- | --- |
| EPS, ROE, ROCE and profit margin | Positive and above prior year | Lower than prior year or currently non-positive | Unchanged positive value is neutral. A positive level with no prior year is context only. |
| Debt to equity | Lower | Higher | Unchanged is neutral. A single measurement gives context. |
| Three-year revenue CAGR | Positive | Negative | Zero is neutral. |
| P/E and P/B | No automatic signal | No automatic signal | Show the price paid and the assumptions worth checking. |

When supportive and cautionary evidence coexist the annual heading is **Mixed annual signals**. Support alone yields **Favourable annual signals**. Caution alone yields **Annual pressure**. Otherwise the heading reads **Limited annual evidence**. Exclusions contribute no direction. The annual heading qualifies the quarterly judgement when enough recent quarterly evidence is available. Valuation appears in the main explanation.

A useful check for double counting is the identity $\mathrm{ROE}=m\,(R/\bar B)$ when both percentages use the same owner earnings. Profits also enter EPS and P/E. Counting these ratios as independent votes could exaggerate one economic change. The annual review therefore has no learned weights or implicit ninth expert. It leaves the Business, Market and News votes, the experimental context model and historical grades unchanged.

**Price exercise.** Increase the demo price by 10% to ₹425.04. Holding earnings and book value fixed gives P/E 19.25× and P/B 4.2504×. All six operating and capital measures stay fixed. Reset the slider to return to the original quote. No exercise changes saved data.

## How to reproduce or audit a reading

1. Run `python3 -m stocksml INFY` for an on-demand review or open **Parameters** in the dashboard. The tool reads annual results, balance-sheet dates, the ratios table and book value from the same verified company page. It joins years by date, keeps TTM separate and uses the existing NSE close feed. No extra provider account is required for this view.
2. Inspect status and source on each card. **Calculated** means StocksML applied a formula. **Reported** means the reviewed file supplied diluted EPS. **Provider** leaves a definition unconfirmed. **Proxy** uses a substitute input. **Excluded** means a mandatory input or validity check failed. Even a calculated value needs source verification for research.
3. For reviewed inputs, follow the [fictional JSON layout](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/example-parameters.json) at `data/private/parameters/<SYMBOL>.json`. Supply one matching consolidated Ind AS snapshot in INR crore and crore shares. Use the exact NSE symbol, an HTTPS evidence reference, an `available_on` date when all included facts were available, and fiscal year ends as keys. `profit` is owner profit, `equity` ordinary owner equity, and `total_equity` includes non-controlling interests. `diluted_eps` takes precedence over `diluted_profit / diluted_shares`. Supply `ttm_eps` and `ttm_end` for the latest reported quarter. Confirm share adjustments through the close date in `share_basis_through`. Refresh that date only after checking for corporate actions. Files are local and do not authenticate their own contents.
4. The snapshot replaces the public annual table as a unit. Missing fields remain missing. An invalid, older or future snapshot falls back to the labelled provider view with a warning. A live company identity and quarterly scope check are still required. The tool withholds the annual assessment for standalone or flagged financing companies, missing annual statements and annual periods older than 550 days. Both multiples require a positive quote no more than seven days old. P/E also requires a current quarterly reference within 155 days. These freshness limits are project settings.
5. Run `python3 -m unittest discover -s tests -p test_parameters.py`. The [tests](https://github.com/CodeNebula-Dev/StocksML/blob/main/tests/test_parameters.py) reproduce this example and the [FY25 Infosys calculation](../03-Case-Study.md#4-rebuild-the-eight-infosys-parameters). The intervening FY23 revenue comes from the [Infosys consolidated income statement](https://www.infosys.com/investors/reports-filings/quarterly-results/2022-2023/q4/documents/consolidated/consol-fy23-annual-finstatement.pdf#page=3). The historical quote is illustrative. This checks arithmetic. Historical availability needs a separate audit.

**Paper boundary.** This is a descriptive layer. A future predictive experiment should archive authorised timestamped input versions, separate proxies from reconciled figures, compare a preregistered extension against the unchanged baseline on the same future outcomes, and report exclusions and calibration. A current provider snapshot cannot establish what was known on a past forecast date.
