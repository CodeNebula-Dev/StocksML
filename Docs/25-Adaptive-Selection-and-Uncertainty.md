# 25 · How much should we trust each forecast?

[Learning guide](00-Start.md) · [Full comparison by company](../reports/Adaptive-Selection.md) · [Manuscript](../research/Manuscript.md) · [Previous lesson](24-Shared-Forecasts.md)

**Finding.** The adaptive blend reduced average errors against the fixed-rate forecast for all three live numerical targets in a six-company replay. Equal weights gave smaller errors on EPS and owner profit. A simple trend won on revenue. The ranges missed more often than intended. Keep the blend as a research trial while collecting fresh outcomes.

## 1 · Try it in the dashboard

Open **Learning example → Forecasts → Diluted EPS**. The company in this exercise is fictional. The dashboard uses a temporary database and the same forecast code as a tracked stock.

1. The March 2026 blend predicts **₹6.60** per share. The range is **₹5.74 to ₹7.47**. The fixed-rate forecast underneath is ₹5.53.
2. Choose **Reveal result**. The company reports **₹5.41**. The blend missed by ₹1.19 and the actual was about ₹0.33 below the lower endpoint.
3. Open **31 Mar 2026 · Blend result**. The fixed and variable models each missed by ₹0.123. The trend and seasonality trial missed by ₹2.153.
4. Read the June forecast. The blend now predicts **₹5.73** with a range of **₹5.02 to ₹6.44**. Fixed-rate influence rose from 20.74% to 23.93%. Other companies also reported during this interval. The changed inputs, new peer evidence and the company's own result all contribute to the new decision.

**Three numbers answer different questions.** The point forecast is the estimate. The weight is a model's share in making it. Coverage is the fraction of previously issued ranges that contained their actual outcome. A model carrying 24% of the weight has no implied 24% chance of being correct.

## 2 · Which models compete?

The procedure is an **online ensemble**. At each new forecast it recomputes influence from previously observed errors. We call this soft model selection. We also test hard selection, which uses only the lowest-penalty model and averages any ties.

| Evidence available | Models compared on the same quarter |
| --- | --- |
| One to three consecutive verified levels and a saved shared forecast | Repeat the latest amount, [Shared](24-Shared-Forecasts.md) |
| Four or more, with matching saved forecasts | Repeat, [Fixed rate](19-Quarterly-Forecasts.md), [Variable rate](21-Adaptive-Learning-Rates.md), [Trend and seasonality](23-Trend-and-Seasonality.md), Shared |
| Revenue with the full set | Also include the endpoint trend, latest revenue plus one third of its change since three quarters earlier |
| Numerical owner margin, historical experiment only | Repeat, Fixed, Variable, Trend and seasonality, in percentage points |

There are separate histories for consolidated diluted EPS, operating revenue and net profit attributable to owners. A profit miss cannot lower a model's EPS weight. The eight descriptive financial measures, prices, news and the live Up/Stable/Down margin judgement keep their existing roles. This trial estimates next-quarter accounting figures.

The full set has correlated forecasts. Fixed and Variable can even produce identical estimates. Treating each as one candidate can give their shared approach substantial combined influence. A useful future comparison would group related forecasts before weighting.

## 3 · What information is allowed?

- Define the **base** as the latest eligible quarter used to forecast the next quarter. Freeze a new decision only while the target quarter is still open. An existing open forecast can enter at today's check time. No selector decision is backdated.
- For each forecast, consider only grades of this version and measure whose target ended by the base and whose release was eligible by the information cutoff. The live tracker also checks capture times. Eligibility switches at 18:00 India time. A late report cannot change a previously saved forecast.
- Deduplicate by company and target quarter. A tracked grade takes precedence over a simulation. Match the candidate set and, within the issuer, the reporting basis and any known share identifier. Keep the latest 40 matches, ordered by eligibility date, quarter end and symbol.
- Start live learning with dated errors from the reviewed six-company replay. Keep simulated counts separate from tracked results. The two-model case draws its historical seed from one-filing simulations at other companies. A real second or third filing may make Shared more informative than that simulation. Report these histories separately in a future trial.
- Score all available first releases before issuing new decisions. Unreported quarters stay pending. Revisions used for previews, failed checks and excluded issuer or basis changes add no grade. A repeated check cannot duplicate a score. Every valid model is scored, even if it had little influence.

## 4 · From past errors to today's weights

Let $i$ denote an earlier forecast, $j$ one of $K$ models, $f_{ij}$ its frozen estimate and $y_i$ the reported result. Its absolute error is $e_{ij}=|f_{ij}-y_i|$. Let $x_i$ be the value known at that forecast's base.

For monetary measures use $s_i=\max(1,|x_i|)$ in the measure's native unit. This handles zero or negative earnings. The separate margin replay uses a fixed two percentage points. With $m_i=\min_j e_{ij}$ and $M_i=\max_j e_{ij}$ define a **relative penalty**

$$
d_{ij}=\frac{e_{ij}-m_i}{M_i-m_i+0.01s_i}.
$$

The best model on that result receives zero penalty. All models tie at zero when they make equally large errors. The extra 1% of scale keeps tiny differences from becoming decisive. An outcome where all models are badly wrong still contributes its full blend error to uncertainty.

Let $a_i$ count quarter steps from the earlier **target** to today's **base**. A result for the current base has age zero. Give more importance to recent results and double the contribution for the current company $c$.

$$
h_i=0.8^{a_i}(1+\mathbf{1}\{c_i=c\}),\qquad
R_j=\frac{\sum_i h_i d_{ij}}{2+\sum_i h_i}.
$$

The extra two in the denominator shrink the penalty differences when evidence is scarce. Lower $R_j$ earns a larger softmax weight.

$$
p_j=\frac{\exp(-3R_j)}{\sum_k\exp(-3R_k)},\qquad
w_j=0.9p_j+\frac{0.1}{K},\qquad
\widehat y=\sum_j w_j f_j.
$$

With no grades every weight is $1/K$. Since every exponential is positive, the weights sum to one and each model keeps at least $0.1/K$. Even a model that loses influence can recover. We floor the revenue blend at zero. The scale, window, discount, local multiplier, shrinkage, softmax strength and equal share are experimental design choices. We have no evidence that these settings are optimal.

### A two-model calculation you can check

Suppose an earlier peer had a scale of ₹100 crore. Repeat missed by ₹9 crore and Shared was exact. The peer's target is the current base, so its importance is one. There is no other evidence.

| Step | Repeat last | Shared |
| --- | ---: | ---: |
| Relative penalty | 9 / (9 + 1) = 0.9 | 0 |
| Shrunk penalty | 0.9 / 3 = 0.3 | 0 |
| Softmax input | −0.9 | 0 |
| After mixing in the 10% equal share | 31.0145% | 68.9855% |
| Estimate for the new company | ₹100 crore | ₹110 crore |

The blend is $100(0.310145)+110(0.689855)\approx106.90$ crore. Equal influence gives ₹105 crore. One grade is too little for our prediction range.

## 5 · How large could the error be?

A study of forecast errors answers a question that model agreement cannot. All models can agree and miss the same shock.

1. For each earlier eligible decision, use the blend as it was **actually issued**. Calculate $r_i=|y_i-\widehat y_i|/s_i$. Never reconstruct that earlier blend with today's weights.
2. Use the same up-to-40 rows as the selector. Give each residual one place in the sorted list. With fewer than nine, display the count and withhold the range.
3. Set $\alpha=0.20$ and choose the one-based rank $k=\lceil(n+1)(1-\alpha)\rceil$. If $r_{(k)}$ is that sorted residual and $s$ is today's scale, issue

$$
[L,U]=[\widehat y-sr_{(k)},\ \widehat y+sr_{(k)}].
$$

Apply a zero floor to revenue endpoints. EPS and profit can be negative. For each comparison method repeat the procedure with that method's own past errors. The width adapts as older errors leave the window and newly verified ones enter.

**Example.** Nine earlier scaled misses are 1%, 2%, 3%, 4%, 5%, 6%, 7%, 8% and 9%. Rank eight gives 8%. With a scale of ₹100 crore and a forecast of ₹105 crore, the range is ₹97–113 crore. A result of ₹113 crore counts as inside. ₹114.50 crore misses by ₹1.50 crore.

The rank follows the conformal prediction literature. A standard coverage argument needs conditions such as exchangeability, meaning that permuting observations preserves their joint distribution. These companies share shocks, overlap in time and use changing predictors. Our rolling procedure is an empirical range with an **80% target**. It offers no guaranteed coverage for a given company or the next quarter. [Angelopoulos and Bates, sections 1 and 4](https://arxiv.org/abs/2107.07511)

## 6 · How we measure performance

**Mean absolute error** is $\mathrm{MAE}=N^{-1}\sum_i|y_i-\widehat y_i|$. A ₹1 overestimate and ₹3 underestimate average ₹2. We report raw misses, without clipping or the training penalty.

**Coverage** divides the number of results satisfying $L_i\le y_i\le U_i$ by the number of issued ranges with results. We also measure mean width and the interval score. Lower scores reward useful precision and penalise misses. [Gneiting and Raftery, section 6.2](https://doi.org/10.1198/016214506000001437)

$$
IS_\alpha=(U-L)+\frac{2}{\alpha}\left[\max(0,L-y)+\max(0,y-U)\right].
$$

The example's width is 16. A hit scores 16. Missing by 1.50 scores $16+10(1.50)=31$. Very wide ranges incur a cost even when every result is inside.

## 7 · Results on the reviewed statements

We replayed six companies through September 2026, with a register cutoff of 30 November 2026. The archive has 76 releases. Four issuers yield eleven matched quarters each and two yield four each. Each experiment starts without earlier selector grades. Only earlier eligible results enter subsequent forecasts. The same company-quarters recur across measures and scenarios.

| Mean absolute error over 52 forecasts each | Fixed | Variable | Patterns | Shared | Equal | Leader | Blend |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EPS · ₹ per share | 1.5896 | 1.5897 | 1.5459 | 1.6471 | **1.4913** | 1.7000 | 1.5050 |
| Revenue · ₹ crore | 4,060.89 | 4,060.54 | 2,216.95 | 1,727.76 | 2,541.05 | 1,998.57 | 2,161.23 |
| Owner profit · ₹ crore | 641.11 | 641.12 | 654.98 | 684.48 | **618.01** | 700.38 | 622.06 |
| Historical owner margin · percentage points | **1.3810** | 1.3816 | 1.5093 | — | 1.4134 | 1.4155 | 1.4011 |

**Revenue's strongest point forecast was the separate endpoint trend at ₹1,546.21 crore MAE.** The blend beat Fixed on 46 of 52 revenue cases, 33 EPS cases and 32 profit cases. Percentage reductions in pooled MAE were 46.78%, 5.32% and 2.97% respectively. A large issuer can dominate rupee MAE. The selector trains on relative penalties, which can rank models differently from pooled rupee error. Inspect [company rows and mean influence](../reports/Adaptive-Selection.md) before drawing conclusions.

| Blend after warm-up | Inside | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| EPS · ₹ per share | 30 / 40 | 75.0% | 4.3538 | 8.2306 |
| Revenue · ₹ crore | 29 / 40 | 72.5% | 5,581.11 | 10,521.20 |
| Owner profit · ₹ crore | 30 / 40 | 75.0% | 1,740.56 | 3,537.60 |
| Historical margin · percentage points | 34 / 40 | 85.0% | 4.7673 | 7.8834 |

Twelve forecasts per measure lacked nine eligible earlier errors because results arrive with a delay. For the September 2026 EPS target, the TATACONSUM replay issued ₹4.38 with a ₹3.86–4.91 range and observed ₹4.74. SUNPHARMA's ₹8.30 result fell below its ₹11.08–14.01 range. Both cases contribute to the reported coverage. These are historical simulations.

### One-filing starts

Each simulated company contributes only its last level to the current forecast. Its earlier selector errors are withheld. Its data may still have informed forecasts previously made for other companies. This tests limited history at prediction time. A strict unseen-company test would remove the issuer from every stage of training.

| Measure | Repeat MAE | Shared MAE | Blend MAE | Blend coverage |
| --- | ---: | ---: | ---: | ---: |
| EPS · ₹ per share | 1.6130 | 1.6407 | 1.6233 | 39 / 51 |
| Revenue · ₹ crore | 2,610.84 | 2,188.73 | 2,333.30 | 34 / 51 |
| Owner profit · ₹ crore | 839.43 | 840.94 | 838.92 | 39 / 51 |

There were 66 point forecasts per measure, with four earlier pairs skipped for unavailable peer changes. Shared alone beat the revenue blend. The owner-profit improvement was small. The worst coverage was 66.7% on revenue. These overlapping experiments give no basis for replacing all models with one winner.

## 8 · Reproduce and extend

```sh
python3 -m stocksml.selection_study
python3 -m unittest discover -s tests -p 'test_selection.py'
```

The code lives in `stocksml/selection.py`, `stocksml/selection_live.py` and `stocksml/selection_study.py`. The live ledger keeps `quarterly-selector-v1` calls and grades in `selector_events`. The archive and the dashboard example never count as prospective successes. A tracked review or a scheduled dashboard check reads available results and performs the updates.

Exponential weighting, delayed feedback and quantile-based intervals have established precedents. [Freund and Schapire](https://doi.org/10.1006/jcss.1997.1504) and [Joulani et al.](https://proceedings.mlr.press/v28/joulani13.html) provide background. The proposed contribution to study is the combination of matched, first-release forecasts, relative penalties and automatically audited ranges. No claim of mathematical novelty or live superiority follows from this replay.

For the next test, freeze the rules and lead-time requirements before observing new reports. Evaluate entirely held-out issuers and later quarters, group errors by release period, and compare coverage with the equal blend and simple trend. Inspect both range width and misses before considering a change to the default forecast.
