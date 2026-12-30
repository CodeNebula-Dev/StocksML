# 20 · Refreshing results and testing the revenue trend

[Start](00-Start.md) · [Quarterly forecast model](19-Quarterly-Forecasts.md) · [Paper plan](../research/Paper-Plan.md) · [Implementation plan](../04-Implementation-Plan.md)

## Reading the screen

Enter **INFY**, then select **Review stock → Forecasts → Revenue**. Use **Refresh latest** to repeat the online review while keeping the same tab and measure open. The dashboard must be running. Launch it from the project directory with `python3 -m stocksml.dashboard`.

| Label | What it tells you |
| --- | --- |
| Last check | When StocksML started the lookup in India Standard Time. A lookup can fail, so check the source messages too. |
| Latest reported quarter | The newest complete quarter in the public company table. Quarterly accounts can lag today's date by several months. |
| Close | The latest available daily close and its date. Prices here are end-of-day observations. |
| Reported | A published amount for the quarter on the card. A saved forecast uses the eligible filing. A sales preview uses the public table. |
| Predicted | The model's estimate for the indicated target quarter. A click on Refresh latest leaves the original saved number unchanged. |
| Awaiting result | There is a saved prediction. The matching eligible actual must arrive before the model can score it. |
| Preview only | A temporary sales estimate from four recent public quarters. The preview has no entry in the track record and cannot update weights. |
| Tracking on hold | A new eligible prediction cannot be saved yet. Read the reason and the missing dates. |
| Trend benchmark | A second revenue estimate used for a separate comparison. Its errors do not affect the adaptive weights. |

## Where the latest data comes from

A review requests the company table, recent closing prices and trading volume, then recent headlines when the issuer is verified. The public company table stays in memory for personal viewing. [Company review method](08-Automated-Data-and-News.md) · [Screener terms](https://www.screener.in/guides/terms/)

**Refresh latest** also checks reviewed files and asks the connected results feed for this ticker immediately, even inside the normal six-hour interval. Other companies keep their usual schedule. The timestamp inside **Where do these figures come from?** refers to the last successful results request. A failed attempt leaves this timestamp unchanged. Background polling checks local files roughly every 30 seconds while the app runs. It does not continuously refresh public pages or stream trades.

### Connect TejHQ and run checks with the dashboard closed

Use the same Python installation and project directory for setup and removal. The macOS helper uses the Security framework through PyObjC. If the bridge is missing, install it in that Python environment with `python3 -m pip install pyobjc-framework-Security`. The dashboard can also use a session key via `python3 -m stocksml.dashboard --ask-key` or an environment key via `TEJHQ_API_KEY`. An explicit session key takes priority, followed by the environment and then Keychain.

| Command | What happens |
| --- | --- |
| `python3 -m stocksml.connect --automate` | Reuse the saved key or prompt privately, verify an eligible INFY response, save a new key in macOS Keychain, then load a login job. |
| `python3 -m stocksml.connect --status` | Display the credential source and job-file presence, then make a real INFY request. A job file alone cannot prove that the last run succeeded. |
| `python3 -m stocksml.connect` | Enter a replacement at the hidden prompt. Restart older dashboard sessions. The next background check reads the saved key again. |
| `python3 -m stocksml.connect --stop` | Unload the login job and remove its settings. Keychain and the private ledger are preserved. |

Get a credential from [TejHQ keys](https://tejhq.dev/keys). Keep it out of commands, notes and Git. If it was exposed, replace it and revoke the old credential at the provider. The Keychain item is named **StocksML TejHQ**. The job file at `~/Library/LaunchAgents/dev.codenebula.stocksml.results.plist` contains the Python path, project folder, command and schedule. The helper reads the key directly from Keychain each run.

The job runs when loaded and requests a six-hour interval while logged in. Sleep, logout or a locked keychain can delay or prevent collection. Each run checks registered companies, imports eligible results and can trigger a follow-up review after a margin grade. It does not continuously collect news. The dashboard also checks independently while open, so both can use quota. Repeated observations cannot grade the same forecast twice. The dashboard retries failed requests after 15 minutes while open. The background job waits for its next scheduled run.

Open **Track record → How results arrive** for the last background check, successful requests and warning count. The summary file is `data/private/filing-monitor.plist`. **Verified** indicates a successful results request in the current tracker session. Check the quarter dates and individual warnings as well. A response cannot establish that every financial field is usable.

On 30 December 2026 an authenticated check returned a single quarter ending 30 September 2026 for each of INFY, RELIANCE and M&M. The first scheduled check completed three requests with zero warnings. These observations verify collection and parsing. They provide no new target outcomes. A new stock may still need three earlier filings for its first numerical forecast. [Results API coverage](https://tejhq.dev/results)

### Why does M&M require a revenue review?

The September 2026 issuer statement shows ₹57,514.98 crore of operating revenue plus ₹38.15 crore of investment income on a separate line. The connected field returned ₹57,553.13 crore after conversion. The difference equals the separate income line. Mixing definitions changes both revenue and the denominator of owner margin. [Mahindra consolidated statement, page 2](https://www.mahindra.com/sites/default/files/2026-11/2.%20Outcome%20of%20Board%20Meeting%20-%205th%20November%202026.pdf#page=2)

The tracker therefore accepts reviewed M&M operating revenue and margin only, pending confirmation of a consistent field mapping across periods. Diluted EPS and profit attributable to owners can still enter independently when eligible. No constant ₹38.15 correction is applied to other quarters. This guard is visible in the dashboard even when the request succeeds.

### What changed for INFY?

Two valid citations pointed to the same September 2026 results. The earlier check compared the entire CSV row, so a different link caused a failure. A single disputed row could stop the amount forecasts for every company.

The check now groups statements by issuer, quarter end and eligibility date. It requires the same publication date, consolidation scope, accounting basis, units, current amounts and all comparative amounts. Equivalent decimals such as 49244 and 49244.00 match. Each source URL must still validate. When only the citation differs, one original is retained for the calculation. A real disagreement pauses the affected issuer's conflicting amount inputs and identifies the disputed field. The original margin study keeps its original data coverage. [Infosys consolidated results](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q2/documents/q2-and-h1-fy27-financial-results-auditorsreports.pdf#page=12) · [Board outcome](https://www.infosys.com/investors/documents/exchange-filings/2026/outcome-board-meeting23oct2026.pdf)

| INFY measure | Reported 30 Sep 2026 | Predicted 31 Dec 2026 with initial weights |
| --- | ---: | ---: |
| Diluted EPS | ₹19.30 | ₹18.11 |
| Revenue from operations | ₹49,244 crore | ₹47,352.33 crore |
| Profit attributable to owners | ₹7,823 crore | ₹7,387.92 crore |

These are first estimates calculated in an isolated test. The public overview can show ₹7,838 crore of group profit. Of that, ₹15 crore belongs to non-controlling interests. The forecast uses the ₹7,823 crore attributable to owners. [Infosys quarterly statement, page 12](https://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q2/documents/q2-and-h1-fy27-financial-results-auditorsreports.pdf#page=12)

### What happens if online figures disagree?

Public sales may follow a different definition or rounding convention. With a pending call and the same base quarter, StocksML checks all four public sales values against the saved revenue inputs. It flags differing quarters and preserves the filed figures. For example, compare [Reliance's reported operating revenue](https://www.ril.com/sites/default/files/2026-11/SE_IFF.pdf#page=10) with its [public sales table](https://www.screener.in/company/RELIANCE/consolidated/#quarters). Never substitute group profit for owner profit or basic EPS for diluted EPS.

If filing history is incomplete, a recent, complete consolidated review of a non-financial company may still show a sales preview for an open quarter. For four consecutive public sales figures $a,b,c,d$ ordered oldest to newest, the preview is

$$
\hat S=\frac{d+a+(a+b+c+d)/4}{3}.
$$

For ₹900, ₹920, ₹970 and ₹1,000 crore this gives ₹949.17 crore. It has fixed equal weights. Gaps, stale data, a failed filing check or an ended target period block the preview. Only the verified tracking path can learn.

## Testing the trend idea

In the [historical comparison](../reports/Quarterly-Comparison.md), actual revenue exceeded every rule in 28 of 33 cases. A weighted average cannot rise above its largest input. The benchmark tests whether continuing the average quarterly change helps.

Write $y_t$ for current operating revenue. Four observations give **three** quarter-to-quarter changes. Their sum telescopes to $y_t-y_{t-3}$. The next trend estimate is

$$
\hat y^{\mathrm{trend}}_{t+1}=y_t+\frac{y_t-y_{t-3}}{3}.
$$

For INFY, the first and last values are ₹45,479 and ₹49,244 crore. The change of ₹3,765 crore covers three steps, or ₹1,255 crore per step. The benchmark predicts ₹50,499 crore. The adaptive prediction remains ₹47,352.33 crore. Neither is a published December result. An abrupt decline can make linear extrapolation overshoot or even become negative. The benchmark stays unadjusted for this test.

The app freezes the benchmark **only with new tracked revenue calls**. Older predictions never receive a benchmark retrospectively. At grading, the two absolute errors are $|y-\hat y^{\mathrm{trend}}|$ and $|y-\hat y^{\mathrm{adaptive}}|$. The dashboard compares their means over exactly the same graded pairs per issuer. In the fictional learning example, sales of ₹1,100 crore give misses of ₹66.67 and ₹150.83 crore respectively. This example illustrates scoring only.

### Proposed paper evaluation

Use the four quarter ends in 2027 for INFY, TCS and HCLTECH. That gives 12 planned company-quarters. Count a pair if both estimates were frozen at least 30 calendar days before quarter end and the original comparable outcome was captured within 90 calendar days after quarter end. Record missing, late and excluded observations separately. Report the paired difference in mean absolute error, trend minus adaptive, alongside last quarter, year ago, four-quarter mean and equal weights on those same dates. A negative difference favours trend. The dashboard displays all matched live grades. The paper must separately apply these proposed date and cohort filters. The prior 33 observations motivated this hypothesis and remain outside this evaluation.

**Reproduce the offline checks** with `python3 -m unittest discover -s tests -p 'test_quarterly_forecasts.py'` and `python3 -m unittest discover -s tests -p 'test_connection.py'`. The private monitoring ledger stays separate from the offline historical comparison. Follow the [adaptive rate example](21-Adaptive-Learning-Rates.md) to see how grading changes the next forecast.
