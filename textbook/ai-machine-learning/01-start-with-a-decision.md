# Which listing would you check first?

It’s nine o’clock. You have ten minutes before a buyer arrives and can call just one listing agent. Which home might have a mistake in its description?

| Listing | Asking price | Comparable sales | Gap from the middle sale |
| --- | ---: | --- | ---: |
| Oak Street | $410,000 | $340k, $350k, $360k | $60,000 |
| Pine Street | $470,000 | $440k, $450k, $460k | $20,000 |

## What would you look for?

Line up Oak’s three sale prices. The middle one is $350,000. Subtract it from the asking price to get $60,000. The same calculation gives $20,000 for Pine. Call Oak first. A bigger gap gives us a reason to check, but the asking price itself may be right.

Oak’s photos show a finished attic. Did the agent omit 300 square feet from the listed 1,500?

If Oak asked $290,000, it would still be $60,000 away in the opposite direction. Check both directions and Oak wins. Check only overpriced homes and Pine wins. That choice is your **decision rule**. The agent still has to verify the record.

## Why take the middle sale?

Replace Oak’s $360,000 sale with $600,000. The middle price stays $350,000. That’s the **median**. Add all three and divide by three. The **mean** jumps to $430,000.

Check the homes are comparable. Use the median as a **baseline**, the simple estimate any new method must beat.

## What can we know at nine?

Replay the morning with the original listing. Using a later correction would give the model information unavailable at nine. That’s **leakage**.

Keep the eventual $395,000 sale separately as the **target** to predict. A withdrawn home’s sale price remains unknown.

## How much code does the rule need?

Read the first two lines as “take the asking price and estimate, subtract them, then ignore the sign”. The lines starting with `assert` check two results we already worked out. You can follow the calculation now and learn the Python syntax in the next few lessons.

```python
def review_gap(asking, estimate):
    return abs(asking - estimate)

oak = review_gap(410000, 350000)
pine = review_gap(470000, 450000)
assert oak > pine
assert review_gap(290000, 350000) == oak
```

The second check tests both directions. For overpriced homes only, replace the return value with `max(asking - estimate, 0)`. The first check still passes. The second fails.
