# How much can a new company borrow from other issuers?

[Methods and examples](../Docs/24-Shared-Forecasts.md) · [Reviewed statements](Sector-Comparison.md)

## One known quarter per company

For each forecast the held-out company supplies only the last level. Its other quarters and all learned feedback are withheld. The sector estimate uses a subset of the other companies. Only transitions available by that forecast’s issue date can train the rules. The first quarter without peer changes is skipped. Repeat, Global and Shared are mean absolute errors. W / T / L compares Shared to repeating the latest level. Smaller errors are better.

### Diluted EPS · ₹ per share

4 skipped for lack of peer changes.

| Company | Scored | With peers in sector | Repeat | Global | Shared | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| INFY | 13 | 13 | 1.5792 | 1.6434 | 1.6292 | 7 / 0 / 6 |
| TCS | 13 | 13 | 2.0731 | 2.2799 | 2.2441 | 5 / 0 / 8 |
| HCLTECH | 13 | 13 | 1.1831 | 1.1479 | 1.1533 | 8 / 0 / 5 |
| RELIANCE | 7 | 0 | 2.9600 | 2.8664 | 2.8664 | 5 / 0 / 2 |
| SUNPHARMA | 13 | 0 | 1.5615 | 1.5741 | 1.5741 | 5 / 0 / 8 |
| TATACONSUM | 7 | 0 | 0.3686 | 0.3447 | 0.3447 | 5 / 0 / 2 |
| Pooled | 66 | 39 | 1.6130 | 1.6495 | 1.6407 | 35 / 0 / 31 |

### Revenue from operations · ₹ crore

4 skipped for lack of peer changes.

| Company | Scored | With peers in sector | Repeat | Global | Shared | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| INFY | 13 | 13 | 1,163.9231 | 871.5576 | 913.5233 | 9 / 0 / 4 |
| TCS | 13 | 13 | 1,266.3846 | 898.1028 | 914.9268 | 10 / 0 / 3 |
| HCLTECH | 13 | 13 | 785.2308 | 619.1121 | 627.9073 | 9 / 0 / 4 |
| RELIANCE | 7 | 0 | 17,260.2857 | 14,817.4984 | 14,817.4984 | 6 / 0 / 1 |
| SUNPHARMA | 13 | 0 | 638.7854 | 588.4530 | 588.4530 | 10 / 0 / 3 |
| TATACONSUM | 7 | 0 | 198.1500 | 164.4293 | 164.4293 | 6 / 0 / 1 |
| Pooled | 66 | 39 | 2,610.8373 | 2,175.4155 | 2,188.7277 | 50 / 0 / 16 |

### Net profit attributable to owners · ₹ crore

4 skipped for lack of peer changes.

| Company | Scored | With peers in sector | Repeat | Global | Shared | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| INFY | 13 | 13 | 646.1538 | 671.9122 | 666.4297 | 7 / 0 / 6 |
| TCS | 13 | 13 | 744.9231 | 820.7294 | 807.4949 | 5 / 0 / 8 |
| HCLTECH | 13 | 13 | 321.8462 | 312.8284 | 314.0583 | 8 / 0 / 5 |
| RELIANCE | 7 | 0 | 4,002.0000 | 3,873.0893 | 3,873.0893 | 5 / 0 / 2 |
| SUNPHARMA | 13 | 0 | 374.5100 | 377.8156 | 377.8156 | 5 / 0 / 8 |
| TATACONSUM | 7 | 0 | 35.9314 | 33.5302 | 33.5302 | 5 / 0 / 2 |
| Pooled | 66 | 39 | 839.4265 | 844.3795 | 840.9351 | 35 / 0 / 31 |

## After four reports, on matched quarters

Here each issuer keeps its earlier history. The shared model uses only feedback already eligible on the issue date, starting from the first four-quarter comparison. Patterns is the existing trend and seasonality trial. The numbers are mean absolute errors.

| Measure | n | Repeat | Fixed | Variable | Patterns | Shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS · ₹ per share | 52 | 1.6294 | 1.5896 | 1.5897 | 1.5459 | 1.6471 |
| Revenue from operations · ₹ crore | 52 | 2,305.9242 | 4,060.8933 | 4,060.5434 | 2,216.9485 | 1,727.7614 |
| Net profit attributable to owners · ₹ crore | 52 | 687.1146 | 641.1086 | 641.1152 | 654.9812 | 684.4822 |

These experiments overlap and share companies and dates. They exclude private records, news, supplemental auto comparisons and any later filings.

Run `python3 -m stocksml.transfer_study` to reproduce the above offline.

## Separate test on a wider sample

Source · [Fliar Research, India Quarterly Results 2019–2026, public sample](https://github.com/Busineessfree/india-quarterly-results) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). StocksML filtered the sample, converted rupees into crore and computed new statistics.

31 issuer codes from 14 source sectors had scoreable pairs. 6 pairs lacked earlier peer data. 297 of 332 retained quarterly inputs are derived from news reports. This tests the cold-start procedure on reported consolidated revenue. The issuer codes, accounting definitions and release dates have weaker verification than the six-company archive. These observations never enter live learning.

| Revenue · ₹ crore | Scored | With peers in sector | Repeat | Global | Shared | W / T / L |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| First scored pair per issuer | 31 | 14 | 365.5300 | 408.9732 | 362.1562 | 14 / 0 / 17 |
| All eligible pairs | 84 | 40 | 459.7709 | 455.7252 | 440.2701 | 41 / 0 / 43 |

The first-pair subset overlaps the second row. Run `python3 -m stocksml.transfer_study --sample` to include this public dataset, or pass `--file PATH` for the same CSV offline.

Sample SHA-256 · `310ef16c480096cc5fcdc01fbecea0b095f165cd9977018f1c202b31f5b3ffe7`
