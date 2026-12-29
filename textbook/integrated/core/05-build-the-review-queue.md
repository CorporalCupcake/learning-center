# Which six alerts would you have reviewed that morning?

A fictional bank receives 40 payment alerts each morning. Analysts can investigate six. They currently start with the largest amounts in AED. A colleague wants to put repeat notices first because the same underlying issue can trigger several alerts. Before training anything, decide whether the historical logs can tell you how many issues each queue would have found.

An issue here means an alert that an independent audit eventually confirms deserved investigation. Two alerts can concern the same underlying event. Counting useful reviews is defensible for measuring queue quality. Counting each as a separate prevented loss would require evidence linking alerts to incidents. Nothing in this pilot changes a payment.

## Reconstruct the information available

The synthetic archive contains 60 mornings. The local alerts module generates exactly the same batches each time. An ID identifies an alert, the two flags describe a new payee and a repeat notice, and segment distinguishes small firms from other customers. In this version both flags are recorded at intake. The audit outcome and its closing day arrive later.

Run the first cell. Look at the first record and cover the fields you could not have seen when you made the decision. The queue helper exposes only morning fields to the ranking function. Higher scores come first. Ties go to the larger amount, then the earlier arrival.

```python
from alerts import batches, queue, hits, interval
from statistics import mean

history = list(batches(1, 60))
rows = [r for batch in history for r in batch]
amount = lambda r: r["amount"]
reviewed = {i for batch in history for i in queue(batch, amount)}
assert len(reviewed) == 60 * 6
print(history[0][0])
print("Last audit closes on day", max(r["closed"] for r in rows))
```

## Separate selection from delay

Imagine the archive came from two systems. Operations keeps outcomes for the six selected alerts. A separate quality team audits every alert and can take seven days to finish. Construct three extracts. First use the operations log at the end of day 60. Then use all audits available that evening. Finally wait until day 67 for every audit to close.

Predict which extract will contain the most zeros if an engineer fills every missing outcome with zero. Write down whether the error would disappear if you waited another week for operations.

```python
def labels(as_of, source):
    return {r["id"]: r["issue"] for r in rows
            if r["closed"] <= as_of and r["id"] in source}

all_ids = {r["id"] for r in rows}
operational = labels(60, reviewed)
early = labels(60, all_ids)
audit = labels(67, all_ids)
assert len(audit) == len(rows)
for sample in (operational, early, audit):
    unknown = len(rows) - len(sample)
    print(len(sample), "observed,", unknown, "unknown")
    print("Observed rate", round(mean(sample.values()), 4),
          "if missing counts as zero", round(sum(sample.values()) / len(rows), 4))
```

<details><summary>Reconcile the missing records</summary><p>Only 336 operational labels have arrived. Another 24 selected alerts are still pending. The 2,040 outside the queue will never appear in that log. The independent audit has 165 open items on day 60 and no open items on day 67. The observed operational rate is 16.1%. Filling the entire archive from that log with zeros for missing outcomes brings the apparent rate down to 2.25%. The mature audit gives 299 issues in 2,400 alerts, about 12.5%.</p></details>

Even after every selected case closes, a model trained on that queue would learn mostly about high amounts. An unreviewed small payment can still have an issue. If auditing everything is too expensive, draw a random sample outside the queue, retain its sampling probabilities and account for that design when estimating total misses. The simple totals below rely on full audit coverage.

## Make the comparison fail safely

The next cell deliberately tries to rank by two future fields. Both accesses must fail. That test catches a programming error. It cannot tell you whether a field called repeat was quietly recomputed overnight. To test that failure you would need the actual intake snapshot and the timestamp of each update.

Compare two policies on precisely the same mornings. Each morning gives one difference in useful reviews. The interval helper resamples those daily differences with replacement 1,000 times and reports the middle 95% of the means. Keeping each pair together preserves the effect of a hard morning on both queues. If work spills from Saturday into Sunday, resample whole weekends instead.

```python
def guard(score):
    try:
        queue(history[0], score)
    except KeyError as error:
        print("Blocked field", error)
    else:
        raise AssertionError("A future field reached the scoring function")

guard(lambda r: r["issue"])
guard(lambda r: r["closed"])

def compare(score, slots=6):
    differences = []
    for batch in history:
        baseline = queue(batch, amount, slots)
        candidate = queue(batch, score, slots)
        assert len(set(candidate)) == len(set(baseline)) == slots <= 6
        differences.append(hits(batch, candidate) - hits(batch, baseline))
    return sum(differences), interval(differences)

print("Extra issues and interval per day", compare(lambda r: r["repeat"]))
```

A positive difference means the repeat rule finds more confirmed issues. These days are available for developing ideas, so use the interval to describe variation in the archive. Reserve later days for judging the rule you finally choose.

## Transfer the rule to a short shift

Two analysts are pulled away. You now have four slots. First run the supplied repeat rule. Then change the return value of `proposed` so that repeats still come first and new payees win ties within each group. Use the amount rule with four slots as the comparator throughout. Check that you can reproduce the gain and explain why comparing to yesterday’s six-slot queue would confound staffing with ranking.

```python
def proposed(row):
    return row["repeat"]

gain, bounds = compare(proposed, slots=4)
print("Four slots", gain, bounds)
assert len(queue(history[0], proposed, 4)) == 4
```

<details><summary>Check the short shift</summary><p>Return <code>(row["repeat"], row["new"])</code>. Python compares the first entry before the second. The original four-slot repeat rule finds 39 more issues than the four largest amounts. Adding the tie-breaker raises this gain to 48, with a daily interval of 0.53 to 1.08. At six slots the original repeat rule gains 63. Those totals have different review budgets.</p></details>

```python
metrics = dict(days=len(history), capacity=6, reviewed=len(reviewed),
               observed_labels=len(operational), pending_audits=len(rows)-len(early),
               total_issues=sum(audit.values()), baseline_hits=sum(audit[i] for i in reviewed),
               repeat_gain=compare(lambda r: r["repeat"])[0], four_slot_gain=gain)
```

**Move on when** you can reconstruct the 360 historical selections, distinguish missing from delayed labels and defend a fair replay. In your note, decide which extract to release for model development and name the evidence you would request if the audit vanished. Defer any claim about prevented losses.
