# 18 · Forecasting quarterly EPS and learning from errors

[StocksML](../README.md) · [Model card](../Model/README.md) · [Paper](../research/Manuscript.md) · [Infosys replay](../reports/EPS-Infosys.md)

**What does ₹5.53 mean?** Before a fictional company releases its March results, StocksML estimates that its diluted earnings for that three-month period will be ₹5.53 per share. When the actual result arrives, it measures the miss, updates the influence of three estimating rules and uses the new weights for the next forecast.

Open **Learning example → Forecasts → Diluted EPS → Reveal quarterly EPS** to follow the numbers below. Resetting the example discards the simulation. Real saved calls remain unchanged.

## 1 · What the model learns

| Question | Answer |
| --- | --- |
| What is the target? | The next quarter's consolidated diluted earnings per share, in rupees per ordinary share. We use the disclosed three-month amount. |
| What does it know at issue? | Four consecutive, comparable, eligible quarterly EPS values and the weights earned from previously scored EPS predictions for this company. |
| What kind of ML is this? | Online supervised regression by prediction with expert advice. A regression outputs a number. Online means an update occurs when the corresponding label becomes available. |
| What is an expert? | A deterministic forecasting rule. Here the rules carry forward the last value, use a seasonal comparison or smooth four quarters. |
| What is trained? | Three nonnegative weights per company and target. New live forecasts begin with one third each. Training is delayed until an eligible actual arrives. |
| Where does Softmax enter? | In the relative weight update. The numerical forecast is a weighted mean. There are no neural network layers or activation functions to train. |
| What stays separate? | The annual EPS card, price ratios, news, market movement and the owner-margin direction learner. EPS errors do not change the Business, Market or News votes. |

**Accounting definition.** Basic EPS divides profit available to ordinary shareholders by the weighted average ordinary shares outstanding. Diluted EPS adjusts both earnings and the share count for dilutive potential ordinary shares. StocksML uses the issuer's reported diluted EPS. Annual EPS divided by four, basic EPS, a trailing-twelve-month value and group profit divided by shares outstanding at quarter end are unsuitable substitutions. [Ind AS 33, paragraphs 10, 30–32 and 64–66](https://www.mca.gov.in/Ministry/pdf/IndAS33_2020_10112020.pdf)

The **Parameters** tab measures a past financial year. The **Forecasts** tab estimates a future quarter. A per-share earnings estimate is different from a dividend, a return or a future share price.

## 2 · Forecast before seeing the outcome

Write $y_t$ for the latest eligible three-month diluted EPS and $y_{t+1}$ for the unknown result. The forecasts are

$$
x_1 = y_t,\qquad x_2 = y_{t-3},\qquad
x_3 = \frac{1}{4}\sum_{j=0}^3 y_{t-j}.
$$

- **Last quarter** responds immediately to a change. A one-off gain can make it too optimistic.
- **Same quarter last year** uses $t-3$ because the target is $t+1$. For a March forecast issued from December, the comparison is the previous March. A business that has grown rapidly may make this stale.
- **Four-quarter mean** smooths a noisy quarter. It can lag a persistent change.

Weights $w_i$ sum to one. The prediction is $\hat y_{t+1}=\sum_i w_i x_i$. As a check, it lies between the smallest and largest expert estimates. This also means a sudden change beyond all three estimates cannot be forecast in full. The program uses decimal arithmetic and rounds for display.

**Harbour Works, the fictional example**

| Quarter ended | Reported diluted EPS |
| --- | ---: |
| March 2025 | ₹4.00 |
| June 2025 | ₹5.00 |
| September 2025 | ₹6.00 |
| December 2025 | ₹7.08 |

The mean is ₹5.52. With equal weights the forecast for **March 2026** is

$$
\hat y=(7.08+4.00+5.52)/3=5.533333\ldots
$$

The ledger freezes the four inputs with their source and eligibility dates, target period, issue timestamp, expert estimates, weights, loss scale, settings, equal-weight comparison and combined forecast. A second review cannot change these numbers.

## 3 · What counts as an error?

The March result is **₹5.41**. Define signed error as estimate minus actual. Positive means too high, negative means too low. The combined estimate was high by ₹0.12333 per share. The model reports absolute error in rupees and learns from each expert's own miss.

To make the update sensitive to the size of the company's normal earnings, freeze a scale before seeing the result. Here $s$ and the errors have units of rupees per share. The training loss is dimensionless.

$$
s=\max\left(1,\frac14\sum_{j=0}^{3}|y_{t-j}|\right),
\qquad \ell_i = \min\left(1,\frac{|x_i-y_{t+1}|}{s}\right).
$$

In the example $s=5.52$. Using absolute values avoids cancellation when some quarters have losses. The ₹1 floor handles near-zero earnings. The cap limits the influence of a single unusual result. Two misses above the cap incur the same learning penalty. The unbounded rupee errors remain visible in the evaluation.

## 4 · Adjust weights automatically

Start with $w_i=1/3$. Use learning rate $\eta=2$ and sharing fraction $\alpha=0.10$.

$$
u_i=w_i\exp(-\eta\ell_i),\qquad
q_i=\frac{u_i}{\sum_j u_j},\qquad
w_i^{\mathrm{new}}=(1-\alpha)q_i+\frac{\alpha}{3}.
$$

| Rule | Forecast | Signed error | Loss | Unnormalised $u_i$ | Normalised $q_i$ | Next weight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Last quarter | 7.08 | +1.67 | 0.30254 | 0.18201 | 25.92% | 26.66% |
| Same quarter last year | 4.00 | −1.41 | 0.25543 | 0.19999 | 28.48% | 28.96% |
| Four-quarter mean | 5.52 | +0.11 | 0.01993 | 0.32031 | 45.61% | 44.38% |

For the mean rule, $0.11/5.52\approx0.01993$. Its unnormalised weight is $(1/3)\exp(-2\times0.01993)\approx0.32031$. Divide by the sum of all three unnormalised weights, then mix 90% of that result with 10% of the uniform distribution. This gives $0.9(0.45608)+0.1/3\approx0.44380$.

**Why this works mathematically.** Before sharing, the weight ratio satisfies

$$
\frac{q_i}{q_j}=\frac{w_i}{w_j}\exp[-\eta(\ell_i-\ell_j)].
$$

When rule $i$ makes a smaller error than rule $j$ and the clipped losses differ, its relative influence increases in the exponential step. Uniform sharing then pulls every weight toward one third. The final weights sum to $(1-\alpha)+\alpha=1$ and each is at least $\alpha/3$, about 3.33%. A rule can recover after a poor run. Each weight measures influence. It gives no probability that a rule is right.

**Softmax.** For positive weights, $q=\operatorname{softmax}(\log w-\eta\ell)$. The code multiplies by the exponential and normalises directly. This is the same calculation. The [Softmax lab](09-Softmax-and-Activations.md) illustrates the normalisation. The EPS model uses its own units, scale and settings.

The exponential update follows the expert-weighting literature. [Freund and Schapire, 1997](https://doi.org/10.1006/jcss.1997.1504) The uniform mixing step is related to fixed share. [Herbster and Warmuth, 1998](https://doi.org/10.1023/A:1007424614876) In a convention that redistributes a fraction only to the other two experts, the equivalent switching fraction here is $2\alpha/3$. The ₹1 floor, loss scale, three rules, learning rate and sharing fraction are project choices. No optimality, novelty or improvement guarantee follows from the references.

## 5 · How much changed because the model learned?

The new estimates for June 2026 are ₹5.41, ₹5.00 and ₹5.8725. Two things changed simultaneously. The input window moved one quarter and the model learned from its last error. Hold the new inputs fixed to isolate the second effect.

| Calculation | Estimate |
| --- | ---: |
| Previous inputs and previous weights | ₹5.53333 |
| New inputs and previous weights | ₹5.42750 |
| New inputs and updated weights | ₹5.49652 |

- **New financial evidence** moved the estimate by about −₹0.10583.
- **Learning alone** moved it by about +₹0.06902.
- **Total change** was about −₹0.03682. The dashboard now displays ₹5.50.

For successive input vectors $x,x'$ and weights $w,w'$, add and subtract the middle estimate.

$$
{w'}^\top x'-w^\top x =
\underbrace{w^\top(x'-x)}_{\text{input effect}}+
\underbrace{(w'-w)^\top x'}_{\text{latest learning effect}}.
$$

This identity attributes movement in the estimate under a specified order. It cannot establish that learning improved the outcome. After multiple updates, the old weights can differ from equal weights. To test cumulative value, retain the equal-weight forecast on each target and compare errors later.

## 6 · What runs automatically?

~~~text
Review an eligible NSE company and register its latest quarter
On each check, accept eligible original diluted EPS observations
If there is a pending forecast and its matching result has arrived
    compare issuer and share basis
    if comparable, score its frozen estimates once and update weights
    otherwise mark the comparison excluded and reset for the new basis
If there is no pending forecast and four consecutive comparable quarters exist
    verify the next target quarter is still open
    freeze one forecast with the current weights
Commit the company's facts, score and new forecast together
~~~

The [numerical engine](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/targets.py) stores each event under target name, NSE symbol, event type and quarter end. The [EPS adapter](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/eps.py) defines the accounting data and eligibility. The two SQLite tables `numeric_watch` and `numeric_events` live in the private forward database. A configuration mismatch blocks reuse. Each company and target learns independently. The [quarterly comparison](19-Quarterly-Forecasts.md) extends this engine to two amount targets. Owner-margin direction retains its existing voting system.

- A first review needs a recent, complete, consolidated non-financial company quarter. Banks and other recognised financing companies are excluded. Four consecutive EPS readings are needed for a forecast. Zero and negative EPS are valid. Missing values never become zero.
- Only one EPS forecast per company can await an outcome. If the app missed several releases, it grades the original call and may issue for the latest still-open target. There is no retrospective filling of skipped forecasts.
- A matching outcome updates weights once. Repeating the check or restarting leaves the stored call and score unchanged. A later revision cannot rewrite an existing original. A conflict on the same eligibility date or an earlier newly supplied release pauses the affected import for review.
- The comparison key combines ISIN, face value and a share-basis label. A change excludes the affected grade. Four comparable quarters are required before forecasting resumes on the new basis. A split, bonus or restatement can affect comparability even if face value and ISIN stay the same. The API cannot detect every such case. Review corporate actions and use a distinct basis label for each incompatible period in reviewed inputs. The program performs no automatic retrospective rescaling. [Ind AS 33, paragraph 64](https://www.mca.gov.in/Ministry/pdf/IndAS33_2020_10112020.pdf#page=18)

## 7 · Run it and check coverage

~~~sh
python3 -m stocksml.eps
python3 -m stocksml.dashboard
~~~

The first command replays the bundled Infosys statements in a temporary ledger. The second launches the dashboard. Select **Learning example → Forecasts → Diluted EPS** for the fictional walkthrough or enter an eligible symbol. A current terminal review with `python3 -m stocksml INFY --track` also saves an eligible estimate. Run `python3 -m stocksml.dashboard --check` for a single monitoring pass. The dashboard checks local files roughly every 30 seconds while running. A stopped process cannot check results.

**Data paths**

1. The [EPS register](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/eps-filings.csv) supplies 15 observations each for INFY, TCS and HCLTECH, and four for RELIANCE, through September 2026. It supplies historical inputs for the first live estimate. Replay weights are never transferred into the prospective record.
2. A reviewed `data/private/eps/<SYMBOL>.csv` uses that exact header and one original consolidated three-month Ind AS row per period. Use the symbol in uppercase, a public HTTPS filing source, an ISIN, positive face value, `INR_per_share`, and a consistent `share_basis` such as `original`. Use a new label after a basis change. Eligible private rows take priority for matching quarters. The register supplies any remaining covered quarters. Deliver complete files by renaming them into the directory.
3. For automatic online collection, set `TEJHQ_API_KEY` before launch or use `python3 -m stocksml.dashboard --ask-key`. One authorised request can supply EPS, operating revenue, owner profit and the inputs for owner margin. The EPS adapter requires explicit `diluted_eps`, `face_value` and ISIN. It skips flagged, revised or non-quarterly filings. The default API basis label is `original`. The results service documents plan-dependent history. A latest-only response cannot supply four quarters on its own. Provide the earlier history or accumulate it over time. [TejHQ results fields and access](https://tejhq.dev/results)
4. Reviewed or bundled rows take priority over overlapping API periods during import. Stored facts remain frozen. The API is queried at startup and approximately every six hours while running, with shorter retries after an outage. The app checks date eligibility at 18:00 IST. API publication dates use the next weekday as an approximation. The register uses explicit study dates. Check exchange holidays, corrections, issuer identity and use permissions before any confirmatory analysis.

## 8 · What did the historical test show?

The [reproducible report](../reports/EPS-Infosys.md) lists every source and forecast. At each simulated date the program reads only eligible results, scores the preceding call and then issues the next one. Fifteen quarters supply four starting observations, eleven scored predictions and one forecast still awaiting its outcome in the archive. Forecasts issued by this historical exercise are separate from the prospective ledger.

Mean absolute error (MAE) is $n^{-1}\sum_{j=1}^{n}|\hat y_j-y_j|$. Each method uses the same eleven realised targets. Lower is better. We retain the full miss even when an expert's training loss hits the cap.

| Method | MAE in ₹ per share |
| --- | ---: |
| Last quarter | 1.7855 |
| Same quarter last year | 1.9818 |
| Four-quarter mean | **1.3352** |
| Equal weights | 1.4405 |
| Adaptive weights | 1.4364 |

Adaptive weights reduced the average error by about ₹0.0041 relative to equal weights. The four-quarter mean did better by about ₹0.1012 relative to the adaptive method. One company and eleven overlapping forecast windows cannot support a general claim of predictive advantage. Report the sample and all comparisons together. Before tuning settings, freeze a new evaluation period, include additional issuers and retain missing or excluded outcomes in the coverage count.

**Why can a live estimate differ from the replay?** Using the same four inputs through September 2026, a fresh live model starts at one third each and gives ₹18.11. The replay has already learned from eleven historical errors and gives ₹18.30. These estimates are for the December 2026 quarter. They are experimental accounting estimates. Neither value is an observed outcome.
