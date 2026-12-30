# Would changing the queue prevent enough losses to pay for itself?

The fictional bank has a learned queue that looks promising in historical replay. A director multiplies extra issues found by AED 800 and calls the result savings. Challenge that calculation by designing a trial where each morning gets only one policy. Your target is the change in unresolved issues across all 40 alerts when the desk switches queues and still investigates six cases a day.

Try shrinking the desk to one slot. The old rule would call A. The model would call B. If the call resolves B’s issue, the model team can report a success. But suppose calling A would also have resolved an issue. The total would still be one resolution under either policy. Now suppose A’s issue was impossible to resolve. The same success on B is worth one additional resolution.

The missing fact is what would have happened under the other choice. That unobserved alternative is the **counterfactual**. Finding an issue is a prediction task. Estimating the change caused by switching policies is a causal question. A better tree or a more accurate risk probability cannot answer it alone.

The bank cannot investigate a case twice under identical conditions. It could run the model silently alongside the amount rule to compare selections, but the unacted list would tell you little about what an investigator could have prevented. This is a simulated experiment with no payment actions.

<details><summary>Would you always call the higher-risk customer?</summary>
<p>Suppose A has a 60% chance of an issue and a call resolves only 10% of those issues. The chance of resolving one is 0.60 × 0.10 = 6%. B has a 30% chance but responds in half of those cases, giving 0.30 × 0.50 = 15%. With equal losses and no spontaneous resolutions in this example, B is the better call. You would need a comparison with no call to estimate the extra effect in practice.</p>
<p>A model explanation might tell you how much a repeat flag contributed to A’s score. It cannot tell you what would happen if you called A. Those claims need different evidence.</p>
</details>

## Specify the mechanism before looking at results

Reproduce the frozen model by fitting the same scikit-learn estimator on the same 60 training mornings. This lets you start in a fresh notebook. No trial outcomes may influence the fitted weights. Imagine a separate population of future mornings with a changed mix of repeat notices. The generator uses a separate block of day numbers to keep this simulation independent of the archive and the forthcoming shadow assessment. Treat its results as a design rehearsal.

For this experiment assume each unresolved issue is a distinct incident costing AED 800. Investigation resolves 55% of the issues it reaches. Both policies fill six slots at the same staffing cost. The model adds AED 95 per day in monitoring and support. Decide whether you would expand if the interval for daily net savings included a loss.

```python
import numpy as np
from random import Random
from statistics import mean
from sklearn.linear_model import LogisticRegression
from alerts import alert_frame, flags, review_mask

train = alert_frame(1, 60)
model = LogisticRegression(tol=1e-8).fit(flags(train), train["issue"])
loss = 800
daily_cost = 95
```

Imagine you had only the model team's logs. You could compare the rate of unresolved issues in reviewed alerts with that in unreviewed alerts. Predict the direction of the difference. Think about which alerts were most likely to have an issue before any investigation took place.

## Randomize a decision that consumes a shared resource

An individual alert winning a place displaces another. Randomizing each alert independently could ask staff to handle more than six cases. Instead, group adjacent mornings into pairs. Toss one coin per pair to decide which gets the current queue. The other gets the model. This balances the number of days in each arm and can absorb calendar effects shared by neighbors.

Keep every alert in the outcome count for its assigned day, including alerts staff never see. Assume a separate audit reveals all unresolved issues after follow-up. In an actual design, freeze the follow-up horizon and wait until both mornings have matured. If staff carry cases across days, assign whole shifts or weekends with a defensible gap between arms.

Think of a pair with six unresolved issues on the amount morning and four on the model morning. Subtract in that order to get +2. If the next pair gives 3 − 4 = −1, the average improvement is (2 − 1) ÷ 2 = 0.5 issue per policy day. Multiply by AED 800 to get AED 400 of gross benefit, then subtract AED 95 once to get AED 305. These two invented pairs show the arithmetic. A busy morning can favour either rule by chance, which is why we randomise and repeat.

First prepare both possible lists using the same scoring and tie-breaking rules as Workshop 06. The simulator below applies only the assigned list each morning. `review_mask` marks six selected rows per day. A separate random draw models whether review would resolve an issue. The two fixed random seeds let a colleague reproduce the assignment and the response draws independently.

```python
def run_day(day, policy, response):
    assert day[policy].sum() == 6
    outcomes = []
    for selected, issue in zip(day[policy], day["issue"]):
        resolved = selected and response.random() < .55
        outcomes.append((selected, int(issue and not resolved)))
    return outcomes

def trial(pairs):
    assign, response = Random(17), Random(24)
    rows = alert_frame(1001, 1000 + 2 * pairs)
    rows["old"] = review_mask(rows, rows["amount"])
    probabilities = model.predict_proba(flags(rows))[:, 1]
    rows["learned"] = review_mask(rows, probabilities)
    days = iter(group for _, group in rows.groupby("day"))
    reductions, model_log = [], []
    for pair in range(pairs):
        first, second = next(days), next(days)
        if assign.random() < .5:
            first, second = second, first
        control = run_day(first, "old", response)
        treatment = run_day(second, "learned", response)
        reductions.append(sum(y for _, y in control) - sum(y for _, y in treatment))
        model_log.extend(treatment)
    return reductions, model_log

reductions, log = trial(120)
for status in [True, False]:
    sample = [y for selected, y in log if selected == status]
    print("Reviewed", status, len(sample), round(mean(sample), 4))
print("First six differences", reductions[:6])
```

<details><summary>Diagnose the observational trap</summary><p>Under the model, 11.11% of the 720 reviewed alerts still have an issue against 7.84% of the other 4,080. The model deliberately directs staff toward higher initial risk. The simulation only allows review to improve an outcome or leave it alone. The observed gap therefore cannot measure the effect of review. Random assignment lets us compare two complete queue policies, while the effect of reviewing any one alert remains a different question.</p></details>

## Translate the paired differences into money

A positive difference of two means the amount-rule morning ended with two more unresolved issues. A negative difference counts against the model. Multiply the difference by the loss and subtract the daily incremental cost once. The comparison already includes the consequences for displaced alerts.

Use SciPy’s `bootstrap` to resample whole pairs 1,000 times. Pass one array of gains, one entry per pair. The trailing comma in `(gains,)` tells SciPy it has one sample. With `np.mean` as the statistic and `method="percentile"`, it reports the middle 95% of resampled mean daily values. Compare the first 20 pairs with the planned 120. Treat the early result as an illustration of variability. Choosing when to stop after seeing the sign would compromise this analysis.

```python
from scipy.stats import bootstrap

def value(differences, cost):
    gains = np.asarray(differences) * loss - cost
    result = bootstrap((gains,), np.mean, method="percentile", n_resamples=1000, rng=99)
    bounds = tuple(round(float(x), 2) for x in result.confidence_interval)
    return round(float(gains.mean()), 2), bounds

print("First 20 pairs", value(reductions[:20], daily_cost))
estimate, bounds = value(reductions, daily_cost)
print("All pairs", estimate, bounds)
print("Break-even operating cost", round(mean(reductions)*loss, 2))
```

## How much could the estimate move?

Suppose the same two queues were tested on a different set of 120 pairs. Would the result be exactly AED 91.67 again? Some mornings have more incidents than others. Even if the model stays fixed, the average gain changes with the mornings we happened to draw.

Keep three quantities separate.

| Question | Quantity to inspect |
|---|---|
| How different are individual pairs? | Standard deviation of the paired differences |
| How much could the estimated mean fluctuate across repeated trials? | Standard error of the mean |
| Which average savings are compatible with the data and assumptions? | A confidence interval for the mean |

Here the sample standard deviation is about 2.73 issues per pair. With 120 independent pairs, divide by √120 ≈ 10.95. The **standard error** is about 0.25 issue, or 0.25 × AED 800 ≈ AED 200. Averaging four times as many independent pairs would roughly halve it. Duplicating the same rows would add no information.

```python
from scipy.stats import sem

spread = np.std(reductions, ddof=1)  # Use the sample standard deviation.
standard_error = float(sem(reductions))

print(f"Spread across pairs {spread:.2f} issues · standard error of mean AED {standard_error * loss:.2f}")
print("Estimated net AED per day", estimate, "· approximate 95% bootstrap interval", bounds)
```

The interval runs from about AED −302 to +472 per day, so both a loss and a worthwhile gain are plausible. A **95% confidence interval** comes from a procedure intended to cover the true mean in about 95% of comparable repeated studies under its assumptions. The bootstrap here is approximate. To predict the outcome of a single future morning you would need to account for individual variation too.

## How surprising is the result if the queue changes nothing?

Return to the two example pairs, +2 and −1. Add a third pair with +3. The total improvement is 4. Imagine the choice of queue changed **no morning’s outcome**. In that world swapping the assignment coin within a pair only flips the sign of its difference. This precise starting claim is the **sharp null hypothesis**.

Three independent coins give eight equally likely assignments. Their signed totals, sorted, are −6, −4, −2, 0, 0, 2, 4 and 6. Four have magnitude at least 4. If we agreed to count surprises in either direction, the chance of a result this extreme or more extreme under the null is 4 ÷ 8 = 0.50. That is a **two-sided p-value**.

Now apply the same logic to the 120 actual pairs. Randomly flip signs within pairs, preserving each pair’s size of difference. Use the total number of issues as the statistic. Fixed fees belong in the investment calculation. They never changed the assignment coins.

SciPy’s [permutation_test](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html) has a trap here. The default treats samples as independent. For one list of paired differences, `permutation_type="samples"` swaps the two policy labels within each pair, flipping that difference’s sign. We count the **absolute** total, so both directions already count as surprising. `alternative="greater"` asks how often that magnitude is at least as large as the observed one.

**Test the setup.** Run the three-pair example first. If your procedure cannot recover 4 out of 8, pause before using it on 120 pairs. Try dropping `abs` from the statistic. Which surprising results would you stop counting? Restore the absolute value and rerun before continuing.

```python
from scipy.stats import permutation_test

def randomisation_test(differences, repeats=4_999):
    def magnitude(sample, axis):
        return abs(sample.sum(axis=axis))
    test = permutation_test((differences,), magnitude, permutation_type="samples",
                            alternative="greater", n_resamples=repeats, rng=7)
    return float(test.pvalue)

assert randomisation_test([2, -1, 3]) == .5, "Include equally extreme increases and decreases."
p_value = randomisation_test(reductions)
print("Observed difference", sum(reductions), "· two-sided p-value", round(p_value, 4))
```

<details><summary>Does a p-value near 0.36 mean a 36% chance the model does nothing?</summary>
<p>The direction of the question is reversed. We assumed the queue changed no outcomes and asked how often the assignment coins could produce a difference at least as large as 28 in either direction. About 36% of simulated assignments did. This result gives little reason to reject that assumption, and it leaves open meaningful gains or harm.</p>
<p>If we had agreed on a 5% significance threshold, we would reject only for a p-value at or below 0.05. Even a statistically significant reduction could be too small to pay the daily fee. A detectable change and a worthwhile one are separate requirements.</p>
</details>

<details><summary>Should we run more shuffles or collect more mornings?</summary>
<p>More shuffles make this simulated p-value more precise. More independent mornings can improve <b>statistical power</b>, the chance the planned test detects a particular real effect. Before collecting more, define the smallest gain worth acting on. Here AED 95 ÷ AED 800 ≈ 0.119 avoided issues per day just covers the fee. A sponsor may require more to justify a switch. Design the sample around that target and the observed variability.</p>
</details>

<details><summary>Does a system that learns from calls need reinforcement learning?</summary>
<p>Here we compare two frozen rules. Imagine instead that today’s call changes which cases return tomorrow and the system has to learn a sequence of actions from their later rewards. That is a potential <b>reinforcement learning</b> problem. A reward for issues found might encourage repeat calls on one unresolved incident. Specify the outcome over time and the actions the desk permits before considering such a system. Our fixed-policy trial answers the narrower question we actually have.</p>
</details>

## Challenge the operating case

A second team now requires an extra AED 120 per day for independent assurance. Before editing the next cell, calculate the largest additional daily charge the point estimate could absorb. Change `extra_cost` and test whether both ends of the interval move by the same amount. Then complete `net_positive` so it approves a trial expansion only when the entire interval is above zero. Would it approve a small positive average with a lower endpoint of zero? Does the answer depend on a change in model quality?

```python
extra_cost = 0
adjusted, limits = value(reductions, daily_cost + extra_cost)
assert abs(adjusted - (estimate - extra_cost)) < .01
print("Adjusted daily value and interval", adjusted, limits)

def net_positive(bounds):
    return None  # Replace with a decision using the interval.

test_intervals = [(-1, 8), (0, 8), (1, 8)]
decisions = [net_positive(pair) for pair in test_intervals]
if None in decisions:
    print("Set your release rule. Which endpoint protects the desk?")
else:
    assert decisions == [False, False, True], "A zero lower endpoint leaves break-even plausible."
    print("Release at revised cost", net_positive(limits))

metrics = dict(pairs=len(reductions), capacity=6, avoided=sum(reductions),
               randomisation_p_value=p_value, standard_error_aed=round(standard_error * loss, 2),
               daily_cost_aed=daily_cost, daily_net_aed=estimate,
               low_aed=bounds[0], high_aed=bounds[1], adjusted_net_aed=adjusted)
```

<details><summary>Reconcile the decision</summary><p>Use <code>return bounds[0] &gt; 0</code>. The lower endpoint is the first entry. This is the desk’s chosen decision rule. The first 20 pairs suggest a daily loss of AED 655. Across 120 pairs, the amount arm has 28 more unresolved issues. Gross daily benefit averages AED 186.67. After AED 95 in costs the estimate is AED 91.67 with a 95% interval from −301.67 to 471.67. Adding AED 120 shifts the estimate to −28.33 and the interval to −421.67 through 351.67. The number of issues is unchanged. Neither result establishes positive net savings.</p></details>

Before recommending more data collection, ask which uncertainty dominates. More pairs can narrow sampling uncertainty. They cannot establish an invented AED 800 loss or ensure that repeated alerts represent separate incidents. To price a real study, reconcile incident IDs, actual recoveries and staff effort before estimating the sample size for a useful minimum effect.

<details><summary>The model found two extra issues. Has it saved AED 1,600?</summary>
<p>That multiplication prices two incidents only if they are distinct, both losses would have occurred and the change in policy actually prevented both. Count unresolved incidents across everyone assigned to each policy and subtract the extra cost.</p>
</details>

**Move on when** you can defend the assignment unit, interpret the p-value and explain which values in the interval would justify switching. In your note, decide whether to fund further measurement at the revised cost and identify the assumption most likely to overturn your decision. Defer any promise of realized savings.

**Mental model.** Compare whole policies when every extra call displaces another one. Randomisation helps test whether the policy changes outcomes, while the size and uncertainty of the net benefit guide the decision.
