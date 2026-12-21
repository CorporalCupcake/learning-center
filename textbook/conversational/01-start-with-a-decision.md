# Which listing would you check first?

It’s nine in the morning. You have time to check one listing before the first viewing.

Oak Street is asking $410,000. Three similar homes nearby sold for $340,000, $350,000 and $360,000. If you had to pick one number to describe those sales, the middle one seems fair. That puts Oak Street $60,000 above your guess.

Pine Street is asking $470,000. Similar homes there sold for $440,000, $450,000 and $460,000. That leaves a gap of $20,000.

Pine is more expensive. You open Oak first. What could explain that extra $60,000?

## What would you look for?

The photos show a finished attic. The listing says 1,500 square feet. Does that include the attic? If the agent left out 300 square feet, you’ve been comparing Oak with smaller homes.

You call the agent to check. Whatever the answer, you can already describe the job. Use the gap to choose where to spend a few minutes of human attention. The agent decides whether anything needs correcting.

Suppose the asking price had been $290,000. The gap would still be $60,000, this time below your guess. If you’re looking for mistakes in either direction, Oak still comes first. If the team only calls sellers who may be asking too much, Pine comes first.

That choice about which gaps count is the **decision rule**. You changed it without changing either price estimate.

## Why take the middle sale?

Replace the $360,000 sale with a $600,000 sale. Perhaps that property had a second building. The middle price stays at $350,000. Adding the three prices and dividing by three gives $430,000. Suddenly Oak looks a little cheap.

The middle of the ordered prices is the **median**. The sum divided by the count is the **mean**. We’ll use the median while one unusual sale can pull our guess around so much. We still need to check whether the homes really are comparable.

Keep this simple method around. When someone proposes a more elaborate way to estimate prices, run both on the same mornings. The method we’re trying to beat is our **baseline**.

## What can we know at nine?

Imagine opening Oak’s file a month later. You find a corrected floor area, a price cut and a signed contract for $395,000. Which numbers belong in a replay of that morning?

Keep the original 1,500 square feet and the $410,000 asking price. Put the eventual sale price in a separate column so you can check your guess later. That’s the **target**, the value you’re trying to predict. If Oak is withdrawn, leave that outcome unknown. Recording a zero would teach the system that someone got a free house.

Using the corrected area in the replay would give yesterday’s estimate a clue that today’s agent won’t have. That accidental advantage is called **leakage**.

## How much code does the rule need?

For now, give Python the asking price and the estimate you already worked out.

```python
def review_gap(asking, estimate):
    return abs(asking - estimate)

oak = review_gap(410000, 350000)
pine = review_gap(470000, 450000)
assert oak > pine
assert review_gap(290000, 350000) == oak
```

`abs` drops the minus sign. The second check records our decision to care equally about both directions. Try replacing `abs(asking - estimate)` with `max(asking - estimate, 0)`. The first check passes. The second fails. You’ve found the one example that distinguishes the two policies.

Now go back to the attic. If the agent confirms those extra 300 square feet, how much should we add to our estimate?
