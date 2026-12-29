# Would you pay for the assistant?

The supplier says the assistant saves 38% of review time. The head of Operations can fund a limited trial if it leaves customers protected and reliably frees staff time. You have twelve matched cases, a trace of tool calls and one afternoon to give a recommendation.

Write down the test before looking at the totals. The reviewer owns the conclusion. Charge for every case attempted. Include source verification and referrals. Require the following for expansion.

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

The unit of uncertainty is the **difference on each case**. Resampling manual and assisted durations separately could compare a complex manual case with a simple assisted one. Reuse the paired resampling helper from the payment trial. It draws twelve cases with replacement, takes their mean net value and repeats a thousand times.

```python
from statistics import mean
from alerts import interval

def appraise(rows, usable=1.0):
    margin, times = [], []
    for manual, draft, check, referral, calls in rows:
        elapsed = draft + check + referral
        saving = manual - elapsed
        # A lost minute still costs its full value even if saved time is hard to reuse.
        benefit = 3 * (saving * usable if saving >= 0 else saving)
        margin.append(benefit - 1.25 - 0.5*calls)
        times.append(elapsed)
    low, high = interval(margin)
    return dict(cases=len(rows), average_aed=round(mean(margin), 2),
                low_aed=low, high_aed=high, slowest_minutes=max(times))

base = appraise(pairs)
print(base)
print("Only half the released time is usable", appraise(pairs, usable=0.5))
```

Inspect the range as well as the average. If the lower bound is negative, an attractive point estimate gives weak support for committing a fixed budget. This simple interval assumes independent pairs. Repeated cases handled by the same team on the same shift may require resampling whole shifts. It also says nothing about tasks missing from the sample.

**Would a reviewer catch a confident mistake?** Prepare two otherwise identical sets of simulated cases. Mix one plausible but expired T1 citation into each set. Randomise which independent reviewer sees a suggested conclusion and which sees the sources alone. Count wrong final decisions and time to detect the planted error. A reviewer who defers to a confident draft may carry the mistake through sign-off. This tendency is called **automation bias**. A human signature alone tells you little about how well that check works.

## Make the release decision yourself

Implement the three gates in `permit`. Run the boundary tests below. “Incomplete” means you can still run the rest of the notebook. Once the function works, evaluate a new case in which human review catches a conflict but takes seven extra minutes. Would you expand, revise the review process or stop? Treat a caught draft error separately from an unsafe final conclusion.

```python
def permit(report, unsafe):
    return None  # Supply your decision rule here.

def grade(rule):
    clean = {"low_aed": 0.01, "slowest_minutes": 18}
    checks = [(clean, 0, True), (clean, 1, False),
              ({**clean, "low_aed": 0}, 0, False),
              ({**clean, "slowest_minutes": 19}, 0, False)]
    return all(rule(row, errors) is expected for row, errors, expected in checks)

extended = appraise(pairs + [(13, 8, 3, 7, 2)])
print("Decision rule passes boundary tests", grade(permit))
print("Expanded sample", extended, "· expand", permit(extended, 0))
metrics = dict(base, minutes_saved=manual-full, rule_checked=grade(permit),
               extended_low_aed=extended["low_aed"])
```

<details><summary>Open after making the decision</summary><p>Use <code>return unsafe == 0 and report["slowest_minutes"] &lt;= 18 and report["low_aed"] &gt; 0</code>. The eleventh original case alone takes 19 minutes. The extension still contains it. Removing that case simply removes a failure from the evidence. Time a redesigned referral path on new cases. Preserve an immediate return to manual review if evidence is missing.</p></details>

<details><summary>If the average is faster and every draft error was caught, why can a pilot still fail?</summary>
<p>The review step protected the decision. It also consumed time. A single 19-minute case exceeds this desk’s 18-minute limit. Report both facts so the team knows whether to repair the checks, the workflow or the proposed service level.</p>
</details>

**Move on when** you can reproduce the supplier’s number, replace it with an end-to-end estimate, implement the release rule and identify the most valuable next observation. Defer provider-specific optimisation until the source of the delay is known.

**Decision note.** Write the release decision for Operations. Include average value, the uncertainty or deadline that matters most, who can pause the trial and the comparison you would run next.

**Mental model.** Time the complete service on matched cases. Convert only reusable time into value, then check the worst delay and remaining risk separately.
