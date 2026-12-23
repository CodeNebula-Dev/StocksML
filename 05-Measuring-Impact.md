# 05 · Measuring impact and how long it lasts

[StocksML](README.md) · [Product goal](ProjectTOOLGoal.md) · [Financial parameters](02-Parameters.md) · [Case study](03-Case-Study.md)

**A company cuts its cost from ₹60 to ₹55 per unit. Next quarter it still costs ₹55. Did the benefit disappear?**

The latest change is zero. The company still spends ₹5 less per unit than before. To estimate how much of that saving came from the company's initiative, we need one more number. **What would the same unit probably have cost without the initiative?**

## 1 · Choose what to measure

Start with the outcome the event could affect. Pick the main measure, comparison and review dates before looking at later results. Use a second measure to check where the benefit went.

| Event | First measure | Where else should the effect appear? | Review timing |
| --- | --- | --- | --- |
| Cost reduction | Cost per comparable unit | Selling price, operating margin and operating cash flow | Each quarter |
| New customer contract | Revenue earned from the contract, if disclosed | Delivery expenses, receivables and cash collected | Delivery milestones and quarterly results |
| Currency move affecting an IT exporter | Reported growth alongside constant-currency growth | Foreign-currency expenses, hedge results and operating margin | Quarterly results |
| Earnings announcement | Stock total return relative to a market or sector benchmark | Trading volume and subsequent earnings or guidance | 1, 5, 20 and 63 trading sessions, then the next filing |
| Investment in capacity | Output and utilisation of the new capacity | Cash flow after capital spending and return on capital employed | Each quarter, then 1 and 3 years |

These are proposed StocksML starting points. If a company does not disclose unit costs, use an observable measure such as operating margin and explain what other factors can move it. An announcement describes an expectation. The impact becomes measurable when the relevant outcome is observed.

## 2 · Work through six quarters

This fictional manufacturer introduces a new process just before Q1. It makes **100,000 identical units per quarter**. A comparable manufacturer uses the old process and buys similar inputs. Before the change, their unit costs were ₹60 and ₹64 respectively. Assume their costs had previously moved together in rupees.

In Q1, our company's cost falls to ₹55. The peer's cost also falls by ₹1, from ₹64 to ₹63. We estimate that our company's cost would have fallen by ₹1 anyway.

| Q1 calculation | Result |
| --- | ---: |
| Observed saving against the old cost, ₹60 − ₹55 | ₹5 per unit |
| Estimated cost without the initiative, ₹60 + (₹63 − ₹64) | ₹59 per unit |
| Estimated saving beyond the peer trend, ₹59 − ₹55 | **₹4 per unit** |
| Saving as a share of expected cost, ₹4 ÷ ₹59 | **6.78%** |
| Estimated gross saving, ₹4 × 100,000 units | **₹4 lakh** |

This comparison uses the **difference-in-differences** idea. The key assumption is that, without the initiative, the two costs would have continued to move in parallel. Check several earlier periods, seasonal patterns, product mix and other changes affecting either company. If the peer adopted the same process, it would be a poor comparison. [World Bank, *Impact Evaluation in Practice*, chapter 7](https://openknowledge.worldbank.org/bitstream/handle/10986/25030/9781464807794.pdf#page=162).

### What remains as time passes?

The peer's cost stays at ₹63 in this example, so the estimated cost without the process stays at ₹59. In real data, recompute this reference each period using the comparison rule chosen in advance.

| Period | Actual cost per unit | Estimated cost without change | Saving per unit | Share of Q1 saving left | Gross saving this quarter |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before | ₹60.00 | ₹60.00 | ₹0.00 | — | — |
| Q1 | ₹55.00 | ₹59.00 | ₹4.00 | 100% | ₹4.00 lakh |
| Q2 | ₹55.00 | ₹59.00 | ₹4.00 | 100% | ₹4.00 lakh |
| Q3 | ₹57.00 | ₹59.00 | ₹2.00 | 50% | ₹2.00 lakh |
| Q4 | ₹58.00 | ₹59.00 | ₹1.00 | 25% | ₹1.00 lakh |
| Q5 | ₹58.70 | ₹59.00 | ₹0.30 | 7.5% | ₹0.30 lakh |
| Q6 | ₹59.00 | ₹59.00 | ₹0.00 | 0% | ₹0.00 lakh |

**Q2 is the important observation.** A dashboard showing only the latest change would report ₹0. The company still saves an estimated ₹4 lakh that quarter. By Q6 the ongoing saving has fallen to zero, while the cumulative gross saving over six quarters is **₹11.30 lakh**.

Who kept that benefit? If the company passed ₹1 per unit to customers through a lower selling price in Q1, it retained ₹3 lakh of the estimated ₹4 lakh that quarter, assuming unchanged sales volume and all units sold. Equipment costs, financing, taxes and payment timing would still affect profit and cash flow.

## 3 · Decide when the effect has faded

Set a **materiality threshold** before the study. This is the smallest gap worth treating as meaningful given normal variation and the amount at stake. For this example only, use **₹0.50 per unit** (₹50,000 per quarter) and require **two consecutive quarters** within ±₹0.50 of the reference to confirm that the effect has faded.

| What we want to know | Rule | Result in the example |
| --- | --- | --- |
| Onset | First reading beyond the threshold | Q1, the first quarter after implementation |
| Peak | Largest observed saving | ₹4 per unit in Q1 and Q2 |
| Time to half | Time from the first peak to the first reading at or below half that peak | Two quarters, from Q1 to Q3 |
| Material duration | Count consecutive quarters with a saving above ₹0.50 | **Four quarters**, Q1 through Q4 |
| First small reading | First reading inside the band after the material run | Q5, provisionally faded |
| Confirmation | Second consecutive reading inside the band | Q6, confirming the Q5 observation |

Quarterly reports reveal the periods in which the effect was visible. They cannot locate the precise day it faded. The half-peak reading describes this path. It does not imply that savings will halve every two quarters.

**How sensitive is the result?** With a ₹0.20 threshold, Q5 still qualifies. The run lasts five quarters and Q6 is only the first small reading. More evidence is needed to confirm the end. For a real study, examine how far the same comparison typically missed in earlier periods, choose a financially meaningful threshold and publish the result under more than one reasonable assumption.

### What the tool can say at each date

- **At Q2** — The benefit has been visible for at least two quarters. The end date is unknown.
- **At Q4** — Four material quarters have been observed. The saving has fallen to 25% of its initial size. Future duration is unknown.
- **At Q5** — The gap is small enough to flag a possible end. Wait for confirmation.
- **At Q6** — Four material quarters were followed by two small readings. Preserve the original Q2, Q4 and Q5 reports exactly as they appeared then.

If an observation is missing, mark a gap in coverage. It cannot confirm either continuation or expiry. If the saving rises above the threshold again before confirmation, record the interruption and resume monitoring. If savings turn into a cost increase beyond the opposite threshold, record a **reversal**. Track recovery after a confirmed end or reversal as a new episode.

## 4 · Parameters to store in StocksML

| Parameter | Calculation or record |
| --- | --- |
| Event and timing | Company, event ID, announcement time, effective date, measurement period, source, date available and research cutoff |
| Outcome | Metric, unit, affected group, observation frequency and which direction is beneficial |
| Reference | Pre-event level, comparison company or index, expected level each period and the reason for choosing it |
| Latest change | Actual value this period minus the previous actual value |
| Remaining impact | For lower costs, expected minus actual. For higher margins, actual minus expected in percentage points. Keep negative values for adverse effects. |
| Retention | Current signed impact divided by the first material signed impact × 100. Leave undefined if no material effect was observed. A negative ratio signals a change of direction. |
| Cumulative amount | Sum each period's per-unit gap × that period's actual volume. Keep one-off implementation costs separate. Avoid adding ratio levels or overlapping periods. |
| Persistence | Threshold, required confirmation count, first material period, peak and date, time to half, last material period, confirmation date and missing periods |
| Confidence in the comparison | Earlier tracking errors, competing explanations, other events, alternative benchmarks and sensitivity to threshold choices |

**An independent judgement needs a range of plausible answers.** If a second suitable peer suggests Q1 cost would have been ₹58, the estimated saving falls to ₹3 per unit. Report the two estimates of ₹3 lakh and ₹4 lakh and explain the difference. They illustrate sensitivity to the comparison choice. A statistical confidence interval would require further analysis.

## 5 · Apply the same idea to shares

Measure the **market reaction** separately from the **business impact**. For an earnings release after market close, start both the stock and the benchmark at 100 at the last close before publication. Use total-return series that account for dividends. Compare with the [Nifty 50 TRI](https://www.niftyindices.com/resources/index-concepts/total-return-index) and check a suitable sector index as well.

| Hypothetical reading | Stock | Benchmark | Stock return minus benchmark return since the release |
| --- | ---: | ---: | ---: |
| Previous close | 100 | 100 | 0 percentage points |
| Session 1 | 106 | 102 | +4 percentage points |
| Session 5 | 106 | 104 | +2 percentage points |
| Session 20 | 108 | 108 | 0 percentage points |

At session 20, the stock is up 8% and its initial lead has disappeared. These checkpoints alone cannot tell us whether the lead vanished earlier and returned. Use every trading session to measure the run, set a threshold appropriate to normal market variability and flag overlapping news. A simple benchmark gap is descriptive. A formal event study also models expected returns and checks for other events. [MacKinlay, *Event Studies in Economics and Finance*](https://www.bu.edu/econ/files/2011/01/MacKinlay-1996-Event-Studies-in-Economics-and-Finance.pdf).

The [forecast test](04-Implementation-Plan.md) uses a later reference close. Keep a reaction already observed by the research cutoff out of the future return being predicted.

### Can we estimate how much longer it might last?

Once we have enough comparable historical events, ask how many effects **still material at Q2** remained material through Q4. If 18 of 30 comparable episodes with complete follow-up did so, the illustrative historical rate is **60%**. Show the sample size and uncertainty. Preserve ongoing cases whose end we have yet to observe. These are [right-censored observations](https://www.itl.nist.gov/div898/handbook/apr/section1/apr131.htm). A future duration model should account for them and be tested on later events.

For now, the [Infosys case study](03-Case-Study.md) shows the boundary of a defensible judgement. Owner margin improved by **0.89 percentage points** from December to March. One quarter of improvement cannot establish how long it will last, which explanation accounts for it or what price the market will pay for it.
