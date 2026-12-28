# 1 · How evidence enters the model

[Learning path](00-Start.md) · [Source policy](../01-Source.md) · [Sources and dates](../research/References.md) · [Next · Mathematics](02-Mathematics.md)

**A quarter ends before we can use its results.** For the Infosys quarter ending 30 June 2024, the [company announced results](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1.html) on 18 July. With date-only evidence, the research convention waits until 18:00 IST on the next trading day. On 18 July our June target is pending. On 19 July its [first result](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1/documents/q1-fy25-financial-results-auditorsreports.pdf#page=11) can teach the model.

For an online review of a single ticker, see [Automated data and news](08-Automated-Data-and-News.md). The rest of this lesson covers the offline filing archive and the learner's historical information limits.

## Run two cutoffs

```sh
python3 -m stocksml.learn --as-of 2024-07-18
python3 -m stocksml.learn --as-of 2024-07-19
```

Look for the INFY row with target 2024-06-30. Its forecast stays fixed at 18.2700%. Only the later report contains the outcome, error, updated weights and a new forecast. With no database option each command starts a clean replay.

## What the loader accepts

[The CSV](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/filings.csv) is an example and a template. Use one row for one dated version of one company's consolidated fiscal quarter. All three companies have March year ends. The importer handles March, June, September and December quarter ends. It does not infer corporate identities, market membership or trading dates.

| Columns | Meaning and checks |
| --- | --- |
| `symbol`, `quarter_end` | NSE symbol and exact period end. The research sample assumes stable symbols. |
| `published_on`, `eligible_on` | ISO dates in YYYY-MM-DD format. Publication must be on or after period end. Eligibility must be a later weekday. A reviewer checks exchange holidays and version history. |
| `revenue`, `owner_profit` | Quarterly operations revenue and profit attributable to parent shareholders. Positive revenue is required. Negative profit is allowed. Use plain decimal numbers without currency symbols or comma separators. |
| `prev_revenue`, `prev_profit`, `year_ago_revenue`, `year_ago_profit` | Comparative columns as printed in this version. They support the original report and reconciliation checks. The learning window uses four independently dated releases. |
| `source` | Public HTTPS evidence URL with a page locator where possible. Do not include tokens or private links. The loader checks URL structure. A person still checks the document and permission to use it. |
| `scope`, `accounting_basis`, `unit` | Exactly `consolidated`, `IndAS`, `INR_crore`. One crore is ten million rupees. Normalise other sources upstream with a documented conversion. |

For the [HCLTech September 2024 result](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2024-10/hcl-tech-q2-fy25-investor-release.pdf#page=25), the quarterly revenue is ₹28,862 crore and net income for shareholders is ₹4,235 crore. The consolidated total including minority interests differs. Check the owners line, the period and the currency. Extracted PDF text can reorder scanned columns. Check the printed table and reconcile with the [next filing's comparative figures](https://www.hcltech.com/sites/default/files/document/open/quarter-results/2025-01/Audited-Financial-Results-for-the-quarter-ended-December-31-2024.pdf#page=2).

## How one run works

1. Read eligible rows from the seed and any additional files. Ignore fields outside the schema. Exact repetitions collapse. Conflicting versions with the same symbol, quarter and eligibility date stop the entire import.
2. Order by eligibility, company and period. Use one set of weights per company. On each date consider releases together. A subsequent correction can replace a feature for future windows. Preserve the original result as the target.
3. Match the first release to a pending forecast by **company and exact target quarter**. Score the frozen estimates, then update. No earlier forecast means no training example. Missing June results cannot be filled by September's.
4. Issue a forecast only on a first release with four consecutive quarters available and a target quarter that has yet to end. Otherwise store the skip reason. A late backfill cannot trigger a forecast for an already ended quarter.
5. For an optional SQLite ledger, replay the small history from scratch and require all previous events to match before appending anything. A transaction saves validated filings, separate forecast and score records and a run configuration. An error rolls back the import. This trades speed for auditability. Each individual weight update needs just three losses.

## Save an experiment and add new evidence

```sh
python3 -m stocksml.learn --as-of 2024-07-18 --db data/private/lesson.sqlite
python3 -m stocksml.learn --as-of 2024-07-19 --db data/private/lesson.sqlite
python3 -m stocksml.learn --as-of 2024-07-19 --db data/private/lesson.sqlite --json
```

Use a fresh filename to start this lesson again from an earlier day. An identical rerun scores nothing twice. A later eligibility date creates a new version. For example, a correction made available on 22 July can inform the following window while the 19 July score and forecast stay fixed. A version discovered later with an earlier eligibility date requires a separate replay in a new database. Keep the original ledger for comparison.

Use `--data path.csv` to replace the seed file or `--feed batch.csv` to add a batch to a single run. Only rows eligible through the requested cutoff enter the ledger. Resupply the file to import later rows. `--json` gives the eligible filings, forecast inputs, support, weights, outcome identifiers, signed errors and scores. Decimals are strings to preserve precision. The model settings are recorded with each run.

## Automatic local updates

```sh
mkdir -p data/private/inbox
python3 -m stocksml.learn --watch data/private/inbox --db data/private/watcher.sqlite
```

Keep this command running to monitor the seed and inbox. Stop with Ctrl-C. It checks every ten seconds and replays when a CSV changes or the local 18:00 IST cutoff advances. It uses the latest eligible filing date in those files as the ledger cutoff. Use a dedicated ledger. Keep batch files in place. Put every version for a date into one reviewed delivery and rename a complete file from `.tmp` to `.csv` in the inbox. An invalid batch stops the watcher with a message. Correct the input and restart. The last successful transaction remains intact.

This is a **historical replay of reviewed files**. The watcher relies on supplied dates and polls while running. It does not fetch filings, install a service, verify a holiday calendar, or record real-time first capture. For live use, log publication, capture and processing timestamps, validate trading sessions, use the later availability time and store the actual issue time. Never treat an imported historical forecast as a live prediction.

**Coverage.** The starter archive contains 13 INFY quarters and 9 each for TCS and HCLTECH, all starting March 2023. The latter two end in March 2025. A pending row can signal stale coverage. Check company coverage before interpreting the report. The next collection priority is to bring the two shorter series to the same end date and audit revisions. See the [dated register](../research/References.md).

**Find the code** · [CSV validation](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/data.py) · [transactions](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/ledger.py) · [command and watcher](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/learn.py).
