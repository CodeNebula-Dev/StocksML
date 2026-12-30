# 23 · Can trends and seasonality improve next quarter’s forecast?

[Learning guide](00-Start.md) · [All six companies and every forecast](../reports/Trend-and-Seasonality.md) · [Filing register](../reports/Sector-Comparison.md) · [Working paper](../research/Manuscript.md)

**The clearest result was for revenue.** The new combination had smaller average errors than both existing models at all six companies. A simple rule that extended recent growth had an even smaller pooled error. Removing the seasonal estimate also helped revenue. This gives us a reason to test trend on fresh quarters and to keep the existing main forecast in place.

## 1 · What the three predictions mean

Suppose a company sells more every year, with a surge each December. June’s sales tell us the latest level. A **trend** estimates how quickly the typical level is moving. **Seasonality** means a pattern that tends to repeat at the same time each year. For a September forecast, last September may tell us something that June cannot. A single year-over-year increase is weak evidence of repetition.

| Model | Inputs for quarterly EPS, revenue and owner profit | What changes after an outcome? |
| --- | --- | --- |
| Fixed rate, the main model | Last quarter, matching quarter last year, mean of the latest four | Weights |
| Variable rate, the existing trial | The same three inputs | Weights and learning rate |
| Combined, the new trial | Last quarter, median trend, matching quarter adjusted for annual change when available | Its own weights and learning rate |

All three predict **one quarter ahead**, separately for each company and measure. Diluted EPS means earnings per diluted share. Owner profit is profit attributable to the parent’s shareholders. We also replay **numerical owner margin**, $100\times\text{owner profit}/\text{operating revenue}$. For that target the two existing models use the last margin, four-quarter mean and [persistence estimate](03-Online-Learning.md). The dashboard’s live Up, Stable or Down judgement uses different inputs, including news when available. Share prices, headlines and the accuracy of those directional judgements are outside this experiment.

**Try the example.** Open **Learning example → Forecasts → Revenue**. Look for **Trend and seasonality**, then reveal the result. Expand **How did we get these estimates?** to see the reports and dates. **Model** shows the historical comparison for an eligible archived company. Earlier saved forecasts keep their original rules. The new trial starts on the next eligible issue.

## 2 · The three rules

Use $y_0,\dots,y_{n-1}$ for the latest $n$ consecutive, comparable reports in chronological order. The next observation has index $n$. We keep four to eight quarters, stopping at gaps or a change in reporting basis or known issuer. Extra reports must match the issuer identifier of the four-quarter input window, including whether a separate identifier is present. The EPS basis already includes that identifier. Eight quarters give at most four year-over-year differences. This short rolling window is a design choice that limits the influence of old levels. The learning weights can retain earlier feedback.

### Last quarter

Predict $L=y_{n-1}$. This rule responds immediately to a sustained change. It can also carry a temporary spike into the next quarter.

### Median trend

For each earlier and later quarter, divide the change in the reported amount by the number of quarter steps between them. Take the median of those slopes. The **median** is the middle of the sorted values, averaging the two central values when the count is even.

$$
b=\operatorname{median}_{0\le i<j<n}\frac{y_j-y_i}{j-i},
\qquad a=\operatorname{median}_{0\le i<n}(y_i-i b),
\qquad T=a+n b.
$$

The **slope** $b$ is the fitted change per quarter. The **intercept** $a$ places the line at index zero. We use the [Theil–Sen slope](https://www.tandfonline.com/doi/abs/10.1080/01621459.1968.10480934) with a [joint median intercept](https://docs.scipy.org/doc/scipy-1.11.2/reference/generated/scipy.stats.theilslopes.html). A single jump can distort an endpoint-based line. Taking a median across pairs can reduce its influence, though the line can lag a genuine change. With eight reports there are only $8(8-1)/2=28$ slopes.

The older revenue **drift** benchmark uses just the endpoints of the last four reports,

$$
D=y_{n-1}+\frac{y_{n-1}-y_{n-4}}{3}.
$$

Four observations span three steps. We also compute drift for the other measures in this replay as a simple control.

### Matching quarter with an annual adjustment

A **seasonal naïve** forecast repeats $B=y_{n-4}$. Our adjusted version estimates the typical change from one year to the next in the original units,

$$
\Delta_i=y_i-y_{i-4}\quad (4\le i<n),
\qquad S=B+\operatorname{median}_{4\le i<n}\Delta_i.
$$

With only four quarters, the matching level exists but there is no observed annual change. The adjusted vote waits. With five through eight reports there are one through four differences. We pool these differences across quarter types. We assume a broadly shared change in level and a repeating seasonal profile. This does not establish a stable annual cycle or estimate a separate growth rate for each quarter.

For example, take two years of quarterly revenue in ₹ crore, $(100,80,90,120)$ and $(110,90,100,130)$. The next quarter matches 110. All four annual increases equal 10, so $S=120$. Repeating the latest value gives 130. If revenue instead followed $y_i=c+bi+s_{i\bmod4}$ exactly, with constant seasonal effects $s$, subtracting values four quarters apart would cancel the seasonal term. Each difference would be $4b$ and $y_{n-4}+4b=y_n$. When seasonal timing shifts or a one-time event affects the comparison quarter, that identity can fail.

For revenue we floor $T$ and $S$ at zero. EPS, profit and margin may be negative. Absolute changes avoid dividing by a small or negative year-ago result. Trend and adjusted seasonal are alternative estimates of the **whole level**. Adding them would count the level twice.

## 3 · How it learns from its misses

Let $x=(L,T,S)$, with active indices $A$ and stored weights $w_i$ initially $1/3$. Let $m=\sum_{i\in A}w_i$. Freeze the combined prediction

$$
p=\frac{\sum_{i\in A} w_i x_i}{m}.
$$

Before $S$ exists, the first two votes each have 50% influence. The missing vote contributes no value or loss. We freeze the inputs, rule values, weights, learning rate, sensitivity and scale before the outcome is eligible. For the three money targets $s=\max(1,\frac14\sum_{i=n-4}^{n-1}|y_i|)$ in that target’s units. For numerical margin $s=2$ percentage points.

After receiving the first comparable actual $y$, the model records $|p-y|$ and uses a bounded loss $\ell_i=\min(1,|x_i-y|/s)$ for each active rule. The **learning rate** $\eta$ controls how strongly the latest error changes the weights. It starts at 2 for monetary targets and 1 for margin.

The new trial reuses the [one-step learning-rate algorithm and derivative](21-Adaptive-Learning-Rates.md) in a separate state. With $d_i$ the derivative of the previous weight update with respect to its log rate, initially zero, compute

$$
h=\frac{\sum_{i\in A}d_i(x_i-p)}m,\quad
g=\operatorname{sign}(p-y)\frac h s,\quad
\eta^+=\operatorname{clip}_{[0.25,4]}\left(\eta\exp(\operatorname{clip}_{[-0.5,0.5]}(-g))\right).
$$

Here $h$ asks how much the frozen prediction would move if the previous update had been stronger. A positive $g$ means that movement would increase this miss. The rate then falls. Clipping limits a single adjustment and the overall rate. The first update has $h=0$.

For active votes, put $r_i=w_i\exp(-\eta^+\ell_i)$ and $q_i=r_i/\sum_{j\in A}r_j$. Return 10% of the total weight to equal sharing so a rule can recover,

$$
w_i^+=
\begin{cases}
0.9\,m q_i+0.1/3 & i\in A,\\
0.9\,w_i+0.1/3 & i\notin A .
\end{cases}
$$

The next saved derivative is $d_i^+=0.9\,m q_i\eta^+(\sum_{j\in A}q_j\ell_j-\ell_i)$ for active votes and zero otherwise. This local derivative holds older state fixed. Each company and target learns only from its own eligible outcomes. A missed sequence of forecasts starts a fresh trial state. Grades for incompatible results are excluded. No previous forecast is rewritten.

## 4 · Worked example from the dashboard

The fictional Harbour Works reports ₹900, ₹920, ₹970 and ₹1,000 crore. Trend gives ₹1,035.4167 crore. The seasonal vote waits. With the two active votes at 50% each, the prediction is ₹1,017.7083 crore.

The next filing reports **₹1,100 crore**. The miss is ₹82.2917 crore. The scale at issue was ₹947.50 crore. Last missed by 100 and Trend by 64.5833. Their scaled losses are about 0.105541 and 0.068162. With the first rate held at 2, the updated weights are 32.2125%, 34.4542% and 33.3333%.

Now the five observations are $(900,920,970,1000,1100)$. For the next prediction,

1. The ten sorted pairwise slopes are $20,30,33.3333,35,40,50,50,60,65,100$. The median is 45.
2. Subtract $45i$ from each observation. The residual levels are $900,875,880,865,920$. Their median is 880. Trend gives $880+5\times45=1105$.
3. The only annual difference is $1100-900=200$. Last year’s matching quarter was 920. The adjusted estimate is $920+200=1120$.
4. Combine the three estimates using the stored weights. The displayed result is **₹1,108.389 crore** after rounding.

$$
0.322124833(1100)+0.344541834(1105)+0.333333333(1120)\approx1108.3894.
$$

That last number is a prediction for June 2026 in the example. The ₹1,100 crore figure belongs to the preceding reported quarter. Only the older forecast has been graded at this point.

## 5 · Test design

We used the [76 archived consolidated releases](../reports/Sector-Comparison.md) and replayed forecasts in eligibility order. Each forecast was issued using only filings available at the simulated 18:00 IST cutoff. We then moved forward to the first eligible outcome, scored once, learned, and forecast again. This follows the [rolling-origin evaluation principle](https://otexts.com/fpp3/toolbox.html). The archive cutoff is 30 November 2026. Every forecast in the register satisfies issue date < quarter end < grade date.

| Company | First input | Reports | Scored quarters per measure | With adjusted seasonal estimate |
| --- | --- | ---: | ---: | ---: |
| INFY | March 2023 | 15 | 11 | 10 |
| TCS | March 2023 | 15 | 11 | 10 |
| HCLTECH | March 2023 | 15 | 11 | 10 |
| RELIANCE | December 2024 | 8 | 4 | 3 |
| SUNPHARMA | March 2023 | 15 | 11 | 10 |
| TATACONSUM | December 2024 | 8 | 4 | 3 |
| **All** | | **76** | **52** | **46** |

The full replay has 52 company-quarters × 4 related measures = **208 matched forecasts**. A second replay resets all histories, weights and rates in December 2024. Each company then contributes the same four test quarters, December 2025 to September 2026. This gives **96 overlapping forecasts**. The seasonal rule is active for 184 and 72 forecasts respectively. Never add the two runs.

We report mean absolute error, $\mathrm{MAE}=\frac1N\sum_{k=1}^N|p_k-y_k|$. Lower is better. Errors stay in the original units. We pool company-quarters within each measure. Large businesses can dominate errors in crore and longer histories contribute more observations. The [full report](../reports/Trend-and-Seasonality.md) separates all six companies and gives the issue, target and outcome dates for each estimate.

## 6 · Results

### Full history, 52 outcomes per row

| Average absolute miss | Fixed rate | Variable rate | Last | Drift | Trend | Combined | Combined vs variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS, ₹ per share | 1.5896 | 1.5897 | 1.6294 | 1.8729 | 1.5792 | **1.5459** | −2.75% |
| Revenue, ₹ crore | 4,060.89 | 4,060.54 | 2,305.92 | **1,546.21** | 1,951.35 | 2,216.95 | −45.40% |
| Owner profit, ₹ crore | **641.11** | 641.12 | 687.11 | 801.04 | 705.13 | 654.98 | +2.16% |
| Owner margin, percentage points | **1.3810** | 1.3816 | 1.4562 | 1.7557 | 1.4579 | 1.5093 | +9.25% |

The final column is $100(\mathrm{MAE}_{combined}/\mathrm{MAE}_{variable}-1)$. A negative value means a smaller error. Combined missed by less than each existing model on 28 of 52 EPS forecasts, 47 revenue forecasts, 27 profit forecasts and 20 margin forecasts. Profit shows why counting wins alone can mislead. Larger losses outweighed the extra wins.

### Revenue by company, ₹ crore MAE

| Company | Fixed rate | Variable rate | Drift | Trend | Combined |
| --- | ---: | ---: | ---: | ---: | ---: |
| INFY | 2,058.62 | 2,058.27 | 946.15 | **891.48** | 1,015.84 |
| TCS | 2,559.67 | 2,559.51 | **1,212.48** | 1,382.00 | 1,431.14 |
| HCLTECH | 1,547.79 | 1,547.22 | 720.12 | 577.43 | **568.57** |
| RELIANCE | 33,326.08 | 33,324.89 | **9,964.00** | 16,022.62 | 19,250.77 |
| SUNPHARMA | 764.00 | 763.89 | 746.46 | 515.69 | **416.07** |
| TATACONSUM | 407.79 | 407.74 | 167.32 | **86.77** | 132.61 |

**Does company size change the ranking?** A ₹1,000 crore miss means very different things across issuers. As a sensitivity check, compare each method $j$ with the fixed model within each company $c$, then give each company one vote,

$$
R_j=\frac{100}{6}\sum_{c=1}^6\left(\frac{\mathrm{MAE}_{c,j}}{\mathrm{MAE}_{c,\mathrm{fixed}}}-1\right).
$$

On this scale, median trend alone reduced revenue error by 54.76%, Combined by 52.21% and drift by 48.59%. Drift had the lowest pooled miss in crore, helped by its smaller errors at Reliance. The two summaries answer different questions. Percentages can be unstable when the baseline error is small. The [report](../reports/Trend-and-Seasonality.md) includes both summaries for every measure and starting date.

**A real replay example.** On 3 August 2026, the latest eligible Sun Pharma operating revenue was ₹15,299.88 crore. The matching September 2025 amount was ₹14,478.31 crore. Annual differences were ₹1,186.92, ₹1,845.08, ₹1,652.95 and ₹1,448.48 crore. Their median was ₹1,550.715 crore, giving a seasonal estimate of ₹16,029.025 crore. [June filing](https://sunpharma.com/wp-content/uploads/2026/07/Q1FY27-SPIL-Financial-Results.pdf#page=1) · [Earlier reports](../reports/Sector-Comparison.md)

Trend gave ₹15,608.864 crore. Combining Last, Trend and Seasonal at about 27.19%, 32.43% and 40.38% gave ₹15,694.504 crore. The September result became eligible on 2 November at ₹16,198.71 crore. The miss was ₹504.206 crore. Seasonal alone came closer on this particular quarter. The statement reports millions of rupees, which we divide by ten for crore. [September filing, page 1](https://sunpharma.com/wp-content/uploads/2026/10/SPIL-Q2FY26-Financial-Results.pdf#page=1)

### Same start, 24 outcomes per row

| Average absolute miss | Fixed rate | Variable rate | Last | Drift | Trend | Combined |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS, ₹ per share | 1.8888 | 1.8889 | **1.8754** | 2.0803 | 2.1533 | 1.9291 |
| Revenue, ₹ crore | 7,357.61 | 7,357.30 | 3,924.44 | **2,252.91** | 3,267.41 | 3,854.85 |
| Owner profit, ₹ crore | **899.91** | **899.91** | 948.72 | 1,089.84 | 1,130.16 | 960.02 |
| Owner margin, percentage points | **1.3043** | 1.3046 | 1.4195 | 1.6095 | 1.5822 | 1.4564 |

The EPS improvement disappears with a common start. Revenue retains a large improvement over both existing learners. Drift again has the lowest pooled revenue error. The apparent profit tie comes from rounding. Fixed has a slightly smaller unrounded error.

### Did adding seasonal information help?

An **ablation** repeats the whole training and prediction process with a component disabled. No season learns from Last and Trend. No trend learns from Last and Seasonal. The disabled slot stays inactive throughout, including on updates. The 46 matched outcomes below exclude each company’s first prediction. Each row uses the same outcomes for all five columns.

| Average absolute miss | Year ago | Adjusted seasonal alone | No trend | No season | Combined |
| --- | ---: | ---: | ---: | ---: | ---: |
| EPS, ₹ per share | 2.1596 | 2.1304 | 1.6076 | **1.4822** | 1.5107 |
| Revenue, ₹ crore | 6,360.54 | 2,692.79 | 2,423.35 | **2,107.63** | 2,236.80 |
| Owner profit, ₹ crore | 926.17 | 946.92 | 673.41 | 658.52 | **648.16** |
| Owner margin, percentage points | 1.6818 | 2.2360 | 1.5774 | **1.3518** | 1.4638 |

Adding the seasonal vote lowered pooled profit error relative to Last plus Trend. It raised EPS, revenue and margin errors. Comparing the entire system to the older models changes several ingredients at once. This component test helps distinguish the influence of seasonal information. Neither comparison shows that a seasonal pattern will persist.

## 7 · Reproduction and limits

```sh
python3 -m stocksml.season_study
python3 -m unittest discover -s tests -p 'test_patterns.py'
```

The first command regenerates [the full report](../reports/Trend-and-Seasonality.md) offline. The code uses standard-library decimal arithmetic. `stocksml/patterns.py` holds `quarterly-patterns-v1`, `stocksml/speed.py` performs the feedback update, `stocksml/targets.py` saves and scores new level calls, and `stocksml/sectors.py` and `stocksml/season_study.py` construct the paired replays. Tests use temporary databases.

The estimator, seasonal baseline and online updates draw on [established work](../research/References.md). The research question is whether this particular combination improves one-quarter forecasts under realistic disclosure delays. The archive was already used in development. Six companies, shared dates and at most two full annual cycles per input window give limited independent evidence. We cannot infer statistical significance, market returns or future accuracy from these results.

**Next test.** Keep every saved forecast and separately evaluate future matched results against fixed rate, variable rate, Last and the existing revenue drift control. Report company-level errors, missingness and forecast lead times. Use a new evaluation period for any rule that chooses different experts by target. The older [prospective revenue protocol](20-Live-Results-and-Trend.md) stays separate.
