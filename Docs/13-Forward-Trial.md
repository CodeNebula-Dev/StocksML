# 13 · How to read a forecast and test the news rule

[Learning path](00-Start.md) · [Paper draft](../research/Manuscript.md) · [Scoring rules](10-Automated-Feedback-and-Outcomes.md) · [Weights and GARCH](12-Dynamic-Weights-and-GARCH.md)

**StocksML Adaptive Margin Ensemble** is the proposed name. The dashboard forecasts the direction of next quarter's owner margin. In plain language, will the company keep more, about the same or less profit for its owners per ₹100 of sales?

## Try the missed forecast first

Run `python3 -m stocksml.dashboard` from the project folder. The fictional example opens first.

| Choose | What to look for |
| --- | --- |
| **Glossary** or any dotted label | Search for a term such as pp, frozen, abstain, cutoff, Softmax or loss. Press Escape to close. |
| **Learning example → Model** | Set the assumed result to Down and the rate to Current · 1. Look at the three original votes, losses and updated weights. |
| **Show the calculation** | See each error multiplier. Normalisation restores the total weight of the active rules. Recovery gives every rule a chance to regain influence. |
| **Assumed result → Up** | News now receives the largest penalty. Switch to Slow and Fast to isolate the effect of the learning rate. |
| **Reveal result → Feedback** | The company moves from 10% to 9% owner margin. Compare the actual update with the scenario. The original call remains a miss. |
| **News** | Compare the current original vote with the experimental vote. Filter headlines by risk, support, context or trial votes. Filters never change the evidence used. |
| **Track record** | Review the reference filing, pending quarter and eventual grade. Only real records contribute. The learning example uses temporary storage. |

Model scenarios reuse the latest saved votes. They start from the weights currently in force for a pending call, or the weights immediately before its grade for a settled one. They never edit a prediction. A real future review can change the inputs.

## Walk through the numbers

The three starting votes are Up, Up and Down. Their average is +0.3333, enough for Up. The reported margin drops 1 pp, so the answer is Down. The two Up votes each cost 1. The Down vote costs 0. The update multiplies Business and Market by about 0.3679 and News by 1 before normalising and sharing.

| Rule | At issue | After feedback | Why |
| --- | ---: | ---: | --- |
| Business | 33.33% | 22.41% | Predicted the opposite direction |
| Market | 33.33% | 22.41% | Predicted the opposite direction |
| News | 33.33% | 55.18% | Matched the outcome |

If the rules repeat the same votes, the updated score is −0.1037. That sits between −0.25 and +0.25, so the combined decision becomes **Stable**. News has the greatest influence. Its weight does not tell us the chance it will be right next time.

## Why a second news rule?

The original News vote can react to a report of past earnings that is already reflected in the financial inputs. A demand may later be disputed. A seven-day headline can describe a much older incident. We want to measure what happens if the model uses fewer of these titles.

The original vote and `news-screen-v1` start with the **same** up to six selected headlines. Selection, name matching and duplicate handling are described in [lesson 8](08-Automated-Data-and-News.md). The model reads titles. It cannot inspect the full article or verify the legal status of an event.

1. Leave unconfirmed or context-only labels out of the trial.
2. Require publication between the lookup time and 72 hours earlier, inclusive. A publication time is only a proxy for the event time.
3. Skip titles with wording that suggests uncertainty, dispute, a possible resolution, past timing or an affiliate. This is a list of English patterns in [news.py](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/news.py).
4. Treat a remaining Mixed headline as a conflict. A directional title must also match an event pattern for an order win or loss, incident, regulatory exposure or change in guidance.
5. If all eligible directions agree, use their shared direction once. An eligible conflict, both directions or no direction causes abstention. An abstention removes News from the weighted average. Stable contributes a zero vote and retains its share.

| Fictional headline | Original rule | Trial | What to check |
| --- | --- | --- | --- |
| Harbour Works wins a contract, published today | Up | Up | Delivery period, expected costs and buyer |
| Harbour Works revenue rises, published today | Up | Abstain | Whether the result was already in the quarterly table |
| Harbour Works faces a tax demand, appeal pending | Down | Abstain | Appeal status and amount at risk |
| Harbour Works faces a tax demand, published four days ago | Down | Abstain | Current filing and any subsequent decision |
| Supplier wins a contract from Harbour Works | Abstain | Abstain | The supplier won the work |
| One fresh contract win and one fresh outage | Stable | Abstain | Compare delivery timing with the disruption |

The 72-hour window is an exploratory parameter. Screening may discard useful information or miss a negation. A headline can satisfy a pattern while describing another firm. Check the underlying filing, cost, duration and eventual margin change before making a causal claim.

## How the comparison stays fair

See [News and judgement](14-News-and-Judgement.md) for the saved skip explanations and optional full-text research. Additional evidence can inform the current business review while both historical vote definitions stay fixed.

The trial uses the original stored weights and changes only the current News vote. The model saves the screen version, window, vote, combined score and call on new forecasts. It saves no titles. Earlier records lack this trial and remain excluded. A fresh lookup can display a different current review from the saved call.

For each graded pair, subtract the original loss from screened loss. A negative average favours the screen. Count disagreements, abstentions and the number of matched outcomes. Identical calls cannot demonstrate a gain. The separate no-news comparison also removes news from earlier learning. Those are different questions.

## What runs today

| Parameter | Current setting | Status |
| --- | --- | --- |
| Business and outcome boundary | ±0.50 pp | Same size threshold, different comparisons. Business uses annual net margin change. Outcomes use quarterly owner margin change. |
| Market | ±2% over 20 closing intervals | A close over seven days old abstains. |
| News | Seven days, up to six selected titles | Live rule. Parallel 72-hour screen is experimental. |
| Combined score | ±0.25 | Inclusive boundaries for Up and Down |
| Learning rate | 1 | Slow 0.25 and Fast 2 are practice options. The [offline sensitivity study](../reports/Learning-Rates.md) also learns a mixture over these rates. |
| Recovery share | 10% | Shared uniformly after the error update |
| Numerical training loss cap | 2 pp | Applies to the historical numerical replay. Directional learning uses class distance. |

## Readiness for a local trial

Run `python3 -m stocksml.readiness` to inspect the saved records with any eligible reviewed CSVs. It makes a temporary database copy. It does not start the server, query providers, save grades or update the real weights. A preview can therefore include a filing that the running ledger has yet to import.

- **Before a release**, verify the forecast has the right company, issue date, reference and target. A verified reference means an owner margin with the correct quarter and consolidation basis is available for grading.
- **When results arrive**, the dashboard can ingest reviewed filings in `data/private/outcomes/` while running. For optional online checks use `python3 -m stocksml.dashboard --ask-key`. Enter a results key privately. A stopped dashboard cannot monitor releases.
- **For one real check**, `python3 -m stocksml.dashboard --check` applies eligible results to the private ledger. It can update weights and request a new review after a grade. Keep the output private.
- **For the paper**, report preselected cohorts separately from discretionary searches. Separate cases with both trial calls saved at issue from legacy records. Keep the historical numerical report, fictional walkthrough and real forward grades separate. Company reports must be available before grading. A quarter-end date alone supplies no answer.
