# Can you improve the desk’s funding rule?

The euro desk books the scheduled amount plus three lots every afternoon. Each lot is EUR 10,000. Your job is to learn how much extra to reserve when a warning is present, absent or unavailable. The output must be a table of three whole numbers that an operator can audit without your Python environment.

Suppose a warning tends to arrive on days that need four extra lots. Could we reserve more on those days and less on quiet ones? We will learn three numbers from past decisions and test them on later days.

## Reconstruct one decision

An excess lot costs AED 10. A missing lot costs AED 50 if emergency funding is available. Charge the proposed service another AED 6 per day even when its answer matches the desk. All charges are already converted into AED. The two-lot emergency limit is a separate feasibility test. Never treat a penalty as permission to exceed that limit.

Suppose 10 lots are scheduled and 14 are needed. The incumbent books 13 and pays AED 50. A challenger that books 15 pays AED 10 plus AED 6. Its incremental saving is AED 34. Reproduce that result before using the shared replay function.

The supplier has revised the Workshop 17 quote. AED 3,000 is now the one-time setup cost, with AED 6 per operating day on top. That is 3,000 + 100 × 6 = AED 3,600 over 100 days. The replay charges the daily fee. Workshop 20 will subtract setup once.

If a day needs four emergency lots, the simulator scores 4 × 50 = AED 200 before fees for comparison, even though only two lots are available. That score assumes you could obtain every lot at the stated price. **Any gap beyond two still fails the proposal.**

```python
from nostro import ledger, compare
from collections import Counter
from math import ceil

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

Subtract each list’s own mean. The actuals become 8 − 10, 10 − 10 and 12 − 10, giving −2, 0 and 2. The second forecast has a mean of 15, so it gives exactly the same three deviations. The overbooking has disappeared from this comparison.

**Pearson correlation**, written `r`, measures how closely two quantities move together in a straight-line relationship. Multiply the paired deviations, add the products and divide by the product of the two lists’ lengths after centring. Here the products add to 4 + 0 + 4 = 8 and each centred list has length √8, so 8 ÷ (√8 × √8) = 1. It ranges from −1 for a perfect downward line to +1 for a perfect upward line. Here both forecasts have `r = 1`. A fixed offset disappears when centring the lists. Zero correlation can still hide a curved relationship. A constant list has zero centred length, so correlation would be undefined.

<details><summary>Why is R² different from simply squaring r here?</summary>
<p>The second forecast misses by five on each day. Its squared misses total 25 + 25 + 25 = 75. Guessing the actual mean of 10 leaves 4 + 0 + 4 = 8. So R² = 1 − 75 ÷ 8 = −8.375 even though r × r = 1. A standard case where R² does equal squared correlation is a simple ordinary least-squares regression with an intercept, evaluated on the same training observations with variation in both variables. Arbitrary forecasts on fresh days have no such guarantee.</p>
</details>

Try two simple challengers on the same 40 validation days. Both use the scheduled amount. One adds one lot and the other adds five. Predict which column stays unchanged. We temporarily score the bookings as predictions so you can see what that comparison misses. Both lists vary on these days. The code uses `sst` for the total squared spread and `sse` for the total squared error from Workshop 02. The gain column includes the service fee.

```python
from statistics import correlation, mean

def compare_metrics(table):
    replay = compare(validation, table)
    actual = [day["actual"] for day in validation]
    booked = [day["booked"] for day in replay]
    centre = mean(actual)
    sst = sum((a - centre)**2 for a in actual)
    sse = sum((a - b)**2 for a, b in zip(actual, booked))
    r = correlation(actual, booked)
    gain = sum(day["gain"] for day in replay)
    peak = max(day["short"] for day in replay)
    return r, 1 - sse / sst, gain, peak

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

Call the fraction already covered `q`. The average extra cost is 10 × q and the average saving is 50 × (1 − q). Set them equal. Expanding gives 10q = 50 − 50q. Add 50q to both sides to get 60q = 50. Divide by 60 to get q = 5/6. The AED 6 fee stays the same whichever buffer we pick, so it drops out of this comparison. This is the same trade-off as Workshop 02 with different prices.

<pre>Position     1   2   3   4   5   6   7   8   9  10  11  12
Extra lots  −1   0   0   0   1   1   1   2   2   3   4   5
                                                 ↑
                                        10th observation</pre>

Choose the smallest buffer covering at least 5/6 of these days. Multiply 12 by 5/6 to get 10. The tenth value is 3. This cutoff in a sorted sample is an **empirical quantile**. For a fractional position round up with `ceil`, then subtract one because Python counts from zero. Ties can cover extra days. The price rule alone does not enforce emergency capacity.

We learn a cutoff separately for each signal. That makes the signal a **feature**, the three cutoffs the learned **parameters** and the cost we minimise the **objective**. The desk also limits each cutoff to zero through five.

Choose a rule for a category with too few observations. Here the worked version uses the desk’s buffer when fewer than ten comparable days exist. The minimum is a judgement call. The printed counts reveal which decision actually depends on it.

```python
def fit(rows):
    policy = {}
    for flag in ("quiet", "warning", "missing"):
        errors = sorted(r["actual"]-r["scheduled"] for r in rows if r["signal"] == flag)
        position = ceil(len(errors)*5/6) - 1
        target = errors[position] if len(errors) >= 10 else 3
        policy[flag] = max(0, min(5, target))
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

You may choose a safety margin, a different loss ratio, a simpler rule or the original proposal. Write a new three-entry dictionary in `proposal`. The admissible values are integers from zero through five. Verify your choice against the development window. If the signal is unavailable, the desk needs an explicit fallback.

Before experimenting, record what you expect to change. Every comparison here consumes development information. Trying dozens of alternatives and reporting only the best result would make this window a poor estimate of future performance.

```python
proposal = None  # Supply your own dict with keys quiet, warning and missing.
choice = learned if proposal is None else proposal
savings, peak = evaluate(choice, validation)
print("Policy for audit", choice)
print("Development gate", savings > 0 and peak <= 2)
```

<details><summary>Compare only after attempting a design</summary><p>The learned table is 0, 5 and 3 lots in the printed order. It saves AED 980 over 40 validation days after service costs. A buffer of one on quiet days with the other entries unchanged saves AED 1,020 and eliminates development shortfalls. You now know two outcomes on the same sample. Neither establishes future performance.</p></details>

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
