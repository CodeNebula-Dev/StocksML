# 15 · Should the same votes carry different weights?

[Learning path](00-Start.md) · [Original update](10-Automated-Feedback-and-Outcomes.md) · [News screen](13-Forward-Trial.md) · [Working paper](../research/Manuscript.md)

**Question.** Suppose Business and Market expect owner margin to rise, while News points down. Has News been more helpful when it picked up a recent event? We can test this by saving two forecasts for the same quarter, then comparing their errors after the company reports.

The original model keeps learning from all eligible results for that company. The experimental **context model** also learns from earlier disagreements in similar news conditions. Both forecast the change in profit attributable to owners per ₹100 of operating revenue. Neither estimates a future share price.

## 1. Try the exercise

Open **Learning example → Model**. Scroll to **Can the same votes lead to a different prediction?** The exercise uses a separate fictional company. Switch between **One day old** and **Four days old**. Every vote stays fixed.

| Quarter | Business | Market | News | Age of risk headline | Verified outcome |
| --- | --- | --- | --- | --- | --- |
| First | Up | Up | Down | Four days | Up |
| Second | Up | Up | Down | One day | Down |
| Third | Up | Up | Down | Try either age | Unknown |

Both headlines fit the original seven-day rule. Assume the same direct risk wording passes every other check. Only the one-day-old story fits the 72-hour screen. In this small example, News was right under one condition and wrong under the other.

| Third forecast | Business | Market | News | Combined vote | Forecast |
| --- | ---: | ---: | ---: | ---: | --- |
| Original, either age | 32.01% | 32.01% | 35.98% | +0.280 | Up |
| Experiment, one day | 30.09% | 30.09% | 39.82% | +0.204 | Stable |
| Experiment, four days | 33.88% | 33.88% | 32.25% | +0.355 | Up |

A combined vote of at least +0.25 gives Up. At or below −0.25 it gives Down. Values in between give Stable. The one-day case shows how a small shift in influence can move a forecast across the cutoff. Rounded percentages can sum to slightly more or less than 100%.

**What would make the change helpful?** Suppose the third quarter is Stable. In the one-day example the original forecast loses 0.5 and the experimental one loses 0. If the result is Up instead, the original loses 0 and the experiment loses 0.5. Different predictions give us something to test. They do not demonstrate an improvement on their own.

## 2. What counts as similar?

Each new record freezes the version `news-context-v1` and one of three labels at issue. The [screen](13-Forward-Trial.md) checks up to six selected titles. It considers timing, explicit event wording, uncertainty and conflicts.

| Recorded label | Evidence available at issue | Behaviour |
| --- | --- | --- |
| `event` | The 72-hour screen supplied Up or Down. | Use earlier disagreements in this group for this company. |
| `other` | At least one title was reviewed but the screen abstained. | Use a different history. This includes conflicting, older and uncertain headlines. |
| `unavailable` | No title could be reviewed. | Use the original forecast unchanged. Keep this pair in the evaluation and skip local training. |

A screened direction is a text signal. It cannot verify that an event occurred. The group combines several event types and both directions. A failed feed provides no evidence about how quiet the business was. Permitted article text, publisher assessments and current headlines never rewrite these labels.

The existing **news screen experiment** replaces the News vote at the original weights. This **context experiment** keeps the original votes and changes only the weights. A separate **without News** control learns from Business and Market alone.

## 3. How the algorithm works

1. Save the ordinary forecast using company weights $w$ and the original votes $v_i$ in $\{-1,0,1\}$. An omitted vote is inactive.
2. Choose the group from evidence already available. Begin the group's weights $u$ at one third each. Replay only earlier graded disagreements of this company and version in this group. Use the order in which results were checked, including the ledger order for ties. A result checked in the same transaction precedes a new issue.
3. Apply the [usual update](10-Automated-Feedback-and-Outcomes.md) to each eligible row. For an active expert the loss is $|v_i-y|/2$. Multiply its weight by $\exp(-\ell_i)$, rescale the active weights to their previous total, leave inactive weights alone, then share 10% uniformly. Reconstruct $u$ from saved votes and verified outcomes. A forecast that is still waiting contributes nothing.
4. Count these disagreements as $n$. At least two active votes must differ. Agreement provides no ranking of the experts. Even disagreement can lead to tied losses, for example Up and Down against Stable.
5. Blend the two sets of weights, then combine only active votes and apply the original cutoff.

$$
\lambda=\frac{n}{n+4},\qquad
w_i^*=(1-\lambda)w_i+\lambda u_i,\qquad
s^*=\frac{\sum_{i\in A}w_i^*v_i}{\sum_{i\in A}w_i^*}.
$$

Here $A$ contains the experts that voted. The number 4 is a hand-set smoothing parameter. It makes the matching history count for 0% after zero examples, 20% after one and 50% after four. No data established that four is optimal. Matching observations can also be part of the original history. These estimates overlap, so the blend is a design choice with no probabilistic confidence interpretation.

**Check the one-day example.** After the second result the original News weight is 35.98%. In the one matching disagreement, News was correct. Its local weight is 55.18%. With $n=1$ the blended News weight is approximately $0.8(35.98)+0.2(55.18)=39.82$ percent. All three rules voted, giving approximately $0.3009+0.3009-0.3982=0.2036$.

Because the blend is a weighted average of two nonnegative weight vectors that each sum to one, its entries remain nonnegative and sum to one. Dividing by the active total makes the combined vote a weighted average of values between −1 and +1. At $n=0$, the two forecasts coincide. When some votes are missing, the blending fraction applies **before** active weights are rescaled.

## 4. How we will test it

The 2027 pilot follows INFY, TCS and HCLTECH, the same firms as the historical development sample. The dates below are our study rules in IST, inclusive. They are independent of any issuer's announcement schedule. There are 12 planned company-quarters.

| Quarter ending | First eligible saved forecast | Last date to check the outcome |
| --- | --- | --- |
| 31 Mar 2027 | 1 Jan – 1 Mar 2027 | 29 Jun 2027 |
| 30 Jun 2027 | 1 Apr – 31 May 2027 | 28 Sep 2027 |
| 30 Sep 2027 | 1 Jul – 31 Aug 2027 | 29 Dec 2027 |
| 31 Dec 2027 | 1 Oct – 1 Dec 2027 | 30 Mar 2028 |

The issue window opens the day after the reference quarter and closes 30 calendar days before the target ends. A forecast still requires current, eligible financials. Any first eligible issue, manual or automatic, can qualify. The grade must be recorded by 90 calendar days after the target ends. Missing, late and unpaired observations stay visible. Late results can teach the ordinary learner even if they miss the pilot deadline. Both learners can use earlier eligible company history outside the evaluation window. The context history requires a previously saved record of this version.

For each on-time pair, subtract the original loss from the context model's loss. Average those differences equally over observed pairs. A negative number favours the experiment. Include unchanged calls and fallbacks. Report coverage out of 12, pending and expired pairs, changed directions, and how many graded pairs had any matching history. Never count an ungraded result as a successful or failed prediction.

This is a feasibility exercise. The same firms share sector exposure, and repeated quarters are related. Early decisions may be identical. A small average advantage cannot establish generalisation or a causal effect of news. Keep the original forecast in place while investigating those questions.

## 5. Use the tracker

- `python3 -m stocksml.trial` previews the 12 slots on a temporary copy, including eligible local files. It makes no network requests and cannot save a grade. A preview can differ from the last committed tracker state.
- `python3 -m stocksml.dashboard` opens normal tracking. Every new eligible forecast gets a parallel context prediction. Select **Feedback → Compare the saved weights** for one quarter. **Did changing the weights help?** includes all saved pairs for that company. **Track record → 2027 pilot** shows the narrower planned sample.
- `python3 -m stocksml.dashboard --trial` also attempts open pilot companies after 18:00 IST while running, at most once per evening per session. It uses the usual online review sources. Restarting resets the attempt counter. Existing saved forecasts stay fixed. Automatic follow-up reviews after grades continue separately.
- To grade real forecasts, supply [reviewed filing CSVs](01-Data-Engine.md) or add `--ask-key` for the optional results connection. The trial flag alone cannot supply verified owner margins. A stopped dashboard performs no checks.

Implementation lives in [feedback.py](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/feedback.py), [trial.py](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/trial.py) and [tracker.py](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/tracker.py). [Synthetic tests](https://github.com/CodeNebula-Dev/StocksML/blob/main/tests/test_trial.py) reproduce the exercise and check delayed feedback, missing coverage, calendar boundaries and restarts.
