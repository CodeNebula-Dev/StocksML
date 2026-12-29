# 8 · From an NSE symbol to a company judgement

[Learning path](00-Start.md) · [Paper methods](07-Paper-Methods.md) · [Model card](../Model/README.md) · [Softmax and activations](09-Softmax-and-Activations.md)

**The first question is what has changed in the business. The second is whether recent events could sustain or undo it.** The report keeps the measured change visible even when the latest headlines point the other way.

## Try it

For a browser interface with optional online results, run `python3 -m stocksml.dashboard`. The [feedback guide](10-Automated-Feedback-and-Outcomes.md) explains how a tracked review freezes a separate directional forecast and how independent owner results grade it. The following standalone review commands keep no forecast ledger.

From the project folder, use Python 3.9+ with internet access. The command prompts for a symbol if you leave it out in a terminal. Each run makes a fresh request for one company. There is no background polling, API key or installation step.

```sh
python3 -m stocksml
python3 -m stocksml RELIANCE
python3 -m stocksml 'M&M'
python3 -m stocksml NSE:INFY
```

The shell needs quotes around `M&M` because `&` has a special meaning. `INFY.NS` also works. The symbol lookup is open to NSE companies, subject to provider coverage and identity verification. New listings, renamed companies, funds, unusual reporting periods and unavailable feeds may yield a partial report. Check each date. A recent lookup can still show an old quarter or closing price.

| Read this first | What it tells you | What to do next |
| --- | --- | --- |
| Financial heading and comparison | How revenue and profit per ₹100 changed | Check the same quarter last year, the previous quarter and unusual items. |
| News assessment | Whether the displayed headlines raise risks, suggest benefits or leave the effect unclear | Follow the numbered lead. Verify issuer, amount, timing and role in the underlying disclosure. |
| Price and volume | How the market moved over a different window | Check for corporate actions before interpreting the raw change. |
| Missing evidence | Which comparison or provider failed | A failed feed and an empty search have different messages. Neither establishes that nothing happened. |

## A worked review using fictional numbers

Example Tools reports ₹120 crore of sales and ₹15 crore of net profit, up from ₹100 crore and ₹10 crore in the same quarter last year. The intervening three quarters each show ₹100 crore and ₹10 crore.

- Revenue rose **20%**. Profit rose **50%**. Net margin grew from 10% to 12.5%, a gain of **2.5 percentage points** (pp). The heading is **Improving revenue and margin**.
- The last close rose from ₹100 to ₹120 across 20 intervals. Volume is 200 against a prior average of 100, giving **2×**. This does not explain why the price moved.
- Suppose a headline reads *Example Tools wins a contract*. The review asks about delivery dates and costs. If the only headline instead reads *Vendor wins a contract from Example Tools*, the same word “wins” describes the vendor. The report gives context and withholds a benefit label.
- Add *Example Tools faces a tax demand*. The assessment becomes mixed and asks about the potential cash cost. The quarterly figures stay unchanged. A new headline can change what we investigate before it changes a measured outcome.

**The impact test.** The latest margin jump is large. Relative to the first of the last four quarters, the three gaps are $0,0,+2.5$ pp. The first gap never opened an episode at any tested tolerance. The reported support for that **original** shift is therefore 0%. The new gain needs future observations before we can judge its persistence. This distinction is central to our research.

## Algorithm for the methods appendix

Version `company-review-v1`. All thresholds below are exploratory design choices. The implementation uses [market.py](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/market.py), [news.py](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/news.py) and [judgement.py](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/judgement.py).

```text
T ← lookup start in India Standard Time
s ← normalise and validate one ticker
request quarterly table and closing history independently
if table contains an exact NSE identity, company name and usable data
    request issuer names and aliases in the last seven days
    filter, classify, then group duplicate headlines newest first
else
    withhold company news and report the identity or data failure
compare matching quarters and compute the financial description
select up to six stories and use only those stories for the news assessment
report the evidence, its dates, missing sources and a specific next check
```

### A · Financial comparison

Use the [quarterly results table](https://www.screener.in/company/INFY/consolidated/#quarters). Request consolidated figures first. On HTTP 404 only, try the ordinary company page. Require an explicit scope and ₹ crore units. Never join a standalone quarter to a consolidated quarter. Reject duplicate dates, future periods and misaligned rows. Exclude missing numbers and nonpositive revenue. An incomplete newest column blocks a current conclusion. Show up to five usable quarters.

Write $R_t$ for reported sales or revenue, $P_t$ for net profit and $t$ for the latest usable quarter end. Compare exact calendar quarters even if there are gaps.

$$
m_t=100P_t/R_t,\qquad
g_t=100(R_t/R_{t-4}-1),\qquad d_t=m_t-m_{t-4}.
$$

$m$ and $g$ are percentages. $d$ is measured in pp. Quarter-on-quarter comparisons use $t-1$. When earlier profit is nonpositive or current profit is negative, show the profit difference in ₹ crore. A percentage change through zero can reverse the apparent meaning.

| Decision order | Rule |
| --- | --- |
| Inadequate evidence | Withhold trend if the newest figures are unusable, the quarter ended over 155 days ago or the year-ago match is missing. |
| Financial business | A `Financing Profit` row flags a different reporting structure. Ask for asset quality, funding costs and capital adequacy. This test cannot identify every financial company. |
| Loss | Flag negative current net profit before comparing growth bands. |
| Direction | Revenue rises at $g_t\ge2$ and falls at $g_t\le-2$. Margin rises at $d_t\ge0.50$ and falls at $d_t\le-0.50$. Values between each pair are broadly stable. |
| Combined heading | Two rises indicate improvement, two falls indicate pressure. Opposite moves are mixed. If one variable is stable, name the one that moved. |

For four consecutive usable quarters, the nonfinancial report also checks the [original shift across the 0.20–0.50 pp range](02-Mathematics.md). The reference there is $m_{t-3}$, different from the year-ago comparison. Support measures how much of the tolerance range keeps the initial episode open. It cannot establish causality or forecast accuracy.

### B · Market context

The [TejHQ SDK documentation](https://github.com/tejhq/tej-sdk-py/blob/master/README.md) describes the NSE daily history interface. Request the trailing 90 calendar days through the lookup date, check the symbol and exchange, discard dates outside the window, and order unique observations. For at least 21 closes, report

$$
r_{20}=100(C_n/C_{n-20}-1),\qquad
v=\frac{V_n}{\sum_{j=1}^{20} V_{n-j}/20}.
$$

The volume denominator excludes today. Omit its ratio when the mean is zero. Withhold market movement if the newest close is over seven calendar days old. The measure spans 20 **observed** intervals. Missing sessions can lengthen the window. Raw prices can move on splits, bonuses or dividends. Opposing price and joint financial directions trigger a check, never an automatic reversal of the business assessment.

### C · News retrieval, attribution and deduplication

1. Search [Google News India RSS](https://news.google.com/rss/search?q=Infosys+when%3A7d&hl=en-IN&gl=IN&ceid=IN:en) using the verified company name stripped of its legal suffix plus selected aliases. Require a publisher, readable title, recognised article link and time with zone. Retain $0\le T-t_{\mathrm{pub}}\le168$ hours. Display IST. Publication time can differ from event time, first availability and later edits. [RSS 2.0](https://www.rssboard.org/rss-specification) defines the feed format.
2. Match complete name tokens, check uppercase for very short aliases, exclude known lookalikes, opinion phrases and trading boilerplate. A name mention can still refer to a subsidiary, a customer or a different company.
3. Assign the first matching topic in order of regulation, operations, orders, earnings, investment, capital and leadership. Otherwise use context. Uncertainty and negation suppress direction. Direct issuer patterns such as “wins a contract” and “faces a tax demand” produce potential support or risk. Conflicting cues can produce mixed evidence. The labels are hand-written prompts for verification. Articles and filings are not read by this step.
4. Keep the newest representative for an identical link or normalised title. For other pairs, remove issuer aliases and common words and form token sets $A,B$. Within 48 hours, require identical topic, directional label and numeric token sets, at least three shared tokens and Jaccard similarity

$$
J(A,B)=\frac{|A\cap B|}{|A\cup B|}\ge0.65.
$$

For example, *wins 200 crore rail contract* and *wins 200 crore rail contract today* share five of six tokens. $5/6\approx0.83$ passes. Changing 200 to 220 blocks the merge. This greedy comparison to retained items can miss paraphrases or merge distinct stories. Its worst case compares $O(n^2)$ pairs for $n$ relevant headlines.

5. Keep the two newest stories first. Fill up to six slots by prioritising directional evidence, then additional topics. For context or unconfirmed reports, skip topics already represented after the first two. A mixed item contributes both a risk and possible support. Choose a risk to investigate first, then a potential benefit, then a specific topic. Repetition never increases an impact score. Only the visible subset influences the text. Important stories can be missed.

## What belongs in the paper?

**Additional evidence review.** The [news and judgement lesson](14-News-and-Judgement.md) extends the current assessment with publisher clues, a relevance checklist, time horizons, conditional exposure calculations and local full-text analysis. Extra headlines and articles stay separate from the frozen voting rules described above.

**Parallel news trial.** The [forward trial](13-Forward-Trial.md) now freezes a second call on new eligible reviews. It uses a 72-hour screen, abstains on conflicts and holds the original weights fixed. The original seven-day vote remains the one used for learning.

**Now.** Document the algorithm, source constraints, example and [synthetic tests](https://github.com/CodeNebula-Dev/StocksML/blob/main/tests/test_current.py). Run `python3 -m unittest discover -s tests -v`. The tests check implementation behaviour. They supply no accuracy estimate on actual news.

**Next experiment.** Acquire a permitted, timestamped corpus with issuer IDs, article versions, financial revisions and first-seen times. Use two independent reviewers to label issuer, role, event identity, timing and expected impact channel. Include negatives and rejected items. Report coverage, precision, recall, pairwise duplicate errors, disagreement and abstention by sector. Split by date with copies of one event kept together. Compare matched future outcomes with financial data alone, then add verified events. Log the predicted direction, metric and horizon before observing the next filing. Account for concurrent events and avoid causal claims. See the [paper plan](../research/Paper-Plan.md).

**Scope.** Current data stays in memory for personal viewing. Respect [Screener's terms](https://www.screener.in/guides/terms/) and source permissions. Do not archive or republish these snapshots as study data. There is no automated collection from the [NSE website](https://www.nseindia.com/static/nse-terms-of-use). Provider formats and coverage can change.

The historical `--as-of` experiments stay offline. Today's table can reflect revisions and net profit can include non-controlling interests. The [adaptive learner](03-Online-Learning.md) uses dated owner profit from reviewed filings. Passing today's values or headlines into that replay would change the target and risk leaking future information.
