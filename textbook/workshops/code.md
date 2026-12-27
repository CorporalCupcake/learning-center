Read and test a small Python program
# How do four rows become a rule in code?

The hand calculation gave us a way to count unnecessary calls. Follow the program through the four gaps of 5, 15, 25 and 45 with a cutoff of 10. Which row produces a needless call, and which rows would be missed if the loop stopped at the first one?

Use Python 3 with its standard library. The checks below run silently when they pass. Keep prices in thousands of dollars. For each past home, write the gap and whether it really had an error. In Python, square brackets collect the rows into a list. Parentheses pair the values within a row.

```python
homes = [(5, False), (15, False), (25, True), (45, True)]

def mistakes(cutoff, rows):
    count = 0
    for gap, actual in rows:
        predicted = gap >= cutoff
        if predicted != actual:
            count += 1
    return count

assert mistakes(10, homes) == 1
assert mistakes(20, homes) == 0
assert mistakes(30, homes) == 1
```

## Trace one pass

The line starting with `def` names a reusable calculation, a **function**. Calling it with `10` and `homes` gives those values the local names `cutoff` and `rows`.

The `for` line takes each pair apart. On the second row, 15 is at least 10. The prediction is `True`, the verified answer is `False` and `!=` asks whether they differ. Add one to the count.

Indentation puts that addition inside the condition. The final `return` lines up with `for` so it runs after all rows. Move it inside the loop and you would only check one house.

An `assert` line stops the program if a promised result is false. For the earlier Oak rule, `abs(-60)` returns 60, which is why price gaps in either direction counted.

## How would we calculate Oak’s gap directly?

Read the first two lines as “subtract the estimate from the asking price, then ignore the sign”. Here we use whole dollars.

```python
def review_gap(asking, estimate):
    return abs(asking - estimate)

oak = review_gap(410000, 350000)
pine = review_gap(470000, 450000)
assert oak > pine
assert review_gap(290000, 350000) == oak
```

The second check tests both directions. For overpriced homes only, replace the return value with `max(asking - estimate, 0)`. The first check still passes. The second fails.

## Can we reproduce the four sales from Unit 1?

Read one sale at a time. Keep its revision, area and price together under the home’s name. Replace them only if a later revision arrives. We expect four sales with a mean of 380 in thousands.

```python
rows = [
    ("Oak", 1, 1500, 350), ("Pine", 1, None, 420),
    ("Oak", 2, 1800, 380), ("Elm", 1, 1600, 360),
    ("Ash", 1, 1700, 360)
]

def latest(rows):
    result = {}
    for home, revision, area, price in rows:
        if home not in result or revision > result[home][0]:
            result[home] = (revision, area, price)
    return result

sales = latest(rows)
assert len(sales) == 4
assert sum(p for r, a, p in sales.values()) / len(sales) == 380
assert latest(reversed(rows)) == sales
```

The braces create an empty **dictionary**. Each name points to one saved triple of revision, area and price. The index `[0]` reads the first value, the revision. When Oak appears again, 2 beats 1 and all three values are replaced together. Pine’s `None` marks an unknown area. Its price still enters the total.

The final check asks whether changing the arrival order changes the answer. Conflicting prices under the same revision still require investigation.

Trace a record exactly at the cutoff. Whether equality qualifies is a policy choice. A test with only the four original gaps could leave a disagreement about that choice invisible.

## What if the gap equals the cutoff?

Add `(20, True)` to a fresh copy of the four rows. Predict what happens if you replace `>=` with `>`.

## Check your reasoning

At 20 the new row qualifies under the first rule and fails under the second. Test the boundary directly with `assert mistakes(20, [(20, True)]) == 0`. Running only the first four rows would miss the change.
