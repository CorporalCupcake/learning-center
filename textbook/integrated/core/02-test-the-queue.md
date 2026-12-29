# Which six payments should the team review?

**25–30 minutes · Train an alert ranker and audit the six-call limit.**

At a fictional bank, the weekend team can investigate six of 40 payment notices each morning. Today they start with the largest amounts. Can you find more genuine issues with the same staffing? A useful review finds one issue. This exercise ranks notices for people to investigate. It never moves money or changes a payment.

**Agree on the stop rule first.** Keep the current queue if the model uses information unavailable at ranking time, exceeds six slots on any day or finds no extra issues overall. A pass supports proposing a shadow trial where staff keep using the current queue while you compare both lists.

## 1. Reconstruct the morning queue

Generate eight weekends of fictional notices. Each pair of days represents Saturday and Sunday. A new payee and a repeat notice are visible at intake. The later audit reveals whether each notice had an issue, including those nobody selected.

```python
from random import Random

rng = Random(42)
rows = []
for day in range(1, 17):
    for i in range(40):
        amount = rng.randint(100, 50000)
        new = rng.random() < 0.30
        repeat = rng.random() < 0.20
        chance = 0.03 + 0.12 * new + 0.32 * repeat + 0.05 * (amount > 40000)
        rows.append(dict(day=day, amount=amount, new=new, repeat=repeat,
                         issue=rng.random() < chance))
print(rows[0])
```

Train on six weekends whose audits have closed. Reserve the final two weekends for testing. Mixing later outcomes into training would give the model a preview of its exam.

```python
train = [r for r in rows if r["day"] <= 12]
test = [r for r in rows if r["day"] > 12]
days = sorted({r["day"] for r in test})
assert max(r["day"] for r in train) < min(days)
print(len(train), "training notices and", len(test), "test notices")
```

## 2. Learn a ranking from past outcomes

Group earlier notices by their two flags. If 12 of 40 in one group had issues, that group scores 30%. Break ties by amount, keeping arrival order for equal amounts.

```python
from collections import defaultdict

def fit(fields):
    if not set(fields) <= {"new", "repeat"}:
        raise ValueError("Use only flags known at intake")
    def group(row):
        return tuple(row[f] for f in fields)
    outcomes = defaultdict(list)
    for row in train:
        outcomes[group(row)].append(row["issue"])
    rates = {k: sum(v) / len(v) for k, v in outcomes.items()}
    print("Flags in order", fields)
    print({k: f"{rate:.0%}" for k, rate in rates.items()})
    return lambda row: (rates[group(row)], row["amount"])

model = fit(("new", "repeat"))
```

**Try to break the guard.** Add `"issue"` to the fields above. The error should stop training. Restore the original fields and rerun before continuing. In a real pilot, check timestamps too. An intake field overwritten after investigation could still leak the answer.

## 3. Spend the same six slots each day

Predict which queue wins. Then run the comparison. A missed issue is any confirmed issue outside that day's six.

```python
capacity = 6

def useful(batch, rank):
    chosen = sorted(batch, key=rank, reverse=True)[:capacity]
    assert len(chosen) == capacity == 6
    return sum(row["issue"] for row in chosen)
```

Run both policies on each morning’s batch. Look for a day when the two approaches tie. A higher total can still hide a disappointing day.

```python
def compare(rank):
    totals = dict(days=len(days), capacity=capacity, baseline_hits=0,
                  model_hits=0, positives=0)
    print("Day | Issues | Useful (amount, model) | Missed (amount, model)")
    for day in days:
        batch = [r for r in test if r["day"] == day]
        issues = sum(r["issue"] for r in batch)
        base = useful(batch, lambda r: r["amount"])
        hits = useful(batch, rank)
        print(f"{day:3} | {issues:6} | {base:8} {hits:7}       | {issues-base:8} {issues-hits:7}")
        totals["baseline_hits"] += base
        totals["model_hits"] += hits
        totals["positives"] += issues
    for policy in ("baseline", "model"):
        hits = totals[policy + "_hits"]
        print(policy, "found", hits, "and missed", totals["positives"] - hits)
    return totals

metrics = compare(model)
```

**Read the two denominators.** With the original inputs the model finds 6 issues in 24 reviews, so its **precision** is 25%. It finds 6 of the 16 issues in the entire test set, so its **recall** is 37.5%. The amount rule finds 3 of the same 16. The ranking earns three more useful reviews, yet ten issues remain outside the queue. Without the independent audit, those misses could stay invisible.

## 4. What if the repeat flag arrives late?

The integration team says the repeat flag may arrive at noon. Take two minutes to fit a morning model using only the new-payee flag. Pass it to `compare` and leave `metrics` unchanged. Would you still recommend a shadow trial?

### Worked solution

```python
morning = fit(("new",))
alternative = compare(morning)
print("Extra issues found over amount alone:",
      alternative["model_hits"] - alternative["baseline_hits"])
```

With the supplied data, the morning model finds five issues and misses eleven. It earns two more useful reviews than the amount rule. The original model found six, but using a noon flag at intake would break our stop rule. Propose the morning model for shadow testing while the team verifies when each flag becomes available.

## 5. Hand off the decision

Give the AI Factory project manager your recommendation and the extra issues found in 24 reviews for each version. Tell the research lead what to verify before a trial. This simulation builds the signals into the data. Four test days cannot establish performance on live notices or the value of losses avoided.

Type your own short decision inside the empty quotes. Save the original comparison for the next discussion.

```python
from pilot import record

record(2, dict(metrics, morning_hits=alternative["model_hits"]), note="")
```

**Only if needed** · [Precision, recall and calibration](library/studies/03-payment-review/20-precision-recall-and-calibration.ipynb#A048) · [Payment models and quantum classifiers](library/projects/03-payment-review.ipynb) · [Measuring whether calls change outcomes](library/projects/07-customer-outreach.ipynb)
