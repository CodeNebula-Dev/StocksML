# Unified quarterly forecast · matched comparisons

[Algorithm, examples and interpretation](../Docs/28-Unified-Forecast.md) · [Previous trial](Regime-Comparison.md)

Each forecast uses only previously eligible outcomes. A case is one company, target quarter and measure. The last point column compares Unified with the method on that row before rounding. Equal averages all available methods. Leader chooses the lowest past penalty and averages ties.

All ranges target 80%. Original and Adaptive surround the previous blend. Width and interval score use only cases with all four ranges. The score adds ten times the distance outside the range to its width. Smaller errors and scores are better.

## Six reviewed companies · four or more prior quarters

Use the stated units for errors, widths and scores. The two experiments share issuers and periods. Keep the results separate.

Pooled range coverage · Original 89/120 (74.2%) · Adaptive 89/120 (74.2%) · Recent change 91/120 (75.8%) · Unified 91/120 (75.8%).

### Diluted EPS · ₹ per share · 52 cases · 6 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 1.62942 | 28 / 0 / 24 |
| Fixed rate | 1.58961 | 33 / 0 / 19 |
| Variable rate | 1.58965 | 33 / 0 / 19 |
| Trend and seasonality | 1.54593 | 28 / 0 / 24 |
| Shared | 1.64710 | 27 / 0 / 25 |
| Equal | 1.49132 | 21 / 4 / 27 |
| Leader | 1.69998 | 33 / 3 / 16 |
| Adaptive blend | 1.50497 | 30 / 4 / 18 |
| Recent change | 1.49773 | 25 / 4 / 23 |
| Unified | 1.49549 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 30 / 40 | 75.0% | 4.35384 | 8.23058 |
| Adaptive | 30 / 40 | 75.0% | 4.34550 | 8.21389 |
| Recent change | 31 / 40 | 77.5% | 4.40201 | 8.14150 |
| Unified | 31 / 40 | 77.5% | 4.44439 | 8.10988 |

### Revenue from operations · ₹ crore · 52 cases · 6 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 2,305.92423 | 32 / 0 / 20 |
| Fixed rate | 4,060.89333 | 47 / 0 / 5 |
| Variable rate | 4,060.54341 | 47 / 0 / 5 |
| Trend and seasonality | 2,216.94847 | 13 / 0 / 39 |
| Shared | 1,727.76143 | 13 / 0 / 39 |
| Revenue trend | 1,546.20615 | 19 / 0 / 33 |
| Equal | 2,541.05486 | 40 / 3 / 9 |
| Leader | 1,998.56904 | 13 / 3 / 36 |
| Adaptive blend | 2,161.23202 | 9 / 4 / 39 |
| Recent change | 2,178.70133 | 10 / 4 / 38 |
| Unified | 2,305.69743 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 29 / 40 | 72.5% | 5,581.11228 | 10,521.20264 |
| Adaptive | 29 / 40 | 72.5% | 5,651.07364 | 10,417.53282 |
| Recent change | 29 / 40 | 72.5% | 5,572.52708 | 10,602.24767 |
| Unified | 29 / 40 | 72.5% | 5,695.45099 | 11,245.06427 |

### Net profit attributable to owners · ₹ crore · 52 cases · 6 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 687.11462 | 28 / 0 / 24 |
| Fixed rate | 641.10859 | 32 / 0 / 20 |
| Variable rate | 641.11515 | 32 / 0 / 20 |
| Trend and seasonality | 654.98117 | 30 / 0 / 22 |
| Shared | 684.48223 | 27 / 0 / 25 |
| Equal | 618.01170 | 25 / 1 / 26 |
| Leader | 700.38346 | 35 / 2 / 15 |
| Adaptive blend | 622.06455 | 29 / 4 / 19 |
| Recent change | 615.40856 | 25 / 4 / 23 |
| Unified | 617.36410 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 30 / 40 | 75.0% | 1,740.56012 | 3,537.59676 |
| Adaptive | 30 / 40 | 75.0% | 1,737.37734 | 3,527.64239 |
| Recent change | 31 / 40 | 77.5% | 1,757.77759 | 3,534.65914 |
| Unified | 31 / 40 | 77.5% | 1,782.42735 | 3,512.88173 |

## Six reviewed companies · one-filing simulation

Use the stated units for errors, widths and scores. The two experiments share issuers and periods. Keep the results separate.

Pooled range coverage · Original 112/153 (73.2%) · Adaptive 115/153 (75.2%) · Recent change 112/153 (73.2%) · Unified 115/153 (75.2%).

### Diluted EPS · ₹ per share · 66 cases · 6 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 1.61303 | 35 / 0 / 31 |
| Shared | 1.64073 | 32 / 0 / 34 |
| Equal | 1.62533 | 35 / 5 / 26 |
| Leader | 1.62467 | 27 / 5 / 34 |
| Adaptive blend | 1.62325 | 26 / 5 / 35 |
| Recent change | 1.62325 | 26 / 5 / 35 |
| Unified | 1.62429 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 39 / 51 | 76.5% | 6.00542 | 9.53935 |
| Adaptive | 39 / 51 | 76.5% | 6.03659 | 9.45201 |
| Recent change | 39 / 51 | 76.5% | 6.00542 | 9.53935 |
| Unified | 39 / 51 | 76.5% | 6.04137 | 9.45744 |

### Revenue from operations · ₹ crore · 66 cases · 6 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 2,610.83727 | 52 / 0 / 14 |
| Shared | 2,188.72773 | 17 / 0 / 49 |
| Equal | 2,390.60570 | 47 / 3 / 16 |
| Leader | 2,198.24441 | 20 / 3 / 43 |
| Adaptive blend | 2,333.29972 | 16 / 5 / 45 |
| Recent change | 2,333.29972 | 16 / 5 / 45 |
| Unified | 2,360.52790 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 34 / 51 | 66.7% | 5,892.15912 | 13,291.94902 |
| Adaptive | 37 / 51 | 72.5% | 6,154.91809 | 13,165.42175 |
| Recent change | 34 / 51 | 66.7% | 5,892.15912 | 13,291.94902 |
| Unified | 37 / 51 | 72.5% | 6,177.16655 | 13,274.19226 |

### Net profit attributable to owners · ₹ crore · 66 cases · 6 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 839.42652 | 35 / 0 / 31 |
| Shared | 840.93513 | 32 / 0 / 34 |
| Equal | 839.64376 | 35 / 4 / 27 |
| Leader | 839.91900 | 27 / 4 / 35 |
| Adaptive blend | 838.92300 | 26 / 5 / 35 |
| Recent change | 838.92300 | 26 / 5 / 35 |
| Unified | 839.28642 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 39 / 51 | 76.5% | 2,564.49548 | 5,244.90897 |
| Adaptive | 39 / 51 | 76.5% | 2,561.54733 | 5,225.52615 |
| Recent change | 39 / 51 | 76.5% | 2,564.49548 | 5,244.90897 |
| Unified | 39 / 51 | 76.5% | 2,566.12499 | 5,225.19973 |

Run `python3 -m stocksml.unified_study` offline to reproduce the reviewed experiments.

## Additional NSE companies · separate historical simulation

The [pinned archive](https://github.com/avinashladdha/nse100_quarterly_data/tree/7b5e4ff262559279dbd5bfa0c428f7556f2b35c5/data) contributes 877 cases across 70 firms. 20 firms provide 95 full cases. The rest have one to three prior levels. The simulated 60-day release lag, possible revisions and common shareholder income proxy limit interpretation. No external simulated outcomes enter live learning.

The following errors, widths and scores are unitless. Each uses the same divisor across methods, the larger of one and the magnitude of the latest level. Near-zero levels can make scaled errors large. Each case counts once.

Pooled range coverage · Original 623/877 (71.0%) · Adaptive 650/877 (74.1%) · Recent change 627/877 (71.5%) · Unified 654/877 (74.6%).

### Diluted EPS · 1–3 prior · 245 cases · 68 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 0.47673 | 137 / 0 / 108 |
| Shared | 0.47512 | 110 / 0 / 135 |
| Equal | 0.47565 | 108 / 0 / 137 |
| Leader | 0.47669 | 136 / 0 / 109 |
| Adaptive blend | 0.47576 | 132 / 0 / 113 |
| Recent change | 0.47582 | 135 / 0 / 110 |
| Unified | 0.47574 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 175 / 245 | 71.4% | 0.94696 | 3.40485 |
| Adaptive | 180 / 245 | 73.5% | 1.30733 | 3.56233 |
| Recent change | 176 / 245 | 71.8% | 0.98479 | 3.41577 |
| Unified | 181 / 245 | 73.9% | 1.35755 | 3.59117 |

### Diluted EPS · 4+ prior · 12 cases · 10 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 0.66935 | 7 / 0 / 5 |
| Fixed rate | 1.07671 | 6 / 0 / 6 |
| Variable rate | 1.07670 | 6 / 0 / 6 |
| Trend and seasonality | 1.86108 | 8 / 0 / 4 |
| Shared | 0.68295 | 8 / 0 / 4 |
| Equal | 1.05420 | 7 / 0 / 5 |
| Leader | 1.87254 | 9 / 0 / 3 |
| Adaptive blend | 1.09657 | 8 / 0 / 4 |
| Recent change | 1.06591 | 5 / 0 / 7 |
| Unified | 1.06652 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 3 / 12 | 25.0% | 0.24591 | 10.14822 |
| Adaptive | 4 / 12 | 33.3% | 0.26606 | 10.10513 |
| Recent change | 4 / 12 | 33.3% | 0.44469 | 9.09216 |
| Unified | 5 / 12 | 41.7% | 0.54368 | 8.72076 |

### Operating Revenue · 1–3 prior · 266 cases · 68 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 0.13645 | 159 / 0 / 107 |
| Shared | 0.13630 | 120 / 0 / 146 |
| Equal | 0.13582 | 148 / 0 / 118 |
| Leader | 0.13642 | 122 / 0 / 144 |
| Adaptive blend | 0.13586 | 119 / 0 / 147 |
| Recent change | 0.13580 | 117 / 0 / 149 |
| Unified | 0.13582 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 201 / 266 | 75.6% | 0.35996 | 0.90162 |
| Adaptive | 204 / 266 | 76.7% | 0.51430 | 0.97134 |
| Recent change | 201 / 266 | 75.6% | 0.36925 | 0.87426 |
| Unified | 204 / 266 | 76.7% | 0.52777 | 0.95167 |

### Operating Revenue · 4+ prior · 42 cases · 18 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 0.11514 | 26 / 0 / 16 |
| Fixed rate | 0.12755 | 27 / 0 / 15 |
| Variable rate | 0.12754 | 27 / 0 / 15 |
| Trend and seasonality | 0.10789 | 17 / 0 / 25 |
| Shared | 0.11251 | 19 / 0 / 23 |
| Revenue trend | 0.12832 | 26 / 0 / 16 |
| Equal | 0.11209 | 25 / 0 / 17 |
| Leader | 0.10603 | 17 / 0 / 25 |
| Adaptive blend | 0.11149 | 18 / 0 / 24 |
| Recent change | 0.11055 | 14 / 0 / 28 |
| Unified | 0.11130 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 20 / 42 | 47.6% | 0.15584 | 0.66467 |
| Adaptive | 25 / 42 | 59.5% | 0.23515 | 0.57081 |
| Recent change | 19 / 42 | 45.2% | 0.15472 | 0.66204 |
| Unified | 26 / 42 | 61.9% | 0.24286 | 0.55354 |

### Net Income Common Stockholders · 1–3 prior · 271 cases · 69 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 0.88590 | 152 / 0 / 119 |
| Shared | 0.88524 | 124 / 0 / 147 |
| Equal | 0.88520 | 118 / 0 / 153 |
| Leader | 0.88892 | 155 / 0 / 116 |
| Adaptive blend | 0.88577 | 153 / 0 / 118 |
| Recent change | 0.88572 | 151 / 0 / 120 |
| Unified | 0.88551 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 199 / 271 | 73.4% | 1.27729 | 7.54584 |
| Adaptive | 210 / 271 | 77.5% | 3.46750 | 9.10443 |
| Recent change | 201 / 271 | 74.2% | 1.41803 | 7.45397 |
| Unified | 211 / 271 | 77.9% | 4.19052 | 9.78071 |

### Net Income Common Stockholders · 4+ prior · 41 cases · 18 firms

| Point method | Mean absolute error | Unified better / tied / worse |
| --- | ---: | ---: |
| Repeat last | 0.29491 | 26 / 0 / 15 |
| Fixed rate | 0.29227 | 20 / 0 / 21 |
| Variable rate | 0.29224 | 20 / 0 / 21 |
| Trend and seasonality | 0.29092 | 24 / 0 / 17 |
| Shared | 0.30355 | 23 / 0 / 18 |
| Equal | 0.25540 | 21 / 0 / 20 |
| Leader | 0.30531 | 26 / 0 / 15 |
| Adaptive blend | 0.25488 | 21 / 0 / 20 |
| Recent change | 0.25434 | 19 / 0 / 22 |
| Unified | 0.25503 | — |

| Range | Inside / matched | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Original | 25 / 41 | 61.0% | 0.43868 | 1.56707 |
| Adaptive | 27 / 41 | 65.9% | 0.53513 | 1.59738 |
| Recent change | 26 / 41 | 63.4% | 0.55234 | 1.63067 |
| Unified | 27 / 41 | 65.9% | 0.67175 | 1.68229 |

Run `python3 -m stocksml.unified_study --download` or use `--file PATH` with the pinned ZIP. SHA-256 `0ea6e6a2e6f84b8a75eed4a3458420eeb70a339a7728561428324e367279befb`.
