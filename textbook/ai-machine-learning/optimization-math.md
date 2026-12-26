# How far should we move the guess?

Choosing among several neighbours gave us a few rules to compare. A price, by contrast, could take any value between two guesses. How can we tell which way to move without trying them all?

Return to the homes that sold for $300,000 and $400,000. For now, ignore area and give both the same estimate. Work in thousands of dollars and start at 300.

## Why does the first step help?

At 300 the misses are 0 and 100. Their squares total 10,000. At 325 the total falls to 6,250, at 350 to 5,000 and at 375 back to 6,250.

Call the guess p and its cost L(p). Average the two squared misses, then halve that average to simplify the slope. This divides every cost by four. Their order stays the same, so the cheapest guess stays the same.

`L(p) = [(p − 300)² + (p − 400)²] / 4`

## How do we know which way to go?

At 300 you’re 50 below the midpoint. Move halfway towards it to 325, then halfway again to 337.5. Why halfway? Try other fractions.

| Fraction of the gap | Start | First step | Second step |
| ---: | ---: | ---: | ---: |
| 0.5 | 300 | 325 | 337.5 |
| 1 | 300 | 350 | 350 |
| 1.5 | 300 | 375 | 337.5 |
| 2 | 300 | 400 | 300 |

Compare two guesses equally far from 300. At 299 the loss is 2,550.5. At 301 it is 2,450.5. The loss falls 100 over two steps. For this quadratic the centred rate of −50 is the exact slope at 300. More generally the slope is `L′(p) = p − 350`. Subtracting a chosen multiple of it is **gradient descent**. That multiple is the **learning rate**. At 1.5 you overshoot but converge. At 2 you bounce forever.

## Why did 1 work so well?

Raise the guess by one and the slope rises by one. That rate of change, the **curvature**, is one. Subtract slope divided by curvature and you land at 350 immediately. This is **Newton’s method**. More complicated losses can change curvature.

## What happens when size comes back?

Give every home a starting amount b, then add a rate w for each thousand square feet x. The estimate becomes `b + w × x`. Start with b = 300 and w = 0 so both quotes are still 300. The larger home has x = 2. Raising w by one moves its prediction by two. Following that effect through the loss is the **chain rule**.

Slopes of −50 for b and −100 for w form the **gradient**. The smaller home alone gives zero update here. Small random batches cost less but give noisier directions.
