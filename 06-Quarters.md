# 06 · How to read a quarter in StocksML

[Project home](README.md) · [Measuring impact](05-Measuring-Impact.md) · [Research plan](research/Paper-Plan.md) · [Sources](research/References.md)

**Q means quarter.** One quarter covers three months. Four quarters make a year. If profits rise in Q1 and stay at the higher level in Q2, the latest growth rate can be zero while the business continues to earn more than it did before.

Run `python3 -m stocksml demo` from the project root to see the six observations explained here. The terminal prints Markdown. The vertical bars separate columns, and pairs of asterisks mark bold text.

## 1 · Two ways we use Q1, Q2 and so on

**In a company filing**, the number tells you which part of its financial year the figures cover. For our Indian examples the financial year runs from 1 April through 31 March. We label it by the year it ends. **FY26 means 1 April 2025 to 31 March 2026.** Check the issuer’s dates because exceptions exist under [section 2(41) of the Companies Act, 2013](https://upload.indiacode.nic.in/showfile?actid=AC_CEN_22_29_00008_201318_1517807327856&filename=a2013-18.pdf&type=actfile#page=20).

**In the cost demo**, the number counts observations since a fictional process change. If it began on 1 April 2025, the labels would line up like this.

| Demo observation | Filing label | Months covered | Quarter ends |
| --- | --- | --- | --- |
| Q1 | Q1 FY26 | April, May, June 2025 | 30 June 2025 |
| Q2 | Q2 FY26 | July, August, September 2025 | 30 September 2025 |
| Q3 | Q3 FY26 | October, November, December 2025 | 31 December 2025 |
| Q4 | Q4 FY26 | January, February, March 2026 | 31 March 2026 |
| Q5 | Q1 FY27 | April, May, June 2026 | 30 June 2026 |
| Q6 | Q2 FY27 | July, August, September 2026 | 30 September 2026 |

The demo spans **18 months**. The filing counter resets each April. Calendar quarters start in January, so January–March 2026 is both **calendar Q1 2026** and **financial Q4 FY26** for these companies. In research data, store the period dates alongside the label.

## 2 · What happens during a quarter?

Imagine a smartphone company. It sells phones, pays suppliers and staff, collects cash, buys equipment and sometimes borrows. The accounts answer different questions about those activities.

- **Income statement** — How much revenue, expense and profit did the business record during the period?
- **Cash flow statement** — How much cash actually came in or went out? A customer can pay later than the sale date.
- **Balance sheet** — How much cash, debt and equity did the business have on the reporting date?

### A fictional financial year

All money in the table is in crore rupees. One crore is ₹10 million. For simplicity, expenses include tax and there is no other income. Net profit equals revenue minus expenses. Net margin is the percentage of sales left as profit.

| Measure | Q1 FY26 | Q2 FY26 | Q3 FY26 | Q4 FY26 | Full FY26 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Revenue | 100 | 120 | 150 | 180 | 550 |
| Expenses | 80 | 90 | 110 | 130 | 410 |
| Net profit | 20 | 30 | 40 | 50 | 140 |
| Net margin | 20.00% | 25.00% | 26.67% | 27.78% | 25.45% |

In Q2, each ₹100 of sales left ₹25 as profit. Across the year, calculate the margin from the totals, `100 × 140 / 550 = 25.45%`. Adding quarterly margins or averaging them equally would ignore the different sales volumes.

**Watch the column headings.** Q2 alone earned ₹30 crore. The first half of the year (H1) earned ₹50 crore because it includes Q1 and Q2. If only cumulative figures are available, subtract comparable Q1 profit from H1 profit to recover Q2. The same principle applies to nine-month and annual flows. Use period-end debt as a balance. Adding four debt balances would count outstanding borrowing repeatedly. [Ind AS 34, paragraphs 20–21](https://www.mca.gov.in/Ministry/pdf/IndAS34_2020_10112020.pdf#page=11) explains the interim and comparative periods.

## 3 · Quarter over quarter and year over year

For a positive starting value, percentage growth is `100 × (current − comparison) / comparison`. Always write down the two periods. The denominator changes the question.

| Comparison | What it asks | Worked calculation |
| --- | --- | --- |
| Quarter over quarter (QoQ) | What happened since the immediately preceding quarter? | Smartphone profit went from ₹20 crore in Q1 to ₹30 crore in Q2. Growth = 100 × (30 − 20) / 20 = **50%**. |
| Year over year (YoY) | How did we do against the same quarter a year ago? | In a separate example, Q1 FY25 profit was ₹80 crore and Q1 FY26 profit was ₹100 crore. Growth = 100 × (100 − 80) / 80 = **25%**. |

For Q1 FY26, the QoQ reference is Q4 FY25 and the YoY reference is Q1 FY25. The latter helps compare similar seasons. Festival dates, changing product mix and one-off items can still distort the comparison.

A margin rising from 20% to 25% rose **5 percentage points** or **25% relative to its old value**. If the starting profit is zero or negative, report the rupee difference and any transition between profit and loss. An ordinary growth percentage can be undefined or misleading.

### How can the same profit rise and fall?

In the [Infosys consolidated filing, page 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12), profit attributable to owners for Q4 FY25 was ₹7,033 crore.

| Reference | Profit in ₹ crore | Change to March 2025 |
| --- | ---: | ---: |
| December 2024 · Q3 FY25 | 6,806 | +3.34% QoQ |
| March 2024 · Q4 FY24 | 7,969 | −11.75% YoY |

Both comparisons use the same ₹7,033 crore. Before reading the headlines, use the [case study](03-Case-Study.md) to calculate the margin and consider the effect of interest on tax refunds.

## 4 · Reading the impact demo

The cost example is independent of the smartphone company and Infosys. A manufacturer previously spent ₹60 per unit. Its peer’s cost falls from ₹64 to ₹63. If both would have followed that ₹1 decline, the reference cost is ₹59. We measure the extra saving as **₹59 minus the actual cost**.

| Observation | Unit cost | Latest change | Saving vs ₹60 | Saving vs ₹59 | Initial saving retained | Run | Assessment |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Q1 | ₹55.00 | −₹5.00 | ₹5.00 | ₹4.00 | 100% | 1 | New run |
| Q2 | ₹55.00 | ₹0.00 | ₹5.00 | ₹4.00 | 100% | 2 | Continuing |
| Q3 | ₹57.00 | +₹2.00 | ₹3.00 | ₹2.00 | 50% | 3 | Continuing |
| Q4 | ₹58.00 | +₹1.00 | ₹2.00 | ₹1.00 | 25% | 4 | Continuing |
| Q5 | ₹58.70 | +₹0.70 | ₹1.30 | ₹0.30 | 7.5% | 0 | Possible fade |
| Q6 | ₹59.00 | +₹0.30 | ₹1.00 | ₹0.00 | 0% | 0 | Fade confirmed |

- **Latest change** compares unit cost with the preceding reading. In Q2 cost stayed flat, yet the full ₹4 saving remained. In Q3 the cost rose by ₹2, reducing the saving by half.
- **Retained** divides the current saving by the first material saving of ₹4. A negative value would mean the gap had switched direction.
- **Run** counts consecutive readings outside the chosen band in the same direction. At ±₹0.50, four quarters qualify, covering 12 months of observations. The exact day the benefit weakened is unknown.
- **Possible fade** means one reading inside the band. **Fade confirmed** means two consecutive readings inside it. A missing observation cannot confirm a fade. At the end of Q5 we could only report a possible fade.
- **Cumulative gross saving** is the sum of the quarterly savings times production. At 100,000 units each quarter, `(4 + 4 + 2 + 1 + 0.30 + 0) × 100,000 = ₹1,130,000`, or **₹11.30 lakh**. This estimate excludes implementation costs, taxes and changes in selling prices. Q6’s ongoing saving is zero. The earlier savings still count.

Try the two commands below. At ±₹0.20 the Q5 reading of ₹0.30 still counts, so Q6 is only the first small reading. The underlying costs never changed between the runs.

```sh
python3 -m stocksml demo --through 5
python3 -m stocksml demo --threshold 0.20
```

The [impact note](05-Measuring-Impact.md) explains the assumptions behind the peer comparison. Investigate whether the saving went to customers through lower prices, to investment, or to shareholders through higher margins. A fall in unit cost alone cannot settle that question.

## 5 · The reporting date and the day we can use the data

A research report needs three dates. The March 2025 Infosys results illustrate all three.

| Date | Meaning | What StocksML knows |
| --- | --- | --- |
| 31 March 2025 | Quarter ends | The business period is complete. Its results are still unavailable. |
| 17 April 2025 | [Issuer releases results](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/ifrs-inr-press-release.pdf#page=1) | The sample has date-level evidence. It makes no intraday claim. |
| 21 April 2025 | First eligible sample cutoff, 18:00 IST | Our date-only rule waits until the next trading session. [18 April was an NSE holiday](https://nsearchives.nseindia.com/content/circulars/CMTR65587.pdf), followed by the weekend. |

Using April’s information in a report dated 31 March would introduce **look-ahead bias**. Store the publication time, the time the system could use that version and the reporting period separately. A later correction gets its own availability time. The current offline sample uses assumed eligibility dates. See [Source](01-Source.md) for the full rule.

```sh
python3 -m stocksml INFY --as-of 2025-03-31
python3 -m stocksml INFY --as-of 2025-04-21
python3 -m stocksml INFY --as-of 2025-10-17
```

The first command finds no eligible INFY filing in the original study starting in March 2025. The [learning replay](Docs/00-Start.md) also uses earlier quarters. The second reveals March’s results. The third produces the [October report](reports/INFY-2025-10-17.md) with follow-up observations for June and September.

## 6 · How time fits into the wider tool

| Frequency | Research use |
| --- | --- |
| Minutes | Initial market response to precisely timed news, once intraday data is available |
| Daily | Closing prices, volume, volatility, announcements and returns relative to the market |
| Weekly | Momentum and whether a reaction persisted across sessions |
| Monthly | Sector trends, macroeconomic indicators and forecast review dates |
| Quarterly | Revenue, earnings, margins, cash flow and the persistence of business effects |
| Annually | Capital allocation, business quality, financial strength and long-term growth |

A fiscal quarter has fixed calendar boundaries. A forecast over 63 trading sessions starts on a research date and can cross those boundaries. Both may cover roughly three months. The offline prototype currently measures quarterly historical figures and fictional costs. The other frequencies are planned.

**Question for the paper.** If one reasonable threshold calls an improvement temporary and another calls it ongoing, how sensitive is our conclusion? The [paper plan](research/Paper-Plan.md) turns that question into an algorithm and an experiment.
