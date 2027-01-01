# StocksML paper plan · Measuring persistence across thresholds

[Project](../README.md) · [Quarter guide](../06-Quarters.md) · [Annotated references](References.md) · [Impact definitions](../05-Measuring-Impact.md)

**Working title** — [Forecasting quarterly profit margins with the StocksML Adaptive Margin Ensemble](Manuscript.md)

The proposed name describes the company-specific combination of forecasting rules. Sections 3.3–3.5 of the manuscript cover the delayed weight update, the fictional Down result and the distinction from GARCH. The name implies no claim to mathematical priority.

**Stage** — Research proposal with a working [adaptive pilot](../Docs/00-Start.md), a derivation and reproducibility checks. The general problem of finding thresholds that satisfy a time-series rule has published solutions. Establishing originality and measuring predictive value are separate tasks. The current sample cannot settle either.

**Secondary study.** The [quarterly forecast experiment](../Docs/19-Quarterly-Forecasts.md) covers diluted EPS, revenue and owner profit. Retain the [original Infosys replay](../reports/EPS-Infosys.md) as a subset of the [matched comparison](../reports/Quarterly-Comparison.md). Each company supplies 15 releases, with four inputs followed by 11 grades from March 2024 through September 2026. Require the same target dates and study cutoffs across the three measures. Compare latest, year ago, mean, equal and adaptive forecasts by absolute error. Retain issuer-specific weights, exclude incompatible share bases and leave unreported quarters pending. Keep these exploratory results separate from prospective calls and the margin protocol.

**Proposed prospective revenue comparison.** The [trend protocol](../Docs/20-Live-Results-and-Trend.md) covers INFY, TCS and HCLTECH over the four quarter ends in 2027. Report coverage against twelve planned pairs. Require both estimates at least 30 calendar days before quarter end and the comparable outcome within 90 days afterwards. Compare trend MAE minus adaptive MAE on common dates, retaining all four earlier controls. Verify timestamps and record every late, missing or incompatible outcome. The historical quarters that motivated this rule stay outside this evaluation.

## 1 · The question behind the algorithm

A rule that calls an effect “finished” at one tolerance may call it “ongoing” at another. Can we calculate exactly which tolerances still support the original episode, then test whether that information improves forecasts of next-quarter profitability?

| Question | Evidence needed | What would count as a useful outcome? |
| --- | --- | --- |
| Algorithm | Agreement with independent, one-threshold-at-a-time replay, including ties and sign changes | Exact interval boundaries and an update cost independent of grid resolution |
| Mathematics | Proof of the interval formula, a stability bound and an explicit comparison with existing monitoring algorithms | A correct specialisation with clear conditions. A stronger originality claim requires a demonstrated difference from published work. |
| Machine learning | Out-of-time comparisons against models with the same financial history | Lower forecast error that survives checks across firms, periods and thresholds |
| Market relevance | A separate test of subsequent stock returns relative to a benchmark | Evidence about market predictability, which may differ from the accounting result |

The main outcome is a **future reported number**. A model trained to predict our own “fade confirmed” label could learn the rules we wrote and still tell us little about the business.

## 2 · An example we can reproduce now

Use the [October replay](../reports/INFY-2025-10-17.md). Define owner margin as 100 times profit attributable to owners divided by revenue from operations. Hold the December 2024 level fixed as a descriptive reference. Use unrounded values in every calculation.

| Infosys quarter | Owner margin | Gap from December 2024 | At 0.20 pp | At 0.50 pp |
| --- | ---: | ---: | --- | --- |
| March 2025 | 17.1851% | +0.8888 pp | New run | New run |
| June 2025 | 16.3698% | +0.0735 pp | Possible fade | Possible fade |
| September 2025 | 16.5520% | +0.2557 pp | Resumed | Fade confirmed |

The [March](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12), [June](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q1/documents/q1-fy26-financial-results-auditorsreports.pdf#page=13) and [September](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q2/documents/q2-and-h1-fy26-financial-results-auditorsreports.pdf#page=13) consolidated results supply the figures. The choice of band and date-only eligibility convention are ours.

With tolerances uniformly weighted between 0.20 and 0.50 percentage points, the original episode is still open in September for tolerances from 0.20 up to, but excluding, approximately 0.255702. This covers **18.57% of the tolerance range**. That percentage measures sensitivity to a design choice. It gives neither a probability of future persistence nor an estimate of causal impact.

## 3 · Candidate mathematical contribution

### Define one episode

Take consecutive, available observations. Let $d_j$ be the observed margin minus the same reference margin, in percentage points. Anchor $j=0$ at a prespecified filing. Orient the path with $s=\operatorname{sign}(d_0)$ and $x_j=s d_j$. A zero initial gap supports no initial episode. Apply the following rules at each tolerance $b\geq 0$.

1. The original episode starts only if $x_0>b$.
2. It ends at a reversal if a later $x_j < -b$.
3. It also ends when two adjacent readings both have absolute value at most $b$. One small reading alone leaves the episode open.
4. Once ended, this **original** episode stays closed. A new run belongs to a separate study. A missing quarter ends observable follow-up without establishing a fade. Never join across the gap.

This matches the first episode of the [existing single-band tracker](https://github.com/CodeNebula-Dev/StocksML/blob/192c3d37c8f43a772c7b9cfe4a0bb2d62283207b/stocksml/impact.py). Its run counter can reset to zero during a possible fade while the episode remains open.

### Compute the full interval of tolerances

Let $R_t$ be the largest opposing excursion, floored at zero. Let $F_t$ be the smallest band that contains at least one adjacent pair.

$$
R_t=\max(0,-\min_{0\le j\le t} x_j),\qquad
F_t=\min_{1\le j\le t}\max(|x_{j-1}|,|x_j|),\qquad F_0=+\infty.
$$

**Proposed identity.** The original episode is open through $t$ exactly when

$$
R_t\leq b < \min(x_0,F_t).
$$

**Proof.** Opening requires $b<x_0$. Avoiding every reversal requires $x_j\geq-b$ at every reading, or $b\geq R_t$. An adjacent pair fits inside the band precisely when its larger absolute value is at most $b$. Avoiding all such pairs requires $b<F_t$. Intersecting the three conditions gives the interval, including its lower endpoint and excluding its upper endpoint. If the endpoints meet or cross, no tolerance qualifies.

For fixed limits $0\leq L<U$, define $[z]_+=\max(0,z)$. The share of the chosen range supporting the episode is

$$
A_t=\frac{[\min(U,x_0,F_t)-\max(L,R_t)]_+}{U-L}.
$$

The denominator includes tolerances for which the episode never started. Thus $A_0$ can be below one. If we want the share conditional on opening, report $A_t/A_0$ only when $A_0>0$. Keep the two quantities distinct.

### Update cost and sensitivity

Keep the initial magnitude, direction, previous observation and the two running bounds. For the next oriented reading $x$, update

$$
R\gets\max(R,-x),\qquad F\gets\min(F,\max(|x_{\mathrm{prev}}|,|x|)).
$$

Each update uses constant time and space for a single active study. Scanning $T$ readings costs $O(T)$. Replaying $K$ independent bands directly costs $O(KT)$. This comparison is against direct replay. A complexity claim against the strongest published alternative needs separate benchmarks.

**Checks implied by the formula**

- The score lies in $[0,1]$ and cannot increase for a fixed original episode. $R$ can only increase and $F$ can only decrease. A resumed run at one band is consistent with this property.
- For paths of the same length with the same orientation, reference convention and limits, perturbing every gap by at most $\varepsilon$ moves each endpoint by at most $\varepsilon$. Absolute value, minimum and maximum preserve this bound. The length can change by at most $2\varepsilon$, so $|A_t-A'_t|\leq\min(1,2\varepsilon/(U-L))$. This also explains why an extremely narrow band can give unstable summaries.
- For a rule requiring $k$ small readings, replace the pair maximum with the maximum over each complete window of length $k$. Test that extension separately. The prototype uses $k=2$.

**What may be original?** The proposed contribution is the exact, compact update for this particular two-sided accounting rule, its stability analysis and the empirical test of its usefulness. Parameter validity sets, recursive threshold monitoring and temporal classifiers already exist. Compare the rule against [Asarin et al.](https://doi.org/10.1007/978-3-642-29860-8_12), [Bakhirkin et al.](https://doi.org/10.1145/3178126.3178132) and [Bombara et al.](https://doi.org/10.1145/2883817.2883843). If an equivalent derivation exists, credit it and frame the paper as an application and evaluation. A short identity by itself is insufficient evidence of novelty.

## 4 · Reproducible check before ML

Run the following block as Python from the project root. It compares the identity with the existing state machine on every path of length one through five over five values. It checks exact threshold ties as well as points between them. The finite check complements the proof.

```python
from decimal import Decimal as D
from itertools import product
from stocksml.impact import track

def bounds(path):
    sign = 1 if path[0] >= 0 else -1
    low, high, previous = D(0), abs(path[0]), abs(path[0])
    for gap in path[1:]:
        low = max(low, -sign * gap)
        high = min(high, max(previous, abs(gap)))
        previous = abs(gap)
    return low, high

def open_by_replay(path, band):
    if abs(path[0]) <= band:
        return False
    return all(r.status not in {"Reversed", "Fade confirmed"}
               for r in track(path, band))

values = list(map(D, ("-0.60", "-0.30", "0", "0.30", "0.60")))
bands = list(map(D, ("0", "0.15", "0.30", "0.45", "0.60", "0.75")))
checked = 0
for n in range(1, 6):
    for path in product(values, repeat=n):
        lo, hi = bounds(path)
        for band in bands:
            assert (lo <= band < hi) == open_by_replay(path, band)
            checked += 1
print(checked)  # 23,430 path and threshold combinations
```

**Verification result.** The interval and tracker agreed on all 23,430 combinations in the check above, using the [pinned prototype](https://github.com/CodeNebula-Dev/StocksML/tree/192c3d37c8f43a772c7b9cfe4a0bb2d62283207b). This tests implementation agreement on complete paths only. It provides no evidence of predictive performance.

Additional tests should cover irregular dates, duplicated releases, corrections, missing quarters, tiny initial changes, repeated reversals and negative earnings. Benchmark runtime and peak memory against explicit grids of 10, 100, 1,000 and 10,000 bands. Report hardware, warm-up, repetitions and numerical error.

## 5 · Machine learning experiment

**Primary task.** Forecast next-quarter owner margin in percentage points. At each eligible filing $t$, take the three most recent quarterly margins $m_{t-2},m_{t-1},m_t$ and subtract $m_{t-3}$ from each. This gives a fixed-length path with a quarterly rolling origin. Predict the first reported $m_{t+1}$. Include every complete path, including paths with zero score. All four inputs must be available at the decision cutoff. Keep the outcome in a separate table until it is published.

The rolling window resets the anchor for each sample. Within one sample the reference stays fixed. The demo’s December 2024 anchor illustrates one window. The learning command now builds these windows for the reviewed archive. The original impact report retains its fixed reference.

| Experiment | Inputs and method | Question |
| --- | --- | --- |
| A · Simple references | Last observed margin, same quarter last year and training-only mean reversion | Can any fitted model improve on a simple forecast? |
| B · Raw history | Ridge regression on the same four margins, QoQ and YoY differences available at the cutoff, and quarter-of-year indicators | What can a linear model learn directly? |
| C · Single tolerance | B plus the fixed-band status, current gap and run length | Does the original tracker help? |
| D · Range across tolerances | B plus $A_t$ and $A_0$. Separately test the interval endpoints, a dense grid and the two-band average. | Does the compact summary help beyond single thresholds or direct sampling? |
| E · Flexible competitor | Repeat B and D with a small gradient-boosted tree model and identical tuning budgets | Does a nonlinear learner already recover the pattern from the raw path? |

The score is a deterministic transformation of the same history. It can change what a small learner captures. It cannot add information absent from that history. Freeze the primary comparison **D versus B with ridge**. Treat the other comparisons as diagnostics and report them even if they favour simpler models.

**Data and validation**

1. Assemble permitted, versioned quarterly records for historical NSE constituents, including exits. Start with non-financial companies. Record fiscal period, reporting scope, numerator, denominator, source URL, original publication time, first usable time and corrections. Track missing company-quarters and exclusions by sector. Keep earlier analyst verdicts and prior model conclusions out of the features.
2. Audit enough history to reserve an untouched final date block. Split all firms by calendar decision date. Walk forward through earlier blocks. At each training cutoff discard samples whose outcomes had not yet been released. Fit preprocessing, peer selection and hyperparameters inside training folds. Reserve a separate unseen-company check if coverage permits.
3. Use mean absolute error in percentage points as the primary metric. Compare paired errors on identical rows, averaged by decision quarter so a crowded quarter cannot dominate. Report D minus B, with negative values favouring D. Estimate uncertainty by resampling contiguous calendar-quarter blocks with all firms together. Predefine block length, sample adequacy, coverage requirements and a practically meaningful error reduction before viewing the holdout.
4. Treat the current 0.20–0.50 pp range as exploratory. Freeze prospective limits on development data. Check different bands, reference choices, seasonality, exceptional items, delayed availability and missing follow-up. Publish the full sensitivity table. A wider range of settings is not a substitute for independent test data.
5. Report inconclusive or adverse results. If the feature helps only on a selected threshold, sector or time period, narrow the claim. If the available independent history cannot support inference, present a methods demonstration.

**Secondary studies.** Only after the primary analysis, test 63-session outperformance versus Nifty 50 TRI with logistic regression, Brier score and calibration under the [existing return clock](../04-Implementation-Plan.md). Evaluate deduplicated news on the same covered rows with and without the text features. Audit publication times and language-model memorisation. Keep one- and five-session reactions and one- and three-year returns as separate follow-ups. None of these tests establishes that an announcement caused a change.

## 6 · Paper and implementation milestones

| Order | Deliverable | Exit criterion |
| --- | --- | --- |
| 1 · Literature | Prior-work matrix and citation library | Read the closest full texts, compare definitions, complexity and assumptions, and follow cited and citing papers. Record any equivalent result. |
| 2 · Mathematics | Algorithm, proof, edge cases and timed comparisons | Independent derivation review, verified boundaries and reproducible numerical checks |
| 3 · Data | Versioned dataset manifest and replay tests | Usage rights checked, leakage tests passed, missingness and coverage reported |
| 4 · Protocol | Locked targets, baselines, splits, metrics and hypotheses | Timestamp and version the plan before evaluating the holdout. Record deviations separately. |
| 5 · Experiments | Matched predictions, uncertainty intervals, ablations and failures | A second run reproduces the tables from a pinned commit, data version and seeds. |
| 6 · Manuscript | Abstract, motivation, related work, method, data, evaluation, results, limitations and reproducibility appendix | Every empirical claim links to a result and every borrowed method has a citation. Write the abstract last. |

**Planned figures and tables.** Show the reporting timeline, the Infosys tolerance interval and the path of the two bounds. Tabulate cohort coverage, algorithm cost, forecast error by fold and threshold sensitivity. Archive the exact code revision, environment, configuration and source manifest. Release only material permitted for redistribution.

## 7 · Dynamic adaptation study

The [draft methods section](../Docs/07-Paper-Methods.md) records the forecasting equations, delayed update algorithm, worked Infosys example, comparison table and citation keys for the manuscript. Use it with the [technical appendix material](../Docs/05-Research-and-Novelty.md) on the two sources of forecast disagreement.

The [original prototype](https://github.com/CodeNebula-Dev/StocksML/tree/192c3d37c8f43a772c7b9cfe4a0bb2d62283207b) supplied seven observations and the single-threshold tracker. The [data register](References.md) covers the 31 pilot releases and a separate eight-release extension in section 10. The interval above now runs in the [impact module](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/impact.py). Repeat the 23,430-case check against the implementation with `python3 -m unittest discover -s tests -v`.

**Extension hypothesis.** Using threshold support to blend the seasonal margin with the latest one improves forecasts under delayed expert weighting. The primary control for this extension runs the same update with a seasonal estimate in the third slot. Keep this experiment separate from D minus B in section 5.

- [Mathematical motivation](../Docs/02-Mathematics.md) derives the seasonal forecast from the support measure and states the extra assumption.
- [Online learning](../Docs/03-Online-Learning.md) explains the bounded training loss, exponential update, uniform recovery share and when learning occurs.
- [Statistical design](../Docs/04-Statistics.md) distinguishes paired forecast errors, correct direction, missing outcomes and repeated observations.
- [Adaptation and novelty](../Docs/05-Research-and-Novelty.md) gives a two-by-two comparison, a decomposition of forecast changes, a bound and falsification tests.

**Exploratory result.** The [historical replay](../reports/Adaptive-2026-04-24.md) scores 19 company-quarters, with three outcomes still unavailable in the archive. Pooled adaptive MAE was 1.1219 pp against 1.0839 pp with the adaptive seasonal control and 0.9610 pp for the simple four-quarter mean. This comparison weights each observed case equally. The confirmatory design above gives decision quarters equal weight. No holdout, verified trading advantage or claim to priority follows from the pilot.

## 8 · Current company review and future news validation

The [automated data and news methods](../Docs/08-Automated-Data-and-News.md) describe the separate `company-review-v1` implementation. Include the decision order, dated lookups, filters, checks for the company's role, duplicate rule, examples of abstention and the fictional counterexample. Cite `Broder1997` for document resemblance. The 19 scored outcomes in section 7 use no headline information.

**Test the data before testing a forecast.** Collect permitted point-in-time observations. For a stratified sample of issuers, sectors and dates, compare coverage with an independent list of announcements. Review both included and excluded stories. Report exact identity and role errors, event precision and recall, duplicate-pair precision and recall, and the proportion of unusable company reviews. Record two reviewers' initial decisions and how disagreements were resolved. Measure missed events separately from errors in returned items.

**Test incremental information.** Predefine a channel such as contract delivery affecting revenue and later margin, with a check date and a falsifiable expected direction. Record publication, first capture and decision times. Admit features only after they were known. Keep later corrections separate. On identical company-dates compare the same forecaster with financial information alone and with verified event features. Estimate paired changes in absolute margin error on future quarters. Report missingness and uncertainty using the [statistical design](../Docs/04-Statistics.md). This is a planned study. The current viewer supplies no historical news archive or causal identification.

**Mathematical appendix.** The [Softmax lesson](../Docs/09-Softmax-and-Activations.md) derives the normalised exponential update from log weights and bounded loss. Include the distinction between changing the learning rate and rescaling every logit. Cite `FreundSchapire1997` and `HerbsterWarmuth1998` for the learning framework, `Blanchard2019` for stable evaluation and `Guo2017` for future calibration work. The identity itself is established mathematics. Evaluate any contribution from the persistence expert against section 7's controls.

## 9 · Prospective feedback study

Use the [automated feedback supplement](../Docs/10-Automated-Feedback-and-Outcomes.md) for the new `owner-direction-v1` experiment. Freeze a directional prediction and an equal-weight control for the same company, issue timestamp, active experts and exact target. A verified change in owner margin of at least ±0.50 pp supplies the up or down class. Smaller absolute changes supply the stable class. Assess accuracy, ordinal loss and matched differences against the control. Preserve the raw margin change to show what the class boundaries conceal.

**Design and limits.** Record missing signals and eligibility delays. Report the number of companies and distinct decision quarters, the lead-time distribution and incomplete follow-up. Separate user-selected lookups from any prespecified evaluation cohort. Keep all historical numerical outcomes and the fictional walkthrough out of every forward performance table.

**Matched controls.** The dashboard now compares adaptive and equal voting with and without news, Business alone and a constant Stable prediction. Hold issue time, eligible inputs and target fixed. The no-news learner has independent two-rule weights. Measure mean paired loss differences, disagreement counts and the number of active news votes. Treat the news comparison as a test of the entire strategy including earlier updates. The equal-weight pair isolates the effect of including today's news vote. Separate reconstructed controls from controls frozen at issue in any paper table. [Worked example and implementation details](../Docs/12-Dynamic-Weights-and-GARCH.md)

**Attribution.** Cite `FreundSpecialists1997` for allowing experts to abstain. The established updates are background methods. Our hypothesis concerns the measured value of combining conditional news, market and business signals under delayed financial feedback. The algorithm does not verify the cause of a margin change or demonstrate return predictability.

## 10 · FY26 extension and the scope of adaptation

Run `python3 -m stocksml.validation` for the [expanded numerical study](../reports/Validation-FY26.md). Its separate in-memory replay checks the 31-release pilot and eight supplemental filings using the same model settings. The [register](References.md) distinguishes document dates from assumed eligibility. The development sample has 27 scored company-quarters across three IT issuers through March 2026. This includes the original 19 outcomes.

**Result to report.** Adaptive minus equal MAE was −0.00158 pp overall and +0.00087 pp on the eight additional outcomes. All three of the adaptive, equal and four-quarter mean forecasts got 21 of 27 directions right. The four-quarter mean achieved lower MAE than either combination. The seasonal adaptive control also beat adaptive persistence on MAE. Preserve these negative findings. Counts are too limited and clustered to support a general performance claim.

**Methods boundary.** Cite `FreundSchapire1997` and `HerbsterWarmuth1998` for loss-based expert updates. Cite `Bollerslev1986` when distinguishing a model of conditional variance from a rule for changing expert influence. No GARCH estimation or volatility input was used in these experiments. Treat the persistence construction and its incremental information as research questions. Establish any claim of priority separately from any claim of predictive value.

## 11 · Sensitivity and prospective checks

The [learning-rate report](../reports/Learning-Rates.md) compares three fixed rates and an adaptive mixture on identical historical outcomes. Cite `Gaillard2014` and `Koolen2015` when reviewing multiple-rate methods. Keep the rate at 1 for current calls. Select future hyperparameters on earlier folds and evaluate frozen choices on untouched reporting dates.

The [news screen](../Docs/13-Forward-Trial.md) changes only the current News vote and freezes a parallel call. Evaluate its paired losses separately from the six original methods. It cannot be reconstructed from a previously stored aggregate vote. File a dated evaluation protocol before expanding the prospective sample.

## 12 · Prospective comparison of learning rates

**Question.** Does a bounded update to one log rate per company and target lower future error relative to the same expert rules and recovery share at a fixed rate? The [method and numerical example](../Docs/21-Adaptive-Learning-Rates.md) describe the implementation. The [126 historical pairs](../reports/Adaptive-Rates.md) are development results.

1. Use the planned 2027 INFY, TCS and HCLTECH quarters. Require both predictions before the outcome and at least 30 calendar days before quarter end. Require a comparable original result captured within 90 calendar days after quarter end. Record the reason for each missing or excluded pair. Do not reconstruct a missing candidate.
2. Use the frozen version, initial rates 2 for levels and 1 for direction, log step coefficient 1, step limit 0.5, rate bounds 0.25 and 4, and recovery share 0.10. Preserve the actual order in which feedback arrived. Record where the two policies still coincide during initialisation.
3. Compare variable minus fixed absolute error for each level separately. Report directional loss differences for owner margin using the discrete calls. Include the number of pairs, per-company results, rate paths and wins, ties and losses. Report simple and equal-weight controls on identical quarters. Report the revenue trend comparison separately.
4. Record abstentions, filter version, filing delay and issuer definition exceptions. Both rate policies must use identical frozen inputs. Keep the 72-hour screen and context trials separate. Do not combine rupees, crore and direction losses into one metric.
5. Show all eligible comparisons, including ties. Treat the small related sample as descriptive. Retain the primary forecast unless subsequent independent evidence warrants a change. A switch would need a new documented model version and fresh evaluation.

## 13 · Sector coverage and duration study

The [six-company comparison](../reports/Sector-Comparison.md) is a development study. The common-start run resets all weights and rates before the four matched test quarters. Report that exercise separately from the longer replay. Keep the original prospective cohort unchanged. The [mathematics and event examples](../Docs/22-Sectors-and-News-Impact.md) define the two analyses.

For a future event study, select the event types, neutral band, matching criteria and horizon before observing outcomes. Save the first publication time, source, stated amount, exact unit and delivery term. Label uncertain, duplicate and multi-party cases separately. With permission, double-review a sample to measure precision, recall and duration-extraction errors. Count withheld estimates as part of coverage.

Score an order schedule only against explicitly linked deliveries or revenue disclosures. Use a distinct test for recognised charges. Record incomplete follow-up as censored, report reversals separately from confirmed fades and test sensitivity to the threshold. Compare against sector peers and pre-event trends before attempting causal interpretation. Retain simple forecasts as controls and expand the number of issuers per group before generalising.

## 14 · Trend and seasonality

The [methods appendix](../Docs/23-Trend-and-Seasonality.md) and [development replay](../reports/Trend-and-Seasonality.md) compare the two learning policies with a new combination, simple controls and separate runs disabling one vote throughout. Cite `Sen1968`, `SciPyTheilSlopes` and `HyndmanAthanasopoulos2021` for the established methods. Keep the original prospective revenue comparison unchanged.

For the next prospective analysis, define the cohort, observation dates and lead-time requirements before evaluating new outcomes. Include only jointly frozen estimates, preserve the number of eligible forecasts without an annual change, and publish the missing or excluded counts. Separate EPS, operating revenue and owner profit. Compare paired absolute errors against both learners and the last observation. Include the existing drift control for revenue. Report per-company MAE and results with equal issuer weighting alongside pooled MAE. Continue collecting longer histories before estimating a separate seasonal effect for each quarter. The numerical margin replay cannot validate live news-based direction forecasts.

## 15 · Testing transfer to unseen companies

The [new methods note](../Docs/24-Shared-Forecasts.md) separates three comparisons. The strict cold-start test withholds the target issuer’s history except for one level. A second replay allows earlier performance feedback. A [wider research sample](../reports/Shared-Forecasts.md) tests procedure robustness and must remain separate from the reviewed data. Cite `MonteroManso2021` for background and `Fliar2026` for the additional sample.

Before evaluating new live outcomes, specify the eligible issuer list, sector source and minimum forecast lead time. Record the exact data snapshot, active experts, adjustment weights and subsequent grade. Exclude unsaved previews. Report coverage for zero, one, two to three and four or more quarters. Compare against last-value, global-only and matched existing methods. Evaluate incorrect and unknown sector classifications separately. Hold out entire companies and subsequent periods in development, and account for repeated dates and issuers when estimating uncertainty. The one-day lead in the 30 December test provides a check of the data connection only.

## 16 · Model selection and interval calibration

Use the [methods note](../Docs/25-Adaptive-Selection-and-Uncertainty.md) and [development tables](../reports/Adaptive-Selection.md). Keep the current learner, equal averaging, endpoint revenue trend and the hard leader as paired controls. Cite `FreundSchapire1997` and `Joulani2013` for online learning, `AngelopoulosBates2022` for the rank calculation and `GneitingRaftery2007` for the interval score.

For a prospective study, freeze the selector version, minimum lead time and issuer cohort before collecting outcomes. Reserve whole issuers and subsequent periods. Separate one, two to three and four or more prior reports. Register the primary error comparison and coverage target in advance. Report both pooled and issuer-balanced errors, range availability, coverage, width and interval score. Account for common reporting dates and repeated issuers. Examine duplicate model families and changes to the error window on development data only. Do not promote a selector on the basis of a single weak comparator.

## 17 · Testing feedback on the prediction range

The [calibration note](../Docs/26-Adaptive-Calibration.md) and [paired results](../reports/Adaptive-Calibration.md) document `rolling-coverage-v1`. Cite `GibbsCandes2021` for feedback on interval misses, `GneitingRaftery2007` for the interval score and `LaddhaQuarterly2026` for the separate scenario data. Use `HCLTECH202509` for the worked first-release example.

The 70-company scenario is exploratory. Only 20 additional firms met full-model requirements at least once. Collect verified, consecutive releases for a larger eligible cohort. Predefine coverage, mean width and paired interval-score difference by measure and history length. Retain the original range as reference. Compare company-balanced and pooled results. Evaluate ties in release timestamps, membership bias, near-zero earnings and revisions. Use future quarters held apart from controller development, and account for clustered release dates before making inferential claims.

## 18 · Conditioning on reported changes

The [methods note](../Docs/27-Forecast-Comparisons-and-Regimes.md) explains the display convention and `quarterly-change-v1`. The [paired results](../reports/Regime-Comparison.md) compare ordinary and conditional combinations. Cite `AiolfiTimmermann2006` on earlier conditional combinations. Keep the grouping, shrinkage and minimum history fixed during prospective testing.

Separate changes to the point forecast from changes to uncertainty. Run four configurations crossing ordinary and conditional weights with the latest-level and median-floor scales. Keep the rank rule identical across those four, with adaptive calibration as a separate control. Report each measure by issuer, change category and history length, including unchanged forecasts. Keep repeat-last, equal averaging, shared, fixed and revenue trend benchmarks. Compare absolute error, interval score, coverage and width on paired cases. Record absolute release times and cluster by issuer and reporting period before drawing conclusions.

## 19 · Unified quarterly estimate

Use the [unified methods note](../Docs/28-Unified-Forecast.md) and [matched development results](../reports/Unified-Forecast.md). Cite `BatesGranger1969` for past-error weighting, `AiolfiTimmermann2006` for conditional combinations and `GibbsCandes2021` for coverage feedback. Describe the specific version and application without claiming that forecast averaging is new.

Before prospective evaluation, lock the eligible cohort, deadlines, comparator list, handling of missing ranges and metrics for each financial target. Keep equal averaging, revenue trend, repeat-last, the ordinary blend and the recent-change trial. Report paired MAE differences and interval scores by history length and issuer. Keep one-filing simulations separate. Track coverage and width alongside the percentage of cases receiving ranges. Withhold future release blocks, account for repeated firms and common reporting dates and report uncertainty around paired differences. Evaluate the two weighting decisions, disagreement scale and adaptive rank individually. Pay particular attention to related forecasts, large issuers and the observed deterioration in revenue MAE.
