# Do similar recent changes help?

[Method and examples](../Docs/27-Forecast-Comparisons-and-Regimes.md) · [Earlier interval comparison](Adaptive-Calibration.md)

Each point column gives mean absolute error. Changed counts forecasts that differ from the ordinary adaptive blend before rounding. The last column compares the trial's errors with that blend. Smaller errors and interval scores are better.

Last repeats the latest result. Fixed uses three company rules. Shared uses typical changes. Equal gives each available method the same weight. Blend learns weights from earlier errors. Trial also considers the most recent change.

Original and Adaptive use the same blend estimate. Trial changes both the weights and the error scale. All target 80% coverage. Range tables require all three ranges and a comparable outcome. Point tables also include forecasts from the warm-up period.

## Six reviewed companies · four or more prior levels

Use the stated units for errors, widths and interval scores. The one-filing simulation cannot identify a change and retains the ordinary weights.

| Measure | Firms | Cases | Changed | Last | Fixed | Shared | Equal | Blend | Trial | Better / equal / worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS · ₹ per share | 6 | 52 | 43 | 1.6294 | 1.5896 | 1.6471 | 1.4913 | 1.5050 | 1.4977 | 20 / 9 / 23 |
| Revenue from operations · ₹ crore | 6 | 52 | 45 | 2,305.9242 | 4,060.8933 | 1,727.7614 | 2,541.0549 | 2,161.2320 | 2,178.7013 | 14 / 7 / 31 |
| Net profit attributable to owners · ₹ crore | 6 | 52 | 43 | 687.1146 | 641.1086 | 684.4822 | 618.0117 | 622.0645 | 615.4086 | 23 / 9 / 20 |

| Measure | Range | Inside / matched | Coverage | Mean width | Interval score |
| --- | --- | ---: | ---: | ---: | ---: |
| Diluted EPS · ₹ per share | Original | 30 / 40 | 75.0% | 4.3538 | 8.2306 |
| Diluted EPS · ₹ per share | Adaptive | 30 / 40 | 75.0% | 4.3455 | 8.2139 |
| Diluted EPS · ₹ per share | Trial | 31 / 40 | 77.5% | 4.4020 | 8.1415 |
| Revenue from operations · ₹ crore | Original | 29 / 40 | 72.5% | 5,581.1123 | 10,521.2026 |
| Revenue from operations · ₹ crore | Adaptive | 29 / 40 | 72.5% | 5,651.0736 | 10,417.5328 |
| Revenue from operations · ₹ crore | Trial | 29 / 40 | 72.5% | 5,572.5271 | 10,602.2477 |
| Net profit attributable to owners · ₹ crore | Original | 30 / 40 | 75.0% | 1,740.5601 | 3,537.5968 |
| Net profit attributable to owners · ₹ crore | Adaptive | 30 / 40 | 75.0% | 1,737.3773 | 3,527.6424 |
| Net profit attributable to owners · ₹ crore | Trial | 31 / 40 | 77.5% | 1,757.7776 | 3,534.6591 |

Across all matched ranges, Original covered 89 of 120, Adaptive covered 89 of 120, Trial covered 91 of 120. Each case counts once.

| Measure | Latest change | Cases | Changed | Blend error | Trial error |
| --- | --- | ---: | ---: | ---: | ---: |
| Diluted EPS · ₹ per share | Little change | 18 | 16 | 1.5621 | 1.5608 |
| Diluted EPS · ₹ per share | Rise | 20 | 16 | 1.2714 | 1.2587 |
| Diluted EPS · ₹ per share | Fall | 11 | 10 | 2.0466 | 2.0382 |
| Diluted EPS · ₹ per share | Sharp rise | 1 | 0 | 1.4104 | 1.4104 |
| Diluted EPS · ₹ per share | Sharp fall | 2 | 1 | 0.3950 | 0.3923 |
| Revenue from operations · ₹ crore | Little change | 42 | 37 | 2,206.7521 | 2,213.9966 |
| Revenue from operations · ₹ crore | Rise | 8 | 7 | 2,316.5119 | 2,391.4506 |
| Revenue from operations · ₹ crore | Fall | 2 | 1 | 584.1900 | 586.5026 |
| Net profit attributable to owners · ₹ crore | Little change | 20 | 18 | 569.0332 | 566.8425 |
| Net profit attributable to owners · ₹ crore | Rise | 19 | 15 | 607.1124 | 602.5251 |
| Net profit attributable to owners · ₹ crore | Fall | 10 | 9 | 872.7929 | 851.9978 |
| Net profit attributable to owners · ₹ crore | Sharp rise | 1 | 0 | 349.9461 | 349.9461 |
| Net profit attributable to owners · ₹ crore | Sharp fall | 2 | 1 | 176.8408 | 173.2463 |

Run `python3 -m stocksml.regime_study` to reproduce this section offline.

## Additional NSE companies · historical scenarios

Use the [same public snapshot](https://github.com/avinashladdha/nse100_quarterly_data/tree/7b5e4ff262559279dbd5bfa0c428f7556f2b35c5/data) and [timing assumptions](Adaptive-Calibration.md) as the calibration study. The 70 companies contribute 877 cases across 7 quarters. Only 20 firms have at least one full-model comparison. The snapshot has approximate availability dates, unverified revisions and a proxy for owner profit. It stays outside live learning.

Divide each method's error, width and interval score by the same original scale before averaging. These values are unitless. A dash marks unavailable fixed-rate forecasts. The short-history path includes unchanged cases with a single input.

| Measure | Firms | Cases | Changed | Last | Fixed | Shared | Equal | Blend | Trial | Better / equal / worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS · 1–3 | 68 | 245 | 88 | 0.4767 | — | 0.4751 | 0.4756 | 0.4758 | 0.4758 | 48 / 157 / 40 |
| Diluted EPS · 4+ | 10 | 12 | 12 | 0.6693 | 1.0767 | 0.6829 | 1.0542 | 1.0966 | 1.0659 | 8 / 0 / 4 |
| Operating Revenue · 1–3 | 68 | 266 | 85 | 0.1365 | — | 0.1363 | 0.1358 | 0.1359 | 0.1358 | 42 / 181 / 43 |
| Operating Revenue · 4+ | 18 | 42 | 40 | 0.1151 | 0.1275 | 0.1125 | 0.1121 | 0.1115 | 0.1105 | 26 / 2 / 14 |
| Net Income Common Stockholders · 1–3 | 69 | 271 | 87 | 0.8859 | — | 0.8852 | 0.8852 | 0.8858 | 0.8857 | 47 / 184 / 40 |
| Net Income Common Stockholders · 4+ | 18 | 41 | 37 | 0.2949 | 0.2923 | 0.3035 | 0.2554 | 0.2549 | 0.2543 | 19 / 4 / 18 |

| Measure | Range | Inside / matched | Coverage | Mean width | Interval score |
| --- | --- | ---: | ---: | ---: | ---: |
| Diluted EPS · 1–3 | Original | 175 / 245 | 71.4% | 0.9470 | 3.4048 |
| Diluted EPS · 1–3 | Adaptive | 180 / 245 | 73.5% | 1.3073 | 3.5623 |
| Diluted EPS · 1–3 | Trial | 176 / 245 | 71.8% | 0.9848 | 3.4158 |
| Diluted EPS · 4+ | Original | 3 / 12 | 25.0% | 0.2459 | 10.1482 |
| Diluted EPS · 4+ | Adaptive | 4 / 12 | 33.3% | 0.2661 | 10.1051 |
| Diluted EPS · 4+ | Trial | 4 / 12 | 33.3% | 0.4447 | 9.0922 |
| Operating Revenue · 1–3 | Original | 201 / 266 | 75.6% | 0.3600 | 0.9016 |
| Operating Revenue · 1–3 | Adaptive | 204 / 266 | 76.7% | 0.5143 | 0.9713 |
| Operating Revenue · 1–3 | Trial | 201 / 266 | 75.6% | 0.3692 | 0.8743 |
| Operating Revenue · 4+ | Original | 20 / 42 | 47.6% | 0.1558 | 0.6647 |
| Operating Revenue · 4+ | Adaptive | 25 / 42 | 59.5% | 0.2352 | 0.5708 |
| Operating Revenue · 4+ | Trial | 19 / 42 | 45.2% | 0.1547 | 0.6620 |
| Net Income Common Stockholders · 1–3 | Original | 199 / 271 | 73.4% | 1.2773 | 7.5458 |
| Net Income Common Stockholders · 1–3 | Adaptive | 210 / 271 | 77.5% | 3.4675 | 9.1044 |
| Net Income Common Stockholders · 1–3 | Trial | 201 / 271 | 74.2% | 1.4180 | 7.4540 |
| Net Income Common Stockholders · 4+ | Original | 25 / 41 | 61.0% | 0.4387 | 1.5671 |
| Net Income Common Stockholders · 4+ | Adaptive | 27 / 41 | 65.9% | 0.5351 | 1.5974 |
| Net Income Common Stockholders · 4+ | Trial | 26 / 41 | 63.4% | 0.5523 | 1.6307 |

Across all matched ranges, Original covered 623 of 877, Adaptive covered 650 of 877, Trial covered 627 of 877. Each case counts once.

| Measure | Latest change | Cases | Changed | Blend error | Trial error |
| --- | --- | ---: | ---: | ---: | ---: |
| Diluted EPS · 1–3 | One quarter only | 109 | 0 | 0.6264 | 0.6264 |
| Diluted EPS · 1–3 | Little change | 23 | 14 | 0.1648 | 0.1648 |
| Diluted EPS · 1–3 | Rise | 36 | 27 | 0.2303 | 0.2302 |
| Diluted EPS · 1–3 | Fall | 29 | 22 | 0.3228 | 0.3227 |
| Diluted EPS · 1–3 | Sharp rise | 36 | 14 | 0.5282 | 0.5287 |
| Diluted EPS · 1–3 | Sharp fall | 12 | 11 | 0.6524 | 0.6525 |
| Diluted EPS · 4+ | Rise | 7 | 7 | 0.3576 | 0.3544 |
| Diluted EPS · 4+ | Fall | 2 | 2 | 0.2632 | 0.2545 |
| Diluted EPS · 4+ | Sharp rise | 1 | 1 | 0.1352 | 0.1359 |
| Diluted EPS · 4+ | Sharp fall | 2 | 2 | 4.9970 | 4.8327 |
| Operating Revenue · 1–3 | One quarter only | 105 | 0 | 0.1225 | 0.1225 |
| Operating Revenue · 1–3 | Little change | 59 | 28 | 0.0993 | 0.0993 |
| Operating Revenue · 1–3 | Rise | 66 | 36 | 0.0969 | 0.0968 |
| Operating Revenue · 1–3 | Fall | 20 | 10 | 0.1875 | 0.1875 |
| Operating Revenue · 1–3 | Sharp rise | 11 | 7 | 0.2447 | 0.2441 |
| Operating Revenue · 1–3 | Sharp fall | 5 | 4 | 0.9159 | 0.9160 |
| Operating Revenue · 4+ | Little change | 19 | 19 | 0.0910 | 0.0901 |
| Operating Revenue · 4+ | Rise | 13 | 13 | 0.1170 | 0.1167 |
| Operating Revenue · 4+ | Fall | 6 | 6 | 0.1318 | 0.1286 |
| Operating Revenue · 4+ | Sharp rise | 2 | 1 | 0.2194 | 0.2195 |
| Operating Revenue · 4+ | Sharp fall | 2 | 1 | 0.1014 | 0.1017 |
| Net Income Common Stockholders · 1–3 | One quarter only | 107 | 0 | 1.4425 | 1.4425 |
| Net Income Common Stockholders · 1–3 | Little change | 26 | 13 | 0.1659 | 0.1656 |
| Net Income Common Stockholders · 1–3 | Rise | 41 | 22 | 0.2557 | 0.2556 |
| Net Income Common Stockholders · 1–3 | Fall | 30 | 17 | 0.3166 | 0.3166 |
| Net Income Common Stockholders · 1–3 | Sharp rise | 47 | 22 | 0.4854 | 0.4854 |
| Net Income Common Stockholders · 1–3 | Sharp fall | 20 | 13 | 1.9297 | 1.9295 |
| Net Income Common Stockholders · 4+ | Little change | 6 | 6 | 0.1609 | 0.1600 |
| Net Income Common Stockholders · 4+ | Rise | 17 | 17 | 0.2830 | 0.2833 |
| Net Income Common Stockholders · 4+ | Fall | 8 | 8 | 0.2662 | 0.2679 |
| Net Income Common Stockholders · 4+ | Sharp rise | 5 | 1 | 0.2949 | 0.2946 |
| Net Income Common Stockholders · 4+ | Sharp fall | 5 | 5 | 0.2138 | 0.2070 |

Run `python3 -m stocksml.regime_study --download` or pass `--file PATH` for the existing ZIP with SHA-256 `0ea6e6a2e6f84b8a75eed4a3458420eeb70a339a7728561428324e367279befb`.
