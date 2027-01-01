# 26 · Can prediction ranges learn from their mistakes?

[Learning guide](00-Start.md) · [Earlier selector](25-Adaptive-Selection-and-Uncertainty.md) · [All tables and company counts](../reports/Adaptive-Calibration.md) · [Paper](../research/Manuscript.md)

**Decision.** Keep the original range as the reference and run adaptive calibration alongside it. On 877 historical cases from 70 additional NSE companies, the adaptive ranges contained 650 results versus 623 for the original. Coverage rose from 71.0% to 74.1%, below the 80% target. On the short histories, the extra width made the interval score worse for all three measures. A better hit rate alone would have given a misleading conclusion.

## 1 · What the user sees

Open **Learning example → Forecasts → Diluted EPS** and expand **Where did this range come from?** Both ranges use exactly the same point prediction. Reveal the result to inspect both scores. A live forecast saved before this feature retains its original record.

| Term | Meaning |
| --- | --- |
| Point prediction | Our single estimate of the next quarterly result. The existing weights determine it. |
| Prediction range | Lower and upper estimates for the reported figure. The interval concerns a future observation. |
| Coverage | Fraction of checked ranges containing the actual figure, including the endpoints. |
| Miss | The result fell below the lower endpoint or above the upper endpoint. |
| Residual | Here, the absolute distance between a frozen point forecast and the actual result. |
| Quantile | A position in an ordered list of previous errors. Moving higher usually widens the range. |
| Calibration | Checking how frequently the ranges contain the results and adjusting future ranges toward the coverage target. |
| Interval score | A cost for issuing an unnecessarily wide range or missing a result. Smaller is better. |

Our target is roughly 80 hits per 100 issued and graded ranges over time. This does not give the next individual forecast an assured 80% probability of success. None of these ranges describes a future share price.

## 2 · The new feedback rule

The point selector already learns how much weight to give each forecasting method. The original range already changes with the size of previous misses. The new step also learns **which position in the sorted errors to use**.

Let $c=0.80$ denote target coverage, $\alpha=1-c=0.20$ the desired miss frequency and $\gamma=0.01$ the correction step. Use up to 40 recently eligible outcomes for the same financial measure and the same set of forecasting methods. The next calculation uses no knowledge of the pending result.

### Step A · Make past errors comparable

For outcome $i$, let $y_i$ be the result, $\hat y_i$ the forecast saved at issue, and $x_i$ the latest known quarterly amount at that time. Define

$$
s_i=\max(1,|x_i|),\qquad r_i=\frac{|y_i-\hat y_i|}{s_i}.
$$

For the historical numerical margin exercise use a fixed scale of two percentage points. An EPS error cannot set a revenue interval. The scale floor avoids division by zero. A large shock after a small profit can still produce a very large scaled error.

### Step B · Count misses on the adaptive ranges

The graded window contains $n$ usable point errors. Only $m\le n$ may have an adaptive range saved under the current version. Define a miss indicator and a miss count

$$
b_i=\mathbf{1}\{y_i<L_i^{A}\ \text{or}\ y_i>U_i^{A}\},\qquad
M=\sum_{i=1}^{m} b_i.
$$

For the next forecast request the following fraction of the sorted errors.

$$
q=\operatorname{clip}_{[0.60,\,0.95]}\left(c+\gamma(M-\alpha m)\right).
$$

Here $\operatorname{clip}$ restricts the answer to the displayed limits. Each newly admitted miss adds 0.008 to the requested fraction, while a hit subtracts 0.002, before any old observation leaves the window or a bound is reached. Once the window is full, an expiring result also removes its contribution. We recompute from the saved grades at every issue. The same result cannot be applied again by refreshing.

A hit means the last range contained the result. It does not imply the point prediction was exact. The controller uses only the adaptive range's own hits and misses. A legacy record can contribute a point error without manufacturing an adaptive hit.

### Step C · Turn the requested fraction into a range

Sort the scaled errors as $r_{(1)}\le\cdots\le r_{(n)}$. With fewer than nine, withhold both ranges. Otherwise choose the one-based rank

$$
k_A=\min(n,\lceil(n+1)q\rceil),\qquad k_O=\lceil(n+1)c\rceil.
$$

The ceiling rounds up. The cap prevents selecting a rank beyond the available sample. For today's scale $s$ and point forecast $\hat y$, use the chosen rank $k$ to form

$$
[L,U]=[\hat y-sr_{(k)},\ \hat y+sr_{(k)}].
$$

Floor revenue endpoints at zero. A loss or negative EPS remains possible. If both ranks select the same error, the displayed ranges agree even though the controller has learned from earlier outcomes.

These settings are experimental. The correction draws on the error feedback idea of [Gibbs and Candès, section 2](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html) and the corrected quantile rank described by [Angelopoulos and Bates](https://arxiv.org/abs/2107.07511). StocksML uses a bounded rolling sum with delayed grades, changing predictors and cross-company pooling. The original algorithms' coverage theorems cannot be assumed for this procedure. The paper studies the implementation and its empirical trade-offs. Mathematical novelty remains unestablished.

## 3 · Two worked examples

### A change in the error rank

Suppose all 40 prior forecasts have adaptive outcomes. We expect eight misses. If we observed 12 then $q=0.80+0.01(12-8)=0.84$. The original rank is 33 and the adaptive rank is 35. Assume those errors are 6% and 8%, today's scale is ₹100 crore and the point estimate is ₹105 crore.

| Method | Range | If revenue is ₹112 crore | If revenue is ₹104 crore |
| --- | --- | --- | --- |
| Original | ₹99–111 crore | Miss by 1, score 22 | Hit, score 12 |
| Adaptive | ₹97–113 crore | Hit, score 16 | Hit, score 16 |

The wider interval helps in the first case and costs four extra units in the second. With only four earlier misses in 40, the requested fraction falls to 0.76 and the rank falls to 32.

### A historical HCLTECH example

In the reviewed one-filing simulation issued on 15 July 2025, the latest revenue was ₹30,349 crore. The blend predicted ₹30,503.05 crore for September. There were 24 earlier matched point errors. Five of 13 previously tested adaptive ranges had missed.

$$
q=0.80+0.01(5-0.20\cdot13)=0.824,\qquad k_A=\lceil25\cdot0.824\rceil=21.
$$

The original rank was 20. HCLTECH reported revenue of ₹31,942 crore, eligible in the replay on 14 October 2025. [Company results](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-11/Audited-Financial-Results-for-the-quarter-ended-September-30-2025%20%281%29.pdf#page=2)

| Method | Lower | Upper | Outcome | Interval score |
| --- | ---: | ---: | --- | ---: |
| Original | 29,286.57 | 31,719.54 | Outside by 222.46 | 4,657.57 |
| Adaptive | 29,060.47 | 31,945.63 | Inside by 3.63 at the upper end | 2,885.16 |

All amounts are ₹ crore. Scores use unrounded values. The historical point forecast missed by ₹1,438.95 in both cases.

## 4 · Evaluation design

**Reviewed study.** Six companies have dated first releases. Each experiment starts with empty selector history. For the four-quarter path, 40 of 52 forecasts per measure have enough earlier errors. The separate simulated one-filing path has 51 of 66. It withholds earlier selector grades for the same issuer. The historical margin experiment concerns numerical margins and excludes news.

**Additional companies.** We pinned the [quarterly data archive](https://github.com/avinashladdha/nse100_quarterly_data/tree/7b5e4ff262559279dbd5bfa0c428f7556f2b35c5/data) and used its [1 May 2026 roster](https://github.com/avinashladdha/nse100_quarterly_data/blob/7b5e4ff262559279dbd5bfa0c428f7556f2b35c5/data/nifty100_20260501_023800.csv). The archive describes Yahoo Finance financials for NSE symbols. Validate each equity's symbol, listing date and unique ISIN. Exclude 23 financial or holding companies by industry and the six reviewed firms. Of the remaining 71, TMCV had no usable consecutive pair after the listing filter. The other 70 supplied 877 matched measure–company–quarter outcomes across seven target quarters from December 2024 through June 2026.

- Use Diluted EPS, Operating Revenue and Net Income Common Stockholders. The third field is a proxy for owner profit. Missing values stay missing. Skip pre-listing periods. A gap restarts the consecutive inputs for statistical forecasting.
- The snapshot lacks verified filing times. Model availability as quarter end plus 60 calendar days, moved forward to a weekday. Freeze each target quarter across all companies before grading the batch. Revisions, currency and share-unit changes cannot be fully audited in this snapshot. Using a later roster introduces selection bias.
- Start the selector with the six-company replay grades eligible by the simulated date. Previous wide-panel outcomes can inform later simulated forecasts. The Shared model can use eligible peer changes, including reviewed firms' changes. The new companies are separate from the starting six, but their own older quarterly data can become available during the experiment.
- Use Repeat and Shared for one to three prior levels. Full comparisons require four consecutive inputs and a matching result. Include fixed rate, variable rate, trend and seasonality, and the separate revenue trend when applicable. Compare with equal averaging, the prior leader and the original blend on matched dates.
- Sort eligible history by availability, target quarter and symbol. When more than 40 grades share a date, the symbol tie-break can affect which grades fit. Results are dependent across companies, quarters and measures. The 877 observations do not constitute 877 independent trials.
- Keep the wider study isolated. It uses temporary ledgers. No external observations, learned weights or errors enter the live tracker or the reviewed seed.

**Scoring.** Coverage counts hits divided by eligible ranges. The interval score rewards narrow ranges and penalises a miss in proportion to the distance outside. [Gneiting and Raftery, section 6.2](https://doi.org/10.1198/016214506000001437)

$$
IS_{0.20}=(U-L)+10\max(0,L-y,y-U).
$$

Lower is better. We report raw scores in the reviewed study. In the wider study, divide each error, width and score by that forecast's own scale before averaging. These scaled statistics are unitless. They can be sensitive to near-zero earnings. We also average within company first as a robustness check.

## 5 · Results and interpretation

### Additional companies, by history length

| Measure | Prior levels | Firms | Cases | Original coverage | Adaptive coverage | Original score | Adaptive score |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS | 1–3 | 68 | 245 | 71.4% | 73.5% | 3.4048 | 3.5623 |
| Revenue | 1–3 | 68 | 266 | 75.6% | 76.7% | 0.9016 | 0.9713 |
| Income proxy | 1–3 | 69 | 271 | 73.4% | 77.5% | 7.5458 | 9.1044 |
| Diluted EPS | 4+ | 10 | 12 | 25.0% | 33.3% | 10.1482 | 10.1051 |
| Revenue | 4+ | 18 | 42 | 47.6% | 59.5% | 0.6647 | 0.5708 |
| Income proxy | 4+ | 18 | 41 | 61.0% | 65.9% | 1.5671 | 1.5974 |

**The sample is uneven.** There were 782 cases with short histories and only 95 full-model cases across 20 distinct firms. In short-history income the mean scaled width jumped from 1.2773 to 3.4675. The adaptive interval score was worse for 63 of 69 firms. In full-history revenue it was better for 12 of 18 firms, but only 25 of 42 reported outcomes were inside. The full-history EPS result rests on just 12 observations.

The sensitivity run starts without the six-company selector history. Short-history revenue coverage changed from 83.9% to 83.5% on 218 matched dates. This comparison has a different warm-up period and cannot isolate a causal effect of the seed. The [generated report](../reports/Adaptive-Calibration.md) lists all models, widths, company counts, results by quarter and the uninitialised comparison.

### Reviewed six-company simulations

| Full-history measure | Original → adaptive hits | Original → adaptive interval score |
| --- | ---: | ---: |
| EPS · ₹ per share | 30 → 30 of 40 | 8.2306 → 8.2139 |
| Revenue · ₹ crore | 29 → 29 of 40 | 10,521.20 → 10,417.53 |
| Owner profit · ₹ crore | 30 → 30 of 40 | 3,537.60 → 3,527.64 |
| Historical margin · percentage points | 34 → 34 of 40 | 7.8834 → 7.8501 |

The full-history hit counts were unchanged. The one-filing revenue simulation improved from 34 to 37 hits out of 51. The original point selector is untouched. Recalculating a range cannot improve its point error.

**Next experiment.** Predefine an issuer cohort with authentic filing timestamps and consecutive reports. Compare the current version with a smaller correction step and a robust scale for small earnings on a separate development period. Freeze those choices before evaluating later quarters. Track missing forecasts, width, coverage and interval score jointly, with reporting quarter as a dependence block. Keep any change to the default contingent on future results.

## 6 · Reproduction and implementation

```sh
python3 -m stocksml.calibration_study
python3 -m stocksml.calibration_study --download
python3 -m stocksml.calibration_study --file /path/to/pinned.zip
python3 -m unittest discover -s tests -p 'test_calibration.py'
```

The first command uses only reviewed local records. The second verifies the pinned public ZIP before reading selected CSV files in memory. The third reuses the identical archive offline. The fourth runs deterministic tests. The [full report](../reports/Adaptive-Calibration.md) records the expected file digest.

`stocksml/selection.py` implements `rolling-coverage-v1`. `stocksml/selection_live.py` loads prior grades and counts adaptive hits separately. The original forecast and both ranges are frozen in the existing SQLite selector ledger. Repeated checks, excluded outcomes and revised previews cannot create extra grades. `stocksml/quarterly_panel.py` handles the isolated wider panel and `stocksml/calibration_study.py` generates the tables.
