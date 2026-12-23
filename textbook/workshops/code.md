Read and test a small Python program
# How do four rows become a rule in code?

Keep prices in thousands. For each past home, write the gap and whether it really had an error. In Python, square brackets collect the rows into a list. Parentheses pair the values within a row.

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

## What if the gap equals the cutoff?

Add `(20, True)` to a fresh copy of the four rows. Predict what happens if you replace `>=` with `>`.

## Check your reasoning

At 20 the new row qualifies under the first rule and fails under the second. Test the boundary directly with `assert mistakes(20, [(20, True)]) == 0`. Running only the first four rows would miss the change.
