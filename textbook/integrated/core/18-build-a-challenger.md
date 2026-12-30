# Can you improve the desk’s funding rule?

The euro desk books the scheduled amount plus three lots every afternoon. Each lot is EUR 10,000. Learn how much extra to reserve under three conditions. The feed may say “warning”, explicitly say “quiet” or be missing. The output must be a table of three whole numbers that an operator can audit without your Python environment.

Suppose a warning tends to arrive on days that need four extra lots. Could we reserve more on those days and less on quiet ones? We will learn three numbers from past decisions and test them on later days.

## Reconstruct one decision

An excess lot costs AED 10. A missing lot costs AED 50 if emergency funding is available. Charge the proposed service another AED 6 per day even when its answer matches the desk. All charges are already converted into AED. The two-lot emergency limit is a separate feasibility test. Never treat a penalty as permission to exceed that limit.

Suppose 10 lots are scheduled and 14 are needed. The incumbent books 13 and pays AED 50. A challenger that books 15 pays AED 10 plus AED 6. Its incremental saving is AED 34. Reproduce that result before using the shared replay function.

Use the revised quote from Workshop 17. The replay charges the daily fee. Workshop 20 will subtract the AED 3,000 setup cost once.

If a day needs four emergency lots, the simulator scores 4 × 50 = AED 200 before fees for comparison, even though only two lots are available. That score assumes you could obtain every lot at the stated price. **Any gap beyond two still fails the proposal.**

```python
from nostro import ledger, compare
from collections import Counter
import numpy as np
from sklearn.metrics import r2_score

example = [{"day": 0, "scheduled": 10, "signal": "warning", "actual": 14}]
control = {"quiet": 3, "warning": 5, "missing": 3}
print(compare(example, control))
assert compare(example, control)[0]["gain"] == 34

train, validation = ledger(1, 60), ledger(61, 100)
print(train[:3])
print(Counter(r["signal"] for r in train))
```

Day, scheduled amount and the signal are known at booking. The realised requirement arrives later and is only available for completed history. Assume each label closes before the next booking. We keep the last 40 development days separate to check a candidate and reserve a further period for the independent audit.

## Why can two very different plans have the same correlation?

Imagine three days with actual needs of 8, 10 and 12 lots. One forecast gives 8, 10 and 12. A second gives 13, 15 and 17. Both rise by exactly two whenever demand rises by two. One is always five lots too high.

Recall correlation from Workshop 03. Subtract each list’s own mean and both give −2, 0 and 2. The fixed offset disappears. **Pearson correlation**, written `r`, is +1 in both examples. It measures how closely the two lists follow a straight line. It cannot tell you what five extra lots cost.

<details><summary>Why is R² different from simply squaring r here?</summary>
<p>The second forecast misses by five on each day. Its squared misses total 25 + 25 + 25 = 75. Guessing the actual mean of 10 leaves 4 + 0 + 4 = 8. So R² = 1 − 75 ÷ 8 = −8.375 even though r × r = 1. A standard case where R² does equal squared correlation is a simple ordinary least-squares regression with an intercept, evaluated on the same training observations with variation in both variables. Arbitrary forecasts on fresh days have no such guarantee.</p>
</details>

Try two simple challengers on the same 40 validation days. Both use the scheduled amount. One adds one lot and the other adds five. Predict which column stays unchanged. We temporarily score the bookings as predictions so you can see what that comparison misses. Both lists vary on these days. Use `np.corrcoef(actual, booked)[0, 1]` to read the off-diagonal entry of a two-by-two correlation table. Pass the actual amounts first to [scikit-learn’s R² score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html), as in Workshop 04. Swapping the arguments changes the benchmark. The gain column includes the service fee.

```python
def compare_metrics(table):
    replay = compare(validation, table)
    actual = [day["actual"] for day in validation]
    booked = [day["booked"] for day in replay]
    r = float(np.corrcoef(actual, booked)[0, 1])
    fit_score = r2_score(actual, booked)
    gain = sum(day["gain"] for day in replay)
    peak = max(day["short"] for day in replay)
    return r, fit_score, gain, peak

for extra in (1, 5):
    r, r2, gain, peak = compare_metrics(dict.fromkeys(control, extra))
    print(f"Buffer {extra} · r {r:.3f} · R² {r2:.3f} · net AED {gain} · worst gap {peak} lots")
```

<details><summary>Which policy could the desk actually use?</summary>
<p>Both give r ≈ 0.858. One extra lot scores R² ≈ 0.717 but leaves a four-lot gap on the worst day. Five extra lots score R² ≈ −0.185 with no gaps. The first fails the two-lot limit. The second costs AED 80 more than the existing desk over these days. Neither justifies a purchase. Can the warning help us reserve more <i>only when needed</i>?</p>
</details>

## Fit a transparent challenger

For the example, subtract the scheduled 10 from the actual 14. The difference of four is the **residual**. The desk’s three-lot buffer leaves one lot uncovered. What is one more lot worth?

Imagine six days. On five, the current buffer already covers the need. Adding one lot wastes 5 × 10 = AED 50. On the sixth, we are still short. The extra lot saves AED 50. At five covered days out of six we break even. With only four covered we would spend 40 and save 100, so increase the buffer. With all six covered we would spend 60 for no gain.

This gives a target coverage of 50 ÷ (50 + 10) = **5/6**. The AED 6 daily fee is the same whichever buffer we pick, so it drops out of this comparison.

Here are twelve historical differences sorted from smallest to largest. To cover at least five sixths of twelve, we need the tenth observation. The value there is 3 lots.

<pre>Position     1   2   3   4   5   6   7   8   9  10  11  12
Extra lots  −1   0   0   0   1   1   1   2   2   3   4   5</pre>

That cutoff is an **empirical quantile**. Use [NumPy’s quantile](https://numpy.org/doc/stable/reference/generated/numpy.quantile.html) with `method="inverted_cdf"` to select the smallest observed value that covers the target share. The default method can return a fraction between two observations. We need whole lots. This price-based target alone does not enforce the emergency limit.

We learn a cutoff separately for each signal. That makes the signal a **feature**, the three cutoffs the learned **parameters** and the cost we minimise the **objective**. The desk also limits each cutoff to zero through five.

Choose a rule for a category with too few observations. Here the worked version uses the desk’s buffer when fewer than ten comparable days exist. The minimum is a judgement call. The printed counts reveal which decision actually depends on it.

```python
def fit(rows, minimum=10):
    policy = {}
    for flag in ("quiet", "warning", "missing"):
        errors = [r["actual"] - r["scheduled"] for r in rows if r["signal"] == flag]
        if len(errors) < minimum:
            target = 3
        else:
            target = np.quantile(errors, 5 / 6, method="inverted_cdf")
        policy[flag] = int(np.clip(target, 0, 5))
        print(flag, len(errors), "days · buffer", policy[flag])
    return policy

learned = fit(train)

def evaluate(policy, days):
    if set(policy) != set(learned) or any(type(n) is not int or not 0 <= n <= 5
                                           for n in policy.values()):
        raise ValueError("Choose one integer from zero to five for each signal")
    rows = compare(days, policy)
    gain = sum(r["gain"] for r in rows)
    worst = max(r["short"] for r in rows)
    print("Net AED saved", gain, "· peak deficit in lots", worst)
    return gain, worst

initial = evaluate(learned, validation)
assert evaluate(dict.fromkeys(learned, 3), validation) == (-6*len(validation), 2)
```

## Build your own version

Your colleague wants to learn from as few as three examples. Which signal changes? A lower minimum gives you a more specific estimate and less evidence behind it. Run the comparison below. Inspect the sample counts before deciding whether to rely on it.

```python
sparse = fit(train, minimum=3)
print("Entries affected", [key for key in learned if learned[key] != sparse[key]])
evaluate(sparse, validation)
```

**Your turn.** Build `proposal` by copying `learned` and changing one entry. Keep all three keys. For example, test a one-lot safety margin on quiet days, or specify how the desk should respond to a missing signal. Each value must be an integer from zero through five. The worked table stays available if you leave `proposal` blank.

Before experimenting, record what you expect to change. Every comparison here consumes development information. Trying dozens of alternatives and reporting only the best result would make this window a poor estimate of future performance.

```python
proposal = None  # Supply your own dict with keys quiet, warning and missing.
choice = learned if proposal is None else proposal
savings, peak = evaluate(choice, validation)
print("Policy for audit", choice)
print("Development gate", savings > 0 and peak <= 2)
```

<details><summary>Compare only after attempting a design</summary><p>Only three training days have missing signals. Lowering the minimum lets those days replace the fallback of three lots with one. A small number of observations can now determine the response to a whole feed outage. Try <code>proposal = dict(learned, quiet=1)</code> to test a different margin while keeping the fallback.</p><p>The learned table is 0, 5 and 3 lots in the printed order. It saves AED 980 over 40 validation days after service costs. A buffer of one on quiet days with the other entries unchanged saves AED 1,020 and eliminates development shortfalls. You now know two outcomes on the same sample. Neither establishes future performance.</p></details>

## Freeze the choice

Record the exact three buffers before moving on. Your note should state the economic assumption, any change you made and the condition that would reverse your choice. The next notebook records which policy it evaluates first. A later change is a sensitivity analysis on already seen data.

```python
metrics = dict(quiet_lots=choice["quiet"], warning_lots=choice["warning"],
               missing_lots=choice["missing"], validation_days=len(validation),
               validation_gain_aed=savings, peak_gap_lots=peak,
               learner_policy=proposal is not None)
```

<details><summary>“The fee cancels. Can I leave it out when comparing with the desk?”</summary>
<p>Only when choosing between buffers that both incur the fee. If both services book 13 lots, the desk avoids the new fee and wins by AED 6. Repeating that over 40 days costs the proposal AED 240.</p>
</details>

**Move on when** you can explain why correlation cannot approve a booking, calculate a day’s saving and hand the three numbers to another analyst who could reproduce your result. Defer an elaborate forecasting architecture until this simple challenger has faced a new period.

**Decision note.** Freeze the policy you chose and explain the risk of relying on its most weakly estimated entry.

**Mental model.** The cost of one more lot determines how far up the sorted needs to reserve. Check the resulting policy separately against the incumbent, the service bill and the emergency limit.
