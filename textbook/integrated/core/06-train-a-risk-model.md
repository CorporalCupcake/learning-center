# Can a learned ranking earn six places on tomorrow’s queue?

You have a complete audit of 60 mornings at the fictional bank. Fit a model that gives each payment alert a probability of containing an issue. Operations wants six names a day. The research team wants to know whether an apparent 30% risk actually means about three issues per ten similar alerts. You will need different tests for those two requests.

## Draw the boundaries before training

Use days 1 through 60 for learning, 68 through 87 for development checks and 95 through 124 for the final comparison. Each gap lets seven days of audit results arrive before the next decision. A random split could put tomorrow’s audit in the training file for yesterday’s decision. Hold the final scores back until the policy is fixed.

The features are a constant, a new payee flag, a repeat flag and an amount exceeding AED 40,000. A logistic model adds one weight per active feature to a starting score called the intercept. The last line of the function converts the sum to a probability between zero and one.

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

Start every weight at zero. Each alert then receives a probability of one half. For a confirmed issue the first error is negative one half. Subtracting that error raises the weights of the active features. For a clean alert the direction reverses. Predict which way the intercept moves after the first pass if only one in eight alerts has an issue.

This update follows the average gradient of logistic log loss. A pass uses the same weights for every example before applying one correction. The step controls the size of that correction. The model can learn that a repeat matters more than a high amount. Its additive form cannot learn a special extra effect for the combination of both flags.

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

## Test the numbers and the workload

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
metrics = dict(days=len(test), capacity=6, baseline_hits=sum(baseline),
               model_hits=sum(model), positives=positives, missed=positives-sum(model),
               gain_low=low, gain_high=high, overloaded_days=workload(.25)[2])
```

<details><summary>Reconcile both denominators</summary><p>The model finds 55 issues in 180 reviews against 28 for the amount rule. Its precision is 30.6%. It finds 55 of 138 confirmed issues, giving 39.9% recall and 83 misses. The extra 27 finds equal 0.90 per day with a bootstrap interval of 0.43 to 1.37. This interval describes variation across days with the fitted model fixed. It excludes retraining uncertainty.</p></details>

**Move on when** you can explain a weight update, reproduce the later comparison and show why a better queue can still have unreliable probabilities. In your note, choose a ranking rule and say whether you would let the desk use its probabilities to budget losses. Defer that use until you have checked calibration and what investigation changes.
