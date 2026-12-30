# Can a profitable loan still put the bank at risk?

A supplier needs AED 100,000 to pay staff while it waits for invoices to clear. An AI assistant recommends a one-year loan because the supplier usually pays on time. The bank would earn AED 7,500 in interest if the loan performs. What would you ask before accepting the recommendation?

## Follow the loan into the payment system

The bank credits the supplier’s account. It now owns a loan of AED 100,000 and owes the supplier a deposit of AED 100,000. When the supplier sends payroll to other banks, the deposit falls and settlement cash leaves. The loan stays on the books.

If payroll leaves before Saturday’s peak, the late-receipt case in Workshop 01 rises from AED 6.5 million to AED 6.6 million before any buffer. Credit asks whether the borrower can repay. Treasury asks when the bank itself needs cash.

## Can the borrower repay, and what if it cannot?

Start with the invoices. Which customers owe the money? When is it due? A delayed payment could justify a short **bridge loan**. A business losing money on every sale may need more than time.

Imagine 100 similar loans. Two borrowers fail to repay as agreed. Each owes AED 100,000 and the bank recovers AED 60,000 from each.

| Question | Credit term | Example |
|---|---|---:|
| How often does default occur over the year? | Probability of default (PD) | 2 in 100 |
| How much is owed at default? | Exposure at default (EAD) | AED 100,000 |
| What share stays lost after recovery? | Loss given default (LGD) | 40% |

Each default costs AED 40,000. Spread the two losses across 100 loans and the **expected loss** is AED 800 per loan. A model estimating the chance of default answers only the first question.

<details><summary>What if most borrowers depend on the same buyer?</summary>
<p>One missed invoice cycle could cause many defaults together. This concentration can make losses arrive all at once. Test a failure of the common buyer before expanding the portfolio.</p>
</details>

## Does the return justify the risk?

Use this simplified annual estimate. Assume the bank funds the full balance for the year and ignore taxes and missed interest.

| Item | AED |
|---|---:|
| Interest income | 7,500 |
| Funding cost charged internally by Treasury | −4,000 |
| Processing and servicing | −600 |
| Expected credit loss | −800 |
| **Remaining before the cost of capital** | **2,100** |

The bank also needs resources that can absorb unexpected losses. This is the role of **capital**. In this case the bank requires AED 1,200 of return for the capital assigned to this loan. That leaves AED 900 above its target. A single default could still cost AED 40,000.

<details><summary>Should an AI project count every extra approval as AED 7,500 of value?</summary>
<p>Compare the extra loans with those the bank would already approve. Estimate their funding, servicing, losses and capital needs separately. The new borrowers may be riskier. Include the cost of operating and reviewing the model.</p>
</details>

## What if the bank’s funding gets more expensive?

Suppose the supplier’s interest payment is fixed for a year, while the bank must renew its own borrowing halfway through. The annual funding rate rises from 4% to 6% at renewal. The first half costs AED 2,000 and the second AED 3,000. The extra AED 1,000 turns the AED 900 surplus into a shortfall of AED 100.

Comparing when assets and funding mature or change rates is part of **asset and liability management (ALM)**. Rates also change market values. A buyer will generally pay less for an existing fixed-rate bond when comparable new bonds pay more.

## Which risk does a hedge leave behind?

Treasury can use a second contract to offset a risk. This is **hedging**.

- **Interest rates.** In a pay-fixed swap, the bank pays a fixed rate and receives a variable rate. A rising receipt can offset higher borrowing costs. If rates fall, the dealer may demand cash as security, called collateral.
- **Foreign exchange (FX).** Suppose the bank needs EUR 20,000 next month. At AED 4 per euro that costs AED 80,000. At AED 4.20 it costs AED 84,000. A forward contract fixes the exchange rate today for delivery later. Check the delivery date and whether the other party can deliver on time.

<details><summary>Could a useful hedge still cause a missed payment?</summary>
<p>Yes. Suppose a larger line covers exactly the AED 6.6 million peak above. A dealer asks for AED 20,000 of collateral at that hour. The bank now needs AED 6.62 million. A future benefit cannot cover today’s call.</p>
</details>

**Decision for the pilot.** Let the assistant flag missing repayment evidence for a credit officer. Test whether it saves review time without overlooking risky cases. Keep approval, exposure limits and funding confirmation with the authorised teams.

**Move on when** you can name one way a reliable borrower can still leave the bank short of money.

**Mental model.** Follow the loan through repayment risk, funding cost and the timing of cash. A hedge changes which risks the bank carries and when they can demand cash.
