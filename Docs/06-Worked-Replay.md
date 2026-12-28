# 6 · Lab notebook for a delayed forecast

[Learning path](00-Start.md) · [Expected report](../reports/Adaptive-2026-04-24.md) · [Sources](../research/References.md)

**Goal.** Reconstruct two successive decisions. Try to explain every change before reading the answers. All dates use the research cutoff at 18:00 IST.

## Step 1 · Reconstruct the evidence

Use the consolidated quarter column from the five linked filings. The units are ₹ crore. Divide owner profit by revenue and multiply by 100. Keep unrounded values for calculations.

| Infosys period | Report eligible | Revenue | Owner profit | Margin | Role in the April decision |
| --- | --- | ---: | ---: | ---: | --- |
| [June 2023](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q1/documents/q1-fy24-financial-results-auditorsreports.pdf#page=12) | 21 Jul 2023 | 37,933 | 5,945 | 15.6724% | Seasonal reference |
| [September 2023](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q2/documents/q2-and-h1-fy24-financial-results-auditorsreports.pdf#page=12) | 13 Oct 2023 | 38,994 | 6,212 | 15.9307% | First gap |
| [December 2023](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q3/documents/q3-and-9m-fy24-financial-results-auditorsreports.pdf#page=13) | 12 Jan 2024 | 38,821 | 6,106 | 15.7286% | Second gap |
| [March 2024](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q4/documents/q4-and-12m-fy24-financial-results-auditorsreports.pdf#page=13) | 19 Apr 2024 | 37,923 | 7,969 | 21.0136% | Latest observation |
| [June 2024](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1/documents/q1-fy25-financial-results-auditorsreports.pdf#page=11) | 19 Jul 2024 | 39,315 | 6,368 | 16.1974% | Future answer, hidden until July |

## Step 2 · Save the judgement before seeing June

```sh
python3 -m stocksml.learn --as-of 2024-04-19
```

Subtract 15.6724% from the next three margins. The gaps are approximately 0.2583, 0.0562 and 5.3413 pp. A band of 0.30 pp would never have opened in September. Even a large March jump cannot reopen the **original** episode. The surviving range starts at 0.20 and ends near 0.258286, giving **19.43% support**.

The seasonal blend estimates 16.7101%. Combine it equally with 21.0136% and the 17.0863% mean. The estimate is 18.2700%. Compared with 21.0136%, the prediction is **down**. The earlier March outcome made all three rules hit the training cap, so the starting weights still match.

## Step 3 · Let the answer arrive

```sh
python3 -m stocksml.learn --as-of 2024-07-18
python3 -m stocksml.learn --as-of 2024-07-19
```

On the 18th it is pending. On the 19th we can compare 18.2700% with 16.1974%. The signed error is **+2.0726 pp**. The actual direction was down. [Lesson 3](03-Online-Learning.md) calculates the new weights from each expert's error.

## Step 4 · Distinguish new evidence from new weights

The next window drops June 2023 and includes June 2024. The new rules estimate 16.1974%, 17.2176% and 15.9307%. Applying the July weights of about 21.90%, 35.70% and 42.40% gives a September estimate of **16.448493%**. The equal-weight estimate is **16.448535%**. Both display as 16.4485% to four decimal places.

The drop from 18.27% to 16.45% was largely driven by the changed observations. Even a substantial change of weights can have very little effect on a particular prediction.

## Step 5 · Inspect a specific forecast without scrolling

Run this Python example from the project root. Each input is identified by company, quarter and version date. It selects the forecast before pulling the later answer.

```python
from datetime import date
from stocksml.ledger import run

def june_event(day, kind):
    matches = [e for e in run(date.fromisoformat(day))["events"]
               if e["symbol"] == "INFY" and e["target"] == "2024-06-30"
               and e["kind"] == kind]
    return matches[0] if matches else None

prediction = june_event("2024-04-19", "forecast")
print(prediction["inputs"])
print(f"Estimated margin {prediction['estimates']['adaptive']:.4f}%")
assert june_event("2024-07-18", "score") is None
score = june_event("2024-07-19", "score")
print(f"Actual {score['actual']:.4f}%")
print(f"Signed error {score['errors']['adaptive']:+.4f} pp")
print([f"{w:.2%}" for w in score["weights_after"]])
assert prediction == june_event("2024-07-19", "forecast")
```

## Step 6 · Check the system

```sh
python3 -m unittest discover -s tests -v
```

The tests include 23,430 combinations of gaps and thresholds, input reconciliation, forecast immutability, grading once, isolated company weights, invalid batches, delayed results, missing quarters and watcher restarts. Those checks test implementation correctness. They cannot tell us whether next year's model will work.

**Write your own lab note.** Choose a different company. Record the decision date, inputs, future target, expected direction, magnitude, evidence against the forecast and what is missing. Save it before advancing the clock. Once the result arrives, calculate the error for each expert and explain why their relative weights moved.
