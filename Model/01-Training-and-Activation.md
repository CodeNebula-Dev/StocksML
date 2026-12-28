# How the model learns without a neural activation

[Model card](README.md) · [Test company](02-Stocks-and-News.md) · [Full derivation](../Docs/03-Online-Learning.md)

The [Softmax lab glossary](../Docs/11-Softmax-Lab-Glossary.md) explains each control, bar and table column using the Infosys replay.

## Prediction and learning are separate steps

An **activation function** transforms the input to a neural layer. ReLU, sigmoid and tanh are common examples. StocksML has no neural layers, backpropagation or training epochs. It first combines three forecasts. Once the actual number becomes eligible, it updates each rule's influence using that rule's own error.

The **target** is the first reported owner margin for the next quarter. For each eligible quarter, compute

$$
m = 100 \times \frac{\text{profit attributable to owners}}{\text{revenue from operations}}.
$$

Both inputs are in ₹ crore. A margin of 10.35% falling to 10.10% is a fall of 0.25 percentage points (pp).

## Step 1 · Make the first prediction

Consider the fictional LABCO example. Its four margins in time order are 10.00%, 11.00%, 10.10% and 10.35%. All three rules start with one third of the weight.

| Rule | What it assumes | Calculation | Estimate |
| --- | --- | --- | ---: |
| Latest | Recent performance continues | Use the last margin | 10.3500% |
| Mean | Short-term fluctuations average out | (10 + 11 + 10.10 + 10.35) ÷ 4 | 10.3625% |
| Persistence | Blend the same quarter last year with today's margin according to the persistence of the earlier shift | 10 + 0.50 × (10.35 − 10) | 10.1750% |

**Where did 0.50 come from?** Subtract the oldest margin from the other three. The gaps are +1.00, +0.10 and +0.35 pp. Test tolerances from 0.20 to 0.50 pp. Two consecutive small gaps close an episode. Below 0.35 pp, only the middle reading is small. At or above 0.35 pp, the last two are small. The surviving interval covers (0.35 − 0.20) ÷ (0.50 − 0.20) = **50%** of the range. This measures sensitivity to the rule. It gives no probability of being right. See [the full rule including reversals](../Docs/02-Mathematics.md).

Multiply each estimate by its weight and add. The prediction is **10.2958%**, down from 10.35%. The model freezes the inputs and prediction for this target quarter.

## Step 2 · Learn only when the answer arrives

The fifth filing gives a margin of 10.10%. The direction was correct, but the combined estimate was 0.1958 pp too high. Each rule gets a different penalty. The learned parameters are the weights $w_i$.

$$
\ell_i = \min\left(1,\frac{|f_i-y|}{2\text{ pp}}\right), \qquad
q_i = \frac{w_i\exp(-\eta \ell_i)}{\sum_j w_j\exp(-\eta \ell_j)}, \qquad
w_i^{\text{next}}=0.90q_i+\frac{0.10}{3}.
$$

Here $f_i$ is one rule's frozen estimate, $y$ is the first eligible outcome and $\eta=1$ is the learning rate. Follow a row from left to right.

| Rule | Absolute error (pp) | Capped loss | Exponential multiplier | New weight |
| --- | ---: | ---: | ---: | ---: |
| Latest | 0.2500 | 0.12500 | 0.88250 | 32.50% |
| Mean | 0.2625 | 0.13125 | 0.87700 | 32.32% |
| Persistence | 0.0750 | 0.03750 | 0.96319 | 35.17% |

The smallest error receives the largest multiplier. Normalising makes the weights sum to one. Mixing 10% back toward equal weights gives each rule a chance to recover. Displayed values are rounded. The cap affects learning only. The report still counts the full error when a miss exceeds 2 pp.

## Is this softmax?

There is an exact mathematical connection. For positive weights, define $s_i=\log w_i-\eta\ell_i$. Then $\exp(s_i)=w_i\exp(-\eta\ell_i)$, which gives

$$
q_i=\operatorname{softmax}(s)_i.
$$

This is a way to write the **intermediate weight normalisation**. The code computes it by multiplication and division. The 10% sharing step comes afterwards. The margin forecast itself is a weighted average. These weights measure influence on a numerical forecast, so 35.17% does not mean a 35.17% chance of success.

Try the [Softmax and activation lesson](../Docs/09-Softmax-and-Activations.md) for the sigmoid relationship, temperature, gradients and a Python check against the actual update. Open `Model/softmax-lab.html` locally to experiment without changing the model.

## Step 3 · Apply the weights to new evidence

The next window drops 10.00% and adds 10.10%. The new estimates are 10.1000%, 10.3875% and 10.1000%. The new weights produce **10.1929%** for the following quarter. The earlier 10.2958% forecast stays on record. One observation can change the input window and the weights at the same time.

**How to read the code.** In [adaptive.py](https://github.com/CodeNebula-Dev/StocksML/blob/c20d76afc5d7e19ac34a119d190c9b9cfdd1857f/stocksml/adaptive.py), `forecast` creates estimates, `settle` measures the first eligible outcome, and `update` reweights the experts. In JSON, `weights` belong to the adaptive forecast. The separate `control_weights` use a seasonal estimate in the third slot. Comparing the two tests whether persistence adds value. The control never votes in the main forecast.

For the paper, describe this as **online regression with exponential expert weighting, uniform sharing and delayed feedback**. The [research note](../Docs/05-Research-and-Novelty.md) distinguishes established methods from the persistence hypothesis we are testing.
