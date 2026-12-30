# 19 · Can a model learn from quarterly earnings mistakes?

[Paper](../research/Manuscript.md) · [All 99 forecast errors and filing links](../reports/Quarterly-Comparison.md) · [EPS walkthrough](18-Adaptive-EPS.md) · [References](../research/References.md)

**Short answer.** The weights moved after each comparable result. Across Infosys, TCS and HCLTech, learning reduced the average revenue error relative to equal weights. The simplest revenue forecast, repeating the last quarter, still did much better. For diluted EPS and net profit, the four-quarter mean had the lowest pooled error. We found evidence of adaptation. Whether it improves future forecasts remains open.

## 1 · What the three numbers mean

Choose **Review stock → Forecasts**, then select a measure. Each forecast covers one upcoming three-month reporting period. For example, a forecast made after the September results targets the quarter ending 31 December. The company can publish that answer in January or later.

| Measure | What the model tries to estimate | Unit | What we leave out |
| --- | --- | --- | --- |
| Diluted EPS | Earnings per ordinary share after the issuer's dilution adjustments | ₹ per share | Annual, trailing, basic-only and standalone EPS |
| Revenue | Consolidated revenue from operations | ₹ crore | Other income and total income |
| Net profit | Consolidated profit after tax attributable to owners of the parent | ₹ crore | The share belonging to non-controlling interests |

For example, consolidated profit of ₹110 crore with ₹10 crore attributable to other owners gives an owner result of ₹100 crore. The model takes the explicitly reported owner amount. It accepts losses and zero profit. Earnings per share can move differently if the diluted share count changes. For EPS definitions and retrospective adjustments see [Ind AS 33, paragraphs 10, 30–32 and 64–66](https://www.mca.gov.in/Ministry/pdf/IndAS33_2020_10112020.pdf).

Each company has three **independent online regressions**. A regression estimates a number. Online learning updates the model when the answer arrives. A TCS revenue error changes only TCS revenue weights. We do not force the three estimates to satisfy accounting identities. The separate [owner-margin direction study](10-Automated-Feedback-and-Outcomes.md) can use news and market evidence. These three numerical models use only the history of their own measure.

## 2 · Why a stock can show “On hold”

The public company review can find a recent quarter online while the forecasting ledger still lacks comparable results. A complete review table may contain group profit or an ambiguous EPS field. Using those as labels could teach the model to predict a different quantity. A hold means there is no new eligible estimate. It conveys no view on the investment.

- **Four consecutive results required.** The reviewed [EPS register](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/eps-filings.csv) and the amount archives cover INFY, TCS, HCLTECH and SUNPHARMA from March 2023, and RELIANCE and TATACONSUM from December 2024. See the [six-company replay](22-Sectors-and-News-Impact.md). All end in September 2026. The amount archive combines [the original filings](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/filings.csv), [the FY26 extension](https://github.com/CodeNebula-Dev/StocksML/blob/main/research/filings-fy26.csv) and [the additional statements](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/quarterly-amounts.csv). Only the current three-month columns enter each input. Comparatives are reconciliation checks.
- **Online results.** Launch with `python3 -m stocksml.dashboard --ask-key` for a private prompt, or configure `TEJHQ_API_KEY` before launch. One request per tracked issuer can supply all measures. The free key covers the latest quarter, so a new company may still need history. The adapter reads `diluted_eps` in ₹ per share. It divides `revenue_from_operations` and `pat_attributable_to_owners` by 10,000,000 to convert full rupees to crore. [TejHQ results, fields and coverage](https://tejhq.dev/results)
- **Reviewed local statements.** A file such as `data/private/eps/RELIANCE.csv` uses the EPS register header. Private EPS rows take priority for the supplied periods. Bundled rows fill other dates. For revenue and owner profit, use the amount archive header in a CSV inside `data/private/outcomes/`. That inbox is shared with the margin monitor. Supply both amounts and the comparative columns there. Do not edit the bundled research files. A saved original remains frozen.
- **Timing.** A new review needs a recent eligible consolidated non-financial company. Each target needs a compatible four-quarter window through the latest required period. The app checks local files about every 30 seconds and ordinarily requests connected results every six hours while running. A missing EPS value can leave EPS pending while revenue learns. The optional [macOS monitor](20-Live-Results-and-Trend.md) runs independently of the dashboard. Use `python3 -m stocksml.dashboard --check` for a single pass.
- **Reading a status.** “Awaiting result” means the estimate is already frozen. If the quarter ended before a first forecast could be issued, the model waits for the next eligible filing. It never backdates the prediction. Where the basis or a known issuer identifier changes, the model can exclude the grade. Check the actual filings for corporate actions, even when the ISIN and face value are unchanged.

### RELIANCE worked example

The earlier release carried no RELIANCE EPS history. The four rows below now allow the first forecast with a fresh review while the December 2026 target is open. The links open the issuer's consolidated amounts. Diluted EPS appears on the following PDF page.

| Quarter ended | Eligible from 18:00 IST | Diluted EPS ₹ | Revenue ₹ crore | Owner profit ₹ crore |
| --- | --- | ---: | ---: | ---: |
| [31 Dec 2025](https://www.ril.com/sites/default/files/2026-01/SE_IFF_December_2025.pdf#page=11) | 19 Jan 2026 | 13.78 | 269,496 | 18,645 |
| [31 Mar 2026](https://www.ril.com/sites/default/files/2026-04/SE_25042026_IFF.pdf#page=14) | 27 Apr 2026 | 12.54 | 298,621 | 16,971 |
| [30 Jun 2026](https://www.ril.com/sites/default/files/2026-07/SE_IFF.pdf#page=10) | 20 Jul 2026 | 15.48 | 311,850 | 20,946 |
| [30 Sep 2026](https://www.ril.com/sites/default/files/2026-11/SE_IFF.pdf#page=10) | 2 Nov 2026 | 18.88 | 332,861 | 25,548 |
| **First estimate for 31 Dec 2026** | **Outcome pending** | **15.94** | **301,854.67** | **21,573.50** |

The first EPS estimate averages ₹18.88 from the latest quarter, ₹13.78 from the same quarter last year, and ₹15.17 from the last four quarters. The result is ₹15.9433 before display rounding. The same calculation uses ₹332,861, ₹269,496 and ₹303,207 crore for revenue, then ₹25,548, ₹18,645 and ₹20,527.50 crore for profit. These are equal-weight starting values. Four statements provide **zero** graded forecasts, so RELIANCE stays outside the performance table.

## 3 · The forecasting algorithm

For one company and measure, write $y_t$ for the latest eligible value and $y_{t+1}$ for the answer we await. Freeze three rule estimates and a scale before seeing the answer.

$$
x_t=\left(y_t,\ y_{t-3},\ \frac14\sum_{j=0}^{3} y_{t-j}\right),
\qquad s_t=\max\left(1,\ \frac14\sum_{j=0}^{3}|y_{t-j}|\right).
$$

The first rule assumes the latest level persists. The second captures annual seasonality because $t-3$ is four quarters before $t+1$. The third smooths a single unusual quarter. The scale uses absolute values so a loss cannot cancel a profit. Its floor is ₹1 per share for EPS and ₹1 crore for amounts.

Start at $w_1=w_2=w_3=1/3$. The adaptive estimate is $\hat y_{t+1}=w^\top x_t$. Keep the equally weighted estimate $\bar x_t$ alongside it at every step. This lets us isolate the effect of learning while holding the rules and dates fixed.

**After disclosure**, calculate signed forecast error $e=\hat y_{t+1}-y_{t+1}$. A negative value means the estimate was too low. For each individual rule $i$, calculate its bounded loss and the next weights.

$$
\ell_i=\min\left(1,\frac{|x_{t,i}-y_{t+1}|}{s_t}\right),\qquad
q_i=\frac{w_i\exp(-2\ell_i)}{\sum_{k=1}^3w_k\exp(-2\ell_k)},\qquad
w_i^{\mathrm{next}}=0.90q_i+\frac{0.10}{3}.
$$

A worse relative miss reduces a rule's influence in the exponential step. This is Softmax of $\log w_i-2\ell_i$. The rate 2 controls the response. The 10% uniform mixture keeps at least 3.33% on each rule. Both settings were inherited from the EPS prototype. The cap bounds the training penalty. Evaluation retains the full miss. These are established exponential weighting and sharing ideas. Our experiment tests their application to delayed company disclosures. [Freund and Schapire (1997)](https://doi.org/10.1006/jcss.1997.1504), [Herbster and Warmuth (1998)](https://doi.org/10.1023/A:1007424614876)

~~~text
For each issuer and each target separately
    Accept eligible original observations and preserve their sources
    If the pending quarter has a comparable actual
        Grade the saved forecast once and update its three weights
    If the actual has an incompatible basis
        Mark that grade excluded and withhold the update
    If no call is pending, four inputs agree and the next quarter is open
        Freeze the inputs, rule estimates, weights, scale and forecast
~~~

A restart rereads the saved calls and outcomes. The study below replays simulated filing dates in temporary databases. A live review starts with equal weights and learns from actual saved calls only. It never imports replay weights.

## 4 · See an update by hand

Select **Learning example → Forecasts → Revenue → Reveal quarterly results**. This example is fictional. Harbour Works reported ₹900, ₹920, ₹970 and ₹1,000 crore. The model forecast ₹949.167 crore. Actual revenue reached ₹1,100 crore. The signed error is −₹150.833 crore. The scale is ₹947.50 crore.

| Rule | Estimate ₹ crore | Absolute miss ₹ crore | Loss | Old weight | Next weight |
| --- | ---: | ---: | ---: | ---: | ---: |
| Latest | 1,000 | 100 | 0.1055 | 33.33% | 36.61% |
| Year ago | 900 | 200 | 0.2111 | 33.33% | 30.28% |
| Mean | 947.50 | 152.50 | 0.1609 | 33.33% | 33.12% |

Now the three estimates are ₹1,100, ₹920 and ₹997.50 crore. With the old weights, the forecast becomes ₹1,005.833 crore. Applying the new weights to exactly those inputs gives ₹1,011.559 crore. The **learning effect** is +₹5.726 crore. The remaining change came from the new input window. A positive adjustment alone tells us nothing about whether the next forecast will be closer.

For **Net profit**, the same fictional company reported ₹76.50, ₹84.64, ₹92.15 and ₹100 crore. The mean is ₹88.3225 crore and the equal-weight estimate is ₹88.2742 crore. The actual ₹99 crore is ₹10.7258 crore higher. Independent profit weights move to about 40.6%, 26.2% and 33.2%. The next estimate is ₹93.56 crore. [Lesson 18](18-Adaptive-EPS.md) walks through the separate EPS calculation.

## 5 · Matched historical results

For each of INFY, TCS and HCLTECH we used 15 consolidated statements from March 2023 through September 2026. The first four initialise the rules. From March 2024 to September 2026 we score 11 consecutive quarters per company, with zero missing grades in this selected sample. The last December 2026 forecast remains outside the scores. Each release is applied only at its recorded eligibility date at 18:00 IST. These are simulated cutoffs. They need separate verification against original exchange timestamps and holidays before a confirmatory study.

For method $m$ on the same $n$ company-quarters, the mean absolute error is
$$
\mathrm{MAE}_m=\frac1n\sum_{j=1}^n|\hat y_{jm}-y_j|,
\qquad
\Delta=\mathrm{MAE}_{\mathrm{adaptive}}-\mathrm{MAE}_{\mathrm{equal}}.
$$

Lower MAE is better. A negative $\Delta$ favours learning. Compute differences from the unrounded errors. The first forecast per company starts equal. A win means the adaptive error was smaller than the equal-weight error on a given quarter. A few large misses can outweigh several small wins.

### Diluted EPS · MAE in ₹ per share

| Company | Last | Year ago | Mean | Equal | Adaptive | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Infosys | 1.7855 | 1.9818 | **1.3352** | 1.4405 | 1.4364 | −0.0041 |
| TCS | **2.3182** | 2.7845 | 2.4261 | 2.3269 | 2.3478 | +0.0209 |
| HCLTech | 1.1255 | 1.5018 | **1.0852** | 1.1534 | 1.1512 | −0.0022 |
| All 33 | 1.7430 | 2.0894 | **1.6155** | 1.6403 | 1.6451 | +0.0049 |

For example, the adaptive TCS estimate for September 2026 was ₹34.8658. The reported result was ₹38.37. That absolute miss of ₹3.5042 exceeded the equal-weight miss of ₹3.4767. [TCS consolidated statement](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1)

### Amounts · MAE in ₹ crore

| Measure | Company | Last | Year ago | Mean | Equal | Adaptive |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Revenue | Infosys | **1,263.36** | 3,286.09 | 2,211.66 | 2,173.64 | 2,058.62 |
| Revenue | TCS | **1,387.36** | 4,039.09 | 2,770.00 | 2,664.88 | 2,559.67 |
| Revenue | HCLTech | **732.55** | 2,730.18 | 1,705.75 | 1,696.04 | 1,547.79 |
| Revenue | All 33 | **1,127.76** | 3,351.79 | 2,229.14 | 2,178.19 | 2,055.36 |
| Net profit | Infosys | 729.73 | 775.64 | **522.16** | 568.42 | 566.91 |
| Net profit | TCS | 830.18 | 964.36 | 851.05 | **815.61** | 824.19 |
| Net profit | HCLTech | 306.18 | 407.18 | **294.48** | 312.96 | 312.41 |
| Net profit | All 33 | 622.03 | 715.73 | **555.89** | 565.66 | 567.84 |

### Where the model runs out of room

Every weight is nonnegative and the sum is one. Consequently $\min_i x_{t,i}\leq\hat y_{t+1}\leq\max_i x_{t,i}$. In **28 of 33 revenue forecasts** the reported value exceeded every rule estimate. Even perfect selection among those rules could not reach the reported revenue. Learning won 26 times against equal weights, tied three times and lost four times. Repeating the latest result still achieved a smaller average miss for every company.

For EPS and owner profit the adaptive method had 18 wins, three ties and 12 losses apiece. Its average error was slightly higher than equal weights for each. The larger misses matter. The [full generated comparison](../reports/Quarterly-Comparison.md) lists each forecast, input cutoff, actual, source and error.

## 6 · Interpretation for the paper

These 99 grades represent **33 shared company-quarters** across three related targets. EPS and owner profit share earnings information. Companies share industry conditions. Four-quarter input windows overlap. There is no basis here for treating the grades as 99 independent trials, claiming mathematical novelty, or inferring profitable trading. Pooled amounts in crore can give larger companies greater influence over error magnitudes. Report the company rows alongside pooled results and keep units separate.

**Next test.** New revenue calls now record a [separate trend benchmark](20-Live-Results-and-Trend.md) alongside the adaptive prediction. It extrapolates the average of the last three quarterly changes. Compare its error on later releases with the same five methods. The original comparison remains exploratory.

## 7 · Reproduce and audit

~~~sh
python3 -m stocksml.comparison
python3 -m unittest discover -s tests -p 'test_quarterly_forecasts.py'
~~~

The replay runs offline. [Comparison code](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/comparison.py) checks the matching period and eligibility dates across all targets. [Forecast code](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/targets.py) freezes the rule estimates, scale, weights and outcome source. [Amount conversion](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/amounts.py) keeps the older margin experiment's data separate. The tests cover date order, missing fields, units, identity changes, restarts and the published report.
