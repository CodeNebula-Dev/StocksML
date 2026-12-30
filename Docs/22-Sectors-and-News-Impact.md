# 22 · Does learning speed transfer across sectors, and how long does an effect last?

[Start here](00-Start.md) · [All forecasts, disclosures and event paths](../reports/Sector-Comparison.md) · [Learning-rate derivation](21-Adaptive-Learning-Rates.md) · [Paper](../research/Manuscript.md)

**The short answer.** Changing the learning rate helped operating revenue a little. Repeating the last quarter’s revenue did substantially better. News can identify a possible cost or order and a delivery term. A later statement tells us what happened to the whole company. Several things may have changed together, so we cannot assign all of that movement to the original event.

## Try it in the tool

1. Open `python3 -m stocksml.dashboard`. Review **SUNPHARMA**. Under **News**, open the June 2025 disclosure and check the following margin changes. The label **Reversed** means the margin difference crossed the opposite threshold.
2. Review **TATACONSUM**. The December 2025 charge coincided with a rise in year-on-year owner margin. This is a useful check against treating every negative event as a negative financial outcome.
3. Select **Model → Which learning rate worked better?** Compare each row in its own units. The table uses archived releases. Live grades stay separate.
4. Open **Learning example → News** for a hypothetical charge. Choose **Reveal result** to see an eight-month order instead. Expand the delivery table. These examples are fictional.

## 1 · Build a comparable filing history

| Business group used for this study | NSE symbols | First quarter | Last quarter | Releases |
| --- | --- | --- | --- | ---: |
| IT services | INFY, TCS, HCLTECH | March 2023 | September 2026 | 45 |
| Pharmaceuticals | SUNPHARMA | March 2023 | September 2026 | 15 |
| Consumer goods | TATACONSUM | December 2024 | September 2026 | 8 |
| Diversified | RELIANCE | December 2024 | September 2026 | 8 |

The extension adds 27 filing periods to the previous 49. Each of the **76 company-quarters** has consolidated revenue from operations, profit attributable to owners of the parent, and quarterly diluted EPS. These research groups describe the selected businesses. One diversified issuer cannot represent a whole industry.

The [filing register](../reports/Sector-Comparison.md#4--audit-trail) links each amount and EPS to its statement. The [reference catalogue](../research/References.md) identifies the original archives. We used issuer releases for the historical data. The private ledger, current public tables and today’s RSS feed are excluded.

- Use only the three-month column from each release. A full-year result cannot stand in for March. Check the previous quarter and year-ago comparatives wherever they overlap the archive.
- Sun Pharma reports amounts in millions of rupees. Divide those amounts by 10 to obtain crore. EPS is already in rupees per share. Use profit after non-controlling interests, before other comprehensive income. For June 2025 this yields ₹13,851.40 crore revenue, ₹2,278.63 crore owner profit and ₹9.50 diluted EPS. [Sun Pharma statement, p. 1](https://sunpharma.com/wp-content/uploads/2025/07/SPIL-Q1FY26-Financial-Results.pdf#page=1)
- Start Reliance and Tata Consumer in December 2024 to avoid joining incompatible earlier per-share figures across capital changes. Keep the reported issuer, face value and share basis together. Earlier comparative amounts can check a release without becoming earlier forecasts.
- Use the dated release or approval date as the publication proxy where an exact timestamp is absent. Admit the result at the stored later weekday at 18:00 IST. This date-only approximation leaves uncertainty about exact exchange availability. It is unsuitable for an intraday trading claim.
- Reconstruct from the first eligible observation. Reject an incomplete or mismatched study panel. A release can settle an outstanding forecast and supply the next input. It cannot change the old prediction. The last ungraded estimate is excluded.

## 2 · Compare the two models fairly

For a quarterly level $y$, the three input estimates at the end of quarter $t$ are

$$
x_t=\left(y_t,\ y_{t-3},\ \frac{1}{4}\sum_{j=0}^3 y_{t-j}\right).
$$

These mean the latest quarter, the matching quarter last year for the forecast target, and a four-quarter average. The historical **owner-margin level** instead uses the latest margin, its four-quarter mean and the [persistence rule](12-Dynamic-Weights-and-GARCH.md). Neither replay has historical headline votes. The prospective Up, Stable and Down model requires future outcomes and frozen votes.

**Both models learn weights.** Start each company and measure with $w_i=1/3$. The prediction is $p=\sum_iw_ix_i$. For a level, $s$ is the mean of the absolute values of the four inputs, floored at one in the relevant unit. For margin use $s=2$ percentage points. On the matching release $y$, set $\ell_i=\min(1,|x_i-y|/s)$ and update

$$
w_i^+=0.9\,\frac{w_i\exp(-\eta\ell_i)}{\sum_jw_j\exp(-\eta\ell_j)}+\frac{0.1}{3}.
$$

The fixed policy uses $\eta=2$ for levels and $\eta=1$ for historical margin. The trial saves $h=\partial p/\partial\log\eta$ through only the preceding weight update. When the outcome arrives, use the uncapped forecast error for the rate decision.

$$
g=\operatorname{sign}(p-y)h/s,\qquad
\eta^+=\operatorname{clip}_{[0.25,4]}\left(\eta\,e^{\operatorname{clip}_{[-0.5,0.5]}(-g)}\right).
$$

Use $\eta^+$ in the trial weight update. See the [worked EPS example](21-Adaptive-Learning-Rates.md) and [Baydin et al.](https://arxiv.org/abs/1703.04782) for background. We held the settings fixed across issuers. The first two predictions coincide because there is no earlier sensitivity at initialisation.

For method $a$ and company $i$, $\mathrm{MAE}_{ia}=n_i^{-1}\sum_t|p_{ita}-y_{it}|$. The paired difference is variable minus fixed, using unrounded errors. A negative value means a smaller miss. Pooled MAE weights each eligible company-quarter equally within the same target. Large companies can dominate rupee errors. To give each issuer the same influence within a group $B$, the report also shows

$$
D_B=\frac{100}{|B|}\sum_{i\in B}\left(\frac{\mathrm{MAE}_{i,\mathrm{variable}}}{\mathrm{MAE}_{i,\mathrm{fixed}}}-1\right).
$$

A zero baseline makes this percentage undefined. The table marks it missing. This is a percentage change in error, independent of the size of the stock price.

## 3 · Results

### Common start

All six issuers start with December 2024. Four releases initialise each model. The four scored quarter ends run from December 2025 through September 2026. This gives 24 observations per measure, 96 pairs in total. Only two forecasts per company and measure can differ after initialisation.

| Mean absolute miss | Last quarter | Equal weights | Fixed rate | Variable rate |
| --- | ---: | ---: | ---: | ---: |
| Diluted EPS, ₹ per share | 1.875417 | 1.881979 | 1.888848 | 1.888889 |
| Revenue, ₹ crore | 3924.442083 | 7647.140312 | 7357.609596 | 7357.295961 |
| Owner profit, ₹ crore | 948.716667 | 898.398438 | 899.912712 | 899.914987 |
| Owner margin, pp | 1.419460 | 1.288629 | 1.304292 | 1.304585 |

### Full history

Four issuers have 11 graded quarters each and two have four each. There are **52 scored company-quarters and 208 matched predictions** across four related measures. The common-start exercise overlaps these observations. Adding the two counts would double count results.

| Average miss | Last quarter | Equal weights | Fixed rate | Variable rate | Variable wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Diluted EPS, ₹ per share | 1.629423 | 1.597885 | 1.589605 | 1.589652 | 22 / 12 / 18 |
| Revenue, ₹ crore | 2305.924231 | 4250.098734 | 4060.893331 | 4060.543413 | 35 / 12 / 5 |
| Owner profit, ₹ crore | 687.114615 | 643.475288 | 641.108594 | 641.115150 | 24 / 12 / 16 |
| Owner margin, pp | 1.456222 | 1.373188 | 1.380972 | 1.381564 | 23 / 13 / 16 |

Revenue MAE fell by ₹0.349918 crore, about 0.0086% of the fixed-rate error. Repeating the last reported revenue beat both policies. A policy can win more quarters and still lose on average if its failures are larger. The margin and profit rows illustrate this.

The common-window revenue differences were favourable in each group. For margin, the rate change helped the IT group and Tata Consumer, while the errors increased for Reliance and Sun Pharma. Firm selection, shared reporting dates and overlapping histories constrain the interpretation. **Keep the main forecast unchanged.** Further tests should include additional firms in each group, unseen periods and simple controls.

## 4 · Estimate the size and duration of news

### A new order

An order is an opportunity for future sales. We require a direct issuer, one clearly attributable INR amount and an unambiguous delivery term in the same sentence. An unresolved allegation, multiple values, joint award or annual rate prevents a total-value scenario. A deadline, vague term or competing duration leaves timing unknown. The parser accepts explicit whole months, quarters and years up to 120 months. Check the company’s actual contract before relying on a projection.

Let $A$ be order value in ₹ crore, $M$ the stated months and $f$ an assumed fulfilment fraction. For consecutive three-month blocks from the start of delivery, use

$$
K=\lceil M/3\rceil,\quad
m_k=\min(3,M-3(k-1)),\quad
S_k(f)=fA\,m_k/M.
$$

The sum equals $fA$. Relative scale is $100S_k(f)/R$, using recent quarterly sales $R$. The 50% and 100% cases illustrate sensitivity. Neither is a probability or a statistical interval. Delivery may be uneven and reported sales can follow different accounting milestones. No profit is imputed.

**Example.** A ₹120 crore contract runs for eight months. At even delivery and full fulfilment, ₹15 crore is delivered monthly. With recent quarterly revenue of ₹1,100 crore, the first ₹45 crore block equals 4.09% of that revenue.

| From delivery start | Months | 50% fulfilled | 100% fulfilled |
| --- | ---: | ---: | ---: |
| First block | 3 | ₹22.50 crore | ₹45 crore |
| Second block | 3 | ₹22.50 crore | ₹45 crore |
| Final block | 2 | ₹15 crore | ₹30 crore |

The last block has only two months. Treating all three blocks as full quarters would overstate the total by ₹15 crore. We cannot assign calendar dates without a start date.

### A potential charge

For a charge $A$ and assumed share $f$ that directly reduces owner profit in one quarter, hold sales fixed and calculate $\Delta m=-100fA/R$ percentage points. A ₹5 crore charge on ₹1,000 crore of sales moves margin by 0, −0.25 or −0.50 pp at 0%, 50% or 100% recognition. An appeal, tax benefit or later reversal could change that outcome. A payment deadline alone reveals neither recognition timing nor persistence.

### What the following statements show

A reviewed event must identify the issuer, financial period, amount and source. The [four reviewed events](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/events.csv) are separate from live headlines. They were chosen for illustration after the results became available. No automated attribution or historical headline accuracy is claimed.

For owner profit $P_t$ and operating revenue $R_t$, calculate

$$
m_t=100P_t/R_t,\qquad G_t=m_t-m_{t-4},\qquad E_t=R_tG_t/100.
$$

$G_t$ is the year-on-year gap in percentage points. $E_t$ is the difference from the owner profit implied by last year’s matching margin at this quarter’s sales. Both cover **all** company changes. The disclosed item can be gross or pre-tax. It is a different quantity from $E_t$.

1. Start only when the reviewed release is eligible. An initial $|G_t|\le0.50$ gives no material episode.
2. Count quarters beyond ±0.50 pp in the initial direction. The count can resume after one small reading. It measures material observations, which may be nonconsecutive.
3. One small reading suggests a fade. Two in succession confirm it. A move beyond the opposite boundary closes the episode immediately. Never count a later restart as part of the same episode.
4. Stop at the first missing quarter. A path reaching the last release without closure remains open, or **right-censored**. The final duration is unknown. The app can extend an open path with matching later results from the reviewed inbox or the tracked ledger.

| Reviewed event | Initial annual margin gap | Material quarters | What followed at ±0.50 pp |
| --- | ---: | ---: | --- |
| [Infosys labour code expense](https://www.infosys.com/investors/reports-filings/quarterly-results/2025-2026/q3/documents/q3-and-9m-fy26-financial-results-auditorsreports.pdf#page=14) | −1.665 pp | 1 | Reversed in March 2026 |
| [Reliance investment sale gain](https://www.ril.com/sites/default/files/2025-07/InvestorPresentation.pdf#page=7) | +4.447 pp | 1 | Small gap in September, reversed in December 2025 |
| [Sun Pharma development charge](https://sunpharma.com/wp-content/uploads/2025/07/SPIL-Q1FY26-Financial-Results.pdf#page=2) | −5.961 pp | 2 | Small gap in December, reversed in March 2026 |
| [Tata Consumer labour code expense](https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-01/Consolidated_Sebi_Results_Q3_FY26.pdf#page=6) | +1.248 pp | 2 | Positive despite a charge. Open through September 2026 |

**Sun Pharma in numbers.** The disclosed SCD-044 development charge was ₹287.64 crore before a separately disclosed tax credit. June 2025 owner margin was $100(2278.63/13851.40)$, about 16.45%. The previous June was $100(2835.62/12652.75)$, about 22.41%. The change equals approximately −5.961 pp or −₹825.62 crore at current sales. It would be incorrect to call ₹825.62 crore the cost of discontinuing that programme. Other costs, taxes and sales mix also changed. The next three annual gaps were −1.338, +0.475 and +1.984 pp.

**Sensitivity.** At a wider ±1.00 pp band, Tata Consumer’s path closes with a fade and Reliance’s reversal becomes a confirmed fade. The report repeats the calculation at ±0.25, ±0.50 and ±1.00 pp. The band is experimental. The reference itself changes each quarter and can carry an earlier shock into the comparison one year later.

## 5 · Reproduction and next test

```sh
python3 -m stocksml.sectors
python3 -m unittest discover -s tests -p 'test_sectors.py'
```

The [generated report](../reports/Sector-Comparison.md) lists the exact inputs, dates, estimates, next rates and event paths. For future validation, freeze the event identity and original disclosure before observing outcomes. Score extraction separately from forecast accuracy. Audit contract delivery against explicit company updates, preserve unresolved observations and compare with preselected peers. The new scenario tables inform judgement only. They do not train or alter either model’s predictions.
