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

## What would you check before training?

Suppose an alert for AED 12,000 has two reviewer notes. Joining each note to its alert gives two rows, each showing AED 12,000. A sum now reports AED 24,000. The bank still has one alert. Agree on what a row represents, the **unit of observation**, before counting or joining anything. Here that unit is an alert, and its ID should occur once.

Consider five amounts in AED. Order them as 100, 200, 200, 300 and 9,200. The middle amount is 200. The mean is 10,000 ÷ 5 = 2,000. One unusual value, an **outlier**, moved the mean far from what most customers paid. Check currency, units and the source record. Deleting a genuine large transfer could remove exactly the case that matters to Treasury.

**Your investigation.** The desk says almost no small firms make the queue. Is there a break in the amount distribution that could explain that? Look only at intake fields. Decide where you would expect to see a boundary before looking at the output.

Use **pandas** to turn the list of alerts into a table, a `DataFrame`. Each row describes one alert. `duplicated()` marks later occurrences of an ID, and `isna()` marks missing values. `quantile` finds the values one quarter, halfway and three quarters through the ordered amounts. Then `cut` assigns each amount to a band, and `crosstab` counts the alerts in each band by customer group. The first band includes 10,000 and excludes zero.

```python
import pandas as pd

def inspect_alerts(records):
    intake = pd.DataFrame(records, columns=["id", "amount", "segment"])
    if intake["id"].isna().any() or intake["id"].duplicated().any():
        raise ValueError("Missing or repeated alert ID. Check the join first.")
    amounts = intake["amount"]
    if amounts.isna().any() or amounts.le(0).any():
        raise ValueError("Reconcile missing or nonpositive AED amounts before ranking.")
    print("Mean", round(amounts.mean()), "· quartiles", amounts.quantile([.25, .5, .75]).tolist())
    bands = pd.cut(amounts, bins=range(0, int(amounts.max()) + 10_000, 10_000))
    counts = pd.crosstab(bands, intake["segment"])
    counts["total"] = counts.sum(axis=1)
    counts["volume"] = ["█" * round(n / 25) for n in counts["total"]]
    print(counts)

inspect_alerts(rows)
```

The bars form a **histogram**. Each block is about 25 alerts. The count drops from 740 to 316 across the AED 20,000 boundary. In this fictional dataset all 869 small-firm alerts fall in the first two bands. A large-amount rule can overlook them even without reading the segment field. Check the source limits and the mix of accounts before treating a drop like this as customer behaviour.

This investigation is **exploratory data analysis (EDA)**. The lower and upper **quartiles** mark the 25th and 75th percentiles. Subtract the first from the third to get the **interquartile range**, the width of the middle half. Here it is AED 29,696.50 − 7,851.50 = 21,845. The median is AED 15,934.

**Try a broken join.** The first row appears twice after a join. If one copy now has a new ID, can our duplicate test still catch it? Change `extra` to `dict(rows[0], id=999999)`, rerun and decide which upstream identifier would settle the question.

```python
extra = rows[0]
try:
    inspect_alerts(rows + [extra])
except ValueError as problem:
    print("Stopped before counting.", problem)
else:
    print("Passed the ID check. Is there still one row per real alert?")
```

<details><summary>Diagnose the missed duplicate</summary>
<p>An ID created after a join can make both copies look unique. Check the source alert ID before the join and compare counts afterwards. If a join should match exactly one audit row to each alert, <code>merge(..., validate="one_to_one")</code> can reject repeated keys on either side. Missing matches still need a separate check.</p>
</details>

## What does a useful alert look like?

On one morning imagine that four of the six selected alerts deserved review and two did not. A separate audit finds four more real issues outside the queue. Draw the counts before deciding how well the desk did.

| | Issue | No issue | Total |
|---|---:|---:|---:|
| Reviewed | 4 | 2 | 6 |
| Left out | 4 | 30 | 34 |
| Total | 8 | 32 | 40 |

If you ask how often a review was useful, stand in the first row. Four useful reviews out of six is **precision**, about 67%. If you ask how many issues we caught, stand in the first column. Four found out of eight is **recall**, 50%. The same four correct selections answer both questions. The denominator changes with the question. Without checking outside the queue we could not have filled the second row.

A selected clean alert is a **false positive**. A missed issue is a **false negative**. The four boxes showing correct and incorrect calls form a **confusion matrix**. Imagine clearing every alert. You would get 32 of 40 right, or 80% **accuracy**, while missing all eight issues. A common outcome can dominate accuracy. Here the two kinds of error consume different resources, so keep both counts.

### Can the same screening rule become less convincing?

In the table above, 8 of 40 alerts have issues. That starting frequency, 20%, is the **base rate**. Now imagine 200 alerts with only eight issues, a 4% base rate. Use a fixed screening threshold for this experiment and let all flagged alerts through, temporarily lifting the six-place limit. Assume the rule still catches half the issues and flags one in sixteen clean alerts.

| What gets flagged? | Original 40 | Quieter 200 |
|---|---:|---:|
| Half of eight issues | 4 | 4 |
| One in sixteen clean alerts | 32 ÷ 16 = 2 | 192 ÷ 16 = 12 |
| Chance of an issue given a flag | 4 ÷ 6 ≈ 67% | 4 ÷ 16 = 25% |

“Given a flag” means restrict attention to the flagged rows. That is a **conditional probability**. Working from how often the rule flags issues and clean alerts to the chance of an issue among the flags is **Bayes’ rule** in counts. A less common problem can sharply reduce precision even when the two flagging rates stay fixed. Ask how common the problem was in the supplier’s test population.

<details><summary>Where do F1, ROC and precision–recall curves fit?</summary>
<p>Give each correct find two points and each false alarm or miss one point in the denominator. With four finds, two false alarms and four misses, the <b>F1 score</b> is 8 ÷ (8 + 2 + 4) ≈ 57%. This combines precision and recall into one number. It carries no information about which mistake costs the bank more.</p>
<p>Imagine moving the minimum score for review, the <b>threshold</b>, until more alerts qualify. At the current cutoff the false alarm rate among the 32 clean alerts is 2 ÷ 32 = 6.25%. Plot that rate against recall at each cutoff to get a ROC curve, with false alarm rate on the horizontal axis. Plot precision against recall to get a precision–recall curve. Area under a curve (AUC) summarises many cutoffs. Operations still needs the result at six reviews.</p>
</details>

### What exactly are we asking the model to learn?

When an audit closes, we get a known answer, or **label**, for that alert. Learning from examples paired with answers is **supervised learning**. Predicting which of two categories applies is **classification**. Predicting how many dirhams an incident will cost is **regression**. Sorting by a score to fill the six places is **ranking**. A classifier can supply that score, but the biggest chance of an issue and the biggest expected loss need not belong to the same payment.

If audits disappear you can still group similar transfers or flag unfamiliar patterns. Finding structure without labels is **unsupervised learning**. An unfamiliar transfer could be a customer’s first perfectly legitimate payroll. An anomaly is a lead to investigate. You need a reviewed sample to know how often those leads are useful.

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

<details><summary>Could we fill the missing fields with a typical value?</summary>
<p>Replacing an unknown input with an estimate is <b>imputation</b>. For a missing amount, first check why it vanished. A median filled from training data can be a baseline for testing, but it could send a genuine large transfer to the back of the queue. Compare against referring missing amounts and measure mistakes separately. An unobserved audit answer is a missing label. Filling it with “clean” creates a verdict nobody made.</p>
</details>

Even after every selected case closes, a model trained on that queue would learn mostly about high amounts. An unreviewed small payment can still have an issue. If auditing everything is too expensive, draw a random sample outside the queue, retain its sampling probabilities and account for that design when estimating total misses. The simple totals below rely on full audit coverage.

## Build your first tree with eight closed alerts

Take a small practice sample where every answer has arrived. Four alerts had an issue. With no other information, you could give the next alert a score of 4 ÷ 8 = 50%. Then an analyst asks, “Was this a repeat notice?” Trace one new alert down the diagram before reading the rates.

<pre>Eight alerts, four issues
Was the notice repeated?
├─ No  →  one issue  among four alerts  →  1 ÷ 4 = 25%
└─ Yes →  three issues among four alerts →  3 ÷ 4 = 75%</pre>

This is a **decision tree**. The first question sits at the **root**. Each answer follows a **branch**. A group where we stop asking questions is a **leaf**. Its score is the share of training examples in that group with a confirmed issue. The future outcome helps us estimate that share during training. Tomorrow morning we only need the answer to the question.

### How does the tree learn which question to ask?

Try two questions on the same eight alerts. A 75% forecast for an actual issue misses by 1 − 0.75 = 0.25. For a clean alert it misses by 0.75 − 0 = 0.75. Square each difference so opposite mistakes cannot cancel and larger misses cost more. Average over **alerts**, giving a large group proportionally more weight. For binary outcomes this average is the **Brier score**.

- With no question every error has size 0.5. The average square is 0.5 × 0.5 = 0.25.
- After asking about repeats, six errors have size 0.25 and two have size 0.75. The sum is 6 × 0.0625 + 2 × 0.5625 = 1.5. Divide by eight to get 0.1875.
- If both groups still contain two issues out of four, you keep predicting 50%. That question buys nothing on these rows.

Now run the same test with **scikit-learn**, a Python library for fitting and evaluating models. Give [DecisionTreeClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.tree.DecisionTreeClassifier.html) one question at a time. Its default split criterion, Gini impurity, is twice the Brier score for these binary leaves. Doubling every option’s cost gives the same winner. A limit of `max_depth=1` lets the tree ask one question and stop.

`fit(X, outcomes)` learns from past examples. Capital `X` denotes a table of inputs, one alert per row. `predict_proba` then returns a column for each possible answer. Here `classes_` lists 0 and 1 in that order. Python numbers columns from zero, so `[:, 1]` means “every row, second column”, the chance of an issue. `brier_score_loss` checks the predicted probabilities against the audit answers.

**Predict a failure.** Suppose you gave the tree only the new-payee flag. Would it improve on guessing 50%? Run the comparison, then check which question you would offer the desk for a later trial.

```python
# Each position is the same alert across all three lists. 1 means yes, 0 means no.
outcomes = [1, 0, 0, 0, 1, 1, 1, 0]
repeat   = [0, 0, 0, 0, 1, 1, 1, 1]
new      = [0, 0, 1, 1, 0, 1, 1, 0]

from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import brier_score_loss

def try_question(answers):
    X = pd.DataFrame({"flag": answers})
    stump = DecisionTreeClassifier(max_depth=1, random_state=5).fit(X, outcomes)
    assert stump.classes_.tolist() == [0, 1], "Check which column represents an issue."
    probabilities = stump.predict_proba(X)[:, 1]
    rates = X.assign(score=probabilities).groupby("flag")["score"].mean().to_dict()
    return rates, brier_score_loss(outcomes, probabilities)

for name, answers in [("no split", [0]*8), ("repeat", repeat), ("new payee", new)]:
    print(name, try_question(answers))
```

**Change one thing.** Move the first alert to the repeat group by changing the first 0 in the `repeat` list to 1. Rerun the cell. Predict the two leaf rates. Why is a simple average of those two rates misleading now?

<details><summary>Check the two branches</summary>
<p>The no branch has zero issues in three. The yes branch has four in five. Averaging 0% and 80% gives 40% because it incorrectly gives the smaller group equal weight. Count the alerts instead. Three times zero plus five times 0.8 gives four expected issues across eight alerts, restoring 50%.</p>
</details>

A tree with one question is often called a **stump**. Asking another question inside a branch can reveal a pattern that depends on the first answer. A question that isolates one person could also give a perfect historical score and be useless tomorrow. In Workshop 06 you will limit branch sizes and test on later mornings.

<details><summary>What if the queue is for fraud or anti-money laundering?</summary>
<p>Agree on the label first. A customer disputing a payment, an analyst escalating an unusual pattern, and an investigation confirming wrongdoing are three different events. A model trained on historical escalations can reproduce who the team looked at. It cannot establish wrongdoing. Keep the decision to review separate from any decision to block or report. Check a sample outside the queue for cases a previous rule never selected.</p>
</details>

## Make the comparison fail safely

If the repeat queue catches three issues on Monday and the amount queue catches one, the gain is two. If both catch four on Tuesday, the gain is zero. Keep the pairs together. The average gain is (2 + 0) ÷ 2 = one extra issue per morning. To see how much a few particular mornings might sway that average, draw two days with replacement. You could get Monday twice, one of each, or Tuesday twice, giving averages of two, one or zero. Repeating that resampling is a **bootstrap**.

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

Two analysts are pulled away. You now have four slots. First run the supplied repeat rule. Then change the return value of `proposed` so that repeats still come first and new payees win ties within each group. Use the amount rule with four slots as the comparator throughout. Python compares a pair of values from left to right. Which flag should appear first? Check that your rule works even when a very large first notice competes with a small repeat. Explain why comparing to yesterday’s six-slot queue would confound staffing with ranking.

```python
def proposed(row):
    return row["repeat"]  # Short shift

gain, bounds = compare(proposed, slots=4)
print("Four slots", gain, bounds)
probe = [dict(id=i, amount=amount, repeat=repeat, new=new, segment="other")
         for i, (amount, repeat, new) in enumerate([
             (100, True, True), (200, True, False),
             (5000, False, True), (9000, False, False)
         ])]
ordered = queue(probe, proposed, 4)
if ordered[:2] != [0, 1]:
    print("Check which flag comes first and how you break a tie between repeats.")
elif ordered[2:] != [2, 3]:
    print("The same tie-break should work for first notices.")
else:
    print("Both tie-breaks passed. Did the extra rule change who received a review?")

assert len(queue(history[0], proposed, 4)) == 4
```

<details><summary>Check the short shift</summary><p>Return <code>(row["repeat"], row["new"])</code>. Python compares the first entry before the second. The original four-slot repeat rule finds 39 more issues than the four largest amounts. Adding the tie-breaker raises this gain to 48, with a daily interval of 0.53 to 1.08. At six slots the original repeat rule gains 63. Those totals have different review budgets.</p></details>

```python
metrics = dict(days=len(history), capacity=6, reviewed=len(reviewed),
               observed_labels=len(operational), pending_audits=len(rows)-len(early),
               total_issues=sum(audit.values()), baseline_hits=sum(audit[i] for i in reviewed),
               repeat_gain=compare(lambda r: r["repeat"])[0], four_slot_gain=gain)
```

<details><summary>Can we add the eventual audit result as a question if it gives a perfect tree?</summary>
<p>It explains every completed row, but the desk has to choose before the audit finishes. Check the time the field became available. For the same reason, an empty outcome on day 60 is still unknown.</p>
</details>

**Move on when** you can catch a broken join, fit a one-question tree, identify the issue column and compare two queues at the same capacity. Explain which labels are delayed and which will never arrive. In your note, decide which extract to release for model development and name the evidence you would request if the audit vanished. Defer any claim about prevented losses.

**Mental model.** Check what a row represents and who appears in the data before trusting a score. A later audit inside and outside the queue reveals which issues the rule found and missed.
