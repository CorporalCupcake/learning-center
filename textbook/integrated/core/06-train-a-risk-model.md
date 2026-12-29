# Can a learned ranking earn six places on tomorrow’s queue?

You have a complete audit of 60 mornings at the fictional bank. Fit a model that gives each payment alert a probability of containing an issue. Operations wants six names a day. The research team wants to know whether an apparent 30% risk actually means about three issues per ten similar alerts. You will need different tests for those two requests.

There are two natural stopping places today. First, trace the AED 12,000 alert through a weighted score and a tree. Then compare what those models learn with what the desk finds on new mornings. Run the training code as supplied on your first pass. You can diagnose the models without reproducing every line from memory.

## Draw the boundaries before training

Use days 1 through 60 for learning, 68 through 87 for development checks and 95 through 124 for the final comparison. Each gap lets seven days of audit results arrive before the next decision. A random split could put tomorrow’s audit in the training file for yesterday’s decision. Hold the final scores back until the policy is fixed.

## What does the score mean for one payment?

Suppose 2 out of 10 comparable alerts have issues. That gives a probability of 2 ÷ 10 = 0.20. Compare issues with **clean alerts** instead and you get 2 ÷ 8 = 0.25, or one issue for every four clean alerts. This second ratio is called the **odds**. To return to probability, count the one issue among all five alerts.

Suppose a repeat notice doubles those odds. Now we have two issues for four clean alerts. The probability becomes 2 ÷ 6, about 33%. Doubling the odds changed a 20% chance to 33%. That is why we need to know which quantity a model changes.

We can turn multiplication into addition by taking the natural logarithm of the odds. In this example log(0.25) is about −1.386. Doubling the odds adds log(2), about 0.693. The result is −0.693, the log of 0.5. Python’s `exp` undoes this logarithm. The model that learns these additions is **logistic regression**. It fits a numerical score, the log odds, to estimate the probability of a category. That is why a model with “regression” in its name can serve as a classifier.

<details><summary>How does this give the line with exp in the code?</summary>
<p>Let z be the score in log odds. Undo the logarithm to get odds exp(z). Imagine exp(z) issues per one clean alert. The fraction of issues is exp(z) divided by the total, exp(z) + 1. Divide the top and bottom by exp(z). The top becomes 1. The bottom becomes 1 + exp(−z). At z = 0 the odds are one to one, giving probability ½.</p>
</details>

Each morning fact used by the model is a **feature**. For a new payee, a repeat notice and AED 12,000 the input is `(1, 1, 1, 0)`. The first 1 always turns on the starting score, called the **intercept**. Each other 1 activates its learned addition, called a **weight**. A zero turns that addition off. The last entry asks whether the amount exceeds AED 40,000.

```python
from alerts import batches, queue, hits, interval
from statistics import mean
from math import exp

train = [r for day in batches(1, 60) for r in day]
valid = list(batches(68, 87))
test = list(batches(95, 124))
assert max(r["closed"] for r in train) < 68
assert max(r["closed"] for day in valid for r in day) < 95

def features(r):
    return (1, r["new"], r["repeat"], r["amount"] > 40000)

def probability(x, weights):
    log_odds = sum(a*b for a, b in zip(x, weights))
    return 1 / (1 + exp(-log_odds))
```

## Train the model yourself

Start every weight at zero. Each alert then receives a probability of one half. Subtract the label from the prediction. For a confirmed issue the first error is 0.5 − 1 = −0.5. Subtracting that error raises the weights of the active features. For a clean alert the direction reverses. Predict which way the intercept moves after the first pass if only one in eight alerts has an issue.

Work through the first correction. Imagine eight examples with one issue. The model predicts 0.5 for each. Subtract the observed answer from each prediction. Seven clean cases give +0.5 each. The issue gives −0.5. The sum is 3, so the average error is 3 ÷ 8 = 0.375. With a step size of 1.5, the intercept becomes 0 − 1.5 × 0.375 = −0.5625. That lowers the next prediction, which is the direction we need.

### Why does subtracting the error help?

In the code `x` is the list of active inputs, `y` is the eventual audit answer and `j` selects one weight. Multiplying the error by the matching input makes a switched-off feature contribute zero to that weight’s correction. The real sample has 299 issues out of 2,400, very close to our one in eight.

Why use this particular correction? If an alert really has an issue, assigning it a 40% chance costs about 0.92 points while 1% costs about 4.61. These penalties are the negative natural logarithms of 0.40 and 0.01. For a clean alert use the probability of being clean, one minus the issue probability. This **log loss** makes a confident wrong answer expensive.

The slope tells us how the penalty changes for a tiny increase in the score. For logistic log loss the slope with respect to log odds is the prediction minus the label. Collect the slopes for all weights and you have the **gradient**. Move against it to go downhill. This is **gradient descent**. The Brier score from Workshop 05 is a separate check of the resulting probabilities.

<details><summary>Why might training stall or get worse?</summary>
<p>One pass through the examples is an epoch. Here we average all corrections before each step. The step size is the learning rate. Too small and 120 steps may barely move the model. Too large and it can jump past a good answer. If the first few rows cannot be learned, check the inputs, labels and learning rate before adding more layers.</p>
<p>Imagine replacing the large-payment flag by raw dirhams. Multiplying the first error of 0.5 by 12,000 gives 6,000, while a flag contributes only 0.5. Expressing amounts in units of 10,000 reduces the first contribution to 0.6. This is feature scaling. Estimate any scale from training data and apply it unchanged at prediction time.</p>
</details>

The model learns how much a repeat adds to the score. Its additive form cannot learn a special extra effect for the combination of both flags unless we supply another feature for that combination.

```python
def fit(rows, epochs=120, step=1.5):
    weights = [0.0] * 4
    examples = [(features(r), r["issue"]) for r in rows]
    for epoch in range(epochs):
        gradient = [0.0] * len(weights)
        for x, y in examples:
            error = probability(x, weights) - y
            for j, value in enumerate(x):
                gradient[j] += error * value
        for j in range(len(weights)):
            weights[j] -= step * gradient[j] / len(rows)
    return tuple(round(w, 5) for w in weights)

weights = fit(train)
print("Intercept, new, repeat, large", weights)
def risk(r):
    return probability(features(r), weights)
```

<details><summary>Check the direction and scale</summary><p>The first intercept update is about −0.56. The final weights are approximately −3.01, 1.14, 2.08 and 0.40. The repeat flag adds 2.08 to log odds. Its effect on the probability depends on the other flags. Try scoring a low amount first with neither flag, then with both.</p></details>

Now trace that AED 12,000 repeat for a new payee. Start at −3.014, add 1.144 and 2.077, then add zero for amount. The score is about 0.207. Undoing the logarithm gives odds of about 1.23. Divide 1.23 by 2.23 to get about 55%. Check your calculation below.

## Let the data choose the questions

In Workshop 05 you supplied a tree with one question. Now offer it three questions. At the first fork, asking about repeats leaves 142 issues in 1,982 non-repeats and 157 in 418 repeats. That gives 7.2% and 37.6%. Averaging squared errors across the 2,400 alerts gives about 0.0958. Splitting on the new payee flag gives 0.1059 and splitting on large amount gives 0.1087. Smaller is better here, so the tree chooses repeat.

Ask the same question of the algorithm in each new group. Which remaining split reduces the error most **here**? This local choice is called a **greedy** split. It need not produce the best possible complete tree. We require at least 40 examples on each side to avoid tiny groups and allow at most two questions along a path. These are design choices we can test.

```python
def answers(r):
    return {"repeat": r["repeat"], "new": r["new"], "large": r["amount"] > 40_000}

def fraction(group):
    return mean(r["issue"] for r in group)

def splits(rows, minimum=40):
    for name in ("repeat", "new", "large"):
        yes = [r for r in rows if answers(r)[name]]
        no = [r for r in rows if not answers(r)[name]]
        if min(len(yes), len(no)) < minimum:
            continue
        cost = 0
        for group in (no, yes):
            p = fraction(group)
            cost += sum((p - r["issue"])**2 for r in group)
        yield cost / len(rows), name, no, yes

for cost, name, no, yes in splits(train):
    print(name, f"score {cost:.4f}", f"no {fraction(no):.1%}", f"yes {fraction(yes):.1%}")
```

Here is the learned tree. At each fork follow exactly one answer. Where does the AED 12,000 alert land? Which question can you skip entirely?

<pre>Repeat notice?
├─ No   → New payee?
│         ├─ No   → 45 / 1,379 =  3.3%
│         └─ Yes  → 97 /   603 = 16.1%
└─ Yes  → New payee?
          ├─ No   → 104 / 309  = 33.7%
          └─ Yes  →  53 / 109  = 48.6%</pre>

`grow` returns a number when it reaches a leaf. Otherwise it stores the question, its no branch and its yes branch. It grows each branch by calling itself with one fewer question left. `follow` takes a new alert down the finished tree. Only training reads the audit results.

```python
def grow(rows, depth):
    leaf = fraction(rows)
    options = list(splits(rows)) if depth > 0 else []
    if not options:
        return leaf
    cost, name, no, yes = min(options, key=lambda option: option[0])
    if cost >= leaf * (1 - leaf) - 1e-12:
        return leaf
    return name, grow(no, depth - 1), grow(yes, depth - 1)

def follow(tree, r):
    while isinstance(tree, tuple):
        name, no, yes = tree
        tree = yes if answers(r)[name] else no
    return tree

tree = grow(train, 2)
def tree_risk(r):
    return follow(tree, r)

example = dict(new=True, repeat=True, amount=12_000)
print("Tree", tree)
print(f"Same alert, tree {tree_risk(example):.1%}, logistic {risk(example):.1%}")
```

The tree found 53 issues among 109 similar alerts. The logistic model combines additions learned across the wider sample. Both estimates could be wrong on future alerts. Change only `repeat` to `False` and trace the new route. You should reach 97 out of 603. Restore the original example before continuing.

<details><summary>Why is the error before splitting equal to leaf × (1 − leaf)?</summary>
<p>Take a group with three issues out of four. Predict 0.75 for everyone. Three quarters of the errors have size 0.25 and one quarter have size 0.75. Their average square is 0.75 × 0.25² + 0.25 × 0.75². Factor out 0.75 × 0.25. The remaining factor is 0.25 + 0.75 = 1. The same argument works for any issue fraction. The tiny tolerance in the code ignores rounding differences.</p>
</details>

### Pause and trace the decision

Close the output and draw the path for a new payee with a repeat notice. Explain why changing the amount from AED 12,000 to AED 12,001 cannot change this tree’s answer. If you can do that, continue to the fit comparison. You can leave the recursive Python function as it is.

### Does another question buy a better queue?

Depth counts questions on the longest path. A depth of zero assigns everyone the overall rate. One question gives a stump. Compare all depths on the same 20 later mornings and keep the six-slot rule fixed.

```python
def validation_result(score):
    error = mean((score(r) - r["issue"])**2 for day in valid for r in day)
    found = sum(hits(day, queue(day, score)) for day in valid)
    return found, round(error, 4)

for depth in range(4):
    candidate = grow(train, depth)
    print("Depth", depth, "hits and Brier", validation_result(lambda r: follow(candidate, r)))
tree_hits, tree_brier = validation_result(tree_risk)
print("Logistic hits and Brier", validation_result(risk))
```

Zero questions gives 23 finds using amount to break every tie. One, two and three questions each give 42. The two-question tree has an average squared error of 0.0896 against 0.0901 for logistic regression. Tied totals can hide different selections. A tiny difference in these estimates gives weak grounds for declaring a winner. We keep the preselected logistic model for the later trial so that the remaining workshops test the same policy.

## When a near-perfect training score should worry you

Imagine two repeat alerts for new payees. The one for AED 12,000 happened to have an issue. The one for AED 12,001 happened to be clean. A tree can create a branch at AED 12,000 and give the first a probability of 100% and the second 0%. It has explained both rows perfectly. Would you let a difference of one dirham decide tomorrow’s queue? What evidence would justify that jump?

Now compare three ways to learn from the same 60 mornings. Keep the next 20 mornings separate. The **training** scores describe the very examples used to learn the answers. **Validation** scores describe other mornings we use to choose the design. The final test period stays closed until that choice is fixed.

<pre>One group         All alerts → one rate
Two questions     Repeat? → New payee? → one of four rates
Tiny leaves       Repeat? → New payee? → Amount ≤ cutoff?
                                       ├─ yes → split again
                                       └─ no  → split again</pre>

For the third version, each extra question cuts a group near its middle payment amount. The helper `with_amounts` repeats this while both children have at least `minimum` examples. Equal amounts stay together. With a minimum of one, a leaf can inherit one person’s entire outcome. With 40, any one outcome can change a fixed leaf’s rate by at most 1 ÷ 40 = 2.5 percentage points.

**Predict before running.** Which model would you pick if you saw only errors on the training rows? Now check the later mornings. A lower Brier score is better. For issues found per day, higher is better.

```python
from alerts import with_amounts

training_days = list(batches(1, 60))
flat = fraction(train)

def compare_period(score, days):
    error = mean((score(r) - r["issue"])**2 for day in days for r in day)
    found = sum(hits(day, queue(day, score)) for day in days)
    return round(error, 4), round(found / len(days), 2), found

def compare_fit(minimum):
    models = {"One group": lambda r: flat, "Two questions": tree_risk,
              "Amount splits": with_amounts(train, minimum)}
    report = {}
    print("Model           Train error  Later error  Hits/day train → later   Later hits")
    for name, score in models.items():
        t, t_hits, _ = compare_period(score, training_days)
        v, v_hits, total = compare_period(score, valid)
        print(f"{name:<16}{t:.4f}       {v:.4f}        {t_hits:.2f} → {v_hits:.2f}          {total}")
        report[name] = (t, v, total)
    return report

tiny = compare_fit(1)
```

### Read across a row, then compare rows

| Model | Training error | Later error | Issues found in 120 later reviews |
|---|---:|---:|---:|
| One group | 0.1091 | 0.1066 | 23 |
| Two questions | 0.0921 | 0.0896 | 42 |
| Amount splits down to one | 0.0008 | 0.1900 | 27 |

The one-group model has similar error on both periods. That alone sounds reassuring. But it gives a repeat and a first notice the same score, even though the training data already separated them. Adding two questions improves **both** errors and finds 19 more issues at the same workload. Missing a pattern the model could use is **underfitting**. A rigid rule, missing inputs or stopping training too early can cause it. More copies of the same rows cannot give a constant model the ability to distinguish alerts.

The very detailed tree looks almost perfect on rows it has seen. On later mornings its error more than doubles relative to the two-question tree. It finds 15 fewer issues while staff still spend 120 slots. The tree treated chance differences between tiny groups as repeatable evidence. Learning those idiosyncrasies at the expense of new cases is **overfitting**. Extra flexibility, few observations per group or repeatedly choosing the winner on the same validation set can all contribute.

### Repair the cause and rerun the comparison

For the rigid model we already tested a repair by allowing two useful questions. For the detailed tree keep the same inputs and increase the minimum group size. Predict which error may get **worse** even if the repair works.

```python
minimum = 40  # Try 5, 20 or 80. Keep the later test period closed.
repaired = compare_fit(minimum)
old_error, old_later, old_hits = tiny["Amount splits"]
new_error, new_later, new_hits = repaired["Amount splits"]
print("Change in later hits at the same capacity", new_hits - old_hits)
if new_later < old_later and new_error > old_error:
    print("Less precise on old rows, more accurate on later rows. Check whether the queue also improved.")
elif new_later >= old_later:
    print("No improvement in later probability error. Check the leaf sizes and the period used.")
```

At 40 the training error rises to 0.0906. Later error **falls** to 0.0906 and finds rise from 27 to 41. The two-question tree still finds 42. A repair can help without justifying the extra complexity. The minimum of 40 is a trial setting for this example. Choose it on development data, then check the final choice on a fresh period.

| What you observe | What to investigate | One change to test |
|---|---|---|
| Weak on both periods versus a credible alternative | Underfitting, unreliable labels or missing information | Verify the labels, then add one useful feature or allow a deeper split |
| Excellent on training and weak on comparable new cases | Overfitting or accidental access to future information | Remove future fields, cap depth, require larger leaves or gather more independent cases |
| Good on both periods, then performance drops after a feed change | The operating conditions may have changed | Compare input definitions, dates and outcomes before retraining |

The first two patterns are clues. Neither proves the cause. A prediction that secretly reads tomorrow’s audit is **leakage**. Repeatedly splitting on a legitimate amount until each old alert has its own answer is overfitting. Shallow trees cannot make tomorrow’s audit available at decision time.

### Would the same customer get a different score after retraining?

Keep the AED 12,000 alert fixed. Fit once using the first 30 mornings and once using the next 30. Predict which model will change most. Neither fit sees the later validation or test periods.

```python
def refit(start):
    rows = [r for day in batches(start, start + 29) for r in day]
    return fraction(rows), with_amounts(rows, 1)(example), with_amounts(rows, 40)(example)

for start in (1, 31):
    overall, small, large = refit(start)
    print(f"Start day {start:2} · one group {overall:.1%} · tiny {small:.1%} · larger {large:.1%}")
```

The tiny leaves take the very same alert from 100% to 0%. Requiring 40 observations gives 50.8% and 45.5%. Sensitivity to which examples happened to be sampled is the idea behind **variance**. A constant model barely moves but can systematically underestimate risk for repeat notices. A persistent gap between the average prediction across training samples and the true target is **bias**. Two fits illustrate instability. They cannot tell us the true risk.

Limiting flexibility to help on new cases is called **regularisation**. For trees try a depth limit or larger leaves. For logistic regression one option is to add a cost for large weights. Too much restraint can return us to underfitting. The minimum leaf size is a **hyperparameter**, a setting we choose using validation, while the risk within each leaf is learned from training examples.

<details><summary>How would a forest help if the tree changes every time I retrain?</summary>
<p>Imagine three trees estimate 20%, 40% and 30% for the same alert. Averaging gives 30%. If each tree uses a resampled training set and tries a random subset of features at each split, their individual errors may partly cancel. This is a random forest. Trees that all rely on the same broken input can still fail together. A different approach, <b>gradient boosting</b>, builds trees in sequence. Each new tree tries to correct errors the previous ensemble still makes. Too many rounds can chase noise. Compare both approaches on the same mornings and six slots before paying for either.</p>
</details>

## Test the numbers and the workload

A score can rank the right alerts first but still overstate the risk. If 50 of 100 alerts scored at 30% have issues, the bank would budget for 30 and face 50. Agreement between predicted probabilities and observed frequencies on similar cases is called **calibration**.

Group validation alerts by predicted risk below 10%, from 10% to below 30%, and at least 30%. Compare the average prediction in each band with the observed fraction of issues. The Brier score averages the squared gap between each predicted probability and the zero or one outcome. Lower is better on the same alerts.

The desk proposes to investigate everything at or above 25%. Before printing the workload, decide what would happen on a morning with twelve qualifying alerts. Six people can be served even if twelve qualify. A capacity rule needs an ordering and a way to resolve ties.

```python
def calibration(days, score):
    rows = [r for day in days for r in day]
    for lo, hi in [(0, .1), (.1, .3), (.3, 1.01)]:
        group = [r for r in rows if lo <= score(r) < hi]
        if group:
            print(len(group), "predicted", round(mean(map(score, group)), 3),
                  "observed", round(mean(r["issue"] for r in group), 3))
    return mean((score(r) - r["issue"])**2 for r in rows)

print("Brier", round(calibration(valid, risk), 4))
def workload(threshold):
    counts = [sum(risk(r) >= threshold for r in day) for day in valid]
    return min(counts), max(counts), sum(c > 6 for c in counts)

print("Minimum, maximum, overloaded days", workload(.25))
```

The highest band averages about 51% predicted and 43% observed across only 60 alerts. That gap warrants another check on fresh data before using the probabilities to price interventions. The proposed threshold qualifies three to twelve alerts and exceeds capacity on 14 of 20 days. Choose the top six daily for the comparison below. This assumes the desk wants to fill every slot even on a quiet morning.

## Break calibration without changing the queue

The following transformation squares every probability. Predict the effect on both outputs before running it. Then replace the square with a square root and check again. Can you create a transformation that makes the assertion fail? Restore the original cell before proceeding.

```python
def stretch(r):
    return risk(r) ** 2

print("Stretched Brier", round(calibration(valid, stretch), 4))
assert all(queue(day, risk) == queue(day, stretch) for day in valid)
```

<details><summary>Explain the replay test</summary><p>Squaring preserves the order of positive probabilities. Every selected ID stays the same even as the Brier score worsens from 0.0901 to 0.1020. A square root also preserves the order. Returning <code>1 - risk(r)</code> reverses it and fails the assertion. A rank test alone cannot validate a numerical probability.</p></details>

## Open the later mornings once

Compare both queues at six slots using the same alerts each day. The local helper ranks larger scores first and uses amount then arrival order for ties. It resamples paired daily gains to estimate a 95% interval for the mean gain under independent mornings. A wide interval could include disappointing outcomes even when the overall count looks attractive.

```python
amount = lambda r: r["amount"]
baseline = [hits(day, queue(day, amount)) for day in test]
model = [hits(day, queue(day, risk)) for day in test]
diff = [m - b for m, b in zip(model, baseline)]
low, high = interval(diff)
positives = sum(r["issue"] for day in test for r in day)
print("Extra issues per day", round(mean(diff), 2), (low, high))
print("Precision and recall", sum(model)/(6*len(test)), sum(model)/positives)
assert all(len(set(queue(day, risk))) == 6 for day in test)
metrics = dict(days=len(test), capacity=6, validation_tree_hits=tree_hits,
               validation_tree_brier=tree_brier, tiny_leaf_hits=old_hits,
               minimum_leaf_size=minimum, revised_leaf_hits=new_hits, baseline_hits=sum(baseline),
               model_hits=sum(model), positives=positives, missed=positives-sum(model),
               gain_low=low, gain_high=high, overloaded_days=workload(.25)[2])
```

<details><summary>Reconcile both denominators</summary><p>The model finds 55 issues in 180 reviews against 28 for the amount rule. Its precision is 30.6%. It finds 55 of 138 confirmed issues, giving 39.9% recall and 83 misses. The extra 27 finds equal 0.90 per day with a bootstrap interval of 0.43 to 1.37. This interval describes variation across days with the fitted model fixed. It excludes retraining uncertainty.</p></details>

**How could higher accuracy make the desk worse?** Calling all 1,200 alerts clean would get 1,200 − 138 = 1,062 right, or 88.5% accuracy. Treating the six daily selections as positives gives 180 − 55 = 125 false positives and 138 − 55 = 83 misses. That leaves 992 correct, or 82.7% accuracy, while finding 55 issues. A manager rewarded solely for accuracy would have an incentive to close the queue.

<details><summary>Both models found 42 issues. Can you conclude that both give trustworthy probabilities?</summary>
<p>You have evidence about the yield at six slots. A score of 0.5 and its square, 0.25, can produce exactly the same queue. To judge a claim of 50% risk, group similar forecasts and count how often issues actually occur on later mornings.</p>
</details>

**Move on when** you can diagnose the one-group and tiny-leaf models, choose a repair for each and explain why a better queue can still have unreliable probabilities. In your note, choose a ranking rule and say whether you would let the desk use its probabilities to budget losses. Defer that use until you have checked calibration and what investigation changes.

**Mental model.** Too little flexibility misses repeatable differences, while too much can preserve accidents of the sample. Change one constraint and judge the repair by probability error and useful reviews on fresh mornings.
