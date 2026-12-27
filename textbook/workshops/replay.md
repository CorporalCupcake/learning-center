Diagnose a live scoring incident from a replay
# Why did yesterday’s model quote a different price today?

Yesterday’s quote changes overnight. Before training anything new, replay the old request with the old model. If the old quote returns, what changed on the way into today’s calculation?

Yesterday Oak’s log said 1,800 square feet and a $380,000 quote. Today the same model reports $216,723. The feed now says 167.23. An engineer suggests retraining immediately.

## Reconstruct the request

The stored rule adds $100 for each square foot to $200,000. Enter 167.23 and it gives $216,723 exactly. The new input, 167.23, is close to the number of square metres in 1,800 square feet. This explains the symptom and gives you a testable hypothesis.

| Replay | Input to the model | Expected result |
|---|---:|---:|
| Original record | 1,800 | $380,000 |
| New number, old interpretation | 167.23 | $216,723 |
| New number converted from m² | about 1,800.05 | about $380,005 |

One square foot covers 0.09290304 square metres. Divide 167.23 by that amount to count how many square feet fit. The remaining small difference reflects the input precision. Confirm the source unit with the producer. Never infer it only from the magnitude.

## What would you pause?

Route affected records for review. Preserve the raw event, unit, transformation version, model version and request time. Find the earliest affected record and identify decisions needing correction. Test a fix on both old and new formats.

A conversion changes the representation of area. Feeding the converted number to a rule that still expects square feet changes the home the rule thinks it is pricing. Repair the units and replay the original case before considering a new fit.

## Could a single threshold prevent this?

A colleague proposes rejecting every home below 200 square feet. Test that idea on a real small studio and on a 300-square-metre home. What check belongs at the boundary?

## Check your reasoning

The studio could be valid. The larger home could pass the threshold with the wrong unit. Require an explicit recognised unit, convert exactly once, check a known pair of equivalent records and reject ambiguous inputs into a review queue.
