# StocksML · Product goal and user experience

[Project home](README.md) · [Source](01-Source.md) · [Parameters](02-Parameters.md) · [Case study](03-Case-Study.md) · [Implementation plan](04-Implementation-Plan.md)

**Phase 1 · Source** — Product proposal for Indian equities on the NSE. Launch the implemented [dashboard and direction tracker](Docs/10-Automated-Feedback-and-Outcomes.md) with `python3 -m stocksml.dashboard`. The broader valuation, comparison and return experiments below remain planned work.

## Our goal

**Our goal is to understand the impact a change leaves behind and form an independent view of what that means for a company and its shareholders.** Choose a company, a date and a time horizon. StocksML should answer four questions.

1. **What impact can we observe, and what has lasted?** How large is the effect, who feels it and what might become the new normal?
2. **Why does it matter** at the price being paid and over the chosen horizon?
3. **What independent judgement does the evidence support?** Which other explanations fit, and where should we keep an open mind?
4. **How well have similar predictions worked** on data the model had never seen?

### When the change stops but the impact continues

Imagine a company whose cost per unit falls from ₹60 to ₹55 and stays there. By the next quarter, the quarter-over-quarter change is **zero**. The company still spends **₹5 less per unit** than it did before. At 100,000 units per quarter, that amounts to **₹5 lakh per quarter** at the same volume and product mix.

That saving is the starting point for analysis. Did customers receive it through lower prices? Did the company retain it as margin, reinvest it or absorb higher costs elsewhere? Has the lower cost survived several comparable periods? A model that only detects fresh changes could miss the continuing benefit entirely.

The first useful result is a **dated company report** that explains what persists, what has faded and what remains uncertain. Each review starts from the underlying evidence. Historical observations establish context. Earlier judgements stay out of the analysis until the new view is recorded. Forecast performance is a separate question we can measure over many cases.

We will start with **Infosys, TCS and HCLTech**. These three companies give us a manageable industry comparison. Forecast testing will require a broader historical sample, including former index members.

## What the tool should understand

| Capability | Evidence we will use | What the user should see |
| --- | --- | --- |
| **Fundamentals** | Consolidated results, earnings per share, growth, margins, ROE, ROCE, debt and cash flow | Which parts of the business improved, how growth was financed and whether earnings translated into cash |
| **Valuation** | Share price, P/E, P/B, the company’s history and comparable peers | What assumptions about future earnings and valuation would be needed to justify a given price |
| **Market behaviour** | Price and volume history, momentum, liquidity, volatility, drawdown and the Nifty 50 Total Returns Index (TRI) | How the stock moved relative to the market, whether activity was unusual and when the move began |
| **News intelligence** | Filings, guidance, independent reporting, industry developments and global events | Which company is exposed, where the impact might appear and whether later observations show it fading, persisting or spreading |
| **Judgement** | Dated facts from the four areas above, plausible explanations and gaps in the evidence | An independent view for each horizon, how much of the effect appears durable and what would help distinguish competing explanations |

The [five evaluation questions in Pre](Pre.md) guide the analysis. We will display **growth, profitability, financial strength, valuation and risk** separately. The reader should be able to see where the evidence points in different directions, such as improving profitability alongside a demanding valuation.

## One research session

Open **INFY**, choose the historical case and select **3 months**. Ask **how much profit did the business earn for shareholders per ₹100 of sales, and is it settling at a different level of profitability?**

1. **Read the impact.** In March 2025, Infosys earned ₹17.19 for its owners per ₹100 of sales, up from ₹16.30 in December and below ₹21.01 a year earlier. The recovery since December is measurable. Whether it will last is still open.
2. **Select Calculation.** The report shows the profit and revenue behind each figure. Profit attributable to owners rose **3.34%** from December 2024 and fell **11.75%** from March 2024. Both comparisons point to the [same consolidated results](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q4/documents/q4-and-12m-fy25-financial-results-auditorsreports.pdf#page=12).
3. **Inspect competing explanations.** Better operating efficiency could lift margins. Tax and other income can also affect net profit. The filing shows unusually high interest on tax refunds a year earlier. Inspect operating margin and cash flow before treating the December-to-March improvement as recurring.
4. **Change the horizon.** Over five sessions, ask how much of the market reaction persisted relative to the index. Over three years, ask how much additional cash might be available for reinvestment or distribution at the observed margins.
5. **Record the fresh view.** Save the analysis, assumptions and gaps. Then open the two headlines and the earlier report for comparison. At the next review, repeat the analysis with the newly available evidence before reading the saved opinion.

This walkthrough uses the [retrospective case study](03-Case-Study.md). A separate **Replay** mode will show only evidence available by a selected date. Moving the cutoff to 31 March 2025 must hide the March results that were released in April.

## What the interface could look like

### Company workspace

The first screen should answer the research question in plain language. A reader can then open the chart, inspect a formula or follow a citation without losing their place.

```text
StocksML      [ Search company or NSE symbol ]       Saved reports

INFY · Infosys                Historical case · March 2025 quarter
Horizon   1 session   5 sessions   [3 months]   1 year   3 years

Overview    Financials    Valuation    Market    News    Compare
──────────────────────────────────────────────────────────────────
Impact · Profit per ₹100 of sales       Forecast · Untested
Mar 2024           Dec 2024            Mar 2025
₹21.01             ₹16.30              ₹17.19       [Calculation]

Independent view
Owners earned ₹0.89 more per ₹100 of sales than in December.
There is too little evidence to call this a lasting improvement.

Possible explanations        What to examine next
Operating efficiency         Operating margin across quarters
Tax and other income         Tax expense and refund interest

Earnings release · 1 event                      [Inspect figures]
──────────────────────────────────────────────────────────────────
[Compare peers]      [Try a scenario]      [Save research note]
```

### Main interactions

| View | What the user can do | Design detail |
| --- | --- | --- |
| **Watchlist** | Search by name or symbol and follow the impact of earlier events | Show the latest level, the reference level, how long the gap has lasted and when the next measurement is due. Keep material effects visible even on a quiet news day. |
| **Financials** | Move between annual and quarterly trends. Select **Why?** on a figure. | Show the definition, formula, raw values, units, period, source page and time the evidence became available. |
| **Valuation** | Change the assumed EPS growth and ending P/E. Reset to the original inputs. | Label the result **Hypothetical** and keep it separate from observed prices and model forecasts. |
| **Market and news** | Compare the stock and index from a common starting value of 100. Select an event marker to read the related claims. | Show publication time and the reaction window. Timing alone cannot establish that an event caused a move. |
| **Compare** | Pin up to three companies and compare the same metric and period. | Highlight differences in reporting scope. Hide a peer’s results if they were unavailable at the cutoff. |
| **Saved reports** | Compare independently recorded views and review subsequent outcomes. | Keep previous opinions out of a fresh analysis. Unlock the side-by-side comparison once the new view is saved. |

**Visual direction.** Use a quiet, light background, dark text, one accent colour for actions and aligned numerical columns. Label gains, losses and missing values in words or with signs as well as colour. Show INR, crore, percentages and percentage points explicitly. Keep the company, cutoff and horizon visible while scrolling. On mobile, put the judgement first and open supporting evidence below the selected metric. Provide keyboard controls and a table alternative for every chart.

**When information is incomplete.** If a price is stale, show its date and withhold the current valuation. If news coverage failed, display **Feed unavailable**. If coverage succeeded but no new event was found, display **No new event found**. Either way, the reader can still examine the available financial statements.

### A scenario worth trying

Suppose a company earns ₹100 per share and trades at 20× earnings, or ₹2,000. Move the one-year EPS growth control to **+10%** and the ending P/E control to **16×**. The implied price becomes **₹1,760**, a **12% decline** before dividends. The interface should show the arithmetic, `₹100 × 1.10 × 16`, and let the reader change either assumption. This makes the distinction between business performance and shareholder return tangible.

## How we will build it

Use one Python calculation engine for the command line, the dashboard and the exported note. The same company, cutoff and data versions should produce the same figures in all three places.

| Job | Proposed tools | How we will use them |
| --- | --- | --- |
| Obtain evidence | Issuer filings, manual research and permitted historical feeds | Begin with the [source register](01-Source.md). Verify coverage, revision history, cost and usage rights before automating any feed. |
| Prepare data | Python, pandas and pytest | Standardise company IDs, periods, currency, units and timestamps. Check ratios against hand calculations and test splits, dividends and corrections. |
| Keep historical versions | Parquet files and [DuckDB](https://duckdb.org/docs/current/guides/file_formats/parquet_import) | Store dated observations locally. Query the latest version of each fact that was available at the requested cutoff. |
| Analyse news | Manual labels and matching rules first, then an optional language model | Extract the company, event, metric, comparison period and supporting passage. Group repeated coverage and flag claims requiring review. Python performs the arithmetic. |
| Build the interface | Local Python server, HTML, CSS, JavaScript and SVG | Reuse the report calculations in a private browser app. The current version needs no additional packages. |
| Test predictions | [scikit-learn linear models](https://scikit-learn.org/stable/modules/linear_model.html) | Use logistic regression for probabilities and ridge regression for longer-term return estimates. Compare against simple reference forecasts. |
| Preserve the research | Markdown, Obsidian and Git | Save each dated report with its sources, assumptions, formula version and next review. Mirror project notes using the [existing sync workflow](README.md). Keep credentials and restricted data out of Git. |

### From a global event to a company judgement

Suppose the rupee weakens against the US dollar. Before assigning an effect to an IT exporter, check its disclosed dollar revenue, dollar costs and currency hedges. Higher rupee receipts could be offset by costs or hedging. If exposure is unclear, mark the effect **unknown**. Record which disclosure would resolve it. Multiple articles describing the same currency move should produce one event linked to the affected companies.

### How we form an independent judgement

1. **Build the evidence from scratch.** Use dated filings, market history and verified factual claims from news. Omit earlier model conclusions, analyst ratings, price targets and editorial verdicts. Keep source links so the reader can inspect the evidence.
2. **Choose a fair comparison.** State the reference level and why it fits. Check the same season, the earlier trend and comparable peers. If the answer depends heavily on the reference chosen, show both readings.
3. **Trace the impact over time.** Record the level before the event, the first observable effect and the latest level. Separate a short-lived reaction from a sustained shift. If the effect has yet to appear, distinguish a possible delay from a measured absence of impact.
4. **Consider other explanations.** State what each would imply for margins, cash flow or market behaviour. A sequence of events alone cannot tell us how much one caused the other. Explain where the available evidence cannot separate them.
5. **Write and save a view for each horizon.** Give the reasons, uncertainties and next observation that would be useful. Compare with prior opinions afterwards. The new view may agree with an earlier one for different reasons.

### How we evaluate forecasts separately

For the first test, freeze evidence at **18:00 IST** and measure returns starting at the **next NSE session’s close**. Display those times in Replay mode. Use separate model results for each endpoint.

| Horizon | Question for the model | How we evaluate it |
| --- | --- | --- |
| 1 and 5 trading sessions | What is the probability of a positive stock total return? | Compare probability errors with historical frequencies and check [calibration](https://scikit-learn.org/stable/modules/calibration.html). |
| 63 sessions, about 3 months | What is the probability of beating the Nifty 50 TRI? | Test whether the probabilities improve over a baseline on later, unseen dates. |
| 1 and 3 years | How far above or below the index might annualised total return be? | Measure the average absolute error in percentage points and report how many independent periods are available. |

Test price history alone, then add financials, issuer announcements and independent news in stages. Keep the evaluation dates identical. This reveals whether each additional source improves the result. The forecast panel starts at **Untested**. If a test finds no reliable improvement, show **Inconclusive** and link to the results. Show an estimate only when the model passes the [evaluation rules](04-Implementation-Plan.md) and its required inputs are available.

## What we will deliver first

| Milestone | A practical test of completion |
| --- | --- |
| **Now · Source** | A reader can reproduce the Infosys calculations, explain the two headlines and repeat the exercise for TCS and HCLTech. |
| **First software build** | Enter a symbol and cutoff locally. Generate a cited Markdown report. Adding a later correction leaves the earlier report unchanged. |
| **First usable interface** | Find a company, trace a number to its filing, compare a peer, change a valuation assumption and save a note without editing code. |
| **Forecast evaluation** | Review a separate result for each horizon, including the baseline, uncertainty, missing coverage and the effect of adding news. |

**First design test.** Can someone open the Infosys example and explain in under a minute how much profit owners earned per ₹100 of sales, why the choice of comparison matters and why persistence is still uncertain? They should be able to do this before seeing anyone else’s opinion.

The first release is for research and review. Live trading, broker integration and automatic order placement are outside its scope. The [implementation plan](04-Implementation-Plan.md) tracks the engineering work and the conditions for moving forward.
