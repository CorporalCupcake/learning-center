# How far should we move the guess?

Comparing a few neighbour counts was manageable. Choosing a rate for area gives us infinitely many possible guesses. Can the error at today’s guess point us towards a better one?

Return to the homes that sold for $300,000 and $400,000. For now, ignore area and give both the same estimate. Work in thousands of dollars and start at 300.

## Why does the first step help?

For this calculation use **guess minus sale**. The earlier pricing lesson used sale minus guess for its residual. Switching the order reverses the signs and leaves each square unchanged. Here a negative miss tells us the guess is too low.

At 300 the misses are 0 and −100. Their squares total 10,000. At 325 the misses are +25 and −75. Squaring and adding gives 625 + 5,625 = 6,250. At 350 the total falls to 5,000 and at 375 it returns to 6,250.

Call the guess p and its cost L(p). Average the two squared misses, then halve that average to simplify the slope. This divides every cost by four. Their order stays the same, so the cheapest guess stays the same.

`L(p) = [(p − 300)² + (p − 400)²] / 4`

Read L(p) as “the cost of guessing p”. The square on each bracket means multiply that miss by itself. The final division applies to their sum. At 325 the cost is 6,250 ÷ 4 = 1,562.5. This number scores the two mistakes together. It isn’t a price for either home.

## How do we know which way to go?

At 300 you’re 50 below the midpoint. Move halfway towards it to 325, then halfway again to 337.5. Why halfway? Try other fractions.

| Fraction of the gap | Start | First step | Second step |
| ---: | ---: | ---: | ---: |
| 0.5 | 300 | 325 | 337.5 |
| 1 | 300 | 350 | 350 |
| 1.5 | 300 | 375 | 337.5 |
| 2 | 300 | 400 | 300 |

Compare two guesses equally far from 300. At 299 the loss is 2,550.5. At 301 it is 2,450.5. The change in loss is −100. The change in the guess is 301 − 299 = 2. Dividing gives a slope of −50 per unit. For this quadratic, a curve made from squared terms, the centred comparison gives the exact slope at the middle.

## Why does the slope point to the midpoint?

Take a guess of 325 again. The two signed misses are +25 and −75. Their average is −25. For this particular cost, that average equals the slope. To see where 350 enters, work out the average for any guess p.

`[(p − 300) + (p − 400)] ÷ 2 = (2p − 700) ÷ 2 = p − 350`

Two copies of p become one after division by two. The two sale prices become their average. We write this slope as `L′(p)`, read “L prime at p”. The next lesson on derivatives checks why averaging the misses works for this loss.

Subtracting a chosen multiple of the slope is **gradient descent**. That multiple is the **learning rate**. At 325 a half step gives 325 − 0.5 × (−25) = 337.5. At 1.5 you overshoot but converge. At 2 you bounce forever.

## Why did 1 work so well?

Raise the guess by one and the slope rises by one. That rate of change, the **curvature**, is one. Subtract slope divided by curvature and you land at 350 immediately. This is **Newton’s method**. More complicated losses can change curvature.

A slope describes how the penalty responds nearby. The step size is a choice about how far to trust that information. A helpful direction can still take us past the best value if we move too far.

## What happens when size comes back?

Give every home a starting amount b, then add a rate w for each thousand square feet x. The estimate becomes `b + w × x`. Start with b = 300 and w = 0 so both quotes are still 300. The larger home has x = 2. Raising w by one moves its prediction by two. Following that effect through the loss is the **chain rule**.

Slopes of −50 for b and −100 for w form the **gradient**. The smaller home alone gives zero update here. Small random batches cost less but give noisier directions.
