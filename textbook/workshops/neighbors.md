Nearest neighbours, model capacity and validation
# When would you trust a single nearby sale?

Once you choose a way to measure distance, you still have to decide how many sales should influence the price. In order from closest to farthest, three comparable homes sold for $300k, $360k and $390k. The closest sold in a hurry. Using only that sale gives $300k. Averaging all three gives $350k.

## What are we fitting?

Store the homes and prices. At prediction time, sort by a distance chosen before looking at the new price. Average the first k prices. This is **k-nearest neighbours regression**. Training can be cheap because much of the work happens when a new query arrives.

At k = 1 an unusual sale has enormous influence. At k equal to the whole town, every buyer gets the same estimate. Choose the distance and k on held-out historical sales.

## Does the same choice work for another home?

Use the three prices above for A. For B, measure the distances again from B. The nearest sale is now a different home.

| Later sale | Actual ($k) | One neighbour | Three neighbours |
|---|---:|---:|---:|
| A | 355 | 300 | 350 |
| B | 410 | 405 | 370 |

One neighbour misses by 55 and 5. Three miss by 5 and 40. The mean absolute misses are 30 and 22.5. Three wins here, although it hurts B.

## Add a hundred irrelevant details

Suppose each unrelated feature adds one unit of squared distance to both candidates on average. Why might closeness become less informative? What would you test?

## Check your reasoning

Squared distances of 1 and 4 become roughly 101 and 104. Their relative difference shrinks and random variation can reverse the order. Compare a small justified feature set against the larger one using the same validation homes. Keep a final set untouched until you choose.
