# 9 · Why Softmax appears in a model with no neural layers

[Learning path](00-Start.md) · [Training example](../Model/01-Training-and-Activation.md) · [Online learning](03-Online-Learning.md) · [Current company review](08-Automated-Data-and-News.md)

**Suppose three people forecast next quarter’s profit margin. One misses by nearly five points and another by half a point. How much influence should each get next time?** StocksML answers this question with exponential weighting. The middle of that calculation is exactly a Softmax operation. The forecast itself is an average.

Open `Model/softmax-lab.html` in a browser from the local project. The [lab source](https://github.com/CodeNebula-Dev/StocksML/blob/main/Model/softmax-lab.html) works offline. Change the outcome, then the learning rate. Watch which weights move and which number stays frozen.

New to the lab? Start with the [glossary and worked row](11-Softmax-Lab-Glossary.md). Select any dotted term inside the lab for a short explanation using your current settings.

## 1 · Which part does what?

This lesson follows the historical numerical learner. The [dashboard example](10-Automated-Feedback-and-Outcomes.md) applies the same principle to three discrete votes, with a separate rule for sources that have no signal. Changing the lab sliders leaves both saved models untouched.

| Part | Question it answers | In StocksML today |
| --- | --- | --- |
| Forecast | What margin do we expect? | Average the latest, four-quarter mean and persistence estimates using current weights. |
| Loss | How costly was each mistake? | Take each rule's absolute error in percentage points, divide by 2 and cap at 1 for learning. Evaluation still reports uncapped errors. |
| Weight update | Which rules should influence the next forecast? | Penalise larger losses exponentially, normalise and redistribute a small share. |
| Neural activation | How should a neuron transform its input? | No neurons or backpropagation run in either the learner or the current news review. |

A function and a training procedure play different roles. Softmax can transform scores into weights in an ordinary calculation. It can also serve as an output activation in a neural classifier. The surrounding algorithm determines what the numbers mean.

## 2 · Why do neural networks need activations?

Imagine a first layer computes a score $z=2x+1$ from one financial feature. A second computes $3z-2$. Substitution gives $6x+1$. Both layers together still draw a straight line. In general,

$$
W_2(W_1x+b_1)+b_2=(W_2W_1)x+(W_2b_1+b_2).
$$

An activation $h=\phi(z)$ can introduce a bend. ReLU gives $h=\max(0,z)$. Now $3h-2$ stays at $-2$ for $x\le-0.5$ and follows $6x+1$ above it. A network could combine several such bends to model effects that change once a threshold is crossed. The weights and biases determine where the bends lie. A training algorithm adjusts them using evidence.

| Function | Formula | Example purpose | Limitation |
| --- | --- | --- | --- |
| Identity | $z$ | A continuous estimate such as profit margin, which can be negative | No built-in range limit |
| [ReLU](https://docs.pytorch.org/docs/stable/generated/torch.nn.ReLU.html) | $\max(0,z)$ | Hidden layer learning threshold-like responses | A unit always below zero receives no gradient through ReLU |
| [Sigmoid](https://docs.pytorch.org/docs/stable/generated/torch.nn.Sigmoid.html) | $1/(1+e^{-z})$ | One yes/no label, or a separate score for each overlapping event tag | Large magnitudes make the slope small |
| [Tanh](https://docs.pytorch.org/docs/stable/generated/torch.nn.Tanh.html) | $(e^z-e^{-z})/(e^z+e^{-z})$ | Bounded signed hidden representation | Saturates near $-1$ and $1$ |
| [Softmax](https://docs.pytorch.org/docs/stable/generated/torch.nn.Softmax.html) | $e^{z_i}/\sum_j e^{z_j}$ | Split one unit of mass between competing choices | Every share depends on all the scores |

**Choose the output from the question.** A future model predicting exactly one of up, flat or down over a fixed horizon could use Softmax, with explicit class boundaries. A single article may mention both a merger and layoffs. Separate sigmoid outputs allow both tags to score highly. Today's news rules assign a primary topic using keywords. Neither neural example describes the deployed rules.

## 3 · How scores become shares

A **logit** in a classifier is a raw score before normalisation. It can be negative and has no percentage sign. Suppose three scores are $z=(2,1,0)$. Exponentiating produces positive numbers. Dividing by their sum makes the shares add to one.

$$
\operatorname{softmax}(z)
=\frac{(e^2,e^1,e^0)}{e^2+e^1+e^0}
\approx(0.6652,\ 0.2447,\ 0.0900).
$$

The largest score gets about 66.5% of the mass. A hard maximum would discard the other choices. Softmax preserves their relative strengths. Two useful identities explain why.

$$
\frac{q_i}{q_j}=e^{z_i-z_j},\qquad
\operatorname{softmax}(z+c\mathbf{1})=\operatorname{softmax}(z).
$$

A one-unit score advantage multiplies the ratio of shares by $e\approx2.718$. Adding 100 to every score leaves all differences unchanged. For large scores, subtract their maximum before exponentiating so the largest exponential is 1. See [Blanchard, Higham and Higham](https://arxiv.org/abs/1909.03469) and the [SciPy implementation notes](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.softmax.html).

**Why sigmoid looks familiar.** With two scores, the first Softmax share is

$$
\frac{e^a}{e^a+e^b}=\frac{1}{1+e^{-(a-b)}}=\sigma(a-b).
$$

So one sigmoid on a score difference is enough for two mutually exclusive alternatives. Two separate sigmoids on $a$ and $b$ do not impose that constraint.

## 4 · The exact connection to the StocksML update

At prediction time the company has positive weights $w_i$ summing to one. It freezes $\hat y=\sum_i w_i f_i$. Once the **first eligible outcome** $y$ arrives, calculate losses and new scores

$$
\ell_i=\min\left(1,\frac{|f_i-y|}{2\ {\rm pp}}\right),\qquad
s_i=\log w_i-\eta\ell_i.
$$

The log weight retains earlier experience. The penalty subtracts influence according to the latest mistake. Since $e^{\log w_i}=w_i$,

$$
q_i=\operatorname{softmax}(s)_i
=\frac{w_i e^{-\eta\ell_i}}{\sum_j w_j e^{-\eta\ell_j}},\qquad
w_i^{\rm next}=(1-\rho)q_i+\rho/3.
$$

This matches [the update function](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/adaptive.py). The code directly multiplies by exponentials. The recovery step happens **after** normalisation. With $\rho=0.10$, each expert retains at least $0.10/3\approx3.33\%$ for future forecasts.

### Trace the Infosys example

On 19 April 2024 the [historical replay](03-Online-Learning.md) stores an equal-weight forecast of **18.2700%** for June. On 19 July the eligible reported margin is **16.1974%**. The forecast missed high by **2.0726 pp**. The numbers below use rounded expert estimates, $\eta=1$ and $\rho=0.10$.

| Expert | Forecast | Absolute error, pp | Loss | Score $s_i$ | Softmax $q_i$ | Next weight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Latest | 21.0136% | 4.8162 | 1.00000 | −2.09861 | 20.63% | **21.90%** |
| Four-quarter mean | 17.0863% | 0.8889 | 0.44445 | −1.54306 | 35.96% | **35.70%** |
| Persistence | 16.7101% | 0.5127 | 0.25635 | −1.35496 | 43.40% | **42.40%** |

The latest estimate hit the loss cap. For persistence, $\log(1/3)-0.25635\approx-1.35496$. Its intermediate share of 43.40% becomes $0.9(0.4340)+0.1/3\approx0.4240$, or **42.40%**. The full-precision filing replay can differ in the last decimal.

**Interpretation.** Persistence will receive 42.40% of the influence on the next estimate, using the next set of expert forecasts. This number says nothing about the probability of a stock rising, the reliability of a headline or the chance that persistence will win again. The old 18.2700% stays on record.

### Reproduce it in plain Python

Run from the repository root. The assertion compares the derived formula with the actual Decimal implementation.

```python
from math import exp, log
from decimal import Decimal as D
from stocksml.adaptive import INITIAL, update

pred = [21.0136, 17.0863, 16.7101]
actual, eta, rho = 16.1974, 1.0, 0.10
loss = [min(1, abs(p - actual) / 2) for p in pred]
score = [log(float(w)) - eta * error for w, error in zip(INITIAL, loss)]
mass = [exp(s - max(score)) for s in score]
q = [m / sum(mass) for m in mass]
after = [(1 - rho) * share + rho / 3 for share in q]
reference = update(INITIAL, [D(str(p)) for p in pred], D(str(actual)))
assert all(abs(a - float(b)) < 1e-12 for a, b in zip(after, reference))
print([f"{w:.2%}" for w in after])
```

## 5 · What controls adaptation?

- **Learning rate $\eta$.** Before recovery, $q_i/q_j=(w_i/w_j)e^{-\eta(\ell_i-\ell_j)}$. At zero, the new outcome has no influence. Increasing the rate amplifies differences in recent loss. A larger step can overreact to a one-off shock.
- **Temperature $T>0$.** In $\operatorname{softmax}(z/T)$, high temperature flattens the shares and low temperature concentrates them on the largest scores. With equal priors and $\eta>0$, our intermediate step equals Softmax of negative losses with $T=1/\eta$. With unequal priors, changing $\eta$ scales only the loss term. Dividing the entire score by $T$ would rescale the history too.
- **Loss cap.** Errors of 2 pp and 8 pp both give training loss 1. If every rule hits the cap, the exponential step preserves the old proportions. The recovery step still nudges unequal weights toward equal shares.
- **Recovery $\rho$.** At zero there is no recovery. At one the learner resets to equal weights. The project settings are experimental. Evaluate other choices on chronological development folds before locking them for a holdout.

**Lab exercise.** Set the hypothetical actual to 14%. All three rules hit the cap and equal starting shares stay equal. Return to 16.1974%, then move $\eta$ from 0 to 3. The strongest rule gains influence. Set $\rho$ to 1 and see why no difference survives.

## 6 · Where gradients and probabilities enter a future model

For a neural classifier, differentiating the quotient gives

$$
\frac{\partial q_i}{\partial z_j}=q_i(\delta_{ij}-q_j).
$$

Here $\delta_{ij}=1$ for the same index and 0 otherwise. Increasing one logit increases its own share at rate $q_i(1-q_i)$ and reduces every other share at rate $-q_iq_j$. For a one-hot class target $a$ and cross-entropy $L=-\sum_i a_i\log q_i$, this simplifies to $\partial L/\partial z_j=q_j-a_j$. With the first class correct in the $[2,1,0]$ example, the gradient is roughly $[-0.335,0.245,0.090]$. A gradient descent step on the logits raises the first score and lowers the others. [PyTorch cross-entropy](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html) accepts raw logits.

Our update has a closed form and never computes that gradient. If a future classifier emits a 70% chance of an upward move, check how often that outcome occurs among comparable held-out forecasts near 70%. Use reliability plots and a proper scoring rule. [Guo et al.](https://proceedings.mlr.press/v70/guo17a.html) explain why normalisation alone gives no calibration guarantee.

**For the manuscript.** Cite exponential weighting and fixed-share learning as established methods. The Softmax identity is algebra. The empirical question is whether the proposed persistence expert helps after delayed feedback. Record losses against the simpler baselines even if it fails. See [the paper methods](07-Paper-Methods.md) and [source register](../research/References.md).
