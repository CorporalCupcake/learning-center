# Can the bank pay on Saturday?

At 08:00 our bank has AED 3 million in its settlement account. A supplier at another bank expects AED 5 million by 10:00. Two notices each report a token receipt of AED 4 million. The token issuer offers redemption tomorrow. Treasury, the team responsible for keeping cash available, has a lender’s promise to provide up to AED 4 million immediately. That promise is a **committed line**. Each amount borrowed against it is a **draw**.

**Pause at 10:00.** How much must the bank borrow to meet this first deadline? Would a large profitable loan book change your answer? Keep your estimate for comparison with the largest draw of the day.

## Follow the money through both banks

Look at the same AED 5 million from two seats. As the customer, you can ask the bank to pay it. As the bank, you owe it to the customer. When the supplier uses another bank, changing the number on your customer’s screen settles only your side of the bookkeeping. The other bank also needs to receive something it accepts as final payment.

In this case it accepts the money in the settlement account. A loan due next year may be valuable, but the supplier is waiting **today**. A second notice about the same token adds no new claim. Even the first claim needs time to turn into cash. That leaves 3 available against 5 due, so the shortfall is 5 − 3 = 2 million.

A bank’s **assets** include its settlement cash and the amounts borrowers owe it. **Liabilities** include customer deposits repayable on demand and money borrowed from other institutions. **Equity** is the residual claim after subtracting liabilities from assets. It absorbs losses. A deposit is simultaneously an asset of the customer and a liability of the bank.

Start with a simplified balance sheet in millions of dirhams. We set the token claim aside to isolate the cash, loans and deposits. The customer already has enough on deposit to pay. Trace each entry from the paying bank’s perspective. We use a single settlement account, immediate final transfers and no transaction fees.

Read one row at a time, in millions. The bank starts with 3 in cash and 17 owed by borrowers. Together those are worth 20 in this example. It owes depositors 18, leaving 2 for the owners. Borrowing 2 raises the total to 22 and the amount owed to 20. The difference is still 2.

| Step | What the bank has | What it owes | What remains |
|---|---|---|---|
| At opening | 3 cash + 17 loans | 18 deposits | 20 − 18 = 2 |
| Borrow 2 | 5 cash + 17 loans | 18 deposits + 2 borrowed | 22 − 20 = 2 |
| Customer pays externally | 0 cash + 17 loans | 13 deposits + 2 borrowed | 17 − 15 = 2 |
| Then 3 of loans lose all value | 0 cash + 14 loans | 13 deposits + 2 borrowed | 14 − 15 = −1 |

Look at the payment row. The customer uses 5 of its deposit, so the bank owes depositors 5 less. It also sends 5 to the other bank. Assets and liabilities shrink together, leaving the owners’ share unchanged.

The receiving bank gains five million in settlement cash and credits the supplier’s deposit by five million. If both parties banked here, the bank could instead move five million between two deposit accounts. Total deposits would stay unchanged and no interbank transfer would be needed.

After the external payment our bank has positive equity of two million and zero cash. **Liquidity** asks whether resources can reach the right account by the deadline. **Solvency** asks whether assets cover obligations at their economic values. The hypothetical loan loss makes equity negative while leaving the cash balance untouched. Drawing another million would add cash and an equal debt. Assets would rise from 14 to 15 and obligations from 15 to 16. Equity would still be 15 − 16 = −1 million. The write-off is a separate illustration. Return to the original cash plan for the rest of Saturday.

## Reconcile the evidence

At 09:00 and again at 09:01 the bank receives a notice. Would you count eight million, four million or zero towards the supplier payment?

| Time | Reference | What the bank sees | Usable cash, AED millions |
|---|---|---|---:|
| 08:00 | OPEN | Opening balance | 3 |
| 09:00 | T17 | Token claim for 4 million | 3 |
| 09:01 | T17 | Second notice of that claim | 3 |
| 10:00 | P01 | Supplier needs 5 million | 3 before borrowing |

Match the references first. T17 appears twice with the same amount and terms. If the second notice said 4.5 million, Operations would have to resolve the conflict with the issuer before relying on either amount.

Next ask when payment becomes final. **Settlement** discharges a payment obligation. Here the supplier’s bank accepts a final transfer of cash. Operations needs confirmation from the settlement system before releasing a payment that depends on an incoming transfer.

There is one T17 claim. Even counting it once as cash would overstate today’s resources by four million. Keep it on a separate claims register for verification, valuation and redemption.

<details><summary>What if the four million tokens vanish from the register?</summary>
<p>Assume the issuer accepts T17 for redemption on Saturday, cancels the tokens and owes us the cash on Sunday. The claim has changed form. We have one amount receivable from the issuer, worth AED 4 million at face value. We have zero additional cash on Saturday and only count Sunday’s deposit when confirmed. A final transfer of tokens on a shared ledger and a final credit to the supplier’s account are two different events.</p>
<p>Even if the issuer holds assets worth the full amount, those assets might mature on Monday. Ask who owes the money, who can redeem it, which bank pays and when. If a reply goes missing, look up T17 and reconcile the issuer’s record with the cash statement before considering another request. A second request could create a second payment.</p>
</details>

## Find the binding hour

Pretend the loan facility is switched off. Starting from 3, pay 5 and you are at −2. Receive 3 and you are at +1. Pay 4.5 and you are at −3.5. Negative entries here are a planning device showing what Treasury must supply before the transfer. They do not grant permission to overdraw the account.

A **cash ladder** is a running balance. Work in time order, adding money received and subtracting money paid out. A **cash buffer** is the amount the bank wants left after each payment. Borrow just enough to reach it. Assume borrowing and repayment are immediate and the facility can be reused. For equal timestamps, pay out first until Operations confirms the sequence.

When the unfunded balance is −3.5 million and the bank wants to keep +0.5 million available, the distance between them is 0.5 − (−3.5) = 4 million. When the balance is already +1, the target is covered and no borrowing is needed.

Here is the whole day with **zero buffer**. Read down the third column as if the bank had no credit line. The last column shows how much borrowing would bring each negative balance back to zero. Amounts are in millions of AED.

| Time | Cash movement | Balance before financing | Borrowing outstanding |
|---|---|---:|---:|
| 08:00 | Opening cash | 3 | 0 |
| 10:00 | Supplier payment | 3 − 5 = −2 | 2 |
| 11:00 | Receipt C01 | −2 + 3 = 1 | 0 |
| 13:00 | Second payout | 1 − 4.5 = −3.5 | **3.5** |
| 15:00 | Receipt C02 | −3.5 + 2 = −1.5 | 1.5 |
| 16:00 | Final payout | −1.5 − 1 = −2.5 | 2.5 |

At 10:00 the bank draws two million. At 11:00 it can repay that draw and retain one million. At 13:00 it must draw another 3.5 million. The committed limit constrains the largest outstanding amount. Adding up successive draws would ignore capacity released through repayment.

## What if the receipt arrives at 17:00?

Only the time of C01 changes. The bank still owes the first 2 million at 13:00. The second payout needs another 4.5 million. That takes the peak to 2 + 4.5 = **6.5 million**, leaving 6.5 − 4 = **2.5 million** beyond the committed line.

| Time | Borrowing if C01 arrives at 11:00 | Borrowing if C01 arrives at 17:00 |
|---|---:|---:|
| 10:00 | 2 | 2 |
| 11:00 | 0 | 2 |
| 13:00 | 3.5 | **6.5** |
| 15:00 | 1.5 | 4.5 |
| 16:00 | 2.5 | 5.5 |
| 17:00 | 2.5 | 2.5 |

Both paths finish with 2.5 million still borrowed. If Treasury looked only at the closing balance, both would appear to fit inside the four-million limit. The late path breaks the limit four hours earlier. Treasury also needs a plan for the overnight borrowing.

## Can one minute change the decision?

Operations wants to keep AED 500,000 untouched. The incoming 3 million is now due at exactly 13:00. Would the four-million line work if the money arrived one minute earlier?

<details><summary>Compare the two payment sequences</summary>
<p>At 13:00, assume the outgoing payment goes first. The bank needs 6.5 million for payments plus 0.5 million for the buffer, a total of 7 million. The receipt can reduce the borrowing only after it arrives.</p>
<p>At 12:59, a confirmed receipt reduces the peak by 3 million. The bank needs 3.5 + 0.5 = 4 million, exactly the limit. Raise the buffer to 0.75 million and even this earlier receipt leaves the bank needing 4.25 million.</p>
</details>

<details><summary>The bank has 17 million of loans. Why can it still miss a payment of 5 million?</summary>
<p>The loans belong on the balance sheet. To include them in the morning cash plan, identify a sale, repayment or borrowing against them that actually settles before the cutoff. Without that step only 3 million is ready.</p>
</details>

**What Treasury tells Operations.** With the AED 500,000 buffer, release the second payout only after C01 is final or Treasury has confirmed a total of AED 7 million in usable capacity. If neither condition holds, Operations pauses release and escalates before the deadline.

**Move on when** you can explain why the same closing balance hides two different funding needs, and why borrowing cannot repair a loss of equity.

**Mental model.** Trace who owes whom, then follow usable cash in time order. Borrowing changes the cash available and the debt owed by the same amount.
