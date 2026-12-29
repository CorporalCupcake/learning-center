# Should the bank keep its model running in shadow?

You own the decision. Every morning the fictional bank uses the six largest payment alerts for investigation. The research service writes a parallel list of six that nobody acts on. Its independent audit closes within seven days. The operations lead sees more issues on the parallel list and wants to extend the pilot. Small firms appear on it much more often than before. Decide whether the extra discoveries justify another shadow run.

Keep the amount queue in service throughout. A shadow run incurs operating costs and exposes data to another system. Its selections do not themselves prevent losses or interrupt customers. Your concern is the burden that the proposed rule could impose if someone later acted on it.

## Agree on the gates before looking

Use the frozen development model below. Compare the original test period with days 132 through 161. Both windows have 30 mornings. On day 169 all audits for the second window are complete. Reserve days 169 through 198 for one independent replay after you freeze your choice.

The desk requires six unique selections per morning and deterministic replay. Only amount, new payee and repeat may enter the score. Measure the share of all alerts in each segment that would receive an unnecessary investigation, meaning a selection with no confirmed issue. Report how that share changes against the original model in the reference window. More than four percentage points of deterioration in either segment stops the proposal. This is a local tolerance for this exercise.

```python
from alerts import batches, queue, hits, interval
from statistics import mean
from math import exp

def risk(r):
    z = -3.01401 + 1.14449*r["new"] + 2.07723*r["repeat"] + .40077*(r["amount"] > 40000)
    return 1 / (1 + exp(-z))

amount = lambda r: r["amount"]
reference = list(batches(95, 124))
shadow = list(batches(132, 161))
```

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
offline = dict(amount=12_000, new=True, repeat=False)
live = dict(offline, repeat=True)
print(f"Training definition {risk(offline):.1%} · live definition {risk(live):.1%}")
```

The score jumps from 13.4% to 55.2%. When the training pipeline and live service compute different inputs for the same event, the fault is called **training–serving skew**. You can test that today by replaying identical raw records through both paths. If both paths agree but today’s events look different, investigate drift. Retraining on yesterday’s extract alone leaves a live conversion error in place.

Read the report function before running it. Identify which monitoring signal can be computed immediately at intake. If pending outcomes were filled with zero, how would that change the apparent number of unnecessary reviews? The printed order is total extra issues, interval for daily gain, repeat frequency by segment and unnecessary selections per alert by segment.

```python
def report(days, score):
    extra, burden = [], {"small": 0, "other": 0}
    exposure = dict.fromkeys(burden, 0)
    flags = dict.fromkeys(burden, 0)
    for day in days:
        base = queue(day, amount)
        ids = queue(day, score)
        assert len(set(ids)) == 6
        extra.append(hits(day, ids) - hits(day, base))
        for r in day:
            group = r["segment"]
            exposure[group] += 1
            flags[group] += r["repeat"]
            burden[group] += r["id"] in ids and not r["issue"]
    rates = {g: round(flags[g]/exposure[g], 3) for g in exposure}
    unnecessary = {g: round(burden[g]/exposure[g], 3) for g in exposure}
    return sum(extra), interval(extra), rates, unnecessary

before = report(reference, risk)
after = report(shadow, risk)
print("Reference", before)
print("Shadow", after)
```

<details><summary>Check the alarm before changing the model</summary><p>Small-firm repeat frequency rises from 17.3% to 55.5%. The corresponding unnecessary selection rate moves from 9.9% to 18.1%, an increase of 8.2 percentage points. The other segment moves from 10.7% to 7.6%. Nineteen extra discoveries overall can coexist with a breached small-firm gate. A changed upstream definition of repeat is one hypothesis. Compare raw event IDs and ingestion times with the original feed before attributing the change to customer behavior.</p></details>

```python
def repeat_check(days):
    small = [r for day in days for r in day if r["segment"] == "small"]
    repeated = [r for r in small if r["repeat"]]
    print(f"Repeats {len(repeated)}/{len(small)}",
          f"issues among repeats {sum(r['issue'] for r in repeated)}/{len(repeated)}")

repeat_check(reference)
repeat_check(shadow)
```

Read the denominators out loud. The first rate asks how often the signal fires. The second asks what you would find when it fires. The second can change because the mix of other features changed, so inspect amounts and payee status before diagnosing the cause.

## Make an independent intervention

The starter keeps the existing score so the notebook can run end to end. Replace `candidate` with a proposal of your own. You could reduce dependence on a suspect input or build a simple ranking from the remaining two. Use the development replay to decide which version you would defend. Record that version and its rationale before revealing the holdout.

The check deliberately attempts a prohibited segment rule. It also compares repeated runs and changes the segment and outcome fields. Passing means the supplied examples behaved consistently. Amount can still act as a proxy for business size. That is why the segment report remains necessary even when a rule never reads a segment name.

```python
def candidate(row):
    return risk(row)

def check(score):
    for day in batches(201, 210):
        for r in day:
            inputs = {k: r[k] for k in ("new", "repeat", "amount")}
            assert score(inputs) == score({**inputs, "segment": "masked"})
        ids = queue(day, score)
        flipped = [dict(r, issue=1-r["issue"], segment="masked") for r in day]
        assert queue(flipped, score) == ids, "Segment or outcome changed the queue"
        assert queue(day, score) == ids and len(set(ids)) == 6
    print("Passed replay checks")

try:
    check(lambda r: r["segment"] == "small")
except KeyError:
    print("Direct segment use blocked")
else:
    raise AssertionError("Check failed to reject a prohibited feature")
check(candidate)
print("Development replay", report(shadow, candidate))
```

## Open the holdout once

Freeze your proposal. Run the grader after the final independent audits have closed on day 205. The gate uses reported rates rounded to three decimals and the paired bootstrap interval rounded to two decimals. An unsuccessful result is a valid research outcome. If you modify your policy after seeing these results, label the window as development data and obtain another untouched period before making a new claim.

```python
def evaluate(score):
    check(score)
    holdout = list(batches(169, 198))
    gain, bounds, flags, burden = report(holdout, score)
    changes = {k: round(burden[k]-before[3][k], 3) for k in burden}
    daily_cost = 95
    value = round(gain / len(holdout) * .55 * 800 - daily_cost, 2)
    passes = bounds[0] > 0 and max(changes.values()) <= .04 and value > 0
    print(gain, bounds, changes, value, "Eligible for another shadow run", passes)
    return dict(days=len(holdout), capacity=6, gain=gain, low=bounds[0],
                high=bounds[1], small_change=changes["small"],
                other_change=changes["other"], projected_daily_net_aed=value,
                daily_cost_aed=daily_cost, eligible=passes)

metrics = evaluate(candidate)
```

<details><summary>Compare two defensible decisions after grading</summary><p>The unchanged score finds 15 extra issues in 30 days. The daily interval is 0.17 to 0.87 and projected net value is AED 125 per day. The small-firm burden rises by ten percentage points, so stop. A challenger returning <code>risk(dict(row, repeat=False))</code> gains 20 issues in development but loses one on the holdout. Its daily interval spans −0.40 to 0.33, projected net value is −109.67 and the other segment’s burden rises by 4.6 percentage points. That version also fails. An honest rejection protects the purpose of the holdout.</p></details>

Rollback here means suspending the parallel writer, preserving the versioned evidence for review and verifying that the live amount list is unchanged. A feed repair deserves a replay against frozen morning snapshots before you request fresh data. Even a passing result supports only another bounded shadow test. Evidence that review changes outcomes requires a separate intervention study.

<details><summary>Could removing the segment name guarantee equal review burdens?</summary>
<p>The scoring function can still respond to features distributed differently across segments. For example, a repeat flag that fires more often for small firms can push more of them into the queue. Measure the result after the change.</p>
</details>

**Rehearse a rollback.** Save the intake timestamps, input definitions, model version, threshold or slot rule and tie breaker together. Replay yesterday’s list from those records. If the release changes a list unexpectedly, Operations keeps the amount queue, Engineering checks the first differing step and the model owner records the decision. This shadow queue never triggers calls. A limited live rollout, sometimes called a **canary**, would affect a small group and requires its own approval and stop conditions.

**Move on when** you can defend a stop or extension despite pressure from a favorable average. In your note, give your decision, the binding gate, a numerical result and the evidence needed to reopen the case. Defer live routing and any claim of customer benefit.

**Mental model.** Monitor what reaches the model, what it predicts and what the later audit reveals. A favourable average can conceal a costly change for one group.
