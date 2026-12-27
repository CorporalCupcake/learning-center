# Which listing would you check first?

Choose one listing to check before a buyer arrives. The most expensive home might simply be the largest. What comparison would give you a reason to suspect a mistake?

It’s nine o’clock. In this practice example, the buyer will arrive before you can check both listings. For each one, you already have prices for three similar homes nearby that have sold. In the table, $340k means $340,000. Read across each row to see how far the seller’s request sits above the middle sale.

| Listing | Asking price | Comparable sales | Gap from the middle sale |
| --- | ---: | --- | ---: |
| Oak Street | $410,000 | $340k, $350k, $360k | $60,000 |
| Pine Street | $470,000 | $440k, $450k, $460k | $20,000 |

## What would you look for?

Line up Oak’s three sale prices from lowest to highest. The middle one is $350,000. Subtract it from the request to get $410,000 − $350,000 = $60,000. For Pine the calculation is $470,000 − $450,000 = $20,000. Call Oak first. A bigger gap gives us a reason to check, but the asking price itself may be right.

Oak’s photos show a finished attic. Did the agent omit 300 square feet from the listed 1,500?

If Oak asked $290,000, it would still be $60,000 away in the opposite direction. Check both directions and Oak wins. Check only overpriced homes and Pine wins. That choice is your **decision rule**. The agent still has to verify the record.

## Why take the middle sale?

Replace Oak’s $360,000 sale with $600,000. The middle price stays $350,000. That’s the **median**. Add all three and divide by three. The **mean** jumps from $350,000 to ($340,000 + $350,000 + $600,000) ÷ 3 = $430,000. Oak now looks $20,000 cheaper than the average. Only one comparison changed.

Why not always take the middle? If that $600,000 sale reflects a real change in local prices, ignoring the change could leave us behind the market. Check the sale dates and home features. Here we’ll use the median as a **baseline**, a simple estimate against which to test a new method.

## What can we know at nine?

Replay the morning with the original listing. Using a later correction would give the model information unavailable at nine. That’s **leakage**.

If you want to predict what Oak will sell for, save the eventual sale price separately. If you want to find a listing mistake, save the reviewer’s verdict instead. The answer you want to predict is the **target**. A withdrawn home can have a verified listing mistake and no known sale price.

## What exactly do we have evidence for?

The six nearby sales tell us how Oak and Pine compare with a few neighbours. They tell us nothing yet about how often a large gap signals a mistake. For that, keep the gap measured at nine and the result of an independent check for each listing.

Suppose you call only Oak. If you find a mistake, can you report that half the listings were wrong? You know one was wrong. Pine remains unchecked, so the true count could be one or two. Mark that unanswered question explicitly. It will matter every time we calculate a rate.

Keep the two questions separate. We can rank the listings using facts available at nine. To find out whether the call was worthwhile, we need later evidence about the listing. A reason to investigate is different from proof of an error.

## Where do data science and statistics fit?

You began with a decision, worked out what to measure and chose a comparison. You also found a hole in the evidence. Fill that hole by checking some smaller gaps too. Then see whether the rule still helps on new listings.

That whole process is **data science**. **Statistics** gives you ways to describe what you saw and judge how much it tells you about listings you haven’t checked. We’ll start by making sure we haven’t accidentally counted the same sale twice.
