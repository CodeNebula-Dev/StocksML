# StocksML

**Phase 1 · Source**  
Indian equities on the NSE · Company reviews, forward tracking and historical forecast experiments

**What impact did a change leave behind, how long has it lasted, and what does it mean at the price being paid?** StocksML aims to form a fresh judgement from the evidence available on each research date. We will evaluate forecast performance separately on unseen data.

Start with the [Infosys case study](03-Case-Study.md). How much did the company earn for its shareholders per ₹100 of sales? Use the financial statements to form a view on whether that level could last, then compare it with the headlines.

## Open the dashboard

**StocksML Adaptive Margin Ensemble** is our proposed name. Read the [working manuscript](research/Manuscript.md) or [try the guided example](Docs/13-Forward-Trial.md). The dashboard estimates how profit for owners per ₹100 of revenue will change next quarter.

From the project directory, run the following with Python 3.9 or later. It opens a private browser interface at `http://127.0.0.1:8765`.

```sh
python3 -m stocksml.dashboard
```

Running the command again reopens the dashboard on the same port. The first process keeps monitoring results. Use `--no-browser` to print the address without opening a tab. If another app occupies port 8765, run `python3 -m stocksml.dashboard --port 0` to choose a free port. To change the results key, stop the original server with Ctrl+C before restarting.

1. Select **Reveal result** on the fictional example. See how a missed forecast changes the next decision without changing the original.
2. Enter an NSE ticker and select **Review stock**. Check the business judgement, financials, market activity, persistence and news. Eligible reviews automatically save a forecast of next quarter's **owner-margin direction**.
3. Open **Feedback** to see the votes and **Track record** to see pending calls and grades by company. Expand **Did changing the weights help?** to compare six methods on the same targets. The independent [Softmax lab](Docs/09-Softmax-and-Activations.md) lets you experiment with the learning rate.
4. Select **Model** to change the assumed result and learning rate without saving changes. Open **Glossary** or select a dotted term for definitions. **News** explains which headlines pass a parallel 72-hour screen. Only newly saved paired calls can test this screen.

For a local preview without starting the server, use `python3 -m stocksml.readiness`. It checks eligible filings against a temporary copy of the private ledger. To reproduce the [learning-rate experiment](reports/Learning-Rates.md), use `python3 -m stocksml.rates`.

**To grade real calls**, keep the app running and supply reviewed [filing CSVs](Docs/01-Data-Engine.md) in `data/private/outcomes/` or set `TEJHQ_API_KEY` in the launching environment for [online quarterly results](https://tejhq.dev/results). The free key supplies only the latest quarter. Capture the reference quarter before the next release. Missing results leave calls pending. A new eligible outcome triggers scoring, reweighting and a fresh review when the following quarter is open. Press Ctrl+C to stop and rerun to resume.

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
