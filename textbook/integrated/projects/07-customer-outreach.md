A relationship manager can call at most one customer in five. A director proposes calling customers most likely to leave. Another suggests calling everyone with a high predicted response. Decide which policy, if any, warrants a trial with consenting customers. Define success as **incremental 90-day net contribution per eligible customer**, conditional on acceptable service and customer harm. This is a separate team from the payment-review desk.

Choose your analysis before opening the worked comparison. Fix the population, the no-contact alternative, an eligible action, a follow-up horizon and a capacity rule. Decide which cohort you will reserve to test the policy. Explain whether your selection reaches the same people as a high-risk list.

@@
With no call, 70 customers out of 100 might stay. With a call, 78 might stay. The effect is eight extra retained relationships per 100 assignments. For AED 120 of discounted contribution from each retained relationship, this earns $0.08\times120=9.60$ AED per assigned call before costs. After AED 6 of staff time and concessions, 3.60 remains. A second segment might retain 95 with a call and 95 without. An impressive success rate hides a loss of 6.

Let $Y(1)$ and $Y(0)$ be retention under assigned call and no call. We observe only the assigned outcome. Random assignment makes the two groups comparable **in expectation**. Assume a common definition of a call, no spillover, complete follow-up and positive probability of each assignment in every eligible group. Including customers who decline to answer estimates an assignment policy. Dropping them would reintroduce selection.

Generate independent training and evaluation cohorts from the same fictional population. A pre-assignment segment distinguishes stable, persuadable and distressed relationships inside the simulator. Analysts see only codes. Two service regions have different segment mixes. They are used to examine outcomes and are excluded from the ranking inputs. The data-generating probabilities are for verification only. Predict which segment a high-churn policy will prefer.

```python
import numpy as np
from desk import publish

def trial(n, seed):
    g = np.random.default_rng(seed)
    region = g.integers(2, size=n)
    draw = g.random(n)
    segment = (draw > (.55-.20*region)).astype(int) + (draw > (.8-.1*region)).astype(int)
    margin = np.array([140., 120., 85.])[segment]
    assignment = g.binomial(1, .5, n)
    base = np.array([.94, .66, .31])[segment]
    effect = np.array([-.02, .14, .01])[segment]
    retained = g.binomial(1, base + assignment*effect)
    return segment, region, margin, assignment, retained

s, region, margin, a, y = trial(12_000, 7)
rates = np.empty((3, 2))
for group in range(3):
    for arm in (0, 1):
        mask = (s == group) & (a == arm)
        assert mask.sum() > 100
        rates[group, arm] = y[mask].mean()
print("Control, assigned, difference", np.column_stack([rates, rates[:,1]-rates[:,0]]).round(3))
```

The two columns answer different questions about the same pre-assignment segment. The difference estimates an average effect within that segment. It cannot identify which particular caller would have made a difference. Sparse segments inflate uncertainty. Pooling them reduces variance but can hide opposite effects. The Bayesian and causal studies develop partial pooling, adjustment and the costs of unsupported assumptions. See also [Hernán and Robins, Causal Inference](https://miguelhernan.org/whatifbook).

@@
Freeze the rates. On fresh features, multiply each estimated retention difference by expected discounted margin and subtract the cost. Select only positive net estimates up to the same cap. If the whole budget need not be spent, unused capacity has value. For comparison let two existing rules spend their allotted slots by churn risk or likely response. Include random contact and no contact. Give every policy the same preassigned random number for breaking ties. A stable random key prevents the file order from becoming a hidden ranking rule.

**Design choice.** We use a batch of fixed size. Selecting the largest scores enforces a portfolio constraint, so one customer's selection depends on the other scores. Subsequent uncertainty calculations condition on this fixed eligible batch. For a rolling queue with arrivals throughout the day, propose a reservation or threshold policy and replay it on timestamped arrivals.

```python
s, region, margin, a, y = trial(16_000, 91)
cost = 6.
capacity = len(s)//5
tie = np.random.default_rng(12).random(len(s))

def allocate(score, floor=-np.inf):
    ranked = np.lexsort((tie, -score))   # last key is primary
    chosen = ranked[score[ranked] > floor][:capacity]
    mask = np.zeros(len(score), dtype=bool)
    mask[chosen] = True
    return mask

gain = (rates[s,1]-rates[s,0])*margin - cost
policies = {"No call": np.zeros(len(s), dtype=bool),
            "Random": allocate(np.zeros(len(s))),
            "Risk": allocate(1-rates[s,0]),
            "Response": allocate(rates[s,1]),
            "Net gain": allocate(gain, 0)}
for name, selected in policies.items():
    assert selected.sum() <= capacity
    print(name, "contacts by segment", np.bincount(s[selected], minlength=3))
```

Before seeing outcomes, inspect each histogram of selected segments. A rule can exclude everyone in a segment because it has no profitable predicted effect, because the segment has little evidence or because the measurement misses a benefit. Ask which interpretation a product owner can defend. Establish eligibility and human review before ranking.

@@
Suppose a policy selects a row. In the held-out trial it actually received a call with probability $e=.5$. Multiply its observed outcome by $A/e$ where $A$ indicates assignment. Half the time that multiplier is two, half the time zero. Conditional on the potential outcomes, the average is $Y(1)$. Similarly $(1-A)Y/(1-e)$ recovers $Y(0)$ in expectation. Subtract and multiply by the known margin $m$ for the incremental contribution. Charge the proposed call cost exactly once per selected row.

For fixed selection indicator $S$ the per-eligible-customer estimate is the average of

$$S\left[mY\left(\frac A e-\frac{1-A}{1-e}\right)-6\right].$$

Zeros for unselected rows keep the denominator fixed across policies. This estimator can be noisy. With a known assignment probability and bounded outcomes the calculation is transparent. With no exposure in a segment the division is undefined. No amount of model tuning creates the missing comparison.

Use the **paired** difference between the two fixed policies on each record to estimate sampling variability. A large-sample normal interval using the sample variance across independent rows is approximate and can be conservative conditional on heterogeneous fixed rows. It excludes training uncertainty and future distribution changes. Clustered households or branch assignment require a design-aware variance estimate.

```python
import matplotlib.pyplot as plt
increment = margin*y*(a/.5-(1-a)/.5) - cost
values = {name: selected*increment for name, selected in policies.items()}

def interval(v):
    mean = float(v.mean())
    half = float(1.96*v.std(ddof=1)/np.sqrt(len(v)))
    return mean, mean-half, mean+half

fig, ax = plt.subplots(figsize=(8, 3))
for i, (name, v) in enumerate(values.items()):
    mean, low, high = interval(v)
    ax.errorbar(mean, i, xerr=[[mean-low], [high-mean]], fmt="o", capsize=4, color="#155c57")
    print(name, np.round([mean, low, high], 3))
ax.set_yticks(range(len(values)), list(values))
ax.set_xlabel("Incremental AED per eligible customer, approximate 95% interval")
ax.axvline(0, color="grey", linestyle="--")
plt.show()
paired = interval(values["Net gain"] - values["Risk"])
groups = {}
for g in (0, 1):
    mask = region == g
    groups[g] = dict(n=int(mask.sum()), selected=float(policies["Net gain"][mask].mean()),
                     value=interval(values["Net gain"][mask]))
print("Paired difference vs risk", paired, "regional outcomes", groups)
publish(7, dict(gain=interval(values["Net gain"]), versus_risk=paired, regions=groups),
        "Use the held-out contrast to size a further consented trial. Track complaints, "
        "opt-outs and access by group. Stop if a pre-agreed harm limit is breached.")
```

In the supplied trial the net-gain rule improves contribution by an estimated AED 1.95 per eligible customer against no call, with an approximate interval from 0.53 to 3.37. The first region’s own interval crosses zero. The plot shows uncertainty relative to no contact. The paired contrast targets a different comparison. Two overlapping intervals alone cannot answer whether the difference is significant. A plot with positive estimated value can still conceal a costly subgroup or systematic exclusion. Report region sizes and exposure alongside value, then investigate the mechanism before proposing a remedy.

**Independent protocol.** Decide what evidence would justify a follow-up trial. Include the assignment unit, consent and opt-out process, primary contrast, harm limits, analysis date, minimum useful uplift, fallback and named owner. If randomisation probabilities change to 0.2, revise the estimator before rerunning the trial. Explain the direction of the variance change in the two weighted terms.

<details><summary>Worked check after committing a design</summary>With 20% treatment probability, treated observations represent five eligible cases each and controls represent 1.25. Holding the outcomes fixed, the treatment component becomes noisier and the control component steadier. The combined variance depends on both outcomes. Recreate the data under the new assignment mechanism, use the logged probabilities, and design sample size for the required precision. A bank would separately assess customer impact, permission and review rights.</details>

Project 8 will ask whether this result supports an investment decision. Bring a one-sentence claim with the population, comparator, outcome and one reason the result might fail elsewhere.
