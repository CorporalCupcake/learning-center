# What are 300 extra square feet worth?

Two nearby sales anchor the estimate. A 1,000-square-foot home sold for $300,000 and a 2,000-square-foot home for $400,000. A straight line between them prices Oak’s listed 1,500 square feet at $350,000.

## Where did the $30,000 come from?

The **slope** is $100,000 ÷ 1,000 = $100 per extra square foot. The agent confirms 300 extra square feet, so add $30,000. Oak’s new estimate is $380,000 and its gap falls to $30,000, still above Pine’s $20,000.

`estimate = $300,000 + $100 × (square feet − 1,000)`

Measuring in hundreds of square feet changes the slope to $10,000 per hundred, with the same predictions. The line assumes a constant price increase across sizes. Using that rule for a 6,000-square-foot mansion would be **extrapolation** beyond the sizes we’ve seen.

## What if a third house spoils the line?

A 1,500-square-foot home sells for $380,000. Its **residual**, actual minus predicted, is +$30,000. Try moving the whole line up $10,000.

| Residuals in thousands | Original | Shifted |
| --- | ---: | ---: |
| Small, middle, large | 0, +30, 0 | −10, +20, −10 |
| Sum of absolute errors | 30 | 40 |
| Sum of squared errors | 900 | 600 |

The **loss** is what you minimize. Absolute error favors the original line. Squaring penalizes a single large miss more heavily and favors the shifted line. **Least-squares linear regression** fits the slope and height to minimize the sum of squared errors.

## What else might explain the middle sale?

The middle home is near the station. Give Oak the **feature vector** `[1800, 1]`, where 1 means near the station and 0 means farther away. Stack one row per home to make a feature **matrix**.

`estimate = $200,000 + 1,800 × $100 + 1 × $30,000 = $410,000`

The **intercept** is $200,000, the model’s starting value when both features are zero. The remaining multiply-and-add is a **dot product**. This station premium would close Oak’s gap and put Pine first. Check more sales before trusting it. A new kitchen could explain the same $30,000 on that one sale.

## Could we ask a question instead?

| Square feet | Near station? | Sale price ($k) |
| ---: | :--- | ---: |
| 1,200 | No | 280 |
| 1,400 | Yes | 320 |
| 1,600 | No | 400 |
| 1,800 | Yes | 400 |

A **regression tree** tries yes-or-no splits. Each final group, or **leaf**, predicts its average price when the loss is squared error.

- **At most 1,500 square feet?** Predict 300 below or at the cutoff and 400 above it. Squared error is 800 from two misses of 20.
- **Near the station?** Predict 360 nearby and 340 farther away. Squared error is 10,400 from two misses of 40 and two of 60.

Split by size first. Then ask about the station in the smaller group, where it separates 280 from 320. Both larger homes already sell for 400. Any cutoff strictly between 1,400 and 1,600 fits these data equally well, so a prediction near the cutoff can jump over a tiny size difference.

## What if one sale changes the first question?

A **random forest** fits trees to samples drawn with replacement and considers a random subset of features at each split. If three trees predict $300k, $350k and $400k, their average is $350k. Averaging can soften unstable splits. A shared error in floor area can still affect every tree.

**Gradient boosting** builds trees in sequence. For squared error, each new tree fits the residuals. Start the four homes at 350. Their residuals are −70, −30, +50 and +50. A size split gives corrections of −50 and +50. At a learning rate of 0.1, apply only a tenth, giving predictions of 345 and 355. The next tree fits what remains.

A deep tree can memorize these sales. Compare the line, tree, forest and boosted model on later homes they haven’t seen.
