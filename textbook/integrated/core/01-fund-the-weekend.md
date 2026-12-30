# Can the bank pay on Saturday?

A customer has AED 5 million on deposit and wants to pay a supplier at another bank by 10:00. Our fictional bank has AED 3 million ready to transfer. The app shows the customer has enough money. Why does Treasury still need to find AED 2 million?

## Read the same deposit from both sides

The customer owns a claim on the bank. The bank owes the customer that money. Meanwhile, borrowers owe the bank AED 17 million, much of it due next year. A loan can be valuable and still be useless for a payment due in ten minutes.

Here is a simplified **balance sheet**, a snapshot in millions of AED. Read the opening row first. Cash and loans are **assets**, what the bank holds or is owed. Deposits and borrowing are **liabilities**, what it owes others. What remains for the owners is **equity**.

| Step | Assets | Liabilities | Equity |
|---|---|---|---:|
| Opening | 3 cash + 17 loans | 18 deposits | 20 − 18 = 2 |
| Borrow 2 | 5 cash + 17 loans | 18 deposits + 2 borrowed | 22 − 20 = 2 |
| Pay the supplier | 0 cash + 17 loans | 13 deposits + 2 borrowed | 17 − 15 = 2 |

Borrowing adds equal amounts of cash and debt. The transfer then reduces cash and the amount owed to the customer by five million each. The receiving bank gains settlement funds and credits its supplier’s account.

<details><summary>What changes if the supplier banks with us?</summary>
<p>We reduce one customer’s deposit by five million and increase the other’s by five million. Total deposits stay the same. In this simple case no cash has to cross between banks.</p>
</details>

The final row has positive equity and zero cash. **Liquidity** asks whether the bank can pay on time. **Solvency** asks whether its assets are worth enough to cover its obligations.

<details><summary>What if three million of loans become worthless?</summary>
<p>Assets fall to 14 while liabilities remain 15. Equity becomes −1. Borrowing another million raises both sides equally, leaving equity at −1. A lender can provide cash today while the loss remains.</p>
</details>

## Which event actually counts?

Before the first payment, the system receives two messages about a token worth AED 4 million at face value. Both carry reference T17. The issuer can redeem it tomorrow. How much more can we transfer this morning?

**Zero.** Matching the messages to the issuer’s record reveals one claim reported twice. This is **reconciliation**. Even one valid claim still needs converting to cash. **Settlement** is when the payment obligation is discharged. Here the supplier’s bank requires a final transfer of funds it accepts.

An assistant should distinguish an instruction, an acknowledgement and final settlement. If a response goes missing, Operations checks the original reference against the settlement record before retrying. A blind retry could pay twice.

## Find the hour that determines the funding need

Treasury arranges cash for the bank. Here a lender promises up to AED 4 million on demand, a **committed line**. Each amount borrowed is a **draw**. Assume the bank can repay and reuse the line immediately.

An incoming AED 3 million payment called C01 may settle at 11:00 or 17:00. Follow the borrowing needed after each event, in millions of AED. We first assume no extra cash cushion.

| Event | C01 at 11:00 | C01 at 17:00 |
|---|---:|---:|
| 10:00 · Pay 5 using 3 cash | 2 | 2 |
| 11:00 · Early receipt repays 2 and leaves 1 cash | 0 | 2 |
| 13:00 · Pay 4.5 | **3.5** | **6.5** |
| 15:00 · Receive 2 | 1.5 | 4.5 |
| 16:00 · Pay 1 | 2.5 | 5.5 |
| 17:00 · Late receipt arrives | 2.5 | 2.5 |

The two days close identically. At 13:00 the late case still needs the first 2 plus another 4.5. That leaves 6.5 − 4 = **2.5 million** beyond the limit. The table shows the funding required, even where the bank cannot yet obtain it.

<details><summary>What if Treasury wants another AED 500,000 untouched?</summary>
<p>This cash buffer raises the two peaks to 4 million and 7 million. If C01 and the payout share a timestamp, assume the payout comes first until Operations confirms the order.</p>
</details>

## What would you ask the AI team to prove?

A forecast can warn Treasury to arrange funding. Replay the busiest hours using only information available before each decision. Compare the largest uncovered payment, missed deadlines and borrowing cost with the current process. Keep release authority with Operations. If confirmed funds fall short, escalate before the cutoff.

**Move on when** you can explain how a perfect closing-balance forecast could still leave a supplier unpaid.

**Mental model.** Follow who owes whom, then count what can actually settle in the right account, currency and hour. The largest gap determines the capacity Treasury needs.
