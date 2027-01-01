# StocksML model card · owner-margin-v1

**Unified quarterly forecast.** The experimental `unified-quarterly-v1` result is the first estimate for each newly eligible measure. Two choices learned from delayed errors determine the balance between uniform, ordinary adaptive and change-conditioned weights. The forecast records each method's influence, disagreement and a range after nine prior unified errors. Range feedback uses the unified forecast's own grades. [Maths and examples](../Docs/28-Unified-Forecast.md) · [Matched results](../reports/Unified-Forecast.md). The 70-firm simulation covered 74.6% against an 80% target. Revenue MAE rose against the prior blend in the reviewed replay.

**Reading older quarterly forecasts.** When no unified estimate was saved, the four-quarter or shared forecast stays visible. [This example](../Docs/27-Forecast-Comparisons-and-Regimes.md) explains why the two methods can disagree. The separate `quarterly-change-v1` trial gives some influence to earlier errors after similar changes in each measure. It uses a median scale floor for its range. The [historical comparison](../reports/Regime-Comparison.md) found small reductions in average EPS and owner-profit error against the ordinary blend, higher revenue error and coverage below target. Existing saved forecasts retain their original values.

**Adaptive uncertainty.** The `rolling-coverage-v1` trial uses previous adaptive range misses to change the error rank for the next range. The 80% target, point forecast and original interval stay unchanged. [Worked example](../Docs/26-Adaptive-Calibration.md) · [Matched comparison across the two studies](../reports/Adaptive-Calibration.md). The larger historical scenario is isolated from tracked learning.

**Adaptive model selection.** The separate `quarterly-selector-v1` trial learns a different mixture of forecasts for EPS, revenue and owner profit. Recent errors and comparable prior results from the same issuer carry more influence. Historical errors initialise new forecasts, while prospective grades remain separate in the ledger. The 80% range needs nine earlier errors. Read the [algorithm and worked example](../Docs/25-Adaptive-Selection-and-Uncertainty.md) and [six-company results](../reports/Adaptive-Selection.md).

**Proposed name · StocksML Adaptive Margin Ensemble.** See the [working manuscript](../research/Manuscript.md), [learning-rate sensitivity study](../reports/Learning-Rates.md) and [dashboard walkthrough](../Docs/13-Forward-Trial.md).

**Trend and seasonality trial.** [Quarterly patterns](../Docs/23-Trend-and-Seasonality.md) combines a median trend, the latest result and an adjusted seasonal estimate. It learns separately on new EPS, revenue and owner-profit outcomes. The [six-company replay](../reports/Trend-and-Seasonality.md) also tests numerical owner margin. Live margin direction keeps its existing rules.

**New companies.** The [shared forecast](../Docs/24-Shared-Forecasts.md) uses one original level and comparable changes across other issuers to address cold starts. A sector estimate is optional. The company’s own estimate can enter after two consecutive reports. Each grade updates the evidence for subsequent predictions, including at other eligible firms. See the [independent replay](../reports/Shared-Forecasts.md). The main four-quarter model stays available once its requirements are met.

For the dashboard's **owner-direction-v1** model, read the [forward model specification](../Docs/10-Automated-Feedback-and-Outcomes.md). It predicts up, stable or down from business, market and headline votes. This page covers the separate numerical replay.

**Which parameters are forecast?** The [quarterly-level-v1 model](../Docs/19-Quarterly-Forecasts.md) estimates diluted EPS in ₹ per share, revenue from operations and net profit attributable to owners in ₹ crore. Each issuer and target has its own weights and error record. See the [three-company comparison](../reports/Quarterly-Comparison.md). The eight cards in Parameters describe current or historical evidence. [Lesson 17](../Docs/17-Banking-and-Forecasts.md) distinguishes annual profit margin, quarterly owner margin, learned weights and the descriptive bank review.

Both learners use exponential weights and fixed sharing. [Dynamic weights and GARCH](../Docs/12-Dynamic-Weights-and-GARCH.md) explains how prediction errors change influence. The [FY26 comparison](../reports/Validation-FY26.md) extends the original 19 scored examples below to 27 without changing the original experiment.

[Project](../README.md) · [Training and activation](01-Training-and-Activation.md) · [Try another company and check news coverage](02-Stocks-and-News.md) · [Paper methods](../Docs/07-Paper-Methods.md)

**What does the model predict?** It estimates how much profit a company's shareholders will earn per ₹100 of revenue from operations in the next reported quarter. It also says whether that margin is expected to rise, fall or stay flat relative to the latest reported quarter. A forecast of 16% means about ₹16 of owner profit per ₹100 of sales. It says nothing about a 16% stock return.

| Question | Answer for this version |
| --- | --- |
| What kind of model is it? | A supervised online ensemble. Three simple forecasting rules make estimates. The model learns how much weight to give each one. |
| What does it train on? | Errors of earlier forecasts compared with the first eligible quarterly results for the **same company**. |
| Which activation function does it use? | **None.** There are no neural layers. The output is a weighted average. The learning rule uses exponential weighting and a small adjustment toward equal weights. |
| Can I enter any ticker? | Try `python3 -m stocksml RELIANCE` for a current review subject to source coverage. Training a new company requires a CSV with dated, reviewed filings. |
| Does this numerical forecast use current prices or news? | It reads the local filing archive. The [current review](../Docs/08-Automated-Data-and-News.md) and the dashboard's separate direction forecast use market evidence and headlines. |
| What does “current” mean? | The latest filing eligible at the chosen historical cutoff. Check the quarter and its availability date. A later cutoff alone cannot refresh the archive. |

## What counts as training data?

The [bundled data](https://github.com/CodeNebula-Dev/StocksML/blob/c20d76afc5d7e19ac34a119d190c9b9cfdd1857f/stocksml/filings.csv) contains 31 quarterly statements from three IT companies. Each company starts with equal weights. A new company receives no learned weights from Infosys, TCS or HCLTech.

| Company | Quarter ends covered | Filings | Forecasts | Outcomes used for learning | Pending in archive |
| --- | --- | ---: | ---: | ---: | ---: |
| INFY | Mar 2023 through Mar 2026 | 13 | 10 | 9 | 1 |
| TCS | Mar 2023 through Mar 2025 | 9 | 6 | 5 | 1 |
| HCLTECH | Mar 2023 through Mar 2025 | 9 | 6 | 5 | 1 |
| Total | Through the 24 Apr 2026 replay cutoff | 31 | 22 | **19** | 3 |

Why only 19 answers? The first three quarters of each company provide history. The fourth permits an initial prediction. The fifth provides the first answer, so the model can learn. The final forecast for each company lacks a matching outcome in these files. A pending status describes the archive, even if the quarter has long since ended.

**Current business judgement.** The [eight financial measures](../Docs/16-Parameter-Engine.md) now qualify the quarterly reading and explain price, profitability and borrowing. This descriptive review uses explicit rules. Its signals carry no weight in either trained ensemble.

**What enters a forecast.** The learner takes four consecutive quarterly margins calculated from profit attributable to owners and revenue from operations. Dates determine which filing versions it can see. Earlier results influence the weights through past errors. The other financial ratios in [Pre](../Pre.md), market data and articles are outside this model's inputs.

**What stays fixed.** The three formulas, tolerance range, learning rate, loss cap and recovery share are configured in the [algorithm](https://github.com/CodeNebula-Dev/StocksML/blob/c20d76afc5d7e19ac34a119d190c9b9cfdd1857f/stocksml/adaptive.py). A separate comparison model learns its own weights. The [learning note](01-Training-and-Activation.md) shows how to distinguish them.

**How learning speed can change.** The [variable-rate trial](../Docs/21-Adaptive-Learning-Rates.md) saves a separate estimate and sensitivity before each new outcome. Its rate changes if a stronger previous weight update would have moved that estimate towards or away from the result. The [paired replay](../reports/Adaptive-Rates.md) shows why the main forecasts still use fixed rates.

## Evidence so far

In the [historical replay](../reports/Adaptive-2026-04-24.md), the direction of **margin** was correct on 16 of 19 scored cases. The adaptive model missed by 1.1219 percentage points on average. The simple mean of four quarters missed by 0.9610 points, so it did better on magnitude. The sample is small, concentrated in one sector and used during development. These numbers cannot establish future forecasting skill or support buy and sell decisions.

Run the same experiment from the project root.

```sh
python3 -m stocksml.learn --as-of 2026-04-24
```

**Where the model lives.** The Python rules and chronological replay produce the learned weights. A normal command rebuilds them in memory. With `--db`, the local [ledger](https://github.com/CodeNebula-Dev/StocksML/blob/c20d76afc5d7e19ac34a119d190c9b9cfdd1857f/stocksml/ledger.py) preserves dated inputs and events, including the weights. There is no pretrained neural checkpoint to download. The [source register](../research/References.md) links the issuer filings and related research.
