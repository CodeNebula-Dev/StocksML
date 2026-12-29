# Three-company quarterly forecast comparison

[Mathematics and interpretation](../Docs/19-Quarterly-Forecasts.md) · [Study protocol](../research/Paper-Plan.md)

Each company has 15 consolidated releases from March 2023 through September 2026. Four quarters initialise the rules. Eleven targets from March 2024 through September 2026 are scored for each company. The final, ungraded December 2026 estimate is excluded.

Each cell is mean absolute error. Lower is better. W / T / L counts smaller, equal and larger adaptive misses versus equal weights before display rounding. The first forecast starts equal. Pooled rows give each of the 33 company-quarters one vote within a single target.

## Diluted EPS · ₹ per share

| Company | Last | Year ago | Mean | Equal | Adaptive | Adaptive − equal | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 1.7855 | 1.9818 | **1.3352** | 1.4405 | 1.4364 | -0.0041 | 8 / 1 / 2 |
| TCS | **2.3182** | 2.7845 | 2.4261 | 2.3269 | 2.3478 | +0.0209 | 5 / 1 / 5 |
| HCLTECH | 1.1255 | 1.5018 | **1.0852** | 1.1534 | 1.1512 | -0.0022 | 5 / 1 / 5 |
| Pooled | 1.7430 | 2.0894 | **1.6155** | 1.6403 | 1.6451 | +0.0049 | 18 / 3 / 12 |

Of 33 actuals, 15 exceeded the highest rule estimate and 4 fell below the lowest. Positive weights summing to one keep the forecast inside that range.

### Individual forecasts

| Company | Quarter end | Issued at study cutoff | Last | Year ago | Mean | Equal | Adaptive | Actual | Adaptive absolute error |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | [2026-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q2/documents/q2-and-h1-fy27-financial-results-auditorsreports.pdf#page=12) | 2026-07-24 | 19.1700 | 17.7400 | 18.5075 | 18.4725 | 18.4920 | 19.3000 | 0.8080 |
| INFY | [2026-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q1/documents/q1-fy27-financial-results-auditorsreports.pdf#page=12) | 2026-04-24 | 20.9800 | 16.6800 | 17.8850 | 18.5150 | 18.4406 | 19.1700 | 0.7294 |
| INFY | [2026-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q4/documents/q4-and-12m-fy26-financial-results-auditorsreports.pdf#page=13) | 2026-01-16 | 16.1400 | 16.9400 | 16.8750 | 16.6517 | 16.6670 | 20.9800 | 4.3130 |
| INFY | [2025-12-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q3/documents/q3-and-9m-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-10-17 | 17.7400 | 16.3900 | 16.9375 | 17.0225 | 17.0649 | 16.1400 | 0.9249 |
| INFY | [2025-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q2/documents/q2-and-h1-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-07-24 | 16.6800 | 15.6800 | 16.4225 | 16.2608 | 16.3091 | 17.7400 | 1.4309 |
| INFY | [2025-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q1/documents/q1-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-04-21 | 16.9400 | 15.3500 | 16.0900 | 16.1267 | 16.1392 | 16.6800 | 0.5408 |
| INFY | [2025-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12) | 2025-01-17 | 16.3900 | 19.2200 | 16.6600 | 17.4233 | 17.3939 | 16.9400 | 0.4539 |
| INFY | [2024-12-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q3/documents/q3-and-9m-fy25-financial-results-auditorsreports.pdf#page=12) | 2024-10-18 | 15.6800 | 14.7400 | 16.2475 | 15.5558 | 15.5669 | 16.3900 | 0.8231 |
| INFY | [2024-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q2/documents/q2-and-h1-fy25-financial-results-auditorsreports.pdf#page=12) | 2024-07-19 | 15.3500 | 14.9900 | 16.0750 | 15.4717 | 15.4959 | 15.6800 | 0.1841 |
| INFY | [2024-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1/documents/q1-fy25-financial-results-auditorsreports.pdf#page=11) | 2024-04-19 | 19.2200 | 14.3500 | 15.8250 | 16.4650 | 16.4631 | 15.3500 | 1.1131 |
| INFY | [2024-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q4/documents/q4-and-12m-fy24-financial-results-auditorsreports.pdf#page=13) | 2024-01-12 | 14.7400 | 14.7700 | 14.7125 | 14.7408 | 14.7408 | 19.2200 | 4.4792 |
| TCS | [2026-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-07-10 | 36.9000 | 33.3700 | 34.4100 | 34.8933 | 34.8658 | 38.3700 | 3.5042 |
| TCS | [2026-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-04-10 | 37.9200 | 35.2700 | 34.0025 | 35.7308 | 35.6145 | 36.9000 | 1.2855 |
| TCS | [2026-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-01-13 | 29.4500 | 33.7900 | 32.9700 | 32.0700 | 31.9659 | 37.9200 | 5.9541 |
| TCS | [2025-12-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-10-10 | 33.3700 | 34.2100 | 34.1600 | 33.9133 | 33.9018 | 29.4500 | 4.4518 |
| TCS | [2025-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-07-11 | 35.2700 | 32.9200 | 34.0475 | 34.0792 | 34.1748 | 33.3700 | 0.8048 |
| TCS | [2025-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-04-11 | 33.7900 | 33.2800 | 33.5500 | 33.5400 | 33.5611 | 35.2700 | 1.7089 |
| TCS | [2025-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-01-10 | 34.2100 | 34.3700 | 33.6950 | 34.0917 | 34.0734 | 33.7900 | 0.2834 |
| TCS | [2024-12-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-10-11 | 32.9200 | 30.2900 | 32.7150 | 31.9750 | 32.0464 | 34.2100 | 2.1636 |
| TCS | [2024-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-07-12 | 33.2800 | 31.0000 | 32.2350 | 32.1717 | 32.1967 | 32.9200 | 0.7233 |
| TCS | [2024-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-04-15 | 34.3700 | 30.2600 | 31.4800 | 32.0367 | 32.0030 | 33.2800 | 1.2770 |
| TCS | [2024-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-01-12 | 30.2900 | 31.1400 | 30.6725 | 30.7008 | 30.7008 | 34.3700 | 3.6692 |
| HCLTECH | [2026-09-30](https://www.hcltech.com/sites/default/files/documents/investor-reports/FinancialResults_4.pdf#page=2) | 2026-07-14 | 17.0600 | 15.6100 | 16.0700 | 16.2467 | 16.2955 | 18.9300 | 2.6345 |
| HCLTECH | [2026-06-30](https://www.hcltech.com/sites/default/files/documents/investor-reports/Un-audited-Financial-Results-for-the-quarter-ended-June-30-2026.pdf#page=2) | 2026-04-22 | 16.5600 | 14.1700 | 15.3475 | 15.3592 | 15.3521 | 17.0600 | 1.7079 |
| HCLTECH | [2026-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-04/audited-financial-results-for-the-quarter-ended-march-31-2026.pdf#page=2) | 2026-01-13 | 15.0500 | 15.8800 | 15.1775 | 15.3692 | 15.3402 | 16.5600 | 1.2198 |
| HCLTECH | [2025-12-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2025.pdf#page=2) | 2025-10-14 | 15.6100 | 16.9300 | 15.6475 | 16.0625 | 16.0454 | 15.0500 | 0.9954 |
| HCLTECH | [2025-09-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-11/Audited-Financial-Results-for-the-quarter-ended-September-30-2025%20%281%29.pdf#page=2) | 2025-07-15 | 14.1700 | 15.6100 | 15.6475 | 15.1425 | 15.1437 | 15.6100 | 0.4663 |
| HCLTECH | [2025-06-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-07/audited-financial-results-for-the-quarter-ended-June-30-2025.pdf#page=2) | 2025-04-23 | 15.8800 | 15.6900 | 16.0275 | 15.8658 | 15.8810 | 14.1700 | 1.7110 |
| HCLTECH | [2025-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2025.pdf#page=2) | 2025-01-14 | 16.9300 | 14.6900 | 15.7300 | 15.7833 | 15.8339 | 15.8800 | 0.0461 |
| HCLTECH | [2024-12-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2024.pdf#page=2) | 2024-10-15 | 15.6100 | 16.0300 | 15.5050 | 15.7150 | 15.6904 | 16.9300 | 1.2396 |
| HCLTECH | [2024-09-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-10/audited-financial-results-for-the-quarter-ended-september-30-2024.pdf#page=2) | 2024-07-15 | 15.6900 | 14.1300 | 15.1350 | 14.9850 | 15.0055 | 15.6100 | 0.6045 |
| HCLTECH | [2024-06-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-07/Audited-Financial-Results-for-the-quarter-ended-June-30-2024.pdf#page=2) | 2024-04-29 | 14.6900 | 13.0300 | 14.4700 | 14.0633 | 14.0254 | 15.6900 | 1.6646 |
| HCLTECH | [2024-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2024.pdf#page=2) | 2024-01-15 | 16.0300 | 14.6900 | 14.4700 | 15.0633 | 15.0633 | 14.6900 | 0.3733 |

## Revenue from operations · ₹ crore

| Company | Last | Year ago | Mean | Equal | Adaptive | Adaptive − equal | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | **1263.3636** | 3286.0909 | 2211.6591 | 2173.6439 | 2058.6204 | -115.0236 | 8 / 1 / 2 |
| TCS | **1387.3636** | 4039.0909 | 2770.0000 | 2664.8788 | 2559.6695 | -105.2093 | 8 / 1 / 2 |
| HCLTECH | **732.5455** | 2730.1818 | 1705.7500 | 1696.0379 | 1547.7936 | -148.2443 | 10 / 1 / 0 |
| Pooled | **1127.7576** | 3351.7879 | 2229.1364 | 2178.1869 | 2055.3612 | -122.8257 | 26 / 3 / 4 |

Of 33 actuals, 28 exceeded the highest rule estimate and 0 fell below the lowest. Positive weights summing to one keep the forecast inside that range.

### Individual forecasts

| Company | Quarter end | Issued at study cutoff | Last | Year ago | Mean | Equal | Adaptive | Actual | Adaptive absolute error |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | [2026-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q2/documents/q2-and-h1-fy27-financial-results-auditorsreports.pdf#page=12) | 2026-07-24 | 48211.0000 | 44490.0000 | 46145.5000 | 46282.1667 | 46661.2819 | 49244.0000 | 2582.7181 |
| INFY | [2026-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q1/documents/q1-fy27-financial-results-auditorsreports.pdf#page=12) | 2026-04-24 | 46402.0000 | 42279.0000 | 44662.5000 | 44447.8333 | 44791.3087 | 48211.0000 | 3419.6913 |
| INFY | [2026-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q4/documents/q4-and-12m-fy26-financial-results-auditorsreports.pdf#page=13) | 2026-01-16 | 45479.0000 | 40925.0000 | 43293.2500 | 43232.4167 | 43501.5535 | 46402.0000 | 2900.4465 |
| INFY | [2025-12-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q3/documents/q3-and-9m-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-10-17 | 44490.0000 | 41764.0000 | 42364.5000 | 42872.8333 | 42987.5840 | 45479.0000 | 2491.4160 |
| INFY | [2025-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q2/documents/q2-and-h1-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-07-24 | 42279.0000 | 40986.0000 | 41488.5000 | 41584.5000 | 41633.1029 | 44490.0000 | 2856.8971 |
| INFY | [2025-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q1/documents/q1-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-04-21 | 40925.0000 | 39315.0000 | 40747.5000 | 40329.1667 | 40381.8506 | 42279.0000 | 1897.1494 |
| INFY | [2025-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12) | 2025-01-17 | 41764.0000 | 37923.0000 | 39997.0000 | 39894.6667 | 39957.1931 | 40925.0000 | 967.8069 |
| INFY | [2024-12-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q3/documents/q3-and-9m-fy25-financial-results-auditorsreports.pdf#page=12) | 2024-10-18 | 40986.0000 | 38821.0000 | 39261.2500 | 39689.4167 | 39686.8643 | 41764.0000 | 2077.1357 |
| INFY | [2024-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q2/documents/q2-and-h1-fy25-financial-results-auditorsreports.pdf#page=12) | 2024-07-19 | 39315.0000 | 38994.0000 | 38763.2500 | 39024.0833 | 39019.9573 | 40986.0000 | 1966.0427 |
| INFY | [2024-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1/documents/q1-fy25-financial-results-auditorsreports.pdf#page=11) | 2024-04-19 | 37923.0000 | 37933.0000 | 38417.7500 | 38091.2500 | 38092.8962 | 39315.0000 | 1222.1038 |
| INFY | [2024-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q4/documents/q4-and-12m-fy24-financial-results-auditorsreports.pdf#page=13) | 2024-01-12 | 38821.0000 | 37441.0000 | 38297.2500 | 38186.4167 | 38186.4167 | 37923.0000 | 263.4167 |
| TCS | [2026-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-07-10 | 72275.0000 | 65799.0000 | 68964.7500 | 69012.9167 | 69503.7631 | 73188.0000 | 3684.2369 |
| TCS | [2026-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-04-10 | 70698.0000 | 63437.0000 | 66755.2500 | 66963.4167 | 67314.6043 | 72275.0000 | 4960.3957 |
| TCS | [2026-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-01-13 | 67087.0000 | 64479.0000 | 65200.5000 | 65588.8333 | 65693.5691 | 70698.0000 | 5004.4309 |
| TCS | [2025-12-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-10-10 | 65799.0000 | 63973.0000 | 64422.0000 | 64731.3333 | 64793.6163 | 67087.0000 | 2293.3837 |
| TCS | [2025-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-07-11 | 63437.0000 | 64259.0000 | 64037.0000 | 63911.0000 | 63875.9287 | 65799.0000 | 1923.0713 |
| TCS | [2025-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-04-11 | 64479.0000 | 62613.0000 | 63831.0000 | 63641.0000 | 63732.3580 | 63437.0000 | 295.3580 |
| TCS | [2025-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-01-10 | 63973.0000 | 61237.0000 | 63020.5000 | 62743.5000 | 62853.0458 | 64479.0000 | 1625.9542 |
| TCS | [2024-12-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-10-11 | 64259.0000 | 60583.0000 | 62173.0000 | 62338.3333 | 62443.9841 | 63973.0000 | 1529.0159 |
| TCS | [2024-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-07-12 | 62613.0000 | 59692.0000 | 61031.2500 | 61112.0833 | 61158.1887 | 64259.0000 | 3100.8113 |
| TCS | [2024-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-04-15 | 61237.0000 | 59381.0000 | 60223.2500 | 60280.4167 | 60293.7937 | 62613.0000 | 2319.2063 |
| TCS | [2024-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-01-12 | 60583.0000 | 59162.0000 | 59704.5000 | 59816.5000 | 59816.5000 | 61237.0000 | 1420.5000 |
| HCLTECH | [2026-09-30](https://www.hcltech.com/sites/default/files/documents/investor-reports/FinancialResults_4.pdf#page=2) | 2026-07-14 | 34579.0000 | 31942.0000 | 33593.5000 | 33371.5000 | 33715.4629 | 35620.0000 | 1904.5371 |
| HCLTECH | [2026-06-30](https://www.hcltech.com/sites/default/files/documents/investor-reports/Un-audited-Financial-Results-for-the-quarter-ended-June-30-2026.pdf#page=2) | 2026-04-22 | 33981.0000 | 30349.0000 | 32536.0000 | 32288.6667 | 32696.3277 | 34579.0000 | 1882.6723 |
| HCLTECH | [2026-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-04/audited-financial-results-for-the-quarter-ended-march-31-2026.pdf#page=2) | 2026-01-13 | 33872.0000 | 30246.0000 | 31602.2500 | 31906.7500 | 32237.2298 | 33981.0000 | 1743.7702 |
| HCLTECH | [2025-12-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2025.pdf#page=2) | 2025-10-14 | 31942.0000 | 29890.0000 | 30606.7500 | 30812.9167 | 30973.3428 | 33872.0000 | 2898.6572 |
| HCLTECH | [2025-09-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-11/Audited-Financial-Results-for-the-quarter-ended-September-30-2025%20%281%29.pdf#page=2) | 2025-07-15 | 30349.0000 | 28862.0000 | 29836.7500 | 29682.5833 | 29786.1739 | 31942.0000 | 2155.8261 |
| HCLTECH | [2025-06-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-07/audited-financial-results-for-the-quarter-ended-June-30-2025.pdf#page=2) | 2025-04-23 | 30246.0000 | 28057.0000 | 29263.7500 | 29188.9167 | 29306.6944 | 30349.0000 | 1042.3056 |
| HCLTECH | [2025-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2025.pdf#page=2) | 2025-01-14 | 29890.0000 | 28499.0000 | 28827.0000 | 29072.0000 | 29131.9041 | 30246.0000 | 1114.0959 |
| HCLTECH | [2024-12-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2024.pdf#page=2) | 2024-10-15 | 28862.0000 | 28446.0000 | 28466.0000 | 28591.3333 | 28608.3043 | 29890.0000 | 1281.6957 |
| HCLTECH | [2024-09-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-10/audited-financial-results-for-the-quarter-ended-september-30-2024.pdf#page=2) | 2024-07-15 | 28057.0000 | 26672.0000 | 27918.5000 | 27549.1667 | 27594.1663 | 28862.0000 | 1267.8337 |
| HCLTECH | [2024-06-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-07/Audited-Financial-Results-for-the-quarter-ended-June-30-2024.pdf#page=2) | 2024-04-29 | 28499.0000 | 26296.0000 | 27478.2500 | 27424.4167 | 27469.3306 | 28057.0000 | 587.6694 |
| HCLTECH | [2024-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2024.pdf#page=2) | 2024-01-15 | 28446.0000 | 26606.0000 | 27005.0000 | 27352.3333 | 27352.3333 | 28499.0000 | 1146.6667 |

## Net profit attributable to owners · ₹ crore

| Company | Last | Year ago | Mean | Equal | Adaptive | Adaptive − equal | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 729.7273 | 775.6364 | **522.1591** | 568.4167 | 566.9130 | -1.5036 | 8 / 1 / 2 |
| TCS | 830.1818 | 964.3636 | 851.0455 | **815.6061** | 824.1863 | +8.5802 | 5 / 1 / 5 |
| HCLTECH | 306.1818 | 407.1818 | **294.4773** | 312.9621 | 312.4116 | -0.5505 | 5 / 1 / 5 |
| Pooled | 622.0303 | 715.7273 | **555.8939** | 565.6616 | 567.8370 | +2.1754 | 18 / 3 / 12 |

Of 33 actuals, 15 exceeded the highest rule estimate and 4 fell below the lowest. Positive weights summing to one keep the forecast inside that range.

### Individual forecasts

| Company | Quarter end | Issued at study cutoff | Last | Year ago | Mean | Equal | Adaptive | Actual | Adaptive absolute error |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | [2026-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q2/documents/q2-and-h1-fy27-financial-results-auditorsreports.pdf#page=12) | 2026-07-24 | 7769.0000 | 7364.0000 | 7572.0000 | 7568.3333 | 7570.1464 | 7823.0000 | 252.8536 |
| INFY | [2026-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q1/documents/q1-fy27-financial-results-auditorsreports.pdf#page=12) | 2026-04-24 | 8501.0000 | 6921.0000 | 7360.0000 | 7594.0000 | 7563.3754 | 7769.0000 | 205.6246 |
| INFY | [2026-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q4/documents/q4-and-12m-fy26-financial-results-auditorsreports.pdf#page=13) | 2026-01-16 | 6654.0000 | 7033.0000 | 6993.0000 | 6893.3333 | 6899.9191 | 8501.0000 | 1601.0809 |
| INFY | [2025-12-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q3/documents/q3-and-9m-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-10-17 | 7364.0000 | 6806.0000 | 7031.0000 | 7067.0000 | 7084.4192 | 6654.0000 | 430.4192 |
| INFY | [2025-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q2/documents/q2-and-h1-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-07-24 | 6921.0000 | 6506.0000 | 6816.5000 | 6747.8333 | 6768.1633 | 7364.0000 | 595.8367 |
| INFY | [2025-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q1/documents/q1-fy26-financial-results-auditorsreports.pdf#page=13) | 2025-04-21 | 7033.0000 | 6368.0000 | 6678.2500 | 6693.0833 | 6698.5783 | 6921.0000 | 222.4217 |
| INFY | [2025-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12) | 2025-01-17 | 6806.0000 | 7969.0000 | 6912.2500 | 7229.0833 | 7215.2361 | 7033.0000 | 182.2361 |
| INFY | [2024-12-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q3/documents/q3-and-9m-fy25-financial-results-auditorsreports.pdf#page=12) | 2024-10-18 | 6506.0000 | 6106.0000 | 6737.2500 | 6449.7500 | 6454.7023 | 6806.0000 | 351.2977 |
| INFY | [2024-09-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q2/documents/q2-and-h1-fy25-financial-results-auditorsreports.pdf#page=12) | 2024-07-19 | 6368.0000 | 6212.0000 | 6663.7500 | 6414.5833 | 6424.4524 | 6506.0000 | 81.5476 |
| INFY | [2024-06-30](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1/documents/q1-fy25-financial-results-auditorsreports.pdf#page=11) | 2024-04-19 | 7969.0000 | 5945.0000 | 6558.0000 | 6824.0000 | 6822.3085 | 6368.0000 | 454.3085 |
| INFY | [2024-03-31](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q4/documents/q4-and-12m-fy24-financial-results-auditorsreports.pdf#page=13) | 2024-01-12 | 6106.0000 | 6128.0000 | 6097.7500 | 6110.5833 | 6110.5833 | 7969.0000 | 1858.4167 |
| TCS | [2026-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-07-10 | 13349.0000 | 12075.0000 | 12449.7500 | 12624.5833 | 12609.0510 | 13884.0000 | 1274.9490 |
| TCS | [2026-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2026-27/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-04-10 | 13718.0000 | 12760.0000 | 12302.5000 | 12926.8333 | 12880.1913 | 13349.0000 | 468.8087 |
| TCS | [2026-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2026-01-13 | 10657.0000 | 12224.0000 | 11929.0000 | 11603.3333 | 11574.5872 | 13718.0000 | 2143.4128 |
| TCS | [2025-12-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-10-10 | 12075.0000 | 12380.0000 | 12359.7500 | 12271.5833 | 12269.2647 | 10657.0000 | 1612.2647 |
| TCS | [2025-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-07-11 | 12760.0000 | 11909.0000 | 12318.2500 | 12329.0833 | 12357.8640 | 12075.0000 | 282.8640 |
| TCS | [2025-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-04-11 | 12224.0000 | 12040.0000 | 12138.2500 | 12134.0833 | 12140.3268 | 12760.0000 | 619.6732 |
| TCS | [2025-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2025-01-10 | 12380.0000 | 12434.0000 | 12190.7500 | 12334.9167 | 12328.7934 | 12224.0000 | 104.7934 |
| TCS | [2024-12-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q3/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-10-11 | 11909.0000 | 11058.0000 | 11860.2500 | 11609.0833 | 11626.8655 | 12380.0000 | 753.1345 |
| TCS | [2024-09-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q2/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-07-12 | 12040.0000 | 11342.0000 | 11718.5000 | 11700.1667 | 11705.0632 | 11909.0000 | 203.9368 |
| TCS | [2024-06-30](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2024-25/q1/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-04-15 | 12434.0000 | 11074.0000 | 11477.0000 | 11661.6667 | 11649.6216 | 12040.0000 | 390.3784 |
| TCS | [2024-03-31](https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/q4/IND%20AS/Consolidated%20and%20Standalone.pdf#page=1) | 2024-01-12 | 11058.0000 | 11392.0000 | 11216.5000 | 11222.1667 | 11222.1667 | 12434.0000 | 1211.8333 |
| HCLTECH | [2026-09-30](https://www.hcltech.com/sites/default/files/documents/investor-reports/FinancialResults_4.pdf#page=2) | 2026-07-14 | 4624.0000 | 4235.0000 | 4355.7500 | 4404.9167 | 4417.6338 | 5132.0000 | 714.3662 |
| HCLTECH | [2026-06-30](https://www.hcltech.com/sites/default/files/documents/investor-reports/Un-audited-Financial-Results-for-the-quarter-ended-June-30-2026.pdf#page=2) | 2026-04-22 | 4488.0000 | 3843.0000 | 4160.5000 | 4163.8333 | 4161.6168 | 4624.0000 | 462.3832 |
| HCLTECH | [2026-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-04/audited-financial-results-for-the-quarter-ended-march-31-2026.pdf#page=2) | 2026-01-13 | 4076.0000 | 4307.0000 | 4115.2500 | 4166.0833 | 4158.2348 | 4488.0000 | 329.7652 |
| HCLTECH | [2025-12-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2026-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2025.pdf#page=2) | 2025-10-14 | 4235.0000 | 4591.0000 | 4244.0000 | 4356.6667 | 4351.9131 | 4076.0000 | 275.9131 |
| HCLTECH | [2025-09-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-11/Audited-Financial-Results-for-the-quarter-ended-September-30-2025%20%281%29.pdf#page=2) | 2025-07-15 | 3843.0000 | 4235.0000 | 4244.0000 | 4107.3333 | 4107.5587 | 4235.0000 | 127.4413 |
| HCLTECH | [2025-06-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-07/audited-financial-results-for-the-quarter-ended-June-30-2025.pdf#page=2) | 2025-04-23 | 4307.0000 | 4257.0000 | 4347.5000 | 4303.8333 | 4307.9176 | 3843.0000 | 464.9176 |
| HCLTECH | [2025-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2025.pdf#page=2) | 2025-01-14 | 4591.0000 | 3986.0000 | 4267.2500 | 4281.4167 | 4295.2205 | 4307.0000 | 11.7795 |
| HCLTECH | [2024-12-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2024.pdf#page=2) | 2024-10-15 | 4235.0000 | 4350.0000 | 4207.0000 | 4264.0000 | 4257.2439 | 4591.0000 | 333.7561 |
| HCLTECH | [2024-09-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-10/audited-financial-results-for-the-quarter-ended-september-30-2024.pdf#page=2) | 2024-07-15 | 4257.0000 | 3832.0000 | 4106.2500 | 4065.0833 | 4070.7985 | 4235.0000 | 164.2015 |
| HCLTECH | [2024-06-30](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-07/Audited-Financial-Results-for-the-quarter-ended-June-30-2024.pdf#page=2) | 2024-04-29 | 3986.0000 | 3534.0000 | 3925.5000 | 3815.1667 | 3804.9127 | 4257.0000 | 452.0873 |
| HCLTECH | [2024-03-31](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-04/Audited-Financial-Results-for-the-quarter-and-year-ended-March-31-2024.pdf#page=2) | 2024-01-15 | 4350.0000 | 3983.0000 | 3924.7500 | 4085.9167 | 4085.9167 | 3986.0000 | 99.9167 |

## Reproduction

Run `python3 -m stocksml.comparison` in the project directory. The replay uses temporary databases. Quarter-end links identify the disclosed outcomes. The [input register](../research/References.md) and the methods note explain the dates and units. Three related companies with overlapping windows provide descriptive comparisons only.
