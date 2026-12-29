# Does changing the learning rate help?

[Paper](../research/Manuscript.md) · [Original comparison](Validation-FY26.md)

Offline experiment on next-quarter owner margin. Each company starts with equal weights. Three copies use different fixed learning rates. A fourth prediction averages their forecasts with weights that learn from each copy’s past errors. All updates use only eligible outcomes, with the same 2 pp cap and 10% recovery share.

Mean absolute error (MAE) uses uncapped percentage points (pp). Lower is better. Direction compares the forecast and outcome with the latest reported margin. The additional cases are included in the full sample.

| Method | MAE · 27 cases | Correct direction | MAE · 8 added cases | Correct direction · added |
| --- | ---: | ---: | ---: | ---: |
| Slow · 0.25 | 1.23242 | 21 | 1.49344 | 5 |
| Current · 1 | 1.23234 | 21 | 1.49463 | 5 |
| Fast · 2 | 1.23285 | 21 | 1.50055 | 5 |
| Adaptive mixture | 1.23246 | 21 | 1.49596 | 5 |
| Four-quarter mean | 1.10400 | 21 | 1.44361 | 5 |

## How much influence did each rate have?

Shares at the last issue date per company. The outstanding quarter contributes no error.

| Company | Issued | Target | Slow | Current | Fast |
| --- | --- | --- | ---: | ---: | ---: |
| TCS | 2026-04-10 | 2026-06-30 | 29.60% | 33.24% | 37.17% |
| HCLTECH | 2026-04-22 | 2026-06-30 | 34.74% | 33.34% | 31.92% |
| INFY | 2026-04-24 | 2026-06-30 | 34.29% | 33.30% | 32.41% |

We chose these settings after seeing the earlier results. This is a sensitivity analysis on three IT issuers. It provides no independent test of future accuracy. The dashboard retains its existing rate. No news signals enter this replay.

Reproduce with `python3 -m stocksml.rates`.
