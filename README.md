# StocksML

**Phase 1 · Source** · Equity research for companies listed on India's National Stock Exchange (NSE)

**When something changes in a business, what impact does it leave behind, and how long does that impact last?** StocksML reviews a company's results, market activity and recent headlines. It explains what changed, flags risks and, when enough evidence is available, forecasts whether profit for owners per ₹100 of sales will rise, stay stable or fall next quarter.

[Open the dashboard](#open-the-dashboard) · [Try the guided example](Docs/13-Forward-Trial.md) · [Read the paper draft](research/Manuscript.md)

## 1. What do I enter?

Enter an NSE symbol such as `INFY` for Infosys and select **Review stock**. StocksML looks up the company and gathers the available data. You can also start with the [Infosys case study](03-Case-Study.md) or explore the fictional **Learning example** offline.

## 2. What does StocksML analyse?

| Evidence | Question it helps answer |
| --- | --- |
| Financial history | How do recent results compare with the previous quarter and the same quarter last year? |
| [Eight financial parameters](Docs/16-Parameter-Engine.md) | What do EPS, P/E, P/B, ROE, ROCE, debt to equity, profit margin and three-year sales growth add to the judgement? |
| [Bank measures](Docs/17-Banking-and-Forecasts.md) | What do bad loans, provisions, capital, interest margin, returns and funding say about the bank? |
| [Quarterly forecasts](Docs/19-Quarterly-Forecasts.md) | What might diluted EPS, operating revenue and profit for owners reach next quarter? How much did past errors change each estimate? |
| Revenue | Is the company earning more or less from sales? |
| Profitability | How much profit does it keep from each ₹100 of sales? |
| Market behaviour | How have closing prices and trading volume changed? |
| Recent news | Which headlines or permitted articles matter? What do the source, timing and amount tell us about the possible effect? |
| Lasting impact | Is an earlier shift in profit margin still visible, or has it faded? |
| Forecast | Do the business, market and news signals agree about next quarter's profitability? |
| Feedback | Which rules made smaller mistakes when the actual results arrived? |

## 3. What do I get back?

You get a **business judgement**, the figures and headlines behind it, a specific question to investigate and, for eligible companies, a **next-quarter forecast**.

**Which figures are predicted?** The eight cards in Parameters show reported or calculated evidence. The dashboard forecasts the [direction of next quarter's owner margin](Docs/17-Banking-and-Forecasts.md) and separately estimates [quarterly diluted EPS, revenue from operations and net profit attributable to owners](Docs/19-Quarterly-Forecasts.md). Each forecast has its own eligibility checks, score and learning history.

> **Fictional example · Harbour Works**
>
> Revenue rose 25% and net profit rose 56.25% from the same quarter last year. Net margin improved from 8% to 10%. A reported tax demand could put some of that gain at risk. Factory expansion plans remain unconfirmed.
>
> **What to check next** — How much could the tax demand cost, and when might the company have to pay?
>
> **Forecast** — Up. The model expects the profit attributable to owners per ₹100 of sales to rise by at least ₹0.50 from the previous quarter.

## 4. How does the model learn?

The **StocksML Adaptive Margin Ensemble** combines three rules. Each rule gets a vote and a weight that determines its influence. In the example, Business and Market vote Up, so the model saves an Up forecast. Then the company reports that owner margin fell from 10% to 9%.

| Rule | Saved vote | Influence before | Influence after |
| --- | --- | ---: | ---: |
| Business | Up · Miss | 33.33% | 22.41% |
| Market | Up · Miss | 33.33% | 22.41% |
| News | Down · Correct | 33.33% | 55.18% |

News gains influence because it called the decline correctly. **With the same votes, the next forecast would be Stable.** Business and Market still offset much of the News vote. The 55.18% measures influence, and the original Up forecast stays recorded as a miss. [Follow the calculation](Docs/12-Dynamic-Weights-and-GARCH.md).

**How fast should the weights change?** The original four-quarter component uses a fixed learning rate. A [parallel trial](Docs/21-Adaptive-Learning-Rates.md) automatically adjusts that rate after verified results. On [126 historical comparisons](reports/Adaptive-Rates.md) it marginally reduced revenue error and slightly increased the other three average errors. Open **Model** for owner-margin direction or **Forecasts** for amounts and EPS. Older calls remain unchanged.

**Does this transfer across sectors?** The [six-company study](Docs/22-Sectors-and-News-Impact.md) compares both learning rates and simple controls across IT services, pharmaceuticals, consumer goods and a diversified business. The [full results](reports/Sector-Comparison.md) include 76 releases, 208 matched forecasts and four reviewed events. On this sample, repeating the latest revenue was more accurate than either weighted model.

**Do trends and seasonality help?** Open **Forecasts → Compare models, weights and prediction ranges** for a separate estimate that learns from the last result, a fitted trend and the matching quarter adjusted for annual change. On the [same 208 historical forecasts](reports/Trend-and-Seasonality.md), it reduced revenue error against both learners at all six companies. Simple drift still had the smallest pooled revenue error. The [maths and examples](Docs/23-Trend-and-Seasonality.md) show where the seasonal estimate helped and where it hurt. Run `python3 -m stocksml.season_study` to reproduce the comparison offline. The unified estimate includes this trend and seasonality component.

**What if a company is new?** The [shared forecast](Docs/24-Shared-Forecasts.md) can start from one verified quarterly amount and changes at other firms. It adds same-sector evidence where available, learns from the company’s own results and updates after comparable outcomes. The earlier models still need four reports. A revision-only preview is excluded from learning. See the [held-out company tests](reports/Shared-Forecasts.md) for mixed results across measures. The sector matcher uses broad research groups and can abstain.

Open **Forecasts** or use `python3 -m stocksml MARUTI --track` to save eligible forecasts. Run `python3 -m stocksml.coverage MARUTI NESTLEIND COFORGE` for a temporary filing-only test with a configured results account. Omitting the symbols tests a 30-company panel. These live checks consume API quota. Run `python3 -m stocksml.transfer_study` for the offline replay.

**Which number should I read?** Start with the [unified forecast](Docs/28-Unified-Forecast.md). It combines all compatible methods for each quarterly measure. Open **How did we get this number?** for each method’s influence and rupee contribution. The range reflects both earlier misses and disagreement between the methods. In the [70-company historical simulation](reports/Unified-Forecast.md), 654 of 877 outcomes fell inside it (74.6% versus an 80% target). The estimate is experimental. Revenue errors increased against the previous blend on the six reviewed companies.

**Why do I still see older predictions?** A saved forecast never changes after issue. When no unified forecast was saved, the four-quarter or shared estimate remains available. [Work through ₹15.94 and ₹19.24](Docs/27-Forecast-Comparisons-and-Regimes.md) to see why those methods disagree.

**How does the model learn?** Open **Forecasts → Compare models, weights and prediction ranges**. The adaptive blend learns separately for EPS, revenue and owner profit. The **Recent change trial** checks whether earlier errors after a similar rise or fall help. [Historical results](reports/Regime-Comparison.md) were mixed. Choose **Learning example → Forecasts → Reveal result** to see a miss change future weights. [How the blend works](Docs/25-Adaptive-Selection-and-Uncertainty.md) · [Matched results](reports/Adaptive-Selection.md)

**How does uncertainty adapt?** The [calibration trial](Docs/26-Adaptive-Calibration.md) changes future range widths based on earlier hits and misses. Open **Forecasts** to compare the two ranges. In a [historical study of 70 additional NSE firms](reports/Adaptive-Calibration.md), coverage increased from 71.0% to 74.1%. The target was 80%. Wider ranges hurt the score on short histories. Only 20 firms had outcomes for the full model set. The original blend range remains a comparison.

## 5. How does everything connect?

```mermaid
flowchart TD
    A[Enter an NSE symbol] --> B[Collect financials, market data and news]
    B --> C[Measure changes and check what lasted]
    C --> D[Explain the judgement, risks and uncertainties]
    D --> E{Enough evidence for a forecast?}
    E -->|No| F[Show what is missing]
    E -->|Yes| G[Save the forecast, votes and weights]
    G --> H[Wait for verified quarterly results]
    H --> I[Grade the forecast and each vote]
    I --> J[Update this company's weights]
    J -->|Next review| B
```

## 6. What works today?

| Status | Capability |
| --- | --- |
| **Available** | NSE lookups, financial comparisons, price and volume analysis, headline filtering and risk checks, subject to data coverage |
| **Available** | [News and judgement](Docs/14-News-and-Judgement.md) with local article analysis, relevance scores, source checks, time horizons, conditional impact estimates and explanations for skipped votes |
| **Available** | Margin persistence analysis, explained forecasts for eligible companies, a searchable glossary and interactive learning examples |
| **Available with source limits** | All eight measures from [Pre](Pre.md) in **Parameters**. Provider figures and proxies are labelled. Reviewed inputs support the filing-based formulas. Recognised financing companies are excluded from this set. |
| **Available with source limits** | [Eight bank measures](Docs/17-Banking-and-Forecasts.md) with separate reporting dates and missing-input explanations. Banks receive a descriptive review only. |
| **Experimental** | Separate next-quarter EPS, revenue and net profit estimates after four comparable reports. Compare the [initial study](reports/Quarterly-Comparison.md) and [expanded historical results](reports/Sector-Comparison.md). |
| **Research trial** | The [adaptive blend](Docs/25-Adaptive-Selection-and-Uncertainty.md) beat the fixed-rate model on all three numerical measures in replay. Simpler alternatives still won. Its ranges contained 72.5–75% of outcomes against an 80% target. |
| **Available for research** | Conditional sales schedules for orders with a clear term, charge scenarios and [margin changes after reviewed announcements](Docs/22-Sectors-and-News-Impact.md). |
| **Available with verified results** | Tracking saved forecasts, scoring outcomes and automatically updating each company's weights |
| **Experiment** | [A second prediction based on similar news conditions](Docs/15-Context-and-Forward-Pilot.md) alongside each new forecast. The original prediction stays fixed. |
| **Under evaluation** | Real-world accuracy, the value of news and whether changing weights improves predictions |
| **Outside the current release** | Fair-value estimates, future share prices and buy or sell recommendations |

## 7. What are we building towards?

Our goal is to help investors form an independent judgement about a company by answering five questions.

1. Is this a good business?
2. Is it improving or deteriorating?
3. How likely are those changes to last?
4. Is the current share price justified?
5. What could happen next, and what are the risks?

Today, StocksML focuses on business performance and the persistence of changes in profitability. Valuation and longer-term forecasts remain research goals. [Explore the implementation plan](04-Implementation-Plan.md).

## Open the dashboard

**StocksML Adaptive Margin Ensemble** is our proposed name. Read the [working manuscript](research/Manuscript.md) or [try the guided example](Docs/13-Forward-Trial.md). The dashboard estimates how profit for owners per ₹100 of revenue will change next quarter. The **Forecasts** tab shows three separate numerical estimates, their inputs, and how each learned from earlier errors.

From the project directory, run the following with Python 3.9 or later. It opens a private browser interface at `http://127.0.0.1:8765`.

```sh
python3 -m stocksml.dashboard
```

Running the command again reopens the dashboard on the same port. The first process keeps monitoring results. Use `--no-browser` to print the address without opening a tab. If another app occupies port 8765, run `python3 -m stocksml.dashboard --port 0` to choose a free port. To change the results key, stop the original server with Ctrl+C before restarting.

1. Select **Reveal result** on the fictional example. See how a missed forecast changes the next decision without changing the original.
2. Enter an NSE ticker and select **Review stock**. Check the business judgement, financials, market activity, persistence and news. Eligible reviews can save **owner-margin direction**, **diluted EPS**, **revenue** and **net profit** forecasts.
3. Open **Feedback** for [five questions and answers about the prediction](Docs/14-News-and-Judgement.md#read-the-five-answers-for-one-forecast). Use **Forecast quarter** to switch between saved calls. **Track record** shows pending calls and grades by company. Expand **Did changing the weights help?** to compare six methods on the same targets. The independent [Softmax lab](Docs/09-Softmax-and-Activations.md) lets you experiment with the learning rate.
4. Select **Model** to change the assumed result and learning rate without saving changes. Open **Glossary** or select a dotted term for definitions. **News** explains which headlines pass a parallel 72-hour screen. Only newly saved paired calls can test this screen.
5. Under **News**, paste text you have permission to analyse or supply [private article files](Docs/14-News-and-Judgement.md). See the source assessment, timing and potential financial scale. Under **Feedback**, check which votes mattered, why a rule skipped and the exact outcome required to match a call. These research features leave the original forecast and learned weights intact.
6. In **Learning example → Model**, switch between a one-day-old and a four-day-old headline. See why the same three votes can produce two different decisions. **Track record** shows the 12 planned company-quarters for the [2027 pilot](Docs/15-Context-and-Forward-Pilot.md).
7. Open **Parameters**. Compare the current and prior year, expand each calculation and move the price slider. In [Harbour Works](Docs/16-Parameter-Engine.md), higher borrowing qualifies an otherwise favourable annual review. The price exercise changes the two valuation multiples while preserving all saved forecasts.
8. Choose **Learning example → Parameters → Try the bank example**. Meadow Bank shows all eight measures with fictional figures. Look up `HDFCBANK`, `ICICIBANK` or `SBIN` to inspect which disclosures are available today.
9. In **Learning example → Forecasts**, select **Diluted EPS**, **Revenue** or **Net profit**. Reveal the quarterly result. Compare what changed because the company reported new numbers with what changed because the weights moved.

Preview the pilot without saving changes with `python3 -m stocksml.trial`. To also review INFY, TCS and HCLTECH during open pilot windows, start the dashboard with `python3 -m stocksml.dashboard --trial`. The extra reviews run after 18:00 IST while the process is running. Grading still requires a results source.

For a local preview without starting the server, use `python3 -m stocksml.readiness`. It checks eligible filings against a temporary copy of the private ledger. To reproduce the [learning-rate experiment](reports/Learning-Rates.md), use `python3 -m stocksml.rates`.

### Automatic filing checks

On macOS, run `python3 -m stocksml.connect --automate` to verify a TejHQ key, store it in Keychain and check tracked companies every six hours while logged in, even with the dashboard closed. The [setup guide](Docs/20-Live-Results-and-Trend.md) covers requirements and the M&M accounting exception. Use `python3 -m stocksml.connect --status` for a live test, `python3 -m stocksml.connect` to change the key privately and `python3 -m stocksml.connect --stop` to remove the schedule. Never put credentials in project files or chat.

The dashboard also accepts `TEJHQ_API_KEY` in its launching environment. The [free results feed](https://tejhq.dev/results) covers the latest quarter. Capture the reference before the next release. Supply reviewed [filing CSVs](Docs/01-Data-Engine.md) in `data/private/outcomes/` for amounts and margin or `data/private/eps/<SYMBOL>.csv` for diluted EPS. Missing results leave calls pending. A comparable outcome triggers scoring and reweighting. A margin grade can trigger the next review while the following quarter is open.

**News is independent of TejHQ results.** Open **News** for the current seven-day review. **Stable** means support and risk were both present. **Reviewed · no vote** means the selected headlines supplied no clear direction. **Feedback** preserves the original vote. A new review cannot change it.

For a temporary connection, use `python3 -m stocksml.dashboard --ask-key` and enter the key at the hidden terminal prompt. It stays in memory for the session. The [feedback methods and worked example](Docs/10-Automated-Feedback-and-Outcomes.md) explain the thresholds, scope, data requirements, limitations and paper evaluation. Records stay in `data/private/forward.sqlite3`. No key or internet connection is needed to explore the fictional example.

## Look up a company in the terminal

From the project directory, use Python 3.9 or newer with internet access. No packages or API keys are required. Enter a single NSE company symbol at the prompt or supply it directly.

```sh
python3 -m stocksml
python3 -m stocksml RELIANCE
python3 -m stocksml 'M&M'
```

Add `--track` to save a current call to the dashboard ledger. Run `python3 -m stocksml.dashboard --check` for one results check. The default terminal lookup stays transient.

The [automated review](Docs/08-Automated-Data-and-News.md) compares quarterly sales, net profit and margins, checks closing prices and volume, and identifies risks or opportunities in the last seven days of headlines. Start with the dated figures, then follow the specific question and article links. Coverage varies. The judgement uses transparent rules and can withhold a conclusion. It provides no price target or trading signal.

The lookup sends the symbol to Screener and TejHQ and the verified name and aliases to Google News. Use it for personal viewing under the [source conditions](01-Source.md). It keeps responses in memory. Current tables and headlines never enter historical training.

## Try the quarterly forecasts

Run `python3 -m stocksml.unified_study` for the matched comparison of the unified forecast and its alternatives. Add `--download` to include the 70-company simulation. In the dashboard, open **Learning example → Forecasts** to see the new estimate and its range without affecting the live tracker.

Run `python3 -m stocksml.regime_study` to compare the recent change trial with the existing methods. Add `--download` to include the same 70-company archive used in the range study.

Run `python3 -m stocksml.calibration_study` for the reviewed range comparison. Add `--download` for the separate pinned public archive. This wider simulation uses estimated reporting dates and keeps its results out of the live tracker.

Run `python3 -m stocksml.selection_study` for the offline comparison. The [report](reports/Adaptive-Selection.md) includes one-filing starts, full histories and the historical owner-margin test. New verified outcomes update future weights and ranges automatically when the tracker checks results.

Enter **INFY**, choose **Review stock → Forecasts → Revenue**, then **Refresh latest**. This requests the public company table, daily close and recent headlines again. With a results key it also requests the selected issuer’s filings immediately. Each card separates **Reported** from **Predicted** with the quarter and unit. Check the dates because market closes and quarterly disclosures update at different times.

The [live results guide](Docs/20-Live-Results-and-Trend.md) explains missing history, duplicate sources and the new trend benchmark. Four recent public sales figures can give an unsaved preview when verified history is incomplete. Only comparable releases can grade saved calls. The trend benchmark is scored separately on newly recorded revenue predictions.

Review `INFY`, `TCS`, `HCLTECH`, `SUNPHARMA`, `TATACONSUM` or `RELIANCE` and open **Forecasts**. These six companies have bundled quarterly inputs through September 2026. A first estimate requires an open target quarter. The public company review and the results feed are separate. If a forecast is **On hold**, check the missing quarter dates and feed status. Later releases and other companies need connected results or reviewed local files. See [coverage, units and the RELIANCE example](Docs/19-Quarterly-Forecasts.md).

Try **SUNPHARMA → News** for the June 2025 charge and its subsequent margin history. **Model** compares average errors for that company. In **Learning example → News**, reveal the result and expand the eight-month order to see two possible delivery schedules. Run `python3 -m stocksml.sectors` to reproduce the cross-sector tables offline.

Run `python3 -m stocksml.comparison` to reproduce the [matched comparison](reports/Quarterly-Comparison.md) offline. There are 11 scored quarters apiece for Infosys, TCS and HCLTech per measure. Adaptive weights beat equal weights on pooled revenue error only. Repeating the most recent revenue and using the four-quarter mean for EPS and net profit produced smaller average errors. These are historical tests.

Run `python3 -m stocksml.eps` to reproduce the [Infosys EPS replay](reports/EPS-Infosys.md) offline. The adaptive model averaged ₹1.4364 absolute error per share across 11 graded quarters. The four-quarter mean achieved ₹1.3352. This development example leaves the live track record unchanged.

Run `python3 -m stocksml INFY --track` for a live review. The [EPS guide](Docs/18-Adaptive-EPS.md) explains the data contract, automatic grading, handling of share changes and the difference between replay and live weights.

## Watch a model learn

The [model card](Model/README.md) explains the training data, why the learner needs no neural activation and which inputs affect the forecast. [Try a fictional fourth company](Model/02-Stocks-and-News.md) to see what a CSV import enables and where the current news coverage ends.

Start with the [learning guide and worked lab](Docs/00-Start.md). A local data engine now replays **31 dated filings** for INFY, TCS and HCLTECH. The first numerical judgement estimates next-quarter owner profit margin. When its first reported result becomes eligible, the model measures the error, updates the weights of three rules for that company and freezes a new forecast. The older forecasting record stays unchanged.

```sh
python3 -m stocksml.learn --as-of 2024-07-18
python3 -m stocksml.learn --as-of 2024-07-19
python3 -m stocksml.learn --as-of 2026-04-24
```

Find the INFY forecast for June 2024. On the 18th it is pending. On the 19th the direction is correct, but the estimate is too high by 2.0726 percentage points. [Reproduce the update by hand](Docs/03-Online-Learning.md).

**First replay.** The [report](reports/Adaptive-2026-04-24.md) scores 19 predictions and leaves three pending. The adaptive model's mean absolute error of 1.1219 pp exceeded the four-quarter mean's 0.9610 pp. These companies and dates are development examples. We have no independent evidence of predictive advantage.

**FY26 extension.** The [expanded comparison](reports/Validation-FY26.md) includes eight additional TCS and HCLTECH filings. On 27 scored targets, adaptive and equal weights both got 21 directions right. The four-quarter mean predicted margin size more accurately. [Dynamic weights and GARCH](Docs/12-Dynamic-Weights-and-GARCH.md) explains what learns, what stays fixed and how the dashboard tests news separately.

Reproduce the comparison or inspect all 39 releases and forecast events in memory. These commands leave the original study and private dashboard records untouched.

```sh
python3 -m stocksml.validation
python3 -m stocksml.learn --as-of 2026-04-24 --feed research/filings-fy26.csv --json
```

Use the [data engine guide](Docs/01-Data-Engine.md) for the CSV format, SQLite history, automatic local folder watcher and JSON export. Reviewed files supply the historical facts. Keep private data inside `data/private/`.

Open `Model/softmax-lab.html` locally in a browser from the [project folder](https://github.com/CodeNebula-Dev/StocksML/tree/main/Model). Select a dotted label for an explanation or follow the [Softmax lab glossary and walkthrough](Docs/11-Softmax-Lab-Glossary.md) alongside the experiment. See [Softmax and activations](Docs/09-Softmax-and-Activations.md) for the derivation.

## Run the original impact experiment

The historical experiments run offline with the standard library. Open the [example report](reports/INFY-2025-10-17.md) or run the following commands.

```sh
python3 -m stocksml INFY --as-of 2025-04-21
python3 -m stocksml INFY --as-of 2025-10-17
python3 -m stocksml INFY --as-of 2025-10-17 --threshold 0.20
python3 -m stocksml demo --through 2
python3 -m stocksml demo
python3 -m unittest discover -s tests -v
```

**First question.** Did the March 2025 improvement in Infosys owner margin persist? Compare the first two reports. The program uses the December 2024 margin as a fixed reference and requires two successive quarters inside ±0.50 percentage points to confirm a fade. Try ±0.20 instead. The same filings lead to a different classification. These are test settings, and the reference is descriptive. It cannot isolate a cause.

**Coverage.** The original impact report stays anchored to March 2025 and uses five consecutive INFY quarters through March 2026, plus March 2025 results for TCS and HCLTECH. The learning replay also includes eight earlier quarters for each company, starting in March 2023. Each report links to the original filings. Try 21 and 23 April 2025 to see when HCLTECH first appears as a peer. The cutoff is 18:00 IST. The input file `stocksml/filings.csv` assigns illustrative availability dates using the next trading session after each dated release, following the [Source rules](01-Source.md). See the [2025 NSE holiday calendar](https://nsearchives.nseindia.com/content/circulars/CMTR65587.pdf) and [January 2026 update](https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf). No intraday timestamps or live feed are assumed.

**Second question.** What happens if the change is zero but a benefit remains? The fictional `demo` reproduces the [six-quarter example](05-Measuring-Impact.md). Its threshold is in rupees per unit. The [quarter guide](06-Quarters.md) explains every column and why Q5 and Q6 appear. Reports print as Markdown. Save a new file for each cutoff to keep earlier reviews intact.

## Reading path

| Note | What you will be able to do |
| --- | --- |
| [Project tool goal · Product and UX](ProjectTOOLGoal.md) | Walk through the proposed dashboard, see how a judgement is formed and understand what we will build first. |
| [Pre · Original notes](Pre.md) | Recognise the market terms, financial statements and five evaluation questions. |
| [01 · Source](01-Source.md) | Find evidence, check when it became public and separate a new event from repeat coverage. |
| [02 · Parameters](02-Parameters.md) | Calculate the eight ratios and growth measures in Pre, interpret price and volume, and spot misleading comparisons. |
| [03 · Case study](03-Case-Study.md) | Compare Infosys, TCS and HCLTech, reconcile two headlines and write a judgement for each horizon. |
| [04 · Implementation plan](04-Implementation-Plan.md) | Follow the build from manual research through data collection, testing and monitored forecasts. |
| [05 · Measuring impact](05-Measuring-Impact.md) | Estimate how much of a benefit remains, when it fades and how sensitive the answer is to the comparison. |
| [06 · Financial quarters](06-Quarters.md) | Map fiscal and demo quarters, calculate QoQ and YoY growth, and identify when a filing becomes usable. |
| [Adaptive model · Lessons and lab](Docs/00-Start.md) | Build a forecast, score it after the filing, calculate the next weights and test the model against simple rules. |

## Research paper

**Does measuring persistence across a range of thresholds help predict next-quarter profitability?** The [paper plan](research/Paper-Plan.md) develops a candidate algorithm, gives its proof and a runnable check, and sets out the ML comparisons. Originality and predictive value remain open questions.

The [adaptation study](Docs/05-Research-and-Novelty.md) separates the effect of changing inputs from the effect of earlier weight updates. It defines fixed-weight and adaptive controls.

The [annotated reading list and filing register](research/References.md) connects each source to the research question. Import `research/references.bib` into a reference manager or LaTeX project to reuse the citations.

## One company, three questions

| Horizon | Question | Evidence to start with |
| --- | --- | --- |
| 1 and 5 trading sessions | Has genuinely new information changed the near-term outlook? | Event timing, what was expected, market reaction, volume and volatility |
| About 3 months | Are earnings and cash flow improving enough to support the valuation? | Results, guidance changes, peer comparisons and price paid |
| 1 and 3 years | Could the business compound earnings per share, and how sensitive is the return to the entry price? | Capital returns, reinvestment, balance sheet, dilution and valuation scenarios |

Each report should show the measured impact, alternative explanations and remaining uncertainty. Use historical facts to establish context. Save the independent analysis before comparing it with earlier opinions. **Insufficient evidence** is a valid conclusion. We have no evidence of forecasting skill yet.

## First study group

Start with **INFY, TCS and HCLTECH**. Comparing three IT services businesses lets us learn the ratios within one industry. All three appear in [NSE Indices’ dated Nifty 50 list, exhibit 26, 27 February 2026](https://www.niftyindices.com/docs/default-source/indices/nifty-50/nifty-50-whitepaper_2026.pdf#page=22). This is a teaching sample selected after the fact. A historical test needs membership records for each date and a much broader sample.

## Working with these notes

The project folder holds the originals. After editing project Markdown, run `python3 scripts/sync_notes.py` from the project root. It copies the notes into `~/Obsidian/StocksML/`, keeps subfolders, and reports conflicting vault edits for review. It never removes vault notes. Run `python3 scripts/sync_notes.py --check` to verify the copies without writing.

The project repository is [CodeNebula-Dev/StocksML](https://github.com/CodeNebula-Dev/StocksML). Keep credentials, downloaded market datasets and full news articles out of the repository and the notes.
