# Would a bridge loan pay for its risk?

A supplier with an account at our bank needs working capital while waiting for its customers to pay. It asks our bank for a one-year facility of AED 150,000. It will draw AED 100,000 immediately and may use the remaining commitment later. It offers AED 7,500 upfront for the year with no further interest. Treasury still needs to cover the bank’s Saturday settlement obligations.

**Predict the direction of cash.** Suppose the supplier draws the first AED 100,000 and immediately sends it to another bank before the 13:00 peak. How does this affect our stressed borrowing requirement of AED 6.5 million? Assume the fee is paid separately after the peak.

## Separate two borrowers

In the settlement exercise the bank borrowed from a lender. Here the bank lends to a customer. Crediting the supplier’s account creates a loan asset and a deposit liability. When the supplier pays externally, its new deposit disappears and settlement cash leaves our bank. The loan asset remains outstanding. The same transaction that eases the supplier’s liquidity problem increases the bank’s funding requirement.

```python
drawn, limit = 100_000, 150_000
peak = 6_500_000
fee = 7_500
print("Saturday peak if drawn and transferred", peak + drawn)
print("Unused commitment", limit - drawn)
```

Agreeing a price also requires a view of repayment. A delayed invoice can create a temporary mismatch. A customer whose sales never cover expenses may be unable to repay even with more time. Examine the source and date of repayment before assigning probabilities.

## Price the loss within each scenario

Use two mutually exclusive economic scenarios. Conditional on normal conditions the supplier has a 2% probability of default over the year. In stress this rises to 8%. The supplier draws half its remaining commitment halfway through a stressed year. We assume any default and recovery occur at year end.

| Quantity | Meaning in the model |
|---|---|
| PD | Probability the supplier defaults within the year given the scenario |
| EAD | Principal exposed at default, including additional drawings |
| LGD | Fraction of that principal lost after recovery costs |

For a default in normal conditions, 60% of the principal is recovered. The loss is AED 40,000. Averaging across default and repayment gives AED 800 conditional on normal conditions. Multiply by the probability of normal conditions to get its contribution to the whole book’s expected loss from this loan.

```python
# Scenario probability, PD, fraction of unused commitment drawn, LGD
scenarios = {"normal": (0.8, 0.02, 0, 0.40), "stress": (0.2, 0.08, 0.5, 0.55)}

def exposures(terms):
    assert abs(sum(row[0] for row in terms.values()) - 1) < 1e-9
    rows = []
    for name, (weight, pd, usage, lgd) in terms.items():
        assert all(0 <= x <= 1 for x in (weight, pd, usage, lgd))
        additional = usage * (limit - drawn)
        ead = drawn + additional
        average_draw = drawn + additional / 2
        loss_if_default = ead * lgd
        rows.append((weight, pd, ead, lgd, average_draw, loss_if_default))
        print(name, "EAD", ead, "default loss", round(loss_if_default, 2),
              "weighted loss", round(weight * pd * loss_if_default, 2))
    return rows

rows = exposures(scenarios)
expected = sum(w * pd * loss for w, pd, ead, lgd, avg, loss in rows)
print("Expected loss at year end", round(expected, 2))
```

Stress contributes AED 1,100 of the AED 1,740 expected loss despite occurring only one year in five in this model. Try replacing the joint calculation with three separate weighted averages. In which direction should the error go when risky years also bring larger drawings and worse recoveries?

```python
def weighted(column):
    return sum(row[0] * row[column] for row in rows)

pooled = weighted(1) * weighted(2) * weighted(3)
print("Product of averages", round(pooled, 2), "understatement", round(expected - pooled, 2))
```

## Distinguish the fee from the loss limit

Treasury charges 4% on the average amount funded during the year. Credit allocates AED 12,000 of capital to this exposure and requires a 10% annual return **above** funding cost on that allocation. These are internal pricing assumptions. The allocation is a share of the bank’s loss-bearing resources. Charging for it does not place that much cash into the settlement account.

Operations incurs AED 600 today. Discount the year-end funding charge, expected loss and capital charge at 5% to compare with today’s fee. At that discount rate AED 1.05 in a year has a present value of one dirham. The simplified calculation omits taxes, early repayments and the cost of keeping unused commitments available.

```python
def quote(terms):
    outcomes = exposures(terms)
    loss = sum(w * pd * severity for w, pd, ead, lgd, avg, severity in outcomes)
    funding = 0.04 * sum(w * avg for w, pd, ead, lgd, avg, severity in outcomes)
    capital_charge = 12_000 * 0.10
    minimum_fee = 600 + (loss + funding + capital_charge) / 1.05
    remaining = 80_000 - max(row[-1] for row in outcomes)
    print("Funding", funding, "Fee floor", round(minimum_fee, 2),
          "Surplus", round(fee - minimum_fee, 2), "Capital remaining", round(remaining, 2))
    return minimum_fee, remaining

floor, remaining = quote(scenarios)
```

A separate concentration test starts with AED 80,000 of portfolio capital available before this loan’s loss and requires at least AED 10,000 to remain. Ignore fees, other earnings and other losses in this isolated test. A stressed default consumes AED 68,750, leaving AED 11,250. The portfolio narrowly passes. Deducting the expected loss again would count part of the same loss twice.

## Challenge the approval

Suppose the supplier can draw the full commitment halfway through a stressed year and recovery falls to 40%. Test the price and the capital floor separately. Then change recovery to 55% by editing the last number in the stress row. Would this change your decision? Would increasing the fee to AED 9,000 resolve both concerns?

```python
revised = dict(scenarios)
revised["stress"] = (0.2, 0.08, 1.0, 0.60)
new_floor, new_remaining = quote(revised)
print("Higher fee covers costs", 9_000 >= new_floor, "Capital passes", new_remaining >= 10_000)
```

<details><summary>Check the revised exposure</summary>

The stressed loss given default reaches AED 90,000. The higher fee clears the price test but capital falls to negative AED 10,000. To retain AED 10,000 under this test, loss cannot exceed AED 70,000. At 60% severity the bank could cap total exposure at AED 116,666 in whole dirhams, subject to repricing and a separate funding check. With 55% recovery, set LGD to 0.45. The full draw loses AED 67,500 in a default, leaving AED 12,500 of capital. The revised fee floor is AED 7,380.95.

</details>

```python
metrics = dict(peak_with_bridge_aed=peak + drawn, expected_loss_aed=round(expected, 2),
               minimum_fee_aed=round(floor, 2), stressed_capital_aed=round(remaining, 2),
               revised_capital_aed=round(new_remaining, 2))
```

**Move on when** you can trace a loan into settlement cash, explain the error from pooling risks and distinguish a profitable quote from a tolerable default. Defer accounting allowances and formal capital models.

**Decision note.** Approve, resize or decline the revised proposal. Give a binding number for both Credit and Treasury.
