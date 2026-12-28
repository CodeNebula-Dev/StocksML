# Can I enter any stock? Does it use the news?

[Model card](README.md) · [Training and activation](01-Training-and-Activation.md) · [CSV format and automation](../Docs/01-Data-Engine.md)

**Enter a single NSE ticker for a current company review.** The [new lookup](../Docs/08-Automated-Data-and-News.md) checks financial history, the latest available quarter, closing prices and recent headlines. The separate learning command estimates next-quarter owner margin from reviewed filings. A rising margin forecast tells you nothing directly about the direction of the share price.

## Which command should I use?

| What you want | What works today |
| --- | --- |
| Review, freeze and grade a forecast | Run `python3 -m stocksml.dashboard` or add `--track` to a current terminal review. Follow the [results setup](../Docs/10-Automated-Feedback-and-Outcomes.md). |
| See how a past margin change persisted | `python3 -m stocksml INFY --as-of 2025-10-17` runs the original impact study. Its company choices are INFY, TCS and HCLTECH. DEMO runs a fictional cost example. |
| Replay all companies in the bundled filing archive | `python3 -m stocksml.learn --as-of 2026-04-24` estimates margins and grades each result once it becomes eligible. |
| Replay a different company | Use `--data` with a CSV containing its reviewed filings. The learning command reads the symbols from the file. |
| Review an NSE company now | `python3 -m stocksml RELIANCE` or run `python3 -m stocksml` in a terminal and type the ticker. Current coverage depends on the sources. |

Adding `--as-of` selects the offline impact study. It cannot retrieve past news for RELIANCE. The learning command accepts a compatible company's financial data through a file. Symbol format validation alone does not verify a listing or establish that the model works in that industry.

## Try a new company in one minute

The [LABCO example CSV](https://github.com/CodeNebula-Dev/StocksML/blob/main/Model/examples/LABCO-fictional.csv) is included in the repository under `Model/examples/`. Its five rows, dates and source URLs are fictional. The URLs are placeholders. This file stays separate from the 31 actual filings and from the paper's results. Run these commands from the **StocksML project root**.

```sh
python3 -m stocksml.learn --data Model/examples/LABCO-fictional.csv --as-of 2024-10-18
python3 -m stocksml.learn --data Model/examples/LABCO-fictional.csv --as-of 2025-01-17
python3 -m stocksml.learn --data Model/examples/LABCO-fictional.csv --as-of 2025-04-21
```

| Cutoff | Eligible quarters | Expected result |
| --- | ---: | --- |
| 18 Oct 2024 | 3 | Insufficient history. The missing quarter is listed. |
| 17 Jan 2025 | 4 | First estimate for March 2025 is **10.2958%**. All weights start equal. |
| 21 Apr 2025 | 5 | March actual is **10.1000%**. The forecast was 0.1958 pp too high. After learning, the new estimate for June is **10.1929%**. |

The forecast needs four **consecutive** quarters, with all four available before the target quarter ends. If a result is missing, the program cannot substitute the next quarter's profit. Corrections may inform later windows. They cannot rewrite a frozen forecast or score it twice. See [the calculation](01-Training-and-Activation.md).

## How to train on a real company

1. Prepare one row per filing version using the [required columns and units](../Docs/01-Data-Engine.md). Replace every example value, including source links. Use consolidated Ind AS quarterly figures in ₹ crore and verify each page. Keep private files under `data/private/`.
2. Record the quarter end, publication date and first eligible date separately. Check the trading calendar. Use the first filing available for each historical result, then append revisions with later availability dates.
3. Use `--data` to run only that file, or `--feed` to add it to the bundled data. Choose a cutoff that covers the relevant release. Use a fresh ledger or an in-memory replay for a historical backfill.
4. Inspect the **Issued** and **Target** dates. “Pending” means the archive lacks the eligible answer. It can refer to a quarter that ended long ago. The watcher processes local CSV changes while running. It does not discover new filings online.

## Where does news fit?

The current review checks dated headlines, groups likely copies and highlights an event to verify. A contract may create work for one company and an expense for another. Inspect the linked source before assuming which party benefits. The rule labels use titles alone. They never update the margin learner.

We have a [manual Infosys news analysis](../03-Case-Study.md) and [rules for interpreting announcements](../01-Source.md). The case study shows why two headlines can tell different stories about the same earnings release. Profit rose relative to the preceding quarter and fell relative to the same quarter a year earlier. That is one event with two comparison periods.

The [CSV reader](https://github.com/CodeNebula-Dev/StocksML/blob/c20d76afc5d7e19ac34a119d190c9b9cfdd1857f/stocksml/data.py) keeps only the declared financial and provenance fields. The source URL records evidence. No article is retrieved or analysed. Adding extra columns called `headline`, `sentiment` or `price` leaves the run unchanged. A news event may eventually affect reported profit, in which case the model sees the changed number through the filing. It cannot tell what caused that change.

**A useful test for predictive value.** Suppose a company announces a contract. Record when it became public, what is genuinely new, the delivery schedule and likely costs. Several articles about it should still count as one event. Upfront hiring could reduce margins before revenue arrives. Freeze that hypothesis and the quarter to check. Compare forecasts with and without the event using the same companies, dates and outcomes. The [implementation plan](../04-Implementation-Plan.md) describes this future experiment.
