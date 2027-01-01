# One forecast for each quarterly result

[Learning guide](00-Start.md) · [All comparison tables](../reports/Unified-Forecast.md) · [Paper draft](../research/Manuscript.md)

## How to read the answer

Open **Forecasts** and choose diluted EPS, operating revenue or profit attributable to owners. **Unified forecast** is the combined estimate for the displayed quarter. It is experimental. A company can earn less per share even as sales rise, so each measure has its own weights and range. The directional margin judgement uses different units and a different outcome. Headlines and share prices do not enter these three numerical estimates directly.

| Dashboard item | What it tells you |
| --- | --- |
| Estimate | The single number we will compare with the first comparable filing. |
| Model disagreement | How far the component estimates sit from the final number on average, weighted by their influence. |
| Prediction range | How far actual results might land from the estimate, using earlier errors as well as current disagreement. |
| 80% target | The aim is to include about 80 out of 100 future results. Observed coverage indicates how often earlier ranges worked. |
| How did we get this number? | Inspect each input, its final weight and the amount it contributed. The percentages measure influence. |
| Frozen | The tracker saves the forecast before the outcome and never changes it after seeing the result. |

The dashboard and terminal lead with the saved unified estimate where the target, starting amount, issuer and reporting basis match. Older frozen estimates stay intact. The four-quarter or shared estimate remains visible when no unified call was issued. Revision-only and public-table previews never become training outcomes. Try **Learning example → Forecasts → Reveal result** to see feedback in an isolated example.

## Which forecasts enter?

For four or more eligible quarters we use five methods for EPS and profit and six for revenue. With one to three quarters the available pair is repeat-last and shared. We require an eligible shared estimate. An incomplete full model set cannot silently become a two-method comparison.

| Method | Starting question |
| --- | --- |
| Repeat last | What if the latest result repeats? |
| [Fixed rate](19-Quarterly-Forecasts.md) | How should we weight last quarter, the year-ago quarter and the four-quarter mean, using a constant learning rate? |
| [Variable rate](21-Adaptive-Learning-Rates.md) | What changes when the speed of learning adapts too? |
| [Trend and seasonality](23-Trend-and-Seasonality.md) | What do recent direction and annual patterns suggest? |
| [Shared](24-Shared-Forecasts.md) | What do changes at this company, in its sector and across other companies suggest? |
| Revenue trend | If the change since the year-ago comparison continues for one more quarter, what sales level follows? |

Equal averaging, the [adaptive blend](25-Adaptive-Selection-and-Uncertainty.md) and the [recent change trial](27-Forecast-Comparisons-and-Regimes.md) are ways to weight these methods. We combine their weights to avoid counting their underlying inputs again as independent predictions. Related methods can still make correlated errors. The best past method, called Leader, remains a comparison. The [earlier interval controller](26-Adaptive-Calibration.md) adjusts a range and contributes no separate point estimate.

## How the algorithm learns

### Step 1 · Choose which past results count

For each forecast, use the existing selector's last 40 eligible grades at most. Match the financial measure and exact set of methods. Exclude future targets, unavailable outcomes and incompatible same-company results. Count a company and quarter only once. A tracked grade takes priority over a historical replay. The two new decisions and range calculation use only earlier `unified-quarterly-v1` grades in this window.

Let $f_j$ be the current forecast from method $j$. The ordinary adaptive weights $w_j$ come from earlier candidate errors. The recent-change weights $v_j$ also draw on earlier cases with a similar reported rise or fall. With no usable matches, $v_j=w_j$.

### Step 2 · Make two decisions from earlier errors

1. **How useful was adjusting for recent changes?** Compare past absolute errors of the ordinary blend and recent-change trial. Let $b$ be the influence earned by the change trial.
2. **How much should we rely on learned weights?** Compare past errors of the equal average and the adaptive combination actually saved at each earlier issue. Let $a$ be the influence earned by the adaptive combination.

Both decisions reuse the selector's discounted error formula. For two alternatives $j$ with absolute errors $e_{ij}$ on an earlier case $i$, let $s_i=\max(1,|x_i|)$ where $x_i$ was that case's last reported value. The relative penalty is

$$
\ell_{ij}=\frac{e_{ij}-\min_k e_{ik}}{\max_k e_{ik}-\min_k e_{ik}+0.01s_i}.
$$

Both methods get zero penalty on a tie. The scale term reduces the influence of tiny differences. An outcome $q_i$ quarters before today's starting quarter has importance $h_i=0.8^{q_i}$, doubled for the same issuer. The risk and two-way softmax weight are

$$
R_j=\frac{\sum_i h_i\ell_{ij}}{2+\sum_i h_i},
\qquad p_j=0.05+0.90\frac{\exp(-3R_j)}{\sum_k\exp(-3R_k)}.
$$

The two neutral observations in the denominator slow down early learning. A lower penalty earns more influence. Each pair starts at 50/50 and keeps at least 5% for each side. The same formula gives $b$ in the first decision and $a$ in the second.

**One error update.** Take one result from another issuer of age zero, scale 100 and errors 9 and 0. The penalties are 0.9 and 0. The risks are 0.3 and 0. The more accurate alternative earns $0.05+0.90/(1+\exp(-0.9))\approx68.99\%$ next time. An outcome already counted cannot be applied a second time by refreshing.

### Step 3 · Calculate one weight for each method

With $K$ available methods, form adaptive weights $B_j$, final weights $W_j$ and the point estimate

$$
B_j=(1-b)w_j+bv_j,\qquad
W_j=(1-a)/K+aB_j,\qquad
\hat y=\sum_{j=1}^{K} W_j f_j.
$$

The weights are nonnegative and sum to one. If both learned strategies agree, changing $b$ has no effect. Apply a zero floor to revenue after combining. EPS and owner profit can be negative. For the second decision, save the intermediate prediction from $B$ at issue so tomorrow's weights cannot rewrite it.

**Hand example.** Two methods forecast ₹100 and ₹110. Suppose ordinary weights are 60/40, recent-change weights are 40/60, $b=0.75$ and $a=0.60$. The adaptive weights become 45/55. Mixing these with 50/50 gives 47/53. The final estimate is $0.47(100)+0.53(110)=₹105.30$. If the actual is ₹108, the final absolute error is ₹2.70. The next update also compares ₹104 against ₹106 and ₹105 against ₹105.50.

## Where uncertainty comes from

A pair of models can agree and still both miss. Use the weighted mean absolute distance $D$ to describe disagreement and add it to a robust scale $A$ built from the last one to four consecutive comparable levels $X$.

$$
D=\sum_j W_j|f_j-\hat y|,\qquad
A=\max(1,|x_t|,\operatorname{median}_{x\in X}|x|),\qquad S=A+D.
$$

The previous example gives $D=0.47(5.30)+0.53(4.70)=4.982$. If $A=100$, the current scale is 104.982. Holding prior error ratios fixed, more disagreement makes the range wider. This is a design choice to test.

For each earlier unified forecast save $z_i=|y_i-\hat y_i|/S_i$ with its original scale. With fewer than nine errors, show **Range pending** and keep the point. Otherwise let $T$ count earlier unified ranges checked and $M$ count misses in those ranges. Choose a quantile and the one-based rank of the sorted errors

$$
q=\operatorname{clip}_{[0.60,0.95]}\left(0.80+0.01(M-0.20T)\right),
\qquad k=\min(n,\lceil(n+1)q\rceil).
$$

The radius is $S z_{(k)}$. Add and subtract it from the forecast and floor the lower revenue bound at zero. With nine earlier errors and no earlier graded ranges, $k=8$. If the eighth ratio is 0.08, the example gives a radius of about ₹8.40 and a range of **₹96.90 to ₹113.70**. A hit includes either endpoint. Feedback changes future ranks only. The 80% target has no distribution-free guarantee in this dependent, changing sample.

### A real miss in the historical replay

For RELIANCE EPS in September 2026, the reviewed replay used ₹15.48 as the latest level. It estimated ₹14.66 with ₹0.73 disagreement. There were 40 prior errors and 25 hits in 31 earlier ranges. Thus $q=0.798$ and $k=33$. The range ran from ₹12.86 to ₹16.47. The [reported EPS of ₹18.88](https://www.ril.com/sites/default/files/2026-11/SE_IFF.pdf#page=11) exceeded it. The absolute miss was ₹4.22. This is a historical reconstruction using the reviewed register, separate from live tracked outcomes.

## What the matched tests show

[Full tables](../reports/Unified-Forecast.md) include every available method, win and tie counts, widths and interval scores. In the six-company replay with four or more prior quarters, each row uses 52 matched predictions. Mean absolute error (MAE) is the average size of a miss. Lower is better.

| Measure | Previous blend | Recent change | Unified | Best observed method in this table of experiments |
| --- | ---: | ---: | ---: | --- |
| Diluted EPS, ₹ per share | 1.50497 | 1.49773 | 1.49549 | Equal, 1.49132 |
| Operating revenue, ₹ crore | 2,161.23 | 2,178.70 | 2,305.70 | Revenue trend, 1,546.21 |
| Owner profit, ₹ crore | 622.06 | 615.41 | 617.36 | Recent change, 615.41 |

Unified beat the ordinary blend on 30 EPS, 9 revenue and 29 profit cases, with four ties for each measure. It lost 39 revenue comparisons. In the separate one-filing experiment with 66 cases per measure, unified MAE was slightly higher than the ordinary blend for every measure. The cold-start and full-history experiments reuse issuers and dates. Keep their counts separate.

**Uncertainty.** We compare intervals only when all four were issued. The interval score adds ten times the distance outside the range to its width. Narrow, accurate intervals score better. In the reviewed full-history test, unified intervals included 91 of 120 results (75.8%). Their average score improved against the original blend range for EPS and profit and worsened for revenue.

| Separate 70-company simulation | Inside / issued | Coverage |
| --- | ---: | ---: |
| Original blend range | 623 / 877 | 71.0% |
| Adaptive range | 650 / 877 | 74.1% |
| Recent change range | 627 / 877 | 71.5% |
| Unified range | 654 / 877 | 74.6% |

Only 20 firms contributed the 95 full-history cases. The other 782 cases used one to three inputs. For example, full-history EPS coverage was only 5/12. In short-history profit, unified mean width increased to 4.19 scaled units from 3.47 for adaptive and the score worsened from 9.10 to 9.78. More hits can come at a cost. This archive uses approximate availability dates, possible revisions and a proxy for owner profit. We divide every method's errors and scores by the same original scale for each case. The simulation stays outside live learning.

**Decision.** Show one experimental estimate with its limitations. Keep the simpler methods visible as controls. These development replays cannot establish predictive superiority. Evaluate on future first releases, preserve issue lead times and allow for shared reporting dates, issuer size and dependence. Separate the effects of the two weighting decisions, disagreement scaling and adaptive rank in follow-up tests.

## Reproduction and prior work

```bash
python3 -m stocksml.unified_study
python3 -m stocksml.unified_study --file /path/to/pinned.zip
python3 -m stocksml.unified_study --download
python3 -m unittest discover -s tests -p test_unified.py
```

The first command uses only the reviewed register. The next two are alternative ways to add the pinned [external archive and digest](../reports/Unified-Forecast.md). See `stocksml/selection.py` for the calculation, `stocksml/selection_live.py` for saved outcomes and `stocksml/unified_study.py` for comparisons.

Past-error weighting has a long history. [Bates and Granger (1969)](https://doi.org/10.1057/jors.1969.103) study combinations using prior forecast errors. [Aiolfi and Timmermann (2006)](https://doi.org/10.1016/j.jeconom.2005.07.015) study conditional combinations. [Gibbs and Candès (2021)](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html) motivate feedback on coverage. [Gneiting and Raftery (2007)](https://doi.org/10.1198/016214506000001437) give the interval score. Our two decisions and scale are an experimental specification. Originality and out-of-sample gains remain open research questions.
