# Can the bank pay on Saturday?

**20 minutes · Build a cash ladder and set a release condition.**

A supplier expects AED 5 million at 10:00. Operations sees AED 3 million in cash, a committed borrowing line of AED 4 million and two messages reporting the same AED 4 million token receipt. The token can be redeemed tomorrow. Can Treasury promise just the first payment? What about the whole day?

## 1. Separate a claim from spendable cash

An account balance records what a bank owes its customer. When the bank grants a loan and credits that customer’s account, its loan asset and deposit liability both rise. No external cash arrives. When the customer pays another bank, the paying bank may need to transfer funds through a settlement system. **Settlement** is the discharge of the payment obligation. A notice alone does not prove it happened.

Our bank can draw on the line immediately and repay when funds arrive. Borrowing increases both cash and debt. It can solve a timing problem even though it adds no equity. Assume no fees, minimum buffer or other source of cash for this first calculation.

At 10:00, spendable cash falls from 3 to −2 million before borrowing. Draw 2 million and the supplier can be paid. Two million of the line remains. The duplicate notice contributes zero today.

## 2. Reconstruct the day

Read the signed cash movements. Positive numbers add cash and negative numbers use it. The ID identifies the event. Its two arrival times only tell us when the messages arrived.

```python
from pilot import case

events = case("settlement.csv")
for row in events:
    print(row["time"], row["event_id"], row["event"],
          row["amount_aed"], row["available_as_cash"])
```

Before trusting the total, check whether repeated messages agree. Keep one version of an identical event. A conflicting amount needs an investigation. The bank would also need to establish which system issued the identifier.

```python
def reconcile(rows):
    unique = {}
    for row in rows:
        key = row["event_id"]
        facts = (row["event"], int(row["amount_aed"]), row["available_as_cash"])
        if key in unique and unique[key] != facts:
            raise ValueError(f"Conflicting versions of {key}")
        unique[key] = facts
    return unique

facts = reconcile(events)
assert len(events) - len(facts) == 1
try:
    reconcile(events + [dict(events[1], amount_aed="4500000")])
except ValueError as error:
    print(error)
else:
    raise AssertionError("Conflicting receipt slipped through")
```

Treasury needs the **largest draw at any instant**. Add settled amounts in time order. A running balance of −3.5 million means we need 3.5 million of borrowed cash at that moment to stay at zero. Repayments can free capacity later. Summing all the negative balances would count the same borrowed money repeatedly.

```python
def ladder(receipt_time):
    times = {row["event_id"]: row["time"] for row in events}
    times["C01"] = receipt_time
    balance = peak = 0
    print("Time   Event   Net cash before funding    Draw needed (AED m)")
    for key in sorted(facts, key=times.get):
        event, amount, settled = facts[key]
        if settled != "yes":
            continue
        balance += amount
        draw = max(0, -balance)
        peak = max(peak, draw)
        print(f"{times[key]}  {key:<6} {balance/1e6:>19.1f} {draw/1e6:>19.1f}")
    return peak, balance

base, closing = ladder("11:00")
```

## 3. Break the promise

Move the AED 3 million inflow to 17:00. Predict the draw at 13:00. Will the closing balance reveal the problem?

```python
late, late_closing = ladder("17:00")
line = 4_000_000
assert closing == late_closing and base == 3_500_000 and late == 6_500_000
print("Extra committed capacity needed under stress, AED", max(0, late - line))
```

**What changed?** The 13:00 payout now follows the morning shortage before any incoming cash settles. The draw reaches 6.5 million. The line falls short by 2.5 million even though both paths close at −2.5 million before financing. A model trained only on closing balances could miss the whole problem.

**Try it.** Suppose Treasury also needs AED 500,000 untouched at every instant. Work out the stressed line and the shortfall before opening the answer.

<details><summary>Check the buffer</summary><p>Shift each minimum cash requirement up by half a million. Treasury now needs a line of 7 million, leaving a 3 million gap. A later receipt cannot fix a missed earlier deadline.</p></details>

## 4. Give Operations an instruction

Name the time that binds, the evidence needed to count an inflow and who must intervene. A defensible pilot reconciles messages and forecasts a shortage. Operations confirms finality, Treasury confirms access to funding and a human retains release authority. Stop if the evidence conflicts.

```python
from pilot import record

record(1, dict(base_draw_aed=base, delayed_draw_aed=late,
               committed_line_aed=line, stress_gap_aed=max(0, late-line)), note="")
```

**Only if needed** · [How deposits and loans fit together](library/studies/01-weekend-payments/01-cash-ladder-reconciliation.ipynb#B001) · [Token redemption](library/studies/01-weekend-payments/04-token-redemption-and-payout-timing.ipynb) · [Full issuer and cash reconciliation](library/projects/01-weekend-payments.ipynb)
