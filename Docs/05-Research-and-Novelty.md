# 5 · What could be new about adaptation?

[Learning path](00-Start.md) · [Paper plan](../research/Paper-Plan.md) · [References](../research/References.md) · [Next · Lab](06-Worked-Replay.md)

**Research question.** When adapting to company filings, does the persistence of an earlier profitability change help decide how strongly to trust the latest margin? Can we explain separately what moved the forecast today and what the model learned on earlier dates?

## Establish prior work before claiming a contribution

| Idea | What already exists | Our research task |
| --- | --- | --- |
| Which thresholds satisfy a temporal rule? | [Asarin et al.](https://doi.org/10.1007/978-3-642-29860-8_12) and [Bakhirkin et al.](https://doi.org/10.1145/3178126.3178132) study parameter regions. | Compare our exact interval, tie rules, two adjacent small gaps and reversal logic with the published algorithms. |
| Learn from expert errors | [Freund and Schapire](https://doi.org/10.1006/jcss.1997.1504) and [Herbster and Warmuth](https://doi.org/10.1023/A:1007424614876) give foundations for exponential updates and sharing. | Treat the update as an established baseline. Test if the proposed accounting input helps under the same update. |
| Vary model influence over time | [Raftery, Kárný and Ettler](https://doi.org/10.1198/TECH.2009.08104) develop dynamic model averaging. | Compare with approaches that update probabilities using predictive distributions. Our weights are performance weights without posterior probability semantics. |
| Learn when outcomes arrive | [Joulani et al.](https://proceedings.mlr.press/v28/joulani13.html) study delay. [Gama et al.](https://doi.org/10.1007/s10994-012-5320-9) study stream evaluation. | Demonstrate date-safe first-release scoring, corrections and missing outcomes in an Indian quarterly reporting setting. |

The candidate contribution is a testable connection between a threshold interval, a seasonal margin estimate and a delayed learning rule. Neither combining familiar methods nor introducing a name establishes novelty. A contribution could instead be a rigorous negative result about when adaptation fails.

## A question the implementation can already answer

Consider two independent learners. Each receives the same four margins. One uses three experts $f=(m_t,\bar m,p_t)$ and learns weights $w$. The control uses $z=(m_t,\bar m,m_{t-3})$ and learns weights $v$. Here $\bar m$ is the latest four-quarter arithmetic mean. The control removes the persistence input. Both learners start equal and receive the same outcomes with the same delay.

There are two ways their forecasts can diverge. The third forecast differs today. Earlier differences in that rule's mistakes can also change the weights. Hold today's learned weights fixed and temporarily substitute the control inputs. The intermediate forecast is $w^\top z$, where a dot product means multiply each estimate by its weight and add.

$$
\begin{aligned}
\Delta &=w^\top f-v^\top z \\
       &=(w^\top f-w^\top z)+(w^\top z-v^\top z)\\
       &=\underbrace{w_3 A(m_t-m_{t-3})}_{\text{current input}}
         +\underbrace{(w-v)^\top z}_{\text{weight history}}.
\end{aligned}
$$

**Proof.** Add and subtract the same intermediate forecast. The first two inputs cancel in the first difference. Substitute $p_t=m_{t-3}+A(m_t-m_{t-3})$. No statistical assumptions are required. Switching the order of the substitutions changes the allocation of the interaction. We fix this order in advance. This is an accounting identity, with no causal interpretation and no claim of mathematical priority.

### Worked example from 17 October 2025

| INFY estimate for December 2025 | Value |
| --- | ---: |
| Control, seasonal input and its own learned weights | 16.498874% |
| Intermediate, seasonal input with persistence learner's weights | 16.458138% |
| Full model, persistence input and its learned weights | 16.478680% |

The current input lifted the estimate by **0.020542 pp**. Weight history lowered it by **0.040737 pp**. Together they moved the estimate about **−0.020194 pp** relative to the control. Rounded components need not sum exactly. In the JSON forecast see `current_effect_pp` and `weight_history_effect_pp`. A positive contribution to the forecast can increase or decrease absolute error depending on the eventual outcome.

### A bound worth checking

Since both weight vectors sum to one, $(w-v)^\top z$ stays unchanged after subtracting the midpoint of the largest and smallest component from every element of $z$. Each centred term has magnitude at most half the range. Applying the triangle inequality gives

$$
|\Delta|\le w_3 A|m_t-m_{t-3}|+
\frac{\max_i z_i-\min_i z_i}{2}\sum_i|w_i-v_i|.
$$

This bounds **forecast disagreement**, never the error against reality. If today's three control forecasts coincide, past weight differences have no effect today. If $A=0$ the direct contribution vanishes but different historical weights can still move the forecast. These are useful checks for the software.

## A controlled experiment on adaptation

Use the [same 19 retrospective cases](../reports/Adaptive-2026-04-24.md) to demonstrate a two-by-two design. Each cell is mean absolute error in pp per company-quarter.

| Third rule | Equal weights | Learned weights | Learned minus equal |
| --- | ---: | ---: | ---: |
| Seasonal | 1.0523 | 1.0839 | +0.0316 |
| Persistence | 1.1245 | 1.1219 | −0.0026 |

Learning helped slightly with the persistence rule and hurt with the seasonal rule. The difference of these two effects is about **−0.0343 pp** using unrounded losses. Yet replacing seasonal with persistence under learning **increased** MAE by about **0.0380 pp**. The mean-only benchmark is better still. These are different comparisons. A favourable interaction is insufficient to justify using the more complex model.

## The next paper experiment

1. **Primary question for this extension.** Does the adaptive persistence model improve MAE against the adaptive seasonal control? Also compare fixed weights, the four-quarter mean, last value, seasonal repeat, ridge regression and gradient boosting with identical available inputs. Retain the original [paper plan's separate ridge experiment](../research/Paper-Plan.md). Report both studies.
2. **Stronger controls.** The persistence expert sometimes duplicates an existing forecast. Compare a constant blend, a single threshold, the exact threshold fraction, an adaptive two-expert model and a training-only estimate of the blending coefficient. Evaluate whether raw lagged margins already convey the information.
3. **Adaptation under stress.** Before using a final holdout, simulate stable margins, a one-quarter shock, gradual drift, an abrupt lasting shift, reversals and delayed labels. Track recovery time, cumulative absolute error relative to the frozen baseline and weight turnover $\frac12\sum_i|w_{i,t+1}-w_{i,t}|$. Set the recovery criterion and horizon in advance. Keep simulations separate from filing results.
4. **Evidence and scope.** Expand historical coverage to earlier and former NSE constituents, then predeclare the universe, eligible timestamps, sensitivity ranges, minimum improvement, test window and uncertainty method. Re-run all comparisons without changing settings after seeing test outcomes. See the [statistical design](04-Statistics.md).
5. **Novelty audit.** Search for adaptive forecast combination, switching experts, dynamic model averaging, time-varying shrinkage, forecast combination decomposition and parametric temporal monitoring. Record the closest equations, page numbers, distinctions and negative evidence. If an equivalent result exists, credit it and narrow the contribution.

**Decision today.** Keep the adaptive learner as a research experiment. The simple mean remains an essential benchmark. Neither the exploratory settings nor the current companies qualify as an untouched test.
