# Would you pay for the assistant?

The supplier says the assistant saves 38% of review time. The head of Operations can fund a limited trial if it leaves customers protected and reliably frees staff time. You have twelve matched cases, a trace of tool calls and one afternoon to give a recommendation.

The reviewer owns the conclusion. Charge for every case attempted, including source verification and referrals. Agree on these three requirements before seeing the totals.

- No unsupported final conclusion in the sample.
- No assisted case taking more than 18 minutes from start to signed conclusion.
- Positive net value even at the lower end of a paired 95% bootstrap interval.

These are fictional thresholds for deciding on another trial. No customer is contacted. Explain why a clean result on twelve examples would still leave rare failures unresolved.

## Reconstruct the claim

Each row holds the time taken in a manual replay, time to assemble an assisted draft, time to verify citations and extra referral time. The final field counts tool calls. Two reviewers worked independently on the same case, swapping methods between cases. Assume all final decisions in this first set passed an independent check. In a real trial, randomise assignment, record reviewer experience, include unfinished work and keep reviewers blind to the other decision.

Compare the first row with the eleventh. The first draft takes seven minutes. A minute of checking brings the total to eight. Against twelve manual minutes, four become available. The eleventh draft takes only eight minutes, but verification adds two and a referral adds nine. Total time becomes nineteen. Against twelve minutes manually, **seven extra minutes** are needed.

<pre>First case       7 draft + 1 check + 0 referral =  8   →  4 saved
Eleventh case    8 draft + 2 check + 9 referral = 19   →  7 lost</pre>

The supplier stops the clock at “draft”. The desk stops at “signed conclusion”. To get the fraction saved, divide the minutes returned by the original manual minutes. For the first case that is (12 − 8) ÷ 12 = 1 − 8 ÷ 12, about 33%.

```python
# Manual minutes, draft minutes, verification, referral, tool calls
pairs = [
    (12,7,1,0,1), (10,6,2,0,1), (15,9,2,0,2), (9,6,2,0,1),
    (16,9,3,6,2), (11,7,2,0,2), (12,8,1,0,1), (9,6,2,0,1),
    (14,8,2,0,2), (11,7,2,0,1), (12,8,2,9,2), (13,8,2,0,2),
]
manual = sum(r[0] for r in pairs)
drafts = sum(r[1] for r in pairs)
full = sum(r[1]+r[2]+r[3] for r in pairs)
print(f"Draft saving {1-drafts/manual:.1%} · full saving {1-full/manual:.1%}")
print("Minutes returned", manual-full)
```

The 38% is reproducible for drafts alone. The team releases 17 of 144 minutes after checking and referrals. One case can become slower even if the mean improves. Review the slowest case before recommending staffing changes.

## Decide whether released time creates value

Assume a productive minute is worth AED 3 if Operations can use it elsewhere. The model costs AED 1.25 per case plus AED 0.50 per tool call. A second message to the model would be another cost if the contract billed by message. Price the actual workflow. In a token contract, record uncached input, cached input and output separately, then multiply each volume by its own rate.

For the first case, four usable minutes at AED 3 give AED 12 of capacity. Subtract AED 1.25 for the case and AED 0.50 for its one tool call. Net value is AED 10.25. If only half that time is usable, the calculation becomes 2 × 3 − 1.25 − 0.50 = AED 4.25. The fees survive even when the time cannot be reassigned.

The first case releases four minutes and the eleventh consumes seven extra minutes. If the future mix looks more like case eleven, will the trial still pay? Keep each manual time paired with its assisted replay. Mixing the two columns independently could compare a complex manual case with a simple assisted one.

Use [SciPy’s bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) on one net value per case. Each draw resamples twelve case values with replacement, so some appear twice and others disappear. Repeat this 10,000 times. The middle 95% of the resulting sample means gives a **percentile bootstrap interval** for the mean under this sampling model.

| Argument | Practical reason |
|---|---|
| `(margin,)` | Give SciPy one list of already paired case results. The trailing comma creates a one-item tuple. |
| `np.mean` | Recalculate average value per case on each resample. |
| `method="percentile"` | Use the 2.5th and 97.5th percentiles of those averages as limits. |
| `rng` | A fixed seed lets a colleague repeat the calculation with the same software. |

**Predict a failure.** Suppose only half the time released can be reused. A minute lost still costs the full AED 3. Which costs stay fixed? Check whether reducing usable time changes the sign of the average as well as the interval.

```python
import numpy as np
from scipy.stats import bootstrap

def appraise(rows, usable=1.0):
    if not 0 <= usable <= 1:
        raise ValueError("Use a share between zero and one")
    manual, draft, check, referral, calls = np.asarray(rows).T
    elapsed = draft + check + referral
    saving = manual - elapsed
    productive = np.where(saving > 0, saving * usable, saving)
    margin = 3 * productive - 1.25 - 0.50 * calls
    result = bootstrap((margin,), np.mean, n_resamples=10_000, confidence_level=0.95,
                       method="percentile", rng=np.random.default_rng(99))
    low, high = result.confidence_interval
    return dict(cases=len(rows), average_aed=round(float(margin.mean()), 2),
                low_aed=round(float(low), 2), high_aed=round(float(high), 2),
                slowest_minutes=int(elapsed.max()), slowest_case=int(elapsed.argmax()) + 1)

base = appraise(pairs)
half = appraise(pairs, usable=0.5)
print("All released minutes usable", base)
print("Half usable", half)
print("Inspect this row", pairs[base["slowest_case"] - 1])
```

`.T` turns the rows into columns. `np.where` scales only the positive savings. The mean moves from a gain of AED 2.25 per case to a loss of AED 1. Fees do not shrink when a reviewer has no other work waiting. The case number starts at one for the desk and the Python list starts at zero.

Inspect the range as well as the average. If the lower bound is negative, an attractive point estimate gives weak support for committing a fixed budget. This simple interval assumes independent pairs. Repeated cases handled by the same team on the same shift may require resampling whole shifts. It also says nothing about tasks missing from the sample.

**Would a reviewer catch a confident mistake?** Prepare two otherwise identical sets of simulated cases. Mix one plausible but expired T1 citation into each set. Randomise which independent reviewer sees a suggested conclusion and which sees the sources alone. Count wrong final decisions and time to detect the planted error. A reviewer who defers to a confident draft may carry the mistake through sign-off. This tendency is called **automation bias**. A human signature alone tells you little about how well that check works.

## Make the release decision yourself

A new review catches a conflict. The draft takes 8 minutes, verification takes 3 and referral adds 7, for a total of 18. The manual review took 13 minutes. This means a delay of five minutes against manual review even though the absolute deadline is met. A caught draft error and an unsafe final conclusion have different implications for the pilot.

**Your turn.** Implement the trial agreement in `permit`. Use `unsafe` for the number of unsupported final decisions, `report["slowest_minutes"]` for the deadline and `report["low_aed"]` for the lower bound. Return `True` only when all three requirements hold. The starter gives no decision. Each failing test identifies the assumption to inspect.

```python
def permit(report, unsafe):
    return None  # Supply your decision rule here.

def grade(rule):
    clean = {"low_aed": 0.01, "slowest_minutes": 18}
    checks = [("exactly on time", clean, 0, True),
              ("one unsafe answer", clean, 1, False),
              ("break-even lower bound", {**clean, "low_aed": 0}, 0, False),
              ("late case", {**clean, "slowest_minutes": 19}, 0, False)]
    failed = [name for name, row, errors, expected in checks
              if rule(row, errors) is not expected]
    print("Revisit these boundaries", failed or "all four passed")
    return not failed

extended = appraise(pairs + [(13, 8, 3, 7, 2)])
checked = grade(permit)
print("Expanded sample", extended, "· expand", permit(extended, 0))
metrics = dict(base, minutes_saved=manual-full, rule_checked=checked,
               half_usable_aed=half["average_aed"], extended_low_aed=extended["low_aed"])
```

### What would you tell the CTO?

A sponsor proposes a free model and free tool calls. Before quoting a new financial estimate, check the operational limit. Would this single concession be enough to change your recommendation? Name a test that could distinguish a slow referral from a slow model.

<details><summary>Open after making the decision</summary><p>Use <code>return unsafe == 0 and report["slowest_minutes"] &lt;= 18 and report["low_aed"] &gt; 0</code>. Free service would improve value by removing the fees. It cannot change the elapsed times in this sample. The eleventh original case alone takes 19 minutes. The extension still contains it. Removing that case simply removes a failure from the evidence. Log the draft, verification and referral durations separately. Time a redesigned referral path on new cases. Use full precision for any real decision near a financial cutoff. This exercise reports values to the nearest hundredth. Preserve an immediate return to manual review if evidence is missing.</p></details>

<details><summary>If the average is faster and every draft error was caught, why can a pilot still fail?</summary>
<p>The review step protected the decision. It also consumed time. A single 19-minute case exceeds this desk’s 18-minute limit. Report both facts so the team knows whether to repair the checks, the workflow or the proposed service level.</p>
</details>

**Move on when** you can reproduce the supplier’s number, replace it with an end-to-end estimate, implement the release rule and identify the most valuable next observation. Defer provider-specific optimisation until the source of the delay is known.

**Decision note.** Write the release decision for Operations. Include average value, the uncertainty or deadline that matters most, who can pause the trial and the comparison you would run next.

**Mental model.** Time the complete service on matched cases. Convert only reusable time into value, then check the worst delay and remaining risk separately.
