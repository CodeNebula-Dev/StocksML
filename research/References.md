# StocksML · Annotated references and data sources

[Paper plan](Paper-Plan.md) · [Quarter guide](../06-Quarters.md) · [BibTeX library on GitHub](https://github.com/CodeNebula-Dev/StocksML/blob/main/research/references.bib)

The local file `research/references.bib` contains 138 citation records. Use the keys below when writing the paper. For example, `\cite{Asarin2012,Bakhirkin2018}` points to earlier work on calculating the set of thresholds that satisfy a rule.

**First search · 28 December 2026.** This is a starting bibliography. We checked DOI metadata against Crossref for 14 records and used publisher records, abstracts, research papers and official documents for scope. A full-text review and forward citation search are still needed before claiming originality. The final column gives our intended research use.

**Start with three readings.** Read Fama and French for the business question, Bakhirkin and co-authors for the mathematical overlap, then Kundu and Banerjee for the Indian disclosure setting.

## Shared forecasts for new companies

| Key | Source | Use |
| --- | --- | --- |
| `MonteroManso2021` | [Montero-Manso and Hyndman (2021)](https://doi.org/10.1016/j.ijforecast.2021.03.004) | Background on global and local forecasts. Our evidence functions are study choices. |
| `Fliar2026` | [Fliar Research sample](https://github.com/Busineessfree/india-quarterly-results) | CC BY-NC 4.0 supplementary data. The [report](../reports/Shared-Forecasts.md) records the checksum and transformations. |
| `BajajAuto202606` | [Bajaj Auto, June 2026, page 4](https://legacy.bajajauto.com/-/media/images/bajajauto/media-kit/press-release/financial-quarterly/2026-2027/outcome-bse-q1-bal.pdf#page=4) | Quarterly consolidated changes for automobile peers. |
| `TVSMotor202609` | [TVS Motor, September 2026, page 12](https://www.tvsmotor.com/api/InvestorDownloadData?ItemId=6abcca5a-e990-4612-91de-ea71a45b8777#page=12) | Quarterly consolidated changes for automobile peers. |

For automated coverage see [TejHQ results](https://tejhq.dev/results), [schema](https://api.tejhq.dev/openapi.yaml) and [personal data terms](https://tejhq.dev/data-terms). The research reports exclude raw API responses.

## Trend and seasonality

| Key | Source | Use in the [quarterly forecast trial](../Docs/23-Trend-and-Seasonality.md) |
| --- | --- | --- |
| `Sen1968` | [Sen (1968), Estimates of the Regression Coefficient Based on Kendall’s Tau](https://www.tandfonline.com/doi/abs/10.1080/01621459.1968.10480934) | Median of pairwise slopes. The eight-quarter cap and one-step extrapolation are study choices. |
| `SciPyTheilSlopes` | [SciPy documentation for theilslopes](https://docs.scipy.org/doc/scipy-1.11.2/reference/generated/scipy.stats.theilslopes.html) | Specifies the joint intercept convention. The code uses standard-library decimal calculations. |
| `HyndmanAthanasopoulos2021` | [Forecasting principles and practice, chapter 5](https://otexts.com/fpp3/toolbox.html) | Naïve, seasonal naïve and drift controls, forecast errors and evaluation at successive forecast origins. |

## 1 · Closest algorithmic work

| Citation key | Source | How we will use it |
| --- | --- | --- |
| `Asarin2012` | [Asarin et al. (2012)](https://doi.org/10.1007/978-3-642-29860-8_12) · Parametric Identification of Temporal Properties | Computes parameter regions where a trace satisfies a temporal rule. Express the open-episode rule in their framework before judging novelty. |
| `Bakhirkin2018` | [Bakhirkin, Ferrère & Maler (2018)](https://doi.org/10.1145/3178126.3178132) · Efficient Parametric Identification for STL | Tracks the valid parameter region over time. This is the closest algorithmic reference in this first search. Compare the exact recurrence and cost for the same rule. |
| `Bombara2016` | [Bombara et al. (2016)](https://doi.org/10.1145/2883817.2883843) · A Decision Tree Approach to Data Classification Using Signal Temporal Logic | Uses temporal conditions in decision trees. Compare an explicit persistence feature with a tree learner given the same raw path. |
| `Adegboye2023` | [Adegboye, Kampouridis & Otero (2023)](https://doi.org/10.1007/s10462-022-10307-0) · Algorithmic Trading with Directional Changes | Combines multiple thresholds for directional changes in financial prices. Distinguish price reversals around extrema from gaps around a fixed accounting reference. |

## 2 · Profitability, earnings announcements and event studies

| Citation key | Source | How we will use it |
| --- | --- | --- |
| `FamaFrench2000` | [Fama & French (2000)](https://doi.org/10.1086/209638) · Forecasting Profitability and Earnings | Models mean reversion in profitability and examines nonlinear adjustment. Include simple mean reversion as a forecasting baseline and re-estimate it on training data. |
| `KunduBanerjee2021` | [Kundu & Banerjee (2021)](https://doi.org/10.1080/23322039.2021.1898112) · Predictability of Earnings and Its Impact on Stock Returns: Evidence from India | Examines 67 large-cap Indian stocks over 33 quarters. Separate pre-announcement information, release timing and later returns. Their sample differs from ours. |
| `GuptaDhusia2021` | [Gupta & Dhusia (2021)](https://doi.org/10.13164/trends.2021.37.27) · Post-Earning Announcement Drift and Value-Glamour Anomalies in NSE Listed Firms | Studies earnings announcement drift and valuation categories in NSE firms. A useful check against assuming an announcement automatically creates a tradable return. |
| `MacKinlay1997` | [MacKinlay (1997)](https://www.bu.edu/econ/files/2011/01/MacKinlay-1996-Event-Studies-in-Economics-and-Finance.pdf) · Event Studies in Economics and Finance | Defines the event, estimation window and normal return model for an event study. Identify overlapping announcements and distinguish a measured reaction from a forecast. |

## 3 · Identification, duration and evaluation

| Citation key | Source | How we will use it |
| --- | --- | --- |
| `CallawaySantAnna2021` | [Callaway & Sant’Anna (2021)](https://doi.org/10.1016/j.jeconom.2020.12.001) · Difference-in-Differences with Multiple Time Periods | Studies multiple periods and staggered treatment timing. Use only with a defined intervention, credible comparison group and explicit identification assumptions. |
| `KaplanMeier1958` | [Kaplan & Meier (1958)](https://doi.org/10.1080/01621459.1958.10501452) · Nonparametric Estimation from Incomplete Observations | Introduces estimation under incomplete follow-up. Relevant if we model duration. Define the event time and examine informative censoring before choosing an estimator. A quarterly interval can hide the exact date. |
| `GuKellyXiu2020` | [Gu, Kelly & Xiu (2020)](https://doi.org/10.1093/rfs/hhaa009) · Empirical Asset Pricing via Machine Learning | Compares ML methods in empirical asset pricing. Motivates controlled out-of-sample comparisons. Their return target differs from our primary margin target. |
| `DieboldMariano1995` | [Diebold & Mariano (1995)](https://doi.org/10.1080/07350015.1995.10524599) · Comparing Predictive Accuracy | Compares forecast loss sequences allowing dependence. Check assumptions and the evaluation unit before applying a test to overlapping dates or many firms. |

## 4 · Financial language and time leakage

| Citation key | Source | How we will use it |
| --- | --- | --- |
| `Tetlock2008` | [Tetlock, Saar-Tsechansky & Macskassy (2008)](https://doi.org/10.1111/j.1540-6261.2008.01362.x) · More Than Words: Quantifying Language to Measure Firms' Fundamentals | Links financial news language with earnings and returns. Test incremental information on matched observations after removing repeated stories. |
| `Didisheim2025` | [Didisheim, Fraschini & Somoza (2025)](https://doi.org/10.1016/j.econlet.2025.112602) · AI's Predictable Memory in Financial Analysis | Examines look-ahead bias from language-model memory. Restricting the supplied news by date alone cannot rule out memorised outcomes. Audit model provenance and compare with rules alone. |

## 5 · Methods primer and primary institutional sources

| Citation key | Source | How we will use it |
| --- | --- | --- |
| `Gertler2016` | [Gertler et al. (2016), chapter 7](https://doi.org/10.1596/978-1-4648-0779-4) | Introduces difference-in-differences and the parallel-trends requirement. Use to explain the hypothetical ₹59 cost reference and the assumptions it needs. |
| `IndiaCompaniesAct2013` | [Companies Act, 2013 · §2(41)](https://upload.indiacode.nic.in/showfile?actid=AC_CEN_22_29_00008_201318_1517807327856&filename=a2013-18.pdf&type=actfile#page=20) | Check financial year-end rules and exceptions before mapping periods. |
| `IndAS34` | [Ind AS 34 · paragraphs 20–21](https://www.mca.gov.in/Ministry/pdf/IndAS34_2020_10112020.pdf#page=11) | Distinguish interim period, year-to-date amounts and prior-year comparatives. |
| `NSECalendar2025` | [NSE circular 65587](https://nsearchives.nseindia.com/content/circulars/CMTR65587.pdf) | Check 2025 holidays including 18 April. The next-session delay in StocksML is a research assumption. |
| `NSEJanuary2026` | [NSE circular 72260](https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf) | Check the special closure on 15 January 2026 when replaying the December-quarter results. |
| `NiftyTRI` | [NSE Indices · Total Return Index](https://www.niftyindices.com/resources/index-concepts/total-return-index) | Use a consistent total-return basis for both the equity and benchmark. |
| `InfosysRelease20250417` | [Infosys release · 17 April 2025](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/ifrs-inr-press-release.pdf#page=1) | Evidence for the release date. Use the consolidated Ind AS filing below for the actual accounting inputs. |

### Annual parameter definitions and worked check

| Citation key | Source | Research use |
| --- | --- | --- |
| `IndAS33` | [Ministry of Corporate Affairs, Government of India · Ind AS 33, Earnings per Share](https://www.mca.gov.in/Ministry/pdf/IndAS33_2020_10112020.pdf) | Diluted earnings and the weighted average share count, paragraphs 30–36. |
| `ACCARatios` | [ACCA · Ratio analysis](https://www.accaglobal.com/uk/en/student/exam-support-resources/fundamentals-exams-study-resources/f2/technical-articles/ratio-analysis.html) | Match returns to capital. Our engine uses opening and closing averages. |
| `NSEPriceEarnings` | [NSE Indices · Price Earnings Ratio](https://niftyindices.com/resources/index-concepts/price-earnings-ratio) | Company-level interpretation of P/E. StocksML does not reproduce the index aggregation. |
| `NSEPriceBook` | [NSE Indices · Price to Book Value](https://www.niftyindices.com/resources/index-concepts/price-to-book-value) | Price relative to book equity. Check company-level per-share adjustments. |
| `InfosysAnnual2023` | [Infosys Limited · Consolidated financial statements for the year ended March 31, 2023](https://www.infosys.com/investors/reports-filings/quarterly-results/2022-2023/q4/documents/consolidated/consol-fy23-annual-finstatement.pdf) | FY22 and FY23 revenue for the three-year growth calculation, page 3. |
| `InfosysAnnual2025` | [Infosys Limited · Consolidated financial statements for the year ended March 31, 2025](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/consolidated/consol-fy25-annual-finstatement.pdf) | FY24 and FY25 annual inputs, ordinary shares and diluted earnings for the worked check. |

## 6 · Adaptive forecasts and earlier calendars

[The learning guide](../Docs/00-Start.md) connects these sources to code. This extension adds five methods papers, two calendar references and 24 earlier company statements. Use the papers to identify prior contributions and check which assumptions apply.

| Citation key | Source | How we will use it |
| --- | --- | --- |
| `FreundSchapire1997` | [A Decision-Theoretic Generalization of On-Line Learning and an Application to Boosting](https://doi.org/10.1006/jcss.1997.1504) | Exponential loss updates for experts. Compare the bounded learning loss with the uncapped margin errors we report. |
| `HerbsterWarmuth1998` | [Tracking the Best Expert](https://doi.org/10.1023/A:1007424614876) | Figure 1 and section 3 give the fixed-share rule. Translate between sharing to the other experts and mixing uniformly over all three. |
| `AngelopoulosBates2022` | [A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification](https://arxiv.org/abs/2107.07511) | Corrected rank and exchangeability assumptions. The [rolling trial](../Docs/25-Adaptive-Selection-and-Uncertainty.md) measures coverage empirically. |
| `GneitingRaftery2007` | [Strictly Proper Scoring Rules, Prediction, and Estimation](https://doi.org/10.1198/016214506000001437) | Section 6.2 gives the interval score and the penalty for missing the interval. |
| `AiolfiTimmermann2006` | [Persistence in forecasting performance and conditional combination strategies](https://doi.org/10.1016/j.jeconom.2005.07.015) | Prior work on persistence, grouping by model performance and shrinkage. Compare with the [trial grouped by observed change](../Docs/27-Forecast-Comparisons-and-Regimes.md). |
| `BatesGranger1969` | [The Combination of Forecasts](https://doi.org/10.1057/jors.1969.103) | Early study of weighting by past errors. Compare with the [two adaptive decisions](../Docs/28-Unified-Forecast.md) and retain simple controls. |
| `GibbsCandes2021` | [Adaptive Conformal Inference Under Distribution Shift](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html) | Section 2 motivates updating the error quantile after observing misses. [Our implementation](../Docs/26-Adaptive-Calibration.md) bounds the update and uses delayed, rolling outcomes. |
| `LaddhaQuarterly2026` | [NSE quarterly archive, revision 7b5e4ff](https://github.com/avinashladdha/nse100_quarterly_data/tree/7b5e4ff262559279dbd5bfa0c428f7556f2b35c5/data) | May 2026 roster and archived Yahoo Finance fields used in the isolated [70-company scenario](../reports/Adaptive-Calibration.md). Reporting dates are simulated. |
| `Raftery2010` | [Online Prediction Under Model Uncertainty via Dynamic Model Averaging: Application to a Cold Rolling Mill](https://doi.org/10.1198/TECH.2009.08104) | Compare probabilistic model averaging and forgetting with weights based on observed absolute errors. |
| `Joulani2013` | [Online Learning under Delayed Feedback](https://proceedings.mlr.press/v28/joulani13.html) | Formalises delayed feedback. Our per-company updates use first eligible targets. Check assumptions before comparing any regret guarantees. |
| `Gama2013` | [On Evaluating Stream Learning Algorithms](https://doi.org/10.1007/s10994-012-5320-9) | Explains prequential evaluation and weighting recent observations. Distinguish evaluation memory from the parameters that change predictions. |
| `NSECalendar2023` | [NSE circular 54757](https://archives.nseindia.com/content/circulars/CMTR54757.pdf) | Check 2023 holidays against the eligibility dates in the archive. The 14 April holiday and weekend move the INFY cutoff to 17 April. |
| `NSECalendar2024` | [NSE circular 59722](https://nsearchives.nseindia.com/content/circulars/CMTR59722.pdf) | Check 2024 holidays against the eligibility dates in the archive. Check individual amendments before using any other date. |

## 7 · Filing register for the current prototype

The [current input file](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/filings.csv) contains 31 consolidated Ind AS observations. The [original seven](https://github.com/CodeNebula-Dev/StocksML/blob/192c3d37c8f43a772c7b9cfe4a0bb2d62283207b/stocksml/filings.csv) start at March 2025. Amounts are quarterly ₹ crore. The first link in each row gives the filing page. The final link points to issuer evidence for the result release. Dates reflect a historical reconstruction reviewed on 28 December 2026. The next-session eligibility rule at 18:00 IST is a modelling assumption.

For HCLTech September 2024, check [the issuer's three-quarter comparison on page 25](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-10/hcl-tech-q2-fy25-investor-release.pdf#page=25) and [the subsequent statement on page 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2024.pdf#page=2). The owner profit is ₹4,235 crore. The archived PDF was difficult to extract consistently. For every company, the tests reconcile overlapping quarter and year-ago comparisons to the earlier entries.

| Key | Quarter and filing | Revenue | Owner profit | Eligible from | Result date |
| --- | --- | ---: | ---: | --- | --- |
| `TCS202303` | [TCS · 2023-03-31 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2022-23/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 59,162 | 11,392 | 2023-04-13 | [2023-04-12](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2022-23/q4/IND%20AS/Press%20Release%20-%20INR.pdf#page=1) |
| `INFY202303` | [INFY · 2023-03-31 · p. 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2022-2023/q4/documents/q4-and-12m-fy23-financial-results-auditorsreports.pdf#page=12) | 37,441 | 6,128 | 2023-04-17 | [2023-04-13](https://www.infosys.com/investors/reports-filings/quarterly-results/2022-2023/q4.html) |
| `HCLTECH202303` | [HCLTECH · 2023-03-31 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2023-04/FinancialResults.pdf#page=2) | 26,606 | 3,983 | 2023-04-21 | [2023-04-20](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2023-04/HCLTech_Q4_FY23_Investor_Release.pdf#page=1) |
| `HCLTECH202306` | [HCLTECH · 2023-06-30 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2023-07/Financial-Results.pdf#page=2) | 26,296 | 3,534 | 2023-07-13 | [2023-07-12](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2023-07/InvestorRelease.pdf#page=1) |
| `TCS202306` | [TCS · 2023-06-30 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 59,381 | 11,074 | 2023-07-13 | [2023-07-12](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q1/IND%20AS/Press%20Release%20-%20INR.pdf#page=1) |
| `INFY202306` | [INFY · 2023-06-30 · p. 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q1/documents/q1-fy24-financial-results-auditorsreports.pdf#page=12) | 37,933 | 5,945 | 2023-07-21 | [2023-07-20](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q1.html) |
| `TCS202309` | [TCS · 2023-09-30 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 59,692 | 11,342 | 2023-10-12 | [2023-10-11](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q2/IND%20AS/Press%20Release%20-%20INR.pdf#page=1) |
| `HCLTECH202309` | [HCLTECH · 2023-09-30 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2023-10/FinancialResults.pdf#page=2) | 26,672 | 3,832 | 2023-10-13 | [2023-10-12](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2023-10/HCLTech_Q2_FY24_Investor_Release.pdf#page=1) |
| `INFY202309` | [INFY · 2023-09-30 · p. 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q2/documents/q2-and-h1-fy24-financial-results-auditorsreports.pdf#page=12) | 38,994 | 6,212 | 2023-10-13 | [2023-10-12](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q2.html) |
| `INFY202312` | [INFY · 2023-12-31 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q3/documents/q3-and-9m-fy24-financial-results-auditorsreports.pdf#page=13) | 38,821 | 6,106 | 2024-01-12 | [2024-01-11](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q3.html) |
| `TCS202312` | [TCS · 2023-12-31 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 60,583 | 11,058 | 2024-01-12 | [2024-01-11](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q3/IND%20AS/Press%20Release%20-%20INR.pdf#page=1) |
| `HCLTECH202312` | [HCLTECH · 2023-12-31 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-01/FinancialResults.pdf#page=2) | 28,446 | 4,350 | 2024-01-15 | [2024-01-12](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-01/HCLTech_Q3_FY24_Investor_Release.pdf#page=1) |
| `TCS202403` | [TCS · 2024-03-31 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 61,237 | 12,434 | 2024-04-15 | [2024-04-12](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q4/IND%20AS/Press%20Release%20-%20INR.pdf#page=1) |
| `INFY202403` | [INFY · 2024-03-31 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q4/documents/q4-and-12m-fy24-financial-results-auditorsreports.pdf#page=13) | 37,923 | 7,969 | 2024-04-19 | [2024-04-18](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q4.html) |
| `HCLTECH202403` | [HCLTECH · 2024-03-31 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2024.pdf#page=2) | 28,499 | 3,986 | 2024-04-29 | [2024-04-26](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-04/HCLTech_Q4_FY24_Investor_Release.pdf#page=1) |
| `TCS202406` | [TCS · 2024-06-30 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 62,613 | 12,040 | 2024-07-12 | [2024-07-11](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q1/IND%20AS/Press%20Release%20-%20INR.pdf#page=1) |
| `HCLTECH202406` | [HCLTECH · 2024-06-30 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-07/Audited-Financial-Results-for-the-quarter-ended-June-30-2024.pdf#page=2) | 28,057 | 4,257 | 2024-07-15 | [2024-07-12](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-07/HCLTech-Q1-FY25-Investor-Release.pdf#page=1) |
| `INFY202406` | [INFY · 2024-06-30 · p. 11](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1/documents/q1-fy25-financial-results-auditorsreports.pdf#page=11) | 39,315 | 6,368 | 2024-07-19 | [2024-07-18](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1.html) |
| `TCS202409` | [TCS · 2024-09-30 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 64,259 | 11,909 | 2024-10-11 | [2024-10-10](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q2/IND%20AS/Press%20Release%20-%20INR.pdf#page=1) |
| `HCLTECH202409` | [HCLTECH · 2024-09-30 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-10/audited-financial-results-for-the-quarter-ended-september-30-2024.pdf#page=2) | 28,862 | 4,235 | 2024-10-15 | [2024-10-14](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-10/hcl-tech-q2-fy25-investor-release.pdf#page=25) |
| `INFY202409` | [INFY · 2024-09-30 · p. 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q2/documents/q2-and-h1-fy25-financial-results-auditorsreports.pdf#page=12) | 40,986 | 6,506 | 2024-10-18 | [2024-10-17](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q2.html) |
| `TCS202412` | [TCS · 2024-12-31 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 63,973 | 12,380 | 2025-01-10 | [2025-01-09](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q3/IND%20AS/Press%20Release%20-%20INR.pdf#page=1) |
| `HCLTECH202412` | [HCLTECH · 2024-12-31 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2024.pdf#page=2) | 29,890 | 4,591 | 2025-01-14 | [2025-01-13](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-01/HCL_Tech_Q3_FY25_Investor_Release_1.pdf#page=1) |
| `INFY202412` | [INFY · 2024-12-31 · p. 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q3/documents/q3-and-9m-fy25-financial-results-auditorsreports.pdf#page=12) | 41,764 | 6,806 | 2025-01-17 | [2025-01-16](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q3.html) |
| `TCS202503` | [TCS · 2025-03-31 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 64,479 | 12,224 | 2025-04-11 | [2025-04-10](https://www.tcs.com/content/dam/tcs/pdf/discover-tcs/investor-relations/corporate-actions/2024-25/financial-results-quarter-ended-mar-31-2025.pdf#page=1) |
| `INFY202503` | [INFY · 2025-03-31 · p. 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12) | 40,925 | 7,033 | 2025-04-21 | [2025-04-17](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4.html) |
| `HCLTECH202503` | [HCLTECH · 2025-03-31 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2025.pdf#page=2) | 30,246 | 4,307 | 2025-04-23 | [2025-04-22](https://www.hcltech.com/en-us/press-releases/hcltech-delivers-another-year-industry-leading-growth) |
| `INFY202506` | [INFY · 2025-06-30 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q1/documents/q1-fy26-financial-results-auditorsreports.pdf#page=13) | 42,279 | 6,921 | 2025-07-24 | [2025-07-23](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q1.html) |
| `INFY202509` | [INFY · 2025-09-30 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q2/documents/q2-and-h1-fy26-financial-results-auditorsreports.pdf#page=13) | 44,490 | 7,364 | 2025-10-17 | [2025-10-16](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q2.html) |
| `INFY202512` | [INFY · 2025-12-31 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q3/documents/q3-and-9m-fy26-financial-results-auditorsreports.pdf#page=13) | 45,479 | 6,654 | 2026-01-16 | [2026-01-14](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q3.html) |
| `INFY202603` | [INFY · 2026-03-31 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q4/documents/q4-and-12m-fy26-financial-results-auditorsreports.pdf#page=13) | 46,402 | 8,501 | 2026-04-24 | [2026-04-23](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q4.html) |

For each new filing, retain its version, publication time with timezone, availability rule, original units, consolidation basis, source page and retrieval date. Preserve corrections separately. The current sample lacks a full archive of timestamped versions. Do not infer a historical publication minute from the PDF name.

### FY26 extension · eight additional releases

The [supplemental CSV](https://github.com/CodeNebula-Dev/StocksML/blob/main/research/filings-fy26.csv) extends TCS and HCLTECH to March 2026 for the [matched comparison](../reports/Validation-FY26.md). Figures are consolidated quarterly amounts in ₹ crore. We checked the statements on 29 December 2026. Each row links to the financial table and the TCS board approval note or HCLTech's dated exchange letter. Those dates serve as release proxies. The next NSE trading day at 18:00 IST is our assumed eligibility time. No first-capture archive is available. The September HCLTech statement, for instance, has an October letter inside a November URL.

| Key | Quarter and filing | Revenue | Owner profit | Eligible from | Document date |
| --- | --- | ---: | ---: | --- | --- |
| `TCS202506` | [TCS · 2025-06-30 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 63,437 | 12,760 | 2025-07-11 | [2025-07-10](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=3) |
| `HCLTECH202506` | [HCLTECH · 2025-06-30 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-07/audited-financial-results-for-the-quarter-ended-June-30-2025.pdf#page=2) | 30,349 | 3,843 | 2025-07-15 | [2025-07-14](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-07/audited-financial-results-for-the-quarter-ended-June-30-2025.pdf#page=1) |
| `TCS202509` | [TCS · 2025-09-30 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 65,799 | 12,075 | 2025-10-10 | [2025-10-09](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=4) |
| `HCLTECH202509` | [HCLTECH · 2025-09-30 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-11/Audited-Financial-Results-for-the-quarter-ended-September-30-2025%20%281%29.pdf#page=2) | 31,942 | 4,235 | 2025-10-14 | [2025-10-13](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-11/Audited-Financial-Results-for-the-quarter-ended-September-30-2025%20%281%29.pdf#page=1) |
| `TCS202512` | [TCS · 2025-12-31 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 67,087 | 10,657 | 2026-01-13 | [2026-01-12](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=3) |
| `HCLTECH202512` | [HCLTECH · 2025-12-31 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2025.pdf#page=2) | 33,872 | 4,076 | 2026-01-13 | [2026-01-12](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2025.pdf#page=1) |
| `TCS202603` | [TCS · 2026-03-31 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 70,698 | 13,718 | 2026-04-10 | [2026-04-09](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=4) |
| `HCLTECH202603` | [HCLTECH · 2026-03-31 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-04/audited-financial-results-for-the-quarter-ended-march-31-2026.pdf#page=2) | 33,981 | 4,488 | 2026-04-22 | [2026-04-21](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-04/audited-financial-results-for-the-quarter-ended-march-31-2026.pdf#page=1) |

**Calendar.** Use `NSECalendar2025`, the [2026 holiday circular](https://nsearchives.nseindia.com/content/circulars/CMTR71775.pdf) (`NSECalendar2026`) and `NSEJanuary2026` for the release dates in this experiment. The calendar check applies to these rows only. The online provider still uses a weekday approximation.

## 8 · News matching, Softmax, abstaining experts and volatility

| Citation key | Primary source | Why it matters |
| --- | --- | --- |
| `Broder1997` | [Broder · On the resemblance and containment of documents](https://doi.org/10.1109/SEQUEN.1997.666900) | Set overlap for identifying similar documents. We compare exact token sets in short headlines. The 48-hour window, number check and similarity threshold are our experimental choices. |
| `Blanchard2019` | [Blanchard, Higham & Higham · Accurate computation of the log-sum-exp and softmax functions](https://arxiv.org/abs/1909.03469) | Numerical stability and shifting for the lab. The production update uses bounded losses and direct multiplication. |
| `FreundSpecialists1997` | [Freund et al. · Using and combining predictors that specialize](https://doi.org/10.1145/258533.258616) | Background on experts that abstain. Our [forward experiment](../Docs/10-Automated-Feedback-and-Outcomes.md) preserves their mass during the evidence update and applies uniform sharing afterwards. |
| `Guo2017` | [Guo et al. · On calibration of modern neural networks](https://proceedings.mlr.press/v70/guo17a.html) | Distinguish normalisation from calibration. A future classifier needs out-of-sample checks. Current expert weights quantify influence. |
| `Bollerslev1986` | [Bollerslev · Generalized autoregressive conditional heteroskedasticity](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf#page=3) | Section 2 defines GARCH. [Lesson 12](../Docs/12-Dynamic-Weights-and-GARCH.md) separates conditional variance from influence learned using relative prediction errors. |
| `Gaillard2014` | [Gaillard, Stoltz and van Erven · A second-order bound with excess losses](https://proceedings.mlr.press/v35/gaillard14.html) | Published work on multiple learning rates and expert-specific errors. Compare with our separate fixed-rate copies. |
| `Koolen2015` | [Koolen and van Erven · Second-order Quantile Methods for Experts and Combinatorial Games](https://proceedings.mlr.press/v40/Koolen15a.html) | Squint uses priors over experts and learning rates. Our [rate experiment](../reports/Learning-Rates.md) instead applies the existing sharing update at two levels. No guarantees from Squint are assumed. |

The [review protocol](../Docs/08-Automated-Data-and-News.md) links the current provider interfaces, permissions and limitations. They are operational references. The historical study sample remains the filing register in section 7.

## 9 · Before drafting the literature review

1. **Search the closest mathematical work.** Repeat searches for “parametric signal temporal logic validity domains”, “recursive threshold monitoring”, “run rules consecutive observations”, “hysteresis”, “multiple threshold directional changes” and “early classification of time series”. Follow references and citing papers from Asarin, Bakhirkin and Bombara.
2. **Search the application.** Use “quarterly profitability persistence”, “Indian earnings announcement drift”, “earnings revisions point in time”, “forecast comparison panel dependence” and “financial LLM look-ahead bias”. Check studies showing weak effects as carefully as positive ones.
3. **Record the comparison.** For each paper log its data universe, target, threshold rule, treatment of reversal and missingness, update time and space, validation dates, competing baselines, limitations and exact pages. Mark whether the abstract, methods and results have each been read.
4. **Resolve the novelty question.** If another method yields the same interval and update cost, cite it directly. Test whether the accounting application improves results or understanding. Keep a record of negative findings.
5. **Maintain the library.** Deduplicate by DOI and version, add the BibTeX entry and record the exact claim it supports here. Keep the fictional examples separate from the empirical sample. Retain permitted references to licensed data and avoid committing restricted source material.

## 10 · Bank measures

The [bank example](../Docs/17-Banking-and-Forecasts.md) uses these sources for definitions only. The older circulars document concepts and calculation conventions. Check the applicable edition before making any compliance claim.

| Key | Reserve Bank of India source | Use in StocksML |
| --- | --- | --- |
| `RBIDisclosures2025` | [Commercial bank disclosures, business ratios](https://rbi.org.in/SCRIPTs/BS_ViewMasDirections.aspx?id=13143) | NIM uses average earning assets. Explains why two asset balances yield a proxy for ROA. |
| `RBICapitalGlossary` | [Glossary, CRAR](https://www.rbi.org.in/scripts/Glossary.aspx) | Capital and risk-weighted assets. |
| `RBINPA2014` | [Income recognition and asset classification, Annex 1](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/74MIR010714FL.pdf#page=85) | Different denominators and deductions for gross and net NPA ratios. |
| `RBICoverage2010` | [Provisioning, section 5.10 and Annex 3](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/74MCIR010710_F.pdf#page=33) | Simple provision coverage and handling of write-offs. |

## 11 · Quarterly diluted earnings per share

The [EPS register and historical comparison](../reports/EPS-Infosys.md) reuse the 13 consolidated Infosys results from March 2023 through March 2026. Read the three-month diluted EPS column of the consolidated statement in rupees. The final two observations come from the following reports. [Infosys shareholder FAQ](https://www.infosys.com/investors/shareholder-services/faqs.html) supplies the equity ISIN.

- `INFY202606` · [Infosys 2026-06-30, PDF page 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q1/documents/q1-fy27-financial-results-auditorsreports.pdf#page=12) · ₹19.17 diluted EPS.
- `INFY202609` · [Infosys 2026-09-30, PDF page 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q2/documents/q2-and-h1-fy27-financial-results-auditorsreports.pdf#page=12) · ₹19.30 diluted EPS.

## 12 · Matched EPS, revenue and owner profit study

The [three-company replay](../reports/Quarterly-Comparison.md) uses the consolidated quarterly results listed earlier for INFY, TCS and HCLTECH through March 2026, the two Infosys reports in section 11 and the TCS and HCLTech reports below. Read the three-month column for revenue from operations, profit attributable to owners of the parent, and diluted EPS. TCS reports a combined basic and diluted figure. The four most recent RELIANCE results support the [initial forecast example](../Docs/19-Quarterly-Forecasts.md). The extension below adds four earlier disclosures.

The equity identifiers can be checked against [TCS investor FAQs](https://www.tcs.com/investor-relations/investor-faqs), [HCLTech investor FAQs](https://www.hcltech.com/en-us/investor-relations/investor-faq?page=1) and the [Reliance annual report](https://www.ril.com/reports/RIL-Integrated-Annual-Report-2025-26.pdf#page=32). The optional online adapter uses [TejHQ results definitions](https://tejhq.dev/results). The study runs entirely from the issuer filings.

| Citation key | Consolidated amounts | Diluted EPS |
| --- | --- | --- |
| `TCS202606` | [TCS · 2026-06-30 · PDF p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | [₹36.90 · PDF p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) |
| `TCS202609` | [TCS · 2026-09-30 · PDF p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | [₹38.37 · PDF p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) |
| `HCLTECH202606` | [HCLTECH · 2026-06-30 · PDF p. 2](https://www.hcltech.com/sites/default/files/documents/investor-reports/Un-audited-Financial-Results-for-the-quarter-ended-June-30-2026.pdf#page=2) | [₹17.06 · PDF p. 2](https://www.hcltech.com/sites/default/files/documents/investor-reports/Un-audited-Financial-Results-for-the-quarter-ended-June-30-2026.pdf#page=2) |
| `HCLTECH202609` | [HCLTECH · 2026-09-30 · PDF p. 2](https://www.hcltech.com/sites/default/files/documents/investor-reports/FinancialResults_4.pdf#page=2) | [₹18.93 · PDF p. 2](https://www.hcltech.com/sites/default/files/documents/investor-reports/FinancialResults_4.pdf#page=2) |
| `RELIANCE202512` | [RELIANCE · 2025-12-31 · PDF p. 11](https://www.ril.com/sites/default/files/2026-01/SE_IFF_December_2025.pdf#page=11) | [₹13.78 · PDF p. 12](https://www.ril.com/sites/default/files/2026-01/SE_IFF_December_2025.pdf#page=12) |
| `RELIANCE202603` | [RELIANCE · 2026-03-31 · PDF p. 14](https://www.ril.com/sites/default/files/2026-04/SE_25042026_IFF.pdf#page=14) | [₹12.54 · PDF p. 15](https://www.ril.com/sites/default/files/2026-04/SE_25042026_IFF.pdf#page=15) |
| `RELIANCE202606` | [RELIANCE · 2026-06-30 · PDF p. 10](https://www.ril.com/sites/default/files/2026-07/SE_IFF.pdf#page=10) | [₹15.48 · PDF p. 11](https://www.ril.com/sites/default/files/2026-07/SE_IFF.pdf#page=11) |
| `RELIANCE202609` | [RELIANCE · 2026-09-30 · PDF p. 10](https://www.ril.com/sites/default/files/2026-11/SE_IFF.pdf#page=10) | [₹18.88 · PDF p. 11](https://www.ril.com/sites/default/files/2026-11/SE_IFF.pdf#page=11) |

## Rate adaptation and issuer reconciliation

- `Baydin2018` · [Baydin, Cornish, Martinez Rubio, Schmidt and Wood, Online Learning Rate Adaptation with Hypergradient Descent, ICLR 2018](https://arxiv.org/abs/1703.04782). Prior work on differentiating a loss through a preceding update. The [StocksML derivation](../Docs/21-Adaptive-Learning-Rates.md) applies this idea to bounded exponential weighting. Its empirical performance must be tested independently.
- `MM202609` · [Mahindra & Mahindra, consolidated results for 30 September 2026, PDF page 2](https://www.mahindra.com/sites/default/files/2026-11/2.%20Outcome%20of%20Board%20Meeting%20-%205th%20November%202026.pdf#page=2). The separate investment income line explains the [operating revenue check](../Docs/20-Live-Results-and-Trend.md). This filing is outside the three-company historical comparison.

## 13 · Sector extension and event examples

The [sector comparison](../reports/Sector-Comparison.md) contains all inputs with page links, dates and the paired results. The 27 new periods come from the [Sun Pharma quarterly archive](https://sunpharma.com/quarterly-financials-transcripts-and-earnings-call-recordings/), [Tata Consumer consolidated statements](https://www.tataconsumer.com/investors/investor-relations/results-and-presentation/consolidated-results) and [Reliance financial reporting](https://www.ril.com/investors/financial-reporting).

The new identifiers are [SUNPHARMA · INE044A01036](https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_207587_30102026193426_iXBRL_WEB.html) and [TATACONSUM · INE192A01025](https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_204391_26102026184816_iXBRL_WEB.html). Sun Pharma reports in millions. Its September 2026 document uses FY26 in the filename. The dated financial columns on the first page identify the reporting period.

| Key | Consolidated statement | Diluted EPS |
| --- | --- | ---: |
| `RELIANCE202412` | [RELIANCE · 2024-12-31 · p. 10](https://www.ril.com/sites/default/files/2025-01/SE_Integrated_Filing_Financial.pdf#page=10) | [₹13.70 · p. 11](https://www.ril.com/sites/default/files/2025-01/SE_Integrated_Filing_Financial.pdf#page=11) |
| `RELIANCE202503` | [RELIANCE · 2025-03-31 · p. 14](https://www.ril.com/sites/default/files/2025-04/SE_Integrated%20Financials_0.pdf#page=14) | [₹14.34 · p. 15](https://www.ril.com/sites/default/files/2025-04/SE_Integrated%20Financials_0.pdf#page=15) |
| `RELIANCE202506` | [RELIANCE · 2025-06-30 · p. 11](https://www.ril.com/sites/default/files/2025-07/SE_IFF.pdf#page=11) | [₹19.95 · p. 12](https://www.ril.com/sites/default/files/2025-07/SE_IFF.pdf#page=12) |
| `RELIANCE202509` | [RELIANCE · 2025-09-30 · p. 11](https://www.ril.com/sites/default/files/2025-10/SE_Integrated_Filing.pdf#page=11) | [₹13.42 · p. 12](https://www.ril.com/sites/default/files/2025-10/SE_Integrated_Filing.pdf#page=12) |
| `SUNPHARMA202303` | [SUNPHARMA · 2023-03-31 · p. 1](https://sunpharma.com/wp-content/uploads/2023/05/Q4FY23-Financial-Result-1.pdf#page=1) | [₹8.3 · p. 1](https://sunpharma.com/wp-content/uploads/2023/05/Q4FY23-Financial-Result-1.pdf#page=1) |
| `SUNPHARMA202306` | [SUNPHARMA · 2023-06-30 · p. 1](https://sunpharma.com/wp-content/uploads/2023/08/SPIL-Q1-FY24-Financial-Results.pdf#page=1) | [₹8.4 · p. 1](https://sunpharma.com/wp-content/uploads/2023/08/SPIL-Q1-FY24-Financial-Results.pdf#page=1) |
| `SUNPHARMA202309` | [SUNPHARMA · 2023-09-30 · p. 1](https://sunpharma.com/wp-content/uploads/2023/11/SPIL-Q2FY24-Financial-Results.pdf#page=1) | [₹9.9 · p. 1](https://sunpharma.com/wp-content/uploads/2023/11/SPIL-Q2FY24-Financial-Results.pdf#page=1) |
| `SUNPHARMA202312` | [SUNPHARMA · 2023-12-31 · p. 1](https://sunpharma.com/wp-content/uploads/2024/01/SPIL-Q3FY24-Financial-Results.pdf#page=1) | [₹10.5 · p. 1](https://sunpharma.com/wp-content/uploads/2024/01/SPIL-Q3FY24-Financial-Results.pdf#page=1) |
| `SUNPHARMA202403` | [SUNPHARMA · 2024-03-31 · p. 1](https://sunpharma.com/wp-content/uploads/2024/05/SPIL-Q4FY24-Financial-Results.pdf#page=1) | [₹11.1 · p. 1](https://sunpharma.com/wp-content/uploads/2024/05/SPIL-Q4FY24-Financial-Results.pdf#page=1) |
| `SUNPHARMA202406` | [SUNPHARMA · 2024-06-30 · p. 1](https://sunpharma.com/wp-content/uploads/2024/08/SPIL-Q1FY25-Financial-Results.pdf#page=1) | [₹11.8 · p. 1](https://sunpharma.com/wp-content/uploads/2024/08/SPIL-Q1FY25-Financial-Results.pdf#page=1) |
| `SUNPHARMA202409` | [SUNPHARMA · 2024-09-30 · p. 1](https://sunpharma.com/wp-content/uploads/2024/10/SPIL-Q2FY25-Financial-Results.pdf#page=1) | [₹12.7 · p. 1](https://sunpharma.com/wp-content/uploads/2024/10/SPIL-Q2FY25-Financial-Results.pdf#page=1) |
| `SUNPHARMA202412` | [SUNPHARMA · 2024-12-31 · p. 1](https://sunpharma.com/wp-content/uploads/2025/01/SPIL-Q3FY25-Financial-Results.pdf#page=1) | [₹12.1 · p. 1](https://sunpharma.com/wp-content/uploads/2025/01/SPIL-Q3FY25-Financial-Results.pdf#page=1) |
| `SUNPHARMA202503` | [SUNPHARMA · 2025-03-31 · p. 1](https://sunpharma.com/wp-content/uploads/2025/05/SPIL-Q4FY25-Financial-Results.pdf#page=1) | [₹9.0 · p. 1](https://sunpharma.com/wp-content/uploads/2025/05/SPIL-Q4FY25-Financial-Results.pdf#page=1) |
| `SUNPHARMA202506` | [SUNPHARMA · 2025-06-30 · p. 1](https://sunpharma.com/wp-content/uploads/2025/07/SPIL-Q1FY26-Financial-Results.pdf#page=1) | [₹9.5 · p. 1](https://sunpharma.com/wp-content/uploads/2025/07/SPIL-Q1FY26-Financial-Results.pdf#page=1) |
| `SUNPHARMA202509` | [SUNPHARMA · 2025-09-30 · p. 1](https://sunpharma.com/wp-content/uploads/2025/11/SPIL-Q2FY26-Financial-Results.pdf#page=1) | [₹13.0 · p. 1](https://sunpharma.com/wp-content/uploads/2025/11/SPIL-Q2FY26-Financial-Results.pdf#page=1) |
| `SUNPHARMA202512` | [SUNPHARMA · 2025-12-31 · p. 1](https://sunpharma.com/wp-content/uploads/2026/01/SPIL-Q3FY26-Financial-Results.pdf#page=1) | [₹14.0 · p. 1](https://sunpharma.com/wp-content/uploads/2026/01/SPIL-Q3FY26-Financial-Results.pdf#page=1) |
| `SUNPHARMA202603` | [SUNPHARMA · 2026-03-31 · p. 1](https://sunpharma.com/wp-content/uploads/2026/05/SPIL-Q4FY26-Financial-Results.pdf#page=1) | [₹11.3 · p. 1](https://sunpharma.com/wp-content/uploads/2026/05/SPIL-Q4FY26-Financial-Results.pdf#page=1) |
| `SUNPHARMA202606` | [SUNPHARMA · 2026-06-30 · p. 1](https://sunpharma.com/wp-content/uploads/2026/07/Q1FY27-SPIL-Financial-Results.pdf#page=1) | [₹12.1 · p. 1](https://sunpharma.com/wp-content/uploads/2026/07/Q1FY27-SPIL-Financial-Results.pdf#page=1) |
| `SUNPHARMA202609` | [SUNPHARMA · 2026-09-30 · p. 1](https://sunpharma.com/wp-content/uploads/2026/10/SPIL-Q2FY26-Financial-Results.pdf#page=1) | [₹8.3 · p. 1](https://sunpharma.com/wp-content/uploads/2026/10/SPIL-Q2FY26-Financial-Results.pdf#page=1) |
| `TATACONSUM202412` | [TATACONSUM · 2024-12-31 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2025-01/Consolidated_Results_dec%202024_signed.pdf#page=5) | [₹2.82 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2025-01/Consolidated_Results_dec%202024_signed.pdf#page=5) |
| `TATACONSUM202503` | [TATACONSUM · 2025-03-31 · p. 8](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2025-04/Consolidated_Results_March2025.pdf#page=8) | [₹3.49 · p. 8](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2025-04/Consolidated_Results_March2025.pdf#page=8) |
| `TATACONSUM202506` | [TATACONSUM · 2025-06-30 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2025-07/Group_Sebi_Results_June%2725.pdf#page=5) | [₹3.37 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2025-07/Group_Sebi_Results_June%2725.pdf#page=5) |
| `TATACONSUM202509` | [TATACONSUM · 2025-09-30 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2025-11/Q2_FY26_Group_Sebi_Results.pdf#page=5) | [₹4.09 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2025-11/Q2_FY26_Group_Sebi_Results.pdf#page=5) |
| `TATACONSUM202512` | [TATACONSUM · 2025-12-31 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-01/Consolidated_Sebi_Results_Q3_FY26.pdf#page=5) | [₹3.88 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-01/Consolidated_Sebi_Results_Q3_FY26.pdf#page=5) |
| `TATACONSUM202603` | [TATACONSUM · 2026-03-31 · p. 7](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-05/Consolidated_Results.pdf#page=7) | [₹4.24 · p. 7](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-05/Consolidated_Results.pdf#page=7) |
| `TATACONSUM202606` | [TATACONSUM · 2026-06-30 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-07/Group%20Sebi%20Results_June%2726_F.pdf#page=5) | [₹4.31 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-07/Group%20Sebi%20Results_June%2726_F.pdf#page=5) |
| `TATACONSUM202609` | [TATACONSUM · 2026-09-30 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-10/Sebi%20Results_Sep2026_q2.pdf#page=5) | [₹4.74 · p. 5](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-10/Sebi%20Results_Sep2026_q2.pdf#page=5) |

**Reviewed event sources.** The [event register](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/events.csv) links to the exact supporting pages. Use `INFY202512` p. 14 for the labour code adjustment, `RelianceQ1FY26Gain` p. 7 for the sale gain, `SUNPHARMA202506` p. 2 for the development charge and tax credit and `TATACONSUM202512` p. 6 for the labour expense. These items are gross amounts. The comparison uses owner margins after tax. The [methods note](../Docs/22-Sectors-and-News-Impact.md) explains why the two must remain distinct.
