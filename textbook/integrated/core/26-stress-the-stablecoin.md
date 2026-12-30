# Can a fully backed token miss Saturday’s payout?

The payout partner in PAY-024 has received Harbor, a fictional token targeting USD 1. It expects to return the tokens for dollars and buy dirhams. The issuer shows USD 100 million of assets against 100 million tokens. On Saturday the partner calls to say it cannot get cash. How could both statements be true?

Use the issuer’s fictional register, three network reports and settlement dates to build a weekend stress test. Read the tables in **millions**. The cash schedule uses integer amounts internally to keep the arithmetic exact.

## What does one Harbor represent?

Imagine you give an issuer ten dollars. It creates ten Harbor for you and holds the dollars in reserve. Creating tokens is **minting**. If you send four to the partner, you now have six and the partner has four. The issuer still has ten outstanding. No new dollars arrived.

An eligible partner can return four tokens to the issuer for dollars under the case terms. This is **redemption**. Here the issuer permanently removes or **burns** units as it pays. Outstanding supply then falls from ten to six. A sale to another holder changes ownership while leaving all ten outstanding.

A **stablecoin** aims to track a reference value. Harbor targets one dollar. The mechanism supporting that target matters more than the name.

| What the partner holds | What to investigate before counting it as cash |
|---|---|
| Reserve-backed Harbor | Who can redeem, which assets back it, where they are held and when cash can arrive |
| A token backed by other cryptoassets | Whether excess collateral can be sold fast enough when its price falls |
| A design relying on incentives to expand or shrink supply | Who still wants the balancing asset when confidence in both falls |
| A tokenised bank deposit | Which bank owes the deposit and how the receiving bank can settle it |
| A central bank digital currency, or CBDC | A digital liability of the central bank, with access and transfer rules specific to the design |

A buyer on an exchange may lack a direct right to redeem. Ask for the actual agreement, eligibility rules, creditor priority and evidence of asset segregation in insolvency. A reserve statement cannot answer all of those questions. The [FSB recommendations](https://www.fsb.org/2023/07/high-level-recommendations-for-the-regulation-supervision-and-oversight-of-global-stablecoin-arrangements-final-report/) offer review questions. A particular issuer’s obligations require separate legal review.

## Reconcile the extra eight million

Network A reports 60 million original Harbor and B reports 40 million. A bridge locks eight million on A and issues eight million receipts on C. Those receipts are claims through the bridge. Their holders cannot separately redeem a second batch of eight million with the issuer.

<pre>A   60 original = 52 freely held + 8 locked ──→ C   8 bridge receipts
B   40 original = 40 freely held
Issuer obligations      60 + 40 = 100
Freely held plus receipts     52 + 40 + 8 = 100</pre>

**Predict first.** If C reports nine while A still has eight locked, should the issuer report 101 outstanding? Find which reconciliation breaks.

```python
import pandas as pd

def reconcile(a, b, locked, wrapped, register):
    if not 0 <= locked <= a:
        raise ValueError("Recheck which tokens were locked")
    return {"screens": a + b + wrapped,
            "issuer_gap": a + b - register,
            "bridge_gap": wrapped - locked,
            "spendable_units": a - locked + b + wrapped}

cases = {"base": (60, 40, 8, 8, 100),
         "extra receipt": (60, 40, 8, 9, 100),
         "register lag": (60, 40, 8, 8, 99)}
audit = pd.DataFrame({name: reconcile(*values) for name, values in cases.items()}).T
print(audit)
```

<details><summary>Who needs to explain each gap?</summary>
<p>The extra receipt gives a bridge gap of one and an issuer gap of zero. Ask the bridge operator for matching locks and release records at the same cutoff. In the last row, the two original networks exceed the issuer register by one. Reconcile minting, burning and reporting times. A mismatch tells you where to investigate. It does not establish the cause.</p>
</details>

## Build a cash schedule that remembers yesterday

At Friday’s opening, USD 20 million is available immediately. The other 80 million is in short-term securities called bills. Sell 30 million face value on Friday at a 1% discount. The buyer pays 30 − 0.30 = 29.70 million **on Monday**. Remove the sold bills from the portfolio once, and keep the expected proceeds separate from spendable cash.

| Day | New requests | Cash arriving before payment |
|---|---:|---:|
| Friday | 15 | 0 |
| Saturday | 10 | 0 |
| Monday | 20 | 29.70 |

Friday closes with 20 − 15 = 5. On Saturday, ten is due and only five can be paid. The other five carries into Monday. Older claims have priority and partial payment is allowed. Monday must handle 5 + 20 = 25.

**Your build.** Repair the function that decides what can be paid each day. It should return the amount paid, unspent cash and the amount still owed, in that order. The supplied version quietly loses older claims. The loop passes each closing balance into the next day. Use `min` to apply a cash limit. Keep money in hundredths of a million here, so 100 means one million.

```python
def settle(cash, overdue, new):
    due = new  # Carry forward unpaid requests.
    paid = min(cash, due)
    return paid, cash - paid, due - paid

def replay(arrival="Monday", opening=2000):
    cash, waiting = opening, 0
    rows = []
    for day, new in [("Friday", 1500), ("Saturday", 1000), ("Monday", 2000)]:
        arrived = 2970 if day == arrival else 0
        cash += arrived
        paid, cash, waiting = settle(cash, waiting, new)
        rows.append(dict(day=day, new=new, arrived=arrived,
                         paid=paid, cash=cash, overdue=waiting))
    return pd.DataFrame(rows).set_index("day")

ladder = replay()
print("USD millions")
print(ladder / 100)
out_of_balance = ladder.new.cumsum() - ladder.paid.cumsum() - ladder.overdue
print("Unexplained requests by closing date", out_of_balance.to_dict())
```

Why use cumulative sums? A single Monday row may legitimately show more paid than requested that morning. From the start, every request must still be either paid or waiting. If Monday ends with 9.70 in cash and nothing waiting, five million has vanished from the obligations.

<details><summary>Repair the missing five million</summary>
<p>Use <code>due = overdue + new</code>. Each payment reduces cash and the amount due by the same amount. Monday then leaves 29.70 − 25 = 4.70. A zero difference in the cumulative check says you accounted for the requests. Look at Saturday’s overdue column separately to judge service.</p>
</details>

## Can changing the settlement date repair a loss?

Move the same sale proceeds to Saturday. Predict which problem disappears. Then delay the proceeds beyond Monday by using `arrival=None`. In that last case a receivable remains outstanding. Excluding it from available cash is appropriate. Treating it as worthless would be a different assumption.

```python
early = replay("Saturday")
late = replay(None)
for name, run in [("earlier", early), ("scheduled", ladder), ("delayed", late)]:
    print(name, "peak waiting", run.overdue.max() / 100,
          "Monday cash", run.iloc[-1].cash / 100)

remaining = 10_000 - int(ladder.paid.sum())
assets = (8000 - 3000) + int(ladder.iloc[-1].cash)
loss = remaining - assets
print("Scheduled close in millions", assets / 100, "against", remaining / 100)
checked = (out_of_balance.eq(0).all() and settle(6, 3, 5) == (6, 0, 2)
           and settle(9, 3, 5) == (8, 1, 0) and settle(0, 4, 0) == (0, 0, 4))
metrics = dict(ladder_checked=bool(checked),
               saturday_waiting_usd=int(ladder.loc["Saturday", "overdue"]) * 10_000,
               monday_paid_usd=int(ladder.loc["Monday", "paid"]) * 10_000,
               reserve_gap_usd=loss * 10_000, delayed_peak_usd=int(late.overdue.max()) * 10_000)
```

<details><summary>Would a weekend credit line fix both problems?</summary>
<p>With the repair, the peak waits are zero, five and 25 million. Faster settlement removes the wait. Under the scheduled sale, 45 million were paid and burned. That leaves 55 million in claims. The unsold bills at face value plus cash are 50 + 4.70 = 54.70 million. Selling at a discount cost 0.30 million. A loan adds both cash and a repayment obligation. Ask who absorbs the loss even if every payment arrives on time.</p>
</details>

**Decision note.** Give Treasury the earliest date the full queue clears, the maximum wait in dollars and the remaining reserve deficit. For PAY-024, identify whose weekend funds could cover the wait.

**Move on when** you can explain the extra eight million, reproduce Saturday’s shortage and separate an earlier payout from a stronger balance sheet.

**Mental model.** Count each obligation once. Match it to cash available by its deadline, then check whether the remaining assets still cover the remaining claims.
