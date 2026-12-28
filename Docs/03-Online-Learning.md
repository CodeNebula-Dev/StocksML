# 3 · How a mistake changes the next forecast

[Learning path](00-Start.md) · [Persistence maths](02-Mathematics.md) · [Next · Statistics](04-Statistics.md)

**The model is an online ensemble for regression with delayed feedback.** Regression predicts a number. An ensemble combines several estimates. We call each rule an *expert* even though each is a small formula. Learning changes their relative influence. A delayed answer comes from a later filing. The source code calls the steps [forecast, settle and update](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/adaptive.py).

### What kind of ML is this?

Imagine giving a student a problem, sealing the answer, then revealing it after the student hands in a solution. Here the filing supplies the answer. That makes the task **supervised learning**. Every expert can be scored against that same outcome, even the experts that received little weight. This is called **full information**. The software makes no trading decision that changes which result we observe.

| Approach | What it would learn here | Why compare it? |
| --- | --- | --- |
| Online ensemble, implemented | How much influence to give each fixed rule when the next answer arrives | Its three weights and every update can be checked by hand. |
| Batch ridge regression, planned | Coefficients for the quarterly inputs, fitted together by minimising squared errors plus a penalty on large coefficients | Tests how well a linear relationship learned on earlier data generalises. |
| Gradient-boosted trees, planned | A sequence of small decision trees, each correcting errors left by the previous ones | Tests whether rules that depend on combinations of inputs recover the pattern without our formula. |

Timing and model type are separate choices. We could refit a batch regression at each release. Compare it on exactly the same dates before attributing a gain to online learning. See the [paper experiments](../research/Paper-Plan.md).

## 1 · Choose the forecasts before seeing the answer

| Expert | Rule | Why we include it | How it can fail |
| --- | --- | --- | --- |
| Latest | $f_1=m_t$ | A stable business may maintain its latest profitability. | A one-off tax item can distort one quarter. |
| Four-quarter mean | $f_2=(m_{t-3}+m_{t-2}+m_{t-1}+m_t)/4$ | Smoothing can reduce quarterly noise. | It reacts slowly after a lasting change. |
| Persistence | $f_3=m_{t-3}+A(m_t-m_{t-3})$ | Test whether the earlier effect still deserves influence across thresholds. | A closed episode could be followed by a new, lasting change. |

The four-quarter mean gives each quarter equal importance. The [annual accounting margin](../06-Quarters.md) weights quarters by revenue. They answer different questions.

Start each company with $w=(1/3,1/3,1/3)$. The forecast is the weighted average

$$
\hat y=w_1f_1+w_2f_2+w_3f_3,\qquad \sum_i w_i=1,\qquad w_i\geq0.
$$

A hat means an estimate. The forecast lies between the smallest and largest expert estimates. This protects against runaway extrapolation but makes it impossible to predict a value outside that range. At $A=1$ two experts give the same number. Their agreement is mechanically built into the design. It is weak evidence for confidence.

## 2 · Freeze the forecast and wait

On 19 April 2024, the replay had quarterly Infosys margins of 15.6724%, 15.9307%, 15.7286% and 21.0136%. Using the [four filings](../research/References.md), the three rules produced 21.0136%, 17.0863% and 16.7101%. The weights were still equal. Their average was **18.2700%** for June. We saved the three outputs, their weights, the input versions and the target.

On 19 July, the first eligible June result gave $y=16.1974\%$. The combined estimate was 2.0726 pp too high. For learning, each expert gets its **own** error. Giving all three the same penalty would cancel out during normalisation and teach us nothing about their differences.

## 3 · Translate error into an update

Let $C=2$ pp be a scale, $\eta=1$ the learning rate and $\rho=0.10$ the share mixed back toward equal weights. These are exploratory settings. Each $f_i$ and $y$ is measured in percentage units, so dividing an absolute error in pp by $C$ gives a dimensionless loss.

$$
\ell_i=\min(1,|f_i-y|/C),\qquad
q_i=\frac{w_i\exp(-\eta\ell_i)}{\sum_j w_j\exp(-\eta\ell_j)},\qquad
w_i^{\rm next}=(1-\rho)q_i+\rho/3.
$$

| Rule | Estimate | Absolute error in pp | Scaled loss | Multiplier | Next weight |
| --- | ---: | ---: | ---: | ---: | ---: |
| Latest | 21.0136% | 4.8163 | 1.0000 | 0.3679 | 21.90% |
| Mean | 17.0863% | 0.8889 | 0.4445 | 0.6412 | 35.70% |
| Persistence | 16.7101% | 0.5127 | 0.2564 | 0.7739 | 42.40% |

For the latest rule, equal starting weights cancel, so $q_1\approx0.3679/(0.3679+0.6412+0.7739)=0.2063$. Its final weight is $0.90(0.2063)+0.10/3\approx0.2190$. The model applies the new weights to **new expert values** for the September target. The June forecast stays at 18.2700%.

The update responds to *relative* errors. In the preceding March result every expert missed by more than 2 pp. Each received loss 1. With equal starting weights, the weights stayed equal. That forecast still counted as a 5.2197 pp error in evaluation.

## 4 · Why the exponential?

Multiplying by $\exp(-\eta\ell_i)$ rewards smaller losses relative to other experts and keeps weights positive. Before the share step,

$$
\frac{q_i}{q_j}=\frac{w_i}{w_j}\exp[-\eta(\ell_i-\ell_j)].
$$

Equal losses keep the ratio unchanged. At $\eta=1$, a rule with loss zero gains a factor of $e\approx2.718$ in relative weight against one with loss one. Capping prevents a single huge miss from producing an arbitrarily large odds change at this step. It also discards differences between very large errors.

For the mathematically curious, $q$ minimises the following expression over probability vectors $v$ when all $w_i>0$ and $\eta>0$.

$$
\sum_i v_i\ell_i+\frac{1}{\eta}\sum_i v_i\log\frac{v_i}{w_i}.
$$

The first term favours the rules with smaller losses. The second, a Kullback–Leibler divergence scaled by $1/\eta$, penalises moving too far from the previous weights. Add a multiplier $\lambda(\sum_i v_i-1)$ and set each derivative to zero. Then $\ell_i+(\log(v_i/w_i)+1)/\eta+\lambda=0$. Rearranging gives $v_i$ proportional to $w_i e^{-\eta\ell_i}$. Normalising gives $q$. Strict convexity gives a unique minimum. This derivation covers the exponential step only.

## 5 · Why give a losing rule weight again?

After the update, we mix in 10% equal weights. Each expert keeps at least $\rho/3=3.33\ldots\%$. If the economic environment changes, a previously poor rule can recover. The price is that a useless rule still influences the answer. A larger learning rate reacts faster and can chase noise. A larger share pulls the model toward equal weighting. With $\rho=1$ learning disappears. With $\eta=0$ and positive share, nonuniform weights drift back toward equality.

Changing performance over time can reflect a real shift in the relation between inputs and outcomes, often called **concept drift**. A single miss can also reflect noise, an exceptional item or bad data. This implementation updates continuously. It has no statistical detector identifying a change of regime.

**What is established?** Exponential weighting follows [Freund and Schapire](https://doi.org/10.1006/jcss.1997.1504). [Herbster and Warmuth](https://doi.org/10.1023/A:1007424614876) study tracking experts. Their fixed-share form redistributes to other experts. Our uniform mix includes the original expert. For three experts it is equivalent to transferring $2\rho/3$ to the other two, split equally. [Joulani et al.](https://proceedings.mlr.press/v28/joulani13.html) study delayed feedback. We use the operational rule of updating only when the outcome is eligible. We make no claim that a published regret bound applies to our uncapped evaluation error.

**Try it.** Suppose all three predictions are identical and the weights start at 60%, 30% and 10%. The exponential step preserves them. Sharing gives 57.33%, 30.33% and 12.33% after rounding. A change in weight can come from the recovery rule alone.
