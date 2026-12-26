# What are 300 extra square feet worth?

To use area in an estimate we need to know how much the estimate should change when area changes. We can start with two sales and see what we have to assume to get an answer.

You called Oak first. The agent checks the measurements and confirms that 300 square feet were missing from the listing. The asking price is $410,000. Set aside the eventual sale price. Could the missing 300 square feet explain the full $60,000 gap?

## Compare two sales available that morning

Find two similar homes that already sold. One buyer paid $300,000 for 1,000 square feet and another paid $400,000 for 2,000. If each extra foot adds the same amount, the listed 1,500 square feet puts Oak halfway between them at $350,000.

## Where did the $30,000 come from?

The price difference is $100,000 across 1,000 extra square feet. That’s $100 per square foot, the line’s **slope**. Multiply the 300 extra square feet by $100. Add $30,000. Oak’s estimate rises to $380,000. Its $30,000 gap still beats Pine’s $20,000.

`estimate = $300,000 + $100 × (square feet − 1,000)`

Count in hundreds of square feet and the slope becomes $10,000 per hundred. Predictions stay the same. Applying the line to a 6,000-square-foot mansion stretches beyond our evidence. That’s **extrapolation**.

## What if a third house spoils the line?

A third home sells for $380,000 at 1,500 square feet. It beat our estimate by $30,000. That signed difference is a **residual**. Raise every estimate $10,000. Which line wins?

| Residuals in thousands | Original | Shifted |
| --- | ---: | ---: |
| Small, middle, large | 0, +30, 0 | −10, +20, −10 |
| Sum of absolute errors | 30 | 40 |
| Sum of squared errors | 900 | 600 |

Adding absolute misses favours the original. Squaring makes the big miss matter more, so the shifted line wins. The score we minimise is the **loss**. Fitting slope and height to minimise squared misses is **least-squares linear regression**.

## What else might explain the middle sale?

Like Oak, the third home is near the station. Suppose that adds $30,000. Write Oak as `[1800, 1]`. Use 1 for nearby and 0 otherwise.

`$200,000 + 1,800 × $100 + 1 × $30,000 = $410,000`

Where did $200,000 come from? At 1,000 square feet the area term supplies $100,000 of the $300,000 sale. The remaining $200,000 sets the height of the line. It is the **intercept**. We needn’t assume a zero-size home could sell for that amount. Oak’s ordered inputs form a **feature vector**. Multiplying matching entries by weights and adding gives a **dot product**. Stack homes into a **matrix** to repeat the calculation.

Oak’s estimate now matches its asking price exactly. Pine still has a $20,000 gap, so Pine would get the next call if Oak’s corrected area were already known. At nine we still had only 1,500 square feet to work with. But one new kitchen could also explain that sale. Check more homes.

## Could we ask a question instead?

| Square feet | Near station? | Sale price ($k) |
| ---: | :--- | ---: |
| 1,200 | No | 280 |
| 1,400 | Yes | 320 |
| 1,600 | No | 400 |
| 1,800 | Yes | 400 |

Start a new sample for this comparison. Try two ways to group these sales. Predict each group’s average, in thousands.

- Split at 1,500 square feet. Predictions are 300 and 400. Two misses of 20 give squared errors totalling 800.
- Split by station access. Predictions are 360 nearby and 340 elsewhere. Two misses each of 40 and 60 total 10,400 after squaring.

Choose size, then use the station to separate 280 from 320 among smaller homes. Both larger homes already sell for 400. These branching questions form a **regression tree**. Each final group is a **leaf**. Any cutoff between 1,400 and 1,600 works here. A tiny size change near it can flip a prediction.

## What if one sale changes the first question?

Average three trees predicting $300k, $350k and $400k. You get $350k. A **random forest** varies the trees by resampling homes with replacement and considering random subsets of inputs at each split. Averaging softens unstable splits but can’t fix shared measurement errors.

Or start all four at 350. The misses are −70, −30, +50 and +50. Group by size and the average corrections are −50 and +50. Apply a tenth to get 345 and 355. Fit the next tree to the remaining misses. That’s **gradient boosting** with a learning rate of 0.1.

A deep tree can memorise these sales. Compare all four methods on later homes.
