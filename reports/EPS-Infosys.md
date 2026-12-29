# Infosys · historical diluted EPS replay

[Method and definitions](../Docs/18-Adaptive-EPS.md) · [Filing register](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/eps-filings.csv)

15 quarterly filings · 11 graded · 1 pending in this archive.
All amounts are ₹ per share. Each estimate uses only previously eligible results. The last pending row reflects the archive cutoff. These are simulated decisions.

| Target | Last | Year ago | Mean | Equal | Adaptive | Reported | Absolute error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024-03-31 | 14.740 | 14.770 | 14.712 | 14.741 | 14.741 | 19.22 | 4.479 |
| 2024-06-30 | 19.220 | 14.350 | 15.825 | 16.465 | 16.463 | 15.35 | 1.113 |
| 2024-09-30 | 15.350 | 14.990 | 16.075 | 15.472 | 15.496 | 15.68 | 0.184 |
| 2024-12-31 | 15.680 | 14.740 | 16.248 | 15.556 | 15.567 | 16.39 | 0.823 |
| 2025-03-31 | 16.390 | 19.220 | 16.660 | 17.423 | 17.394 | 16.94 | 0.454 |
| 2025-06-30 | 16.940 | 15.350 | 16.090 | 16.127 | 16.139 | 16.68 | 0.541 |
| 2025-09-30 | 16.680 | 15.680 | 16.422 | 16.261 | 16.309 | 17.74 | 1.431 |
| 2025-12-31 | 17.740 | 16.390 | 16.938 | 17.022 | 17.065 | 16.14 | 0.925 |
| 2026-03-31 | 16.140 | 16.940 | 16.875 | 16.652 | 16.667 | 20.98 | 4.313 |
| 2026-06-30 | 20.980 | 16.680 | 17.885 | 18.515 | 18.441 | 19.17 | 0.729 |
| 2026-09-30 | 19.170 | 17.740 | 18.508 | 18.472 | 18.492 | 19.30 | 0.808 |
| 2026-12-31 | 19.300 | 16.140 | 18.898 | 18.112 | 18.304 | — | — |
| **Mean absolute error** | 1.7855 | 1.9818 | 1.3352 | 1.4405 | 1.4364 | — | — |

One company and a small set of quarters cannot establish future skill. Reproduce with `python3 -m stocksml.eps`.

## Sources

- [2023-03-31 · ₹14.77](https://www.infosys.com/investors/reports-filings/quarterly-results/2022-2023/q4/documents/q4-and-12m-fy23-financial-results-auditorsreports.pdf#page=12) · Eligible 2023-04-17
- [2023-06-30 · ₹14.35](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q1/documents/q1-fy24-financial-results-auditorsreports.pdf#page=12) · Eligible 2023-07-21
- [2023-09-30 · ₹14.99](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q2/documents/q2-and-h1-fy24-financial-results-auditorsreports.pdf#page=12) · Eligible 2023-10-13
- [2023-12-31 · ₹14.74](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q3/documents/q3-and-9m-fy24-financial-results-auditorsreports.pdf#page=13) · Eligible 2024-01-12
- [2024-03-31 · ₹19.22](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q4/documents/q4-and-12m-fy24-financial-results-auditorsreports.pdf#page=13) · Eligible 2024-04-19
- [2024-06-30 · ₹15.35](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1/documents/q1-fy25-financial-results-auditorsreports.pdf#page=11) · Eligible 2024-07-19
- [2024-09-30 · ₹15.68](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q2/documents/q2-and-h1-fy25-financial-results-auditorsreports.pdf#page=12) · Eligible 2024-10-18
- [2024-12-31 · ₹16.39](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q3/documents/q3-and-9m-fy25-financial-results-auditorsreports.pdf#page=12) · Eligible 2025-01-17
- [2025-03-31 · ₹16.94](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12) · Eligible 2025-04-21
- [2025-06-30 · ₹16.68](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q1/documents/q1-fy26-financial-results-auditorsreports.pdf#page=13) · Eligible 2025-07-24
- [2025-09-30 · ₹17.74](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q2/documents/q2-and-h1-fy26-financial-results-auditorsreports.pdf#page=13) · Eligible 2025-10-17
- [2025-12-31 · ₹16.14](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q3/documents/q3-and-9m-fy26-financial-results-auditorsreports.pdf#page=13) · Eligible 2026-01-16
- [2026-03-31 · ₹20.98](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q4/documents/q4-and-12m-fy26-financial-results-auditorsreports.pdf#page=13) · Eligible 2026-04-24
- [2026-06-30 · ₹19.17](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q1/documents/q1-fy27-financial-results-auditorsreports.pdf#page=12) · Eligible 2026-07-24
- [2026-09-30 · ₹19.30](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q2/documents/q2-and-h1-fy27-financial-results-auditorsreports.pdf#page=12) · Eligible 2026-10-26
