# 14 · Why News voted, why it skipped and what could change the judgement

[Learning path](00-Start.md) · [Forecast rules](10-Automated-Feedback-and-Outcomes.md) · [Trial](13-Forward-Trial.md) · [Paper](../research/Manuscript.md)

A company can report rising profit while facing a new tax demand. StocksML shows the trend, the reported risk, the scale of the exposure when it can be measured, and what a later filing would need to show. The current review can change as evidence arrives. The forecast used for grading stays frozen.

The [sector study and news impact guide](22-Sectors-and-News-Impact.md) adds explicit delivery schedules, charge scenarios and later margin readings for four reviewed events. Filter `headline-v3` also recognises shortened names for Sun Pharma and Tata Consumer and excludes Sun Pharma Advanced Research. The timing and amount scenarios remain separate from the news vote.

## 1. Read the News label

| Label | Meaning for the recorded forecast |
| --- | --- |
| Up | The selected headlines contain potential support and no opposing risk signal. |
| Down | They contain a risk signal and no opposing support. |
| Stable | Both directions appear. News takes part with a zero vote. |
| No vote, Skipped or Abstain | News contributes no vote. The model divides influence among the other active rules. |

**Where to look.** The News tab shows the current review. The forecast card and Feedback show the vote saved when the forecast was made. TejHQ provides financial results. Google News supplies headlines independently. Connecting the results feed cannot force a news vote.

The `headline-v2` filter rejects additional option-market commentary, investment opinions and ambiguous names. For instance, candy coverage must not enter an M&M review. A headline saying an issuer secured a contract can support a vote. A plan to bid remains uncertain. A leadership announcement can be relevant context without identifying a profit effect. These rules use text cues and can still miss or misclassify events. Separate results by filter version when evaluating news. Older calls may lack a saved version.

**Example.** A feed returned 12 entries. Six failed filtering and two repeated other reports. Of four retained headlines, three supplied context and one was unconfirmed. The tool records the counts and explains the absence of a directional signal. If Business and Market have equal stored weights, each has 50% active influence on this call.

The app distinguishes source failure, an empty feed, all entries excluded, and usable titles without a directional signal. A missing vote says nothing about whether an event occurred. New calls save the reason and counts, plus the separate 72-hour screen's reason. Older calls can say **reason unavailable**. We cannot use today's headlines to reconstruct what was available at an earlier decision.

**Counting the headlines.** Returned = excluded + duplicates + retained. The original rules examine up to six selected headlines from the past seven days. The research view scores every retained title and can show up to three extra titles outside the selection. Extras, article text and relevance scores do not change either forecast vote. The selected sample and the research list serve different purposes.

## 2. Review an article you are allowed to use

1. Open an eligible company review and select **News → Review a permitted article**. Expand **Analyse full text**.
2. Enter the original publisher's HTTPS address, publication time in India Standard Time and English text you have permission to analyse. Confirm permission and select **Analyse article**.
3. Review the company match count, topic, evidence direction, time horizon, source assessment and any measurable exposure. The current judgement shows the extra evidence separately. A fresh company review discards the pasted assessment.

The URL supplies metadata. StocksML makes no request to that address. The local service processes the pasted text in memory, clears the form after success and returns only derived information. Pasting text does not authenticate the source. The complete JSON request must fit within 256 KiB.

### Automatic local input

For permitted files, create `data/private/articles/<SYMBOL>/`. Each new company lookup reads the JSON files in that symbol's directory. The files remain on your device under your control. The dashboard and terminal both support this input. Do not commit private data.

This fictional example shows the structure. For an actual review use the matching symbol, company name, original source, authorised body and real publication time including timezone. Old or future items are skipped.

```json
{
  "symbol": "HARBOUR",
  "permitted": true,
  "source": "https://example.invalid/bulletin/1",
  "published": "2026-01-23T15:15:00+05:30",
  "text": "Harbour Works faces a tax demand of ₹5 crore this quarter. Harbour Works will publish a response next week."
}
```

A file must fit within 256 KiB. The local reader requires a matching symbol, a direct company mention and publication in the preceding seven days. It skips symbolic links, malformed files, denied or missing permissions and repeat source URLs after removing the fragment. It processes files in filename order and retains the first usable copy per URL. Files from different URLs may describe the same event. The tool never sums their amounts.

## 3. How the evidence is assessed

The [analysis code](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/story.py) splits the body into sentences and checks direct company names and known aliases. It scans for risk, support, conflicting cues, uncertainty, anonymous attribution and signs of a resolution. A later withdrawal can qualify an earlier claim even if the company name is omitted in that sentence. Indirect pronouns, unrelated events, complex grammar and abbreviations can still cause mistakes.

### Relevance out of 100

| Clue | Points |
| --- | ---: |
| Company explicitly named | 25 |
| Recognised business topic | 25 |
| Clear risk or support cue after qualification checks | 25 |
| Publication within 72 hours | 15 |
| Explicit timing in a company-specific sentence | 10 |

Add the points once per clue. Higher scores help prioritise reading. They do not measure source reliability, event probability, financial magnitude or expected return. A score of 100 can still describe an inaccurate report. These weights are hand-set and uncalibrated.

**Source assessment.** The app separates anonymous sourcing, missing domain details, recognised issuer and exchange domains, mentions of a filing or report, and other unverified outlets. The issuer list currently covers INFY, TCS, HCLTECH, RELIANCE and M&M. Exact host matching avoids treating a lookalike domain as the issuer. An article mentioning a disclosure still needs to be checked against the document. We do not have a measured track record for each publisher.

**Time horizon.** A mention of this quarter, next quarter or an interval up to approximately a quarter is short term. Explicit longer durations and multi-year language indicate a longer horizon. The numeric cutoffs are 90 days, 13 weeks, three months or one quarter. The result can also be both or unclear. These labels describe timing in the text. The [persistence calculation](02-Mathematics.md) separately tests what the business figures show later.

## 4. Estimate the scale without overstating the impact

The tool looks for one company-linked charge or order with an explicit INR amount in lakh, crore, million or billion. It withholds an estimate when the amount, party or direction is ambiguous, when a dispute or resolution is detected, or when recent comparable consolidated sales are unavailable.

For an event amount $A$ and the latest quarter's revenue $R$, both in crore, the scale is $100A/R$ percent of quarterly sales.

**Fictional cost scenario.** A ₹5 crore tax demand at ₹1,000 crore of quarterly sales is 0.5% of quarterly revenue. If all ₹5 crore reduced profit attributable to owners in one quarter, with sales unchanged, owner margin would fall by 0.5 percentage points. A starting margin of 10% would become 9.5%. This scenario assumes the full hit. A demand can be disputed, deferred or recognised differently.

**Fictional order.** A ₹100 crore contract at the same quarterly sales level is equivalent to 10% of one quarter's sales. Delivery could span three years. The tool leaves the profit effect unknown until timing, recognition and costs can be assessed.

## 5. Challenge a judgement in Feedback

- The business judgement compares year-on-year and quarter-on-quarter net margin. A rise over the year can coexist with a recent decline. Watch for sales rising while profit falls, or a higher margin on shrinking sales.
- The event review flags possible contradictions and what to verify. A caution can take priority over an apparently directional claim. The forecast still uses the original headline rule.

### Read the five answers for one forecast

Open **Learning example → Feedback**. Select **Reveal result** to check the fictional Harbour Works forecast for 31 March 2026. When several forecasts exist, use **Forecast quarter** to switch between them. The five answers, saved weights and grade all refer to the selected quarter.

| Question | Harbour Works after the March result |
| --- | --- |
| **1. Why did the model make this prediction?** | Business and Market voted Up. News voted Down. The combined vote was (+1 + 1 − 1) ÷ 3 ≈ +0.333. It reached the +0.25 cutoff for **Up**. |
| **2. How much influence did each expert have?** | Each contributed one third, displayed as 33.33%. A skipped expert would have had zero influence. |
| **3. Would removing one expert change the prediction?** | Yes. Removing either Business or Market leaves two opposing votes of equal weight, giving Stable. Removing News leaves two Up votes. |
| **4. What actual financial result would confirm the prediction?** | Starting from 10% owner margin in December, Up required at least 10.50% in March. March came in at 9%. The model missed by predicting Up when the actual direction was Down. |
| **5. Did including News improve the final prediction?** | No. News got the direction right, but the combined prediction stayed Up with or without News. The loss was 1 in both cases. |

Before results arrive, the fourth answer gives the required change. Once a verified reference margin is available, it also gives the target level. Grading uses unrounded margins. The fifth answer distinguishes a skipped vote from a vote still waiting for a result.

The removal check rescales the remaining votes using their original weights. The separate **Without news** comparison learns its own weights over time. These two calculations can give different answers.

**Limit.** A prediction can be correct for the wrong reason. Attribution requires an independent event study. Review coverage, abstentions, missed events and outcome errors on future company-quarters before changing the production model.
