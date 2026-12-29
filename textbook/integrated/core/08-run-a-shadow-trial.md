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

**Move on when** you can defend a stop or extension despite pressure from a favorable average. In your note, give your decision, the binding gate, a numerical result and the evidence needed to reopen the case. Defer live routing and any claim of customer benefit.
