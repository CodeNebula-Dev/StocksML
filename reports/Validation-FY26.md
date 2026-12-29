# FY26 · Does adapting the weights help?

[Methods](../Docs/12-Dynamic-Weights-and-GARCH.md) · [Source register](../research/References.md) · [Original pilot](Adaptive-2026-04-24.md)

Replayed 39 filings for INFY, TCS and HCLTECH through 2026-04-24 at 18:00 IST. All original events match. Each of the 8 added statements agrees with both its prior quarter and year-ago comparison for revenue and owner profit.

## Matched absolute errors

Mean absolute error in percentage points (pp) of next-quarter owner margin. Lower is better. Each row compares the same company-quarters. The delta is adaptive minus equal, using the same three experts including persistence. A negative delta favours adaptation. The two seasonal columns replace persistence with the same quarter last year.

| Sample | Scored | Four-quarter mean | Equal | Adaptive | Delta (pp) | Seasonal equal | Seasonal adaptive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen pilot | 19 | 0.9610 | 1.1245 | 1.1219 | -0.00262 | 1.0523 | 1.0839 |
| Added FY26 | 8 | 1.4436 | 1.4938 | 1.4946 | +0.00087 | 1.4596 | 1.4700 |
| HCLTECH | 9 | 0.8644 | 0.9456 | 0.9596 | +0.01398 | 0.9037 | 0.9376 |
| INFY | 9 | 1.4038 | 1.5429 | 1.5586 | +0.01568 | 1.4544 | 1.5360 |
| TCS | 9 | 1.0438 | 1.2133 | 1.1788 | -0.03442 | 1.1608 | 1.1214 |
| Expanded | 27 | 1.1040 | 1.2339 | 1.2323 | -0.00158 | 1.1730 | 1.1983 |

## Direction and size

Direction uses the sign of the change from the latest known margin with no tolerance band. The dashboard uses a different target and a separate ledger.

| Rule | Correct direction | Mean absolute error (pp) |
| --- | ---: | ---: |
| Repeat latest | 0/27 | 1.5427 |
| Four-quarter mean | 21/27 | 1.1040 |
| Equal with persistence | 21/27 | 1.2339 |
| Adaptive with persistence | 21/27 | 1.2323 |
| Equal with seasonal rule | 20/27 | 1.1730 |
| Adaptive with seasonal rule | 20/27 | 1.1983 |

## 8 additional outcomes

The first two June forecasts already existed in the original pilot. Later forecasts use only results eligible by their issue dates. Errors below are absolute.

| Company | Issued | Target | Graded | Forecast | Actual | Adaptive error (pp) | Equal error (pp) |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| TCS | 2025-04-11 | 2025-06-30 | 2025-07-11 | 19.0476% | 20.1144% | 1.0669 | 1.0674 |
| HCLTECH | 2025-04-23 | 2025-06-30 | 2025-07-15 | 14.5494% | 12.6627% | 1.8867 | 1.7850 |
| TCS | 2025-07-11 | 2025-09-30 | 2025-10-10 | 19.7263% | 18.3513% | 1.3750 | 1.4714 |
| HCLTECH | 2025-07-15 | 2025-09-30 | 2025-10-14 | 13.9623% | 13.2584% | 0.7039 | 0.5982 |
| HCLTECH | 2025-10-14 | 2025-12-31 | 2026-01-13 | 13.5234% | 12.0335% | 1.4898 | 1.4321 |
| TCS | 2025-10-10 | 2025-12-31 | 2026-01-13 | 19.0619% | 15.8853% | 3.1766 | 3.0804 |
| TCS | 2026-01-13 | 2026-03-31 | 2026-04-10 | 17.9636% | 19.4037% | 1.4401 | 1.6801 |
| HCLTECH | 2026-01-13 | 2026-03-31 | 2026-04-22 | 12.3893% | 13.2074% | 0.8181 | 0.8355 |

This is a retrospective development sample from three IT companies. No tuning was performed for the extension. No independent holdout or stock-return claim follows. The 3 pending cases have no effect on these averages.

Regenerate from the repository root with `python3 -m stocksml.validation`. For the full event history use `python3 -m stocksml.learn --as-of 2026-04-24 --feed research/filings-fy26.csv --json`.
