Rates of change, gradients and the chain rule
# Where did the slope of minus 50 come from?

Use thousands of dollars. The sales are 300 and 400. Guessing 300 for both leaves misses of 0 and −100. The loss we chose is half the mean squared miss, so we divide by two for the mean and by two again. That gives (0² + 100²) ÷ 4 = 2,500. How quickly would that change if we nudged the guess up by one, or $1,000?

## Nudge the guess

At 301, the misses are +1 and −99. Squaring them gives 1 and 9,801. The loss is (1 + 9,801) ÷ 4 = 2,450.5. A one-unit step saved 49.5. At 300.1 the loss is 2,495.005. Divide the saving of 4.995 by the smaller step of 0.1 and you get 49.95 per unit.

As the step shrinks, the rate of change approaches −50. The minus sign records that loss falls as our guess rises. That limiting slope is the **derivative**.

## Why did averaging the misses give this slope?

Focus on the second sale. The miss starts at −100. Nudge the guess up by a small amount h, so the miss becomes −100 + h. Multiply that new miss by itself. You get 10,000 − 200h + h². The original 10,000 cancels when you ask how much the square changed.

Divide the change by h. That gives −200 + h, which approaches −200 as the nudge shrinks. Only a quarter of the squared miss enters the loss, so its slope contributes −200 ÷ 4 = −50. The first sale starts with zero miss. Its square changes by h² and its rate h approaches zero.

The same multiplication works for any miss m. The square changes by 2mh + h², so its rate approaches 2m. Dividing by four leaves half of each signed miss. Adding those two halves gives their average.

## Why does a weight change twice as much?

For the larger house the prediction is `b + 2w`. Start at b = 300 and w = 0. Increasing b by a little moves that prediction by the same amount. Increasing w by a little moves it twice as far. Its contribution to loss is the squared miss divided by four. At a miss of −100 the slope with respect to the prediction is 2 × (−100) ÷ 4 = −50. Multiply by the prediction’s change per unit of w to get −50 × 2 = −100. This multiplication along a sequence of changes is the **chain rule**.

The small house already has zero miss. Its first-order contribution is zero. The two slopes together are (−50, −100). A **partial derivative** varies one knob while the other stays fixed.

The finite step measures the average change over a short interval. As the interval shrinks, the ratio approaches the slope at the starting guess. The slope of −50 concerns the loss. It is not a dollar discount to put on either home.

## Change the units

Measure the larger home as 2,000 square feet instead of two thousand-square-foot units. With w still zero, what happens to the weight slope?

## Check your reasoning

The multiplier becomes 2,000, so the slope becomes −100,000. The starting predictions stay the same. The numerical step size that worked in one coordinate system can be wildly wrong in the other.
