# Forecasting quarterly profit margins with the StocksML Adaptive Margin Ensemble

**Working manuscript · 30 December 2026 · Development study and prospective protocol**

[Study design](Paper-Plan.md) · [Numerical methods](../Docs/07-Paper-Methods.md) · [Prospective methods](../Docs/10-Automated-Feedback-and-Outcomes.md) · [References](References.md)

## Abstract

Can the persistence of a profitability change and the past errors of forecasting rules improve one-quarter-ahead forecasts? We propose the name **StocksML Adaptive Margin Ensemble** for a framework that combines company-specific forecasts and changes their influence when results arrive. An ensemble combines several rules. The target here is the profit attributable to owners per ₹100 of revenue from operations.

We reconstructed 27 scored forecasts from 39 filings across three Indian IT companies. Adaptive weighting and equal weighting both predicted the direction correctly in 21 cases. Mean absolute errors were 1.2323 and 1.2339 percentage points (pp), respectively. A simple four-quarter mean had a lower error of 1.1040 pp. A separate prospective experiment records directional predictions from business, market and headline signals. The historical sample contains no headline features. We report no prospective accuracy estimate. A secondary historical study examines three quarterly levels on 33 company-quarters. Adaptive weights reduced revenue error relative to equal weights, yet a single rule achieved lower pooled error for each target.

An exploratory extension compared trend and seasonality across six companies. On 52 company-quarters the combined forecast reduced operating revenue error against both adaptive benchmarks. Simple drift performed better in aggregate. Removing the seasonal vote reduced error for three of four measures on matched dates.

## 1 · Research questions

1. Does measuring an earlier change across a range of thresholds improve the next margin forecast relative to a seasonal rule?
2. Holding the forecasting rules fixed, does reweighting them after each eligible result reduce future error?
3. When the financial outcome is delayed, does a screened headline vote improve the combined directional decision on matched company-quarters?
4. With votes held fixed, does conditioning expert weights on earlier disagreements in similar news conditions reduce directional loss?

The first two questions use a historical replay. The last two require newly recorded calls. The name covers the shared forecasting procedure. Each experiment has its own inputs, target definition and weights.

## 2 · Data and decision time

We define owner margin for quarter $t$ as

$$
m_t=100\,\frac{\text{profit attributable to owners of the parent}_t}
{\text{revenue from operations}_t}.
$$

Use the same consolidation basis, period and currency unit for both amounts. Total net profit can include earnings attributable to non-controlling interests. The dashboard uses net margin as a predictor and grades against a separate owner-margin result.

The historical study uses 13 consolidated quarterly observations per company for Infosys, TCS and HCLTech, from March 2023 through March 2026. We reconstruct availability at 18:00 IST on the trading day after the recorded release date. This proxy cannot establish the precise first public timestamp. Four observations initialise each company. Nine later outcomes per company give 27 graded cases. Three outstanding forecasts at the study cutoff are excluded. The [filing register](References.md) records each financial statement and date convention.

We freeze inputs and predictions before the outcome. When a result becomes eligible, the model scores its original forecast once using the previously saved votes or estimates. It updates only the corresponding company's weights. A delayed result changes the weights then in force. Previously recorded decisions remain unchanged. See [Joulani, György and Szepesvári (2013)](https://proceedings.mlr.press/v28/joulani13.html) for the broader delayed-feedback setting.

## 3 · Forecast rules and adaptation

### 3.1 · Numerical replay

The three experts are the last margin, the four-quarter mean and a persistence estimate. The third predicts $r+A(m_t-r)$ where $r=m_{t-3}$. The quantity $A$ is the fraction of tolerances from 0.20 to 0.50 pp for which the original departure from $r$ remains open. A material reversal or two consecutive small gaps end an episode. The [interval derivation](../Docs/02-Mathematics.md) specifies endpoints and missing observations. We compare this input with $r$ alone. The persistence interpretation requires a predictive assumption that the surviving shift contains information about the following quarter.

An expert predicting $f_i$ incurs training loss $\ell_i=\min(1,|f_i-m_{t+1}|/2)$ with errors expressed in pp. We report uncapped absolute error and the sign of the change from $m_t$. Thus a correct direction can coexist with a large error in size.

### 3.2 · Prospective directional prediction

Business compares net margin with the same quarter last year using ±0.50 pp. Market uses a ±2% change over 20 observed closing intervals. News reads up to six selected titles published in the previous seven days. A support signal alone votes Up, risk alone votes Down and conflicting signals vote Stable. Without directional evidence News abstains. See the [news protocol](../Docs/08-Automated-Data-and-News.md) for the identity, timing and duplicate checks.

Encode Down, Stable and Up as $-1,0,+1$. For active rules $B$ with total weight $S=\sum_{i\in B} w_i$, form $z=\sum_{i\in B} w_i v_i/S$. Issue Up at $z\ge 0.25$, Down at $z\le -0.25$ and Stable otherwise. The realised class $y$ uses the same three-way rule on $m_{t+1}-m_t$ with boundary 0.50 pp. The first threshold measures vote agreement. The second measures an actual margin change. Score the combined prediction with $|\hat y-y|/2$ and each active rule separately with $\ell_i=|v_i-y|/2$.

### 3.3 · Weight update

Each company begins with equal weights. Apply the following two steps to $N$ experts, using the active set and weight total at the time of feedback.

$$
q_i=\begin{cases}
S\,\dfrac{w_i\exp(-\eta\ell_i)}{\sum_{j\in B}w_j\exp(-\eta\ell_j)},& i\in B,\\
w_i,&i\notin B,
\end{cases}
\qquad
w_i^{+}=(1-\rho)q_i+\rho/N.
$$

The exponential step is Softmax over active log weights minus scaled losses, multiplied by $S$. It preserves the inactive mass and the total weight. The second step puts a floor of $\rho/N$ under every weight. We use learning rate $\eta=1$ and uniform recovery share $\rho=0.10$. The numerical replay always has all experts active. No neural network is trained.

Exponential weighting, sharing and abstention have prior foundations in [Freund and Schapire (1997)](https://doi.org/10.1006/jcss.1997.1504), [Herbster and Warmuth (1998)](https://mwarmuth.bitbucket.io/pubs/J39.pdf) and [Freund et al. (1997)](https://cseweb.ucsd.edu/~yfreund/papers/SpecializedExperts.pdf). We do not claim a new general update rule or import theoretical performance guarantees.

### 3.4 · Worked example of a missed prediction

Consider a fictional firm. Each rule starts with one third of the influence. The combined vote is $(1+1-1)/3=0.3333$, so the recorded call is **Up**. The next owner margin falls from 10% to 9%, a decline of 1 pp. The observed class is **Down**.

| Expert | Frozen vote | Weight before | Loss | Multiplier | Weight after |
| --- | --- | ---: | ---: | ---: | ---: |
| Business | Up | 33.33% | 1 | 0.3679 | 22.41% |
| Market | Up | 33.33% | 1 | 0.3679 | 22.41% |
| News | Down | 33.33% | 0 | 1.0000 | 55.18% |

Business and Market each predicted the opposite class. Their weights receive the factor $e^{-1}$. News was correct and receives $e^0=1$. Normalisation gives News $1/(1+2e^{-1})=0.5761169$. Sharing then gives $0.9(0.5761169)+0.1/3=0.5518385$. Calculations use full precision before rounding.

**Why the next decision can be Stable.** With the same votes, the updated score is approximately $0.22408+0.22408-0.55184=-0.10368$. It stays inside the two cutoffs. News has the largest influence, yet the other two rules still offset much of it. A 55.18% weight gives no probability of future correctness. The first call remains a miss. A later abstention can remove News from that decision's active set.

Reproduce the calculation with **Learning example → Model → Down → Current · 1**. **Reveal result** applies the actual update function in a temporary fictional ledger. This example contributes no observations to the performance tables.

### 3.5 · Scope of GARCH

The symmetric GARCH(1,1) recursion $h_{t+1}=\omega+\alpha\varepsilon_t^2+\beta h_t$ describes conditional variance. In our procedure, the changing quantity is each rule's influence after its forecast errors. Neither StocksML learner fits a volatility process. [Bollerslev (1986)](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf#page=3)

A future volatility experiment could compare a GARCH forecast and a rolling volatility estimate built from point-in-time adjusted returns. We would first test volatility prediction and then measure any incremental value for quarterly profitability. [Worked comparison](../Docs/12-Dynamic-Weights-and-GARCH.md)

### 3.6 · Separate numerical target for quarterly diluted EPS

We implemented an independent online regression for consolidated quarterly diluted earnings per share (EPS). [Ind AS 33](https://www.mca.gov.in/Ministry/pdf/IndAS33_2020_10112020.pdf#page=18) For a target $y_{t+1}$, combine $y_t$, $y_{t-3}$ and the arithmetic mean of the last four quarters. The frozen scale is $s_t=\max(1,\sum_{j=0}^{3}|y_{t-j}|/4)$ in rupees per share. Apply the three-expert update in §3.3 with all rules active, learning rate 2, uniform share 0.10 and losses $\min(1,|x_i-y_{t+1}|/s_t)$. These settings apply to the three quarterly level models. Company, target and period identify each saved forecast.

For two successive input vectors, we separate movement caused by the shift in the rolling window from the mechanical effect of changing weights by evaluating the new expert estimates under the old weights. The [derivation and worked example](../Docs/18-Adaptive-EPS.md) give the update, share-basis exclusions and error definitions. This extension tests the portability of an established weighting rule. It supplies no new optimality guarantee.

### 3.7 · Operating revenue and net profit attributable to owners

We apply §3.6 independently to consolidated revenue from operations and profit after tax attributable to owners of the parent. Both are measured in ₹ crore, with a scale floor of ₹1 crore. Profit can be negative. Each company and target has its own three weights, dates, pending forecast and outcome. We use original eligible three-month amounts and hold the date sequence fixed across targets. These univariate forecasts have no news features or joint accounting constraints. See the [mathematical specification, worked examples and data contract](../Docs/19-Quarterly-Forecasts.md).

## 4 · Exploratory findings

| Historical forecast | Mean absolute error (pp) | Correct direction |
| --- | ---: | ---: |
| Four-quarter mean | 1.1040 | 21/27 |
| Equal weights with persistence | 1.2339 | 21/27 |
| Adaptive weights with persistence | 1.2323 | 21/27 |
| Adaptive weights with the seasonal rule | 1.1983 | 20/27 |

The paired error difference for adaptive minus equal weighting was −0.00158 pp overall and +0.00087 pp on the eight added cases. The sign also varied across firms. The seasonal control scored better on magnitude than adaptive persistence. These results provide little evidence of a gain from adapting the weights or including persistence. The [full comparison](../reports/Validation-FY26.md) includes the original 19 cases within the 27.

### Learning-rate sensitivity

We ran three parallel copies using $\eta\in\{0.25,1,2\}$. For each company, a second set of initially equal shares $a_k$ combines their frozen numerical forecasts $f^{(k)}$ as $\sum_k a_k f^{(k)}$. After scoring, each copy learns from its three original experts. The outer shares learn from each copy’s own capped error with $\eta=1$ and $\rho=0.10$. The mixture adapts the influence of several fixed-rate models. It does not estimate a single optimal learning rate. Multiple-rate approaches have a prior literature, including [Gaillard, Stoltz and van Erven (2014)](https://proceedings.mlr.press/v35/gaillard14.html) and [Koolen and van Erven (2015)](https://proceedings.mlr.press/v40/Koolen15a.html). The experiment here uses the two levels described above.

MAE was 1.23242 pp for the slower copy, 1.23234 for the current setting, 1.23285 for the faster copy and 1.23246 for their adaptive mixture. All four got 21 directions right. We chose the settings after seeing the pilot. The [sensitivity report](../reports/Learning-Rates.md) does not justify retuning the live model.

### Learning one rate per company and target

We added a one-step log-rate trial motivated by [Baydin et al. (2018)](https://arxiv.org/abs/1703.04782). At issue, store prediction $p$ and derivative $h=\sum_{i\in B}d_i(x_i-p)/S$ where $d_i$ is the derivative of the current weight with respect to the log rate applied at the preceding update. At settlement use $g=\operatorname{sign}(p-y)h/s$ with the frozen scale $s$. Multiply the current rate by $\exp(\operatorname{clip}(-g,-0.5,0.5))$ and bound it to $[0.25,4]$. Apply `3.3 using this rate. Store the local derivatives of the resulting weights, holding earlier history fixed. The [derivation and worked example](../Docs/21-Adaptive-Learning-Rates.md) specify the treatment of delayed outcomes, abstentions and clipping.

The [paired replay](../reports/Adaptive-Rates.md) changed MAE from 1.645132 to 1.645141 rupees per diluted share, 2055.361151 to 2054.999151 crore rupees for revenue and 567.836967 to 567.837965 crore rupees for owner profit, each over 33 targets. Historical numerical margin MAE changed from 1.232340 to 1.232558 percentage points over 27 targets. These related development data show a small reduction only for revenue. The primary estimates retain fixed rates. The live direction trial learns from the continuous vote error and is evaluated on discrete directional loss using newly saved pairs only. The numerical replay cannot establish the performance of that trial.

### Separate EPS exercise

In the [Infosys diluted EPS replay](../reports/EPS-Infosys.md), 15 quarterly releases from March 2023 through September 2026 yielded 11 scored one-quarter-ahead forecasts after a four-quarter initial window. Mean absolute error per share was ₹1.4364 for adaptive weights, ₹1.4405 for equal weights, ₹1.7855 for last quarter, ₹1.9818 for the seasonal comparison and ₹1.3352 for the four-quarter mean. The mean was the strongest comparator in this exercise. The small, overlapping sample supports no claim of generalisation. These observations are separate from the 27 margin grades and from the live record.

### Matched quarterly forecasts

The [expanded replay](../reports/Quarterly-Comparison.md) includes the preceding Infosys series and adds TCS and HCLTech. Fifteen releases per company yield eleven common target quarters each from March 2024 to September 2026. Four RELIANCE releases permit an initial estimate only. Across the three study companies, the 99 absolute errors correspond to 33 shared company-quarters per method. We make no independence assumption across issuers, targets or overlapping input windows.

| Target | Adaptive MAE | Equal MAE | Lowest observed MAE |
| --- | ---: | ---: | --- |
| Diluted EPS, ₹ per share | 1.6451 | 1.6403 | 1.6155 · four-quarter mean |
| Revenue, ₹ crore | 2,055.3612 | 2,178.1869 | 1,127.7576 · latest quarter |
| Owner profit, ₹ crore | 567.8370 | 565.6616 | 555.8939 · four-quarter mean |

TCS EPS error rose from ₹2.3269 to ₹2.3478 with adaptation. HCLTech EPS error fell from ₹1.1534 to ₹1.1512. Revenue exceeded the highest of the three component forecasts 28 times in 33 cases. A convex combination of those components cannot extrapolate beyond their range. These results remain exploratory.

### Prospective revenue benchmark

We now record a separate linear extrapolation $b_{t+1}=y_t+(y_t-y_{t-3})/3$ at the same time as each new revenue prediction. The increment equals the mean of the last three quarterly changes. Only the original three rules enter the adaptive weight update. We compare absolute errors on paired outcomes, with no retrospective reconstruction of benchmark predictions. The [proposed 2027 comparison](../Docs/20-Live-Results-and-Trend.md) specifies timing, coverage and exclusions. Temporary sales previews from public company tables supply no training data or evaluation observations.

## 5 · Prospective evaluation of news

For new eligible calls, save a parallel prediction using the same issue-time weights and Business and Market votes. Replace only the News vote. The experimental screen uses the same selected titles with a narrower 72-hour publication window, checks for company events or guidance changes, and abstains on eligible conflicts. A single consistent direction can vote. The screen cannot verify the underlying event. Repeated stories have no additional weight. The [screen specification](../Docs/13-Forward-Trial.md) documents the exclusions and examples.

Only forecasts with both calls saved before their outcome enter this comparison. Define the paired difference as screened loss minus original loss. Report its mean with the number saved, graded, changed and abstaining. Analyse disagreements and omitted cases. No historical headlines are reconstructed. The comparison tests changing today's vote at shared weights. The separately trained no-news comparison tests the effect of excluding News throughout the learning history.

The updated headline filter (`headline-v2`) adds issuer checks for ambiguous names, excludes more derivatives commentary and recognises additional direct past-tense disclosures. Forecasts with missing rule metadata remain identifiable as legacy observations. Separate coverage and loss by recorded rule version. A later feed cannot explain a historical abstention.

### 5.1 · Evidence review and decision sensitivity

The [review protocol](../Docs/14-News-and-Judgement.md) separates the current interpretation from the recorded decision. The research view ranks retained headlines and optionally analyses permitted full text in memory. Its exploratory reading priority is $25I_c+25I_e+25I_d+15I_r+10I_t$, where each indicator records, in order, a company mention, a recognised business topic, a clear directional cue, publication in the last 72 hours and an explicit time horizon. Source provenance is assessed separately. These hand-set points are uncalibrated. The screen does not authenticate an outlet.

For a directly attributed INR amount $A$ and comparable quarterly revenue $R$, the quantity $100A/R$ expresses size relative to sales. If the full cost reduces owner earnings with revenue unchanged, the conditional margin change is $-100A/R$ pp. A contract's value provides no direct profit estimate. We withhold the calculation for ambiguous amounts or directions. The [worked example](../Docs/14-News-and-Judgement.md) distinguishes stated timing from observed persistence.

For each active vote, remove it in turn and renormalise the remaining active weights. Report whether this changes the decision. Omit the calculation when only one rule is active. This measures sensitivity to one input at the saved weights. The independent no-news control instead measures the effect of a different learning history. Save aggregate vote reasons at issue. Unknown historical reasons remain missing.

**Validation still required.** Use independent annotations of issuer roles, duplicate events, source claims, monetary units and timing. Measure ranking precision, coverage, conflict handling and impact extraction separately. Any future forecast using these features needs a new version, decision-time capture and a prospective comparison before attributing performance to them.

### 5.2 · Learning from earlier disagreements in similar conditions

We record a second parallel decision, `news-context-v1`. It retains all original votes. The 72-hour screen partitions cases with reviewed titles into those giving a consistent directional event signal and all others. With no usable titles, the experiment copies the primary prediction and excludes this observation from group-specific training.

For each issuer and group, we initialise weights $u$ uniformly. We apply the original delayed update to earlier graded forecasts from this version in check order, restricting to the same issuer and group and requiring at least two distinct active votes. Let $n$ count those forecasts and let $w$ denote the primary weights at issue. We calculate

$$
w_i^* = w_i + \frac{n}{n+4}(u_i-w_i).
$$

The constant four limits the initial influence of sparse group histories. It is a design choice. We apply the same active-vote normalisation and decision thresholds to $w^*$. The two histories overlap. When $n=0$ or $w=u$, the two procedures coincide. Observations with tied expert losses can enter if their votes differ. The ledger saves the group, count, blending fraction, weight vectors, combined score and experimental decision before the target outcome. Earlier records receive no reconstructed comparison.

The [2027 pilot protocol](../Docs/15-Context-and-Forward-Pilot.md) selects INFY, TCS and HCLTECH for four calendar quarters. Include the first paired issue from the start of each quarter through 30 calendar days before quarter end, with the result checked within 90 calendar days after quarter end. Earlier eligible history can train both learners. Estimate the mean of context minus primary directional loss over timely pairs, retaining identical predictions and coverage fallbacks. Report the number issued and graded against all 12 planned observations, missing outcomes, disagreements and availability of earlier matching feedback. The pilot measures feasibility. The fictional example verifies the calculation and contributes no performance observations.

### 5.3 · Descriptive financial measures and decision rules

The [parameter engine](../Docs/16-Parameter-Engine.md) evaluates eight current measures. For the reviewed specification, let $E$ be ordinary owner profit, $R$ operating revenue, $B$ ordinary owner equity, $T$ total equity, $D$ interest-bearing borrowings excluding leases, $P$ the eligible close and $N$ the closing ordinary share count. Use $C=\text{assets}-\text{current liabilities}$ and bars for the arithmetic mean of opening and closing balances. Report diluted EPS from the statement or use the matched diluted numerator and weighted average shares. [Ind AS 33](https://www.mca.gov.in/Ministry/pdf/IndAS33_2020_10112020.pdf#page=10)

$$
\mathrm{EPS}=\frac{E_d}{N_d},\quad
\mathrm{P/E}=\frac{P}{\mathrm{EPS}_{\mathrm{TTM}}},\quad
\mathrm{P/B}=\frac{P}{B/N},\quad
\mathrm{ROE}=100\frac{E}{\bar B}.
$$

$$
\mathrm{ROCE}=100\frac{\mathrm{PBT}+\mathrm{finance\ costs}}{\bar C},\quad
\mathrm{D/E}=\frac{D}{T},\quad m=100\frac{E}{R},\quad
g_3=100\left[\left(\frac{R_t}{R_{t-3}}\right)^{1/3}-1\right].
$$

The annual assessment flags higher positive returns, margin or EPS and lower leverage as favourable. Opposite changes and non-positive profitability measures prompt caution. The growth rule uses the sign of $g_3$. The two valuation multiples describe the prevailing price. Missing evidence contributes no direction. We retain conflicting signals. Where definitions align, $\mathrm{ROE}=mR/\bar B$ shows the dependence between two measures. The review avoids treating related ratios as independent forecasts.

The public snapshot may use group profit, aggregate reserves, unspecified EPS, provider book value or provider ROCE. The interface identifies those substitutions. A retrospective check reproduces the eight [Infosys FY25 worked values](../03-Case-Study.md#4-rebuild-the-eight-infosys-parameters) at displayed precision with the illustrative quote. This establishes arithmetic consistency only. These inputs have no role in the numerical replay, expert updates, 72-hour vote or context experiment. Testing their predictive contribution would require versioned observations at issue and a new prospective comparison.

### 5.4 · Bank disclosures and the boundary of the forecast

The [bank review](../Docs/17-Banking-and-Forecasts.md) is descriptive. The application matches the issuer, keeps one reporting scope and separates quarter-end asset quality and capital, annual returns, and year-on-year balance growth. It displays gross and net non-performing advances divided by the corresponding advances, provisioning relative to gross non-performing advances, and capital relative to risk-weighted assets. The [definition sources](References.md#10--bank-measures) distinguish the denominators and write-off conventions.

Annual net interest margin is $100(I_e-I_p)/\bar A_e$ for interest earned $I_e$, interest paid $I_p$ and average interest-earning assets $\bar A_e$. Absent a disclosed return on assets, the labelled proxy divides annual profit by the mean of opening and closing total assets and multiplies by 100. This approximation can differ from the average working funds measure. [RBI disclosure directions](https://rbi.org.in/SCRIPTs/BS_ViewMasDirections.aspx?id=13143)

For comparable advances $L$ and deposits $D$ observed four quarters apart, define $g_t(X)=100(X_t/X_{t-4}-1)$ with a positive base. A positive difference $g_t(L)-g_t(D)$ flags a funding question. In the synthetic exercise, advances grow 15% and deposits 10%, a gap of five percentage points. These rules identify questions for further investigation. No causal attribution, bank target, calibration result or predictive advantage follows from them. All bank measures remain outside the numerical replay, forecast ledger and adaptive updates.

### 5.5 · Cross-sector extension

The [expanded comparison](../reports/Sector-Comparison.md) contains 76 consolidated disclosures across six issuers. Sun Pharma joins the IT firms from March 2023. Reliance and Tata Consumer enter in December 2024. All end in September 2026. The first four quarters of each series initialise the rules. The 52 subsequent company-quarters yield 208 paired forecasts of four related measures. A second exercise reinitialises all six firms in December 2024 and evaluates 24 overlapping company-quarters. Neither exercise uses historical headlines.

Across the full series, variable minus fixed MAE was +₹0.000047 per diluted share, −₹0.349918 crore for operating revenue, +₹0.006556 crore for owner profit and +0.000592 percentage points for owner margin. The common-start comparison gave the same signs. Repeating the last revenue gave ₹2,305.924231 crore MAE against ₹4,060.543413 crore for the variable policy. This supports retaining simple controls. Three business groups have only one representative each.

### 5.6 · Exposure scenarios and event duration

The [methods appendix](../Docs/22-Sectors-and-News-Impact.md) describes two distinct quantities. For a stated order amount $A$ over $M$ months, even delivery at assumed fulfilment $f$ gives $fA m_k/M$ in a block of $m_k$ months. A direct one-period cost scenario gives a margin change of $-100fA/R$ percentage points at sales $R$. Neither quantity is a learned forecast.

For four retrospectively reviewed disclosures, we followed $G_t=100(P_t/R_t-P_{t-4}/R_{t-4})$, with $P$ denoting profit attributable to owners. An opposite material gap or two successive readings inside ±0.50 percentage points closed the episode. The initial direction reversed for Infosys, Reliance and Sun Pharma. Tata Consumer remained unresolved through September 2026. At ±1.00 points, Reliance and Tata Consumer instead met the fade criterion. The estimand is persistence of a company-wide change. Identifying an event-specific causal effect would require additional assumptions and controls.

### 5.7 · Trend, annual differences and delayed feedback

On the same six issuers, we tested an independently trained three-rule ensemble. With $n$ consecutive observations indexed from zero and $4\le n\le8$, we combined $y_{n-1}$, a one-step [Theil–Sen trend](https://www.tandfonline.com/doi/abs/10.1080/01621459.1968.10480934) and $y_{n-4}+\operatorname{median}_{4\le i<n}(y_i-y_{i-4})$. The third rule is inactive until $n=5$. We dated all inputs by filing eligibility, used the existing variable-rate update, and retained the original forecasts for paired evaluation. The [methods appendix](../Docs/23-Trend-and-Seasonality.md) gives the intercept, active-weight normalisation, derivative and worked examples.

In the [full replay](../reports/Trend-and-Seasonality.md), operating revenue MAE in ₹ crore was 4,060.89 at fixed rate, 4,060.54 at variable rate and 2,216.95 for the new ensemble. The new ensemble beat both existing learners on 47 of 52 forecasts and had smaller average errors at every issuer. Simple endpoint drift achieved 1,546.21. Combined EPS MAE fell to ₹1.5459 per share from ₹1.5897 at variable rate. That advantage disappeared when all histories started in December 2024. Combined owner-profit and owner-margin errors were higher in both replays.

The revenue ranking depended on the weighting convention. Averaging issuer-level percentage changes in MAE relative to fixed rate gave reductions of 54.76% for the median trend, 52.21% for the ensemble and 48.59% for drift. This measure gives each issuer equal weight, though small denominators can inflate relative differences.

To isolate the seasonal contribution, we disabled that vote throughout a fresh replay. On the 46 eligible company-quarters, adding the seasonal vote changed MAE from 1.4822 to 1.5107 for EPS, 2,107.63 to 2,236.80 for revenue, 658.52 to 648.16 for owner profit and 1.3518 to 1.4638 for owner margin in their respective units. The only improvement was for owner profit. The three new rules reuse established estimators and online updates. These development results motivate a prospective comparison.

### 5.8 · Forecasting with one observation at a new issuer

We evaluated a [shared forecasting rule](../Docs/24-Shared-Forecasts.md) motivated by [local and global time-series forecasting](https://doi.org/10.1016/j.ijforecast.2021.03.004). Given one level, the estimator applies damped median changes from other issuers and a same-group subset. With consecutive observations it adds the issuer’s own typical change. Evidence counts and separate past rewards against the last-value control determine the normalised exponential weights. Eligibility and publication order are enforced separately for each measure.

In the [cold-start replay](../reports/Shared-Forecasts.md), holding out all but one observation of the target company left 66 eligible company-quarters per measure. The combined rule lowered pooled revenue MAE from ₹2,610.84 crore to ₹2,188.73 crore relative to repetition. Global alone achieved ₹2,175.42 crore. EPS and owner-profit errors increased slightly against repetition. With four or more observations at the 52 original comparison dates, the shared model gave revenue MAE of ₹1,727.76 crore. Endpoint drift remained lower.

An exploratory check using [Fliar Research’s public sample](https://github.com/Busineessfree/india-quarterly-results) yielded 31 codes with at least one scoreable revenue pair. At the first scoreable origin per code the shared method achieved ₹362.16 crore MAE against ₹365.53 crore for repetition, with 14 wins and 17 losses. The sample relies heavily on news reports and approximate release dates. We kept it separate from the reviewed study and operational training. The separate 30-company online check measured availability only. No live accuracy is claimed.

### 5.9 · Adaptive model selection and prediction uncertainty

We assessed a [measure-specific ensemble](../Docs/25-Adaptive-Selection-and-Uncertainty.md) with a rolling window of up to 40 matched forecasts. A bounded relative penalty compares absolute errors within each company-quarter. We discount older outcomes, double the weight of the target issuer's own comparable results and shrink differences toward equal influence. Exponential normalisation and a 10% uniform component yield the next forecast weights. A separate comparator uses only the least penalised method, averaging ties.

For each method, we formed 80% target ranges from prior scaled absolute errors using a corrected order statistic after nine eligible results. The rank is motivated by [Angelopoulos and Bates](https://arxiv.org/abs/2107.07511). Evolving models and dependent observations preclude a simple exchangeability argument. We report empirical coverage, width and the [interval score](https://doi.org/10.1198/016214506000001437).

On the [six-company replay](../reports/Adaptive-Selection.md), 52 matched forecasts per measure gave blend MAEs of ₹1.5050 per diluted share, ₹2,161.23 crore for revenue and ₹622.06 crore for owner profit. Each improved over the fixed-rate comparator. Equal averaging gave lower EPS and profit MAEs, and endpoint trend gave the lowest revenue MAE. The corresponding blend ranges covered 30, 29 and 30 of 40 eligible outcomes. The separate numerical margin trial increased MAE from 1.3810 to 1.4011 percentage points against Fixed. With only one level available, revenue coverage fell to 34 of 51. These development results motivate prospective testing with simple controls and separate reporting by history length.

### 5.10 · Feedback on interval misses

The [adaptive range trial](../Docs/26-Adaptive-Calibration.md) changes the residual rank while preserving the point forecast and the original interval. Let $M$ count misses among $m$ previously graded adaptive intervals in the recent matched window. The requested quantile is $0.80+0.01(M-0.20m)$, bounded between 0.60 and 0.95. We compare both intervals at the same nominal 80% coverage. The bounded, delayed, rolling feedback rule draws on [Gibbs and Candès](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html). We claim no formal coverage guarantee.

In the [reviewed comparisons](../reports/Adaptive-Calibration.md), the three full-history measures retained the same hit counts, with small improvements to interval scores. One-filing revenue coverage rose from 34 to 37 of 51. Separately, a [quarterly snapshot](https://github.com/avinashladdha/nse100_quarterly_data/tree/7b5e4ff262559279dbd5bfa0c428f7556f2b35c5/data) provided 877 matched cases from 70 additional NSE companies over seven target quarters. We simulated availability 60 days after quarter end, rolling forward to a weekday. The snapshot cannot establish historical first-release availability or remove survivorship, currency and revision effects.

Pooled hits increased from 623 to 650 of 877. The 782 short-history cases showed higher coverage but worse scaled interval scores on each measure. Only 20 companies contributed the other 95 full-model cases. Full-history revenue coverage increased from 20 to 25 of 42 and its scaled interval score fell from 0.6647 to 0.5708. The wider simulation uses common shareholder income as a proxy for owner profit and contributes no training data to the live system. These results support retaining the original interval as the reference.

### 5.11 · Conditioning on the most recent reported change

The [additional trial](../Docs/27-Forecast-Comparisons-and-Regimes.md) asks whether past model errors after similar changes help forecast the next result. [Aiolfi and Timmermann (2006)](https://doi.org/10.1016/j.jeconom.2005.07.015) provide precedent for conditional combinations based on performance. Here we group observations by the sign and magnitude of the latest difference divided by the larger absolute level, with a denominator floor of one. Magnitudes up to 0.05 form a single group. At 0.25 or above we distinguish sharp changes by sign. Intermediate changes are also separated by sign.

For $m$ comparable prior cases in the same group, the trial allocates $m/(m+8)$ to weights fitted on those cases and the remainder to ordinary blend weights. One level or zero matches leaves the blend unchanged. The trial scales its own interval errors by the maximum of one, the latest absolute amount and the median of up to four consecutive absolute amounts. We retain the original rank rule with a nominal 80% target.

In the [reviewed replay](../reports/Regime-Comparison.md), trial MAEs were ₹1.4977 per diluted share, ₹2,178.70 crore in revenue and ₹615.41 crore in owner profit on 52 matched cases each. EPS and profit improved slightly relative to the ordinary blend, while revenue worsened. Equal weighting produced lower EPS MAE. In the separate 70-firm simulation the trial covered 627 of 877 outcomes, compared with 623 for the original range and 650 for the adaptive range. Only 95 cases involved the full candidate set. Point and scale changes were tested together, which limits attribution of interval performance. These exploratory results leave the reference forecasts unchanged.

### 5.12 · A unified estimate with feedback on uncertainty

The [unified forecast](../Docs/28-Unified-Forecast.md) builds on past-error combination strategies. [Bates and Granger (1969)](https://doi.org/10.1057/jors.1969.103) examine the use of past forecast errors to determine weights. We use two binary applications of the earlier discounted softmax. One learns the share $b$ of the recent-change strategy within the adaptive component. The other learns the share $a$ of that saved component relative to uniform weighting. For $K$ compatible forecasts, ordinary weights $w_j$ and change-conditioned weights $v_j$, the effective weights are $W_j=(1-a)/K+a[(1-b)w_j+bv_j]$. Each method appears once in the final sum. Related methods can still have correlated errors.

We add the weighted mean absolute distance from the combined forecast to the median-floor scale of section 5.11. The resulting scale normalises each frozen unified error. The rank rule of section 5.10 uses this strategy's own interval outcomes. The range is withheld until nine comparable unified errors are available. All three monetary targets are learned and evaluated separately.

In the [matched replay](../reports/Unified-Forecast.md), 52 full-history outcomes per target yielded MAE of ₹1.49549 per diluted share, ₹2,305.70 crore for revenue and ₹617.36 crore for owner profit. Relative to the ordinary adaptive blend, average errors fell for EPS and profit and rose for revenue. The unified approach lost 39 of 52 revenue comparisons with four ties. Equal averaging, revenue trend and the recent-change strategy respectively had lower observed errors for the three targets. In one-filing simulations the ordinary blend had lower MAE on all three.

Unified ranges included 91 of 120 reviewed full-history outcomes and 654 of 877 in the external simulation. Both fell below 80%. Only 95 external cases involved the full model set. The improvement of four hits relative to adaptive intervals in the external simulation coincided with worse interval scores in some groups. This experiment supports an interpretable combined output. It leaves prospective predictive advantage and calibration unresolved.

## 6 · Limits and reproducibility

The sampled firms share industry exposure and reporting dates. The historical sample is small and was used during development. We cannot infer generalisation to other firms, causal event effects or stock-return predictability. The prospective pilot uses user-selected companies, and publication timestamps, revised results and missing data require audit. A confirmatory study should specify eligible firms, cadence, forecast lead times, missing-data treatment and evaluation horizon in advance, then account for dependence across reporting quarters.

Run the following from the repository root. Historical replays and tests are offline. The last two commands preview local outcomes and pilot coverage using temporary copies.

```sh
python3 -m stocksml.validation
python3 -m stocksml.rates
python3 -m stocksml.eps
python3 -m stocksml.comparison
python3 -m stocksml.speed_study
python3 -m stocksml.sectors
python3 -m stocksml.season_study
python3 -m stocksml.transfer_study
python3 -m stocksml.selection_study
python3 -m stocksml.calibration_study
python3 -m stocksml.regime_study
python3 -m stocksml.unified_study
python3 -m unittest discover -s tests
python3 -m stocksml.readiness
python3 -m stocksml.trial
```

The [paper plan](Paper-Plan.md) records the proof obligations, comparisons and remaining literature review. The candidate contribution concerns how threshold sensitivity and delayed feedback are applied and evaluated. Priority and predictive advantage remain open.
