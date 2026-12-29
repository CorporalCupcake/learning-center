# Can you improve the desk’s funding rule?

The euro desk books the scheduled amount plus three lots every afternoon. Each lot is EUR 10,000. Your job is to learn how much extra to reserve when a warning is present, absent or unavailable. The output must be a table of three whole numbers that an operator can audit without your Python environment.

This is a small machine-learning problem. The parameters are the buffers, the features are the signals available before booking, and the objective is the cost of decisions made with those buffers. A more elaborate model needs to beat this one on new days.

## Reconstruct one decision

An excess lot costs AED 10. A missing lot costs AED 50 if emergency funding is available. Charge the proposed service another AED 6 per day even when its answer matches the desk. All charges are already converted into AED. The two-lot emergency limit is a separate feasibility test. Never treat a penalty as permission to exceed that limit.

Suppose 10 lots are scheduled and 14 are needed. The incumbent books 13 and pays AED 50. A challenger that books 15 pays AED 10 plus AED 6. Its incremental saving is AED 34. Reproduce that result before using the shared replay function.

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

## Fit a transparent challenger

Subtract the scheduled amount from the actual need. You now have the **residual** that the buffer must cover. At any candidate buffer, adding one lot costs ten on days already covered and saves fifty on days still short. An empirical quantile of $50/(50+10)$ balances those marginal effects. Look back at Workshop 02 only if you cannot reconstruct that argument.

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

**Move on when** you can calculate a day’s saving unaided and hand the three numbers to another analyst who could reproduce your result. Defer an elaborate forecasting architecture until this simple challenger has faced a new period.

**Decision note.** Freeze the policy you chose and explain the risk of relying on its most weakly estimated entry.
