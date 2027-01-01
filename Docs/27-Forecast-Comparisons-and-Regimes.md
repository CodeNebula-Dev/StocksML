# Why two estimates can disagree

[Learning guide](00-Start.md) · [Model selection](25-Adaptive-Selection-and-Uncertainty.md) · [Results by measure and recent change](../reports/Regime-Comparison.md)

## Which figure should I read?

This example describes the original saved forecasts. New eligible calls now show a [unified forecast](28-Unified-Forecast.md) first. The comparison below remains available for earlier records.

Start with **Main forecast**. The dashboard shows the established four-quarter model there when available. For a shorter usable history, a saved shared forecast can be the main figure. This is a display convention. The most accurate method for that quarter becomes known only after a comparable result arrives.

Under **Forecasts → Why the estimates differ**, compare the same metric, quarter, reporting basis and starting value. Open **Compare models, weights and prediction ranges** for the calculations. A preview based on a revision or public table stays outside scoring.

### An example with December 2026 diluted earnings per share

One share earned ₹18.88 on a diluted basis in the September quarter. We want to estimate the earnings per share (EPS) for the following three months ending 31 December. The example uses the [RELIANCE consolidated filings](../research/References.md) under keys `RELIANCE202512` through `RELIANCE202609`.

| Reported quarter | Dec 2025 | Mar 2026 | Jun 2026 | Sep 2026 |
| --- | ---: | ---: | ---: | ---: |
| Diluted EPS | ₹13.78 | ₹12.54 | ₹15.48 | ₹18.88 |

**Four-quarter model · ₹15.94.** Three rules have equal influence in this example. One repeats the latest quarter. Another repeats the same quarter a year earlier. The third averages all four. The two lower inputs pull the estimate below September.

$$
\bar x=(13.78+12.54+15.48+18.88)/4=15.17
$$

$$
\hat y_{\rm four}=(18.88+13.78+15.17)/3=15.94333\ldots
$$

The latest and year-ago figures also enter the mean. Equal rule weights therefore give those two quarters more influence than the middle two. The [four-quarter learner](19-Quarterly-Forecasts.md) can change the rule weights after feedback. A fixed learning rate determines how quickly it changes them.

**Shared forecast · ₹19.24.** The [shared method](24-Shared-Forecasts.md) starts from ₹18.88. It applies half a typical past relative change to the latest scale. Individual relative changes are capped at ±50% before computing medians. The other companies contribute patterns of change in their own EPS. Their rupee amounts never enter the average directly.

| Component in the example | Estimate | Influence |
| --- | ---: | ---: |
| Changes in eight company quarters | ₹19.32099 | 2/3 |
| Changes across seven other firms | ₹19.07040 | 1/3 |
| Same sector | No eligible history | 0 |

$$
\hat y_{\rm shared}\approx(2\times19.32099+19.07040)/3=19.23746
$$

Both component estimates are above September. The shared forecast is about ₹0.36 higher, while the four-quarter estimate is about ₹2.94 lower. Subtracting the two displayed amounts gives ₹3.30. Subtracting before rounding gives about ₹3.29. The difference measures disagreement. It supplies neither a probability nor a prediction interval.

Both estimates concern earnings per share. Share price and headlines do not enter these two calculations. The separate business judgement can use market and news evidence. Each **frozen** estimate remains as issued. For an illustrative actual EPS of ₹18.00, the absolute misses would be ₹2.06 and ₹1.24 respectively. Only a matching filing can produce a real grade.

## New experiment · Do similar changes help?

Suppose a model is usually accurate but often misses immediately after a sharp fall. The `quarterly-change-v1` trial asks whether earlier errors in that situation should affect today's choice. A **regime** here means a category of observed change in one financial measure. It makes no claim about a change in the economy, its cause or how long it will last.

### 1. Describe the information available at issue

Take up to four consecutive eligible amounts for the same issuer and reporting basis, ending at the forecast's starting quarter. Stop at a gap, an incompatible security or an unavailable report. With two or more values, call the latest $x_t$ and the previous one $x_{t-1}$. Compute

$$
d_t=\frac{x_t-x_{t-1}}{\max(1,|x_t|,|x_{t-1}|)}.
$$

This scaled difference uses both magnitudes and avoids dividing by zero. For example, ₹90 to ₹100 gives $10/100=0.10$. Conventional growth would be $10/90$. A move from −₹10 to −₹9 counts as a rise even though the company still records a loss.

| Information available | Category |
| --- | --- |
| One quarter | Unknown. Use the ordinary weights. |
| Magnitude at most 5% | Little change |
| Magnitude above 5% and below 25% | Rise or fall, according to sign |
| Magnitude at least 25% | Sharp rise or sharp fall |

### 2. Learn two sets of weights

The [adaptive blend](25-Adaptive-Selection-and-Uncertainty.md) uses at most 40 earlier graded forecasts for the same measure and set of candidate methods. A live grade takes precedence over a historical replay of the same issuer and quarter. Each earlier case carries the category it had **when issued**. Its later outcome can influence future decisions only after it becomes eligible.

Compute ordinary weights $w$ from all eligible cases. For $m$ earlier cases in the same known category and trial version, compute weights $v$ again on just those cases. Both calculations use the existing discounted error penalty, a factor of 0.8 per quarter, twice the influence for the same company, two neutral observations and a softmax with rate 3 mixed with 10% uniform weight. Softmax converts lower penalties into more influence while keeping the weights positive and summing to one.

$$
\lambda=\frac{m}{m+8},\quad
w_j^*=(1-\lambda)w_j+\lambda v_j,\quad
\hat y^*=\sum_j w_j^*\hat y_j.
$$

With no matches, copy $w$ unchanged. With eight matches, each set gets half the influence. The matching cases already occur in the larger pool, so these estimates are dependent. The constants 5%, 25% and 8 are experimental choices. Revenue estimates and bounds have a floor of zero. EPS and owner profit can be negative.

**Hand calculation.** Suppose two forecasts are ₹100 and ₹110. The ordinary weights are 50% and 50%. The eight matched cases produce 30% and 70%. Halfway between the two sets gives 40% and 60%, moving the estimate from ₹105 to ₹106. If the actual is ₹103, the trial misses by ₹3 and the blend by ₹2. The next issue uses the underlying candidate errors of ₹3 and ₹7 once each. The trial also records its own error for the range calculation.

### 3. Give the trial its own range

A near-zero quarter can make an ordinary scaled miss enormous. The trial uses a scale $s_t$ that takes the largest of 1, the latest absolute amount, and the median of up to four consecutive absolute amounts. With 100, 90, 80 and 2, the scale is 85. The ordinary scale would be 2.

For every earlier compatible trial, divide the absolute miss by the scale saved at its issue. Use all categories for this step. With $n\ge9$ earlier trial errors, sort the ratios and take the one-based rank $k=\min(n,\lceil0.8(n+1)\rceil)$. Multiply that ratio by today's scale to get the radius around today's trial estimate. With nine earlier ratios and an eighth value of 0.08, the radius is $85\times0.08=6.80$. Before nine errors, withhold the range.

The [adaptive calibration trial](26-Adaptive-Calibration.md) changes the rank around the ordinary blend. This new experiment fixes the rank rule and changes both the point and the scale. The interval comparison cannot isolate which change helped. The 80% target is empirical and has no coverage guarantee here.

### 4. Freeze, grade and repeat

Save the inputs, category, weights, point, scale and range before the target quarter closes. A comparable first release provides one grade. Previously saved calls without this trial stay unchanged. Refreshing the dashboard never adds an experiment to an existing frozen selector call. The learning example offers a way to inspect the calculation before the next live result.

## What the replay found

**Six reviewed companies.** Each row uses the same 52 forecast outcomes for each method. Mean absolute error (MAE) measures the average size of a miss. Smaller is better.

| Measure | Ordinary blend | Recent change | Better / tied / worse against blend |
| --- | ---: | ---: | ---: |
| EPS, ₹ per share | 1.5050 | 1.4977 | 20 / 9 / 23 |
| Revenue, ₹ crore | 2,161.23 | 2,178.70 | 14 / 7 / 31 |
| Owner profit, ₹ crore | 622.06 | 615.41 | 23 / 9 / 20 |

The trial lost more EPS comparisons than it won. Its larger wins lowered the average slightly. Equal averaging of all available models still gave lower EPS MAE at ₹1.4913. Shared alone gave lower revenue MAE at ₹1,727.76 crore. Across 120 matched intervals, the original and adaptive ranges each contained 89 outcomes and the trial contained 91.

**70 additional NSE companies.** The [separate archive](../reports/Adaptive-Calibration.md) supplies 877 company, quarter and measure combinations across seven target quarters. There were 782 cases with one to three inputs. Only 20 firms supplied any of the remaining 95 full comparisons. Point errors in that table share the same denominator $\max(1,|x_t|)$ for every method. The trial's own scale only affects its range.

The original, adaptive and new ranges covered 623, 650 and 627 of 877 cases respectively. All fell short of 80%. The archive uses a simulated 60-day reporting delay, may contain revisions and substitutes common shareholder income for owner profit. It supplies no feedback to the live tracker. Repeated companies and common reporting dates limit the strength of comparisons. The trial stays experimental.

## Reproduce and extend

```bash
python3 -m stocksml.regime_study
python3 -m stocksml.regime_study --download
python3 -m stocksml.regime_study --file /path/to/pinned.zip
```

The first command runs offline on reviewed filings. The next two are alternative ways to add the same pinned archive. See the [generated tables and archive digest](../reports/Regime-Comparison.md). The implementation lives in `stocksml/selection.py`, `stocksml/selection_live.py` and `stocksml/regime_study.py`.

Conditional forecast combination has earlier research precedent. [Aiolfi and Timmermann (2006)](https://doi.org/10.1016/j.jeconom.2005.07.015) study persistent differences in model performance and combinations based on past performance. Our grouping uses reported changes and a specific shrinkage rule. A prospective study should vary the weights and scale separately, keep simple benchmarks, hold out new issuers and future quarters, and record lead time before testing for any predictive advantage.
