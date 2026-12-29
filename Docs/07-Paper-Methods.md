# 7 · Paper methods · Does an adaptive forecast benefit from measuring persistence?

[Learning guide](00-Start.md) · [Model card](../Model/README.md) · [Paper plan](../research/Paper-Plan.md) · [References](../research/References.md)

**Draft for the methods section of the StocksML paper** · Model `owner-margin-v1` · [Code and data revision](https://github.com/CodeNebula-Dev/StocksML/tree/8ecfbe328f9ce60c45b36cdcbe543d25d6f62c65)

We ask two separate questions. Does measuring the persistence of a change improve the next quarter's margin forecast? Does learning from earlier mistakes improve the way we combine forecasts? To separate these effects, we vary the persistence rule and the weighting rule independently.

## 1 · Data and prediction target

This chapter preserves the original numerical pilot. The [current manuscript](../research/Manuscript.md) names the StocksML Adaptive Margin Ensemble, reports the expanded sample and derives the separate Business, Market and News update in section 3.4.

We replayed 31 consolidated quarterly filings from Infosys, TCS and HCLTech. The [filing register](../research/References.md) records the source pages and release dates. The archive begins in March 2023 and ends in March 2026 for Infosys and March 2025 for the other two firms. For date-only disclosures, we assumed availability at 18:00 IST on the next trading session after publication.

For each company, let $m_t$ be 100 times profit attributable to owners divided by revenue from operations in quarter $t$. We forecast the first eligible reported value of $m_{t+1}$. We use the latest four consecutive quarterly margins available at the decision cutoff. Previous forecast errors affect the weights for that company alone.

## 2 · Measuring persistence

Fix the oldest margin $r=m_{t-3}$ as the reference for one forecast. It is the same fiscal quarter one year before the target. Let $d_j=m_{t-2+j}-r$ for $j=0,1,2$. Orient the gaps by $x_j=\operatorname{sign}(d_0)d_j$ so that the opening gap is nonnegative.

At tolerance $b$, an episode starts if $x_0>b$. It closes on an opposing move below $-b$ or two successive gaps with magnitude at most $b$. The following bounds describe all tolerances for which the original episode remains open.

$$
R=\max(0,-\min_j x_j),\qquad
H=\min\left(x_0,\min_{j=1,2}\max(|x_{j-1}|,|x_j|)\right).
$$

The condition is $R\le b<H$. The lower bound excludes reversals. The upper bound requires a material opening and excludes a confirmed fade. An empty interval, including a zero opening gap, gives zero support.

For the exploratory range $L=0.20$ to $U=0.50$ percentage points (pp), the surviving fraction is

$$
A=\frac{\max(0,\min(U,H)-\max(L,R))}{U-L}.
$$

The [interval derivation](02-Mathematics.md) explains the endpoints. The fraction measures sensitivity to tolerance selection. **Using that fraction to forecast profitability is the hypothesis under test.** A value of 0.8 means 80% of the chosen tolerances keep the episode open. It gives no probability that margins will stay high.

## 3 · Forecast and learning rule

Three rules, called experts, predict the same target. They use the latest margin, the arithmetic mean of four margins and a blend of the reference and latest margins.

$$
f_1=m_t,\qquad f_2=\frac14\sum_{k=0}^{3}m_{t-k},\qquad
f_3=r+A(m_t-r),\qquad \hat y=\sum_{i=1}^3w_i f_i.
$$

Each company starts with $w_i=1/3$. When the outcome $y$ becomes eligible, each expert receives a loss based on its own frozen prediction. With cap $C=2$ pp, learning rate $\eta=1$ and uniform share $\rho=0.10$, the update is

$$
\ell_i=\min(1,|f_i-y|/C),\quad
q_i=\frac{w_i e^{-\eta\ell_i}}{\sum_j w_j e^{-\eta\ell_j}},\quad
w_i^{\mathrm{next}}=(1-\rho)q_i+\rho/3.
$$

Smaller errors preserve more influence before normalisation. The uniform share keeps every weight at least $\rho/3$. The weights adapt. The formulas and settings stay fixed during the replay. The model uses **no neural activation function**. The intermediate vector $q$ equals the softmax of $\log w_i-\eta\ell_i$. The final forecast is a weighted average. See [the worked update](03-Online-Learning.md).

### Algorithm 1 · Replay with delayed feedback

```text
For each company, initialise equal weights for the main and control models.
For each eligibility date in chronological order:
    Collect all versions eligible on this date.
    For each newly observed quarter with a pending forecast:
        Score the saved estimates against its first eligible result once.
        Update each model's weights using its own saved expert estimates.
    For each first release with four consecutive quarters before the target quarter ends:
        Calculate the three experts and the seasonal control.
        Save forecasts, input versions, current weights and target quarter.
    Record skipped cases and preserve forecasts still awaiting outcomes.
```

A correction can inform subsequent windows. It cannot change an issued forecast or trigger a second score. The [replay code](https://github.com/CodeNebula-Dev/StocksML/blob/8ecfbe328f9ce60c45b36cdcbe543d25d6f62c65/stocksml/adaptive.py) scores a result before using it to update the next forecast.

## 4 · One observation, from forecast to update

In the historical reconstruction on **19 April 2024**, Infosys had a latest margin of 21.0136%. Support was 19.43%. With equal weights the model estimated **18.2700%** for June. On **19 July 2024**, the first eligible June result gave **16.1974%**. The direction was correct and the magnitude was 2.0726 pp too high.

| Expert | Frozen estimate | Absolute error (pp) | Weight for next forecast |
| --- | ---: | ---: | ---: |
| Latest | 21.0136% | 4.8163 | 21.90% |
| Four-quarter mean | 17.0863% | 0.8889 | 35.70% |
| Persistence | 16.7101% | 0.5127 | 42.40% |

The latest rule's learning loss stops at 1 because its error exceeds 2 pp. The evaluation retains the entire 4.8163 pp miss. The [lab notebook](06-Worked-Replay.md) links all five filings and reproduces this sequence.

## 5 · Comparisons and pilot results

The control replaces $f_3$ with $r$ and learns its own weights. We also evaluate both expert sets at fixed equal weights. Mean absolute error (MAE) is the average of $|\hat y-y|$ over the same scored cases. Lower is better.

| Third expert | Equal weights MAE (pp) | Learned weights MAE (pp) |
| --- | ---: | ---: |
| Same quarter last year | 1.0523 | 1.0839 |
| Persistence blend | 1.1245 | 1.1219 |

**What did learning change?** Holding the persistence blend fixed, learning reduced MAE by 0.0026 pp. **What did persistence change?** Holding the update rule fixed, replacing the seasonal expert with the persistence blend increased MAE by 0.0380 pp. The four-quarter mean alone achieved **0.9610 pp**, the lowest error in this comparison.

The [pilot report](../reports/Adaptive-2026-04-24.md) contains 22 reconstructed forecasts, 19 scored outcomes and three pending cases. It weights each scored company-quarter equally. The 16 correct directions refer to margin changes. These development cases cannot establish predictive advantage, causal impact or stock returns.

## 6 · Citations and publication scope

Use these keys from the [BibTeX library](https://github.com/CodeNebula-Dev/StocksML/blob/8ecfbe328f9ce60c45b36cdcbe543d25d6f62c65/research/references.bib). The [annotated register](../research/References.md) explains each source's role.

| Paper section | Material and attribution |
| --- | --- |
| Related work | Compare threshold monitoring with `Asarin2012` and `Bakhirkin2018`. Establish whether the recurrence has already been published before claiming priority. |
| Methods | Cite the exponential weighting and sharing methods in `FreundSchapire1997` and `HerbsterWarmuth1998`. Cite `Joulani2013` for delayed feedback and `Gama2013` for sequential evaluation. |
| Proposed contribution | Test the connection between threshold support, seasonal blending and adaptation. Include the [decomposition of current input and weight history](05-Research-and-Novelty.md) in the technical appendix. Originality remains open. |
| Worked example | Cite `INFY202403` and `INFY202406` for the March and June statements, alongside the earlier inputs in the lab notebook. |
| Further experiments | The [paper plan](../research/Paper-Plan.md) retains the separate ridge regression comparison with and without persistence. Before testing on fresh data, freeze the settings, group errors by decision quarter and specify uncertainty and minimum improvement criteria. |
| Outside this pilot | The subsequent on-demand company review, news labels, market prices and fictional LABCO tutorial are excluded from the empirical sample. |

### Additional methods for the paper

The [data and headline algorithm](08-Automated-Data-and-News.md) specifies issuer matching, timestamp filters, duplicate handling, financial comparisons, abstention rules and proposed validation. Describe it in a separate methods appendix while its predictive value remains untested. The [Softmax derivation](09-Softmax-and-Activations.md) explains the expert normalisation in section 3. Exponential weighting and sharing have established precedents. The activation examples illustrate future design choices.

## Reproduce the draft

The [forward feedback supplement](10-Automated-Feedback-and-Outcomes.md) describes the newer three-class target, specialist votes, delayed updates, equal-vote comparison and missing outcomes. Keep its real-time record, clocks and denominators separate from this numerical replay.

Run from the project root at the linked revision. The tests include 23,430 comparisons of the [interval algorithm](https://github.com/CodeNebula-Dev/StocksML/blob/8ecfbe328f9ce60c45b36cdcbe543d25d6f62c65/stocksml/impact.py) against direct tracking. These check implementation agreement. The forecast experiment addresses a separate empirical question.

```sh
python3 -m unittest discover -s tests -v
python3 -m stocksml.learn --as-of 2026-04-24
```
