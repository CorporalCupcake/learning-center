Implement training, validation and a final test in Python
# Can you fit a model without a machine learning library?

Our two training homes measure one and two thousand square feet. Their prices are 300 and 400 in thousands of dollars. Fix the starting amount at 200 and let the program change only the rate per thousand square feet. Which number can it learn?

At a rate of 80 the two estimates are 280 and 360, so the average absolute miss is (20 + 40) ÷ 2 = 30. Try 100 and 120 by hand. Which should win? Why should only the first two homes decide the rate?

## Make the computer try three rates

```python
train = [(1, 300), (2, 400)]
validation = [(1.5, 365), (2.5, 435)]
test = [(1.8, 395), (1.2, 315)]

def miss(rate, rows):
    errors = [abs(200 + rate*x - price) for x, price in rows]
    return sum(errors) / len(errors)

rates = [80, 100, 120]
chosen = min(rates, key=lambda r: miss(r, train))
assert chosen == 100
assert miss(chosen, validation) == 15
assert miss(chosen, test) == 10
```

Run this in Python 3 with the standard library. The checks pass silently. At 100 the estimates are 300 and 400, both exact. At 120 they are 320 and 440, putting the average miss back at 30. Each pass through the list in `miss` produces one absolute miss per row. The `key` tells `min` to compare training errors while returning the winning rate. The intercept of 200 was a design choice. We learned only the rate.

## Does it beat a simpler rule?

Always quoting the training mean of 350 gives misses of 15 and 85 on validation. The line misses by 15 and 15. Pick the line before opening the test results.

On the test homes the line predicts 380 and 320. The absolute misses are 15 and 5. The simple rule misses by 45 and 35. These two examples favour the line. They cannot establish performance across town.

Give the fitted rule three thousand square feet and it can return a quote. That new input plays no part in choosing the rate we just fitted. Compare the quote with a later actual sale to test the rule.

## Change one sale

Change the second training sale from 400 to 430. Predict the winning rate before rerunning. Can you use the same test homes to certify a redesign?

## Check your reasoning

At rates 80, 100 and 120 the new training errors average 45, 15 and 15. Python keeps the first tied minimum, 100. Reordering candidates can change the winner. Set a tie rule in advance. Reusing the test outcomes to guide a redesign makes them development evidence.
