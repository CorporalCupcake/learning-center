# The supplier calls twice. Would you send the money again?

At 14:00 the payout service stops replying. Two notifications mention PAY-024. The supplier says AED 100,000 is missing. Harbor trades at USD 0.97, below the pilot’s illustrative floor of 0.99. Your CTO asks whether to retry immediately and whether this route deserves funding.

There are two decisions. You can pause **new** quotes while investigating an **existing** obligation. Pausing intake neither cancels PAY-024 nor authorises a replacement payment. This is an offline incident rehearsal. No code sends funds.

## What can the team prove at 14:00?

Assume the team confirmed the single final token transfer from Workshop 25. A partner acknowledgement says the payout instruction was received. The beneficiary bank may have posted the credit and lost the reply, or the payment may still be waiting for review. Both stories fit the same timeout.

| Evidence | What it establishes | What it leaves open |
|---|---|---|
| Original instruction | The importer authorised AED 100,000 for supplier S7 | Whether anyone acted on it |
| Network transfer T9, event 3 | The partner received Harbor | Whether P24 reached the receiving bank |
| Payout acknowledgement P24 | The partner received the request | Whether AED became spendable |
| Beneficiary statement | What that bank actually posted | Whether a posted credit is on hold |

In this exercise, start one incident under the original reference. Stop automated retries, preserve the timeline, request the receiving bank’s independent record and give the supplier a next update time. At 14:10, compare records before deciding what to say.

## Build a reconciliation check

A notification can arrive twice. A second **credit** is a different problem. Compare the examples before writing code. The receiving bank assigns one stable entry ID to each posting in this simulated feed.

```python
instruction = dict(payout="P24", beneficiary="S7", currency="AED", amount=100_000)
credit = dict(instruction, entry="C91", usable=True)
replay = [credit, credit.copy()]
double = [credit, dict(credit, entry="C92")]
print("Two notifications", replay)
print("Two bank credits", double)
```

**Your build.** The starter marks any reply as paid. Filter the statement to the requested payout. If no entries match, return `"open"`. Group identical messages under the same entry ID. If one ID carries conflicting data or several different entries appear for this payout, return `"investigate"`. For a single consistent entry, verify the amount, currency and beneficiary. If the details agree but funds are unavailable, return `"held"`. Only a usable match earns `"paid"`.

This simplified feed contains complete records and no reversals or split credits. A production reconciliation would handle those explicitly. Every result here is a label for an operator.

```python
def reconcile(order, statement):
    return "paid" if statement else "open"  # Check the independent evidence.

tests = [
    ("timeout", [], "open"),
    ("another invoice", [dict(credit, payout="P25")], "open"),
    ("same notification twice", replay, "paid"),
    ("same ID with new details", [credit, dict(credit, amount=1)], "investigate"),
    ("two credits", double, "investigate"),
    ("held", [dict(credit, usable=False)], "held"),
    ("partial", [dict(credit, amount=90_000)], "investigate"),
    ("another supplier", [dict(credit, beneficiary="S8")], "investigate"),
    ("wrong currency", [dict(credit, currency="SAR")], "investigate"),
    ("correct credit", [credit], "paid"),
]
errors = []
for name, rows, expected in tests:
    answer = reconcile(instruction, rows)
    if answer != expected:
        errors.append(name)
    print(name, "→", answer)
print("Revisit", errors)
```

<details><summary>Why can keeping just the last copy lose evidence?</summary>
<pre>def reconcile(order, statement):
    entries = {}
    for row in statement:
        if row["payout"] != order["payout"]:
            continue
        key = row["entry"]
        if key in entries and entries[key] != row:
            return "investigate"
        entries[key] = row
    if not entries:
        return "open"
    if len(entries) != 1:
        return "investigate"
    row = next(iter(entries.values()))
    if any(row[k] != v for k, v in order.items()):
        return "investigate"
    return "paid" if row["usable"] is True else "held"</pre>
<p>If the later message changes the amount, keeping only the last value hides the disagreement. Try reversing the pair. Your conclusion should be the same. Repeating the same request without causing another payment is called idempotency. A local deduplication check cannot guarantee that behaviour at the partner. Test its own handling of the original reference.</p>
</details>

**At 14:10**, the bank sends the two identical copies in `replay`. If your checks pass, there is one usable credit. Confirm the original with the supplier and keep the outage investigation open. With no reliable record, escalate. The pilot rule says a new payment would require evidence that the original cannot still settle and a separately authorised recovery decision.

## Design a stop rule for the next invoice

The weekend partner has AED 180,000 free **after** its existing commitments and protected buffer. Two new invoices arrive for 100,000 each. If both see the old balance, each appears affordable. Treat checking and reserving as one operation. This sequential simulation shows the intended behaviour. A real service would need to enforce it across simultaneous requests.

```python
from decimal import Decimal as D

def intake(free, orders, market, exit_open, incident):
    results = []
    for ref, amount in orders:
        if incident or not exit_open or market < D("0.99"):
            action = "pause"
        elif amount > free:
            action = "decline"
        else:
            free -= amount
            action = "reserve"
        results.append((ref, action, free))
    return results

next_orders = [("P25", 100_000), ("P26", 100_000)]
for price, available, unresolved in [("0.97", False, True), ("1.00", True, True),
                                      ("1.00", True, False)]:
    print(price, available, unresolved,
          intake(180_000, next_orders, D(price), available, unresolved))
```

**Challenge the rule.** Test exactly 0.99 with exactly 100,000 available. Then close the exit while leaving the price untouched. Which input changes the decision? Write down what evidence Treasury, Operations and Risk should require before marking an incident resolved. A better displayed price cannot establish that a blocked payout service recovered.

## Is the normal saving large enough?

Workshop 27 saved SAR 15 on the normal route. For this separate annual estimate assume the bank keeps the saving. Out of 100 payments, four need manual work costing SAR 50 each. That uses 200 ÷ 100 = SAR 2 per payment. Compliance costs another SAR 3 per payment. The **contribution** left towards fixed expenses is 15 − 2 − 3 = SAR 10. Use this repair estimate in place of the individual incident charge from Workshop 27.

Integration and support cost SAR 120,000 annually. Funding SAR 2 million on standby at a net annual cost of 4% adds 80,000. At ten riyals per payment, covering 200,000 needs 20,000 payments. That threshold is **break-even**. A faster transfer can still lose money at your expected volume.

```python
from math import ceil

def economics(volume, customer_share, repair_rate):
    fixed = 120_000 + 2_000_000 * D("0.04")
    contribution = D("15") - customer_share - D("3") - repair_rate * 50
    threshold = ceil(fixed / contribution) if contribution > 0 else None
    return threshold, volume * contribution - fixed

for share, rate in [(0, "0.04"), (5, "0.04"), (5, "0.16")]:
    print("Customer saving", share, "repair rate", rate,
          "break-even and annual result", economics(25_000, share, D(rate)))
```

<details><summary>Would higher volume always fix a loss?</summary>
<p>At 25,000 payments the first scenario earns SAR 50,000. Sharing five with customers leaves the bank five per payment. It now needs 40,000 and loses 75,000 at the expected volume. If 16% require repair, 15 − 5 − 3 − 8 = −1. Every extra payment adds a riyal of loss. The model also omits possible partner losses and assumes standby funding stays fixed as volume changes.</p>
</details>

## Present a decision the CTO can challenge

The code below reads selected outputs from your earlier notebooks. Missing work remains visible. A passed exercise shows that your code handled the supplied tests. It gives no permission to use real funds.

```python
from pilot import result

evidence = [(25, "receipt_checked", "unique_events"),
            (26, "ladder_checked", "saturday_waiting_usd"),
            (27, "depth_checked", "batch_proceeds_usd")]
ready = 0
for number, check, field in evidence:
    saved = result(number).get("metrics", {})
    if saved.get(check) and field in saved:
        print("Workshop", number, field, saved[field])
        ready += 1
    else:
        print("Workshop", number, "· finish the evidence check before citing this result")

break_even, margin = economics(25_000, 0, D("0.04"))
metrics = dict(reconciliation_checked=not errors, cases_passed=len(tests) - len(errors),
               prior_checks=ready, break_even_payments=break_even,
               annual_result_sar=int(margin), supplier_status=reconcile(instruction, replay))
```

Give a 90-second recommendation to Payments, Treasury and Risk. Compare the current route, Harbor and a hypothetical tokenised deposit. Leave unmeasured costs and timing unknown. Ask who issues, holds, converts and pays out the asset. A bank arranging transfers has different responsibilities and exposures from one issuing Harbor or guaranteeing the supplier’s proceeds.

For a Saudi-to-UAE proposal, ask local specialists to verify each entity’s permitted activities, customer and counterparty checks, information sharing, privacy, liquidity and capital treatment for the actual design. Keep personal information out of this exercise. The [CPMI cross-border review](https://www.bis.org/cpmi/publ/d220.htm) is useful background for questions about the full arrangement. This fictional pilot assumes no regulatory approval.

<details><summary>Compare your pitch after you give it</summary>
<p>“Keep the existing route for customers. Fund one offline test with the partner. Normal delivery saves 28 minutes, but a held and repaired payout takes 312 minutes. Replay a lost reply, a blocked exit and simultaneous requests against a limited balance. Require zero duplicate credits, no overcommitment and an owner for every unresolved payment. Measure time to usable AED and the unresolved count against the existing route. Reconsider only after the economics, legal scope and recovery process have been independently checked.”</p>
</details>

**Decision note.** Record your recommendation, one measured advantage, one reason to stop, a named owner and the smallest experiment that would change your decision. Your report will appear in `portfolio/workshops/09-blockchain-stablecoins.md`.

**Move on when** you can defend the original payout decision separately from the decision to take new orders, and explain which assumption could reverse the business case.

**Mental model.** Reconcile what already happened before making another promise. Test the complete service under failure and price the resources needed to keep that promise.
