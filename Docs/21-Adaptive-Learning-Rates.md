# How fast should StocksML learn from an error?

[Learning guide](00-Start.md) · [Every forecast and result](../reports/Adaptive-Rates.md) · [Manuscript](../research/Manuscript.md)

**The key question is whether a stronger update last time would have helped this time.** If yes, the trial increases its learning rate. If that change would have pushed the forecast further from the result, it slows down. A large miss alone cannot tell us which way to go.

Open **Learning example → Forecasts → Diluted EPS → Reveal quarterly EPS**. Scroll to **Variable-rate trial**. The two possible outcomes show how the same estimate can lead to opposite adjustments. You can do this offline. The example cannot change a real prediction.

## 1 · What changes?

| Term | Meaning | Example |
| --- | --- | --- |
| Expert | One rule that makes an estimate | Use the last reported EPS |
| Weight $w_i$ | How much influence that rule currently has | 0.30 gives it 30% when everyone participates |
| Learning rate $\eta$ | How sharply we penalise a rule for an error | For a loss of 0.5, the multiplier is 0.607 at rate 1 and 0.368 at rate 2, before normalisation |
| Sensitivity $h$ | How the combined prediction would move for a small increase in the previous log rate | A positive value means the estimate would rise |
| Hypergradient $g$ | How that same change would affect the scaled error | Positive means a faster update would have hurt |
| Frozen | Saved when predicting, before the outcome is available | The estimates, active votes, weights, scale or scale convention, trial rate and sensitivity |
| Paired result | One outcome with both forecasts saved ahead of time | One miss for each model on exactly the same company, target and quarter |

The **main model** already changes its weights after each eligible outcome. It uses a fixed rate of 2 for quarterly diluted EPS, operating revenue and profit attributable to owners, and 1 for owner-margin direction. The **trial** starts from the main weights and initial rate, then maintains its own weights and rate for each company and target. It learns in parallel. Neither system sets a share-price target.

The [earlier experiment](../reports/Learning-Rates.md) combined three models with preset rates. Here we update one rate directly. This is online prediction with expert advice. The exponential weighting step uses [Softmax](09-Softmax-and-Activations.md). There are no neural network layers or GARCH variance estimates.

## 2 · Calculate a change by hand

Harbour Works is fictional. Its last four diluted EPS figures are ₹4, ₹5, ₹6 and ₹7.08. The rules predict ₹7.08 from last quarter, ₹4 from a year ago and ₹5.52 from the four-quarter mean.

1. Start with equal weights. Both models predict ₹5.53333. The first actual EPS is ₹5.41. The miss is about ₹0.12333 per share.
2. The three absolute errors are ₹1.67, ₹1.41 and ₹0.11. Divide by ₹5.52. Their scaled losses are approximately 0.30254, 0.25543 and 0.01993.
3. There is no previous update to judge yet. Keep $\eta=2$. Multiply the three original weights by $\exp(-2\ell_i)$, normalise, then keep 90% of each result and add $0.10/3$. The weights become 26.6578%, 28.9618% and 44.3804%.
4. Replace the oldest quarter with the newly reported ₹5.41. For the second forecast, the rules now predict ₹5.41, ₹5 and ₹5.8725. The weighted estimate is **₹5.496516**. The new error scale is ₹5.8725.
5. A faster first update would have favoured the mean more strongly. The mean is now above the estimate. The sensitivity calculated below is **+0.073279**. A 1% increase in the previous rate would raise this forecast by roughly ₹0.00073.

| Possible second EPS | What would a stronger first update have done? | $g$ | Next $\eta$ |
| --- | --- | ---: | ---: |
| ₹5.00 | Pushed an overestimate higher | +0.012478 | $2\exp(-0.012478)=1.97520$ |
| ₹6.00 | Moved an underestimate closer to the result | −0.012478 | $2\exp(+0.012478)=2.02511$ |
| Exactly the unrounded estimate | No improvement possible at that point | 0 | 2.00000 |

These are alternative outcomes for **one** prediction. The trial would learn from only the one that happened. Its first two predictions normally match the main model. The third can differ once two successive outcomes have arrived. The signed gradient of absolute error uses the direction of the miss. Its size here comes from sensitivity and the scale. The individual experts still pay for the size of their misses.

## 3 · Algorithm for the paper

The implementation identifier is `log-rate-v1`. Let $A$ be the set of experts that participated, $S=\sum_{i\in A}w_i$, $K=3$ and $\rho=0.10$. An expert with no vote is absent from $A$. A Stable vote has value zero and participates.

### Issue the forecast before seeing the result

For input estimates $x_i$ and saved weight derivatives $d_i=\partial w_i/\partial\log\eta$ from the last update, freeze

$$
p=\frac{\sum_{i\in A}w_i x_i}{S},
\qquad
h=\frac{\sum_{i\in A}d_i(x_i-p)}{S}.
$$

The second formula comes from differentiating both numerator and denominator. It also works when News abstains or returns. Initially $d_i=0$. If all active estimates agree, $h=0$ even if the weights could move.

| Target | Inputs $x_i$ | Scale $s$ | Loss for updating each expert |
| --- | --- | --- | --- |
| EPS, operating revenue, owner profit | Last quarter, year ago, mean of four | Mean of the four absolute inputs, floored at 1 in the target unit | $\min(1,\lvert x_i-y\rvert/s)$ |
| Historical continuous owner margin | Last margin, four-quarter mean, persistence estimate | 2 percentage points | Same capped loss |
| Live owner-margin direction | Business, Market, News votes in $-1,0,1$ | 2 direction steps | $\lvert x_i-y\rvert/2$ |

The scale uses only information available at issue. The EPS floor is ₹1 per share. For each money total the floor is ₹1 crore. The actual live class $y$ comes from the change in verified owner margin. At least +0.50 percentage points means Up, at most −0.50 means Down, otherwise Stable.

### On the first eligible result, adjust the rate

Use the **uncapped** scaled absolute forecast error $L=\lvert p-y\rvert/s$ for the rate decision. Differentiate through just the preceding weight update. Choose zero as the subgradient of absolute error at an exact match.

$$
g=\operatorname{sign}(p-y)\frac{h}{s},
\qquad
\eta^+=\operatorname{clip}_{[0.25,4]}
\left(\eta_{\rm current}\exp\left(\operatorname{clip}_{[-0.5,0.5]}(-g)\right)\right).
$$

This is one step in log space with a fixed step coefficient of 1. Exponentiation keeps the rate positive. A single step can multiply it by roughly 0.607 to 1.649 before the outer bounds. These limits are experimental design choices. We have no evidence that they are optimal.

For the direction trial, $p$ is the continuous combined vote. A hard threshold is flat almost everywhere, so it would provide no useful derivative. We separately turn $p$ into Up at $p\ge0.25$, Down at $p\le-0.25$ and Stable otherwise. The reported comparison uses the discrete penalty $\lvert\mathrm{call}-y\rvert/2$. A lower continuous error need not change the final call.

### Update the weights and save the next sensitivity

Use the newly chosen rate with the participating experts' individual losses. Take current weights at the instant feedback arrives. Recompute $S$ on the original active set. Within that set define

$$
q_i=\frac{w_i\exp(-\eta^+\ell_i)}{\sum_{j\in A}w_j\exp(-\eta^+\ell_j)},
\qquad
\bar\ell=\sum_{i\in A}q_i\ell_i.
$$

The derivative of $q_i$ with respect to $\log\eta^+$ is $q_i\eta^+(\bar\ell-\ell_i)$. It is positive for a rule with below-average loss. Apply the same recovery step to both paths.

$$
w_i^+=(1-\rho)
\begin{cases} S q_i & i\in A\\ w_i & i\notin A\end{cases}
+\rho/K,
\qquad
d_i^+=
\begin{cases}
(1-\rho)S q_i\eta^+(\bar\ell-\ell_i) & i\in A\\
0 & i\notin A.
\end{cases}
$$

The weights sum to one and the derivatives sum to zero. This is a **local derivative with respect to the applied rate**. Earlier weights, losses and active sets are held fixed. We do not differentiate through older updates, the rate-selection rule or clipping. The method can react to noise. It carries no guarantee of lower future error.

### Respect time and missing evidence

- Save both predictions before the outcome, then wait for a matching eligible filing. Each prediction receives at most one grade. Reloading the app uses the saved state.
- For amounts and EPS there is one open forecast per company and target. A change in issuer or reporting basis can exclude a result. A reset starts the trial without a prior derivative.
- Several direction calls can overlap. A delayed filing uses the sensitivity frozen with that prediction and applies the step to the latest state in arrival order. That gradient can be stale. Do not reorder grades to make the experiment look better.
- Old records without a trial forecast stay outside paired evaluation. A missing news vote receives no direct loss. The 10% recovery step still applies to all three experts. The separate 72-hour news screen does not train this rate.

## 4 · What happened on historical filings?

We replayed INFY, TCS and HCLTECH in release order. The first four observations initialise each series. From March 2024 through September 2026 each issuer contributes 11 quarterly pairs per level. The continuous margin exercise ends in March 2026 with nine pairs per issuer. No historical News votes were invented.

Mean absolute error is $\mathrm{MAE}=\sum_t |p_t-y_t|/n$. Lower is better. Wins, ties and losses compare the variable rate against the fixed rate using unrounded absolute errors.

| Measure | Pairs | Fixed-rate MAE | Variable-rate MAE | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: |
| Diluted EPS, ₹ per share | 33 | 1.645132 | 1.645141 | 13 / 6 / 14 |
| Operating revenue, ₹ crore | 33 | 2055.361151 | 2054.999151 | 23 / 6 / 4 |
| Owner profit, ₹ crore | 33 | 567.836967 | 567.837965 | 15 / 6 / 12 |
| Historical owner margin, percentage points | 27 | 1.232340 | 1.232558 | 11 / 7 / 9 |

**Decision for now.** Keep the established model as the main prediction. Revenue error fell about ₹0.362 crore, just 0.018% of the original MAE. The trial had slightly larger average errors elsewhere. It won more individual profit forecasts than it lost, yet the larger misses outweighed the smaller wins. A simple last-quarter revenue estimate scored ₹1,127.76 crore MAE, substantially better than either weighted version. See the [simple quarterly controls](../reports/Quarterly-Comparison.md) and [margin controls](../reports/Validation-FY26.md).

These are 126 forecast comparisons on overlapping outcomes from three IT firms. They share dates, issuers and financial inputs. Pooling errors across units would be misleading. The data were used in development. The comparison cannot establish performance on fresh quarters, on the live direction model with news, or in other sectors. The [prospective plan](../research/Paper-Plan.md) specifies how to collect new pairs.

## 5 · Reproduce and challenge the method

Run these commands from the project root. The replay reads the bundled disclosures and uses temporary state. It needs no credentials.

```sh
python3 -m stocksml.speed_study
python3 -m unittest discover -s tests -p 'test_adaptive_rates.py'
```

The [row-level report](../reports/Adaptive-Rates.md) lists issue date, grade date, both estimates, the actual and the trial rate before and after grading. Tests compare the analytic slope with small positive and negative changes to the log rate, including cases where the active experts change. They also check delayed outcomes, repeated runs, older records and the worked example.

The method builds on [exponential weighting](https://doi.org/10.1006/jcss.1997.1504), [fixed share](https://mwarmuth.bitbucket.io/pubs/J39.pdf) and [Baydin et al. on hypergradient descent](https://arxiv.org/abs/1703.04782). Our research question concerns this bounded, one-step adaptation with delayed company disclosures and missing votes. We make no claim to have invented hypergradient descent, proved a regret bound or demonstrated a statistically reliable gain.
