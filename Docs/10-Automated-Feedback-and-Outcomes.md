# 10 · How StocksML grades a judgement and learns from it

[Learning path](00-Start.md) · [Current review](08-Automated-Data-and-News.md) · [Softmax lesson](09-Softmax-and-Activations.md) · [Paper plan](../research/Paper-Plan.md)

**Paper methods supplement · `owner-direction-v1` · Prospective experiment.** We ask one question that has a measurable answer. Will profit attributable to owners per ₹100 of revenue rise, remain broadly stable or fall next quarter?

The dashboard preserves the call made with the information available then. When both company results become eligible it measures the error and changes how much influence the three signals have on future calls. A new quarter can still be harder to predict. A weight update by itself demonstrates adaptation. Improved accuracy needs evidence.

## See the whole cycle in a minute

From the project root, run `python3 -m stocksml.dashboard`. The first screen shows a **fictional company**. Select **Reveal result**. The example uses the actual forecast, scoring and storage functions with a temporary database. It never appears in the real track record.

| At the initial review | When the next result arrives |
| --- | --- |
| Harbour Works has improving sales and net margin. Business and market vote up. News flags a risk and votes down. | Profit attributable to owners falls from ₹10 to ₹9 per ₹100 of revenue. The change is −1 percentage point (pp). |
| Starting weights are equal. The combined vote is +0.333, so the call is **Up**. | The actual class is **Down**. Business and market each receive loss 1. News receives loss 0. |
| The original call remains in **Track record** for real companies. | The weights become 22.4%, 22.4% and 55.2%. With the same three votes next quarter the combined vote is −0.104, so the new call is **Stable**. |

Why stable when news has the largest weight? Its 55.2% share exceeds the two other votes together by about 10.4 percentage points. The rule needs a signed vote of −0.25 or lower to call down. This example deliberately holds the votes fixed to isolate learning.

## The interface

Enter a ticker such as `INFY`. The dashboard fetches a current review and automatically freezes an eligible forecast. A repeat lookup can change the displayed evidence. The existing forecast for that company and quarter stays fixed.

| View | How to read it |
| --- | --- |
| Overview | Read the business judgement, its supporting evidence, the next check and the forecast horizon. Compare the latest margin with the recent path. |
| Financials | Inspect the quarterly figures and the market close, price movement and relative volume. Check the dates, reporting scope and gaps. |
| News | Verify the publisher, publication time, issuer and event. Only the displayed titles contribute to the news vote. |
| Feedback | Inspect the original votes, the direction call, the eventual outcome, losses and weight changes. Expand a target to inspect its assumptions and sources. |
| Track record | Check pending and graded calls across companies. Each company has separate weights. A missing result stays pending. |
| Softmax lab | Experiment with a historical numerical forecast without changing any company record. |

### How the Softmax lab relates to this tool

The lab is a **sandbox for the learning rule**. Three historical estimates are frozen at a combined 18.2700%. Move the actual margin to see which estimate was closest. Raise the learning rate to make differences matter more. Set recovery to 100% to reset the next weights to one third. Try three large misses to see the effect of the loss cap.

| | Historical lab and `owner-margin-v1` | Dashboard and `owner-direction-v1` |
| --- | --- | --- |
| Prediction | A numerical owner margin | A class for the next change in owner margin |
| Experts | Latest value, four-quarter mean, persistence | Business, market, news |
| Training error | Absolute error divided by 2 pp, capped at 1 | Distance between ordered classes divided by 2 |
| Missing evidence | Requires four consecutive financial observations | A missing market or news signal can abstain |
| Records | Historical filing replay | New local forecasts made before the target quarter ends |

Both use exponential weighting followed by uniform sharing. Neither requires a neural network. The [Softmax lesson](09-Softmax-and-Activations.md) shows why the normalisation works and how it relates to activation functions. The 19 historical scores belong to the numerical replay only.

## A · Target, issue time and grade

Let $R_t>0$ be consolidated revenue from operations and $P_t^{\mathrm{owner}}$ be consolidated profit attributable to owners. Each refers to one three-month period, under the same accounting basis and in matching units. Earnings can be negative. Define

$$
m_t=100\frac{P_t^{\mathrm{owner}}}{R_t},\qquad
\Delta_{t+1}=m_{t+1}-m_t.
$$

Both margins are percentages. Their difference is measured in **percentage points**. A fall from 10% to 9% is a fall of 1 pp, or 10% relative to the old margin.

For a positive threshold $b$, use the three-class rule

$$
D_b(x)=
\begin{cases}
+1 & x\ge b,\\
0 & -b<x<b,\\
-1 & x\le-b .
\end{cases}
\qquad y_{t+1}=D_{0.50}(\Delta_{t+1}).
$$

The target is the next exact calendar quarter after the latest usable financial period. The issue time is the actual local decision timestamp in IST. The company must have a verified, fresh, consolidated non-financial review and a comparable year-ago margin. The system withholds a new forecast on or after the target quarter end. It also rejects expired reviews, previously recorded targets and older evidence. A forecast can occur within the target quarter. Record the remaining lead time when analysing performance.

The viewer’s **net profit** may include minority interests. It supplies context for the business vote. Only independently eligible **owner profit** grades the prediction. Price movement and narrative claims have no direct ground-truth label here. A correct margin forecast cannot establish that its explanation was correct.

## B · Make the forecast

Write $\tilde m$ for net margin in the current review. All votes are calculated before observing the outcome. The thresholds below are exploratory choices.

| Rule | Vote | Assumption and possible failure |
| --- | --- | --- |
| Business | $D_{0.50}(\tilde m_t-\tilde m_{t-4})$ | A year-on-year margin trend may carry into the next sequential quarter. Seasonality, one-offs or minority interests can break this relationship. |
| Market | $D_2(r_{20})$ for the raw 20-interval price change in percent | Recent prices may contain expectations. Broad market moves and corporate actions can dominate. Skip missing or stale prices. |
| News | +1 for potential support alone, −1 for risk alone, 0 for both, abstain if neither | Headlines may signal future business changes. Misattribution, duplication and timing can make this unreliable. “Mixed” supplies both flags. No count weighting. |

The [review procedure](08-Automated-Data-and-News.md) defines selection and filtering. A neutral vote actively favours stability. An abstention carries no vote. Persistence sensitivity, volume, revenue growth and profit growth remain visible for interpretation. They have no separate weights in this experiment.

Let $A$ contain active experts, $w_i$ be the positive weights before the call and $v_i$ the votes. Initially each company gets $(1/3,1/3,1/3)$. Calculate

$$
S=\sum_{i\in A}w_i,\qquad
z=\frac{\sum_{i\in A}w_i v_i}{S},\qquad
\hat y=D_{0.25}(z).
$$

The business vote is required. The bar displays $w_i/S$ for active rules. The detailed table displays stored weights. $z$ ranges from −1 to 1. It measures agreement in a direction. It has no calibrated probability interpretation. We also freeze an equal-weight control using the identical active votes.

## C · Delayed loss and adaptation

Once the reference and target results are both eligible, record the exact change, the realised class, whether the direction matched, and the ordinal losses

$$
L=\frac{|\hat y-y|}{2},\qquad
\ell_i=\frac{|v_i-y|}{2}\quad (i\in A).
$$

A correct class costs 0, a one-step miss costs 0.5 and predicting the opposite extreme costs 1. This treats near and far errors differently. It cannot distinguish a 1 pp decline from a 5 pp decline once both are in the down class. Retain $\Delta$ to audit that limitation.

Use the frozen votes with the weights in force **when feedback arrives**. If an older outcome arrives late, it must not restore older weights. The forecast record preserves its original issue weights separately. The active conditional Softmax is

$$
a_i=\frac{\exp(\log w_i-\eta\ell_i)}
{\sum_{j\in A}\exp(\log w_j-\eta\ell_j)} .
$$

Redistribute only the active mass and then mix all three experts with a uniform share

$$
q_i=\begin{cases}
S a_i & i\in A,\\
w_i & i\notin A,
\end{cases}
\qquad
w'_i=(1-\rho)q_i+\rho/3,\qquad
\eta=1,\quad \rho=0.10 .
$$

**Why multiply by $S$?** The active shares sum to one within their subset. Restoring their original mass leaves the inactive experts with $1-S$. This proves $\sum_i q_i=1$. Recovery preserves that sum and guarantees $w'_i\ge\rho/3$. An absent expert incurs no loss. Uniform recovery can still move its weight. If only one expert is active, there is no relative evidence for changing the mixture before recovery.

For the fictional example, exponential multipliers are $(e^{-1},e^{-1},1)$. The pre-recovery news weight is $1/(1+2e^{-1})\approx0.5761$. Recovery gives $0.9(0.5761)+0.1/3\approx0.5518$. This is the mechanism behind the change on screen.

## D · Algorithm and data integrity

```text
On a review or eligible results check
    read reviewed filings and any connected quarterly results
    begin a local transaction
    insert each newly observed eligible company-quarter once
    for each pending forecast with matching reference and target
        calculate realised change and class
        grade the original votes and compare all methods on this target
        update that company's current weights and append a unique score
    if a fresh review exists and a future target is eligible
        freeze the decision, votes, settings, horizon and comparison calls
    commit together or roll back on conflict
After a new grade, request a fresh review if another quarter is open
Never issue a retrospective call to fill a gap
```

The [implementation](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/feedback.py) uses independent SQLite tables keyed by company and period. Each forecast and score can occur once. Scores are applied in observed order, with pending targets in chronological order within a check. The [monitor](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/tracker.py) requests a fresh review on a newly settled latest call. If that review is missing or behind the result, review the ticker again when current data exists. New evidence never rewrites the original direction.

The forecast stores a qualitative assessment, votes, settings, timestamps and weights. It keeps no scraped financial tables, prices, article text or headline archive. The outcome store contains the permitted source, period, first captured eligible owner margin and timestamps. Revisions cannot trigger another update. Contradictory values for the same eligibility date stop the transaction. The first result the tracker captured can differ from the first public result. Audit missed releases and source revisions before using a record in the paper.

## E · Connect results and run the checks

For a single session, launch with `python3 -m stocksml.dashboard --ask-key` and enter a results key at the hidden terminal prompt. The key stays in the server process and never enters the browser or the SQLite database.

- **Without a key**, the dashboard automatically reads eligible rows from the project filing register and `data/private/outcomes/*.csv` every 30 seconds while running. Use the [filing schema](01-Data-Engine.md) with one original row per period. Both the reference and target periods must be present to grade. Deliver complete reviewed batches by renaming a finished file into the folder. The bundled data is historical and cannot supply upcoming results.
- **For online results**, use the [macOS Keychain and schedule guide](20-Live-Results-and-Trend.md) or set `TEJHQ_API_KEY` in the launching process environment. Never commit it. [TejHQ quarterly results](https://tejhq.dev/results) documents the plans and required fields. A free key covers the latest quarter. Connect before the next release so the reference is captured, or backfill missing quarters with verified files. The dashboard checks tracked symbols at startup and about every six hours while running, retrying failed API requests after 15 minutes. [Provider terms](https://tejhq.dev/data-terms) distinguish private use and redistribution. Check underlying permissions before publication.
- **For the rate comparison**, every eligible new forecast saves a second prediction. The [learning-rate method](21-Adaptive-Learning-Rates.md) keeps the two weight histories separate and requires a matched outcome.
- **Validation.** Require comparable consolidated quarterly statements. The [connector](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/outcomes.py) rejects mismatched symbols and skips flagged, revised, non-quarterly or missing owner results. Provider amounts are in rupees, while CSVs use crore. Both margins are dimensionless ratios. A differing available ISIN blocks grading. CSV identities require review.
- **Timing.** CSVs use `eligible_on` at 18:00 IST. The API uses the next weekday after publication at 18:00 IST as a conservative working convention. Exchange holidays are not automatically verified. Outcomes are never applied before capture. A stopped app cannot monitor releases. Restart it to resume from `data/private/forward.sqlite3`.
- **Commands.** `python3 -m stocksml INFY --track` makes a single tracked review. `python3 -m stocksml.dashboard --check` checks once and prints JSON. `python3 -m unittest discover -s tests` exercises the sign boundaries, abstentions, timing gate, corrections, rollback, restart and a complete simulated update.

## F · What the paper should measure

The [manuscript](../research/Manuscript.md) explains the 33.33% to 55.18% example in section 3.4. The [forward trial](13-Forward-Trial.md) documents the additional paired news screen, scenario controls and read-only readiness check.

In **Feedback** or **Track record**, expand **Did changing the weights help?** to inspect [six matched methods](12-Dynamic-Weights-and-GARCH.md). The additional two-expert learner starts at equal weights and updates Business and Market independently of News. New forecasts store the comparison calls. Earlier records keep their original fields and show a reconstruction label for the extra comparisons.

Report the number issued, eligible, waiting, abstained and graded, grouped by company, sector, lead time and data coverage. For $n$ graded forecasts, report $\sum_k 1[\hat y_k=y_k]/n$ and $\sum_k L_k/n$. With zero outcomes both measures are undefined. Add the three-by-three confusion matrix, per-class recall and the signed paired difference in average loss versus equal voting on the identical calls. A negative paired difference favours learning.

Before a confirmatory trial, fix the sampling calendar and company universe. Separate reconstructed comparisons from those saved at issue. Investigate whether selective ticker lookups, missing outcomes or abstentions explain any apparent gain. Use a chronological holdout and account for dependence across common quarters. The current dashboard tracks a user-selected sample. Simulations and unit tests establish software behaviour only.

**Prior work.** Cite [Freund and Schapire](https://doi.org/10.1006/jcss.1997.1504) for exponential weighting, [Freund et al.](https://doi.org/10.1145/258533.258616) for abstaining specialists and [Herbster and Warmuth](https://doi.org/10.1023/A:1007424614876) for sharing. These precedents motivate the design. No regret guarantee or mathematical novelty is claimed for this combination of delayed labels, thresholds and signals. See the [reference register](../research/References.md).
