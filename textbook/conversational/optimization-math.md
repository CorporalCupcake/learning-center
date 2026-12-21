# How far should we move the guess?

Hide the sizes of the two houses that sold for $300,000 and $400,000. You have to quote one price for both. Start at $300,000. You’re exactly right once and off by $100,000 once.

Try $325,000. You’ve picked up a $25,000 error on the first home to shave $25,000 off the second. Was the trade worth it?

## Why does the first step help?

Work in thousands. At 300 the squared misses add to 10,000. At 325 they add to 625 + 5,625 = 6,250. At 350 they add to 5,000. Go another 25 and they rise to 6,250 again. You’ve walked past the bottom.

Call the guess `p`. Average the two squared misses and divide by two again to make the next calculation simpler.

`L(p) = [(p − 300)² + (p − 400)²] / 4`

Multiplying every score by the same positive number preserves their order. It does change how steep the curve is, so it affects the size of a step.

## How do we know which way to go?

At 300 the first house pulls neither way. The second pulls up by 100. Average those pulls and you get 50 upward. At 325 the first pulls down by 25 and the second pulls up by 75. Now the average pull is only 25 upward.

The slope of the loss gives the same information with the opposite sign. Each squared term contributes twice its difference when you differentiate it.

`L′(p) = [2(p − 300) + 2(p − 400)] / 4 = p − 350`

Subtract a fraction of that slope from the current guess. Repeating this is **gradient descent**. The multiplier is the **learning rate**.

| Multiplier | Start | First step | Second step |
| ---: | ---: | ---: | ---: |
| 0.5 | 300 | 325 | 337.5 |
| 1 | 300 | 350 | 350 |
| 1.5 | 300 | 375 | 337.5 |
| 2 | 300 | 400 | 300 |

Crossing 350 can be fine. With 1.5 you’re closer after every step. With 2 you keep trading one perfect guess for the other.

## Why did 1 work so well?

Raise the guess by one and the slope rises by exactly one. That rate of change of the slope is **curvature**. Divide the current slope by the curvature and subtract the result. Here that takes you straight to 350. This is **Newton’s method**. On a more complicated curve the curvature itself can change along the way.

## What happens when size comes back?

Write the estimate as `b + w × x`, measuring size in thousands of square feet. Start with `b = 300` and `w = 0`. Adding one to `b` raises both guesses by one. Adding one to `w` raises the smaller guess by one and the larger by two.

That second change has twice the leverage on the house we missed. At our starting point the two slopes are −50 and −100. Together they form the **gradient**. The extra factor of two comes from following the effect of the weight through the prediction to the loss. That’s the **chain rule**.

If you picked only the smaller home for the first update, you’d see zero error and stand still. Using a few random examples at a time saves work, at the cost of a noisier direction. You’ll see that trade again when we train on photos.
