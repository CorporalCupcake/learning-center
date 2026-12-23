# How far should we move the guess?

Give one estimate for homes that sold for $300,000 and $400,000. Work in thousands and start at 300.

## Why does the first step help?

The sum of squared errors falls from 10,000 at 300 to 6,250 at 325 and 5,000 at 350. At 375 it rises to 6,250. Use this scaled loss for the calculation:

`L(p) = [(p − 300)² + (p − 400)²] / 4`

Positive scaling keeps the best guess in the same place and changes the steepness.

## How do we know which way to go?

Differentiate each squared error to get `L′(p) = p − 350`. At 300 the slope is −50, so a small increase lowers the loss. **Gradient descent** subtracts the slope times a **learning rate** on each step.

| Learning rate | Start | First step | Second step |
| ---: | ---: | ---: | ---: |
| 0.5 | 300 | 325 | 337.5 |
| 1 | 300 | 350 | 350 |
| 1.5 | 300 | 375 | 337.5 |
| 2 | 300 | 400 | 300 |

At 1.5 the guesses cross 350 and get closer. At 2 they keep bouncing between 300 and 400.

## Why did 1 work so well?

The slope increases by one per unit of `p`, so the **curvature** is one. **Newton’s method** subtracts slope divided by curvature and lands at 350 in one step for this quadratic. Curvature can change along a more complicated loss.

## What happens when size comes back?

Use `b + w × x` with `x` in thousands of square feet, `b = 300` and `w = 0`. The two loss slopes are −50 for `b` and −100 for `w`. Together they form the **gradient**. The larger home has `x = 2`, so a unit change in `w` changes its prediction by two. Following that effect through to the loss is the **chain rule**.

Using only the smaller home would give a zero update at this starting point. Using small random batches saves work per step and gives a noisier gradient.
