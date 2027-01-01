# How StocksML learns from a mistake

[Project](../README.md) · [Quarter basics](../06-Quarters.md) · [Replay results](../reports/Adaptive-2026-04-24.md) · [Paper](../research/Paper-Plan.md)

**Start with a forecast that got the direction right and missed the size.** On 19 April 2024, a historical replay of Infosys results would have estimated that the next quarter's owner margin would fall from 21.01% to 18.27%. The reported figure was 16.20%. Our forecast was too high by 2.07 percentage points. What should change for the next prediction?

Three rules had contributed to the estimate. One simply repeated 21.01%. Another estimated 17.09% using the last four quarters. A third estimated 16.71% using how much of an earlier change appeared to persist. When the June result became eligible on 19 July, the third rule had made the smallest mistake. Its weight rose from one third to **42.40%**. Each rule kept a chance to recover.

These are simulated decisions reconstructed from filings. We did not publish predictions on those historical dates. The [source register](../research/References.md) links the original statements.

## Follow the questions in order

| Lesson | Question to answer by the end | Exercise |
| --- | --- | --- |
| [1 · The data engine](01-Data-Engine.md) | What could we know on this date? | Run the day before and the day of a release. |
| [2 · Mathematics of an effect](02-Mathematics.md) | How can a change disappear while its effect stays? | Calculate exactly which thresholds still support one episode. |
| [3 · Online machine learning](03-Online-Learning.md) | How much should a mistake change the model? | Calculate three new weights by hand. |
| [4 · Statistics](04-Statistics.md) | How can a model call the direction correctly and still lose? | Compare the same forecasts with a simpler rule. |
| [5 · The research question](05-Research-and-Novelty.md) | How much came from today's evidence and how much from earlier learning? | Separate those effects in a real forecast and design a test that could disprove the benefit. |
| [6 · Lab notebook](06-Worked-Replay.md) | Can I trace each number from a filing to the next forecast? | Replay a sequence, explain each transition and verify the tests. |
| [7 · Paper methods](07-Paper-Methods.md) | Which algorithms enter the paper, and what can we claim? | Use the paired comparisons to separate the effect of learning from the effect of persistence. |
| [8 · Automated data and news](08-Automated-Data-and-News.md) | How does a ticker become a judgement? | Compare a company winning an order with a company placing one. |
| [9 · Softmax and activations](09-Softmax-and-Activations.md) | Why does the learning update contain Softmax? | Change an outcome in the offline lab and calculate the new weights. |
| [10 · Automated feedback and outcomes](10-Automated-Feedback-and-Outcomes.md) | How does a real call become a graded outcome? | Run `python3 -m stocksml.dashboard`, reveal the example result and trace the next vote. |
| [11 · Softmax lab glossary](11-Softmax-Lab-Glossary.md) | What does each label, symbol and column mean? | Match the frozen forecast and see why each rule still has a loss. |
| [12 · Dynamic weights and GARCH](12-Dynamic-Weights-and-GARCH.md) | What changes when a rule gets an answer right? | Compare identical votes before and after feedback, then test whether the weights help. |
| [13 · Forward trial](13-Forward-Trial.md) | What exactly gets saved and scored? | Test an assumed outcome, inspect the news screen and check the local filing queue. |
| [14 · News and judgement](14-News-and-Judgement.md) | Why was News skipped, and how much could an event matter? | Review a permitted article, check an impact scenario and remove one vote at a time. |
| [15 · Learning from similar news conditions](15-Context-and-Forward-Pilot.md) | Should the same votes carry different weights? | Change a headline's age in the fictional Model exercise, then inspect the 2027 pilot calendar. |
| [16 · Eight financial measures](16-Parameter-Engine.md) | Why might rising ROE deserve caution? | Calculate the eight measures, inspect leverage and change only the share price. |
| [17 · Bank measures and forecasts](17-Banking-and-Forecasts.md) | Are the cards predictions? | Grade three hypothetical margin changes and check how a bank can improve loan quality while funding becomes a concern. |
| [18 · Adaptive EPS](18-Adaptive-EPS.md) | What moved the next estimate, new evidence or learning? | Grade a fictional earnings report, calculate the update and reproduce eleven historical comparisons. |
| [19 · Quarterly forecasts](19-Quarterly-Forecasts.md) | Did learning help with EPS, revenue and profit? | Work through RELIANCE and compare five methods on 33 company-quarters per measure. |
| [20 · Live results and trend](20-Live-Results-and-Trend.md) | Which numbers are reported, predicted or previews? | Refresh INFY, compare sales with filed revenue and calculate a trend benchmark. |
| [21 · Adaptive learning rates](21-Adaptive-Learning-Rates.md) | Would learning faster last time have helped this prediction? | Try two possible EPS outcomes, derive the rate update and compare both models on 126 matched forecasts. |
| [22 · Sectors and news impact](22-Sectors-and-News-Impact.md) | Does the learning rate transfer across businesses? How long did the margin shift last? | Compare six issuers, allocate an order across months and follow four real disclosures. |
| [23 · Trend and seasonality](23-Trend-and-Seasonality.md) | Does the same quarter last year help after adjusting for growth? | Fit a median trend, calculate a seasonal estimate and compare both existing models across six companies. |
| [24 · Shared forecasts](24-Shared-Forecasts.md) | Can a new company get an estimate with one quarter? | Work through the global, sector and company estimates, then compare their errors on unseen companies. |
| [25 · Model selection and uncertainty](25-Adaptive-Selection-and-Uncertainty.md) | Which forecast deserves the most influence, and how big could the miss be? | Calculate the weights, build an 80% range and compare actual coverage across six companies. |
| [26 · Adaptive calibration](26-Adaptive-Calibration.md) | When should a prediction range widen or narrow? | Recalculate an HCLTECH revenue range, then weigh extra hits against extra width on 70 additional companies. |
| [27 · Comparing forecasts](27-Forecast-Comparisons-and-Regimes.md) | Why do two estimates disagree? | Recreate ₹15.94 and ₹19.24, then test what earlier errors after similar changes can teach us. |
| [28 · Unified forecast](28-Unified-Forecast.md) | How do several forecasts become one number and a range? | Work through ₹105.30, inspect an actual miss and compare the methods on matched outcomes. |

## What actually runs

From the repository root, with Python 3.9 or newer, run this command. There are no extra packages.

```sh
python3 -m stocksml.learn --as-of 2026-04-24
```

Read the first table horizontally to compare fixed and learned weights. Read it vertically to see what changed when we added persistence. Then check the **four-quarter mean alone**. It has lower error than the adaptive forecast in this small replay. The model is allowed to lose.

```mermaid
flowchart TD
    A[Reviewed filing becomes eligible] --> B{Pending forecast for this exact quarter?}
    B -->|Yes| C[Measure the frozen forecast error once]
    C --> D[Update this company's weights]
    B -->|No| E[Keep current weights]
    D --> F{Four consecutive quarters and target still open?}
    E --> F
    F -->|Yes| G[Save next forecast and input versions]
    F -->|No| H[Record why we skipped]
    G --> I[Wait for the next eligible filing]
    H --> I
```

Corrections enter the evidence available for later windows. Only first releases can trigger a score or a new forecast. Missing results leave the forecast pending.

## Four words we will use often

- **Feature** means a number known when the forecast is made. Our persistence measure is one feature.
- **Target** means the future number we want to estimate. Here it is next quarter's first reported profit attributable to owners divided by revenue from operations, expressed as a percentage.
- **Parameter** means something the model learns. Our parameters are the three weights for each company. **Hyperparameters** are settings chosen before the run, such as how strongly to react to mistakes.
- **Online learning** means updating in sequence as answers become available. It works offline on historical files. **Delayed feedback** means we must wait for the result before making that update.

## What stays independent?

This first model adapts only the weights for one numerical judgement. It learns from the errors of earlier numerical forecasts against filings. Previous opinions, ratings, news sentiment and later outcomes have no place in the current inputs. A numerical miss does not prove that an explanation was wrong. A direction hit does not prove why the margin moved.

The dashboard now freezes a separate directional call based on business, market and headline signals. A claim like “management looks strong” still needs a measurable definition before it can receive feedback. Evaluate operating claims, stock returns and event attribution separately.
