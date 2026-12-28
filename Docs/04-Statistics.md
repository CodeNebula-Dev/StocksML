# 4 · Did learning help?

[Learning path](00-Start.md) · [The algorithm](03-Online-Learning.md) · [Replay table](../reports/Adaptive-2026-04-24.md) · [Next · Research](05-Research-and-Novelty.md)

## Start with two mistakes

Suppose the actual margin was 15% twice. A model predicted 17% and 13%. Its signed errors were +2 pp and −2 pp. Averaging those two errors gives zero even though both predictions were wrong. Taking absolute values first gives an average miss of 2 pp.

Let $y_i$ be the first reported margin and $\hat y_i$ the frozen prediction. Let $n$ count matched outcomes. Use the same cases for each method.

| Quantity | Definition | Question |
| --- | --- | --- |
| Signed error | $e_i=\hat y_i-y_i$ | Positive means too high. How far and in which direction? |
| Mean error | $\sum_i e_i/n$ | Did high and low misses balance in this sample? |
| Mean absolute error (MAE) | Mean of the absolute errors | How large was a typical miss on average in pp? Lower is better. |
| Direction hit | Predicted and observed changes from the last margin have the same sign | Did the direction agree? Up, flat and down are separate. |
| Coverage | Scored, pending and skipped counts | Which observations contributed? Why did others stay out? |

The model reports unrounded error internally, with decimal rounding for display. The training loss is capped to moderate weight changes. Evaluation MAE includes the entire miss. A direction hit does not increase a rule's weight on its own.

## What happened in the first replay?

Run `python3 -m stocksml.learn --as-of 2026-04-24`. The [saved report](../reports/Adaptive-2026-04-24.md) lists every prediction, the weights at issue and the eligible outcome dates. We studied the same three companies we used to design the rules. This is exploratory evidence.

| Company | Scored | Correct direction | Latest MAE | Mean of four MAE | Equal blend MAE | Adaptive MAE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| HCLTECH | 5 | 5 | 0.9595 | 0.5200 | 0.7719 | 0.7476 |
| INFY | 9 | 7 | 2.0383 | 1.4038 | 1.5429 | 1.5586 |
| TCS | 5 | 4 | 1.0074 | 0.6051 | 0.7240 | 0.7102 |
| All company-quarters | 19 | 16 | 1.4831 | **0.9610** | 1.1245 | **1.1219** |

All errors are in pp. For this teaching table, each scored company-quarter has the same weight. Infosys contributes 9 of 19. The [paper plan](../research/Paper-Plan.md) proposes a different primary aggregation, averaging within decision quarters first and then equally over time. The two questions deserve separate estimates.

- The first three releases per company provided context. That accounts for **nine skips**. The model issued **22 forecasts**. Nineteen have outcomes and three remain pending in this archive.
- The adaptive estimate got 16 directions right. It still missed by 1.1219 pp on average and had a mean signed error of −0.3060 pp. In March 2024, it correctly indicated that Infosys margin would rise, yet underestimated it by 5.2197 pp.
- Learning reduced MAE by approximately 0.0026 pp relative to the equal blend. The four-quarter mean beat the adaptive model by about **0.1609 pp** and won in all three companies. We have no basis to promote the adaptive model.
- No trading signal was tested. A correctly anticipated margin increase could already be reflected in the stock price.

## Compare predictions fairly

For each scored case compute the paired loss difference

$$
d_i=|\hat y_i^{\rm adaptive}-y_i|-|\hat y_i^{\rm baseline}-y_i|.
$$

A negative $d_i$ favours adaptation. Suppose the two predictions are 16.5% and 17% against 16%. Then $d_i=0.5-1=-0.5$ pp. Using matched rows avoids giving one model only the easy companies. Use first releases for every method. If a model skips, publish the missing cases and coverage alongside any matched comparison.

**Why no confidence interval for 16 out of 19?** Consecutive forecasts share most of their inputs. IT companies can face the same demand shocks. The observations cannot safely be treated as 19 independent coin flips. Selection after looking at the data adds another source of uncertainty. A hit fraction for this archive is a description. It is too weak to claim a reliable future hit rate.

## The next statistical test

1. **Predict, score, then learn.** Save each prediction before the outcome. Score it when observable. Only then use that label to update the next prediction. This evaluation order is called *prequential*. [Gama et al.](https://doi.org/10.1007/s10994-012-5320-9) discuss evaluating stream learners.
2. **Separate development and evaluation.** Pick settings on earlier data. Freeze the entire update algorithm, all parameter choices and the comparison measure before opening later dates. Learning inside the evaluation period is permitted only according to that frozen algorithm. No human retuning during the test.
3. **Group by time.** After obtaining enough history, average paired differences across companies in the same decision quarter. Resample contiguous blocks of quarters together, retaining all companies in each sampled quarter. Estimate an uncertainty interval for the mean difference. Predefine a block length, a minimum number of effective blocks and sensitivity checks. Investigate dependence and structural breaks before using this approach.
4. **Set a practical threshold.** Decide how many pp of error reduction matter before evaluating. A tiny numerical win alone should not justify deployment. Report negative results, missing labels, sensitivity to delays and performance by sector and period. [Diebold and Mariano](https://doi.org/10.1080/07350015.1995.10524599) motivate comparing paired loss series. Check their assumptions before applying a formal test.

**Exercise.** A company issued no new result. Should we set the forecast error to zero? No. Leave the outcome pending. A zero error would count an unknown prediction as perfect.
