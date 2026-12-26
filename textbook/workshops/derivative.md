Rates of change, gradients and the chain rule
# Where did the slope of minus 50 come from?

Our two sales are 300 and 400 in thousands. Guess 300 for both. Our loss is (0² + 100²) ÷ 4 = 2,500. A step of one now means raising both quotes by $1,000. To find the slope right here, compare progressively smaller steps.

## Nudge the guess

At 301 the loss is (1 + 9,801) ÷ 4 = 2,450.5. A one-unit step saved 49.5. At 300.1 the loss is 2,495.005. Divide the saving of 4.995 by the smaller step of 0.1 and you get 49.95 per unit.

As the step shrinks, the rate of change approaches −50. The minus sign records that loss falls as our guess rises. That limiting slope is the **derivative**.

## Why does a weight change twice as much?

For the larger house the prediction is `b + 2w`. Start at b = 300 and w = 0. Increasing b by a little moves that prediction by the same amount. Increasing w by a little moves it twice as far. Its contribution to loss is the squared miss divided by four. At a miss of −100 the slope with respect to the prediction is 2 × (−100) ÷ 4 = −50. Multiply by the prediction’s change per unit of w to get −50 × 2 = −100. This multiplication along a sequence of changes is the **chain rule**.

The small house already has zero miss. Its first-order contribution is zero. The two slopes together are (−50, −100). A **partial derivative** varies one knob while the other stays fixed.

## Change the units

Measure the larger home as 2,000 square feet instead of two thousand-square-foot units. With w still zero, what happens to the weight slope?

## Check your reasoning

The multiplier becomes 2,000, so the slope becomes −100,000. The starting predictions stay the same. The numerical step size that worked in one coordinate system can be wildly wrong in the other.
