# Which listing would you check first?

You have time for one call. Which listing looks more unusual for its area?

| Listing | Asking price | Comparable sales | Gap from the middle sale |
| --- | ---: | --- | ---: |
| Oak Street | $410,000 | $340k, $350k, $360k | $60,000 |
| Pine Street | $470,000 | $440k, $450k, $460k | $20,000 |

## What would you look for?

Call Oak first. Its photos show a finished attic, but the listing says 1,500 square feet. Did the agent leave out 300 square feet? The score tells you where to look. The agent decides whether the record needs correcting.

The **decision rule** determines which gaps count. If Oak asked $290,000, its $60,000 shortfall would still win under a rule that checks both directions. Under an overpriced-only rule, Pine would win.

## Why take the middle sale?

Replace Oak’s $360,000 comparable with a $600,000 outlier. The **median**, the middle of the ordered prices, stays $350,000. The **mean**, the sum divided by the count, rises to $430,000. Use the median when a single unusual sale would distort the mean, and check that the homes are actually comparable. Keep this method as a **baseline** to beat on the same listings.

## What can we know at nine?

When replaying that morning, use the original size and asking price. Save Oak’s eventual $395,000 sale price separately as the **target**, the value you’re trying to predict. Leave a withdrawn listing’s sale price unknown. Using the later area correction as an input would cause **leakage** because the agent couldn’t know it at nine.

## How much code does the rule need?

```python
def review_gap(asking, estimate):
    return abs(asking - estimate)

oak = review_gap(410000, 350000)
pine = review_gap(470000, 450000)
assert oak > pine
assert review_gap(290000, 350000) == oak
```

The second check captures the choice to flag both directions. Replace `abs(asking - estimate)` with `max(asking - estimate, 0)` to flag overpriced homes only. The first check still passes and the second fails.
