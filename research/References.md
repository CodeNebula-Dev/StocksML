# StocksML · Annotated references and data sources

[Paper plan](Paper-Plan.md) · [Quarter guide](../06-Quarters.md) · [BibTeX library on GitHub](https://github.com/CodeNebula-Dev/StocksML/blob/main/research/references.bib)

The local file `research/references.bib` contains 28 citation records. Use the keys below when writing the paper. For example, `\cite{Asarin2012,Bakhirkin2018}` points to earlier work on calculating the set of thresholds that satisfy a rule.

**First search · 28 December 2026.** This is a starting bibliography. We checked DOI metadata against Crossref for 14 records and used publisher records, abstracts, research papers and official documents for scope. A full-text review and forward citation search are still needed before claiming originality. The final column gives our intended research use.

**Start with three readings.** Read Fama and French for the business question, Bakhirkin and co-authors for the mathematical overlap, then Kundu and Banerjee for the Indian disclosure setting.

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

## 6 · Filing register for the current prototype

The [pinned input file](https://github.com/CodeNebula-Dev/StocksML/blob/192c3d37c8f43a772c7b9cfe4a0bb2d62283207b/stocksml/filings.csv) contains seven consolidated Ind AS observations. Values below are quarterly amounts in ₹ crore. Use the quarter column even when the statement also contains annual or half-year figures. Eligible dates are the model’s assumed first usable dates at 18:00 IST. An exchange timestamp would require separate evidence.

| Key | Quarter | Filing and PDF page | Revenue | Owner profit | Eligible from |
| --- | --- | --- | ---: | ---: | --- |
| `TCS202503` | Q4 FY25 | [TCS · 2025-03-31 · p. 1](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 64,479 | 12,224 | 2025-04-11 |
| `INFY202503` | Q4 FY25 | [INFY · 2025-03-31 · p. 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12) | 40,925 | 7,033 | 2025-04-21 |
| `HCLTECH202503` | Q4 FY25 | [HCLTECH · 2025-03-31 · p. 2](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2025.pdf#page=2) | 30,246 | 4,307 | 2025-04-23 |
| `INFY202506` | Q1 FY26 | [INFY · 2025-06-30 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q1/documents/q1-fy26-financial-results-auditorsreports.pdf#page=13) | 42,279 | 6,921 | 2025-07-24 |
| `INFY202509` | Q2 FY26 | [INFY · 2025-09-30 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q2/documents/q2-and-h1-fy26-financial-results-auditorsreports.pdf#page=13) | 44,490 | 7,364 | 2025-10-17 |
| `INFY202512` | Q3 FY26 | [INFY · 2025-12-31 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q3/documents/q3-and-9m-fy26-financial-results-auditorsreports.pdf#page=13) | 45,479 | 6,654 | 2026-01-16 |
| `INFY202603` | Q4 FY26 | [INFY · 2026-03-31 · p. 13](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q4/documents/q4-and-12m-fy26-financial-results-auditorsreports.pdf#page=13) | 46,402 | 8,501 | 2026-04-24 |

For each new filing, retain its version, publication time with timezone, availability rule, original units, consolidation basis, source page and retrieval date. Preserve corrections separately. The current sample lacks a full archive of timestamped versions. Do not infer a historical publication minute from the PDF name.

## 7 · Before drafting the literature review

1. **Search the closest mathematical work.** Repeat searches for “parametric signal temporal logic validity domains”, “recursive threshold monitoring”, “run rules consecutive observations”, “hysteresis”, “multiple threshold directional changes” and “early classification of time series”. Follow references and citing papers from Asarin, Bakhirkin and Bombara.
2. **Search the application.** Use “quarterly profitability persistence”, “Indian earnings announcement drift”, “earnings revisions point in time”, “forecast comparison panel dependence” and “financial LLM look-ahead bias”. Check studies showing weak effects as carefully as positive ones.
3. **Record the comparison.** For each paper log its data universe, target, threshold rule, treatment of reversal and missingness, update time and space, validation dates, competing baselines, limitations and exact pages. Mark whether the abstract, methods and results have each been read.
4. **Resolve the novelty question.** If another method yields the same interval and update cost, cite it directly. Test whether the accounting application improves results or understanding. Keep a record of negative findings.
5. **Maintain the library.** Deduplicate by DOI and version, add the BibTeX entry and record the exact claim it supports here. Keep the fictional examples separate from the empirical sample. Retain permitted references to licensed data and avoid committing restricted source material.
