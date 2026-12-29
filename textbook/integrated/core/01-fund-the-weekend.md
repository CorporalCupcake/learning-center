# Can the bank pay on Saturday?

At 08:00 our bank has AED 3 million in its settlement account. A supplier at another bank expects AED 5 million by 10:00. Two notices each report a token receipt of AED 4 million. The token issuer offers redemption tomorrow. Treasury can borrow up to AED 4 million immediately under a committed line.

**Predict before opening the file.** How much must the bank borrow to meet this first deadline? Would a large profitable loan book change your answer? Keep your estimate for comparison with the largest draw of the day.

## Follow the money through both banks

A bank’s **assets** include its settlement cash and the amounts borrowers owe it. **Liabilities** include customer deposits repayable on demand and money borrowed from other institutions. **Equity** is the residual claim after subtracting liabilities from assets. It absorbs losses. A deposit is simultaneously an asset of the customer and a liability of the bank.

Start with an illustrative balance sheet in millions of dirhams. The customer already has enough on deposit to pay. Trace each entry from the paying bank’s perspective. We use a single settlement account, immediate final transfers and no transaction fees.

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

## Find the binding hour

A **cash ladder** accumulates signed cash flows in time order. At any instant the outstanding draw needed is the excess of the minimum cash buffer over the unfunded balance, floored at zero. Assume borrowing and repayment are immediate and the facility can be reused. For equal timestamps, pay out first until Operations confirms the sequence.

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

**Move on when** you can reconstruct the 13:00 shortfall and explain why a lender can restore liquidity while equity stays negative. Defer token valuation and multi-currency settlement.

**Decision note.** Give Operations a release condition for the second payout. Name the evidence, required capacity and who stops the payment if either is missing.
