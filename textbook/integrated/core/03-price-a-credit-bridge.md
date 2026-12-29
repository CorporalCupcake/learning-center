# Would a bridge loan pay for its risk?

A second supplier banks with us. It needs to pay its staff now, while its own customers will pay their invoices later. A short loan to cover that gap is called a **bridge loan**. It asks our bank for a one-year facility of AED 150,000. It will draw AED 100,000 immediately and may use the remaining commitment later. It offers AED 7,500 upfront for the year with no further interest. Treasury still needs to cover the bank’s Saturday settlement obligations.

**Predict the direction of cash.** Suppose the supplier draws the first AED 100,000 and immediately sends it to another bank before the 13:00 peak. How does this affect our stressed borrowing requirement of AED 6.5 million? Assume the fee is paid separately after the peak.

## Separate two borrowers

In the settlement exercise the bank borrowed from a lender. Here the bank lends to a customer. Crediting the supplier’s account creates a loan asset and a deposit liability. When the supplier pays externally, its new deposit disappears and settlement cash leaves our bank. The loan asset remains outstanding. The same transaction that eases the supplier’s liquidity problem increases the bank’s funding requirement.

The bank’s peak rises from AED 6,500,000 to 6,500,000 + 100,000 = **AED 6,600,000**. The supplier still has 150,000 − 100,000 = AED 50,000 available to draw. That promise matters for future funding even though no one has transferred the extra money yet.

Agreeing a price also requires a view of repayment. A delayed invoice can create a temporary mismatch. A customer whose sales never cover expenses may be unable to repay even with more time. Examine the source and date of repayment before assigning probabilities.

## Price the loss within each scenario

Use two mutually exclusive economic scenarios. Conditional on normal conditions the supplier has a 2% probability of default over the year. In stress this rises to 8%. The supplier draws half its remaining commitment halfway through a stressed year. We assume any default and recovery occur at year end.

Imagine 100 normal years with this same loan. In 98 years the supplier repays. In the other two the bank loses AED 40,000 each time, because AED 60,000 of the AED 100,000 comes back. Spread the AED 80,000 loss across 100 years to get AED 800 per normal year. That amount is an average across possibilities. No single default costs only AED 800 here.

Ask three questions in order. How often does the borrower fail to repay? How much is outstanding then? How much of that amount stays lost?

| Input | Meaning | Normal year | Stressed year |
|---|---|---:|---:|
| PD | Probability of default during the year in this scenario | 2% | 8% |
| EAD | Exposure at default, in AED | 100,000 | 125,000 |
| LGD | Loss given default, as a fraction of exposure | 40% | 55% |

The stressed exposure includes half of the unused 50,000, so add 25,000 to the original 100,000. A default then costs 125,000 × 0.55 = 68,750. The average over stressed years is 0.08 × 68,750 = 5,500.

<pre>Year
├─ Normal (80%) ┬─ Default (2% within normal) → lose 40,000
│              └─ Repay   (98%)              → lose      0
└─ Stress (20%) ┬─ Default (8% within stress) → lose 68,750
               └─ Repay   (92%)              → lose      0</pre>

Multiply along a path and add across paths. The normal branch contributes 0.80 × 800 = 640. The stress branch contributes 0.20 × 5,500 = 1,100. Together that is AED 1,740. This average is the **expected credit loss** in our simplified example. In **scenario weight × PD × EAD × LGD** the weight is the chance of the scenario. PD is conditional on having reached it. Only EAD carries currency units, so the answer is in AED.

Stress contributes AED 1,100 of the AED 1,740 expected loss despite occurring only one year in five. Why bother keeping the two scenarios separate?

<details><summary>See how averaging the inputs first understates the loss</summary>
<p>Average each input separately using the same 80% and 20% weights. The default probability becomes 0.8 × 2% + 0.2 × 8% = 3.2%. The exposure becomes 0.8 × 100,000 + 0.2 × 125,000 = AED 105,000. The loss fraction becomes 0.8 × 40% + 0.2 × 55% = 43%.</p>
<p>Multiplying those averages gives 0.032 × 105,000 × 0.43 = AED 1,444.80. That is AED 295.20 too low. The borrower draws more and repays less precisely in the years when default is more likely. Combining the inputs within each scenario preserves that connection.</p>
</details>

<details><summary>Could a report show zero loss at the 95th percentile while the loan is risky?</summary>
<p>Normal defaults take 0.80 × 0.02 = 1.6% of all outcomes. Stressed defaults take 0.20 × 0.08 = another 1.6%. In 96.8% of cases the credit loss is zero. The smallest loss covering at least 95% of cases, the 95% <b>value at risk</b> (VaR), is therefore zero in this illustration.</p>
<p>Look inside the worst 5% instead. Take both 1.6% default groups, then 1.8% of outcomes with zero loss to fill the 5%. All the expected loss of 1,740 sits in that tail. Its average loss is 1,740 ÷ 0.05 = AED 34,800. This is <b>expected shortfall</b>. The two measures answer different questions about the boundary and the severity beyond it.</p>
</details>

## Distinguish the fee from the loss limit

Treasury charges 4% on the average amount funded during the year. Credit allocates AED 12,000 of capital to this exposure and requires a 10% annual return **above** funding cost on that allocation. These are internal pricing assumptions. The allocation is a share of the bank’s loss-bearing resources. Charging for it does not place that much cash into the settlement account.

Operations incurs AED 600 today. Discount the year-end funding charge, expected loss and capital charge at 5% to compare with today’s fee. At that discount rate AED 1.05 in a year has a present value of one dirham. The simplified calculation omits taxes, early repayments and the cost of keeping unused commitments available.

Why divide by 1.05? Put AED 100 aside today at 5% and in a year you have AED 105. To work backwards from 105, divide by 1.05 and recover 100. Do that to the combined year-end costs. The AED 600 is incurred today, so leave it outside the division.

In a normal year the bank funds AED 100,000 all year. In a stressed year it funds 100,000 for half the year and 125,000 for the other half. The average balance in stress is (100,000 + 125,000) ÷ 2 = 112,500.

| What the fee must cover | Calculation in AED | Cost in AED |
|---|---|---:|
| Funding for the year | (0.80 × 100,000 + 0.20 × 112,500) × 4% | 4,100 |
| Expected loss | 640 + 1,100 | 1,740 |
| Required return on capital | 12,000 × 10% | 1,200 |
| Total at year end | 4,100 + 1,740 + 1,200 | 7,040 |
| Value of those costs today | 7,040 ÷ 1.05 | 6,704.76 |
| Minimum upfront fee | 6,704.76 + 600 | **7,304.76** |

The offered AED 7,500 clears this price by only 7,500 − 7,304.76 = **AED 195.24**. That answers the pricing question. Can the bank absorb a default?

A separate concentration test starts with AED 80,000 of portfolio capital available before this loan’s loss and requires at least AED 10,000 to remain. Ignore fees, other earnings and other losses in this isolated test. A stressed default consumes AED 68,750, leaving AED 11,250. The portfolio narrowly passes. Deducting the expected loss again would count part of the same loss twice.

<details><summary>Why might Risk, Finance and Treasury quote three different amounts?</summary>
<p>Suppose Risk checks the drawn AED 100,000 only. With a fictional risk weight of 75%, it counts 100,000 × 0.75 = AED 75,000 of risk-weighted assets. At an internal capital target of 12%, that uses 75,000 × 0.12 = AED 9,000 of capacity. The percentages here are teaching assumptions.</p>
<p>Finance used AED 12,000 for pricing, which costs 1,200 at the required return. Treasury needs the full 100,000 when it leaves the bank. The loan might lose 68,750 in a stressed default. These answer different questions about capacity, return, settlement and possible loss. Adding them would double-count exposures.</p>
</details>

## Challenge the approval

Now suppose the supplier draws all AED 150,000 by halfway through a stressed year. If it defaults, the bank recovers only 40%. The unrecovered fraction is 100% − 40% = 60%, so the bank loses 150,000 × 0.60 = AED 90,000. Would a higher fee of AED 9,000 make this acceptable?

| Test | Original case | Full draw, 40% recovery | Full draw, 55% recovery |
|---|---:|---:|---:|
| Loss if the supplier defaults in stress | 68,750 | 90,000 | 67,500 |
| Capital left from 80,000 | 11,250 | **−10,000** | 12,500 |
| Minimum fee today | 7,304.76 | 7,723.81 | 7,380.95 |
| At least 10,000 of capital left? | Yes | **No** | Yes |

<details><summary>Where do the new fee figures come from?</summary>
<p>With the full draw, funding in stress averages (100,000 + 150,000) ÷ 2 = 125,000. Across both scenarios that becomes 0.8 × 100,000 + 0.2 × 125,000 = 105,000. Funding costs 105,000 × 4% = 4,200.</p>
<p>At 40% recovery, expected loss is 640 + 0.20 × 0.08 × 90,000 = 2,080. The minimum upfront fee becomes 600 + (4,200 + 2,080 + 1,200) ÷ 1.05 = AED 7,723.81.</p>
<p>At 55% recovery, the bank loses 45% of 150,000, or 67,500. Expected loss falls to 640 + 0.20 × 0.08 × 67,500 = 1,720. The fee falls to 600 + (4,200 + 1,720 + 1,200) ÷ 1.05 = AED 7,380.95. Ask what evidence makes that better recovery credible.</p>
</details>

<details><summary>Does a larger fee make a stressed borrower owe less?</summary>
<p>It can compensate the bank for a higher average loss. In this exercise the fee changes neither the amount drawn nor the fraction recovered. Check the worst loss against the capital floor separately.</p>
</details>

**What Credit recommends.** Decline the full AED 150,000 commitment at 40% recovery even if the customer offers AED 9,000. The largest loss we can tolerate is 80,000 − 10,000 = AED 70,000. Divide by 0.60 and round down to cap exposure at AED 116,666 in whole dirhams. Reprice that smaller facility and check with Treasury before committing. The initial AED 100,000 transfer still needs funding on Saturday.

**Move on when** you can explain why the higher fee clears the price test while the loan still fails the capital test, and why Treasury cares when the customer sends the money.

**Mental model.** Within each scenario combine the chance of default, money exposed and fraction lost. Price the average and test whether the bank can absorb the bad outcome.
