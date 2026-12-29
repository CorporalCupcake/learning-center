# Can the bank pay on Saturday?

At 08:00 our bank has AED 3 million in its settlement account. A supplier at another bank expects AED 5 million by 10:00. Two notices each report a token receipt of AED 4 million. The token issuer offers redemption tomorrow. Treasury can borrow up to AED 4 million immediately under a committed line.

**Predict before opening the file.** How much must the bank borrow to meet this first deadline? Would a large profitable loan book change your answer? Keep your estimate for comparison with the largest draw of the day.

## Follow the money through both banks

Look at the same AED 5 million from two seats. As the customer, you can ask the bank to pay it. As the bank, you owe it to the customer. When the supplier uses another bank, changing the number on your customer’s screen settles only your side of the bookkeeping. The other bank also needs to receive something it accepts as final payment.

In this case it accepts the money in the settlement account. A loan due next year may be valuable, but the supplier is waiting **today**. A second notice about the same token adds no new claim. Even the first claim needs time to turn into cash. That leaves 3 available against 5 due, so the shortfall is 5 − 3 = 2 million.

A bank’s **assets** include its settlement cash and the amounts borrowers owe it. **Liabilities** include customer deposits repayable on demand and money borrowed from other institutions. **Equity** is the residual claim after subtracting liabilities from assets. It absorbs losses. A deposit is simultaneously an asset of the customer and a liability of the bank.

Start with an illustrative balance sheet in millions of dirhams. The customer already has enough on deposit to pay. Trace each entry from the paying bank’s perspective. We use a single settlement account, immediate final transfers and no transaction fees.

Read one row at a time, in millions. The bank starts with 3 in cash and 17 owed by borrowers. Together those are worth 20 in this example. It owes depositors 18, leaving 2 for the owners. Borrowing 2 raises the total to 22 and the amount owed to 20. The difference is still 2.

| Step | What the bank has | What it owes | What remains |
|---|---|---|---|
| Customer pays externally | 0 cash + 17 loans | 13 deposits + 2 borrowed | 17 − 15 = 2 |
| Then 3 of loans lose all value | 0 cash + 14 loans | 13 deposits + 2 borrowed | 14 − 15 = −1 |

Follow `snapshot` from left to right. The first two inputs belong to the bank. The last two are obligations. The code adds the first pair and subtracts both obligations.

```python
def snapshot(cash, loans, deposits, debt):
    equity = cash + loans - deposits - debt
    print("Cash", cash, "Loans", loans, "Deposits", deposits, "Debt", debt, "Equity", equity)

snapshot(3, 17, 18, 0)  # Opening
snapshot(5, 17, 18, 2)  # Borrow 2
snapshot(0, 17, 13, 2)  # Pay the supplier
snapshot(0, 14, 13, 2)  # Separate stress test, write off 3 of loans
```

The receiving bank gains five million in settlement cash and credits the supplier’s deposit by five million. If both parties banked here, the bank could instead move five million between two deposit accounts. Total deposits would stay unchanged and no interbank transfer would be needed.

After the external payment our bank has positive equity of two million and zero cash. **Liquidity** asks whether resources can reach the right account by the deadline. **Solvency** asks whether assets cover obligations at their economic values. The hypothetical loan loss makes equity negative while leaving the cash balance untouched. Drawing another million would add cash and an equal debt. Calculate the resulting equity to see why borrowing alone cannot repair this loss.

## Reconcile the evidence

**Settlement** discharges a payment obligation. In this exercise a cash row records the scheduled instant of final settlement. A noncash row records a notification. When replaying the plan in production, Operations would need confirmation of actual finality from the settlement system before releasing a dependent payment.

```python
from pilot import case

events = case("settlement.csv")
for row in events:
    print(row["time"], row["event_id"], row["event"],
          row["amount_aed"], row["available_as_cash"])
```

Treat each identifier as unique within this one source and day. Repeated notices may have different arrival times. Two different settlement times for the same cash movement would change the funding calculation and require investigation. Keep the first matching record and stop on conflicting evidence.

```python
def reconcile(rows):
    unique = {}
    for row in rows:
        key = row["event_id"]
        cash = row["available_as_cash"]
        if cash not in ("yes", "no"):
            raise ValueError(f"Unknown settlement status for {key}")
        when = row["time"] if cash == "yes" else None
        facts = (when, row["event"], int(row["amount_aed"]))
        if key in unique and unique[key] != facts:
            raise ValueError(f"Conflicting versions of {key}")
        unique[key] = facts
    return unique

facts = reconcile(events)
print("Repeated notices", len(events) - len(facts))
try:
    reconcile(events + [dict(events[1], amount_aed="4500000")])
except ValueError as error:
    print(error)
else:
    raise AssertionError("Conflicting receipt slipped through")
```

There is one T17 claim. Even counting it once as cash would overstate today’s resources by four million. Keep it on a separate claims register for verification, valuation and redemption.

<details><summary>What if the four million tokens vanish from the register?</summary>
<p>Assume the issuer accepts T17 for redemption on Saturday, cancels the tokens and owes us the cash on Sunday. The claim has changed form. We have one amount receivable from the issuer, worth AED 4 million at face value. We have zero additional cash on Saturday and only count Sunday’s deposit when confirmed. A final transfer of tokens on a shared ledger and a final credit to the supplier’s account are two different events.</p>
<p>Even if the issuer holds assets worth the full amount, those assets might mature on Monday. Ask who owes the money, who can redeem it, which bank pays and when. If a reply goes missing, look up T17 and reconcile the issuer’s record with the cash statement before considering another request. A second request could create a second payment.</p>
</details>

## Find the binding hour

Pretend the loan facility is switched off. Starting from 3, pay 5 and you are at −2. Receive 3 and you are at +1. Pay 4.5 and you are at −3.5. Negative entries here are a planning device showing what Treasury must supply before the transfer. They do not grant permission to overdraw the account.

A **cash ladder** accumulates signed cash flows in time order. At any instant the outstanding draw needed is the excess of the minimum cash buffer over the unfunded balance, floored at zero. Assume borrowing and repayment are immediate and the facility can be reused. For equal timestamps, pay out first until Operations confirms the sequence.

When `balance` is −3.5 million and you want a `buffer` of +0.5 million, the distance is 0.5 − (−3.5) = 4 million. With +1 already available the distance would be negative, so borrow zero. That explains the two choices in `max(0, buffer - balance)`.

```python
def ladder(receipt_time="11:00", buffer=0):
    flows = []
    for key, (when, event, amount) in facts.items():
        if when is not None:
            flows.append((receipt_time if key == "C01" else when, amount, key))
    balance = peak = 0
    print("Time   ID   Unfunded AED   Outstanding AED")
    for when, amount, key in sorted(flows):
        balance += amount
        draw = max(0, buffer - balance)
        peak = max(peak, draw)
        print(f"{when} {key:4} {balance:12,} {draw:17,}")
    return peak, balance

base, closing = ladder()
```

At 10:00 the bank draws two million. At 11:00 it can repay that draw and retain one million. At 13:00 it must draw another 3.5 million. The committed limit constrains the largest outstanding amount. Adding up successive draws would ignore capacity released through repayment.

## Break the plan

Delay C01 until 17:00. Predict both the peak and the closing balance before running the cell.

```python
late, late_closing = ladder("17:00")
line = 4_000_000
assert closing == late_closing == -2_500_000
print("Extra capacity required in AED", max(0, late - line))
```

The first draw is still outstanding at 13:00. Adding 4.5 million takes the peak to 6.5 million, leaving a gap of 2.5 million. Identical closing balances hide the missed payment. Even after the late receipt, Treasury needs a plan for the outstanding overnight borrowing.

## Test a revised promise

Operations now expects C01 at exactly 13:00 and wants AED 500,000 left untouched. The cell compares this with settlement one minute earlier. Predict the difference. Then change the minimum to AED 750,000 and determine whether earlier settlement alone still keeps the bank inside the four-million line.

```python
arrival, minimum = "13:00", 500_000
required, _ = ladder(arrival, minimum)
earlier, _ = ladder("12:59", minimum)
print("Capacity difference in AED", required - earlier)
```

<details><summary>Check the timestamp test</summary>

With the payout first, the peak including the buffer is AED 7 million. Settling one minute earlier reduces it to AED 4 million. Both paths include exactly the same cash flows. With AED 750,000 reserved, even earlier settlement requires AED 4.25 million. The timing improvement still saves three million.

</details>

```python
metrics = dict(base_draw_aed=base, delayed_draw_aed=late,
               committed_line_aed=line, stress_gap_aed=max(0, late - line),
               buffered_draw_aed=required)
```

<details><summary>The bank has 17 million of loans. Why can it still miss a payment of 5 million?</summary>
<p>The loans belong on the balance sheet. To include them in the morning cash plan, identify a sale, repayment or borrowing against them that actually settles before the cutoff. Without that step only 3 million is ready.</p>
</details>

**Move on when** you can reconstruct the 13:00 shortfall and explain why a lender can restore liquidity while equity stays negative. Defer token valuation and multi-currency settlement.

**Decision note.** Give Operations a release condition for the second payout. Name the evidence, required capacity and who stops the payment if either is missing.

**Mental model.** Trace who owes whom, then follow usable cash in time order. Borrowing changes the cash available and the debt owed by the same amount.
