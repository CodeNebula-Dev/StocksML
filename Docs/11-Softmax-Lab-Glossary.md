# 11 · Softmax lab glossary and walkthrough

[Learning path](00-Start.md) · [Softmax maths](09-Softmax-and-Activations.md) · [Dashboard feedback](10-Automated-Feedback-and-Outcomes.md)

**A frozen forecast is the prediction we keep exactly as it was when we made it.** Imagine writing “18.2700%” in a notebook in April, before the June result is known. In July, write the answer next to it. If you erased the April number each time you learned something new, you could never measure how good the original prediction was.

Open `Model/softmax-lab.html` in your browser from the project folder. It works offline. Select any dotted term for a definition, or open **Lab glossary** and search for a word or symbol. Close the glossary with **Close** or **Esc**. Open **Work through one row with my settings** under the table to see the arithmetic change as you move the sliders.

## 1 · Start with the three numbers at the top

| Label | Question | Value when you open the lab |
| --- | --- | --- |
| **Frozen forecast** | What did the three rules predict together? | **18.2700%** |
| **Actual margin** | What did the company's results show? | **16.1974%** |
| **Forecast miss** | How far apart are the prediction and the answer? | **2.0726 percentage points too high** |

The model expected about ₹18.27 of profit for owners per ₹100 of sales. The reported result was about ₹16.20. That difference is roughly ₹2.07 per ₹100 of sales. The lab measures business profitability. A share price could move in either direction over the same period.

### What happened on each date?

| Date | What the replay knows |
| --- | --- |
| 19 April 2024 | The March results are available. The model combines three estimates and freezes its forecast for June. |
| 30 June 2024 | The target quarter ends. Its final figures are still unknown to the model. |
| 18 July 2024 | Infosys publishes the quarterly results. |
| 19 July 2024 | The result becomes eligible under the replay's timing rule. The model can grade the April estimate and change its weights for the next forecast. |

A **historical replay** reconstructs what a model could have done by reading older filings in date order. These are simulated decisions. See the [dated filing register](../research/References.md) and [availability rules](01-Data-Engine.md).

### A few terms that sound similar

| Term | Meaning in this lab |
| --- | --- |
| **Quarter** | Three months of business activity. The target quarter here runs from April through June 2024. |
| **Target** | The quantity and period we want to predict. Here it is Infosys owner profit margin for the quarter ending 30 June. |
| **Owner profit margin** | Profit attributable to the parent company's shareholders divided by revenue from operations, multiplied by 100. Here ₹6,368 crore ÷ ₹39,315 crore × 100 gives **16.1974%**. One crore is ten million. |
| **Reported outcome** | The answer calculated from the company's filing. It stays the same even when you experiment in the lab. |
| **Actual margin slider** | The answer the lab uses for the current calculation. It starts at the reported outcome. Changing it asks “What if the result had been different?” |
| **Eligible result** | A result the model is allowed to use under the timing rules. The quarter end and the eligibility date can be weeks apart. |
| **Delayed feedback** | Waiting for an eligible answer before grading a prediction. During the wait, the forecast is pending. |
| **Hypothetical experiment** | You changed the outcome or a learning setting. Each slider movement recalculates one lesson from the same starting state. Repeated movements do not teach the model the same result many times. |
| **Reset replay** | Restores the actual margin to 16.1974%, the learning rate to 1.00 and the recovery share to 10%. |

## 2 · Who are the three rules?

A **rule**, also called an **expert**, is a formula that produces one numerical **estimate**. An **ensemble** combines those estimates into a single forecast. An expert here is a calculation, so each can be checked by hand.

| Rule | Question it asks | June estimate |
| --- | --- | ---: |
| **Latest quarter** | What if March's margin continues unchanged? | 21.0136% |
| **Four-quarter mean** | What if the next result looks like the average of the previous four quarters? | 17.0863% |
| **Persistence** | How much of the change from last year's comparable quarter might remain? | 16.7101% |

**Four-quarter mean.** The last four quarterly margins were approximately 15.6724%, 15.9307%, 15.7286% and 21.0136%. Add them and divide by four. Each quarter has the same influence. A quarter with more revenue would carry more influence if we instead calculated a full-year margin from total profit and total revenue.

**Persistence.** The rule starts at 15.6724%, the June 2023 margin. The latest margin was 21.0136%. It carries forward about 19.43% of that gap, giving a June 2024 estimate of 16.7101% using the unrounded inputs.

- A **tolerance** is the size of a gap we are willing to treat as ordinary fluctuation. This example tries every tolerance from 0.20 to 0.50 pp.
- **Support** is the fraction of that range for which the original change still counts as ongoing. Two consecutive small gaps or a large reversal close that episode. See [the persistence calculation](02-Mathematics.md).
- **19.43% support** tells the persistence rule how much of a past gap to carry forward. **42.40% next weight** tells the ensemble how much influence that rule gets after learning. They answer different questions.

### How did we get 18.2700%?

A **weight** is a rule's share of the total influence. A **weighted average** multiplies each estimate by its weight and adds the products. All three **initial weights** in this example are one third, so the calculation simplifies to an ordinary average.

$$
\hat y=\tfrac13(21.0136+17.0863+16.7101)=18.2700\%.
$$

The symbol $\hat y$, pronounced “y hat”, means the forecast. The symbol $y$ means the outcome. The replay freezes the estimates, the weights used to combine them and the resulting forecast. Learning affects the **next** forecast.

## 3 · Read the bars and sliders

| Label | How to read it | Try this |
| --- | --- | --- |
| **Influence on the next estimate** | Each bar shows the final weight for one expert. A longer bar gives that expert more influence next time. | The three weights add to 100% before rounding. |
| **Dashed line · initial ⅓ each** | Every rule started with 33⅓% of the influence. The line stays put for comparison. | A bar ending before the line lost influence. A bar ending beyond it gained influence. |
| **Learning rate η** | Pronounced *eta*. It controls how strongly differences in the latest losses affect the scores. | At **0** the model ignores this loss. At **3** it reacts more strongly. Try both with the reported result. |
| **Recovery share ρ** | Pronounced *rho*. It controls what fraction of the final mixture is split equally between the experts. | **0%** means no sharing. **100%** returns every rule to one third. The starting setting is **10%**. |
| **Match frozen forecast** | Sets the practice outcome equal to the original forecast and resets both learning controls. | The overall miss becomes zero. Check whether any one rule predicted the exact answer. |
| **Try three large misses** | Sets the outcome to 14% and restores the default learning controls. | All three estimates miss by at least 2 pp. Even though the errors differ, the capped losses all equal 1. Equal starting weights stay equal. |

The **0% and 100%** ends of the bar chart describe shares of influence. For example, 42.40% means the model multiplies the next persistence estimate by 0.4240. It tells us nothing about the probability that a stock will go up.

## 4 · Read every column in “Trace the calculation”

| Column | Meaning | Persistence row at reset |
| --- | --- | ---: |
| **Rule** | Which formula made this estimate? | Persistence |
| **Estimate** | What did this rule predict before the outcome arrived? | 16.7101% |
| **Miss (pp)** | The absolute distance between that estimate and the answer. | 0.5127 |
| **Loss** | The training penalty, scaled to a number from 0 to 1. | 0.25635 |
| **Score** | The starting log weight minus the penalty scaled by the learning rate. Higher scores get more influence. | −1.35496 |
| **Softmax** | The expert's share after normalising all three scores, before recovery. | 43.40% |
| **Next weight** | The share after mixing in recovery. This sets the length of the bar. | 42.40% |

### Percentage, percentage points and errors

- **Percent (%)** describes a share out of 100. A margin of 10% means ₹10 of profit per ₹100 of revenue.
- **Percentage points (pp)** measure the difference between two percentages. Moving from 10% to 12% is a gain of 2 pp. Relative to the original 10%, it is a 20% increase.
- **Signed error** is prediction minus outcome. A positive value means the estimate was too high. A negative value means it was too low.
- **Absolute error**, also called the **miss**, keeps only the size of the difference. Vertical bars such as $|x|$ mean absolute value.
- **Loss cap** means the largest training penalty is 1. The lab still shows the full uncapped miss.

**Why does the top of the page say 2.0726 pp while the Persistence row says 0.5127 pp?** The first compares the combined forecast with the result. The second compares one expert with the same result. Each expert learns from its own error. Applying the combined miss to all three would give them identical penalties and no evidence about which did better.

## 5 · Work through one row from left to right

Select **Work through one row with my settings**, then choose **Persistence**. Begin with **Reset replay**.

1. **Estimate.** The rule predicted 16.7101%.
2. **Miss.** The reported margin was 16.1974%. The distance is $|16.7101-16.1974|=0.5127$ pp.
3. **Loss.** Divide by 2 pp and cap at 1. The result is $\min(1,0.5127/2)=0.25635$. The function $\min$ chooses the smaller number.
4. **Score.** The initial weight is $1/3$ and the learning rate is 1. The score is $\ln(1/3)-1\times0.25635\approx-1.35496$.
5. **Softmax.** Subtract the highest score from all scores. Apply the exponential function to each result. The three positive numbers are about 0.47538, 0.82853 and 1.00000. Persistence gets $1/2.30391\approx0.4340$, or **43.40%**.
6. **Next weight.** Keep 90% of that share and give it one third of the 10% recovery pool. The result is $0.90\times0.4340+0.10/3\approx0.4240$, or **42.40%**.

### Symbols behind those steps

| Symbol or word | Plain meaning |
| --- | --- |
| $i$ and $j$ | Indices for the rules. $i$ is the one we are studying. $j$ lets us add across all rules. |
| $f_i$, $w_i$, $\ell_i$ | One rule's estimate, starting weight and loss. $\ell$ is a lowercase letter L. |
| $\ln$ | Natural logarithm. It answers “What power of $e$ would give this number?” The starting weight $1/3$ gives $\ln(1/3)\approx-1.09861$. |
| $e$ and $\exp(x)$ | $e$ is approximately 2.71828. $\exp(x)$ means $e^x$. It turns a score into a positive number and reverses $\ln$. |
| $s_i$ | One score. Here $s_i=\ln w_i-\eta\ell_i$. A score of −1 ranks higher than −2. |
| $\sum$ | Add the specified values. The denominator in Softmax adds the exponentials of all three scores. |
| **Normalisation** | Divide the positive values by their total to make shares that sum to one. |
| $q_i$ | The intermediate Softmax share, $\exp(s_i)/\sum_j\exp(s_j)$. Subtracting the same number from each score preserves these shares and helps keep the calculation numerically stable. |
| $w'_i$ | The next weight after recovery, $(1-\rho)q_i+\rho/3$. Read the prime mark as “updated”. |
| $\approx$ | Approximately equal. Displayed figures are rounded. The lab starts with four-decimal estimates, while the filing replay uses more digits. |

## 6 · What changes next time?

| Rule | Starting influence | Influence after learning |
| --- | ---: | ---: |
| Latest quarter | 33⅓% | 21.90% |
| Four-quarter mean | 33⅓% | 35.70% |
| Persistence | 33⅓% | 42.40% |

The June forecast is still **18.2700%**. For September the rules use a new set of four quarters, including the June result. Their new estimates are about 16.1974%, 17.2176% and 15.9307%. Combining those with the updated weights gives a new forecast of approximately **16.4485%**. You can verify the sequence in the [historical report](../reports/Adaptive-2026-04-24.md).

**Machine learning (ML)** here means changing the weights using feedback from observed results. The lab demonstrates one update in a historical numerical model. The dashboard uses separate business, market and news votes for a direction forecast. Moving the sliders cannot affect either stored record. See [dashboard feedback](10-Automated-Feedback-and-Outcomes.md) for the different loss function and [Softmax and activations](09-Softmax-and-Activations.md) for the deeper mathematical derivation.

**Try this last experiment.** Select **Match frozen forecast** to set **Actual margin** to 18.2700%. The combined miss becomes zero. Check the three rows. Each rule still made an error. This is how an ensemble can get the answer right even when none of its individual estimates did.
