# 04 · Implementation plan

[StocksML](README.md) / [Source](01-Source.md) / [Parameters](02-Parameters.md) / [Case study](03-Case-Study.md)

**Goal.** Measure the impact of an event on a company, its shareholders and its share price. Determine how much persists and form a fresh judgement from dated evidence. Evaluate forecast performance separately on unseen data. See the [product goal](ProjectTOOLGoal.md).

**Confirmed scope** covers NSE equities, a small Nifty 50 study group and short, medium and long horizons. The names, precise windows, cutoff, benchmark, tools and evaluation rules below are proposed starting choices.

## Phase 1 · Source

The first milestone is a report another reader can reproduce. The first pass is manual. Freeze the evidence before looking up subsequent outcomes.

| Work item | Deliverable | Acceptance check | Status |
| --- | --- | --- | --- |
| 1. Learn the inputs | [Original notes](Pre.md) and [parameter definitions](02-Parameters.md) | Explain each ratio’s numerator, denominator, unit and one failure case. | Reference ready |
| 2. Trace the sources | [Source register and time rules](01-Source.md) | Reconcile INR and crore. Distinguish board, release, update and observation times. | Manual sources mapped |
| 3. Work a complete example | [Infosys exercise and peer comparison](03-Case-Study.md) | Reproduce all eight measures, the two profit changes and the three horizon assessments. | Retrospective example ready |
| 4. Repeat independently | Full TCS and HCLTech notes using the same template | Check the calculations against each issuer. Explain one disagreement per company between news and the raw figures, or record that none was found. | Next |
| 5. Qualify the data | Source comparison with access terms, coverage, cost, timestamps and revision history | Confirm permitted use and inspect samples covering corrections, corporate actions and missing days. Record unresolved gaps. | Open |
| 6. Freeze a first report | One report with a cutoff, a claim-by-claim evidence trail and a future review date | Every input was available by the cutoff. A later article or filing cannot alter it. | Open |
| 7. Review the eight measures | [Annual parameters](Docs/16-Parameter-Engine.md) and price sensitivity | Show every source, proxy, missing input and judgement effect. Keep the forecast unchanged. | Implemented with source limits |
| 8. Separate banks | [Bank measures and forecast boundaries](Docs/17-Banking-and-Forecasts.md) | Verify eight calculations, match dates and exclude bank reviews from learning. | Implemented. Four measures available in each of three provider checks |
| 9. Verify bank disclosures | Reconcile HDFCBANK, ICICIBANK and SBIN against dated standalone statements | Check all eight definitions, write-offs and the ROA proxy. Record unavailable fields and explain discrepancies. | Next bank research step |
| 10. Forecast quarterly diluted EPS | [Adaptive numerical target engine](Docs/18-Adaptive-EPS.md) and [Infosys replay](reports/EPS-Infosys.md) | Freeze inputs, grade once, update EPS weights, isolate the effect of learning and preserve the margin study. | Implemented. Eleven historical grades, prospective performance untested |
| 11. Expand the EPS evaluation | [Matched comparison](reports/Quarterly-Comparison.md) for INFY, TCS and HCLTECH | Compare five methods over the same 11 quarters per company. | Implemented. The four-quarter mean had the lowest pooled EPS error. |
| 12. Forecast operating revenue and owner profit | [Algorithms, error feedback and results](Docs/19-Quarterly-Forecasts.md) | Maintain independent grades and weights, display inputs and verify the four RELIANCE quarters. | Implemented. 33 historical grades per amount, prospective performance untested. |
| 13. Refresh and compare results | [Live review and benchmark](Docs/20-Live-Results-and-Trend.md) | Resolve duplicate citations, distinguish reported and predicted values, check current sales and freeze the trend comparison with new revenue calls. | Live authentication verified for INFY, RELIANCE and M&M. A macOS background check ran successfully. M&M revenue and margin require reviewed inputs. |
| 14. Evaluate the revenue benchmark | Proposed 2027 comparison for INFY, TCS and HCLTECH | Compare all six estimates on the same eligible quarters. Report missing coverage and disagreements. | Awaiting prospective outcomes |
| 15. Learn the rate of adaptation | [One-step rate update](Docs/21-Adaptive-Learning-Rates.md) | Save a second prediction and learn its rate by company and target. | [126 historical comparisons](reports/Adaptive-Rates.md) completed. Prospective trial enabled on new eligible forecasts. |
| 16. Validate on new quarters | [Prospective plan](research/Paper-Plan.md) | Compare rate policies with simple controls on the same eligible observations. Audit missing filings, delays, direction errors and news coverage. | Awaiting outcomes |
| 17. Extend across sectors | [Matched comparison](reports/Sector-Comparison.md) | Add Sun Pharma and Tata Consumer, extend Reliance and rerun both rate policies. | 76 releases and 208 forecast pairs. Common-start comparison overlaps the full study. |
| 18. Trace news impact | [Scenario and duration methods](Docs/22-Sectors-and-News-Impact.md) | Estimate delivery scenarios and track changes in subsequent margins. | Four retrospective disclosure examples. Prospective event attribution remains open. |
| 19. Model trends and seasonality | [Methods and examples](Docs/23-Trend-and-Seasonality.md) | Save a separate adaptive estimate. Compare both existing learners, simple controls and trials with each new input disabled. | [Six-company replay](reports/Trend-and-Seasonality.md) complete. New outcomes pending. |
| 20. Improve coverage | [Cold starts and shared learning](Docs/24-Shared-Forecasts.md) | Use one original level and eligible peer changes. Learn sector and company influence. Explain missing measures and revisions separately. | 30 live filing checks, six reviewed histories and an exploratory [31-issuer test](reports/Shared-Forecasts.md). |
| 21. Learn model influence by measure | [Adaptive selection and uncertainty](Docs/25-Adaptive-Selection-and-Uncertainty.md) | Save weights and ranges before the release. Score the blend, individual methods and controls. | [Replay complete](reports/Adaptive-Selection.md). Ranges fell short of the 80% target for all three live measures. |
| 22. Calibrate forecast ranges | [Algorithm and examples](Docs/26-Adaptive-Calibration.md) | Adjust the error rank after hits and misses. Compare coverage, width and interval score. | [70 additional companies](reports/Adaptive-Calibration.md) with 877 historical cases. Only 20 firms provided full-model cases. Coverage remains below target. |
| 23. Compare forecasts after similar changes | [Worked examples](Docs/27-Forecast-Comparisons-and-Regimes.md) | Separate the main estimate from trials. Learn from earlier errors after a similar change and test a more stable scale. | [Historical comparison](reports/Regime-Comparison.md) complete. Mixed results. |
| 24. Combine numerical methods | [One estimate and an uncertainty range](Docs/28-Unified-Forecast.md) | Learn two weighting decisions per measure. Score the frozen point and range. | [Paired historical tests](reports/Unified-Forecast.md) show mixed errors and coverage below 80%. |
| 25. Test transfer and selection prospectively | [Evaluation plan](research/Paper-Plan.md) | Check sector labels, lead time, simple baselines, interval coverage and errors on new issuers. Isolate changes to model weights from changes to scale. | Awaiting prospective outcomes. |

### First automated research experiment

The [local data engine](Docs/01-Data-Engine.md) validates reviewed batches and replays availability dates. Its [adaptive learner](Docs/03-Online-Learning.md) predicts next-quarter owner margin and scores the first eligible result once. [The development replay](reports/Adaptive-2026-04-24.md) includes 19 observed answers. We are still in Source. The current eight-measure review requires separate validation before any ratio enters a forecast.

**FY26 coverage.** The [separate replay](reports/Validation-FY26.md) brings TCS and HCLTECH through March 2026 alongside INFY, with 39 releases and 27 graded forecasts. All eight added filings reconcile to their prior-quarter and year-ago figures. The pilot stays frozen.

**Next data work.** Check actual release times, first available versions and corrections against a permitted timestamped source. Reconcile the reference margin for each prospective target before grading. Keep each expanded historical replay separate.

### On-demand company review

`python3 -m stocksml RELIANCE` now collects quarterly results, daily closes, volume and dated headlines for a [personal review](Docs/08-Automated-Data-and-News.md). The next step is to verify issuer matches and event roles against labelled disclosures and measure missed events. For a forecasting study, obtain permission to archive timestamped versions and [test the extra information on matched dates](research/Paper-Plan.md).

### Development progress

| Priority | Work | Progress and acceptance check |
| --- | --- | --- |
| 1 | [All eight parameters](Docs/16-Parameter-Engine.md) | Implemented for consolidated non-financial reviews. Tests reproduce the eight FY25 Infosys figures. Reconcile two more issuers and investigate provider differences. |
| 2 | Sector-specific analysis | Next. Start with bank statements. Check lending income, net interest margin, credit quality and capital definitions before introducing bank signals. Keep ordinary industrial leverage rules out of this assessment. |
| 3 | News and event analysis | Headline screen and permitted articles available. Measure issuer matching, event roles and missed events against independently labelled disclosures. |
| 4 | Uncertainty | Show missing data now. Estimate calibration only when sufficient independent graded forecasts exist. |
| 5 | Valuation | P/E, P/B and price sensitivity available. Verify comparable peer and historical share bases before estimating fair value. |
| 6 | Prospective evaluation | The 12 planned company-quarters have issue and grade windows. Review eligible filings and record missed windows before expanding coverage. |
| 7 | Research contribution | Documented the rules and examples. Compare new features against a frozen baseline, account for exclusions, and review prior work before claiming novelty. |

### Remaining manual research

**Forward trial.** The [dashboard guide](Docs/13-Forward-Trial.md) covers the glossary, simulated updates, news screening and read-only check. A [learning-rate comparison](reports/Learning-Rates.md) found no improvement from mixing the three rates on the development sample. We retain the existing live settings. The next milestone is a complete verified outcome cycle with a prespecified cohort.

The [local dashboard and feedback experiment](Docs/10-Automated-Feedback-and-Outcomes.md) freeze directional calls, ingest eligible owner results and update company weights. [Six methods](Docs/12-Dynamic-Weights-and-GARCH.md) share the same graded targets. The [2027 pilot](Docs/15-Context-and-Forward-Pilot.md) now specifies three companies, four issue windows and outcome deadlines. It saves a parallel forecast that learns from similar news conditions. Next, verify the reference and outcome filings, audit release timing, and complete the first real cycle. Study deadlines are separate from issuer release dates.

1. Use the [TCS statement](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) to calculate revenue growth, owner profit growth and margin before opening the answer table. Inspect the earlier year’s legal settlement as a possible distortion.
2. Repeat with [HCLTech](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2025.pdf#page=22). Explain how a firm can lead in profit growth and still have the lowest margin among the three.
3. For each company, locate a dated disclosure and a contemporaneous news report. Write the claims in comparable units and record the prior expectation if available. Complete the remaining ratios, including the share-count and quote dates.
4. Pick a new cutoff. Record the impact, how long it has been visible, plausible explanations and a judgement for each horizon. Compare earlier opinions only after saving the new analysis. Leave future returns blank.

## Define the prediction before choosing a model

For each security, create one observation per eligible decision date. Record the exact data cutoff and keep the later outcome in a separate table. Start with five endpoints across the three horizons.

| Horizon | Proposed decision schedule | Primary outcome | Additional context |
| --- | --- | --- | --- |
| 1 and 5 sessions | Daily after the cutoff | Probability of a positive stock total return, separately at each endpoint | Excess return versus Nifty 50 TRI, volatility, spread and turnover |
| 63 sessions, roughly 3 months | Last trading day of each month | Probability of outperforming Nifty 50 TRI over the next 63 sessions | Margin changes, guidance and relative performance against sector peers |
| 1 and 3 calendar years | Last trading day of each quarter | Annualised stock total return minus annualised Nifty 50 TRI return, separately for each horizon | Drawdown, realised EPS growth, dividends and change in valuation multiple |

**Clock.** Freeze inputs at 18:00 IST. For the first research test, use the next NSE session’s close as the reference level for both stock and index. Count full sessions from that reference close. A 1-session observation made Monday evening runs from Tuesday close to Wednesday close if both are trading days. It deliberately misses the initial reaction before Tuesday close. Test immediate reactions separately if intraday data becomes available.

**Calculation.** Set `R = total_return_level(end) / total_return_level(start) − 1`. For session horizons, excess return is `R_stock − R_index`. For years, use the first scheduled trading session on or after each anniversary, annualise each series as `(1 + R)^(365.25 / elapsed_days) − 1`, then subtract. A tie is not a win. Include dividends and handle splits consistently. Model delistings and mergers explicitly. Flag unresolved outcomes and report omissions. A pending label never becomes zero.

This convention measures a research outcome. It does not guarantee an executable trade at the closing price. Any simulated strategy needs separate assumptions for fills, costs, liquidity and capacity.

## From notes to software

| Phase | Build | Evidence needed to move on |
| --- | --- | --- |
| 2 · Data foundation | Import permitted price, action, index, membership, filing and event histories. Keep source versions, units, security mappings and calendars. | Rebuild any sample report as of its original cutoff. Reconcile one split, one dividend, one revised filing and one symbol change. |
| 3 · Research engine | Calculate the ratios and market features. Generate a report with cited facts, competing explanations, missing inputs and horizon-specific views. | Match the hand calculations to displayed precision. Explain every conclusion using eligible evidence. Abstain on critical gaps. |
| 4 · Baseline forecasts | Expand to a dated universe including former members. Build separate datasets and simple models for each endpoint. | Repeatable time-ordered validation, coverage report and comparisons with simple baselines. Keep the final test period sealed. |
| 5 · News experiment | Link issuers, group repeated stories, extract dated events and distinguish new information from market reaction. | Audit a manually labelled sample. Compare forecasts with and without news using identical dates, inputs available at the time and evaluation rules. |
| 6 · Independent evaluation | Lock feature definitions and models, run the untouched test once and publish results for each endpoint. | Report uncertainty, failures, sector concentration, costs and sensitivity to delays. Withhold unsupported forecasts. |
| 7 · Monitored research tool | Generate timestamped reports, track delayed outcomes, missing feeds, drift and forecast calibration. | Run in paper mode, keep a change log and suspend affected forecasts when data checks fail. No order placement in scope. |

**Suggested first stack.** Python for imports and tests, Parquet for dated records, DuckDB for analysis, scikit-learn for baseline models and Markdown for reports. Use small hand-checked fixtures before buying data or building infrastructure. The first software milestone is a local command that takes an NSE symbol and a cutoff and returns the evidence behind each number.

### Data flow

1. **Sources** provide immutable versions of filings, market observations and news where retention is permitted. Otherwise keep permitted references and extracted facts.
2. **Normalisation** resolves company and security IDs, exchange sessions, units, share adjustments and available times. Quarantine conflicting values.
3. **Features** use the latest eligible version at each cutoff. Track source IDs, feature definition and age. Keep stale or missing data visible.
4. **Judgement** examines the five questions from [Pre](Pre.md) using eligible historical facts and current observations. A text model may extract verifiable claims with source references. Deterministic calculations produce the numbers. Keep ratings, prior judgements and editorial conclusions outside the model inputs and retrieval results.
5. **Forecasts** store horizon, version, output, uncertainty and abstention reason. **Outcomes** arrive later and join by forecast ID only for evaluation.

### How the first judgement works

For each material effect, store the affected group, metric, unit, reference period and rationale, first observation, latest observation, elapsed time and source IDs. Show the latest **level**, the **gap from the reference** and the **change since the previous reading**. A flat recent reading can coexist with a substantial continuing impact. Use comparable seasons, peers or the prior trend to assess how sensitive the conclusion is to the reference.

Consider competing explanations and show what evidence would distinguish them. State whether the effect appears to persist, fade or reverse, or whether the available history is too short. Record attribution separately. For instance, the [Infosys example](03-Case-Study.md) shows a measurable recovery in owner margin from December. The evidence leaves the recurring operating contribution uncertain.

**Checks for the first build**

- **Persistence.** Given unit costs of ₹60, ₹55 and ₹55 across three periods, the final report must show both a ₹5 saving per unit relative to the first period and zero change since the second. If cost returns to ₹60, the remaining gap against that fixed reference falls to zero. Repeat with the [six-quarter peer comparison](05-Measuring-Impact.md) to check duration and confirmation dates.
- **Independence.** Hold the facts, dates and model settings fixed. Replace a positive prior assessment with a negative one, then remove it. Verify that the evidence and inputs supplied to the fresh analysis are identical. Only the comparison shown after saving may read the earlier opinion.
- **New evidence.** Change an eligible financial figure in the test data. Verify that the relevant calculation and explanation reflect it. A later filing cannot rewrite the earlier report.

### Evaluating predictive usefulness

To test an individual parameter, write a hypothesis before fitting anything. For example, does a rise in cash conversion help explain 63-session outperformance once margin changes and momentum are already included? Train the same model twice on the same dates, adding only that feature the second time. Check the error change across periods and industries. Log unsuccessful tests too, and reserve a fresh period for confirming any apparent improvement.

## How to tell whether the model adds value

| Experiment | Added information | Question |
| --- | --- | --- |
| A · Reference | Historical positive or outperformance frequency in the training set, or zero annualised excess return for long horizons | How well would a simple default do? |
| B · Market | Momentum, volume, volatility and liquidity | Does recent market behaviour help? |
| C · Financials | Add the accounting measures, valuation and company history | Do fundamentals improve on B? |
| D · Disclosures | Add unique timestamped issuer events and guidance revisions | Do announcements help beyond the reported ratios? |
| E · Independent news | Add only new claims, context or expectations from independent coverage | Does external news improve on D after duplicates and late articles are removed? |

Start with regularised logistic regression for probabilities and ridge regression for return estimates. Test a tree-based model only after establishing simple baselines. Compare the experiments on shared rows and disclose the full coverage of each. A missing news archive can otherwise change the sample and give a misleading impression of improvement.

### Evaluation rules

- **Split by decision date across all companies.** Train on earlier dates, validate on later dates and roll forward. Remove training observations whose outcomes were still unknown when the next block began. Fit all imputers, scaling and feature choices inside training folds. See [time-ordered validation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) and [data leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html). Group dates and purge by actual end times before using any generic splitter.
- **Measure the right error.** For probabilities, use the Brier score (mean squared difference between probability and 0/1 outcome) and calibration by probability band. For annualised excess returns, use mean absolute error in percentage points. Lower is better. Report sample size, time span, coverage and abstention rate for every result.
- **Respect overlap.** Adjacent three-year outcomes share much of their history. Check non-overlapping windows, time-block uncertainty intervals and performance across sectors and market conditions. Three companies alone cannot establish general forecasting skill. If history is too short, retain scenarios and mark the forecast unvalidated.
- **Test economic usefulness separately.** If a trading rule is evaluated, define it in advance and include spread, slippage, applicable fees and taxes, turnover and drawdown. Compare with the same-period benchmark. A lower forecast error alone cannot establish profitability.
- **Decide before the final test.** Write down the primary metric, minimum meaningful improvement and uncertainty rule per horizon before examining the holdout. If gains disappear after realistic delays, depend on one company or remain inconclusive, keep the simpler report and document the result.

## Project workflow

Edit the project notes, then run the [Obsidian sync](README.md). Review the changes against the current [GitHub repository](https://github.com/CodeNebula-Dev/StocksML) before publishing. Keep credentials, restricted downloads and local sync state private.
