# 12 · How weights change and where GARCH fits

[Start](00-Start.md) · [Softmax glossary](11-Softmax-Lab-Glossary.md) · [Results](../reports/Validation-FY26.md) · [Paper plan](../research/Paper-Plan.md)

**StocksML uses online learning with exponential weights and a fixed share. Neither learner fits GARCH.** An expert here is a rule that produces its own prediction. Once an outcome arrives, the model gives relatively more influence to rules that made smaller mistakes. A new headline can change a vote immediately. It takes a verified financial result to change the learned weights.

## Which question are we answering?

| Question | Quantity that changes | How we measure it |
| --- | --- | --- |
| Is an earlier margin improvement still visible? | The persistence estimate for the current window | Test whether the effect is still present across a range of thresholds. [Effect mathematics](02-Mathematics.md) |
| Which rule should influence the next call more? | One weight per rule per company | Compare each rule's saved forecast with the observed result. [Learning](03-Online-Learning.md) |
| How much might a series fluctuate around its expected value next period? | The conditional variance | A possible future experiment with GARCH. [Bollerslev, 1986](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf#page=3) |

A company could keep a cost saving for four quarters while its stock price becomes unusually volatile. Neither observation tells us whether our news rule has been accurate. We need separate measurements for the business effect, market risk and forecasting skill.

## Two examples of adaptation

Consider a fictional company whose owner margin falls from 10% to 9%. The change is −1 percentage point (pp). Owner margin is profit attributable to owners divided by revenue from operations, times 100. The dashboard uses ±0.50 pp as inclusive thresholds, so the observed class is **Down**.

### How our directional model learns

Each active rule votes Up (+1), Stable (0) or Down (−1). At first, the three rules have equal weights. The table uses the [dashboard example](10-Automated-Feedback-and-Outcomes.md).

| Rule | Saved vote | Loss against Down | Multiplier | Weight before | Weight after sharing |
| --- | --- | ---: | ---: | ---: | ---: |
| Business | Up | 1 | 0.3679 | 33.33% | 22.41% |
| Market | Up | 1 | 0.3679 | 33.33% | 22.41% |
| News | Down | 0 | 1.0000 | 33.33% | 55.18% |

1. **Freeze the call.** The weighted vote is $(1+1-1)/3=0.3333$. At or above $0.25$ the model calls Up. At or below $-0.25$ it calls Down. Everything in between means Stable.
2. **Wait for the outcome.** When both margins are eligible, compare each vote $v_i$ with the realised class $y$. The loss $\ell_i=|v_i-y|/2$ is 0 for a match, 0.5 for a one-step miss and 1 for opposite directions. Here the combined call missed, yet the news rule was correct.
3. **Update influence.** Multiply each current weight $w_i$ by $e^{-\eta\ell_i}$. Divide each product by their sum. For news this gives $1/(1+2e^{-1})=0.5761$.
4. **Keep a recovery path.** Mix 90% of those shares with 10% split equally across the three rules. News receives $0.9(0.5761)+0.1/3\approx0.5518$ using the unrounded share.
5. **Try the same votes again.** The weighted vote is now approximately $0.2241+0.2241-0.5518=-0.1036$. The next call would be **Stable**. The saved Up call stays a miss. A weight of 55.18% measures influence. It gives no probability that the next headline is right.

### How a GARCH model would respond to a surprise

GARCH stands for *generalized autoregressive conditional heteroskedasticity*. A standard symmetric GARCH(1,1) models how the variance of a series around its expected value changes over time. For an illustration, switch from quarterly margins to daily returns. Let $\varepsilon_t$ be today's return minus its expected value, and let $h_t$ be the variance forecast for today. The next variance forecast is

$$
h_{t+1}=\omega+\alpha\varepsilon_t^2+\beta h_t.
$$

Here $\omega$ is the constant term, $\alpha$ controls the response to fresh surprises and $\beta$ carries the previous variance forward. Volatility is $\sqrt{h_{t+1}}$. [Bollerslev's original paper](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf#page=3) gives the general model.

Suppose returns are in percentage points, $h_t=1$, $\omega=0.05$, $\alpha=0.10$ and $\beta=0.85$. A surprise of either +3 or −3 pp produces $0.05+0.10(9)+0.85(1)=1.80$ squared pp, or about 1.34 pp of predicted volatility. Squaring removes the sign. To see the difference, change the actual class in the preceding example from Down to Up. Business and Market now gain relative influence and News loses it. The sign matters for our update. The GARCH numbers here are illustrative, with no parameters fitted to StocksML data.

## What the code estimates

| | [Numerical replay](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/adaptive.py) | [Dashboard](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/feedback.py) |
| --- | --- | --- |
| Model | `owner-margin-v1` | `owner-direction-v1` |
| Target | Next reported quarterly owner margin in % | Direction of next quarter's owner-margin change |
| Rules | Last margin, mean of four quarters, persistence estimate | Business, market, news |
| Training loss per rule | Absolute error in pp divided by 2, capped at 1 | Half the distance between the saved vote and the outcome class |
| Evaluation | Uncapped mean absolute error (MAE) in pp and sign relative to the latest margin | Correct class and average directional loss with the ±0.50 pp band |
| Feedback | First eligible release in the replay | First captured eligible result once the reference and target are both available |

The historical replay has no headline or price inputs. Neither model predicts a share price. The dashboard's narrative assessment is separate from its graded direction.

### Equation behind the table

For $N$ active experts with weights summing to one, the two steps are

$$
q_i=\frac{w_i e^{-\eta\ell_i}}{\sum_{j=1}^{N} w_j e^{-\eta\ell_j}},
\qquad
w_i^{\mathrm{next}}=(1-\rho)q_i+\frac{\rho}{N}.
$$

The first step is [Softmax](09-Softmax-and-Activations.md) applied to $\log w_i-\eta\ell_i$. The second is uniform sharing. We fix the learning rate $\eta=1$ and share $\rho=0.10$. The **weights** adapt. The learning rate, recovery share, class boundaries and formulas stay fixed. There is no neural network training step.

Why does the better rule gain relative influence? Before sharing, divide one updated weight by another. The common denominator cancels.

$$
\frac{q_i}{q_j}=\frac{w_i}{w_j}e^{\eta(\ell_j-\ell_i)}.
$$

A loss advantage of 1 multiplies the ratio by $e\approx2.718$ before sharing. Equal losses leave that ratio unchanged before sharing. If a dashboard rule abstains, normalise over active rules and restore their previous total weight. An abstaining rule keeps its old weight until sharing. [Lesson 10](10-Automated-Feedback-and-Outcomes.md) derives the full expression.

The update builds on [Freund and Schapire](https://doi.org/10.1006/jcss.1997.1504), [Herbster and Warmuth](https://mwarmuth.bitbucket.io/pubs/J39.pdf) and [Freund and colleagues](https://cseweb.ucsd.edu/~yfreund/papers/SpecializedExperts.pdf). For the convention that redistributes a fraction only to the *other* experts, the equivalent fraction is $\rho(N-1)/N$. This follows by equating the share sent to each other expert to $\rho/N$. Performance guarantees from those papers require checking their assumptions separately.

## How we test whether learning helps

### Historical size and direction

Run `python3 -m stocksml.validation` from the repository root. The [expanded report](../reports/Validation-FY26.md) uses a separate in-memory replay and checks every prior event against the [original pilot](../reports/Adaptive-2026-04-24.md). The 19 original scores and eight extra scores make **27 total**. Do not add the original 19 to 27 again.

- With the same three rules, adaptive MAE was **1.2323 pp** and equal-weight MAE was **1.2339 pp**. On just the eight added cases, the adaptive error was slightly higher. The sign of the difference also varies by company.
- The simple four-quarter mean had the lowest error of these three methods at **1.1040 pp**. All three called the direction correctly on 21 of 27 cases.
- Replacing persistence with the same quarter last year gave **1.1983 pp** with learned weights and **1.1730 pp** with equal weights. Even the small apparent advantage of learning reverses when we switch that one rule.

These are retrospective development results across three IT companies. Several companies share the same reporting quarters. We have no independent holdout and cannot infer a durable advantage.

### Forward comparisons in the dashboard

Open **Feedback** or **Track record**, then **Did changing the weights help?** Each row uses the same graded targets for one company. The latest call can be pending. A dash in the score columns means no evidence yet.

| Compare | Question |
| --- | --- |
| Adaptive vs Equal weights | With the same active rules, did learning lower the loss? |
| Adaptive without news vs Equal without news | Does learning help with just Business and Market? |
| Adaptive vs Adaptive without news | What changes when news can influence both the current call and the learning history? |
| Equal weights vs Equal without news | What changes when news can vote without any learning? |
| Business only and Always stable | Can a single rule or constant call match the more complex methods? |

The two-rule learner starts at 50% each. It learns exclusively from the saved Business and Market votes. Simply hiding today's news vote would leave earlier news in the three-rule weights. New calls save the extra comparisons as `paired-direction-v1`. Comparisons for older calls are marked as reconstructed. The original votes, calls and grades stay unchanged. Results count from their check time, with scoring before issue in the same check. Pending calls contribute no loss. Count an abstention separately from a Stable vote.

**Read the difference.** For each graded target, subtract the other method's loss from Adaptive's loss, then average these differences. A negative value favours Adaptive. If the calls never differ, the comparison cannot demonstrate a gain. The count of news votes helps interpret coverage. This comparison measures forecast performance and cannot establish that a headline caused a margin change.

## What might contribute to the paper?

The learning rule is established. The [research question](05-Research-and-Novelty.md) is whether measuring how long a business effect survives across multiple thresholds adds predictive information under delayed feedback. The historical seasonal comparison and the forward news comparison test different hypotheses. A novelty claim still needs a literature review, and a performance claim needs an untouched sample.

**Next experiment.** Prespecify a company list, issue dates and evaluation window. Verify the reference results before the next releases, preserve every abstention, and report paired losses and missing outcomes. Keep reconstructed comparisons separate from those saved before the result.

If volatility becomes a research question, estimate GARCH on permitted, consistently adjusted daily returns available at each decision date. Compare it with a rolling volatility estimate on the same dates, then test whether adding that information improves a frozen margin forecast. That would be a separate experiment. No GARCH component is currently enabled.
