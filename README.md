# StocksML

**Phase 1 · Source**  
Indian equities on the NSE · Research and learning · No live forecasts

**What impact did a change leave behind, how long has it lasted, and what does it mean at the price being paid?** StocksML aims to form a fresh judgement from the evidence available on each research date. We will evaluate forecast performance separately on unseen data.

Start with the [Infosys case study](03-Case-Study.md). How much did the company earn for its shareholders per ₹100 of sales? Use the financial statements to form a view on whether that level could last, then compare it with the headlines.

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
