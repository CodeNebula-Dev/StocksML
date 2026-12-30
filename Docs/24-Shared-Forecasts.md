# 24 · How a new company learns from other companies

[Learning guide](00-Start.md) · [Full results](../reports/Shared-Forecasts.md) · [Paper](../research/Manuscript.md) · [Earlier models](23-Trend-and-Seasonality.md)

## 1 · Why a new symbol went on hold

The earlier quarterly model needs four consecutive comparable filings to compute its four-quarter mean and last year’s matching quarter. A public company page may show years of history even when the connected results account returns only the latest quarter. In the December 2026 checks the connected feed reported `history=latest`. The provider documents different [history windows](https://tejhq.dev/results) and [response fields](https://api.tejhq.dev/openapi.yaml). Pagination can retrieve additional permitted rows. It cannot unlock older periods outside the current plan.

The new **shared forecast** uses another source of information. One valid quarterly level tells us the company’s size. Recent changes at other firms tell us how that level might move. We rescale those changes to the new firm. This is the **cold-start problem**, making an estimate before there is much individual history.

| What is available at issue time? | What the tool can do |
| --- | --- |
| No eligible level | Explain the missing measure. A public sales preview may still be possible. |
| One original observation and a pool with usable changes | Save the shared forecast. A matching group adds a sector estimate. |
| Two consecutive observations | The company’s own change can enter the calculation. |
| Four consecutive observations | The original fixed-rate and variable-rate models and the fitted trend become available. The shared model continues alongside them. |
| Five consecutive observations | The adjusted seasonal estimate also becomes available. |
| Only a revised filing at first lookup | A clearly labelled temporary preview may be available. It has no saved prediction, grade or learning update. |
| The target quarter has ended | Wait for a newer release. The tool never backdates a forecast for a closed quarter. |

The shared model estimates next-quarter **diluted EPS, operating revenue and profit attributable to owners** independently. A missing field can leave one card on hold. Group profit cannot substitute for profit attributable to owners. The separate owner-margin direction judgement uses business, market and available news evidence. This experiment does not predict stock prices. Banks and lending businesses remain outside this model.

## 2 · What happens after you enter a symbol

1. The review requests current financials, market observations and headlines as before. The filing tracker checks the consolidated results feed and the reviewed local records. It follows the provider’s pagination when more permitted pages exist.
2. The tracker checks issuer identity, periods, timing, reporting basis and fields. An ordinary Ind AS filing with a consistent security identifier and an identified non-financial issuer can support a numerical forecast during a public table outage. A standalone or financing review cannot start these forecasts. The [M&M revenue exception](20-Live-Results-and-Trend.md) remains in force.
3. The program registers each measure independently, then saves original inputs once. It scores earlier matching predictions before issuing new ones. The first eligible outcome is final for that score. Incompatible units or issuers exclude the outcome.
4. **Universal** gathers usable changes at other issuers. **Sector** focuses on the subset with the same group. **Company** estimates the individual pattern once a second consecutive observation arrives.
5. The dashboard shows how much each active estimate contributes, the quarter being predicted, input quarter, peer list, earlier grades and average error. Influence percentages tell us how estimates were combined. They are not confidence levels.
6. New filings and error feedback change the next forecast. The older predictions stay frozen. Without at least one usable change, no shared forecast is issued.

The live pool initially includes the [six reviewed histories](../reports/Sector-Comparison.md) and two comparator statements from automobile companies. It grows as tracked companies accumulate consecutive eligible observations. The same formula handles every eligible ticker. The program does not fetch every company on the exchange for each lookup.

**How the sector is identified.** The six reviewed companies have recorded groups. Other companies use a small rule list with the exact symbol and words in the issuer name from the results feed. A missing or ambiguous match leaves the sector estimate inactive. This is a provisional research classification. A match also needs at least one other company with comparable changes. Industry coverage is incomplete. A company can have a universal estimate even when there is no sector match.

**When data refreshes.** The dashboard checks local records periodically. Online results are normally checked every six hours, with a 15-minute retry after a failed request while the dashboard is open. **Refresh latest** requests the selected company immediately. The [macOS filing monitor](20-Live-Results-and-Trend.md) checks already registered symbols every six hours while available. Sleep, network failure or inaccessible credentials can delay it. A real-time news feed is outside this background job.

## 3 · Mathematics of `shared-growth-v1`

We use a hierarchical combination of three estimates. All calculations below concern one measure at a time. The architecture draws on the distinction between [local and global forecasting](https://doi.org/10.1016/j.ijforecast.2021.03.004). The median changes, evidence factors and update rule here are project choices. This is a statistical ensemble with online feedback. No neural activation or training of a deep network is involved.

### Step A · Put changes on a common scale

Let $a$ be a company’s earlier value and $b$ its next quarterly value. Define a dimensionless change

$$
r(a,b)=\operatorname{clip}_{[-0.5,0.5]}
\left(\frac{b-a}{\max(1,|a|)}\right).
$$

The **floor** of 1 means ₹1 per diluted share or ₹1 crore in the money totals. It avoids division by zero. Using the absolute size of $a$ preserves the direction of improvement when losses shrink. Moving from −100 to −80 gives +0.20. **Clipping** limits a single change to ±50%. These thresholds are experimental.

For each other issuer $j$, take $m_j$, the median of its usable changes ending in the last eight quarter positions through the forecast origin. We require adjacent quarter ends, comparable bases, increasing availability dates and information known by issue time. Each company contributes one summary, regardless of size or number of observations. The held-out firm cannot contribute its own data through another known security identifier.

For the company being predicted, use only its latest consecutive history with at most eight changes. A gap prevents connecting observations across the gap. Previously saved error feedback is separate from this rolling window.

### Step B · Generate three estimates

Let $y$ be the latest observed value of the target company, $s=\max(1,|y|)$, $P$ the other issuers, $B\subseteq P$ the ones in its sector, and $C$ the company’s own recent changes.

$$
z_U=\operatorname{median}_{j\in P}m_j,\qquad
z_S=\operatorname{median}_{j\in B}m_j,\qquad
z_C=\operatorname{median}_{r\in C}r.
$$

For each nonempty set the estimate is $x_k=y+0.5s z_k$. We move halfway toward the estimated change to limit extrapolation from short, noisy histories. Revenue estimates have a floor of zero. This half-step, the window length and the following constants have not been optimised on independent future quarters.

A same-sector company is intentionally included in both $P$ and $B$. The two estimates are correlated. The global median gives the broad pattern and the sector estimate can increase the influence of a more relevant subset.

### Step C · Combine evidence and earlier errors

Let $N=|P|$, $M=|B|$ and $K=|C|$. The initial relative strength of each estimate is

$$
a_U=\frac{N}{N+1},\quad
a_S=\frac{M}{M+2},\quad
a_C=\frac{K}{4}.
$$

A missing estimate has zero weight. The two pooled terms saturate as coverage grows. The company term grows from 0 to at most 2. This prevents one extra peer from having unlimited influence.

For an earlier graded forecast with realised result $Y$, use the scale frozen when it was issued and compare each active estimate with repeating the previous value,

$$
R_k=\min(1,|y-Y|/s)-\min(1,|x_k-Y|/s).
$$

A positive **reward** means the expert reduced the miss. Two equally capped misses give no advantage. For a collection $H$ of eligible scores with that vote, define $u_k(H)=\sum_{j\in H}R_{jk}/(|H|+2)$. The two extra zero-reward observations reduce the effect of the first few outcomes.

Combine the skill from comparable earlier calls for this issuer and the available peer issuers. For the sector expert, use rewards from the same group only. Each eligible score contributes once within its set.

$$
b_k=u_k(H_{\mathrm{company}})+u_k(H_{\mathrm{peers}}),\qquad
w_k=\frac{a_k\exp(2b_k)}{\sum_{j\in A}a_j\exp(2b_j)},\qquad
\widehat Y=\sum_{k\in A}w_kx_k.
$$

$A$ contains active estimates. This is [softmax](09-Softmax-and-Activations.md) applied to $\log a_k+2b_k$ over active experts. The multiplier 2 is fixed for this experiment. The weights change because histories and rewards change. Each measure has independent scores. We persist calls and grades separately from the earlier models in `shared_events` in the local SQLite database.

### Step D · A worked example

A new company reports ₹200 crore. Two other companies moved from 100 to 110 and from 100 to 90. Only the first is in its sector. The global median change is zero. The sector change is +10%.

| Calculation | Universal | Sector | Company |
| --- | ---: | ---: | ---: |
| Estimate | ₹200 | ₹210 | Waiting |
| Evidence | 2/3 | 1/3 | 0 |
| First weight | 66.67% | 33.33% | 0% |

The first forecast is $200(2/3)+210(1/3)=203.3333$ crore. Assume ₹212 crore is reported. Repeating the last value misses by ₹12 crore, the sector estimate by ₹2 crore and the combined prediction by ₹8.6667 crore. The sector reward is $(12-2)/200=0.05$. With no other scores its local contribution to skill becomes $0.05/(1+2)=0.016667$. Its relative score gets multiplied by $\exp(2\times0.016667)\approx1.0339$. The company’s own estimate can now join, so all three shares must be normalised again.

## 4 · Does sharing actually improve accuracy?

### One-quarter cold start

For each eligible quarter of each of the six reviewed firms, we removed the firm’s entire history and supplied only the most recent level. We did not transfer any feedback from the withheld firm. Other companies contributed only changes observable at the issue date. No earlier rewards were supplied in this strict reset test. Four initial pairs per measure had no peer evidence. The remaining 66 per measure gave 198 predictions on related outcomes.

| Average absolute miss | Repeat last | Universal only | Shared | Shared vs repeat |
| --- | ---: | ---: | ---: | ---: |
| Diluted EPS in ₹ | **1.6130** | 1.6495 | 1.6407 | +1.72% |
| Revenue in ₹ crore | 2,610.84 | **2,175.42** | 2,188.73 | −16.17% |
| Owner profit in ₹ crore | **839.43** | 844.38 | 840.94 | +0.18% |

**Revenue improved against repeating the latest value.** Global alone had a smaller revenue miss than adding sector information. EPS and profit were slightly worse than repeating the latest value. Only the three IT companies had same-group peers in this restricted replay. These scores cannot establish a general sector advantage.

### After four comparable filings

For the same 52 company-quarters per measure as the [earlier study](../reports/Trend-and-Seasonality.md), we retained issuer history and allowed previously eligible feedback. Learning starts at the first four-quarter comparison. The two supplemental automobile comparisons are excluded from both six-company tests.

| Average absolute miss | Fixed rate | Variable rate | Trend and seasonality | Shared |
| --- | ---: | ---: | ---: | ---: |
| EPS in ₹ | 1.5896 | 1.5897 | **1.5459** | 1.6471 |
| Revenue in ₹ crore | 4,060.89 | 4,060.54 | 2,216.95 | **1,727.76** |
| Owner profit in ₹ crore | **641.11** | 641.12 | 654.98 | 684.48 |

The simple revenue drift control from the earlier study still achieved ₹1,546.21 crore. The evidence supports continuing the comparison. We keep the familiar four-quarter forecast as the main estimate where available.

### Wider, lower-confidence test

A separate [Fliar Research sample](https://github.com/Busineessfree/india-quarterly-results) provided 332 retained quarterly records. We required a symbol-like code, a labelled sector outside the excluded financial categories, consolidated positive revenue, a calendar quarter end and a report date strictly after that quarter. We applied the next weekday as an eligibility proxy and excluded releases too late for the next quarter. We used the earliest available sector label for each code. These are source categories, so this test does not validate the live name classifier.

The first scoreable pair at **31 issuer codes across 14 groups** gave ₹362.16 crore MAE for Shared versus ₹365.53 crore for Repeat. Shared won 14 and lost 17. Across all 84 eligible pairs, MAE fell from ₹459.77 to ₹440.27 crore, a 4.24% reduction. The first pairs are included in the 84. In this sample 297 of 332 records came from news reports. Publication timing, revisions, historical identities and revenue definitions are uncertain. Some reports were sparse. This is an exploratory robustness check. None of this sample enters live training, grading or the original filing archive.

### Live coverage on 30 December 2026

The selected 30-company panel in `stocksml/coverage.py` used the configured results connection and isolated temporary ledgers with the public company table deliberately unavailable. We tested all 30 and repeated the two incomplete cases after improving the fallback.

| Result | Companies |
| --- | ---: |
| All three numerical forecasts saved in the test | 28 |
| EPS and revenue only | 1 · NESTLEIND lacked profit attributable to owners |
| Only temporary previews | 1 · COFORGE returned a revision |

This is **86 of 90 possible saved estimates**. It measures availability. We have no corresponding live accuracy result. The target was 31 December 2026, just one day away. These tests were discarded and cannot count towards prospective performance. A separate end-to-end MARUTI test confirmed the public company page, prices, news and the filing connection.

The live automobile example had two additional peer observations from consolidated filings. [Bajaj Auto, page 4](https://legacy.bajajauto.com/-/media/images/bajajauto/media-kit/press-release/financial-quarterly/2026-2027/outcome-bse-q1-bal.pdf#page=4) supplied the June 2026 quarter and its March comparison. [TVS Motor, page 12](https://www.tvsmotor.com/api/InvestorDownloadData?ItemId=6abcca5a-e990-4612-91de-ea71a45b8777#page=12) supplied September 2026 and June. We use each pair only once the later filing becomes eligible, only as a peer change and only if that issuer lacks usable original transitions. These comparisons cannot grade forecasts. Two two-wheeler businesses are a limited comparison set for a carmaker.

## 5 · Reproduction and next checks

```sh
python3 -m stocksml.transfer_study
python3 -m stocksml.transfer_study --sample
python3 -m unittest discover -s tests -p test_transfer.py
python3 -m stocksml.coverage MARUTI NESTLEIND COFORGE
python3 -m stocksml.coverage
python3 -m stocksml MARUTI --track
```

The first command uses the reviewed local archive. The second adds the checksum-pinned public sample to the research report in memory. The coverage checks consume results quota and discard their test ledgers. The last command performs a real review and saves eligible predictions. The dashboard offers the same tracking under **Forecasts**.

The [forecast report](../reports/Shared-Forecasts.md) includes counts, wins and losses. The [paper plan](../research/Paper-Plan.md) separates coverage from accuracy. Before promoting the model, evaluate newly frozen outcomes with minimum lead times, more independent companies per sector, verified group labels and controls for changing quarterly patterns. Compare with repeating the latest result, universal alone, local drift and the existing learners on matched dates. Track the results missed because history, peer evidence or valid filings were unavailable.
