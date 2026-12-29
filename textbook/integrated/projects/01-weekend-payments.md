At 09:01 on Saturday, the payout desk sees a second notice for AED 4 million. A supplier expects AED 5 million at 10:00. There is AED 3 million at the bank and an agreed facility of AED 4 million. Can the desk say yes?

The supplier needs spendable money. The bank earns a fee for making it available before a token issuer reopens. Operations currently totals the daily file. That misses both duplicate notices and the hour a balance goes negative. Treasury owns the line, Operations owns matching and Risk can stop new orders. Their first deliverable is a dated cash ladder with a separate check on the issuer. An accurate forecast cannot repair an incorrect ledger.

**First check.** Sketch two columns, what we hold and what we owe. If a customer deposits 100 in cash, both rise by 100. The bank owes the depositor that amount. Subtracting what it owes leaves the owners' stake unchanged. When two customers of the same bank pay each other, the bank can reassign that debt internally. Across banks a settlement asset usually has to move. A payment instruction, acceptance and final settlement can therefore have different times. The [Bank of England's account of lending and deposits](https://www.bankofengland.co.uk/quarterly-bulletin/2014/q1/money-creation-in-the-modern-economy) develops the balance-sheet mechanism.

A decision is defensible here if every event can be traced once, every payout fits the facility at its actual time under agreed scenarios, and the committee can see any deficiency in the issuer's backing. These are fictional conditions for a single day. No client money moves.

@@
A notification tells us about an event. Two copies need not mean two events. Look at [the input](resources/data/settlement.csv) before running anything. Both T17 rows describe the same token receipt, a claim convertible tomorrow in this exercise. They differ in arrival time. The settlement flag answers a different question from the identifier. An event can be real and still provide zero usable cash today.

We accept duplicate identifiers only when economic fields agree. A changed amount is ambiguous without an explicit correction rule. Stop and reconcile it. For a live feed we would also need an issuer namespace, currency, settlement date, version and evidence of finality. This one-day file uses zero-padded local times and whole dirhams. Sort by the time, keeping file order for ties. A real tie requires an agreed ordering rule or a conservative stress.

`rows` reads CSV fields as strings. We choose an integer amount so repeated additions do not accumulate decimal roundoff. A dictionary keeps the first accepted signature. Predict the number of economic events and the total token claim.

```python
from desk import rows, publish

events = rows("settlement.csv")

def reconcile(notices):
    seen, accepted = {}, []
    for row in sorted(notices, key=lambda x: x["time"]):
        key = row["event_id"]
        signature = row["event"], int(row["amount_aed"]), row["available_as_cash"]
        if signature[2] not in {"yes", "no"}:
            raise ValueError("Unknown settlement status")
        if key in seen:
            if seen[key] != signature:
                raise ValueError(f"Conflicting evidence for {key}")
            continue
        seen[key] = signature
        accepted.append(row)
    return accepted

accepted = reconcile(events)
tokens = sum(int(r["amount_aed"]) for r in accepted if r["event"] == "token_receipt")
print(len(events), "notices →", len(accepted), "events. Token claim in AED", tokens)
assert len(accepted) == 7 and tokens == 4_000_000
assert reconcile(events + events) == accepted
try:
    reconcile(events + [dict(events[1], amount_aed="5000000")])
except ValueError as error:
    print(error)
else:
    raise AssertionError("A disputed amount went through")
```

Eight messages became seven events. A second pass over the same file changes nothing. This property is called idempotence. The conflicting version test should stop at T17. If the policy were simply “keep the latest”, a repeated notification could silently revise the bank's obligation.

**Milestone test.** Explain why the token register rises by four million while cash does not move. Name the evidence you would request if the two notices differed.

@@
At 10:00 the desk pays five from an opening three, leaving −2 million before borrowing. At 11:00 three arrives. The running total is now +1. At 13:00 another 4.5 leaves, taking it to −3.5. Borrowing 3.5 at the right times would keep every value at least zero so far.

Call the signed change at event $i$ by the name $x_i$, including the opening balance as the first entry. Define $C_t=\sum_{i\le t}x_i$. A facility with limit $L$ that is instantly drawable and repayable can cover time $t$ exactly when $C_t+L\ge0$. Rearranging each inequality gives $L\ge -C_t$. The smallest nonnegative limit satisfying **all** of them is

$$L^*=\max(0,-\min_t C_t).$$

This derivation ignores fees, draw cutoffs and minimum cash balances. With a required buffer of 0.2 million throughout, replace zero in the constraint by 0.2. See the [Basel Committee's intraday monitoring tools](https://www.bis.org/publ/bcbs248.htm) for the wider supervisory context. Our single path is a teaching calculation.

Delay C01 until 17:00 while preserving every amount. Which of closing balance and maximum draw will change? Re-sort after shifting the time. Plot balances as steps because cash becomes available at an event. `where="post"` keeps the recorded level until the next event. Compare the lowest step with the dashed line.

```python
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

def ladder(records, late=False):
    path, balance = [], 0
    cash = [r for r in records if r["available_as_cash"] == "yes"]
    def clock(r):
        return "17:00" if late and r["event_id"] == "C01" else r["time"]
    for row in sorted(cash, key=clock):
        balance += int(row["amount_aed"])
        path.append((clock(row), balance))
    low_time, low = min(path, key=lambda pair: pair[1])
    return path, max(0, -low), low_time

fig, ax = plt.subplots(figsize=(8, 3.5))
results = {}
for name, late in [("On time", False), ("C01 delayed", True)]:
    path, draw, low_time = ladder(accepted, late)
    results[name] = draw
    print(name, path, "peak draw", draw, "at", low_time)
    dates = [datetime.strptime(t, "%H:%M") for t, _ in path]
    ax.step(dates, [cash/1e6 for _, cash in path], where="post", marker="o", label=name)
ax.axhline(-4, color="black", linestyle="--", label="Funding limit")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
ax.set(xlabel="Saturday, local time", ylabel="Cash before borrowing (AED m)")
ax.legend(ncols=3, fontsize=8)
plt.show()
base, stress = results.values()
assert (base, stress) == (3_500_000, 6_500_000)
assert ladder(accepted)[0][-1][1] == ladder(accepted, True)[0][-1][1] == -2_500_000
```

The close conceals the same 13:00 bottleneck on both paths. A late receipt adds exactly AED 3 million to the draw. It leaves a shortfall of 2.5 million against the existing line. A bank could fund the difference before accepting the instruction, limit the service or renegotiate timing where permitted. Delaying an already committed supplier payment changes the problem.

**Milestone test.** Recalculate the on-time spare room if a draw must be requested by noon. State which information the desk would have to forecast by then.

@@
Now look at a different institution in USD. The issuer burns six million tokens and promises their holders payment. When only five million has been sent, one million remains payable. Removing the tokens from circulation has changed the form of the debt. Counting circulation alone hides it.

For this fictional one-dollar promise, total claims equal native tokens at par plus unpaid redemptions. Coverage divides available reserves by that sum. This measures value at the supplied marks. Check custody, legal priority, currency, liquidation timing and withdrawal rights separately. Do not add an issuer's USD deficit to a bank's AED funding gap.

Sum the three change columns in [the issuer file](resources/data/issuer.csv). Then test the common proposal to pay off the remaining liability from reserves. `publish` writes a numerical record and your recommendation into the local portfolio. Rerunning replaces the computed record and leaves your milestone notes alone.

```python
issuer = rows("issuer.csv")
native, reserves, payable = [
    sum(int(row[field]) for row in issuer)
    for field in ("change_in_native_tokens", "change_in_reserve_usd",
                  "change_in_redemption_payable_usd")
]
claims = native + payable
gap = claims - reserves
print(f"Claims USD {claims:,} · reserves USD {reserves:,} · coverage {reserves/claims:.3%}")
assert gap == 125_000 == native - (reserves - payable)
assert reserves > native and reserves < claims
line = 4_000_000
publish(1, dict(base_aed=base, late_aed=stress, line_aed=line, issuer_gap_usd=gap),
        f"Hold the unconditional promise. Secure AED {stress-line:,} more for the delay "
        f"or reduce exposure. Require evidence for the USD {gap:,} backing gap separately.")
```

The apparent USD 875,000 surplus over native tokens turns into a USD 125,000 deficit. Settling a payable from reserves reduces both sides equally. The gap survives. You can now trace a promise from instruction to settlement, validate the input, and distinguish a cash shortfall from a loss. Project 2 asks how much capacity to reserve before knowing tomorrow's path.

**Independent handoff.** Write a four-line note to the treasurer with amount, time, responsible owner and condition for reopening. Double the sale loss and add a 200,000 AED buffer. Find both new requirements.

<details><summary>Hint</summary>Apply the buffer to every cash inequality. Treat the extra loss as a separate change to reserves.</details>
<details><summary>Worked decision</summary>The stress path requires AED 6.7 million by 13:00, an extra 2.7 million. Treasury must confirm drawability before acceptance. The issuer must restore USD 250,000 or establish an enforceable alternative. Operations must reconcile the two notices once. None of these calculations establishes the probability of delay.</details>

[Sources and validation limits](reference/README.md) · [Three spreadsheet reproductions](studies/08-investment-committee/68-evaluating-technology-investments.ipynb#sheets)
