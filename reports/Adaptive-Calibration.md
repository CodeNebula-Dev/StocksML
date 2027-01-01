# Adaptive range calibration · matched results

[Mathematics and examples](../Docs/26-Adaptive-Calibration.md) · [Original forecasts](Adaptive-Selection.md)

All ranges target 80% coverage. Original and adaptive use the identical blend estimate. The adaptive rule changes only the residual rank. Lower interval scores reward smaller widths and penalise misses by ten times their distance outside the range. Counts refer to company-quarters. They are correlated across measures and companies.

Run `python3 -m stocksml.calibration_study` for the reviewed study offline.

## Reviewed first releases

Each experiment starts empty. Errors, widths and scores use the units in the headings. The earlier selection report includes all point forecasts. Here even point errors are restricted to matched range dates. The margin test is numerical and historical only.

### Diluted EPS · ₹ per share · full history

52 point predictions across 6 firms. 40 matched ranges across 6 firms. The adaptive rank changed for 7 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 1.6475 | 29 / 40 | 72.5% | 4.7221 | 9.4800 |
| Fixed rate | 1.5863 | 32 / 40 | 80.0% | 5.2770 | 8.1707 |
| Variable rate | 1.5864 | 32 / 40 | 80.0% | 5.2734 | 8.1742 |
| Trend and seasonality | 1.5977 | 31 / 40 | 77.5% | 5.0603 | 8.9260 |
| Shared | 1.6473 | 30 / 40 | 75.0% | 5.0635 | 9.5363 |
| Equal | 1.5223 | 31 / 40 | 77.5% | 4.4959 | 8.2476 |
| Leader | 1.7950 | 29 / 40 | 72.5% | 4.3331 | 9.8769 |
| Blend · original | 1.5397 | 30 / 40 | 75.0% | 4.3538 | 8.2306 |
| Blend · adaptive | 1.5397 | 30 / 40 | 75.0% | 4.3455 | 8.2139 |

### Revenue from operations · ₹ crore · full history

52 point predictions across 6 firms. 40 matched ranges across 6 firms. The adaptive rank changed for 17 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 2,731.6192 | 26 / 40 | 65.0% | 6,011.4037 | 11,372.9044 |
| Fixed rate | 4,901.8974 | 23 / 40 | 57.5% | 7,749.1925 | 22,549.1249 |
| Variable rate | 4,901.4436 | 23 / 40 | 57.5% | 7,748.8467 | 22,547.8523 |
| Trend and seasonality | 2,655.7950 | 28 / 40 | 70.0% | 4,346.6351 | 13,883.6515 |
| Shared | 2,008.0498 | 30 / 40 | 75.0% | 5,207.7763 | 9,113.9826 |
| Revenue trend | 1,759.3305 | 33 / 40 | 82.5% | 5,793.7039 | 10,445.1889 |
| Equal | 3,033.9268 | 26 / 40 | 65.0% | 5,589.2700 | 13,677.0859 |
| Leader | 2,367.0989 | 28 / 40 | 70.0% | 4,386.2691 | 11,460.7980 |
| Blend · original | 2,548.1189 | 29 / 40 | 72.5% | 5,581.1123 | 10,521.2026 |
| Blend · adaptive | 2,548.1189 | 29 / 40 | 72.5% | 5,651.0736 | 10,417.5328 |

### Net profit attributable to owners · ₹ crore · full history

52 point predictions across 6 firms. 40 matched ranges across 6 firms. The adaptive rank changed for 7 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 726.3388 | 29 / 40 | 72.5% | 1,859.8465 | 4,098.2862 |
| Fixed rate | 680.1123 | 31 / 40 | 77.5% | 2,146.4726 | 3,664.7656 |
| Variable rate | 680.1344 | 31 / 40 | 77.5% | 2,145.6027 | 3,665.2713 |
| Trend and seasonality | 704.0596 | 31 / 40 | 77.5% | 2,060.3510 | 3,944.2629 |
| Shared | 713.3879 | 30 / 40 | 75.0% | 1,997.8713 | 3,962.0284 |
| Equal | 659.5214 | 31 / 40 | 77.5% | 1,776.3357 | 3,554.4566 |
| Leader | 771.7216 | 30 / 40 | 75.0% | 1,799.3840 | 4,245.6118 |
| Blend · original | 667.0358 | 30 / 40 | 75.0% | 1,740.5601 | 3,537.5968 |
| Blend · adaptive | 667.0358 | 30 / 40 | 75.0% | 1,737.3773 | 3,527.6424 |

### Owner margin · percentage points · full history

52 point predictions across 6 firms. 40 matched ranges across 6 firms. The adaptive rank changed for 2 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 1.3999 | 32 / 40 | 80.0% | 4.7821 | 8.6589 |
| Fixed rate | 1.3588 | 33 / 40 | 82.5% | 4.7246 | 8.1903 |
| Variable rate | 1.3596 | 33 / 40 | 82.5% | 4.7246 | 8.1911 |
| Trend and seasonality | 1.5013 | 33 / 40 | 82.5% | 5.1567 | 8.5275 |
| Equal | 1.3856 | 34 / 40 | 85.0% | 4.8506 | 7.9397 |
| Leader | 1.4133 | 33 / 40 | 82.5% | 4.2959 | 8.2011 |
| Blend · original | 1.3862 | 34 / 40 | 85.0% | 4.7673 | 7.8834 |
| Blend · adaptive | 1.3862 | 34 / 40 | 85.0% | 4.7340 | 7.8501 |

### Diluted EPS · ₹ per share · one-filing simulation

66 point predictions across 6 firms. 51 matched ranges across 6 firms. The adaptive rank changed for 20 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 1.6188 | 39 / 51 | 76.5% | 5.8771 | 9.5851 |
| Shared | 1.5895 | 39 / 51 | 76.5% | 6.1594 | 9.5440 |
| Equal | 1.6021 | 39 / 51 | 76.5% | 6.0389 | 9.5452 |
| Leader | 1.6161 | 39 / 51 | 76.5% | 5.9403 | 9.4423 |
| Blend · original | 1.6025 | 39 / 51 | 76.5% | 6.0054 | 9.5393 |
| Blend · adaptive | 1.6025 | 39 / 51 | 76.5% | 6.0366 | 9.4520 |

### Revenue from operations · ₹ crore · one-filing simulation

66 point predictions across 6 firms. 51 matched ranges across 6 firms. The adaptive rank changed for 27 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 3,177.9725 | 30 / 51 | 58.8% | 6,166.4288 | 14,180.4471 |
| Shared | 2,646.4525 | 36 / 51 | 70.6% | 5,701.0391 | 12,890.3861 |
| Equal | 2,901.3759 | 34 / 51 | 66.7% | 5,916.2875 | 13,537.8614 |
| Leader | 2,650.9552 | 36 / 51 | 70.6% | 5,707.0802 | 12,898.7621 |
| Blend · original | 2,827.6396 | 34 / 51 | 66.7% | 5,892.1591 | 13,291.9490 |
| Blend · adaptive | 2,827.6396 | 37 / 51 | 72.5% | 6,154.9181 | 13,165.4217 |

### Net profit attributable to owners · ₹ crore · one-filing simulation

66 point predictions across 6 firms. 51 matched ranges across 6 firms. The adaptive rank changed for 20 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 924.7080 | 39 / 51 | 76.5% | 2,516.6514 | 5,303.7318 |
| Shared | 902.1430 | 39 / 51 | 76.5% | 2,599.5712 | 5,281.6156 |
| Equal | 912.7305 | 39 / 51 | 76.5% | 2,572.6880 | 5,259.0899 |
| Leader | 918.9787 | 39 / 51 | 76.5% | 2,540.9080 | 5,163.7373 |
| Blend · original | 913.0289 | 39 / 51 | 76.5% | 2,564.4955 | 5,244.9090 |
| Blend · adaptive | 913.0289 | 39 / 51 | 76.5% | 2,561.5473 | 5,225.5261 |

## Additional NSE companies · historical scenarios

Source · [Archived roster and quarterly financials](https://github.com/avinashladdha/nse100_quarterly_data/tree/7b5e4ff262559279dbd5bfa0c428f7556f2b35c5/data) by avinashladdha, with NSE symbols and Yahoo Finance fields. From the 1 May 2026 list of 100, exclude 23 financial or holding companies and all six reviewed firms. Of the 71 remaining, **70 have scored ranges**. Symbols recur across measures and history lengths. A missing quarter breaks the input sequence. Of 877 matched cases, 782 used short histories and 95 used four or more quarters across 20 firms.

The snapshot lacks reliable release times, currency and first-release verification. Use quarter end plus 60 days, advanced to a weekday, as a timing scenario. All methods see the same clock. Exposure to restatements, corporate actions and selection by later membership limits interpretation. These figures have no role in live training.

Each error, width and interval score below is divided by that case’s larger of one or the absolute previous level before averaging. The results are unitless. Small denominators and large shocks can dominate. Income to common shareholders is a proxy for owner profit. Only earlier eligible reviewed grades initialise the selector. The wide panel then learns from its own earlier quarters. The two-model path uses one to three levels. Full needs four consecutive inputs and an actual next result.

### All eligible histories by measure

Count each forecast once. The final row pools hits only. It weights measures by their number of forecasts and does not represent independent observations.

| Measure | Firms | Ranges | Original hits | Adaptive hits | Original coverage | Adaptive coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS | 68 | 257 | 178 | 184 | 69.3% | 71.6% |
| Operating Revenue | 68 | 308 | 221 | 229 | 71.8% | 74.4% |
| Net Income Common Stockholders | 69 | 312 | 224 | 237 | 71.8% | 76.0% |
| All | 70 | 877 | 623 | 650 | 71.0% | 74.1% |

### Diluted EPS · short history

245 point predictions across 68 firms. 245 matched ranges across 68 firms. The adaptive rank changed for 196 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 0.4767 | 177 / 245 | 72.2% | 0.9659 | 3.4346 |
| Shared | 0.4751 | 177 / 245 | 72.2% | 0.9265 | 3.3864 |
| Equal | 0.4756 | 175 / 245 | 71.4% | 0.9437 | 3.4046 |
| Leader | 0.4767 | 174 / 245 | 71.0% | 0.9422 | 3.3938 |
| Blend · original | 0.4758 | 175 / 245 | 71.4% | 0.9470 | 3.4048 |
| Blend · adaptive | 0.4758 | 180 / 245 | 73.5% | 1.3073 | 3.5623 |

### Operating Revenue · short history

266 point predictions across 68 firms. 266 matched ranges across 68 firms. The adaptive rank changed for 238 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 0.1365 | 195 / 266 | 73.3% | 0.3605 | 0.9063 |
| Shared | 0.1363 | 196 / 266 | 73.7% | 0.3509 | 0.9018 |
| Equal | 0.1358 | 200 / 266 | 75.2% | 0.3612 | 0.9024 |
| Leader | 0.1364 | 195 / 266 | 73.3% | 0.3533 | 0.9038 |
| Blend · original | 0.1359 | 201 / 266 | 75.6% | 0.3600 | 0.9016 |
| Blend · adaptive | 0.1359 | 204 / 266 | 76.7% | 0.5143 | 0.9713 |

### Net Income Common Stockholders · short history

271 point predictions across 69 firms. 271 matched ranges across 69 firms. The adaptive rank changed for 223 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 0.8859 | 201 / 271 | 74.2% | 1.3153 | 7.6000 |
| Shared | 0.8852 | 202 / 271 | 74.5% | 1.2566 | 7.5087 |
| Equal | 0.8852 | 200 / 271 | 73.8% | 1.2830 | 7.5545 |
| Leader | 0.8889 | 202 / 271 | 74.5% | 1.2728 | 7.5363 |
| Blend · original | 0.8858 | 199 / 271 | 73.4% | 1.2773 | 7.5458 |
| Blend · adaptive | 0.8858 | 210 / 271 | 77.5% | 3.4675 | 9.1044 |

### Diluted EPS · full history

12 point predictions across 10 firms. 12 matched ranges across 10 firms. The adaptive rank changed for 10 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 0.6693 | 4 / 12 | 33.3% | 0.3635 | 5.5197 |
| Shared | 0.6829 | 4 / 12 | 33.3% | 0.3832 | 5.5516 |
| Fixed rate | 1.0767 | 5 / 12 | 41.7% | 0.2901 | 9.9236 |
| Variable rate | 1.0767 | 5 / 12 | 41.7% | 0.2901 | 9.9237 |
| Trend and seasonality | 1.8611 | 4 / 12 | 33.3% | 0.3067 | 17.6162 |
| Equal | 1.0542 | 4 / 12 | 33.3% | 0.2537 | 9.6990 |
| Leader | 1.8725 | 3 / 12 | 25.0% | 0.3047 | 17.6883 |
| Blend · original | 1.0966 | 3 / 12 | 25.0% | 0.2459 | 10.1482 |
| Blend · adaptive | 1.0966 | 4 / 12 | 33.3% | 0.2661 | 10.1051 |

### Operating Revenue · full history

42 point predictions across 18 firms. 42 matched ranges across 18 firms. The adaptive rank changed for 41 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 0.1151 | 20 / 42 | 47.6% | 0.1606 | 0.6905 |
| Shared | 0.1125 | 18 / 42 | 42.9% | 0.1515 | 0.6762 |
| Fixed rate | 0.1275 | 13 / 42 | 31.0% | 0.1871 | 0.6734 |
| Variable rate | 0.1275 | 13 / 42 | 31.0% | 0.1871 | 0.6733 |
| Trend and seasonality | 0.1079 | 19 / 42 | 45.2% | 0.1405 | 0.6760 |
| Revenue trend | 0.1283 | 20 / 42 | 47.6% | 0.1827 | 0.7551 |
| Equal | 0.1121 | 19 / 42 | 45.2% | 0.1625 | 0.6503 |
| Leader | 0.1060 | 18 / 42 | 42.9% | 0.1347 | 0.6679 |
| Blend · original | 0.1115 | 20 / 42 | 47.6% | 0.1558 | 0.6647 |
| Blend · adaptive | 0.1115 | 25 / 42 | 59.5% | 0.2352 | 0.5708 |

### Net Income Common Stockholders · full history

41 point predictions across 18 firms. 41 matched ranges across 18 firms. The adaptive rank changed for 23 of those forecasts.

| Model | Mean absolute error | Inside / matched | Coverage | Mean width | Interval score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat last | 0.2949 | 23 / 41 | 56.1% | 0.4607 | 1.8158 |
| Shared | 0.3035 | 21 / 41 | 51.2% | 0.4674 | 1.8655 |
| Fixed rate | 0.2923 | 24 / 41 | 58.5% | 0.4523 | 1.8538 |
| Variable rate | 0.2922 | 24 / 41 | 58.5% | 0.4524 | 1.8528 |
| Trend and seasonality | 0.2909 | 23 / 41 | 56.1% | 0.5182 | 1.8084 |
| Equal | 0.2554 | 25 / 41 | 61.0% | 0.4404 | 1.5767 |
| Leader | 0.3053 | 21 / 41 | 51.2% | 0.4724 | 1.8953 |
| Blend · original | 0.2549 | 25 / 41 | 61.0% | 0.4387 | 1.5671 |
| Blend · adaptive | 0.2549 | 27 / 41 | 65.9% | 0.5351 | 1.5974 |

### Equal weight per company

First average within each company, then average the company results. W / T / L counts companies with lower, equal or higher scaled interval scores under adaptive calibration.

| Measure | Inputs | Original coverage | Adaptive coverage | Original score | Adaptive score | W / T / L |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Diluted EPS | 1–3 | 68.6% | 70.9% | 3.4532 | 3.5822 | 9 / 10 / 49 |
| Diluted EPS | 4+ | 30.0% | 40.0% | 11.9329 | 11.8876 | 7 / 0 / 3 |
| Operating Revenue | 1–3 | 75.3% | 76.2% | 0.9497 | 1.0223 | 9 / 0 / 59 |
| Operating Revenue | 4+ | 48.1% | 57.4% | 0.6426 | 0.5693 | 12 / 0 / 6 |
| Net Income Common Stockholders | 1–3 | 74.9% | 78.3% | 7.3572 | 8.7773 | 6 / 0 / 63 |
| Net Income Common Stockholders | 4+ | 54.6% | 58.3% | 1.7226 | 1.7459 | 2 / 6 / 10 |

### Outcomes by target quarter

Each cell gives original hits / adaptive hits / ranges, combining both history lengths. Many companies report in the same quarter, so these are only seven distinct time periods.

| Quarter | Diluted EPS | Operating revenue | Common shareholder income |
| --- | ---: | ---: | ---: |
| 2024-12-31 | 19 / 19 / 49 | 18 / 20 / 48 | 17 / 17 / 48 |
| 2025-03-31 | 36 / 40 / 42 | 56 / 62 / 67 | 57 / 67 / 68 |
| 2025-06-30 | 40 / 37 / 42 | 61 / 57 / 67 | 66 / 61 / 68 |
| 2025-09-30 | 11 / 11 / 16 | 13 / 12 / 19 | 14 / 14 / 19 |
| 2025-12-31 | 11 / 12 / 16 | 10 / 10 / 19 | 9 / 9 / 19 |
| 2026-03-31 | 35 / 36 / 51 | 36 / 39 / 49 | 30 / 30 / 50 |
| 2026-06-30 | 26 / 29 / 41 | 27 / 29 / 39 | 31 / 39 / 40 |

### Sensitivity to the historical starting data

Remove the six-company selection history and rerun from an empty selector. Shared can still use earlier peer changes. The remaining dates differ from the main study because nine errors are required. Compare original and adaptive within each row only.

| Measure | Inputs | Firms | Matched | Original coverage | Adaptive coverage | Original score | Adaptive score |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS | 1–3 | 58 | 196 | 80.1% | 81.1% | 3.1509 | 3.1285 |
| Diluted EPS | 4+ | 0 | 0 | — | — | — | — |
| Operating Revenue | 1–3 | 68 | 218 | 83.9% | 83.5% | 0.8915 | 0.8951 |
| Operating Revenue | 4+ | 12 | 23 | 56.5% | 60.9% | 0.5862 | 0.5639 |
| Net Income Common Stockholders | 1–3 | 69 | 223 | 83.0% | 84.8% | 7.5978 | 8.0550 |
| Net Income Common Stockholders | 4+ | 12 | 23 | 91.3% | 91.3% | 1.5687 | 1.5687 |

### Audit by NSE symbol

Counts of graded, paired prediction ranges in the initialised study. A zero means no eligible pairs.

| Symbol | EPS 1–3 | EPS 4+ | Revenue 1–3 | Revenue 4+ | Income 1–3 | Income 4+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ABB | 3 | 0 | 3 | 0 | 3 | 0 |
| ADANIENSOL | 4 | 0 | 4 | 0 | 4 | 0 |
| ADANIENT | 3 | 1 | 4 | 0 | 4 | 0 |
| ADANIGREEN | 5 | 0 | 3 | 4 | 5 | 0 |
| ADANIPORTS | 5 | 0 | 5 | 0 | 5 | 0 |
| ADANIPOWER | 5 | 0 | 5 | 0 | 5 | 0 |
| AMBUJACEM | 3 | 0 | 5 | 0 | 5 | 0 |
| APOLLOHOSP | 4 | 0 | 4 | 0 | 4 | 0 |
| ASIANPAINT | 3 | 1 | 3 | 3 | 3 | 3 |
| BAJAJ-AUTO | 3 | 1 | 3 | 3 | 3 | 3 |
| BEL | 5 | 0 | 5 | 0 | 5 | 0 |
| BHARTIARTL | 1 | 0 | 3 | 0 | 3 | 0 |
| BOSCHLTD | 2 | 0 | 3 | 1 | 3 | 1 |
| BPCL | 5 | 0 | 5 | 0 | 5 | 0 |
| BRITANNIA | 5 | 0 | 5 | 0 | 5 | 0 |
| CGPOWER | 1 | 0 | 3 | 0 | 3 | 0 |
| CIPLA | 5 | 0 | 0 | 0 | 5 | 0 |
| COALINDIA | 5 | 0 | 5 | 0 | 5 | 0 |
| CUMMINSIND | 1 | 0 | 3 | 0 | 3 | 0 |
| DIVISLAB | 1 | 0 | 3 | 0 | 3 | 0 |
| DLF | 5 | 0 | 5 | 0 | 5 | 0 |
| DMART | 5 | 0 | 5 | 0 | 5 | 0 |
| DRREDDY | 4 | 0 | 3 | 3 | 3 | 3 |
| EICHERMOT | 3 | 1 | 3 | 3 | 3 | 3 |
| ENRIN | 0 | 0 | 2 | 0 | 2 | 0 |
| ETERNAL | 4 | 0 | 4 | 0 | 4 | 0 |
| GAIL | 5 | 0 | 5 | 0 | 5 | 0 |
| GODREJCP | 1 | 0 | 3 | 0 | 3 | 0 |
| GRASIM | 4 | 0 | 4 | 0 | 4 | 0 |
| HAL | 2 | 0 | 3 | 1 | 3 | 1 |
| HINDALCO | 3 | 1 | 3 | 3 | 3 | 3 |
| HINDUNILVR | 5 | 0 | 5 | 0 | 5 | 0 |
| HINDZINC | 4 | 0 | 4 | 0 | 4 | 0 |
| HYUNDAI | 0 | 0 | 2 | 0 | 2 | 0 |
| INDHOTEL | 5 | 0 | 5 | 0 | 5 | 0 |
| INDIGO | 5 | 0 | 5 | 0 | 5 | 0 |
| IOC | 5 | 0 | 5 | 0 | 5 | 0 |
| ITC | 5 | 0 | 5 | 0 | 0 | 0 |
| JINDALSTEL | 1 | 0 | 3 | 0 | 3 | 0 |
| JSWSTEEL | 5 | 0 | 5 | 0 | 5 | 0 |
| LODHA | 4 | 0 | 4 | 0 | 4 | 0 |
| LT | 5 | 0 | 5 | 0 | 5 | 0 |
| LTM | 4 | 0 | 4 | 0 | 4 | 0 |
| M&M | 5 | 0 | 5 | 0 | 5 | 0 |
| MARUTI | 5 | 0 | 5 | 0 | 5 | 0 |
| MAXHEALTH | 2 | 0 | 3 | 1 | 3 | 1 |
| MAZDOCK | 1 | 0 | 3 | 0 | 3 | 0 |
| MOTHERSON | 2 | 0 | 3 | 1 | 3 | 1 |
| NESTLEIND | 1 | 0 | 3 | 0 | 3 | 0 |
| NTPC | 5 | 0 | 5 | 0 | 5 | 0 |
| ONGC | 3 | 1 | 3 | 3 | 3 | 3 |
| PIDILITIND | 5 | 0 | 5 | 0 | 5 | 0 |
| POWERGRID | 5 | 0 | 5 | 0 | 5 | 0 |
| SHREECEM | 5 | 0 | 5 | 0 | 5 | 0 |
| SIEMENS | 3 | 0 | 3 | 2 | 3 | 2 |
| SOLARINDS | 2 | 0 | 3 | 1 | 3 | 1 |
| TATAPOWER | 3 | 1 | 3 | 3 | 3 | 3 |
| TATASTEEL | 3 | 1 | 3 | 3 | 3 | 3 |
| TECHM | 5 | 0 | 5 | 0 | 5 | 0 |
| TITAN | 5 | 0 | 5 | 0 | 5 | 0 |
| TMCV | 0 | 0 | 0 | 0 | 0 | 0 |
| TMPV | 2 | 0 | 3 | 1 | 3 | 1 |
| TORNTPHARM | 3 | 1 | 3 | 3 | 3 | 3 |
| TRENT | 3 | 3 | 3 | 3 | 3 | 3 |
| TVSMOTOR | 1 | 0 | 3 | 0 | 3 | 0 |
| ULTRACEMCO | 5 | 0 | 5 | 0 | 5 | 0 |
| UNITDSPR | 1 | 0 | 3 | 0 | 3 | 0 |
| VBL | 4 | 0 | 4 | 0 | 4 | 0 |
| VEDL | 5 | 0 | 5 | 0 | 5 | 0 |
| WIPRO | 4 | 0 | 0 | 0 | 3 | 3 |
| ZYDUSLIFE | 4 | 0 | 4 | 0 | 4 | 0 |

Archive SHA-256 · `0ea6e6a2e6f84b8a75eed4a3458420eeb70a339a7728561428324e367279befb`

Run `python3 -m stocksml.calibration_study --download` for both studies or replace `--download` with `--file PATH` for the same pinned ZIP offline.
