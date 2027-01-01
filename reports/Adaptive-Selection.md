# Adaptive selection and prediction ranges

[Algorithm and worked example](../Docs/25-Adaptive-Selection-and-Uncertainty.md) · [Shared model comparison](Shared-Forecasts.md)

Run `python3 -m stocksml.selection_study` offline. Six companies, first releases through 2026-09-30, register cutoff 2026-11-30. Each trial starts empty. Outcomes count only once eligible on the forecast date. The archive contains no private tracker results.

Point columns show mean absolute error. Equal averages the listed models. Leader uses the lowest past penalty, averaging ties. Blend uses all learned weights. W / T / L counts smaller, equal and larger misses for Blend against the named reference. The All row gives every forecast equal weight. A large issuer can dominate rupee errors.

Ranges target 80%. The interval score adds ten times the distance missed to the width. Lower error and interval score are better. Compare within a measure. Dates and issuers overlap across experiments, so counts cannot be added as independent evidence.

## Four or more consecutive quarters

Reference for W / T / L is Fixed rate. Trend and seasonality is the Patterns trial. Revenue trend extrapolates the mean of the last three changes. The owner-margin experiment is historical only and compares numerical margins without news.

### Diluted EPS · ₹ per share

Mean influence at issue · Trend and seasonality 21.87% · Repeat last 20.31% · Variable rate 19.60% · Fixed rate 19.60% · Shared 18.62%

| Company | n | Repeat last | Fixed rate | Variable rate | Trend and seasonality | Shared | Equal | Leader | Blend | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 11 | 1.7855 | 1.4364 | 1.4364 | 1.4779 | 1.8187 | 1.4384 | 1.4561 | 1.4004 | 7 / 0 / 4 |
| TCS | 11 | 2.3182 | 2.3478 | 2.3478 | 2.1597 | 2.3949 | 2.0916 | 2.5432 | 2.1411 | 7 / 0 / 4 |
| HCLTECH | 11 | 1.1255 | 1.1512 | 1.1512 | 1.2163 | 1.1719 | 1.1384 | 1.3799 | 1.1643 | 6 / 0 / 5 |
| RELIANCE | 4 | 1.9850 | 1.8101 | 1.8100 | 1.9557 | 1.8623 | 1.7672 | 1.9614 | 1.7932 | 3 / 0 / 1 |
| SUNPHARMA | 11 | 1.6545 | 1.7505 | 1.7507 | 1.6973 | 1.6238 | 1.6570 | 1.8695 | 1.6777 | 6 / 0 / 5 |
| TATACONSUM | 4 | 0.2675 | 0.4687 | 0.4686 | 0.1257 | 0.2743 | 0.2253 | 0.2047 | 0.2166 | 4 / 0 / 0 |
| All | 52 | 1.6294 | 1.5896 | 1.5897 | 1.5459 | 1.6471 | 1.4913 | 1.7000 | 1.5050 | 33 / 0 / 19 |

Identical interval dates for all methods. 12 forecasts lacked nine earlier errors.

| Method | Inside / issued | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Repeat last | 29 / 40 | 72.5% | 4.7221 | 9.4800 |
| Fixed rate | 32 / 40 | 80.0% | 5.2770 | 8.1707 |
| Variable rate | 32 / 40 | 80.0% | 5.2734 | 8.1742 |
| Trend and seasonality | 31 / 40 | 77.5% | 5.0603 | 8.9260 |
| Shared | 30 / 40 | 75.0% | 5.0635 | 9.5363 |
| Equal | 31 / 40 | 77.5% | 4.4959 | 8.2476 |
| Leader | 29 / 40 | 72.5% | 4.3331 | 9.8769 |
| Blend | 30 / 40 | 75.0% | 4.3538 | 8.2306 |

### Revenue from operations · ₹ crore

Mean influence at issue · Trend and seasonality 24.46% · Shared 20.70% · Revenue trend 17.47% · Repeat last 17.26% · Variable rate 10.06% · Fixed rate 10.05%

| Company | n | Repeat last | Fixed rate | Variable rate | Trend and seasonality | Shared | Revenue trend | Equal | Leader | Blend | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 11 | 1,263.3636 | 2,058.6204 | 2,058.2702 | 1,015.8394 | 946.8160 | 946.1515 | 1,298.5425 | 990.9638 | 1,138.4535 | 9 / 0 / 2 |
| TCS | 11 | 1,387.3636 | 2,559.6695 | 2,559.5073 | 1,431.1373 | 1,019.9387 | 1,212.4848 | 1,540.3064 | 1,239.2662 | 1,352.8712 | 10 / 0 / 1 |
| HCLTECH | 11 | 732.5455 | 1,547.7936 | 1,547.2199 | 568.5741 | 595.3176 | 720.1212 | 808.6398 | 610.3005 | 671.2299 | 11 / 0 / 0 |
| RELIANCE | 4 | 18,490.7500 | 33,326.0844 | 33,324.8873 | 19,250.7674 | 13,507.3032 | 9,964.0000 | 21,025.2432 | 16,816.7969 | 17,505.2447 | 4 / 0 / 0 |
| SUNPHARMA | 11 | 714.9409 | 764.0042 | 763.8876 | 416.0701 | 629.8104 | 746.4648 | 641.6772 | 443.8315 | 618.8636 | 8 / 0 / 3 |
| TATACONSUM | 4 | 216.1775 | 407.7878 | 407.7432 | 132.6052 | 175.9179 | 167.3183 | 213.2641 | 132.6052 | 191.8715 | 4 / 0 / 0 |
| All | 52 | 2,305.9242 | 4,060.8933 | 4,060.5434 | 2,216.9485 | 1,727.7614 | 1,546.2062 | 2,541.0549 | 1,998.5690 | 2,161.2320 | 46 / 0 / 6 |

Identical interval dates for all methods. 12 forecasts lacked nine earlier errors.

| Method | Inside / issued | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Repeat last | 26 / 40 | 65.0% | 6,011.4037 | 11,372.9044 |
| Fixed rate | 23 / 40 | 57.5% | 7,749.1925 | 22,549.1249 |
| Variable rate | 23 / 40 | 57.5% | 7,748.8467 | 22,547.8523 |
| Trend and seasonality | 28 / 40 | 70.0% | 4,346.6351 | 13,883.6515 |
| Shared | 30 / 40 | 75.0% | 5,207.7763 | 9,113.9826 |
| Revenue trend | 33 / 40 | 82.5% | 5,793.7039 | 10,445.1889 |
| Equal | 26 / 40 | 65.0% | 5,589.2700 | 13,677.0859 |
| Leader | 28 / 40 | 70.0% | 4,386.2691 | 11,460.7980 |
| Blend | 29 / 40 | 72.5% | 5,581.1123 | 10,521.2026 |

### Net profit attributable to owners · ₹ crore

Mean influence at issue · Trend and seasonality 21.57% · Repeat last 20.13% · Variable rate 19.95% · Fixed rate 19.94% · Shared 18.42%

| Company | n | Repeat last | Fixed rate | Variable rate | Trend and seasonality | Shared | Equal | Leader | Blend | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 11 | 729.7273 | 566.9130 | 566.9027 | 617.8676 | 743.5768 | 586.7610 | 580.8592 | 571.0145 | 6 / 0 / 5 |
| TCS | 11 | 830.1818 | 824.1863 | 824.1879 | 776.2114 | 858.3468 | 751.7227 | 938.3444 | 762.2623 | 7 / 0 / 4 |
| HCLTECH | 11 | 306.1818 | 312.4116 | 312.4233 | 330.3708 | 318.9645 | 309.3490 | 375.1399 | 316.4529 | 6 / 0 / 5 |
| RELIANCE | 4 | 2,682.7500 | 2,449.6508 | 2,449.5769 | 2,646.2871 | 2,517.5770 | 2,391.5445 | 2,639.1477 | 2,426.2599 | 3 / 0 / 1 |
| SUNPHARMA | 11 | 397.0382 | 419.5007 | 419.5593 | 405.2089 | 389.8598 | 396.0535 | 448.7641 | 401.0316 | 6 / 0 / 5 |
| TATACONSUM | 4 | 26.1350 | 46.4789 | 46.4688 | 11.9067 | 26.1355 | 21.9203 | 22.2913 | 20.9857 | 4 / 0 / 0 |
| All | 52 | 687.1146 | 641.1086 | 641.1152 | 654.9812 | 684.4822 | 618.0117 | 700.3835 | 622.0645 | 32 / 0 / 20 |

Identical interval dates for all methods. 12 forecasts lacked nine earlier errors.

| Method | Inside / issued | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Repeat last | 29 / 40 | 72.5% | 1,859.8465 | 4,098.2862 |
| Fixed rate | 31 / 40 | 77.5% | 2,146.4726 | 3,664.7656 |
| Variable rate | 31 / 40 | 77.5% | 2,145.6027 | 3,665.2713 |
| Trend and seasonality | 31 / 40 | 77.5% | 2,060.3510 | 3,944.2629 |
| Shared | 30 / 40 | 75.0% | 1,997.8713 | 3,962.0284 |
| Equal | 31 / 40 | 77.5% | 1,776.3357 | 3,554.4566 |
| Leader | 30 / 40 | 75.0% | 1,799.3840 | 4,245.6118 |
| Blend | 30 / 40 | 75.0% | 1,740.5601 | 3,537.5968 |

### Owner margin · percentage points

Mean influence at issue · Fixed rate 29.98% · Variable rate 29.94% · Repeat last 20.34% · Trend and seasonality 19.73%

| Company | n | Repeat last | Fixed rate | Variable rate | Trend and seasonality | Equal | Leader | Blend | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 11 | 1.8889 | 1.3937 | 1.3944 | 1.5631 | 1.5600 | 1.3990 | 1.5109 | 3 / 0 / 8 |
| TCS | 11 | 1.3977 | 1.0784 | 1.0781 | 1.2781 | 1.2081 | 1.0884 | 1.1857 | 3 / 0 / 8 |
| HCLTECH | 11 | 0.9608 | 0.9420 | 0.9421 | 1.1698 | 0.9766 | 0.9916 | 0.9703 | 3 / 0 / 8 |
| RELIANCE | 4 | 0.8313 | 0.9647 | 0.9656 | 0.7634 | 0.8164 | 0.8350 | 0.8119 | 3 / 0 / 1 |
| SUNPHARMA | 11 | 2.2080 | 2.6570 | 2.6588 | 2.7243 | 2.5440 | 2.8025 | 2.5622 | 6 / 0 / 5 |
| TATACONSUM | 4 | 0.3468 | 0.2926 | 0.2926 | 0.3360 | 0.2633 | 0.2926 | 0.2719 | 3 / 0 / 1 |
| All | 52 | 1.4562 | 1.3810 | 1.3816 | 1.5093 | 1.4134 | 1.4155 | 1.4011 | 21 / 0 / 31 |

Identical interval dates for all methods. 12 forecasts lacked nine earlier errors.

| Method | Inside / issued | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Repeat last | 32 / 40 | 80.0% | 4.7821 | 8.6589 |
| Fixed rate | 33 / 40 | 82.5% | 4.7246 | 8.1903 |
| Variable rate | 33 / 40 | 82.5% | 4.7246 | 8.1911 |
| Trend and seasonality | 33 / 40 | 82.5% | 5.1567 | 8.5275 |
| Equal | 34 / 40 | 85.0% | 4.8506 | 7.9397 |
| Leader | 33 / 40 | 82.5% | 4.2959 | 8.2011 |
| Blend | 34 / 40 | 85.0% | 4.7673 | 7.8834 |

## Simulated one-filing starts

Reference for W / T / L is Shared. Each new case retains only one level. We withhold the issuer’s own selection scores and use previous errors at other companies. The issuer may have contributed peer information to those companies. Four early pairs per measure have no peer changes. This experiment reuses many full-history outcomes.

### Diluted EPS · ₹ per share

Mean influence at issue · Repeat last 53.88% · Shared 46.12%

| Company | n | Repeat last | Shared | Equal | Leader | Blend | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 13 | 1.5792 | 1.6292 | 1.5963 | 1.6443 | 1.5959 | 7 / 0 / 6 |
| TCS | 13 | 2.0731 | 2.2441 | 2.1586 | 2.2036 | 2.1545 | 8 / 0 / 5 |
| HCLTECH | 13 | 1.1831 | 1.1533 | 1.1682 | 1.1185 | 1.1662 | 5 / 0 / 8 |
| RELIANCE | 7 | 2.9600 | 2.8664 | 2.9132 | 2.8947 | 2.9122 | 2 / 0 / 5 |
| SUNPHARMA | 13 | 1.5615 | 1.5741 | 1.5678 | 1.5288 | 1.5644 | 8 / 0 / 5 |
| TATACONSUM | 7 | 0.3686 | 0.3447 | 0.3566 | 0.3610 | 0.3565 | 2 / 0 / 5 |
| All | 66 | 1.6130 | 1.6407 | 1.6253 | 1.6247 | 1.6233 | 32 / 0 / 34 |

Identical interval dates for all methods. 15 forecasts lacked nine earlier errors.

| Method | Inside / issued | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Repeat last | 39 / 51 | 76.5% | 5.8771 | 9.5851 |
| Shared | 39 / 51 | 76.5% | 6.1594 | 9.5440 |
| Equal | 39 / 51 | 76.5% | 6.0389 | 9.5452 |
| Leader | 39 / 51 | 76.5% | 5.9403 | 9.4423 |
| Blend | 39 / 51 | 76.5% | 6.0054 | 9.5393 |

### Revenue from operations · ₹ crore

Mean influence at issue · Shared 58.19% · Repeat last 41.81%

| Company | n | Repeat last | Shared | Equal | Leader | Blend | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 13 | 1,163.9231 | 913.5233 | 1,038.7232 | 904.8641 | 1,002.7774 | 4 / 0 / 9 |
| TCS | 13 | 1,266.3846 | 914.9268 | 1,064.4504 | 953.7908 | 1,013.8218 | 4 / 0 / 9 |
| HCLTECH | 13 | 785.2308 | 627.9073 | 686.1844 | 643.0720 | 673.4314 | 4 / 0 / 9 |
| RELIANCE | 7 | 17,260.2857 | 14,817.4984 | 16,038.8921 | 14,817.4984 | 15,698.7640 | 1 / 0 / 6 |
| SUNPHARMA | 13 | 638.7854 | 588.4530 | 613.6192 | 591.3990 | 607.2001 | 3 / 0 / 10 |
| TATACONSUM | 7 | 198.1500 | 164.4293 | 181.2896 | 164.4293 | 177.4906 | 1 / 0 / 6 |
| All | 66 | 2,610.8373 | 2,188.7277 | 2,390.6057 | 2,198.2444 | 2,333.2997 | 17 / 0 / 49 |

Identical interval dates for all methods. 15 forecasts lacked nine earlier errors.

| Method | Inside / issued | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Repeat last | 30 / 51 | 58.8% | 6,166.4288 | 14,180.4471 |
| Shared | 36 / 51 | 70.6% | 5,701.0391 | 12,890.3861 |
| Equal | 34 / 51 | 66.7% | 5,916.2875 | 13,537.8614 |
| Leader | 36 / 51 | 70.6% | 5,707.0802 | 12,898.7621 |
| Blend | 34 / 51 | 66.7% | 5,892.1591 | 13,291.9490 |

### Net profit attributable to owners · ₹ crore

Mean influence at issue · Repeat last 53.91% · Shared 46.09%

| Company | n | Repeat last | Shared | Equal | Leader | Blend | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| INFY | 13 | 646.1538 | 666.4297 | 653.5652 | 673.0959 | 653.3147 | 7 / 0 / 6 |
| TCS | 13 | 744.9231 | 807.4949 | 776.2090 | 793.4702 | 774.7933 | 8 / 0 / 5 |
| HCLTECH | 13 | 321.8462 | 314.0583 | 317.9523 | 304.3998 | 317.4081 | 5 / 0 / 8 |
| RELIANCE | 7 | 4,002.0000 | 3,873.0893 | 3,937.5447 | 3,914.0236 | 3,936.4115 | 2 / 0 / 5 |
| SUNPHARMA | 13 | 374.5100 | 377.8156 | 376.1628 | 366.7461 | 375.3272 | 8 / 0 / 5 |
| TATACONSUM | 7 | 35.9314 | 33.5302 | 34.7308 | 35.1762 | 34.7249 | 2 / 0 / 5 |
| All | 66 | 839.4265 | 840.9351 | 839.6438 | 839.9190 | 838.9230 | 32 / 0 / 34 |

Identical interval dates for all methods. 15 forecasts lacked nine earlier errors.

| Method | Inside / issued | Coverage | Mean width | Mean interval score |
| --- | ---: | ---: | ---: | ---: |
| Repeat last | 39 / 51 | 76.5% | 2,516.6514 | 5,303.7318 |
| Shared | 39 / 51 | 76.5% | 2,599.5712 | 5,281.6156 |
| Equal | 39 / 51 | 76.5% | 2,572.6880 | 5,259.0899 |
| Leader | 39 / 51 | 76.5% | 2,540.9080 | 5,163.7373 |
| Blend | 39 / 51 | 76.5% | 2,564.4955 | 5,244.9090 |
