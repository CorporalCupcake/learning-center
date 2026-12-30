# Should the bank keep its model running in shadow?

You own the decision. Every morning the fictional bank uses the six largest payment alerts for investigation. The research service writes a parallel list of six that nobody acts on. Its independent audit closes within seven days. The operations lead sees more issues on the parallel list and wants to extend the pilot. Small firms appear on it much more often than before. Decide whether the extra discoveries justify another shadow run.

Keep the amount queue in service throughout. A shadow run incurs operating costs and exposes data to another system. Its selections do not themselves prevent losses or interrupt customers. Your concern is the burden that the proposed rule could impose if someone later acted on it.

## Agree on the gates before looking

Use the frozen development model below. Compare the original test period with days 132 through 161. Both windows have 30 mornings. On day 169 all audits for the second window are complete. Reserve days 169 through 198 for one independent replay after you freeze your choice.

The desk requires six unique selections per morning and deterministic replay. Only amount, new payee and repeat may enter the score. Measure the share of all alerts in each segment that would receive an unnecessary investigation, meaning a selection with no confirmed issue. Report how that share changes against the original model in the reference window. More than four percentage points of deterioration in either segment stops the proposal. This is a local tolerance for this exercise.

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from alerts import alert_frame, flags, review_mask, interval

train = alert_frame(1, 60)
model = LogisticRegression(tol=1e-8).fit(flags(train), train["issue"])
reference = alert_frame(95, 124)
shadow = alert_frame(132, 161)
intake = ["new", "repeat", "amount"]

def risk(inputs):
    return model.predict_proba(flags(inputs))[:, 1]
```

As in Workshop 07, the fit reproduces the original model using only days 1–60. Keep it fixed throughout. If you retrain on the shadow period now, you lose your comparison with the unchanged service.

The other gates require the lower end of the paired daily gain interval to exceed zero and projected incremental value to be positive. Treat the projection as a sensitivity case using AED 800 per distinct issue, 55% resolution and AED 95 per day for operating the model. Actual shadow expenditure is AED 2,850 for 30 days. No benefits accrue while staff ignore the list.

## Diagnose the change

Imagine 100 alerts from small firms. Yesterday 10 clean alerts entered the queue. Today 18 do. The burden rose from 10 per 100 to 18 per 100, an increase of **eight percentage points**. The number of unnecessary reviews rose by 8 ÷ 10 = 80% relative to the old count. Our four-point limit uses the first comparison. It counts all segment alerts in the denominator, including those outside the queue.

<details><summary>Could both groups improve while the overall rate gets worse?</summary>
<p>Try a separate example of 100 alerts per period with no fixed review quota. At first, 2 of 10 small-firm alerts and 9 of 90 other alerts receive unnecessary reviews. The group rates are 20% and 10%, with 11% overall.</p>
<p>Now the mix changes. We see 15 unnecessary reviews in 90 small-firm alerts and zero in 10 others. The group rates fell to 16.7% and 0%, yet the combined rate rose to 15%. More alerts came from the higher-rate group. This reversal is called <b>Simpson’s paradox</b>.</p>
<p>To isolate performance, apply the new rates to the original mix. The result is (10 × 15 ÷ 90 + 90 × 0) ÷ 100 ≈ 1.7%. Use the actual 15% to plan workload and the like-for-like result to investigate what changed. Check each segment against its own limit as well.</p>
</details>

### Is this the same failure as overfitting?

Suppose the old system marked a repeat only when a second notice arrived. A new feed might mark automatic retries too. You could spot the rise in flags at intake. To tell whether a flag still predicts an issue, you also need completed audits.

| Question | Evidence needed | First action |
|---|---|---|
| Did a complex rule fit yesterday’s accidents? | Compare training and fresh mornings from the same period | Simplify the model and rerun Workshop 06 |
| Did the mix of inputs change? | Repeat flags per 100 alerts, by segment and date | Inspect raw events and delivery times |
| Did the meaning of repeat change? | Issues per 100 repeats after outcomes mature | Compare like-for-like alerts and investigate the feed |

A shift in the input distribution is **data drift**. A change in how outcomes depend on inputs is **concept drift**. The two can occur together. A burst of repeats alone proves neither a broken feed nor a change in customer behaviour.

### Can two systems disagree on the very same payment?

Replay the AED 12,000 example. Imagine the live feed counts an automatic retry while the training extract excluded it. The payment and model weights are unchanged. Predict the direction of the score change.

```python
offline = pd.DataFrame([dict(amount=12_000, new=True, repeat=False)])
live = offline.assign(repeat=True)
print(f"Training definition {risk(offline)[0]:.1%} · live definition {risk(live)[0]:.1%}")
```

The score jumps from 13.1% to 57.9%. When the training pipeline and live service compute different inputs for the same event, the fault is called **training–serving skew**. You can test that today by replaying identical raw records through both paths. If both paths agree but today’s events look different, investigate drift. Retraining on yesterday’s extract alone leaves a live conversion error in place.

**Build a monitoring view.** [pandas groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html) lets us compute the same rates separately for small firms and other customers. Identify which signal you can compute immediately. Which needs a complete audit? The code separates what the model can see, `rows[intake]`, from what the monitoring team can use later. A Boolean value contributes one for true, zero for false. Its mean within a segment therefore gives the fraction of that segment’s alerts where the event happened.

For each day, an issue found only by the new queue adds one to the gain. An issue found only by the old queue subtracts one. The paired interval uses these daily totals. Before running, decide whether a positive gain would be enough to continue.

```python
def report(rows, score):
    model_list = review_mask(rows, score(rows[intake]))
    old_list = review_mask(rows, rows["amount"])
    assert model_list.groupby(rows["day"]).sum().eq(6).all()
    extra = rows["issue"] * (model_list.astype(int) - old_list.astype(int))
    gains = extra.groupby(rows["day"]).sum()
    unnecessary = model_list & rows["issue"].eq(0)
    by_segment = rows.assign(burden=unnecessary).groupby("segment")
    rates = by_segment[["repeat", "burden"]].mean().round(3)
    return int(gains.sum()), interval(gains.tolist()), rates

before = report(reference, risk)
after = report(shadow, risk)
for label, (gain, bounds, rates) in [("Reference", before), ("Shadow", after)]:
    print(label, "extra finds", gain, "daily interval", bounds)
    print(rates)
```

<details><summary>Check the alarm before changing the model</summary><p>Small-firm repeat frequency rises from 17.3% to 55.5%. The corresponding unnecessary selection rate moves from 9.9% to 18.1%, an increase of 8.2 percentage points. The other segment moves from 10.7% to 7.6%. Nineteen extra discoveries overall can coexist with a breached small-firm gate. A changed upstream definition of repeat is one hypothesis. Compare raw event IDs and ingestion times with the original feed before attributing the change to customer behavior.</p></details>

```python
def repeat_check(rows):
    small = rows.loc[rows["segment"] == "small"]
    repeated = small.loc[small["repeat"]]
    print(f"Repeats {len(repeated)}/{len(small)}",
          f"issues among repeats {repeated['issue'].sum()}/{len(repeated)}")

repeat_check(reference)
repeat_check(shadow)
```

Read the denominators out loud. The first rate asks how often the signal fires. The second asks what you would find when it fires. The second can change because the mix of other features changed, so inspect amounts and payee status before diagnosing the cause.

## Make an independent intervention

**Your diagnosis.** Engineering suggests ignoring every repeat until the feed is reconciled. Test that proposal by replacing the body of `candidate`. Use pandas `assign` to make a copy with the flag forced off for every row. Keep the fitted model and all other fields fixed. This tests removing the signal at scoring time. A refit with fewer inputs would be a separate experiment.

The checker supplies only the three allowed inputs. It deliberately tries to use a prohibited field, then compares the queue from repeated runs and perturbs the segment and audit fields outside the scoring table. Amount could still act as a proxy for business size. That is why the segment report remains necessary.

```python
def candidate(inputs):
    return model.predict_proba(flags(inputs))[:, 1]  # Your proposal

def check(score):
    replay = alert_frame(68, 77)
    masked = replay.assign(issue=1 - replay["issue"], segment="masked")
    original = score(replay[intake])
    assert np.array_equal(original, score(replay[intake])), "Scores changed on a repeat run."
    picked = review_mask(replay, original)
    replayed = review_mask(masked, score(masked[intake]))
    assert picked.equals(replayed), "An audit or segment change affected the queue."
    assert picked.groupby(replay["day"]).sum().eq(6).all()
    print("Passed replay checks")

try:
    check(lambda inputs: inputs["segment"] == "small")
except KeyError:
    print("Direct segment use blocked")
else:
    raise AssertionError("Check failed to reject a prohibited feature")
check(candidate)
development_gain, development_bounds, development_rates = report(shadow, candidate)
print("Development gain and daily interval", development_gain, development_bounds)
print(development_rates)
if np.array_equal(candidate(shadow[intake]), risk(shadow[intake])):
    print("You still have the original scores. Test a change before the holdout.")
```

<details><summary>Check the feed experiment before freezing your choice</summary>
<p>Use <code>return model.predict_proba(flags(inputs.assign(repeat=False)))[:, 1]</code>. The shadow comparison now finds 20 extra issues, up from 19. Check both segments before recommending the change. A larger gain on the data that suggested the fix is a reason to test it on fresh days.</p>
</details>

Record which choice you intend to test and why. If you have already seen the next period’s outputs, you can still practise the replay. You will need a fresh window to claim an independent evaluation.

## Open the holdout once

Freeze your proposal. Run the grader after the final independent audits have closed on day 205. The gate uses reported rates rounded to three decimals and the paired bootstrap interval rounded to two decimals. An unsuccessful result is a valid research outcome. If you modify your policy after seeing these results, label the window as development data and obtain another untouched period before making a new claim.

```python
def evaluate(score):
    check(score)
    holdout = alert_frame(169, 198)
    assert holdout["closed"].max() <= 205
    gain, bounds, rates = report(holdout, score)
    changes = (rates["burden"] - before[2]["burden"]).round(3).to_dict()
    daily_cost = 95
    days = holdout["day"].nunique()
    value = round(gain / days * .55 * 800 - daily_cost, 2)
    passes = bounds[0] > 0 and max(changes.values()) <= .04 and value > 0
    print(gain, bounds, changes, value, "Eligible for another shadow run", passes)
    return dict(days=days, capacity=6, gain=gain, low=bounds[0],
                high=bounds[1], small_change=changes["small"],
                other_change=changes["other"], projected_daily_net_aed=value,
                daily_cost_aed=daily_cost, eligible=passes)

metrics = evaluate(candidate)
```

<details><summary>Compare two defensible decisions after grading</summary><p>The unchanged score finds 15 extra issues in 30 days. The daily interval is 0.17 to 0.87 and projected net value is AED 125 per day. The small-firm burden rises by ten percentage points, so stop. A challenger forcing <code>repeat=False</code> gains 20 issues in development but loses one on the holdout. Its daily interval spans −0.40 to 0.33, projected net value is −109.67 and the other segment’s burden rises by 4.6 percentage points. That version also fails. An honest rejection protects the purpose of the holdout.</p></details>

Rollback here means suspending the parallel writer, preserving the versioned evidence for review and verifying that the live amount list is unchanged. A feed repair deserves a replay against frozen morning snapshots before you request fresh data. Even a passing result supports only another bounded shadow test. Evidence that review changes outcomes requires a separate intervention study.

<details><summary>Could removing the segment name guarantee equal review burdens?</summary>
<p>The scoring function can still respond to features distributed differently across segments. For example, a repeat flag that fires more often for small firms can push more of them into the queue. Measure the result after the change.</p>
</details>

**Rehearse a rollback.** Save the intake timestamps, input definitions, model version, threshold or slot rule and tie breaker together. Replay yesterday’s list from those records. If the release changes a list unexpectedly, Operations keeps the amount queue, Engineering checks the first differing step and the model owner records the decision. This shadow queue never triggers calls. A limited live rollout, sometimes called a **canary**, would affect a small group and requires its own approval and stop conditions.

**Move on when** you can brief the CTO on a stop or extension despite pressure from a favourable average. In your note, give your decision, the binding gate, a numerical result and the evidence needed to reopen the case. Defer live routing and any claim of customer benefit.

**Mental model.** Monitor what reaches the model, what it predicts and what the later audit reveals. A favourable average can conceal a costly change for one group.
