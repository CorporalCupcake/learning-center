# Can a learned ranking earn six places on tomorrow’s queue?

You have a complete audit of 60 mornings at the fictional bank. Fit a model that gives each payment alert a probability of containing an issue. Operations wants six names a day. The research team wants to know whether an apparent 30% risk actually means about three issues per ten similar alerts. You will need different tests for those two requests.

First, trace one alert through a tree and a weighted score. Then choose which failure to fix, fit a challenger of your own and brief the CTO. You can pause after the first comparison and pick up with the repair.

## Draw the boundaries before training

Use days 1 through 60 for learning, 68 through 87 for development checks and 95 through 124 for the final comparison. Each gap lets seven days of audit results arrive before the next decision. A random split could put tomorrow’s audit in the training file for yesterday’s decision. Hold the final scores back until the policy is fixed.

## What does the score mean for one payment?

Suppose 2 out of 10 comparable alerts have issues. That gives a probability of 2 ÷ 10 = 0.20. Compare issues with **clean alerts** instead and you get 2 ÷ 8 = 0.25, or one issue for every four clean alerts. This second ratio is called the **odds**. To return to probability, count the one issue among all five alerts.

Suppose a repeat notice doubles those odds. Now we have two issues for four clean alerts. The probability becomes 2 ÷ 6, about 33%. Doubling the odds changed a 20% chance to 33%. That is why we need to know which quantity a model changes.

We can turn multiplication into addition by taking the natural logarithm of the odds. In this example log(0.25) is about −1.386. Doubling the odds adds log(2), about 0.693. The result is −0.693, the log of 0.5. Python’s `exp` undoes this logarithm. The model that learns these additions is **logistic regression**. It fits a numerical score, the log odds, to estimate the probability of a category. That is why a model with “regression” in its name can serve as a classifier.

<details><summary>How does the model convert a score to a probability?</summary>
<p>Let z be the score in log odds. Undo the logarithm to get odds exp(z). Imagine exp(z) issues per one clean alert. The fraction of issues is exp(z) divided by the total, exp(z) + 1. Divide the top and bottom by exp(z). The top becomes 1. The bottom becomes 1 + exp(−z). At z = 0 the odds are one to one, giving probability ½.</p>
</details>

Each morning fact used by the model is a **feature**. A new payee with a repeat notice for AED 12,000 has three inputs. The new-payee and repeat flags are on. The large-payment flag is off because the amount is below AED 40,000. Its inputs are therefore 1, 1, 0. A fitted model starts with one baseline score, called the **intercept**, then adds a learned **weight** for each flag that is on.

## Fit the model and challenge a prediction

The desk sends two versions of this alert. Only one shows a repeat. Should we expect the same probability? Which input would you inspect if both results came out identical?

`alert_frame` loads the synthetic archive into a pandas table. `flags` selects the two intake flags and derives the large-amount flag, always in the same order. As in Workshop 05, `X` holds the inputs. Lowercase `y` holds the answers used in training. Check the columns and dates yourself before fitting.

```python
import numpy as np
import pandas as pd
from alerts import alert_frame, flags, review_mask, interval

train = alert_frame(1, 60)
valid = alert_frame(68, 87)
X = flags(train)
y = train["issue"]
print(X.head(3))
assert list(X.columns) == ["new", "repeat", "large"]
assert train["closed"].max() < valid["day"].min()
assert valid["closed"].max() < 95
```

[LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) creates an unfitted classifier. `fit` learns the intercept and weights. Scikit-learn exposes learned values as `intercept_` and `coef_`. Limiting the solver tolerance to `1e-8` asks it to converge closely, useful when reproducing a workshop. For each new alert, `predict_proba` applies the fitted model without changing it.

```python
from sklearn.linear_model import LogisticRegression

model = LogisticRegression(tol=1e-8).fit(X, y)
print("Intercept", model.intercept_.round(3))
print("Weights", dict(zip(X.columns, model.coef_[0].round(3).tolist())))
print("Class order", model.classes_)
assert model.classes_.tolist() == [0, 1]

example = pd.DataFrame({"new": [True, True], "repeat": [True, False],
                        "amount": [12_000, 12_000]})
print(flags(example).assign(issue_probability=model.predict_proba(flags(example))[:, 1]))
```

<details><summary>Trace the first score and diagnose the second</summary>
<p>For the repeat, start near −3.174, add 1.285 and 2.206, and add zero for the amount. The score is about 0.317 in log odds. Undo the logarithm to get odds of 1.37. Dividing 1.37 by 2.37 gives about 57.9%. Turn off the repeat and the score falls to about −1.89, or 13.1% probability. If the direction surprises you, check the input rows and the class order first.</p>
<p>Try AED 40,000 and 40,001 with both other flags fixed. Our input changes at that boundary because we supplied a binary question. A one-dirham difference inside the same band makes no difference to this model.</p>
</details>

<details><summary>What did fit actually optimise?</summary>
<p>On an alert with an issue, assigning a 40% chance incurs about 0.92 points of loss while 1% incurs about 4.61. These are the negative natural logarithms of 0.40 and 0.01. For a clean alert use the probability of being clean. This <b>log loss</b> makes a confident wrong answer expensive. Our classifier balances it against a penalty on large weights.</p>
<p>Each small change to a weight may raise or lower the loss. The collection of slopes is the <b>gradient</b>. Moving in the opposite direction to lower loss is gradient descent. The default solver here uses gradients and estimates of curvature to choose updates. If it struggles, check convergence warnings and the size of your inputs. Replacing the flag by raw dirhams puts 12,000 beside ones and zeros. A scaler fitted only on training rows can place those quantities on comparable scales.</p>
</details>

## Let the tree choose the questions

In Workshop 05 you offered a tree one question at a time. Offer all three together. A repeat separates 142 issues in 1,982 first notices from 157 in 418 repeats. That gives 7.2% versus 37.6%. New payee and large amount produce weaker first splits. A tree chooses a useful split at the current branch and then asks what helps within each resulting group. That local choice is called a **greedy split**.

Allow at most two questions per path with `max_depth=2`. Require at least 40 training examples in every leaf with `min_samples_leaf=40`. These are settings we choose, called **hyperparameters**. `random_state` makes tie-breaking repeatable. In `export_text` a binary flag at or below 0.5 means no. The printed weights count clean alerts then issues at the leaf.

**Predict a disagreement.** Could a tree call every alert “clean” and still rank the six most promising cases? Trace the two AED 12,000 inputs. Compare `predict`, which picks a class, with the issue column of `predict_proba`.

```python
from sklearn.tree import DecisionTreeClassifier, export_text

tree = DecisionTreeClassifier(max_depth=2, min_samples_leaf=40, random_state=6)
tree.fit(X, y)
print(export_text(tree, feature_names=list(X.columns), show_weights=True))
print("Classes", tree.predict(flags(example)))
print("Chances", tree.predict_proba(flags(example))[:, 1].round(3))
```

<details><summary>Which branch do you reach?</summary>
<pre>Repeat notice?
├─ No   → New payee?
│         ├─ No   → 45 / 1,379 =  3.3%
│         └─ Yes  → 97 /   603 = 16.1%
└─ Yes  → New payee?
          ├─ No   → 104 / 309  = 33.7%
          └─ Yes  →  53 / 109  = 48.6%</pre>
<p>The repeat reaches 53 issues out of 109. The second alert reaches 97 out of 603. Every leaf has a majority of clean cases, so every class prediction is zero. Sorting those zeros leaves every decision to the amount tie-breaker. The probabilities retain useful differences. The tree never consulted the amount flag.</p>
</details>

## Compare the policies at six slots

Suppose a single day contains the 12 highest scores this month. Reviewing the best 120 monthly scores might select all 12, violating the six-place limit. The supplied `review_mask` orders scores within each day, breaking ties by amount then arrival. It returns one yes or no per alert. `.loc` selects the rows marked yes. Check that each day has six, then count the issues staff would find. Also check the Brier error across **all** alerts so a useful queue cannot hide poor probability estimates.

```python
from sklearn.metrics import brier_score_loss

def assess(rows, scores):
    picked = review_mask(rows, scores)
    assert picked.groupby(rows["day"]).sum().eq(6).all()
    found = int(rows.loc[picked, "issue"].sum())
    error = brier_score_loss(rows["issue"], scores)
    return round(float(error), 4), found

tree_brier, tree_hits = assess(valid, tree.predict_proba(flags(valid))[:, 1])
probabilities = model.predict_proba(flags(valid))[:, 1]
print("Brier error and issues found in 120 reviews")
print("Tree classes only", assess(valid, tree.predict(flags(valid))))
print("Tree probabilities", tree_brier, tree_hits)
print("Logistic probabilities", assess(valid, probabilities))
```

<details><summary>What would change your recommendation?</summary>
<p>Ranking by tree classes finds 23 issues. Both sets of probabilities find 42. The tree’s Brier error is 0.0896 against 0.0905 for logistic regression. That small difference over 20 mornings is weak evidence for choosing a winner. The later trial uses the preselected logistic model so each workshop tests the same policy.</p>
</details>

**A good place to pause.** Sketch why a tree that always predicts the same class can still rank some alerts ahead of others. If you can point to the two different probabilities and explain what the review team gains, you’re ready to investigate which features it needs.

## Should we keep a second large-payment flag?

An AED 41,000 alert trips both our desk’s large-payment flag and a second team’s identical flag. Imagine each adds 0.3 to the score. One could add 0.1 and the other 0.5 and every prediction would stay the same. The data cannot tell you which team deserves the credit.

When a weighted combination of other inputs reproduces one input exactly or nearly so, we have **multicollinearity**. A useful clue is **Pearson correlation**, a number from −1 to 1 measuring how closely two varying inputs follow a straight line. Values near either end merit a look. Workshop 18 shows how the sign and scale affect interpretation. Exact copies have correlation 1 when they vary. Near-copies can make individual weights sensitive to a handful of rows even if the combined predictions are stable. A model’s weight is not a causal effect.

A different proposal is to add a flag that is true only when a new payee **and** a repeat appear together. Creating an input like this is **feature engineering**. The existing model adds two effects. This **interaction** lets it learn an extra adjustment when both are present. The symbol `&` combines the two conditions row by row.

**Your investigation.** Run once with identical cutoffs, then change only `second_cutoff` to 39,500. Which alerts can now distinguish the flags? Look at the fitted weights, the error on later mornings and the issues found. Choose a feature set for the next pilot before opening the check. A changed coefficient alone cannot decide this.

```python
def feature_table(rows, cutoff):
    return flags(rows).assign(second_large=rows["amount"].gt(cutoff),
                              new_repeat=rows["new"] & rows["repeat"])

second_cutoff = 40_000
development = feature_table(train, second_cutoff)
later = feature_table(valid, second_cutoff)
print("Training correlation", development["large"].corr(development["second_large"]))
base = ["new", "repeat", "large"]
for fields in [base, base + ["second_large"], base + ["new_repeat"]]:
    trial_model = LogisticRegression(tol=1e-8).fit(development[fields], y)
    forecasts = trial_model.predict_proba(later[fields])[:, 1]
    print(dict(zip(fields, trial_model.coef_[0].round(3).tolist())), assess(valid, forecasts))
```

<details><summary>Keep, drop or constrain the weights?</summary>
<p>At 40,000 the original coefficient of 0.553 becomes two weights near 0.281. Scikit-learn penalises large weights by default. Sharing the effect between two copies reduces the sum of squared weights, so even the combined effect can move slightly. This penalty is a form of <b>regularisation</b>. It stabilises a fit without identifying two distinct effects.</p>
<p>At 39,500 the flags disagree only for amounts above 39,500 through 40,000. Training correlation is about 0.966. The weights shift again, yet the later queue still finds 42 issues. Drop the duplicate for simplicity here. A correlated feature with a separate operational meaning and repeatable benefit might deserve to stay. Test it on later periods and compare a stronger penalty by reducing the classifier’s <code>C</code> setting.</p>
<p>The interaction improves later Brier error from 0.0905 to 0.0893 but still finds 42. Keep the simpler ranking for the agreed trial. For a probability-based decision, check that improvement across more dates. Reject any feature built from tomorrow’s confirmed status even if it wins every comparison. That is leakage from the future. A correlation cutoff cannot detect it reliably.</p>
</details>

## When a near-perfect training score should worry you

Imagine two repeat alerts for new payees. The one for AED 12,000 happened to have an issue. The one for AED 12,001 happened to be clean. A tree can create a branch at AED 12,000 and give the first a probability of 100% and the second 0%. It has explained both rows perfectly. Would you let a difference of one dirham decide tomorrow’s queue? What evidence would justify that jump?

Now compare three ways to learn from the same 60 mornings. Keep the next 20 mornings separate. The **training** scores describe the very examples used to learn the answers. **Validation** scores describe other mornings we use to choose the design. The final test period stays closed until that choice is fixed.

For a fair test of tree flexibility, give all three comparators the same two flags and the amount in dirhams. A `DummyClassifier` with strategy `prior` gives everyone the training issue rate. A shallow tree can ask two questions. A third tree can keep trying amount thresholds until a leaf has just one alert. The threshold is learned from the data. Check which model wins if the supplier shows only training errors, then look at the next 20 mornings.

```python
from sklearn.dummy import DummyClassifier

columns = ["new", "repeat", "amount"]

def compare_fit(minimum):
    models = {
        "One group": DummyClassifier(strategy="prior"),
        "Two questions": DecisionTreeClassifier(max_depth=2, min_samples_leaf=40, random_state=6),
        "Amount splits": DecisionTreeClassifier(min_samples_leaf=minimum, random_state=6),
    }
    report = {}
    for name, candidate in models.items():
        candidate.fit(train[columns], y)
        training_scores = candidate.predict_proba(train[columns])[:, 1]
        later_scores = candidate.predict_proba(valid[columns])[:, 1]
        old_error, _ = assess(train, training_scores)
        later_error, found = assess(valid, later_scores)
        report[name] = old_error, later_error, found
    return report

tiny = compare_fit(1)
print(pd.DataFrame(tiny, index=["Train error", "Later error", "Later hits"]).T)
```

### Read across a row, then compare rows

The one-group model has similar error on both periods. That alone sounds reassuring. But it gives a repeat and a first notice the same score, even though the training data already separated them. Adding two questions improves **both** errors and finds 19 more issues at the same workload. Missing a pattern the model could use is **underfitting**. A rigid rule, missing inputs or stopping training too early can cause it. More copies of the same rows cannot give a constant model the ability to distinguish alerts.

The very detailed tree looks almost perfect on rows it has seen. On later mornings its error more than doubles relative to the two-question tree. It finds 16 fewer issues while staff still spend 120 slots. The tree treated chance differences between tiny groups as repeatable evidence. Learning those idiosyncrasies at the expense of new cases is **overfitting**. Extra flexibility, few observations per group or repeatedly choosing the winner on the same validation set can all contribute.

### Repair the cause and rerun the comparison

For the rigid model we already tested a repair by allowing two useful questions. For the detailed tree keep the same inputs and increase the minimum group size. Predict which error may get **worse** even if the repair works.

```python
minimum = 40  # Try 5, 20 or 80. Keep the later test period closed.
repaired = compare_fit(minimum)
old_error, old_later, old_hits = tiny["Amount splits"]
new_error, new_later, new_hits = repaired["Amount splits"]
print("Training error, later error and later hits", repaired["Amount splits"])
print("Change in later hits at the same capacity", new_hits - old_hits)
if new_later < old_later and new_error > old_error:
    print("Less precise on old rows, more accurate on later rows. Check whether the queue also improved.")
elif new_later >= old_later:
    print("No improvement in later probability error. Check the leaf sizes and the period used.")
```

At 40 the training error rises from 0.0008 to 0.0885. Later error **falls** from 0.1903 to 0.0931 and finds rise from 26 to 36. The two-question tree still finds 42. A repair can help without justifying the extra complexity. The minimum of 40 is a trial setting for this example. Choose it on development data, then check the final choice on a fresh period.

| What you observe | What to investigate | One change to test |
|---|---|---|
| Weak on both periods versus a credible alternative | Underfitting, unreliable labels or missing information | Verify the labels, then add one useful feature or allow a deeper split |
| Excellent on training and weak on comparable new cases | Overfitting or accidental access to future information | Remove future fields, cap depth, require larger leaves or gather more independent cases |
| Good on both periods, then performance drops after a feed change | The operating conditions may have changed | Compare input definitions, dates and outcomes before retraining |

The first two patterns are clues. Neither proves the cause. A prediction that secretly reads tomorrow’s audit is **leakage**. Repeatedly splitting on a legitimate amount until each old alert has its own answer is overfitting. Shallow trees cannot make tomorrow’s audit available at decision time.

### Would the same customer get a different score after retraining?

Take a nearby amount, AED 12,020. Keep a repeat and new payee fixed. Fit once using the first 30 mornings and once using the next 30. Predict which model will change most. Neither fit sees the later validation or test periods.

```python
def refit(start):
    rows = alert_frame(start, start + 29)
    same_alert = pd.DataFrame([dict(new=True, repeat=True, amount=12_020)])
    predictions = []
    for size in (1, 40):
        fitted = DecisionTreeClassifier(min_samples_leaf=size, random_state=6)
        fitted.fit(rows[columns], rows["issue"])
        predictions.append(float(fitted.predict_proba(same_alert)[0, 1]))
    return rows["issue"].mean(), *predictions

for start in (1, 31):
    overall, small, large = refit(start)
    print(f"Start day {start:2} · one group {overall:.1%} · tiny {small:.1%} · larger {large:.1%}")
```

The tiny leaves take the very same alert from 100% to 0%. Requiring 40 observations gives 50.8% and 39.0%. Sensitivity to which examples happened to be sampled is the idea behind **variance**. A constant model barely moves but can systematically underestimate risk for repeat notices. A persistent gap between the average prediction across training samples and the true target is **bias**. Two fits illustrate instability. They cannot tell us the true risk.

Limiting flexibility to help on new cases is called **regularisation**. For trees try a depth limit or larger leaves. For logistic regression one option is to add a cost for large weights. Too much restraint can return us to underfitting. The minimum leaf size is a **hyperparameter**, a setting we choose using validation, while the risk within each leaf is learned from training examples.

## Your build · Can a forest earn the extra complexity?

Imagine three trees estimate 20%, 40% and 30% for one alert. Averaging gives 30%. If each tree uses a resampled training set and tries a random subset of features at each split, their individual errors may partly cancel. This is a **random forest**. Trees that all rely on the same broken input can still fail together.

**Your brief.** The CTO will consider replacing the logistic model only if your challenger finds more issues at six places a day without a worse Brier score. Write the body of `forest_scores`. Fit `RandomForestClassifier` with 50 trees (`n_estimators`), at least 40 alerts per leaf and `random_state=6`. Reuse `flags` for both tables. Training includes `issue`. Incoming alerts have only intake fields. Return a one-dimensional array with each alert’s issue probability in the original order.

```python
from sklearn.ensemble import RandomForestClassifier

def forest_scores(training, incoming):
    return None  # Your forest
```

Run this check after each edit. The extra case reverses which flag values predict issues in a synthetic training set. A frozen global model would miss that change. If you get a shape error, compare the number of scores with the number of incoming rows.

```python
incoming = valid[["new", "repeat", "amount"]]
forest_output = forest_scores(train, incoming)
independent_fit_checked = False
if forest_output is None:
    print("Write the fit and scoring steps, then rerun both cells.")
else:
    scores = np.asarray(forest_output)
    assert scores.shape == (len(valid),), "Select just the issue column."
    assert np.all((0 <= scores) & (scores <= 1)), "Return probabilities."
    assert np.any((scores > 0) & (scores < 1)), "Use predict_proba, check the class order."
    probe = pd.DataFrame({"new": [False, False], "repeat": [False, True],
                          "amount": [12_000, 12_000]})
    synthetic = pd.concat([probe] * 200, ignore_index=True)
    for outcomes, expected in [([0, 1], [0, 1]), ([1, 0], [1, 0])]:
        labelled = synthetic.assign(issue=outcomes * 200)
        actual = forest_scores(labelled, probe)
        assert np.allclose(actual, expected), "Fit on the supplied labels and keep row order."
    independent_fit_checked = True
    print("Brier and issues found · forest", assess(valid, scores))
    print("Brier and issues found · logistic", assess(valid, probabilities))
```

**Pitch it to the CTO.** In two sentences, name what you built, the capacity it respects, the evidence for keeping or replacing the simpler model and the next risk to test.

<details><summary>Worked implementation and decision check</summary>
<pre>def forest_scores(training, incoming):
    forest = RandomForestClassifier(n_estimators=50, min_samples_leaf=40, random_state=6)
    forest.fit(flags(training), training["issue"])
    return forest.predict_proba(flags(incoming))[:, 1]</pre>
<p>In this replay the forest finds 39 issues in 120 reviews. The logistic model finds 42 at the same staffing level and has a slightly lower Brier error. Keep the simpler model for the planned trial. That result says what we can defend on these 20 mornings. It gives no guarantee about other desks or future periods.</p>
</details>

A different approach, **gradient boosting**, builds trees in sequence. Each new tree tries to correct errors the previous ensemble still makes. Too many rounds can chase noise. Compare on the same mornings before paying for either approach.

## Test the numbers and the workload

A score can rank the right alerts first but still overstate the risk. If 50 of 100 alerts scored at 30% have issues, the bank would budget for 30 and face 50. Agreement between predicted probabilities and observed frequencies on similar cases is called **calibration**.

Group validation alerts by predicted risk below 10%, from 10% to below 30%, and at least 30%. Compare the average prediction in each band with the observed fraction of issues. The Brier score averages the squared gap between each predicted probability and the zero or one outcome. Lower is better on the same alerts.

The desk proposes to investigate everything at or above 25%. Before printing the workload, decide what would happen on a morning with twelve qualifying alerts. Six people can be served even if twelve qualify. A capacity rule needs an ordering and a way to resolve ties.

```python
def calibration(scores):
    bands = pd.cut(scores, [0, .1, .3, 1.01], right=False,
                   labels=["Below 10%", "10% to below 30%", "30% or higher"])
    summary = valid.assign(score=scores).groupby(bands, observed=True)
    print(summary.agg(alerts=("issue", "size"), predicted=("score", "mean"),
                      observed=("issue", "mean")).round(3))
    return brier_score_loss(valid["issue"], scores)

def workload(threshold):
    counts = valid.assign(qualifies=probabilities >= threshold).groupby("day")["qualifies"].sum()
    return int(counts.min()), int(counts.max()), int(counts.gt(6).sum())

print("Brier", round(calibration(probabilities), 4))
print("Minimum, maximum, overloaded days", workload(.25))
```

The highest band averages about 55% predicted and 43% observed across only 60 alerts. That gap warrants another check on fresh data before using the probabilities to price interventions. Try thresholds of 25% and 40%. On how many mornings would your staffing plan fail? For the final comparison Operations insists on the top six daily, including on quiet days.

## Break calibration without changing the queue

The supplier wants to replace every probability by its square. A score of 50% becomes 25%. Before running, decide whether any alert will leave the top six. Then try `np.sqrt(probabilities)`. Which report would catch the change?

```python
stretched = probabilities ** 2
print("Stretched Brier", round(calibration(stretched), 4))
assert review_mask(valid, probabilities).equals(review_mask(valid, stretched))
```

<details><summary>Explain the replay test</summary>
<p>Squaring preserves the order of probabilities. Every selected ID stays the same even as Brier error worsens from 0.0905 to 0.1013. A square root preserves the order too. Replacing the scores with <code>1 - probabilities</code> reverses the ranking and fails the assertion. A rank test alone cannot validate a numerical probability.</p>
</details>

## Open the later mornings once

Read the confusion matrix carefully. Scikit-learn puts actual outcomes in rows and selections in columns. We explicitly list class 1 first. The top right entry counts real issues left out. Which number tells you how many reviews were unnecessary?

Compare both queues at six slots using the same alerts each day. The local helper ranks larger scores first and uses amount then arrival order for ties. It resamples paired daily gains to estimate a 95% interval for the mean gain under independent mornings. A wide interval could include disappointing outcomes even when the overall count looks attractive.

```python
from sklearn.metrics import confusion_matrix, precision_score, recall_score

test = alert_frame(95, 124)
picked = review_mask(test, model.predict_proba(flags(test))[:, 1])
baseline = review_mask(test, test["amount"])
actual = test["issue"]
found = int(actual[picked].sum())
positives = int(actual.sum())
diff = (actual * (picked.astype(int) - baseline.astype(int))).groupby(test["day"]).sum()
low, high = interval(diff.tolist())
print("Extra issues per day", round(diff.mean(), 2), (low, high))
print("Actual rows 1, 0 · selected columns 1, 0")
print(confusion_matrix(actual, picked, labels=[1, 0]))
print("Precision and recall", precision_score(actual, picked), recall_score(actual, picked))
assert picked.groupby(test["day"]).sum().eq(6).all()

metrics = dict(days=len(diff), independent_fit_checked=independent_fit_checked, capacity=6, validation_tree_hits=tree_hits,
               validation_tree_brier=tree_brier, tiny_leaf_hits=old_hits,
               minimum_leaf_size=minimum, revised_leaf_hits=new_hits, baseline_hits=int(actual[baseline].sum()),
               model_hits=found, positives=positives, missed=positives-found,
               gain_low=low, gain_high=high, overloaded_days=workload(.25)[2])
```

<details><summary>Reconcile both denominators</summary><p>The model finds 55 issues in 180 reviews against 28 for the amount rule. Its precision is 30.6%. It finds 55 of 138 confirmed issues, giving 39.9% recall and 83 misses. The extra 27 finds equal 0.90 per day with a bootstrap interval of 0.43 to 1.37. This interval describes variation across days with the fitted model fixed. It excludes retraining uncertainty.</p></details>

**How could higher accuracy make the desk worse?** Calling all 1,200 alerts clean would get 1,200 − 138 = 1,062 right, or 88.5% accuracy. Treating the six daily selections as positives gives 180 − 55 = 125 false positives and 138 − 55 = 83 misses. That leaves 992 correct, or 82.7% accuracy, while finding 55 issues. A manager rewarded solely for accuracy would have an incentive to close the queue.

<details><summary>Both models found 42 issues. Can you conclude that both give trustworthy probabilities?</summary>
<p>You have evidence about the yield at six slots. A score of 0.5 and its square, 0.25, can produce exactly the same queue. To judge a claim of 50% risk, group similar forecasts and count how often issues actually occur on later mornings.</p>
</details>

**Move on when** you can fit the forest from intake fields, defend or reject the extra complexity, diagnose the one-group and tiny-leaf models, choose a repair for each and explain why a better queue can still have unreliable probabilities. In your note, choose a ranking rule and say whether you would let the desk use its probabilities to budget losses. Defer that use until you have checked calibration and what investigation changes.

**Mental model.** Too little flexibility misses repeatable differences, while too much can preserve accidents of the sample. Change one constraint and judge the repair by probability error and useful reviews on fresh mornings.
