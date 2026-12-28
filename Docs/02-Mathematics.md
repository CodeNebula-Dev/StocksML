# 2 · Measuring how much of a change remains

[Learning path](00-Start.md) · [Earlier impact examples](../05-Measuring-Impact.md) · [Full derivation](../research/Paper-Plan.md) · [Next · Learning](03-Online-Learning.md)

## From rupees to a comparable number

Start with profit that belongs to the parent company's shareholders. Divide by sales and multiply by 100. That gives the rupees left for owners per ₹100 of sales, also called the owner margin in this project.

$$
m_t=100\frac{\text{profit attributable to owners in quarter }t}
{\text{revenue from operations in quarter }t}.
$$

Here $t$ means the latest quarter with eligible results. Its predecessor is $t-1$. Both amounts must use the same period, group and unit. In [June 2024](https://www.infosys.com/investors/reports-filings/quarterly-results/2024-2025/q1/documents/q1-fy25-financial-results-auditorsreports.pdf#page=11), Infosys reported ₹6,368 crore on ₹39,315 crore. The margin was $100(6368/39315)=16.1974\%$. From a previous 21.0136% the difference was about **−4.82 percentage points** (pp).

## Change and effect answer different questions

Suppose a process used to cost ₹60. It drops to ₹55, then stays at ₹55. The latest change is ₹0. The saving against the old reference is still ₹5. If the comparison group also saved ₹1, our descriptive reference would be ₹59 and the excess saving would be ₹4. The comparison depends on a business assumption. [The cost lesson](../06-Quarters.md) follows all six quarters.

For margin, define a positive gap to mean a higher margin. Use **four consecutive margins** and fix the oldest one as the reference for this forecast. For an estimate of $m_{t+1}$, $m_{t-3}$ is also the same fiscal quarter one year earlier.

| Symbol | Meaning | Infosys window ending September 2025 |
| --- | --- | ---: |
| $b_0=m_{t-3}$ | December 2024 reference | 16.2963% |
| $d_0=m_{t-2}-b_0$ | March 2025 opening gap | +0.8888 pp |
| $d_1=m_{t-1}-b_0$ | June 2025 gap | +0.0735 pp |
| $d_2=m_t-b_0$ | September 2025 gap | +0.2557 pp |

See the [filings and arithmetic](../research/Paper-Plan.md). A fixed reference is useful for measurement. It cannot establish what the business would have earned without a particular event.

## Try two tolerances

Choose a tolerance $b$ in pp. An episode opens only if the first absolute gap exceeds $b$. It closes on a material reversal or after two consecutive observations inside $[-b,b]$. Equality counts as inside. We follow only the episode anchored on the first gap.

- At 0.20 pp, June is small but September is outside again. The original episode remains open.
- At 0.50 pp, both June and September are small. September confirms a fade.
- A later episode may start. That does not reopen the original one. A missing quarter prevents us from testing a complete path.

Which other tolerances agree with the first reading? We can answer without trying a long list of settings.

## An interval instead of a grid

Orient the path so the opening move points up. Let $x_j=\operatorname{sign}(d_0)d_j$. A negative opening flips every sign. If $d_0=0$, no band opens and support is zero.

1. **Opening** requires $b<x_0$.
2. **No reversal** means every reading is at least $-b$. The smallest allowed band is $R=\max(0,-\min_j x_j)$.
3. **No confirmed fade** means no adjacent pair fits inside the band. For each pair the smallest band containing both equals its larger absolute gap. Call the smallest such pair limit $F$. Avoiding a fade requires $b<F$.

$$
F=\min_{j\geq1}\max(|x_{j-1}|,|x_j|),\qquad H=\min(x_0,F).
$$

Take $F=+\infty$ before we have a pair. All three conditions must hold together. The original episode is open exactly on **$R\leq b<H$**. Equal or crossed endpoints mean the interval is empty. To update, store the last observation and the two bounds. Raise the lower bound for a deeper reversal. Lower the upper bound for a smaller pair. This takes constant work per new reading for one fixed episode.

For exploratory limits $L=0.20$ and $U=0.50$, let $A$ be the fraction of this interval of tolerances that supports the original episode.

$$
A=\frac{\max(0,\min(U,H)-\max(L,R))}{U-L}.
$$

For Infosys, $R=0$. The first pair needs about 0.8888 pp, the second 0.255702 pp. The smaller value controls. Hence $A=(0.255702-0.20)/0.30\approx 0.1857$. Only **18.57% of this chosen range** keeps the episode open. The uniform weighting and both limits are design choices. The denominator includes tolerances where the episode never opened. This quantity measures sensitivity. It has no probability calibration.

## Turn a measurement into a testable forecast

The proposed third forecasting rule is

$$
p_t=b_0+A(m_t-b_0)=(1-A)b_0+A m_t.
$$

When $A=0$ it repeats last year's seasonal value. At $A=1$ it repeats today's margin. In between, it blends those endpoints. For Infosys that gives $16.2963+0.1857(16.5520-16.2963)\approx16.3438\%$.

**Where proof stops.** The interval formula follows from our definition of a fade. Using $A$ as a forecast weight is a hypothesis. A reversal might establish a new permanent level, or the old seasonal value might be distorted by tax. Even a mathematically exact summary can generate poor forecasts. The [statistics lesson](04-Statistics.md) tests this choice.

**Try it.** For gaps $+1,-0.30,+0.40$, what range survives? Reversal excludes bands below 0.30 and the last pair excludes bands from 0.40 up. The interval is $[0.30,0.40)$, so the support over $[0.20,0.50]$ is one third. Repeat after reversing all three signs. The answer is unchanged.

**Implementation** · [episode_bounds and support](https://github.com/CodeNebula-Dev/StocksML/blob/main/stocksml/impact.py). The paper's [stability argument](../research/Paper-Plan.md) holds within a fixed orientation and window. In the rolling model the reference changes each quarter, so support can rise or fall between forecasts.
